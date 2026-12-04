# -*- coding: utf-8 -*-
"""2차 정밀 재검색: 요리별 쿼리 + Commons 카테고리, 후보 5장 다운로드 + 컨택트시트."""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, "tmp2")
SHEETS = os.path.join(TMP, "_sheets")
API = "https://commons.wikimedia.org/w/api.php"
UA = "MealLabPhoto/1.0 (recipe site image sourcing)"
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
FONT_EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

BAD_LICENSE = re.compile(r"(NC|ND|non-?commercial|NoDeriv)", re.I)
GOOD_LICENSE = re.compile(r"^(CC0|CC BY|CC-BY|Public domain|PD)", re.I)

QUERIES = {
    "chicken-tomato-stew": ["chicken cacciatore", "pollo alla cacciatora", "tomato chicken stew"],
    "chicken-airfryer": ["baked chicken breast vegetables", "roast chicken breast plate", "chicken breast dish"],
    "chicken-microwave-steam": ["steamed chicken breast", "chicken breast steamed vegetables", "steamed chicken plate"],
    "pork-bulgogi": ["bulgogi cooked", "bulgogi rice", "소불고기"],
    "cod-clear-soup": ["daegutang", "생대구탕", "fish soup cod radish", "cod soup"],
    "cod-steam": ["steamed cod fillet", "대구찜", "cod jjim", "steamed fish fillet vegetables"],
    "tofu-egg-steam": ["두부 계란찜", "steamed egg tofu korean", "gyeranjjim tofu", "egg custard tofu"],
    "tofu-steak": ["grilled tofu", "pan fried tofu", "두부 스테이크", "tofu steak"],
    "tofu-salad": ["cold tofu salad", "tofu salad vegetables", "두부 샐러드", "tofu vegetable dish"],
    "tofu-mushroom-stirfry": ["tofu mushroom stir fry", "tofu shiitake", "두부 버섯볶음", "tofu mushrooms"],
    "yogurt-chicken-salad": ["grilled chicken salad", "chicken salad plate", "chicken salad greens"],
    "yogurt-tuna-dip": ["tuna dip", "tuna spread", "tuna pate", "tuna rillettes"],
    "mushroom-grill": ["grilled mushrooms", "roasted mushrooms plate", "button mushrooms grilled", "grilled mushroom caps"],
    "mushroom-microwave-steam": ["steamed mushrooms", "steamed mushroom dish", "mushroom steamed plate"],
    "mushroom-rice-bowl": ["mushroom rice pot", "mushroom rice bowl", "버섯솥밥", "mushroom pilaf"],
    "yogurt-smoothie": ["berry smoothie glass", "banana smoothie", "smoothie glass"],
    "beef-seaweed-soup": ["miyeokguk beef", "소고기 미역국", "seaweed soup"],
    "cabbage-salad": ["cabbage salad bowl", "coleslaw bowl"],
}

CATEGORIES = {
    "pork-bulgogi": ["Category:Bulgogi"],
    "cod-steam": ["Category:Steamed fish"],
    "tofu-egg-steam": ["Category:Gyeran jjim", "Category:Steamed eggs"],
    "mushroom-grill": ["Category:Grilled mushrooms"],
    "yogurt-tuna-dip": ["Category:Tuna (food)", "Category:Dips (food)"],
    "tofu-salad": ["Category:Tofu dishes"],
}


def api(params, tries=4):
    params = dict(params)
    params["format"] = "json"
    params["formatversion"] = "2"
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e
            time.sleep(8 + i * 8)
    raise last


