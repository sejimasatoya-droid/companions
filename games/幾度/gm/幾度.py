# -*- coding: utf-8 -*-
"""幾度（いくたび）：人生を繰り返すエンジン（GM専用）

一生＝現実の1日。第1生は 2026-12-17 15:50（日本時間）、第2生からは前の生が終わったあとの最初の朝7時に生まれる。1年＝現実の18分、
80歳で終わる。死んでから次の生まれまでは「狭間」。
判断はすべて確率を出してから振り、出力を判断記録.md にそのまま写す。あとから変えない。

使い方（games/幾度/gm で）:
  python 幾度.py 初期化 [--seed N]
  python 幾度.py 見る                          いまの状態（GM用）
  python 幾度.py 時刻                          いまの現実時刻が、第何生の何歳か（狭間か）
  python 幾度.py 換算 生 年齢                  例: 換算 1 7.5 → 現実の時刻
  python 幾度.py 生まれる [--拾い手 名] [--seed N]   次の生を始める（狭間の終わりに）
  python 幾度.py 年 [--n 1] [--seed N]          一年ずつ振る：世界・体・危機・生業の移り・出来事の種
  python 幾度.py 啓示 [--長さ 一語|一文|長い] [--場 像|夢|起きて|危機]   届くか振る（回数を使う）
  python 幾度.py 従う 合う [--押し n]          ミアが啓示に従うか（合う 0〜3：理由がミアの価値と今に合うか）
  python 幾度.py 判定 確率 理由...              成否を振る
  python 幾度.py 技 素質 難しさ [--種 判定の種類] 理由...   ミアの素質で振る（難しさ 0〜5）
  python 幾度.py 経験 種類 量 理由...           例: 経験 武 1.5 狼から羊を守った（死ぬとポイントになる）
  python 幾度.py 縁 名 増減                     例: 縁 ヨナス 0.1 ／ 縁 像 0.05（石への想い）
  python 幾度.py 動かす キー 増減 理由...       例: 動かす 体 -0.2 冬の川
  python 幾度.py 記す キー 値                   例: 記す 生業 薬師 ／ 記す 居場所 黒森のへりの小屋
  python 幾度.py 死 死因...                     この生を閉じ、ポイントを渡す（年が「死」を出したら）
  python 幾度.py 開く 能力ID...                 ポイントを使って能力を開く
  python 幾度.py 使う 能力ID 理由...            使う能力を使う（回数を減らす）
  python 幾度.py 予約 能力ID 条件... ／ 予約 消す 能力ID     瀬島がいないあいだに使ってよい条件
  python 幾度.py 持つ 文... ／ 持つ 消す           届かなかった啓示を石が持っておく（一つだけ。次に像の前に来たとき振る）
  python 幾度.py 預ける 年齢 文...              預け言（その年齢になったら届ける啓示）
  python 幾度.py 書き足す 場面.json [--消す 1]   場面を物語.js に足す（--消す 1：まだ来ていない場面を捨ててから）
  python 幾度.py 出す                           物語.js と 石.html を出し直す
  python 幾度.py 釣り合い [--n 300] [--生 40]    何百生もまわして、偏りと繰り返しを確かめる
"""
import argparse
import json
import math
import random
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from 表 import CATS, APT, PATHS, NEXT, GUARD, NPCS, WORLD, WORLD_LEN, EVENTS  # noqa: E402

STATE = HERE / "状態.json"
LOG = HERE / "判断記録.md"
STORY = HERE.parent / "物語.js"
PAGE = HERE.parent / "石.html"
ABIL = json.loads((HERE.parent / "能力表.json").read_text(encoding="utf-8"))
AB = {a["id"]: a for a in ABIL["能力"]}
JST = timezone(timedelta(hours=9))
FIRST = datetime(2026, 12, 17, 15, 50, tzinfo=JST)   # 第1生（瀬島が「今から始めてよい」と言った）
WAKE_HOUR = 7                                         # 第2生からは、死んだあとの最初の朝7時に生まれる
STARTS = {"1": FIRST.isoformat()}                     # 生ごとの生まれた時刻（状態.json の「始まり」）
YEAR_MIN = 18.0
MAXAGE = 80.0
VALLEY = {"村", "山", "森"}          # 谷の中（像の声が届く範囲）
SEASON = ["冬", "春", "夏", "秋"]


# ---------------------------------------------------------------- 時間
def life_start(n):
    v = STARTS.get(str(n))
    return datetime.fromisoformat(v) if v else None


def next_start(death):
    t = death.astimezone(JST).replace(hour=WAKE_HOUR, minute=0, second=0, microsecond=0)
    return t if t > death else t + timedelta(days=1)


def real_of(n, age):
    return life_start(n) + timedelta(minutes=age * YEAR_MIN)


def life_of(real):
    n = 0
    for k, v in STARTS.items():
        if datetime.fromisoformat(v) <= real and int(k) > n:
            n = int(k)
    if n == 0:
        return 0, 0.0
    return n, (real - life_start(n)).total_seconds() / 60 / YEAR_MIN


def age_str(age):
    if age < 0:
        return "生まれる前"
    y = int(math.floor(age + 1e-9))
    return f"{y}歳の{SEASON[min(3, int((age - y) * 4 + 1e-9))]}"


