# 立ち合いの本体。技の効果、手番、受け、後始末、同行者と敵のAI
import random, itertools
from engine import R, roll, d10, T, AWASE, Actor, sysof, cost
from prob import p_beat, p_reach

from awase import AW
AWASE.clear(); AWASE.update(AW)

MAIN_ATK = {  # 主の技: (能力値, 技能, 攻撃力の式, 種類)
 '縫い止め': ('心', '縁', lambda L: 0, 'stitch'),
 '絡め糸': ('心', '縁', lambda L: L * 2, 'tangle'),
 '日像': ('心', '縁', lambda L: L * 2, 'dazzle'),
 '黄泉戸喫': ('心', '縁', lambda L: L * 2, 'drain'),
 '凪': ('心', '縁', lambda L: 0, 'seal'),
 '禍言': ('心', '縁', lambda L: L * 2, 'pierce'),
 '白火': ('心', '縁', lambda L: L * 2 + 2, 'fire'),
 '経津': ('体', '格闘', lambda L: L * 2, 'pierce_w'),
 '縁断ち': ('体', '格闘', lambda L: 2, 'seal_scene'),
 '月弓': ('心', '縁', lambda L: L * 2 + 2, 'moon'),
 '日月分け': ('心', '縁', lambda L: 0, 'separate'),
 '玉の緒': ('心', '縁', lambda L: 0, 'tama'),
}
PRE = ['糸を張る', '冴え', '千筋', '火群', '熾', 'ふつの音', '大神実']
ULTS = ['天棚機', '葛城の網', '神産巣日', '八咫鏡', '黄泉比良坂', '天詔琴', '火之迦具土', '天之尾羽張', '夜の食国']

