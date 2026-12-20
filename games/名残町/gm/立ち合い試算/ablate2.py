import sys
import builds; builds.use(True)
from exp import *
from scenario import boss
def ablate(dan, enc, N=700):
    base,_ = trial(lambda: party(dan, kake=40), enc, N=N, wait='none')
    print(fmt(f'全部あり', base))
    names = [(p.name, t) for p in party(dan) for t in p.techs]
    rows = []
    for who, tech in names:
        def mk(who=who, tech=tech):
            P = party(dan, kake=40)
            for p in P:
                if p.name == who: p.techs.pop(tech)
            return P
        o,_ = trial(mk, enc, N=N, wait='none')
        rows.append((who, tech, o))
    rows.sort(key=lambda r: -(r[2]['kake']-base['kake']))
    for who, tech, o in rows:
        print(f"{who}\t{tech}\t欠{o['kake']-base['kake']:+.1f}\t輪{o['rnd']-base['rnd']:+.2f}\t返{o['rev']-base['rev']:+.2f}\t傷{o['hplost']-base['hplost']:+.1f}")
if __name__ == '__main__':
    which = sys.argv[1]
    if which == 'boss2': ablate(2, lambda: boss(2))
    if which == 'boss3': ablate(3, lambda: boss(3))
    if which == 'kuzu': ablate(2, ENC[2])
