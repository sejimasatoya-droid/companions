# -*- coding: utf-8 -*-
"""瀬島家の野望 エンジン

数値・時間・乱数はこのエンジンが持つ。GM（Claude）は物語・人物・判断を受け持ち、
数を頭で計算しない。使い方は `python engine/sengoku.py 助け`。

1週＝ひと月の4分の1。1年＝48週（閏月は入れない）。t=0 は 天文13年（1544）正月 第1週。
"""
import sys, os, json, random, math, copy, glob, argparse, datetime

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
SAVE = os.path.join(HERE, "save")
STATE = os.path.join(SAVE, "state.json")
SNAP = os.path.join(SAVE, "snapshots")
ROOT = os.path.dirname(HERE)

START_YEAR = 1544
STATS = ["統率", "武勇", "知略", "政治", "魅力", "教養", "体力"]
SEIKAKU = ["野心", "義理", "果断", "情", "信心", "名誉"]
MONTHS = ["正月", "二月", "三月", "四月", "五月", "六月", "七月", "八月", "九月", "十月", "十一月", "十二月"]
ERAS = [(1532, "天文"), (1555, "弘治"), (1558, "永禄"), (1570, "元亀"), (1573, "天正"), (1592, "文禄"), (1596, "慶長"), (1615, "元和")]
SNOW_REGIONS = {"越中", "越後", "加賀", "能登", "飛騨", "越前", "砺波"}


# ---------------------------------------------------------------- 入出力
def load_json(path, default=None):
    if not os.path.exists(path):
        return copy.deepcopy(default)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def data(name, default=None):
    return load_json(os.path.join(DATA, name + ".json"), default)


def load_state():
    st = load_json(STATE)
    if st is None:
        sys.exit("まだ始まっていない。`python engine/sengoku.py 始める` を先に。")
    return st


def save_state(st, snapshot=False):
    save_json(STATE, st)
    if snapshot:
        os.makedirs(SNAP, exist_ok=True)
        save_json(os.path.join(SNAP, "%05d.json" % st["t"]), st)
        snaps = sorted(glob.glob(os.path.join(SNAP, "*.json")))
        for p in snaps[:-30]:
            os.remove(p)


USE_SYSTEM_RANDOM = True  # 瀬島の希望（天文13年十月）：OSの真の乱数で、一回ごとに振る。たどり直しはできない


def rng(st):
    """乱数。もとは状態に種を持たせて続きから振っていた（たどり直せる）。
    天文13年十月から、OSの乱数（SystemRandom）で振る"""
    if USE_SYSTEM_RANDOM:
        return random.SystemRandom()
    r = random.Random()
    r.setstate(_decode_rs(st["rng"]))
    return r


def keep_rng(st, r):
    if isinstance(r, random.SystemRandom):
        return
    st["rng"] = _encode_rs(r.getstate())


def _encode_rs(s):
    return [s[0], list(s[1]), s[2]]


def _decode_rs(s):
    return (s[0], tuple(s[1]), s[2])


# ---------------------------------------------------------------- 暦
def ymw(t):
    y = START_YEAR + t // 48
    m = (t % 48) // 4 + 1
    w = t % 4 + 1
    return y, m, w


def era(y):
    name, base = "天文", 1532
    for b, n in ERAS:
        if y >= b:
            name, base = n, b
    return "%s%d年" % (name, y - base + 1)


def datestr(t):
    y, m, w = ymw(t)
    return "%s（%d）%s 第%d週" % (era(y), y, MONTHS[m - 1], w)


def season(m):
    return "春" if m <= 3 else "夏" if m <= 6 else "秋" if m <= 9 else "冬"


def t_of(y, m=1, w=1):
    return (y - START_YEAR) * 48 + (m - 1) * 4 + (w - 1)


def age_at(person, t):
    """満年齢（小数）。誕生日は正月とみなす"""
    return (START_YEAR - person["生年"]) + t / 48.0


def snowbound(region, m):
    return region in SNOW_REGIONS and (m >= 11 or m <= 2)


# ---------------------------------------------------------------- 年齢の曲線
# (年齢, 素質に対する割合) を結ぶ折れ線。成長型で伸びの年齢と衰えの年齢をずらす
CURVES = {
    "武勇": [(6, .15), (12, .35), (17, .7), (22, 1.0), (35, 1.0), (45, .85), (55, .65), (65, .45), (80, .25)],
    "体力": [(6, .25), (12, .45), (17, .8), (21, 1.0), (32, 1.0), (45, .85), (55, .7), (65, .5), (80, .3)],
    "統率": [(6, .10), (12, .25), (18, .5), (28, .9), (32, 1.0), (50, 1.0), (60, .92), (70, .8), (85, .6)],
    "知略": [(6, .15), (12, .35), (18, .6), (28, .9), (34, 1.0), (60, 1.0), (70, .92), (85, .75)],
    "政治": [(6, .10), (12, .25), (18, .5), (30, .9), (36, 1.0), (62, 1.0), (72, .92), (85, .75)],
    "魅力": [(6, .40), (12, .5), (18, .7), (28, .95), (32, 1.0), (70, 1.0), (85, .9)],
    "教養": [(6, .10), (12, .3), (18, .55), (30, .9), (38, 1.0), (78, 1.0), (90, .9)],
}
GROWTH_SHIFT = {"早熟": (0.8, -5), "普通": (1.0, 0), "晩成": (1.25, 6)}


def curve(stat, age, kata="普通"):
    pts = CURVES[stat]
    k, dshift = GROWTH_SHIFT.get(kata, (1.0, 0))
    peak_end_idx = max(i for i, p in enumerate(pts) if p[1] >= 1.0)
    peak_start_idx = min(i for i, p in enumerate(pts) if p[1] >= 1.0)
    adj = []
    for i, (a, v) in enumerate(pts):
        if i <= peak_start_idx:
            a2 = a * k  # 伸びる側は年齢を伸び縮み
        else:
            a2 = a + dshift + (pts[peak_start_idx][0] * (k - 1))
        adj.append((a2, v))
    if age <= adj[0][0]:
        return adj[0][1]
    for (a1, v1), (a2, v2) in zip(adj, adj[1:]):
        if a1 <= age <= a2:
            return v1 + (v2 - v1) * (age - a1) / (a2 - a1)
    return adj[-1][1]


def npc_stats(person, t, st=None):
    """史実の武将・NPCの、その週の能力。素質×曲線＋その人の揺らぎ"""
    age = age_at(person, t)
    kata = person.get("成長型", "普通")
    off = (st or {}).get("ゆらぎ", {}).get(person["id"], {})
    out = {}
    for s in STATS:
        base = person["素質"].get(s, 50) * curve(s, age, kata)
        out[s] = max(1, min(100, round(base + off.get(s, 0))))
    return out


# ---------------------------------------------------------------- 主人公の伸び
PC_EXP_RATE = 1.8  # 主人公の経験の入り方（NPCの1.8倍。瀬島の希望「伸びやすく」「もうちょっとだけ」）


STAT_MAX = 100  # 目盛りの上の端（素質ではない）


def cost_next(v, sosh):
    """値 v を +1 するのに要る経験。素質は上限ではなく「伸びやすさ」：
    素質に近づくほど重くなり、素質を越えるとさらに重くなるが、止まりはしない"""
    r = v / max(sosh, 1)
    c = 8.0 * (1 + 4 * r ** 3)
    if r > 1:
        c *= math.exp(10 * (r - 1))
    return c


def pc_gain(st, stat, exp, why=""):
    pc = st["主人公"]
    pc["経験"][stat] = pc["経験"].get(stat, 0) + exp * PC_EXP_RATE
    ups = 0
    age = age_at(pc, st["t"])
    kata = pc.get("成長型", {}).get(stat, "普通")
    while True:
        v = pc["能力"][stat]
        sosh = pc["素質"][stat]
        if v >= STAT_MAX:
            pc["経験"][stat] = 0
            break
        c = cost_next(v, sosh)
        # 体と年がまだ追いつかないうちは、さらに重い（大人になると素質の1.3倍あたりから）
        ready = sosh * (curve(stat, age, kata) * 1.25 + 0.05)
        if v >= ready:
            c *= 3.0
        if pc["経験"][stat] < c:
            break
        pc["経験"][stat] -= c
        pc["能力"][stat] = v + 1
        ups += 1
    if ups:
        st.setdefault("伸び", []).append([st["t"], stat, ups, why])
    return ups


def pc_aging(st):
    """衰え：曲線が下がりはじめたら、その分だけ値も下がる（その週に鍛えた能力は半分）"""
    pc = st["主人公"]
    t = st["t"]
    a0, a1 = age_at(pc, t - 1), age_at(pc, t)
    trained = st.get("今週の修練", {})
    for s in STATS:
        kata = pc.get("成長型", {}).get(s, "普通")
        c0, c1 = curve(s, a0, kata), curve(s, a1, kata)
        if c1 < c0 and a1 > 25:
            drop = (c0 - c1) * pc["素質"][s]
            if trained.get(s):
                drop *= 0.5
            pc["衰え"][s] = pc["衰え"].get(s, 0) + drop
            while pc["衰え"][s] >= 1 and pc["能力"][s] > 1:
                pc["衰え"][s] -= 1
                pc["能力"][s] -= 1
                st.setdefault("伸び", []).append([t, s, -1, "年齢"])


# ---------------------------------------------------------------- 状態の初期化
def roll_sosh(r):
    """素質一つ：55〜95（二つの目の和。真ん中75が出やすい）"""
    return 55 + r.randint(0, 20) + r.randint(0, 20)


def cmd_start(args):
    if os.path.exists(STATE) and not args.force:
        sys.exit("もう始まっている。やり直すなら --force")
    seed = args.seed if args.seed is not None else random.SystemRandom().randint(1, 10 ** 9)
    r = random.Random(seed)
    init = data("initial_state", {})
    st = {
        "版": 1,
        "種": seed,
        "t": 0,
        "rng": None,
        "圏": 1,
        "主人公": copy.deepcopy(init.get("主人公", {})),
        "家": copy.deepcopy(init.get("家", {})),
        "村": copy.deepcopy(init.get("村", [])),
        "関係": copy.deepcopy(init.get("関係", {})),
        "関係の履歴": [],
        "クロック": {c["id"]: c["初期"] for c in data("clocks", [])},
        "勢力": {f["id"]: f for f in copy.deepcopy(data("factions", []))},
        "旗": copy.deepcopy(init.get("旗", [])),
        "過ごし方": copy.deepcopy(init.get("過ごし方", {"野山で遊ぶ": 3, "手習い": 2, "休む": 1})),
        "一手": [],
        "監視": [],
        "知らせ": [],
        "年表_済み": [],
        "史実のずれ": [],
        "死去": {},
        "没年_揺らぎ": {},
        "ゆらぎ": {},
        "夢": [],
        "字": init.get("字", {"字": None, "効き目": None, "最後に使った週": None}),
        "合戦": None,
        "籠城": [],
        "記録": [],
        "伸び": [],
        "作柄": None,
    }
    pc = st["主人公"]
    pc.setdefault("生年", 1534)
    pc.setdefault("素質", {s: 75 for s in STATS})
    if not pc.get("能力"):
        pc["能力"] = {s: round(pc["素質"][s] * curve(s, age_at(pc, 0))) for s in STATS}
    pc.setdefault("経験", {s: 0 for s in STATS})
    pc.setdefault("衰え", {s: 0 for s in STATS})
    pc.setdefault("成長型", {s: "普通" for s in STATS})
    pc.setdefault("疲れ", 0)
    pc.setdefault("傷病", None)
    # 史実の武将：揺らぎと、没年のずれを最初に決める
    for p in all_people():
        st["ゆらぎ"][p["id"]] = {s: r.randint(-3, 3) for s in STATS}
        st["没年_揺らぎ"][p["id"]] = death_jitter(r, p)
    st["rng"] = _encode_rs(r.getstate())
    save_state(st, snapshot=True)
    print("始めた。種 %d。%s" % (seed, datestr(0)))
    print("次：`素質 振る` で7つの素質を3組振り、`素質 選ぶ N` で1組を選ぶ。`字 引く` で字を引く。")


