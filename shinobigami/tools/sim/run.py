"""シミュレーションの回し方。

    cd shinobigami/tools
    python3 -m sim.run 総当たり --回数 2000 --方針 標準          # A〜H の 3 人の全組み合わせ
    python3 -m sim.run 総当たり --ビルド A,B,C,D,E,F,G,H,Z --方針 乱数
    python3 -m sim.run 一戦 A C F --ログ                       # 1 戦だけ、経過を見る
    python3 -m sim.run 比べる "F'" --相手 A,B,C,D,E,G,H --回数 1000

実験の一式は experiments.py、方針の学習は learn.py。
"""
import argparse
import itertools
import os
import random
from collections import Counter, defaultdict
from multiprocessing import Pool

from .core import wilson
from .engine import Battle
from .model import BUILDS, MAIN
from .policy import PRESETS
from .rules import DEFAULT


class Agg:
    """ビルド（とその方針）ごとの集計。"""
    def __init__(self):
        self.games = 0
        self.wins = 0
        self.draws = 0
        self.rounds = 0
        self.surv = 0
        self.ko_cause = Counter()
        self.ko_by = Counter()
        self.gyaku = 0
        self.gyaku_plot = Counter()
        self.plots = Counter()
        self.ougi_used = 0
        self.ougi_broken = 0
        self.dealt = 0.0
        self.taken = 0.0
        self.first_hit = 0
        self.first_hit_wins = 0
        self.shadow = 0

    def add(self, other):
        for k, v in other.__dict__.items():
            if isinstance(v, Counter):
                getattr(self, k).update(v)
            else:
                setattr(self, k, getattr(self, k) + v)

    def rate(self):
        return wilson(self.wins, self.games)


def play_job(job):
    """job = (builds, policies, rules, n, seed, shuffle)。返り値：{(build key, policy name): Agg} と 対戦表。"""
    builds, policies, rules, n, seed, shuffle = job
    rng = random.Random(seed)
    out = defaultdict(Agg)
    pair = Counter()        # (勝者 key, 負けた key)
    cache = {}
    idx = list(range(len(builds)))
    for _ in range(n):
        if shuffle:
            rng.shuffle(idx)
        bs = [builds[i] for i in idx]
        ps = [policies[i] if not callable(policies[i]) else policies[i](rng) for i in idx]
        r = Battle(bs, ps, rules, rng, cache).run()
        first = None
        frs = [(st["first_hit_round"], k) for k, st in enumerate(r["st"]) if st["first_hit_round"] is not None]
        if frs:
            first = min(frs)[1]
        for k, (b, p, st) in enumerate(zip(bs, ps, r["st"])):
            a = out[(b.key, p.name)]
            a.games += 1
            win = r["winner"] == k
            a.wins += win
            a.draws += r["winner"] is None
            a.rounds += r["rounds"]
            a.surv += st["ko_round"] if st["ko_round"] else r["rounds"]
            if st["ko_cause"]:
                a.ko_cause[st["ko_cause"]] += 1
                a.ko_by[st["ko_by"]] += 1
            a.gyaku += st["gyaku"]
            a.gyaku_plot.update(st["gyaku_plots"])
            a.plots.update(st["plots"])
            a.ougi_used += st["ougi_used"]
            a.ougi_broken += st["ougi_broken"]
            a.dealt += st["dealt"]
            a.taken += st["taken"]
            a.shadow += st["shadow"]
            if first == k:
                a.first_hit += 1
                a.first_hit_wins += win
            if win:
                for j, b2 in enumerate(bs):
                    if j != k:
                        pair[(b.key, b2.key)] += 1
    return dict(out), pair


def run_jobs(jobs, procs=None):
    procs = procs or os.cpu_count() or 1
    total = defaultdict(Agg)
    pair = Counter()
    if procs > 1 and len(jobs) > 1:
        with Pool(procs) as pool:
            res = pool.map(play_job, jobs, chunksize=1)
    else:
        res = [play_job(j) for j in jobs]
    for out, pr in res:
        for k, a in out.items():
            total[k].add(a)
        pair.update(pr)
    return total, pair


