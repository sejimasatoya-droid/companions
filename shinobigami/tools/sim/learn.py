"""動き方（方針のパラメータ）を勝率で学ぶ。

やり方：(1+λ) の進化戦略（山登り）。今の方針 θ から λ 個の変異を作り、同じ乱数の種で戦わせて
一番勝った変異を、別の種での再評価で θ に勝ったときだけ採る。評価は「学ぶ側のビルド 1 人」対
「相手 2 人（ビルドは場から、方針は相手の集団から毎戦くじ）」の勝率。

    cd shinobigami/tools
    python3 -m sim.learn 共通 --出力 /tmp/out        # 全ビルドで共有する方針
    python3 -m sim.learn ビルド別 --出力 /tmp/out
    python3 -m sim.learn 最善応答 --出力 /tmp/out    # 学んだ方針を相手にもう一度学ぶ
結果（学んだ数字・勝率・汎化・取り除き実験・動きの記録）は 出力/学習_*.md と .json に書く。
"""
import argparse
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

from .core import wilson
from .engine import Battle
from .model import BUILDS, MAIN
from .policy import BASE, PRESETS, SEARCH_SPACE, INT_PARAMS, Policy
from .rules import DEFAULT
from .run import run_jobs

TRAIN = ["A", "B", "C", "E", "G"]
HOLD = ["D", "F", "H", "F'", "K", "S"]
POP = ["標準", "乱数", "素直", "混合", "弱い方", "強い方", "脅威", "奥義温存", "奥義すぐ"]
NOGANG = ["標準", "乱数", "素直", "混合", "近い方", "奥義温存", "奥義すぐ"]   # 首位や弱った者を決まって狙わない相手


class PopPicker:
    """相手の方針を毎戦くじで選ぶ（pickle できるようにクラスにする）。"""
    def __init__(self, pols):
        self.pols = list(pols)
        self.name = "集団"

    def __call__(self, rng):
        return rng.choice(self.pols)


def make_pop(names=POP, extra=()):
    return PopPicker([PRESETS[n] for n in names] + list(extra))


def jobs_for(theta, learners, opps, pop, n, seed, size=3):
    jobs = []
    c = 0
    for L in learners:
        field = [k for k in opps if k != L]
        for combo in itertools.combinations(field, size - 1):
            bs = (BUILDS[L],) + tuple(BUILDS[k] for k in combo)
            ps = (theta,) + tuple(pop for _ in combo)
            jobs.append((bs, ps, DEFAULT, n, seed * 1009 + c, True))
            c += 1
    return jobs