class Battle:
    def __init__(self, pcs, foes, log=False, wait='slowest', awase=True, techs_on=True, ults=True, name=''):
        self.pcs = pcs; self.foes = foes; self.all = pcs + foes
        self.logon = log; self.lines = []; self.awase_on = awase; self.techs_on = techs_on
        self.tachikaeri = True; self.tokoyo = False; self.tokoyo_ok = True; self.wait = wait; self.ults_on = ults; self.round = 0; self.prev_actor = None
        self.hits_this_round = []  # (actor, target, sys)
        self.stats = {'awase': {}, 'tech_dmg': {}, 'ult': {}}
        for a in pcs:
            a.kake += d10(1)  # 縫い目の場面

    def log(self, s):
        if self.logon: self.lines.append(s)

    def side(self, a): return self.pcs if a.side == 'pc' else self.foes
    def other(self, a): return self.foes if a.side == 'pc' else self.pcs
    def live(self, lst): return [x for x in lst if x.alive() and not x.status.get('separated')]

    # ---------- 判定 ----------
    def dice(self, a, stat):
        n = a.st[stat] + a.bonus_dice()
        if a.status.get('dazzle'): n -= 2
        if a.status.get('bless'): n += a.status['bless']
        if a.status.get('nui_pen'): n -= a.status['nui_pen']
        return max(1, n)

    def dodge_pool(self, d):
        n = d.st['体'] + d.bonus_dice()
        if d.status.get('dazzle'): n -= 2
        if d.status.get('tangle'): n -= 2
        if d.status.get('kumode'): n -= d.status['kumode']
        if d.status.get('bless'): n += d.status['bless']
        return n, d.sk.get('格闘', 0) + d.sk.get('回避', 0)

    def can_tech(self, a): return self.techs_on and not a.status.get('seal')

    # ---------- ダメージ ----------
    def hurt(self, src, t, dmg, kind='', pierce=False):
        if t.down or dmg <= 0: return 0
        if t.status.get('kamui'):
            self.log(f"  {t.name}は神衣に守られて無傷"); return 0
        if not pierce: dmg -= t.armor + t.status.get('armor_b', 0)
        # 受けの技（ガード）
        dmg = self.guard(src, t, dmg)
        if dmg <= 0: return 0
        t.hp -= dmg; src.dmg_dealt += dmg
        self.log(f"  {t.name}に{dmg}点（残り{max(0,t.hp)}）")
        # 返し縫い
        for al in self.live(self.side(t)):
            if al.has('返し縫い') and self.can_tech(al) and 'kaeshi' not in al.scene_used and src.side != t.side:
                if al.side == 'pc' and al.kake > 150: continue
                al.pay('返し縫い'); al.scene_used.add('kaeshi')
                src.status['stitch'] = src.status.get('stitch', 0) + 1
                self.log(f"  {al.name}《返し縫い》：{src.name}を縫い止める")
                break
        if t.hp <= 0: self.fall(t)
        return dmg

    def guard(self, src, t, dmg):
        allies = self.live(self.side(t))
        threat = dmg
        # 守る側の候補：(技, 減らす量, 誰)
        opts = []
        for g in allies:
            if not self.can_tech(g) or 'guard' in g.scene_round: continue
            for tech, amt, selfonly in (('和妙の帳', 5, False), ('千引の岩', 6, False), ('結び盾', 5, False),
                                        ('受け太刀', 4, True), ('火伏せ', 5, False)):
                if g.has(tech) and (not selfonly or g is t):
                    opts.append((g.lv(tech) * amt, tech, g))
        if not opts: return dmg
        opts.sort(key=lambda x: -x[0])
        red, tech, g = opts[0]
        # 使うかどうか：減る量の価値 > 欠け率の重み
        if g.side == 'pc':
            lam = self.lam(g)
            danger = 1.5 if t.hp - dmg <= 0 else 1.0
            if min(red, dmg) * danger < lam * cost(tech) * 1.0: return dmg
        g.pay(tech); g.scene_round.add('guard')
        self.log(f"  {g.name}《{tech}》で{t.name}への傷を{red}減らす")
        return dmg - red

    def fall(self, t):
        t.hp = 0
        # 火産霊
        if t.has('火産霊') and 'hoho' not in t.scene_used and self.can_tech(t):
            t.pay('火産霊'); t.scene_used.add('hoho'); t.hp = 10
            self.log(f"  {t.name}《火産霊》：倒れかけて燃え上がる！")
            for e in self.live(self.other(t)):
                self.hurt(t, e, d10(3), 'fire')
            return
        if t.has('踏みとどまる') and 'fumi' not in t.scene_used:
            t.pay('踏みとどまる'); t.scene_used.add('fumi'); t.hp = 1
            self.log(f"  {t.name}《踏みとどまる》"); return
        if t.side == 'pc' and t.kake < 100 and self.tachikaeri:
            k = d10(1); t.kake += k; t.hp = d10(1); t.revived += 1
            self.log(f"  {t.name}は立ち返る（欠け率+{k}→{t.kake}、体力{t.hp}）"); return
        if t.side == 'pc' and t.bonds >= 3 and any(e.alive() for e in self.foes):
            t.bonds -= 1; t.unbound += 1; t.hp = 10
            self.log(f"  {t.name}は結いを一つほどいて立ち上がる（結い{t.bonds}）"); return
        t.down = True
        self.log(f"  {t.name}は倒れた")

    # ---------- 欠け率の重み ----------
    def lam(self, a):
        if a.side != 'pc': return 0.0
        k = a.kake
        base = 0.7 * a.risk
        if k >= 150: return base * 6
        if k >= 120: return base * 3
        if k >= 100: return base * 2
        if k >= 80: return base * 1.4
        return base

    # ---------- 期待値 ----------
    def ev_attack(self, a, t, main, pres, extra_dice=0, extra_add=0, crit_m=0, awase=None):
        """期待ダメージと命中率"""
        if main is None:
            stat, sk, atkf, kind = a.attack_skill or ('体', '格闘'), None, None, 'plain'
            stat, sk = a.attack_skill or ('体', '格闘')
            atk = a.weapon + a.status.get('weap_b', 0)
        else:
            stat, sk, atkf, kind = MAIN_ATK[main]
            atk = atkf(a.lv(main))
            if kind == 'pierce_w': atk += a.weapon + a.status.get('weap_b', 0)
            if main in ('経津', '縁断ち'): pass
        n = self.dice(a, stat) + extra_dice
        add = a.sk.get(sk, 0) + extra_add + t.status.get('mark', 0)
        crit = 10 - crit_m
        if a.status.get('crit_m'): crit -= a.status['crit_m']
        if main == '月弓': crit -= 1
        if a.status.get('kotoage'): add += a.status['kotoage']
        if a.status.get('hidden'): add += a.status['hidden']
        for p in pres:
            L = a.lv(p)
            if p == '糸を張る': n += L
            elif p == '冴え': crit -= L
            elif p == '千筋': atk += L * 3
            elif p == 'ふつの音': pass
        atk += a.status.get('atk_b', 0)
        if awase and 'crit' in awase[1]: crit -= 2
        nododge = a.status.get('hidden') or t.status.get('nui') or (awase and 'nododge' in awase[1])
        if nododge: dn, dadd = 0, 0
        else: dn, dadd = self.dodge_pool(t)
        if main in ('縫い止め', '凪', '日月分け', '縁断ち', '玉の緒') and not nododge:
            # 抗う：心＋意志
            rn = t.st['心'] + t.bonus_dice(); radd = t.sk.get('意志', 0)
            if rn + radd * 0.4 > dn + dadd * 0.4: dn, dadd = rn, radd
        ph, edice = p_beat(max(1, n), max(7, crit), add, max(0, dn), dadd)
        dmgdice = edice
        bonusd = 0
        for p in pres:
            if p == 'ふつの音': bonusd += a.lv(p)
            if p == '大神実' and '常夜' in t.tags: bonusd += a.lv(p)
        if awase and a.status.get('musubi'): bonusd += 2
        if t.status.get('tama') and main != '玉の緒': bonusd += t.status['tama']
        if awase:
            e = awase[1]
            for k in (4, 3, 2, 1):
                if f'+{k}' in e: bonusd += k; break
        pierce = kind in ('pierce', 'pierce_w') or (awase and 'pierce' in awase[1])
        if kind in ('stitch', 'seal', 'separate', 'tama') and atk == 0 and not bonusd:
            dmg = 0
        else:
            dmg = (dmgdice + bonusd) * 5.5 + atk - (0 if pierce else t.armor)
        return ph, max(0, dmg), (n, crit, add, dn, dadd, atk, bonusd, pierce, kind, nododge)

    def foe_threat(self, t):
        """敵が一回の大の行動で与えそうなダメージ"""
        return getattr(t, 'threat', 12) * (1 if t.actions == 1 else 1)

    # ---------- 手番 ----------
    def plan_pc(self, a):
        foes = [f for f in self.live(self.foes) if not f.status.get('hiddenfoe')]
        if not foes: return None
        lam = self.lam(a)
        best = None
        mains = [None]
        if self.can_tech(a):
            mains += [m for m in a.techs if m in MAIN_ATK]
        pres_av = [p for p in a.techs if p in PRE] if self.can_tech(a) else []
        if '火群' in pres_av and len(foes) < 2: pres_av.remove('火群')
        pre_sets = [()]
        for r in range(1, len(pres_av) + 1):
            pre_sets += list(itertools.combinations(pres_av, r))
        for t in foes:
            aw = self.awase_for(a, t)
            for m in mains:
                for ps in pre_sets:
                    if m is None and any(p in ('千筋',) for p in ps): continue
                    c = (cost(m) if m else 0) + sum(cost(p) for p in ps)
                    if m == '縫い止め' and t.status.get('nui'): continue
                    aw_use = aw.get(sysof(m)) if (m and aw) else None
                    ph, dmg, info = self.ev_attack(a, t, m, ps, awase=aw_use)
                    v = ph * dmg
                    if '火群' in ps or (aw_use and 'area' in aw_use[1]): v = ph * dmg * len(foes) * 0.8
                    kind = info[8]
                    thr = getattr(t, 'threat', 10)
                    if kind == 'stitch':
                        nt = min(len(foes), a.lv(m))
                        later = sum(1 for b in self.live(self.pcs) if not b.acted and b is not a)
                        v += ph * nt * (thr * 0.25 + later * 4)
                    if aw_use and 'noresist' in aw_use[1]: v += ph * thr
                    if kind == 'tangle': v += ph * 3
                    if kind == 'tama':
                        later = sum(1 for b in self.live(self.pcs) if not b.acted and b is not a)
                        v += ph * later * a.lv(m) * 5.5 * 0.6
                    if kind == 'dazzle': v += ph * thr * 0.35
                    if kind == 'drain': v += ph * dmg * 0.4
                    if kind == 'seal': v += ph * thr * 0.5 * (1 if t.techs else 0.1)
                    if kind == 'seal_scene': v += ph * thr * 1.2 * (1 if t.techs else 0.1)
                    if kind == 'separate': v += ph * thr * (1.2 if len(foes) > 1 else 0.3)
                    if '熾' in ps: v += ph * a.lv('熾') * 5.5 * 1.3
                    # 敵を倒しきれるなら加点
                    if dmg >= t.hp: v += ph * thr * 0.8
                    # 合わせ技の準備になる主の技（先の系統）
                    if m and self.awase_on and self.partner_follows(a, m, t): v += ph * 4
                    v -= lam * c
                    if best is None or v > best[0]:
                        best = (v, t, m, ps, aw_use)
        return best

    def awase_for(self, a, t):
        if not self.awase_on: return {}
        out = {}
        for (src, tg, sysx) in self.hits_this_round[-1:]:
            if tg is t and src is not a and src.side == a.side:
                for s2 in a.sys:
                    if (sysx, s2) in AWASE: out[s2] = AWASE[(sysx, s2)]
        return out

    def partner_follows(self, a, m, t):
        sx = sysof(m)
        for b in self.live(self.pcs):
            if b is a or b.acted: continue
            for s2 in b.sys:
                if (sx, s2) in AWASE: return True
        return False

    def minor_pc(self, a, target):
        lam = self.lam(a)
        if not self.can_tech(a): return
        allies = self.live(self.pcs)
        hurt = sorted(allies, key=lambda x: x.hp / x.maxhp)
        # 回復
        for tech, amt in (('魂留め', lambda L: L * 5), ('繕い', lambda L: (L + 1) * 5.5)):
            if a.has(tech):
                w = hurt[0]
                need = w.maxhp - w.hp
                gain = min(need, amt(a.lv(tech)))
                st_clear = tech == '魂留め' and any(w.status.get(s) for s in ('stitch', 'nui', 'nui_pen', 'burn', 'dazzle', 'tangle', 'seal'))
                if (gain + (8 if st_clear else 0)) * (1.6 if w.hp < 12 else 1) > lam * cost(tech) * 2 + 4:
                    a.pay(tech); w.hp += gain
                    if st_clear:
                        for s in ('stitch', 'nui', 'nui_pen', 'burn', 'dazzle', 'tangle', 'seal'): w.status.pop(s, None)
                    a.healed += gain
                    self.log(f"  {a.name}《{tech}》で{w.name}を{gain}点戻す"); return
        if a.has('熊野祓い') and 'kumano' not in a.scene_used:
            bad = sum(1 for w in allies for s in ('stitch', 'nui', 'nui_pen', 'burn', 'dazzle', 'tangle', 'seal') if w.status.get(s))
            if bad >= 2:
                a.pay('熊野祓い'); a.scene_used.add('kumano')
                for w in allies:
                    for s in ('stitch', 'nui', 'nui_pen', 'burn', 'dazzle', 'tangle', 'seal'): w.status.pop(s, None)
                self.log(f"  {a.name}《熊野祓い》：剣の音で皆が目を覚ます"); return
        if a.has('十束') and 'totsuka' not in a.scene_used:
            a.pay('十束'); a.scene_used.add('totsuka'); a.status['weap_b'] = 6
            self.log(f"  {a.name}《十束》：拳十個ぶんの刃が抜き放たれる"); return
        if a.has('生み結び') and 'umi' not in a.scene_used:
            best = max(allies, key=lambda x: x.dmg_dealt + x.weapon)
            a.pay('生み結び'); a.scene_used.add('umi'); best.status['weap_b'] = best.status.get('weap_b', 0) + 5
            self.log(f"  {a.name}《生み結び》で{best.name}の得物に力を結ぶ"); return
        if target is None: return
        if a.has('土隠り') and not a.status.get('hidden') and lam * cost('土隠り') < 5:
            a.pay('土隠り'); a.status['hidden'] = a.lv('土隠り') * 3
            self.log(f"  {a.name}《土隠り》：地に潜る"); return
        if a.has('月隠れ') and not a.status.get('hidden') and lam * cost('月隠れ') < 5:
            a.pay('月隠れ'); a.status['hidden'] = a.lv('月隠れ') * 2; a.status['crit_m'] = 1
            self.log(f"  {a.name}《月隠れ》：月の陰に消える"); return
        if a.has('真経津') and not target.status.get('mark') and lam * cost('真経津') < 6:
            a.pay('真経津'); target.status['mark'] = a.lv('真経津') * 2
            self.log(f"  {a.name}《真経津》：{target.name}の本当の形を映す"); return
        if a.has('蜘蛛手') and not target.status.get('kumode') and lam * cost('蜘蛛手') < 5:
            a.pay('蜘蛛手'); target.status['kumode'] = a.lv('蜘蛛手')
            self.log(f"  {a.name}《蜘蛛手》：{target.name}の足に糸を掛ける"); return
        if a.has('言挙げ'):
            ally = max((x for x in allies if x is not a and not x.acted), key=lambda x: x.dmg_dealt, default=None)
            if ally and lam * cost('言挙げ') < 5:
                a.pay('言挙げ'); ally.status['kotoage'] = a.lv('言挙げ') * 3; ally.status['kotoage_by'] = a
                self.log(f"  {a.name}《言挙げ》：「{ally.name}は外さない」"); return
        if a.has('焚き付け') and a.hp > 12:
            a.pay('焚き付け'); a.hp -= 3; a.status['bless'] = a.status.get('bless', 0) + 3; a.status['takitsuke'] = 1
            self.log(f"  {a.name}《焚き付け》：身を削って火を上げる"); return

    def use_ult(self, a):
        if not self.ults_on or not self.can_tech(a) or a.dan < 3: return False
        u = [x for x in a.techs if x in ULTS and x not in a.chapter_used]
        if not u: return False
        u = u[0]
        foes = self.live(self.foes); pcs = self.live(self.pcs)
        if not foes: return False
        boss = max(foes, key=lambda f: f.maxhp)
        # 使う時機：強い敵がいて、まだ体力が多い
        if boss.hp < 30 and len(foes) < 2 and u not in ('神産巣日',): return False
        if u == '神産巣日':
            downs = [p for p in self.pcs if p.down]
            lost = sum(p.maxhp - p.hp for p in pcs)
            if not downs and lost < 40: return False
        a.pay(u); a.chapter_used.add(u)
        self.stats['ult'][u] = self.stats['ult'].get(u, 0) + 1
        self.log(f"  ★{a.name}《{u}》")
        if u == '天棚機':
            for p in pcs: p.status['kamui'] = 1
            for f in foes: f.status['stitch'] = f.status.get('stitch', 0) + 1
        elif u == '葛城の網':
            for f in foes:
                f.status['tangle'] = 2; f.status['stitch'] = f.status.get('stitch', 0) + 1
            for p in pcs: p.status['dmg_b'] = 2
        elif u == '神産巣日':
            for p in self.pcs:
                if p.down: p.down = False
                p.hp = p.maxhp
                for s in ('stitch', 'nui', 'nui_pen', 'burn', 'dazzle', 'tangle', 'seal'): p.status.pop(s, None)
        elif u == '八咫鏡':
            for p in pcs: p.status['mirror'] = 1
        elif u == '黄泉比良坂':
            minions = [f for f in foes if f.maxhp < 60]
            if minions and boss.maxhp < 60:
                boss.hp = 0; self.fall(boss)
            elif minions and len(minions) >= 2:
                for f in minions[:2]: f.hp = 0; self.fall(f)
            else:
                self.hurt(a, boss, d10(8), pierce=True)
        elif u == '天詔琴':
            for f in foes: f.status['seal'] = 2; f.status['stitch'] = f.status.get('stitch', 0) + 1
            for p in pcs: p.status['bless'] = p.status.get('bless', 0) + 3
        elif u == '火之迦具土':
            ach = roll(self.dice(a, '心') + 3) + a.sk.get('縁', 0)
            for f in foes: self.hurt(a, f, d10(ach // 10 + 1 + 4) + 10)
            a.hp -= d10(2)
            if a.hp <= 0: self.fall(a)
        elif u == '天之尾羽張':
            ach = roll(self.dice(a, '体') + 5, 7) + a.sk.get('格闘', 0)
            self.hurt(a, boss, 2 * (d10(ach // 10 + 1) + a.weapon + a.status.get('weap_b', 0) + 10), pierce=True)
        elif u == '夜の食国':
            for p in pcs: p.status['bless_scene'] = 2
            for f in foes: f.status['dazzle'] = 3
        return True

    def do_attack(self, a, t, m, ps, aw_use):
        for p in ps: a.pay(p)
        if m: a.pay(m)
        ph, edmg, info = self.ev_attack(a, t, m, ps, awase=aw_use)
        n, crit, add, dn, dadd, atk, bonusd, pierce, kind, nododge = info
        name = m or '素手・得物'
        extra = (' + ' + '・'.join(ps)) if ps else ''
        awn = f" 〔合わせ技《{aw_use[0]}》〕" if aw_use else ''
        if a.status.get('hidden'): a.status.pop('hidden'); a.status.pop('crit_m', None)
        if a.status.get('kotoage'):
            by = a.status.pop('kotoage'); kb = a.status.pop('kotoage_by', None)
        else: kb = None
        x = roll(n, crit)
        ach = (x + add) if x >= 0 else -1
        self.log(f" {a.name}：《{name}》{extra}{awn} → {t.name}　達成値{ach if ach>=0 else 'ファンブル'}")
        # 鏡返し
        if t.has('鏡返し') and self.can_tech(t) and a.side != t.side and (t.side != 'pc' or self.lam(t) * 5 < 8 + edmg * 0.3):
            t.pay('鏡返し')
            r = roll(self.dice(t, '心')) + t.sk.get('縁', 0)
            if r >= ach:
                self.log(f"  {t.name}《鏡返し》達成値{r}：撥ね返す！")
                t, a = a, t
                if kind in ('stitch',): t.status['nui'] = 1; t.status['nui_pen'] = 2; return
                dmg = d10(max(0, ach) // 10 + 1) + atk
                self.hurt(a, t, dmg, pierce=pierce); return
        if t.status.get('mirror') and a.side != t.side:
            self.log(f"  八咫鏡が{t.name}への一撃を映し返す")
            dmg = d10(max(0, ach) // 10 + 1) + atk
            self.hurt(t, a, dmg, pierce=pierce); return
        # 回避
        if ach < 0: kb and self.kotoage_fail(kb); return
        area = '火群' in ps or (aw_use and 'area' in aw_use[1])
        if area:
            # 範囲：一人ずつかわす。状態は狙った相手にだけ
            dice = max(0, ach) // 10 + 1 + bonusd + a.status.get('dmg_b', 0)
            dmg = d10(dice) + atk
            hit_main = False
            for tt in self.live(self.other(a)):
                nd = nododge or tt.status.get('nui')
                if not nd and self.try_dodge(a, tt, ach, edmg, None): continue
                if tt is t: hit_main = True
                got = self.hurt(a, tt, dmg, pierce=pierce)
                key = m or 'plain'
                self.stats['tech_dmg'][key] = self.stats['tech_dmg'].get(key, 0) + got
                if '熾' in ps and tt is t: tt.status['burn'] = (a.lv('熾'), 2)
            if hit_main and m: self.hits_this_round.append((a, t, sysof(m)))
            if aw_use and hit_main: self.stats['awase'][aw_use[0]] = self.stats['awase'].get(aw_use[0], 0) + 1
            if not hit_main and kb: self.kotoage_fail(kb)
            return
        if not nododge and self.try_dodge(a, t, ach, edmg, kb):
            return
        # 当たった
        if m: self.hits_this_round.append((a, t, sysof(m)))
        if aw_use:
            self.stats['awase'][aw_use[0]] = self.stats['awase'].get(aw_use[0], 0) + 1
        if aw_use and 'noresist' in aw_use[1]:
            t.status['stitch'] = t.status.get('stitch', 0) + 1
            self.log(f"  {t.name}は縫い留められ、次の行動を失う")
        if kind == 'stitch':
            t.status['nui'] = 1; t.status['nui_pen'] = 2
            self.log(f"  {t.name}は縫い止められた（かわせない・次の判定 d10-2）")
            if m and a.lv(m) >= 2:
                others = [f for f in self.live(self.other(a)) if f is not t and not f.status.get('nui')][:a.lv(m) - 1]
                for o in others:
                    o.status['nui'] = 1; o.status['nui_pen'] = 2; self.log(f"  {o.name}も縫い止められた")
        if kind == 'tangle': t.status['tangle'] = 2
        if kind == 'tama': t.status['tama'] = a.lv(m); self.log(f"  {t.name}の玉の緒が結ばれた（仲間の傷 +{a.lv(m)}d10）")
        if kind == 'dazzle': t.status['dazzle'] = 2
        if kind == 'seal': t.status['seal'] = 2
        if kind == 'seal_scene': t.status['seal'] = 99
        if kind == 'drain': t.status['slow'] = 1
        if kind == 'separate':
            t.status['separated'] = 2; self.log(f"  {t.name}は日と月の間に引き離された"); return
        if '熾' in ps: t.status['burn'] = (a.lv('熾'), 2)
        if aw_use and 'mark' in aw_use[1]: t.status['dazzle'] = 3; t.status['mark'] = max(3, t.status.get('mark', 0))
        if aw_use and 'seal' in aw_use[1]: t.status['seal'] = max(2, t.status.get('seal', 0))
        if kind in ('stitch', 'seal', 'separate', 'tama') and atk == 0 and bonusd == 0: return
        dice = max(0, ach) // 10 + 1 + bonusd + a.status.get('dmg_b', 0)
        dmg = d10(dice) + atk
        targets = [t]
        if '火群' in ps or (aw_use and 'area' in aw_use[1]):
            targets = self.live(self.other(a))
        for tt in targets:
            got = self.hurt(a, tt, dmg, pierce=pierce)
            key = m or 'plain'
            self.stats['tech_dmg'][key] = self.stats['tech_dmg'].get(key, 0) + got
            if kind == 'drain' and got > 0:
                h = got // 2; a.hp = min(a.maxhp, a.hp + h)
            if aw_use and 'healall' in aw_use[1] and got > 0:
                for al in self.live(self.side(a)): al.hp = min(al.maxhp, al.hp + got // 2 // max(1, len(self.live(self.side(a)))) + 1)

    def try_dodge(self, a, t, ach, edmg, kb):
        dn2, dadd2 = self.dodge_pool(t)
        if t.side == 'pc' and t.has('朧') and self.can_tech(t) and self.lam(t) * 3 < edmg * 0.5:
            t.pay('朧'); dn2 += t.lv('朧')
            self.log(f"  {t.name}《朧》で輪郭がぼやける")
        if dn2 <= 0: return False
        r = roll(max(1, dn2)) + dadd2
        if r >= ach:
            self.log(f"  {t.name}がかわす（{r}）")
            if kb: self.kotoage_fail(kb)
            if t.has('八握脛') and self.can_tech(t) and 'yatsuka' not in t.scene_round:
                t.pay('八握脛'); t.scene_round.add('yatsuka'); a.status['tangle'] = 2
                self.log(f"  {t.name}《八握脛》：長い脛で絡め返す")
                self.hurt(t, a, d10(2))
            return True
        return False

    def kotoage_fail(self, by):
        by.kake += 5; self.log(f"  言挙げが外れ、{by.name}の欠け率+5")

    def plan_foe(self, f):
        pcs = self.live(self.pcs)
        pcs = [p for p in pcs if not p.status.get('hidden')] or self.live(self.pcs)
        if not pcs: return None
        # 弱っている者、または徴の強い者を狙う
        t = min(pcs, key=lambda p: (p.hp - (6 if p.dmg_dealt > 20 else 0) + R.random() * 8))
        m = None; ps = ()
        if self.can_tech(f):
            mains = [x for x in f.techs if x in MAIN_ATK]
            if mains:
                m = max(mains, key=lambda x: f.lv(x))
                if m == '縁断ち' and (t.status.get('seal') or 'endachi' in f.scene_used):
                    m = [x for x in mains if x != '縁断ち'][0] if len(mains) > 1 else None
                if m == '縁断ち': f.scene_used.add('endachi')
            ps = tuple(p for p in f.techs if p in PRE and (p != '火群' or (len(pcs) >= 2 and 'gunbi' not in f.scene_round)))
            if '火群' in ps: f.scene_round.add('gunbi')
        return (0, t, m, ps, None)

    def take_turn(self, a):
        a.acted = True
        if self.hits_this_round and self.hits_this_round[-1][0] is not self.prev_actor:
            self.hits_this_round = []
        self.prev_actor = a
        if not a.alive() or a.status.get('separated'): return
        acts = a.actions
        for i in range(acts):
            if a.down: return
            if a.status.get('stitch'):
                a.status['stitch'] -= 1
                if a.status['stitch'] <= 0: a.status.pop('stitch')
                self.log(f" {a.name}は縫い止められて動けない"); continue
            if not self.live(self.other(a)): return
            if a.side == 'pc':
                if i == 0 and self.use_ult(a):
                    continue
                plan = self.plan_pc(a)
                if plan is None: return
                v, t, m, ps, aw = plan
                if i == 0: self.minor_pc(a, t)
                plan = self.plan_pc(a)  # 小の行動のあとで考え直す
                if plan is None: return
                v, t, m, ps, aw = plan
            else:
                plan = self.plan_foe(a)
                if plan is None: return
                v, t, m, ps, aw = plan
                if i == 0 and a.has('十束') and 'totsuka' not in a.scene_used:
                    a.scene_used.add('totsuka'); a.status['weap_b'] = 6
                    self.log(f" {a.name}《十束》")
            self.do_attack(a, t, m, ps, aw)
            a.status.pop('nui_pen', None)
            if a.status.get('takitsuke'):
                a.status['bless'] -= 3; a.status.pop('takitsuke')

    # ---------- ラウンド ----------
    def order(self):
        acts = [x for x in self.all if x.alive()]
        def init(x):
            v = x.init + (10 if x.status.get('isu') else 0) - (5 if x.status.get('slow') else 0)
            return v + R.random() * 0.1
        acts.sort(key=init, reverse=True)
        if not self.awase_on or self.wait == 'none': return acts
        # 待機：仲間が続けて動けるよう、速い者が遅い者の所まで下がる
        pcs = [x for x in acts if x.side == 'pc' and self.can_tech(x)]
        if len(pcs) < 2: return acts
        PRI = {'咫': 0, '蟹': 1, '機': 2, '言': 3, '月': 4, '産': 4, '泉': 5, '火': 6, '布': 7}
        anchor = pcs[-1] if self.wait == 'slowest' else pcs[1]
        block = [p for p in pcs if acts.index(p) <= acts.index(anchor)]
        rest = [x for x in acts if x not in block]
        block.sort(key=lambda p: PRI.get(p.sys[0], 4))
        # anchor の元の位置に塊を置く
        pos = 0
        for i, x in enumerate(acts):
            if x is anchor: break
            if x not in block: pos += 1
        return rest[:pos] + block + rest[pos:]

    def setup(self):
        # 構え
        for a in self.live(self.all):
            a.scene_round = set()
            if not self.can_tech(a): continue
            lam = self.lam(a)
            if a.has('常夜開き') and not self.tokoyo and a.dan >= 2 and (a.side != 'pc' or lam < 1.0) and self.tokoyo_ok:
                a.pay('常夜開き'); self.tokoyo = True
                for x in self.all: x.status['常夜'] = 1
                self.log(f" {a.name}《常夜開き》：あたりが常夜に沈む（場の全員の系統の技 Lv+1）")
            if a.has('炫毘古') and (a.side != 'pc' or lam * 3 < 6):
                a.pay('炫毘古'); a.status['atk_b'] = a.lv('炫毘古') * 3
            if a.has('稜威雄走') and (a.side != 'pc' or lam * 4 < 6):
                a.pay('稜威雄走'); a.status['isu'] = 1; a.status['crit_m'] = a.status.get('crit_m', 0) + 1
            if a.has('守り結び'):
                tgt = max(self.live(self.side(a)), key=lambda x: x.dmg_dealt + (5 if x is not a else 0))
                if a.side != 'pc' or lam * 3 < 5:
                    a.pay('守り結び'); tgt.status['bless'] = tgt.status.get('bless', 0) + a.lv('守り結び'); tgt.status['musubi'] = 1
                    tgt.status['bless_r'] = tgt.status.get('bless_r', 0) + a.lv('守り結び')
        for a in self.all:
            if a.status.get('bless_scene'):
                a.status['bless'] = a.status.get('bless', 0) + a.status['bless_scene']
                a.status['bless_r'] = a.status.get('bless_r', 0) + a.status['bless_scene']

    def cleanup(self):
        for a in self.all:
            if not a.alive(): continue
            if a.status.get('burn'):
                lv, r = a.status['burn']
                dmg = d10(lv)
                self.log(f"  {a.name}は焼けて{dmg}点")
                a.hp -= dmg
                if a.hp <= 0: self.fall(a)
                if r <= 1: a.status.pop('burn')
                else: a.status['burn'] = (lv, r - 1)
            for s in ('tangle', 'dazzle', 'seal', 'separated'):
                if a.status.get(s):
                    a.status[s] -= 1
                    if a.status[s] <= 0: a.status.pop(s)
            for s in ('mark', 'kumode', 'kamui', 'mirror', 'isu', 'slow', 'atk_b', 'dmg_b', 'nui', 'musubi', 'tama'):
                a.status.pop(s, None)
            if a.status.get('bless_r'):
                a.status['bless'] -= a.status.pop('bless_r')
                if a.status['bless'] <= 0: a.status.pop('bless')
            if a.status.get('crit_m') and not a.status.get('hidden'): a.status.pop('crit_m')
        self.hits_this_round = []

    def run(self, max_rounds=12):
        while self.round < max_rounds:
            self.round += 1
            self.log(f"―― 第{self.round}ラウンド ――")
            self.setup()
            for a in self.all: a.acted = False
            for a in self.order():
                if a.alive() and not a.acted:
                    self.take_turn(a)
                if not self.live(self.foes) and not any(f.status.get('separated') and f.alive() for f in self.foes): break
                if not any(p.alive() for p in self.pcs): break
            self.cleanup()
            foes_alive = [f for f in self.foes if f.alive()]
            if not foes_alive: return self.result(True)
            if not any(p.alive() for p in self.pcs): return self.result(False)
        return self.result(False, timeout=True)

    def result(self, win, timeout=False):
        return {
            'win': win, 'timeout': timeout, 'rounds': self.round,
            'kake': {p.name: p.kake - p.kake0 for p in self.pcs},
            'down': sum(1 for p in self.pcs if p.down),
            'unbound': sum(p.unbound for p in self.pcs),
            'uses': {p.name: dict(p.uses) for p in self.pcs},
            'dealt': {p.name: p.dmg_dealt for p in self.pcs},
            'awase': dict(self.stats['awase']), 'tech_dmg': dict(self.stats['tech_dmg']),
            'ult': dict(self.stats['ult']),
            'hp_left': {p.name: max(0, p.hp) for p in self.pcs},
            'revived': sum(p.revived for p in self.pcs),
        }
