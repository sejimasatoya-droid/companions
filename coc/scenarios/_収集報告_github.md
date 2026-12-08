# CoC シナリオ収集報告（GitHub 版）

作成日：2026-12-08
保存先：`coc/scenarios/_原文/<owner>/<repo>/`（コミットはしていない）

> この報告はネタバレを含む。プレイヤーとして遊ぶ予定のシナリオは「あらすじと秘密」の行を飛ばして読むこと。

## 0. 方針と作業の流れ

- 集めたのは、Call of Cthulhu（6版・7版）、BRP、Trail of Cthulhu、またはシステムを問わず CoC で回しやすいラヴクラフト風ホラーのシナリオ。
- 保存したのは、再配布を認めるライセンスがリポジトリにあるものだけ（MIT、CC BY-SA、CC BY-NC(-SA)、Unlicense など）。ライセンスがない・はっきりしない・ND・市販品の無断転載は保存せず、良さそうなものは §3 にリンクと理由を残した。
- 保存したのはテキストだけ（md / txt / json / yaml / org / tex）と LICENSE・README。画像・地図・PDF・音声は入れていない。
- 使った検索：`search/repositories` を約 110 クエリ、`search/code` を 12 クエリ。主なクエリは次のとおり。
  - 英語：call of cthulhu scenario/adventure、coc scenario、cthulhu adventure/module/campaign/solo、lovecraft one-shot、Cthulhu Eternal/Dark、BRP、basic roleplaying、pulp cthulhu、trail of cthulhu、delta green、cosmic horror adventure
  - トピック：topic:call-of-cthulhu / cthulhu / coc / coc7 / trpg / lovecraft
  - 日本語：クトゥルフ シナリオ、CoC シナリオ、クトゥルフ神話TRPG、タイマン、KPレス、trpg シナリオ
  - 他言語：l'appel de cthulhu、scénario cthulhu、cthulhu abenteuer、la llamada de cthulhu、chamado/richiamo/zew cthulhu、зов ктулху、克苏鲁 模组、coc模组、克蘇魯、크툴루、크툴루의 부름、TRPG 시나리오
  - ライセンスで絞った検索：`cthulhu/lovecraft/trpg/ttrpg/one-shot/mythos license:cc*`
- 中身は `git clone --depth 1` で確認した（この環境では GitHub の `repos/` API と codeload が使えなかった）。

### 0.1 前回保存分を確かめ直した結果

| owner/repo | ライセンス | 判定 |
|---|---|---|
| AntTheLimey/gm-apprentice | CC BY-SA 4.0（LICENSE あり） | 残す。テスト用データだが、CoC 7版の小キャンペーンとして読める |
| dave-f/alcatraz-rpg | MIT | 残す（BRP の一発もの、.tex） |
| emstoo/trpg-scenario-auto-tester | MIT | 残す（オリジナルの日本語シナリオ 2 本） |
| evan-erdos/trail-of-cthulhu | MIT（LICENSE あり。API の判定は NOASSERTION） | 残す（Trail of Cthulhu のキャンペーン原稿） |
| sablea/coc-keeper-skill | MIT | 残す（中国語の短いシナリオ 2 本） |
| shazzner/openCthulhuAdventures | README に CC BY-NC-SA 3.0 と明記（LICENSE ファイルはない） | 残す（リポジトリ内で許可がはっきり書かれている） |
| xgrsai/gm-assistant | MIT（各 yaml の頭に「オリジナル作品、MIT」と明記） | 残す（7版の短編 5 本、英語とウクライナ語） |
| **zulthaxion/Stiltsmere** | CC BY-NC-SA 4.0 | **削除した**。D&D 5版のファンタジー世界でレベルを上げていくキャンペーン（416KB）で、CoC で簡単には回せないため。§3 に記録 |

どれも大きなバイナリ・画像・PDF は含んでいなかった。

---

## 1. 一覧表

★ はソロ（探索者 1 人 × Claude が KP、テキストチャット）での遊びやすさ。

