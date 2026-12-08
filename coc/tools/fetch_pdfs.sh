#!/usr/bin/env bash
# 公式の無料 PDF（ログイン不要のもの）を pdfs/coc/ に取ってくる。
# pdfs/ は .gitignore 済み。コンテナが新しいと無いので、遊ぶ前に実行する。
# 要：環境のネットワーク設定で chaosium.com / www.chaosium.com / product.kadokawa.co.jp を許可
set -u
cd "$(dirname "$0")/../.." && mkdir -p pdfs/coc && cd pdfs/coc
get() { [ -s "$2" ] && { echo "あり: $2"; return; }; curl -sfL -m 300 "$1" -o "$2" && echo "取得: $2" || echo "失敗: $2"; }
C=https://www.chaosium.com/content/FreePDFs
get "$C/CoC/Adventures/CHA23145%20-%20Alone%20Against%20the%20Flames.pdf" "Alone Against the Flames.pdf"
get "$C/CoC/CHA23131%20Call%20of%20Cthulhu%207th%20Edition%20Quick-Start%20Rules.pdf" "CoC7 Quick-Start Rules (EN).pdf"
get "$C/CoC/Cult%20of%20Chaos%20Scenarios/Dead%20Boarder.pdf" "Dead Boarder.pdf"
get "$C/WeAreAllUs/2019/The%20Lightless%20Beacon%20-%20Call%20of%20Cthulhu.pdf" "The Lightless Beacon.pdf"
get "$C/WeAreAllUs/2019/Lightless%20Beacon%20plain%20text%20handouts.pdf" "The Lightless Beacon handouts.pdf"
get "https://product.kadokawa.co.jp/cthulhu/play/media-download/2361/655168191c490fa0/PDF/" "新クトゥルフ神話TRPG_クイックスタート・ルール.pdf"
# KP が読むためのテキスト版
for f in *.pdf; do t="${f%.pdf}.txt"; [ -s "$t" ] || pdftotext -layout "$f" "$t" 2>/dev/null; done
ls -1

# 世界各国の無料シナリオ（urls_world.tsv）
if [ "${1:-}" = "--world" ]; then
  T="$(cd ../.. && pwd)/coc/tools/urls_world.tsv"
  while IFS=$'\t' read -r lang name url; do
    case "$lang" in ''|\#*) continue;; esac
    mkdir -p "世界/$lang"
    f="世界/$lang/$name"
    if [ -s "$f" ]; then echo "あり: $f"; continue; fi
    if curl -sfL -m 300 "$url" -o "$f" && head -c4 "$f" | grep -q '%PDF'; then echo "取得: $f"
    else echo "失敗: $f"; rm -f "$f"; fi
  done < "$T"
  for f in 世界/*/*.pdf; do t="${f%.pdf}.txt"; [ -s "$t" ] || pdftotext -layout "$f" "$t" 2>/dev/null; done
fi
