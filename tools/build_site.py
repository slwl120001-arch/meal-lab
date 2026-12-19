# -*- coding: utf-8 -*-
"""meal-lab v4 정적 사이트 생성기.

data/meals.json 하나로 아래를 만든다.
- recipes/{slug}.html       레시피 1종 = 정적 HTML 1장 (Recipe·FAQ·Breadcrumb JSON-LD, OG 태그,
  단계 타이머·조리 모드·준비물·복구/주의·알레르기 배지·팩 환산)
- recipes/index.html        전체 레시피 목록
- goals/{id}.html           목적 허브 (건강식·다이어트식)
- ingredients/{id}.html     재료 허브 (7종)
- situations/{id}.html      상황 허브 (고단백·혈당저당·저염담백·10분컷)
- equipment/{id}.html           조리도구 허브 (프라이팬·에어프라이어·전자레인지·볼노볼)
- sitemap.xml · robots.txt
- index.html 의 <!-- catalog --> 블록 (크롤러용 전체 목록)

레시피를 추가할 때는 tools/build_data.py 의 meal(...) 만 늘리고
python3 tools/build_data.py && python3 tools/build_site.py 를 다시 실행하면 된다.
개수는 어디에도 고정돼 있지 않다.
"""
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-11-29"
# Google Search Console 소유권 확인(URL 접두어 https://slwl120001-arch.github.io/meal-lab/)
# — 태그를 지우면 소유권 확인이 취소된다. 모든 페이지 head 에 넣는다.
GOOGLE_SITE_VERIFICATION = "nXiA2F4rq-quBYyiAvHvXKGqwackW6bIdh2R5KmoRw0"
# 네이버 서치어드바이저 소유확인(메타태그 방식) — 2026-11-30 발급.
# 실제 소유확인은 호스트 루트(https://slwl120001-arch.github.io/)의
# naverd2a99b5f37c4415d234e9f8575ceb32a.html 이 담당한다(루트 저장소).
# 여기 태그는 보조 수단이라 지워도 소유확인이 풀리지 않지만, 두면 손해가 없다.
NAVER_SITE_VERIFICATION = "0a072ae8d686e77ecaf4bc63982102896eea1eab"


def load():
    with open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8") as fp:
        return json.load(fp)


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


def num(v, digits=0):
    if digits:
        s = ("%." + str(digits) + "f") % float(v)
    else:
        s = "%d" % round(float(v))
    whole, _, frac = s.partition(".")
    whole = "{:,}".format(int(whole))
    return whole + ("." + frac if frac else "")


def amount_num(v):
    """재료 양 표시 — 정수가 아니면 소수 한 자리까지 그대로 보여 준다(소금 0.8g·0.3g)."""
    f = float(v)
    return ("%g" % f) if f != int(f) else num(f)


def minutes(time_str):
    m = re.match(r"(\d+)", time_str or "")
    return int(m.group(1)) if m else 0


def timer_label(sec):
    m, s = divmod(int(sec), 60)
    if m and s:
        return "%d분 %d초" % (m, s)
    return ("%d분" % m) if m else ("%d초" % s)


def timer_html(sec):
    label = timer_label(sec)
    m, s = divmod(int(sec), 60)
    clock = "%d:%02d" % (m, s) if m else "0:%02d" % s
    return ('<span class="timer" data-seconds="%d" data-label="%s">'
            '<button type="button" class="timer__toggle" data-timer-toggle aria-label="%s 타이머 시작">'
            '<span class="timer__icon" aria-hidden="true">\u23f1</span><span class="timer__label">%s</span></button>'
            '<span class="timer__clock" data-timer-clock>%s</span>'
            '<button type="button" class="timer__reset" data-timer-reset aria-label="타이머 초기화" hidden>\u21ba</button>'
            '</span>') % (sec, label, label, label, clock)


def pack_note(it, servings=1):
    """'600g 1팩' 기준으로 필요한 양을 팩 수로 환산한다."""
    p = it.get("pack") or {}
    qty = p.get("qty")
    need = it.get("baseAmount")
    if not qty or need is None or p.get("unit") != it.get("unit"):
        return ""
    packs = max(1, int(math.ceil(need * servings / qty - 1e-9)))
    return "\uc57d %d%s(%s)" % (packs, p.get("countUnit") or "팩", p.get("qtyText") or "")


class Site:
    def __init__(self, data):
        self.d = data
        self.base = data["site"]["baseUrl"].rstrip("/")
        self.goals = {g["id"]: g for g in data["goals"]}
        self.ings = {i["id"]: i for i in data["ingredients"]}
        self.sits = {s["id"]: s for s in data["situations"]}
        self.tools = {t["id"]: t for t in data["tools"]}
        self.meals = data["meals"]
        self.by_slug = {m["id"]: m for m in self.meals}
        # 사진 출처(CC BY·CC BY-SA 표기 의무)를 레시피 사진 아래에 한 줄로 보여준다
        self.credits = {}
        credits_path = os.path.join(ROOT, "data", "image_credits.json")
        if os.path.isfile(credits_path):
            with open(credits_path, encoding="utf-8") as fp:
                self.credits = json.load(fp)

    # ── url ───────────────────────────────────────────────
    def u(self, path=""):
        return self.base + "/" + path.lstrip("/") if path else self.base + "/"

    def recipe_url(self, m):
        return self.u("recipes/%s.html" % m["id"])

    def hub_url(self, kind, hid):
        dirs = {"goal": "goals", "ingredient": "ingredients",
                "situation": "situations", "tool": "equipment"}
        return self.u("%s/%s.html" % (dirs[kind], hid))

    # ── 공통 조각 ─────────────────────────────────────────
    def og_path(self, image=None):
        """본문 사진은 WebP 그대로, og:image 는 카카오톡이 읽는 소형 JPEG.

        images/dishes/{slug}.webp → images/og/{slug}.jpg (600×400 · q55)
        사진이 없는 페이지(사진 출처 등)는 메인 배너 images/og/main_v6.jpg (1200×630).
        """
        if image and image.startswith("images/dishes/"):
            slug = os.path.basename(image).rsplit(".", 1)[0]
            return "images/og/%s.jpg" % slug
        return "images/og/main_v6.jpg"

    def head(self, title, desc, canonical, prefix, image=None, jsonld=None):
        og_path = self.og_path(image)
        og_image = self.u(og_path)
        og_w, og_h = (1200, 630) if os.path.basename(og_path).startswith("main_v") else (600, 400)
        blocks = ""
        for block in jsonld or []:
            blocks += ('<script type="application/ld+json">\n'
                       + json.dumps(block, ensure_ascii=False, indent=1)
                       + "\n</script>\n")
        return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f4f7f4" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#111514" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="google-site-verification" content="{GOOGLE_SITE_VERIFICATION}" />
