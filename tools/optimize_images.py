# -*- coding: utf-8 -*-
""".meal-lab-raw/*.png → images/dishes/*.jpg (1000×667) · images/steps/*.jpg (480×320)

- `shared-{동작}.png`  → images/steps/shared/{동작}.jpg
- `{slug}-{n}.png`     → images/steps/{slug}-{n}.jpg  (레시피 전용 단계 컷)
- 그 외 `{slug}.png`   → images/dishes/{slug}.jpg     (대표 사진)
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.environ.get("MEAL_LAB_RAW") or os.path.join(os.path.dirname(ROOT), ".meal-lab-raw")
WIDTH = {"dishes": 1000, "steps": 480, "shared": 480}
QUALITY = {"dishes": 82, "steps": 78, "shared": 76}


def classify(stem):
    if stem.startswith("shared-"):
        return "shared", stem[len("shared-"):]
    if "-" in stem and stem.rsplit("-", 1)[-1].isdigit():
        return "steps", stem
    return "dishes", stem


def convert(src, dst, width, quality):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    want = 1.5
    if abs(w / h - want) > 0.01:
        if w / h > want:
            nw = round(h * want)
            im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
        else:
            nh = round(w / want)
            im = im.crop((0, (h - nh) // 2, w, (h + nh) // 2))
    im = im.resize((width, round(width * 2 / 3)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)
    return os.path.getsize(dst)


def main():
    dirs = {
        "dishes": os.path.join(ROOT, "images", "dishes"),
        "steps": os.path.join(ROOT, "images", "steps"),
        "shared": os.path.join(ROOT, "images", "steps", "shared"),
    }
    for d in dirs.values():
        os.makedirs(d, exist_ok=True)

    total = {k: 0 for k in dirs}
    count = {k: 0 for k in dirs}
    for name in sorted(os.listdir(RAW)):
        if not name.endswith(".png"):
            continue
        kind, out_name = classify(name[:-4])
        dst = os.path.join(dirs[kind], out_name + ".jpg")
        total[kind] += convert(os.path.join(RAW, name), dst, WIDTH[kind], QUALITY[kind])
        count[kind] += 1
    for kind in dirs:
        print("%-7s %2d files · total %6.1f KB · avg %4.0f KB" % (
            kind, count[kind], total[kind] / 1024, total[kind] / 1024 / max(count[kind], 1)))
    print("합계 %.2f MB" % (sum(total.values()) / 1048576))


if __name__ == "__main__":
    main()
