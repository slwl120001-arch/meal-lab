# -*- coding: utf-8 -*-
"""images/*.jpg → images/*.webp 경량화 (2026-11-30)

대표 사진은 800×534(3:2), 단계 컷은 480×320(3:2) 그대로 두고
인코딩만 WebP로 바꿔 총용량을 8MB 한도 안에서 크게 줄인다.

- 품질은 65에서 시작해 파일이 MAX_KB를 넘으면 62·60·58·55로 낮춰 다시 인코딩한다
  (노이즈가 많은 사진만 조금 더 압축되고, 보통 사진은 품질 65 그대로).
- 원본 JPEG은 `images/_jpg_backup/` 에 남겨 둔다. 검증이 끝나면 지운다.
- 3:2가 아니면 가운데 크롭, 메타데이터는 저장하지 않는다(EXIF 없음).
"""
import io
import json
import os
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = {
    "dishes": {"width": 800, "quality": 65, "max_kb": 45},
    "steps": {"width": 480, "quality": 65, "max_kb": 20},
    "shared": {"width": 480, "quality": 65, "max_kb": 20},
}
LADDER = (65, 62, 60, 58, 55)


def dirs():
    return {
        "dishes": os.path.join(ROOT, "images", "dishes"),
        "steps": os.path.join(ROOT, "images", "steps"),
        "shared": os.path.join(ROOT, "images", "steps", "shared"),
    }


def backup_dir(kind):
    return os.path.join(ROOT, "images", "_jpg_backup", kind)


def crop_3x2(im):
    w, h = im.size
    want = 1.5
    if abs(w / h - want) <= 0.01:
        return im
    if w / h > want:
        nw = round(h * want)
        return im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
    nh = round(w / want)
    return im.crop((0, (h - nh) // 2, w, (h + nh) // 2))


def convert(src, dst, width, quality, max_kb):
    with Image.open(src) as im:
        im = crop_3x2(im.convert("RGB"))
        im = im.resize((width, round(width * 2 / 3)), Image.LANCZOS)
    q = quality
    for q in [x for x in LADDER if x <= quality]:
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=q, method=6)
        if buf.tell() <= max_kb * 1024 or q == LADDER[-1]:
            break
    with open(dst, "wb") as fp:
        fp.write(buf.getvalue())
    return buf.tell(), q


def main():
    total = 0
    report = {}
    for kind, d in dirs().items():
        spec = SPEC[kind]
        if not os.path.isdir(d):
            continue
        made = size = 0
        lowered = []
        for name in sorted(os.listdir(d)):
            if not name.lower().endswith((".jpg", ".jpeg")):
                continue
            stem = name.rsplit(".", 1)[0]
            src = os.path.join(d, name)
            dst = os.path.join(d, stem + ".webp")
            s, q = convert(src, dst, spec["width"], spec["quality"], spec["max_kb"])
            size += s
            made += 1
            if q != spec["quality"]:
                lowered.append((stem, q, s // 1024))
            if "--keep-jpg" in sys.argv:
                os.makedirs(backup_dir(kind), exist_ok=True)
                shutil.copy2(src, os.path.join(backup_dir(kind), name))
            else:
                os.remove(src)
        total += size
        report[kind] = {"files": made, "bytes": size, "lowered": lowered}
        print("%-7s %3d files · %5.2f MB · avg %4.1f KB · 품질 하향 %d장" % (
            kind, made, size / 1048576, size / 1024 / max(made, 1), len(lowered)))
        for stem, q, kb in lowered:
            print("    %s → q%d %dKB" % (stem, q, kb))
    print("합계 %.2f MB" % (total / 1048576))
    print(json.dumps({k: v["bytes"] for k, v in report.items()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
