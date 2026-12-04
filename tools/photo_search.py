# -*- coding: utf-8 -*-
"""Wiki Commons 실사 음식 사진 검색 (1단계: 후보 수집만).

사용: python3 tools/photo_search.py
결과: data/photo_candidates.json  (요리별 후보 목록 + 라이선스/출처 메타)
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://commons.wikimedia.org/w/api.php"
UA = "MealLabPhoto/1.0 (recipe site image sourcing; contact: ajk15@example.com)"

QUERIES = {
    "chicken-broccoli-stirfry": ["chicken broccoli stir fry", "chicken and broccoli", "stir fried chicken broccoli"],
    "chicken-seaweed-soup": ["miyeokguk", "seaweed soup korean", "chicken seaweed soup"],
    "chicken-tomato-stew": ["chicken tomato stew", "chicken cacciatore", "tomato chicken stew"],
    "chicken-steak": ["grilled chicken breast", "chicken steak plate", "pan fried chicken breast"],
    "chicken-airfryer": ["grilled chicken breast vegetables", "roast chicken breast", "chicken breast plate"],
    "chicken-microwave-steam": ["steamed chicken", "steamed chicken breast", "chicken breast broccoli"],
    "pork-bulgogi": ["bulgogi", "jeyuk bokkeum", "korean pork bulgogi"],
    "beef-seaweed-soup": ["miyeokguk", "beef seaweed soup", "korean seaweed soup"],
    "pork-kimchi-stew": ["kimchi jjigae", "kimchi stew", "kimchi soup tofu"],
    "beef-steak": ["beef steak plate", "steak lettuce", "sirloin steak"],
    "beef-bean-sprout-stirfry": ["bean sprout stir fry", "kongnamul", "sukju bokkeum"],
    "pork-suyuk": ["suyuk", "bossam", "boiled pork korean"],
    "salmon-avocado-salad": ["salmon avocado salad", "salmon salad avocado"],
    "salmon-airfryer": ["grilled salmon", "baked salmon broccoli", "salmon fillet cooked"],
    "cod-clear-soup": ["cod soup", "daegutang", "cod fish soup"],
    "cod-steam": ["steamed cod", "cod fillet steamed", "steamed fish fillet"],
    "tuna-salad": ["tuna salad", "tuna salad cucumber"],
    "salmon-poke": ["salmon poke bowl", "poke bowl salmon avocado"],
    "spinach-omelette": ["spinach omelette", "omelette spinach", "spinach egg omelet"],
    "egg-steam": ["gyeran jjim", "korean steamed egg", "steamed egg custard"],
    "egg-avocado-toast": ["avocado toast egg", "avocado toast", "egg toast"],
    "egg-salad": ["egg salad", "egg salad sandwich filling", "chopped egg salad"],
    "egg-vegetable-scramble": ["scrambled eggs vegetables", "scrambled eggs tomato", "scrambled egg"],
    "egg-cabbage-soup": ["cabbage soup", "egg drop soup cabbage", "cabbage egg soup"],
    "tofu-braised": ["dubu jorim", "braised tofu korean", "tofu braised"],
    "tofu-soybean-soup": ["doenjang guk", "soybean paste soup", "tofu soup korean"],
    "tofu-egg-steam": ["steamed egg tofu", "tofu egg", "egg tofu dish"],
    "tofu-steak": ["tofu steak", "grilled tofu", "tofu steak edamame"],
    "tofu-salad": ["tofu salad", "tofu salad bowl", "cold tofu salad"],
    "tofu-mushroom-stirfry": ["tofu mushroom stir fry", "tofu shiitake", "tofu mushroom"],
    "greek-yogurt-bowl": ["yogurt bowl berries", "greek yogurt berries granola", "yogurt parfait berries"],
    "yogurt-oat-pancake": ["oat pancakes blueberries", "pancakes blueberries oats", "blueberry pancakes"],
    "yogurt-smoothie": ["berry smoothie", "blueberry banana smoothie", "smoothie glass"],
    "yogurt-chicken-salad": ["chicken salad greens", "grilled chicken salad", "chicken salad bowl"],
    "yogurt-tuna-dip": ["tuna dip", "tuna spread", "tuna dip vegetables"],
    "yogurt-cucumber-salad": ["cucumber yogurt salad", "cucumber raita", "yogurt cucumber"],
    "mushroom-rice-bowl": ["mushroom rice", "mushroom rice bowl", "kinoko gohan"],
    "mushroom-grill": ["grilled mushrooms", "roasted mushrooms", "mushrooms grilled plate"],
    "tomato-vegetable-soup": ["tomato vegetable soup", "tomato soup vegetables", "vegetable tomato soup"],
    "mushroom-hotpot": ["mushroom hot pot", "mushroom nabe", "mushroom stew pot"],
    "cabbage-salad": ["cabbage salad", "cabbage chickpea salad", "coleslaw salad plate"],
    "mushroom-microwave-steam": ["steamed mushrooms", "steamed mushroom dish", "mushroom steamed"],
}

BAD_LICENSE = re.compile(r"(NC|ND|non-?commercial|NoDeriv)", re.I)
GOOD_LICENSE = re.compile(r"^(CC0|CC BY|CC-BY|Public domain|PD)", re.I)


def api(params):
    params = dict(params)
    params["format"] = "json"
    params["formatversion"] = "2"
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def clean(html):
    txt = re.sub(r"<[^>]+>", " ", html or "")
    return re.sub(r"\s+", " ", txt).strip()


def license_ok(meta):
    short = (meta.get("LicenseShortName") or {}).get("value", "") or ""
    lic = (meta.get("License") or {}).get("value", "") or ""
    blob = short + " " + lic
    if BAD_LICENSE.search(blob):
        return False, short, lic
    if GOOD_LICENSE.search(short.strip()) or GOOD_LICENSE.search(lic.strip()):
        return True, short, lic
    return False, short, lic


def search(term, limit=25):
    try:
        data = api({
            "action": "query", "generator": "search",
            "gsrsearch": "filetype:bitmap " + term, "gsrnamespace": 6, "gsrlimit": limit,
            "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1600,
        })
    except Exception as e:  # noqa
        print("  ! search fail", term, e, file=sys.stderr)
        return []
    pages = (data.get("query") or {}).get("pages") or []
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata") or {}
        ok, short, lic = license_ok(meta)
        if not ok:
            continue
        if ii.get("mime") not in ("image/jpeg", "image/png", "image/webp"):
            continue
        if (ii.get("width") or 0) < 1000 or (ii.get("height") or 0) < 650:
            continue
        out.append({
            "title": p.get("title"),
            "page": ii.get("descriptionurl"),
            "thumb": ii.get("thumburl"),
            "width": ii.get("width"), "height": ii.get("height"),
            "license": short, "licenseRaw": lic,
            "artist": clean((meta.get("Artist") or {}).get("value", ""))[:160],
            "credit": clean((meta.get("Credit") or {}).get("value", ""))[:160],
            "desc": clean((meta.get("ImageDescription") or {}).get("value", ""))[:220],
        })
    return out


def main():
    result = {}
    for slug, terms in QUERIES.items():
        cands, seen = [], set()
        for t in terms:
            for c in search(t):
                if c["title"] in seen:
                    continue
                seen.add(c["title"])
                c["query"] = t
                cands.append(c)
            time.sleep(0.2)
        result[slug] = cands
        print("%-34s %d" % (slug, len(cands)))
    path = os.path.join(ROOT, "data", "photo_candidates.json")
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(result, fp, ensure_ascii=False, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
