# 合わせ技：名前は二つの系統の組で決まり、効き目は「後の系統」で決まる
NAMES = {
 frozenset('機蟹'): '綾網', frozenset('機咫'): '岩戸織り', frozenset('機泉'): '経帷子', frozenset('機言'): '祝詞織り',
 frozenset('機火'): '縫い火', frozenset('機布'): '裁ち縫い', frozenset('機月'): '天の羽衣',
 frozenset('蟹咫'): '露網', frozenset('蟹泉'): '根の国', frozenset('蟹言'): '言縛り', frozenset('蟹火'): '糸火',
 frozenset('蟹布'): '蜘蛛切り', frozenset('蟹月'): '網の月',
 frozenset('咫泉'): '浄玻璃', frozenset('咫言'): '真言', frozenset('咫火'): '日鏡', frozenset('咫布'): '真経津の太刀',
 frozenset('咫月'): '水月',
 frozenset('泉言'): '事戸渡し', frozenset('泉火'): '神避り', frozenset('泉布'): '後手振り', frozenset('泉月'): '黄泉帰り',
 frozenset('言火'): '禍津火', frozenset('言布'): '言向け', frozenset('言月'): '月詠',
 frozenset('火布'): '焼太刀', frozenset('火月'): '不知火', frozenset('布月'): '三日月',
}
FIN = {  # 後の系統 → 効き目
 '機': 'nododge noresist +1',  # 次の行動を失う
 '蟹': 'nododge +2',           # かわせない
 '咫': 'nododge mark +1',      # かわせない＋眩み＋皆の的
 '泉': '+3 healall',           # 傷+3d10、与えた半分を仲間で分ける
 '言': 'pierce +2 seal',       # 装甲無視＋2d10、封じ
 '火': 'area +1',              # 相手の側全員に
 '布': 'pierce +4',            # 装甲無視＋4d10
 '月': 'nododge crit +2',      # かわせない、回る目-2
}
SANAMES = {'機': '産衣', '蟹': '縁網', '咫': '真澄', '泉': '魂結び', '言': '契り', '火': '産火', '布': '守り刀', '月': '月満ち'}
AW = {}
for k, n in NAMES.items():
    a, b = sorted(k)
    for x, y in ((a, b), (b, a)):
        AW[(x, y)] = (n, FIN[y])

for y, n in SANAMES.items():
    AW[('産', y)] = (n, FIN[y])