# ---------------------------------------------------------------- 状態
def clip(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def r2(x):
    return round(x, 2)


def load():
    st = json.loads(STATE.read_text(encoding="utf-8"))
    STARTS.clear()
    STARTS.update(st.setdefault("始まり", {"1": FIRST.isoformat()}))
    st["始まり"] = STARTS
    return st


def save(st):
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


def initial(seed):
    return {"seed": seed, "生": 0, "始まり": {"1": FIRST.isoformat()}, "点": {c: 0 for c in CATS}, "開いた": {"祈01": 0}, "点の動き": [],
            "使った出来事": {}, "生の記録": [], "予約": {}, "始まりの選び": {}, "ミア": None}


def fx(st, key):
    """開いた能力の効き目の合計（開いたらすぐ効く。生まれつきのもの〔素質・想い・縁〕は次に生まれるときに効く）"""
    return sum(AB[i]["効"].get(key, 0) for i in st["開いた"])


def has(st, i):
    return i in st["開いた"]


def charges(st, i):
    a = AB[i]
    if a["回数"] is None:
        return None
    base = a["回数"]
    if i == "祈01":
        base += fx(st, "回数.啓示")
    base += fx(st, "回数." + i)
    return int(base)


def write_log(lines, head):
    if not LOG.exists():
        LOG.write_text("# 【GM専用】判断記録\n\n> `幾度.py` の出力をそのまま写す。振る前に、なぜその引数にしたかを一行書く。"
                       "物語にする前に見直し、変えたときは何を・なぜを書く。あとから変えない。\n", encoding="utf-8")
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"\n### {head}\n")
        for s in lines:
            f.write((s if s.startswith(("-", " ")) else "- " + s) + "\n")


def get_rng(a):
    seed = a.seed if a.seed is not None else random.SystemRandom().randrange(10 ** 8)
    return random.Random(seed), seed


# ---------------------------------------------------------------- 生まれる
def born(st, rng, log, guardian=None):
    st["生"] += 1
    n = st["生"]
    apt = {}
    for k in APT:
        if k == "魔":
            v = rng.choices([0, 1, 2, 3], [35, 40, 20, 5])[0]
        else:
            v = rng.choices([1, 2, 3, 4], [20, 45, 28, 7])[0]
        apt[k] = float(v + fx(st, "素質." + k))
    g_pool = list(GUARD)
    choose = st["始まりの選び"].get("拾い手")
    if choose and (has(st, "縁03")):
        guardian = choose
    if guardian is None:
        guardian = rng.choices(g_pool, [GUARD[g]["w"] for g in g_pool])[0]
    G = GUARD[guardian]
    bond = {p: 0.0 for p in NPCS}
    for p, v in G["bond"].items():
        bond[p] = v
    for p in NPCS:
        bond[p] = clip(bond[p] + fx(st, "縁." + p))
    for p in st["始まりの選び"].get("縁の糸", []):
        bond[p] = clip(bond[p] + .3)
    omoi = .15 + fx(st, "想い") + (.1 if guardian in ("ロルフ", "オーラ") else 0)
    world = {}
    for wid, y, sway, *_ in WORLD:
        world[wid] = y + rng.randint(-sway, sway)
    mia = {"年齢": 0.0, "年": 0, "生死": "生", "拾い手": guardian, "生業": G["path"], "段階": "幼い",
           "居場所": PATHS[G["path"]]["place"], "地形": PATHS[G["path"]]["terrain"],
           "体": 1.0, "傷": [], "素質": apt, "想い": r2(omoi), "恐れ": .2, "縁": bond,
           "連れ合い": None, "子": 0, "世界": world, "起きた世界": [], "像": "無事", "経験": {c: 0.0 for c in CATS},
           "使った回数": {}, "今生の出来事": [], "預け言": [], "移り": [[0, G["path"]]], "死因": None,
           "手が覚えている": st["始まりの選び"].get("手が覚えている", []),
           "書き残し": st["始まりの選び"].get("書き残し")}
    st["ミア"] = mia
    st["始まりの選び"] = {}
    log(f"第{n}生　生まれる　現実 {life_start(n).isoformat(timespec='minutes')}")
    log(f"拾い手：{guardian}（{G['note']}）")
    log("素質：" + "　".join(f"{k}{int(v)}" for k, v in apt.items()))
    log(f"石への想い {mia['想い']}　世界の予定：" + "　".join(f"{w}{y}" for w, y in world.items()))
    if mia["手が覚えている"]:
        log(f"手が覚えている：{'、'.join(mia['手が覚えている'])}")
    if mia["書き残し"]:
        log(f"書き残し（像の根もと）：{mia['書き残し']}")
    return mia


# ---------------------------------------------------------------- 一年
BASE = [(0, .34), (1, .19), (5, .085), (15, .12), (40, .15), (60, .24), (70, .36)]
EXP_SCALE = .15                # 一年ごとにたまる経験の重み（出来事で GM が足す分は別）
KIND_W = {"病": .45, "怪我": .25, "暴": .12, "飢": .18}
PATH_KIND = {"兵": {"暴": 3.5, "怪我": 1.5}, "盗賊": {"暴": 3.0, "怪我": 1.3}, "冒険者": {"怪我": 2.5, "暴": 2.0},
             "浮浪": {"飢": 2.5, "病": 1.6, "暴": 1.5}, "町の孤児": {"病": 1.5, "飢": 1.5}, "修道院": {"暴": .4},
             "羊飼い": {"怪我": 1.4, "飢": 1.2}, "鍛冶": {"怪我": 1.5}, "旅芸人": {"飢": 1.4, "暴": 1.2},
             "魔術": {"怪我": 1.6}, "薬師": {"病": 1.2}}
TRAVEL = {"旅芸人", "冒険者", "兵", "盗賊"}
POOR = {"浮浪", "町の孤児"}


def base_rate(age):
    r = BASE[0][1]
    for a, v in BASE:
        if age >= a:
            r = v
    return r


def active_world(mia, y):
    out = []
    for wid, _, _, name, mult, note in WORLD:
        s = mia["世界"][wid]
        if s <= y < s + WORLD_LEN.get(wid, 1):
            out.append((wid, name, mult, note))
    return out


