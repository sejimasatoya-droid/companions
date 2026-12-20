# 試しのシナリオ「焼け寺の白火」を通しで回す
import statistics as S, random
BONDS = 5
from engine import R, roll, d10, Actor
from combat import Battle
from builds import *

def hinoko(i):
    a = Actor(f'火の粉{i}', 'foe', (2, 3, 1, 2), {'格闘': 2}, {}, (), 1, hp=22, armor=1, weapon=5, tags=('常夜',))
    a.threat = 9; return a

def kuzu(dan):
    k = kuzuhara(); return [k, wakaishu(1), wakaishu(2)]

def boss(dan, named=False):
    b = hakka(dan=dan)
    if named:
        b.techs.pop('火産霊', None); b.hp = b.maxhp = b.maxhp - 30
    return [b, hotsure(1), hotsure(2)]

def check(a, stat, sk, tn, extra=0):
    x = roll(a.st[stat] + a.bonus_dice() + extra)
    return x >= 0 and x + a.sk.get(sk, 0) >= tn

def rest(pcs, frac=0.5):
    for p in pcs:
        p.down = False
        p.hp = max(p.hp, 1)
        p.hp = min(p.maxhp, p.hp + int(p.maxhp * frac + 0.5))
        p.status = {}; p.scene_used = set()

def play(dan=2, kake0=40, mk_party=None, log=False, policy=None):
    pcs = (mk_party or party)(dan, kake=kake0)
    for p in pcs: p.bonds = BONDS
    L = []
    info = {'name': False, 'ally': False}
    # 場面1：聞き込み（縫い目の場面ではない）
    # 寺の記録（知＋調べ 9）、古老の話（心＋話術 9）、徴で写す（まひろ：欠け+3で自動）
    m = next(p for p in pcs if p.name == 'まひろ')
    got = sum([check(m, '知', '調べ', 9), check(pcs[0], '知', '推理', 9)])
    # 場面2：参道の火の粉
    b = Battle(pcs, [hinoko(i) for i in range(1, 5)], log=log, wait='none'); r1 = b.run(); L += b.lines
    if not r1['win']: return pcs, 'lose1', info, L
    rest(pcs, 0.3)
    # 寺の焼け跡で名を探す（縫い目の場面：+d10、律の黄泉で欠け+4 すると +1個）
    for p in pcs: p.kake += d10(1)
    rr = next(p for p in pcs if p.name == '律'); rr.kake += 4
    info['name'] = got >= 1 and check(rr, '心', '縁', 12, 1) or got >= 2
    # 場面3：葛原。話す（瀬島 心＋話術、名を知っていれば +1個）
    talk = check(pcs[0], '心', '話術', 12, 1 if info['name'] else 0)
    if not talk:
        b = Battle(pcs, kuzu(dan), log=log, wait='none'); r2 = b.run(); L += b.lines
        if not r2['win']: return pcs, 'lose2', info, L
        rest(pcs, 0.3)
    else:
        info['ally'] = True
    # 場面4：白火の禍
    foes = boss(dan, named=info['name'])
    b = Battle(pcs, foes, log=log, wait='none')
    if info['ally']:
        k = kuzuhara(); k.side = 'pc'; k.name = '刀根（味方）'; k.risk = 0; k.kake = k.kake0 = 0
        k.bonds = 0
        b.pcs.append(k); b.all.append(k)
    r3 = b.run(); L += b.lines
    if info['ally']:
        b.pcs.pop(); 
    if not r3['win']: return pcs, 'lose3', info, L
    return pcs, 'win', info, L

def kaerimichi(p):
    k = p.kake
    if k < 100:
        after = max(0, k - d10(p.bonds))
        return after, False
    after = k - d10(p.bonds)
    if after >= 100:
        after = k - d10(p.bonds * 2)
        if after >= 100: return after, True
    return after, False

def many(N=1000, **kw):
    out = {'win': 0, 'lost': 0, 'anylost': 0, 'endk': [], 'peak': [], 'name': 0, 'ally': 0, 'over100': 0}
    for _ in range(N):
        pcs, res, info, _ = play(**kw)
        out['win'] += res == 'win'; out['name'] += info['name']; out['ally'] += info['ally']
        lost_any = False
        for p in pcs:
            if p.name.startswith('刀根'): continue
            out['peak'].append(p.kake); out['over100'] += p.kake >= 100
            a, lost = kaerimichi(p)
            out['endk'].append(a); out['lost'] += lost; lost_any |= lost
        out['anylost'] += lost_any
    n4 = N * 4
    return dict(win=round(out['win'] / N, 3), name=round(out['name'] / N, 2), ally=round(out['ally'] / N, 2),
                peak=round(S.mean(out['peak']), 1), over100=round(out['over100'] / n4, 3),
                lost=round(out['lost'] / n4, 3), anylost=round(out['anylost'] / N, 3), endk=round(S.mean(out['endk']), 1))

if __name__ == '__main__':
    for k0 in (35, 45, 55):
        print(k0, many(N=600, kake0=k0))
