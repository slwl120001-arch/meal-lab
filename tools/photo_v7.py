# -*- coding: utf-8 -*-
"""v7(100종): 신규 58종 대표 사진 — Wikimedia Commons 실사 후보 수집 → 컨택트시트 → 적용.

사용:
  python3 tools/photo_v7.py search    # 후보 수집 + 썸네일 다운로드 + 컨택트시트
  python3 tools/photo_v7.py apply     # data/photo_picks7.json 의 선택을 1000x667로 저장 + 크레딧
"""
import json
import os
import sys
import time

from PIL import Image, ImageDraw, ImageFont

from photo_search2 import api, fetch, keep, by_search

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, "tmp7")
SHEETS = os.path.join(TMP, "_sheets")
DISH = os.path.join(ROOT, "images", "dishes")
CAND = os.path.join(ROOT, "data", "photo_candidates7.json")
PICKS = os.path.join(ROOT, "data", "photo_picks7.json")

QUERIES = {
    "chicken-curry": ["chicken curry rice", "japanese curry rice", "카레라이스"],
    "chicken-tteokgalbi": ["tteokgalbi", "grilled meat patty korean", "떡갈비"],
    "chicken-fried-rice": ["chicken fried rice", "fried rice plate"],
    "chicken-radish-soup": ["radish soup korean", "mu guk", "무국"],
    "chicken-mushroom-soup": ["mushroom soup bowl", "cream of mushroom soup"],
    "chicken-cucumber-naengchae": ["chicken salad cucumber", "cold chicken salad", "chicken salad plate"],
    "chicken-skewer": ["chicken skewer grilled", "chicken kebab", "yakitori"],
    "chicken-tofu-patty": ["tofu patty", "pan fried tofu cake", "두부 부침"],
    "chicken-cabbage-ssam": ["ssam korean lettuce wrap", "bo ssam", "쌈"],
    "chicken-tomato-salad": ["chicken tomato salad", "grilled chicken salad tomato"],
    "beef-mushroom-bulgogi": ["beef bulgogi", "bulgogi mushroom", "불고기"],
    "pork-soybean-stew": ["doenjang jjigae", "soybean paste stew", "된장찌개"],
    "pork-pumpkin-braise": ["braised pork pumpkin", "pork stew korean", "돼지고기 조림"],
    "beef-radish-soup": ["beef radish soup", "korean beef soup radish", "소고기 무국"],
    "pork-eggplant-stirfry": ["eggplant stir fry", "가지 볶음", "stir fried eggplant pork"],
    "beef-paprika-stirfry": ["beef stir fry peppers", "stir fried beef vegetables"],
    "pork-mushroom-airfryer": ["grilled pork mushrooms", "pork and mushrooms plate", "돼지고기 구이"],
    "beef-lettuce-muchim": ["beef lettuce salad", "suyuk", "수육"],
    "mackerel-grill": ["grilled mackerel", "saba shioyaki", "고등어 구이"],
    "tuna-bibimbap": ["bibimbap", "비빔밥"],
    "salmon-steak": ["salmon steak", "grilled salmon vegetables", "salmon fillet plate"],
    "cod-miso-soup": ["cod soup korean", "fish soup cod", "대구탕"],
    "shrimp-airfryer": ["grilled shrimp", "garlic shrimp plate", "새우 구이"],
    "tuna-cabbage-wrap": ["tuna salad wrap", "cabbage wrap", "tuna sandwich filling"],
    "cod-tomato-braise": ["cod tomato stew", "fish tomato sauce", "대구 조림"],
    "shrimp-tofu-soup": ["shrimp tofu soup", "새우 두부", "tofu soup shrimp"],
    "egg-roll": ["gyeran mari", "korean egg roll", "tamagoyaki"],
    "egg-tomato-stirfry": ["tomato egg stir fry", "scrambled eggs tomato", "토마토 계란"],
    "egg-shrimp-steam": ["steamed egg custard", "chawanmushi", "계란찜"],
    "egg-spinach-soup": ["spinach egg soup", "spinach soup egg drop"],
    "egg-cucumber-salad": ["egg salad cucumber", "egg salad plate"],
    "egg-soft-tofu-steam": ["steamed tofu egg", "sundubu", "순두부"],
    "egg-mushroom-omelette": ["mushroom omelette", "omelette plate"],
    "egg-tuna-scramble": ["scrambled eggs tuna", "scrambled eggs plate"],
    "sundubu-egg-soup": ["sundubu jjigae", "soft tofu stew", "순두부찌개"],
    "tofu-yubu-riceball": ["inari sushi", "유부초밥", "abura age sushi"],
    "tofu-bean-sprout-soup": ["bean sprout soup", "kongnamul guk", "콩나물국"],
    "chickpea-curry": ["chickpea curry", "chana masala"],
    "tofu-cabbage-wrap": ["pan fried tofu", "tofu cabbage plate", "두부 부침"],
    "tofu-tomato-stew": ["tofu tomato stew", "tofu tomato sauce", "두부 토마토"],
    "edamame-cucumber-salad": ["edamame salad", "edamame bowl"],
    "tofu-seaweed-soup": ["tofu seaweed soup", "miyeokguk", "미역국"],
    "yogurt-granola": ["yogurt granola bowl", "yogurt parfait", "granola bowl"],
    "yogurt-chicken-curry": ["chicken curry cream", "curry chicken bowl"],
    "yogurt-potato-salad": ["potato salad bowl", "감자 샐러드", "potato salad plate"],
    "yogurt-pumpkin-soup": ["pumpkin soup bowl", "단호박 수프", "butternut squash soup"],
    "yogurt-chicken-wrap": ["chicken wrap tortilla", "chicken wrap plate"],
    "yogurt-broccoli-salad": ["broccoli salad bowl", "broccoli salad"],
    "yogurt-tofu-dip": ["tofu dip", "hummus vegetable sticks", "dip vegetables plate"],
    "yogurt-tomato-soup": ["gazpacho", "tomato soup bowl"],
    "mushroom-cream-soup": ["cream of mushroom soup", "mushroom soup bowl"],
    "broccoli-tofu-muchim": ["broccoli tofu", "broccoli tofu salad", "브로콜리 두부"],
    "zucchini-tofu-stirfry": ["zucchini tofu stir fry", "애호박 볶음", "zucchini stir fry"],
    "sweet-pumpkin-salad": ["pumpkin salad", "roasted pumpkin salad", "단호박 샐러드"],
    "cucumber-tofu-muchim": ["cucumber tofu salad", "tofu cucumber", "오이 두부"],
    "mushroom-salad": ["mushroom salad", "roasted mushroom salad"],
    "tomato-cucumber-salad": ["tomato cucumber salad", "cucumber tomato plate"],
    "cabbage-coleslaw": ["coleslaw", "cabbage salad bowl"],
}