def crisis_mult(st, mia, kind, y, wids):
    m = PATHS[mia["生業"]]["risk"] * PATH_KIND.get(mia["生業"], {}).get(kind, 1.0)
    f = 1 + fx(st, "危機")
    if y < 6:
        f += fx(st, "危機.幼")
    if y >= 60:
        f += fx(st, "危機.老")
    if kind == "病":
        f += fx(st, "危機.病")
        if {"赤咳", "灰熱病"} & set(wids):
            f += fx(st, "危機.疫")
    if kind in ("暴", "怪我"):
        f += fx(st, "危機." + kind)
    if kind == "飢":
        f += fx(st, "危機.飢")
        if {"飢饉", "灰の冬"} & set(wids):
            f += fx(st, "危機.飢饉")
        if mia["生業"] in TRAVEL:
            f += fx(st, "危機.野宿")
    if "灰の冬" in wids:
        f += fx(st, "危機.冬")
    if mia["生業"] in TRAVEL:
        f += fx(st, "危機.旅")
    if mia["生業"] in POOR:
        f += fx(st, "危機.貧")
    last = st["生の記録"][-1]["死因の種類"] if st["生の記録"] else None
    if last == kind:
        f += fx(st, "前の死")
    return m * max(.15, f)


def pick_event(st, mia, rng, y):
    pool, ws = [], []
    for e in EVENTS:
        eid, w, lo, hi, path, kind, text, hint = e
        if not (lo <= y <= hi) or eid in mia["今生の出来事"]:
            continue
        if path is not None and path != mia["生業"]:
            continue
        if eid == "不02" and st["生"] < 2:
            continue
        if eid in ("村01", "中02") and (eid == "村01" and mia["連れ合い"]):
            continue
        used = st["使った出来事"].get(eid, 0)
        w2 = w * (1.6 if path else 1.0) * (0.3 ** used)
        if eid == "少16" and fx(st, "縁.カイ") > 0:
            w2 *= 4
        pool.append(e)
        ws.append(w2)
    if not pool:
        return None
    e = rng.choices(pool, ws)[0]
    mia["今生の出来事"].append(e[0])
    st["使った出来事"][e[0]] = st["使った出来事"].get(e[0], 0) + 1
    return e


TW_WHO = ["拾い手", "ヨナス", "リーネ", "アンセルム", "オーラ", "ロルフ", "見知らぬ旅人", "年下の子", "年寄り", "仕事の仲間", "役人か兵", "獣か天気", "ミアひとり"]
TW_TURN = ["思いがけず良く転ぶ", "悪く転ぶ", "ほろ苦く終わる", "あとに尾を引く", "笑い話になる", "秘密になる", "誰かに借りができる",
           "誰かに貸しができる", "ミアの考えが一つ変わる", "何も起きなかったように見えて、何かが残る", "人の本性が見える", "取り返しがつかない"]
TW_AIR = ["霧", "雪", "長雨", "晴れて乾いた日", "祭りの前", "夜更け", "夜明け", "市の日", "熱い昼", "嵐のあと", "葬式のあと", "収穫のさなか"]


def twist(rng, mia):
    who = rng.choice(TW_WHO)
    if who == "拾い手":
        who = mia["拾い手"] if mia["拾い手"] != "孤児院" else "孤児院の修道女"
    return f"{who}／{rng.choice(TW_TURN)}／{rng.choice(TW_AIR)}"


def move_path(st, mia, rng, y, log, forced=None):
    cur = mia["生業"]
    opts = NEXT[cur]
    names, ws = [], []
    for nxt, w, apt, need in opts:
        if nxt == "魔術":
            m = mia["素質"]["魔"]
            if m < (2 if fx(st, "学院") else 3):
                continue
            w *= 1 + (m - 3)
        if apt and apt in mia["素質"]:
            w *= (0.6 + 0.25 * mia["素質"][apt])
        w *= 1 + fx(st, "行先." + nxt)
        if nxt in ("浮浪", "盗賊"):
            w *= max(.1, 1 + fx(st, "落ちる"))
        if mia["拾い手"] == "アンセルム" and nxt == "修道院":
            w *= 2
        if mia["拾い手"] == "オーラ" and nxt == "薬師":
            w *= 2.5
        if mia["拾い手"] == "ロルフ" and nxt in ("羊飼い", "冒険者"):
            w *= 1.8
        if mia["拾い手"] == "ベルタ" and nxt == "村の暮らし":
            w *= 1.5
        if forced and nxt != forced:
            continue
        names.append(nxt)
        ws.append(w)
    if not names:
        return None
    tot = sum(ws)
    log("  移り先の見込み：" + "　".join(f"{n} {w / tot:.0%}" for n, w in zip(names, ws)))
    nxt = rng.choices(names, ws)[0]
    if nxt != cur:
        mia["生業"] = nxt
        mia["居場所"] = PATHS[nxt]["place"]
        mia["地形"] = PATHS[nxt]["terrain"]
        mia["移り"].append([y, nxt])
        if PATHS[nxt]["terrain"] not in VALLEY:
            mia["経験"]["旅"] += .6
    return nxt


