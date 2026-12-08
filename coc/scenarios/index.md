# クトゥルフ神話TRPG シナリオ索引（全収集分）

作成：2026-12-08　／　もとにしたもの：`_収集報告_*.md`（7本）、`_原文/`、`coc/tools/urls_world.tsv`、`pdfs/coc/`、`分解/github.md`・`分解/公式と各国.md`

> **この索引はネタバレなし**。ひとことは導入（どこで・何を頼まれるか）だけで、真相・犯人・怪物の正体は書いていない。
> 逆に、**収集報告・分解ノート・`_原文/`・PDF 本体はネタバレだらけ**。瀬島君がプレイヤーとして遊ぶつもりのものは開かないこと。

---

## 瀬島君へ：ソロで遊べるおすすめ

新しく作った探索者が1人、Claude が KP、テキストチャットで遊ぶ前提で選んだ。上から順に「すぐ遊べる・短い・ルールを覚えやすい」。

| # | シナリオ | なぜおすすめか | 入手 |
|---|---|---|---|
| 1 | **悪霊の家**（The Haunting） | 公式の入門作。ルールとシナリオが1冊に入っていて、KP がルールを確かめながら回せる。調査・図書館・戦闘・正気度が一通り体験できる | ローカルPDF |
| 2 | **うつせみの待合室** | 最初から1人用に書かれた日本語作品。1〜2時間、会話が中心で、ロストしにくい。初回の肩慣らしに | リポジトリにあり |
| 3 | **Alone Against the Flames**（一人炎に立ち向かう） | 公式の1人用ゲームブック。キャラ作成から遊びながら覚えられる。KP は語り手と判定係にまわる | ローカルPDF |
| 4 | **The Lightless Beacon**（光なき灯台） | 公式の1時間ほどの短編。閉じた舞台で完結する。同行者は KP が NPC として動かす | ローカルPDF |
| 5 | **Shadows of the Old Subway** | 1人用に作られた無料作品。1918年ニューヨーク、建設中の地下鉄。主人公は技師に合わせる | 外部リンクのみ |
| 6 | **Monophobia**（3本収録） | 探索者1人＋KP 専用の短編集。3本つなげると小さなキャンペーンになる（6版なので7版に読み替える） | 外部リンクのみ |
| 7 | **The Blue Drops／Silence on Pekarska Street**（1927年リヴィウ連作） | 1人用の短編。珍しい時代と土地。英語なので KP が日本語で語る | リポジトリにあり |
| 8 | **第七封信**（第七の手紙） | テキストチャットと相性のいい仕掛けがある、1920年代アーカムの下宿屋もの。本来3人用だが NPC が少なく1人でも成立する | リポジトリにあり |
| 9 | **Anamnèse mortelle**（死の既往歴） | 1人用と明記されたフランス語作品。医師か心理学者の探索者を新しく作れば、そのまま遊べる | ローカルPDF |
| 10 | **冒涜の水** | 7版・タイマン・新規推奨の日本の同人作。悪霊の家の次の2本目に | 要ログイン（BOOTH） |

### Claude に KP を頼むには

1. 「CoC で遊びたい。○○（シナリオ名）の KP をして」と言う。決めていなければ「ソロでおすすめを1本選んで」でよい（この表から選ぶ）。
2. 探索者は「新しく作りたい」と言えば、7版のルールで一緒に作る。時代が1920年代のシナリオなら、その時代の職業で作る（白川三魚は現代の人なので、現代ものか、時代に合わせた別の探索者を使う）。
3. **ローカルPDF** のものは、新しいコンテナだと `pdfs/` が空のことがある。そのときは Claude に「PDF を取ってきて」と頼む（`bash coc/tools/fetch_pdfs.sh`、各国語は `--world` つき。環境のネットワーク許可が要る）。
4. **外部リンクのみ・要ログイン** のものは、瀬島君が配布ページから PDF を落として `pdfs/coc/` に置き、「置いたよ」と伝える（`pdfs/` は .gitignore 済みでコミットされない）。BOOTH は無料でも pixiv ID のログインが要る。
5. KP は原文を読んでから始め、瀬島君には真相を見せない。外国語のシナリオも KP が日本語で語る。6版以前の作品は7版に読み替える。
6. 終わるときは「今日はここまで」。進み具合は `coc/campaign/` に記録する。

---

## 凡例

- **人数（ソロ可か）**：◎＝1人用に作られている／○＝少し手直しすれば1人で遊べる（同行 NPC など）／△＝大きく手直しが要る／？＝不明
- **入手状況**：リポジトリにあり（`coc/scenarios/_原文/`）／ローカルPDF（`pdfs/coc/`。gitignore 済みで GitHub には無い）／外部リンクのみ／要ログイン（BOOTH・DriveThruRPG・通販サイトなど）
- **ライセンス**：「私的利用のみ」＝明示ライセンスなし。自分で遊ぶのは可、再配布・コミットは不可。公式無料配布も再配布不可。
- **言語**：日＝日本語、英＝英語、中＝中国語、韓＝韓国語、仏＝フランス語、伊＝イタリア語、独＝ドイツ語、西＝スペイン語、葡＝ポルトガル語、波＝ポーランド語、露＝ロシア語、宇＝ウクライナ語、丁＝デンマーク語、瑞＝スウェーデン語
- **［分解］**：`分解/` に技法のノートがある（KP・自作用。ネタバレあり）。
- **【同作 A】** などの印は、同じシナリオの翻訳版どうし。

---

## 1. 公式シナリオと各国語版（翻訳の重複をまとめた表）

### 【同作 A】The Haunting／悪霊の家（7版クイックスタート収録の定番入門作）

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| The Haunting（悪霊の家）〔CoC7 Quick-Start Rules〕 | 英 | 1920年代ボストン | KP＋1人〜（○） | 1〜2回 | ローカルPDF | `pdfs/coc/CoC7 Quick-Start Rules (EN).pdf`（配布元 https://www.chaosium.com/cthulhu-quickstart/ ）［分解：公式と各国 §1］ | 公式無料・再配布不可 | 噂の絶えない古い家の調査を家主から頼まれる。原典。 |
| 悪霊の家〔新クトゥルフ神話TRPG クイックスタート・ルール〕 | 日 | 1920年代ボストン | KP＋1人〜（○） | 2〜3時間 | ローカルPDF | `pdfs/coc/新クトゥルフ神話TRPG_クイックスタート・ルール.pdf`（配布元 https://product.kadokawa.co.jp/cthulhu/contents/coc_other/entry-183199.html ） | 公式無料・再配布不可 | 上の日本語版。ルール本文つきで、KP の参照用にもなる。 |
| La casa Corbitt（コービット邸）〔Reglas de inicio rápido〕 | 西 | 1920年代ボストン | KP＋1人〜（○） | 1回 | ローカルPDF | `pdfs/coc/世界/es/Reglas de inicio rapido (La casa Corbitt).pdf` | 公式無料（Edge）・再配布不可 | スペイン語版。 |
| Zew Cthulhu 7. edycja – Starter（収録の入門シナリオ） | 波 | 1920年代アメリカ | KP＋1人〜（○） | 2〜3時間 | ローカルPDF | `pdfs/coc/世界/pl/ZC_Starter.pdf` | 公式無料（Black Monk）・再配布不可 | ポーランド語版（中身が悪霊の家であることを分解ノートで確認済み）。 |
| La Casa Infestata（幽霊屋敷） | 伊 | 1920年代ボストン | 少人数（○） | 1回・30頁 | 外部リンクのみ（取得失敗） | https://www.ravendistribution.it/wp-content/uploads/2022/02/La-Casa-Infestata.pdf | 公式無料（Raven）・再配布不可 | イタリア語版。 |
| A Assombração（幽霊屋敷）〔Chamado de Cthulhu – Jogo Rápido〕 | 葡 | 1920年代ボストン | 少人数（○） | 1回 | 要ログイン（New Order の購入手続き、推定） | https://newordereditora.com/tipo-de-produto/jogo-rapido/ | 公式無料（R$0）・再配布不可 | ポルトガル語版。 |
| Привиддя（幽霊）〔Поклик Ктулху. Швидкий старт〕 | 宇 | 1920年代ボストン | KP＋1人〜（○） | 2〜3時間 | 要ログイン（DriveThruRPG。販売店の欄は不明） | https://www.drivethrurpg.com/en/product/454746/poklik-ktulhu-shvidkiy-start | 公式無料・再配布不可 | ウクライナ語版。作成済み探索者4人つき。 |
| 유령의 집（幽霊の家）〔크툴루의 부름 간편 입문 가이드〕 | 韓 | 1920年代アメリカ | KP＋1人〜（○） | 2〜3時間 | 外部リンクのみ（現在も落とせるか不明） | http://cympub.kr/resource | 公式無料（초여명）・再配布不可 | 韓国語版。 |
| La maison hantée〔A la découverte de l'Appel de Cthulhu〕 | 仏 | 1920年代 | 不明（○） | 短編 | 外部リンクのみ（取得失敗） | https://www.tentacules.net/toc/toc_/paru_misc/decouverte_adc.pdf | ファンサイト配布・ライセンス不明 | 旧版の入門ルール冊子に入ったフランス語版。 |

