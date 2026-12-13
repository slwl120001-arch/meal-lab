# -*- coding: utf-8 -*-
"""식단연구소 공유 배너(images/og/main_v6.jpg, 1200×630) 생성.

승인된 배너 디자인(banner/v4.html)을 Pillow 로 같은 배치·색으로 그린다.

2026-12-06: 레시피가 매일 늘어나는데 배너의 "115종" 같은 숫자가 SNS 캐시에
남아 제목과 어긋나는 문제가 있어, 숫자를 아예 빼고 "맞춤 무료 식단"으로 고정했다.
문구는 더 이상 인자로 받지 않는다(숫자가 다시 들어가지 않도록).

2026-12-13: 출력 파일명을 main_v6.jpg 로 옮겼다. 그림은 v5와 같고,
main_v5.jpg 는 이미 공유된 링크의 404 를 막기 위해 그대로 둔다.

    python3 tools/build_banner.py            # images/og/main_v6.jpg 로 저장

원본 캐릭터 이미지는 /workspace/downloads/blog_health_hand_profile.png 를 쓴다.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

FONT_DIR = "/workspace/fonts"
PHOTO = "/workspace/downloads/blog_health_hand_profile.png"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "images", "og", "main_v6.jpg")
W, H = 1200, 630

GREEN = (15, 157, 118)
DARK = (19, 31, 26)
SUB = (74, 92, 83)
TAG_TX = (49, 86, 74)
TAG_BG = (244, 250, 247)
TAG_BD = (220, 239, 230)


def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "Pretendard-%s.otf" % name), size)


def radials():
    """CSS radial-gradient 두 겹을 흉내 낸 배경."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.ones((H, W, 3), np.float32) * 255.0
    # 아래쪽 아주 옅은 민트(#fbfefc)로 가라앉히기
    t = (yy / (H - 1))[:, :, None]
    base = base * (1 - t * 0.02) + np.array([251, 254, 252], np.float32) * (t * 0.02)

    def glow(cx, cy, rx, ry, color, strength):
        d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        a = np.clip(1 - d / 1.0, 0, 1) ** 1.6 * strength
        return a[:, :, None] * (np.array(color, np.float32) - base)

    base = base + glow(1296, -50.4, 760, 560, (217, 242, 231), 1.0)      # 우상단
    base = base + glow(-72, 680.4, 700, 520, (234, 249, 242), 1.0)       # 좌하단
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")


def tracked_width(text, font, track):
    return sum(font.getlength(c) for c in text) + track * (len(text) - 1)


def draw_tracked(d, xy, text, font, fill, track=0.0):
    x, y = xy
    for c in text:
        d.text((x, y), c, font=font, fill=fill)
        x += font.getlength(c) + track


def ink_box(text, font, track=0.0):
    # 기준점(0,0)=어센더 상단
    top, bottom = 10 ** 9, -10 ** 9
    x = 0.0
    for c in text:
        b = font.getbbox(c)
        top = min(top, b[1])
        bottom = max(bottom, b[3])
        x += font.getlength(c) + track
    return top, bottom


def line_y(y0, line_h, text, font, track):
    top, bottom = ink_box(text, font, track)
    return y0 + (line_h - (bottom - top)) / 2.0 - top