| # | タイトル | パス（_原文/ から） | ライセンス | システム | 人数・時間 | ★ |
|---|---|---|---|---|---|---|
| 1 | うつせみの待合室 | emstoo/trpg-scenario-auto-tester/scenarios/sample_1.md | MIT | CoC7 | 1人・1–2h | ★★★★★ |
| 2 | 第七封信（第七の手紙） | FalconKu/coc-seventh-letter/ | CC BY-NC 4.0 | CoC7 | 3人（2–5）・2h | ★★★★★ |
| 3 | 潮汐房间的安魂曲（潮汐館のレクイエム） | lumingye/yetan/mods/tidehouse-requiem.json | CC BY-NC 4.0 | CoC7 | 1人・中編 | ★★★★ |
| 4 | 雾港夜行（霧の港の夜） | akiliu38843-home/cocgal/src/scenarios/foggy-port.json | MIT | CoC7 | 1人・1–2h | ★★★★ |
| 5 | 大衮：深潮之下（ダゴン：深い潮の下） | FalconKu/coc-dagon/（+ coc-dagon-shoal/） | CC BY-SA 4.0 | CoC7 | 3人（2–5）・3h | ★★★★ |
| 6 | 最后一记钟声（最後の鐘） | FalconKu/coc-last-bell/ | CC BY-NC 4.0 | CoC7 | 3人（2–5）・2h | ★★★★ |
| 7 | 潮汐合唱（潮の合唱） | FalconKu/coc-tidebound-choir/ | CC BY-NC 4.0 | CoC7 | 3人（2–5）・2h | ★★★★ |
| 8 | The Blue Drops（青い滴） | xgrsai/gm-assistant/data/sft/coc7e/scenarios/train-pharmacy/ | MIT | CoC7 | 1人・短編 | ★★★★ |
| 9 | The Lamplighter's Count（星の勘定） | xgrsai/…/train-observatory/ | MIT | CoC7 | 1人・短編 | ★★★★ |
| 10 | Silence on Pekarska Street（ペカルスカ通りの静けさ） | xgrsai/gm-assistant/data/scenarios/demo-haunt/ | MIT | CoC7 | 1人・短編 | ★★★★ |
| 11 | The Last Typeset（最後の組版） | xgrsai/…/train-printing-house/ | MIT | CoC7 | 1人・短編 | ★★★ |
| 12 | The Night Shunter（夜の入換機関車） | xgrsai/…/train-railway-yard/ | MIT | CoC7 | 1人・短編 | ★★★ |
| 13 | 山番の鈴 | emstoo/trpg-scenario-auto-tester/scenarios/sample_2.md | MIT | CoC7 | 3人・2–3h | ★★★ |
| 14 | 暗夜呢喃（闇夜のささやき） | lumingye/yetan/mods/night-whisper.json | CC BY-NC 4.0 | CoC7 | 1人・中編 | ★★★ |
| 15 | 洋馆之夜（洋館の夜） | AkarisRotile/ai-trpg-engine/data/modules/demo_洋馆之夜/ | MIT | CoC7 | 1–4人・1–2h | ★★★ |
| 16 | 失踪的馆长（消えた館長） | akiliu38843-home/cocgal/src/scenarios/library-demo.json | MIT | CoC7 | 1人・1h | ★★★ |
| 17 | 山间怪屋（境界の家） | sablea/coc-keeper-skill/templates/scenario_house_on_the_borderland.md | MIT | CoC7 | 2–3人・2–3h | ★★★ |
| 18 | 末班地铁（終電） | anamaxlec/COC-Scenario-Skill/examples/example_cn.md | MIT | CoC7 | 3–5人・3–4h | ★★★ |
| 19 | Taken Before the Flood（洪水の前に） | shazzner/openCthulhuAdventures/flood/flood.org | CC BY-NC-SA 3.0 | CoC7（6版混在） | 複数・1–3回 | ★★★ |
| 20 | Dead Letters（死者の手紙） | shazzner/openCthulhuAdventures/dead-letters/letters.org | CC BY-NC-SA 3.0 | CoC7（6版） | 複数・1回 | ★★★ |
| 21 | 沙漠驿站（砂漠の駅舎） | sablea/coc-keeper-skill/templates/scenario_solo_crypt.md | MIT | CoC7 | 1–2人・30–45分 | ★★★ |
| 22 | The Darkened Pier ほか（暗い桟橋） | AntTheLimey/gm-apprentice/tests/benchmark-campaign/ | CC BY-SA 4.0 | CoC7 | 複数・3–4回 | ★★ |
| 23 | Alcatraz（アルカトラズ） | dave-f/alcatraz-rpg/ | MIT | BRP | 3–4人・1回 | ★★ |
| 24 | Red Tide Rising（赤潮の到来） | evan-erdos/trail-of-cthulhu/ | MIT | Trail of Cthulhu | 4人・長編 | ★★ |
| 25 | The Skin Crawls!（皮膚が這う） | shazzner/openCthulhuAdventures/skincrawl/skincrawl.org | CC BY-NC-SA 3.0 | CoC7 | — | ★ |