def round_robin(keys, policy, rules=DEFAULT, n=1000, size=3, seed=1, builds=None, split=4):
    """keys のビルドの size 人の全組み合わせ。各組み合わせ n 回（席順は毎回まぜる）。"""
    builds = builds or BUILDS
    jobs = []
    for c, combo in enumerate(itertools.combinations(keys, size)):
        bs = tuple(builds[k] for k in combo)
        ps = tuple(policy if not isinstance(policy, dict) else policy[k] for k in combo)
        for s in range(split):
            jobs.append((bs, ps, rules, n // split, seed * 100003 + c * 17 + s, True))
    return run_jobs(jobs)


def gauntlet(build, field_keys, policy, rules=DEFAULT, n=1000, size=3, seed=7, opp_policy=None, builds=None):
    """build 1 人を、field_keys から選んだ (size-1) 人の全組み合わせと戦わせる。"""
    builds = builds or BUILDS
    opp_policy = opp_policy or policy
    jobs = []
    for c, combo in enumerate(itertools.combinations(field_keys, size - 1)):
        bs = (build,) + tuple(builds[k] for k in combo)
        ps = (policy,) + tuple(opp_policy for _ in combo)
        jobs.append((bs, ps, rules, n, seed * 7919 + c, True))
    return run_jobs(jobs)


def table(total, keys=None, sort=True):
    rows = []
    for (k, pn), a in total.items():
        if keys and k not in keys:
            continue
        p, lo, hi = a.rate()
        rows.append((k, pn, a.games, p, lo, hi, a.rounds / a.games, a.surv / a.games, a))
    if sort:
        rows.sort(key=lambda r: -r[3])
    return rows


def fmt_rows(rows, extra=True):
    lines = ["| ビルド | 方針 | 戦数 | 勝率 | 95%区間 | 平均ラウンド | 生存ラウンド | 逆凪/戦 | 奥義/戦 | 破られ率 | 負け方（多い順） |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, pn, g, p, lo, hi, rd, sv, a in rows:
        lost = g - a.wins - a.draws
        cause = "・".join(f"{c} {v / max(1, g):.0%}" for c, v in a.ko_cause.most_common(3))
        br = a.ougi_broken / a.ougi_used if a.ougi_used else 0
        lines.append(f"| {k} {BUILDS[k].label if k in BUILDS else ''} | {pn} | {g} | {p:.1%} | {lo:.1%}〜{hi:.1%} | {rd:.2f} | {sv:.2f} | "
                     f"{a.gyaku / g:.2f} | {a.ougi_used / g:.2f} | {br:.0%} | {cause} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("総当たり")
    s.add_argument("--ビルド", default=",".join(MAIN))
    s.add_argument("--方針", default="標準")
    s.add_argument("--回数", type=int, default=1000)
    s.add_argument("--人数", type=int, default=3)
    s = sub.add_parser("一戦")
    s.add_argument("keys", nargs="+")
    s.add_argument("--方針", default="標準")
    s.add_argument("--ログ", action="store_true")
    s.add_argument("--種", type=int, default=None)
    s = sub.add_parser("比べる")
    s.add_argument("key")
    s.add_argument("--相手", default=",".join(MAIN))
    s.add_argument("--方針", default="標準")
    s.add_argument("--回数", type=int, default=1000)
    a = ap.parse_args()
    if a.cmd == "総当たり":
        keys = a.ビルド.split(",")
        total, _ = round_robin(keys, PRESETS[a.方針], n=a.回数, size=a.人数)
        print(fmt_rows(table(total)))
    elif a.cmd == "一戦":
        rng = random.Random(a.種)
        b = Battle([BUILDS[k] for k in a.keys], [PRESETS[a.方針]] * len(a.keys), DEFAULT, rng)
        if a.ログ:
            b.log = []
        r = b.run()
        if a.ログ:
            print("\n".join(b.log))
        print("勝者:", a.keys[r["winner"]] if r["winner"] is not None else "なし", "ラウンド", r["rounds"], "生命力", r["hp"])
    elif a.cmd == "比べる":
        field = [k for k in a.相手.split(",") if k != a.key]
        total, _ = gauntlet(BUILDS[a.key], field, PRESETS[a.方針], n=a.回数)
        print(fmt_rows(table(total, keys=[a.key])))


if __name__ == "__main__":
    main()
