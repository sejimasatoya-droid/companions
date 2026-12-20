import sys; sys.path.insert(0,'.')
import builds; builds.use(True)
import scenario
from builds import *
scenario.BONDS=6
def mk_alt(sysname):
    def f(dan, kake=30):
        if sysname in ('蟹','産'): return party(dan, seshima=sysname, kake=kake)
        P = party(dan, kake=kake); a = alt_sys(sysname, dan); a.name='瀬島'; a.kake=a.kake0=kake; a.sk['推理']=2; a.sk['話術']=1; P[0]=a; return P
    return f
for s in ('蟹','産','火','布','言','月'):
    r = scenario.many(N=1000, kake0=30, mk_party=mk_alt(s))
    print(s, r['peak'], r['over100'], r['anylost'], r['endk'])