<meta name="naver-site-verification" content="{NAVER_SITE_VERIFICATION}" />
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{esc(self.d['site']['name'])}">
<meta property="og:locale" content="{esc(self.d['site']['locale'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(og_image)}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{og_w}">
<meta property="og:image:height" content="{og_h}">
<meta property="og:image:alt" content="{esc(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(og_image)}">
<link rel="stylesheet" href="{prefix}css/style.css">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🥗</text></svg>">
{blocks}</head>
<body data-goal="health">
<a class="skip" href="#main">본문으로 바로 가기</a>
<div class="app">
{self.topbar(prefix)}
<main id="main">
"""

    def topbar(self, prefix):
        return f"""  <header class="topbar">
    <div class="topbar__inner">
      <a class="brand" href="{prefix}index.html" aria-label="먹고 노는 식단연구소 홈">
        <span class="brand__mark" aria-hidden="true">🥗</span>
        <span class="brand__text">
          <strong>먹고 노는 식단연구소</strong>
          <small>건강식 · 다이어트식 교차 식단</small>
        </span>
      </a>
      <nav class="topnav" aria-label="레시피 둘러보기">
        <a href="{prefix}recipes/index.html">전체 레시피</a>
        <a href="{prefix}goals/health.html">건강식</a>
        <a href="{prefix}goals/diet.html">다이어트식</a>
        <a href="{prefix}situations/high-protein.html">고단백</a>
        <a href="{prefix}equipment/airfryer.html">에어프라이어</a>
      </nav>
    </div>
  </header>

"""

    def foot(self, prefix, widgets=False):
        d = self.d
        sources = "".join("<li>%s</li>" % esc(s) for s in d["sources"])
        widgets_tag = ('<script src="%sjs/widgets.js" defer></script>\n' % prefix) if widgets else ""
        analytics = d.get("site", {}).get("analytics") or {}
        analytics_tag = ('<script>window.MEAL_ANALYTICS = %s;</script>\n'
                         '<script src="%sjs/analytics.js" defer></script>\n'
                         % (json.dumps({"ga4Id": analytics.get("ga4Id", ""),
                                        "clarityId": analytics.get("clarityId", "")}, ensure_ascii=False), prefix))
        return f"""</main>
  <footer class="foot">
    <div class="foot__brand">
      <span aria-hidden="true">🥗</span>
      <p><strong>{esc(d['brand']['name'])}</strong><small>{esc(d['brand']['parent'])} · 건강·식단 시리즈</small></p>
    </div>
    <nav class="foot__links" aria-label="사이트 안내">
      <a href="{prefix}recipes/index.html">전체 레시피 {len(self.meals)}종</a>
      <a href="{prefix}goals/health.html">건강식</a>
      <a href="{prefix}goals/diet.html">다이어트식</a>
      <a href="{prefix}ingredients/chicken.html">닭고기</a>
      <a href="{prefix}situations/ten-min.html">10분 컷</a>
      <a href="{prefix}equipment/microwave.html">전자레인지</a>
      <a href="{prefix}credits.html">사진 출처</a>
    </nav>
    <div class="foot__sources"><b>수치 근거</b><ul>{sources}</ul></div>
    <p class="foot__notice">{esc(d['notice'])}</p>
  </footer>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
{analytics_tag}{widgets_tag}</body>
</html>
"""

    # ── 사진 출처 ────────────────────────────────────────
    def credits_page(self):
        import os as _os
        path = _os.path.join(ROOT, "data", "image_credits.json")
        data = {}
        if _os.path.isfile(path):
            with open(path, encoding="utf-8") as fp:
                data = json.load(fp)
        by_slug = {m["id"]: m for m in self.meals}
        rows = []
        for slug, c in data.items():
            m = by_slug.get(slug)
            if not m:
                continue
            author = c.get("author") or "Wikimedia Commons 기여자"
            page = c.get("page") or ""
            lic = esc(c.get("license", ""))
            if c.get("licenseUrl"):
                lic = '<a href="%s" rel="noopener nofollow">%s</a>' % (esc(c["licenseUrl"]), lic)
            link = '<a href="%s" rel="noopener nofollow">원본 보기</a>' % esc(page) if page else ""
            rows.append(
                '<li><img src="images/dishes/%s.webp" alt="" loading="lazy" width="120" height="80">'
                '<div><b>%s</b> — %s<br><span>%s · %s</span><br>%s</div></li>'
                % (esc(slug), esc(m["name"]), lic, esc(c.get("source", "")),
                   esc(author), link))
        count = len(rows)
        title = "요리 사진 출처 — 무료 라이선스 사진 %d장" % count
        desc = "레시피 대표 사진의 원본 출처와 라이선스를 정리했습니다. Wikimedia Commons(CC0·퍼블릭도메인·CC BY·CC BY-SA)와 Pexels·Flickr 무료 라이선스 사진을 사용했습니다."
        return (self.head(title, desc, self.u("credits.html"), "", None, [{
            "@context": "https://schema.org", "@type": "CollectionPage", "name": title,
            "description": desc, "url": self.u("credits.html")}])
                + f"""
    <nav class="crumbs" aria-label="현재 위치"><ol>
      <li><a href="index.html">홈</a></li>
      <li aria-current="page">사진 출처</li>
    </ol></nav>

    <header class="hub__head">
      <p class="hub__eyebrow">{count}장</p>
      <h1>요리 사진 출처</h1>
      <p class="hub__intro">레시피 대표 사진은 상업적 이용이 허용되는 무료 라이선스 사진입니다. 아래에 원본과 라이선스를 적어 두었습니다. 사진을 다시 쓰실 때는 원본 페이지의 라이선스 조건을 확인해 주세요.</p>
    </header>

    <section class="block">
      <ul class="creditlist">
{chr(10).join(rows)}
      </ul>
    </section>
