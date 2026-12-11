"""3人（以上）のバトルロイヤルを1回まわすエンジン。クライマックス型：【生命力】0 で行動不能、最後の1人が勝ち。

流れ（ラウンドごと）：
  プロット（【影分身】はここ）→ 公開 → 高い順に手番（同じ値は同時）→ ラウンドの終了（兵糧丸・不死身・逆凪の解除）
ダメージ・逆凪・変調・攻撃の成功にともなう効果（【土竜吼】の移動）は、rules.damage_timing に従って
「同じプロット値の全員の処理の後」か「ラウンドの全員の処理の後」に適用する。
"""
import itertools
import math
import random
from dataclasses import dataclass, field, replace as dc_replace

from .core import BUNYA, SKILL_COL, P2, target_number, p_check, p_land, p_evade, norm_sv
from .model import NINPO, Ougi
from .rules import DEFAULT

HENCHO = {1: "故障", 2: "マヒ", 3: "重傷", 4: "行方不明", 5: "忘却", 6: "呪い"}
MASS_VALUE = 0.5          # 変調1つの値打ち（【生命力】換算。H14d の目安）
JUKA_VALUE = 1.5          # 【獣化】が通ったときの値打ち（以降の打点+1 の見込み）
E_MAX_D6 = {b: sum(max(b, d) for d in range(1, 7)) / 6 for b in range(0, 8)}


@dataclass
class Dmg:
    target: "Fighter"
    src: "Fighter"
    pts: list = field(default_factory=list)   # [(割り振り 'rnd'/'chs', 種類 'melee'/'ranged'/'ougi')]
    mass: int = 0
    mass_choose: int = 0
    no_zettai: bool = False
    pierce: bool = False       # 【貫き】
    cause: str = "攻撃"
    on_dealt: object = None    # 【吸精】を持つ攻撃者


class Fighter:
    def __init__(self, idx, build, policy, rules, battle):
        self.i = idx
        self.b = build
        self.pol = policy
        self.rules = rules
        self.bt = battle
        names = list(build.ninpo) + ["接近戦攻撃"]
        if rules.generic_free == "all3":
            for g in ("射撃戦攻撃", "集団戦攻撃"):
                if g not in names:
                    names.append(g)
        self.ninpo_names = names
        self.np = {}
        for n in names:
            base = NINPO[n]
            sk = base.skill
            if not sk:
                sk = build.sup_skill.get(n, build.generic_skill) if base.kind != "eq" else ""
            nn = dc_replace(base, skill=sk)
            if n in build.overrides:
                nn = dc_replace(nn, **build.overrides[n])
            self.np[n] = nn
        og = build.ougi
        if not rules.ougi_dev:
            og = Ougi(og.kind, og.skill)
        elif not rules.ninzu_gentei_ok and "人数限定" in og.weaknesses:
            og = dc_replace(og, weaknesses=tuple("射程低下" if w == "人数限定" else w for w in og.weaknesses))
        self.ougi = og
        # 【回数制限】：メインフェイズで使った分も数える（瀬島の決めたこと）
        self.main_spent = rules.main_uses if og.has("回数制限") else 0
        self.learned = list(build.skills)
        # 追加の【生命力】
        self.slot_src = []      # 忍法ごとの追加スロット数
        g = 0
        for n in build.ninpo:
            if n == "頑健":
                self.slot_src.append((n, 2 if g == 0 else 1))
                g += 1
            elif n == "忍鎌":
                self.slot_src.append((n, 1))
        if "日々の訓練" in build.merits:
            self.slot_src.append(("日々の訓練", 1))
        self.extra_max = sum(v for _, v in self.slot_src)
        self.col = [True] * 6
        self.extra = self.extra_max
        self.max_hp = 6 + self.extra_max
        self.items = list(build.items)
        self.status = {}        # 変調 → 数
        self.paralyzed = []     # マヒの特技
        self.cursed = []        # 呪いの忍法
        self.active = True
        self.plot = 0
        self.gyaku = False
        self.gyaku_pending = False
        self.cost_used = 0
        self.used = set()
        self.acted = False
        self.extra_at = None
        self.juka = False
        self.mezame = False
        self.kama_used = False
        self.minus1 = False
        self.ougi_uses = 0
        self.ougi_round = False
        self.known_by = set()
        self.hit_by_last = set()
        self.hit_by_now = set()
        self.ls_mode = False
        self.hist = []
        self._ver = 0
        self._tn = {}
        # 分野の値打ち（失うならどこからか）
        imp = set()
        for n in names:
            if self.np[n].kind in ("atk", "sup") and self.np[n].skill:
                imp.add(self.np[n].skill)
        self.col_value = [0.0] * 6
        for s in self.learned:
            self.col_value[SKILL_COL[s]] += 1 + (2 if s in imp else 0)
        # 統計
        self.st = dict(gyaku=0, gyaku_plots=[], plots=[], dealt=0.0, taken=0.0, ougi_used=0, ougi_broken=0,
                       ko_round=None, ko_by=None, ko_cause=None, first_hit_round=None, shadow=0)

    # ---- 状態 ----
    def hp(self):
        return sum(self.col) + self.extra

    def has(self, n):
        return n in self.np and n not in self.cursed

    def eq(self, n):
        return self.has(n) and self.np[n].kind == "eq"

    def bases(self):
        if self.ls_mode:
            return list(self.learned)
        return [s for s in self.learned if self.col[SKILL_COL[s]] and s not in self.paralyzed]

    def tn(self, skill):
        k = (skill, self._ver)
        v = self._tn.get(k)
        if v is None:
            v = target_number(skill, self.bases(), self.b.tokui)
            self._tn[k] = v
        return v

    def touch(self):
        self._ver += 1
        if len(self._tn) > 200:
            self._tn.clear()

    def fv(self):
        if self.bt.phase != "attack":
            return 2
        return max(2, self.plot) if self.rules.fumble_min2 else self.plot

    def merit(self, m):
        return m in self.b.merits

    def cap(self):
        """そのラウンドに使える忍法のコストの上限（プロット値＋長所）。"""
        c = self.plot
        if self.b.merits:
            if "風紀委員会" in self.b.merits and getattr(self.bt, "round", 2) == 1:
                c += 2
            if "多尾" in self.b.merits:
                c += self.extra
        return c

    def guard_mod(self, a, f):
        """目標としての回避の修正（長所）。a：攻撃忍法、f：攻撃する側。"""
        if not self.b.merits and not f.b.merits:
            return 0
        m = 1 if ("護体:" + a.dtype) in self.b.merits else 0
        if a.dtype == "mass" and "門下" in f.b.merits:
            m -= 1
        return m

    def gmod(self):
        return (1 if self.eq("戦場の極意") else 0) - (1 if self.minus1 else 0)

    def can_item(self, it):
        return it in self.items and "故障" not in self.status and not self.ls_mode

    def opponents(self):
        return [o for o in self.bt.f if o is not self and o.active]

    def ougi_ok(self):
        og = self.ougi
        if self.ougi_round:
            return False
        if og.has("回数制限") and self.ougi_uses + self.main_spent >= 2:
            return False
        if og.has("発動条件") and og.kind != "不死身" and self.hp() > 3:
            return False
        return True


