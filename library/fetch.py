"""書庫の原文を取ってくる。

works.tsv に載っている作品を、青空文庫と Project Gutenberg から取り、
library/_原文/ に UTF-8 のテキストで保存する。_原文/ は .gitignore で除外している。
コンテナは毎回まっさらなので、読む前にこれを走らせる（すでにあるファイルは飛ばす）。

使い方:
    python library/fetch.py                     # 全ジャンル・全作品
    python library/fetch.py ミステリー            # ジャンルを指定
    python library/fetch.py ミステリー 乱歩 半七  # 著者・題・分類に語を含むものだけ
    python library/fetch.py --list ミステリー 乱歩  # 取らずに一覧だけ出す
"""
import csv
import io
import re
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / '_原文'
UA = 'companions-library-fetch/1.0'


def safe(s):
    return re.sub(r'[\\/:*?"<>|\s　]+', '_', s).strip('_')[:60]


def target(genre, w):
    name = f"{safe(w['author'])}_{safe(w['title'])}_{w['source'][0]}{w['id']}.txt"
    return OUT / genre / safe(w['category']) / name


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # ネットワークの瞬断は数回やり直す
            if i == 3:
                raise
            time.sleep(2 ** i)


def aozora_text(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    txts = [n for n in z.namelist() if n.lower().endswith('.txt')]
    raw = z.read(txts[0])
    for enc in ('cp932', 'shift_jis', 'utf-8'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode('cp932', errors='replace')


def load(genre):
    p = ROOT / genre / 'works.tsv'
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def main(argv):
    list_only = '--list' in argv
    args = [a for a in argv if a != '--list']
    genres = [d.name for d in ROOT.iterdir() if (d / 'works.tsv').exists()]
    if args and args[0] in genres:
        genres, words = [args[0]], args[1:]
    else:
        words = args
    done = skip = fail = 0
    for g in genres:
        for w in load(g):
            hay = ' '.join([w['author'], w['title'], w['category'], w['original']])
            if words and not any(x in hay for x in words):
                continue
            t = target(g, w)
            if list_only:
                print(t.relative_to(ROOT), '(あり)' if t.exists() else '')
                continue
            if t.exists():
                skip += 1
                continue
            try:
                data = get(w['url'])
                text = aozora_text(data) if w['source'] == 'aozora' else data.decode('utf-8', errors='replace')
                t.parent.mkdir(parents=True, exist_ok=True)
                head = f"出典: {w['card']}\n"
                t.write_text(head + text.replace('\r\n', '\n'), encoding='utf-8')
                done += 1
                if done % 50 == 0:
                    print(f'… {done} 件', flush=True)
                time.sleep(0.3)  # 相手のサーバーに負担をかけない
            except Exception as e:
                fail += 1
                print('失敗:', w['title'], w['url'], e, file=sys.stderr)
    if not list_only:
        print(f'取得 {done} / 既存 {skip} / 失敗 {fail}  → {OUT}')


if __name__ == '__main__':
    main(sys.argv[1:])
