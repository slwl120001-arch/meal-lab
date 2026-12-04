# -*- coding: utf-8 -*-
"""meal-lab v5 브라우저 전수 검증.

- 61개 정적 페이지(레시피 42·목적 2·재료 7·상황 4·도구 4·전체목록·메인)를 순회:
  상태코드 200, 콘솔 오류 0, 404 0, 깨진 이미지 0, 가로 넘침 0, JSON-LD 3종
- v4 회귀: 초성(ㄷㅂ)·동의어(계란)·오타(두보) 검색, 재료 OR/AND, 타이머·조리 모드·준비물,
  팩 환산, 주간 플래너·장보기 합산, 새로고침 복원, 개별 페이지 실동작
- v5:
  모바일 상세 필터 접힘/토글, PC 펼침, 랜덤 원버튼 추천(현재 목적 안에서),
  카드 배지 2개, 숟가락·종이컵 계량(1·3인분), 찜/해 먹었어요 저장·필터·복원,
  모바일 플로팅 퀵 바(식단·장보기·찜 수·이동), 레시피/장보기 공유,
  비공개 집계(빈 ID → 스크립트·요청·UI 0, 이벤트 기록만)
- 스크린샷: downloads/meal_lab_v5_mobile.png · meal_lab_v5_pc.png (+목록·상세·조리·다크)
실행: LD_LIBRARY_PATH=... FONTCONFIG_FILE=... python3 tools/verify_browser.py
"""
import functools
import http.server
import json
import os
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.dirname(ROOT)
DOWNLOADS = os.path.join(WS, "downloads")
BROWSER = os.path.join(WS, "browser")


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def data():
    with open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8") as fp:
        return json.load(fp)


def has_ing(m, names):
    return any(i["name"] in names for i in m["ingredients"])


CHOSUNG = list("ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ")


