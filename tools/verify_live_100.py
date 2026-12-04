# -*- coding: utf-8 -*-
"""v7 라이브 검증: 100종 사이트 — 카운트·신규 레시피 상세·404/콘솔오류·스크린샷."""
import json
import os
import sys
import xml.etree.ElementTree as ET

import urllib.request

from playwright.sync_api import sync_playwright

BASE = "https://slwl120001-arch.github.io/meal-lab/"
DL = "/workspace/downloads"
OUT = {}


def audit(pg):
    return pg.evaluate("""() => {
      const imgs = [...document.images];
      const broken = imgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.currentSrc || i.src);
      return {broken, cards: document.querySelectorAll('#cards .card').length,
              resultText: (document.getElementById('resultText')||{}).textContent || ''};
    }""")


def main():
    os.makedirs(DL, exist_ok=True)
    sm = urllib.request.urlopen(BASE + "sitemap.xml", timeout=30).read()
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [e.text for e in ET.fromstring(sm).findall("s:url/s:loc", ns)]
    print("sitemap", len(urls))

    problems = []
    counts = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # ── 1. 홈 (PC / 모바일) + 카운트
        for label, w, h, scale in [("pc", 1280, 1000, 1), ("mobile", 390, 844, 2)]:
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale,
                                      locale="ko-KR", color_scheme="light")
            pg = ctx.new_page()
            errs = []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(BASE, wait_until="load")
            pg.wait_for_selector("#cards .card", timeout=20000)
            pg.wait_for_timeout(800)
            a1 = audit(pg)
            body = pg.evaluate("() => document.body.innerText")
            counts[label] = {"cards": a1["cards"], "resultText": a1["resultText"].strip()[:80],
                             "consoleErrors": errs[:5], "broken": a1["broken"]}
            health = body.count("건강식")
            counts[label]["health_label_hits"] = health
            pg.screenshot(path=os.path.join(DL, "meal_lab_100_live_%s.png" % label))
            print("shot", label, a1["cards"], a1["resultText"].strip()[:40], "err", len(errs), "broken", len(a1["broken"]))
            # 목적별 카운트: 칩 클릭 후 결과 문구
            for gid, gl in [("health", "건강식"), ("diet", "다이어트식")]:
                pg.click("#goalChips [data-goal='%s']" % gid)
                pg.wait_for_timeout(500)
                txt = pg.evaluate("() => (document.getElementById('resultText')||{}).textContent||''")
                n = pg.evaluate("() => document.querySelectorAll('#cards .card').length")
                counts[label][gid] = {"cards": n, "text": txt.strip()[:60]}
                print("  ", gl, n, txt.strip()[:40])
            if errs:
                problems.append("%s 콘솔오류: %s" % (label, errs[:3]))
            if a1["broken"]:
                problems.append("%s 이미지 깨짐: %s" % (label, a1["broken"][:3]))
            ctx.close()

        # ── 2. 신규 레시피 상세 (유튜브·쿠팡·이미지)
        detail = {}
        for slug in ["chicken-curry", "tofu-yubu-riceball", "mackerel-grill"]:
            ctx = browser.new_context(viewport={"width": 1280, "height": 1000}, locale="ko-KR")
            pg = ctx.new_page()
            errs = []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append(str(e)))
            r = pg.goto(BASE + "recipes/%s.html" % slug, wait_until="load")
            pg.wait_for_timeout(600)
            d = pg.evaluate("""() => {
              const img = document.querySelector('.dish__img, .recipe img');
              const yt = document.querySelector('a[href*="watch?v="]');
              const cps = [...document.querySelectorAll('a[data-aff]')];
              const cp2 = cps.filter(a => (a.getAttribute('href')||'').includes('lptag=AF4983873'));
              const mk = document.querySelector('.mealkit a, .buy-row__pack');
              return {status: document.readyState,
                      img: img ? {src: img.getAttribute('src'), w: img.naturalWidth} : null,
                      yt: yt ? {href: yt.getAttribute('href'), text: yt.innerText.slice(0,60)} : null,
                      affTotal: cps.length, coupang: cp2.length,
                      coupangSample: cp2.slice(0,2).map(a => a.getAttribute('href'))};
            }""")
            detail[slug] = {"http": r.status if r else None, "consoleErrors": errs[:5], **d}
            print("detail", slug, d["img"]["w"], "yt", bool(d["yt"]), "coupang", d["coupang"], "/", d["affTotal"], "err", len(errs))
            if slug == "chicken-curry":
                pg.screenshot(path=os.path.join(DL, "meal_lab_100_live_recipe_pc.png"), full_page=False)
            if errs:
                problems.append("%s 콘솔오류 %s" % (slug, errs[:2]))
            if not d["yt"]:
                problems.append("%s 유튜브 카드 없음" % slug)
            if d["coupang"] < 2:
                problems.append("%s 쿠팡 링크 부족 %s" % (slug, d["coupang"]))
            ctx.close()

        # ── 3. sitemap 전수 200/콘솔오류 확인
        ctx = browser.new_context(viewport={"width": 1280, "height": 900}, locale="ko-KR")
        pg = ctx.new_page()
        bad = []
        errs_all = []
        pg.on("console", lambda m: errs_all.append((pg.url, m.text)) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs_all.append((pg.url, str(e))))
        for u in urls:
            resp = pg.goto(u, wait_until="load")
            if not resp or resp.status >= 400:
                bad.append((u, resp.status if resp else None))
        print("crawl", len(urls), "bad", bad[:5], "console", len(errs_all))
        if bad:
            problems.append("404 %s" % bad[:5])
        if errs_all:
            problems.append("콘솔오류 %s" % errs_all[:3])
        ctx.close()
        browser.close()

    OUT.update({"counts": counts, "detail": detail, "sitemap": len(urls),
                "problems": problems})
    json.dump(OUT, open("/workspace/meal-lab/work/verify_live_100.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("problems", len(problems))
    for p in problems:
        print(" ✗", p)


if __name__ == "__main__":
    main()
