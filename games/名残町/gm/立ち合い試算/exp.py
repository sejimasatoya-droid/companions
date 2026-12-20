import statistics as S, copy
from combat import Battle
from builds import *

def trial(mk_pcs, mk_foes, N=600, setup=None, **kw):
    res = []
    for _ in range(N):
        pcs = mk_pcs(); foes = mk_foes()
        if setup: setup(pcs, foes)
        b = Battle(pcs, foes, **kw); r = b.run()
        r['hplost'] = sum(p.maxhp - max(0, p.hp) for p in pcs) + 10 * r['unbound']
        res.append(r)
    out = dict(
        win=round(sum(r['win'] for r in res) / N, 3),
        rnd=round(S.mean(r['rounds'] for r in res), 2),
        kake=round(S.mean(S.mean(r['kake'].values()) for r in res), 1),
        kmax=round(S.mean(max(r['kake'].values()) for r in res), 1),
        hplost=round(S.mean(r['hplost'] for r in res), 1),
        down=round(S.mean(r['down'] for r in res), 2),
        unb=round(S.mean(r['unbound'] for r in res), 2),
        rev=round(S.mean(r['revived'] for r in res), 2),
    )
    return out, res

def fmt(name, o):
    return f"{name:<22} 勝{o['win']:.2f} 輪{o['rnd']:>4} 欠+{o['kake']:>5}(最大{o['kmax']:>5}) 傷{o['hplost']:>5} 倒{o['down']:.2f} 解{o['unb']:.2f} 返{o['rev']:.2f}"

ENC = {
  1: lambda: [hotsure(1), hotsure(2), hotsure(3)],
  2: lambda: [kuzuhara(), wakaishu(1), wakaishu(2)],
  3: lambda: [hakka(dan=3), hotsure(1), hotsure(2)],
}