def year_roll(st, rng, log, quiet=False):
    mia = st["ミア"]
    y = mia["年"]
    out = {"死": False}
    wl = active_world(mia, y)
    wids = [w[0] for w in wl]
    if not quiet:
        log(f"**{y}歳**（現実 {real_of(st['生'], y).strftime('%m-%d %H:%M')}〜）　{mia['生業']}／{mia['居場所']}　体 {r2(mia['体'])}")
    for wid, name, mult, note in wl:
        if wid not in mia["起きた世界"]:
            mia["起きた世界"].append(wid)
            log(f"世界：{name}（{note}）")
            if wid == "審問":
                p = .5 * (fx(st, "像守") or 1)
                r = rng.random()
                if r < p:
                    mia["像"] = "傷"
                log(f"  像が壊されるか {p:.2f} 出目 {r:.2f} → {'像に傷（顔が削られる）' if r < p else '像は無事'}")
            if wid == "国境戦":
                p = .4
                r = rng.random()
                log(f"  谷が焼かれるか {p:.2f} 出目 {r:.2f} → {'焼かれる' if r < p else '焼かれない'}")
                if r < p:
                    mia["谷焼け"] = True
                if 15 <= y and mia["生業"] in ("村の暮らし", "羊飼い", "鍛冶", "村の子"):
                    p2 = .25
                    r2_ = rng.random()
                    log(f"  兵に取られるか {p2:.2f} 出目 {r2_:.2f}")
                    if r2_ < p2:
                        move_path(st, mia, rng, y, log, forced="兵") or log("  （兵に移れない）")
        elif not quiet:
            log(f"世界：{name}（つづき）")
    for wid, s in mia["世界"].items():
        if s == y + 1 and (fx(st, "予感") or fx(st, "噂")):
            log(f"予感：来年、{[w[3] for w in WORLD if w[0] == wid][0]}（ミアが胸騒ぎを覚える／噂を聞く）")
    # 素質の伸び
    P = PATHS[mia["生業"]]
    for k, g in P["grow"].items():
        mia["素質"][k] = r2(min(5, mia["素質"][k] + g + fx(st, "伸び." + k) + (fx(st, "伸び.見習い") if 11 <= y <= 18 else 0)))
    # 一年の経験
    for c, v in P["exp"].items():
        mia["経験"][c] += v * EXP_SCALE
    if mia["地形"] in VALLEY:
        mia["経験"]["祈"] += mia["想い"] * .5 * EXP_SCALE
    # 生業の移り
    stage_moved = None
    if mia["生業"] in ("村の子", "町の孤児") and 11 <= y <= 14:
        p = {11: .3, 12: .4, 13: .5, 14: 1.0}[y]
        r = rng.random()
        log(f"見習いに出るか {p:.2f} 出目 {r:.2f}")
        if r < p:
            stage_moved = move_path(st, mia, rng, y, log)
            mia["段階"] = "見習い"
    elif mia["段階"] == "見習い" and 16 <= y <= 19:
        p = {16: .35, 17: .45, 18: .6, 19: 1.0}[y]
        r = rng.random()
        log(f"独り立ちするか {p:.2f} 出目 {r:.2f}")
        if r < p:
            stage_moved = move_path(st, mia, rng, y, log)
            mia["段階"] = "独り立ち"
    elif mia["段階"] == "独り立ち" and y >= 20:
        p = .04 + (.04 if wl else 0)
        r = rng.random()
        if r < p:
            log(f"転機 {p:.2f} 出目 {r:.2f}")
            stage_moved = move_path(st, mia, rng, y, log)
    if fx(st, "旅立ち") and 10 <= y <= 16 and not mia.get("旅立ちの機会"):
        if rng.random() < .25 or y == 16:
            mia["旅立ちの機会"] = y
            log("旅立ちの風：村を出る機会が来る（ミアが選ぶ）")
    if stage_moved and not quiet:
        log(f"→ 生業：{mia['生業']}（{mia['居場所']}）")
    # 連れ合いと子
    if not mia["連れ合い"] and 15 <= y <= 40:
        p = (.18 if mia["生業"] == "村の暮らし" else .06) * (1 + fx(st, "行先.村の暮らし") * .3)
        r = rng.random()
        if r < p:
            mia["連れ合い"] = "あり"
            log(f"連れ合いの縁 {p:.2f} 出目 {r:.2f} → 連れ合いができる（相手は GM が世界から決める）")
    elif mia["連れ合い"] and 17 <= y <= 42:
        p = .22
        r = rng.random()
        if r < p:
            mia["子"] += 1
            log(f"子 {p:.2f} 出目 {r:.2f} → {mia['子']}人目の子")
    # 危機
    total = base_rate(y)
    for kind, kw in KIND_W.items():
        wm = 1.0
        for _, _, mult, _ in wl:
            wm *= mult.get(kind, 1.0)
        m = crisis_mult(st, mia, kind, y, wids) * wm
        if mia["体"] < .6:
            m *= 1 + (.6 - mia["体"]) * 1.5
        p = clip(total * kw * m, 0, .9)
        r = rng.random()
        if r >= p:
            continue
        sev_w = [.5, .3, .2] if 6 <= y < 60 else [.45, .3, .25]
        sev = rng.choices(["軽", "重", "命"], sev_w)[0]
        log(f"危機（{kind}）{p:.2f} 出目 {r:.2f} → {sev}")
        if sev == "軽":
            mia["体"] = clip(mia["体"] - .1)
        elif sev == "重":
            mia["体"] = clip(mia["体"] - .3)
            mia["傷"].append(f"{y}歳・{kind}")
        else:
            if kind in ("暴", "怪我") and "武08" in st["予約"] and used_ok(st, mia, "武08"):
                use(st, mia, "武08")
                log("  予約：刃避けを使う → 重い傷にとどまる")
                mia["体"] = clip(mia["体"] - .3)
                mia["傷"].append(f"{y}歳・{kind}（刃避け）")
                continue
            sv = .35 + mia["体"] * .25 + fx(st, "生還")
            if kind == "病":
                sv += fx(st, "生還.病")
            if y < 5:
                sv -= .1
            if y >= 70:
                sv -= .15
            sv = clip(sv, .1, .92)
            r3 = rng.random()
            log(f"  生き延びるか {sv:.2f} 出目 {r3:.2f}")
            if r3 >= sv and "武18" in st["予約"] and used_ok(st, mia, "武18"):
                use(st, mia, "武18")
                r3 = rng.random()
                log(f"  予約：不屈で振り直す 出目 {r3:.2f}")
            if r3 < sv:
                mia["体"] = clip(mia["体"] - .45)
                mia["傷"].append(f"{y}歳・{kind}（死にかけた）")
                mia["経験"]["耐"] += 1.0
            else:
                out["死"] = True
                mia["死因"] = kind
                log(f"  → 死ぬ（{y}歳・{kind}）。GM は場面を書いてから `死` を使う")
                break
    # 老い
    if y >= 75 and not out["死"]:
        p = (y - 74) * .1
        r = rng.random()
        log(f"老いて眠るように死ぬか {p:.2f} 出目 {r:.2f}")
        if r < p:
            out["死"] = True
            mia["死因"] = "老い"
    # 体の戻り
    cap = 1.0 if y < 40 else max(.4, 1.0 - (y - 40) * .012)
    mia["体"] = r2(min(cap, mia["体"] + .12 + fx(st, "戻り")))
    # 出来事の種
    if not out["死"]:
        k = rng.choices([0, 1, 2], [.35, .55, .10])[0]
        for _ in range(k):
            e = pick_event(st, mia, rng, y)
            if e:
                tw = twist(rng, mia)
                log(f"種：[{e[0]}・{e[5]}] {e[6]}（{e[7]}）　ひねり：{tw}")
        if k == 0 and not quiet:
            log("種：なし（静かな一年。暮らしの場面だけ）")
        for i, (age, text) in enumerate(mia["預け言"]):
            if int(age) == y:
                log(f"預け言の時：{text}（`啓示 --場 預け` で振る）")
    mia["年"] = y + 1
    mia["年齢"] = float(y + 1)
    if y + 1 >= MAXAGE and not out["死"]:
        out["死"] = True
        mia["死因"] = "老い"
        log("80歳の朝。この生は終わる")
    return out


