"""忍法・奥義・ビルドの定義。

忍法は、データ（data/シノビガミ.json）の効果文を読んで、戦闘で効くところだけを手で書いた。
種類・指定特技・間合・コストは check_against_data() でデータと突き合わせる。
"""
from dataclasses import dataclass, field, replace

from .core import DATA


@dataclass(frozen=True)
class Ninpo:
    name: str
    kind: str                 # 'atk' 攻撃 / 'sup' サポート / 'eq' 装備
    skill: str = ""           # 指定特技。"" は「自由」（ビルドが決める）か「なし」
    rng: int = 0              # 間合
    cost: int = 0
    dtype: str = ""           # 'melee' 接近戦 / 'ranged' 射撃戦 / 'mass' 集団戦
    dmg: int = 0
    evade_mod: int = 0        # 回避への修正（鎌鼬 -1、伏兵 -2）
    min_diff: int = 0         # 神槍：差 0・1 は選べない → 2
    no_higher: bool = False   # 残雪：自分より高いプロットは選べない
    targets: int = 1          # 時雨 2。-1 は間合内の全員（自分も：流星雨）
    timing: str = ""          # サポート：'prehit' 命中の前 / 'turn' 自分の手番 / 'plot' プロット時 / 'dealt' ダメージを与えたとき
    tags: frozenset = frozenset()
    data_name: str = ""       # データ上の名前（同名の別物を区別するとき）


def N(name, kind, skill="", rng=0, cost=0, dtype="", dmg=0, **kw):
    tags = frozenset(kw.pop("tags", ()))
    return Ninpo(name, kind, skill, rng, cost, dtype, dmg, tags=tags, **kw)


NINPO = {n.name: n for n in [
    # 汎用の攻撃（【接近戦攻撃】は全員が持ち、忍法の数に数えない：基本p36）
    N("接近戦攻撃", "atk", "", 1, 0, "melee", 1),
    N("射撃戦攻撃", "atk", "", 2, 0, "ranged", 1),
    N("集団戦攻撃", "atk", "", 4, 0, "mass", 1),
    # 汎用
    N("鎌鼬", "atk", "縄術", 2, 1, "ranged", 1, evade_mod=-1),
    N("爆破", "atk", "火術", 1, 1, "ranged", 2),
    N("必中", "atk", "砲術", 2, 3, "ranged", 1, tags={"hicchu"}),
    N("痛打", "sup", "", 0, 1, timing="prehit", tags={"dmg+1"}),
    N("凶手", "sup", "", 0, 1, timing="prehit", tags={"sv-2"}),
    N("頑健", "eq"),
    N("忍鎌", "eq"),
    # 鞍馬神流
    N("春雷", "atk", "骨法術", 1, 2, "melee", 2, tags={"shunrai"}),
    N("神槍", "atk", "手裏剣術", 3, 1, "ranged", 2, min_diff=2),
    N("時雨", "atk", "砲術", 2, 1, "ranged", 1, targets=2),
    N("残雪", "atk", "走法", 1, 2, "melee", 1, no_higher=True, tags={"no_zettai"}),
    N("後の先", "eq"),
    N("陽炎", "sup", "刀術", 0, 1, timing="prehit", tags={"evade-2"}),
    N("狭霧", "eq"),
    # ハグレモノ
    N("影分身", "sup", "分身の術", 0, 1, timing="plot"),
    # 斜歯忍軍
    N("土竜吼", "atk", "掘削術", 2, 2, "melee", 1, tags={"mogura"}),
    N("機忍", "eq"),
    # 隠忍の血統（凶尾の【獣化】を含む）
    N("血旋渦", "atk", "異形化", 3, 1, "melee", 1),
    N("流星雨", "atk", "召喚術", 3, 3, "ranged", 1, targets=-1),
    N("鬼影", "eq"),
    N("獣化", "sup", "異形化", 0, 3, timing="turn"),
    N("吸精", "sup", "死霊術", 0, 1, timing="dealt"),
    # 比良坂機関
    N("魔琴", "atk", "遊芸", 3, 2, "ranged", 1, tags={"no_zettai"}),
    N("揺らし", "eq"),
    N("雀蜂", "atk", "人脈", 4, 2, "mass", 1, tags={"sv11", "suzume"}),
    N("神咒", "eq"),
    N("沈黙", "sup", "調査術", 0, 0, timing="none"),
    # 私立御斎学園
    N("武曲", "atk", "野戦術", 3, 2, "mass", 1, tags={"bukyoku"}),
    N("伏兵", "atk", "用兵術", 1, 1, "mass", 1, evade_mod=-2),
    N("戦場の極意", "eq"),
]}


