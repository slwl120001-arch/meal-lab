# -*- coding: utf-8 -*-
"""5단계: 최종 선정 이미지 고해상도 다운로드 → 1000x667 크롭/리사이즈 → 저장 + 크레딧 기록."""
import json
import os
import time
import urllib.parse
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISH = os.path.join(ROOT, "images", "dishes")
WORK = os.path.join(ROOT, "tmp_final")
API = "https://commons.wikimedia.org/w/api.php"
UA = "MealLabPhoto/1.0 (recipe site image sourcing)"

# slug: (후보 소스, 인덱스)
SELECT = {
    "chicken-broccoli-stirfry": ("r1", 2),
    "chicken-seaweed-soup": ("r1", 0),
    "chicken-tomato-stew": ("r2", 1),
    "chicken-steak": ("r1", 2),
    "chicken-airfryer": ("r2", 0),
    "pork-bulgogi": ("r2", 0),
    "beef-seaweed-soup": ("r2", 3),
    "pork-kimchi-stew": ("r1", 0),
    "beef-steak": ("r1", 0),
    "beef-bean-sprout-stirfry": ("r1", 2),
    "pork-suyuk": ("r1", 0),
    "salmon-avocado-salad": ("r1", 3),
    "salmon-airfryer": ("r1", 0),
    "cod-clear-soup": ("r2", 1),
    "cod-steam": ("r2", 0),
    "tuna-salad": ("r1", 1),
    "salmon-poke": ("r1", 3),
    "spinach-omelette": ("r1", 2),
    "egg-steam": ("r1", 1),
    "egg-avocado-toast": ("r1", 3),
    "egg-salad": ("r1", 0),
    "egg-vegetable-scramble": ("r1", 1),
    "egg-cabbage-soup": ("r1", 3),
    "tofu-braised": ("r1", 1),
    "tofu-soybean-soup": ("r1", 2),
    "tofu-steak": ("r4", 0),
    "tofu-salad": ("r2", 1),
    "greek-yogurt-bowl": ("r1", 2),
    "yogurt-oat-pancake": ("r1", 2),
    "yogurt-smoothie": ("r2", 0),
    "yogurt-chicken-salad": ("r3", 4),
    "yogurt-cucumber-salad": ("r1", 3),
    "mushroom-rice-bowl": ("r3", 0),
    "mushroom-grill": ("r2", 3),
    "tomato-vegetable-soup": ("r1", 1),
    "mushroom-hotpot": ("r1", 2),
    "cabbage-salad": ("r1", 2),
    "mushroom-microwave-steam": ("r2", 4),
}

SRC = {
    "r1": ("photo_picks.json", "tmp_photos"),
    "r2": ("photo_candidates2.json", "tmp2"),
    "r3": ("photo_candidates3.json", "tmp3"),
    "r4": ("photo_candidates4.json", "tmp4"),
}


def api(params, tries=4):
    params = dict(params)
    params["format"] = "json"
    params["formatversion"] = "2"
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e
            time.sleep(6 + i * 6)
    raise last


def thumb_for(title, width=1800):
    data = api({"action": "query", "titles": title, "prop": "imageinfo",
                "iiprop": "url|size|extmetadata", "iiurlwidth": width})
    p = (data.get("query") or {}).get("pages", [{}])[0]
    ii = (p.get("imageinfo") or [{}])[0]
    return ii.get("thumburl") or ii.get("url")


def fetch(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)


def crop_32(im):
    w, h = im.size
    target = 1.5
    if w / h > target:
        nw = int(round(h * target))
        left = (w - nw) // 2
        im = im.crop((left, 0, left + nw, h))
    else:
        nh = int(round(w / target))
        top = int(round((h - nh) * 0.42))
        im = im.crop((0, top, w, top + nh))
    return im.resize((1000, 667), Image.LANCZOS)


def main():
    os.makedirs(WORK, exist_ok=True)
    cache = {}
    for tag, (fname, folder) in SRC.items():
        cache[tag] = json.load(open(os.path.join(ROOT, "data", fname), encoding="utf-8"))

    credits = {}
    if os.path.exists(os.path.join(ROOT, "data", "image_credits.json")):
        credits = json.load(open(os.path.join(ROOT, "data", "image_credits.json"), encoding="utf-8"))

    ok, fail = [], []
    for slug, (tag, idx) in SELECT.items():
        cand = cache[tag][slug][idx]
        title = cand["title"]
        raw = os.path.join(WORK, slug + "_raw.jpg")
        try:
            if not (os.path.exists(raw) and os.path.getsize(raw) > 20000):
                url = thumb_for(title, 1800)
                fetch(url, raw)
                time.sleep(2.0)
            im = Image.open(raw).convert("RGB")
            out = crop_32(im)
            dst = os.path.join(DISH, slug + ".jpg")
            q = 82
            while True:
                out.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
                if os.path.getsize(dst) / 1024 <= 200 or q <= 68:
                    break
                q -= 4
            credits[slug] = {
                "file": "images/dishes/%s.jpg" % slug,
                "source": "Wikimedia Commons",
                "title": title.replace("File:", ""),
                "page": cand["page"],
                "license": cand["license"],
                "author": cand["artist"] or "Wikimedia Commons contributor",
                "desc": cand["desc"],
            }
            ok.append(slug)
            print("ok  %-34s %5.0fKB q=%d %s" % (slug, os.path.getsize(dst) / 1024, q, cand["license"]))
        except Exception as e:
            fail.append((slug, str(e)))
            print("FAIL", slug, e)
        json.dump(credits, open(os.path.join(ROOT, "data", "image_credits.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    print("\nok=%d fail=%d" % (len(ok), len(fail)))


if __name__ == "__main__":
    main()
