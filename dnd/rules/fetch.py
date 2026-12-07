"""D&D 5版のルールデータを GitHub 上の公開リポジトリから取ってくる。

使い方:  python dnd/rules/fetch.py          （まだ無いファイルだけ取る）
         python dnd/rules/fetch.py --force  （全部取り直す）

取ったデータは dnd/rules/data/ に置く（.gitignore で除外。容量が大きいので）。
標準ライブラリだけで動く。
"""
import os
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

# 1) 5e-bits/5e-database：公式 SRD（2014版=SRD 5.1、2024版=SRD 5.2）
BITS = "https://raw.githubusercontent.com/5e-bits/5e-database/main/src"
BITS_FILES = {
    "2014": ["Ability-Scores", "Alignments", "Backgrounds", "Classes", "Conditions",
             "Damage-Types", "Equipment-Categories", "Equipment", "Feats", "Features",
             "Languages", "Levels", "Magic-Items", "Magic-Schools", "Monsters",
             "Proficiencies", "Races", "Subraces", "Rule-Sections", "Rules", "Skills",
             "Spells", "Subclasses", "Traits", "Weapon-Properties"],
    "2024": ["Ability-Scores", "Alignments", "Backgrounds", "Classes", "Conditions",
             "Damage-Types", "Equipment-Categories", "Equipment", "Feats", "Features",
             "Languages", "Levels", "Magic-Items", "Magic-Schools", "Monsters",
             "Proficiencies", "Species", "Subspecies", "Skills", "Spells", "Subclasses",
             "Traits", "Weapon-Properties", "Weapon-Mastery-Properties"],
}

# 2) open5e/open5e-api：SRD に加えて OGL / CC で公開されたサードパーティの資料
O5E = "https://raw.githubusercontent.com/open5e/open5e-api/main/data/v2"
O5E_DOCS = [
    "wizards-of-the-coast/srd-2014", "wizards-of-the-coast/srd-2024",
    "kobold-press/tob", "kobold-press/tob2", "kobold-press/tob3", "kobold-press/tob-2023",
    "kobold-press/bfrd", "kobold-press/kp", "kobold-press/deepm", "kobold-press/deepmx",
    "kobold-press/vom", "kobold-press/toh", "kobold-press/wz",
    "en-publishing/a5e-ag", "en-publishing/a5e-ddg", "en-publishing/a5e-gpg",
    "en-publishing/a5e-mm", "open5e/open5e",
]
# 各資料にあるかもしれないファイル。無いもの（404）は飛ばす。
O5E_MODELS = [
    "Document", "Creature", "CreatureAction", "CreatureActionAttack", "CreatureTrait",
    "Spell", "SpellCastingOption", "Item", "ItemSet", "MagicItem", "Weapon", "Armor",
    "Feat", "FeatBenefit", "Background", "BackgroundBenefit", "Species", "SpeciesTrait",
    "CharacterClass", "ClassFeature", "ClassFeatureItem", "Condition", "Rule", "RuleSet",
    "Environment", "Language",
]


def get(url, dest, force):
    if os.path.exists(dest) and not force:
        return "skip"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        return f"http {e.code}"
    except Exception as e:  # ネットワーク不通など
        return f"error {e}"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(body)
    return f"ok {len(body)//1024}KB"


def main():
    force = "--force" in sys.argv
    jobs = []
    for ver, names in BITS_FILES.items():
        for n in names:
            jobs.append((f"{BITS}/{ver}/en/5e-SRD-{n}.json",
                         os.path.join(DATA, "srd", ver, f"{n}.json")))
    for doc in O5E_DOCS:
        for m in O5E_MODELS:
            jobs.append((f"{O5E}/{doc}/{m}.json",
                         os.path.join(DATA, "open5e", doc.split("/")[1], f"{m}.json")))
    got = 0
    for url, dest in jobs:
        res = get(url, dest, force)
        if res.startswith("ok"):
            got += 1
            print(res, os.path.relpath(dest, DATA))
        elif res.startswith("error"):
            print(res, url)
    print(f"done: {got} files fetched -> {DATA}")


if __name__ == "__main__":
    main()
