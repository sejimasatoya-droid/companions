# 名残町の釣り合いを乱数で確かめる（GM専用）。ダブルクロスに近い形（d10を能力値の数、欠け率・結い・帰り道）
import random
random.seed(1)

def roll(n):
    """能力値の数だけd10、いちばん大きい目。10は振り足して+10。全部1は失敗(-1を返す)"""
    n = max(1, n); total = 0; first = True
    while True:
        r = [random.randint(1, 10) for _ in range(n)]
        if first and all(x == 1 for x in r):
            return -1
        first = False
        tens = sum(1 for x in r if x == 10)
        if tens:
            total += 10; n = tens; continue
        return total + max(r)

def p(n, sk, tn, N=40000):
    return sum((lambda v: v >= 0 and v + sk >= tn)(roll(n)) for _ in range(N)) / N

print("1. 判定の成功率（d10の個数＋技能）")
cases = [(1,0),(2,0),(2,2),(3,1),(3,3),(4,2),(6,2)]
print("目標  " + "  ".join(f"{n}個+{s}" for n, s in cases))
for tn in (6, 9, 12, 15):
    print(f"{tn:>3}  " + "  ".join(f"{p(n,s,tn):5.2f}" for n, s in cases))

def chapter(start, scenes, uses, cost, bonds):
    x = start + sum(random.randint(1, 10) for _ in range(scenes)) + uses * cost
    peak = x
    y = x - sum(random.randint(1, 10) for _ in range(bonds))
    redo = False
    if y >= 100:
        y = x - sum(random.randint(1, 10) for _ in range(bonds * 2)); redo = True
    return peak, y, redo

def campaign(scenes, uses, cost, bonds, chapters=5, N=20000):
    lost = 0; peaks = []; bases = []
    for _ in range(N):
        base = 30
        for c in range(chapters):
            pk, y, redo = chapter(base, scenes, uses, cost, bonds)
            peaks.append(pk)
            if y >= 100:
                lost += 1; break
            base = 30 + -(-max(0, y - 30) // 2) + (10 if redo else 0)
        else:
            bases.append(base)
    return lost / N, sum(peaks) / len(peaks), (sum(bases) / len(bases) if bases else 0)

print("\n2. 五章を通した欠け率（縫い目の場面 +1d10、起動 +3、強く +8 を平均コストで）")
print("縫い目の場面/章  徴/章  平均コスト  結い | 向こうへ  章の山(平均)  終わりの基準")
for sc, u, c, b in [(4,4,3,5),(6,5,4,5),(6,6,4,5),(8,6,4,5),(6,5,4,3),(8,8,5,4),(10,8,5,5)]:
    l, pk, e = campaign(sc, u, c, b)
    print(f"{sc:>8}        {u:>3}     {c:>3}      {b} | {l:6.2f}     {pk:6.0f}       {e:5.0f}")

print("\n3. 宵宮の夜：章の山が X のとき、名前を k 個呼んで（+15ずつ）、結い b 個で帰り道")
for X in (80, 100, 120):
    for k in (1, 2, 3):
        for b in (4, 6):
            N = 20000; lost = 0
            for _ in range(N):
                x = X + 15 * k
                if x >= 200: lost += 1; continue
                y = x - sum(random.randint(1,10) for _ in range(b))
                if y >= 100: y = x - sum(random.randint(1,10) for _ in range(2*b))
                if y >= 100: lost += 1
            print(f"山{X} 名前{k} 結い{b}: 向こうへ {lost/N:.2f}")