### 【同作 B】Alone Against the Flames／一人炎に立ち向かう（公式の1人用ゲームブック）

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| Alone Against the Flames（一人炎に立ち向かう） | 英 | 1920年代ニューイングランド | 1人・KP 不要（◎） | 1〜2回 | ローカルPDF | `pdfs/coc/Alone Against the Flames.pdf`（配布元 https://chaosium.itch.io/alone-against-the-flames ）［分解：公式と各国 §2］ | 公式無料・再配布不可 | バスで立ち寄った山あいの村で、祭りの夜に巻き込まれていく。 |
| 一人炎に立ち向かう | 日 | 同上 | 1人・KP 不要（◎） | 1〜2回 | 外部リンクのみ（公式アプリ内） | 公式アプリ「クトゥルフ神話TRPG ルールブックPLUS」 https://product.kadokawa.co.jp/cthulhu/app/ | 公式無料・再配布不可 | 日本語版。無料の「クイックスタート・ルールパック」に収録。 |
| Sozinho Contra as Chamas（炎にひとり立ち向かう） | 葡 | 同上 | 1人（◎） | 1〜2回 | 要ログイン（New Order、推定） | https://newordereditora.com/categoria-produto/rpg/chamado-de-cthulhu/ | 公式無料（R$0）・再配布不可 | ポルトガル語版。 |

### 【同作 C】The Lightless Beacon／光なき灯台（Greg Stafford Day 用の短編）

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| The Lightless Beacon（光なき灯台） | 英 | 1920年代、マサチューセッツ沖の島 | 事前作成キャラ4人（○：残りを NPC に） | 約1時間 | ローカルPDF（ハンドアウトも） | `pdfs/coc/The Lightless Beacon.pdf`、`pdfs/coc/The Lightless Beacon handouts.pdf`［分解：公式と各国 §3］ | 公式無料・再配布不可 | 嵐の夜、灯台の灯が突然消え、船が島に取り残される。 |
| El faro sin luz（光なき灯台） | 西 | 同上 | 同上（○） | 1回 | ローカルPDF | `pdfs/coc/世界/es/El faro sin luz.pdf` | 公式無料（Edge）・再配布不可 | スペイン語版。 |
| Il Faro Senza Luce（光なき灯台） | 伊 | 同上 | 4人（2〜6人の助言あり）（○） | 約2時間・44頁 | 外部リンクのみ | https://www.ravendistribution.it/il-richiamo-di-cthulhu-avventura-introduttiva-il-faro-senza-luce/ | 公式無料（Raven）・再配布不可 | イタリア語版。 |
| Um Farol na Escuridão（闇の中の灯台） | 葡 | 同上 | 4人（○） | 約1時間 | 要ログイン（New Order、推定） | https://newordereditora.com/loja/rpg/chamado-de-cthulhu/um-farol-na-escuridao-chamado-de-cthulhu-7a-edicao/ | 公式無料（R$0）・再配布不可 | ポルトガル語版。 |
| Mroczna Latarnia（暗い灯台） | 波 | 同上 | 4人（○） | 約1時間 | 要ログイン（DriveThruRPG、価格未確認） | https://www.drivethrurpg.com/en/product/291179/zew-cthulhu-7ed-mroczna-latarnia | 公式・無料か未確認 | ポーランド語版。 |

※ ポーランド語の **Miłość ci wszystko wybaczy?**（§10）は、英語の *Does Love Forgive?* と同じ企画の可能性がある（未確認）。

---

## 2. 日本語（公式・同人。Web で見つけたもの）

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| 赤い窓 | 日 | 現代日本 | KP＋1人（◎） | 1〜2時間 | 外部リンクのみ（公式アプリ内） | 公式アプリ「ルールブックPLUS」／記事 https://dengekionline.com/article/202509/52795 | 公式無料・規約不明 | 2人だけで遊ぶために作られた、難易度低めの公式短編。 |
| 七伏、七夕、七変化 Wonder of sevens | 日 | 現代日本（架空の七伏市） | 1人・KP 不要（◎） | 1〜2時間 | 外部リンクのみ（公式アプリ内。期間限定の可能性） | 記事 https://dengekionline.com/article/202404/3504 | 公式無料・規約不明 | 架空の街を舞台にした、ひとり用の短編。 |
| コーヒー一杯分の恐怖 | 日 | 不明 | 2〜4人（？） | 30分〜1時間 | 要ログイン（BOOTH。現在も無料か未確認） | https://booth.pm/ja/items/5649642 | 公式・規約不明 | 一杯のコーヒーを飲み終えるくらいで遊べる超短編。 |
| もっと食べたい（7版版） | 日 | 不明 | 不明（？） | 不明 | 外部リンクのみ（公式アプリ内） | 素材ページ https://booth.pm/ja/items/5657728 | 公式無料・規約不明 | 6版収録作の7版版。概要未確認。 |
| 冒涜の水 | 日 | 不明 | 1人タイマン（◎） | ボイセ1〜3時間 | 要ログイン（BOOTH） | https://booth.pm/ja/items/4222889 | 規約不明 | 新規推奨・初心者 KP 向けの短い7版タイマン。 |
| 目眩に煙火 | 日 | 不明 | 1人＋KPC（◎） | ボイセ2〜3時間 | 要ログイン（BOOTH） | https://booth.pm/ja/items/6243081 | 規約不明（同梱 readme を確認） | 相棒とひと晩を乗り切るバディもの（6版）。 |
| CASE:PAIN | 日 | 不明 | タイマン（◎） | ボイセ2〜3時間 | 要ログイン（BOOTH） | https://booth.pm/ja/items/8125537 | 規約不明 | 部屋データつきで準備が軽い6版タイマン。新規可。 |
| 誰がための物語（PDF版） | 日 | 不明 | 1人＋KPC（◎） | ボイセ1.5〜3時間 | 要ログイン（BOOTH） | https://booth.pm/ja/items/2918694 | 規約不明 | 戦闘を含む、KPC と二人で挑む短い物語（6/7版）。 |
| 隣人はランプ頭 | 日 | 不明 | ソロ（◎） | 1.5〜2時間 | 要ログイン（BOOTH） | https://hagumi-hakumai.booth.pm/items/2135940 | 規約不明 | 頭がランプの「お隣さん」と出会う、短いクローズド（6版）。 |
| 空に沈むシータス | 日 | 現代日本 | 1人＋KPC（◎） | テキセ3〜4時間 | 要ログイン（BOOTH） | https://booth.pm/ja/items/3457335 | 規約不明 | 星空を歩いて異空間からの脱出を目指す（6版）。 |
| 黄昏の君に | 日 | 不明 | タイマン（◎） | テキセ3時間〜 | 要ログイン（BOOTH） | https://booth.pm/ja/items/1799661 | 規約不明 | 概要未確認。 |
| Waltwo | 日 | 不明 | タイマン（◎） | 不明 | 要ログイン（BOOTH） | https://booth.pm/ja/items/8090555 | 規約不明 | KPC からワルツの練習を頼まれる、ハートフルなタイマン。 |
| 呼吸だけでは、 | 日 | 不明（ドイツ旅行） | 2PL、タイマン可（○） | ボイセ6〜8時間 | 要ログイン（BOOTH） | https://booth.pm/ja/items/3113084 | 規約不明 | 旅先で物語に巻き込まれる長編。ロスト率が高い。 |
| 村ホラーRTA | 日 | 不明 | 1人専用（◎） | 〜3時間 | 外部リンクのみ（配布元不明） | 掲載 https://rpg.ne.jp/scenarios/ | 規約不明 | 村ホラーを駆け抜ける系と思われる（6版）。 |
| 死にたがり電車 | 日 | 不明 | 1人〜（○） | 〜3時間 | 外部リンクのみ（配布元不明） | 掲載 https://rpg.ne.jp/scenarios/ | 規約不明 | 電車が舞台の短編（重いテーマの可能性）。 |
| キャンディ・レイン | 日 | 不明 | 1人（○） | ボイセ1〜3時間 | 外部リンクのみ（配布元不明） | 掲載 https://rpg.ne.jp/scenarios/beginner/ | 規約不明 | 白い部屋で目覚め、顔見知りの青年と出口を探す。 |
| ぎこちない同居 | 日 | 不明 | 1人専用（◎） | 10時間以上 | 外部リンクのみ（配布元不明） | 掲載 https://rpg.ne.jp/scenarios/ | 規約不明 | 長編タイマン。概要未確認。 |
| Viatge de l'anima | 日 | 不明 | タイマン（◎） | 約3時間 | 外部リンクのみ（TALTO） | https://talto.cc/projects/PKO77_shZ3OhiC2VvL_6H | 規約不明 | 概要未確認。 |
| 黒い部屋 | 日 | 不明 | 1人・KPレス版あり（○） | 30分〜1時間 | 要ログイン（BOOTH／pixiv） | https://127way.booth.pm/items/4691309 | 規約不明 | 真っ黒な部屋から始まる、新規限定の容赦ないソロ。 |
| 誘う凪の覆水（本文無料） | 日 | 不明 | 1人＋KPC（◎） | 不明 | 要ログイン（BOOTH） | https://booth.pm/ja/items/7192890 | 規約不明 | セミクローズドの一本道。継続推奨。 |
| 織陽に舞う灯火 | 日 | 不明 | 2PL、タイマン可（○） | 不明 | 要ログイン（BOOTH） | https://booth.pm/ja/items/5839280 | 規約不明 | 概要未確認（6版）。 |
| 觳觫たる月夜の蟹（本編無料） | 日 | 不明（港町の旅館） | 1人〜・KPレス可（○） | 不明 | 要ログイン（BOOTH） | https://booth.pm/ja/items/5979217 | 規約不明 | 温泉旅館でくつろぐ SAN 回復回。初回には不向き。 |
| ブルーベルの森〔memento mori〕 | 日 | 不明 | タイマン（◎） | 不明 | 要ログイン（BOOTH） | https://usalingo.booth.pm/items/800865 | 規約不明 | 心に傷を抱えた探索者のための、やさしめのタイマン。 |
| 匣夢の少女（無料版） | 日 | 不明 | 2〜3人（△） | ボイセ6〜8時間 | 要ログイン（BOOTH） | https://booth.pm/ja/items/3206756 | 規約不明 | 7版の長編。1人なら調整が要る。 |
| 雪懇（せつねんごろ） | 日 | 不明 | PC1＋KPC1（◎） | 不明 | 外部リンクのみ（配布元不明） | 紹介 https://sazano123.com/trpg/44997.html | 規約不明 | 探索者と KPC が初めて出会う、初対面限定のタイマン。 |
| 咲いて、誇って、海へ散る。 | 日 | 不明 | ソロ／タイマン（○） | ボイセ約1時間 | 外部リンクのみ（配布元不明） | 紹介 https://sazano123.com/%E3%82%B2%E3%83%BC%E3%83%A0%E3%82%A4%E3%83%B3%E3%82%B9%E3%83%88/35537.html | 規約不明 | 短時間で遊べる無料作。 |
| My little Halloween（本文無料） | 日 | 不明 | 1人（○） | 不明 | 外部リンクのみ（配布元不明） | 紹介 https://sazano123.com/trpg/44997.html | 規約不明 | ハロウィンが題材の1人用。 |
| 探索者、モテ期襲来（本文無料） | 日 | 不明 | 1人（○） | ボイセ約2時間 | 外部リンクのみ（配布元不明） | 紹介 https://sazano123.com/trpg/44997.html | 規約不明 | 探索者に突然モテ期が来る話。 |
| 寥々と、まもなく（無料版） | 日 | 不明 | ソロ・KPレス可（○） | 約30分 | 外部リンクのみ（配布元不明） | 紹介 https://sazano123.com/trpg/44997.html | 規約不明 | 静かな SAN 回復シナリオ。初回には不向き。 |

