# 卓の人物と敵（試しの組み）
from engine import Actor

def pc(name, st, sk, techs, sys, dan=1, **kw):
    return Actor(name, 'pc', st, sk, techs, sys, dan, **kw)

# 段ごとに技を足す。技の Lv は {名前: Lv}
SIM_SK = ({'縁': 3, '格闘': 1, '知識': 2, '意志': 1}, {'縁': 2, '格闘': 2, '運動': 1, '意志': 2}, {'縁': 2, '調べ': 3, '観察': 2})
REAL_SK = ({'芸': 2, '観察': 1, '知識': 1, '意志': 2, '縁': 1}, {'運動': 1, '忍び': 1, '話術': 3, '縁': 2}, {'手先': 2, '調べ': 2, '推理': 2, '観察': 1})
SUMI_SK, RITSU_SK, MAHIRO_SK = REAL_SK
def use(real=True):
    global SUMI_SK, RITSU_SK, MAHIRO_SK
    SUMI_SK, RITSU_SK, MAHIRO_SK = REAL_SK if real else SIM_SK

def party(dan=1, seshima='蟹', alt=None, kake=30):
    """瀬島＋同行者3人。alt で系統を差し替えた組みも作れる"""
    P = []
    # 瀬島
    if seshima == '蟹':
        t = {'絡め糸': 2, '蜘蛛手': 1, '土隠り': 1, '糸を張る': 1}
        if dan >= 2: t.update({'八握脛': 1, '絡め糸': 3, '常夜開き': 1})
        if dan >= 3: t.update({'葛城の網': 1, '蜘蛛手': 2})
        P.append(pc('瀬島', (2, 3, 2, 3), {'縁': 2, '格闘': 1, '観察': 2, '推理': 2}, t, ('蟹',), dan))
    elif seshima == '産':
        t = {'玉の緒': 2, '守り結び': 1, '結び盾': 1, '糸を張る': 1}
        if dan >= 2: t.update({'魂留め': 1, '玉の緒': 3, '常夜開き': 1})
        if dan >= 3: t.update({'神産巣日': 1, '守り結び': 3})
        P.append(pc('瀬島', (2, 3, 2, 3), {'縁': 2, '格闘': 1, '観察': 2, '推理': 2}, t, ('産',), dan))
    # 澄：機織
    t = {'縫い止め': 2, '千筋': 1, '和妙の帳': 1, '糸を張る': 1}
    if dan >= 2: t.update({'返し縫い': 1, '千筋': 2, '常夜開き': 1})
    if dan >= 3: t.update({'天棚機': 1, '和妙の帳': 2})
    P.append(pc('澄', (2, 3, 2, 3), SUMI_SK, t, ('機',), dan))
    # 律：黄泉（＋布都に寄る）
    t = {'黄泉戸喫': 2, '千引の岩': 1, '大神実': 1, '冴え': 1}
    if dan >= 2: t.update({'巻き戻し': 1, '黄泉戸喫': 3, '常夜開き': 1})
    if dan >= 3: t.update({'黄泉比良坂': 1, '大神実': 2})
    P.append(pc('律', (3, 2, 2, 3), RITSU_SK, t, ('泉',), dan, weapon=0))
    # まひろ：八咫
    t = {'日像': 2, '真経津': 1, '鏡返し': 1, '糸を張る': 1}
    if dan >= 2: t.update({'岩戸開き': 1, '日像': 3, '常夜開き': 1})
    if dan >= 3: t.update({'八咫鏡': 1, '真経津': 2})
    P.append(pc('まひろ', (1, 3, 4, 2), MAHIRO_SK, t, ('咫',), dan))
    if alt:
        P = alt(P, dan)
    for p in P: p.kake = p.kake0 = kake
    return P

# ---- 他の系統の試し人物（同じ能力値で系統だけ替える） ----
def alt_sys(sysname, dan=1):
    st = (2, 3, 2, 3); sk = {'縁': 2, '格闘': 2, '意志': 1, '観察': 2}
    if sysname == '火':
        t = {'白火': 2, '熾': 1, '火群': 1, '糸を張る': 1}
        if dan >= 2: t.update({'火産霊': 1, '白火': 3, '常夜開き': 1})
        if dan >= 3: t.update({'火之迦具土': 1, '炫毘古': 1})
    elif sysname == '布':
        st = (3, 3, 1, 3); sk = {'格闘': 3, '縁': 1, '意志': 1, '運動': 2}
        t = {'経津': 2, '十束': 1, 'ふつの音': 1, '受け太刀': 1}
        if dan >= 2: t.update({'稜威雄走': 1, '経津': 3, '熊野祓い': 1})
        if dan >= 3: t.update({'天之尾羽張': 1, 'ふつの音': 2})
    elif sysname == '言':
        t = {'禍言': 2, '凪': 1, '言挙げ': 1, '糸を張る': 1}
        if dan >= 2: t.update({'一言主': 1, '禍言': 3, '常夜開き': 1})
        if dan >= 3: t.update({'天詔琴': 1, '言挙げ': 2})
    elif sysname == '月':
        t = {'月弓': 2, '月隠れ': 1, '朧': 1, '冴え': 1}
        if dan >= 2: t.update({'日月分け': 1, '月弓': 3, '常夜開き': 1})
        if dan >= 3: t.update({'夜の食国': 1, '朧': 2})
    return pc(sysname + '使い', st, sk, t, (sysname,), dan)

# ---- 敵 ----
def hotsure(i, strong=2):
    a = Actor(f'ほつれ{i}', 'foe', (2 + strong // 2, 2, 1, 2), {'格闘': strong}, {}, (), 1,
              hp=12 + strong * 8, armor=strong, weapon=2 + strong * 2, tags=('常夜',))
    a.threat = 8 + strong * 3; return a

def kuzuhara():
    a = Actor('刀根', 'foe', (4, 3, 2, 3), {'格闘': 3, '意志': 2, '縁': 2},
              {'経津': 2, '受け太刀': 2, '十束': 1, '稜威雄走': 1, '縁断ち': 1}, ('布',), 2, hp=55, armor=3, weapon=3)
    a.threat = 20; return a

def wakaishu(i):
    a = Actor(f'若い衆{i}', 'foe', (3, 2, 2, 2), {'格闘': 2}, {}, (), 1, hp=26, armor=1, weapon=5)
    a.threat = 11; return a

def tamaki():
    a = Actor('御厨環', 'foe', (2, 3, 3, 5), {'縁': 3, '話術': 3, '意志': 3},
              {'禍言': 3, '凪': 2, '言挙げ': 2}, ('言',), 3, hp=45, armor=0, weapon=0)
    a.threat = 18; return a

def hakka(n_pcs=4, dan=1):
    """焦げ法師：迦具土の禍。二回動く"""
    hp = {1: 90, 2: 130, 3: 170}[dan]
    a = Actor('焦げ法師', 'foe', (4, 3, 2, 4 + dan // 2), {'縁': 3, '格闘': 2},
              {'白火': min(3, 1 + dan), '熾': 1 + (dan >= 2), '火群': 1, '火産霊': 1}, ('火',), 3,
              hp=hp, armor=4, actions=2, tags=('常夜',))
    a.threat = 22; return a
