"""ソロ戦闘の難易度テスト（モンテカルロ）。主人公テランが1人で戦ったときの勝率を見る。

使い方（例）:
  cd dnd/rules && python3 -c "from sim import *; run('狼×2',1,lambda:WOLF(2))"

前提と簡略化:
- テランは《狩人の印》を最初の副アクションで付け、ロングボウで撃つ。隣接されたらショートソード
- HP が35%以下で《ヒーリング・ワード》→ 敵が隣にいなければ《キュア・ウーンズ》
- 2レベルから射撃の戦闘スタイル（+2）、3レベルからハンターの「巨人殺し」相当（+1d8）を仮定
- 5レベルの追加攻撃、地形・隠密の奇襲・《エンスネアリング・ストライク》は入れていない（実戦はこれより少し有利）
- 「負け」は HP 0（気絶）。死亡ではない
"""
import random, statistics, sys
R=random.randint
def d(n,s): return sum(R(1,s) for _ in range(n))
def d20(adv=0):
    a,b=R(1,20),R(1,20)
    return max(a,b) if adv>0 else min(a,b) if adv<0 else a

def teran(level):
    hp={1:12,2:20,3:28,4:36,5:44,6:52,7:60,8:68,9:76,10:84}[level]
    # 6レベル以上は〈月弦〉（+1）と習熟の伸びを入れる。追加攻撃はまだ数えない（実戦はもっと有利）
    tohit=7+(2 if level>=2 else 0) if level<=5 else (11 if level<=8 else 12)
    return dict(hp=hp,max=hp,ac=17,tohit=tohit,mtohit=7 if level<=5 else 8,dex=5,wis=4,
                slots={1:2,2:2,3:3,4:3,5:6,6:6,7:7,8:8,9:9,10:10}[level],hm=2 if level<5 else 3,hw=1,level=level,spd=35 if level<6 else 45)

def mk(name,ac,hp,atks,spd=30,init=1,reach=5,ranged=None,special=None,n=1):
    return [dict(name=f"{name}{i+1}",ac=ac,hp=hp,max=hp,atks=atks,spd=spd,init=init,reach=reach,
                 ranged=ranged,special=special or {},dist=None,slowed=False,web=0,charm_uses=3) for i in range(n)]

def fight(T,foes,start=60,confined=True,verbose=False):
    T=dict(T); T['slots']=T['slots']; restrained=False; charmed=None; prone=False
    hm_on=None; vex=False
    for f in foes: f['dist']=start; f['hp']=f['max']
    rounds=0; log=[]
    t_init=d20()+T['dex']
    order=sorted([('T',t_init)]+[(f['name'],d20()+f['init']) for f in foes],key=lambda x:-x[1])
    byname={f['name']:f for f in foes}
    while rounds<30:
        rounds+=1
        for who,_ in order:
            alive=[f for f in foes if f['hp']>0]
            if not alive: return dict(win=True,hp=T['hp'],rounds=rounds,slots=T['slots'],hw=T['hw'])
            if T['hp']<=0: return dict(win=False,hp=0,rounds=rounds,slots=T['slots'],hw=T['hw'])
            if who=='T':
                prone=False
                for f in foes: f['slowed']=False
                bonus=True
                # healing
                if T['hp']<=T['max']*0.35:
                    if T['hw']>0: T['hw']-=1; T['hp']=min(T['max'],T['hp']+d(2,4)+4); bonus=False
                    elif T['slots']>0 and not any(f['dist']<=f['reach'] and f['hp']>0 for f in alive) :
                        T['slots']-=1; T['hp']=min(T['max'],T['hp']+d(2,8)+4); continue
                if restrained:
                    # try to escape: Athletics (Str+0) DC13, or shoot with disadvantage
                    if d20()+0>=13: restrained=False
                    continue
                if charmed and byname[charmed]['hp']>0:
                    # can't attack charmer; attack others if any else lose turn
                    others=[f for f in alive if f['name']!=charmed]
                    if not others: continue
                    alive=others
                tgt=None
                if hm_on and byname[hm_on]['hp']>0 and byname[hm_on] in alive: tgt=byname[hm_on]
                else:
                    tgt=min(alive,key=lambda f:(f['hp'],f['dist']))
                    if bonus and (T['hm']>0 or T['slots']>0) :
                        if hm_on is None and T['hm']==0: T['slots']-=1
                        elif hm_on is None: T['hm']-=1
                        hm_on=tgt['name']; bonus=False
                adj=any(f['dist']<=5 for f in alive)
                if adj:
                    tgt=[f for f in alive if f['dist']<=5 and (hm_on==f['name'])] or [f for f in alive if f['dist']<=5]
                    tgt=tgt[0]
                    roll=d20(1 if vex else 0); vex=False
                    hit= roll==20 or (roll!=1 and roll+T['mtohit']>=tgt['ac'])
                    if hit:
                        dmg=d(2 if roll==20 else 1,6)+5
                        if hm_on==tgt['name']: dmg+=d(2 if roll==20 else 1,6)
                        if T['level']>=3 and tgt['hp']<tgt['max']: dmg+=d(1,8)
                        tgt['hp']-=dmg; vex=True
                else:
                    roll=d20()
                    hit= roll==20 or (roll!=1 and roll+T['tohit']>=tgt['ac'])
                    if hit:
                        dmg=d(2 if roll==20 else 1,8)+5
                        if hm_on==tgt['name']: dmg+=d(2 if roll==20 else 1,6)
                        if T['level']>=3 and tgt['hp']<tgt['max']: dmg+=d(1,8)
                        tgt['hp']-=dmg; tgt['slowed']=True
                if tgt['hp']<=0 and hm_on==tgt['name']: hm_on=None  # can move with a later bonus action (approximated by re-mark)
                if charmed and byname.get(charmed,{}).get('hp',0)<=0: charmed=None
            else:
                f=byname[who]
                if f['hp']<=0: continue
                spd=f['spd']-(10 if f['slowed'] else 0)
                sp=f['special']
                # web
                if sp.get('web') and not restrained and R(1,6)>=5 and f['dist']<=60:
                    if d20()+T['dex']+2<13: restrained=True
                    continue
                if sp.get('charm') and f['charm_uses']>0 and not charmed and R(1,2)==1:
                    f['charm_uses']-=1
                    if d20(1)+T['wis']<sp['charm']: charmed=f['name']
                    # still gets its attack (multiattack incl. spell)
                if f['ranged'] and f['dist']>f['reach'] and f['dist']<=f['ranged'][0]:
                    atk=[f['ranged'][1]]*f['ranged'][2]
                else:
                    if f['dist']>f['reach']:
                        f['dist']=max(f['reach'],f['dist']-spd)
                        if f['dist']>f['reach']:
                            continue
                    atk=f['atks']
                for (th,dn,ds,db,extra) in atk:
                    adv=1 if (restrained or prone) else 0
                    roll=d20(adv)
                    if roll==20 or (roll!=1 and roll+th>=T['ac']):
                        mult=2 if roll==20 else 1
                        dmg=d(dn*mult,ds)+db
                        if extra: dmg+=d(extra[0]*mult,extra[1])
                        T['hp']-=dmg
                        if charmed==f['name']: charmed=None
                        if sp.get('prone') and not prone: prone=True
                        if T['hp']<=0: break
    return dict(win=False,hp=T['hp'],rounds=rounds,slots=T['slots'],hw=T['hw'],timeout=True)