※ 価格が確かめられなかった候補（ようこそ、名もなき人間よ／飛び立て探索者！ など）は `_収集報告_web.md` §2 の末尾。

---

## 3. GitHub（再配布できるライセンスのもの。本文はリポジトリにあり）

場所はすべて `coc/scenarios/_原文/` から。［分解］の番号は `分解/github.md` の節。

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| うつせみの待合室 | 日 | 現代日本、市立病院 | 1人（◎） | 1〜2時間 | リポジトリにあり | `emstoo/trpg-scenario-auto-tester/scenarios/sample_1.md`［分解 §14］ | MIT | 亡くなった元同僚の遺品を引き取りに病院へ行く、静かな怪談。 |
| 山番の鈴 | 日 | 現代日本、雪深い廃村 | 3人（○） | 2〜3時間 | リポジトリにあり | `emstoo/trpg-scenario-auto-tester/scenarios/sample_2.md`［分解 §15］ | MIT | 雪で下山できなくなった夜、山の奥から鈴の音がする。 |
| 第七封信（第七の手紙） | 中 | 1920年代アーカム | 3人（2〜5）（○） | 約2時間 | リポジトリにあり | `FalconKu/coc-seventh-letter/`［分解 §1］ | CC BY-NC 4.0 | 亡くなった下宿人に届いていた手紙の束を調べる、下宿屋もの。 |
| 最后一记钟声（最後の鐘） | 中 | 1920年代、アーカム北方の町 | 3人（2〜5）（○） | 約2時間 | リポジトリにあり | `FalconKu/coc-last-bell/`［分解 §2］ | CC BY-NC 4.0 | 15年止まっていた鐘楼が鳴りはじめ、探索者の家族も巻き込まれる。 |
| 潮汐合唱（潮の合唱） | 中 | 1900年ごろ、マサチューセッツ北岸の漁村 | 3人（2〜5）（○） | 約2時間 | リポジトリにあり | `FalconKu/coc-tidebound-choir/`［分解 §3］ | CC BY-NC 4.0 | 捜索を頼まれた人を追って、普通に見える漁村へ。 |
| 大衮：深潮之下（ダゴン：深い潮の下）＋資料集 | 中 | 1918年、サンフランシスコと太平洋 | 3人（2〜5）（○） | 約3時間 | リポジトリにあり | `FalconKu/coc-dagon/`、資料集 `FalconKu/coc-dagon-shoal/`［分解 §4］ | CC BY-SA 4.0 | 救助された航海士が残した手記を追う、街と航海の調査。 |
| 潮汐房间的安魂曲（潮汐館のレクイエム） | 中 | 1925年、アーカム北郊 | 1人（◎） | 中編 | リポジトリにあり | `lumingye/yetan/mods/tidehouse-requiem.json`［分解 §5］ | CC BY-NC 4.0 | 晩餐会の夜の密室の死から始まる、期限つきの推理もの。 |
| 暗夜呢喃（闇夜のささやき） | 中 | 1928年、アーカムと海岸 | 1人（◎） | 4章 | リポジトリにあり | `lumingye/yetan/mods/night-whisper.json`［分解 §6］ | CC BY-NC 4.0 | 失踪した大学教授の残したノートを手がかりに海岸へ。 |
| 雾港夜行（霧の港の夜） | 中 | 1932年、ニューイングランドの漁港 | 1人（◎） | 1〜2時間 | リポジトリにあり | `akiliu38843-home/cocgal/src/scenarios/foggy-port.json`［分解 §7］ | MIT | 霧で最終バスが止まり、地図にない港町で一夜を過ごす。 |
| 失踪的馆长（消えた館長） | 中 | 1928年、ニューイングランドの廃図書館 | 1人（◎） | 約1時間 | リポジトリにあり | `akiliu38843-home/cocgal/src/scenarios/library-demo.json`［分解 §8］ | MIT | 来館したまま出てこない館長を探しに行く、練習向けの小品。 |
| The Blue Drops（青い滴） | 英 | 1927年リヴィウ | 1人・作成済みキャラつき（◎） | 短編 | リポジトリにあり | `xgrsai/gm-assistant/data/sft/coc7e/scenarios/train-pharmacy/scenario.yaml`［分解 §9–13］ | MIT | 薬局の水薬をめぐる不審な死を調べる。 |
| The Lamplighter's Count（点灯夫の勘定） | 英 | 1927年リヴィウ | 1人（◎） | 短編 | リポジトリにあり | `xgrsai/gm-assistant/data/sft/coc7e/scenarios/train-observatory/scenario.yaml`［分解 §9–13］ | MIT | 天文台の変光星の観測記録をめぐる短編。 |
| Silence on Pekarska Street（ペカルスカ通りの静けさ） | 英 | 1927年リヴィウ | 1人（◎） | 短編 | リポジトリにあり | `xgrsai/gm-assistant/data/scenarios/demo-haunt/scenario.yaml`［分解 §9–13］ | MIT | 消えた解剖学教授の家で、夜ごと物音がする。 |
| The Last Typeset（最後の組版） | 英 | 1927年リヴィウ | 1人（◎） | 短編 | リポジトリにあり | `xgrsai/gm-assistant/data/sft/coc7e/scenarios/train-printing-house/scenario.yaml`［分解 §9–13］ | MIT | 印刷所に持ち込まれた奇妙な注文を追う。 |
| The Night Shunter（夜の入換機関車） | 英 | 1927年リヴィウ | 1人（◎） | 短編 | リポジトリにあり | `xgrsai/gm-assistant/data/sft/coc7e/scenarios/train-railway-yard/scenario.yaml`［分解 §9–13］ | MIT | 操車場で起きた事件を追う、犯罪ものに近い一本。 |
| 洋馆之夜（洋館の夜） | 中 | 1925年、アーカム郊外 | 1〜4人（○） | 短編（3場面） | リポジトリにあり | `AkarisRotile/ai-trpg-engine/data/modules/demo_洋馆之夜/`［分解 §16］ | MIT | 外から鎖で施錠された空き家に、灯りがともっている。 |
| 山间怪屋（境界の家） | 中 | 1920年代、ウェールズ国境 | 2〜3人（○） | 2〜3時間 | リポジトリにあり | `sablea/coc-keeper-skill/templates/scenario_house_on_the_borderland.md`［分解 §17］ | MIT | 老人が借りた家に、毎晩決まった時刻に人影が現れる。 |
| 沙漠驿站（砂漠の駅舎） | 中 | 1925年、アリゾナ | 1〜2人（◎） | 30〜45分 | リポジトリにあり | `sablea/coc-keeper-skill/templates/scenario_solo_crypt.md`［分解 §18］ | MIT | 砂嵐を避けて入った廃駅舎での、ウォームアップ向けの一夜。 |
| 末班地铁（終電） | 中 | 2024年、上海 | 3〜5人（△） | 3〜4時間 | リポジトリにあり | `anamaxlec/COC-Scenario-Skill/examples/example_cn.md`［分解 §19］ | MIT | 終電が駅と駅の間の、ありえない駅に停まる。 |
| Taken Before the Flood（洪水の前に） | 英 | 1920年代、テキサスの保養地 | 複数（△） | 1〜3回 | リポジトリにあり | `shazzner/openCthulhuAdventures/flood/flood.org`［分解 §20］ | CC BY-NC-SA 3.0 | 雨が降りやまない保養地のホテルで、盗まれた書物を追う。 |
| Dead Letters（死者の手紙） | 英 | 1920年代 | 複数（○） | 1回 | リポジトリにあり | `shazzner/openCthulhuAdventures/dead-letters/letters.org`［分解 §21］ | CC BY-NC-SA 3.0 | 保険会社の依頼で二人の死を調べる調査劇（下書き段階）。 |
| The Skin Crawls!（皮膚が這う） | 英 | 1920年代、サンアントニオ | 不明（？） | 1ページのメモ | リポジトリにあり | `shazzner/openCthulhuAdventures/skincrawl/skincrawl.org`［分解 §22］ | CC BY-NC-SA 3.0 | 町で広がる奇病をめぐるアイデアメモ。 |
| The Darkened Pier ほか（暗い桟橋） | 英 | 1923年、キングスポート | 複数（△） | 3〜4回 | リポジトリにあり | `AntTheLimey/gm-apprentice/tests/benchmark-campaign/`［分解 §23］ | CC BY-SA 4.0 | 桟橋の近くで失踪が続く港町の小キャンペーン（骨組み）。 |
| Alcatraz（アルカトラズ） | 英 | 1968年、閉鎖後のアルカトラズ島 | 3〜4人（△） | 1回 | リポジトリにあり | `dave-f/alcatraz-rpg/`（.tex）［分解 §24］ | MIT | 元囚人の証言をきっかけに、無人の島へ潜入する（BRP）。 |
| Red Tide Rising（赤潮の到来） | 英 | 年代不明、北アフリカ | 4人・作成済みキャラ（△） | 長編 | リポジトリにあり | `evan-erdos/trail-of-cthulhu/`［分解 §25］ | MIT | 眠れなくなった村人たちを診に、調査隊が北アフリカの村へ（Trail of Cthulhu）。 |

