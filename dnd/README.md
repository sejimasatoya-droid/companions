# D&D ソロ冒険

瀬島が主人公を1人動かし、Claude が DM（進行役）をする。ルールを知らなくても遊べるように、判定やダイスは DM が処理し、必要なときだけ説明する。

## フォルダ
| 場所 | 中身 |
|---|---|
| `campaign/冒険の記録.md` | セッションごとの記録。次回はここの「現在の状況」から再開する |
| `campaign/主人公.md` | 主人公のキャラクターシート（HP・持ち物・所持金・経験値） |
| `campaign/NPC.md` | 登場人物の一覧と、主人公との関係 |
| `campaign/世界/` | 世界設定（地理・歴史・勢力・魔法・神々など）。`index.md` が目次 |
| `scenarios/index.md` | ネットで拾った自由ライセンスのシナリオと、DM の評価 |
| `scenarios/_原文/` | シナリオの原文（英語。CC BY-SA 4.0。出典は index.md） |
| `rules/` | ルールデータの取得・検索・ダイス |

## ルールの引き方
コンテナは毎回まっさらなので、ルールデータは使う前に取ってくる（数十秒、約38MB）。

```bash
python dnd/rules/fetch.py
python dnd/rules/lookup.py "goblin"                       # 名前で探す
python dnd/rules/lookup.py "goblin warrior" --src srd2024 --show
python dnd/rules/lookup.py fireball --type Spells --show
python dnd/rules/lookup.py --list                         # 入っているソースと種類
python dnd/rules/dice.py 1d20+5 2d6+3 4d6kh3 1d20adv
cd dnd/rules && python3 -c "from sim import *; run('狼×2',1,lambda:WOLF(2))"   # ソロ戦闘の勝率テスト
```

### 入っているソース
- **srd2024**：SRD 5.2（2024年版の基本ルール。CC BY 4.0）。基本はこれに従う
- **srd2014**：SRD 5.1（2014年版）。2024版に無いもの（種族名・旧モンスターなど）の補い
- **open5e:***：Open5e が集めたオープンライセンスの資料
  - `tob` `tob2` `tob3` `tob-2023` `bfrd`：Kobold Press のモンスター集（数千体）
  - `a5e-*`：Level Up Advanced 5e（呪文・特技・背景・モンスター）
  - `deepm` `kp` `toh` `wz` `vom`：Kobold Press の呪文・魔法の品・クラス
- 出どころ：GitHub の 5e-bits/5e-database と open5e/open5e-api（公式 API のホストはネットワーク設定で塞がれているため、データのリポジトリから直接取る）

## DM の運用ルール
- ルールの基本は 2024年版。迷ったら `lookup.py` で引いて確かめる。引けない細部は DM 裁定にして、`冒険の記録.md` の「裁定メモ」に残す
- ダイスは `dice.py` で振り、結果をそのまま見せる（DM が都合よく決めない）
- 戦闘のたびに HP・呪文スロット・消耗品を `主人公.md` に反映する
- 主人公は1人なので、遭遇は1人用に調整する（ソロ向けの難易度。必要なら NPC の同行者を付ける）
- 世界設定は瀬島と一緒に決めたものが正。DM が即興で足した設定も、セッションの終わりに `世界/` へ書き足す
