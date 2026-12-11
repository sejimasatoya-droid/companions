# キャラシ研究

強いキャラシとは何かの下調べ。3 人のバトルロイヤルのシミュレーションの準備（2026-12-11 調査）。

- [強いキャラシの定石.md](強いキャラシの定石.md)：ネットの共通見解（間合2・打点2・回避−2、コスト3・判定2、特技、奥義、プロット、忍具、背景、バトロワ）と、こちらの計算。出典の略号と確度の表記もここ
- [評価の高い忍法.md](評価の高い忍法.md)：流派別・汎用・古流の、よく推される忍法の表（データで確認済み）
- [シミュレーション仮説.md](シミュレーション仮説.md)：検証できる仮説と、試す中忍ビルド 8 つ（＋比較・対照）
- [見本PCの強化.md](見本PCの強化.md)：見本 PC 6人を「打点3点」に作り直した記録。前後の比べ、1ラウンドの与ダメ、シミュレータの勝率（95%区間つき）、残った疑い
- [瀬島への質問.md](瀬島への質問.md)：ルールの不明点と、瀬島の経験についての質問
- [シミュレーション結果.md](シミュレーション結果.md)：3 人のバトルロイヤルのシミュレーター（tools/sim/）の結果。中忍頭の総当たり（本表）と中忍の総当たり、一要素ずつの比較、奥義の種類と奥義開発、ルールのスイッチ、仮説の判定、強いビルドとその理由（2026-12-11）
- [戦闘の動き方.md](戦闘の動き方.md)：戦闘中の動き方（プロット・狙う相手・奥義・忍具）を学習させ、勝率が上がった動き方を人の言葉にしたもの（2026-12-11）

## 読んだ記事（本文）
note.com の記事は note の公開 API で本文を取って読んだ。一覧と略号は 強いキャラシの定石.md の「読み方」。ゼクス（斜歯・ハグレ・御斎編）は流し読みした。ほかに本文を取ったが、まだ読んでいないもの：ゼクス（比良坂編）、イクリプス（比良坂）、ねこやなぎ、蒼月、せな汰（古流編）、瀧本（奥義・後編）、にあー（忍法編）。

## 読めなかったページ
- **w.atwiki.jp**（シノビガミ考察 wiki・研究会 wiki）：ホストは許可されたが、Cloudflare の確認画面（JavaScript が要る）が返り、本文が取れなかった。WebFetch はこのホストを名前解決できなかった。主張は【要約】のまま
  - https://w.atwiki.jp/sinobi/pages/17.html （鞍馬）／ /41.html （隠忍）／ /118.html （奥義）／ /48.html （装備忍法）／ /47.html ／ /22.html ／ /36.html ／ /59.html ／ /60.html ／ /115.html ／ /10.html ／ /31.html 、https://w.atwiki.jp/shinobigami/pages/70.html ／ /34.html
- **note.com で 404**：https://note.com/takimotoicloud/n/n8eff12f6ab71 （瀧本「実践値的、シノビガミ戦術指南。」。URL が変わったか削除）
- 許可リストの外（通信を拒否された）：
  - seesaawiki.jp：https://seesaawiki.jp/mymyiaia/d/%A5%B7%A5%CE%A5%D3%A5%AC%A5%DF%B9%D6%BA%C2 （蝸牛卓）
  - gs-seiran.com：https://gs-seiran.com/ninja/beginner.html ／ https://gs-seiran.com/ninja/hirasaka.html ／ https://gs-seiran.com/ninja/school.html
  - trpgsession.com：https://trpgsession.com/player/kizakikaede/comment/kizakikaede_171982947137/
  - diary-iroiro.com：https://diary-iroiro.com/karyoku/
  - monokuronizisousaku.seesaa.net、detail.chiebukuro.yahoo.co.jp
- 試していない：hatenablog（sharp8888・minase・senyakazuya・alantheporty）、no-value.jp
