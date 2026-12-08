# AI にクトゥルフのシナリオを作らせる

> 2026-12-08 に調べたことと、このリポジトリで使うプロンプトの型。
> 設計の技法そのものは characters/レイ/knowledge/trpg_02_シナリオ設計.md にまとまっているので、そちらを正とする。

## 調べてわかったこと
- **そのまま使える日本語のプロンプト例は、ほとんど見つからなかった**。出回っているのは「世界観・キャラ・ルール・筋・怪物を順に指定する」汎用の型くらい（docsbot.ai など）
- **筋の背骨は人間が握る**：AI に丸投げすると、筋が途中で崩れる・ありがちな展開になる、という指摘が多い（atsoho.com のブログなど）。テーマ・体験の核・真相の一文は人が決め、AI には肉付けを頼むのが安定する
- **ノード型と三つの手がかりルール**（The Alexandrian）をプロンプトで明示すると、詰みにくい構造が出やすい。「結論ひとつにつき手がかり3つ」「各ノードから他のノードへの手がかりを3つ」などと数で指定する
- **プロンプトは短く構造的に**：長いプロンプトより、短く項目立てたもののほうが品質が高かったという研究がある
- **作る AI と回す AI を分ける**：ソロ用 AI GM の研究（arXiv 2502.19519）では、語り役と、情報を出し入れ・記録する役を分けたほうが安定した。秘密（真相）をプレイヤーに漏らさないためにも有効
- Chaosium 公式の AI アシスタント「Elder」は、ルールの質問とシナリオの発想出し向け。Miskatonic Repository（公式の同人販売所）は AI 生成作品を受け付けていないので、公開・販売する場合は注意

## このリポジトリでのやり方
1. 瀬島が決める：**舞台・時代、体験の核（恐怖／喪失／謎解きの快感など）、長さ、ロスト率、地雷（避けたい題材）**。ここまではネタバレにならない
2. 真相と本編は、KP（Claude）がサブエージェントに書かせ、`coc/scenarios/自作/` に置く。瀬島はこのフォルダを読まない
3. KP が読み、三つの手がかりルール・詰み・停滞を点検してから遊ぶ
4. 遊んだあと、詰まった場所や盛り上がった場所をノートに残す

## プロンプトの型
```
あなたはクトゥルフ神話TRPG 7版のシナリオ作家です。以下の条件でシナリオを書いてください。

# 条件
- 人数：探索者1人（KP は AI。テキストチャットで遊ぶ）
- 探索者：{名前・職業・得意技能}。この探索者が関わる理由を導入に組み込む
- 舞台・時代：{ }
- 体験の核：{一つだけ}
- 長さ：テキストで{ }時間（場面は5〜7つ）
- ロスト率：{低／中／高}
- 避ける題材：{ }

# 構造の約束
- 真相を最初に一文で書く
- ノード型にする。各ノード（場所・人物・出来事）から、他のノードへ向かう手がかりを3つ以上置く
- 必ず導かせたい結論ひとつにつき、手がかりを3つ以上置く
- 本筋に必須の情報は、判定の失敗で止めない（失敗は代償つきで情報が出る）
- 探索者が動かなかった場合のタイムライン（黒幕側の進行）を書く
- 1人用なので、戦闘は避けられる作りにし、同行 NPC を1人まで置いてよい
- 既存の市販シナリオや有名作品の筋をなぞらない

# 出力の形
1. 概要（推奨技能、ロスト率、所要時間）
2. 真相（KP 用）
3. NPC（目的・隠していること・態度・口癖）
4. ノード一覧と、ノード間の手がかりの表
5. 場面ごとの描写・判定（技能と難易度）・出る情報・SAN チェック・救済策
6. タイムライン
7. エンディング（条件ごとに。生還報酬）
```

## 出典
- docsbot.ai「Lovecraft Mythos RPG」プロンプト：https://docsbot.ai/prompts/creative/lovecraft-mythos-rpg
- TRPGシナリオ作家 AI文章生成 比較 2026：https://atsoho.com/blog/trpg-scenario-writer-text-ai-comparison
- The Alexandrian（ノード型シナリオ設計）：https://thealexandrian.net/wordpress/tag/node-based-scenario-design
- Static vs. Agentic Game Master AI for Facilitating Solo Role-Playing Experiences（arXiv 2502.19519）：https://arxiv.org/html/2502.19519v1
- Chaosium「Summon Elder」：https://chaosium.com/blogsummon-elder-and-receive-answers-from-deep-within-the-tomes-of-call-of-cthulhu
- Whispers in the Dark（ChatGPT で KP の準備をする例）：https://whispersinthedark.substack.com/p/eldritch-invocations-of-non-physical