""" + self.foot(""))

    # ── 카드 ─────────────────────────────────────────────
    def sit_chips(self, m, small=True):
        """목록 카드에는 핵심 배지 2개까지만 — 사진·요리명이 먼저 보이게."""
        out = []
        for sid in m["tags"][:2]:
            s = self.sits[sid]
            out.append('<span class="tag tag--sit">%s %s</span>' % (s["emoji"], esc(s["label"])))
        return "".join(out)

    def card(self, m, prefix, heading="h3"):
        g = self.goals[m["goalId"]]
        n = m["nutrition"]
        tool = self.tools[m["tools"][0]]
        href = "%srecipes/%s.html" % (prefix, m["id"])
        return f"""        <article class="card" data-goal="{esc(m['goalId'])}" data-meal="{esc(m['id'])}">
          <a class="card__link" href="{href}">
            <figure class="card__media">
              <img src="{prefix}{esc(m['image']['src'])}" alt="{esc(m['image']['alt'])}" width="800" height="534" loading="lazy" decoding="async">
              <span class="card__goal">{esc(g['emoji'])} {esc(g['label'])}</span>
            </figure>
            <div class="card__body">
              <{heading} class="card__name">{esc(m['name'])}</{heading}>
              <p class="card__sub">{esc(m['subtitle'])}</p>
              <p class="card__meta"><b>{num(n['kcal'])} kcal</b><span>단백질 {num(n['protein'], 1)}g</span><span>🕒 {esc(m['time'])}</span><span class="card__meta-tool">{esc(tool['emoji'])} {esc(tool['label'])}</span></p>
              <p class="card__tags">{self.sit_chips(m)}</p>
            </div>
          </a>
          <button type="button" class="card__fav" data-fav="{esc(m['id'])}" aria-pressed="false" aria-label="{esc(m['name'])} 찜하기"><span aria-hidden="true">⭐</span></button>
        </article>"""

    # ── 레시피 상세 (정적) ────────────────────────────────
    def detail(self, m, prefix):
        g = self.goals[m["goalId"]]
        ing = self.ings[m["ingredientId"]]
        n = m["nutrition"]
        buy = self.d["buy"]
        p_kcal, c_kcal, f_kcal = n["protein"] * 4, n["carb"] * 4, n["fat"] * 9
        total = p_kcal + c_kcal + f_kcal or 1
        p_pct = round(p_kcal / total * 100)
        c_pct = round(c_kcal / total * 100)
        f_pct = 100 - p_pct - c_pct

        rows = []
        for it in m["ingredients"]:
            amount = "약간" if (it["baseAmount"] is None or it["unit"] == "약간") else amount_num(it["baseAmount"]) + it["unit"]
            measure = it.get("measure")
            measure_html = (' <small class="buy-row__measure">(%s)</small>' % esc(measure)) if measure else ""
            links = []
            for kind, label in (("coupang", "쿠팡"), ("connect", "커넥트")):
                direct = it["coupangUrl"] if kind == "coupang" else it["connectUrl"]
                tpl = buy["coupangUrl"] if kind == "coupang" else buy["connectUrl"]
                href = direct or tpl.replace("{query}", it["name"].replace(" ", "%20"))
                # 쿠팡 링크는 파트너스 태그(lptag)나 단일 상품 단축 링크(link.coupang.com/a/)면 제휴 링크로 본다
                affiliate = (("lptag=" in href or href.startswith("https://link.coupang.com/a/"))
                             if kind == "coupang" else bool(direct))
                rel = "sponsored nofollow noopener" if affiliate else "nofollow noopener"
                title = "" if affiliate else ' title="제휴 링크 연결 대기"'
                cls = "brandbtn brandbtn--%s%s" % (kind, "" if affiliate else " is-pending")
                links.append('<a class="%s" href="%s" target="_blank" rel="%s" data-aff="%s" data-item="%s"%s>%s</a>'
                             % (cls, esc(href), rel, kind, esc(it["name"]), title, label))
            visual = it["visual"]
            tile = ('<img src="%s" alt="">' % esc(visual)) if re.search(r"\.(svg|png|jpe?g|webp)$", visual) else ('<span class="buy__emoji">%s</span>' % esc(visual))
            pack = pack_note(it)
            pack_html = ('<small class="buy-row__pack">%s</small>' % esc(pack)) if pack else ""
            rows.append(f"""            <div class="buy-row">
              <span class="buy-row__tile buy__tile--{'main' if it['role'] == '주재료' else ('sauce' if it['role'] == '양념' else 'sub')}" aria-hidden="true">{tile}</span>
              <span class="buy-row__body"><span class="buy-row__role">{esc(it['role'])}</span><span class="buy-row__name">{esc(it['name'])}</span></span>
              <span class="buy-row__amt">{esc(amount)}{measure_html}{pack_html}</span>
              <span class="buy-row__links">{''.join(links)}</span>
            </div>""")

        steps = []
        for i, st in enumerate(m["steps"]):
            text = st["text"] if isinstance(st, dict) else st
            timer = st.get("timer") if isinstance(st, dict) else None
            im = m["stepImages"][i] if i < len(m["stepImages"]) else None
            fig = ('<figure class="step__figure"><img src="%s%s" alt="%s" width="480" height="320" loading="lazy" decoding="async"></figure>'
                   % (prefix, esc(im["src"]), esc(im["alt"]))) if im else ""
            timer_html_block = timer_html(timer) if timer else ""
            steps.append(f"""          <li class="step" id="step-{i + 1}" data-step="{i + 1}">
            <div class="step__main"><p class="step__text">{esc(text)}</p>{timer_html_block}</div>
            {fig}
          </li>""")

        hi = "".join("<li>%s</li>" % esc(t) for t in m["highlights"])
        tips = "".join("<li>%s</li>" % esc(t) for t in m["tips"])
        swap = ""
        if m["swap"]:
            swap = ('<section class="block"><h2>대체 팁 <small>같은 목적, 다른 재료</small></h2>'
                    '<div class="swap">%s</div></section>'
                    % "".join("<p>%s</p>" % esc(t) for t in m["swap"]))

        faq = ""
        for item in m["faq"]:
            faq += ('<details class="faq"><summary>%s</summary><p>%s</p></details>'
                    % (esc(item["q"]), esc(item["a"])))

        yt = m["youtube"]
        if yt.get("id"):
            stamps = ""
            if yt.get("timestamps"):
                stamps = '<ul class="yt__stamps">%s</ul>' % "".join(
                    '<li><a href="https://www.youtube.com/watch?v=%s&t=%ds" target="_blank" rel="noopener">%s <span>%d:%02d</span></a></li>'
                    % (yt["id"], st["time"], esc(st["label"]), st["time"] // 60, st["time"] % 60)
                    for st in yt["timestamps"])
            youtube = f"""      <section class="block"><h2>유튜브 참고 영상 <small>다른 채널의 조리 영상</small></h2>
        <div class="yt">
          <a class="yt__card" href="https://www.youtube.com/watch?v={esc(yt['id'])}" target="_blank" rel="noopener">
            <span class="yt__play" aria-hidden="true">▶</span>
            <span class="yt__body"><span class="yt__label">참고 영상 · 유튜브에서 열기</span><span class="yt__title">{esc(yt.get('title') or '')}</span><span class="yt__ch">{esc(yt.get('channel') or '')}</span></span>
          </a>
          {stamps}
          <p class="yt__note">영상은 다른 채널의 레시피로, 이 페이지의 재료·수치는 우리 기준으로 다시 계산했습니다.</p>
        </div>
      </section>"""
        else:
            q = m["name"] + " 레시피"
            youtube = f"""      <section class="block"><h2>유튜브 참고 영상 <small>슬롯 준비 중</small></h2>
        <div class="yt yt--empty">
          <p>이 레시피의 참고 영상은 아직 비어 있어요. 영상이 준비되면 조리 순서와 타임스탬프가 여기에 붙습니다.</p>
          <a class="yt__search" href="https://www.youtube.com/results?search_query={esc(q)}" target="_blank" rel="noopener">유튜브에서 ‘{esc(q)}’ 검색 ↗</a>
        </div>
      </section>"""

        mk = m["mealkit"]
        mk_href = mk["url"] or buy["mealkitFallbackUrl"].replace("{query}", mk["name"].replace(" ", "%20"))
        mk_pending = "" if mk["url"] else " is-pending"
        mk_label = "추천 밀키트" if mk["url"] else "추천 밀키트 · 링크 준비 중"

        related = [x for x in self.meals if x["id"] != m["id"] and
                   (x["ingredientId"] == m["ingredientId"] or set(x["tags"]) & set(m["tags"]))][:3]
        rel_cards = "\n".join(self.card(x, prefix) for x in related)

        crumbs = f"""    <nav class="crumbs" aria-label="현재 위치">
      <ol>
        <li><a href="{prefix}index.html">홈</a></li>
        <li><a href="{prefix}ingredients/{esc(ing['id'])}.html">{esc(ing['label'])}</a></li>
        <li><a href="{prefix}goals/{esc(g['id'])}.html">{esc(g['label'])}</a></li>
        <li aria-current="page">{esc(m['name'])}</li>
      </ol>
    </nav>"""

        vitd = ""
        if n.get("vitaminD"):
            vitd = ('<div class="vitd">☀️ 비타민D <b>%sμg</b> · 하루 기준 %d%%</div>'
                    % (num(n["vitaminD"], 1 if n["vitaminD"] % 1 else 0),
                       round(n["vitaminD"] / 10 * 100)))

        tag_links = "".join(
            '<a class="tag tag--sit" href="%s">%s %s</a>' % (self.hub_url("situation", s), self.sits[s]["emoji"], esc(self.sits[s]["label"]))
            for s in m["tags"])
        tool_links = "".join(
            '<a class="tag tag--tool" href="%s">%s %s</a>' % (self.hub_url("tool", t), self.tools[t]["emoji"], esc(self.tools[t]["label"]))
            for t in m["tools"])

        allergy = ""
        if m["allergens"]:
            allergy = ('<p class="allergy" aria-label="알레르기 유발 재료"><span class="allergy__label">알레르기</span>'
                       + "".join('<span class="allergy__chip">%s</span>' % esc(a) for a in m["allergens"])
                       + '<span class="allergy__note">재료명 자동 판정 · 제품 표시를 한 번 더 확인하세요</span></p>')

        kit_html = ('<section class="block kitblock"><h2>준비물 <small>체크하며 준비하세요</small></h2>'
                    '<ul class="kit" data-kit="%s">%s</ul>'
                    '<p class="kit__note">체크 상태는 이 브라우저에만 저장됩니다.</p></section>' % (
                        esc(m["id"]),
                        "".join('<li><label><input type="checkbox" data-kit-item="%s"><span>%s</span></label></li>'
                                % (esc(k), esc(k)) for k in m["kit"])))

        rescue_html = ('<section class="block rescue"><h2>이럴 땐 이렇게 <small>실패 복구</small></h2>'
                       '<ul class="rescue">%s</ul></section>'
                       % "".join('<li><b>%s</b><span>%s</span></li>' % (esc(r["situation"]), esc(r["fix"]))
                                 for r in m["rescue"]))
        caution_html = ('<section class="block caution"><h2>안전 주의 <small>시작 전 확인</small></h2>'
                        '<ul class="caution">%s</ul></section>'
                        % "".join('<li>%s</li>' % esc(c) for c in m["caution"]))
        cook_btn = ('<div class="cook__cta"><button type="button" class="btn btn--cook" data-cook-open data-recipe="%s">'
                    '<span aria-hidden="true">\U0001f373</span> 조리 모드 열기'
                    '<small>큰 글씨 · 단계별 타이머 · 화면 꺼짐 방지</small></button></div>' % esc(m["id"]))
        acts = ('<div class="dish__acts">'
                '<button type="button" class="actbtn" data-fav="%s" aria-pressed="false">'
                '<span aria-hidden="true">\u2b50</span><span data-fav-label>\ucc1c\ud558\uae30</span></button>'
                '<button type="button" class="actbtn actbtn--cooked" data-cooked="%s" aria-pressed="false">'
                '<span aria-hidden="true">\u2705</span><span data-cooked-label>\ud574 \uba39\uc5c8\uc5b4\uc694</span></button>'
                '<button type="button" class="actbtn actbtn--share" data-share="%s" data-share-title="%s \ub808\uc2dc\ud53c">'
                '<span aria-hidden="true">\U0001f517</span>\ub808\uc2dc\ud53c \uacf5\uc720</button>'
                '</div>' % (esc(m["id"]), esc(m["id"]), esc(m["id"]), esc(m["name"])))
        nut_line = esc(self.d.get("nutritionMeta", {}).get("line", ""))
        measure_note = esc((self.d.get("measure") or {}).get("note", ""))
        credit_text = (self.credits.get(m["id"]) or {}).get("credit") or ""
        credit_note = ('<p class="dish__credit">%s</p>' % esc(credit_text)) if credit_text else ""

        return crumbs + f"""
    <article class="recipe" data-recipe-id="{esc(m['id'])}">
      <header class="recipe__head">
        <div class="dish__tags">
          <a class="tag tag--goal" href="{prefix}goals/{esc(g['id'])}.html">{esc(g['emoji'])} {esc(g['label'])}</a>
          <a class="tag" href="{prefix}ingredients/{esc(ing['id'])}.html">{esc(ing['emoji'])} {esc(ing['label'])}</a>
          <span class="tag">🕒 {esc(m['time'])}</span>
          <span class="tag">난이도 {esc(m['level'])}</span>
          <span class="tag">1인분 {num(n['kcal'])} kcal</span>
        </div>
        <h1 class="recipe__name">{esc(m['name'])}</h1>
        <p class="recipe__sub">{esc(m['subtitle'])}</p>
        <p class="recipe__headline">{esc(m['headline'])}</p>
        <figure class="dish__hero"><img src="{prefix}{esc(m['image']['src'])}" alt="{esc(m['image']['alt'])} 완성 사진" width="800" height="534" fetchpriority="high" decoding="async"></figure>{credit_note}
        <p class="recipe__filters">{tag_links}{tool_links}</p>
        {allergy}
        {acts}
        {cook_btn}
      </header>

      <section class="nutri" aria-label="1인분 영양">
        <div class="nutri__main">
          <span class="nutri__kcal">{num(n['kcal'])}</span>
          <span class="nutri__unit">kcal</span>
          <span class="nutri__note">1인분 기준</span>
        </div>
        <div class="nutri__grid">
          <div class="nutri__item"><span>단백질</span><b>{num(n['protein'], 1)}<i>g</i></b></div>
          <div class="nutri__item"><span>지방</span><b>{num(n['fat'], 1)}<i>g</i></b></div>
          <div class="nutri__item"><span>탄수화물</span><b>{num(n['carb'], 1)}<i>g</i></b></div>
          <div class="nutri__item nutri__item--sugar"><span>당류</span><b>{num(n['sugar'], 1)}<i>g</i></b></div>
        </div>
      </section>
      {vitd}
      <div class="macros">
        <div class="macro macro--p"><span>단백질</span><div class="macro__track"><div class="macro__fill" style="width:{p_pct}%"></div></div><span class="macro__pct">{p_pct}%</span></div>
        <div class="macro macro--c"><span>탄수</span><div class="macro__track"><div class="macro__fill" style="width:{c_pct}%"></div></div><span class="macro__pct">{c_pct}%</span></div>
        <div class="macro macro--f"><span>지방</span><div class="macro__track"><div class="macro__fill" style="width:{f_pct}%"></div></div><span class="macro__pct">{f_pct}%</span></div>
      </div>
      <p class="nutri__src">{nut_line}</p>

      <section class="block">
        <h2>필요한 재료 <small>1인분 기준 · 우측 배지로 바로 구매</small></h2>
        <p class="measure__note">\U0001f944 {measure_note} — 주방 저울이 없어도 숟가락·종이컵으로 따라 만들 수 있어요.</p>
        <div class="buy-list">
{chr(10).join(rows)}
        </div>
        <p class="buy__note">{esc(buy['disclosure'])}</p>
      </section>

      {kit_html}

      <section class="block">
        <h2>조리법</h2>
        <p class="steps__note">조리법과 양념은 1인분 기준이에요. 인분을 늘리면 같은 비율로 늘려 주세요.</p>
        <ol class="steps">
{chr(10).join(steps)}
        </ol>
      </section>

      <section class="block"><h2>왜 이렇게 먹을까</h2><ul class="checklist">{hi}</ul></section>
      <section class="block"><h2>한 끗 팁</h2><ul class="tips">{tips}</ul></section>
      {swap}
      {rescue_html}
      {caution_html}

      <section class="block">
        <h2>자주 묻는 질문</h2>
        <div class="faq-list">{faq}</div>
      </section>

