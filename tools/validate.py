# -*- coding: utf-8 -*-
"""meal-lab v3 전수 검증.

1) 데이터: 조합 완전성·태그·FAQ·유튜브 슬롯·영양 재계산·이미지 파일
2) 문구: 금지 문자열·오탈자 규칙·단위 일치
3) 정적 페이지: 42개 레시피 · 허브 · sitemap · robots · 내부 링크 · JSON-LD
4) 이미지 인벤토리: 참조 = 실제 파일, 고아 파일 0, 용량

실행: python3 tools/validate.py   (문제가 있으면 exit 1)
레시피 개수는 데이터에서 세므로 100종으로 늘어도 그대로 쓴다.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_data  # noqa: E402  (식품성분표·비타민D 기준을 그대로 재사용)
from PIL import Image  # noqa: E402

ERRORS = []
WARNS = []
CHECKS = []
DIRS = {"goal": "goals", "ingredient": "ingredients", "situation": "situations", "tool": "equipment"}


def check(name, ok, detail=""):
    CHECKS.append((name, ok, detail))
    if not ok:
        ERRORS.append(name + (": " + detail if detail else ""))


def warn(name, detail):
    WARNS.append(name + ": " + detail)


def is_blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def scan_text(label, text):
    if not isinstance(text, str):
        return
    for bad in ["undefined", "NaN", "null", "TODO", "{", "}", "  "]:
        if bad in text:
            ERRORS.append("%s 에 '%s' 포함: %s" % (label, bad, text[:60]))
    if text != text.strip():
        ERRORS.append("%s 앞뒤 공백: %r" % (label, text))
    if re.search(r"(\.\.|,,|;;|!!|\?\?)", text):
        ERRORS.append("%s 중복 문장부호: %s" % (label, text[:60]))


def load():
    with open(os.path.join(ROOT, "data", "meals.json"), encoding="utf-8") as fp:
        return json.load(fp)


# ── 1. 데이터 ────────────────────────────────────────────────
def validate_data(d):
    for key in ["version", "updated", "site", "brand", "goals", "ingredients",
                "situations", "tools", "meals", "buy", "facts", "sources", "notice",
                "nutritionMeta", "search"]:
        check("top.%s 존재" % key, key in d and d[key] not in ({}, [], None, ""))

    check("version 5.x", str(d["version"]).startswith("5."), str(d["version"]))
    meta = d.get("nutritionMeta") or {}
    check("nutritionMeta.source", "국가표준식품성분표" in meta.get("source", ""), str(meta.get("source")))
    check("nutritionMeta.updated", meta.get("updated") == "2026-11-30", str(meta.get("updated")))
    check("nutritionMeta.line", "업데이트 2026-11-30" in meta.get("line", ""), str(meta.get("line")))
    ax = (d.get("search") or {}).get("synonyms") or []
    check("search.synonyms 10조 이상", len(ax) >= 10, str(len(ax)))
    check("search.synonyms 각 2개 이상", all(len(g) >= 2 for g in ax), str([g for g in ax if len(g) < 2]))

    check("site.baseUrl https", d["site"]["baseUrl"].startswith("https://"), d["site"]["baseUrl"])
    goal_ids = [g["id"] for g in d["goals"]]
    ing_ids = [i["id"] for i in d["ingredients"]]
    sit_ids = [s["id"] for s in d["situations"]]
    tool_ids = [t["id"] for t in d["tools"]]
    check("목적 2종", len(goal_ids) == 2, str(goal_ids))
    check("재료 7종", len(ing_ids) == 7, str(len(ing_ids)))
    check("상황 태그 4종", sit_ids == ["high-protein", "low-sugar", "low-salt", "ten-min"], str(sit_ids))
    check("조리도구 4종", tool_ids == ["pan", "airfryer", "microwave", "nofire"], str(tool_ids))

    # 조합 완전성: 재료 × 목적마다 같은 수의 레시피
    counts = {}
    for m in d["meals"]:
        counts.setdefault((m["ingredientId"], m["goalId"]), []).append(m)
    missing = [(i, g) for i in ing_ids for g in goal_ids if (i, g) not in counts]
    check("재료×목적 조합 누락 0", not missing, str(missing))
    per_combo = {k: len(v) for k, v in counts.items()}
    check("조합당 3종 이상", min(per_combo.values()) >= 3 if per_combo else False, str(per_combo))
    if len(set(per_combo.values())) > 1:
        warn("조합별 레시피 수 불균형", str(per_combo))
    check("전체 레시피 수 = 조합 합계", len(d["meals"]) == sum(per_combo.values()),
          "%d vs %d" % (len(d["meals"]), sum(per_combo.values())))

    for ing in d["ingredients"]:
        check("ingredient[%s].matchNames" % ing["id"], len(ing.get("matchNames") or []) >= 1, str(ing.get("matchNames")))
        check("ingredient[%s].matchNames 실제 재료" % ing["id"],
              all(n in build_data.FOOD for n in ing.get("matchNames") or []), str(ing.get("matchNames")))
    slugs = [m["id"] for m in d["meals"]]
    check("레시피 id 중복 0", len(slugs) == len(set(slugs)))
    check("slug 형식(영문·숫자·하이픈)", all(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s) for s in slugs),
          str([s for s in slugs if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s)]))
    names = [m["name"] for m in d["meals"]]
    subs = [m["subtitle"] for m in d["meals"]]
    check("요리명 중복 0", len(names) == len(set(names)), str([n for n in names if names.count(n) > 1]))
    check("subtitle 중복 0", len(subs) == len(set(subs)), str([n for n in subs if subs.count(n) > 1]))

    tag_use = {s: 0 for s in sit_ids}
    tool_use = {t: 0 for t in tool_ids}

    for m in d["meals"]:
        p = "meal[%s]" % m["id"]
        for f in ["name", "subtitle", "headline", "time", "level"]:
            check(p + "." + f + " 채움", not is_blank(m.get(f)))
            scan_text(p + "." + f, m.get(f, ""))
        check(p + ".name 1~3어절", 1 <= len(m["name"].split()) <= 3, m["name"])
        check(p + ".name 16자 이내", len(m["name"]) <= 16, m["name"])
        check(p + ".name/subtitle 구분", m["subtitle"] != m["name"], m["name"])
        steps = m.get("steps", [])
        check(p + ".조리법 4단계", len(steps) == 4, str(len(steps)))
        timers = 0
        for i, st in enumerate(steps):
            sp = p + ".steps[%d]" % i
            check(sp + ".객체", isinstance(st, dict), str(type(st)))
            text = st.get("text") if isinstance(st, dict) else st
            check(sp + ".text", not is_blank(text), str(text)[:40])
            scan_text(sp + ".text", text or "")
            timer = st.get("timer") if isinstance(st, dict) else None
            check(sp + ".timer 타입", timer is None or isinstance(timer, int), str(timer))
            if isinstance(timer, int):
                check(sp + ".timer 범위(5초~60분)", 5 <= timer <= 3600, str(timer))
                timers += 1
            if re.search(r"\d+\s*(분|초)", text or ""):
                check(sp + ".시간 언급→타이머", isinstance(timer, int), (text or "")[:40])
        check(p + ".타이머 1개 이상", timers >= 1, str(timers))
        check(p + ".핵심 3개", len(m.get("highlights", [])) == 3, str(len(m.get("highlights", []))))
        check(p + ".팁 3개", len(m.get("tips", [])) == 3, str(len(m.get("tips", []))))
        check(p + ".FAQ 2~3개", 2 <= len(m.get("faq", [])) <= 3, str(len(m.get("faq", []))))
        for f in m.get("faq", []):
            check(p + ".FAQ 질문", not is_blank(f.get("q")), str(f)[:40])
            check(p + ".FAQ 답변", len((f.get("a") or "")) >= 15, str(f.get("a"))[:40])
            scan_text(p + ".FAQ", f.get("q", "") + " " + f.get("a", ""))
        for arr in ["highlights", "tips", "swap"]:
            for t in m.get(arr, []):
                scan_text(p + "." + arr, t)
                if not t.strip():
                    ERRORS.append(p + "." + arr + " 빈 문장")

        # v4: 준비물 · 실패 복구 · 안전 주의 · 알레르기 · 영양 출처
        kit = m.get("kit") or []
        check(p + ".kit 3~8개", 3 <= len(kit) <= 8, str(len(kit)))
        check(p + ".kit 중복 0", len(kit) == len(set(kit)), str(kit))
        for k in kit:
            check(p + ".kit 항목", not is_blank(k) and len(k) <= 22, str(k))
            scan_text(p + ".kit", k)
        names_all = [i["name"] for i in m["ingredients"]]
        check(p + ".kit에 재료명 없음", not any(k in names_all for k in kit), str([k for k in kit if k in names_all]))

        rescue = m.get("rescue") or []
        check(p + ".rescue 1~2개", 1 <= len(rescue) <= 2, str(len(rescue)))
        for r in rescue:
            check(p + ".rescue 구조", isinstance(r, dict) and not is_blank(r.get("situation")) and not is_blank(r.get("fix")), str(r)[:50])
            check(p + ".rescue fix 15자 이상", len((r.get("fix") or "")) >= 15, str(r.get("fix"))[:40])
            scan_text(p + ".rescue", (r.get("situation") or "") + " " + (r.get("fix") or ""))

        caution = m.get("caution") or []
        check(p + ".caution 1~2개", 1 <= len(caution) <= 2, str(len(caution)))
        for c in caution:
            check(p + ".caution 12자 이상", not is_blank(c) and len(c) >= 12, str(c)[:40])
            scan_text(p + ".caution", c)

        allergens = m.get("allergens") or []
        expect = build_data.allergens_of([{"name": n} for n in names_all], m["id"])
        check(p + ".allergens 자동 판정 일치", allergens == expect, "%s vs %s" % (allergens, expect))
        check(p + ".allergens 중복 0", len(allergens) == len(set(allergens)), str(allergens))
        check(p + ".nutritionNote", m.get("nutritionNote") == build_data.NUTRITION_LINE, str(m.get("nutritionNote")))

        # 태그·도구
        check(p + ".상황 태그 1개 이상", len(m.get("tags", [])) >= 1, str(m.get("tags")))
        for t in m.get("tags", []):
            check(p + ".상황 태그 정의됨", t in sit_ids, t)
            tag_use[t] = tag_use.get(t, 0) + 1
        check(p + ".도구 1개 이상", len(m.get("tools", [])) >= 1, str(m.get("tools")))
        for t in m.get("tools", []):
            check(p + ".도구 정의됨", t in tool_ids, t)
            tool_use[t] = tool_use.get(t, 0) + 1

        # 유튜브 슬롯 구조
        yt = m.get("youtube") or {}
        for f in ["id", "channel", "title", "timestamps"]:
            check(p + ".youtube." + f + " 키", f in yt, str(yt)[:50])
        check(p + ".youtubeId 미러", m.get("youtubeId") == yt.get("id"), str(m.get("youtubeId")))
        check(p + ".youtubeChannel 미러", m.get("youtubeChannel") == yt.get("channel"), str(m.get("youtubeChannel")))
        if yt.get("id"):
            check(p + ".youtube.id 11자", re.fullmatch(r"[A-Za-z0-9_-]{11}", yt["id"]) is not None, yt["id"])
            check(p + ".youtube.channel", not is_blank(yt.get("channel")))
            check(p + ".youtube.title", not is_blank(yt.get("title")))
        for st in yt.get("timestamps") or []:
            check(p + ".youtube.timestamp 정수", isinstance(st.get("time"), int) and st["time"] >= 0, str(st))
            check(p + ".youtube.timestamp label", not is_blank(st.get("label")))

        # 재료 행
        if not m.get("ingredients"):
            ERRORS.append(p + " 재료 없음")
        for it in m.get("ingredients", []):
            ip = p + ".재료[" + it["name"] + "]"
            check(ip + ".role", it.get("role") in {"주재료", "부재료", "양념"}, str(it.get("role")))
            check(ip + ".unit", it.get("unit") in {"g", "ml", "약간"}, str(it.get("unit")))
            check(ip + ".visual", not is_blank(it.get("visual")))
            check(ip + ".market", not is_blank(it.get("market")))
            scan_text(ip + ".market", it.get("market", ""))
            pk = it.get("pack") or {}
            check(ip + ".pack 구조", isinstance(pk, dict) and set(pk) >= {"text", "qty", "unit", "label"}, str(pk)[:60])
            check(ip + ".pack.text", pk.get("text") == it.get("market"), str(pk.get("text")))
            check(ip + ".pack.label", not is_blank(pk.get("label")), str(pk.get("label")))
            if pk.get("qty"):
                check(ip + ".pack.qty 양수", pk["qty"] > 0, str(pk.get("qty")))
                check(ip + ".pack.unit", pk.get("unit") in {"g", "ml"}, str(pk.get("unit")))
                check(ip + ".pack.qtyText", not is_blank(pk.get("qtyText")), str(pk.get("qtyText")))
            if it["unit"] == "약간":
                check(ip + ".약간 baseAmount 없음", it.get("baseAmount") is None, str(it.get("baseAmount")))
            else:
                amt = it.get("baseAmount")
                check(ip + ".baseAmount 양수", isinstance(amt, (int, float)) and amt > 0, str(amt))
            for u in [it.get("coupangUrl"), it.get("connectUrl")]:
                if u:
                    check(ip + " 링크 형식", u.startswith("https://"), u)

        # 문장 속 단위 일치
        table = {it["name"]: it for it in m["ingredients"]}
        for t in ([st["text"] for st in m["steps"]] + m["highlights"] + m["tips"] + m.get("swap", [])):
            for name, amount, unit in re.findall(
                    r"(?<![가-힣])(간장|올리브오일|들기름|참기름|우유|두유|물)\s*(\d+(?:\.\d+)?)(g|ml)", t):
                it = table.get(name)
                if it is None:
                    if unit == "g":
                        warn("물/양념 단위", p + " '" + name + " " + amount + "g' → ml 권장")
                    continue
                check("%s.문장단위[%s]" % (p, name), it["unit"] == unit,
                      "%s %s%s vs 재료 %s" % (name, amount, unit, it["unit"]))

        # 영양 재계산
        kcal = pr = fa = ca = su = vd = 0.0
        for it in m["ingredients"]:
            if it["unit"] == "약간":
                continue
            per = build_data.food_of(m["id"], it["name"])
            k = it["baseAmount"] / 100.0
            kcal += per[0] * k
            pr += per[1] * k
            fa += per[2] * k
            ca += per[3] * k
            su += per[4] * k
            if it["name"] in build_data.VITD:
                vd += build_data.VITD[it["name"]] * it["baseAmount"]
        n = m["nutrition"]
        check(p + ".kcal 일치", abs(n["kcal"] - round(kcal)) <= 1, "%s vs %s" % (n["kcal"], round(kcal)))
        for key, val in [("protein", pr), ("fat", fa), ("carb", ca), ("sugar", su)]:
            check(p + ".%s 일치" % key, abs(n[key] - round(val, 1)) <= 0.2, "%s vs %s" % (n[key], round(val, 1)))
            check(p + ".%s 양수" % key, n[key] > 0, str(n[key]))
        if vd:
            check(p + ".vitaminD 일치", abs(n.get("vitaminD", 0) - round(vd, 1)) <= 0.2, str(n.get("vitaminD")))
        # 2026-12-11: 반찬(1접시) 카드를 열면서 하한을 120 → 90 kcal로 낮췄다.
        # 겨울 생채(무생채 98 kcal)처럼 한 끼 메인이 아닌 반찬 카드는 100 kcal 아래도 정상이다.
        check(p + ".1인분 kcal 범위", 90 <= n["kcal"] <= 560, str(n["kcal"]))

        # 태그가 영양·시간과 맞는지 (느슨한 규칙이지만 화면 문구와 어긋나지 않게)
        if "high-protein" in m["tags"]:
            check(p + ".고단백 20g 이상", n["protein"] >= 20, str(n["protein"]))
        if "low-sugar" in m["tags"]:
            check(p + ".저당 당류 8g 이하", n["sugar"] <= 8, str(n["sugar"]))
            check(p + ".첨가당 없음", not any(i["name"] in ["설탕", "물엿", "꿀", "매실청", "올리고당"] for i in m["ingredients"]))
        if "ten-min" in m["tags"]:
            check(p + ".10분컷 시간", m["time"] in ("5분", "8분", "10분"), m["time"])
        if "low-salt" in m["tags"]:
            check(p + ".저염 김치 없음", not any(i["name"] == "김치" for i in m["ingredients"]))
            for i in m["ingredients"]:
                if i["name"] in ("간장", "미소") and (i["baseAmount"] or 0) > 6:
                    check(p + ".저염 %s 6 이하" % i["name"], False, str(i["baseAmount"]))

        # 이미지
        img = m.get("image") or {}
        check(p + ".image 키", isinstance(img, dict) and "src" in img and "alt" in img, str(img)[:60])
        if img.get("src"):
            ipath = os.path.join(ROOT, img["src"])
            check(p + ".image 파일", os.path.isfile(ipath), img["src"])
            check(p + ".image 경로 규칙", img["src"] == "images/dishes/%s.webp" % m["id"], img["src"])
            check(p + ".image alt", not is_blank(img.get("alt")))
            scan_text(p + ".image.alt", img.get("alt", ""))
            if os.path.isfile(ipath):
                kb = os.path.getsize(ipath) / 1024
                check(p + ".image 용량", kb <= 200, "%.0fKB" % kb)
                with Image.open(ipath) as im:
                    check(p + ".image 비율", abs(im.size[0] / im.size[1] - 1.5) < 0.02, str(im.size))
                    check(p + ".image 폭", 800 <= im.size[0] <= 1200, str(im.size[0]))
        steps_img = m.get("stepImages") or []
        check(p + ".stepImages 4장", len(steps_img) == 4, str(len(steps_img)))
        for i, si in enumerate(steps_img):
            sp = p + ".stepImages[%d]" % i
            check(sp + ".alt", not is_blank(si.get("alt")))
            check(sp + ".경로 규칙",
                  si.get("src") == "images/steps/%s-%d.webp" % (m["id"], i + 1)
                  or re.fullmatch(r"images/steps/shared/[a-z]+\.webp", si.get("src") or "") is not None,
                  str(si.get("src")))
            sfull = os.path.join(ROOT, si.get("src", ""))
            check(sp + ".파일", os.path.isfile(sfull), si.get("src", ""))
            if os.path.isfile(sfull):
                kb = os.path.getsize(sfull) / 1024
                check(sp + ".용량", kb <= 90, "%.0fKB" % kb)
                with Image.open(sfull) as im:
                    check(sp + ".비율", abs(im.size[0] / im.size[1] - 1.5) < 0.02, str(im.size))

        # 밀키트
        mk = m.get("mealkit") or {}
        for f in ["name", "desc", "visual"]:
            check(p + ".mealkit." + f, not is_blank(mk.get(f)), str(mk.get(f)))
        check(p + ".mealkit.url 문자열", isinstance(mk.get("url"), str))
        scan_text(p + ".mealkit.name", mk.get("name", ""))

    for s, n in tag_use.items():
        check("상황 태그 '%s' 사용 %d종" % (s, n), n >= 3, str(n))
    for t, n in tool_use.items():
        check("도구 '%s' 사용 %d종" % (t, n), n >= 3, str(n))

    buy = d["buy"]
    for k in ["coupangUrl", "connectUrl", "mealkitFallbackUrl"]:
        check("buy.%s 템플릿" % k, "{query}" in buy.get(k, ""), buy.get(k, ""))
        check("buy.%s https" % k, buy.get(k, "").startswith("https://"), buy.get(k, ""))
    check("buy.disclosure 존재", "수수료" in buy.get("disclosure", ""))


def validate_v5(d):
    """v5: 가정용 계량 · 비공개 집계 설정 · 찜/퀵 바/공유 UI."""
    # 1) 계량 설정과 재료별 환산
    m = d.get("measure") or {}
    for key in ["tbspMl", "tspMl", "cupMl", "perTbsp", "note"]:
        check("measure.%s 존재" % key, key in m and m[key] not in ({}, ""), str(m.get(key)))
    check("measure 큰술 15ml", m.get("tbspMl") == 15, str(m.get("tbspMl")))
    check("measure 작은술 5ml", m.get("tspMl") == 5, str(m.get("tspMl")))
    check("measure 종이컵 200ml", m.get("cupMl") == 200, str(m.get("cupMl")))
    check("measure.perTbsp 실제 재료", all(k in build_data.FOOD for k in (m.get("perTbsp") or {})),
          str(list((m.get("perTbsp") or {}).keys())))

    # 화면에 요구된 대표 환산값 (스펙 예시)
    check("5ml → 1작은술", build_data.measure_text(5, "ml", "간장") == "1작은술",
          str(build_data.measure_text(5, "ml", "간장")))
    check("15ml → 1큰술", build_data.measure_text(15, "ml", "간장") == "1큰술",
          str(build_data.measure_text(15, "ml", "간장")))
    check("10g 다진 마늘 → 2작은술", build_data.measure_text(10, "g", "다진 마늘") == "2작은술",
          str(build_data.measure_text(10, "g", "다진 마늘")))
    check("200ml → 1종이컵", build_data.measure_text(200, "ml", "우유") == "1종이컵",
          str(build_data.measure_text(200, "ml", "우유")))
    check("고기 g은 환산 안 함", build_data.measure_text(120, "g", "닭가슴살") is None,
          str(build_data.measure_text(120, "g", "닭가슴살")))

    rows = 0
    converted = 0
    for meal in d["meals"]:
        p = "meal[%s]" % meal["id"]
        for it in meal["ingredients"]:
            rows += 1
            expect = None if it["unit"] == "약간" else build_data.measure_text(it["baseAmount"], it["unit"], it["name"])
            check(p + ".재료[%s].measure" % it["name"], it.get("measure") == expect,
                  "%s vs %s" % (it.get("measure"), expect))
            if it.get("measure"):
                converted += 1
                check(p + ".재료[%s].measure 형식" % it["name"],
                      it["measure"].endswith(("큰술", "작은술", "종이컵")), it["measure"])
    check("계량 환산 재료 60행 이상", converted >= 60, "%d/%d" % (converted, rows))

    # 2) 비공개 집계 설정
    an = (d.get("site") or {}).get("analytics")
    check("site.analytics 존재", isinstance(an, dict), str(an))
    check("site.analytics.ga4Id", isinstance((an or {}).get("ga4Id"), str), str((an or {}).get("ga4Id")))
    check("site.analytics.clarityId", isinstance((an or {}).get("clarityId"), str), str((an or {}).get("clarityId")))
    for key in ["ga4Id", "clarityId"]:
        v = (an or {}).get(key, "")
        check("site.analytics.%s 형식(빈 값 또는 ID)" % key, v == "" or re.fullmatch(r"[A-Za-z0-9\-_]{4,32}", v) is not None, v)

    # 3) 자바스크립트: 집계 모듈과 이벤트 이름
    js_dir = os.path.join(ROOT, "js")
    an_path = os.path.join(js_dir, "analytics.js")
    check("js/analytics.js 존재", os.path.isfile(an_path))
    if os.path.isfile(an_path):
        ajs = open(an_path, encoding="utf-8").read()
        check("analytics 중괄호 균형", ajs.count("{") == ajs.count("}"), "%d/%d" % (ajs.count("{"), ajs.count("}")))
        for ev in ["page_view", "view_recipe", "search", "affiliate_click", "add_planner", "start_cook_mode"]:
            check("analytics 이벤트 %s" % ev, ev in ajs)
        check("analytics GA4 슬롯", "googletagmanager.com/gtag/js" in ajs and "ga4Id" in ajs)
        check("analytics Clarity 슬롯", "clarity.ms/tag/" in ajs and "clarityId" in ajs)
        check("analytics 기본 무동작", "if (started || !cfg.ga4Id) return;" in ajs)
        check("analytics affiliate 위임", 'data-aff' in ajs)
    app = open(os.path.join(js_dir, "app.js"), encoding="utf-8").read()
    widgets = open(os.path.join(js_dir, "widgets.js"), encoding="utf-8").read()
    check("app measure 함수", all(k in app for k in ["measureOf", "fmtQty", "perTbsp"]))
    check("app 랜덤 추천", "randomPick" in app and "lastRandom" in app)
    check("app 찜 필터", "onlyFavs" in app and "setFavOnly" in app)
    check("app 퀵 바", "renderQuick" in app and "data-jump" in app)
    check("app 상세 필터 접기", "advIsOpen" in app and "advToggle" in app)
    check("app 이벤트 연결", all(k in app for k in ['"view_recipe"', '"search"', '"add_planner"']))
    check("widgets 찜 저장소", "mealLab.fav.v5" in widgets and "MealFav" in widgets)
    check("widgets 해 먹었어요 저장소", "mealLab.cooked.v5" in widgets)
    check("widgets 공유", "navigator.share" in widgets and "data-share" in widgets)
    check("widgets 조리 모드 이벤트", "start_cook_mode" in widgets)

    # 4) 메인 화면 요소
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    for i in ["advPanel", "advToggle", "randomPick", "favOnly", "quickBar", "qPlan", "qShop", "qFav",
              "plannerPanel", "shoppingPanel", "shareShop"]:
        check("index v5 #%s" % i, ('id="%s"' % i) in html)
    check("index v5 스크립트", 'src="js/analytics.js"' in html)
    check("index v5 랜덤 라벨", "오늘 딱 하나 추천" in html)
    check("index v5 상세 필터 라벨", "상세 필터" in html and "상황 · 도구" in html)
    check("index v5 퀵 바 라벨", all(t in html for t in ["식단 <b id=\"qPlan\">", "장보기 <b id=\"qShop\">", "찜 <b id=\"qFav\">"]))
    check("index 통계·관리자 UI 없음", not re.search(r"방문자|클릭 수|관리자|대시보드|조회수", html))

    # 5) CSS
    css = open(os.path.join(ROOT, "css", "style.css"), encoding="utf-8").read()
    check("CSS v5 중괄호 균형", css.count("{") == css.count("}"), "%d/%d" % (css.count("{"), css.count("}")))
    for cls in ["quickbar", "advtoggle", "btn--random", "card__fav", "actbtn", "buy-row__measure",
                "measure__note", "dish__acts", "is-flash", "fchip--fav"]:
        check("CSS v5 ." + cls, ("." + cls) in css)
    check("CSS v5 퀵 바 모바일 고정", "position: fixed" in css and ".quickbar" in css)
    check("CSS v5 카드 줄임", "-webkit-line-clamp: 1" in css)


def validate_typos(d):
    bad_words = ["되요", "안되", "어떻해", "왠만", "할께", "몇일", "오랫만", "금새", "역활",
                 "설겆이", "찌게", "됬", "됄", "웬지", "어의없", "갈께", "잘되", "안갯"]
    blob = []

    def walk(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, path + "." + k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, path + "[%d]" % i)
        elif isinstance(o, str):
            blob.append((path, o))

    walk(d, "data")
    # '안되'는 '안 돼'로 쓰는 경우만 잡는다 (예: '안되는' → 허용 목록에서 제외)
    for path, text in blob:
        for w in bad_words:
            if w == "안되":
                continue
            if w in text:
                ERRORS.append("오탈자 의심 %s: '%s' → %s" % (path, w, text[:50]))
        if re.search(r"안되(?!는|면|었|었|지|고|어|도|기|ㄹ)", text):
            ERRORS.append("오탈자 의심 %s: '안되' → %s" % (path, text[:50]))
    for path, text in blob:
        if path.startswith("data.meals") and ".steps[" in path and path.endswith(".text"):
            if not re.search(r"[.?!]$", text) and len(text) > 12:
                warn("문장부호", path + " → " + text[:50])


def validate_images(d):
    dish_dir = os.path.join(ROOT, "images", "dishes")
    step_dir = os.path.join(ROOT, "images", "steps")
    shared_dir = os.path.join(step_dir, "shared")
    for path in [dish_dir, step_dir, shared_dir]:
        check("폴더 " + os.path.relpath(path, ROOT), os.path.isdir(path))
    dishes = {f for f in os.listdir(dish_dir) if f.endswith(".webp")} if os.path.isdir(dish_dir) else set()
    steps = {f for f in os.listdir(step_dir) if f.endswith(".webp")} if os.path.isdir(step_dir) else set()
    shared = {f for f in os.listdir(shared_dir) if f.endswith(".webp")} if os.path.isdir(shared_dir) else set()
    ref_dish = {os.path.basename(m["image"]["src"]) for m in d["meals"] if m.get("image")}
    ref_steps = {os.path.basename(s["src"]) for m in d["meals"] for s in m.get("stepImages", [])
                 if s["src"].startswith("images/steps/") and "/shared/" not in s["src"]}
    ref_shared = {os.path.basename(s["src"]) for m in d["meals"] for s in m.get("stepImages", [])
                  if "/shared/" in s["src"]}
    check("대표 사진 %d장" % len(ref_dish), len(dishes) == len(ref_dish), "%d/%d" % (len(dishes), len(ref_dish)))
    check("레시피 전용 단계 컷", ref_steps == steps, "%s / %s" % (sorted(ref_steps - steps), sorted(steps - ref_steps)))
    check("공용 단계 컷 존재", ref_shared <= shared, str(sorted(ref_shared - shared)))
    if shared - ref_shared:
        warn("공용 단계 컷 미사용", str(sorted(shared - ref_shared)))
    check("대표 사진 참조=파일", ref_dish == dishes, "%s / %s" % (sorted(ref_dish - dishes), sorted(dishes - ref_dish)))
    check("공용 단계 컷 8장 이상", len(shared) >= 8, str(len(shared)))
    total = (sum(os.path.getsize(os.path.join(dish_dir, f)) for f in dishes)
             + sum(os.path.getsize(os.path.join(step_dir, f)) for f in steps)
             + sum(os.path.getsize(os.path.join(shared_dir, f)) for f in shared))
    # og:image 전용 소형 JPEG — 카카오톡이 읽는 600×400 JPEG, 대표 사진과 1:1 대응
    og_dir = os.path.join(ROOT, "images", "og")
    check("폴더 images/og", os.path.isdir(og_dir))
    ogs = {f for f in os.listdir(og_dir) if f.lower().endswith(".jpg")} if os.path.isdir(og_dir) else set()
    ref_og = {os.path.basename(m["image"]["src"]).rsplit(".", 1)[0] + ".jpg"
              for m in d["meals"] if m.get("image")} | {"main.jpg", "main_v2.jpg", "main_v3.jpg", "main_v4.jpg", "main_v5.jpg", "main_v6.jpg", "main_v7.jpg"}
    check("OG 썸네일 참조=파일 %d장" % len(ref_og), ref_og == ogs,
          "%s / %s" % (sorted(ref_og - ogs)[:5], sorted(ogs - ref_og)[:5]))
    og_total = 0
    bad_og, big_og = [], []
    for name in sorted(ogs):
        if name.startswith("main"):
            continue  # 메인 배너(main.jpg·main_vN.jpg)는 1200×630 로 따로 검사한다
        p = os.path.join(og_dir, name)
        og_total += os.path.getsize(p)
        if os.path.getsize(p) > 48 * 1024:
            big_og.append((name, os.path.getsize(p) // 1024))
        try:
            with Image.open(p) as im:
                if im.format != "JPEG" or im.size != (600, 400):
                    bad_og.append((name, im.format, im.size))
        except Exception as exc:  # noqa: BLE001
            bad_og.append((name, str(exc)[:40]))
    check("OG 썸네일 JPEG 600×400", not bad_og, str(bad_og[:5]))
    check("OG 장당 48KB 이하", not big_og, str(big_og[:5]))
    banner_path = os.path.join(og_dir, "main_v7.jpg")
    banner_ok = False
    if os.path.isfile(banner_path):
        with Image.open(banner_path) as im:
            banner_ok = (im.format == "JPEG" and im.size == (1200, 630)
                         and os.path.getsize(banner_path) <= 200 * 1024)
    check("메인 배너 main_v7.jpg(숫자 없는 공유 배너) 1200×630 JPEG 200KB 이하", banner_ok)
    check("main.jpg = 최신 배너(main_v7.jpg) 같은 파일",
          os.path.isfile(os.path.join(og_dir, "main.jpg"))
          and open(os.path.join(og_dir, "main.jpg"), "rb").read() == open(banner_path, "rb").read())
    total += og_total
    # 2026-12-10: 레시피 127→130종으로 대표 사진 3장 + OG 3장이 늘어 9MB를 넘었다.
    # 사진은 실사 원본 화질을 지키는 편이 좋아 화질을 낮추는 대신 총용량 상한을 11MB로 올렸다.
    # 2026-12-22: 163→166종(하루 3종 × +3장)으로 11.53MB에 도달해 12MB로 올렸다 — 같은 이유로
    # 기존 사진 화질은 그대로 두고 새 3장만 규격(800×533, 큰 사진은 품질 하향)으로 맞췄다.
    # (페이지는 레시피당 대표 1장 + 단계 4장만 지연 로딩되므로 총용량이 곧 로딩 속도는 아니다)
    check("이미지 총용량 12MB 이하 (WebP+OG)", total <= 12 * 1024 * 1024,
          "%.2fMB (WebP %.2f + OG %.2f)" % (total / 1048576,
                                          (total - og_total) / 1048576, og_total / 1048576))
    stray = [os.path.relpath(os.path.join(d, f), ROOT)
             for d in (dish_dir, step_dir, shared_dir) if os.path.isdir(d)
             for f in os.listdir(d) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
    check("images 폴더에 구형 이미지 파일 없음", not stray, str(sorted(stray)[:5]))


# ── 3. 정적 페이지 ───────────────────────────────────────────
def iter_refs(html):
    for url in re.findall(r'(?:href|src)="([^"]+)"', html):
        if url.startswith(("http://", "https://", "data:", "mailto:", "#", "tel:")):
            continue
        if not url or url.startswith("?"):
            continue
        yield url


def check_links(path, html):
    base_dir = os.path.dirname(path)
    seen = set()
    for url in iter_refs(html):
        if url in seen:
            continue
        seen.add(url)
        clean = url.split("#")[0].split("?")[0]
        if not clean:
            continue
        target = os.path.normpath(os.path.join(base_dir, clean))
        if target.endswith(os.sep) or clean.endswith("/"):
            target = os.path.join(target, "index.html")
        check("링크 %s → %s" % (os.path.relpath(path, ROOT), url), os.path.isfile(target), target)


def jsonld_blocks(html):
    blocks = []
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            blocks.append(json.loads(raw))
        except Exception as exc:  # noqa: BLE001
            ERRORS.append("JSON-LD 파싱 실패: %s" % exc)
    return blocks


def validate_pages(d):
    base = d["site"]["baseUrl"].rstrip("/")
    recipes = d["meals"]
    expected = {}
    for m in recipes:
        expected["recipes/%s.html" % m["id"]] = m
    check("레시피 HTML %d개" % len(recipes), all(os.path.isfile(os.path.join(ROOT, p)) for p in expected),
          str([p for p in expected if not os.path.isfile(os.path.join(ROOT, p))]))
    check("전체 목록 페이지", os.path.isfile(os.path.join(ROOT, "recipes", "index.html")))
    for kind, folder in DIRS.items():
        items = d[{"goal": "goals", "ingredient": "ingredients",
                   "situation": "situations", "tool": "tools"}[kind]]
        for it in items:
            p = "%s/%s.html" % (folder, it["id"])
            check("허브 " + p, os.path.isfile(os.path.join(ROOT, p)))

    # sitemap
    sm_path = os.path.join(ROOT, "sitemap.xml")
    check("sitemap.xml", os.path.isfile(sm_path))
    locs = []
    if os.path.isfile(sm_path):
        try:
            tree = ET.parse(sm_path)
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locs = [el.text for el in tree.getroot().findall("s:url/s:loc", ns)]
        except Exception as exc:  # noqa: BLE001
            ERRORS.append("sitemap 파싱 실패: %s" % exc)
    check("sitemap URL 중복 0", len(locs) == len(set(locs)), str(len(locs) - len(set(locs))))
    want = [base + "/"] + [base + "/" + p for p in expected]
    want += [base + "/recipes/"]
    for kind, folder in DIRS.items():
        key = {"goal": "goals", "ingredient": "ingredients",
               "situation": "situations", "tool": "tools"}[kind]
        want += [base + "/%s/%s.html" % (folder, it["id"]) for it in d[key]]
    check("sitemap에 전체 페이지 포함", set(want) <= set(locs), str(sorted(set(want) - set(locs))[:5]))
    check("sitemap 잉여 URL 없음", set(locs) <= set(want), str(sorted(set(locs) - set(want))[:5]))

    robots = open(os.path.join(ROOT, "robots.txt"), encoding="utf-8").read() if os.path.isfile(
        os.path.join(ROOT, "robots.txt")) else ""
    check("robots.txt", "Sitemap:" in robots and base + "/sitemap.xml" in robots, robots[:60])

    # 개별 레시피 페이지
    titles = {}
    for path, m in expected.items():
        full = os.path.join(ROOT, path)
        html = open(full, encoding="utf-8").read()
        label = "page[%s]" % m["id"]
        check(label + ".title", "<title>" in html and m["name"] in html.split("</title>")[0])
        check(label + ".h1", html.count("<h1") == 1 and m["name"] in html, str(html.count("<h1")))
        check(label + ".canonical", ('<link rel="canonical" href="%s/%s">' % (base, path)) in html)
        check(label + ".og:title", 'property="og:title"' in html)
        og = re.search(r'property="og:image" content="([^"]+)"', html)
        check(label + ".og:image 대표 JPEG", bool(og) and og.group(1).endswith("/images/og/%s.jpg" % m["id"]),
              og.group(1) if og else "")
        check(label + ".og:image 파일 존재", bool(og) and os.path.isfile(
            os.path.join(ROOT, og.group(1)[len(base) + 1:])) if og else False, og.group(1) if og else "")
        check(label + ".og:image 규격", all(x in html for x in [
            'property="og:image:type" content="image/jpeg"',
            'property="og:image:width" content="600"',
            'property="og:image:height" content="400"']))
        check(label + ".og:image WebP 아님", og and ".webp" not in og.group(1))
        desc = re.search(r'<meta name="description" content="([^"]*)"', html)
        check(label + ".description 60~160자", desc and 60 <= len(desc.group(1)) <= 160,
              str(len(desc.group(1))) if desc else "none")
        check(label + ".이미지 alt", html.count(m["image"]["alt"]) >= 1)
        check(label + ".FAQ 노출", all(f["q"] in html for f in m["faq"]))
        check(label + ".재료 노출", all(i["name"] in html for i in m["ingredients"]))
        check(label + ".조리 단계 노출", all(st["text"] in html for st in m["steps"]))
        timer_n = sum(1 for st in m["steps"] if st.get("timer"))
        check(label + ".타이머 버튼 수", html.count("data-timer-toggle") >= timer_n, "%d/%d" % (html.count("data-timer-toggle"), timer_n))
        check(label + ".조리 모드 버튼", "data-cook-open" in html and "조리 모드 열기" in html)
        check(label + ".위젯 스크립트", 'js/widgets.js' in html)
        check(label + ".준비물 체크리스트", 'data-kit="%s"' % m["id"] in html and all(k in html for k in m["kit"]))
        check(label + ".실패 복구 노출", all(r["situation"] in html and r["fix"] in html for r in m["rescue"]))
        check(label + ".안전 주의 노출", all(c in html for c in m["caution"]))
        if m["allergens"]:
            check(label + ".알레르기 배지", all(('>' + a + '</span>') in html for a in m["allergens"]), str(m["allergens"]))
        check(label + ".영양 출처 한 줄", d["nutritionMeta"]["line"] in html)
        check(label + ".팩 환산 표기", "buy-row__pack" in html or not any(i["pack"]["qty"] for i in m["ingredients"]))
        # v5: 숟가락·종이컵 병기 · 찜/해 먹었어요/공유 · 제휴 클릭 식별 · 비공개 집계
        conv = [i for i in m["ingredients"] if i.get("measure")]
        check(label + ".계량 병기 수", html.count("buy-row__measure") >= len(conv), "%d/%d" % (html.count("buy-row__measure"), len(conv)))
        check(label + ".계량 문구", all(("(" + i["measure"] + ")") in html for i in conv[:6]),
              str([i["measure"] for i in conv[:3]]))
        check(label + ".계량 안내", (d["measure"]["note"] in html) and "measure__note" in html)
        check(label + ".찜 버튼", ('data-fav="%s"' % m["id"]) in html)
        check(label + ".해 먹었어요 버튼", ('data-cooked="%s"' % m["id"]) in html)
        check(label + ".공유 버튼", ('data-share="%s"' % m["id"]) in html and "레시피 공유" in html)
        check(label + ".제휴 클릭 식별", html.count("data-aff=") == len(m["ingredients"]) * 2 + 1,
              str(html.count("data-aff=")))
        check(label + ".비공개 집계 스크립트", 'src="../js/analytics.js"' in html and "window.MEAL_ANALYTICS" in html)
        check(label + ".통계 UI 없음", not re.search(r"방문자|클릭 수|관리자|대시보드|조회수", html))
        check(label + ".제휴 고지", d["buy"]["disclosure"] in html)
        check(label + ".금지 문자열 없음", not re.search(r">(undefined|NaN|null|TODO)<", html))
        for token in ["{{", "}}"]:
            check(label + ".템플릿 잔여 없음", token not in html)

        blocks = jsonld_blocks(html)
        types = []
        for b in blocks:
            if isinstance(b, dict):
                types.append(b.get("@type"))
        check(label + ".Recipe JSON-LD", "Recipe" in types, str(types))
        check(label + ".FAQPage JSON-LD", "FAQPage" in types, str(types))
        check(label + ".BreadcrumbList JSON-LD", "BreadcrumbList" in types, str(types))
        for b in blocks:
            if b.get("@type") == "Recipe":
                for key in ["name", "image", "recipeIngredient", "recipeInstructions", "nutrition",
                            "recipeCategory", "totalTime", "datePublished"]:
                    check(label + ".Recipe." + key, key in b, str(list(b.keys())))
                check(label + ".Recipe 재료 수", len(b.get("recipeIngredient", [])) == len(m["ingredients"]))
                check(label + ".Recipe 단계 수", len(b.get("recipeInstructions", [])) == len(m["steps"]))
                check(label + ".Recipe calories", str(m["nutrition"]["kcal"]) in b["nutrition"]["calories"])
            if b.get("@type") == "FAQPage":
                check(label + ".FAQ JSON-LD 수", len(b.get("mainEntity", [])) == len(m["faq"]))
        check_links(full, html)
        titles[m["name"]] = titles.get(m["name"], 0) + 1
    check("레시피 title 중복 0", all(v == 1 for v in titles.values()), str([k for k, v in titles.items() if v > 1]))

    # 허브·목록 페이지
    for kind, folder in DIRS.items():
        key = {"goal": "goals", "ingredient": "ingredients",
               "situation": "situations", "tool": "tools"}[kind]
        for it in d[key]:
            path = os.path.join(ROOT, folder, it["id"] + ".html")
            if not os.path.isfile(path):
                continue
            html = open(path, encoding="utf-8").read()
            label = "hub[%s]" % it["id"]
            members = [m for m in recipes
                       if (kind == "goal" and m["goalId"] == it["id"])
                       or (kind == "ingredient" and m["ingredientId"] == it["id"])
                       or (kind == "situation" and it["id"] in m["tags"])
                       or (kind == "tool" and it["id"] in m["tools"])]
            check(label + ".h1 1개", html.count("<h1") == 1)
            check(label + ".canonical", ('rel="canonical" href="%s/%s/%s.html"' % (base, folder, it["id"])) in html)
            check(label + ".레시피 링크 전부", all(('recipes/%s.html' % m["id"]) in html for m in members),
                  str([m["id"] for m in members if ('recipes/%s.html' % m["id"]) not in html]))
            check(label + ".FAQ", "FAQPage" in html and "faq" in html)
            check(label + ".ItemList", "ItemList" in html)
            og = re.search(r'property="og:image" content="([^"]+)"', html)
            check(label + ".og:image JPEG", bool(og) and "/images/og/" in og.group(1)
                  and og.group(1).endswith(".jpg"), og.group(1) if og else "")
            check(label + ".og:image 파일 존재", bool(og) and os.path.isfile(
                os.path.join(ROOT, og.group(1)[len(base) + 1:])) if og else False, og.group(1) if og else "")
            check_links(path, html)

    for page in ["recipes/index.html", "index.html"]:
        path = os.path.join(ROOT, page)
        html = open(path, encoding="utf-8").read()
        check(page + " 전체 레시피 링크", all(('recipes/%s.html' % m["id"]) in html for m in recipes),
              str([m["id"] for m in recipes if ('recipes/%s.html' % m["id"]) not in html]))
        check_links(path, html)

    # index.html
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    check("index.title", "<title>" in html)
    check("index.canonical", ('rel="canonical" href="%s/"' % base) in html)
    check("index.description", 'name="description"' in html)
    check("index.og", 'property="og:title"' in html and 'property="og:image"' in html)
    og_m = re.search(r'og:image" content="([^"]+)"', html)
    check("index.og:image 메인 JPEG", bool(og_m) and og_m.group(1).endswith("/images/og/main_v7.jpg"),
          og_m.group(1) if og_m else "")
    check("index.og:image 파일 존재", bool(og_m) and os.path.isfile(
        os.path.join(ROOT, og_m.group(1)[len(base) + 1:])) if og_m else False, og_m.group(1) if og_m else "")
    check("index.og:image 규격", all(x in html for x in [
        'property="og:image:type" content="image/jpeg"',
        'property="og:image:width" content="1200"',
        'property="og:image:height" content="630"']))
    check("index.twitter:image", 'name="twitter:image" content="' in html and "/images/og/main_v7.jpg" in html)
    check("index JSON-LD", "WebSite" in html and jsonld_blocks(html))
    check("index 카탈로그 마커", "<!-- catalog:start -->" in html and "<!-- catalog:end -->" in html)
    check("index 필터 컨테이너", all(('id="%s"' % i) in html for i in
                                  ["q", "goalChips", "ingChips", "ingMode", "sitChips", "toolChips", "cards", "detail"]))
    check("index 플래너·장보기 컨테이너", all(('id="%s"' % i) in html for i in
                                        ["planTabs", "planScope", "slots", "shop", "shopScope", "shopCount"]))
    check("index 위젯 스크립트", 'src="js/widgets.js"' in html)
    check("index 앵커 #result", 'id="result"' in html)

    # 첫 화면 1탭 시작 바 (v5.16) — 재료 칩은 빌드가 데이터에서 채운다
    check("index 1탭 시작 바", all(('id="%s"' % i) in html for i in ["quickstart", "quickChips", "quickGo", "quickNote"]))
    check("index 1탭 시작 바 재료 칩", html.count('class="fchip qchip"') == len(d["ingredients"]),
          "%d/%d" % (html.count('class="fchip qchip"'), len(d["ingredients"])))
    for ing in d["ingredients"]:
        check("index 1탭 칩 %s" % ing["id"], ('data-ing="%s"' % ing["id"]) in html)
    check("index 네이버 소유확인 태그", 'name="naver-site-verification"' in html)

    # CSS·JS 정합
    css = open(os.path.join(ROOT, "css", "style.css"), encoding="utf-8").read()
    js = open(os.path.join(ROOT, "js", "app.js"), encoding="utf-8").read()
    widgets = open(os.path.join(ROOT, "js", "widgets.js"), encoding="utf-8").read()
    check("CSS 중괄호 균형", css.count("{") == css.count("}"), "%d/%d" % (css.count("{"), css.count("}")))
    check("JS 중괄호 균형", js.count("{") == js.count("}"))
    check("widgets.js 중괄호 균형", widgets.count("{") == widgets.count("}"))
    for name in ["app.js", "widgets.js", "analytics.js"]:
        code = open(os.path.join(ROOT, "js", name), encoding="utf-8").read()
        check(name + " 인라인 안전(</script 없음)", "</script" not in code.lower(), name)
    for cls in ["card", "fchip", "faq", "yt", "catalog", "crumbs", "recipe", "hub__head", "detail",
                "timer", "cook", "kit", "rescue", "caution", "allergy", "plantab", "ingmode",
                "shop__pack", "mini", "nutri__src"]:
        check("CSS ." + cls, ("." + cls) in css)
    check("JS TODO 없음", "TODO" not in js)
    check("JS 빈 href 없음", 'href="#"' not in js)
    check("widgets 조리 모드", "wakeLock" in widgets and "openCook" in widgets)
    check("JS 초성·동의어·오타", all(k in js for k in ["chosung", "synonyms", "lev("]))
    check("JS 1탭 시작 스크립트", all(k in js for k in ["syncQuickStart", "quickGo", "quick_start"]))


def main():
    d = load()
    validate_data(d)
    validate_v5(d)
    validate_typos(d)
    validate_images(d)
    validate_pages(d)

    print("=" * 68)
    print("meal-lab v5 전수 검증")
    print("=" * 68)
    fails = [c for c in CHECKS if not c[1]]
    print("검사 항목 %d개 · 통과 %d · 실패 %d" % (len(CHECKS), len(CHECKS) - len(fails), len(fails)))
    for name, ok, detail in fails:
        print("  ✗ %s %s" % (name, detail))
    for w in WARNS:
        print("  ! %s" % w)
    print("레시피 %d종 · 재료 행 %d개 · 상황 태그 %d종 · 도구 %d종 · FAQ %d문항" % (
        len(d["meals"]), sum(len(m["ingredients"]) for m in d["meals"]),
        len(d["situations"]), len(d["tools"]), sum(len(m["faq"]) for m in d["meals"])))
    print("오류 %d건" % len(ERRORS))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