def death_jitter(r, p):
    """史実の没年からのずれ（年）。戦死・討死・自害など、出来事で死ぬ人は年表で決めるので0"""
    why = p.get("没因", "") or ""
    if any(k in why for k in ["戦死", "討死", "自害", "暗殺", "殺", "処刑", "切腹", "謀殺", "敗死"]):
        return 0
    x = r.random()
    if x < 0.80:
        return 0
    if x < 0.90:
        return r.choice([-2, -1, 1, 2])
    return r.choice([-4, -3, 3, 4, 5])


# ---------------------------------------------------------------- 人物
def all_people():
    ppl = []
    for name in ["bushou", "jinbutsu"]:
        for p in data(name, []) or []:
            ppl.append(p)
    return ppl


def find_person(key):
    for p in all_people():
        if p["id"] == key or p.get("名") == key:
            return p
    return None


def natural_limit(st, p):
    """病死・老衰で死ぬ年（小数）。出来事で死ぬ人は None（年表か、圏の中なら年齢の振りで死ぬ）"""
    dy = p.get("没年")
    if not dy:
        return None
    j = st["没年_揺らぎ"].get(p["id"], 0)
    if _killed_by_event(p) and j == 0:
        return None
    return dy + j + 0.5


def is_alive(st, p, t=None):
    t = st["t"] if t is None else t
    if p["id"] in st["死去"]:
        return False
    now = START_YEAR + t / 48.0
    if p.get("生年") and now < p["生年"]:
        return False  # まだ生まれていない
    lim = natural_limit(st, p)
    if lim is not None and now >= lim:
        return False
    return True


def _killed_by_event(p):
    why = p.get("没因", "") or ""
    return any(k in why for k in ["戦死", "討死", "自害", "暗殺", "殺", "処刑", "切腹", "謀殺", "敗死"])