def check_against_data():
    """種類・指定特技・間合・コストをデータと突き合わせ、食い違いを返す。"""
    kind_map = {"攻": "atk", "サ": "sup", "装": "eq"}
    bad = []
    for n in NINPO.values():
        es = [e for e in DATA["項目"] if e["名前"] == (n.data_name or n.name)
              and e["シート"] not in ("奥義", "背景", "忍具")]
        if not es:
            bad.append((n.name, "データにない"))
            continue
        ok = False
        for e in es:
            v = e["値"]
            sk = v.get("特技") or v.get("指定特技") or v.get("列3") or ""
            rg = v.get("間合") or v.get("列4") or "なし"
            co = v.get("コスト") or v.get("列5") or "なし"
            ki = kind_map.get(v.get("種類", ""), None)
            if ki is None:
                ki = {"汎用攻撃忍法": "atk", "汎用サポート忍法": "sup", "汎用装備忍法": "eq"}.get(e["シート"])
            want_rng = "なし" if n.kind != "atk" else str(n.rng)
            want_cost = "なし" if n.cost == 0 else str(n.cost)
            sk_ok = (n.skill == "" and sk in ("自由", "なし", "好きな器術", "好きな体術", "")) or sk == n.skill
            if ki == n.kind and sk_ok and rg == want_rng and co == want_cost:
                ok = True
        if not ok:
            bad.append((n.name, [e["値"] for e in es]))
    return bad


# ---- 奥義 ----------------------------------------------------------------
@dataclass(frozen=True)
class Ougi:
    kind: str                       # クリティカルヒット / 範囲攻撃 / 絶対防御 / 不死身 / 完全成功 / 判定妨害
    skill: str
    strengths: tuple = ()           # 強み（奥義開発）
    weaknesses: tuple = ()          # 弱み
    zeijaku: str = ""               # 【脆弱性】で選んだダメージ（melee / ranged）

    def has(self, w):
        return w in self.strengths or w in self.weaknesses


# 実装した強み・弱み（基本p159〜161。効果文はデータ）
IMPL_STRENGTHS = {"くらまし", "断ち", "撃ち", "貫き", "伸ばし", "乱れ", "定め", "目覚め", "張り",
                  "返し", "流し", "輝き", "瞬き", "揺らめき"}
IMPL_WEAKNESSES = {"回数制限", "発動条件", "威力低下", "射程低下", "人数限定", "回復低下", "体質異常",
                   "防御低下", "脆弱性", "分野限定"}


# ---- ビルド ----------------------------------------------------------------
@dataclass(frozen=True)
class Build:
    key: str
    label: str
    school: str
    tokui: str
    skills: tuple
    ninpo: tuple                    # 【接近戦攻撃】は含めない（全員が持つ）
    generic_skill: str              # 汎用攻撃の指定特技
    ougi: Ougi
    items: tuple = ("兵糧丸", "神通丸")
    sup_skill: dict = field(default_factory=dict)   # 「好きな器術」などの指定特技：{'痛打': '絡繰術'}
    overrides: dict = field(default_factory=dict)   # 特例修得の上書き：{'獣化': {'skill': '絡繰術', 'cost': 4}}
    plot_pref: tuple = (3,)          # 「決まった」動かし方のプロット。(1ラウンド目, 以降)
    shadow_pair: tuple = (2, 5)      # 【影分身】で置く2つ
    max_plot: int = 6                # 動かし方の上限（B' はプロット3まで）
    note: str = ""
    merits: tuple = ()               # 戦闘に効く長所：日々の訓練・防御訓練・多尾・風紀委員会・門下・護体:melee など

    def with_(self, **kw):
        return replace(self, **kw)


def O(kind, skill, s=(), w=(), **kw):
    return Ougi(kind, skill, tuple(s), tuple(w), **kw)


# 奥義開発の既定（強み1・弱み1）。3人戦で響きにくい弱みを選んだ
DEV = {
    "クリティカルヒット": (("断ち",), ("回数制限",)),
    "範囲攻撃": (("撃ち",), ("人数限定",)),
    "絶対防御": (("張り",), ("回数制限",)),
    "不死身": (("定め",), ("体質異常",)),
    "完全成功": (("瞬き",), ("分野限定",)),
    "判定妨害": (("揺らめき",), ("回数制限",)),
}


