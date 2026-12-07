"""ダイスを振る。  python dnd/rules/dice.py 1d20+5 2d6+3 4d6kh3 1d20adv 1d20dis

- XdY+Z    ふつうのロール
- 4d6kh3   高い方から3個残す（能力値作成）
- 1d20adv / 1d20dis  有利 / 不利
"""
import random
import re
import sys

PAT = re.compile(r"^(\d*)d(\d+)(kh\d+|kl\d+|adv|dis)?([+-]\d+)?$", re.I)


def roll(expr):
    m = PAT.match(expr.replace(" ", ""))
    if not m:
        return f"{expr}: 読めない式"
    n, sides, mod, bonus = int(m[1] or 1), int(m[2]), (m[3] or "").lower(), int(m[4] or 0)
    if mod in ("adv", "dis"):
        a, b = random.randint(1, sides), random.randint(1, sides)
        keep = max(a, b) if mod == "adv" else min(a, b)
        return f"{expr}: [{a}, {b}] -> {keep}{bonus:+d} = {keep + bonus}"
    rolls = [random.randint(1, sides) for _ in range(n)]
    kept = rolls
    if mod.startswith("kh"):
        kept = sorted(rolls, reverse=True)[: int(mod[2:])]
    elif mod.startswith("kl"):
        kept = sorted(rolls)[: int(mod[2:])]
    total = sum(kept) + bonus
    note = f" 残す{kept}" if kept is not rolls else ""
    return f"{expr}: {rolls}{note}{bonus:+d} = {total}" if bonus else f"{expr}: {rolls}{note} = {total}"


if __name__ == "__main__":
    for e in sys.argv[1:] or ["1d20"]:
        print(roll(e))
