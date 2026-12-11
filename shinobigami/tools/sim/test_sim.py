"""シミュレーターの小さな検算。  python3 -m unittest shinobigami/tools/sim/test_sim.py （tools/ から：python3 -m unittest sim.test_sim）"""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sim.core import target_number, p_check, p_land  # noqa: E402
from sim.engine import Battle, Dmg  # noqa: E402
from sim.model import BUILDS, check_against_data  # noqa: E402
from sim.policy import BASE  # noqa: E402
from sim.rules import DEFAULT  # noqa: E402


class Dice(random.Random):
    """決まった目を順に返す乱数（尽きたら普通の乱数）。"""
    def __init__(self, seq):
        super().__init__(0)
        self.seq = list(seq)

    def randint(self, a, b):
        if self.seq:
            return self.seq.pop(0)
        return super().randint(a, b)


def battle(keys=("A", "C", "F"), dice=(), rules=DEFAULT):
    return Battle([BUILDS[k] for k in keys], [BASE] * len(keys), rules, Dice(dice))


class TestTarget(unittest.TestCase):
    def test_p53_example(self):
        # 基本p53 の図：《詐術》を《腹話術》で代用 → 目標値 7
        self.assertEqual(target_number("詐術", ["腹話術"], ""), 7)

    def test_learned_is_5(self):
        self.assertEqual(target_number("刀術", ["刀術"], "体術"), 5)

    def test_edges_not_connected(self):
        # 器術の左端と妖術の右端はつながらない：《絡繰術》→《異形化》は 5 列ぶん（ギャップ込み）
        self.assertEqual(target_number("異形化", ["絡繰術"], ""), 12)

    def test_tokui_gap(self):
        # 体術が得意なら、器術-体術・体術-忍術のギャップは塗られる
        self.assertEqual(target_number("火術", ["砲術"], "体術"), 6)
        self.assertEqual(target_number("火術", ["砲術"], ""), 7)

    def test_unusable_column(self):
        b = battle()
        a = b.f[0]
        self.assertEqual(a.tn("刀術"), 5)
        a.col[1] = False   # 体術の【生命力】を失う
        a.touch()
        self.assertGreater(a.tn("刀術"), 5)

    def test_data_matches(self):
        self.assertEqual(check_against_data(), [])


class TestProb(unittest.TestCase):
    def test_fumble_rates(self):
        # 目標値5（修得）、プロット1〜6 での成功率（定石のノートの表：83/83/83/83/72/58）
        got = [round(p_check(5, 0, fv)[0], 2) for fv in range(1, 7)]
        self.assertEqual(got, [0.83, 0.83, 0.83, 0.83, 0.72, 0.58])
        self.assertEqual(p_check(5, 0, 1)[2], 0.0)   # プロット1ではファンブルしない

    def test_hicchu_auto(self):
        # 完全成功（達成値10）の必中：回避は 10 以上が要る
        pn, _ = p_land(5, 0, 3, 12, 5, 0, 3, True, False, 0, 10)
        pn0, _ = p_land(5, 0, 3, 12, 5, 0, 3, False, False, 0, 10)
        self.assertGreater(pn, pn0)


class TestDamage(unittest.TestCase):
    def test_ranged_is_chosen_extra_first(self):
        b = battle(("C", "A", "F"))
        c = b.f[0]               # 頑健 → 追加2
        b.apply_dmg(Dmg(c, b.f[1], pts=[("chs", "ranged")] * 2))
        self.assertEqual(c.extra, 0)
        self.assertTrue(all(c.col))

    def test_melee_random_column(self):
        b = battle(("A", "C", "F"), dice=[3])   # 1d6=3 → 忍術
        a = b.f[0]
        b.apply_dmg(Dmg(a, b.f[1], pts=[("rnd", "melee")]))
        self.assertFalse(a.col[2])
        self.assertEqual(a.hp(), 5)

    def test_melee_same_column_is_chosen(self):
        b = battle(("A", "C", "F"), dice=[3, 3])
        a = b.f[0]
        b.apply_dmg(Dmg(a, b.f[1], pts=[("rnd", "melee")] * 2))
        self.assertEqual(a.hp(), 4)

    def test_zettai_bougyo(self):
        b = battle(("H", "A", "F"))
        h = b.f[0]               # 絶対防御【張り】：5点まで軽減
        before = h.hp()
        b.apply_dmg(Dmg(h, b.f[1], pts=[("rnd", "ougi")] * 5))
        self.assertEqual(h.hp(), before)
        self.assertEqual(h.ougi_uses, 1)

    def test_makoto_not_reduced(self):
        b = battle(("H", "G", "F"))
        h = b.f[0]
        before = h.hp()
        b.apply_dmg(Dmg(h, b.f[1], pts=[("chs", "ranged")] * 3, no_zettai=True))
        self.assertEqual(h.hp(), before - 3)

    def test_mass_gives_hencho_not_hp(self):
        b = battle(("A", "H", "F"), dice=[3])
        a = b.f[0]
        b.apply_dmg(Dmg(a, b.f[1], mass=1))
        self.assertIn("重傷", a.status)
        self.assertEqual(a.hp(), 6)