def rounded(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def emoji(ch, px):
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    except Exception:
        return None
    tmp = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((10, 10), ch, font=f, embedded_color=True)
    bbox = tmp.getbbox()
    if not bbox:
        return None
    tmp = tmp.crop(bbox)
    return tmp.resize((px, max(1, round(px * tmp.height / tmp.width))), Image.LANCZOS)


def main():
    img = radials()
    d = ImageDraw.Draw(img)

    # ── 텍스트 블록 세로 배치 (v4.html: justify-content center)
    badge_h = 56
    gap1 = 30
    l1_s, l2_s = 56, 80
    l1_h = round(l1_s * 1.16)   # 65
    l2_h = round(l2_s * 1.08)   # 86
    gap2 = 24
    sub_s = 26
    sub_h = round(sub_s * 1.5)  # 39
    gap3 = 30
    tag_h = 44
    total = badge_h + gap1 + l1_h + l2_h + gap2 + sub_h + gap3 + tag_h
    y = (H - total) // 2

    # ── 배지
    f_badge = F("Bold", 26)
    label = "먹고 노는 식단연구소"
    tw = f_badge.getlength(label)
    em = emoji("🥗", 27)
    pad_l, pad_r, gap = 21, 26, 11
    bw = round(pad_l + (em.width if em else 0) + gap + tw + pad_r)
    rounded(d, (76, y, 76 + bw, y + badge_h), badge_h / 2, fill=GREEN)
    if em:
        img.paste(em, (76 + pad_l, y + (badge_h - em.height) // 2), em)
    ty = line_y(y, badge_h, label, f_badge, 0)
    draw_tracked(d, (76 + pad_l + (em.width if em else 0) + gap, ty), label, f_badge, (255, 255, 255), -0.5)

    # ── 1행: 건강식 · 다이어트식
    y1 = y + badge_h + gap1
    f_l1 = F("ExtraBold", l1_s)
    t1 = "건강식 · 다이어트식"
    draw_tracked(d, (76, line_y(y1, l1_h, t1, f_l1, -2.0)), t1, f_l1, DARK, -2.0)

    # ── 2행: 맞춤 무료 식단 (숫자 없이 고정 — 매일 늘어나는 수를 배너에 넣지 않는다)
    y2 = y1 + l1_h
    f_l2 = F("Black", l2_s)
    accent, rest = "맞춤", " 무료 식단"
    track = -3.6
    ty2 = line_y(y2, l2_h, accent + rest, f_l2, track)
    x = 76.0
    for c in accent:
        d.text((x, ty2), c, font=f_l2, fill=GREEN)
        x += f_l2.getlength(c) + track
    for c in rest:
        d.text((x, ty2), c, font=f_l2, fill=DARK)
        x += f_l2.getlength(c) + track

    # ── 부제
    y3 = y2 + l2_h + gap2
    f_sub = F("Medium", sub_s)
    t3 = "목적·재료만 고르면 오늘 한 끼 + 장보기 끝"
    draw_tracked(d, (76, line_y(y3, sub_h, t3, f_sub, -0.78)), t3, f_sub, SUB, -0.78)

    # ── 태그
    y4 = y3 + sub_h + gap3
    f_tag = F("SemiBold", 20)
    x = 76
    for t in ("고단백", "저염", "10분 컷"):
        w = round(18 + f_tag.getlength(t) + 18)
        rounded(d, (x, y4, x + w, y4 + tag_h), tag_h / 2, fill=TAG_BG, outline=TAG_BD, width=1)
        draw_tracked(d, (x + 18, line_y(y4, tag_h, t, f_tag, -0.4)), t, f_tag, TAG_TX, -0.4)
        x += w + 10

    # ── 오른쪽 원형 프로필 사진
    cx, cy, r = 898, 315, 226
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse((cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16), fill=(217, 242, 231, 190))
    halo = halo.filter(ImageFilter.GaussianBlur(18))
    img.paste(Image.alpha_composite(img.convert("RGBA"), halo).convert("RGB"), (0, 0))

    # 그림자
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - r, cy - r + 26, cx + r, cy + r + 26), fill=(9, 64, 47, 60))
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))

    # 흰 링 + 사진 (CSS: 링 9px 테두리 안쪽에 사진이 꽉 참)
    inner = r - 9
    src = Image.open(PHOTO).convert("RGB")
    s = min(src.size)
    ox = round((src.width - s) * 0.5)
    oy = round((src.height - s) * 0.48)
    photo = src.crop((ox, oy, ox + s, oy + s)).resize((2 * inner, 2 * inner), Image.LANCZOS)
    mask = Image.new("L", (2 * inner, 2 * inner), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 2 * inner - 1, 2 * inner - 1), fill=255)
    img.paste(photo, (cx - inner, cy - inner), mask)

    d2 = ImageDraw.Draw(img)
    d2.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255), width=9)

    for q in (92, 90, 88, 86):
        img.save(OUT, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(OUT) <= 200 * 1024:
            break
    print("saved", OUT, os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