（※ FalconKu/coc-dagon-shoal は #5 の資料集で、単独のシナリオではない）

---

## 2. 各シナリオの詳細

### 1. うつせみの待合室
- パス：`_原文/emstoo/trpg-scenario-auto-tester/scenarios/sample_1.md`
- 出典：emstoo/trpg-scenario-auto-tester ／ MIT
- システム：CoC7 ／ 現代日本、市立病院
- 人数・時間：探索者 1 人（KPC とのタイマンも可）、1–2 時間、ロスト率は低い
- ジャンル：静かな怪談、死者との別れ
- あらすじと秘密：元同僚の真田が病死し、遺品を引き取りに行った探索者は、院内図にない「待合室」を見つける。そこは死者が自分の番号を呼ばれるのを待つ場所で、真田は仕事への心残りのせいで先へ進めずにいる。心残りを受け取って送り出す（エンドA）か、扉を開けられずに終わる（エンドB）。自分が番号を受け取ってしまうとロスト。
- 良い点：最初から 1 人用に作られていて、会話が中心。情緒的に結末がまとまる。日本語のまま使える。
- 弱い点：神話要素は薄く、ほぼ純粋な怪談。短く、戦闘も推理もほとんどない。
- ソロ適性：★★★★★（初回の導入にちょうどいい）

### 2. 第七封信（第七の手紙）
- パス：`_原文/FalconKu/coc-seventh-letter/`（adventure.json が進行表、content/lorebooks/ が KP 資料）
- 出典：FalconKu/coc-seventh-letter ／ CC BY-NC 4.0
- システム：CoC7 ／ 1920 年代アーカム、学院街の下宿屋
- 人数・時間：3 人想定（2–5 人に調整可）、約 120 分、3 章・16 ノード・結末 5 種
- ジャンル：呪物・記録されるホラー、閉じた館
- あらすじと秘密：死んだ下宿人エドガー宛てに、筆跡の違う 6 通の手紙が「第七の手紙を開けるな」と警告していた。第七の手紙は受取人を主語にした現在形の物語で、最後の 3 分の 1 が白紙になっており、読んだ者は続きを書かずにいられなくなる。エドガーは 3 日間タイプし続けて死んだ。大家のイーディス（68 歳）は 1893 年の最初の受取人で、11 年ごとに手紙を次の人へ渡す役目を負っている。
- 良い点：タイプライターが「いまプレイヤーがしていること」を正確に書き記す仕掛けが、テキストチャットと非常に相性がいい。NPC が少なく、1 人でも成立する。
- 弱い点：中国語で、JSON 形式（エンジン用）なので読みにくい。結末を説明しきらない作りなので、合わない人もいる。
- ソロ適性：★★★★★

### 3. 潮汐房间的安魂曲（潮汐館のレクイエム）
- パス：`_原文/lumingye/yetan/mods/tidehouse-requiem.json`
- 出典：lumingye/yetan（夜谭）／ CC BY-NC 4.0
- システム：CoC7 ／ 1925 年 10 月、アーカム北郊の潮汐荘
- 人数・時間：単独の調査者を想定、中編（期限は大潮の夜）
- ジャンル：密室推理から宇宙的恐怖へ移っていく
- あらすじと秘密：晩餐会の最中に名士アビゲイルが密室で死ぬ。密室のトリックは潮で、9:17 に潮位が上がると地下通路の空気が煙突を押し上げ、閂が落ちる。死因は、海底の存在を抑える封印儀式を毎日行っていたアビゲイルの力が尽き、意識を侵されて脳組織を置き換えられたこと。大潮の夜までに封印をどうするか選ばなければならない（結末 5 種）。
- 良い点：単独調査者向けに作られている。推理の手がかりがはっきりしていて、期限による緊張がある。
- 弱い点：AI エンジン用の書き方（フラグ、キーワードの正規表現）が混ざっていて読みにくい。中国語。
- ソロ適性：★★★★

