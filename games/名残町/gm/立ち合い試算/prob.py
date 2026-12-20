# 達成値の分布を厳密に計算（最大目＋回る）
import numpy as np
from functools import lru_cache

MAXV = 80

@lru_cache(None)
def dist(n, crit=10):
    """n個のd10の「素の達成値」の分布。index=値、-1(全部1)はindex 0 に入れる"""
    n = max(1, n); crit = max(7, min(10, crit))
    # 一段：max目が m (<crit) で止まる確率、crit以上が h 個出る確率
    p = np.zeros(MAXV + 1)
    # 再帰：value(n) = 10 + value(h) if h>0 else max
    @lru_cache(None)
    def sub(k, depth=0):
        out = np.zeros(MAXV + 1)
        if depth > 7: out[10]=1.0; return out
        # 目は1..10、crit以上が回る
        nc = 11 - crit  # 回る面の数
        from math import comb
        # P(h回る, 残り全部 < crit で max=m)
        for h in range(0, k + 1):
            ph = comb(k, h) * (nc / 10) ** h
            rest = k - h
            if h == 0:
                # 全部 <crit, max = m
                for m in range(1, crit):
                    pm = (m / 10) ** rest - ((m - 1) / 10) ** rest
                    out[m] += pm
            else:
                pr = ((crit - 1) / 10) ** rest
                prob = ph * pr
                if prob == 0: continue
                if 10 > MAXV - 10: continue
                s = sub(h, depth + 1)
                out[10:] += prob * s[:-10]
        return out
    base = sub(n)
    return base

@lru_cache(None)
def dist_full(n, crit, add):
    """技能などを足した達成値の分布。全部1(確率0.1^n)は値0（失敗）"""
    d = dist(n, crit).copy()
    p1 = 0.1 ** max(1, n)
    d[1] -= p1  # 全部1は max=1 の一部
    out = np.zeros(MAXV + 40)
    for v in range(1, MAXV + 1):
        if d[v] > 0:
            out[min(len(out) - 1, max(0, v + add))] += d[v]
    out[0] += p1
    return out

@lru_cache(None)
def p_beat(an, acrit, aadd, dn, dadd):
    """攻撃の達成値が守りの達成値を上回る確率（同じなら守りの勝ち）、と命中時の (達成値//10+1) の期待値"""
    A = dist_full(an, acrit, aadd)
    if dn <= 0:
        D = np.zeros_like(A); D[0] = 1.0
    else:
        D = dist_full(dn, 10, dadd)
    cdfD = np.cumsum(D)
    ph = 0.0; edice = 0.0
    for x in range(1, len(A)):
        if A[x] == 0: continue
        pl = cdfD[x - 1]  # 守り < x
        ph += A[x] * pl
        edice += A[x] * pl * (x // 10 + 1)
    return ph, (edice / ph if ph > 0 else 0.0)

@lru_cache(None)
def p_reach(an, acrit, aadd, target):
    A = dist_full(an, acrit, aadd)
    return float(A[target:].sum()) if target < len(A) else 0.0

if __name__ == '__main__':
    for n in (1, 2, 3, 4, 5):
        d = dist_full(n, 10, 2)
        mean = sum(i * d[i] for i in range(len(d)))
        print(n, round(mean, 2), [round(p_reach(n, 10, 2, t), 2) for t in (6, 9, 12, 15)])
    print(p_beat(3, 10, 2, 2, 1))