{youtube}

      <section class="mealkit">
        <div class="mealkit__head"><h2>완제품 · 밀키트 바로 구매</h2><span>귀찮을 때 한 번에</span></div>
        <a class="mealkit__card{mk_pending}" href="{esc(mk_href)}" target="_blank" rel="{'sponsored ' if mk['url'] else ''}nofollow noopener" data-aff="mealkit" data-item="{esc(mk['name'])}">
          <span class="mealkit__tile" aria-hidden="true">{esc(mk['visual'])}</span>
          <span class="mealkit__body"><span class="mealkit__label">{mk_label}</span><span class="mealkit__name">{esc(mk['name'])}</span><span class="mealkit__desc">{esc(mk['desc'])}</span></span>
          <span class="mealkit__cta">바로 구매 ↗</span>
        </a>
        <p class="mealkit__note">{esc(buy['mealkitNote'])}</p>
      </section>

      <div class="recipe__cta">
        <a class="btn btn--primary" href="{prefix}index.html?dish={esc(m['id'])}#result">이 레시피를 오늘의 식단에 담기</a>
        <a class="btn" href="{prefix}recipes/index.html">다른 레시피 보기</a>
      </div>

      <section class="block">
        <h2>함께 보면 좋은 레시피</h2>
        <div class="cards cards--3">
{rel_cards}
        </div>
      </section>
    </article>