### 4. 雾港夜行（霧の港の夜）
- パス：`_原文/akiliu38843-home/cocgal/src/scenarios/foggy-port.json`
- 出典：akiliu38843-home/cocgal ／ MIT（オリジナル作品と明記）
- システム：CoC7 ／ 1932 年、ニューイングランドの漁港ブランブル
- 人数・時間：1 人、1–2 時間
- ジャンル：インスマス風の閉鎖漁村
- あらすじと秘密：霧で最終バスが止まり、地図にない港町に足止めされる。宿の女将の耳の後ろには白く滑らかな皮膚があり、教会の祭壇の裏は海食洞へ続き、夜明け前に儀式が始まる。結末は 3 つ：船で逃げる（一生同じ夢を見る）／祭壇を壊す（抵抗する少年を味方にできるかで成否が変わる）／同化を受け入れる。
- 良い点：ソロ専用で、構成がはっきりしていて短い。判定の例と結末の条件が書いてある。
- 弱い点：「インスマスの影」の型どおりで、意外性は少ない。JSON。
- ソロ適性：★★★★

### 5. 大衮：深潮之下（ダゴン：深い潮の下）
- パス：`_原文/FalconKu/coc-dagon/`、資料集 `_原文/FalconKu/coc-dagon-shoal/`
- 出典：FalconKu/coc-dagon, coc-dagon-shoal ／ CC BY-SA 4.0（原作の「ダゴン」は公有）
- システム：CoC7 ／ 1918 年春、サンフランシスコから太平洋へ
- 人数・時間：3 人想定（2–5 人）、約 3 時間、5 章・32 ノード・結末 4 種
- ジャンル：記録と証言の調査、航海、目撃
- あらすじと秘密：太平洋から救助された二等航海士ブリッグスが、27 日分の手記を残して飛び降りる。九人が漂流し、戻ったのは一人だけだった。泥の浅瀬に立つ一枚岩の刻文は九人分の名簿で、八つは完全な形のまま、一つは線で消されている。消されたのが帰された彼である（使者か、餌か、標本かは明かさない）。調査は三層構造で、街での調査、19 日の航海、泥の浅瀬での目撃と進み、最後の場面ではダゴンを目撃する。結末は「書き残す」「封印する」「公表する」「もう一度行く」。
- 良い点：恐怖を少しずつ積み上げる設計の指南がしっかりしている。SAN 判定の箇所と数値が提示されている。資料集に 12 か所の場所と 27 項目の背景資料がある。
- 弱い点：複数人を前提にした分岐（二人のうちどちらを追うか、など）を一人用に組み替える必要がある。中国語の JSON。
- ソロ適性：★★★★

### 6. 最后一记钟声（最後の鐘）
- パス：`_原文/FalconKu/coc-last-bell/`
- 出典：FalconKu/coc-last-bell ／ CC BY-NC 4.0
- システム：CoC7 ／ 1920 年代、アーカムの北 40 マイルにある石灰窯の町
- 人数・時間：3 人（2–5 人）、約 120 分、結末 4 種
- ジャンル：忘却のホラー、契約
- あらすじと秘密：15 年止まっていた鐘楼が一夜に 13 回鳴り、鳴るたびに町の誰かが自分の子のことを忘れていく。探索者の姉もその一人になる。鐘が鳴るのは 1911 年に刻むべき名を刻まなかった「借り」のためで、連れ去られた子は町にいるのに誰にも認識されない。結末は 3 つの代償から選ぶ：鐘舌の赤い縄を切る／自分の名を刻んで鐘守になる／最も古い名を削って取り戻す。
- 良い点：探索者自身の家族（姉）が巻き込まれる導入で、ソロでも感情移入しやすい。暴力では解決しない。
- 弱い点：時間制限の演出（現実時間で 10 分）はチャットでは調整が要る。
- ソロ適性：★★★★

