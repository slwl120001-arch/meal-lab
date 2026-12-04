# -*- coding: utf-8 -*-
"""3단계: 실패 다운로드 재시도 + 라벨 컨택트시트 생성."""
import json
import os
import sys
import time
import urllib.request

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, "tmp_photos")
SHEETS = os.path.join(TMP, "_sheets")
UA = "MealLabPhoto/1.0 (recipe site image sourcing)"
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"


def fetch(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)


def retry():
    picks = json.load(open(os.path.join(ROOT, "data", "photo_picks.json"), encoding="utf-8"))
    missing = 0
    for slug, top in picks.items():
        d = os.path.join(TMP, slug)
        os.makedirs(d, exist_ok=True)
        for i, c in enumerate(top):
            p = os.path.join(d, "%02d.jpg" % i)
            if os.path.exists(p) and os.path.getsize(p) > 5000:
                continue
            for attempt in range(4):
                try:
                    fetch(c["thumb"], p)
                    time.sleep(1.2)
                    break
                except Exception as e:
                    print("  retry", slug, i, attempt, e, file=sys.stderr)
                    time.sleep(3 + attempt * 3)
            if not (os.path.exists(p) and os.path.getsize(p) > 5000):
                missing += 1
    print("missing", missing)


def sheets():
    picks = json.load(open(os.path.join(ROOT, "data", "photo_picks.json"), encoding="utf-8"))
    os.makedirs(SHEETS, exist_ok=True)
    slugs = list(picks.keys())
    slug_ko = {}
    meals = json.load(open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8"))["meals"]
    for m in meals:
        slug_ko[m["id"]] = m["name"]
    CW, CH, LBL = 300, 200, 34
    per_sheet = 4
    n = 0
    for g in range(0, len(slugs), per_sheet):
        group = slugs[g:g + per_sheet]
        rows = len(group)
        sheet = Image.new("RGB", (CW * 5, (CH + LBL) * rows), "white")
        dr = ImageDraw.Draw(sheet)
        f = ImageFont.truetype(FONT, 13) if os.path.exists(FONT) else ImageFont.load_default()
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
                dr.text((x + 4, y + CH + 2), "%s #%d" % (slug_ko.get(slug, slug)[:14], i),
                         fill="black", font=f)
        n += 1
        out = os.path.join(SHEETS, "sheet%02d.jpg" % n)
        sheet.save(out, quality=82)
        print(out)
    print("sheets", n)


if __name__ == "__main__":
    if "retry" in sys.argv:
        retry()
    if "sheets" in sys.argv:
        sheets()