def chosung(s):
    out = ""
    for ch in s:
        c = ord(ch)
        if 0xAC00 <= c <= 0xD7A3:
            out += CHOSUNG[(c - 0xAC00) // 588]
        elif ch.isalnum():
            out += ch.lower()
    return out


def audit(page):
    try:
        return page.evaluate("""() => {
      const q = s => document.querySelector(s);
      const imgs = [...document.images];
      const cards = [...document.querySelectorAll('#cards .card')];
      return {
        title: document.title,
        cards: cards.length,
        names: cards.slice(0, 50).map(c => c.querySelector('.card__name')?.textContent.trim()),
        kcal: cards.slice(0, 50).map(c => c.querySelector('.card__meta b')?.textContent.trim()),
        imgs: imgs.length,
        broken: imgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.src.slice(-50)),
        detailOpen: !!q('#detail') && !q('#detail').hidden,
        detailName: q('#detail .dish__name')?.textContent.trim(),
        detailRecipe: q('#detail')?.dataset.recipe || '',
        acts: [...document.querySelectorAll('.dish__acts button')].map(b => b.textContent.trim()),
        favBtns: document.querySelectorAll('[data-fav]').length,
        favOn: document.querySelectorAll('[data-fav].is-on').length,
        cookedOn: document.querySelectorAll('[data-cooked].is-on').length,
        measures: [...document.querySelectorAll('.buy-row__measure')].map(e => e.textContent.trim()),
        cardTags: cards.length ? [...cards[0].querySelectorAll('.card__tags .tag')].length : 0,
        advHidden: !!q('#advPanel') && q('#advPanel').hidden,
        advPressed: q('#advToggle')?.getAttribute('aria-expanded'),
        advToggleVisible: !!q('#advToggle') && !q('#advToggle').hidden && getComputedStyle(q('#advToggle')).display !== 'none',
        quickVisible: !!q('#quickBar') && getComputedStyle(q('#quickBar')).display !== 'none',
        quick: (q('#quickBar')?.innerText || '').split(String.fromCharCode(10)).join(' ').trim(),
        qPlan: q('#qPlan')?.textContent.trim(),
        qShop: q('#qShop')?.textContent.trim(),
        qFav: q('#qFav')?.textContent.trim(),
        favOnlyPressed: q('#favOnly')?.getAttribute('aria-pressed'),
        randomHint: q('#randomHint')?.textContent.trim(),
        scrollY: Math.round(window.scrollY),
        statsText: /방문자|클릭 수|관리자|대시보드/.test(document.body.innerText),
        trackScript: !!document.querySelector('script[src*="googletagmanager"], script[src*="clarity.ms"]'),
        track: window.MealTrack ? window.MealTrack.state() : null,
        trackLog: window.MealTrack ? window.MealTrack.log().map(x => x.name) : [],
        detailSteps: document.querySelectorAll('#detail .steps li').length,
        detailStepImgs: document.querySelectorAll('#detail .steps li img').length,
        timers: document.querySelectorAll('.timer').length,
        kit: document.querySelectorAll('.kit input').length,
        allergy: document.querySelectorAll('.allergy__chip').length,
        rescue: document.querySelectorAll('.rescue li').length,
        caution: document.querySelectorAll('.caution li').length,
        cookBtn: document.querySelectorAll('[data-cook-open]').length,
        url: location.pathname + location.search,
        h1: q('h1')?.textContent.trim(),
        overflowX: document.documentElement.scrollWidth > window.innerWidth + 1,
        bodyBg: getComputedStyle(document.body).backgroundColor,
        planner: q('#planKcal')?.textContent.trim(),
        planScope: q('#planScope')?.textContent.trim(),
        shop: q('#shopCount')?.textContent.trim(),
        shopScope: q('#shopScope')?.textContent.trim(),
        shopRows: document.querySelectorAll('#shop .shop__row').length,
        shopLinks: document.querySelectorAll('#shop .mini').length,
        shopPacks: [...document.querySelectorAll('#shop .shop__pack')].map(e => e.textContent.trim()),
        tabs: [...document.querySelectorAll('#planTabs .plantab')].map(e => e.textContent.trim()),
        servings: q('#detail .stepper output')?.textContent.trim(),
        total: q('#detail .servings__total')?.textContent.trim(),
        summary: q('#resultsSub')?.textContent.trim(),
        errs: window.__errs || []
      };
    }""")
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("audit failed on %s: %s" % (page.url, exc)) from exc

def main():
    d = data()
    os.makedirs(DOWNLOADS, exist_ok=True)
    os.makedirs(BROWSER, exist_ok=True)
    httpd, port = serve()
    base = "http://127.0.0.1:%d/" % port
    print("serving", base)
    problems = []
    report = {"pages": 0, "index": {}, "screens": []}

    health = [m for m in d["meals"] if m["goalId"] == "health"]
    tofu = [m for m in health if has_ing(m, {"두부(부침용)", "순두부"})]
    eggs = [m for m in health if has_ing(m, {"달걀"})]
    soy_names = d["ingredients"][4]["matchNames"]
    egg_names = d["ingredients"][3]["matchNames"]
    soy = [m for m in health if has_ing(m, set(soy_names))]
    soy_egg_or = [m for m in health if has_ing(m, set(soy_names) | set(egg_names))]
    soy_egg_and = [m for m in health if has_ing(m, set(soy_names)) and has_ing(m, set(egg_names))]
    air = [m for m in health if "airfryer" in m["tools"]]
    pork = [m for m in health if has_ing(m, {"돼지고기 앞다리"})]

    pages = [""] + ["recipes/index.html"]
    pages += ["recipes/%s.html" % m["id"] for m in d["meals"]]
    pages += ["goals/%s.html" % g["id"] for g in d["goals"]]
    pages += ["ingredients/%s.html" % i["id"] for i in d["ingredients"]]
    pages += ["situations/%s.html" % s["id"] for s in d["situations"]]
    pages += ["equipment/%s.html" % t["id"] for t in d["tools"]]

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox", "--font-render-hinting=none"])

            # ── 1. 정적 페이지 전수
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1,
                                      color_scheme="light", locale="ko-KR")
            page = ctx.new_page()
            console, failed = [], []
            page.on("console", lambda m: console.append("%s: %s" % (m.type, m.text)) if m.type == "error" else None)
            page.on("pageerror", lambda e: console.append("pageerror: " + str(e)))
            page.on("response", lambda r: failed.append("%d %s" % (r.status, r.url)) if r.status >= 400 else None)
            page.on("requestfailed", lambda r: failed.append("FAILED " + r.url))

            for path in pages:
                console.clear()
                failed.clear()
                resp = page.goto(base + path, wait_until="load")
                page.evaluate("document.querySelectorAll('img[loading=\\'lazy\\']').forEach(i => { i.loading = 'eager'; })")
                page.wait_for_timeout(320)
                a = audit(page)
                report["pages"] += 1
                bad = []
                if not resp or resp.status != 200:
                    bad.append("status")
                if console:
                    bad.append("console:" + console[0][:60])
                if failed:
                    bad.append("http:" + failed[0][:60])
                if a["broken"]:
                    bad.append("broken:" + str(a["broken"][:2]))
                if a["overflowX"]:
                    bad.append("overflow")
                if not a["h1"]:
                    bad.append("no-h1")
                ld = page.evaluate("""() => [...document.querySelectorAll('script[type=\\"application/ld+json\\"]')]
                    .map(s => { try { return JSON.parse(s.textContent)['@type'] } catch(e) { return 'ERR' } })""")
                if "ERR" in ld:
                    bad.append("bad-jsonld")
                if path.startswith("recipes/") and path != "recipes/index.html":
                    if not {"Recipe", "FAQPage", "BreadcrumbList"} <= set(ld):
                        bad.append("ld:" + str(ld))
                    if a["timers"] < 1:
                        bad.append("no-timer")
                    if a["kit"] < 3:
                        bad.append("kit:" + str(a["kit"]))
                    if a["rescue"] < 1 or a["caution"] < 1:
                        bad.append("rescue/caution")
                    if a["cookBtn"] != 1:
                        bad.append("cook-btn")
                    # v5 정적 페이지
                    if len(a["acts"]) != 3:
                        bad.append("acts:%s" % a["acts"])
                    if a["favBtns"] < 1:
                        bad.append("no-fav-btn")
                    page_meal = [x for x in d["meals"] if "recipes/%s.html" % x["id"] == path][0]
                    conv = len([i for i in page_meal["ingredients"] if i.get("measure")])
                    if len(a["measures"]) != conv:
                        bad.append("measure:%d/%d" % (len(a["measures"]), conv))
                if a["trackScript"] or (a["track"] and a["track"]["active"]):
                    bad.append("track-active")
                if a["statsText"]:
                    bad.append("stats-ui")
                if not a["track"]:
                    bad.append("no-track-module")
                if path not in ("", "recipes/index.html") and not path.startswith("recipes/") and a["favBtns"] < 1:
                    bad.append("card-fav")
                if bad:
                    problems.append((path, bad))
                if path == "":
                    report["index"]["initial"] = a
                print("%-42s %s cards=%d imgs=%d timers=%d" % (path or "/", "OK" if not bad else "✗ " + str(bad),
                                                               a["cards"], a["imgs"], a["timers"]))
            ctx.close()

            # ── 2. 메인: 타이머·조리 모드·준비물
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                      color_scheme="light", locale="ko-KR")
            page = ctx.new_page()
            ierr = []
            page.on("console", lambda m: ierr.append("%s: %s" % (m.type, m.text)) if m.type == "error" else None)
            page.on("pageerror", lambda e: ierr.append("pageerror: " + str(e)))
            page.goto(base, wait_until="load")
            page.wait_for_selector("#cards .card")
            page.evaluate("localStorage.clear()")
            page.reload(wait_until="load")
            page.wait_for_selector("#cards .card")

            a = audit(page)
            if a["cards"] != len(health):
                problems.append(("default cards", a["cards"], len(health)))
            report["index"]["health"] = a["cards"]
            if a["tabs"] != ["오늘", "월", "화", "수", "목", "금", "토", "일"]:
                problems.append(("plan tabs", a["tabs"]))

            page.click('.fchip[data-goal="diet"]')
            page.wait_for_timeout(220)
            a = audit(page)
            if a["cards"] != len(d["meals"]) - len(health):
                problems.append(("diet cards", a["cards"]))
            page.click('.fchip[data-goal="health"]')
            page.wait_for_timeout(200)

            # 재료 다중 선택 OR / AND
            page.click('.fchip[data-ing="soy"]')
            page.wait_for_timeout(240)
            a = audit(page)
            if a["cards"] != len(soy):
                problems.append(("ingredient soy", a["cards"], len(soy)))
            page.click('.fchip[data-ing="egg"]')
            page.wait_for_timeout(240)
            a = audit(page)
            if a["cards"] != len(soy_egg_or):
                problems.append(("ingredient OR", a["cards"], len(soy_egg_or)))
            if page.is_hidden("#ingMode"):
                problems.append(("ingMode hidden", True))
            page.click('[data-ingmode="and"]')
            page.wait_for_timeout(240)
            a = audit(page)
            if a["cards"] != len(soy_egg_and):
                problems.append(("ingredient AND", a["cards"], len(soy_egg_and)))
            if not a["names"] or not all(n in [m["name"] for m in soy_egg_and] for n in a["names"]):
                problems.append(("AND names", a["names"]))
            report["index"]["multi"] = {"or": len(soy_egg_or), "and": len(soy_egg_and)}
            page.click('[data-ingmode="or"]')
            page.click('.fchip[data-ing="all"]')
            page.wait_for_timeout(200)

            # 검색: 직접·초성·동의어·오타·도구·없는말
            def search(q):
                page.fill("#q", q)
                page.wait_for_timeout(360)
                return audit(page)

            a = search("두부")
            if a["cards"] != len(tofu):
                problems.append(("search 두부", a["cards"], len(tofu)))
            a = search("ㄷㅂ")
            if a["cards"] != len(tofu):
                problems.append(("search chosung ㄷㅂ", a["cards"], len(tofu)))
            if not all(n in [m["name"] for m in tofu] for n in a["names"]):
                problems.append(("chosung names", a["names"]))
            a = search("계란")
            if a["cards"] != len(eggs):
                problems.append(("search synonym 계란", a["cards"], len(eggs)))
            a = search("두보")
            if a["cards"] != len(tofu):
                problems.append(("search typo 두보", a["cards"], len(tofu)))
            a = search("에어후라이")
            if a["cards"] != len(air):
                problems.append(("search synonym 에어후라이", a["cards"], len(air)))
            a = search("삼겹살")
            if a["cards"] != len(pork) or not all(n in [m["name"] for m in pork] for n in a["names"]):
                problems.append(("search synonym 삼겹살", a["cards"], len(pork), a["names"][:3]))
            a = search("불고기")
            if a["cards"] != 1 or a["names"][0] != "돼지고기 불고기":
                problems.append(("search 불고기", a["cards"], a["names"][:3]))
            a = search("없는요리명xyz")
            if a["cards"] != 0:
                problems.append(("empty state", a["cards"]))
            page.click("#emptyReset")
            page.wait_for_timeout(260)
            a = audit(page)
            if a["cards"] != len(health):
                problems.append(("reset", a["cards"], len(health)))
            report["index"]["search"] = {"tofu": len(tofu), "eggs": len(eggs)}

            # 정렬
            page.select_option("#sort", "kcal")
            page.wait_for_timeout(240)
            a = audit(page)
            vals = [int(x.replace(",", "").replace(" kcal", "")) for x in a["kcal"] if x]
            if vals != sorted(vals):
                problems.append(("sort kcal", vals[:5]))
            page.select_option("#sort", "default")
            page.wait_for_timeout(160)

            # 카드 → 상세 + v4 요소
            page.click("#cards .card__link")
            page.wait_for_timeout(450)
            a = audit(page)
            if not a["detailOpen"]:
                problems.append(("detail open", a["detailOpen"]))
            if not a["url"].startswith("/recipes/"):
                problems.append(("detail url", a["url"]))
            if a["detailSteps"] != 4 or a["detailStepImgs"] != 4:
                problems.append(("detail steps", a["detailSteps"], a["detailStepImgs"]))
            if a["timers"] < 1 or a["kit"] < 3 or a["allergy"] < 1:
                problems.append(("detail v4", a["timers"], a["kit"], a["allergy"]))
            if a["rescue"] < 1 or a["caution"] < 1:
                problems.append(("detail rescue/caution", a["rescue"], a["caution"]))
            detail_slug = a["url"].replace("/recipes/", "").replace(".html", "")
            meal = [m for m in d["meals"] if m["id"] == detail_slug][0]
            if a["timers"] != sum(1 for st in meal["steps"] if st["timer"]):
                problems.append(("timer count", a["timers"]))
            report["index"]["detail"] = {"slug": detail_slug, "name": a["detailName"],
                                          "timers": a["timers"], "kit": a["kit"]}

            # 단계 타이머: 시작 → 감소 → 일시정지 → 초기화
            clock0 = page.text_content("#detail .timer__clock").strip()
            page.click("#detail .timer__toggle")
            page.wait_for_timeout(1400)
            cls = page.get_attribute("#detail .timer", "class")
            clock1 = page.text_content("#detail .timer__clock").strip()
            if "is-running" not in cls or clock1 == clock0:
                problems.append(("timer run", cls, clock0, clock1))
            if page.text_content("#detail .stepper output").strip() != "1":
                problems.append(("timer vs servings", page.text_content("#detail .stepper output")))
            page.click("#detail .timer__toggle")
            page.wait_for_timeout(300)
            if "is-running" in page.get_attribute("#detail .timer", "class"):
                problems.append(("timer pause", True))
            page.click("#detail .timer__reset")
            page.wait_for_timeout(200)
            if page.text_content("#detail .timer__clock").strip() != clock0:
                problems.append(("timer reset", page.text_content("#detail .timer__clock"), clock0))
            report["index"]["timer"] = {"start": clock0, "after": clock1}

            # 준비물 체크 저장
            page.check("#detail .kit input")
            page.wait_for_timeout(200)
            if not page.is_checked("#detail .kit input"):
                problems.append(("kit check", True))

            # 조리 모드: 열기 → 다음 → Esc
            page.click("[data-cook-open]")
            page.wait_for_timeout(500)
            if page.query_selector_all(".cook").__len__() != 1:
                problems.append(("cook open", True))
            cook_text = page.text_content(".cook__text").strip()
            if cook_text != meal["steps"][0]["text"]:
                problems.append(("cook text", cook_text[:30]))
            if not page.text_content(".cook__wake").strip():
                problems.append(("cook wake note", True))
            page.click("[data-cook-next]")
            page.wait_for_timeout(250)
            if page.text_content(".cook__count").strip() != "2 / 4":
                problems.append(("cook next", page.text_content(".cook__count")))
            if page.text_content(".cook__text").strip() != meal["steps"][1]["text"]:
                problems.append(("cook step2", page.text_content(".cook__text")[:30]))
            if meal["steps"][1]["timer"]:
                if page.query_selector_all(".cook__timer .timer").__len__() != 1:
                    problems.append(("cook timer", page.eval_on_selector_all(".cook__timer .timer", "e => e.length")))
                page.click(".cook__timer .timer__toggle")
                page.wait_for_timeout(1200)
                if "is-running" not in (page.get_attribute(".cook__timer .timer", "class") or ""):
                    problems.append(("cook timer run", page.text_content(".cook__timer .timer__clock")))
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)
            if page.query_selector_all(".cook").__len__() != 0:
                problems.append(("cook esc", True))
            report["index"]["cook"] = True

            # 인분 3
            page.click("#detail [data-step='1']")
            page.click("#detail [data-step='1']")
            page.wait_for_timeout(300)
            a = audit(page)
            if a["servings"] != "3" or str(meal["nutrition"]["kcal"] * 3) not in (a["total"] or "").replace(",", ""):
                problems.append(("servings", a["servings"], a["total"], meal["nutrition"]["kcal"] * 3))

            # 팩 환산(재료 줄)
            pack_txt = page.eval_on_selector_all("#detail .buy-row__pack", "e => e.map(x => x.textContent.trim())")
            if not pack_txt:
                problems.append(("buy pack note", pack_txt))
            else:
                report["index"]["pack"] = pack_txt[0]

            # 플래너: 주간 탭 → 수요일 저녁 담기 → 장보기 합산
            page.click('[data-day="tue"]')
            page.wait_for_timeout(250)
            a = audit(page)
            if "화요일" not in (a["planScope"] or ""):
                problems.append(("week scope", a["planScope"]))
            page.click("#detail [data-slot='dinner']")
            page.wait_for_timeout(350)
            a = audit(page)
            if a["planner"] in (None, "", "0 kcal"):
                problems.append(("planner", a["planner"]))
            if "이번 주 7일" not in (a["shopScope"] or ""):
                problems.append(("shop scope", a["shopScope"]))
            if a["shopRows"] < 1 or a["shopLinks"] != a["shopRows"] * 2:
                problems.append(("shop rows/links", a["shopRows"], a["shopLinks"]))
            if not a["shopPacks"]:
                problems.append(("shop pack note", a["shopPacks"]))
            report["index"]["planner"] = (a["planner"], a["shop"], a["shopPacks"][:2])

            # 새로고침: 주간 탭·담은 식단·준비물 체크 유지
            page.goto(base, wait_until="load")
            page.wait_for_selector("#cards .card")
            page.reload(wait_until="load")
            page.wait_for_selector("#cards .card")
            page.wait_for_timeout(300)
            a = audit(page)
            if "화요일" not in (a["planScope"] or "") or a["planner"] in (None, "", "0 kcal"):
                problems.append(("persist week", a["planScope"], a["planner"]))
            if a["shopRows"] < 1:
                problems.append(("persist shopping", a["shopRows"]))

            # ?dish 로 다시 열어 준비물 체크 복원
            page.goto(base + "?dish=" + detail_slug, wait_until="load")
            page.wait_for_selector("#detail .dish__name")
            page.wait_for_timeout(400)
            if not page.is_checked("#detail .kit input"):
                problems.append(("kit restore", True))

            page.goto(base, wait_until="load")
            page.wait_for_selector("#cards .card")
            page.click("#cards .card__link")
            page.wait_for_timeout(400)
            page.go_back()
            page.wait_for_timeout(450)
            a = audit(page)
            if a["detailOpen"] or a["url"] not in ("/", ""):
                problems.append(("back close", a["detailOpen"], a["url"]))

            if ierr:
                problems.append(("index console", ierr[:3]))
            ctx.close()

            # ── 2b. v5 — 필터 접기·랜덤·계량·찜·퀵 바·공유·비공개 집계
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                      color_scheme="light", locale="ko-KR")
            page = ctx.new_page()
            v5err = []
            page.on("console", lambda m: v5err.append("%s: %s" % (m.type, m.text)) if m.type == "error" else None)
            page.on("pageerror", lambda e: v5err.append("pageerror: " + str(e)))
            page.add_init_script(
                "window.__shares = [];"
                "Object.defineProperty(navigator, 'share', {configurable: true,"
                " value: function (d) { window.__shares.push(d); return Promise.resolve({}); }});")
            page.goto(base, wait_until="load")
            page.wait_for_selector("#cards .card")
            page.evaluate("localStorage.clear()")
            page.reload(wait_until="load")
            page.wait_for_selector("#cards .card")
            page.wait_for_timeout(260)

            a = audit(page)
            if not a["advHidden"]:
                problems.append(("v5 adv default open", a["advHidden"]))
            if not a["advToggleVisible"] or a["advPressed"] != "false":
                problems.append(("v5 adv toggle", a["advToggleVisible"], a["advPressed"]))
            if a["cardTags"] > 2:
                problems.append(("v5 card tags", a["cardTags"]))
            if not a["quickVisible"]:
                problems.append(("v5 quickbar hidden", a["quickVisible"]))
            if a["qPlan"] != "0" or a["qFav"] != "0":
                problems.append(("v5 quick counts", a["quick"]))
            if a["randomHint"] != "건강식 21종 안에서 무작위":
                problems.append(("v5 random hint", a["randomHint"]))

            page.click("#advToggle")
            page.wait_for_timeout(240)
            b = audit(page)
            if b["advHidden"] or b["advPressed"] != "true":
                problems.append(("v5 adv expand", b["advHidden"], b["advPressed"]))
            if page.is_hidden("[data-sit='high-protein']"):
                problems.append(("v5 adv chips hidden", True))
            page.click("#advToggle")
            page.wait_for_timeout(200)
            if not audit(page)["advHidden"]:
                problems.append(("v5 adv collapse", True))
            report["v5"] = {"adv": "접힘→펼침→접힘", "cardTags": a["cardTags"], "quick": a["quick"]}

            # 랜덤 원버튼: 지금 목적(건강식) 안에서 상세가 바로 열린다 (연속 3회 중 최소 2종)
            names = []
            for _ in range(3):
                page.click("#randomPick")
                page.wait_for_timeout(520)
                r = audit(page)
                if not r["detailOpen"] or not r["detailRecipe"]:
                    problems.append(("v5 random open", r["detailOpen"], r["detailRecipe"]))
                    break
                m = [x for x in d["meals"] if x["id"] == r["detailRecipe"]][0]
                if m["goalId"] != "health":
                    problems.append(("v5 random goal", m["goalId"]))
                names.append(m["name"])
                page.go_back()
                page.wait_for_timeout(380)
            if len(set(names)) < 2:
                problems.append(("v5 random repeat", names))
            report["v5"]["random"] = names

            # 술가락·종이컵 계량: 1인분 5ml → (1작은술), 3인분 15ml·15g → (1큰술)
            page.goto(base + "?dish=chicken-broccoli-stirfry", wait_until="load")
            page.wait_for_selector("#detail .dish__name")
            page.wait_for_timeout(350)
            meal = [x for x in d["meals"] if x["id"] == "chicken-broccoli-stirfry"][0]
            exp = {i["name"]: i for i in meal["ingredients"]}

            def buy_rows():
                return page.evaluate("""() => [...document.querySelectorAll('#detail .buy-row')].map(r => ({
                    name: r.querySelector('.buy-row__name').textContent.trim(),
                    amt: r.querySelector('.buy-row__amt').textContent.trim(),
                    measure: (r.querySelector('.buy-row__measure') || {}).textContent?.trim() || ''}))""")

            def amount_of(rows, name):
                for r0 in rows:
                    if r0["name"] == name:
                        return r0["amt"]
                return ""

            def measure_of(rows, name):
                for r0 in rows:
                    if r0["name"] == name:
                        return r0["measure"]
                return ""

            rows1 = buy_rows()
            bad_measure = []
            for it in meal["ingredients"]:
                if it["measure"]:
                    if measure_of(rows1, it["name"]) != "(" + it["measure"] + ")":
                        bad_measure.append((it["name"], measure_of(rows1, it["name"]), it["measure"]))
                elif measure_of(rows1, it["name"]):
                    bad_measure.append((it["name"], measure_of(rows1, it["name"]), None))
            if bad_measure:
                problems.append(("v5 measure 1인분", bad_measure[:4]))
            if "(1작은술)" not in amount_of(rows1, "간장"):
                problems.append(("v5 measure 5ml", amount_of(rows1, "간장")))

            page.click("#detail [data-step='1']")
            page.click("#detail [data-step='1']")
            page.wait_for_timeout(320)
            rows3 = buy_rows()
            if "(1큰술)" not in amount_of(rows3, "간장"):
                problems.append(("v5 measure 15ml", amount_of(rows3, "간장")))
            if "(1큰술)" not in amount_of(rows3, "다진 마늘"):
                problems.append(("v5 measure 15g", amount_of(rows3, "다진 마늘")))
            report["v5"]["measure"] = {"1": amount_of(rows1, "간장"), "3": amount_of(rows3, "간장")}

            # 찜 · 해 먹었어요 (앱↔정적 페이지 저장 공유)
            page.click("#detail [data-fav]")
            page.wait_for_timeout(260)
            a = audit(page)
            if a["favOn"] < 1 or a["qFav"] != "1":
                problems.append(("v5 fav toggle", a["favOn"], a["qFav"]))
            page.click("#detail [data-cooked]")
            page.wait_for_timeout(260)
            a = audit(page)
            if a["cookedOn"] < 1:
                problems.append(("v5 cooked toggle", a["cookedOn"]))
            page.goto(base + "recipes/chicken-broccoli-stirfry.html", wait_until="load")
            page.wait_for_selector(".recipe__name")
            page.wait_for_timeout(350)
            st = page.evaluate("""() => ({fav: document.querySelectorAll('[data-fav].is-on').length,
                                           cooked: document.querySelectorAll('[data-cooked].is-on').length,
                                           label: document.querySelector('[data-fav-label]')?.textContent.trim()})""")
            if st["fav"] < 1 or st["cooked"] < 1:
                problems.append(("v5 fav persist static", st))
            if st["label"] != "찜함":
                problems.append(("v5 fav label", st["label"]))
            report["v5"]["fav"] = st

            # 찜한 요리만 보기 + 퀵 바 수·이동
            page.goto(base, wait_until="load")
            page.wait_for_selector("#cards .card")
            page.wait_for_timeout(300)
            a = audit(page)
            if a["qFav"] != "1":
                problems.append(("v5 qf fav count", a["qFav"]))
            page.click("#favOnly")
            page.wait_for_timeout(300)
            a = audit(page)
            if a["favOnlyPressed"] != "true" or a["cards"] != 1 or (a["names"] or [""])[0] != "닭가슴살 볶음":
                problems.append(("v5 fav filter", a["favOnlyPressed"], a["cards"], a["names"][:2]))
            page.click("#favOnly")
            page.wait_for_timeout(250)
            if audit(page)["cards"] != len(health):
                problems.append(("v5 fav filter off", audit(page)["cards"]))

            page.evaluate("window.scrollTo(0, 0)")
            page.click("[data-jump='shopping']")
            page.wait_for_timeout(950)
            top = page.evaluate("Math.round(document.getElementById('shoppingPanel').getBoundingClientRect().top)")
            if abs(top) > 130:
                problems.append(("v5 jump shopping", top))
            page.evaluate("window.scrollTo(0, 0)")
            page.click("[data-jump='planner']")
            page.wait_for_timeout(950)
            top = page.evaluate("Math.round(document.getElementById('plannerPanel').getBoundingClientRect().top)")
            if abs(top) > 130:
                problems.append(("v5 jump planner", top))
            page.click("[data-jump='fav']")
            page.wait_for_timeout(700)
            a = audit(page)
            if a["favOnlyPressed"] != "true" or a["cards"] != 1:
                problems.append(("v5 jump fav", a["favOnlyPressed"], a["cards"]))
            report["v5"]["jump"] = {"shopping": True, "planner": True, "fav": a["cards"]}
            page.click("#favOnly")
            page.wait_for_timeout(200)

            # 공유: Web Share 로 레시피 URL 이 넘어간다
            page.goto(base + "?dish=chicken-broccoli-stirfry", wait_until="load")
            page.wait_for_selector("#detail .dish__name")
            page.click("#detail [data-share]")
            page.wait_for_timeout(320)
            shares = page.evaluate("window.__shares")
            if not shares or "recipes/chicken-broccoli-stirfry.html" not in (shares[-1].get("url") or ""):
                problems.append(("v5 share payload", shares))
            else:
                report["v5"]["share"] = shares[-1].get("url")

            # 비공개 집계: 이벤트는 메모리에만, 외부 스크립트·통계 UI는 0
            page.evaluate("document.addEventListener('click', function (e) { var l = e.target.closest && e.target.closest('[data-aff]'); if (l) e.preventDefault(); }, true)")
            page.click("#detail [data-aff='coupang']")
            page.wait_for_timeout(220)
            page.click("#detail [data-slot='lunch']")
            page.wait_for_timeout(260)
            page.click("[data-cook-open]")
            page.wait_for_timeout(380)
            page.keyboard.press("Escape")
            page.wait_for_timeout(260)
            evs = page.evaluate("window.MealTrack.log()")
            evnames = [e["name"] for e in evs]
            for ev in ["page_view", "view_recipe", "affiliate_click", "add_planner", "start_cook_mode"]:
                if ev not in evnames:
                    problems.append(("v5 track " + ev, evnames[-6:]))
            aff = [e for e in evs if e["name"] == "affiliate_click"]
            if aff:
                p = aff[-1]["params"]
                if p.get("platform") != "coupang" or p.get("recipe_id") != "chicken-broccoli-stirfry" or not p.get("item_name"):
                    problems.append(("v5 track affiliate params", p))
                else:
                    report["v5"]["affiliate"] = p
            track = page.evaluate("window.MealTrack.state()")
            if track.get("active") or track.get("ga4Id") != "":
                problems.append(("v5 track active", track))
            gone = page.evaluate("() => !!document.querySelector('script[src*=\"googletagmanager\"], script[src*=\"clarity.ms\"]')")
            if gone:
                problems.append(("v5 track script", gone))
            statstext = page.evaluate("() => /방문자|클릭 수|관리자|대시보드|조회수/.test(document.body.innerText)")
            if statstext:
                problems.append(("v5 stats ui", statstext))

            page.goto(base, wait_until="load")
            page.wait_for_selector("#cards .card")
            page.fill("#q", "두부")
            page.wait_for_timeout(520)
            evs = page.evaluate("window.MealTrack.log()")
            sev = [e for e in evs if e["name"] == "search"]
            if not sev or sev[-1]["params"].get("search_term") != "두부":
                problems.append(("v5 track search", sev[-2:]))
            else:
                report["v5"]["search"] = sev[-1]["params"]

            if v5err:
                problems.append(("v5 console", v5err[:3]))

            # GA4·Clarity ID를 넣으면 자동으로 켜지고, 이벤트가 dataLayer로 간다 (네트워크는 막고 확인)
            page.route("**/googletagmanager.com/**", lambda route: route.abort())
            page.route("**/clarity.ms/**", lambda route: route.abort())
            page.evaluate("window.MealTrack.configure({ga4Id: 'G-TEST1234', clarityId: 'testclarity'})")
            page.wait_for_timeout(500)
            st = page.evaluate("window.MealTrack.state()")
            if not st.get("active") or st.get("ga4Id") != "G-TEST1234":
                problems.append(("v5 track activate", st))
            dl = page.evaluate("(window.dataLayer || []).map(a => a[0])")
            if "js" not in dl or "config" not in dl:
                problems.append(("v5 track datalayer", dl))
            injected = page.evaluate("() => ({ga: !!document.querySelector('script[src*=\"googletagmanager\"]'), cl: !!document.querySelector('script[src*=\"clarity.ms\"]'), gtag: typeof window.gtag})")
            if not injected["ga"] or not injected["cl"] or injected["gtag"] != "function":
                problems.append(("v5 track inject", injected))
            else:
                report["v5"]["track"] = {"active": st["active"], "datalayer": dl[:4], "injected": injected}

            ctx.close()

            # ── 2c. PC: 상세 필터는 펼침, 퀵 바는 숨김
            pctx = browser.new_context(viewport={"width": 1280, "height": 1100}, device_scale_factor=1,
                                       color_scheme="light", locale="ko-KR")
            pp = pctx.new_page()
            pp.goto(base, wait_until="load")
            pp.wait_for_selector("#cards .card")
            pp.wait_for_timeout(320)
            pa = audit(pp)
            if pa["advHidden"]:
                problems.append(("pc adv collapsed", True))
            if pa["advToggleVisible"]:
                problems.append(("pc adv toggle visible", True))
            if pa["quickVisible"]:
                problems.append(("pc quickbar visible", True))
            report["v5"]["pc"] = {"advHidden": pa["advHidden"], "quick": pa["quickVisible"]}
            pctx.close()

            # ── 3. 개별 레시피 페이지(정적) 실동작
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                      color_scheme="light", locale="ko-KR")
            page = ctx.new_page()
            serr = []
            page.on("console", lambda m: serr.append("%s: %s" % (m.type, m.text)) if m.type == "error" else None)
            page.on("pageerror", lambda e: serr.append("pageerror: " + str(e)))
            page.goto(base + "recipes/tofu-braised.html", wait_until="load")
            page.wait_for_selector(".recipe__name")
            page.wait_for_timeout(300)
            if page.query_selector_all(".timer").__len__() < 1:
                problems.append(("static timer", 0))
            page.click(".timer__toggle")
            page.wait_for_timeout(1300)
            st_clock = page.text_content(".timer__clock").strip()
            if "is-running" not in page.get_attribute(".timer", "class") or st_clock.startswith("3:00"):
                problems.append(("static timer run", st_clock))
            page.click(".timer__reset")
            page.click("[data-cook-open]")
            page.wait_for_timeout(400)
            if page.query_selector_all(".cook").__len__() != 1:
                problems.append(("static cook", True))
            page.click("[data-cook-next]")
            page.wait_for_timeout(200)
            if page.text_content(".cook__count").strip() != "2 / 4":
                problems.append(("static cook next", page.text_content(".cook__count")))
            page.click("[data-cook-close]")
            page.wait_for_timeout(250)
            page.check(".kit input")
            page.wait_for_timeout(150)
            page.reload(wait_until="load")
            page.wait_for_timeout(350)
            if not page.is_checked(".kit input"):
                problems.append(("static kit persist", True))
            if "영양 계산: 국가표준식품성분표" not in page.text_content(".nutri__src"):
                problems.append(("static nutri line", page.text_content(".nutri__src")))
            # 정적 페이지 제휴 클릭도 같은 집계 규칙으로 기록된다
            page.evaluate("document.addEventListener('click', function (e) { var l = e.target.closest && e.target.closest('[data-aff]'); if (l) e.preventDefault(); }, true)")
            page.click(".buy-row [data-aff='connect']")
            page.wait_for_timeout(200)
            sev = page.evaluate("window.MealTrack.log()")
            saff = [e for e in sev if e["name"] == "affiliate_click"]
            if not saff or saff[-1]["params"].get("recipe_id") != "tofu-braised" or saff[-1]["params"].get("platform") != "connect":
                problems.append(("static affiliate track", saff[-2:]))
            else:
                report["static_affiliate"] = saff[-1]["params"]
            if serr:
                problems.append(("static console", serr[:3]))
            ctx.close()

            # ── 3b. preview.html (서버 없이 file://)
            pv = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1,
                                     color_scheme="light", locale="ko-KR")
            pg = pv.new_page()
            perr = []
            pg.on("console", lambda m: perr.append("%s: %s" % (m.type, m.text)) if m.type == "error" else None)
            pg.on("pageerror", lambda e: perr.append("pageerror: " + str(e)))
            pg.goto("file://" + os.path.join(ROOT, "preview.html"), wait_until="load")
            pg.wait_for_selector("#cards .card")
            pg.wait_for_timeout(450)
            pa = audit(pg)
            if pa["cards"] != len(health):
                problems.append(("preview cards", pa["cards"], len(health)))
            if not pa["advHidden"] or not pa["quickVisible"]:
                problems.append(("preview adv/quick", pa["advHidden"], pa["quickVisible"]))
            pg.click("#randomPick")
            pg.wait_for_timeout(600)
            pa = audit(pg)
            if not pa["detailOpen"]:
                problems.append(("preview random", pa["detailOpen"]))
            if not pg.query_selector("#detail .buy-row__measure"):
                problems.append(("preview measure", True))
            pg.click("#detail [data-fav]")
            pg.wait_for_timeout(250)
            if not pg.evaluate("() => document.querySelectorAll('#detail [data-fav].is-on').length"):
                problems.append(("preview fav", True))
            if perr:
                problems.append(("preview console", perr[:3]))
            report["preview"] = {"cards": pa["cards"], "detail": pa["detailName"]}
            pv.close()

            # ── 4. 스크린샷
            shots = [
                ("mobile", "light", 390, 844, 2, "meal_lab_v5_mobile.png", "top"),
                ("pc", "light", 1280, 1100, 1, "meal_lab_v5_pc.png", "top"),
                ("mobile_list", "light", 390, 844, 2, "meal_lab_v5_list_mobile.png", "list"),
                ("mobile_dark", "dark", 390, 844, 2, "meal_lab_v5_mobile_dark.png", "list"),
                ("pc_dark", "dark", 1280, 1100, 1, "meal_lab_v5_pc_dark.png", "top"),
                ("detail_mobile", "light", 390, 844, 2, "meal_lab_v5_detail_mobile.png", "detail"),
                ("cook_mobile", "light", 390, 844, 2, "meal_lab_v5_cook_mode.png", "cook"),
                ("recipe_pc", "light", 1280, 900, 1, "meal_lab_v5_recipe_pc.png", "recipe"),
                ("realphoto_mobile", "light", 390, 844, 2, "meal_lab_v5_realphoto_mobile.png", "list"),
                ("realphoto_pc", "light", 1280, 1100, 1, "meal_lab_v5_realphoto_pc.png", "list"),
            ]
            for name, scheme, w, h, scale, fname, view in shots:
                c = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale,
                                        color_scheme=scheme, locale="ko-KR")
                pg = c.new_page()
                if view == "detail":
                    pg.goto(base + "?dish=chicken-seaweed-soup", wait_until="load")
                    pg.wait_for_selector("#detail .dish__name")
                    pg.wait_for_timeout(500)
                elif view == "cook":
                    pg.goto(base + "?dish=chicken-seaweed-soup", wait_until="load")
                    pg.wait_for_selector("#detail .dish__name")
                    pg.click("[data-cook-open]")
                    pg.wait_for_timeout(500)
                elif view == "recipe":
                    pg.goto(base + "recipes/tofu-braised.html", wait_until="load")
                    pg.wait_for_selector(".recipe__name")
                    pg.wait_for_timeout(500)
                else:
                    pg.goto(base, wait_until="load")
                    pg.wait_for_selector("#cards .card")
                    pg.wait_for_timeout(600)
                    if view == "list":
                        pg.evaluate("document.getElementById('result').scrollIntoView({block:'start'}); window.scrollBy(0,-70)")
                        pg.wait_for_timeout(400)
                out = os.path.join(DOWNLOADS, fname)
                pg.screenshot(path=out)
                a = audit(pg)
                report["screens"].append({"file": out, "name": name, "bg": a["bodyBg"],
                                          "broken": a["broken"], "overflow": a["overflowX"]})
                print("shot", fname, a["bodyBg"], "broken", len(a["broken"]))
                if view in ("list", "top"):
                    pg.screenshot(path=os.path.join(BROWSER, "full_" + fname), full_page=True)
                c.close()
            browser.close()
    finally:
        httpd.shutdown()

    print("\n" + "=" * 60)
    print("pages", report["pages"], "| problems", len(problems))
    for pr in problems:
        print("  ✗", pr)
    json.dump(report, open(os.path.join(BROWSER, "verify_v5.json"), "w"), ensure_ascii=False, indent=1)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
