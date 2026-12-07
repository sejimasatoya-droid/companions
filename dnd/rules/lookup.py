"""ルールデータを名前で引く。

使い方:
  python dnd/rules/lookup.py fireball                  名前に含む項目を探す（全ソース）
  python dnd/rules/lookup.py goblin --src srd2024      ソースを絞る: srd2014 / srd2024 / open5e / all
  python dnd/rules/lookup.py goblin --type Monsters    ファイル名（種類）で絞る: Spells, Monsters, Creature など
  python dnd/rules/lookup.py "Magic Missile" --show    1件目の中身を全部表示（open5e は子項目も付ける）
  python dnd/rules/lookup.py --list                    ソースと種類の一覧

データが無ければ先に python dnd/rules/fetch.py を実行する。
"""
import argparse
import glob
import json
import os
import sys
from collections import defaultdict

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def load(src_filter, type_filter):
    """(source, type, record) を返す。open5e は fields をならして name を上に出す。"""
    out = []
    for path in sorted(glob.glob(os.path.join(DATA, "**", "*.json"), recursive=True)):
        rel = os.path.relpath(path, DATA).replace(os.sep, "/").split("/")
        if rel[0] == "srd":
            src, typ = f"srd{rel[1]}", rel[2][:-5]
        else:
            src, typ = f"open5e:{rel[1]}", rel[2][:-5]
        if src_filter != "all" and not src.startswith(src_filter):
            continue
        if type_filter and typ.lower() != type_filter.lower():
            continue
        try:
            recs = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        for r in recs if isinstance(recs, list) else []:
            if "fields" in r:  # open5e 形式
                rec = dict(r["fields"])
                rec["_pk"] = r.get("pk")
            else:
                rec = r
            out.append((src, typ, rec))
    return out


def children(all_recs, pk, depth=0):
    """open5e の parent でつながる子項目（行動・特徴・攻撃・上位レベル効果など）。"""
    res = []
    for src, typ, r in all_recs:
        if r.get("parent") == pk:
            res.append((typ, r, depth))
            res.extend(children(all_recs, r.get("_pk"), depth + 1))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?", default="")
    ap.add_argument("--src", default="all")
    ap.add_argument("--type")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--n", type=int, default=0, help="--show で何件目を出すか（0始まり）")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(DATA):
        sys.exit("データがない。先に python dnd/rules/fetch.py を実行する。")

    if a.list:
        cnt = defaultdict(int)
        for src, typ, _ in load(a.src, a.type):
            cnt[(src, typ)] += 1
        for (src, typ), n in sorted(cnt.items()):
            print(f"{src:28} {typ:28} {n}")
        return

    recs = load(a.src, a.type)
    q = a.query.lower()
    hits = [x for x in recs if q in str(x[2].get("name", "")).lower()]
    hits.sort(key=lambda x: (str(x[2].get("name", "")).lower() != q, x[0], x[2].get("name", "")))
    if not hits:
        print("見つからない")
        return
    if not a.show:
        for i, (src, typ, r) in enumerate(hits[:60]):
            print(f"[{i}] {r.get('name')}  ({src} / {typ})")
        if len(hits) > 60:
            print(f"... ほか {len(hits)-60} 件")
        return
    src, typ, r = hits[a.n]
    print(f"# {r.get('name')}  ({src} / {typ})")
    r = {k: v for k, v in r.items() if v not in (None, "", [], False)}
    print(json.dumps(r, ensure_ascii=False, indent=1))
    if src.startswith("open5e") and r.get("_pk"):
        allrecs = load("open5e", None) if a.type else recs
        for ctyp, c, d in children(allrecs, r["_pk"]):
            c = {k: v for k, v in c.items() if v not in (None, "", [], False) and k != "parent"}
            print("  " * (d + 1) + f"- [{ctyp}] " + json.dumps(c, ensure_ascii=False))


if __name__ == "__main__":
    main()
