# -*- coding: utf-8 -*-
"""카카오톡·SNS 공유 미리보기용 소형 JPEG 썸네일(og:image) 생성 (2026-11-30)

본문·카드 사진은 WebP(800×534)를 그대로 쓰고, og:image 만 카카오톡 크롤러가
읽을 수 있는 JPEG 로 따로 만든다.

- images/og/{slug}.jpg : 대표 사진 600×400(3:2) · JPEG q55 · progressive
- images/og/main.jpg   : 메인 페이지 대표 사진(첫 레시피)과 같은 그림

build_site.py 가 시작할 때 build() 를 부르므로, 새 레시피를 넣고
build_site.py 만 다시 돌리면 OG 썸네일도 같이 생기고 고아 파일은 지워진다.

사진은 600×400 q55 에서 장당 평균 24KB 정도다(사진 디테일에 따라 9~42KB).
계획서의 '장당 8~12KB'는 단색 위주 그림 기준 추정이라, 화질을 지키기 위해
품질을 더 낮추지 않고 총용량 한도(validate.py)를 8MB 로 잡았다.
"""
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OG_DIR = os.path.join(ROOT, "images", "og")
MAIN_ID = "chicken-broccoli-stirfry"
WIDTH, HEIGHT, QUALITY = 600, 400, 55
LADDER = (55, 52, 50)
MAX_KB = 48
WANT = WIDTH / HEIGHT


def crop_3x2(im):
    w, h = im.size
    if abs(w / h - WANT) <= 0.01:
        return im
    if w / h > WANT:
        nw = round(h * WANT)
        return im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
    nh = round(w / WANT)
    return im.crop((0, (h - nh) // 2, w, (h + nh) // 2))


def make_jpeg(src, dst):
    with Image.open(src) as im:
        im = crop_3x2(im.convert("RGB")).resize((WIDTH, HEIGHT), Image.LANCZOS)
    size = 0
    for q in LADDER:
        im.save(dst, "JPEG", quality=q, optimize=True, progressive=True, subsampling=2)
        size = os.path.getsize(dst)
        if size <= MAX_KB * 1024:
            break
    return size


def meal_ids(data):
    return [m["id"] for m in data.get("meals", [])]


def build(data=None, verbose=True):
    """data/meals.json 기준으로 images/og/*.jpg 를 맞춘다. (생성·갱신·고아 삭제)"""
    if data is None:
        import json
        with open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8") as fp:
            data = json.load(fp)
    os.makedirs(OG_DIR, exist_ok=True)
    ids = meal_ids(data)
    made = skipped = 0
    total = 0
    for slug in ids:
        src = os.path.join(ROOT, "images", "dishes", slug + ".webp")
        dst = os.path.join(OG_DIR, slug + ".jpg")
        if not os.path.isfile(src):
            raise SystemExit("대표 사진 없음: images/dishes/%s.webp" % slug)
        if (os.path.isfile(dst) and os.path.getmtime(dst) >= os.path.getmtime(src)
                and os.path.getsize(dst) > 0):
            total += os.path.getsize(dst)
            skipped += 1
            continue
        total += make_jpeg(src, dst)
        made += 1

    # 메인 페이지 대표 1장
    main_slug = ids[0] if ids else MAIN_ID
    main_dst = os.path.join(OG_DIR, "main.jpg")
    main_src = os.path.join(ROOT, "images", "dishes", main_slug + ".webp")
    if (not os.path.isfile(main_dst) or os.path.getmtime(main_dst) < os.path.getmtime(main_src)
            or not os.path.isfile(os.path.join(OG_DIR, main_slug + ".jpg"))):
        total += make_jpeg(main_src, main_dst)
        made += 1
    else:
        total += os.path.getsize(main_dst)

    # 메인 공유 배너(main.jpg·main_vN.jpg)는 바뀔 때마다 버전을 올려 쌓아 둔다 — 고아 삭제 대상이 아니다
    keep = {slug + ".jpg" for slug in ids}
    keep |= {f for f in os.listdir(OG_DIR) if f.startswith("main") and f.lower().endswith((".jpg", ".jpeg"))}
    removed = []
    for name in os.listdir(OG_DIR):
        if name.lower().endswith((".jpg", ".jpeg")) and name not in keep:
            os.remove(os.path.join(OG_DIR, name))
            removed.append(name)

    if verbose:
        print("OG 썸네일 %d장(%d 새로 생성) · %.2f MB · 고아 삭제 %d장"
              % (len(ids) + 1, made, total / 1048576, len(removed)))
    return {"count": len(ids) + 1, "made": made, "bytes": total, "removed": removed}


if __name__ == "__main__":
    sys.exit(build() and 0)