def used_ok(st, mia, i):
    c = charges(st, i)
    return c is None or mia["使った回数"].get(i, 0) < c


def use(st, mia, i):
    mia["使った回数"][i] = mia["使った回数"].get(i, 0) + 1


# ---------------------------------------------------------------- 死とポイント
def finish(st, cause, log, quiet=False):
    mia = st["ミア"]
    age = mia["年齢"]
    pts = {}
    death = real_of(st["生"], age)
    st.setdefault("始まり", {})[str(st["生"] + 1)] = next_start(death).isoformat()
    ash = "灰の冬" in mia["起きた世界"] and age >= mia["世界"]["灰の冬"] + 3
    for c in CATS:
        v = mia["経験"][c] * (1 + fx(st, "点." + c) + fx(st, "点.全"))
        if ash and fx(st, "灰に咲く"):
            v *= 1.5
        pts[c] = int(round(v))
        st["点"][c] += pts[c]
    kind = mia["死因"] or "老い"
    rec = {"生": st["生"], "享年": r2(age), "死因": cause, "死因の種類": kind, "拾い手": mia["拾い手"],
           "移り": mia["移り"], "得た点": pts, "時": real_of(st["生"], age).isoformat(timespec="minutes")}
    st["生の記録"].append(rec)
    st["点の動き"].append({"時": rec["時"], "点": dict(st["点"]), "わけ": f"第{st['生']}生の終わり"})
    mia["生死"] = "死"
    if not quiet:
        log(f"第{st['生']}生の終わり　享年 {age_str(age)}　死因 {cause}")
        log("得たポイント：" + "　".join(f"{c}{v}" for c, v in pts.items()) + "　→ 手もち：" + "　".join(f"{c}{v}" for c, v in st["点"].items()))
    return pts


def can_open(st, i):
    a = AB[i]
    if i in st["開いた"]:
        return "もう開いている"
    for p in a["前提"]:
        if p not in st["開いた"]:
            return f"前提 {p}（{AB[p]['名']}）がまだ"
    if st["点"][a["木"]] < a["費用"]:
        return f"{a['木']}のポイントが足りない（{st['点'][a['木']]} / {a['費用']}）"
    return None


# ---------------------------------------------------------------- 物語.js
HEAD = "// 幾度：石の神が見ているミアの生。石.html が読む（時刻が来た分だけ表示される）\n"


def read_story():
    if not STORY.exists():
        return {"場面": []}
    s = STORY.read_text(encoding="utf-8")
    return json.loads(s[s.index("= ") + 2:s.rindex(";")])