def dev(kind, skill, **kw):
    s, w = DEV[kind]
    return O(kind, skill, s, w, **kw)


BUILDS = {b.key: b for b in [
    Build("A", "鞍馬・春雷神槍", "鞍馬神流", "体術",
          ("骨法術", "手裏剣術", "刀術", "縄術", "対人術", "幻術"),
          ("春雷", "神槍", "後の先", "陽炎"), "縄術", dev("クリティカルヒット", "刀術"), plot_pref=(3,)),
    Build("B", "鞍馬・必中コンボ", "鞍馬神流", "体術",
          ("刀術", "砲術", "歩法", "絡繰術", "遁走術", "用兵術"),
          ("陽炎", "必中", "痛打", "頑健"), "歩法", dev("完全成功", "砲術"),
          sup_skill={"痛打": "絡繰術"}, plot_pref=(5,)),
    Build("C", "ハグレ・影分身爆破", "ハグレモノ", "忍術",
          ("分身の術", "隠形術", "潜伏術", "火術", "縄術", "対人術"),
          ("影分身", "爆破", "鎌鼬", "頑健"), "隠形術", dev("範囲攻撃", "分身の術"),
          plot_pref=(3,), shadow_pair=(2, 5)),
    Build("D", "ハグレ・分身クリヒ", "ハグレモノ", "忍術",
          ("分身の術", "隠形術", "変装術", "身体操術", "野戦術", "封術"),
          ("影分身", "頑健", "頑健", "忍鎌"), "身体操術", dev("クリティカルヒット", "分身の術"),
          plot_pref=(3,), shadow_pair=(2, 4)),
    Build("E", "斜歯・土竜吼獣化", "斜歯忍軍", "器術",
          ("掘削術", "絡繰術", "火術", "手裏剣術", "変装術", "幻術"),
          ("土竜吼", "機忍", "獣化", "頑健"), "火術", dev("判定妨害", "絡繰術"),
          overrides={"獣化": {"skill": "絡繰術", "cost": 4}}, plot_pref=(6, 3)),
    Build("F", "凶尾・血旋渦鬼影", "凶尾", "妖術",
          ("異形化", "死霊術", "幻術", "火術", "骨法術", "対人術"),
          ("血旋渦", "吸精", "獣化", "鬼影"), "骨法術", dev("クリティカルヒット", "異形化"),
          plot_pref=(4, 2)),
    Build("G", "比良坂・魔琴", "比良坂機関", "謀術",
          ("遊芸", "調査術", "流言の術", "縄術", "手裏剣術", "見敵術"),
          ("魔琴", "揺らし", "鎌鼬", "頑健"), "手裏剣術", dev("範囲攻撃", "流言の術"), plot_pref=(3,)),
    Build("H", "御斎・武曲伏兵", "私立御斎学園", "戦術",
          ("野戦術", "用兵術", "見敵術", "骨法術", "隠形術", "罠術"),
          ("武曲", "伏兵", "戦場の極意", "頑健"), "用兵術", dev("絶対防御", "野戦術"), plot_pref=(3,)),
    # 比較用
    Build("A'", "鞍馬・春雷神槍（絶対防御）", "鞍馬神流", "体術",
          ("骨法術", "手裏剣術", "刀術", "縄術", "対人術", "幻術"),
          ("春雷", "神槍", "後の先", "陽炎"), "縄術", dev("絶対防御", "刀術"), plot_pref=(3,)),
    Build("B'", "鞍馬・必中（低プロット運用）", "鞍馬神流", "体術",
          ("刀術", "砲術", "歩法", "絡繰術", "遁走術", "用兵術"),
          ("陽炎", "必中", "痛打", "頑健"), "歩法", dev("完全成功", "砲術"),
          sup_skill={"痛打": "絡繰術"}, plot_pref=(3,), max_plot=3),
    Build("E'", "斜歯・土竜吼鎌鼬痛打", "斜歯忍軍", "器術",
          ("掘削術", "絡繰術", "火術", "手裏剣術", "変装術", "幻術"),
          ("土竜吼", "鎌鼬", "痛打", "頑健"), "火術", dev("判定妨害", "絡繰術"),
          sup_skill={"痛打": "絡繰術"}, plot_pref=(3,)),
    Build("F'", "隠忍・血旋渦痛打不死身", "隠忍の血統", "妖術",
          ("異形化", "結界術", "幻術", "火術", "骨法術", "対人術"),
          ("血旋渦", "鬼影", "頑健", "痛打"), "骨法術", dev("不死身", "異形化"),
          sup_skill={"痛打": "火術"}, plot_pref=(2,)),
    Build("S", "比良坂・雀蜂スペ型", "公安隠密局", "謀術",
          ("人脈", "調査術", "対人術", "詐術", "歩法", "記憶術"),
          ("雀蜂", "凶手", "神咒", "沈黙"), "歩法", O("完全成功", "人脈", ("輝き",), ("分野限定",)),
          sup_skill={"凶手": "歩法"}, plot_pref=(3,)),
    Build("Z", "汎用だけ（対照）", "ハグレモノ", "忍術",
          ("分身の術", "隠形術", "変装術", "身体操術", "縄術", "封術"),
          ("頑健", "頑健", "忍鎌", "鎌鼬"), "身体操術", dev("範囲攻撃", "分身の術"), plot_pref=(2,)),
    # キャラ帳から（GM 専用。ここでは数字だけ）
    Build("K", "キャラ帳・鞍掛源十郎", "鞍馬神流", "体術",
          ("刀術", "骨法術", "走法", "歩法", "第六感", "意気"),
          ("春雷", "陽炎", "残雪", "後の先"), "刀術", O("クリティカルヒット", "刀術", ("断ち",), ("回数制限",)),
          plot_pref=(2,)),
]}

