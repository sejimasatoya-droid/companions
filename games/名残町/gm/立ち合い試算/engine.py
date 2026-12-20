# 名残町 立ち合い（戦闘）シミュレータ。技の効き目を確かめるためのもの（GM用の検算道具）
import random

R = random.Random()

def roll(n, crit=10):
    """n個のd10、いちばん大きい目。crit以上は振り足して+10。全部1は-1"""
    n = max(1, n); total = 0; first = True
    crit = max(7, crit)
    while True:
        r = [R.randint(1, 10) for _ in range(n)]
        if first and all(x == 1 for x in r):
            return -1
        first = False
        h = sum(1 for x in r if x >= crit)
        if h:
            total += 10; n = h
            if total > 150: return total
            continue
        return total + max(r)

def d10(n):
    return sum(R.randint(1, 10) for _ in range(max(0, n)))

# 技の数値。t: 主/前/小/受/構/常/場/章、c: 欠け率、L: 最大Lv、s: 系統、d: 段
T = {
 '糸を張る': ('汎', 1, '前', 2, 3), '冴え': ('汎', 1, '前', 2, 2), '踏みとどまる': ('汎', 1, '場', 5, 1),
 '常夜開き': ('汎', 2, '構', 10, 1), '鳥船': ('汎', 1, '小', 1, 1),
 # 機織
 '縫い止め': ('機', 1, '主', 3, 3), '千筋': ('機', 1, '前', 2, 3), '和妙の帳': ('機', 1, '受', 3, 3),
 '繕い': ('機', 1, '小', 3, 3), '返し縫い': ('機', 2, '受', 4, 1), '天棚機': ('機', 3, '章', 12, 1),
 # 笹蟹
 '絡め糸': ('蟹', 1, '主', 3, 3), '蜘蛛手': ('蟹', 1, '小', 2, 3), '土隠り': ('蟹', 1, '小', 2, 2),
 '八握脛': ('蟹', 2, '受', 4, 1), '葛城の網': ('蟹', 3, '章', 12, 1),
 # 産霊
 '守り結び': ('産', 1, '構', 3, 3), '結び盾': ('産', 1, '受', 3, 2), '魂留め': ('産', 1, '小', 3, 3),
 '生み結び': ('産', 1, '小', 4, 1), '玉の緒': ('産', 1, '主', 3, 3), '神産巣日': ('産', 3, '章', 12, 1),
 # 八咫
 '真経津': ('咫', 1, '小', 2, 3), '日像': ('咫', 1, '主', 3, 3), '鏡返し': ('咫', 1, '受', 5, 2),
 '岩戸開き': ('咫', 2, '小', 3, 1), '八咫鏡': ('咫', 3, '章', 12, 1),
 # 黄泉
 '黄泉戸喫': ('泉', 1, '主', 4, 3), '千引の岩': ('泉', 1, '受', 4, 3), '巻き戻し': ('泉', 1, '場', 6, 1),
 '大神実': ('泉', 1, '前', 2, 3), '黄泉比良坂': ('泉', 3, '章', 12, 1),
 # 言霊
 '凪': ('言', 1, '主', 4, 3), '禍言': ('言', 1, '主', 4, 3), '言挙げ': ('言', 1, '小', 3, 2),
 '一言主': ('言', 2, '場', 8, 1), '天詔琴': ('言', 3, '章', 12, 1),
 # 迦具土
 '白火': ('火', 1, '主', 3, 3), '火群': ('火', 1, '前', 4, 2), '熾': ('火', 1, '前', 2, 3),
 '炫毘古': ('火', 1, '構', 3, 3), '焚き付け': ('火', 1, '小', 2, 1), '火伏せ': ('火', 1, '受', 3, 2),
 '火産霊': ('火', 2, '場', 6, 1), '火之迦具土': ('火', 3, '章', 12, 1),
 # 布都
 '十束': ('布', 1, '小', 3, 1), '経津': ('布', 1, '主', 3, 3), 'ふつの音': ('布', 1, '前', 2, 2),
 '受け太刀': ('布', 1, '受', 2, 3), '熊野祓い': ('布', 1, '小', 3, 1), '稜威雄走': ('布', 2, '構', 4, 1),
 '縁断ち': ('布', 2, '主', 6, 1), '天之尾羽張': ('布', 3, '章', 12, 1),
 # 月読
 '月隠れ': ('月', 1, '小', 2, 3), '月弓': ('月', 1, '主', 3, 3), '朧': ('月', 1, '受', 3, 3),
 '変若水': ('月', 1, '場', 2, 2), '日月分け': ('月', 2, '主', 5, 1), '夜の食国': ('月', 3, '章', 12, 1),
}
def sysof(t): return T[t][0]
def cost(t): return T[t][3]

# 合わせ技：(先の系統, 後の系統) -> (名前, 効果)
AWASE = {
 ('機', '火'): ('縫い火', 'nododge+2'),
 ('蟹', '布'): ('蜘蛛切り', '+2'),
 ('咫', '火'): ('日鏡', 'area'),
 ('泉', '布'): ('黄泉路断ち', '+3'),
 ('月', '布'): ('月影', 'crit'),
 ('言', '火'): ('禍津火', 'pierce+2'),
 ('布', '機'): ('断ち縫い', 'noresist'),
 ('火', '布'): ('火断ち', '+2burn'),
 ('咫', '布'): ('真経津の太刀', '+2'),
 ('蟹', '火'): ('糸火', '+1burn'),
 ('機', '布'): ('縫い断ち', 'nododge'),
 ('月', '火'): ('月下の火', '+1'),
 ('咫', '月'): ('鏡の月弓', '+2'),
 ('蟹', '月'): ('網の月弓', 'nododge'),
}

class Actor:
    def __init__(self, name, side, st, sk, techs=None, sys=(), dan=1, hp=None, armor=0,
                 weapon=0, actions=1, kake=30, bonds=4, risk=1.0, tags=(), attack_skill=None):
        self.name, self.side = name, side
        self.st = dict(zip('体感知心', st)); self.sk = dict(sk)
        self.techs = dict(techs or {}); self.sys = tuple(sys); self.dan = dan
        self.maxhp = hp if hp else 20 + self.st['体'] * 3; self.hp = self.maxhp
        self.armor = armor; self.weapon = weapon; self.actions = actions
        self.kake = kake; self.kake0 = kake; self.bonds = bonds
        self.risk = risk; self.tags = set(tags)
        self.attack_skill = attack_skill  # ('体','格闘') など、徴を使わない攻撃
        self.status = {}; self.scene_used = set(); self.chapter_used = set()
        self.uses = {}; self.down = False; self.unbound = 0
        self.init = self.st['感'] * 2 + self.st['知']
        self.dmg_dealt = 0; self.healed = 0
        self.scene_round = set(); self.acted = False; self.threat = 12; self.revived = 0

    def has(self, t): return t in self.techs
    def lv(self, t):
        if t not in self.techs: return 0
        b = 2 if self.kake >= 160 else (1 if self.kake >= 100 else 0)
        if self.status.get('常夜') and sysof(t) in self.sys: b += 1
        return self.techs[t] + b
    def bonus_dice(self):
        if self.side != 'pc': return 0
        k = self.kake
        return 4 if k >= 130 else 3 if k >= 100 else 2 if k >= 80 else 1 if k >= 60 else 0
    def pay(self, t):
        self.kake += cost(t)
        self.uses[t] = self.uses.get(t, 0) + 1
    def alive(self): return not self.down
    def __repr__(self): return f"{self.name}({self.hp}/{self.maxhp} 欠{self.kake})"
