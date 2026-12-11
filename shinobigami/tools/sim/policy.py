"""動き方（AI）のパラメータ。

すべての判断は「点数をつけて一番高いものを選ぶ」形で、点数の重みをここで持つ。
学習（learn.py）はこの数字を動かす。名前つきの方針（PRESETS）は手で決めた出発点。
"""
from dataclasses import dataclass, asdict, replace


@dataclass(frozen=True)
class Policy:
    name: str = "標準"
    # --- プロット ---
    plot_mode: str = "adaptive"   # adaptive 読み / fixed 決まった値 / mixed 半分決まった値・半分乱数 / uniform 乱数
    w_off: float = 1.0            # 自分の期待与ダメージの重み
    w_def: float = 1.0            # 自分への期待被ダメージの重み（届かない所に立つ）
    w_fum: float = 1.0            # 逆凪で後の回避を失う危険の重み
    p_bias: float = 0.0           # プロット値そのものへの罰（正なら低く置く）
    tau: float = 0.3              # 迷い（ソフトマックスの温度。0 なら常に最善）
    hist: float = 1.0             # 相手のプロットの読みに過去を使う度合い（0 なら毎回一様と仮定）
    lowhp_def: float = 1.0        # 自分の【生命力】が 3 以下のとき w_def に掛ける
    lead_def: float = 1.0         # 自分が【生命力】で首位のとき w_def に掛ける（2人に狙われる）
    # --- 目標 ---
    t_ev: float = 1.0             # 期待ダメージ
    t_kill: float = 1.5           # 倒せる見込み
    t_low: float = 0.0            # 残り【生命力】の少ない方
    t_lead: float = 0.0           # 【生命力】首位の方（リーダー叩き。負ならキングメーカー回避の逆）
    t_threat: float = 0.0         # 自分に一番打点を出せる相手
    t_revenge: float = 0.0        # 前のラウンドに自分を削った相手
    t_near: float = 0.0           # プロットの近い相手
    t_rand: float = 0.0           # 乱数（random 方針）
    # --- 奥義 ---
    o_margin: float = 0.0         # 攻撃の奥義は「期待値が通常の最善 + margin 以上」か「倒せる」とき
    o_never: bool = False
    zd_min: int = 2               # 絶対防御：減少がこれ以上か致命傷なら使う
    fs_hp: int = 2                # 不死身：ラウンドの終わりに【生命力】がこれ以下なら使う（0 になったときは常に）
    kh_min: float = 1.0           # 判定妨害：ひっくり返せる判定の値（防いだダメージ）がこれ以上なら使う
    break_min: float = 1.0        # 奥義破り：その奥義で自分が受ける損がこれ以上なら試す
    # 奥義破り（rules.breaker="all"）で、自分は損をしない奥義（ほかの 2 人のあいだの攻撃の奥義・判定妨害）を破るか。
    #  "leader"：奥義を使った者が、自分以外で【生命力】が一番多い（首位が抜け出す）ときだけ破る
    #  "always"：いつも破る　"never"：破らない
    break_third: str = "leader"
    # --- 角のプロット（PL研究の試遊で「角は届くときだけ効く」とわかったので、比べるためのもの） ---
    #  corner：0 なら使わない。-1 低い端（1）、+1 高い端（6）に寄せる
    #  corner_reach：True なら「主力（攻撃忍法か攻撃の奥義）が誰かに届く見込み」が corner_p 以上の値の中で一番端
    #                False なら、届くかに関係なく端（純粋な角）
    corner: int = 0
    corner_reach: bool = False
    corner_p: float = 0.5
    # --- 忍具 ---
    sh_fumble: bool = True        # 神通丸：ファンブル（逆凪）を振り直す
    sh_evade: float = 2.0         # 神通丸：失敗した回避を振り直す（受けるダメージがこれ以上なら）
    sh_hit: float = 3.0           # 神通丸：失敗した命中を振り直す（攻撃の値がこれ以上なら）
    hy_hp: int = 3                # 兵糧丸：ラウンドの終わりに【生命力】がこれ以下なら使う
    tk_min: float = 2.0           # 遁甲符：自分への命中が成功し、ダメージがこれ以上なら振り直させる

    def with_(self, **kw):
        return replace(self, **kw)

    def as_dict(self):
        return asdict(self)


BASE = Policy()
PRESETS = {
    "標準": BASE,
    "乱数": BASE.with_(name="乱数", plot_mode="uniform", t_ev=0.0, t_kill=0.0, t_rand=1.0),
    "素直": BASE.with_(name="素直", plot_mode="fixed", t_ev=0.2, t_low=3.0),
    "混合": BASE.with_(name="混合", plot_mode="mixed"),
    "読み": BASE,
    "弱い方": BASE.with_(name="弱い方", t_low=3.0),
    "強い方": BASE.with_(name="強い方", t_lead=3.0),
    "近い方": BASE.with_(name="近い方", t_near=3.0),
    "脅威": BASE.with_(name="脅威", t_threat=3.0),
    "仕返し": BASE.with_(name="仕返し", t_revenge=3.0),
    "奥義温存": BASE.with_(name="奥義温存", o_margin=2.0, zd_min=4, fs_hp=0),
    "奥義すぐ": BASE.with_(name="奥義すぐ", o_margin=-1.0, zd_min=1, fs_hp=4),
}

# 学習で動かす数字と、その範囲
SEARCH_SPACE = {
    "w_off": (0.0, 3.0), "w_def": (0.0, 3.0), "w_fum": (0.0, 3.0), "p_bias": (-0.5, 0.5),
    "tau": (0.05, 1.0), "hist": (0.0, 1.0), "lowhp_def": (0.5, 3.0), "lead_def": (0.5, 3.0),
    "t_kill": (0.0, 4.0), "t_low": (-2.0, 3.0), "t_lead": (-2.0, 3.0), "t_threat": (-2.0, 3.0),
    "t_revenge": (-2.0, 3.0), "t_near": (-1.0, 2.0),
    "o_margin": (-2.0, 3.0), "zd_min": (1, 5), "fs_hp": (0, 6), "kh_min": (0.0, 3.0),
    "break_min": (0.0, 3.0),
    "sh_evade": (0.5, 5.0), "sh_hit": (0.5, 6.0), "hy_hp": (0, 6), "tk_min": (0.5, 5.0),
}
INT_PARAMS = {"zd_min", "fs_hp", "hy_hp"}
