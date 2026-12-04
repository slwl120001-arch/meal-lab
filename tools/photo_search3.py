# -*- coding: utf-8 -*-
"""3차: 남은 7종 정밀 검색 + 다운로드 + 시트."""
import json
import os
import time

from photo_search2 import api, by_search, by_cat, fetch, keep  # noqa
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, "tmp3")
SHEETS = os.path.join(TMP, "_sheets")
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
FONT_SAFE = __import__("os").path.exists(FONT)

QUERIES = {
    "chicken-microwave-steam": ["steamed chicken breast broccoli", "chicken breast steamed", "닭가슴살 찜"],
    "tofu-egg-steam": ["두부계란찜", "tofu steamed egg", "steamed egg korean"],
    "tofu-steak": ["두부구이", "grilled tofu steak", "tofu pan fried"],
    "tofu-mushroom-stirfry": ["두부 버섯", "tofu stir fry vegetables", "stir-fried tofu"],
    "yogurt-chicken-salad": ["chicken salad", "chicken breast salad"],
    "yogurt-tuna-dip": ["tuna mousse", "tuna paste spread", "tuna salad bowl"],
    "mushroom-rice-bowl": ["버섯밥", "mushroom rice", "mushroom rice bowl"],
}
CATEGORIES = {
    "yogurt-chicken-salad": ["Category:Chicken salads"],
    "tofu-steak": ["Category:Grilled tofu"],
    "tofu-egg-steam": ["Category:Gyeran jjim"],
    "mushroom-rice-bowl": ["Category:Mushroom dishes"],
}


def main():
    out_path = os.path.join(ROOT, "data", "photo_candidates3.json")
    result = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {}
    for slug, terms in QUERIES.items():
        if result.get(slug):
            continue
        seen, cands = set(), []
        for t in terms:
            try:
                for c in by_search(t):
                    if c["title"] in seen:
                        continue
                    seen.add(c["title"])
                    cands.append(c)
            except Exception as e:
                print("  !", slug, t, e)
            time.sleep(2.0)
        for cat in CATEGORIES.get(slug, []):
            try:
                for c in by_cat(cat):
                    if c["title"] in seen:
                        continue
                    seen.add(c["title"])
                    cands.append(c)
            except Exception as e:
                print("  ! cat", cat, e)
            time.sleep(2.0)
        result[slug] = cands[:10]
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
    cands = json.load(open(os.path.join(ROOT, "data", "photo_candidates3.json"), encoding="utf-8"))
    meals = {m["id"]: m["name"] for m in json.load(open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8"))["meals"]}
    os.makedirs(SHEETS, exist_ok=True)
    CW, CH, LBL = 300, 200, 30
    slugs = list(cands.keys())
    fs = ImageFont.truetype(FONT, 13) if FONT_SAFE else ImageFont.load_default()
    fn = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10) if __import__("os").path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else fs
    for g in range(0, len(slugs), 4):
        group = slugs[g:g + 4]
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
                        t = (cands[slug][i]["title"] or "")[5:34]
                    except Exception:
                        pass
                dr.text((x + 4, y + CH + 1), "%s #%d" % (meals.get(slug, slug)[:14], i), fill="black", font=fs)
                dr.text((x + 4, y + CH + 15), t, fill="#444", font=fn)
        out = os.path.join(SHEETS, "r3_%02d.jpg" % (g // 4 + 1))
        sheet.save(out, quality=82)
        print(out)


if __name__ == "__main__":
    import sys
    if "sheets" in sys.argv:
        sheets()
    else:
        main()
