"""はっきりしないルールのスイッチ。既定値は 2026-12-11 時点の ルール/戦闘.md・裁定メモ.md の読み。"""
from dataclasses import dataclass, replace, asdict


@dataclass(frozen=True)
class Rules:
    # ダメージ・逆凪・変調を適用する時期。
    #  "plot"：同じプロット値の全員の処理が済んだら（基本p67 本文「そのプロット値のキャラクター全員の…後に」）
    #  "round"：ラウンドの全員の処理が済んだら（シミュレーション仮説 0 章の読み）
    damage_timing: str = "plot"
    # 戦闘中のファンブル値。False：プロット値そのもの（1 ならファンブルなし：基本p54〜55）。True：最低 2
    fumble_min2: bool = False
    # 汎用の攻撃。"melee"：【接近戦攻撃】だけ全員が無料で持つ（基本p36）。"all3"：三種とも無料（キャラ帳の書き方）
    generic_free: str = "melee"
    # 奥義破りを試みる者。"harmed"：内容を知っていて、その奥義で損をする者（攻撃の奥義・完全成功ならその目標、
    #   不死身・絶対防御なら相手全員、判定妨害ならその判定をした者）。"all"：内容を知っている者全員（本文の字面）
    breaker: str = "harmed"
    break_mod: int = 0
    # クライマックスの始めに、相手が自分の【奥義】の【情報】を持っている確率（メインフェイズで取られている）
    known_at_start: float = 0.0
    # 肉迫修正（追加ルール）：同じプロット値の相手への攻撃は回避 -1
    nikuhaku: bool = False
    # 【呪い】で【頑健】【忍鎌】を失ったとき、追加の【生命力】のスロットも消えるか
    curse_removes_slots: bool = False
    # 死亡を選んで「最後の一撃」を撃つか（基本p70。選ぶのは倒された側のプレイヤー）
    last_strike: bool = False
    # 【揺らし】の条件（相手の【秘密】を知っている）を満たすか
    yurashi_secret: bool = True
    # 奥義開発（強み・弱み）を使うか。False なら強み・弱みを外す
    ougi_dev: bool = True
    # クライマックスのラウンド上限と「疑似極地」（瀬島の決めたこと：10 ラウンドまで、11 ラウンド目から
    # ラウンドの終わりに残っている全員が【生命力】1点を失う。分野は接近戦ダメージと同じくランダム）。0 なら使わない
    kyokuchi_from: int = 11
    # 攻撃の処理中のファンブル（逆凪）を、同じプロット値の組の処理が済むまで遅らせるか。
    #  True（瀬島の決めたこと 2026-12-11）：一人でもサポート忍法のファンブルのあと、同じ手番の命中判定を振れる
    #  False：同時のときだけ遅らせる（一人なら直ちに逆凪）
    gyaku_after_group: bool = True
    # 【生命力】が0になった直後に【不死身】で戻れば脱落しないか。
    #  False（瀬島の決めたこと 2026-12-11）：0 になったら脱落。不死身は 0 になる前（ラウンドの終わり）に使う
    fujimi_at_zero: bool = False
    round_cap: int = 40       # 安全のための上限（ここまで来たら勝者なし）

    def with_(self, **kw):
        return replace(self, **kw)

    def as_dict(self):
        return asdict(self)


DEFAULT = Rules()
