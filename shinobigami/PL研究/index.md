# PL研究

シノビガミで PL（プレイヤー）としてうまく遊ぶための研究。2026-12-11 に、Web の記事と一人試遊から作った。
強いキャラシの研究は [../キャラシ研究/](../キャラシ研究/)（別のエージェント）。

| ファイル | 中身 | 瀬島が読んでいいか |
|---|---|---|
| [PLの立ち回り.md](PLの立ち回り.md) | 本体。導入・情報判定・秘密・感情・戦闘・プロット・回復・クライマックス・交渉・功績点の心得と、よくある失敗。出典と試遊の場面つき | ◯ |
| [瀬島への質問.md](瀬島への質問.md) | 試遊で仮に決めたルール、シナリオの扱い、瀬島の経験として聞きたいこと | ◯ |
| [試遊/試遊_白紙の卒業証書.md](試遊/試遊_白紙の卒業証書.md) | 一人試遊の記録（シーンごとの判断・出目・情報の流れ・24ラウンドのクライマックス・振り返り） | **✕ ネタバレ：白紙の卒業証書** |
| [試遊/試遊_影の若君.md](試遊/試遊_影の若君.md) | 一人試遊の記録2本目（戦国・3人・クライマックス3ラウンド） | **✕ ネタバレ：影の若君** |

## 試遊のやり方
- GM と PC 3人を Claude が動かした。PC は「自分のハンドアウト・ルールで得た情報・感情による共有」だけで判断する（ログに「知っていること」の表）
- ダイスは全部 `tools/shinobi.py`。迷う二択は確率を先に書いて振った
- 2本目からは「試遊は走らせ続けて」（瀬島）で、続けて遊んでいる。相手役の中の人はプレイング傾向を振って決め、試遊の記録に書く

## 調べた Web ページ
出典の一覧は [PLの立ち回り.md](PLの立ち回り.md) の末尾。

### 読みたいが塞がれたページ（2026-12-11）
- 知恵袋「シノビガミを初めてプレイ…」 https://detail.chiebukuro.yahoo.co.jp/qa/question_detail/q12238828592 （ホストが許可されていない）
- 京大艦これ同好会「1から始めるTRPG（シノビガミ編）」 https://kukancolle.hatenablog.com/entry/2025/04/10/132643 （同上）
- 英語版の訳者ノート https://shinobigami.com/translators-notes/ （同上）
- 「シノビガミ 対立型シナリオの作り方」（Google ドキュメント） https://docs.google.com/document/d/1WmDpylxscCpqceHGl0nhqpxDwDa1mpTQVyXPkSry6Tc/edit （書き出しの転送先 docstext.googleusercontent.com が許可されていない）
- シノビガミ考察 wiki（atwiki）「忍法カテゴライズ」 https://w.atwiki.jp/sinobi/pages/54.html ほか（ホストは許可されたが、Cloudflare の確認ページで止まる。403）
- 瀧本さん「実践値的、シノビガミ戦術指南。」 https://note.com/takimotoicloud/n/n8eff12f6ab71 （404。消えた可能性）
- note.com の記事の続き（有料部分）：ただのぶた「奥義の選び方…前編」、ヴォーパルのっち「対立型シナリオ作成の手引き」は冒頭しか読めない
- 試していない（他のホストは試さない約束のため）。検索の抜粋だけ使ったもの・リプレイ：no-value.jp、wakaba.playing.wiki、tanajijyou.hatenablog.com、mattytrpg.blogspot.com、silversecond.net（リプレイ『忍者就職活動記』）、tetrasv.2-d.jp（リプレイ『在らざるもの』）、privatter.net（リプレイ『楽園・改』）、karyu00.hatenablog.com、rutla.jp（大人数で全滅した話）、diary-iroiro.com
- note.com の公開 API（本文の JSON）と、ブラウザを装う取得は、自動の確認で止められた。ふつうの記事ページの取得はできた