def search():
    result = json.load(open(CAND, encoding="utf-8")) if os.path.exists(CAND) else {}
    for slug, terms in QUERIES.items():
        if result.get(slug):
            continue
        seen, cands = set(), []
        for t in terms:
            try:
                for c in by_search(t, limit=12):
                    if c["title"] in seen:
                        continue
                    seen.add(c["title"])
                    cands.append(c)
            except Exception as e:  # noqa: BLE001
                print("  !", slug, t, e)
            time.sleep(1.5)
        result[slug] = cands[:6]
        print("%-30s %d" % (slug, len(cands)), flush=True)
        json.dump(result, open(CAND, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(TMP, exist_ok=True)
    for slug, cands in result.items():
        d = os.path.join(TMP, slug)
        os.makedirs(d, exist_ok=True)
        for i, c in enumerate(cands[:6]):
            p = os.path.join(d, "%02d.jpg" % i)
            if os.path.exists(p) and os.path.getsize(p) > 4000:
                continue
            for _ in range(3):
                try:
                    fetch(c["thumb"], p)
                    time.sleep(1.0)
                    break
                except Exception as e:  # noqa: BLE001
                    print("  ! dl", slug, i, e)
                    time.sleep(3)
    sheets()


def sheets(per_sheet=6):
    cands = json.load(open(CAND, encoding="utf-8"))
    names = {m["id"]: m["name"] for m in json.load(open(os.path.join(ROOT, "data", "meals.json"),
                                                        encoding="utf-8"))["meals"]}
    os.makedirs(SHEETS, exist_ok=True)
    CW, CH, LBL = 300, 210, 34
    font_path = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
    fs = ImageFont.truetype(font_path, 14) if os.path.exists(font_path) else ImageFont.load_default()
    slugs = list(cands.keys())
    for g in range(0, len(slugs), per_sheet):
        group = slugs[g:g + per_sheet]
        sheet = Image.new("RGB", (CW * 6, (CH + LBL) * len(group)), "white")
        dr = ImageDraw.Draw(sheet)
        for r, slug in enumerate(group):
            for i in range(6):
                x, y = i * CW, r * (CH + LBL)
                p = os.path.join(TMP, slug, "%02d.jpg" % i)
                if os.path.exists(p):
                    try:
                        im = Image.open(p).convert("RGB")
                        im.thumbnail((CW - 4, CH - 4))
                        sheet.paste(im, (x + (CW - im.width) // 2, y + (CH - im.height) // 2))
                    except Exception:  # noqa: BLE001
                        pass
                dr.text((x + 4, y + CH + 2), "%s #%d" % (names.get(slug, slug)[:12], i), fill="black", font=fs)
                dr.text((x + 4, y + CH + 18), "%s" % slug[:26], fill="#777", font=fs)
        out = os.path.join(SHEETS, "v7_%02d.jpg" % (g // per_sheet + 1))
        sheet.save(out, quality=84)
        print(out)


def crop_32(img):
    w, h = img.size
    if w / h > 1.5:
        nw = int(h * 1.5)
        box = ((w - nw) // 2, 0, (w - nw) // 2 + nw, h)
    else:
        nh = int(w / 1.5)
        box = (0, max(0, (h - nh) // 2), w, max(0, (h - nh) // 2) + nh)
    return img.resize((1000, 667), Image.LANCZOS)


def apply():
    picks = json.load(open(PICKS, encoding="utf-8"))
    cands = json.load(open(CAND, encoding="utf-8"))
    credits = json.load(open(os.path.join(ROOT, "data", "image_credits.json"), encoding="utf-8"))
    os.makedirs(os.path.join(TMP, "raw"), exist_ok=True)
    done = 0
    for slug, idx in picks.items():
        c = cands[slug][idx]
        raw = os.path.join(TMP, "raw", slug + ".jpg")
        url = c["thumb"].replace("/900px-", "/1800px-").replace("/800px-", "/1800px-")
        if not os.path.exists(raw) or os.path.getsize(raw) < 20000:
            fetch(url, raw)
            time.sleep(1.5)
        img = Image.open(raw).convert("RGB")
        out = crop_32(img)
        dst = os.path.join(DISH, slug + ".jpg")
        q = 84
        while True:
            out.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
            if os.path.getsize(dst) / 1024 <= 195 or q <= 66:
                break
            q -= 4
        credits[slug] = {
            "file": "images/dishes/%s.jpg" % slug,
            "source": "Wikimedia Commons",
            "title": c["title"].replace("File:", ""),
            "page": c["page"],
            "license": c["license"],
            "author": c["author"] or "Wikimedia Commons contributor",
            "desc": c["desc"],
        }
        done += 1
        print("ok %-30s %4.0fKB %s" % (slug, os.path.getsize(dst) / 1024, c["license"]))
    json.dump(credits, open(os.path.join(ROOT, "data", "image_credits.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("적용 %d장 · 크레딧 %d건" % (done, len(credits)))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "apply":
        apply()
    else:
        search()
