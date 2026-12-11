"""シミュレーション結果.md の表を作る実験の一式。

    cd shinobigami/tools
    python3 -m sim.experiments 本番 --出力 /tmp/out     # 総当たり（方針4つ）
    python3 -m sim.experiments 仮説 --出力 /tmp/out
    python3 -m sim.experiments ルール --出力 /tmp/out
    python3 -m sim.experiments 奥義開発 --出力 /tmp/out
    python3 -m sim.experiments 角 --出力 /tmp/out          # 角のプロット：純粋な角と「届く角」
結果は 出力/<名前>.md に markdown の表で書く。
"""
import argparse
import random
import time
from collections import Counter
from pathlib import Path

from .core import wilson
from .model import BUILDS, MAIN, O, swap_ninpo, DEV, CG_MAIN, CG_EXTRA, CG_PLAN, cg
from .policy import PRESETS, BASE, Policy
from .rules import DEFAULT
from .run import round_robin, gauntlet, table, fmt_rows

FIELD = MAIN
POP = ["標準", "乱数", "素直", "混合", "弱い方", "強い方", "脅威", "奥義温存", "奥義すぐ"]


def pop_policy(rng):
    return PRESETS[rng.choice(POP)]


def wr(total, key):
    for (k, pn), a in total.items():
        if k == key:
            return a
    raise KeyError(key)


def fmt_wr(a):
    p, lo, hi = a.rate()
    return f"{p:.1%}（{lo:.1%}〜{hi:.1%}）"


def cmp_line(name, a0, a1, note=""):
    p0 = a0.wins / a0.games
    p1 = a1.wins / a1.games
    se = (p0 * (1 - p0) / a0.games + p1 * (1 - p1) / a1.games) ** 0.5
    d = p1 - p0
    return (f"| {name} | {fmt_wr(a0)} | {fmt_wr(a1)} | {d:+.1%}（±{1.96 * se:.1%}） | "
            f"{a0.surv / a0.games:.2f}→{a1.surv / a1.games:.2f} | {note} |")


CMP_HEAD = ("| 比べたもの | 元 | 変えた後 | 差（95%） | 生存ラウンド | メモ |\n|---|---|---|---|---|---|")


def gaunt(b, policy=BASE, n=800, field=FIELD, rules=DEFAULT, opp_policy=None, size=3, builds=None, base_key=None):
    base_key = base_key or b.key.split("<")[0].split("@")[0]
    fk = [k for k in field if k not in (b.key, base_key)]
    total, _ = gauntlet(b, fk, policy, rules=rules, n=n, opp_policy=opp_policy, size=size, builds=builds)
    return wr(total, b.key)


def pair_compare(rows, n=800, policy=BASE, opp_policy=None, rules=DEFAULT, size=3):
    """rows = [(名前, ビルド0, ビルド1, メモ)]：同じ相手の場で比べる。"""
    out = [CMP_HEAD]
    for name, b0, b1, note in rows:
        base_key = b0.key
        field = [k for k in FIELD if k != base_key]
        a0 = wr(gauntlet(b0, field, policy, rules=rules, n=n, opp_policy=opp_policy, size=size)[0], b0.key)
        a1 = wr(gauntlet(b1, field, policy, rules=rules, n=n, opp_policy=opp_policy, size=size)[0], b1.key)
        out.append(cmp_line(name, a0, a1, note))
        print(out[-1], flush=True)
    return "\n".join(out)


