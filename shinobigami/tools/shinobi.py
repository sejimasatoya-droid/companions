"""シノビガミの道具：データを引く・表を振る・判定する。

    python shinobigami/tools/shinobi.py 引く 鳳凰            # 名前で探す（部分一致）
    python shinobigami/tools/shinobi.py 引く 逆凪 --全文      # 効果文まで探す
    python shinobigami/tools/shinobi.py 表                    # 表の一覧
    python shinobigami/tools/shinobi.py 表 変調表             # 表を見る
    python shinobigami/tools/shinobi.py 表 変調表 --振る      # 表を振る
    python shinobigami/tools/shinobi.py 特技表                # 特技表を見る
    python shinobigami/tools/shinobi.py 目標値 刀術 --修得 骨法術,火術 --得意 体術
    python shinobigami/tools/shinobi.py 判定 刀術 --pc 瀬島   # キャラクター/瀬島.md の特技で判定
    python shinobigami/tools/shinobi.py 判定 刀術 --pc 瀬島 --修正 -1 --ファンブル値 3
    python shinobigami/tools/shinobi.py ランダム特技 [分野]
    python shinobigami/tools/shinobi.py 振る 2d6 1d6 3d6
    python shinobigami/tools/shinobi.py プロット 6           # NPC のプロット値など、1〜6 を振る

乱数は random.SystemRandom。GM は出目をあとから変えない。
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "シノビガミ.json"
BUNYA = ["器術", "体術", "忍術", "謀術", "戦術", "妖術"]
R = random.SystemRandom()


def load():
    if not DATA.exists():
        sys.exit(f"{DATA} がありません。xlsx から tools/convert.py で作ってください。")
    return json.loads(DATA.read_text(encoding="utf-8"))


def d(n=1, s=6):
    return [R.randint(1, s) for _ in range(n)]


# ---- 特技表と目標値 -------------------------------------------------------
def where(table, name):
    name = name.strip("《》 ")
    for c, b in enumerate(BUNYA):
        if name in table[b]:
            return c, table[b].index(name)
    sys.exit(f"特技「{name}」が特技表にありません。")


def distance(table, frm, to, tokui):
    """特技表の距離。縦は1マスで1。横は分野の列で1、列のあいだのすき間で1。
    得意分野の両隣のすき間は塗りつぶされていて数えない（要確認）。
    表の上端と下端、左端と右端はつながっていない（基本ルルブ p53）。"""
    (c1, r1), (c2, r2) = where(table, frm), where(table, to)
    gaps_filled = set()
    if tokui in BUNYA:
        t = BUNYA.index(tokui)
        gaps_filled = {t - 1, t}  # すき間 g は 列 g と 列 g+1 のあいだ
    lo, hi = sorted((c1, c2))
    cost = sum(1 + (0 if g in gaps_filled else 1) for g in range(lo, hi))
    return cost + abs(r1 - r2)


def field_of(table, skill):
    return next((b for b, names in table.items() if skill in names), None)


def drop_lost(table, learned, lost):
    """失った分野の特技は、判定の元にできない（裁定メモ・瀬島への質問 Q77 は確認中）。"""
    lost = {b for b in re.split(r"[,、，\s]+", lost or "") if b}
    bad = lost - set(BUNYA)
    if bad:
        sys.exit(f"--失った は {BUNYA} から。読めない：{bad}")
    return [s for s in learned if field_of(table, s) not in lost], lost


def target(table, skill, learned, tokui, lost=""):
    learned, lost_set = drop_lost(table, learned, lost)
    if not learned:
        if lost_set:
            return 12, "なし（修得特技の分野をすべて失った。スペシャルのみ）", "—"
        sys.exit("修得している特技がありません（--修得 か --pc）。")
    scored = sorted((distance(table, s, skill, tokui), s) for s in learned)
    dist, via = scored[0]
    return min(5 + dist, 12), via, dist


def read_pc(name):
    p = ROOT / "キャラクター" / f"{name}.md"
    if not p.exists():
        sys.exit(f"{p} がありません。")
    text = p.read_text(encoding="utf-8")
    m = re.search(r"^\s*[-*]?\s*特技[：:](.*)$", text, re.M)
    learned = re.findall(r"《(.+?)》", m.group(1)) if m else []
    t = re.search(r"^\s*[-*]?\s*得意分野[：:]\s*(\S+)", text, re.M)
    return learned, (t.group(1) if t else "")


def skill_args(a):
    learned, tokui = [], a.得意 or ""
    if a.pc:
        learned, t = read_pc(a.pc)
        tokui = tokui or t
    if a.修得:
        learned += [s.strip("《》 ") for s in re.split(r"[,、，\s]+", a.修得) if s]
    return learned, tokui


# ---- コマンド -------------------------------------------------------------
def cmd_lookup(a, data):
    q = a.語
    hits = [e for e in data["項目"] if q in e["名前"]]
    if a.全文 or not hits:
        hits += [e for e in data["項目"] if e not in hits and any(q in v for v in e["値"].values())]
    for b, names in data["特技表"].items():
        if q in names:
            print(f"《{q}》 特技・{b}（{names.index(q) + 2}番）")
            row = next((r for r in data["シート"]["特技"] if len(r) > 1 and r[1] == q), None)
            if row and len(row) > 2:
                print("  " + row[2])
    for n in data["表"]:
        if q in n:
            print(f"表：{n}（shinobi.py 表 {n}）")
    for e in hits[: a.最大]:
        head = f"【{e['名前']}】 {e['シート']}" + (f"・{e['見出し']}" if e["見出し"] else "")
        print(head)
        for k, v in e["値"].items():
            if v != e["名前"]:
                print(f"  {k}：{v}")
    if len(hits) > a.最大:
        print(f"…ほか {len(hits) - a.最大} 件（--最大 で増やせる）")
    if not hits:
        print("見つかりません。")


def find_table(data, name):
    if name in data["表"]:
        return name
    c = [n for n in data["表"] if name in n]
    if not c:
        sys.exit(f"表「{name}」がありません。一覧：{'、'.join(data['表'])}")
    return c[0]


def cmd_table(a, data):
    if not a.名前:
        print("、".join(data["表"]))
        return
    n = find_table(data, a.名前)
    t = data["表"][n]
    keys = [k for k in t if k.isdigit()]
    if not a.振る:
        print(f"■{n}" + (f"（{' / '.join(t['列'])}）" if t.get("列") else ""))
        if "一行" in t:
            print(t["一行"])
        for k in keys:
            print(f"{k}：{t[k]}")
        return
    if not keys:
        sys.exit("この表は振れる形になっていません。")
    nd = 2 if max(map(int, keys)) > 6 else 1
    roll = d(nd)
    k = str(sum(roll))
    print(f"■{n} {nd}d6={roll}→{k}：{t.get(k, '（該当なし）')}")


def cmd_skills(a, data):
    print("　".join(f"{b:　<5}" for b in BUNYA))
    for i in range(11):
        print(f"{i + 2:>2} " + "　".join(f"{data['特技表'][b][i]:　<5}" for b in BUNYA))


def cmd_target(a, data):
    learned, tokui = skill_args(a)
    t, via, dist = target(data["特技表"], a.特技, learned, tokui, a.失った)
    print(f"《{a.特技.strip('《》')}》 目標値 {t}（《{via}》から距離 {dist}、得意分野 {tokui or 'なし'}）")
    return t


def cmd_check(a, data):
    learned, tokui = skill_args(a)
    t, via, dist = target(data["特技表"], a.特技, learned, tokui, a.失った)
    roll = d(2)
    s = sum(roll) + a.修正
    raw = sum(roll)
    if raw == 12:
        res = "スペシャル（成功。【生命力】1点か変調1つ回復）"
    elif raw <= a.ファンブル値:
        res = "ファンブル（失敗。ファンブル表を振る）"
    elif s >= t:
        res = "成功"
    else:
        res = "失敗"
    mod = f"{a.修正:+d}" if a.修正 else ""
    print(f"《{a.特技.strip('《》')}》 目標値{t}（《{via}》から{dist}）"
          f" 2d6={roll}{mod}→{s}　{res}")


def cmd_random_skill(a, data):
    b = a.分野 or BUNYA[d()[0] - 1]
    if b not in BUNYA:
        sys.exit(f"分野は {BUNYA} のどれか。")
    roll = d(2)
    print(f"{b}（{'指定' if a.分野 else '1d6'}）・2d6={roll}→{sum(roll)}：《{data['特技表'][b][sum(roll) - 2]}》")


def cmd_roll(a, data):
    for expr in a.式:
        m = re.fullmatch(r"(\d*)d(\d+)([+-]\d+)?", expr)
        if not m:
            print(f"{expr}：読めない式")
            continue
        n, s, k = int(m.group(1) or 1), int(m.group(2)), int(m.group(3) or 0)
        r = d(n, s)
        print(f"{expr}：{r}→{sum(r) + k}")


def cmd_plot(a, data):
    print(f"プロット：{[R.randint(1, a.上限) for _ in range(a.人数)]}")


def main():
    p = argparse.ArgumentParser(description="シノビガミの道具")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("引く"); s.add_argument("語"); s.add_argument("--全文", action="store_true"); s.add_argument("--最大", type=int, default=15); s.set_defaults(f=cmd_lookup)
    s = sub.add_parser("表"); s.add_argument("名前", nargs="?"); s.add_argument("--振る", action="store_true"); s.set_defaults(f=cmd_table)
    s = sub.add_parser("特技表"); s.set_defaults(f=cmd_skills)
    for name, f in (("目標値", cmd_target), ("判定", cmd_check)):
        s = sub.add_parser(name); s.add_argument("特技")
        s.add_argument("--修得", default=""); s.add_argument("--得意", default=""); s.add_argument("--pc", default="")
        s.add_argument("--修正", type=int, default=0); s.add_argument("--ファンブル値", type=int, default=2)
        s.add_argument("--失った", default="", help="失った分野（例：器術,妖術）。その分野の修得特技を元にしない")
        s.set_defaults(f=f)
    s = sub.add_parser("ランダム特技"); s.add_argument("分野", nargs="?"); s.set_defaults(f=cmd_random_skill)
    s = sub.add_parser("振る"); s.add_argument("式", nargs="+"); s.set_defaults(f=cmd_roll)
    s = sub.add_parser("プロット"); s.add_argument("上限", type=int, nargs="?", default=6); s.add_argument("--人数", type=int, default=1); s.set_defaults(f=cmd_plot)
    a = p.parse_args()
    a.f(a, load())


if __name__ == "__main__":
    main()