### 7. 潮汐合唱（潮の合唱）
- パス：`_原文/FalconKu/coc-tidebound-choir/`
- 出典：FalconKu/coc-tidebound-choir ／ CC BY-NC 4.0
- システム：CoC7 ／ マサチューセッツ北岸の漁村（1889 年の契約から 12 年後）
- 人数・時間：3 人（2–5 人）、約 120 分
- ジャンル：共犯の村、民俗ホラー
- あらすじと秘密：塩喉村は毎年一人の「名前」を海に差し出して漁獲を得ている。地下室の銅管は帳簿であり伝声管でもあり、凹みが 1889 年の死者 13 人という「元本」を表している。村の子どもたちが 9 人で合唱する。今年名前を呼ばれたのは、探索者が捜索を依頼された人物。海丝特（ヘスター）は一度海に下り、戻ってきた人で、名前を読み上げる役を負わされている。
- 良い点：「普通に見える村」の不気味さと、勝利のない選択がある。NPC との会話が多く、チャット向き。
- 弱い点：数字の謎（13 と 9）を一人で解くには、KP がヒントの量を調整する必要がある。
- ソロ適性：★★★★

### 8–12. xgrsai の 1927 年リヴィウ連作（5 本）
- パス：`_原文/xgrsai/gm-assistant/data/sft/coc7e/scenarios/*/scenario.yaml` と `data/scenarios/demo-haunt/scenario.yaml`
- 出典：xgrsai/gm-assistant ／ MIT（オリジナルと明記）
- システム：CoC7 ／ 1927 年、ポーランド領リヴィウ（現ウクライナ）
- 人数・時間：探索者 1 人（事前作成キャラ付き）、短編（1 回分）
- 各話の秘密：
  - **The Blue Drops（#8）**：薬局の青い水薬で客が眠ったまま死ぬ。亡くなった前店主が娘を救えなかった悲嘆の霊となり、夢遊病の弟子を操ってジギタリス入りの欠陥処方を作らせている。霊に悪意はない。
  - **星の勘定（#9）**：変光星「点灯夫」の脈動を記録したテープに合わせて数えると、次の数字が「わかって」しまう。医師ホラボフスキはその計数に取り込まれつつある。
  - **Silence on Pekarska Street（#10）**：消えた解剖学教授は地下の墓穴でグールと暮らし、少しずつ変わりつつある。夜に床下から聞こえる引っかく音は彼が食料と本を取りに来る音。
  - **The Last Typeset（#11）**：「静かな時間の会」というカルトが、連祷を 300 部刷って真夜中に読み上げ、「聴く者」を呼ぼうとしている。
  - **The Night Shunter（#12）**：大半は密輸組織による殺人事件で、ホラーは最後に少しだけ出てくる。
- 良い点：最初からソロ用に作られていて、SAN の数値と事前作成キャラが付いている。時代と土地が珍しい。英語で読める。
- 弱い点：短く、AI の学習データ用の簡潔な書き方。描写は KP が膨らませる必要がある。
- ソロ適性：#8・#9・#10 は ★★★★、#11・#12 は ★★★

### 13. 山番の鈴
- パス：`_原文/emstoo/trpg-scenario-auto-tester/scenarios/sample_2.md`
- 出典：emstoo ／ MIT
- システム：CoC7 ／ 現代日本、雪深い廃村・鈴ヶ平
- 人数・時間：3 人、2–3 時間
- ジャンル：民俗ホラー、閉鎖環境
- あらすじと秘密：山に棲むものを鎮めるため、村人が交代で鈴を鳴らす「山番」の役目があった。最後の山番が死んで鈴が鳴らなくなり、雪で下山できなくなった夜、山の奥から鈴の音がする。新しい山番になる（エンドA）か、鈴を鳴りやませる（エンドB）か。雪に消えればロスト。
- 良い点：日本語。結末が分かりやすい。
- 弱い点：3 人用なので一人用に調整が要る。全体に短い。
- ソロ適性：★★★

### 14. 暗夜呢喃（闇夜のささやき）
- パス：`_原文/lumingye/yetan/mods/night-whisper.json`
- 出典：lumingye/yetan ／ CC BY-NC 4.0
- システム：CoC7 ／ 1928 年 10 月、アーカムと海岸
- 人数・時間：1 人、4 章
- ジャンル：海洋ホラー、教団の儀式
- あらすじと秘密：アーカム大学のホプキンス教授が失踪する。海図と書きかけのノートが残り、海岸ではささやき声がする。教団が新月の夜に海底の門を開こうとしており、教授は海底洞窟に囚われている。結末は 4 種（退潮・守夜人・新月・離岸）。
- 良い点：期限（ドゥームズデイ・クロック）があり、ソロ用の調整がされている。
- 弱い点：筋立てはかなり定番。
- ソロ適性：★★★