# ---------------------------------------------------------------------------
def exp_main(out, n):
    keys = MAIN + ["Z", "K", "S"]
    parts = []
    for pn in ["標準", "乱数", "素直", "混合"]:
        t0 = time.time()
        total, pair = round_robin(keys, PRESETS[pn], n=n)
        rows = table(total)
        parts.append(f"### 方針：{pn}（全員が同じ方針）\n\n" + fmt_rows(rows))
        print(pn, time.time() - t0, flush=True)
        if pn == "標準":
            # 相性表：行のビルドが列のビルドに勝った回数 / 両方が出た戦
            met = Counter()
            for (k, pn2), a in total.items():
                pass
            lines = ["| 勝者＼敗者 | " + " | ".join(keys) + " |", "|---" * (len(keys) + 1) + "|"]
            for w in keys:
                lines.append(f"| {w} | " + " | ".join("" if w == l else str(pair[(w, l)]) for l in keys) + " |")
            parts.append("#### 勝った相手の数（標準。同じ戦にいた相手のうち、勝者が倒した側に数えた）\n\n" + "\n".join(lines))
            # プロット別の逆凪
            gp = Counter()
            pl = Counter()
            for a in total.values():
                gp.update(a.gyaku_plot)
                pl.update(a.plots)
            parts.append("#### プロット別の逆凪（標準）\n\n| プロット | 置いた回数 | 逆凪 | 1ラウンドあたり |\n|---|---|---|---|\n" +
                         "\n".join(f"| {p} | {pl[p]} | {gp[p]} | {gp[p] / max(1, pl[p]):.1%} |" for p in range(1, 7)))
    # 混ざった相手（方針がばらばら）
    total, _ = round_robin(keys, pop_policy_named, n=n)
    parts.append("### 方針：相手ごとにばらばら（9 方針から毎戦くじ）\n\n" + fmt_rows(table(merge_policy(total))))
    Path(out, "本番.md").write_text("\n\n".join(parts), encoding="utf-8")


class _PopPolicy:
    name = "ばらばら"

    def __call__(self, rng):
        return pop_policy(rng)


def pop_policy_named(rng):
    return pop_policy(rng)


def merge_policy(total):
    from .run import Agg
    m = {}
    for (k, pn), a in total.items():
        m.setdefault((k, "ばらばら"), Agg()).add(a)
    return m