def run(label,level,foes_fn,start=60,N=4000):
    res=[fight(teran(level),foes_fn(),start) for _ in range(N)]
    w=[r for r in res if r['win']]
    p=len(w)/N
    hp=statistics.mean(r['hp'] for r in w) if w else 0
    used=statistics.mean((teran(level)['slots']-r['slots'])+(1-r['hw']) for r in w) if w else 0
    rd=statistics.mean(r['rounds'] for r in res)
    print(f"{label:46s} Lv{level} 勝率 {p*100:5.1f}%  勝ったときの残りHP {hp:4.1f}/{teran(level)['max']}  回復・スロット消費 {used:.1f}  平均{rd:.1f}ラウンド")

A=lambda th,n,s,b,extra=None:(th,n,s,b,extra)
WOLF=lambda n=1: mk('wolf',12,11,[A(4,1,6,2)],spd=40,init=2,special={'prone':1},n=n)
GSPI=lambda n=1: mk('giant spider',14,26,[A(5,1,8,3,(2,6))],init=3,special={'web':1},n=n)
GWS=lambda n=1: mk('giant wolf spider',13,11,[A(5,1,4,3,(2,4))],spd=40,init=3,n=n)
CULT=lambda n=1: mk('cultist',12,9,[A(3,1,4,2)],init=1,n=n)
DRY=lambda n=1,hp=22: mk('dryad',16,hp,[A(6,1,8,4)],init=1,reach=10,ranged=(60,A(6,1,6,4),1),special={'charm':14},n=n)
DRYW=lambda n=1: mk('dryad(弱)',13,22,[A(4,1,8,2)],init=1,reach=10,ranged=(60,A(4,1,6,2),1),special={'charm':12},n=n)
GBOSS=lambda n=1: mk('goblin boss',17,21,[A(4,1,6,2)]*2,init=2,ranged=(80,A(4,1,6,2),2),n=n)
BUG=lambda n=1: mk('bugbear',14,33,[A(4,2,6,2)],init=2,reach=10,ranged=(60,A(4,3,4,2),1),n=n)
BAND=lambda n=1: mk('bandit',12,11,[A(3,1,6,1)],init=1,ranged=(80,A(3,1,8,1),1),n=n)
SPY=lambda n=1: mk('spy',12,27,[A(4,1,6,2,(2,6))],init=2,ranged=(120,A(4,1,6,2,(2,6)),1),n=n)
SKEL=lambda n=1: mk('skeleton',14,13,[A(5,1,6,3)],init=2,ranged=(80,A(5,1,6,3),1),n=n)
ARM=lambda n=1: mk('animated armor',18,33,[A(4,1,6,2)]*2,spd=25,init=0,n=n)
KNIGHT=lambda n=1: mk('knight',18,52,[A(5,2,6,3,(1,8))]*2,init=0,ranged=(100,A(2,2,10,0,(1,8)),2),n=n)
FAN=lambda n=1: mk('cultist fanatic',13,44,[A(4,1,8,2,(2,6))],init=2,n=n)
TOUGH=lambda n=1: mk('tough',12,32,[A(4,1,6,2)],init=1,ranged=(100,A(3,1,10,1),1),n=n)