def evaluate(theta, learners, opps, pop, n_total, seed):
    """学ぶ側の勝数・戦数（全ビルド合計）と、ビルドごとの内訳。"""
    pairs = sum(len(list(itertools.combinations([k for k in opps if k != L], 2))) for L in learners)
    n = max(4, n_total // max(1, pairs))
    total, _ = run_jobs(jobs_for(theta, learners, opps, pop, n, seed))
    w = g = 0
    per = {}
    for (k, pn), a in total.items():
        if pn == theta.name and k in learners:
            w += a.wins
            g += a.games
            per[k] = a
    return w, g, per


def mutate(theta, rng, sigma, name):
    d = theta.as_dict()
    keys = list(SEARCH_SPACE)
    # 毎回、ランダムに 1〜4 個の数字を動かす
    for k in rng.sample(keys, rng.randint(1, 4)):
        lo, hi = SEARCH_SPACE[k]
        v = d[k] + rng.gauss(0, sigma * (hi - lo))
        v = min(hi, max(lo, v))
        if k in INT_PARAMS:
            v = int(round(v))
        d[k] = round(v, 3) if not isinstance(v, int) else v
    if rng.random() < 0.15:
        d["sh_fumble"] = not d["sh_fumble"]
    d["name"] = name
    return Policy(**d)


def es(start, learners, opps, pop, gens=12, lam=6, n_eval=1500, n_conf=3000, sigma=0.2, seed=11, log=print):
    rng = random.Random(seed)
    theta = start.with_(name="学習")
    hist = []
    for g in range(gens):
        t0 = time.time()
        s = seed * 31 + g
        cands = [theta] + [mutate(theta, rng, sigma, "学習") for _ in range(lam)]
        scores = []
        for c in cands:
            w, n, _ = evaluate(c, learners, opps, pop, n_eval, s)
            scores.append(w / n)
        bi = max(range(len(cands)), key=lambda i: scores[i])
        acc = False
        if bi != 0:
            s2 = seed * 97 + g + 5000
            w0, n0, _ = evaluate(theta, learners, opps, pop, n_conf, s2)
            w1, n1, _ = evaluate(cands[bi], learners, opps, pop, n_conf, s2)
            if w1 / n1 > w0 / n0:
                theta = cands[bi]
                acc = True
        hist.append((g, scores[0], max(scores), acc))
        log(f"世代{g}: 今 {scores[0]:.3f} 最良 {max(scores):.3f} {'採用' if acc else ''} {time.time() - t0:.0f}s")
        sigma *= 0.93
    return theta, hist


def diff_params(theta, base=BASE):
    a, b = theta.as_dict(), base.as_dict()
    return {k: (b[k], a[k]) for k in a if k != "name" and a[k] != b[k]}


def ablation(theta, learners, opps, pop, n, seed, base=BASE):
    """学んだ数字を一つずつ元に戻して、どれだけ勝率が落ちるか。"""
    w, g, _ = evaluate(theta, learners, opps, pop, n, seed)
    p0 = w / g
    rows = []
    for k, (bv, lv) in diff_params(theta, base).items():
        t2 = theta.with_(**{k: bv})
        w2, g2, _ = evaluate(t2, learners, opps, pop, n, seed)
        p2 = w2 / g2
        se = (p0 * (1 - p0) / g + p2 * (1 - p2) / g2) ** 0.5
        rows.append((k, bv, lv, p0 - p2, 1.96 * se))
    rows.sort(key=lambda r: -r[3])
    return p0, rows


def traces(theta, learners, opps, pop, n, seed):
    """動きの記録：状況ごとのプロットと目標の選び方。"""
    rng = random.Random(seed)
    plot = defaultdict(Counter)
    tgt = Counter()
    cache = {}
    for i in range(n):
        L = rng.choice(learners)
        field = [k for k in opps if k != L]
        o = rng.sample(field, 2)
        bs = [BUILDS[L]] + [BUILDS[k] for k in o]
        ps = [theta, pop(rng), pop(rng)]
        b = Battle(bs, ps, DEFAULT, rng, cache)
        b.trace = []
        b.run()
        for t in b.trace:
            if t[2] != theta.name or t[1] != L:
                continue
            if t[0] == "plot":
                _, k, _, rd, hp, lead, last, p, dmin = t
                plot["全体"][p] += 1
                plot["1ラウンド目" if rd == 1 else "2ラウンド目以降"][p] += 1
                plot["【生命力】3以下" if hp <= 3 else "【生命力】4以上"][p] += 1
                if lead:
                    plot["首位"][p] += 1
                if last:
                    plot["最下位"][p] += 1
            else:
                _, k, _, rd, weak, lead, rev, og = t
                tgt["数"] += 1
                tgt["弱い方"] += weak
                tgt["強い方"] += lead
                tgt["仕返し"] += rev
                tgt["奥義"] += og
    return plot, tgt


def fmt_plot(plot):
    lines = ["| 場面 | 1 | 2 | 3 | 4 | 5 | 6 | 平均 |", "|---|---|---|---|---|---|---|---|"]
    for k in ["全体", "1ラウンド目", "2ラウンド目以降", "【生命力】4以上", "【生命力】3以下", "首位", "最下位"]:
        c = plot.get(k)
        if not c:
            continue
        n = sum(c.values())
        lines.append(f"| {k} | " + " | ".join(f"{c[p] / n:.0%}" for p in range(1, 7)) +
                     f" | {sum(p * v for p, v in c.items()) / n:.2f} |")
    return "\n".join(lines)


def fmt_tgt(t):
    n = max(1, t["数"])
    return (f"相手が2人いて1人を選んだ {t['数']} 回のうち：残り【生命力】の少ない方 {t['弱い方'] / n:.0%}、"
            f"多い方 {t['強い方'] / n:.0%}、前のラウンドに自分を削った方（片方だけのとき） {t['仕返し'] / n:.0%}、奥義で {t['奥義'] / n:.0%}")


def report(name, theta, learners, opps, pop, out, seed=777, n=6000, holds=()):
    lines = [f"## {name}", ""]
    lines.append("### 学んだ数字（標準 → 学習）")
    lines.append("| 数字 | 標準 | 学習 |")
    lines.append("|---|---|---|")
    for k, (a, b) in diff_params(theta).items():
        lines.append(f"| {k} | {a} | {b} |")
    lines.append("")
    lines.append("### 勝率（新しい種で評価）")
    lines.append("| 場 | 標準 | 学習 | 差（95%） |")
    lines.append("|---|---|---|---|")
    res = {}
    for label, L, O, P in [("学習した場", learners, opps, pop)] + list(holds):
        b = BASE.with_(name="学習")   # 名前を合わせて集計する
        w0, g0, _ = evaluate(b, L, O, P, n, seed)
        w1, g1, per = evaluate(theta, L, O, P, n, seed)
        p0, p1 = w0 / g0, w1 / g1
        se = (p0 * (1 - p0) / g0 + p1 * (1 - p1) / g1) ** 0.5
        lines.append(f"| {label} | {p0:.1%} | {p1:.1%} | {p1 - p0:+.1%}（±{1.96 * se:.1%}） |")
        res[label] = (p0, p1, 1.96 * se)
    lines.append("")
    p0, ab = ablation(theta, learners, opps, pop, n, seed + 1)
    lines.append(f"### 一つずつ元に戻すと（学習のままの勝率 {p0:.1%}）")
    lines.append("| 数字 | 標準 | 学習 | 戻すと落ちる勝率（95%） |")
    lines.append("|---|---|---|---|")
    for k, bv, lv, d, ci in ab:
        lines.append(f"| {k} | {bv} | {lv} | {d:+.1%}（±{ci:.1%}） |")
    lines.append("")
    pl0, tg0 = traces(BASE.with_(name="学習"), learners, opps, pop, 1500, seed + 2)
    pl1, tg1 = traces(theta, learners, opps, pop, 1500, seed + 2)
    lines.append("### プロットの置き方（標準）")
    lines.append(fmt_plot(pl0))
    lines.append("")
    lines.append("### プロットの置き方（学習）")
    lines.append(fmt_plot(pl1))
    lines.append("")
    lines.append("- 目標（標準）：" + fmt_tgt(tg0))
    lines.append("- 目標（学習）：" + fmt_tgt(tg1))
    Path(out, f"学習_{name}.md").write_text("\n".join(lines), encoding="utf-8")
    Path(out, f"学習_{name}.json").write_text(json.dumps(dict(theta=theta.as_dict(), res=res), ensure_ascii=False, indent=1),
                                            encoding="utf-8")
    print("\n".join(lines))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("何", choices=["共通", "ビルド別", "最善応答"])
    ap.add_argument("--出力", required=True)
    ap.add_argument("--世代", type=int, default=12)
    ap.add_argument("--評価", type=int, default=1500)
    ap.add_argument("--ビルド", default="A,C,F,G,H")
    ap.add_argument("--階級", default="中忍", choices=["中忍", "中忍頭"])
    a = ap.parse_args()
    global TRAIN, HOLD, MAIN
    sfx = ""
    if a.階級 == "中忍頭":
        TRAIN = [k + "5" for k in TRAIN]
        HOLD = [k + "5" for k in HOLD]
        MAIN = [k + "5" for k in MAIN]
        sfx = "_中忍頭"
    out = Path(a.出力)
    out.mkdir(parents=True, exist_ok=True)
    pop = make_pop()
    std_pop = make_pop(["標準"])
    if a.何 == "共通":
        theta, hist = es(BASE, TRAIN, TRAIN, pop, gens=a.世代, n_eval=a.評価)
        holds = [("相手が結託しない集団（学習したビルド）", TRAIN, TRAIN, make_pop(NOGANG)),
                 ("見ていないビルド（" + "・".join(HOLD) + " どうし）", HOLD, HOLD, pop),
                 ("見ていないビルド・相手は全員 標準", HOLD, HOLD, std_pop),
                 ("全ビルド・相手は全員 標準", MAIN, MAIN, std_pop)]
        report("共通" + sfx, theta, TRAIN, TRAIN, pop, out, holds=holds)
    elif a.何 == "ビルド別":
        uni = None
        p = out / f"学習_共通{sfx}.json"
        if p.exists():
            uni = Policy(**json.loads(p.read_text(encoding="utf-8"))["theta"])
        for k in a.ビルド.split(","):
            k = k + ("5" if sfx else "")
            opps = [x for x in MAIN if x != k]
            start = (uni or BASE).with_(name="学習")
            theta, hist = es(start, [k], opps, pop, gens=a.世代, n_eval=a.評価, seed=sum(map(ord, k)) % 1000)
            holds = [("相手は全員 標準", [k], opps, std_pop), ("相手が結託しない集団", [k], opps, make_pop(NOGANG))]
            if uni is not None:
                holds.append(("相手は全員 共通の学習", [k], opps, PopPicker([uni.with_(name="共通")])))
            report(f"ビルド別_{k}" + sfx, theta, [k], opps, pop, out, holds=holds)
    else:
        p = out / f"学習_共通{sfx}.json"
        uni = Policy(**json.loads(p.read_text(encoding="utf-8"))["theta"])
        pop2 = PopPicker([uni.with_(name="共通")])
        theta, hist = es(uni, TRAIN, TRAIN, pop2, gens=a.世代, n_eval=a.評価, seed=23)
        holds = [("相手は元の集団", TRAIN, TRAIN, pop), ("見ていないビルド・相手は共通", HOLD, HOLD, pop2)]
        report("最善応答" + sfx, theta, TRAIN, TRAIN, pop2, out, holds=holds)


if __name__ == "__main__":
    main()