# ---------------------------------------------------------------------------
def exp_hyp(out, n):
    B = BUILDS
    parts = []
    # H1・H2・H3・H14d：Z（汎用だけ）の攻撃を一つずつ替える
    z = B["Z"]
    rows = [
        ("H1 鎌鼬（回避−1）→射撃戦攻撃（回避±0）", z, swap_ninpo(z, "鎌鼬", "射撃戦攻撃", key="Z射"), "間合2・1点"),
        ("H3 鎌鼬（間合2・1点）→爆破（間合1・2点）", z, swap_ninpo(z, "鎌鼬", "爆破", key="Z爆"), ""),
        ("H14d 鎌鼬→集団戦攻撃（間合4・変調1）", z, swap_ninpo(z, "鎌鼬", "集団戦攻撃", key="Z集"), ""),
        ("H1 A の陽炎→頑健", B["A"], swap_ninpo(B["A"], "陽炎", "頑健", key="A陽頑"), "回避−2 を外す"),
        ("H4 A の陽炎（判定あり−2）→狭霧（装備−1）", B["A"], swap_ninpo(B["A"], "陽炎", "狭霧", key="A狭"), "秘伝。中忍で取れるかは要確認"),
        ("H2 F' の痛打→頑健（2点→1点）", B["F'"], swap_ninpo(B["F'"], "痛打", "頑健", key="F'痛頑"), ""),
        ("H2 C の爆破→頑健", B["C"], swap_ninpo(B["C"], "爆破", "頑健", key="C爆頑"), ""),
        ("H5 B（プロット5で必中コンボ）→B'（プロット3まで）", B["B"], B["B'"], "忍法は同じ"),
        ("H5 E（獣化）→E'（鎌鼬・痛打）", B["E"], B["E'"].with_(key="E'"), ""),
        ("H5b F（凶尾・獣化）→F'（隠忍・痛打・不死身）", B["F"], B["F'"], "別ビルド"),
        ("H8 C の頑健を外す", B["C"], swap_ninpo(B["C"], "頑健", None, key="C-頑"), ""),
        ("H8 G の頑健を外す", B["G"], swap_ninpo(B["G"], "頑健", None, key="G-頑"), ""),
        ("H8 F' の頑健を外す", B["F'"], swap_ninpo(B["F'"], "頑健", None, key="F'-頑"), ""),
        ("H9 F の鬼影→頑健", B["F"], swap_ninpo(B["F"], "鬼影", "頑健", key="F鬼頑"), ""),
        ("H9 F' の鬼影→頑健（2つ目＋1）", B["F'"], swap_ninpo(B["F'"], "鬼影", "頑健", key="F'鬼頑"), ""),
        ("H10 A：クリヒ→範囲攻撃", B["A"], B["A"].with_(key="A範", ougi=O("範囲攻撃", "刀術", *DEV["範囲攻撃"])), ""),
        ("H10 D：クリヒ→範囲攻撃", B["D"], B["D"].with_(key="D範", ougi=O("範囲攻撃", "分身の術", *DEV["範囲攻撃"])), ""),
        ("H10 C：範囲攻撃→クリヒ", B["C"], B["C"].with_(key="Cク", ougi=O("クリティカルヒット", "分身の術", *DEV["クリティカルヒット"])), ""),
        ("H12 B：完全成功→範囲攻撃", B["B"], B["B"].with_(key="B範", ougi=O("範囲攻撃", "砲術", *DEV["範囲攻撃"])), ""),
        ("H14 F' の血旋渦→流星雨", B["F'"], swap_ninpo(B["F'"], "血旋渦", "流星雨", key="F'流"), "自分も当たる"),
        ("H15 A：兵糧丸＋神通丸→兵糧丸2", B["A"], B["A"].with_(key="A兵2", items=("兵糧丸", "兵糧丸")), ""),
        ("H15 A：→神通丸2", B["A"], B["A"].with_(key="A神2", items=("神通丸", "神通丸")), ""),
        ("H15 B：→兵糧丸2", B["B"], B["B"].with_(key="B兵2", items=("兵糧丸", "兵糧丸")), ""),
        ("H15 B：→神通丸2", B["B"], B["B"].with_(key="B神2", items=("神通丸", "神通丸")), ""),
        ("H15 G：→兵糧丸2", B["G"], B["G"].with_(key="G兵2", items=("兵糧丸", "兵糧丸")), ""),
        ("H15 G：→遁甲符＋神通丸", B["G"], B["G"].with_(key="G遁", items=("遁甲符", "神通丸")), ""),
        ("G：揺らしの条件を満たさない（揺らし→なし相当）", B["G"], swap_ninpo(B["G"], "揺らし", None, key="G-揺"), "【秘密】を知らない場合"),
    ]
    parts.append("### 一つずつ替える（相手は A〜H、方針は全員 標準）\n\n" + pair_compare(rows, n=n))
    # H7：影分身と相手の方針
    c = B["C"]
    c2 = swap_ninpo(c, "影分身", "頑健", key="C影頑")
    d = B["D"]
    d2 = swap_ninpo(d, "影分身", "頑健", key="D影頑")
    for opn in ["乱数", "標準"]:
        parts.append(f"### H7 影分身（相手の方針：{opn}）\n\n" + pair_compare(
            [("C の影分身→頑健", c, c2, ""), ("D の影分身→頑健", d, d2, "")], n=n, opp_policy=PRESETS[opn]))
    # H6：プロット固定
    z = B["Z"]
    rows = []
    for p in (1, 2, 3, 4, 5, 6):
        zb = z.with_(key=f"Z@{p}", plot_pref=(p,))
        a = gaunt(zb, PRESETS["素直"], n=n, opp_policy=PRESETS["素直"])
        rows.append(f"| {p} | {fmt_wr(a)} | {a.gyaku / a.games:.2f} | {a.surv / a.games:.2f} |")
        print(rows[-1], flush=True)
    parts.append("### H6 プロットを一つに決めたときの Z（相手も 素直）\n\n| プロット | 勝率 | 逆凪/戦 | 生存ラウンド |\n|---|---|---|---|\n" + "\n".join(rows))
    rows = []
    for p in (1, 2, 3, 4, 5, 6):
        ab = B["A"].with_(key=f"A@{p}", plot_pref=(p,))
        a = gaunt(ab, PRESETS["素直"], n=n, opp_policy=PRESETS["素直"])
        rows.append(f"| {p} | {fmt_wr(a)} | {a.gyaku / a.games:.2f} | {a.surv / a.games:.2f} |")
        print(rows[-1], flush=True)
    parts.append("### H6 プロットを一つに決めたときの A（相手も 素直）\n\n| プロット | 勝率 | 逆凪/戦 | 生存ラウンド |\n|---|---|---|---|\n" + "\n".join(rows))
    # H10・H14c：2人戦
    rows = [
        ("H10 A：クリヒ→範囲攻撃（2人戦）", B["A"], B["A"].with_(key="A範", ougi=O("範囲攻撃", "刀術", *DEV["範囲攻撃"])), ""),
        ("H10 C：範囲攻撃→クリヒ（2人戦）", B["C"], B["C"].with_(key="Cク", ougi=O("クリティカルヒット", "分身の術", *DEV["クリティカルヒット"])), ""),
        ("H14c F の鬼影→頑健（2人戦）", B["F"], swap_ninpo(B["F"], "鬼影", "頑健", key="F鬼頑"), ""),
        ("H8 C の頑健を外す（2人戦）", B["C"], swap_ninpo(B["C"], "頑健", None, key="C-頑"), ""),
    ]
    parts.append("### 2人戦で同じ比較（H10・H14c）\n\n" + pair_compare(rows, n=n, size=2))
    # H11：奥義の情報を最初から知られている
    rows = []
    for k in MAIN:
        a0 = gaunt(B[k], n=n)
        a1 = gaunt(B[k], n=n, rules=DEFAULT.with_(known_at_start=1.0))
        rows.append(cmp_line(f"{k}（{B[k].ougi.kind}）", a0, a1, "全員が最初から知っている"))
        print(rows[-1], flush=True)
    parts.append("### H11 奥義の【情報】を最初から知られているとき\n\n" + CMP_HEAD + "\n" + "\n".join(rows))
    Path(out, "仮説.md").write_text("\n\n".join(parts), encoding="utf-8")