※ ライセンスがないため保存しなかったリポジトリ（Der-Sehende-Stein、cthulhu-investigator など）は `_収集報告_github.md` §3。

---

## 4. 英語（Web：Chaosium 公式・Miskatonic Repository・itch.io ほか）

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| Dead Boarder（死んだ下宿人） | 英 | 1931年、プロヴィデンス | 複数・作成済みキャラ6人（△） | 1〜2時間 | ローカルPDF | `pdfs/coc/Dead Boarder.pdf`［分解：公式と各国 §4］ | 公式無料・再配布不可 | 下宿屋の一室に、それぞれの理由で入りたい人々が集まる。 |
| Care Forgot（忘れられた世話） | 英 | 1920年代の都市 | 1人用、最大5人（◎） | 短編・5頁 | 要ログイン（DriveThruRPG） | https://rlyehreviews.blogspot.com/2022/04/miskatonic-monday-118-care-forgot.html（書評。本体は DTRPG） | Miskatonic Repository（再配布不可） | 記憶を失った主人公が、自分に何が起きたのかをたどる。 |
| The Mad Priest（狂った司祭） | 英 | 古代ローマ（Invictus） | 1人＋KP（◎） | 短編・10頁 | 要ログイン（DriveThruRPG） | https://www.chaosium.com/blogmiskatonic-monday-more-scenarios-for-cthulhu-dark-ages-plus-new-releases/ | MR（再配布不可） | 盗まれた大切な羊皮紙を取り戻す依頼。 |
| Refractions of Glasston（グラストンの屈折） | 英 | 1920年代、インディアナの町 | 作成済み7人（△） | 1〜2回・46頁 | 要ログイン（DriveThruRPG） | https://www.drivethrurpg.com/product/297601/Refractions-of-Glasston | MR（再配布不可） | ガラス工場が急に景気を取り戻した町（成人向け描写あり）。 |
| Gold Fever（黄金熱） | 英 | 1920年代スウェーデン | 不明（？） | 29頁 | 要ログイン（DriveThruRPG） | https://rlyehreviews.blogspot.com/2022/10/miskatonic-monday-136-gold-fever.html | MR（再配布不可） | スウェーデンの大会で銀賞を取った作品。 |
| At One With Nature（自然とひとつに） | 英 | 1920年代スコットランド | 2〜3人（○） | 1回・26頁 | 要ログイン（DriveThruRPG） | https://geeknative.com/133764/free-to-download-at-one-with-nature-a-1920s-call-of-cthulhu-horror | MR（再配布不可） | 行方不明者を追ってスコットランドの城へ。会話とジレンマが中心。 |
| The Miskatonic Five（ミスカトニックの5人） | 英 | 現代、米国中西部 | 2〜4人（△） | 1回 | 要ログイン（DriveThruRPG） | Chaosium ブログ Miskatonic Monday（2021年8月） | MR（再配布不可） | ありふれた刑事事件として始まる。 |
| Operation Foxglove（フォックスグローブ作戦） | 英 | 第二次大戦 | 複数（△） | 1回 | 要ログイン（DriveThruRPG） | https://rlyehreviews.blogspot.com/2022/04/miskatonic-monday-109-operation-foxglove.html | MR（再配布不可） | 特殊作戦部隊が民話の怪異とナチスに挟まれる。 |
| Storm From A Teacup（茶碗の嵐） | 英 | 禁酒法時代 | 不明（？） | 1回 | 要ログイン（DriveThruRPG） | https://rlyehreviews.blogspot.com/2021/08/miskatonic-monday-76-storm-from-teacup.html | MR（再配布不可） | 飲むと幻覚を見るという謎のお茶を調べる。 |
| A Shrieking Violet（叫ぶすみれ） | 英 | 1920年代シカゴ | 不明（？） | 19頁 | 要ログイン（DriveThruRPG） | https://rlyehreviews.blogspot.com/2021/08/miskatonic-monday-82-shrieking-violet.html | MR（再配布不可） | ジャズエイジのシカゴの事件。 |
| Alpaca in the Sheep Field（羊の牧場のアルパカ） | 英 | 不明 | 不明（？） | 19頁 | 要ログイン（DriveThruRPG） | DriveThruRPG（Miskatonic Monday 掲載） | MR（再配布不可） | 概要未確認。 |
| Bored Stiffs（退屈な死体たち） | 英 | 不明 | 不明（？） | 43頁 | 要ログイン（DriveThruRPG） | DriveThruRPG（Miskatonic Monday 掲載） | MR（再配布不可） | 概要未確認。 |
| Operation Midnight Sun（白夜作戦） | 英 | 不明 | 不明（？） | 27頁 | 要ログイン（DriveThruRPG） | DriveThruRPG（Miskatonic Monday 掲載） | MR（再配布不可） | 概要未確認。 |
| Return to the Monolith（モノリスへの帰還） | 英 | 現代ハンガリー | 不明（？） | 短編 | 要ログイン（DriveThruRPG） | https://chaosium.com/blogmiskatonic-monday-three-new-paywhatyouwant-titles | MR（再配布不可） | 古典「People of the Monolith」の現代版の続編。 |
| The Drooler in the Dark（闇の涎垂らし） | 英 | 不明 | 不明（？） | 5頁 | 要ログイン（DriveThruRPG） | 同上 | MR（再配布不可） | ごく短いホラー短編。概要未確認。 |
| The Knife（ナイフ） | 英 | 不明 | 不明（？） | 6頁 | 要ログイン（DriveThruRPG） | 同上 | MR（再配布不可） | 概要未確認。 |
| The Mask of the Black Sun（黒い太陽の仮面） | 英 | 不明 | 不明（？） | 12頁 | 要ログイン（DriveThruRPG） | https://www.chaosium.com/blogmiskatonic-monday-92-go-alone-against-nyarlathotep/ | MR（再配布不可） | 町一番の富豪から、盗まれた仮面を取り戻す依頼。 |
| Church of Chiropteran Wisdom（蝙蝠の知恵の教会） | 英 | 不明 | 不明（？） | 不明 | 要ログイン（DriveThruRPG） | http://rlyehreviews.blogspot.com/2020/03/miskatonic-monday-35-church-of.html | MR（再配布不可） | 書評の評価は低め。 |
| Temple of the Crawling Chaos（這い寄る混沌の神殿） | 英 | 不明 | 不明（？） | 不明 | 要ログイン（DriveThruRPG） | https://rlyehreviews.blogspot.com/2024/11/miskatonic-monday-309-temple-of.html | MR（再配布不可） | 書評は「作り込み不足」。おすすめしない。 |
| Monophobia（孤独恐怖症）：Vengeance From Beyond／Of Grave Concern／Robinson Gruesome | 英 | 1920年代ほか | 探索者1人＋KP 専用（◎） | 3本×2〜4時間 | 外部リンクのみ | https://unboundbook.org/wp-content/uploads/2025/05/Monophobia-–-Version-1.1-September-2010.pdf | 無料配布（6版） | 一人きりの探索者のための3本の短編集。1本目は本泥棒を追う依頼。 |
| Shadows of the Old Subway（古い地下鉄の影） | 英 | 1918年ニューヨーク | ソロ（◎） | 1回・31頁 | 外部リンクのみ | https://1shotadventures.com/wp-content/uploads/2023/12/Shadows-of-the-Old-Subway-Solo-CoC.pdf | 無料配布 | 建設中の地下鉄の不審な電気火災を、技師がひとりで調べる。 |
| Thrusher Manor（スラッシャー邸） | 英 | 不明 | 不明（？） | 1回 | 外部リンクのみ | https://1shotadventures.com/1shot-adventures-call-of-cthulhu/ | 無料配布 | 概要未確認。 |
| Canyon of the Snow Cairns（雪の石塚の峡谷） | 英 | 3万年前の氷河期ヨーロッパ | 不明（？） | 1回 | 外部リンクのみ | 同上 | 無料配布 | 幽霊の出る森へ仲間を救いに行く、文明以前の話。 |
| The Uncanny Curse of Sekhmet（セクメトの奇怪な呪い） | 英 | 1930年代、イタリア→エジプト | 不明（△） | 1回 | 外部リンクのみ | 同上 | 無料配布 | 埋もれていた秘密を追うパルプ冒険。 |
| The Lost Jewels of Éire（エールの失われた宝石） | 英 | 不明 | 不明（？） | 1回 | 外部リンクのみ | 同上 | 無料配布 | パルプの人気作。概要未確認。 |
| Feast of Odoacer（オドアケルの宴） | 英 | 古代末期（Invictus） | 不明（？） | 1回 | 外部リンクのみ | https://1shotadventures.com/wp-content/uploads/2020/05/Feast-of-Odoacer_CoC.pdf | 無料配布 | 正気を失った修道士をめぐる話。 |
| Lands of the Dark Wicche（暗い魔女の地） | 英 | 中世（Dark Ages） | 不明（？） | 1回 | 外部リンクのみ | https://1shotadventures.com/1shot-adventures-call-of-cthulhu/ | 無料配布 | 概要未確認。 |
| Water Damage（水害） | 英 | 不明（アパート） | 不明（○） | 90分以内・1頁 | 外部リンクのみ | https://jonahwhite7.itch.io/water-damage | 無料／PWYW | 幽霊の出るアパートの住人から急ぎの手紙が届く。 |
| Clue of Cthulhu（クトゥルフの手がかり） | 英 | 1920年代カリフォルニア | 2〜5人（△） | 1〜3時間 | 外部リンクのみ | https://bone-mouse.itch.io/clue-of-cthulhu | PWYW | 推理ボードゲームのパロディ。主催者が晩餐会に現れない。 |
| The Chickens of Dolian Farm（ドリアン農場の鶏） | 英 | 1920年代アメリカ | 不明（？） | 短編 | 外部リンクのみ | https://cratmang.itch.io/coc-the-chickens-of-dolian-farm | PWYW | 頭が爬虫類の鶏と殺された農場主。ユーモア調査もの。 |
| Watchful Eye（見張る目） | 英 | 不明 | 不明（△） | 未完の原稿 | 外部リンクのみ | https://gemfish.itch.io/watchful-eye | 無料／PWYW | 1980年代に書かれて未完に終わった原稿。資料として。 |
| Last Things Last〔Delta Green: Need to Know〕 | 英 | 現代アメリカ | 複数・作成済みキャラ（○） | 1回 | 外部リンクのみ | https://www.delta-green.com/start-here/ | 無料／PWYW（Delta Green） | 亡くなった元工作員が危険なものを遺していないか確かめに行く。 |