def save_story(st, scenes):
    scenes.sort(key=lambda x: x["時"])
    data = {"始まり": st.get("始まり", STARTS), "一年の分": YEAR_MIN, "最長": MAXAGE,
            "場面": scenes, "生": st["生の記録"], "点の動き": st["点の動き"],
            "開いた": st["開いた"], "予約": st["予約"], "持っている啓示": st.get("持っている啓示"),
            "能力表": ABIL}
    STORY.write_text(HEAD + "window.幾度 = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    if PAGE.exists():
        h = PAGE.read_text(encoding="utf-8")
        a, b = "<!--埋め込み-->", "<!--/埋め込み-->"
        if a in h and b in h:
            blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
            h = h[:h.index(a) + len(a)] + '<script id="埋め込み" type="application/json">' + blob + "</script>" + h[h.index(b):]
            PAGE.write_text(h, encoding="utf-8")


def add_scenes(st, items, cut=False):
    now = datetime.now(JST)
    sc = read_story()["場面"]
    if cut:
        sc = [x for x in sc if datetime.fromisoformat(x["時"]) <= now]
    for e in items:
        n, age = e.get("生", st["生"]), float(e["年齢"])
        x = {"時": real_of(n, age).isoformat(timespec="minutes"), "生": n, "年齢": age, "年": age_str(age),
             "場所": e["場所"], "地形": e.get("地形", ""), "いま": e["いま"], "文": e["文"],
             "声": [{"誰": a, "言": b} for a, b in e.get("声", [])]}
        for k in ("ようす", "内心", "啓示", "種類"):
            if k in e:
                x[k] = e[k]
        sc.append(x)
    save_story(st, sc)
    return len(items), len(sc)


# ---------------------------------------------------------------- 表示
def show(st):
    mia = st["ミア"]
    print(f"第{st['生']}生　" + (f"{age_str(mia['年齢'])}（次に振るのは {mia['年']}歳）　{mia['生死']}" if mia else "まだ生まれていない"))
    if mia:
        print(f"拾い手 {mia['拾い手']}　生業 {mia['生業']}（{mia['段階']}）　{mia['居場所']}／{mia['地形']}")
        print(f"体 {mia['体']}　恐れ {mia['恐れ']}　石への想い {mia['想い']}　像 {mia['像']}　連れ合い {mia['連れ合い']}　子 {mia['子']}")
        print("素質 " + "　".join(f"{k}{v}" for k, v in mia["素質"].items()))
        print("縁 " + "　".join(f"{k}{r2(v)}" for k, v in mia["縁"].items() if v))
        print("経験 " + "　".join(f"{k}{r2(v)}" for k, v in mia["経験"].items()))
        print(f"傷 {mia['傷']}　世界 {mia['世界']}　起きた {mia['起きた世界']}")
        print(f"使った回数 {mia['使った回数']}　預け言 {mia['預け言']}")
    print("ポイント " + "　".join(f"{c}{v}" for c, v in st["点"].items()))
    print("開いた " + "、".join(f"{i}{AB[i]['名']}" for i in st["開いた"]))
    print(f"予約 {st['予約']}　始まりの選び {st['始まりの選び']}　持っている啓示 {st.get('持っている啓示')}")
    print("これまでの生 " + "　".join(f"第{r['生']}生 {r['享年']}歳 {r['死因']}" for r in st["生の記録"]))


# ---------------------------------------------------------------- 釣り合い
def balance(n_runs, lives, seed):
    rng = random.Random(seed)
    ages, causes, paths, guards = [], Counter(), Counter(), Counter()
    pts_per = []
    rep, tot_seeds, overlap = 0, 0, []
    by_life = {}
    child = 0
    for run in range(n_runs):
        st = initial(run)
        STARTS.clear()
        STARTS.update(st["始まり"])
        st["始まり"] = STARTS
        prev = set()
        for L in range(lives):
            st["始まりの選び"] = {}
            born(st, rng, lambda s: None)
            mia = st["ミア"]
            guards[mia["拾い手"]] += 1
            seen = []
            while True:
                lines = []
                before = set(mia["今生の出来事"])
                r = year_roll(st, rng, lines.append, quiet=True)
                for e in mia["今生の出来事"]:
                    if e not in before:
                        tot_seeds += 1
                        if st["使った出来事"][e] > 1:
                            rep += 1
                        seen.append(e)
                if r["死"]:
                    break
            # GM が出来事から足す経験の目安：一つの種につき 0.6
            for e in seen:
                hint = [x for x in EVENTS if x[0] == e][0][7]
                for c in hint.split("/"):
                    if c in CATS:
                        mia["経験"][c] += .3 / len(hint.split("/"))
            a = mia["年齢"]
            ages.append(a)
            by_life.setdefault(L, []).append(a)
            child += a < 10
            causes[mia["死因"] or "老い"] += 1
            for _, p in mia["移り"]:
                paths[p] += 1
            pts = finish(st, mia["死因"] or "老い", lambda s: None, quiet=True)
            pts_per.append(sum(pts.values()))
            s = set(seen)
            if prev:
                overlap.append(len(s & prev) / max(1, len(s | prev)))
            prev = s
            # 安いものから開く（ありがちな買い方）
            while True:
                opts = [i for i in AB if can_open(st, i) is None]
                if not opts:
                    break
                i = min(opts, key=lambda i: (AB[i]["費用"], rng.random()))
                st["点"][AB[i]["木"]] -= AB[i]["費用"]
                st["開いた"][i] = st["生"]
            if L == lives - 1:
                by_life.setdefault("開いた数", []).append(len(st["開いた"]))
    N = len(ages)
    s = sorted(ages)
    print(f"{n_runs}回 × {lives}生（瀬島の働きかけなし。ポイントは安い能力から開く）")
    print(f"  享年：中央 {s[N // 2]:.0f}　10歳未満 {child / N:.0%}　16歳未満 {sum(a < 16 for a in ages) / N:.0%}　60歳以上 {sum(a >= 60 for a in ages) / N:.0%}　80歳 {sum(a >= 80 for a in ages) / N:.0%}")
    for L in (0, 4, 9, 19, lives - 1):
        if L in by_life:
            v = sorted(by_life[L])
            print(f"  第{L + 1}生の享年：中央 {v[len(v) // 2]:.0f}　16歳未満 {sum(a < 16 for a in v) / len(v):.0%}　60歳以上 {sum(a >= 60 for a in v) / len(v):.0%}")
    print("  死因：" + "　".join(f"{k} {v / N:.0%}" for k, v in causes.most_common()))
    print("  拾い手：" + "　".join(f"{k} {v / N:.0%}" for k, v in guards.most_common()))
    print("  通った生業（一生に一度でも）：" + "　".join(f"{k} {v / N:.0%}" for k, v in paths.most_common()))
    pp = sorted(pts_per)
    print(f"  一生で得るポイント：中央 {pp[N // 2]}　下一割 {pp[N // 10]}　上一割 {pp[N * 9 // 10]}")
    print(f"  出来事の種：前の生までに出たものが混じる割合 {rep / max(1, tot_seeds):.0%}　となりの生と同じ種の重なり {sum(overlap) / max(1, len(overlap)):.0%}")
    if "開いた数" in by_life:
        v = by_life["開いた数"]
        print(f"  {lives}生のあとに開いた能力：平均 {sum(v) / len(v):.0f} / {len(AB)}")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--生", type=int, default=40)
    ap.add_argument("--拾い手")
    ap.add_argument("--長さ", default="一語")
    ap.add_argument("--場", default="像")
    ap.add_argument("--押し", type=int, default=1)
    ap.add_argument("--種", default=None)
    ap.add_argument("--消す", type=int, default=0)
    a = ap.parse_intermixed_args()
    cmd = a.cmd
    if cmd == "釣り合い":
        balance(a.n if a.n > 1 else 300, a.生, a.seed or 7)
        return
    if cmd == "換算":
        if STATE.exists():
            load()
        print(real_of(int(a.args[0]), float(a.args[1])).isoformat(timespec="seconds"))
        return
    if cmd == "時刻":
        now = datetime.now(JST)
        st = load() if STATE.exists() else None
        n, age = life_of(now)
        if n < 1:
            print(f"いま {now.strftime('%m-%d %H:%M')}：第1生はまだ（{FIRST.strftime('%m-%d %H:%M')} に生まれる）")
            return
        rec = [r for r in (st or {}).get("生の記録", []) if r["生"] == n]
        if rec and rec[0]["享年"] <= age:
            print(f"いま {now.strftime('%m-%d %H:%M')}：第{n}生は {rec[0]['享年']}歳で終わった。狭間（次の生まれは {life_start(n + 1).strftime('%m-%d %H:%M') if life_start(n + 1) else '未定'}）")
        else:
            print(f"いま {now.strftime('%m-%d %H:%M')}：第{n}生　ミア {age_str(age)}（{age:.2f}歳）")
        if st and st["ミア"]:
            print(f"状態：第{st['生']}生、振ってあるのは {st['ミア']['年']}歳の手前まで（現実 {real_of(st['生'], st['ミア']['年']).strftime('%m-%d %H:%M')}）")
        return
    if cmd == "初期化":
        seed = a.seed if a.seed is not None else random.SystemRandom().randrange(10 ** 8)
        st = initial(seed)
        save(st)
        save_story(st, [])
        write_log([f"初期化 seed {seed}"], "初期化")
        print("初期化した")
        return
    st = load()
    lines = []
    log = lines.append
    head = cmd
    mia = st["ミア"]
    if cmd == "見る":
        show(st)
        return
    if cmd == "出す":
        save_story(st, read_story()["場面"])
        print("出した")
        return
    if cmd == "生まれる":
        rng, seed = get_rng(a)
        if mia and mia["生死"] == "生":
            print("まだ生きている。先に `死`")
            return
        head = f"第{st['生'] + 1}生　生まれる（seed {seed}）"
        born(st, rng, log, a.拾い手)
    elif cmd == "年":
        rng, seed = get_rng(a)
        head = f"第{st['生']}生　{mia['年']}歳〜（seed {seed}）"
        for _ in range(a.n):
            if mia["生死"] != "生":
                break
            r = year_roll(st, rng, log)
            if r["死"]:
                mia["生死"] = "死にかけ"
                break
    elif cmd == "死":
        cause = " ".join(a.args) or (mia["死因"] or "老い")
        if mia["生死"] == "死":
            print("もう閉じている")
            return
        head = f"第{st['生']}生　死"
        finish(st, cause, log)
    elif cmd == "啓示":
        rng, seed = get_rng(a)
        if a.場 != "預け":
            if not used_ok(st, mia, "祈01"):
                print(f"啓示の回数が残っていない（{charges(st, '祈01')}回）")
                return
            use(st, mia, "祈01")
        L = {"一語": 0, "一文": 1, "長い": 2}[a.長さ]
        if L > fx(st, "啓示.長さ"):
            print(f"「{a.長さ}」はまだ届けられない（一文：祈04、長い：祈06）")
            return
        place = a.場
        age = mia["年齢"]
        in_valley = mia["地形"] in VALLEY
        if place == "像":
            p = .55 if in_valley else 0
        elif place == "危機":
            p = .35
        elif place == "夢":
            if not fx(st, "啓示.夢"):
                print("夢告げ（祈05）がまだ")
                return
            p = .3 + .1 * fx(st, "啓示.夢")
        elif place == "起きて":
            if not fx(st, "啓示.遠"):
                print("呼び声（祈07）がまだ")
                return
            p = .3
        elif place == "預け":
            p = .45
        else:
            print("場は 像／危機／夢／起きて／預け")
            return
        if not in_valley and place != "像":
            p *= .5 + .5 * fx(st, "啓示.遠さ")
        if age < 10:
            p += .12 + fx(st, "啓示.子")
        elif age < 20:
            p += 0
        elif age < 50:
            p -= .12
        else:
            p += -.05 + fx(st, "啓示.老")
        p += (mia["想い"] - .3) * .4
        p -= .1 * L
        if mia["像"] != "無事" and not fx(st, "像根"):
            p *= .6
        p = clip(p, 0, .9)
        r = rng.random()
        res = "はっきり届く" if r < p * .7 else ("かすかに届く（一部だけ、または取り違える）" if r < p else "届かない")
        head = f"第{st['生']}生　{age_str(age)}　啓示（seed {seed}）"
        log(f"啓示（{a.長さ}・{place}）届く見込み {p:.2f}（はっきり {p * .7:.2f}）出目 {r:.2f} → {res}")
        log(f"残り {charges(st, '祈01') - mia['使った回数'].get('祈01', 0)} 回")
    elif cmd == "従う":
        rng, seed = get_rng(a)
        fit = int(a.args[0])
        p = clip(.22 + .15 * fit + .3 * mia["想い"] - .1 * (a.押し - 1) - .15 * mia["恐れ"], .05, .9)
        r = rng.random()
        head = f"第{st['生']}生　従うか（seed {seed}）"
        log(f"ミアが啓示に従うか：合う {fit}　想い {mia['想い']}　恐れ {mia['恐れ']}　押し {a.押し} → {p:.2f} 出目 {r:.2f} → {'従う' if r < p else '従わない'}")
    elif cmd == "判定":
        rng, seed = get_rng(a)
        p = float(a.args[0])
        r = rng.random()
        head = f"判定（seed {seed}）"
        log(f"{' '.join(a.args[1:])}：{p:.2f} 出目 {r:.2f} → {'成功' if r < p else '失敗'}")
    elif cmd == "技":
        rng, seed = get_rng(a)
        k, d = a.args[0], float(a.args[1])
        v = mia["素質"][k]
        bonus = fx(st, "判定." + a.種) if a.種 else 0
        p = clip(.5 + (v - d) * .15 + bonus, .05, .95)
        r = rng.random()
        head = f"技（seed {seed}）"
        log(f"{' '.join(a.args[2:])}：{k}{v} 難しさ{d}" + (f" 判定.{a.種}+{bonus:.2f}" if bonus else "") + f" → {p:.2f} 出目 {r:.2f} → {'成功' if r < p else '失敗'}")
        if r < p:
            mia["素質"][k] = r2(min(5, v + .03))
    elif cmd == "経験":
        c, v = a.args[0], float(a.args[1])
        mia["経験"][c] = r2(mia["経験"][c] + v)
        head = "経験"
        log(f"{c} +{v}（{' '.join(a.args[2:])}）→ {mia['経験'][c]}")
    elif cmd == "縁":
        p, d = a.args[0], float(a.args[1])
        if p == "像":
            mia["想い"] = r2(clip(mia["想い"] + d))
            log(f"石への想い {d:+} → {mia['想い']}")
        else:
            mia["縁"][p] = r2(clip(mia["縁"].get(p, 0) + d))
            log(f"縁 {p} {d:+} → {mia['縁'][p]}")
        head = "縁"
    elif cmd == "動かす":
        k, d = a.args[0], float(a.args[1])
        mia[k] = r2(clip(mia[k] + d)) if k in ("体", "恐れ", "想い") else mia[k] + d
        head = "動かす"
        log(f"{k} {d:+}（{' '.join(a.args[2:])}）→ {mia[k]}")
    elif cmd == "記す":
        k, v = a.args[0], " ".join(a.args[1:])
        try:
            v = json.loads(v)
        except ValueError:
            pass
        if k == "生業":
            mia["移り"].append([mia["年"], v])
            mia["居場所"] = PATHS.get(v, {}).get("place", mia["居場所"])
            mia["地形"] = PATHS.get(v, {}).get("terrain", mia["地形"])
        if k.startswith("素質."):
            mia["素質"][k[3:]] = v
        else:
            mia[k] = v
        head = "記す"
        log(f"{k} = {v}")
    elif cmd == "開く":
        head = "能力を開く"
        for i in a.args:
            why = can_open(st, i)
            if why:
                log(f"{i}（{AB[i]['名']}）は開けない：{why}")
                continue
            st["点"][AB[i]["木"]] -= AB[i]["費用"]
            st["開いた"][i] = st["生"]
            log(f"{i}（{AB[i]['名']}）を開いた（{AB[i]['木']} -{AB[i]['費用']}）")
        now = datetime.now(JST).isoformat(timespec="minutes")
        st["点の動き"].append({"時": now, "点": dict(st["点"]), "わけ": "能力を開いた：" + "、".join(a.args)})
    elif cmd == "使う":
        i = a.args[0]
        if i not in st["開いた"]:
            print("まだ開いていない")
            return
        if AB[i]["種類"] == "始まり":
            print("始まりの能力は `記す` ではなく、次の生の前に状態の『始まりの選び』に書く（README）")
            return
        if not used_ok(st, mia, i):
            print(f"この生ではもう使えない（{charges(st, i)}回）")
            return
        use(st, mia, i)
        head = f"第{st['生']}生　{age_str(mia['年齢'])}　使う"
        log(f"{i}（{AB[i]['名']}）を使う：{' '.join(a.args[1:])}　残り {charges(st, i) - mia['使った回数'][i]}")
    elif cmd == "予約":
        if a.args[0] != "消す" and a.args[0] not in st["開いた"]:
            print(f"{a.args[0]} はまだ開いていない")
            return
        if a.args[0] == "消す":
            st["予約"].pop(a.args[1], None)
            log(f"予約を消した：{a.args[1]}")
        else:
            st["予約"][a.args[0]] = " ".join(a.args[1:])
            log(f"予約：{a.args[0]}（{AB[a.args[0]]['名']}）{' '.join(a.args[1:])}")
        head = "予約"
    elif cmd == "持つ":
        if a.args and a.args[0] == "消す":
            st["持っている啓示"] = None
            log("石が持っていた啓示を手放した（届けた、または瀬島が取り消した）")
        else:
            st["持っている啓示"] = " ".join(a.args)
            log(f"石が啓示を持っておく：「{st['持っている啓示']}」（次にミアが像の前に来たとき、`啓示 --場 像` で振る）")
        head = "持っている啓示"
    elif cmd == "預ける":
        cap = int(fx(st, "回数.預け"))
        if len(mia["預け言"]) >= cap:
            print(f"預け言はこの生で {cap} つまで（祈09・祈10）")
            return
        mia["預け言"].append([float(a.args[0]), " ".join(a.args[1:])])
        head = "預け言"
        log(f"{a.args[0]}歳：{' '.join(a.args[1:])}")
    elif cmd == "書き足す":
        items = json.loads(Path(a.args[0]).read_text(encoding="utf-8"))
        k, n = add_scenes(st, items, cut=bool(a.消す))
        print(f"{k}場面を足した（全部で {n}）")
        save(st)
        return
    else:
        print("知らない命令：" + cmd)
        return
    save(st)
    if lines:
        print(f"### {head}")
        for s in lines:
            print(s)
        write_log(lines, head)
    if cmd in ("死", "開く", "予約", "持つ"):
        save_story(st, read_story()["場面"])


if __name__ == "__main__":
    main()
