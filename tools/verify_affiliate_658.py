# -*- coding: utf-8 -*-
"""라이브 검증: 재료 658행 쿠팡 버튼에 로켓배송·낮은가격순·파트너스 태그가 붙었는지.

1) HTTP(GET)로 정적 페이지 표본을 받아 coupang 버튼 href를 전수 검사한다.
2) Playwright로 메인 앱(js/app.js 경로)을 열어 모달 장보기 줄 링크도 같은지 확인한다.
"""
import json
import re
import sys
import urllib.request

BASE = "https://slwl120001-arch.github.io/meal-lab/"
NEED = ("sorter=salePriceAsc", "filterType=rocket_wow", "lptag=AF4983873")
SAMPLES = [
    "recipes/chicken-airfryer.html",
    "recipes/tuna-bibimbap.html",
    "recipes/mushroom-salad.html",
    "ingredients/chicken.html",
    "ingredients/veg.html",
    "index.html",
]
UA = {"User-Agent": "Mozilla/5.0 (compatible; meal-lab verify)"}


def fetch(path):
    req = urllib.request.Request(BASE + path, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "replace")


def hrefs(html):
    return [h.replace("&amp;", "&") for h in re.findall(r'href="(https://www\.coupang\.com[^"]*)"', html)]


def main():
    report = {"pages": {}, "problems": []}
    print("1) 정적 페이지 HTTP 검사")
    for p in SAMPLES:
        try:
            st, html = fetch(p)
        except Exception as e:                                  # noqa: BLE001
            report["problems"].append("%s 요청 실패 %s" % (p, e))
            print("  ✗", p, e)
            continue
        hs = hrefs(html)
        bad = [h for h in hs if not all(n in h for n in NEED)]
        pending = html.count('class="brandbtn brandbtn--coupang is-pending"')
        report["pages"][p] = {"status": st, "coupangButtons": len(hs),
                              "lackingParams": len(bad), "coupangPending": pending,
                              "sample": hs[0] if hs else None}
        print("  %-34s %s · 쿠팡 버튼 %3d · 파라미터 누락 %d · 대기톤 %d"
              % (p, st, len(hs), len(bad), pending))
        if bad:
            report["problems"].append("%s 파라미터 누락 %d건 예: %s" % (p, len(bad), bad[0]))
        if pending:
            report["problems"].append("%s 쿠팡 버튼이 아직 '연결 대기' 톤 %d개" % (p, pending))

    print("2) 메인 앱(js/app.js) 모달 검사")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 1280, "height": 1000}, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE, wait_until="load")
        pg.wait_for_selector("#cards .card", timeout=20000)
        card = pg.query_selector("#cards .card")
        card.click()
        pg.wait_for_timeout(1200)
        d = pg.evaluate("""() => {
          const a = [...document.querySelectorAll('.buy-row a[data-aff="coupang"]')];
          const need = ['sorter=salePriceAsc','filterType=rocket_wow','lptag=AF4983873'];
          return {
            total: a.length,
            lacking: a.filter(x => !need.every(n => (x.getAttribute('href')||'').includes(n)))
                      .map(x => x.getAttribute('href')),
            pending: a.filter(x => x.className.includes('is-pending')).length,
            sponsored: a.filter(x => (x.getAttribute('rel')||'').includes('sponsored')).length,
            sample: a.length ? a[0].getAttribute('href') : null,
          };
        }""")
        pg.screenshot(path="/workspace/downloads/meal_lab_affiliate_modal.png")
        report["modal"] = {"consoleErrors": errs[:5], **d}
        print("  모달 쿠팡 버튼 %d · 누락 %d · 대기톤 %d · sponsored %d · 콘솔오류 %d"
              % (d["total"], len(d["lacking"]), d["pending"], d["sponsored"], len(errs)))
        if d["lacking"] or d["pending"] or errs:
            report["problems"].append("모달 문제 누락 %d · 대기톤 %d · 콘솔 %s"
                                      % (len(d["lacking"]), d["pending"], errs[:2]))
        if d["total"] < 5:
            report["problems"].append("모달 쿠팡 버튼이 %d개뿐" % d["total"])
        ctx.close()
        b.close()

    json.dump(report, open("/workspace/meal-lab/work/verify_affiliate_658.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("problems", len(report["problems"]))
    for p in report["problems"]:
        print(" ✗", p)
    sys.exit(1 if report["problems"] else 0)


if __name__ == "__main__":
    main()