### 15. 洋馆之夜（洋館の夜）
- パス：`_原文/AkarisRotile/ai-trpg-engine/data/modules/demo_洋馆之夜/`（secret_truth.md、scenes/、handouts/）
- 出典：AkarisRotile/ai-trpg-engine ／ MIT
- システム：CoC7 ／ 1925 年秋、アーカム郊外のホルボーン邸
- 人数・時間：1–4 人、短編（3 場面）
- ジャンル：嵐の山荘、呪物
- あらすじと秘密：鎖で外から施錠された空き家に灯りがともっている。主人がビルマから持ち帰った「嘆息の像」は、近くにいる者の最も深い恐怖に合わせて家の形を変える。執事は死に、遺体は像に運ばれていた。像を壊すと最悪の結末になり、鉛か鉄で包んで埋めるのが正解。
- 良い点：真相のメモが簡潔で、手がかりの辿り方がはっきりしている。探索者の背景から恐怖を引き出す設計はソロと相性がいい。
- 弱い点：デモなので短い。
- ソロ適性：★★★

### 16. 失踪的馆长（消えた館長）
- パス：`_原文/akiliu38843-home/cocgal/src/scenarios/library-demo.json`
- 出典：akiliu38843-home/cocgal ／ MIT
- システム：CoC7 ／ 1928 年、ニューイングランドの廃図書館
- 人数・時間：1 人、約 1 時間
- あらすじと秘密：館長ピックマンが 3 日前の夜に来館したまま出てこない。禁書を書き写したことで、書架の影に潜む「書祭」を呼び起こしていた。結末は「逃げる」「書庫を燃やす」「次の館長になる」。
- 良い点：短く、練習に向いている。
- 弱い点：デモ品質で、深みはない。
- ソロ適性：★★★

### 17. 山间怪屋（境界の家）／ 21. 沙漠驿站（砂漠の駅舎）
- パス：`_原文/sablea/coc-keeper-skill/templates/`
- 出典：sablea/coc-keeper-skill ／ MIT
- システム：CoC7
- **山间怪屋**：1920 年代、ウェールズ国境。2–3 人、2–3 時間。老人エドワードが借りた家に毎晩 3 時になると外套の人影が現れ、200 年前の日記が彼の筆跡と一致する。真相は家が異界との裂け目で、守門人が要る。結末は「封印（エドワードは儀式で死ぬ）」「逃げる」「自分が守門人になる」。ホジソンの小説から名前を借りただけの、ほぼオリジナルの作品。★★★
- **沙漠驿站**：1925 年、アリゾナ。1–2 人、30–45 分。砂嵐を避けて入った廃駅舎で、井戸の底から「水…」というささやきが聞こえる。正体は 1870 年に脱水で死んだ旅人の怨念で、水を与えると鎮まる。テスト用の小品。★★★（ウォームアップ向き）
- 弱い点：どちらも中国語で、骨組みに近い。

### 18. 末班地铁（終電）
- パス：`_原文/anamaxlec/COC-Scenario-Skill/examples/example_cn.md`
- 出典：anamaxlec/COC-Scenario-Skill ／ MIT（生成ツールが出力した見本）
- システム：CoC7 ／ 2024 年の上海、地下鉄 11 号線
- 人数・時間：3–5 人、3–4 時間
- あらすじと秘密：終電が駅と駅の間にある、存在しない駅に停まる。ホームで待つ「乗客」の正体と、路線の終点の謎を追う。都市伝説を下敷きにした時空の裂け目もの。
- 良い点：現代の都市ものとして完成した構成。
- 弱い点：AI が生成したもので、個性は弱い。多人数用。
- ソロ適性：★★★

### 19. Taken Before the Flood（洪水の前に）
- パス：`_原文/shazzner/openCthulhuAdventures/flood/flood.org`
- 出典：shazzner/openCthulhuAdventures ／ CC BY-NC-SA 3.0（README に明記）
- システム：CoC7（作成時は 6 版と 7 版が混在）／ 1920 年代、テキサスの保養地ニュースプリング
- 人数・時間：複数人、1–3 回、ゲーム内 3 日
- ジャンル：災害もの、深きものども
- あらすじと秘密：ヤナグアナ協会から盗まれた『深淵の頌歌』を使ってホテルで儀式が行われ、空にルルイエへの門が開く。雨が激しくなるにつれ深きものどもが現れ、最後は水の柱をクトゥルフが渡ってくる。それまでに儀式を止めなければならない。
- 良い点：規模が大きく、緊迫感がある。KP 向けの補遺がしっかりしている。
- 弱い点：戦闘と多人数が前提で、ソロだと死にやすい。クトゥルフ本体が出てくるので大げさになる。
- ソロ適性：★★★