"""

    # ── JSON-LD ──────────────────────────────────────────
    def jsonld_recipe(self, m):
        g = self.goals[m["goalId"]]
        n = m["nutrition"]
        mins = minutes(m["time"])
        blocks = [{
            "@context": "https://schema.org",
            "@type": "Recipe",
            "name": m["name"],
            "description": "%s · %s" % (m["subtitle"], m["headline"]),
            "image": [self.u(m["image"]["src"])],
            "url": self.recipe_url(m),
            "mainEntityOfPage": self.recipe_url(m),
            "recipeCategory": g["label"],
            "recipeCuisine": "한식",
            "keywords": ", ".join([m["name"], g["label"], self.ings[m["ingredientId"]]["label"]]
                                  + [self.sits[t]["label"] for t in m["tags"]]
                                  + [self.tools[t]["label"] for t in m["tools"]]),
            "recipeYield": "1인분",
            "totalTime": "PT%dM" % mins,
            "prepTime": "PT%dM" % max(2, mins // 3),
            "cookTime": "PT%dM" % max(3, mins - max(2, mins // 3)),
            "recipeIngredient": [i["name"] + ("" if i["baseAmount"] is None else " %g%s" % (i["baseAmount"], i["unit"]))
                                 for i in m["ingredients"]],
            # Search Console「레시피 URL 누락」 대응: 각 단계에 페이지 내 앵커 주소(#step-N)를 준다.
            # 화면의 <li id="step-N"> 과 같은 번호를 쓴다.
            "recipeInstructions": [{"@type": "HowToStep", "position": i + 1, "name": s["alt"],
                                    "text": (t["text"] if isinstance(t, dict) else t),
                                    "image": self.u(s["src"]),
                                    "url": "%s#step-%d" % (self.recipe_url(m), i + 1)}
                                   for i, (t, s) in enumerate(zip(m["steps"], m["stepImages"]))],
            "nutrition": {
                "@type": "NutritionInformation",
                "servingSize": "1인분",
                "calories": "%d kcal" % n["kcal"],
                "proteinContent": "%s g" % n["protein"],
                "fatContent": "%s g" % n["fat"],
                "carbohydrateContent": "%s g" % n["carb"],
                "sugarContent": "%s g" % n["sugar"],
            },
            "author": {"@type": "Organization", "name": self.d["site"]["author"]},
            "publisher": {"@type": "Organization", "name": self.d["brand"]["name"],
                          "url": self.u()},
            "datePublished": DATE,
            "dateModified": self.d["updated"],
        }]
        blocks.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": f["q"],
                            "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in m["faq"]],
        })
        blocks.append({
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "홈", "item": self.u()},
                {"@type": "ListItem", "position": 2, "name": self.ings[m["ingredientId"]]["label"],
                 "item": self.hub_url("ingredient", m["ingredientId"])},
                {"@type": "ListItem", "position": 3, "name": self.goals[m["goalId"]]["label"],
                 "item": self.hub_url("goal", m["goalId"])},
                {"@type": "ListItem", "position": 4, "name": m["name"], "item": self.recipe_url(m)},
            ],
        })
        return blocks

    # ── 허브 ─────────────────────────────────────────────
    def hub(self, kind, ident, title, desc, intro, meals, extra_links="", short=None):
        short = short or title
        prefix = "../"
        cards = "\n".join(self.card(m, prefix) for m in meals)
        calories = [m["nutrition"]["kcal"] for m in meals]
        avg = round(sum(calories) / len(calories)) if calories else 0
        faq = [
            {"q": "%s는 몇 가지인가요?" % short,
             "a": "지금 %d가지입니다. 1인분 열량은 %d~%d kcal, 평균 %d kcal이고 조리 시간은 %s입니다."
                  % (len(meals), min(calories), max(calories), avg,
                     ", ".join(sorted({m["time"] for m in meals}, key=minutes)[:4]))},
            {"q": "영양 수치는 어떤 기준으로 계산했나요?",
             "a": "농촌진흥청 국가표준식품성분표(10개정)와 식약처 식품영양성분 DB의 100g당 값으로 1인분 조리 전 원료 중량을 계산했습니다. 비타민D는 농촌진흥청 보도자료의 가식부 60g 기준입니다."},
        ]
        faq_html = "".join('<details class="faq"><summary>%s</summary><p>%s</p></details>' % (esc(f["q"]), esc(f["a"])) for f in faq)
        ld = [{
            "@context": "https://schema.org", "@type": "CollectionPage",
            "name": title, "description": desc,
            "url": self.u("%s/%s.html" % ({"goal": "goals", "ingredient": "ingredients",
                                            "situation": "situations", "tool": "equipment"}[kind], ident)),
            "mainEntity": {
                "@type": "ItemList",
                "numberOfItems": len(meals),
                "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": self.recipe_url(m), "name": m["name"]}
                                    for i, m in enumerate(meals)],
            },
        }, {
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": f["q"],
                            "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in faq],
        }]
        return (self.head(title, desc, self.u("%s/%s.html" % ({"goal": "goals", "ingredient": "ingredients",
                                                              "situation": "situations", "tool": "equipment"}[kind], ident)),
                          prefix, meals[0]["image"]["src"], ld)
                + f"""
    <nav class="crumbs" aria-label="현재 위치"><ol>
      <li><a href="{prefix}index.html">홈</a></li>
      <li><a href="{prefix}recipes/index.html">전체 레시피</a></li>
      <li aria-current="page">{esc(short)}</li>
    </ol></nav>

    <header class="hub__head">
      <p class="hub__eyebrow">{len(meals)}가지 레시피</p>
      <h1>{esc(title)}</h1>
      <p class="hub__intro">{esc(intro)}</p>
      <p class="hub__stat">1인분 <b>{min(calories)}~{max(calories)} kcal</b> · 평균 <b>{avg} kcal</b> · 단백질 평균 <b>{num(sum(m['nutrition']['protein'] for m in meals) / len(meals), 1)}g</b></p>
      {extra_links}
    </header>

    <div class="cards cards--3">
{cards}
    </div>

    <section class="block">
      <h2>자주 묻는 질문</h2>
      <div class="faq-list">{faq_html}</div>
    </section>
