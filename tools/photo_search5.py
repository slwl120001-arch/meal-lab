# -*- coding: utf-8 -*-
"""5차: 남은 약점 보완 (계란샐러드/배추국/오이요거트/버섯찜/두부스테이크/토스트/버섯구이)."""
import json
import os
import time

from photo_search2 import by_search, by_cat, fetch
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, "tmp5")
SHEETS = os.path.join(TMP, "_sheets")
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

QUERIES = {
    "egg-salad": ["egg salad bowl", "egg mayonnaise", "egg salad plate"],
    "egg-cabbage-soup": ["배추국", "cabbage soup", "napa cabbage soup"],
    "yogurt-cucumber-salad": ["tzatziki", "cucumber yogurt dip"],
    "mushroom-microwave-steam": ["steamed mushrooms plate", "steamed mushroom"],
    "tofu-steak": ["grilled tofu steak", "tofu steak vegetables", "두부구이"],
    "mushroom-grill": ["grilled mushroom caps", "mushrooms on grill"],
}
TITLES = {
    "egg-avocado-toast": [
        "File:Avocado Toast Melbourne.jpg",
        "File:Avocado Toast Melbourne (cropped).jpg",
        "File:Avocado Toast with Boiled Eggs & Berry Seed Bowl.jpg",
        "File:Avocado and Egg Toast (Unsplash).jpg",
        "File:Fresh Avocado Toast with Egg.jpg",
    ],
    "mushroom-grill": ["File:Grilled mushrooms (4791358905).jpg"],
}


def main():
    out_path = os.path.join(ROOT, "data", "photo_candidates5.json")
    result = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {}
    for slug, terms in QUERIES.items():
        if result.get(slug):
            continue
        seen, cands = set(), []
        for t in terms:
            try:
                for c in by_search(t, limit=15):
                    if c["title"] in seen:
                        continue
                    seen.add(c["title"])
                    cands.append(c)
            except Exception as e:
                print("  !", slug, t, e)
            time.sleep(2.5)
        result[slug] = cands[:8]
        print("%-26s %d" % (slug, len(cands)))
        json.dump(result, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for slug, titles in TITLES.items():
        if result.get(slug):
            continue
        cands = []
        for t in titles:
            try:
                for c in by_search('intitle:"%s"' % t.replace("File:", "").rsplit(".", 1)[0], limit=6):
                    cands.append(c)
            except Exception as e:
                print("  !", slug, t, e)
            time.sleep(2.5)
        result[slug] = cands[:8]
        print("%-26s %d" % (slug, len(cands)))
        json.dump(result, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    os.makedirs(TMP, exist_ok=True)
    for slug, cands in result.items():
        d = os.path.join(TMP, slug)
        os.makedirs(d, exist_ok=True)
        for i, c in enumerate(cands[:5]):
            p = os.path.join(d, "%02d.jpg" % i)
            if os.path.exists(p) and os.path.getsize(p) > 5000:
                continue
            try:
                fetch(c["thumb"], p)
                time.sleep(2.0)
            except Exception as e:
                print("  ! dl", slug, i, e)
    print("done")


def sheets():
    cands = json.load(open(os.path.join(ROOT, "data", "photo_candidates5.json"), encoding="utf-8"))
    meals = {m["id"]: m["name"] for m in json.load(open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8"))["meals"]}
    os.makedirs(SHEETS, exist_ok=True)
    CW, CH, LBL = 360, 240, 40
    slugs = list(cands.keys())
    fs = ImageFont.truetype(FONT, 14)
    for g in range(0, len(slugs), 3):
        group = slugs[g:g + 3]
        sheet = Image.new("RGB", (CW * 5, (CH + LBL) * len(group)), "white")
        dr = ImageDraw.Draw(sheet)
        for r, slug in enumerate(group):
            for i in range(5):
                x, y = i * CW, r * (CH + LBL)
                p = os.path.join(TMP, slug, "%02d.jpg" % i)
                t = "MISSING"
                if os.path.exists(p):
                    try:
                        im = Image.open(p).convert("RGB")
                        im.thumbnail((CW - 4, CH - 4))
                        sheet.paste(im, (x + (CW - im.width) // 2, y + (CH - im.height) // 2))
                        t = (cands[slug][i]["title"] or "")[5:40]
                    except Exception:
                        pass
                dr.text((x + 4, y + CH + 2), "%s #%d" % (meals.get(slug, slug)[:14], i), fill="black", font=fs)
                dr.text((x + 4, y + CH + 20), t, fill="#444", font=fs)
        out = os.path.join(SHEETS, "r5_%02d.jpg" % (g // 3 + 1))
        sheet.save(out, quality=85)
        print(out)


if __name__ == "__main__":
    import sys
    if "sheets" in sys.argv:
        sheets()
    else:
        main()