class TestFumble(unittest.TestCase):
    def test_gyaku_in_attack_phase(self):
        b = battle(dice=[1, 2])
        a = b.f[0]
        a.items = []
        b.phase = "attack"
        a.plot = 4
        r = b.check(a, "刀術")
        self.assertTrue(r["fumble"])
        # 一人でも、逆凪は組の処理が済んでから（瀬島の決めたこと）。その間の判定は振れる
        self.assertFalse(a.gyaku)
        self.assertTrue(a.gyaku_pending)
        b.apply_pending()
        self.assertTrue(a.gyaku)
        # 逆凪中の判定は自動失敗
        self.assertFalse(b.check(a, "刀術")["ok"])
        # 新しいラウンドで解ける
        b.start_round()
        self.assertFalse(a.gyaku)

    def test_gyaku_immediate_switch(self):
        b = battle(dice=[1, 2], rules=DEFAULT.with_(gyaku_after_group=False))
        a = b.f[0]
        a.items = []
        b.phase = "attack"
        a.plot = 4
        b.check(a, "刀術")
        self.assertTrue(a.gyaku)

    def test_fujimi_at_zero_is_out(self):
        for at_zero, alive in ((False, False), (True, True)):
            b = battle(("F'", "A", "C"), rules=DEFAULT.with_(fujimi_at_zero=at_zero))
            f = b.f[0]
            f.col = [False] * 6
            f.extra = 0
            b.ko_check()
            self.assertEqual(f.active, alive)

    def test_plot1_no_fumble(self):
        b = battle(dice=[1, 1])
        a = b.f[0]
        a.items = []
        b.phase = "attack"
        a.plot = 1
        r = b.check(a, "刀術")
        self.assertFalse(r["fumble"])
        self.assertFalse(a.gyaku)

    def test_simultaneous_gyaku_is_deferred(self):
        b = battle(dice=[1, 2])
        a = b.f[0]
        a.items = []
        b.phase = "attack"
        a.plot = 4
        b.simul = True
        b.check(a, "刀術")
        self.assertFalse(a.gyaku)
        b.apply_pending()
        self.assertTrue(a.gyaku)

    def test_shintsumaru_rerolls_fumble(self):
        b = battle(dice=[1, 2, 6, 6])
        a = b.f[0]               # 兵糧丸・神通丸
        b.phase = "attack"
        a.plot = 4
        r = b.check(a, "刀術")
        self.assertTrue(r["ok"])
        self.assertNotIn("神通丸", a.items)
        self.assertFalse(a.gyaku)


class TestMerits(unittest.TestCase):
    def test_hibi_adds_slot(self):
        b = battle(("C5", "A", "F"))
        self.assertEqual(b.f[0].max_hp, 6 + 2 + 1 + 1)   # 頑健2つ（2+1）＋日々の訓練1

    def test_kazari_cost(self):
        b = battle(("H5", "A", "F"))
        h = b.f[0]
        h.plot = 1
        b.round = 1
        self.assertEqual(h.cap(), 3)
        b.round = 2
        self.assertEqual(h.cap(), 1)

    def test_tao_cost(self):
        b = battle(("F5", "A", "C"))
        f = b.f[0]
        f.plot = 2
        self.assertEqual(f.cap(), 2 + f.extra)
        f.extra = 0
        self.assertEqual(f.cap(), 2)

    def test_uke(self):
        # 1点の攻撃（鎌鼬）には受けを宣言し、成功すれば無傷。2点（爆破）では普通に避ける方が得なので宣言しない
        b = battle(("C", "A5", "F"))
        c, a = b.f[0], b.f[1]
        b.phase = "attack"
        c.plot = a.plot = 3
        b.rng = Dice([5, 4, 5, 4])
        b.execute(c, dict(atk="鎌鼬", sups=[], targets=[a]))
        self.assertEqual(b.pending, [])
        self.assertEqual(a.st.get("uke"), 1)
        c.used.clear()
        b.rng = Dice([5, 4, 5, 4])
        b.execute(c, dict(atk="爆破", sups=[], targets=[a]))
        self.assertEqual(a.st.get("uke"), 1)


class TestRun(unittest.TestCase):
    def test_runs(self):
        rng = random.Random(3)
        for _ in range(30):
            keys = rng.sample(list(BUILDS), 3)
            r = Battle([BUILDS[k] for k in keys], [BASE] * 3, DEFAULT, rng).run()
            self.assertIn(r["winner"], (0, 1, 2, None))


if __name__ == "__main__":
    unittest.main()
