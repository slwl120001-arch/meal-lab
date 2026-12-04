# -*- coding: utf-8 -*-
"""6단계: 최종 저장본(images/dishes/*.jpg) 육안 확인용 시트 (6종/장, 큰 사이즈)."""
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tmp_final", "_review")
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

meals = json.load(open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8"))["meals"]
credits = json.load(open(os.path.join(ROOT, "data", "image_credits.json"), encoding="utf-8"))


def main():
    os.makedirs(OUT, exist_ok=True)
    CW, CH, LBL = 520, 347, 46
    fs = ImageFont.truetype(FONT, 19)
    fl = ImageFont.truetype(FONT, 14)
    ids = [m["id"] for m in meals]
    n = 0
    for g in range(0, len(ids), 6):
        group = ids[g:g + 6]
        sheet = Image.new("RGB", (CW * 3, (CH + LBL) * 2), "white")
        dr = ImageDraw.Draw(sheet)
        for k, slug in enumerate(group):
            r, c = divmod(k, 3)
            x, y = c * CW, r * (CH + LBL)
            p = os.path.join(ROOT, "images", "dishes", slug + ".jpg")
            im = Image.open(p).convert("RGB").resize((CW, CH), Image.LANCZOS)
            sheet.paste(im, (x, y))
            name = next(m["name"] for m in meals if m["id"] == slug)
            cr = credits.get(slug)
            tag = "실사" if cr else "AI 유지"
            dr.text((x + 6, y + CH + 3), "%s [%s]" % (name, tag), fill="black", font=fs)
            dr.text((x + 6, y + CH + 27),
                    (cr["license"] if cr else "기존 AI 이미지"), fill="#555", font=fl)
        n += 1
        out = os.path.join(OUT, "final%02d.jpg" % n)
        sheet.save(out, quality=88)
        print(out)


if __name__ == "__main__":
    main()