"""
                + self.foot(prefix))

    def hub_links(self, active_kind=None, active_id=None, prefix="../"):
        out = []
        for g in self.d["goals"]:
            out.append('<a class="fchip%s" href="%sgoals/%s.html">%s %s</a>'
                       % (" is-active" if active_kind == "goal" and active_id == g["id"] else "",
                          prefix, g["id"], g["emoji"], esc(g["label"])))
        for i in self.d["ingredients"]:
            out.append('<a class="fchip%s" href="%singredients/%s.html">%s %s</a>'
                       % (" is-active" if active_kind == "ingredient" and active_id == i["id"] else "",
                          prefix, i["id"], i["emoji"], esc(i["label"])))
        for s in self.d["situations"]:
            out.append('<a class="fchip%s" href="%ssituations/%s.html">%s %s</a>'
                       % (" is-active" if active_kind == "situation" and active_id == s["id"] else "",
                          prefix, s["id"], s["emoji"], esc(s["label"])))
        for t in self.d["tools"]:
            out.append('<a class="fchip%s" href="%sequipment/%s.html">%s %s</a>'
                       % (" is-active" if active_kind == "tool" and active_id == t["id"] else "",
                          prefix, t["id"], t["emoji"], esc(t["label"])))
        return ('      <p class="hub__linkslabel">다른 조건으로 찾기</p>\n'
                '      <div class="hub__links">%s</div>' % "".join(out))

    # ── 전체 목록 ────────────────────────────────────────
    # ── 첫 화면 즉시 렌더용 (경량 인덱스 · 프리렌더 카드) ─────────
    def light_index(self):
        """index.html 에 인라인으로 넣는 경량 인덱스.

        357KB meals.json 을 기다리지 않고 첫 카드를 그리는 최소 필드만 담는다.
        카드에 필요한 표시 문자열은 여기서 미리 만들어 넘긴다.
        """
        meals = []
        for m in self.meals:
            g = self.goals[m["goalId"]]
            tool = self.tools[m["tools"][0]]
            n = m["nutrition"]
            meals.append({
                "id": m["id"],
                "name": m["name"],
                "subtitle": m["subtitle"],
                "goal": m["goalId"],
                "gLabel": "%s %s" % (g["emoji"], g["label"]),
                "kcal": num(n["kcal"]),
                "protein": num(n["protein"], 1),
                "time": m["time"],
                "tool": "%s %s" % (tool["emoji"], tool["label"]),
                "img": m["image"]["src"],
                "alt": m["image"]["alt"],
                "tags": ["%s %s" % (self.sits[t]["emoji"], self.sits[t]["label"])
                         for t in m["tags"][:2] if t in self.sits],
            })
        return {"count": len(meals), "defaultGoal": self.d["goals"][0]["id"], "meals": meals}

    def quick_start(self):
        """첫 화면 맨 위 '1탭 시작' 바의 재료 칩.

        필터 칩과 같은 data-ing 값을 쓰므로 js/app.js 의 선택 상태
        (state.ingredients) 하나로 퀵 바와 필터가 함께 움직인다.
        재료 축(ingredients)을 늘리면 칩도 저절로 따라온다.
        """
        return "\n".join(
            '<button type="button" class="fchip qchip" data-ing="%s" aria-pressed="false"'
            ' aria-label="%s">%s %s</button>'
            % (esc(ing["id"]), esc(ing["label"]), esc(ing["emoji"]), esc(ing["label"]))
            for ing in self.d["ingredients"])

    def first_cards(self, limit=6):
        """JS·fetch 전에도 첫 화면이 차도록 기본 목적의 카드를 정적 HTML로 미리 박는다."""
        default_goal = self.d["goals"][0]["id"]
        meals = [m for m in self.meals if m["goalId"] == default_goal][:limit]
        return "\n".join(self.card(m, "") for m in meals)

    def catalog(self, prefix="", standalone=False):
        # standalone 은 recipes/index.html (한 단계 아래)에서 쓰인다.
        recipe_pref = "" if standalone else "recipes/"
        hub_pref = "../" if standalone else ""
        parts = []
        for ing in self.d["ingredients"]:
            group = [m for m in self.meals if m["ingredientId"] == ing["id"]]
            items = "".join(
                '<li><a href="%s%s.html"><span class="cat__name">%s</span>'
                '<span class="cat__meta">%s · %s kcal · 단백질 %sg</span></a></li>'
                % (recipe_pref, m["id"], esc(m["name"]),
                   esc(self.goals[m["goalId"]]["label"]), num(m["nutrition"]["kcal"]),
                   num(m["nutrition"]["protein"], 1))
                for m in group)
            parts.append(f"""      <div class="cat__group">
        <h3><a href="{hub_pref}ingredients/{ing['id']}.html">{esc(ing['emoji'])} {esc(ing['label'])} <small>{len(group)}가지</small></a></h3>
        <ul>{items}</ul>
      </div>""")
        grid = f"""      <div class="cat__grid">
{chr(10).join(parts)}
      </div>"""
        if not standalone:
            # 메인(index.html)은 v6 모바일 개선으로 접이식(details) 목록을 쓴다.
            # 전체 목록 페이지(recipes/index.html)는 펼친 section 그대로.
            return f"""    <details class="catalog" id="catalog">
      <summary class="catalog__summary">
        <h2 id="catalogTitle">전체 레시피 {len(self.meals)}종</h2>
        <span class="catalog__hint">재료별로 묶어 링크했습니다</span>
        <span class="catalog__more" aria-hidden="true"><span class="catalog__more-open">목록 보기</span><span class="catalog__more-close">목록 접기</span><b>▾</b></span>
      </summary>
{grid}
    </details>"""
        body = f"""    <section class="catalog" aria-labelledby="catalogTitle">
      <div class="section-head">
        <h2 id="catalogTitle">전체 레시피 {len(self.meals)}종</h2>
        <span class="section-head__hint">재료별로 묶어 링크했습니다</span>
      </div>
{grid}
    </section>"""
        prefix = "../"
        ld = [{
            "@context": "https://schema.org", "@type": "CollectionPage",
            "name": "전체 레시피 %d종" % len(self.meals),
            "url": self.u("recipes/"),
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(self.meals),
                           "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                                "url": self.recipe_url(m), "name": m["name"]}
                                               for i, m in enumerate(self.meals)]},
        }]
        return (self.head("전체 레시피 %d종 — 건강식·다이어트식 교차 식단" % len(self.meals),
                          "%s 레시피 %d종을 재료별로 모았습니다. 1인분 영양·조리법·장보기 링크까지 정리했습니다."
                          % (self.d["brand"]["name"], len(self.meals)),
                          self.u("recipes/"), prefix, self.meals[0]["image"]["src"], ld)
                + f"""
    <nav class="crumbs" aria-label="현재 위치"><ol>
      <li><a href="{prefix}index.html">홈</a></li>
      <li aria-current="page">전체 레시피</li>
    </ol></nav>
    <header class="hub__head">
      <p class="hub__eyebrow">{len(self.d['goals'])}목적 × {len(self.d['ingredients'])}재료 × 3종</p>
      <h1>전체 레시피 {len(self.meals)}종</h1>
      <p class="hub__intro">재료 7종을 건강식·다이어트식으로 나눠 각 3가지씩 만들었습니다. 이름을 누르면 1인분 영양·재료 구매 링크·조리 단계·자주 묻는 질문이 있는 레시피 페이지로 이동합니다.</p>
      {self.hub_links(None, None, prefix)}
    </header>
