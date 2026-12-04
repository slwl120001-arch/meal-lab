# -*- coding: utf-8 -*-
"""4차: 두부 요리 3종 + 참치딥 마지막 시도."""
import json
import os
import time

from photo_search2 import by_search, by_cat, fetch
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, "tmp4")
SHEETS = os.path.join(TMP, "_sheets")
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

QUERIES = {
    "tofu-steak": ["두부스테이크", "tofu steak grilled", "tofu cutlet"],
    "tofu-mushroom-stirfry": ["버섯 두부 볶음", "tofu and mushroom stir fry", "mushroom tofu"],
    "tofu-egg-steam": ["두부 찜", "tofu custard", "steamed tofu"],
    "yogurt-tuna-dip": ["tuna yogurt dip", "tuna cream cheese dip", "tuna dip bread"],
}
CATEGORIES = {
    "tofu-steak": ["Category:Tofu"],
}


def main():
    out_path = os.path.join(ROOT, "data", "photo_candidates4.json")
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
        for cat in CATEGORIES.get(slug, []):
            try:
                for c in by_cat(cat, limit=60):
                    if c["title"] in seen:
                        continue
                    seen.add(c["title"])
                    cands.append(c)
            except Exception as e:
                print("  ! cat", cat, e)
            time.sleep(2.5)
        result[slug] = cands[:10]
        print("%-24s %d" % (slug, len(cands)))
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
    cands = json.load(open(os.path.join(ROOT, "data", "photo_candidates4.json"), encoding="utf-8"))
    meals = {m["id"]: m["name"] for m in json.load(open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8"))["meals"]}
    os.makedirs(SHEETS, exist_ok=True)
    CW, CH, LBL = 300, 200, 30
    slugs = list(cands.keys())
    fs = ImageFont.truetype(FONT, 13)
    fn = ImageFont.truetype(FONT, 9)
    sheet = Image.new("RGB", (CW * 5, (CH + LBL) * len(slugs)), "white")
    dr = ImageDraw.Draw(sheet)
    for r, slug in enumerate(slugs):
        for i in range(5):
            x, y = i * CW, r * (CH + LBL)
            p = os.path.join(TMP, slug, "%02d.jpg" % i)
            t = "MISSING"
            if os.path.exists(p):
                try:
                    im = Image.open(p).convert("RGB")
                    im.thumbnail((CW - 4, CH - 4))
                    sheet.paste(im, (x + (CW - im.width) // 2, y + (CH - im.height) // 2))
                    t = (cands[slug][i]["title"] or "")[5:34]
                except Exception:
                    pass
            dr.text((x + 4, y + CH + 1), "%s #%d" % (meals.get(slug, slug)[:14], i), fill="black", font=fs)
            dr.text((x + 4, y + CH + 15), t, fill="#444", font=fn)
    out = os.path.join(SHEETS, "r4.jpg")
    sheet.save(out, quality=82)
    print(out)


if __name__ == "__main__":
    import sys
    if "sheets" in sys.argv:
        sheets()
    else:
        main()
