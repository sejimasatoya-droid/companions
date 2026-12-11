"""シノビガミのデータ表（xlsx）を JSON に変換する。

    python shinobigami/tools/convert.py <xlsx のパス>

出力：shinobigami/data/シノビガミ.json
  - 特技表：{分野: [特技×11]}（特技シートから）
  - 表：{表の名前: {出目: 結果}}（共通1・共通2 の振る表）
  - 項目：忍法・奥義・背景・忍具・流派などの行（シート、見出し、出典、列名→値）
  - シート：全シートの生の行（取りこぼしの保険）
新しい版の xlsx が出たら、これを流し直すだけでよい。
"""
import json
import sys
from pathlib import Path

import openpyxl

OUT = Path(__file__).resolve().parent.parent / "data" / "シノビガミ.json"
HEAD_WORDS = {"名前", "流派名", "長所", "弱点"}
BUNYA = ["器術", "体術", "忍術", "謀術", "戦術", "妖術"]


def cell(v):
    if v is None:
        return ""
    s = str(v).strip()
    return s[:-2] if s.endswith(".0") and s[:-2].isdigit() else s


def rows_of(ws):
    out = []
    for r in ws.iter_rows(values_only=True):
        row = [cell(c) for c in r]
        while row and row[-1] == "":
            row.pop()
        if row:
            out.append(row)
    return out


def is_header(row):
    filled = [c for c in row if c]
    return (any(c in HEAD_WORDS for c in row) and len(filled) >= 3
            and all(len(c) <= 40 for c in filled))


def skills(rows):
    table, cur = {}, None
    for row in rows:
        name = row[1] if len(row) > 1 else ""
        if name in BUNYA:
            cur = name
            table[cur] = []
        elif cur and name and len(table[cur]) < 11:
            table[cur].append(name)
    return table


def is_num(s):
    return s.replace("～", "").replace("~", "").isdigit()


def tables(rows):
    found, name = {}, None
    for i, row in enumerate(rows):
        a = row[1] if len(row) > 1 else ""
        nxt = rows[i + 1] if i + 1 < len(rows) else []
        b = nxt[1] if len(nxt) > 1 else ""
        if a and not is_num(a) and is_num(b) and a.endswith("表"):
            name = a
            if name in found:  # 戦場表（甲・乙）のように同じ名前が続くとき
                name = f"{a}（{row[2]}）" if len(row) > 2 and row[2] else a + "2"
            found[name] = {"列": [c for c in row[2:] if c]}
            continue
        if name and a and is_num(a):
            found[name][a] = " / ".join(c for c in row[2:] if c)
        elif a and not is_num(a):
            name = None
            if "表" in a and len(row) > 2 and row[2]:  # 一行に入った表（妖魔忍法表A など）
                found[a] = {"一行": " ".join(c for c in row[2:] if c)}
    return found


def entries(title, rows):
    out, header, section = [], None, ""
    for row in rows:
        if is_header(row):
            header = row
            section = row[0] if row[0] not in HEAD_WORDS else ""
            continue
        if header:
            d = {}
            for i, c in enumerate(row):
                if not c:
                    continue
                key = header[i] if i < len(header) and header[i] and i > 0 else ("出典" if i == 0 else f"列{i}")
                d[key] = c
            name = next((d[k] for k in ("名前", "流派名", "長所", "弱点") if k in d), "")
        else:
            d = {f"列{i}": c for i, c in enumerate(row) if c}
            name = row[1] if len(row) > 1 and row[1] else row[0]
        if not name or name in HEAD_WORDS:
            continue
        out.append({"シート": title, "見出し": section, "名前": name, "値": d})
    return out


def main(src):
    wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
    data = {"出所": Path(src).name, "特技表": {}, "表": {}, "項目": [], "シート": {}}
    for ws in wb.worksheets:
        rows = rows_of(ws)
        data["シート"][ws.title] = rows
        if ws.title == "特技":
            data["特技表"] = skills(rows)
        elif ws.title.startswith("共通"):
            data["表"].update(tables(rows))
        else:
            data["項目"].extend(entries(ws.title, rows))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{OUT}：特技 {sum(map(len, data['特技表'].values()))}・表 {len(data['表'])}・項目 {len(data['項目'])}")


if __name__ == "__main__":
    main(sys.argv[1])