class Battle:
    def __init__(self, builds, policies, rules=DEFAULT, rng=None, ev_cache=None):
        self.rng = rng or random.Random()
        self.rules = rules
        self.f = [Fighter(i, b, p, rules, self) for i, (b, p) in enumerate(zip(builds, policies))]
        self.phase = "plot"
        self.round = 0
        self.pending = []
        self.pending_moves = []
        self.simul = False
        self.ev_cache = ev_cache if ev_cache is not None else {}
        self.log = None
        self.trace = None        # 動き方の記録（learn.py が使う）
        for f in self.f:
            for o in self.f:
                if o is not f and self.rng.random() < rules.known_at_start:
                    f.known_by.add(o.i)

    def say(self, *a):
        if self.log is not None:
            self.log.append(" ".join(str(x) for x in a))

    # ================= 判定 =================
    def d6(self):
        return self.rng.randint(1, 6)

    def roll(self):
        return [self.d6(), self.d6()]

    def check(self, f, skill, mod=0, purpose="sup", sv=12, interest=(), value=0.0, tn=None,
              need=0, fixed_raw=0):
        """1回の行為判定。返り値 dict(ok, total, raw, special, fumble)。
        interest：この判定が成功すると損をする相手（判定妨害・遁甲符を使いうる）。value：その損（ダメージ）"""
        if f.gyaku and not f.ls_mode:
            return dict(ok=False, total=0, raw=0, special=False, fumble=False)
        if tn is None:
            tn = 5 if f.ls_mode else f.tn(skill)
        fv = 0 if f.ls_mode else f.fv()
        sv = norm_sv(sv, fv)
        mod += f.gmod()
        dice = [10, 0] if fixed_raw else self.roll()

        def ev(dice):
            raw = sum(dice)
            sp = raw >= sv
            fu = (raw <= fv) and not sp
            ok = sp or (not fu and raw + mod >= tn and raw + mod >= need)
            return dict(ok=ok, total=(raw + mod) if not fu else 0, raw=raw, special=sp, fumble=fu)

        r = ev(dice)
        locked = False
        # 相手の介入（判定妨害・遁甲符）
        if r["ok"] and not fixed_raw:
            for o in interest:
                if not o.active or not r["ok"]:
                    continue
                if (o.ougi.kind == "判定妨害" and o.ougi_ok() and value >= o.pol.kh_min):
                    nd = sorted(dice)
                    nd = [1, nd[0]]
                    r2 = ev(nd)
                    if not r2["ok"]:
                        if self.use_ougi(o, harmed=[f]):
                            dice = nd
                            r = r2
                            if o.ougi.has("驚き"):
                                locked = True
                            if o.ougi.has("揺らめき"):
                                self.pending.append(Dmg(f, o, pts=[("rnd", "melee")], cause="奥義"))
                        continue
                if r["ok"] and o.can_item("遁甲符") and value >= o.pol.tk_min:
                    o.items.remove("遁甲符")
                    dice = self.roll()
                    r = ev(dice)
        # 自分の振り直し（神通丸）
        if not r["ok"] and not locked and not fixed_raw and f.can_item("神通丸"):
            want = False
            if r["fumble"] and f.pol.sh_fumble and self.phase == "attack":
                want = True
            elif purpose == "evade" and value >= f.pol.sh_evade:
                want = True
            elif purpose == "hit" and value >= f.pol.sh_hit:
                want = True
            elif purpose == "break" and value >= f.pol.sh_evade:
                want = True
            if want:
                f.items.remove("神通丸")
                dice = self.roll()
                r = ev(dice)
        # 忍鎌（自分の命中に +1、1回）
        if (purpose == "hit" and not r["ok"] and not r["fumble"] and f.eq("忍鎌") and not f.kama_used
                and r["raw"] + mod + 1 >= tn and r["raw"] + mod + 1 >= need):
            f.kama_used = True
            mod += 1
            r = ev(dice)
        if r["special"]:
            self.special_heal(f)
            if f.eq("神咒"):
                f.items.append("神通丸")
        if r["fumble"]:
            if self.phase == "attack" and not f.ls_mode:
                f.st["gyaku"] += 1
                f.st["gyaku_plots"].append(f.plot)
                if self.simul or self.rules.gyaku_after_group:
                    f.gyaku_pending = True
                else:
                    f.gyaku = True
                self.say(f"  {f.b.key} 逆凪")
            elif self.phase == "plot":
                self.fumble_table(f)
        return r

    def fumble_table(self, f):
        k = self.d6()
        if k == 1:
            f.minus1 = True
        elif k == 2 and f.items:
            f.items.pop()
        elif k == 4:
            self.lose_choose(f, 1)
        elif k == 5:
            self.give_hencho(f, HENCHO[self.d6()])

    # ================= 回復・変調 =================
    def heal_hp(self, f, n=1):
        for _ in range(n):
            lost = [c for c in range(6) if not f.col[c]]
            if lost:
                c = max(lost, key=lambda c: f.col_value[c])
                f.col[c] = True
            elif f.extra < f.extra_max:
                f.extra += 1
            else:
                break
        f.touch()

    def cure_one(self, f):
        for s in ("重傷", "呪い", "マヒ", "故障", "行方不明", "忘却"):
            if s in f.status:
                f.status[s] -= 1
                if s == "呪い" and f.cursed:
                    f.cursed.pop()
                if s == "マヒ" and f.paralyzed:
                    f.paralyzed.pop()
                if f.status[s] <= 0:
                    del f.status[s]
                f.touch()
                return True
        return False

    def special_heal(self, f):
        missing = f.hp() < f.max_hp
        bad = any(s in f.status for s in ("重傷", "呪い", "マヒ"))
        if bad and (not missing or f.hp() > 3):
            self.cure_one(f)
        elif missing:
            self.heal_hp(f, 1)
        elif f.status:
            self.cure_one(f)

    def give_hencho(self, f, h):
        if h in ("マヒ",):
            cand = [s for s in f.learned if s not in f.paralyzed]
            if not cand:
                return
            f.paralyzed.append(self.rng.choice(cand))
        elif h == "呪い":
            cand = [n for n in f.ninpo_names if n not in f.cursed]
            if not cand:
                return
            n = self.rng.choice(cand)
            f.cursed.append(n)
            if n == "獣化":
                f.juka = False
            if self.rules.curse_removes_slots and n in ("頑健", "忍鎌"):
                for k, (nm, v) in enumerate(f.slot_src):
                    if nm == n:
                        f.extra_max -= v
                        f.extra = min(f.extra, f.extra_max)
                        f.slot_src.pop(k)
                        break
        elif h in f.status:
            return  # 累積しない変調
        f.status[h] = f.status.get(h, 0) + 1
        f.touch()

    def choose_hencho(self, src, t):
        order = ["重傷", "呪い", "マヒ", "故障", "忘却", "行方不明"]
        if src.has("武曲"):
            for h in order:
                if h not in t.status:
                    return h
        return order[0] if "重傷" not in t.status else "呪い"

    def lose_choose(self, f, n, cause=None, src=None):
        for _ in range(n):
            if f.extra > 0:
                f.extra -= 1
            else:
                alive = [c for c in range(6) if f.col[c]]
                if not alive:
                    break
                c = min(alive, key=lambda c: (f.col_value[c], self.rng.random()))
                f.col[c] = False
        f.touch()

    # ================= 奥義 =================
    def wants_break(self, o, u, harmed):
        """o は u の奥義を破りに行くか（o が損をする者でないとき、方針の break_third で決める）。"""
        if harmed is None or o in harmed:
            return True
        bt = o.pol.break_third
        if bt == "always":
            return True
        if bt == "never":
            return False
        others = [x for x in self.f if x.active and x is not o]
        return bool(others) and u.hp() >= max(x.hp() for x in others)

    def use_ougi(self, u, harmed, value=2.0, partial=False):
        """奥義を使う（使用回数・情報・奥義破り）。効果を出すなら True。
        partial=True（【範囲攻撃】で rules.area_break="self"）：目標がそれぞれ振り、破った目標を self.exempt に入れる。
        奥義全体は無効にならない。"""
        u.ougi_round = True
        u.ougi_uses += 1
        u.st["ougi_used"] += 1
        broken = False
        self.exempt = set()
        if u.known_by:
            if partial:
                pool = list(harmed)
            elif harmed is None or self.rules.breaker == "all":
                pool = [o for o in u.opponents() if self.wants_break(o, u, harmed)]
            else:
                pool = harmed
            for o in pool:
                if broken or not o.active or o.i not in u.known_by:
                    continue
                if value < o.pol.break_min:
                    continue
                mod = self.rules.break_mod - (2 if u.ougi.has("くらまし") else 0) - (1 if u.has("沈黙") else 0)
                r = self.check(o, u.ougi.skill, mod, purpose="break", interest=[u], value=value)
                if r["ok"]:
                    if partial:
                        self.exempt.add(o.i)
                    else:
                        broken = True
        for o in self.f:
            if o is not u:
                u.known_by.add(o.i)
        if broken:
            u.st["ougi_broken"] += 1
            self.say(f"  {u.b.key} の奥義（{u.ougi.kind}）は破られた")
        else:
            self.say(f"  {u.b.key} 奥義 {u.ougi.kind}")
        return not broken

    def fujimi(self, f):
        og = f.ougi
        if og.kind != "不死身" or not f.ougi_ok():
            return False
        n = f.ougi_uses
        if self.use_ougi(f, harmed=None, value=2.0):
            amt = (5 - (n + 1)) if og.has("定め") else (self.d6() - (n + 1))
            if og.has("回復低下"):
                amt -= 2
            amt = max(0, amt)
            self.heal_hp(f, amt)
            if not og.has("体質異常"):
                while self.cure_one(f):
                    pass
            if amt > 0 and og.has("目覚め"):
                f.mezame = True
            return True
        return False

    # ================= ダメージの適用 =================
    def apply_pending(self):
        pend, self.pending = self.pending, []
        moves, self.pending_moves = self.pending_moves, []
        for d in pend:
            self.apply_dmg(d)
        for f in self.f:
            if f.gyaku_pending:
                f.gyaku = True
                f.gyaku_pending = False
        for f, newp in moves:
            if f.active:
                if newp < f.plot:
                    f.extra_at = newp
                f.plot = newp
        self.ko_check()

    def apply_dmg(self, d):
        t = d.target
        if not t.active or t.hp() == 0:
            return
        if d.mass:
            for k in range(d.mass):
                h = self.choose_hencho(d.src, t) if k < d.mass_choose else HENCHO[self.d6()]
                self.give_hencho(t, h)
            t.st["taken"] += MASS_VALUE * d.mass
        pts = list(d.pts)
        if not pts:
            return
        # 絶対防御
        og = t.ougi
        lethal = len(pts) >= t.hp()
        # 疑似極地の1点はラウンドの終わりに来るので、そのラウンドにまだ使っていなければ使っても損がない
        free = d.cause == "疑似極地" and not og.has("回数制限")
        if (og.kind == "絶対防御" and t.ougi_ok() and not d.no_zettai
                and (len(pts) >= t.pol.zd_min or lethal or free)):
            allowed = [p for p in pts if not og.zeijaku or p[1] == og.zeijaku]
            if allowed and self.use_ougi(t, harmed=None, value=len(pts)):
                cap = 4 + (1 if og.has("張り") else 0) - (1 if og.has("防御低下") else 0)
                allowed.sort(key=lambda p: p[0] != "rnd")
                red = allowed[:cap]
                if d.pierce and len(red) == len(pts):
                    red = red[:-1]
                for p in red:
                    pts.remove(p)
        before = t.hp()
        chosen_cols = []
        for alloc, _typ in pts:
            if t.hp() == 0:
                break
            if alloc == "rnd":
                c = self.d6() - 1
                if t.col[c]:
                    t.col[c] = False
                    continue
            self.lose_choose(t, 1)
        t.touch()
        lost = before - t.hp()
        if lost > 0:
            t.st["taken"] += lost
            if d.src is not t:
                d.src.st["dealt"] += lost
                t.hit_by_now.add(d.src.i)
                if t.st["first_hit_round"] is None:
                    t.st["first_hit_round"] = self.round
            t.last_src = (d.src, d.cause)
            if d.on_dealt is not None:
                self.kyusei(d.on_dealt)

    def kyusei(self, f):
        if not f.active or not f.has("吸精") or "吸精" in f.used:
            return
        n = f.np["吸精"]
        if f.cost_used + n.cost > f.cap() and not f.ls_mode:
            return
        f.used.add("吸精")
        f.cost_used += n.cost
        if self.check(f, n.skill, purpose="sup")["ok"]:
            self.heal_hp(f, 1)

    def ko_check(self):
        again = True
        while again:
            again = False
            for f in self.f:
                if f.active and f.hp() == 0:
                    if (self.rules.fujimi_at_zero and f.ougi.kind == "不死身" and self.fujimi(f)
                            and f.hp() > 0):
                        continue
                    f.active = False
                    src, cause = getattr(f, "last_src", (None, "?"))
                    f.st["ko_round"] = self.round
                    f.st["ko_by"] = src.b.key if src is not None and src is not f else "自分"
                    f.st["ko_cause"] = cause
                    self.say(f"  {f.b.key} 行動不能（{f.st['ko_by']}・{cause}）")
                    if self.rules.last_strike:
                        self.last_strike(f)
                        again = True
            if again and self.pending:
                pend, self.pending = self.pending, []
                for d in pend:
                    self.apply_dmg(d)

    def last_strike(self, f):
        f.ls_mode = True
        f.gyaku = False
        f.status.clear()
        f.paralyzed.clear()
        f.cursed.clear()
        f.active = True
        f.touch()
        plan = self.choose_plan(f, last=True)
        if plan:
            self.execute(f, plan)
        f.active = False
        f.ls_mode = False

    # ================= 期待値 =================
    def prehit_supports(self, f):
        return [n for n in ("陽炎", "痛打", "凶手") if f.has(n) and n not in f.used]

    def reach(self, f, a, t, fp=None, tp=None):
        fp = f.plot if fp is None else fp
        tp = t.plot if tp is None else tp
        d = abs(fp - tp)
        if d > a.rng or d < a.min_diff:
            return False
        if a.no_higher and tp > fp:
            return False
        return True

    def ev_attack(self, f, a, sups, targets, kanzen=False, fp=None, tps=None, simul=None):
        """期待値：(価値, 倒す確率の和, ファンブル率)。fp/tps でプロットを仮定できる（読みの表用）。"""
        fp = f.plot if fp is None else fp
        simul = self.simul if simul is None else simul
        ffv = (max(2, fp) if self.rules.fumble_min2 else fp) if not f.ls_mode else 0
        gm = f.gmod()
        sup_p = []
        pf_all = 0.0
        proceed = 1.0
        if f.gyaku and not f.ls_mode:
            return 0.0, 0.0, 0.0
        for s in sups:
            n = f.np[s]
            ps, _, pf = p_check(f.tn(n.skill) if not f.ls_mode else 5, gm, ffv)
            sup_p.append((s, ps))
            pf_all += pf
            if not simul and not self.rules.gyaku_after_group:
                proceed *= (1 - pf)
        og = f.ougi
        val = kill = 0.0
        shunrai_p2 = 1.0
        second = None
        if "shunrai" in a.tags:
            others = [s for s in f.bases() if s != a.skill]
            if not others:
                return 0.0, 0.0, pf_all
            second = others
            ps2, _, pf2 = p_check(5, gm, ffv)
            shunrai_p2 = ps2
            pf_all += pf2
        if not kanzen:
            pf_all += p_check(f.tn(a.skill) if not f.ls_mode else 5, gm, ffv)[2]
        for ti, t in enumerate(targets):
            tp = t.plot if tps is None else tps[ti]
            efv = max(2, tp) if self.rules.fumble_min2 else tp
            if t is f:
                efv = ffv
            e_fail = t.gyaku and tps is None
            base_mod = gm - (2 if t.eq("鬼影") else 0)
            # 支援の成否の組み合わせ
            for combo in itertools.product([0, 1], repeat=len(sup_p)):
                pc = 1.0
                ev_mod = a.evade_mod + t.gmod() - (1 if f.eq("狭霧") else 0)
                ev_mod += t.guard_mod(a, f)
                if a.dtype != "mass" and t.merit("防御訓練") and t is not f:
                    ev_mod += 2      # 受け（読みでは +2 だけ見る。軽減は数えない）
                if self.rules.nikuhaku and fp == tp and t is not f:
                    ev_mod -= 1
                dmg_up = 0
                sv = 11 if "sv11" in a.tags else 12
                for (s, ps), ok in zip(sup_p, combo):
                    pc *= ps if ok else (1 - ps)
                    if ok:
                        tg = f.np[s].tags
                        if "evade-2" in tg:
                            ev_mod -= 2
                        if "dmg+1" in tg:
                            dmg_up += 1
                        if "sv-2" in tg:
                            sv -= 2
                if pc == 0:
                    continue
                e_skill_tn = t.tn(a.skill)
                if second:
                    e_skill_tn = max([e_skill_tn] + [t.tn(s) for s in second])
                fixed = auto = 0
                if kanzen:
                    if og.has("輝き"):
                        fixed = 10
                    else:
                        auto = 10
                    if og.has("瞬き"):
                        ev_mod -= 3
                pn, psp = p_land(f.tn(a.skill) if not f.ls_mode else 5, base_mod, ffv, sv, e_skill_tn, ev_mod,
                                 efv, "hicchu" in a.tags, e_fail, fixed, auto)
                pn *= shunrai_p2 * proceed
                psp *= shunrai_p2 * proceed
                base = a.dmg + dmg_up
                extra_r = extra_m = 0
                if f.eq("後の先") and tp > fp:
                    extra_r += 1
                if f.eq("揺らし") and self.rules.yurashi_secret:
                    extra_r += 1
                if f.juka or f.mezame:
                    extra_m += 1
                if "bukyoku" in a.tags:
                    extra_r += len(t.status)
                hp = t.hp()
                if a.dtype == "mass":
                    v_n = MASS_VALUE * base * (2 if f.has("武曲") else 1)
                    hpd_n = extra_r + extra_m
                    v_s = v_n
                    hpd_s = hpd_n + (2 if "suzume" in a.tags else 0)
                else:
                    hpd_n = base + extra_r + extra_m
                    hpd_s = E_MAX_D6[min(base, 7)] + extra_r + extra_m
                    v_n = v_s = 0.0
                sign = -1.0 if t is f else 1.0
                val += sign * pc * (pn * (min(hpd_n, hp) + v_n) + psp * (min(hpd_s, hp) + v_s))
                if t is not f:
                    kill += pc * (pn * (hpd_n >= hp) + psp * (hpd_s >= hp))
        return val, kill, pf_all

    def ev_ougi_attack(self, f, targets):
        og = f.ougi
        val = kill = 0.0
        p_ok = 1.0
        # 奥義破りの見込み
        if f.known_by:
            if self.rules.breaker == "all" and not (og.kind == "範囲攻撃" and self.rules.area_break == "self"):
                pool = [o for o in f.opponents() if self.wants_break(o, f, targets)]
            else:
                pool = targets
            mod = self.rules.break_mod - (2 if og.has("くらまし") else 0) - (1 if f.has("沈黙") else 0)
            for o in pool:
                if o.i in f.known_by and not o.gyaku:
                    p_ok *= 1 - p_check(o.tn(og.skill), mod + o.gmod(), o.fv())[0]
        for t in targets:
            hp = t.hp()
            if og.kind == "クリティカルヒット":
                n = 4 + (1 if og.has("断ち") else 0) - (1 if og.has("威力低下") else 0)
            else:
                n = 2 + (1 if og.has("撃ち") else 0) - (1 if og.has("威力低下") else 0)
            if t.ougi.kind == "絶対防御" and t.ougi_ok():
                n = max(1 if og.has("貫き") else 0, n - 4) * 0.5 + n * 0.5
            val += p_ok * min(n, hp)
            kill += p_ok * (n >= hp)
        return val, kill

    def ougi_targets(self, f):
        og = f.ougi
        if og.kind == "クリティカルヒット":
            r = 1
        elif og.kind == "範囲攻撃":
            r = 3
        else:
            return []
        r += (1 if og.has("伸ばし") else 0) - (1 if og.has("射程低下") else 0)
        cand = [o for o in f.opponents() if abs(o.plot - f.plot) <= r]
        if not cand:
            return []
        if og.kind == "クリティカルヒット":
            return [[o] for o in cand]
        if og.has("人数限定") and len(cand) > 2:
            return [list(c) for c in itertools.combinations(cand, 2)]
        return [cand]

    # ================= 方針：手番 =================
    def target_feat(self, f, t):
        pol = f.pol
        opp = f.opponents()
        s = 0.0
        if pol.t_low:
            s += pol.t_low * (1 - t.hp() / max(1, t.max_hp))
        if pol.t_lead and opp:
            s += pol.t_lead * (1.0 if t.hp() >= max(o.hp() for o in opp) else 0.0)
        if pol.t_threat:
            s += pol.t_threat * self.static_ev(t, f, t.plot, f.plot) / 2
        if pol.t_revenge:
            s += pol.t_revenge * (1.0 if t.i in f.hit_by_last else 0.0)
        if pol.t_near:
            s -= pol.t_near * abs(t.plot - f.plot) / 3
        if pol.t_rand:
            s += pol.t_rand * self.rng.random() * 3
        return s

    def later_threat(self, f):
        th = 0.0
        for o in f.opponents():
            if o.plot < f.plot or (o.plot == f.plot and not o.acted):
                th += self.static_ev(o, f, o.plot, f.plot) * 0.5
        return th

    def choose_plan(self, f, extra=False, last=False):
        pol = f.pol
        budget = 99 if last else f.cap() - f.cost_used
        sups = self.prehit_supports(f) if not last else [n for n in ("陽炎", "痛打", "凶手") if f.has(n)]
        atks = [n for n, x in f.np.items() if x.kind == "atk" and f.has(n) and (last or n not in f.used)
                and not (extra and n == "土竜吼")]
        opp = f.opponents()
        if not opp:
            return None
        lt = self.later_threat(f) if not last else 0.0
        plans = []
        juka_opts = [False]
        if (not last and f.has("獣化") and not f.juka and "獣化" not in f.used and not f.gyaku
                and f.np["獣化"].cost <= budget):
            juka_opts.append(True)
        og = f.ougi
        for jk in juka_opts:
            b2 = budget - (f.np["獣化"].cost if jk else 0)
            jv = 0.0
            jpf = 0.0
            if jk:
                ps, _, jpf = p_check(f.tn(f.np["獣化"].skill), f.gmod(), f.fv())
                jv = ps * JUKA_VALUE
            for an in atks:
                a = f.np[an]
                if a.cost > b2 and not last:
                    continue
                if a.targets == -1:
                    tsets = [[o for o in self.f if o.active and self.reach(f, a, o)]]
                    if not any(t is not f for t in tsets[0]):
                        continue
                else:
                    rc = [o for o in opp if self.reach(f, a, o)]
                    if not rc:
                        continue
                    k = min(a.targets, len(rc))
                    tsets = [list(c) for c in itertools.combinations(rc, k)]
                for r in range(len(sups) + 1):
                    for S in itertools.combinations(sups, r):
                        c = a.cost + sum(f.np[s].cost for s in S)
                        if c > b2 and not last:
                            continue
                        kz_opts = [False]
                        if og.kind == "完全成功" and f.ougi_ok() and not last and not extra:
                            if not og.has("分野限定") or SKILL_COL[a.skill] == SKILL_COL[og.skill]:
                                kz_opts.append(True)
                        for T in tsets:
                            for kz in kz_opts:
                                v, kl, pf = self.ev_attack(f, a, list(S), T, kanzen=kz)
                                if kz:
                                    v0, _, _ = self.ev_attack(f, a, list(S), T)
                                    if v - v0 < pol.o_margin + 0.5:
                                        continue
                                feat = sum(self.target_feat(f, t) for t in T if t is not f)
                                score = pol.t_ev * v + pol.t_kill * kl + feat - pf * lt * pol.w_fum + jv
                                plans.append((score, v, dict(juka=jk, atk=an, sups=S, targets=T, kanzen=kz)))
        # 攻撃の奥義
        if og.kind in ("クリティカルヒット", "範囲攻撃") and f.ougi_ok() and not pol.o_never and not extra and not last:
            best_v = max((p[1] for p in plans), default=0.0)
            for T in self.ougi_targets(f):
                v, kl = self.ev_ougi_attack(f, T)
                if kl > 0.5 or v >= best_v + pol.o_margin:
                    feat = sum(self.target_feat(f, t) for t in T)
                    score = pol.t_ev * v + pol.t_kill * kl + feat + 0.01
                    plans.append((score, v, dict(ougi=True, targets=T)))
        if not plans:
            return None
        plans.sort(key=lambda p: p[0], reverse=True)
        best = plans[0]
        if best[1] <= 0 and not best[2].get("juka"):
            return None
        return best[2]

    # ================= 実行 =================
    def pay(self, f, n):
        f.used.add(n)
        f.cost_used += f.np[n].cost

    def execute(self, f, plan):
        if plan.get("ougi"):
            T = plan["targets"]
            og = f.ougi
            partial = og.kind == "範囲攻撃" and self.rules.area_break == "self"
            if self.use_ougi(f, harmed=T, value=3.0, partial=partial):
                if partial and self.exempt:
                    f.st["ougi_broken"] += len(self.exempt) / len(T)
                for t in T:
                    if partial and t.i in self.exempt:
                        continue
                    if og.kind == "クリティカルヒット":
                        n = 4 - (1 if og.has("威力低下") else 0)
                        pts = [("rnd", "ougi")] * n + ([("rnd", "melee")] if og.has("断ち") else [])
                    else:
                        n = 2 - (1 if og.has("威力低下") else 0)
                        pts = [("chs", "ougi")] * n + ([("chs", "ranged")] if og.has("撃ち") else [])
                    self.pending.append(Dmg(t, f, pts=pts, pierce=og.has("貫き"), cause="奥義",
                                            mass=1 if og.has("乱れ") else 0))
            return
        if plan.get("juka"):
            self.pay(f, "獣化")
            if self.check(f, f.np["獣化"].skill, purpose="sup")["ok"]:
                f.juka = True
        a = f.np[plan["atk"]]
        T = [t for t in plan["targets"] if t.active]
        if not T:
            return
        ev_mod = a.evade_mod - (1 if f.eq("狭霧") else 0)
        dmg_up = 0
        sv = 11 if "sv11" in a.tags else 12
        for s in plan["sups"]:
            self.pay(f, s)
            if self.check(f, f.np[s].skill, purpose="sup")["ok"]:
                tg = f.np[s].tags
                if "evade-2" in tg:
                    ev_mod -= 2
                if "dmg+1" in tg:
                    dmg_up += 1
                if "sv-2" in tg:
                    sv -= 2
        self.pay(f, plan["atk"])
        if "重傷" in f.status and not f.ls_mode:
            self.pending.append(Dmg(f, f, pts=[("rnd", "melee")], cause="重傷"))
        single = len(T) == 1 and T[0] is not f
        hitval = a.dmg + dmg_up + 1
        kanzen = plan.get("kanzen") and f.ougi_ok()
        fixed = 0
        hit = None
        if kanzen:
            if self.use_ougi(f, harmed=T, value=hitval):
                if f.ougi.has("輝き"):
                    fixed = 10
                else:
                    hit = dict(ok=True, total=10, raw=0, special=False, fumble=False)
                if f.ougi.has("瞬き"):
                    ev_mod -= 3
            else:
                hit = dict(ok=False, total=0, raw=0, special=False, fumble=False)
        # 命中判定は1回。鬼影は目標ごとの修正なので、ここでは目標ごとに達成値を比べ直す
        if hit is None:
            mods = {t.i: -(2 if t.eq("鬼影") else 0) for t in T}
            m0 = mods[T[0].i] if single else 0
            hit = self.check(f, a.skill, m0, purpose="hit", sv=sv, interest=T if single else (),
                             value=hitval, fixed_raw=fixed)
        else:
            mods = {t.i: 0 for t in T}
        evade_skill = a.skill
        if hit["ok"] and "shunrai" in a.tags:
            others = [s for s in f.bases() if s != a.skill] if not f.ls_mode else [s for s in f.learned if s != a.skill]
            if others:
                tgt = T[0]
                s2 = max(others, key=lambda s: tgt.tn(s))
                r2 = self.check(f, s2, purpose="hit", value=hitval)
                if r2["ok"]:
                    if tgt.tn(s2) > tgt.tn(a.skill):
                        evade_skill = s2
                else:
                    hit = dict(hit, ok=False)
            else:
                hit = dict(hit, ok=False)
        any_success = False
        for t in T:
            ok = hit["ok"]
            if ok and not single and not hit["special"] and hit["raw"]:
                tn = f.tn(a.skill) if not f.ls_mode else 5
                ok = hit["total"] + mods[t.i] >= tn
            if not ok:
                if t.eq("刃隠"):
                    self.pending.append(Dmg(f, t, pts=[("chs", "ranged")]))
                continue
            base = a.dmg + dmg_up
            if hit["special"] and a.dtype in ("melee", "ranged"):
                d = self.d6()
                if d > base:
                    base = d
            em = ev_mod + (-1 if (self.rules.nikuhaku and t.plot == f.plot and t is not f) else 0)
            need = hit["total"] if "hicchu" in a.tags else 0
            dval = base + 1
            uke = False
            if t.active and not (t is f):
                em += t.guard_mod(a, f)
                if a.dtype != "mass" and t.merit("防御訓練") and not t.gyaku:
                    # 受け：回避+2、成功しても1点軽減のダメージ。期待ダメージが小さくなるときだけ宣言する
                    tfv = t.fv()
                    p0 = p_evade(t.tn(evade_skill), em + t.gmod(), tfv, need)
                    p2 = p_evade(t.tn(evade_skill), em + 2 + t.gmod(), tfv, need)
                    extra_pts = (1 if (f.eq("後の先") and t.plot > f.plot) else 0) + (1 if (f.juka or f.mezame) else 0)
                    dd = base + extra_pts
                    if p2 > p0 * dd:
                        uke = True
                        em += 2
                er = self.check(t, evade_skill, em, purpose="evade", interest=[f], value=dval, need=need)
                if er["ok"]:
                    if not uke:
                        continue
                    t.st["uke"] = t.st.get("uke", 0) + 1
                else:
                    uke = False
            elif t is f:
                er = self.check(t, evade_skill, em, purpose="evade", value=dval, need=need)
                if er["ok"]:
                    continue
            any_success = True
            d = Dmg(t, f, no_zettai="no_zettai" in a.tags, on_dealt=f if f.has("吸精") else None)
            if a.dtype == "mass":
                d.mass = base
                d.mass_choose = 1 if hit["special"] else 0
            else:
                alloc = "rnd" if a.dtype == "melee" else "chs"
                d.pts += [(alloc, a.dtype)] * base
            if f.eq("後の先") and t.plot > f.plot:
                d.pts.append(("chs", "ranged"))
            if f.eq("揺らし") and self.rules.yurashi_secret and t is not f:
                d.pts.append(("chs", "ranged"))
            if f.juka or f.mezame:
                d.pts.append(("rnd", "melee"))
            if "bukyoku" in a.tags:
                d.pts += [("chs", "ranged")] * len(t.status)
            if "suzume" in a.tags and hit["special"]:
                d.pts += [("chs", "ranged")] * 2
            if uke:
                if d.pts:
                    d.pts.pop(0)
                if not d.pts:
                    continue
            self.pending.append(d)
        if any_success and "mogura" in a.tags and single:
            self.pending_moves.append((f, T[0].plot))

    # ================= 読みの表（静的な期待値） =================
    def static_ev(self, a, b, p, q):
        key = (a.b.key, b.b.key, self.rules, p, q)
        v = self.ev_cache.get(key)
        if v is not None:
            return v
        # 新品の状態で計算する
        tb = Battle.__new__(Battle)
        tb.rules = self.rules
        tb.phase = "attack"
        tb.simul = (p == q)
        tb.rng = self.rng
        fa = Fighter(0, a.b, a.pol, self.rules, tb)
        fb = Fighter(1, b.b, b.pol, self.rules, tb)
        tb.f = [fa, fb]
        fa.plot, fb.plot = p, q
        best = 0.0
        for an, x in fa.np.items():
            if x.kind != "atk" or not tb.reach(fa, x, fb) or x.targets == -1:
                continue
            sups = [s for s in ("陽炎", "痛打", "凶手") if fa.has(s)]
            for r in range(len(sups) + 1):
                for S in itertools.combinations(sups, r):
                    if x.cost + sum(fa.np[s].cost for s in S) > p:
                        continue
                    v, _, _ = tb.ev_attack(fa, x, list(S), [fb])
                    best = max(best, v)
        self.ev_cache[key] = best
        return best

    # ================= プロット =================
    def opp_dist(self, f, o):
        pol = f.pol
        mx = 6
        u = [1 / mx] * mx
        if not o.hist or pol.hist <= 0:
            return u
        cnt = [1.0] * mx
        for k, h in enumerate(o.hist[-6:]):
            cnt[h - 1] += 1.0 + k * 0.3
        s = sum(cnt)
        return [(1 - pol.hist) * u[i] + pol.hist * cnt[i] / s for i in range(mx)]

    def plot_scores(self, f):
        pol = f.pol
        opp = f.opponents()
        dists = [self.opp_dist(f, o) for o in opp]
        share = 0.5 if len(opp) >= 2 else 1.0
        m = 1.0
        if f.hp() <= 3:
            m *= pol.lowhp_def
        if opp and f.hp() > max(o.hp() for o in opp):
            m *= pol.lead_def
        scores = {}
        for p in range(1, min(6, f.b.max_plot) + 1):
            off = 0.0
            if len(opp) == 1:
                off = sum(dists[0][q - 1] * self.static_ev(f, opp[0], p, q) for q in range(1, 7))
            else:
                e1 = [self.static_ev(f, opp[0], p, q) for q in range(1, 7)]
                e2 = [self.static_ev(f, opp[1], p, q) for q in range(1, 7)]
                for q1 in range(6):
                    for q2 in range(6):
                        off += dists[0][q1] * dists[1][q2] * max(e1[q1], e2[q2])
            inc = 0.0
            fum = 0.0
            pf = p_check(5, 0, max(2, p) if self.rules.fumble_min2 else p)[2] * 1.5
            for o, dd in zip(opp, dists):
                for q in range(1, 7):
                    e = self.static_ev(o, f, q, p)
                    inc += dd[q - 1] * e * share
                    if q < p:
                        fum += dd[q - 1] * e * share * pf
            scores[p] = pol.w_off * off - pol.w_def * m * inc - pol.w_fum * fum - pol.p_bias * p
        return scores

    def softmax_pick(self, scores, tau):
        ks = list(scores)
        if tau <= 0.01:
            return max(ks, key=lambda k: scores[k])
        mx = max(scores.values())
        w = [math.exp((scores[k] - mx) / tau) for k in ks]
        r = self.rng.random() * sum(w)
        for k, x in zip(ks, w):
            r -= x
            if r <= 0:
                return k
        return ks[-1]

    def fixed_plot(self, f):
        pp = f.b.plot_pref
        return pp[0] if self.round == 1 or len(pp) == 1 else pp[1]

    def reach_prob(self, f, p):
        """プロット p に置いたとき、主力（攻撃忍法・攻撃の奥義）が相手の誰かに届く見込み（相手のプロットの読みから）。"""
        bonus = f.cap() - f.plot
        hits = []      # (間合, 最小の差, 高い相手を選べない)
        for n, x in f.np.items():
            if x.kind == "atk" and f.has(n) and x.cost <= p + bonus:
                hits.append((x.rng, x.min_diff, x.no_higher))
        og = f.ougi
        if og.kind in ("クリティカルヒット", "範囲攻撃") and f.ougi_ok():
            r = (1 if og.kind == "クリティカルヒット" else 3) + (1 if og.has("伸ばし") else 0) - (1 if og.has("射程低下") else 0)
            hits.append((r, 0, False))
        miss = 1.0
        for o in f.opponents():
            dd = self.opp_dist(f, o)
            pr = sum(dd[q - 1] for q in range(1, 7)
                     if any(md <= abs(p - q) <= rg and not (nh and q > p) for rg, md, nh in hits))
            miss *= 1 - pr
        return 1 - miss

    def corner_plot(self, f):
        pol = f.pol
        mx = min(6, f.b.max_plot)
        order = list(range(1, mx + 1)) if pol.corner < 0 else list(range(mx, 0, -1))
        if not pol.corner_reach:
            return order[0]
        rp = {p: self.reach_prob(f, p) for p in order}
        for p in order:
            if rp[p] >= pol.corner_p:
                return p
        return max(order, key=lambda p: rp[p])

    def choose_plot(self, f):
        mode = f.pol.plot_mode
        mx = min(6, f.b.max_plot)
        if f.pol.corner:
            return self.corner_plot(f)
        if mode == "uniform":
            return self.rng.randint(1, mx)
        if mode == "fixed":
            return self.fixed_plot(f)
        if mode == "mixed":
            return self.fixed_plot(f) if self.rng.random() < 0.5 else self.rng.randint(1, mx)
        return self.softmax_pick(self.plot_scores(f), f.pol.tau)

    def plot_phase(self):
        self.phase = "plot"
        act = [f for f in self.f if f.active]
        shadows = {}
        for f in act:
            if f.has("影分身"):
                n = f.np["影分身"]
                f.used.add("影分身")
                f.cost_used += n.cost
                if self.check(f, n.skill, purpose="sup")["ok"]:
                    f.st["shadow"] += 1
                    if f.pol.plot_mode == "adaptive":
                        sc = self.plot_scores(f)
                        two = sorted(sc, key=lambda k: sc[k], reverse=True)[:2]
                    elif f.pol.plot_mode == "uniform":
                        two = self.rng.sample(range(1, 7), 2)
                    else:
                        two = list(f.b.shadow_pair)
                    shadows[f.i] = two
        for f in act:
            f.plot = self.choose_plot(f) if f.i not in shadows else shadows[f.i][0]
        order = list(shadows)
        self.rng.shuffle(order)
        for i in order:
            f = self.f[i]
            opp = f.opponents()
            best = None
            for p in shadows[i]:
                off = max((self.static_ev(f, o, p, o.plot) for o in opp), default=0)
                inc = sum(self.static_ev(o, f, o.plot, p) for o in opp) * (0.5 if len(opp) > 1 else 1)
                sc = f.pol.w_off * off - f.pol.w_def * inc
                if best is None or sc > best[0]:
                    best = (sc, p)
            f.plot = best[1]
        for f in act:
            f.hist.append(f.plot)
            f.st["plots"].append(f.plot)
            if self.trace is not None:
                opp = f.opponents()
                self.trace.append(("plot", f.b.key, f.pol.name, self.round, f.hp(),
                                   bool(opp) and f.hp() > max(o.hp() for o in opp),
                                   bool(opp) and f.hp() < min(o.hp() for o in opp), f.plot,
                                   min((abs(f.plot - o.plot) for o in opp), default=0)))

    # ================= ラウンド =================
    def attack_phase(self):
        self.phase = "attack"
        for v in range(7, -1, -1):
            actors = [f for f in self.f if f.active and f.plot == v and (not f.acted or f.extra_at == v)]
            if not actors:
                continue
            self.simul = len(actors) >= 2
            self.rng.shuffle(actors)
            for f in actors:
                if not f.active:
                    continue
                extra = f.acted and f.extra_at == v
                if extra:
                    f.extra_at = None
                f.acted = True
                plan = self.choose_plan(f, extra=extra)
                if plan and self.trace is not None:
                    opp = f.opponents()
                    if len(opp) >= 2 and len(plan["targets"]) == 1:
                        t = plan["targets"][0]
                        others = [o for o in opp if o is not t]
                        self.trace.append(("target", f.b.key, f.pol.name, self.round,
                                           t.hp() < min(o.hp() for o in others),
                                           t.hp() > max(o.hp() for o in others),
                                           t.i in f.hit_by_last and not any(o.i in f.hit_by_last for o in others),
                                           bool(plan.get("ougi"))))
                if plan:
                    self.say(f"R{self.round} p{v} {f.b.key}: {plan.get('atk', '奥義')} → {[t.b.key for t in plan['targets']]}")
                    self.execute(f, plan)
            if self.rules.damage_timing == "plot":
                self.simul = False
                self.apply_pending()
                # 【不死身】は 0 になる前に使う（0 になったら脱落）。組のダメージの後、危なければ使う
                if not self.rules.fujimi_at_zero:
                    for f in self.f:
                        if (f.active and f.ougi.kind == "不死身" and 0 < f.hp() <= f.pol.fs_hp
                                and f.hp() < f.max_hp):
                            self.fujimi(f)
            if sum(1 for f in self.f if f.active) <= 1:
                break
        self.simul = False
        self.apply_pending()

    def end_round(self):
        self.phase = "end"
        kyoku = bool(self.rules.kyokuchi_from and self.round >= self.rules.kyokuchi_from)
        # 疑似極地の1点が来る前に、不死身・兵糧丸を使うか決める（0 になったら脱落なので、来る分を見込む）
        for f in self.f:
            if not f.active:
                continue
            pol = f.pol
            if f.ougi.kind == "不死身" and f.hp() - (1 if kyoku else 0) <= pol.fs_hp and f.hp() < f.max_hp:
                self.fujimi(f)
            if f.hp() <= pol.hy_hp and f.can_item("兵糧丸") and not f.ougi.has("体質異常"):
                if f.hp() < f.max_hp or f.status:
                    f.items.remove("兵糧丸")
                    if f.hp() < f.max_hp and (f.hp() <= 3 or not f.status):
                        self.heal_hp(f, 1)
                    else:
                        self.cure_one(f)
        if kyoku:
            for f in self.f:
                if f.active:
                    self.pending.append(Dmg(f, f, pts=[("rnd", "melee")], cause="疑似極地",
                                            no_zettai=not self.rules.kyokuchi_zettai))
            self.apply_pending()
        self.ko_check()

    def start_round(self):
        for f in self.f:
            f.gyaku = False
            f.gyaku_pending = False
            f.cost_used = 0
            f.used = set()
            f.acted = False
            f.extra_at = None
            f.ougi_round = False
            f.hit_by_last = f.hit_by_now
            f.hit_by_now = set()

    def run(self):
        for r in range(1, self.rules.round_cap + 1):
            self.round = r
            self.start_round()
            self.plot_phase()
            self.attack_phase()
            self.end_round()
            if sum(1 for f in self.f if f.active) <= 1:
                break
        alive = [f for f in self.f if f.active]
        winner = alive[0].i if len(alive) == 1 else None
        return dict(winner=winner, rounds=self.round, capped=len(alive) > 1,
                    st=[f.st for f in self.f], hp=[f.hp() for f in self.f])