※ 1対1向けだが価格を確かめられなかったもの（The Drop、Of Them、Feed the Many など）は `_収集報告_英語web.md` 末尾。

---

## 5. フランス語（L'Appel de Cthulhu）

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| Anamnèse mortelle（死の既往歴） | 仏 | 1917年、ランス | 1人用（◎） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/Anamnese mortelle (solo).pdf`［分解：公式と各国 §5］ | 私的利用のみ | 前線近くの仮設病院に呼ばれた医師が、兵士たちの事件を調べる。 |
| La divagation de l'Endurance（エンデュアランス号の迷走） | 仏 | 1922年、南ジョージア島 | 複数（○） | 1回・27頁 | ローカルPDF | `pdfs/coc/世界/fr/La divagation de l'Endurance.pdf`［§13］ | 私的利用のみ | 南極の捕鯨基地で、探検船の「本当にあったこと」を調べる入門作。 |
| Le dingue et la sale bête（狂人と汚い獣） | 仏 | 1920年代 | 複数（○） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/Le dingue et la sale bete.pdf`［§10］ | 私的利用のみ | 知人が突然正気を失った理由を探る、初心者向け。 |
| Exuviae（脱け殻） | 仏 | 1920年代、メキシコの鉱山町 | 複数（△） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/Exuviae.pdf`［§11］ | 私的利用のみ | 富豪の依頼で鉱山町へ。着いたとたんに事件の只中に。 |
| Isolation（孤立） | 仏 | 1934年、村 | 複数（△） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/Isolation.pdf`［§9］ | 私的利用のみ | 追われる身の者たちが村にたどり着く。 |
| L'Appel d'Hawkwood（ホークウッドの呼び声） | 仏 | 1922年、英国の寄宿学校 | 作成済み4人（△） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/L'Appel d'Hawkwood.pdf`［§6］ | 私的利用のみ | 名門寄宿学校のラグビー部。図書館から始まる冬の事件。 |
| Le Carrefour du Diable（悪魔の十字路） | 仏 | 現代、夜のスーパー | 少人数（○） | 短編 | ローカルPDF | `pdfs/coc/世界/fr/Le Carrefour du Diable.pdf`［§8］ | 私的利用のみ | 深夜の棚卸し中の無人スーパー。致死率高め（Cthulhu Dark 用）。 |
| Au Manoir McRotten（マクロッテン館にて） | 仏 | 1925年、スコットランド | 複数（△） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/Au Manoir McRotten.pdf`［§14］ | 私的利用のみ | 死の床の当主が一族を館に呼び集める。 |
| Poker Menteur（ブラフ・ポーカー） | 仏 | 1970年代、ロンドン | 複数（△） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/Poker.pdf`［§12］ | 私的利用のみ | 70年代ロンドンの下町の暗い一夜（Kult と両対応）。 |
| Les noces de Sant Morvan（サン・モルヴァンの婚礼） | 仏 | 1934年、ブルターニュ | 複数（○） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/Les noces de Sant Morvan.pdf`［§15］ | 私的利用のみ | 消息を絶った仲間を探しに、婚礼を控えた山奥の村へ（Cthulhu Hack 用）。 |
| Crying Seagull（泣き鴎） | 仏 | 1923年、ニューヨーク | 不明（？） | 1回 | ローカルPDF | `pdfs/coc/世界/fr/Crying Seagull.pdf`［§7］ | 私的利用のみ | 建設中の摩天楼をめぐる都会の事件。 |
| Le recueil des 3 scénarios（2013年コンテスト入賞3本） | 仏 | 1920年代 | 不明（？） | 短編×3 | 外部リンクのみ（取得失敗） | https://www.tentacules.net/toc/toc_/concours/concours2013-paru.pdf | ファンサイト配布・不明 | 仏語ファンサイトのコンテスト入賞作の短編集。 |
| （ラヴクラフト原作の翻案）recit-lesmontagnes | 仏 | 不明 | 不明（？） | 不明 | 外部リンクのみ（取得失敗） | https://www.tentacules.net/toc/toc_/paru_misc/recit-lesmontagnes-zecky.pdf | ファンサイト配布・不明 | ラヴクラフトの小説をもとにした探検もの。 |
| La Momie（ミイラ） | 仏 | 1920年代エジプト | 複数（△） | 不明 | 外部リンクのみ | http://scriiipt.com/wp-content/uploads/downloads/2017/10/La-Momie-le-scenar-du-film-1-6.pdf | 非公式アマチュア作・条件不明 | 映画『ハムナプトラ』風の明るい冒険（7版）。 |

---

## 6. イタリア語（Il Richiamo di Cthulhu）

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| I Sigilli dell'Incubo（悪夢の封印） | 伊 | 不明 | 不明（？） | 不明 | 外部リンクのみ | https://mattporopat.itch.io/i-sigilli-dellincubo | 無料 DL・不明 | 作者自身が公開した古い CoC シナリオ。 |
| Il Bosco dai Mille Cuccioli（千の仔の森） | 伊 | 1944〜45年、ドイツ | 5人・作成済み（△） | 3〜4時間 | 外部リンクのみ | https://www.lorenzomanara.it/wp-content/uploads/2019/02/Il-Bosco-dai-Mille-Cuccioli.pdf | 無料・不明 | 夜間降下した空挺兵たちの戦場ホラー。致死率高。 |
| L'Isola Sanguinante（血を流す島） | 伊 | 1763年、太平洋の島 | 5人（△） | 1回 | 外部リンクのみ（メール登録の可能性） | https://lorenzomanara.it/avventura-one-shot-cthulhu-download/ | 無料・不明 | 地図にない島に上陸した者たちの一夜。 |
| La Torre Rossa / The Red Tower（赤い塔） | 伊 | 不明 | 不明（○） | 短編 | 外部リンクのみ | https://luca-negri.itch.io/the-red-tower | 無料／PWYW | 消えた絵と姉妹をめぐる幽霊屋敷もの。 |
| Paura e Raccapriccio all'Hotel Tre Pini（三本松ホテルの恐怖と戦慄） | 伊 | 不明（ホテル） | 複数（○） | 短編 | 外部リンクのみ | https://calameo.itch.io/paura-e-raccapriccio-allhotel-tre-pini | 無料／PWYW（システム非依存） | 怪奇愛好家の文通クラブが、初めて顔を合わせたホテルで。 |
| Il quadro della follia（狂気の絵） | 伊 | 1920年代 | 不明（？） | 不明 | 外部リンクのみ | https://www.fantasymagazine.it/10179/il-quadro-della-follia | 無料・不明 | ある絵をめぐって狂気が広がる。 |
| Lo Spaventapasseri（かかし） | 伊 | 1990年代、ニューハンプシャー | 不明（？） | 不明 | 外部リンクのみ | https://www.gdrzine.com/2010/10/18/lo-spaventapasseri-una-avventura-per-il-richiamo-di-cthulhu-dal-gruppo-chimerae/ | 無料・不明 | 田舎の畑のかかしにまつわる怪異。 |
| Il Pozzo（井戸） | 伊 | 不明 | 不明（？） | 短編 | 要ログイン（goblins.net、可能性） | https://www.goblins.net/download/pozzo-avventura-richiamo-di-cthulhu-call-cthulhu | 無料・不明 | 短い伊語シナリオ。中身未確認。 |

---

## 7. ドイツ語（Cthulhu）

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| Cthulhus Ruf Webedition 01「Bedrohungen aus der Erde」（地中からの脅威）：Felsenbrut／Chaos in Kairo／Schlangen auf dem Nil | 独 | 1920年代エジプト | 不明（？） | 短編×3 | ローカルPDF | `pdfs/coc/世界/de/Cthulhus Ruf Webedition 01.pdf`［分解：公式と各国 §26–28］ | ファンジン無料版 | エジプトの発掘地・カイロの街・ナイルのクルーズ船を舞台にした3本。 |
| Cthulhu-Abenteuerset（クトゥルフ冒険セット） | 独 | 不明 | 最大4人（○） | 不明 | 要ログイン（Pegasus Digital、推定） | https://pegasus.de/Community/Aktionen/Cthulhu-Abenteuerset/ | 公式無料 | 初めての人のための公式お試しセット。 |
| フランクフルトのプロモ・シナリオ（題名不明） | 独 | 1920年代フランクフルト | 不明（？） | 32頁 | 要ログイン（Pegasus Digital、推定） | https://rpggeek.com/rpgitemversion/757526/pdf-version | 公式無料 | ある女性の死と、警察のずさんな捜査に疑問を持つ。 |
| Bibliophobie（書物恐怖症）〔Der Almanach 2023〕 | 独 | 不明 | 不明（？） | 短編 | 要ログイン（Pegasus Digital、推定） | https://news.pegasus.de/eintauchen-in-die-welt-der-rollenspiele/ | 公式（無料か要確認） | 本にまつわる短編。 |
| Cthulhus Ruf Extrablatt 2（号外2）：Der Donaufürst ほか7本 | 独 | 作品ごとに異なる | 不明（？） | 短編×7 | 外部リンクのみ | http://www.cthulhus-ruf.de/downloads/downloads-gratis-abenteuer/ | 無料 | 無料ロールプレイの日のための短編集。 |
| Cthulhus Ruf Extrablatt 3「Der Hügel des Schreckens」（恐怖の丘） | 独 | 不明 | 不明（？） | 短編 | 外部リンクのみ | 同上 | 無料 | ある丘をめぐる短編。 |
| Falsche Freunde（偽りの友） | 独 | 不明 | 不明（？） | 不明 | 外部リンクのみ | 同上 | 無料 | 品切れになった号の掲載作。 |
| papergames.de 旧公式モジュール6冊：Gail 1・2／Dartmoor／Titanic-Inferno／Guernsey／Vietnam 67 | 独 | 冊ごとに異なる | 不明（△） | 各50〜66頁 | 外部リンクのみ（ZIP） | https://www.papergames.de/Cthulhu_Modulbaende.html | 権利者の許可で無料公開 | 90年代ドイツの公式モジュールの復刻。荒野から豪華客船、戦場まで。 |
| Der Preis des Wissens（知識の代価） | 独 | 中世、北トスカーナ | 少人数（○） | 短編 | 外部リンクのみ | https://florik.itch.io/der-preis-des-wissens | 無料（Cthulhu Dark 用） | 知ってはならないことを知ろうとする者の物語。 |
| Begraben!（埋められて！） | 独 | 不明 | 不明（？） | 16頁 | 外部リンクのみ | https://seanchuigoesrlyeh.wordpress.com/szenarien/ | 作者ブログで無料 | 題名どおりの状況から始まる短い恐怖。 |
| Kurzschocker-Sammel-PDF（短編ショッカー集） | 独 | 不明 | 不明（？） | 短編多数 | 外部リンクのみ | 同上 | 作者ブログで無料 | 30分〜1時間で遊べそうな短編を集めた1冊。 |
| Klassiker-Sammelband（旧版名作5本の合本） | 独 | 不明 | 不明（？） | 5本 | 外部リンクのみ | https://jaegers.net/haufenweise-cthulhu-abenteuer/ | 無料 | 3版時代の5本の合本。 |
| Die Brut des Ghouls（グールの子ら） | 独 | 不明 | 不明（？） | 不明 | 外部リンクのみ | https://www.cthulhu-webshop.de/cthulhu_freie_abenteuer.html | 私的利用のみ | 入門向けとして紹介される無料作。 |

---

## 8. スペイン語・ポルトガル語

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| Ecos de Córdoba Oculta（隠されたコルドバのこだま） | 西 | 不明（コルドバ） | 不明（？） | 44頁 | 外部リンクのみ | https://oso-buho.itch.io/ecos-de-cordoba-oculta | 無料（PWYW） | コルドバの街の奥に眠るものを掘り起こす。 |
| El Antiguo Guerrero（古の戦士） | 西 | 1973年、米国 | 2〜4人（△） | 1〜2回 | 外部リンクのみ | https://www.patreon.com/posts/aventura-para-la-60256575?l=es | 無料・不明 | 石油危機に揺れる70年代アメリカの一夜。 |
| Los Habitantes de la Fosa（穴に棲む者たち） | 西 | 不明 | 1人用（最大2人）（◎） | 4〜5時間 | 外部リンクのみ | https://rolcondados.com/j/la-llamada-de-cthulhu/aventuras/ ・ http://www.sinergiaderol.com/aventuras/av-cthulhu.html | 私的利用のみ | 1人のプレイヤーのために書かれた、まっすぐ進む恐怖譚。 |
| Rol con Dados 投稿シナリオ群（La estirpe de la tumba／El Loco／La Puerta Negra ほか18本） | 西 | 不明 | 不明（？） | 不明 | 外部リンクのみ | https://rolcondados.com/j/la-llamada-de-cthulhu/aventuras/ | 投稿作・各作品で確認 | ファン投稿作の棚。個々は未確認。 |
| Olhos Rubros, Longo Rabo（赤い目、長い尻尾） | 葡 | 不明 | 不明（？） | 短編 | 要ログイン（New Order、推定） | https://newordereditora.com/loja/rpg/chamado-de-cthulhu/olhos-rubros-rabo-longo-chamado-de-cthulhu/ | 公式無料（Free RPG Day 2024） | Free RPG Day の配布作。内容未確認。 |

---

## 9. 中国語・韓国語（Web）

※ 中国語の GitHub 作品は §3。中国大陸の公式無料シナリオは見つからなかった。韓国の同人作は Google ドキュメント公開が主流で、規約に「ルールブックなしの KP 禁止」「改変禁止」が多い。

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| 어둠소리（闇の音） | 韓 | 現代 | 1:1タイマン（◎） | 1.5〜3時間 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/1g9iFTJzV6wjj509ZqZ8RzKjbWXXT0z3wtIEKyfYC7zI/export?format=pdf | 規約未確認 | 救いをテーマにした、優しめで短いタイマン。 |
| 판도라의 유리온실（パンドラのガラス温室） | 韓 | 現代 | タイマン（◎） | 1〜2時間 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/19_x7LeA-27H_Ct9sQD0xQgM0ec6weRHHcfKv0S9gdbA/export?format=pdf | 規約未確認 | 閉ざされたガラスの温室で起きる、易しいタイマン。 |
| 그때 나와 함께한 그날을 기억하니?（あの日、僕と一緒にいたあの日を覚えてる？） | 韓 | 現代・都市 | 1:1タイマン（◎） | 2〜3時間 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/1ghLM7LXc3YDmLHl7lHA3kiTeqpDLb3WRD3c-BeSLtZ8/export?format=pdf | ルールブック必須・改変不可・ログ公開はパスワード | KPC との掛け合いが中心の、笑える一本道。 |
| Downfall Hotel（ダウンフォール・ホテル） | 韓 | 現代、リゾートホテル | 1〜3人（○） | 超短編 | 外部リンクのみ（取得失敗。文書 ID は推定） | https://docs.google.com/document/d/1VlzsW-lDUtHB9wN6SAMZ-e5KV9QkH6FLp-O54nFGEak/export?format=pdf | 改変可 | チェックアウトしようとしたホテルで、生き延びる羽目になる。 |
| 술래잡기 중입니다（ただいま鬼ごっこ中です） | 韓 | 現代・都市 | 1:1タイマン（◎） | 4〜6時間 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/1kHkC35z0Nd01liP2XTiZh7EQOEGLjkiHID9efkUhg3k/export?format=pdf | 改変不可 | KPC に買い物に誘われた日から、街に不穏な気配が。 |
| P.S. Good Luck | 韓 | 1920年代アメリカ（推定） | 1人＋KPC（○） | 2〜6時間 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/1ThdijCeaRcMayvKaAwMSAOG7kOhJCFDZDTXT0NQoXc4/export?format=pdf | ルールブック必須・ネタバレ禁止 | 盗まれた「悪魔の天秤」をめぐる、熟練者向けのクローズド。 |
| 탐사자군, 나 같은 건 신경도 안쓸테니까 내버려둬!（探索者くん、どうせ僕のことなんか気にしないんだから放っといてよ！） | 韓 | 現代（推定） | 1:1タイマン（◎） | 不明 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/1-iNO5cUIa5nViMN0SdXKHu-HA8RqSw2SVzA2w_lsC7k/export?format=pdf | ルールブック必須・公開プレイ禁止・改変禁止 | ひねくれた KPC に振り回される、ラノベ調コメディ。 |
| 호명（呼名／Calling） | 韓 | 現代・旅行 | タイマン（○） | テキセ8時間以上 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/1ktQiWldvp-1M0ZI9I0E7fWW3UlGACrssPy1Vi5UOpD0/export?format=pdf | 規約未確認（重い描写の注意書きあり） | KPC と二人旅に出た先で起きる、重めの長編。 |
| 비스트로 : 레치드 에그（ビストロ・レッチド・エッグ） | 韓 | 不明（レストラン） | 1人（○） | 不明 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/1TJVEHBdc4FFKd7C-GbR6Xbyc1szti4GYyuP8lMK3AcM/export?format=pdf | 規約未確認 | 1人用のレストランもの。概要未確認。 |
| 눈을 가리는 자들（目を覆う者たち） | 韓 | 不明 | 不明（？） | 不明 | 外部リンクのみ（取得失敗） | https://docs.google.com/document/d/1MnN-cDCCRLRbzL2e8vvK3om7GQB25s_t4NlzfOz8PoU/export?format=pdf | 改変非推奨（続編と連動） | 独自の「現実認識」ルールが雰囲気を作るシリーズ1作目。 |

※ 無料か未確認の候補（404 숨 쉬는 느티나무、节约用水、暗夜独行など）は `_収集報告_中韓.md` §3。

---

## 10. ポーランド語・ロシア語・ウクライナ語

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| Miłość ci wszystko wybaczy?（愛はすべてを許す？） | 波 | 話によって違う | KP＋PL1人×3本（◎） | 各話1晩 | 外部リンクのみ | https://blackmonk.pl/zew-cthulhu-pdf/59-milosc-ci-wszystko-wybaczy.html | 公式無料・再配布不可 | 「愛」をテーマにした1対1用の短編3本。 |
| Uwierz w duchy（幽霊を信じて） | 波 | 不明 | KP＋PL1人（◎） | 不明 | 外部リンクのみ | https://blackmonk.pl/zew-cthulhu-pdf/72-pdf-zew-cthulhu-uwierz-w-duchy.html | 公式無料・再配布不可 | 幽霊をテーマにした1対1用の短編シリーズ。 |
| Starter: Mity Wojny – Noc Zagłady（戦争の神話：滅びの夜） | 波 | 戦時（推定） | 不明（○？） | 不明 | 外部リンクのみ | https://blackmonk.pl/zew-cthulhu-pdf/70-pdf-zew-cthulhu-starter-mity-wojny.html | 公式無料・再配布不可 | 新規の KP と探索者向けの入門冒険。 |
| W czeluściach sklepów（店の奥底で） | 波 | 現代、ヴロツワフ | 複数（○） | 約3時間 | 外部リンクのみ | https://blackmonk.pl/zew-cthulhu-pdf/73-w-czelusciach-sklepow.html | 公式無料・再配布不可 | ボードゲーム店員と客たちの、軽めのパロディ。 |
| Księżyc nad Kilimandżaro（キリマンジャロの月） | 波 | 不明 | 不明（○） | 1ページ | 外部リンクのみ | https://klucze-do-fantazji.itch.io/ksiyc-nad-kilimandaro | 0円 DL・不明 | アフリカ最高峰への登山。KP が肉付けする骨組み。 |
| Kolor East Endu（イースト・エンドの色） | 波 | 19世紀ロンドン | 不明（○） | 1ページ | 外部リンクのみ | https://boodzik.itch.io/kolor-east-endu | 0円 DL・不明 | ヴィクトリア朝の東の貧民街の、1ページの冒険。 |
| Coś w Ciemności – Arkham 1692（闇の中の何か） | 波 | 1692年アーカム | 不明（○） | 1ページ | 外部リンクのみ | https://boodzik.itch.io/co-w-ciemnosci | 0円 DL・不明 | 植民地時代のアーカムの1ページの概要。 |
| Пустые страницы（白紙のページ） | 露 | 不明 | 不明（○） | 不明 | 外部リンクのみ（取得失敗） | http://www.callofcthulhu.ru/files/pustye_stranitsy_for_call_of_cthulhu_rpg.pdf | ファンのオリジナル・不明 | 有名な記者が自宅で死んでいた。そこから始まる調査。 |
| Хижий рій Шіокави（塩川の飢えた群れ）〔Ктулху в пітьмі〕 | 宇 | 日本の地方の町 | 不明（○） | 1回 | 外部リンクのみ（価格未確認） | https://darkmentat.itch.io/cthulhu-in-the-dark | 不明（Cthulhu Dark 改変版） | 日本の田舎町が舞台の1回もの。 |
| Розділений сон Шіокави（塩川の分かたれた夢） | 宇 | 同上 | 不明（○） | 不明 | 外部リンクのみ（価格未確認） | https://darkmentat.itch.io/cthulhu-in-the-dark/devlog/909598/- | 不明 | 上の続編。 |

---

## 11. デンマーク語・スウェーデン語（alexandria.dk の大会シナリオ）

大会用なので4〜6人の作成済み PC が前提のものが多い。1人で遊ぶには組み替えが要る。

| タイトル（原題と和訳） | 言語 | 時代 | 人数（ソロ可か） | 長さ | 入手状況 | 場所 | ライセンス | ひとこと |
|---|---|---|---|---|---|---|---|---|
| Den Danske Forbindelse（デンマークの繋がり） | 丁 | 1880〜90年代、ロンドン→デンマーク | 複数（△） | 大会1枠 | ローカルPDF | `pdfs/coc/世界/da/Den Danske Forbindelse.pdf`［分解：公式と各国 §17］ | アーカイブ公開・規約不明 | 資料を読み解いて聞き込む、古典的な調査ホラー。 |
| Hospitalet!（病院！） | 丁 | 現代〜近未来、ノルウェーの山奥 | 複数（△） | 大会1枠 | ローカルPDF | `pdfs/coc/世界/da/Hospitalet!.pdf`［§16］ | アーカイブ公開・規約不明 | クリスマス・イブの夜勤から始まる型破りな病院もの。 |
| Det Hemmelige Selskab（秘密結社） | 丁 | 現代、英国の田舎町 | 複数（△） | 5〜6時間 | ローカルPDF | `pdfs/coc/世界/da/alexandria-2846.pdf`［§18］ | アーカイブ公開・規約不明 | プレイヤー主導の、大人向けの秘密結社ドラマ。 |
| Blodets Bånd（血の絆） | 丁 | 1923年、ニューヨーク→セイラム | 小規模（△〜○） | 小品 | ローカルPDF | `pdfs/coc/世界/da/Blodets Baand.pdf`［§19］ | アーカイブ公開・規約不明 | 残された娘を守ってほしいという依頼から始まる。※下の Blodsband とは別作品。 |
| Paradox VC38（パラドックス湖） | 丁 | 1966年、米国の山中の湖畔 | KP＋3〜5人（△） | 3〜4時間 | ローカルPDF | `pdfs/coc/世界/da/Paradox VC38.pdf`［§20］ | アーカイブ公開・規約不明 | 山中の湖畔の別荘で過ごす数日（Cthulhu Dark 推奨）。 |
| Arvegods（遺産） | 瑞（保存先は da） | 1919年、英国西岸の島の村 | 複数（△） | 大会1枠 | ローカルPDF | `pdfs/coc/世界/da/Arvegods.pdf`［§22］ | アーカイブ公開・規約不明 | 島の村で、遺産をめぐって古いものが動きだす。 |
| Temperentia（テンペレンティア）※『The Scairytale.pdf』の中身 | 瑞 | 1941年、北イタリア→ベルリン→ローマ | 作成済みの学者たち（△） | 大会1枠 | ローカルPDF（保存名が違う） | `pdfs/coc/世界/da/The Scairytale.pdf`［§21］ | アーカイブ公開・規約不明 | いがみ合う学者たちが、散らばった書物のページを集める旅。 |
| Sista brevet hem（故郷への最後の手紙） | 瑞 | 1901年、スウェーデン→ミネソタ | 複数（△） | 大会1枠 | ローカルPDF | `pdfs/coc/世界/sv/Sista brevet hem.pdf`［§23］ | アーカイブ公開・規約不明 | 移民一家の話。戦闘なしで解ける。 |
| Blodsband（血の絆） | 瑞 | 不明 | 複数（△） | 大会1枠 | ローカルPDF（OCR 不良） | `pdfs/coc/世界/sv/Blodsband.pdf`［§24］ | アーカイブ公開・規約不明 | 1988年のスウェーデンの大会作。 |
| Brunnsäventyret（湯治場の冒険） | 瑞 | 1792年、スウェーデンの鉱泉保養地 | 複数（△） | 大会1枠 | ローカルPDF | `pdfs/coc/世界/sv/Brunnsaventyret.pdf`［§25］ | アーカイブ公開・規約不明 | 18世紀の湯治場が舞台の、入門用と紹介された大会作。 |
| The Scairytale（本物） | 瑞 | 北イタリアの城 | 不明（？） | 不明 | 外部リンクのみ（取得したファイルは別作品） | https://download.alexandria.dk/files/scenario/7052/The%20Scairytale.pdf | アーカイブ公開・規約不明 | 本来の作品は未入手。下の「未取得・不具合」を参照。 |

---

## 12. 未取得・不具合

### ダウンロードに失敗したもの（`coc/tools/urls_world.tsv` にあるが `pdfs/coc/世界/` に無い）

| 言語 | 保存名（tsv） | 作品 | 状態 |
|---|---|---|---|
| 韓 | 어둠소리.pdf／판도라의 유리온실.pdf／그때 나와 함께한 그날을 기억하니.pdf／Downfall Hotel.pdf／doc-1kHk.pdf（술래잡기 중입니다）／doc-1Thd.pdf（P.S. Good Luck）／doc-1-iNO5.pdf（탐둬）／doc-1ktQ.pdf（호명）／doc-1TJV.pdf（Bistro : Wretched Egg）／doc-1MnN.pdf（눈을 가리는 자들） | §9 の Google ドキュメント10本すべて | `pdfs/coc/世界/ko/` は空。`docs.google.com` がネットワーク許可外だったか、文書が非公開。題名と文書 ID の対応も一部推定（Downfall Hotel）なので、取れたら1ページ目の題名で確かめる。 |
| 伊 | La Casa Infestata.pdf | 悪霊の家の伊語版（【同作 A】） | `pdfs/coc/世界/it/` は空。英語版・日本語版がローカルにあるので実害は小さい。 |
| 露 | Пустые страницы.pdf | 白紙のページ（§10） | `pdfs/coc/世界/ru/` は空。 |
| 仏 | Concours Tentacules 2013.pdf／A la decouverte de l'AdC.pdf／Recit - Les montagnes.pdf | tentacules.net の3本（§5、【同作 A】） | `pdfs/coc/世界/fr/` に無い。scenariotheque.org の分は取れている。 |

### 中身が違う・読みにくいもの

- **`pdfs/coc/世界/da/The Scairytale.pdf`（.txt も）**：中身は *The Scairytale* ではなく、**スウェーデン語の別作品「Temperentia」（Borås 1991）**。tsv の URL（alexandria.dk の scenario/7052）が別のファイルを返したか、アーカイブ側の取り違え。本物の The Scairytale は未入手。§11 では中身のほうを Temperentia として載せた。PDF 後半は手書き資料の画像で、テキスト化できていない。
- **`pdfs/coc/世界/da/Arvegods.pdf`**：tsv では da（デンマーク語）だが、中身はスウェーデン語。
- **`pdfs/coc/世界/sv/Blodsband.txt`**：OCR の質が悪く、背景部分しか読めない。
- **`pdfs/coc/世界/pl/ZC_Starter.pdf`**：題名からは分からないが、中身は「悪霊の家」のポーランド語訳（【同作 A】に入れた）。

### もともと手に入らない・確かめられなかったもの

- 収集時は WebFetch・curl の多くが名前解決できず、Web 由来の「無料」「ログイン不要」は**検索結果の抜粋からの判断**。BOOTH・DriveThruRPG・New Order・Pegasus Digital の価格と規約は、落とすときに確かめる。
- 韓国の公式「유령의 집」は2020年に「ダウンロードできない」という書き込みがあり、現在も落とせるかは不明。
- `pdfs/` は .gitignore 済み。新しいコンテナでは空なので、`bash coc/tools/fetch_pdfs.sh --world` で取り直す（ネットワーク許可が要る）。
