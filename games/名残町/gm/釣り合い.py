# 名残町の釣り合いを乱数で確かめる（GM専用）
import random, itertools
random.seed(1)

# 1. 判定の成功率（2d6+能力値 >= 目標値、6ゾロ成功・1ゾロ失敗）
def p(stat, tn):
    ok = 0
    for a, b in itertools.product(range(1, 7), repeat=2):
        if a == b == 6: ok += 1
        elif a == b == 1: pass
        elif a + b + stat >= tn: ok += 1
    return ok / 36
print("判定の成功率")
print("能力値  7     9     11    13")
for s in range(1, 5):
    print(f"  {s}   " + "  ".join(f"{p(s,t):.2f}" for t in (7, 9, 11, 13)))
print("手伝い+1のとき 能力値3・目標11:", f"{p(4,11):.2f}")

# 2. 欠けの動き（32日）。毎日、徴を使う確率u、強く使う割合k、つなぐ確率c
def sim(u, k, c, days=32, n=20000):
    ends, gone = [], 0
    for _ in range(n):
        x = 0
        for d in range(days):
            used = random.random() < u
            if used:
                x += 2 if random.random() < k else 1
            if x >= 10:
                gone += 1; break
            if random.random() < c and x > 0:
                x -= 1          # つなぐ
            if not used and x > 0:
                x -= 1          # 徴を使わなかった日の夜
        ends.append(min(x, 10))
    ends.sort()
    return sum(ends)/n, ends[n//2], gone/n
print("\n欠けの動き（32日、2万回）")
print("使う  強く  つなぐ | 平均  中央  10に届く")
for u, k, c in [(1,.0,.0),(1,.2,.5),(.7,.2,.3),(.7,.2,.5),(.5,.2,.3),(.5,.3,.5),(.3,.2,.3)]:
    m, med, g = sim(u, k, c)
    print(f"{u:.1f}  {k:.1f}   {c:.1f}   | {m:4.1f}  {med:3d}   {g:.2f}")

# 3. 綴じ替えで名前を呼ぶ欠け（一人+2/名前）。宵宮の前の欠けが x のとき、呼べる名前の数
print("\n宵宮の前の欠けと、呼べる名前の数（10に届かずに）")
for x in range(0, 10):
    print(f"欠け{x}: {max(0,(9-x)//2)}個")