MAIN = ["A", "B", "C", "D", "E", "F", "G", "H"]
EXTRA = ["A'", "B'", "E'", "F'", "S", "Z", "K"]


def variant(key, new_key, label, **kw):
    b = BUILDS[key]
    return b.with_(key=new_key, label=label, **kw)


def swap_ninpo(b, old, new, key=None, label=None, **kw):
    ns = list(b.ninpo)
    i = ns.index(old)
    if new is None:
        ns.pop(i)
    else:
        ns[i] = new
    return b.with_(key=key or f"{b.key}[{old}→{new}]", label=label or f"{b.label}（{old}→{new}）",
                   ninpo=tuple(ns), **kw)


# ---------------------------------------------------------------------------
# 中忍頭（忍法5・特技6・奥義1、功績点5点）。中忍のビルドに5つ目の忍法と、
# 功績点5点ぶんの長所・忍具（忍具は2点で1つ）を足したもの。キーは「A5」のように 5 を付ける。
# 長所は鞍馬神流なら防御訓練が2点（下位流派の半額）。凶尾の多尾、御斎の風紀委員会は流派の長所。
CG_PLAN = {
    #  key: (5つ目の忍法, 長所, 足す忍具, 痛打などの指定特技)
    "A": ("頑健", ("防御訓練",), ("神通丸",), {}),
    "B": ("頑健", ("防御訓練",), ("神通丸",), {}),
    "C": ("頑健", ("日々の訓練",), (), {}),
    "D": ("鎌鼬", ("日々の訓練",), (), {}),
    "E": ("頑健", ("日々の訓練",), (), {}),
    "F": ("頑健", ("多尾",), ("兵糧丸",), {}),
    "G": ("頑健", ("日々の訓練",), (), {}),
    "H": ("頑健", ("風紀委員会",), ("兵糧丸",), {}),
    "F'": ("頑健", ("日々の訓練",), (), {}),
    "S": ("頑健", ("日々の訓練",), (), {}),
    "Z": ("痛打", ("日々の訓練",), (), {"痛打": "縄術"}),
    "K": ("頑健", ("防御訓練",), ("神通丸",), {}),
}


def cg(key, fifth=None, merits=None, items=None, new_key=None, label=None):
    """中忍のビルド key から中忍頭のビルドを作る。引数で一要素だけ変えられる。"""
    b = BUILDS[key]
    f0, m0, i0, sk = CG_PLAN[key]
    fifth = f0 if fifth is None else fifth
    merits = m0 if merits is None else merits
    items = i0 if items is None else items
    ss = dict(b.sup_skill)
    ss.update(sk)
    ninpo = b.ninpo + ((fifth,) if fifth else ())
    lab = label or (b.label + "／中忍頭")
    return b.with_(key=new_key or (key + "5"), label=lab, ninpo=ninpo, merits=tuple(merits),
                   items=b.items + tuple(items), sup_skill=ss)


CG_BUILDS = {k + "5": cg(k) for k in CG_PLAN}
CG_MAIN = [k + "5" for k in MAIN]
CG_EXTRA = [k + "5" for k in ("F'", "S", "Z", "K")]
BUILDS.update(CG_BUILDS)