# ---------------------------------------------------------------- 判定
def roll_check(r, value, mod=0):
    target = max(3, min(97, value + mod))
    d = r.randint(1, 100)
    if d <= max(1, target // 5):
        res = "大成功"
    elif d <= target:
        res = "成功"
    elif d >= 100:
        res = "大失敗"  # 100だけ（瀬島の希望。もとは96〜100）
    else:
        res = "失敗"
    return d, target, res


def cmd_check(args):
    st = load_state()
    r = rng(st)
    pc = st["主人公"]
    if args.能力 not in STATS:
        sys.exit("能力は " + "・".join(STATS))
    v = pc["能力"][args.能力]
    d, target, res = roll_check(r, v, args.修正)
    gain = {"大成功": 5, "成功": 2, "失敗": 1, "大失敗": 1}[res]
    ups = pc_gain(st, args.能力, gain, "判定：" + (args.理由 or ""))
    keep_rng(st, r)
    log(st, "判定 %s %d%+d → 目標%d 出目%d %s %s" % (args.能力, v, args.修正, target, d, res, args.理由 or ""))
    save_state(st)
    print("%s（%d、修正%+d）目標%d・出目%d → **%s**%s" % (args.能力, v, args.修正, target, d, res, "（%s +%d）" % (args.能力, ups) if ups else ""))


def cmd_oppose(args):
    """対抗判定：主人公の能力 vs 相手の能力"""
    st = load_state()
    r = rng(st)
    pc = st["主人公"]
    p = find_person(args.相手)
    if not p:
        sys.exit("その人はいない：" + args.相手)
    mine = pc["能力"][args.能力] + args.修正
    theirs = npc_stats(p, st["t"], st)[args.相手の能力 or args.能力]
    a, b = r.randint(1, 100) + mine, r.randint(1, 100) + theirs
    res = "勝ち" if a > b else "負け" if a < b else "引き分け"
    pc_gain(st, args.能力, 3 if res == "勝ち" else 1, "対抗：" + p["名"])
    keep_rng(st, r)
    log(st, "対抗 %s %d vs %s %d → %d対%d %s" % (args.能力, mine, p["名"], theirs, a, b, res))
    save_state(st)
    print("瀬島 %s %d ＋出目 → %d ／ %s %d ＋出目 → %d ：**%s**" % (args.能力, mine, a, p["名"], theirs, b, res))


# ---------------------------------------------------------------- 記録
def log(st, text):
    st["記録"].append([st["t"], text])


def notify(st, text, kind="知らせ", stop=True):
    st["知らせ"].append({"t": st["t"], "種類": kind, "内容": text, "止める": stop})


# ---------------------------------------------------------------- 素質と字
def cmd_sosh(args):
    st = load_state()
    r = rng(st)
    pc = st["主人公"]
    if args.動作 == "振る":
        if pc.get("素質_候補"):
            sys.exit("もう振ってある。`素質 選ぶ N`")
        sets = []
        for _ in range(3):
            sets.append({s: roll_sosh(r) for s in STATS})
        pc["素質_候補"] = sets
        keep_rng(st, r)
        save_state(st)
        for i, s in enumerate(sets, 1):
            print("%d：" % i + "　".join("%s %d" % (k, s[k]) for k in STATS) + "　（計 %d）" % sum(s.values()))
    elif args.動作 == "選ぶ":
        sets = pc.get("素質_候補")
        if not sets:
            sys.exit("先に `素質 振る`")
        if pc.get("素質_決定"):
            sys.exit("もう選んである")
        s = sets[args.番号 - 1]
        pc["素質"] = s
        pc["素質_決定"] = args.番号
        # 成長型：素質が高い能力ほど晩成に寄りやすい…ではなく、能力ごとに乱数（早熟・普通・晩成 = 1:2:1）
        pc["成長型"] = {k: r.choice(["早熟", "普通", "普通", "晩成"]) for k in STATS}
        age = age_at(pc, st["t"])
        pc["能力"] = {k: max(1, round(s[k] * curve(k, age, pc["成長型"][k]) + r.randint(-2, 2))) for k in STATS}
        keep_rng(st, r)
        save_state(st)
        print("素質 %d を選んだ。" % args.番号)
        show_pc(st, gm=True)


def cmd_ji(args):
    st = load_state()
    r = rng(st)
    ji = st["字"]
    if args.動作 == "引く":
        if ji.get("字"):
            sys.exit("字はもう引いてある：" + ji["字"])
        rows = []
        with open(os.path.join(ROOT, "字", "常用漢字.txt"), encoding="utf-8") as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                n, k, y = (line.rstrip("\n").split("\t") + [""])[:3]
                rows.append((int(n), k, y))
        n, k, y = r.choice(rows)
        ji["字"] = k
        ji["読み"] = y
        ji["番号"] = n
        keep_rng(st, r)
        log(st, "字を引いた：%s（%s）" % (k, y))
        save_state(st)
        print("引いた字：**%s**（%s、常用漢字 %d/2136）" % (k, y, n))
        print("効き目を決めて `字 効き目 \"...\"` で書く。字/字.md の「瀬島の字」にも書く。")
    elif args.動作 == "効き目":
        ji["効き目"] = args.文
        save_state(st)
        print("効き目を記した。")
    elif args.動作 == "使う":
        if ji.get("最後に使った週") == st["t"]:
            sys.exit("今週はもう使った。")
        ji["最後に使った週"] = st["t"]
        if args.十人力:
            if args.十人力 not in st["過ごし方"]:
                sys.exit("十人力は、今週の過ごし方の一つに使う（今週：%s）" % "・".join(st["過ごし方"]))
            st["十人力"] = args.十人力
        log(st, "字「%s」を使った：%s%s" % (ji.get("字"), args.文 or "", "（十人力：%s）" % args.十人力 if args.十人力 else ""))
        save_state(st)
        print("字「%s」を使った（%s）。次に使えるのは来週。" % (ji.get("字"), datestr(st["t"])))
    elif args.動作 == "常に":
        st["十人力_常"] = args.十人力
        save_state(st)
        print("これから毎週、十人力を「%s」に使う（字をほかに使った週は除く）" % args.十人力 if args.十人力 else "毎週の十人力をやめた")
    else:
        print("字：%s（%s）／効き目：%s／今週：%s" % (ji.get("字"), ji.get("読み"), ji.get("効き目"),
              "使った" if ji.get("最後に使った週") == st["t"] else "使える"))


# ---------------------------------------------------------------- 過ごし方
def activities():
    return {a["名"]: a for a in data("activities", [])}


def cmd_routine(args):
    st = load_state()
    acts = activities()
    plan = {}
    for kv in args.割り振り:
        if "=" not in kv:
            sys.exit("「過ごし方=日数」の形で：" + kv)
        k, v = kv.split("=", 1)
        if k not in acts:
            sys.exit("その過ごし方はない：%s（ある：%s）" % (k, "・".join(acts)))
        need = acts[k].get("要る旗")
        if need and need not in st["旗"]:
            sys.exit("「%s」には「%s」が要る（まだ無い）" % (k, need))
        plan[k] = int(v)
    if sum(plan.values()) != 6:
        sys.exit("1週は6日（いま %d 日）" % sum(plan.values()))
    st["過ごし方"] = plan
    save_state(st)
    print("過ごし方：" + "・".join("%s %d日" % kv for kv in plan.items()))


def do_routine(st, r):
    acts = activities()
    pc = st["主人公"]
    st["今週の修練"] = {}
    tired = 0
    jur = st.pop("十人力", None)  # 字「十」：その週の過ごし方の一日を十日分にする
    week = st["t"] - 1  # 過ごし方は、いま終わった週のぶん
    if not jur and st.get("十人力_常") and st["字"].get("最後に使った週") != week:
        jur = st["十人力_常"]
        st["字"]["最後に使った週"] = week
    routine = dict(st["過ごし方"])
    # 始められる務めがない週は、「領の務め」の日を代わりの過ごし方にする（瀬島の決めごと）
    if routine.get("領の務め") and not any(
            not d.get("済み") and (not d.get("始まり") or st["t"] >= t_of(*d["始まり"])) for d in st.get("務め", [])):
        sub = st.get("務め_代わり", "評定に控える")
        routine[sub] = routine.get(sub, 0) + routine.pop("領の務め")
        if jur == "領の務め":
            jur = sub
    for name, days in routine.items():
        tired_days = days  # 十人力の日の疲れは、ふつうの一日分のまま（瀬島の希望）
        if name == jur and days > 0:
            days = days + 9
        a = acts.get(name)
        if not a:
            continue
        if a.get("要る旗") and a["要る旗"] not in st["旗"]:
            continue
        for stat, per in a.get("伸び", {}).items():
            g = per * days * r.uniform(0.7, 1.3)
            if pc.get("疲れ", 0) >= 6:
                g *= 0.5
            if g > 0:
                st["今週の修練"][stat] = True
            pc_gain(st, stat, g, name)
        tired += a.get("疲れ", 0) * tired_days
        if name == "領の務め":
            work_on_duty(st, days)
    pc["疲れ"] = max(0, min(10, pc.get("疲れ", 0) + tired))
    # 年相応の自然な伸び：暮らしているだけで、年の曲線の85%までは少しずつ伸びる
    age = age_at(pc, st["t"])
    for stat in STATS:
        floor_ = pc["素質"][stat] * curve(stat, age, pc.get("成長型", {}).get(stat, "普通")) * 0.85
        if pc["能力"][stat] < floor_:
            pc_gain(st, stat, 0.6, "暮らし")


# ---------------------------------------------------------------- 領の務め（普請・困りごと）
def work_on_duty(st, man_days):
    """過ごし方「領の務め」：選んだ普請に人日を足す（十人力の日は10人日）。片づけば効き目を入れる"""
    duties = st.setdefault("務め", [])
    def ready(d):
        return not d.get("済み") and (not d.get("始まり") or st["t"] >= t_of(*d["始まり"]))
    cur = next((d for d in duties if d["名"] == st.get("今の務め") and ready(d)), None)
    if cur is None:
        cur = next((d for d in duties if ready(d)), None)
        if cur is None:
            return
        st["今の務め"] = cur["名"]
    cur["進み"] = round(cur.get("進み", 0) + man_days, 1)
    if cur["進み"] >= cur["人日"]:
        cur["済み"] = st["t"]
        for key, dv in cur.get("効果", {}).items():
            v = next((x for x in st["村"] if x["名"] == cur["村"]), None)
            if v is not None and key in ("民心", "開発", "治安", "門徒の力"):
                v[key] = max(0, min(100, v.get(key, 50) + dv))
                if key in ("民心", "治安") and dv > 0:
                    bk = key + "の基"
                    v[bk] = min(90, v.get(bk, 55 if key == "民心" else 50) + max(1, round(dv / 2)))
            else:
                apply_effect(st, key, dv, "務め：" + cur["名"])
        notify(st, "【務め】%s（%s）が片づいた。%s" % (cur["名"], cur["村"], "・".join("%s %+g" % kv for kv in cur.get("効果", {}).items())), "務め")
        st["今の務め"] = None


def cmd_duty(args):
    st = load_state()
    duties = st.setdefault("務め", [])
    if args.動作 == "足す":
        duties.append({"名": args.名, "村": args.村, "人日": args.人日, "進み": 0, "効果": json.loads(args.効果 or "{}"), "メモ": args.メモ or ""})
        save_state(st)
        print("務めを足した：%s（%s、%s人日）" % (args.名, args.村, args.人日))
    elif args.動作 == "選ぶ":
        if not any(d["名"] == args.名 and not d.get("済み") for d in duties):
            sys.exit("その務めはない（または済み）")
        st["今の務め"] = args.名
        save_state(st)
        print("これから「領の務め」の日は、%s に当たる" % args.名)
    else:
        print("| 務め | 村 | 進み | 片づいたときの効き目 | メモ |")
        print("|---|---|---|---|---|")
        for d in duties:
            mark = "済" if d.get("済み") else ("▶" if d["名"] == st.get("今の務め") else "")
            print("| %s%s | %s | %s/%s人日 | %s | %s |" % (mark, d["名"], d["村"], d.get("進み", 0), d["人日"], "・".join("%s %+g" % kv for kv in d.get("効果", {}).items()), d.get("メモ", "")))


# ---------------------------------------------------------------- 家と村の暮らし
def village_sum(st, key):
    return sum(v.get(key, 0) for v in st["村"])


def do_economy(st, r):
    y, m, w = ymw(st["t"])
    ie = st["家"]
    ec = data("economy", {})
    # 毎週の小さな入り（山の産物・市の分け前など）
    ie["銭"] = round(ie["銭"] + ec.get("週の入り_貫", 0.4), 2)
    # 家の者の食い扶持（兵糧から）
    ie["兵糧"] = round(ie["兵糧"] - ec.get("週の食い扶持_石", 1.2), 2)
    # 月末の支払い
    if w == 4:
        pay = ec.get("月の払い_貫", 2.5)
        ie["銭"] = round(ie["銭"] - pay, 2)
    # 作柄を決める（七月第1週）。天気の前線は年表と別にここで振る
    if m == 7 and w == 1:
        d = r.randint(1, 20) + st.get("作柄_修正", 0)
        if d <= 2:
            st["作柄"] = ("大凶作", 0.45)
        elif d <= 5:
            st["作柄"] = ("凶作", 0.7)
        elif d <= 15:
            st["作柄"] = ("平年", 1.0)
        elif d <= 19:
            st["作柄"] = ("豊作", 1.15)
        else:
            st["作柄"] = ("大豊作", 1.3)
        st["作柄_修正"] = 0
        notify(st, "今年の稲の見通し：%s（出目%d）" % (st["作柄"][0], d), "作柄", stop=st["作柄"][1] < 1.0)
    # 年貢（十月第2週）
    if m == 10 and w == 2:
        kind, mult = st.get("作柄") or ("平年", 1.0)
        total = 0.0
        for v in st["村"]:
            min_ = v.get("民心", 55)
            mf = 1.0 if min_ >= 40 else 0.9 if min_ >= 25 else 0.75
            monto = v.get("門徒の力", 50)
            # 門徒の力が強いほど、寺への志納が先に出て、領主の取り分が減る
            tera = 0.02 + 0.10 * monto / 100.0
            kaihatsu = 1 + (v.get("開発", 30) - 30) / 100.0
            got = v["石高"] * ec.get("年貢率", 0.4) * mult * mf * kaihatsu * (1 - tera)
            v["今年の年貢"] = round(got, 1)
            total += got
        ie["兵糧"] = round(ie["兵糧"] + total * (1 - ec.get("年貢の銭納の割合", 0.3)), 1)
        ie["銭"] = round(ie["銭"] + total * ec.get("年貢の銭納の割合", 0.3) * ec.get("米1石_貫", 1.0), 1)
        notify(st, "年貢が納まった：%.0f石（%s）。村ごと：%s" % (total, kind, "、".join("%s %.0f" % (v["名"], v["今年の年貢"]) for v in st["村"])), "年貢")
    # 余った米を売る（十一月第1週。家老の差配。瀬島が家督を継いだら、瀬島が決める）
    if m == 11 and w == 1 and "米を売らない" not in st["旗"]:
        keep = ec.get("兵糧の蓄えの目安_石", 120)
        if ie["兵糧"] > keep:
            sold = round(ie["兵糧"] - keep, 1)
            price = ec.get("米1石_貫", 0.5) * (1 + 0.15 * max(0, st["クロック"].get("kome", 2) - 2))
            ie["兵糧"] = keep
            ie["銭"] = round(ie["銭"] + sold * price, 1)
            notify(st, "家老が余った米 %.0f 石を売った（%.1f 貫）" % (sold, sold * price), "売り", stop=False)
        debt = ie.get("借り_井波屋", 0)
        if debt > 0:
            pay = min(debt, max(0, ie["銭"] - 8))
            if pay > 0:
                ie["銭"] = round(ie["銭"] - pay, 1)
                ie["借り_井波屋"] = round(debt - pay, 1)
                notify(st, "井波屋へ %.1f 貫を返した（残り %.1f 貫）" % (pay, ie["借り_井波屋"]), "家計", stop=False)
    # 瑞泉寺への役（正月・七月）。門徒の組に入って所領を保つ代わり
    if (m == 1 or m == 7) and w == 3:
        yaku = ec.get("寺への役_貫", 5)
        ie["銭"] = round(ie["銭"] - yaku, 1)
        notify(st, "瑞泉寺への役銭 %s 貫を納めた" % yaku, "支払い", stop=False)
    # 元服までは、家計は大人が回す（瀬島の希望：元服までは何もしなくても何とか回る）
    if "元服" not in st["旗"]:
        if ie["銭"] < 1:
            need = round(5 - ie["銭"], 1)
            ie["銭"] = round(ie["銭"] + need, 1)
            ie["借り_井波屋"] = round(ie.get("借り_井波屋", 0) + need, 1)
            notify(st, "母が井波屋から %.1f 貫を借りた（借りの合計 %.1f 貫。十一月の米の売りで返す）" % (need, ie["借り_井波屋"]), "家計（大人の差配）", stop=False)
        weeks_left = ((10 - m) * 4 + (2 - w)) % 48 or 48
        if ie["兵糧"] < weeks_left * ec.get("週の食い扶持_石", 2.1) * 0.5 and ie["兵糧"] < 20:
            buy = 10
            cost = buy * ec.get("米1石_貫", 0.5) * 1.3
            ie["兵糧"] = round(ie["兵糧"] + buy, 1)
            ie["銭"] = round(ie["銭"] - cost, 1)
            notify(st, "家老が米 %d 石を買い入れた（%.1f 貫）" % (buy, cost), "家計（大人の差配）", stop=False)
    # 底をついた
    if ie["銭"] < 0:
        first = "金欠" not in st.setdefault("状態の旗", [])
        if first:
            st["状態の旗"].append("金欠")
        notify(st, "銭が足りない（%.1f 貫）。借りるか、売るか、払いを止めるか" % ie["銭"], "金欠", stop=first or w == 4)
    elif "金欠" in st.get("状態の旗", []):
        st["状態の旗"].remove("金欠")
    if ie["兵糧"] < 0:
        for v in st["村"]:
            v["民心"] = max(0, v.get("民心", 50) - 1)
        first = "飢え" not in st.setdefault("状態の旗", [])
        if first:
            st["状態の旗"].append("飢え")
        notify(st, "兵糧が尽きた。家の者が飢えている", "飢え", stop=first)
    elif "飢え" in st.get("状態の旗", []):
        st["状態の旗"].remove("飢え")
    # 村の指標は、何もなければゆっくり元へ戻る（月の初め）
    if w == 1:
        for v in st["村"]:
            # 戻り先（基）は、長く残る手入れで上がる（瀬島の希望、天文17年五月）
            for key, home in [("民心", v.get("民心の基", 55)), ("治安", v.get("治安の基", 50))]:
                if v.get(key, home) < home:
                    v[key] = min(home, v[key] + 1)
                elif v.get(key, home) > home:
                    v[key] = max(home, v[key] - 1)


# ---------------------------------------------------------------- クロック
def do_clocks(st, r):
    y, m, w = ymw(st["t"])
    for c in data("clocks", []):
        cid = c["id"]
        if cid in st.get("クロック_止め", []):
            continue
        if c.get("始まり") and st["t"] < t_of(*c["始まり"]):
            continue
        p = c.get("週の確率", 0.02)
        if cid == "eki" and "疱瘡の用心" in st["旗"]:
            p *= 0.5  # 子らを人の集まる所に近づけない用心
        if c.get("季節の重み"):
            p *= c["季節の重み"].get(season(m), 1.0)
        last = st.setdefault("クロック_最後", {}).get(cid, -999)
        if st["t"] - last < c.get("最短間隔_週", 0):
            continue
        if r.random() < p:
            st["クロック_最後"][cid] = st["t"]
            before = st["クロック"].get(cid, 0)
            after = min(c["最大"], before + 1)
            st["クロック"][cid] = after
            for step in c.get("節目", []):
                if before < step["目盛り"] <= after:
                    hidden = c.get("隠し", False)
                    notify(st, "【%s %d/%d】%s" % (c["名"], after, c["最大"], step["出来事"]), "クロック（隠し）" if hidden else "クロック")


# ---------------------------------------------------------------- ランダムな出来事
def cond_ok(st, cond):
    if not cond:
        return True
    y, m, w = ymw(st["t"])
    pc = st["主人公"]
    age = age_at(pc, st["t"])
    if "月" in cond and m not in cond["月"]:
        return False
    if "季節" in cond and season(m) not in cond["季節"]:
        return False
    if "年齢以上" in cond and age < cond["年齢以上"]:
        return False
    if "年齢未満" in cond and age >= cond["年齢未満"]:
        return False
    if "旗" in cond and cond["旗"] not in st["旗"]:
        return False
    if "旗なし" in cond and cond["旗なし"] in st["旗"]:
        return False
    if "圏以上" in cond and st["圏"] < cond["圏以上"]:
        return False
    if "クロック" in cond:
        for cid, lo in cond["クロック"].items():
            if st["クロック"].get(cid, 0) < lo:
                return False
    return True


def do_events(st, r):
    evs = data("events", [])
    fired = st.setdefault("出来事_済み", {})
    for e in evs:
        if e.get("一度きり") and e["id"] in fired:
            continue
        last = fired.get(e["id"])
        if last is not None and st["t"] - last < e.get("間隔_週", 0):
            continue
        if not cond_ok(st, e.get("条件")):
            continue
        if r.random() < e.get("確率", 0.01):
            fired[e["id"]] = st["t"]
            notify(st, "【出来事】%s" % e["内容"], "出来事（GM判断）" if e.get("GM") else "出来事", stop=e.get("止める", True))
            for k, dv in e.get("効果", {}).items():
                apply_effect(st, k, dv, "出来事：" + e["id"])


def apply_effect(st, key, dv, why):
    ie = st["家"]
    if key in ie and isinstance(ie[key], (int, float)):
        ie[key] = round(ie[key] + dv, 2)
    elif key.startswith("村:"):
        _, stat = key.split(":", 1)
        for v in st["村"]:
            v[stat] = max(0, min(100, v.get(stat, 50) + dv))
    elif key.startswith("クロック:"):
        cid = key.split(":", 1)[1]
        st["クロック"][cid] = max(0, st["クロック"].get(cid, 0) + dv)
    log(st, "%s %+g（%s）" % (key, dv, why))


# ---------------------------------------------------------------- 人物の一手と監視
def do_agenda(st):
    keep = []
    for a in st["一手"]:
        if a["t"] <= st["t"]:
            notify(st, "【%sの一手】%s" % (a["人物"], a["内容"]), "人物の一手")
        else:
            keep.append(a)
    st["一手"] = keep
    keep = []
    for wch in st["監視"]:
        v = lookup(st, wch["変数"])
        ok = v is not None and {"<": v < wch["値"], "<=": v <= wch["値"], ">": v > wch["値"], ">=": v >= wch["値"], "==": v == wch["値"]}[wch["比較"]]
        if ok:
            notify(st, "【監視】%s（%s %s %s）" % (wch["内容"], wch["変数"], wch["比較"], wch["値"]), "監視")
        else:
            keep.append(wch)
    st["監視"] = keep


def lookup(st, path):
    """「家.銭」「村.上野.民心」「関係.父.信頼」「クロック.一揆の気配」「主人公.能力.武勇」"""
    cur = st
    for part in path.split("."):
        if isinstance(cur, list):
            cur = next((x for x in cur if x.get("名") == part or x.get("id") == part), None)
        elif isinstance(cur, dict):
            cur = cur.get(part)
        if cur is None:
            return None
    return cur


# ---------------------------------------------------------------- 勢力の自律行動
def ring_of_faction(f):
    return f.get("圏", 5)


def sim_range(st):
    """影響圏の一つ外までをシミュレーションで動かす"""
    return st["圏"] + 1


def faction_leader(st, f):
    """当主が亡ければ、跡継ぎの中から生きていて14歳以上の者"""
    for pid in [f.get("当主")] + list(f.get("跡継ぎ", [])):
        if not pid:
            continue
        p = find_person(pid)
        if p and is_alive(st, p) and age_at(p, st["t"]) >= 14:
            if pid != f.get("当主"):
                old = find_person(f["当主"]) if f.get("当主") else None
                f["当主"] = pid
                if f.get("圏", 5) <= sim_range(st):
                    notify(st, "【家督】%s の当主が %s に代わった%s" % (f["名"], p["名"], "（%s から）" % old["名"] if old else ""), "勢力の動き")
            return p
    return None


def leader_seikaku(st, f):
    p = faction_leader(st, f)
    if p and p.get("性格"):
        return p["性格"]
    return f.get("性格", {k: 50 for k in SEIKAKU})


def do_factions(st, r):
    """影響圏の一つ外までの勢力が、毎週、性格と情勢から一手を選ぶ"""
    y, m, w = ymw(st["t"])
    acts_log = []
    for fid, f in st["勢力"].items():
        if f.get("滅亡") or ring_of_faction(f) > sim_range(st):
            continue
        if fid == st["家"].get("勢力id"):
            continue
        if r.random() > f.get("動く確率", 0.12):
            continue
        sk = leader_seikaku(st, f)
        snow = snowbound(f.get("地域", ""), m)
        enemies = [e for e, rel in f.get("関係", {}).items() if rel <= -30 and e in st["勢力"] and not st["勢力"][e].get("滅亡")
                   and ring_of_faction(st["勢力"][e]) <= sim_range(st)]
        weights = {
            "内政": 30 + (100 - sk["野心"]) * 0.3,
            "軍備": 10 + sk["野心"] * 0.2 + (15 if enemies else 0),
            "攻める": 0 if (snow or not enemies) else sk["野心"] * 0.4 + sk["果断"] * 0.2,
            "調略": sk["野心"] * 0.15 + (100 - sk["義理"]) * 0.15,
            "誼を通じる": (100 - sk["野心"]) * 0.15 + sk["義理"] * 0.1,
            "寺社と結ぶ": sk["信心"] * 0.2,
        }
        act = weighted(r, weights)
        acts_log.append((fid, act, enemies))
        resolve_faction_act(st, r, fid, act, enemies)
    return acts_log


def weighted(r, w):
    tot = sum(max(0, v) for v in w.values())
    x = r.random() * tot
    for k, v in w.items():
        x -= max(0, v)
        if x <= 0:
            return k
    return list(w)[-1]


def resolve_faction_act(st, r, fid, act, enemies):
    f = st["勢力"][fid]
    name = f["名"]
    near = ring_of_faction(f) <= st["圏"] + 1
    if act == "内政":
        cap = f.setdefault("石高_初め", f.get("石高", 1000)) * 1.3
        if f.get("石高", 1000) < cap:
            f["石高"] = round(f.get("石高", 1000) * r.uniform(1.0, 1.004))
        f["安定"] = min(100, f.get("安定", 50) + r.randint(0, 2))
    elif act == "軍備":
        add = max(1, round(f.get("石高", 1000) / 100 * 0.1))
        f["兵"] = min(round(f.get("石高", 1000) / 100 * 3.5), f.get("兵", 0) + add)
    elif act == "攻める":
        tgt = r.choice(enemies)
        g = st["勢力"][tgt]
        if tgt == st["家"].get("勢力id"):
            notify(st, "【%s が兵を出した】瀬島家に向かってくる。数はおよそ %d。合戦か、籠もるか、和を乞うか（GM：`合戦 始める` か `籠城 始める`）" % (name, round(f.get("兵", 50) * r.uniform(0.6, 0.9))), "瀬島家への攻め")
            return
        res = auto_battle(st, r, f, g)
        notify(st, "【%s が %s を攻めた】%s" % (name, g["名"], res), "勢力の戦", stop=ring_of_faction(g) <= st["圏"] or ring_of_faction(f) <= st["圏"])
    elif act == "調略":
        others = [o for o in st["勢力"] if o != fid and not st["勢力"][o].get("滅亡") and ring_of_faction(st["勢力"][o]) <= sim_range(st)]
        if others:
            tgt = r.choice(others)
            ok = r.random() < 0.25
            if ok:
                f.setdefault("関係", {})[tgt] = min(100, f.get("関係", {}).get(tgt, 0) + 10)
            if near:
                notify(st, "【調略】%s が %s の家中に手を入れている（%s）" % (name, st["勢力"][tgt]["名"], "根を張った" if ok else "はかばかしくない"), "勢力の動き（GM判断）", stop=False)
    elif act == "誼を通じる":
        others = [o for o in st["勢力"] if o != fid and not st["勢力"][o].get("滅亡") and ring_of_faction(st["勢力"][o]) <= sim_range(st)]
        if others:
            tgt = r.choice(others)
            rel = f.setdefault("関係", {})
            rel[tgt] = min(100, rel.get(tgt, 0) + r.randint(2, 8))
            st["勢力"][tgt].setdefault("関係", {})[fid] = rel[tgt]
    elif act == "寺社と結ぶ":
        f["安定"] = min(100, f.get("安定", 50) + 1)


# ---------------------------------------------------------------- 合戦
FORMATIONS = ["鶴翼", "魚鱗", "横陣", "高所", "伏兵", "背水"]
# 行の陣が列の陣に対して持つ有利（＋は有利）
FORM_EDGE = {
    "鶴翼": {"鶴翼": 0, "魚鱗": -.10, "横陣": .10, "高所": -.05, "伏兵": -.10, "背水": .05},
    "魚鱗": {"鶴翼": .10, "魚鱗": 0, "横陣": .05, "高所": -.10, "伏兵": .05, "背水": -.05},
    "横陣": {"鶴翼": -.10, "魚鱗": -.05, "横陣": 0, "高所": -.05, "伏兵": .10, "背水": 0},
    "高所": {"鶴翼": .05, "魚鱗": .10, "横陣": .05, "高所": 0, "伏兵": -.10, "背水": .05},
    "伏兵": {"鶴翼": .10, "魚鱗": -.05, "横陣": -.10, "高所": .10, "伏兵": 0, "背水": .10},
    "背水": {"鶴翼": -.05, "魚鱗": .05, "横陣": 0, "高所": -.05, "伏兵": -.10, "背水": 0},
}
TERRAIN = {"平地": {}, "川": {"守り": .15}, "山": {"守り": .20, "高所": .10}, "田": {"攻め": -.10}, "森": {"伏兵": .15}, "城下": {"守り": .25}}
MAIN_TACTICS = ["押す", "支える", "側面を突く", "退き鐘"]


def army_power(a, stats, form_edge, terrain_mod, tactic_mod, r):
    morale = a["士気"] / 100.0 + 0.5
    tos = 1 + (stats["統率"] - 50) / 100.0
    kind = 1.0 + a.get("鉄砲", 0) / max(1, a["兵"]) * 0.6 + a.get("騎馬", 0) / max(1, a["兵"]) * 0.3
    return a["兵"] * morale * tos * kind * (1 + form_edge + terrain_mod + tactic_mod) * r.uniform(0.65, 1.35)


def leader_stats(st, a):
    if a.get("大将") == "瀬島":
        return st["主人公"]["能力"]
    p = find_person(a.get("大将", ""))
    if p:
        return npc_stats(p, st["t"], st)
    return a.get("能力", {s: 45 for s in STATS})


def ai_formation(r, sk, terrain):
    w = {"鶴翼": 20 + sk["野心"] * 0.1, "魚鱗": 15 + sk["果断"] * 0.3, "横陣": 25 + (100 - sk["果断"]) * 0.1,
         "高所": 15 + (100 - sk["果断"]) * 0.2 + (20 if terrain == "山" else 0), "伏兵": 10 + (100 - sk["義理"]) * 0.1 + (20 if terrain == "森" else 0),
         "背水": 3 + sk["名誉"] * 0.05}
    return weighted(r, w)


def ai_tactic(r, sk, my, en):
    ratio = my["兵"] * my["士気"] / max(1, en["兵"] * en["士気"])
    w = {"押す": 20 + sk["果断"] * 0.4 + (20 if ratio > 1.2 else 0), "支える": 20 + (100 - sk["果断"]) * 0.3,
         "側面を突く": 10 + sk["果断"] * 0.1, "退き鐘": (40 if my["士気"] < 35 else 5) * (1.2 - sk["名誉"] / 100)}
    return weighted(r, w)


def tactic_mod(t_my, t_en, form_my):
    m = {"押す": .10, "支える": -.05, "側面を突く": 0.0, "退き鐘": -.3}[t_my]
    if t_my == "側面を突く":
        m = .20 if form_my in ("鶴翼", "伏兵") else -.05
        if t_en == "支える":
            m -= .10
    if t_my == "押す" and t_en == "支える":
        m -= .10
    return m


def exchange(st, r, A, B, eA, eB, kA, kB):
    """一合。双方の兵と士気が減る。（攻め力, 守り力）を返す"""
    sA, sB = leader_stats(st, A), leader_stats(st, B)
    pA = army_power(A, sA, eA, kA[0], kA[1], r)
    pB = army_power(B, sB, eB, kB[0], kB[1], r)
    rate = 0.025
    lossA = round(A["兵"] * rate * (pB / max(pA, 1)) ** 0.8 * r.uniform(0.8, 1.2))
    lossB = round(B["兵"] * rate * (pA / max(pB, 1)) ** 0.8 * r.uniform(0.8, 1.2))
    lossA, lossB = min(lossA, A["兵"]), min(lossB, B["兵"])
    A["兵"] -= lossA
    B["兵"] -= lossB
    A["死傷"] = A.get("死傷", 0) + lossA
    B["死傷"] = B.get("死傷", 0) + lossB
    A["士気"] = max(0, round(A["士気"] - 100 * lossA / max(1, A["兵"] + lossA) * 1.6 - 4 - (6 if pB > pA * 1.3 else 0) + (3 if pA > pB * 1.3 else 0)))
    B["士気"] = max(0, round(B["士気"] - 100 * lossB / max(1, B["兵"] + lossB) * 1.6 - 4 - (6 if pA > pB * 1.3 else 0) + (3 if pB > pA * 1.3 else 0)))
    return pA, pB, lossA, lossB


def auto_battle(st, r, fa, fb):
    """NPCどうしの合戦を一度に決める（局面はAIが性格で選ぶ）"""
    A = {"名": fa["名"], "大将": fa.get("当主"), "兵": max(30, round(fa.get("兵", 100) * r.uniform(0.6, 0.9))), "士気": 70}
    B = {"名": fb["名"], "大将": fb.get("当主"), "兵": max(30, round(fb.get("兵", 100) * r.uniform(0.7, 1.0))), "士気": 72}
    skA, skB = leader_seikaku(st, fa), leader_seikaku(st, fb)
    terrain = r.choice(list(TERRAIN))
    fA, fB = ai_formation(r, skA, terrain), ai_formation(r, skB, terrain)
    eA, eB = FORM_EDGE[fA][fB], FORM_EDGE[fB][fA]
    tA = TERRAIN[terrain].get(fA, 0)
    tB = TERRAIN[terrain].get("守り", 0) + TERRAIN[terrain].get(fB, 0)
    for _ in range(4):
        a, b = ai_tactic(r, skA, A, B), ai_tactic(r, skB, B, A)
        if a == "退き鐘" or b == "退き鐘":
            break
        exchange(st, r, A, B, eA, eB, (tA, tactic_mod(a, b, fA)), (tB, tactic_mod(b, a, fB)))
        if A["士気"] < 25 or B["士気"] < 25:
            break
    win = A if A["士気"] * A["兵"] >= B["士気"] * B["兵"] else B
    lose = B if win is A else A
    chase = round(lose["兵"] * r.uniform(0.05, 0.2))
    lose["兵"] -= chase
    lose["死傷"] = lose.get("死傷", 0) + chase
    fa["兵"] = max(0, fa.get("兵", 0) - A.get("死傷", 0))
    fb["兵"] = max(0, fb.get("兵", 0) - B.get("死傷", 0))
    winner_f, loser_f = (fa, fb) if win is A else (fb, fa)
    loser_f["安定"] = max(0, loser_f.get("安定", 50) - 5)
    winner_f.setdefault("関係", {})[loser_f["id"]] = -60
    # 領地を削る（石高の一部が移る）
    if r.random() < 0.35:
        moved = round(loser_f.get("石高", 1000) * r.uniform(0.05, 0.2))
        loser_f["石高"] -= moved
        winner_f["石高"] = winner_f.get("石高", 0) + moved
        extra = "。%s石ほどの地が %s に移った" % (moved, winner_f["名"])
    else:
        extra = ""
    if loser_f.get("石高", 0) < 300:
        loser_f["滅亡"] = True
        extra += "。%s は滅んだ" % loser_f["名"]
    return "%s（%s、%s対%s）。%s の勝ち。死傷 %s %d・%s %d%s" % (terrain, "布陣 " + fA + "／" + fB, A["名"], B["名"], win["名"], A["名"], A.get("死傷", 0), B["名"], B.get("死傷", 0), extra)


def cmd_battle(args):
    st = load_state()
    r = rng(st)
    b = st.get("合戦")
    if args.動作 == "始める":
        if b:
            sys.exit("合戦の途中：%s" % b["名"])
        A = json.loads(args.味方)
        B = json.loads(args.敵)
        for X in (A, B):
            X.setdefault("士気", 70)
            X.setdefault("死傷", 0)
        b = {"名": args.名 or "合戦", "地形": args.地形, "局面": "布陣", "味方": A, "敵": B, "記録": []}
        p = find_person(B.get("大将", "")) if B.get("大将") else None
        b["敵の性格"] = (p or {}).get("性格") or B.get("性格") or {k: 50 for k in SEIKAKU}
        st["合戦"] = b
        save_state(st)
        print("合戦を始めた：%s（地形 %s）。味方 %d・敵 %d。次は布陣：%s" % (b["名"], b["地形"], A["兵"], B["兵"], "・".join(FORMATIONS)))
        return
    if not b:
        sys.exit("合戦はしていない")
    A, B = b["味方"], b["敵"]
    if args.動作 == "見る":
        print(json.dumps(b, ensure_ascii=False, indent=1))
        return
    if args.動作 == "布陣":
        f = args.選択
        if f not in FORMATIONS:
            sys.exit("陣は " + "・".join(FORMATIONS))
        ef = ai_formation(r, b["敵の性格"], b["地形"])
        b["味方の陣"], b["敵の陣"] = f, ef
        # 物見：知略の判定で、布陣の前に敵の陣が見えたか（GMが場面で使う）
        seen = roll_check(r, leader_stats(st, A)["知略"], 0)[2] in ("成功", "大成功")
        b["物見"] = seen
        b["局面"] = "先陣"
        b["記録"].append("布陣：味方 %s／敵 %s（有利 %+.2f）" % (f, ef, FORM_EDGE[f][ef]))
        print("布陣：味方 **%s** ／ 敵 **%s**。陣の有利 %+.2f。物見は%s。次は先陣（`合戦 先陣 突きかかる|様子を見る|一騎打ち`）" % (f, ef, FORM_EDGE[f][ef], "敵の陣を見抜いていた" if seen else "見抜けなかった"))
    elif args.動作 == "先陣":
        c = args.選択
        sa, sb = leader_stats(st, A), leader_stats(st, B)
        hero_a = A.get("先陣の武勇", sa["武勇"])
        hero_b = B.get("先陣の武勇", sb["武勇"])
        if c == "様子を見る":
            msg = "互いに矢を射かけ合っただけ"
        else:
            bonus = 10 if c == "一騎打ち" else 0
            x, y = r.randint(1, 100) + hero_a + bonus, r.randint(1, 100) + hero_b
            dm = 12 if c == "一騎打ち" else 7
            if x > y:
                A["士気"] = min(100, A["士気"] + dm)
                B["士気"] = max(0, B["士気"] - dm)
                msg = "先陣は味方の勝ち（%d対%d）。士気 味方+%d 敵-%d" % (x, y, dm, dm)
            else:
                A["士気"] = max(0, A["士気"] - dm)
                B["士気"] = min(100, B["士気"] + dm)
                msg = "先陣は敵の勝ち（%d対%d）。士気 味方-%d 敵+%d" % (x, y, dm, dm)
            l1, l2 = round(A["兵"] * 0.02), round(B["兵"] * 0.02)
            A["兵"] -= l1; B["兵"] -= l2
            A["死傷"] += l1; B["死傷"] += l2
        b["局面"] = "本戦1"
        b["記録"].append("先陣（%s）：%s" % (c, msg))
        print(msg + "。次は本戦（`合戦 本戦 %s`）" % "|".join(MAIN_TACTICS))
    elif args.動作 == "本戦":
        t = args.選択
        if t not in MAIN_TACTICS:
            sys.exit("策は " + "・".join(MAIN_TACTICS))
        et = ai_tactic(r, b["敵の性格"], B, A)
        if t == "退き鐘":
            b["局面"] = "退く"
            b["記録"].append("味方が退き鐘")
            print("退き鐘を鳴らした。敵の策は %s。次は `合戦 締める`（追撃を受ける）" % et)
        else:
            terr = TERRAIN.get(b["地形"], {})
            kA = (terr.get(b["味方の陣"], 0) + (terr.get("守り", 0) if A.get("守る") else 0), tactic_mod(t, et, b["味方の陣"]))
            kB = (terr.get(b["敵の陣"], 0) + (terr.get("守り", 0) if not A.get("守る") else 0), tactic_mod(et, t, b["敵の陣"]))
            if et == "退き鐘":
                b["局面"] = "追う"
                b["記録"].append("敵が退き鐘")
                print("敵が退いた（味方の策 %s）。次は `合戦 締める 追う|止める`" % t)
            else:
                pA, pB, lA, lB = exchange(st, r, A, B, FORM_EDGE[b["味方の陣"]][b["敵の陣"]], FORM_EDGE[b["敵の陣"]][b["味方の陣"]], kA, kB)
                n = int(b["局面"][-1]) if b["局面"].startswith("本戦") else 1
                b["記録"].append("本戦%d：味方 %s／敵 %s。力 %.0f対%.0f。死傷 味方%d 敵%d。士気 味方%d 敵%d" % (n, t, et, pA, pB, lA, lB, A["士気"], B["士気"]))
                print(b["記録"][-1])
                if A["士気"] < 25:
                    b["局面"] = "退く"
                    print("味方が崩れた。次は `合戦 締める`")
                elif B["士気"] < 25:
                    b["局面"] = "追う"
                    print("敵が崩れた。次は `合戦 締める 追う|止める`")
                elif n >= 4:
                    b["局面"] = "日暮れ"
                    print("日が暮れた。次は `合戦 締める`（勝ち負けは兵と士気で）")
                else:
                    b["局面"] = "本戦%d" % (n + 1)
    elif args.動作 == "締める":
        st_ph = b["局面"]
        if st_ph == "追う":
            win, lose = "味方", "敵"
        elif st_ph == "退く":
            win, lose = "敵", "味方"
        else:
            win, lose = ("味方", "敵") if A["兵"] * A["士気"] >= B["兵"] * B["士気"] else ("敵", "味方")
        L = b[lose]
        chase = args.選択 != "止める" if win == "味方" else True
        if chase:
            c = round(L["兵"] * r.uniform(0.10, 0.30))
            L["兵"] -= c
            L["死傷"] += c
            extra = "追い討ちで %s の兵 %d が討たれた" % (lose, c)
        else:
            extra = "追わなかった"
        res = "%s の勝ち。%s。死傷 味方 %d・敵 %d。残り 味方 %d・敵 %d" % (win, extra, A["死傷"], B["死傷"], A["兵"], B["兵"])
        b["記録"].append(res)
        b["結果"] = res
        pc_gain(st, "統率", 8 if win == "味方" else 4, "合戦")
        st.setdefault("合戦の記録", []).append(b)
        st["合戦"] = None
        log(st, "合戦 %s：%s" % (b["名"], res))
        print(res)
    keep_rng(st, r)
    save_state(st)


# ---------------------------------------------------------------- 籠城
def cmd_siege(args):
    st = load_state()
    r = rng(st)
    if args.動作 == "始める":
        s = {"名": args.名, "攻め": json.loads(args.攻め), "守り": json.loads(args.守り), "週": 0}
        s["守り"].setdefault("兵糧_週", 8)
        s["守り"].setdefault("城の固さ", 40)
        s["守り"].setdefault("士気", 70)
        s["攻め"].setdefault("士気", 70)
        st["籠城"].append(s)
        save_state(st)
        print("籠城を始めた：%s" % args.名)
        return
    for s in st["籠城"]:
        print(json.dumps(s, ensure_ascii=False))


def do_sieges(st, r):
    keep = []
    for s in st["籠城"]:
        s["週"] += 1
        A, D = s["攻め"], s["守り"]
        D["兵糧_週"] -= 1
        if D["兵糧_週"] < 0:
            D["士気"] -= 8
        D["士気"] -= 1
        A["士気"] -= 1 + (2 if s["週"] > 8 else 0)
        ratio = A["兵"] / max(1, D["兵"] * (1 + D["城の固さ"] / 50))
        fall = max(0.0, 0.02 * ratio + (0.10 if D["兵糧_週"] < 0 else 0) + (0.15 if D["士気"] < 25 else 0) - 0.03)
        if r.random() < fall:
            notify(st, "【落城】%s が落ちた（%d週目）" % (s["名"], s["週"]), "籠城")
            continue
        if A["士気"] < 25:
            notify(st, "【囲みが解けた】%s の攻め手が引き上げた（%d週目）" % (s["名"], s["週"]), "籠城")
            continue
        if s["週"] % 4 == 0:
            notify(st, "【籠城 %d週】%s：城の兵糧 %d週分・士気 %d／攻め手 士気 %d（落ちる見込み 週%.0f%%）" % (s["週"], s["名"], D["兵糧_週"], D["士気"], A["士気"], fall * 100), "籠城")
        keep.append(s)
    st["籠城"] = keep


# ---------------------------------------------------------------- 年表（圏の外）と死
def do_timeline(st, r):
    y, m, w = ymw(st["t"])
    if w != 1:
        return
    tl = data("timeline", [])
    done = set(st["年表_済み"])
    for e in tl:
        if e["id"] in done:
            continue
        em = e.get("月") or 1
        if (e["年"], em) > (y, m):
            continue
        st["年表_済み"].append(e["id"])
        ring = e.get("圏", 5)
        dist = max(0, ring - st["圏"])
        if ring <= sim_range(st):
            # 圏の中：年表は起こさない。シミュレーションに任せ、GMに「史実ではこの頃」と知らせる
            notify(st, "（GM）史実ではこの頃：%s。圏の中なので、起こすかどうかは情勢しだい" % e["内容"], "年表（GMだけ）", stop=False)
            continue
        # 前提の人物が死んでいれば、起こらない
        dead = [pid for pid in e.get("人物", []) if pid in st["死去"]]
        if dead and e.get("種類") in ("合戦", "同盟", "上洛", "家督", "政変"):
            st["史実のずれ"].append([st["t"], e["id"], "起こらなかった（%s が既に亡い）" % "・".join(dead)])
            notify(st, "（GM）史実の「%s」は起こらなかった（%s が亡い）" % (e["内容"], "・".join(dead)), "年表（GMだけ）", stop=False)
            continue
        text = e["内容"]
        shake = e.get("揺らぎ") or 0
        if e.get("勝者") and shake and r.random() < shake * 0.5:
            # 史実がひっくり返る（少しだけ）
            others = [x for x in e.get("勢力", []) if x != e["勝者"]]
            if others:
                nw = r.choice(others)
                text = "%s ……しかし、史実と違い %s が勝った" % (e["内容"], nw)
                st["史実のずれ"].append([st["t"], e["id"], "勝者 %s → %s" % (e["勝者"], nw)])
                # この合戦で死ぬはずだった勝ち方の側の人は、生き延びるかもしれない
                for pid in e.get("人物", []):
                    p = find_person(pid)
                    if p and _killed_by_event(p) and p.get("没年") == e["年"]:
                        st["没年_揺らぎ"][pid] = r.randint(3, 20)
        elif e.get("種類") == "死去":
            marked = False
            for pid in e.get("人物", []):
                if pid in st["死去"] or st["没年_揺らぎ"].get(pid, 0) != 0:
                    continue  # 揺らいだ人の死は、揺らいだ年に別に処理する
                pp = find_person(pid)
                if not pp or not pp.get("没年") or abs(pp["没年"] - e["年"]) > 1:
                    continue  # 出来事に名が出ているだけの人（葬った側など）は死なせない
                st["死去"][pid] = [st["t"], e["内容"]]
                marked = True
            if not marked:
                continue
        else:
            for pid in e.get("人物", []):
                p = find_person(pid)
                if p and _killed_by_event(p) and p.get("没年") == e["年"] and e.get("種類") in ("合戦", "政変"):
                    st["死去"][pid] = [st["t"], e["内容"]]
        # 知らせは、遠いほど遅れ、ぼやける（遅れは知らせの「届く週」に）
        delay = dist * 2 + r.randint(0, 2)
        st.setdefault("届く知らせ", []).append({"t": st["t"] + delay, "内容": blur(r, text, dist), "圏": ring})
    # 年表に載らない死
    now = START_YEAR + st["t"] / 48.0
    for p in all_people():
        pid = p["id"]
        if pid in st["死去"] or not p.get("生年") or now < p["生年"]:
            continue
        ring = p.get("圏", 5)
        inside = ring <= sim_range(st)
        why = None
        if natural_limit(st, p) is not None:
            if not is_alive(st, p):
                why = p.get("没因") or "病"
        elif p.get("没年"):
            if inside:
                # 圏の中で、史実では討たれた人：年齢で振る（年の初めに）
                if m == 1:
                    a_ = age_at(p, st["t"])
                    q = 0.0 if a_ < 50 else 0.04 if a_ < 60 else 0.09 if a_ < 70 else 0.18
                    if r.random() < q:
                        why = "病"
            elif now >= p["没年"] + 1.0:
                why = p.get("没因") or "史実どおり"
        else:
            # 没年の無い人（架空の人など）：年齢で振る
            if m == 1:
                a_ = age_at(p, st["t"])
                q = 0.0 if a_ < 45 else 0.03 if a_ < 55 else 0.06 if a_ < 65 else 0.12 if a_ < 75 else 0.22
                if r.random() < q:
                    why = "病"
        if not why:
            continue
        st["死去"][pid] = [st["t"], "%s（%s）" % (p["名"], why)]
        if inside:
            notify(st, "【死去】%s が亡くなった（%s、%d歳）" % (p["名"], why, int(age_at(p, st["t"]))), "死去")
        else:
            st.setdefault("届く知らせ", []).append({"t": st["t"] + ring * 2, "内容": "%s が亡くなったらしい" % p["名"], "圏": ring})


def blur(r, text, dist):
    if dist >= 3 and r.random() < 0.3:
        return text + "（という噂。尾ひれがついているかもしれない）"
    return text


def deliver_news(st):
    keep = []
    for n in st.get("届く知らせ", []):
        if n["t"] <= st["t"]:
            notify(st, "【遠い知らせ】" + n["内容"], "知らせ", stop=n.get("圏", 5) <= st["圏"] + 2)
        else:
            keep.append(n)
    st["届く知らせ"] = keep


# ---------------------------------------------------------------- おぼろげな夢
def do_dreams(st, r):
    """年に数回、これから起こる史実の断片を夢に見る。中身は正しいが、欠けている"""
    pc = st["主人公"]
    p = 0.06  # 週に6%（年に3回ほど）
    if r.random() > p:
        return
    tl = data("timeline", [])
    y, m, w = ymw(st["t"])
    cand = [e for e in tl if e["id"] not in st["年表_済み"] and 0 < (e["年"] - y) <= 12 and e.get("圏", 5) <= 4]
    if not cand:
        cand = [e for e in tl if e["id"] not in st["年表_済み"] and 0 < (e["年"] - y) <= 20]
    if not cand:
        return
    # 近い出来事・越中に近い出来事ほど見やすい
    wts = {e["id"]: (6 - e.get("圏", 5)) * 2 + max(0, 12 - (e["年"] - y)) for e in cand}
    eid = weighted(r, wts)
    e = next(x for x in cand if x["id"] == eid)
    frag = fragment(r, e)
    st["夢"].append({"t": st["t"], "年表id": e["id"], "断片": frag})
    notify(st, "【夢】" + frag, "夢")


def fragment(r, e):
    sea = season(e.get("月") or r.randint(1, 12))
    keys = []
    txt = e["内容"]
    # 固有名を伏せ、手がかりを一つか二つだけ残す
    clues = [("季節", "%sの気配" % sea), ("場所", "%sのどこか" % e.get("地域", "どこか")), ("種類", {"合戦": "鬨の声と、倒れる旗", "死去": "誰かの葬列", "家督": "新しい主の前に並ぶ家臣たち", "同盟": "盃を交わす二人", "一揆": "念仏を唱えながら押し寄せる人の群れ", "築城": "土を運ぶ人足と、新しい櫓", "上洛": "都へ向かう長い行列", "政変": "燃える屋敷", "災害": "揺れる大地、崩れる山", "和睦": "槍を伏せる兵"}.get(e.get("種類"), "知らない景色"))]
    r.shuffle(clues)
    keys = clues[:2]
    # まれに、名を一つだけ聞き取る
    if r.random() < 0.25 and e.get("勢力"):
        keys.append(("名", "「%s」という声" % r.choice(e["勢力"])))
    return "／".join(k[1] for k in keys)


# ---------------------------------------------------------------- 1週
def advance_one(st, r):
    st["t"] += 1
    y, m, w = ymw(st["t"])
    pc = st["主人公"]
    # 年の初めの処理：関係の弱い感情は0へ寄る
    if m == 1 and w == 1:
        for who, rel in st["関係"].items():
            base = rel.get("基", {})
            for k in ("好意", "信頼"):
                v = rel.get(k, 0)
                b = base.get(k, 0)
                if v > b:
                    rel[k] = v - 1
                elif v < b:
                    rel[k] = v + 1
        for f in st["勢力"].values():
            if not f.get("滅亡"):
                faction_leader(st, f)
        notify(st, "年が明けた：%s。瀬島 %d歳（数え %d）" % (era(y), int(age_at(pc, st["t"])), int(age_at(pc, st["t"])) + 1), "暦", stop=False)
    for c in data("calendar", []):
        if c["月"] == m and c["週"] == w:
            notify(st, "【暦】" + c["内容"], "暦", stop=c.get("止める", False))
    do_economy(st, r)
    do_clocks(st, r)
    do_factions(st, r)
    do_agenda(st)
    do_events(st, r)
    do_sieges(st, r)
    do_timeline(st, r)
    deliver_news(st)
    do_dreams(st, r)
    do_routine(st, r)
    pc_aging(st)
    # 毎週抜ける疲れ：1（休む日があれば2）＋体力÷50（瀬島の希望：体力が高いほど疲れが抜ける）
    recover = (2 if st["過ごし方"].get("休む") else 1) + pc["能力"].get("体力", 0) / 50.0
    pc["疲れ"] = round(max(0, pc.get("疲れ", 0) - recover), 2)


def cmd_advance(args):
    st = load_state()
    r = rng(st)
    n = args.週
    st["知らせ"] = []
    ran = 0
    for _ in range(n):
        advance_one(st, r)
        ran += 1
        if any(x["止める"] for x in st["知らせ"]):
            break
    keep_rng(st, r)
    save_state(st, snapshot=True)
    print("%d週進めた → %s" % (ran, datestr(st["t"])))
    for x in st["知らせ"]:
        print("- [%s] %s%s" % (datestr(x["t"]), x["内容"], "　（止まる）" if x["止める"] else ""))
    ups = [u for u in st["伸び"] if u[0] > st["t"] - ran]
    if ups:
        agg = {}
        for _, s, n_, _w in ups:
            agg[s] = agg.get(s, 0) + n_
        print("能力の動き：" + "・".join("%s %+d" % kv for kv in agg.items()))


# ---------------------------------------------------------------- 見る
def show_pc(st, gm=False):
    pc = st["主人公"]
    age = age_at(pc, st["t"])
    print("## 瀬島%s（%d歳・数え%d）" % (pc.get("名", ""), int(age), int(age) + 1))
    print("| 能力 | 値 |" + (" 素質 | 成長型 | 経験 |" if gm else ""))
    print("|---|---|" + ("---|---|---|" if gm else ""))
    for s in STATS:
        row = "| %s | %d |" % (s, pc["能力"].get(s, 0))
        if gm:
            row += " %d | %s | %.1f |" % (pc["素質"][s], pc["成長型"].get(s, "普通"), pc["経験"].get(s, 0))
        print(row)
    print("疲れ %d／10。傷病：%s" % (pc.get("疲れ", 0), pc.get("傷病") or "なし"))
    print("過ごし方：" + "・".join("%s %d日" % kv for kv in st["過ごし方"].items()))
    ji = st["字"]
    print("字：%s（%s）" % (ji.get("字") or "まだ引いていない", "今週は使った" if ji.get("最後に使った週") == st["t"] else "今週は使える"))


def cmd_show(args):
    st = load_state()
    what = args.対象
    gm = args.gm
    if what in (None, "全部", "家"):
        print("# %s　影響圏 %d（シミュレーションは圏%dまで）" % (datestr(st["t"]), st["圏"], sim_range(st)))
        ie = st["家"]
        print("## 瀬島家：石高 %s・銭 %.1f貫・兵糧 %.1f石・兵 %s" % (ie.get("石高"), ie.get("銭", 0), ie.get("兵糧", 0), ie.get("兵")))
        print("| 村 | 石高 | 人口 | 民心 | 門徒の力 | 治安 | 開発 |")
        print("|---|---|---|---|---|---|---|")
        for v in st["村"]:
            print("| %s | %s | %s | %s | %s | %s | %s |" % (v["名"], v.get("石高"), v.get("人口"), v.get("民心"), v.get("門徒の力"), v.get("治安"), v.get("開発")))
        if st.get("作柄"):
            print("今年の作柄：%s" % st["作柄"][0])
        show_pc(st, gm=gm)
        print("## 関係")
        print("| 人 | 信頼 | 好意 | 警戒 | 貸し借り |")
        print("|---|---|---|---|---|")
        for who, rel in st["関係"].items():
            print("| %s | %s | %s | %s | %s |" % (who, rel.get("信頼", 0), rel.get("好意", 0), rel.get("警戒", 0), rel.get("貸し", 0)))
        print("## クロック（公開）")
        for c in data("clocks", []):
            if c.get("隠し") and not gm:
                continue
            if c.get("始まり") and st["t"] < t_of(*c["始まり"]):
                continue
            print("- %s %d/%d" % (c["名"], st["クロック"].get(c["id"], 0), c["最大"]))
        if st["一手"] and gm:
            print("## 人物の一手（GM）")
            for a in st["一手"]:
                print("- %s：%s（%s）" % (a["人物"], a["内容"], datestr(a["t"])))
        if st["監視"] and gm:
            print("## 監視（GM）")
            for wch in st["監視"]:
                print("- %s %s %s → %s" % (wch["変数"], wch["比較"], wch["値"], wch["内容"]))
    elif what == "主人公":
        show_pc(st, gm=gm)
    elif what == "勢力":
        print("| 勢力 | 圏 | 当主 | 石高 | 兵 | 安定 | 状態 |")
        print("|---|---|---|---|---|---|---|")
        for f in sorted(st["勢力"].values(), key=lambda x: x.get("圏", 5)):
            lead = faction_leader(st, f)
            print("| %s | %s | %s | %s | %s | %s | %s |" % (f["名"], f.get("圏"), lead["名"] if lead else f.get("当主") or "", f.get("石高"), f.get("兵"), f.get("安定"), "滅" if f.get("滅亡") else ("動く" if f.get("圏", 5) <= sim_range(st) else "年表")))
    elif what == "武将":
        rows = []
        for p in all_people():
            if not is_alive(st, p) and p["id"] not in st["死去"]:
                if START_YEAR + st["t"] / 48 < p.get("生年", 0):
                    continue
            rows.append(p)
        print("| 名 | 年 | 圏 | " + " | ".join(STATS) + " | 状態 |")
        print("|---|---|---|" + "---|" * len(STATS) + "---|")
        for p in sorted(rows, key=lambda x: (x.get("圏", 5), x.get("生年", 0))):
            s = npc_stats(p, st["t"], st)
            dead = p["id"] in st["死去"]
            print("| %s | %d | %s | %s | %s |" % (p["名"], int(age_at(p, st["t"])), p.get("圏", "?"), " | ".join(str(s[k]) for k in STATS), "没" if dead else ""))
    elif what == "年表":
        tl = data("timeline", [])
        y, _, _ = ymw(st["t"])
        for e in tl:
            if e["id"] in st["年表_済み"]:
                continue
            if e["年"] <= y + (args.年 or 3):
                print("- %d年%s月 [圏%s] %s" % (e["年"], e.get("月") or "?", e.get("圏"), e["内容"]))
        if st["史実のずれ"]:
            print("## 史実のずれ")
            for x in st["史実のずれ"]:
                print("- %s %s %s" % (datestr(x[0]), x[1], x[2]))
    elif what == "夢":
        for d in st["夢"]:
            print("- %s：%s%s" % (datestr(d["t"]), d["断片"], "　（GM：%s）" % d["年表id"] if gm else ""))
    elif what == "記録":
        for t, text in st["記録"][-(args.年 or 40):]:
            print("- %s %s" % (datestr(t), text))
    else:
        p = find_person(what)
        if not p:
            sys.exit("見られるもの：家・主人公・勢力・武将・年表・夢・記録、または人の名")
        s = npc_stats(p, st["t"], st)
        print("## %s（%d歳）%s" % (p["名"], int(age_at(p, st["t"])), "　没" if p["id"] in st["死去"] else ""))
        print("能力：" + "・".join("%s %d" % (k, s[k]) for k in STATS))
        if gm:
            print("素質：" + "・".join("%s %d" % (k, p["素質"].get(k, 0)) for k in STATS) + "　成長型 " + p.get("成長型", "普通"))
            print("性格：" + "・".join("%s %d" % (k, p.get("性格", {}).get(k, 50)) for k in SEIKAKU) + "　方針 " + (p.get("方針") or ""))
            print("没年のずれ：%+d" % st["没年_揺らぎ"].get(p["id"], 0))


# ---------------------------------------------------------------- 書き換え
def cmd_rel(args):
    st = load_state()
    rel = st["関係"].setdefault(args.人物, {"信頼": 0, "好意": 0, "警戒": 0, "貸し": 0})
    lo, hi = (-5, 5) if args.項目 in ("信頼", "好意") else (0, 5) if args.項目 == "警戒" else (-9, 9)
    before = rel.get(args.項目, 0)
    rel[args.項目] = max(lo, min(hi, before + args.増減))
    if args.残る and args.項目 in ("信頼", "好意"):
        base = rel.setdefault("基", {})
        base[args.項目] = max(lo, min(hi, base.get(args.項目, 0) + args.増減))
    st["関係の履歴"].append([st["t"], args.人物, args.項目, before, rel[args.項目], args.理由 + ("（残る）" if args.残る else "")])
    save_state(st)
    print("%s の %s：%d → %d（%s）" % (args.人物, args.項目, before, rel[args.項目], args.理由))


def cmd_res(args):
    st = load_state()
    apply_effect(st, args.名, args.増減, args.理由)
    save_state(st)
    print("%s %+g（%s）" % (args.名, args.増減, args.理由))


def cmd_village(args):
    st = load_state()
    v = next((x for x in st["村"] if x["名"] == args.村), None)
    if not v:
        sys.exit("その村はない")
    before = v.get(args.項目, 0)
    v[args.項目] = max(0, min(100 if args.項目 not in ("石高", "人口") else 10 ** 6, before + args.増減))
    log(st, "村 %s %s %s→%s（%s）" % (args.村, args.項目, before, v[args.項目], args.理由))
    save_state(st)
    print("%s の %s：%s → %s" % (args.村, args.項目, before, v[args.項目]))


def cmd_flag(args):
    st = load_state()
    if args.動作 == "立てる":
        if args.旗 not in st["旗"]:
            st["旗"].append(args.旗)
    elif args.動作 == "下ろす":
        st["旗"] = [f for f in st["旗"] if f != args.旗]
    log(st, "旗 %s %s" % (args.動作, args.旗))
    save_state(st)
    print("旗：" + "・".join(st["旗"]))


def cmd_agenda(args):
    st = load_state()
    st["一手"].append({"t": st["t"] + args.週後, "人物": args.人物, "内容": args.内容})
    save_state(st)
    print("%s の一手を %s に置いた" % (args.人物, datestr(st["t"] + args.週後)))


def cmd_watch(args):
    st = load_state()
    st["監視"].append({"変数": args.変数, "比較": args.比較, "値": float(args.値), "内容": args.内容})
    save_state(st)
    print("監視を置いた：%s %s %s → %s" % (args.変数, args.比較, args.値, args.内容))


def cmd_clock(args):
    st = load_state()
    before = st["クロック"].get(args.id, 0)
    st["クロック"][args.id] = max(0, before + args.増減)
    log(st, "クロック %s %d→%d（%s）" % (args.id, before, st["クロック"][args.id], args.理由))
    save_state(st)
    print("%s：%d → %d" % (args.id, before, st["クロック"][args.id]))


MILESTONES = {2: "元服、または砺波の寺・国人の重い人と縁を結んだ", 3: "家督相続、郡の旗頭、守護代家の重臣", 4: "越中の半分を押さえる、大名と同盟・縁組、大きな合戦で名を上げる", 5: "越中を一つにまとめる、官位、上洛の道"}


def cmd_ring(args):
    st = load_state()
    if args.動作 == "広げる":
        if st["圏"] >= 5:
            sys.exit("もう天下まで")
        st["圏"] += 1
        log(st, "影響圏が %d に広がった：%s" % (st["圏"], args.理由))
        save_state(st)
        print("影響圏 %d（シミュレーションは圏%dまで）。節目：%s" % (st["圏"], sim_range(st), args.理由))
        print("GM：新しく動きだす勢力の数値を、いまの史実に合わせて `勢力 設定` で直すこと。")
    else:
        print("影響圏 %d。次の節目（圏%d）：%s" % (st["圏"], st["圏"] + 1, MILESTONES.get(st["圏"] + 1, "―")))


def cmd_faction(args):
    st = load_state()
    f = st["勢力"].get(args.id)
    if not f:
        sys.exit("その勢力はない：" + "・".join(st["勢力"]))
    val = json.loads(args.値)
    before = f.get(args.項目)
    if args.項目 == "関係":
        f.setdefault("関係", {}).update(val)
    else:
        f[args.項目] = val
    log(st, "勢力 %s %s %s→%s（%s）" % (args.id, args.項目, before, val, args.理由))
    save_state(st)
    print("%s の %s：%s → %s" % (f["名"], args.項目, before, val))


def cmd_rollback(args):
    p = os.path.join(SNAP, "%05d.json" % args.t)
    if not os.path.exists(p):
        sys.exit("その週の控えはない")
    save_json(STATE, load_json(p))
    print("%s に戻した" % datestr(args.t))


def cmd_roll(args):
    st = load_state()
    r = rng(st)
    x = r.random()
    keep_rng(st, r)
    log(st, "乱数 %.3f（%s）" % (x, args.理由))
    save_state(st)
    print("%.3f（%s）" % (x, args.理由))


# ---------------------------------------------------------------- 試運転
def cmd_trial(args):
    """主人公の伸びを試す：素質と過ごし方を決めて、N年回す（状態は書き換えない）"""
    r = random.Random(args.seed)
    st = {"t": 0, "主人公": {"生年": 1534, "素質": {s: args.素質 for s in STATS}, "能力": {}, "経験": {s: 0 for s in STATS}, "衰え": {s: 0 for s in STATS},
                            "成長型": {s: "普通" for s in STATS}, "疲れ": 0}, "過ごし方": {}, "旗": [a["要る旗"] for a in data("activities", []) if a.get("要る旗")], "伸び": []}
    pc = st["主人公"]
    pc["能力"] = {s: round(args.素質 * curve(s, 10, "普通")) for s in STATS}
    plan = {}
    for kv in args.割り振り:
        k, v = kv.split("=")
        plan[k] = int(v)
    st["過ごし方"] = plan
    print("10歳：" + "・".join("%s %d" % (s, pc["能力"][s]) for s in STATS))
    for yr in range(args.年):
        for _ in range(48):
            st["t"] += 1
            do_routine(st, r)
            pc_aging(st)
            pc["疲れ"] = max(0, pc["疲れ"] - (2 if plan.get("休む") else 1) - pc["能力"].get("体力", 0) / 50.0)
        a = int(age_at(pc, st["t"]))
        if a % 2 == 0 or yr == args.年 - 1:
            npc = {s: round(args.素質 * curve(s, a, "普通")) for s in STATS}
            print("%d歳：" % a + "・".join("%s %d(NPC %d)" % (s, pc["能力"][s], npc[s]) for s in STATS))


# ---------------------------------------------------------------- 口
def main():
    ap = argparse.ArgumentParser(prog="sengoku.py", description="瀬島家の野望 エンジン")
    sp = ap.add_subparsers(dest="cmd")

    p = sp.add_parser("始める"); p.add_argument("--seed", type=int); p.add_argument("--force", action="store_true"); p.set_defaults(f=cmd_start)
    p = sp.add_parser("素質"); p.add_argument("動作", choices=["振る", "選ぶ"]); p.add_argument("番号", type=int, nargs="?"); p.set_defaults(f=cmd_sosh)
    p = sp.add_parser("字"); p.add_argument("動作", choices=["引く", "効き目", "使う", "常に", "見る"]); p.add_argument("文", nargs="?"); p.add_argument("--十人力", help="字「十」：十日分にする過ごし方の名"); p.set_defaults(f=cmd_ji)
    p = sp.add_parser("過ごし方"); p.add_argument("割り振り", nargs="+"); p.set_defaults(f=cmd_routine)
    p = sp.add_parser("進める"); p.add_argument("週", type=int, nargs="?", default=1); p.set_defaults(f=cmd_advance)
    p = sp.add_parser("見る"); p.add_argument("対象", nargs="?"); p.add_argument("--gm", action="store_true"); p.add_argument("--年", type=int); p.set_defaults(f=cmd_show)
    p = sp.add_parser("判定"); p.add_argument("能力"); p.add_argument("修正", type=int, nargs="?", default=0); p.add_argument("--理由"); p.set_defaults(f=cmd_check)
    p = sp.add_parser("対抗"); p.add_argument("能力"); p.add_argument("相手"); p.add_argument("--相手の能力"); p.add_argument("--修正", type=int, default=0); p.set_defaults(f=cmd_oppose)
    p = sp.add_parser("関係"); p.add_argument("人物"); p.add_argument("項目", choices=["信頼", "好意", "警戒", "貸し"]); p.add_argument("増減", type=int); p.add_argument("理由"); p.add_argument("--残る", action="store_true", help="長く残る変化（戻り先も動かす）"); p.set_defaults(f=cmd_rel)
    p = sp.add_parser("資源"); p.add_argument("名"); p.add_argument("増減", type=float); p.add_argument("理由"); p.set_defaults(f=cmd_res)
    p = sp.add_parser("村"); p.add_argument("村"); p.add_argument("項目"); p.add_argument("増減", type=float); p.add_argument("理由"); p.set_defaults(f=cmd_village)
    p = sp.add_parser("旗"); p.add_argument("動作", choices=["立てる", "下ろす"]); p.add_argument("旗"); p.set_defaults(f=cmd_flag)
    p = sp.add_parser("一手"); p.add_argument("人物"); p.add_argument("週後", type=int); p.add_argument("内容"); p.set_defaults(f=cmd_agenda)
    p = sp.add_parser("監視"); p.add_argument("変数"); p.add_argument("比較", choices=["<", "<=", ">", ">=", "=="]); p.add_argument("値"); p.add_argument("内容"); p.set_defaults(f=cmd_watch)
    p = sp.add_parser("クロック"); p.add_argument("id"); p.add_argument("増減", type=int); p.add_argument("理由"); p.set_defaults(f=cmd_clock)
    p = sp.add_parser("圏"); p.add_argument("動作", choices=["見る", "広げる"]); p.add_argument("理由", nargs="?", default=""); p.set_defaults(f=cmd_ring)
    p = sp.add_parser("勢力"); p.add_argument("id"); p.add_argument("項目"); p.add_argument("値"); p.add_argument("理由"); p.set_defaults(f=cmd_faction)
    p = sp.add_parser("合戦"); p.add_argument("動作", choices=["始める", "布陣", "先陣", "本戦", "締める", "見る"]); p.add_argument("選択", nargs="?")
    p.add_argument("--名"); p.add_argument("--地形", default="平地", choices=list(TERRAIN)); p.add_argument("--味方"); p.add_argument("--敵"); p.set_defaults(f=cmd_battle)
    p = sp.add_parser("籠城"); p.add_argument("動作", choices=["始める", "見る"]); p.add_argument("--名"); p.add_argument("--攻め"); p.add_argument("--守り"); p.set_defaults(f=cmd_siege)
    p = sp.add_parser("務め"); p.add_argument("動作", choices=["足す", "選ぶ", "見る"]); p.add_argument("名", nargs="?"); p.add_argument("--村"); p.add_argument("--人日", type=float); p.add_argument("--効果"); p.add_argument("--メモ"); p.set_defaults(f=cmd_duty)
    p = sp.add_parser("乱数"); p.add_argument("理由"); p.set_defaults(f=cmd_roll)
    p = sp.add_parser("戻す"); p.add_argument("t", type=int); p.set_defaults(f=cmd_rollback)
    p = sp.add_parser("試す"); p.add_argument("--素質", type=int, default=80); p.add_argument("--年", type=int, default=20); p.add_argument("--seed", type=int, default=1); p.add_argument("割り振り", nargs="+"); p.set_defaults(f=cmd_trial)
    p = sp.add_parser("助け"); p.set_defaults(f=lambda a: ap.print_help())

    args = ap.parse_args()
    if not getattr(args, "f", None):
        ap.print_help()
        return
    args.f(args)


if __name__ == "__main__":
    main()
