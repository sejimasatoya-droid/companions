"""データ・特技表・確率の下回り。

特技表の距離は tools/shinobi.py の distance をそのまま使う（表の左右・上下の端はつながらない）。
"""
import sys
from functools import lru_cache
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import shinobi  # noqa: E402

DATA = shinobi.load()
TABLE = DATA["特技表"]
BUNYA = shinobi.BUNYA
SKILL_COL = {s: c for c, b in enumerate(BUNYA) for s in TABLE[b]}
SKILLS = list(SKILL_COL)

# 2d6 の出目の分布
P2 = {s: 0.0 for s in range(2, 13)}
for _a in range(1, 7):
    for _b in range(1, 7):
        P2[_a + _b] += 1 / 36


@lru_cache(maxsize=None)
def dist(frm, to, tokui):
    return shinobi.distance(TABLE, frm, to, tokui)


def target_number(skill, bases, tokui):
    """目標値 = 5 + 一番近い使える修得特技からの距離（上限12）。使える特技がなければ 13（スペシャルでしか成功しない）。"""
    if not bases:
        return 13
    return min(5 + min(dist(b, skill, tokui) for b in bases), 12)


def norm_sv(sv, fv):
    """スペシャル値がファンブル値以下なら、ファンブル値+1（基本p55）。"""
    return max(sv, fv + 1)


@lru_cache(maxsize=None)
def p_check(tn, mod, fv, sv=12):
    """(成功率, スペシャル率, ファンブル率)。スペシャル・ファンブルは出目で見る。"""
    sv = norm_sv(sv, fv)
    ps = pspec = pf = 0.0
    for r, p in P2.items():
        if r >= sv:
            ps += p
            pspec += p
        elif r <= fv:
            pf += p
        elif r + mod >= tn:
            ps += p
    return ps, pspec, pf


@lru_cache(maxsize=None)
def p_evade(tn, mod, fv, need=0):
    """回避の成功率。need は【必中】の「命中の達成値以上」。スペシャルは常に成功とする。"""
    ps = 0.0
    for r, p in P2.items():
        if r == 12:
            ps += p
        elif r <= fv:
            continue
        elif r + mod >= tn and r + mod >= need:
            ps += p
    return ps


@lru_cache(maxsize=None)
def p_land(h_tn, h_mod, h_fv, h_sv, e_tn, e_mod, e_fv, hicchu, e_fail, fixed_raw=0, auto_total=0):
    """命中して回避されない確率を (通常の命中, スペシャルの命中) に分けて返す。
    fixed_raw：出目を固定（【完全成功】の【輝き】＝10）。auto_total：自動成功の達成値（【完全成功】＝10）。"""
    def ev(total):
        if e_fail:
            return 0.0
        return p_evade(e_tn, e_mod, e_fv, total if hicchu else 0)
    if auto_total:
        return (1 - ev(auto_total)), 0.0
    sv = norm_sv(h_sv, h_fv)
    rolls = {fixed_raw: 1.0} if fixed_raw else P2
    pn = psp = 0.0
    for r, p in rolls.items():
        if r >= sv:
            psp += p * (1 - ev(r + h_mod))
        elif r <= h_fv:
            continue
        elif r + h_mod >= h_tn:
            pn += p * (1 - ev(r + h_mod))
    return pn, psp


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return p, c - h, c + h