### 20. Dead Letters（死者の手紙）／ 25. The Skin Crawls!（皮膚が這う）
- パス：`_原文/shazzner/openCthulhuAdventures/dead-letters/letters.org`、`skincrawl/skincrawl.org`
- 出典：同上 ／ CC BY-NC-SA 3.0
- **Dead Letters**：老婦人イーディスと弁護士ポールの死を保険会社の依頼で調べる。芸術財団はハスター教団の隠れ蓑で、偽造された遺言、弁護士の保険金詐欺、教団と通じた副保安官による殺人が絡み合う。犯罪調査が中心で、まだ下書きの段階。ソロ適性 ★★★（ソロでも回せる調査劇。ただし KP が肉付けする必要がある）
- **The Skin Crawls!**：1920 年代のサンアントニオ。隕石に乗ってきた微小な旧支配者が疥癬のような病を広げ、チュパカブラ伝説の元になる。1 ページのアイデアメモにすぎない。★

### 22. The Darkened Pier ほか（暗い桟橋）
- パス：`_原文/AntTheLimey/gm-apprentice/tests/benchmark-campaign/`
- 出典：AntTheLimey/gm-apprentice ／ CC BY-SA 4.0
- システム：CoC7 ／ 1923 年、キングスポート
- 人数・時間：複数人、3–4 回
- あらすじと秘密：桟橋近くで失踪が続く。潮汐秘儀団（Esoteric Order of the Tidewaters）が、桟橋の下にいる存在を新月の束縛儀式で支配しようとしている。教団の首領サイラス・マーシュは桟橋の持ち主で、銀の黄昏教団も絡む。
- 良い点：NPC・場所・手がかりがノートごとに分かれている。
- 弱い点：AI ツールのテスト用データで、セッション記録も混ざっている。冒険としては骨組みだけ。
- ソロ適性：★★

### 23. Alcatraz（アルカトラズ）
- パス：`_原文/dave-f/alcatraz-rpg/`（.tex）
- 出典：dave-f/alcatraz-rpg ／ MIT
- システム：BRP ／ 1968 年、閉鎖後のアルカトラズ島
- あらすじと秘密：元囚人の証言をきっかけに島へ潜入する。地下ではハーバート・ウェストが蘇生実験を続けており、首なしの怪物や巨大ネズミがいる。
- 良い点：一晩で遊べる、筋の単純な探索。
- 弱い点：戦闘中心のダンジョン探索で、調査要素は薄い。
- ソロ適性：★★

### 24. Red Tide Rising（赤潮の到来）
- パス：`_原文/evan-erdos/trail-of-cthulhu/`（story/act-*/seq-*/scene-*.md など）
- 出典：evan-erdos/trail-of-cthulhu ／ MIT
- システム：Trail of Cthulhu（GUMSHOE）／ 北アフリカ、ローマ遺跡の近くの村（年代ははっきりしない）
- あらすじと秘密：バーチウェル教授の調査隊が、村人の睡眠障害を診断しに行く。腹に傷で刻まれた紋章、奇妙なメダリオン、隣村の「悪魔崇拝者」、そして遺跡の地下へと話が進む。
- 良い点：場面数が多く、雰囲気のある文章。
- 弱い点：映画の脚本のような形式で、分岐はほぼない。4 人の事前作成キャラが前提。未完成の部分がある。
- ソロ適性：★★

---

## 3. 保存しなかったが良さそうなもの