""" + body + self.foot(prefix))


def patch_block(html, start_mark, end_mark, body):
    """index.html 의 <!-- x:start --> … <!-- x:end --> 사이만 새 본문으로 바꾼다."""
    i = html.find(start_mark)
    if i < 0:
        return html
    j = html.find(end_mark, i)
    if j < 0:
        return html
    return html[:i + len(start_mark)] + "\n" + body + "\n" + html[j:]


def write(path, html):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fp:
        fp.write(html)
    return len(html.encode("utf-8"))


def main():
    data = load()
    # og:image 용 소형 JPEG(600×400)를 먼저 맞춘다 — 새 레시피도 자동 포함·고아 삭제
    import build_og
    build_og.build(data)
    s = Site(data)
    written = []

    # 레시피
    for m in s.meals:
        g = s.goals[m["goalId"]]
        sits = "·".join(s.sits[t]["label"] for t in m["tags"])
        title = "%s 레시피 — %s %dkcal·%s" % (m["name"], g["label"], m["nutrition"]["kcal"], m["time"])
        desc = "%s. 1인분 %d kcal, 단백질 %sg, 당류 %sg. %s. 재료·조리법·자주 묻는 질문까지." % (
            m["subtitle"], m["nutrition"]["kcal"], m["nutrition"]["protein"],
            m["nutrition"]["sugar"], sits)
        html = (s.head(title, desc[:158], s.recipe_url(m), "../", m["image"]["src"], s.jsonld_recipe(m))
                + s.detail(m, "../") + s.foot("../", widgets=True))
        written.append(("recipes/%s.html" % m["id"], write("recipes/%s.html" % m["id"], html)))

    written.append(("credits.html", write("credits.html", s.credits_page())))

    # 목적 허브
    for g in data["goals"]:
        meals = [m for m in s.meals if m["goalId"] == g["id"]]
        title = "%s 레시피 %d가지 — %s" % (g["label"], len(meals), g["tagline"])
        desc = "%s %d가지를 1인분 영양·조리법과 함께 정리했습니다. %s" % (g["label"], len(meals), g["intro"])
        written.append(("goals/%s.html" % g["id"],
                        write("goals/%s.html" % g["id"],
                              s.hub("goal", g["id"], title, desc[:158], g["intro"], meals,
                                    s.hub_links("goal", g["id"]), short="%s 레시피" % g["label"]))))
    # 재료 허브
    for ing in data["ingredients"]:
        meals = [m for m in s.meals if m["ingredientId"] == ing["id"]]
        title = "%s 레시피 %d가지 — 건강식·다이어트식" % (ing["label"], len(meals))
        desc = "%s로 만드는 레시피 %d가지. %s" % (ing["label"], len(meals), ing["intro"])
        written.append(("ingredients/%s.html" % ing["id"],
                        write("ingredients/%s.html" % ing["id"],
                              s.hub("ingredient", ing["id"], title, desc[:158], ing["intro"], meals,
                                    s.hub_links("ingredient", ing["id"]), short="%s 레시피" % ing["label"]))))
    # 상황 허브
    for sit in data["situations"]:
        meals = [m for m in s.meals if sit["id"] in m["tags"]]
        title = "%s 레시피 %d가지 — %s" % (sit["label"], len(meals), sit["hint"])
        desc = "%s 기준(%s)에 맞춘 레시피 %d가지. 1인분 영양과 조리법을 함께 봅니다." % (sit["label"], sit["hint"], len(meals))
        written.append(("situations/%s.html" % sit["id"],
                        write("situations/%s.html" % sit["id"],
                              s.hub("situation", sit["id"], title, desc[:158], sit["intro"], meals,
                                    s.hub_links("situation", sit["id"]), short="%s 레시피" % sit["label"]))))
    # 도구 허브
    for tool in data["tools"]:
        meals = [m for m in s.meals if tool["id"] in m["tools"]]
        title = "%s 레시피 %d가지 — %s" % (tool["label"], len(meals), tool["hint"])
        desc = "%s 하나로 만드는 레시피 %d가지. 조리 시간과 1인분 영양을 함께 정리했습니다." % (tool["label"], len(meals))
        written.append(("equipment/%s.html" % tool["id"],
                        write("equipment/%s.html" % tool["id"],
                              s.hub("tool", tool["id"], title, desc[:158], tool["intro"], meals,
                                    s.hub_links("tool", tool["id"]), short="%s 레시피" % tool["label"]))))

    # 전체 목록
    written.append(("recipes/index.html", write("recipes/index.html", s.catalog(standalone=True))))

    # sitemap
    urls = [("", 1.0)] + [("recipes/", 0.8)]
    urls += [("recipes/%s.html" % m["id"], 0.9) for m in s.meals]
    urls += [("goals/%s.html" % g["id"], 0.8) for g in data["goals"]]
    urls += [("ingredients/%s.html" % i["id"], 0.7) for i in data["ingredients"]]
    urls += [("situations/%s.html" % t["id"], 0.7) for t in data["situations"]]
    urls += [("equipment/%s.html" % t["id"], 0.7) for t in data["tools"]]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, pri in urls:
        sm.append("  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>%.1f</priority></url>"
                  % (s.u(path), data["updated"], pri))
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")

    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % s.base)

    # index.html 안의 크롤러용 카탈로그 교체
    idx_path = os.path.join(ROOT, "index.html")
    if os.path.isfile(idx_path):
        html = open(idx_path, encoding="utf-8").read()
        block = s.catalog(prefix="")
        s_mark, e_mark = "<!-- catalog:start -->", "<!-- catalog:end -->"
        i = html.find(s_mark)
        if i >= 0:
            j = html.find(e_mark, i)
            head = html[:i + len(s_mark)]
            tail = html[j:] if j > i else e_mark + "\n" + html[html.find("  </main>", i):]
            html = head + "\n" + block + "\n    " + tail
            open(idx_path, "w", encoding="utf-8").write(html)
            print("index.html 카탈로그 갱신:", len(html.encode("utf-8")), "bytes")

        # 첫 화면 맨 위 1탭 시작 바의 재료 칩 (재료 축이 늘면 자동 반영)
        html = patch_block(html, "<!-- quickstart:start -->", "<!-- quickstart:end -->",
                           s.quick_start())
        open(idx_path, "w", encoding="utf-8").write(html)
        print("index.html 1탭 시작 바 갱신:", len(html.encode("utf-8")), "bytes")

        # 첫 화면 프리렌더 카드 + 경량 인덱스 (fetch 전 0~1초 렌더)
        html = open(idx_path, encoding="utf-8").read()
        html = patch_block(html, "<!-- firstcards:start -->", "<!-- firstcards:end -->",
                           s.first_cards())
        index_js = json.dumps(s.light_index(), ensure_ascii=False, separators=(",", ":"))
        index_js = index_js.replace("<", "\\u003c")
        html = patch_block(html, "<!-- lightindex:start -->", "<!-- lightindex:end -->",
                           "<script>window.__MEAL_INDEX__=" + index_js + ";</script>")
        # 비공개 집계 설정(GA4 측정 ID) — 일반 화면에는 아무것도 그리지 않는다
        ana = data.get("site", {}).get("analytics") or {}
        html = patch_block(html, "<!-- analytics:start -->", "<!-- analytics:end -->",
                           "<script>window.MEAL_ANALYTICS = %s;</script>"
                           % json.dumps({"ga4Id": ana.get("ga4Id", ""),
                                         "clarityId": ana.get("clarityId", "")}, ensure_ascii=False))
        open(idx_path, "w", encoding="utf-8").write(html)
        print("index.html 첫 화면 프리렌더·경량 인덱스 갱신:", len(html.encode("utf-8")), "bytes")

    total = sum(size for _, size in written)
    print("생성 %d개 파일 · %.2f MB" % (len(written), total / 1048576))
    print("  recipes/%d · goals/%d · ingredients/%d · situations/%d · equipment/%d · sitemap/robots"
          % (len(s.meals), len(data["goals"]), len(data["ingredients"]),
             len(data["situations"]), len(data["tools"])))


if __name__ == "__main__":
    main()
