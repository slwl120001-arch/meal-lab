# -*- coding: utf-8 -*-
"""7단계: 약점 보완 이미지 재적용(교체 6종)."""
import json
import os
import time

from PIL import Image

from photo_search2 import api, fetch, keep
import photo_apply as PA

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISH = os.path.join(ROOT, "images", "dishes")
WORK = os.path.join(ROOT, "tmp_final")

# (slug, 후보파일, 인덱스) — Commons 후보
REPLACE = {
    "egg-cabbage-soup": ("photo_candidates5.json", 1),
    "egg-avocado-toast": ("photo_candidates5.json", 4),
    "yogurt-cucumber-salad": ("photo_candidates5.json", 3),
    "yogurt-smoothie": ("photo_candidates2.json", 4),
}
# 제목 지정
BY_TITLE = {
    "egg-salad": "File:Egg salad 01.jpg",
}
# 로컬 파일(Pexels 등) — (경로, 크레딧 dict)
LOCAL = {
    "tofu-steak": (os.path.join(WORK, "pexels_35132137.jpg"), {
        "source": "Pexels",
        "title": "Grilled Tofu Dish with Scallions in Kyoto",
        "page": "https://www.pexels.com/photo/grilled-tofu-dish-with-scallions-in-kyoto-35132137/",
        "license": "Pexels License (free for commercial use, attribution not required)",
        "author": "Leongsan Tung",
        "desc": "Delicious grilled tofu topped with fresh scallions on a ceramic plate in a Kyoto restaurant.",
    }),
}
# 커스텀 크롭 (l, t, r, b) 비율
CUSTOM_CROP = {
    "mushroom-microwave-steam": (0.3125, 0.389, 1.0, 1.0),
}


def save(img, slug, credits, extra):
    out = PA.crop_32(img) if slug not in CUSTOM_CROP else None
    if slug in CUSTOM_CROP:
        w, h = img.size
        l, t, r, b = CUSTOM_CROP[slug]
        box = (int(l * w), int(t * h), int(r * w), int(b * h))
        cw, ch = box[2] - box[0], box[3] - box[1]
        # 3:2 로 다시 맞춤
        if cw / ch > 1.5:
            nw = int(ch * 1.5)
            box = (box[0] + (cw - nw) // 2, box[1], box[0] + (cw - nw) // 2 + nw, box[3])
        elif cw / ch < 1.5:
            nh = int(cw / 1.5)
            box = (box[0], box[1] + (ch - nh) // 2, box[2], box[1] + (ch - nh) // 2 + nh)
        out = img.crop(box).resize((1000, 667), Image.LANCZOS)
    dst = os.path.join(DISH, slug + ".jpg")
    q = 82
    while True:
        out.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(dst) / 1024 <= 200 or q <= 68:
            break
        q -= 4
    credits[slug] = dict(extra, file="images/dishes/%s.jpg" % slug)
    print("ok %-26s %4.0fKB %s" % (slug, os.path.getsize(dst) / 1024, extra.get("license", "")))


def main():
    credits = json.load(open(os.path.join(ROOT, "data", "image_credits.json"), encoding="utf-8"))
    for slug, (fname, idx) in REPLACE.items():
        cache = json.load(open(os.path.join(ROOT, "data", fname), encoding="utf-8"))
        c = cache[slug][idx]
        raw = os.path.join(WORK, slug + "_raw2.jpg")
        url = PA.thumb_for(c["title"], 1800)
        fetch(url, raw)
        time.sleep(2)
        save(Image.open(raw).convert("RGB"), slug, credits, {
            "source": "Wikimedia Commons", "title": c["title"].replace("File:", ""),
            "page": c["page"], "license": c["license"],
            "author": c["artist"] or "Wikimedia Commons contributor", "desc": c["desc"],
        })

    for slug, title in BY_TITLE.items():
        data = api({"action": "query", "titles": title, "prop": "imageinfo",
                    "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1800})
        p = (data.get("query") or {}).get("pages", [{}])[0]
        ii = (p.get("imageinfo") or [{}])[0]
        info = keep(ii) or {}
        raw = os.path.join(WORK, slug + "_raw2.jpg")
        fetch(ii.get("thumburl") or ii.get("url"), raw)
        time.sleep(2)
        save(Image.open(raw).convert("RGB"), slug, credits, {
            "source": "Wikimedia Commons", "title": title.replace("File:", ""),
            "page": ii.get("descriptionurl"), "license": info.get("license", "CC BY-SA 4.0"),
            "author": info.get("artist") or "Wikimedia Commons contributor", "desc": info.get("desc", ""),
        })

    for slug, (path, extra) in LOCAL.items():
        save(Image.open(path).convert("RGB"), slug, credits, extra)

    for slug, box in CUSTOM_CROP.items():
        raw = os.path.join(WORK, slug + "_raw.jpg")
        credits.setdefault(slug, {})
        save(Image.open(raw).convert("RGB"), slug, credits, credits.get(slug, {}))

    json.dump(credits, open(os.path.join(ROOT, "data", "image_credits.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("total credits", len(credits))


if __name__ == "__main__":
    main()