| リポジトリ | 内容 | 保存しなかった理由 |
|---|---|---|
| github.com/zulthaxion/Stiltsmere | 霧の湖の三つの島を舞台にした宇宙的恐怖の調査キャンペーン | CC BY-NC-SA 4.0 だが D&D 5版のファンタジー作品なので削除した。調査の構成は参考になる |
| github.com/InstallUserDriver/Der-Sehende-Stein | ドイツ語の 2 幕もの（アーカムからエジプトへ、ドール登場）。約 150KB、内容はしっかりしている | LICENSE は MIT だが、PDF の表紙に「内部作業版、公開不可」とあり、許可が矛盾しているため |
| github.com/tanis90/kwiat-paproci-zh | ポーランドの公式無料シナリオ集『Kwiat Paproci』の中国語訳（3 本） | 原作は © Chaosium / Black Monk。訳者に再配布する権利がない。原書は出版社から無料で手に入る |
| github.com/serge-lagier/the-lightless-beacon | Chaosium の無料シナリオ『The Lightless Beacon』の本文とフランス語訳 | Chaosium の本文に CC0 を付けている。権利がないので無断転載にあたる。公式の無料 PDF を使うこと |
| github.com/LukaszDygon/call-of-cthulhu-solo | オリジナルの CoC 風ソロゲームブック（YAML） | ライセンスがない（「物語はすべてオリジナル」とだけ書かれている） |
| github.com/MinasMayth/CoC-OneShot | 7版の一発もの「The Arkham Inheritance」（グール、事前作成キャラ 5 人） | ライセンスがない |
| github.com/fateslime/cthulhu-investigator | 繁体字中国語のオリジナル 5 本（霧港來信、回聲三部作ほか）、ソロ用 | ライセンスがない |
| github.com/sd135000/night-investigation | 夜行調查錄。Claude が KP をする中国語ソロ CoC | ライセンスがない |
| github.com/zhefu3/zhefu-coc | 追书人 / 寒鸦港 / 活神之手（ソロのテキスト版） | ライセンスがない |
| github.com/alohawild/Call-of-Cthulhu-Writing-Public | 自作の CoC 冒険（「Portland at the End」ほか） | ライセンスがない |
| github.com/jamesbroadhead/coc_archive | ネット上から失われたファン作シナリオのアーカイブ | 各作者の著作権のままで、再配布の許可がない |
| github.com/TomShkurti/CoC-Scenarios | ファン作シナリオ集（55MB） | ライセンスがない |
| github.com/Jefril/coc_models、github.com/eidolon-me/COC | 中国語のオリジナル模組 | ライセンスがない |
| github.com/webfourmi/cthulhu-le-secret-de-Nathaniel- | フランス語のソロ CoC | ライセンスがない |
| github.com/ManuRomera/mr-reputacion-castineira | 1986 年マドリードが舞台の 7版冒険 | 市販品（Shadowlands / Edge） |
| github.com/NyaaCaster/Keeper_CoC-TRPG | 不要叫醒沉睡的猫、虫佛、曼提亚的女儿们など 6 本 | コードは AGPL だが、シナリオは第三者の作品と見られ、出所がはっきりしない |
| github.com/akiliu38843-home/cocgal | Ideapotheosis（かなむら）、琥珀の牢（maricoro） | 日本の第三者作品なので、この 2 本は保存しなかった（同じリポジトリのオリジナル 2 本は保存した） |
| github.com/satoshinji2992/autokeeper | 付属の模組（ファンによる翻案） | 権利が留保されている（CC0 なのは書式の見本だけで、遊べる内容ではない） |
| github.com/wait42382-ctrl/lord-of-mysteries-kp | 『诡秘之主』の CoC 風 4 幕もの | MIT だが小説の二次創作で、原作の権利が絡む |
| github.com/sirlisko/cthulhu | 7版キャンペーンの記録サイト（CC BY-NC） | 中身は市販キャンペーン（Masks of Nyarlathotep 系と見られる）のプレイ記録で、シナリオではない |
| github.com/dbswl4256-hash/moldi | 韓国語オリジナル「A FRIEND INDEED」（KPC 付きのタイマン） | Unlicense だが本文がすべて画像で、テキストがない |
| github.com/Floral-Couch/Pthalo-green、github.com/HyperPeril/CountYourSins.com | Delta Green のシナリオ | ライセンスがない |

## 4. 補足

- 日本語・韓国語のシナリオは GitHub にほとんど置かれておらず、置かれていてもライセンスがないものばかりだった（日本語は emstoo の 2 本だけ）。日本語のタイマン用シナリオを探すなら、GitHub 以外（BOOTH など、作者が利用規約を明示している場所）のほうが見込みがある。
- FalconKu の 4 本と lumingye、cocgal は JSON 形式（エンジン用）で保存してある。遊ぶ前に、要約ノート（`<タイトル>.md`）に書き直すと KP として扱いやすい。
- 6 版の数値（shazzner の一部）は、7 版に換算して使うこと。
