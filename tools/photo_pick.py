# -*- coding: utf-8 -*-
"""2단계: 후보 다운로드 + 라벨 붙은 컨택트시트 생성 (육안 확인용)."""
import json
import os
import re
import sys
import urllib.request

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, "tmp_photos")
UA = "MealLabPhoto/1.0 (recipe site image sourcing)"

# slug: (필수 정규식들 - 하나라도 걸려야 함, 보너스)
NEED = {
    "chicken-broccoli-stirfry": r"(chicken|닭).*(broccoli|브로콜리)|(broccoli|브로콜리).*(chicken|닭)",
    "chicken-seaweed-soup": r"miyeok|미역|seaweed soup",
    "chicken-tomato-stew": r"(tomato|토마토).*(chicken|닭)|(chicken|닭).*(tomato|토마토)",
    "chicken-steak": r"chicken.*(steak|breast|grill|fillet)|(steak|breast|grill).*chicken",
    "chicken-airfryer": r"chicken.*(grill|roast|breast|fillet)|(grill|roast).*chicken",
    "chicken-microwave-steam": r"chicken.*(steam|찜)|steam.*chicken",
    "pork-bulgogi": r"bulgogi|불고기|jeyuk|제육",
    "beef-seaweed-soup": r"miyeok|미역|seaweed soup",
    "pork-kimchi-stew": r"kimchi|김치",
    "beef-steak": r"steak|스테이크",
    "beef-bean-sprout-stirfry": r"sprout|숙주|콩나물|kongnamul|sukju",
    "pork-suyuk": r"suyuk|수육|bossam|보쌈",
    "salmon-avocado-salad": r"(salmon|연어).*(salad|avocado)|(salad|avocado).*(salmon|연어)",
    "salmon-airfryer": r"salmon|연어",
    "cod-clear-soup": r"cod|대구.*탕|bacalao|daegu",
    "cod-steam": r"cod|대구|jjim|찜",
    "tuna-salad": r"tuna.*salad|salad.*tuna|참치.*샐러드",
    "salmon-poke": r"poke|포케",
    "spinach-omelette": r"omelet|omelette|오믈렛",
    "egg-steam": r"gyeran|계란찜|steamed egg|egg custard|jjim",
    "egg-avocado-toast": r"avocado.*toast|toast.*avocado",
    "egg-salad": r"egg salad|계란.*샐러드",
    "egg-vegetable-scramble": r"scrambl|스크램블",
    "egg-cabbage-soup": r"(cabbage|배추).*(soup|국)|(soup).*(cabbage)",
    "tofu-braised": r"tofu|두부|dubu",
    "tofu-soybean-soup": r"doenjang|된장|soybean paste|tofu.*soup|soup.*tofu",
    "tofu-egg-steam": r"(tofu|두부).*egg|egg.*(tofu|두부)|steamed egg",
    "tofu-steak": r"(tofu|두부).*(steak|grill)|(steak|grill).*(tofu|두부)",
    "tofu-salad": r"(tofu|두부).*salad|salad.*(tofu|두부)",
    "tofu-mushroom-stirfry": r"(tofu|두부).*mushroom|mushroom.*(tofu|두부)",
    "greek-yogurt-bowl": r"yogurt|yoghurt|parfait|요거트|요구르트",
    "yogurt-oat-pancake": r"pancake|팬케이크",
    "yogurt-smoothie": r"smoothie|스무디",
    "yogurt-chicken-salad": r"(chicken|닭).*salad|salad.*(chicken|닭)",
    "yogurt-tuna-dip": r"tuna|참치",
    "yogurt-cucumber-salad": r"cucumber|오이|raita",
    "mushroom-rice-bowl": r"mushroom.*rice|rice.*mushroom|버섯.*밥|솥밥",
    "mushroom-grill": r"mushroom|버섯",
    "tomato-vegetable-soup": r"(tomato|토마토).*(soup|수프)|soup.*tomato",
    "mushroom-hotpot": r"mushroom|버섯",
    "cabbage-salad": r"(cabbage|양배추).*salad|salad.*(cabbage|양배추)",
    "mushroom-microwave-steam": r"mushroom|버섯",
}

BAD = re.compile(r"menu|packag|label|logo|nutrition facts|poster|diagram|map|chart|"
                 r"restaurant building|shop|store|market|stall|kitchen|chef|cook(ing)? class|"
                 r"supermarket|shelf|ingredient|raw |uncooked|recipe card", re.I)
FOODISH = re.compile(r"dish|food|cuisine|plate|bowl|meal|served|cooked|요리|음식|soup|stew|salad", re.I)


def score(c, need):
    text = (c["title"] + " " + c["desc"] + " " + c.get("credit", "")).lower()
    if not re.search(need, text):
        return -1
    s = 10
    if re.search(need, c["title"].lower()):
        s += 6
    if FOODISH.search(text):
        s += 3
    if BAD.search(c["title"] + " " + c["desc"]):
        s -= 8
    w, h = c["width"], c["height"]
    if 1200 <= w <= 6000:
        s += 2
    if w / h < 0.55 or w / h > 3.2:
        s -= 4
    if re.search(r"\.(svg|gif)$", c["title"], re.I):
        s -= 20
    return s


def fetch(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)


def main():
    cands = json.load(open(os.path.join(ROOT, "data", "photo_candidates.json"), encoding="utf-8"))
    picks = {}
    for slug, lst in cands.items():
        need = NEED[slug]
        scored = []
        seen_title = set()
        for c in lst:
            if c["title"] in seen_title:
                continue
            seen_title.add(c["title"])
            s = score(c, need)
            if s > 0:
                scored.append((s, c))
        scored.sort(key=lambda t: -t[0])
        top = [c for s, c in scored[:5]]
        picks[slug] = top
        print("%-34s kept %d / %d  top=%s" % (slug, len(top), len(lst),
              [c["title"][5:40] for c in top[:2]]))
    json.dump(picks, open(os.path.join(ROOT, "data", "photo_picks.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    os.makedirs(TMP, exist_ok=True)
    ok = 0
    for slug, top in picks.items():
        d = os.path.join(TMP, slug)
        os.makedirs(d, exist_ok=True)
        for i, c in enumerate(top):
            p = os.path.join(d, "%02d.jpg" % i)
            if os.path.exists(p) and os.path.getsize(p) > 5000:
                continue
            try:
                fetch(c["thumb"], p)
                ok += 1
            except Exception as e:
                print("  ! dl", slug, i, e, file=sys.stderr)
    print("downloaded", ok)


if __name__ == "__main__":
    main()
