# 技ごとの効き目：同じ能力値の一人が、決まった組み合わせで3ラウンド攻める
import statistics as S
from engine import Actor, d10, roll
from combat import Battle, MAIN_ATK
from builds import pc

def dummy(i, hp=999, armor=4, body=3, sk=2):
    a = Actor(f'的{i}', 'foe', (body, 2, 2, 3), {'格闘': sk, '意志': 2}, {}, (), 1, hp=hp, armor=armor, weapon=0, tags=('常夜',))
    a.threat = 15; return a

def run(attacker_mk, main, pres, n_targets=1, N=3000, lv=2):
    tot = []; kk = []
    for _ in range(N):
        a = attacker_mk()
        foes = [dummy(i) for i in range(n_targets)]
        b = Battle([a], foes, wait='none')
        a.kake = a.kake0 = 50
        for _r in range(3):
            b.setup()
            b.do_attack(a, foes[0], main, pres, None)
            b.cleanup()
        tot.append(sum(999 - f.hp for f in foes)); kk.append(a.kake - 50)
    return S.mean(tot) / 3, S.mean(kk) / 3

def mk(st, sk, techs, sys):
    return lambda: pc('試', st, sk, dict(techs), (sys,), 2)

STD = ((2, 3, 2, 3), {'縁': 2, '格闘': 2})
BODY = ((3, 3, 1, 3), {'格闘': 3, '縁': 1})
rows = [
 ('素手（体2格闘2）', STD, {}, '汎', None, ()),
 ('素手（体3格闘3）', BODY, {}, '汎', None, ()),
 ('縫い止めLv2', STD, {'縫い止め': 2}, '機', '縫い止め', ()),
 ('縫い止め+千筋2', STD, {'縫い止め': 2, '千筋': 2}, '機', '縫い止め', ('千筋',)),
 ('絡め糸Lv2', STD, {'絡め糸': 2}, '蟹', '絡め糸', ()),
 ('日像Lv2', STD, {'日像': 2}, '咫', '日像', ()),
 ('黄泉戸喫Lv2', STD, {'黄泉戸喫': 2}, '泉', '黄泉戸喫', ()),
 ('黄泉戸喫+大神実', STD, {'黄泉戸喫': 2, '大神実': 1}, '泉', '黄泉戸喫', ('大神実',)),
 ('禍言Lv2', STD, {'禍言': 2}, '言', '禍言', ()),
 ('白火Lv2', STD, {'白火': 2}, '火', '白火', ()),
 ('白火+熾', STD, {'白火': 2, '熾': 1}, '火', '白火', ('熾',)),
 ('経津Lv2(体3)', BODY, {'経津': 2}, '布', '経津', ()),
 ('経津+ふつの音', BODY, {'経津': 2, 'ふつの音': 1}, '布', '経津', ('ふつの音',)),
 ('月弓Lv2', STD, {'月弓': 2}, '月', '月弓', ()),
 ('白火+糸を張る', STD, {'白火': 2, '糸を張る': 1}, '火', '白火', ('糸を張る',)),
 ('白火+冴え', STD, {'白火': 2, '冴え': 1}, '火', '白火', ('冴え',)),
]
if __name__ == '__main__':
    print(f"{'組み合わせ':<18}{'傷/輪':>7}{'欠/輪':>7}{'傷/欠':>7}")
    for name, (st, sk), techs, sys, main, pres in rows:
        d, k = run(mk(st, sk, techs, sys), main, pres, N=2000)
        print(f"{name:<18}{d:7.1f}{k:7.1f}{(d / k if k else 0):7.2f}")
    print('-- 火群（三体）')
    d, k = run(mk(*STD, {'白火': 2, '火群': 1}, '火'), '白火', ('火群',), n_targets=3, N=2000)
    print(f"{'白火+火群 三体':<18}{d:7.1f}{k:7.1f}{d/k:7.2f}")