# ---------------------------------------------------------------------------
def exp_rules(out, n):
    keys = CG_MAIN + ["F'5"]     # 中忍頭（不死身を見るため F'5 も入れる）
    base, _ = round_robin(keys, BASE, n=n)
    switches = [
        ("ダメージの適用＝ラウンドの終わり", DEFAULT.with_(damage_timing="round")),
        ("ファンブル値は最低2", DEFAULT.with_(fumble_min2=True)),
        ("汎用攻撃3種とも無料", DEFAULT.with_(generic_free="all3")),
        ("奥義破りは損をする者だけ（2026-12-11 の答えの前の既定）", DEFAULT.with_(breaker="harmed")),
        ("損をしない第三者もいつも奥義破りを試す", "third_always"),
        ("損をしない第三者は奥義破りを試さない", "third_never"),
        ("範囲攻撃の奥義破りは破った者にだけ効く", DEFAULT.with_(area_break="self")),
        ("疑似極地の1点は絶対防御で消せない", DEFAULT.with_(kyokuchi_zettai=False)),
        ("人数限定を弱みにできない（射程低下に）", DEFAULT.with_(ninzu_gentei_ok=False)),
        ("回数制限：メインフェイズで1回使った", DEFAULT.with_(main_uses=1)),
        ("答えの前の既定（損をする者だけ・疑似極地は消せない）", DEFAULT.with_(breaker="harmed", kyokuchi_zettai=False)),
        ("奥義を最初から知られている", DEFAULT.with_(known_at_start=1.0)),
        ("奥義を最初から知られている確率 1/3", DEFAULT.with_(known_at_start=1 / 3)),
        ("奥義破り−2（くらまし相当を全員に）", DEFAULT.with_(break_mod=-2)),
        ("肉迫修正あり", DEFAULT.with_(nikuhaku=True)),
        ("呪いで頑健のスロットも消える", DEFAULT.with_(curse_removes_slots=True)),
        ("最後の一撃あり", DEFAULT.with_(last_strike=True)),
        ("揺らしの条件なし", DEFAULT.with_(yurashi_secret=False)),
        ("奥義開発なし", DEFAULT.with_(ougi_dev=False)),
        ("疑似極地なし（上限40ラウンド）", DEFAULT.with_(kyokuchi_from=0)),
        ("旧既定：ラウンド終わり適用＋汎用3種", DEFAULT.with_(damage_timing="round", generic_free="all3")),
        ("逆凪は一人なら直ちに（同時のときだけ遅らせる）", DEFAULT.with_(gyaku_after_group=False)),
        ("不死身で0から戻れば脱落しない", DEFAULT.with_(fujimi_at_zero=True)),
    ]
    head = "| スイッチ | " + " | ".join(keys) + " | 平均ラウンド |\n|---" * 1 + "|---" * (len(keys) + 1) + "|"
    lines = ["| スイッチ | " + " | ".join(keys) + " | 平均ラウンド |", "|---" * (len(keys) + 2) + "|"]

    def row(name, total):
        cells = []
        rd = 0
        g = 0
        for k in keys:
            a = wr(total, k)
            cells.append(f"{a.wins / a.games:.1%}")
            rd += a.rounds
            g += a.games
        return f"| {name} | " + " | ".join(cells) + f" | {rd / g:.2f} |"
    lines.append(row("既定", base))
    print(lines[-1], flush=True)
    for name, r in switches:
        pol = BASE
        if r == "third_always":
            r, pol = DEFAULT, BASE.with_(break_third="always")
        elif r == "third_never":
            r, pol = DEFAULT, BASE.with_(break_third="never")
        t, _ = round_robin(keys, pol, rules=r, n=n)
        lines.append(row(name, t))
        print(lines[-1], flush=True)
    se = (0.33 * 0.67 / (n * 21)) ** 0.5 * 1.96
    Path(out, "ルール.md").write_text(f"各セルの 95% 区間は ±{se:.1%} くらい。\n\n" + "\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
def exp_dev(out, n):
    B = BUILDS
    rows = []
    opts = {
        "クリティカルヒット": [((), ()), (("断ち",), ("回数制限",)), (("くらまし",), ("回数制限",)),
                          (("伸ばし",), ("回数制限",)), (("断ち",), ("発動条件",)), (("断ち",), ("射程低下",))],
        "範囲攻撃": [((), ()), (("撃ち",), ("人数限定",)), (("くらまし",), ("人数限定",)),
                 (("伸ばし",), ("人数限定",)), (("撃ち",), ("回数制限",)), (("撃ち",), ("射程低下",))],
        "絶対防御": [((), ()), (("張り",), ("回数制限",)), (("くらまし",), ("回数制限",)), (("張り",), ("脆弱性",))],
        "不死身": [((), ()), (("定め",), ("体質異常",)), (("定め",), ("回数制限",)), (("くらまし",), ("体質異常",))],
        "完全成功": [((), ()), (("瞬き",), ("分野限定",)), (("輝き",), ("分野限定",)), (("くらまし",), ("分野限定",))],
        "判定妨害": [((), ()), (("揺らめき",), ("回数制限",)), (("くらまし",), ("回数制限",))],
    }
    for k in ["A", "C", "E", "H", "F'", "B", "G"]:
        b = B[k]
        og = b.ougi
        for s, w in opts[og.kind]:
            zj = "ranged" if "脆弱性" in w else ""
            bb = b.with_(key=f"{k}<{'・'.join(s + w) or 'なし'}>", ougi=O(og.kind, og.skill, s, w, zeijaku=zj))
            cases = [(0.0, 0), (1.0, 0)]
            if "回数制限" in w:
                cases.append((0.0, 1))
            for kn, mu in cases:
                a = gaunt(bb, n=n, rules=DEFAULT.with_(known_at_start=kn, main_uses=mu))
                lab = ('知られている' if kn else '知られていない') + ('・メインで1回使用' if mu else '')
                rows.append(f"| {k} | {og.kind} | {'・'.join(s) or '—'} | {'・'.join(w) or '—'} | {lab} | {fmt_wr(a)} | {a.ougi_used / a.games:.2f} | {a.ougi_broken / max(1, a.ougi_used):.0%} |")
                print(rows[-1], flush=True)
    Path(out, "奥義開発.md").write_text(
        "| ビルド | 奥義 | 強み | 弱み | 開始時の情報 | 勝率 | 奥義/戦 | 破られ率 |\n|---|---|---|---|---|---|---|---|\n" + "\n".join(rows),
        encoding="utf-8")


# ---------------------------------------------------------------------------
KINDS = ["クリティカルヒット", "範囲攻撃", "絶対防御", "不死身", "完全成功", "判定妨害"]


def exp_ougi(out, n, keys=None, field=None, fname="奥義の種類.md", dev=None):
    """どのビルドにどの奥義が合うか（場合による、を表にする）。"""
    B = BUILDS
    keys = keys or MAIN
    field = field or FIELD
    dev = dev or DEV
    parts = []
    for label, rules, opp, nn in [("情報なしで始まる（主）・相手は標準", DEFAULT, None, n),
                                  ("全員が奥義の情報を持って始まる（副）・相手は標準", DEFAULT.with_(known_at_start=1.0), None, n),
                                  ("情報なしで始まる・相手は乱数", DEFAULT, PRESETS["乱数"], n // 2)]:
        lines = ["| ビルド | " + " | ".join(KINDS) + " |", "|---" * (len(KINDS) + 1) + "|"]
        for k in keys:
            b = B[k]
            cells = []
            for kind in KINDS:
                s_, w_ = dev[kind]
                bb = b.with_(key=f"{k}<{kind}>", ougi=O(kind, b.ougi.skill, s_, w_))
                a = gaunt(bb, n=nn, rules=rules, opp_policy=opp, field=field)
                p, lo, hi = a.rate()
                cells.append(f"{p:.1%}" + ("（元）" if kind == b.ougi.kind else ""))
            lines.append(f"| {k} | " + " | ".join(cells) + " |")
            print(lines[-1], flush=True)
        parts.append(f"### {label}\n\n" + "\n".join(lines))
    Path(out, fname).write_text(f"各セルの 95% 区間は ±{1.96 * (0.3 * 0.7 / (n * 21)) ** 0.5:.1%} くらい。\n\n" + "\n\n".join(parts), encoding="utf-8")


# ---------------------------------------------------------------------------
# 中忍頭（忍法5・長所・功績点5点）
def exp_cg_main(out, n):
    keys = CG_MAIN + CG_EXTRA
    parts = []
    for pn in ["標準", "乱数", "素直", "混合"]:
        t0 = time.time()
        total, pair = round_robin(keys, PRESETS[pn], n=n)
        parts.append(f"### 方針：{pn}（全員が同じ方針）\n\n" + fmt_rows(table(total)))
        print(pn, time.time() - t0, flush=True)
        if pn == "標準":
            lines = ["| 勝者＼敗者 | " + " | ".join(keys) + " |", "|---" * (len(keys) + 1) + "|"]
            for w in keys:
                lines.append(f"| {w} | " + " | ".join("" if w == l else str(pair[(w, l)]) for l in keys) + " |")
            parts.append("#### 勝った相手の数（標準）\n\n" + "\n".join(lines))
    total, _ = round_robin(keys, pop_policy_named, n=n)
    parts.append("### 方針：相手ごとにばらばら（9 方針から毎戦くじ）\n\n" + fmt_rows(table(merge_policy(total))))
    # 中忍頭 1人 対 中忍 2人（成長の差がどのくらい効くか）
    lines = [CMP_HEAD]
    for k in MAIN:
        a0 = gaunt(BUILDS[k], n=n // 2, field=MAIN)
        a1 = gaunt(BUILDS[k + "5"], n=n // 2, field=MAIN, base_key=k)
        lines.append(cmp_line(f"{k}：中忍 → 中忍頭（相手は中忍どうし）", a0, a1))
        print(lines[-1], flush=True)
    parts.append("### 同じ相手（中忍の8ビルド）に、中忍のまま出るか中忍頭で出るか\n\n" + "\n".join(lines))
    Path(out, "本番_中忍頭.md").write_text("\n\n".join(parts), encoding="utf-8")


ALT5 = {"A": ("鎌鼬", {}), "B": ("鎌鼬", {}), "C": ("痛打", {"痛打": "縄術"}), "D": ("頑健", {}),
        "E": ("鎌鼬", {}), "F": ("痛打", {"痛打": "火術"}), "G": ("痛打", {"痛打": "縄術"}), "H": ("鎌鼬", {})}


def exp_cg_hyp(out, n):
    """中忍頭で足したもの（5つ目の忍法・長所・忍具）を一つずつ替える。相手は中忍頭の8ビルド。"""
    parts = []
    for pol_name, opp in [("標準", None), ("ばらばら", _PopPolicy())]:
        lines = [CMP_HEAD]
        for k in MAIN:
            b0 = BUILDS[k + "5"]
            f0, m0, i0, sk = CG_PLAN[k]
            alt, ask = ALT5[k]
            rows = [(f"{k}5：5つ目の{f0}を外す（忍法4）", cg(k, fifth="", new_key=f"{k}5-")),
                    (f"{k}5：5つ目 {f0}→{alt}", cg(k, fifth=alt, new_key=f"{k}5~").with_(
                        sup_skill={**b0.sup_skill, **ask}))]
            base_m = "+".join(m0 + i0)
            if "日々の訓練" not in m0:
                rows.append((f"{k}5：{base_m}→日々の訓練", cg(k, merits=("日々の訓練",), items=(), new_key=f"{k}5h")))
            if "防御訓練" not in m0:
                rows.append((f"{k}5：{base_m}→防御訓練（4点）", cg(k, merits=("防御訓練",), items=(), new_key=f"{k}5u")))
            rows.append((f"{k}5：{base_m}→忍具2つ（兵糧丸・神通丸）", cg(k, merits=(), items=("兵糧丸", "神通丸"), new_key=f"{k}5i")))
            more = tuple(dict.fromkeys(m0 + ("日々の訓練", "防御訓練")))
            rows.append((f"{k}5：弱点で功績点を足し、長所を {'+'.join(more)} に（忍具は元のまま）",
                         cg(k, merits=more, new_key=f"{k}5w")))
            og = b0.ougi
            if "回数制限" in og.weaknesses:
                rows.append((f"{k}5：奥義（{og.kind}）の強み・弱み（{'・'.join(og.strengths + og.weaknesses)}）を外す",
                             b0.with_(key=f"{k}5o", ougi=O(og.kind, og.skill))))
                if og.kind == "クリティカルヒット":
                    rows.append((f"{k}5：クリヒの弱みを 回数制限→発動条件",
                                 b0.with_(key=f"{k}5p", ougi=O(og.kind, og.skill, og.strengths, ("発動条件",)))))
            if k == "H":
                rows.append(("H5：風紀委員会+兵糧丸→風紀委員会+門下", cg(k, merits=("風紀委員会", "門下"), items=(), new_key="H5m")))
            a0 = gaunt(b0, n=n, field=CG_MAIN, opp_policy=opp)
            for name, b1 in rows:
                a1 = gaunt(b1, n=n, field=CG_MAIN, opp_policy=opp, base_key=k + "5")
                lines.append(cmp_line(name, a0, a1))
                print(lines[-1], flush=True)
        parts.append(f"### 相手の方針：{pol_name}（自分は標準）\n\n" + "\n".join(lines))
    Path(out, "仮説_中忍頭.md").write_text("\n\n".join(parts), encoding="utf-8")


# 中忍の「奥義開発」の表で良かった強み・弱み（回数制限を取ると損なので、クリヒ・絶対防御・判定妨害は開発しない）
DEV_BEST = {
    "クリティカルヒット": ((), ()),
    "範囲攻撃": (("撃ち",), ("人数限定",)),
    "絶対防御": ((), ()),
    "不死身": (("定め",), ("体質異常",)),
    "完全成功": (("瞬き",), ("分野限定",)),
    "判定妨害": ((), ()),
}


def exp_cg_ougi(out, n):
    exp_ougi(out, n, keys=CG_MAIN, field=CG_MAIN, fname="奥義の種類_中忍頭.md", dev=DEV_BEST)


# ---------------------------------------------------------------------------
CORNER_POLS = [
    ("標準（読み）", BASE),
    ("純粋な角・1", BASE.with_(name="角1", corner=-1)),
    ("届く角・低い側（見込み½）", BASE.with_(name="届く角低", corner=-1, corner_reach=True)),
    ("届く角・低い側（見込み0.8）", BASE.with_(name="届く角低8", corner=-1, corner_reach=True, corner_p=0.8)),
    ("純粋な角・6", BASE.with_(name="角6", corner=1)),
    ("届く角・高い側（見込み½）", BASE.with_(name="届く角高", corner=1, corner_reach=True)),
    ("届く角・高い側（見込み0.8）", BASE.with_(name="届く角高8", corner=1, corner_reach=True, corner_p=0.8)),
]


def exp_corner(out, n, keys=("G5", "F5", "F'5", "A5")):
    """角のプロット：純粋な角（いつも 1 か 6）と、「主力が誰かに届く見込みが半分以上の値の中で一番端」を比べる。
    相手は中忍頭の 8 ビルド。自分以外は相手の方針。"""
    parts = []
    for opp_name, opp in [("標準", None), ("ばらばら", _PopPolicy()), ("乱数", PRESETS["乱数"])]:
        lines = ["| ビルド | " + " | ".join(n_ for n_, _ in CORNER_POLS) + " | 届く角の置き方（平均） |",
                 "|---" * (len(CORNER_POLS) + 2) + "|"]
        for k in keys:
            cells = []
            pl = ""
            for pn, pol in CORNER_POLS:
                a = gaunt(BUILDS[k], policy=pol, n=n, field=CG_MAIN, opp_policy=opp or BASE, base_key=k)
                cells.append(fmt_wr(a))
                if pn.startswith("届く角"):
                    tot = sum(a.plots.values())
                    pl += f"{pn[3:]} {sum(p * v for p, v in a.plots.items()) / max(1, tot):.1f}／"
            lines.append(f"| {k} | " + " | ".join(cells) + f" | {pl.rstrip('／')} |")
            print(opp_name, lines[-1], flush=True)
        parts.append(f"### 相手の方針：{opp_name}\n\n" + "\n".join(lines))
    Path(out, "角.md").write_text(f"各ビルド 21 組 × {n} 戦。\n\n" + "\n\n".join(parts), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("何", choices=["本番", "仮説", "ルール", "奥義開発", "奥義の種類", "中忍頭", "中忍頭の仮説", "中忍頭の奥義", "角"])
    ap.add_argument("--出力", required=True)
    ap.add_argument("--回数", type=int, default=1000)
    a = ap.parse_args()
    Path(a.出力).mkdir(parents=True, exist_ok=True)
    {"本番": exp_main, "仮説": exp_hyp, "ルール": exp_rules, "奥義開発": exp_dev, "奥義の種類": exp_ougi,
     "中忍頭": exp_cg_main, "中忍頭の仮説": exp_cg_hyp, "中忍頭の奥義": exp_cg_ougi, "角": exp_corner}[a.何](a.出力, a.回数)


if __name__ == "__main__":
    main()