def clean(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def keep(ii):
    meta = ii.get("extmetadata") or {}
    short = (meta.get("LicenseShortName") or {}).get("value", "") or ""
    lic = (meta.get("License") or {}).get("value", "") or ""
    if BAD_LICENSE.search(short + " " + lic):
        return None
    if not (GOOD_LICENSE.search(short) or GOOD_LICENSE.search(lic)):
        return None
    if ii.get("mime") not in ("image/jpeg", "image/png", "image/webp"):
        return None
    if (ii.get("width") or 0) < 1000 or (ii.get("height") or 0) < 650:
        return None
    meta2 = meta
    return {
        "title": None, "page": ii.get("descriptionurl"), "thumb": ii.get("thumburl"),
        "width": ii.get("width"), "height": ii.get("height"),
        "license": short, "artist": clean((meta2.get("Artist") or {}).get("value", ""))[:160],
        "credit": clean((meta2.get("Credit") or {}).get("value", ""))[:120],
        "desc": clean((meta2.get("ImageDescription") or {}).get("value", ""))[:200],
    }


def by_search(term, limit=20):
    data = api({"action": "query", "generator": "search", "gsrsearch": "filetype:bitmap " + term,
                "gsrnamespace": 6, "gsrlimit": limit, "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 900})
    out = []
    for p in (data.get("query") or {}).get("pages") or []:
        ii = (p.get("imageinfo") or [{}])[0]
        c = keep(ii)
        if c:
            c["title"] = p.get("title")
            c["query"] = term
            out.append(c)
    return out


def by_cat(cat, limit=40):
    try:
        data = api({"action": "query", "generator": "categorymembers", "gcmtitle": cat,
                    "gcmtype": "file", "gcmlimit": limit, "prop": "imageinfo",
                    "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 900})
    except Exception as e:
        print("  ! cat", cat, e, file=sys.stderr)
        return []
    out = []
    for p in (data.get("query") or {}).get("pages") or []:
        ii = (p.get("imageinfo") or [{}])[0]
        c = keep(ii)
        if c:
            c["title"] = p.get("title")
            c["query"] = cat
            out.append(c)
    return out


def fetch(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)


def main():
    cache_path = os.path.join(ROOT, "data", "photo_candidates2.json")
    result = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    for slug in list(QUERIES):
        if result.get(slug):
            print("skip", slug)
            QUERIES.pop(slug)
    if not QUERIES:
        json.dump(result, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("all cached")
        return
    for slug, terms in QUERIES.items():
        seen, cands = set(), []
        for t in terms:
            for c in by_search(t):
                if c["title"] in seen:
                    continue
                seen.add(c["title"])
                cands.append(c)
            time.sleep(1.0)
        for cat in CATEGORIES.get(slug, []):
            for c in by_cat(cat):
                if c["title"] in seen:
                    continue
                seen.add(c["title"])
                cands.append(c)
            time.sleep(1.0)
        result[slug] = cands[:10]
        print("%-28s %d" % (slug, len(cands)))
        json.dump(result, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(result, open(os.path.join(ROOT, "data", "photo_candidates2.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    os.makedirs(TMP, exist_ok=True)
    for slug, cands in result.items():
        d = os.path.join(TMP, slug)
        os.makedirs(d, exist_ok=True)
        for i, c in enumerate(cands[:5]):
            p = os.path.join(d, "%02d.jpg" % i)
            if os.path.exists(p) and os.path.getsize(p) > 5000:
                continue
            for att in range(3):
                try:
                    fetch(c["thumb"], p)
                    time.sleep(1.5)
                    break
                except Exception as e:
                    print("  ! dl", slug, i, e, file=sys.stderr)
                    time.sleep(4)
    print("done")


def sheets():
    cands = json.load(open(os.path.join(ROOT, "data", "photo_candidates2.json"), encoding="utf-8"))
    meals = {m["id"]: m["name"] for m in json.load(open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8"))["meals"]}
    os.makedirs(SHEETS, exist_ok=True)
    CW, CH, LBL = 300, 200, 30
    slugs = list(cands.keys())
    fs = ImageFont.truetype(FONT, 13) if os.path.exists(FONT) else ImageFont.load_default()
    fn = ImageFont.truetype(FONT_EN, 11) if os.path.exists(FONT_EN) else ImageFont.load_default()
    for g in range(0, len(slugs), 4):
        group = slugs[g:g + 4]
        sheet = Image.new("RGB", (CW * 5, (CH + LBL) * len(group)), "white")
        dr = ImageDraw.Draw(sheet)
        for r, slug in enumerate(group):
            for i in range(5):
                x, y = i * CW, r * (CH + LBL)
                p = os.path.join(TMP, slug, "%02d.jpg" % i)
                if os.path.exists(p):
                    try:
                        im = Image.open(p).convert("RGB")
                        im.thumbnail((CW - 4, CH - 4))
                        sheet.paste(im, (x + (CW - im.width) // 2, y + (CH - im.height) // 2))
                    except Exception:
                        pass
                    t = (cands[slug][i]["title"] or "")[5:34] if i < len(cands[slug]) else ""
                else:
                    t = "MISSING"
                dr.text((x + 4, y + CH + 1), "%s #%d" % (meals.get(slug, slug)[:14], i), fill="black", font=fs)
                dr.text((x + 4, y + CH + 15), t, fill="#444", font=fn)
        n = g // 4 + 1
        out = os.path.join(SHEETS, "r2_%02d.jpg" % n)
        sheet.save(out, quality=82)
        print(out)


if __name__ == "__main__":
    if "sheets" in sys.argv:
        sheets()
    else:
        main()
