# 🥗 먹고 노는 식단연구소 (meal-lab) v7

목적(**건강식 / 다이어트식**) × 재료(**7종**) × 상황·조리도구로 레시피를 골라
1인분 영양·재료 구매 링크·조리 단계(**단계별 타이머**)·준비물·실패 복구·자주 묻는 질문·밀키트까지 한 화면에서 보는 정적 사이트입니다.

- **레시피 118종** (건강식 61 · 다이어트식 57, 7재료)
- **개별 정적 페이지 118장** `recipes/{slug}.html` — Recipe·FAQ·Breadcrumb JSON-LD, OG 태그, 자기 canonical
- **허브 17장** — 목적 2 · 재료 7 · 상황 4 · 도구 4 (`goals/` `ingredients/` `situations/` `equipment/`)
- **다중 필터 + 실시간 검색** — 목적 / 재료(**다중 선택 OR·AND**) / 상황(고단백·혈당저당·저염담백·10분컷) / 도구(프라이팬·에어프라이어·전자레인지·볼노볼) / 정렬
- 빌드 도구 없이 **순수 HTML + CSS + ES6 JS + JSON**. 폴더째 올리면 GitHub Pages / Cloudflare Pages에서 그대로 동작

## 2026-12-06 주간 UX 점검 — 고령 사용자 터치 영역·가독성 보완

일요일 20:00 정기 점검 회차. 라이브 사이트를 390·375·360·320·1440px, 라이트/다크로 열고 sitemap 137 URL과 주요 인터랙션(검색·필터·랜덤·상세·장보기·플래너·타이머)·유튜브/쿠팡 링크를 전수 점검한 뒤, 실제 결함과 작은 불편만 고쳤다.

| 항목 | 내용 |
|---|---|
| 점검 결과 | sitemap 137 URL 200 · 콘솔 오류 0 · 404 0 · 깨진 이미지 0 · 가로 넘침 0(320px 포함) · 첫 페인트 0.31초 · 초기 전송 615KB |
| 문장 잘림 | 모바일 히어로 설명이 "…장보기·주간…"에서 잘리던 것을 문장 축약 + 3줄 허용 + 360px 이하 두 번째 문장 숨김으로 수정 |
| 가독성 | 10px 안팎 라벨(카드 태그 9px·목표 9.5px·쿠팡 버튼 8.5px 등)을 10~11px로 상향 — 10.5px 미만 텍스트 43→20개 |
| 터치 영역 | 필터 칩 35→39 · 카드 별 27→36 · 액션 버튼 39→43 · 인분 ± 30→36 · 장보기/재료 구매 버튼은 보이는 크기 유지 + 세로 터치 영역 확대 · 복사/공유 27→39 · 주간 탭 33→38 |
| 손대지 않은 것 | `css/style.css`와 `index.html` 히어로 문장 한 줄. 생성 블록·데이터 무변경(매일 트렌드 빌드 영향 없음) |
| 검증 | `validate.py` **33,226항목 0실패**(경고 1: 조합별 편차) · 로컬 390px 10페이지 콘솔 0·404 0·깨짐 0·넘침 0 · 320~1440px 히어로 문장 완결 |
| 기록 | `VERIFY_UX_1206.md` (큰 개선 후보 3건 포함) |

## 2026-12-06 트렌드 3종 추가 (115 → 118)

하리보2(@halibo24) 님 개인 비서가 12-06 13:35 전달한 겨울 조림·볶음·면류 3종 — 연근조림 · 오징어볶음 · 들깨 메밀국수(건강식 2 · 다이어트식 1).

| 항목 | 내용 |
|---|---|
| 데이터 | `build_data.py` 에 `meal()` 3건 + 신규 재료 5종(연근·오징어·부추·메밀국수·다시마). `version` 5.5.0 → 5.6.0, `updated` 2026-12-06. 반영 후 건강식 61 : 다이어트식 57 |
| 보정 | 전달문서의 6단계 조리법을 사이트 규격(4단계·단계 컷 4장)으로 합치고, 실패 복구·안전 주의를 각 2개로, 손글 FAQ를 2문항(+영양 자동 1문항)으로 정리했다. 영양은 사이트 식품성분표로 재계산해 카드 문구 숫자를 계산값으로 맞췄다(연근조림 195 kcal, 오징어볶음 279 kcal·단백질 30.7g, 들깨 메밀국수 442 kcal) |
| 알레르기 | `ALLERGEN_MAP` 에 **연체류(오징어)·메밀(메밀국수)** 을 추가했다. 오징어볶음 `대두·연체류·참깨`, 들깨 메밀국수 `대두·메밀·참깨` |
| 사진 | Wikimedia Commons 실사 3장(연근조림 Richy! CC BY-SA 2.0 · 오징어볶음 Tammy Green CC BY-SA 2.0 · 들깨국수 Mobius6 CC BY-SA 4.0). 800×533 WebP(평균 38KB) + OG 600×400, `image_credits.json` 113건, 세 건 모두 `dish__credit` 표기 |
| 태그 | 「연근조림」 `low-sugar`+`low-salt` · 「오징어볶음」 `high-protein`+`low-sugar` · 「들깨 메밀국수」 `low-sugar`. 신규 태그 없음 |
| 영상 | `oembed` 200 3편 — Han’s Kitchen(연근조림) · 영자씨의 부엌(오징어볶음) · 봄날의사장(들깨국수) |
| 문구 | 메인 제목·설명·og:title·twitter:title·본문 카운트를 115 → **118**. 공유 배너는 숫자를 넣지 않는 `main_v5.jpg` 그대로라 다시 그리지 않았다 |
| 검증 | `validate.py` **33,226항목 0실패**(경고 1: 조합별 편차) · sitemap 137 URL · 신규 3종 페이지·사진·OG 200 |

## 2026-12-06 공유 배너에서 레시피 수(숫자) 제거

메인 페이지를 스레드·카톡에 공유할 때 뜨는 OG 이미지의 `115종 무료 식단`을 **숫자 없는 `맞춤 무료 식단`** 으로 바꿨다. 매일 레시피가 늘어날 때마다 배너 숫자가 제목과 어긋나는 일(106종 카드가 남아 있던 문제)을 없애기 위해서다.

| 항목 | 내용 |
|---|---|
| 배너 | `images/og/main_v5.jpg` — 1200×630 · 99KB · 디자인·캐릭터·레이아웃은 v4 그대로, 2행 문구만 `맞춤`(초록) + `무료 식단`(진회색) |
| 참조 | `index.html`·`credits.html`·`preview.html` 의 `og:image`·`twitter:image` → `main_v5.jpg`. v4는 이미 공유된 링크용으로 남겨 둔다(404 방지) |
| 스크립트 | `build_banner.py` 출력 v5 · **레시피 수 인자 제거**. `build_site.py` 기본 og → v5, `build_og.py` keep 목록·`validate.py` 검사 대상 v5 |
| 검증 | `validate.py` 32,333항목 0실패 · 생성 배너 직접 확인(오타·잘림 없음, 600×315 축소에서도 판독) |

## 2026-12-05 트렌드 3종 추가 (112 → 115)

하리보2(@halibo24) 님 개인 비서가 12-05 13:35 전달한 겨울 구이·샐러드·무침 3종 — 갈치 소금구이 · 당근라페 · 콩나물무침(건강식 2 · 다이어트식 1).

| 항목 | 내용 |
|---|---|
| 데이터 | `build_data.py` 에 `meal()` 3건 + 신규 재료 3종(갈치·알룰로스·밀가루). `version` 5.4.0 → 5.5.0, `updated` 2026-12-05 |
| 보정 | 갈치 헤드라인을 "겨울 제철" → **"제철 막바지"**(9~11월 제철, 12월 초는 막바지)로 바로잡고, 콩나물무침 간을 **멸치액젓 3ml → 국간장 2ml**(나트륨 450 → **약 360mg**)로 내려 `low-salt` 기준에 맞췄다 |
| 영양 | 사이트 식품성분표 기준 재계산 — 갈치 소금구이 285 kcal·단백질 28.5g / 당근라페 157 kcal·당류 7.5g / 콩나물무침 135 kcal·단백질 6.8g. 전달문서 값(286·153·155)과 조금 다르며 콩나물 단백질 차이는 사이트 성분표 값(생것 100g 35 kcal·3.0g)이 국가표준(43 kcal·4.66g)보다 낮아 생긴 것이다(VERIFY_1205 참조) |
| 사진 | Wikimedia Commons 실사 3장(갈치 Republic of Korea CC BY-SA 2.0 · 당근라페 건복맘 CC BY 2.0 KR · 콩나물무침 Charles Haynes CC BY-SA 2.0). 800×533 WebP, `image_credits.json` 110건, 세 건 모두 `dish__credit` 저작자·라이선스 표기 |
| 태그 | 「갈치」 `high-protein`+`low-salt` · 「당근라페」 `low-sugar` · 「콩나물무침」 `low-salt`. 신규 태그는 만들지 않았다 |
| 영상 | `oembed` 200 3편 — 자유인TV(갈치) · 요리하는 장보고_저당 집밥(당근라페) · 요리왕비룡 셰프TV(콩나물무침) |
| 문구 | 메인 제목·설명·og:title·twitter:title·본문 카운트를 112 → **115**, 공유 배너 `images/og/main_v4.jpg`도 "115종 무료 식단"으로 다시 그렸다 |
| 검증 | `validate.py` **32,333항목 0실패** · sitemap 134 URL · 라이브 신규 3종 페이지·이미지 200 |

## 2026-12-04 트렌드 3종 추가 (109 → 112)

하리보2(@halibo24) 님 개인 비서가 12-04 13:40 전달한 겨울 국물·전골 3종 — 콩비지찌개 · 소고기 샤브샤브 · 북엇국(건강식 2 · 다이어트식 1).

| 항목 | 내용 |
|---|---|
| 데이터 | `build_data.py` 에 `meal()` 3건 + 신규 재료 5종(콩비지·북어채·유자청·청양고추·물). `version` 5.3.0 → 5.4.0, `updated` 2026-12-04 |
| 영양 | 자체 식품성분표(식약처·농진청) 기준 재계산 — 콩비지찌개 364 kcal·단백질 28.7g / 소고기 샤브샤브 310 kcal·36.0g / 북엇국 325 kcal·36.9g. 전달문서의 콩비지 55 kcal·북어 267 kcal는 성분표 1차값과 달라 65 kcal·339 kcal로 바로잡았다 |
| 사진 | Wikimedia Commons 실사 3장(콩비지찌개 차차PD CC BY 4.0 · 샤브샤브 Teacher83 CC BY-SA 3.0 · 북엇국 국립국어원 CC BY-SA 2.0 KR). 800×534 WebP, `image_credits.json` 107건, 세 건 모두 `dish__credit` 저작자·라이선스 표기 |
| 태그 | 「콩비지찌개」 `high-protein`+`low-sugar` · 「샤브샤브」 `high-protein`+`low-salt` · 「북엇국」 `high-protein`+`low-salt`. 샤브샤브는 유자청 5g의 첨가당 2.9g 때문에 사이트 `low-sugar` 기준(첨가당 없이)에 맞지 않아 `low-salt`로 달았다 |
| 영상 | `oembed` 200 3편 — 쿡피아 Cookpia(비지찌개) · 부산아지매레시피(샤브샤브) · 엄마의손맛(북어국) |
| 문구 | 메인 제목·설명·og:title·twitter:title·본문 카운트를 109 → **112**, 공유 배너 `images/og/main_v4.jpg`도 "112종 무료 식단"으로 다시 그렸다(직전 회차에 109 배너를 `main_v4_109.jpg`로만 남겨 실제 og:image는 106종이던 것을 함께 바로잡음) |
| 검증 | `validate.py` **31,527항목 0실패**(경고 1: 조합별 편차) · sitemap 131 URL · 라이브 신규 3종 페이지·이미지 200 |

## 2026-12-03 트렌드 3종 추가 (106 → 109)

하리보2(@halibo24) 님 개인 비서가 전날 저녁에 조사·전달한 12월 초 트렌드 3종 — 양배추 스테이크 · 고구마 닭가슴살 샐러드 · 들깨 버섯 덮밥.

| 항목 | 내용 |
|---|---|
| 데이터 | `build_data.py` 에 `meal()` 3건 + 신규 재료 6종(버터·홀그레인 머스터드·느타리버섯·깻잎·들깨가루·다시마물)을 식품성분표 값으로 추가. `version` 5.2.0 → 5.3.0, `updated` 2026-12-03 |
| 사진 | Wikimedia Commons·Flickr 실사 3장(양배추 스테이크 Andy Li CC0 · 고구마 샐러드 jules:stonesoup CC BY 2.0 · 들깨 버섯밥 Sungmin Yun CC BY-SA 2.0). 800×534 WebP 경량화, `image_credits.json` 104건 |
| 출처 표기 | `credits.html` 104장 + **CC BY·CC BY-SA 사진은 레시피 사진 아래에 저작자·라이선스를 한 줄로 표기**(`image_credits.json`의 `credit` 값 → `dish__credit`) |
| 태그 | `low-sugar`+`low-salt`(양배추·들깨) · `high-protein`+`low-salt`(고구마 샐러드). 신규 태그는 만들지 않음 |
| 영상 | `oembed` 200 3편 — 성시경(양배추 스테이크) · bububap(고구마 닭가슴살 샐러드) · 한의사의 건강한식탁(들깨버섯덮밥) |
| 문구 | 메인 제목·설명·og:title·배너 카피를 106 → **109** 로 갱신(동적 카운트는 `len(meals)`), `preview.html` 재생성 |
| 검증 | `validate.py` **30,520항목 0실패**(경고 1: 조합별 편차) · 라이브 sitemap 128 URL 200 · 신규 3종 이미지·OG 200 |

## 2026-12-02 건강식 3종 추가 (103 → 106)

하리보2(@halibo24) 님 개인 비서가 조사·전달한 건강식 트렌드 3종 — 콜리플라워 김치볶음밥 · 렌틸콩 수프 · 리코타 치즈 샐러드(모두 건강식).

| 항목 | 내용 |
|---|---|
| 데이터 | `build_data.py` 에 `meal()` 3건 + 신규 재료 13종(콜리플라워·훈제 닭가슴살·참치액·식용유·렌틸콩·파프리카가루·큐민·리코타 치즈·루콜라·피스타치오·레몬즙·발사믹 식초·꿀)을 식품성분표 값으로 추가. `version` 5.1.0 → 5.2.0 |
| 사진 | Pexels 실사 3장(김치볶음밥 Nadin Sh · 렌틸콩 수프 Alesia Kozik · 리코타 샐러드 Gonzalo Mendiola). 800×534 WebP 경량화, `image_credits.json` 101건 |
| 태그 | `high-protein`+`low-sugar`(콜리플라워) · `low-salt`(렌틸콩) · `low-salt`+`ten-min`(리코타). 신규 태그는 만들지 않음 |
| 영상 | `oembed` 200 3편 — KBS Entertain(콜리플라워김치볶음밥) · Galaxy recipe(렌틸콩스프) · 냉털다이닝(리코타치즈루꼴라샐러드) |
| 검증 | `validate.py` **29,564항목 0실패**(경고 1: 조합별 편차) · 로컬 브라우저 점검(390px 카드·상세·개별 페이지) 콘솔오류 0·이미지 깨짐 0·가로 넘칩니다 0 |

## 2026-11-30 트렌드 3종 추가 (100 → 103)

`빌드 도구로 넣은 추가분` — 마녀스프 다이어트 · 곤약면 파스타 · 오이 김밥(모두 다이어트식).

| 항목 | 내용 |
|---|---|
| 데이터 | `build_data.py` 에 `meal()` 3건 + 신규 재료 9종(실곤약면·칵테일새우·파르미지아노 치즈·바질·사과·토마토퓨레·김밥용 김·월계수잎·식초)을 식품성분표 값으로 추가. `version` 5.0.0 → 5.1.0 |
| 사진 | Wikimedia Commons 실사 3장(마녀스프 CC BY-SA 4.0 Silar · 곤약면 CC BY-SA 2.0 Craig Dugas · 김밥 CC0 changupn). 800×534 경량화, `image_credits.json` 98건 |
| 영상 | `oembed` 200 3편 — 므나므나(마녀스프) · 최블링의 다이어트키친(곤약파스타) · 찜밥상(오이김밥) |
| 제휴 | 재료 행 692개 전부 `rocket_wow + salePriceAsc + lptag=AF4983873`, 신규 밀키트 3종도 같은 파라미터의 검색 링크 |

## v7에서 더한 것 (100종 확장 · 신규 58종 실사·실영상·실링크)

| # | 기능 | 구현 |
|---|---|---|
| 1 | **레시피 100종** | 건강식 50 + 다이어트식 50. 신규 58종은 닭고기 10 · 돼지소고기 8 · 생선 8 · 달걀 8 · 두부콩 8 · 요거트 8 · 버섯채소 8. 모든 항목이 v6 스키마(영양·타이머·준비물·복구·주의·알레르기·팩 환산·FAQ)를 그대로 갖춤 |
| 2 | **신규 실사 사진 58장** | Wikimedia Commons의 CC0·PD·CC BY·CC BY-SA만 사용. 후보 컨택트시트 육안 선별 → 3:2 크롭(1000×667, 목록은 900×600로 경량화) → `image_credits.json` 98건 · `credits.html` 98장 |
| 3 | **유튜브 실영상 103/103** | `data/youtube_links.json` 신규 58편 추가, `oembed` 200 확인 |
| 4 | **쿠팡 파트너스 실링크 103/103** | 밀키트 103종은 `link.coupang.com` 단축 링크(신규 3종은 같은 파라미터의 검색 링크), 재료 행 692개는 전부 `lptag=AF4983873` 추적 태그가 붙은 검색 링크 |
| 4-1 | **재료 658행 로켓배송 최저가 링크** | 주재료·부재료·양념 구분 없이 전 행에 `filterType=rocket_wow`(로켓배송) + `sorter=salePriceAsc`(낮은가격순) + `lptag=AF4983873`. 쿠팡 파트너스 간편 링크는 검색 URL의 정렬·필터 파라미터를 떨어뜨려서(302 목적지에 `sorter`·`filterType` 없음) 추적 파라미터를 붙인 직접 URL을 쓴다 |
| 5 | **검증** | `validate.py` **28,268항목 0실패**(경고 1: 조합별 편차). 라이브: sitemap 122 URL 200 · 콘솔오류 0 · 이미지 깨짐 0, 건강식 50·다이어트식 53 카운트 확인. 기록 `VERIFY_100.md`·`VERIFY_103.md` |

## v6에서 더한 것 (첫 로딩 1초 컷 · 실제 제휴 링크)

| # | 기능 | 구현 |
|---|---|---|
| 1 | **첫 화면 즉시 렌더** | `build_site.py` 가 `index.html` 의 `<!-- firstcards -->` 블록에 기본 목적(건강식) 카드 6장을 **정적 HTML로 프리렌더**하고, `<!-- lightindex -->` 블록에 **경량 인덱스**(42종 × 11필드 ≒ 8KB)를 `window.__MEAL_INDEX__` 로 인라인한다. `app.js` 는 `data/meals.json`(357KB) fetch 전에 이 인덱스로 카드를 먼저 그리고, 데이터가 오면 필터·찜·플래너까지 붙은 정식 카드로 다시 그린다. 실측 첫 카드 표시 **PC 122ms · 모바일 111ms**(GitHub Pages, TTFB 97ms) |
| 2 | **8초 타임아웃 + 다시 시도** | `AbortController` 로 8초에 끊고, 실패하면 결과 영역 위에 안내 + `다시 시도` 버튼(`#loadError`). 실패해도 경량 인덱스 카드는 그대로 남아 레시피 페이지로 이동할 수 있다. 정지 응답 실측 **8.8초에 안내 표시**, 재시도 후 정상 로드 확인 |
| 3 | **유튜브 실영상 42종** | `data/youtube_links.json` 42종 전부 **oembed 200 확인**. `build_data.py` 의 `apply_affiliate_links()` 가 `youtube{id,title,channel}` 를 meals.json 에 합친다 |
| 4 | **쿠팡 파트너스 실링크** | `data/coupang_links.json` — **밀키트 42/42**, **주요 재료 17키(85행)** 를 `partners.coupang.com` 간편 링크로 생성(PID `AF4983873`). 단축 링크는 `302 → coupang.com/np/search?...&lptag=AF4983873` 로 추적 파라미터까지 확인. 대가성 문구 `이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.` 를 `buy.disclosure` 로 모든 레시피 페이지에 표기 |
| 5 | **검증** | `validate.py` **11,996항목 0실패**. 라이브: sitemap 61페이지 크롤 → 404·콘솔오류 0, 이미지 깨짐 0, 허브 정적 21장 즉시 표시 |

> 링크 데이터는 `data/youtube_links.json` · `data/coupang_links.json` 만 고치고 `python3 tools/build_data.py && python3 tools/build_site.py` 를 다시 돌리면 페이지 전체에 반영된다(파일이 없으면 조용히 건너뛴다).

## v5에서 더한 것 (모바일 UX · 계량 · 비공개 집계)

| # | 기능 | 구현 |
|---|---|---|
| 1 | **모바일 첫 화면 정리 + 원버튼 추천** | `상황·도구` 상세 필터를 모바일에서 **기본 접힘**(`상세 필터 펼치기` 토글, 선택값이 있으면 자동 펼침)으로 내리고, PC(≥700px)는 그대로 펼침. 필터 줄을 라벨+가로스크롤 한 줄로 압축해 390px 화면에서도 첫 카드 사진이 바로 보임(첫 카드 y≈590px). 목록 카드 배지는 **핵심 2개**만. 상단 **`🎲 오늘 딱 하나 추천`** 버튼은 지금 목적(건강식/다이어트식) 안에서 직전과 다른 레시피를 골라 상세를 바로 연다 |
| 2 | **가정용 계량 병기** | 재료 줄에 `5ml (1작은술)` · `15ml (1큰술)` · `10g 다진 마늘 (2작은술)` · `100ml (½종이컵)`처럼 **숟가락·종이컵 환산을 자동 병기**. 1큰술 15ml · 1작은술 5ml · 종이컵 200ml, 가루·다진 양념은 1큰술 기준 무게(다진 마늘 15g·고춧가루 8g·통깨 9g·미소·겨자 15g)로 계산하고, 인분을 바꾸면 환산도 같이 늘어난다. 정확히 안 떨어지면 `약 ⅔작은술`처럼 앞에 `약` |
| 3 | **찜 · 해 먹었어요 · 퀵 바 · 공유** | 레시피마다 `⭐ 찜하기` / `✅ 해 먹었어요`(localStorage, 앱·정적 페이지 공유) + 결과 상단 `⭐ 찜한 요리만` 필터 칩. 모바일 하단 고정 **퀵 바(`📅 식단 N`·`🛒 장보기 N`·`⭐ 찜 N`)** 로 플래너·장보기로 바로 점프(카운트 실시간). 상세에 `🔗 레시피 공유`(Web Share API → 없으면 클립보드), 장보기 패널은 `복사`·`공유` 두 버튼 — 복사문은 카톡 붙여넣기용으로 식단 이름·팩 환산까지 포함 |
| 4 | **비공개 실사용자·구매 클릭 집계** | `site.analytics.ga4Id/clarityId` 가 **비어 있으면 완전 무동작**(외부 스크립트·네트워크·콘솔 0). 값을 채우면 `js/analytics.js` 가 GA4·Clarity를 그 계정으로만 켜고 `page_view`·`view_recipe`·`search`·`affiliate_click(platform=coupang|connect|mealkit, recipe_id, item_name)`·`add_planner`·`start_cook_mode` 를 보낸다. **일반 사용자 화면에는 방문자 수·클릭 통계·관리자 버튼이 하나도 없다** |
| 5 | **검증 확장** | `validate.py` 11,725항목(계량 재계산·집계 설정·v5 UI 포함), `verify_browser.py` 61페이지 + v5 인터랙션(접힘/펼침·랜덤·계량 1·3인분·찜/해먹음 저장·퀵 바 점프·공유 payload·집계 이벤트) 전항목 통과 |

---

## v4에서 더한 것 (사용자 개선점 6종)

| # | 기능 | 구현 |
|---|---|---|
| 1 | **단계별 원터치 타이머 + 조리 모드** | 조리법 문장에서 시간을 뽑아 `steps[i].timer`(초)로 저장, 42종 합계 **81개 타이머**. 단계마다 `⏱ 3분` 버튼 — 시작·일시정지·초기화, 완료 시 비프음(WebAudio)·진동·화면 강조. `조리 모드`는 큰 글씨 1단계씩 이전/다음 + 타이머 + `navigator.wakeLock` 화면 꺼짐 방지(미지원·거부 시 안내 문구로 대체) |
| 2 | **준비물 체크리스트 + 검수 표기** | 42종 × 3~8개(**256개**) `kit`. 실제 단계 문장의 동작(냄비·팬·찜기·믹서·체…)과 재료에서 뽑아 레시피마다 다르게 구성. 체크 상태는 `localStorage`에 저장. 영양 섹션에 `영양 계산: 국가표준식품성분표 10개정 · 업데이트 2026-11-30` 한 줄 |
| 3 | **실패 복구 + 안전 주의** | 42종 × 2개씩 **rescue 84 · caution 84**. `짜졌을 때`, `되직할 때`, `탈 것 같을 때`, `덜 익었을 때` 등 상황과 대처, 화상·식중독·알레르기 주의 |
| 4 | **장보기 팩 환산 + 줄별 제휴 버튼 + 주간 플래너** | `600g 1팩` 같은 마트 단위를 파싱해 `약 1팩(600g)`로 환산(팩 환산 가능 30개 재료 행). 장보기 줄마다 `쿠팡`·`커넥트` 소형 버튼. 플래너는 **오늘 + 월~일 7일 탭**, 주간 보기에서는 7일치 식단을 합산해 장보기 목록을 만들고 `localStorage`에 저장 |
| 5 | **재료 다중 선택 + 알레르기 자동 배지** | 재료 칩 다중 선택, 2개 이상이면 `하나라도(OR)` / `모두(AND)` 전환. 재료명 기반 알레르기(달걀·대두·우유·생선·견과류·밀·참깨·토마토·돼지고기·소고기·닭고기·귀리·겨자·셀러리)를 상세에 자동 표시 |
| 6 | **초성·동의어·오타 보정 검색** | `ㄷㅂ` → 두부, `계란` → 달걀, `삼겹살` → 돼지고기, `에어후라이` → 에어프라이어. 초성은 단어 첫머리 매칭, 오타는 **정확·동의어 결과가 하나도 없을 때만** 1글자 허용(불고기↔소고기 오검색 방지). 일치도 가중치로 정렬 |

---

## 1. 파일 구조

```
meal-lab/
├── index.html                 메인 (필터·검색·카드 그리드·상세 뷰·플래너)  ← catalog 블록은 빌드가 갱신
├── recipes/{slug}.html        레시피 112장 (자동 생성)
├── recipes/index.html         전체 레시피 목록 (자동 생성)
├── goals/{id}.html            목적 허브 2장 (자동 생성)
├── ingredients/{id}.html      재료 허브 7장 (자동 생성)
├── situations/{id}.html       상황 허브 4장 (자동 생성)
├── equipment/{id}.html        조리도구 허브 4장 (자동 생성)
├── sitemap.xml · robots.txt   자동 생성 (site.baseUrl 기준)
├── css/style.css              디자인 토큰 + v3 카드·필터·상세·허브 + v4 타이머·조리 모드·준비물·플래너 + v5 퀵 바·찜·계량
├── js/app.js                  메인 앱 (필터·검색·상세·플래너·장보기·localStorage·랜덤·계량)
├── js/widgets.js              공용 조리 도우미 (타이머·조리 모드·화면 꺼짐 방지·준비물 체크·찜/해먹음·공유)
├── js/analytics.js            비공개 집계 (GA4·Clarity 슬롯, ID 비면 완전 무동작)
├── data/meals.json            ★ 모든 콘텐츠 (생성물)
├── images/dishes/{slug}.webp   대표 요리 사진 103장 (800×534 · 3:2 · WebP q65 · 무료 라이선스 실사 98 + 자체 생성 5)
├── images/og/{slug}.jpg       og:image 공유 썸네일 103장 + main.jpg (600×400 · JPEG q55 · 카카오톡용)
├── images/steps/{slug}-{1..4}.webp  레시피 전용 조리 단계 컷 56장 (480×320 · WebP)
├── images/steps/shared/{동작}.webp  공용 조리 동작 컷 12장 (480×320 · WebP)
├── preview.html               단일 파일 빌드 (서버 없이 열기, 8.8MB)
├── tools/build_data.py        meals.json 생성기 (영양 계산·타이머·준비물·복구/주의·팩 환산·알레르기)
├── tools/build_site.py        정적 페이지·sitemap 생성기 (시작 시 build_og 로 OG JPEG 자동 생성)
├── tools/build_og.py          og:image 용 600×400 JPEG 생성·고아 삭제
├── tools/gen_images.py        이미지 생성 (images CLI, 중단 후 재개 가능)
├── tools/optimize_images.py   원본 PNG → 웹용 JPEG
tools/convert_webp.py          웹용 JPEG → WebP 경량화 (800×534 / 480×320, 파일이 크면 품질 자동 하향)
├── data/image_credits.json    실사 사진 출처·라이선스·원본 URL
├── tools/photo_search*.py     Commons·Pexels 실사 사진 검색·후보 수집
├── tools/photo_apply*.py      선별 사진 1800px 다운로드 → 1000×667 크롭·저장
├── tools/build_preview.py     index+css+js+json+이미지 → preview.html
├── tools/validate.py          데이터·페이지 전수 검사 (28,275항목)
├── tools/verify_browser.py    브라우저 전수 검증 + 스크린샷
└── tools/screens.py           화면 캡처만 빠르게 (개발용)
```

> ⚠️ 조리도구 허브 URL은 `equipment/` 입니다. 소스 폴더 `tools/`(빌드 스크립트)와 URL이 겹치지 않게 분리했습니다.

## 2. 빌드 순서

```bash
python3 tools/build_data.py      # 1) data/meals.json 생성 (영양·타이머·준비물·복구/주의·팩 환산)
python3 tools/build_site.py      # 2) 레시피 42 + 허브 17 + sitemap + robots + index catalog
python3 tools/build_preview.py   # 3) 단일 파일(preview.html) — 필요할 때만
python3 tools/validate.py        # 4) 전수 검증 (exit 1 이면 실패)
```

배포 도메인을 바꿀 때는 `tools/build_data.py` 의 `site.baseUrl` 한 곳만 고치고 1·2번을 다시 실행합니다.
(현재 값 `https://slwl120001-arch.github.io/meal-lab` — GitHub Pages 공개 주소. canonical·OG·sitemap이 모두 이 값을 씁니다.)

## 3. 배포

| 방법 | 절차 |
|---|---|
| **Cloudflare Pages** | 빌드 명령 없음, 출력 디렉터리를 이 폴더로 지정 |
| **GitHub Pages** | 저장소에 이 폴더 내용을 올리고 Settings → Pages → Branch `main` / `/root` · 공개 주소 <https://slwl120001-arch.github.io/meal-lab/> |
| **로컬 확인** | `cd meal-lab && python3 -m http.server 8000` → <http://localhost:8000> |
| **서버 없이** | `preview.html` 더블클릭 (데이터·사진이 파일 안에 들어 있음) |

## 4. 레시피를 늘리는 법 (100종 확장 대비)

개수는 코드에 고정돼 있지 않습니다. `tools/build_data.py` 의 `meal(...)` 호출만 늘리면
데이터·목록·허브·sitemap·검증이 모두 같은 규칙으로 따라갑니다.

```python
meal(
    "chicken", "health", "chicken-coconut-curry",       # 재료, 목적, slug(URL·이미지 파일명)
    "닭가슴살 코코넛 카레",                              # name (2~3어절·16자 이내, 검색어형)
    "닭가슴살 코코넛 카레 & 잡곡밥",                     # subtitle (상세 이름, 중복 금지)
    "한 냄비 20분, 향신료로 짠맛을 줄인 한 끼",          # headline
    "20분", "쉬움",
    ["high-protein", "low-sugar"], ["pan"],              # 상황 태그 / 조리도구
    [("닭가슴살", 130, "닭가슴살 600g 1팩"), ...],        # (재료명, 1인분 g/ml, 마트 단위)
    [핵심 3, ...], [조리 4단계, ...], [팁 3, ...],
    [{"q": "...", "a": "..."}, {"q": "...", "a": "..."}],  # FAQ 2개 (영양 FAQ 1개는 자동)
    swap=["..."],                                        # 선택
    yt={"id": "", "channel": "", "title": "", "timestamps": []},  # 선택
)
```

그리고 `IMAGES` 에 대표 사진 alt + 단계 컷 4개를 적습니다.
v4에서 새 레시피가 자동으로 받는 것은 아래와 같습니다.

| 항목 | 규칙 |
|---|---|
| `steps[i].timer` | 문장의 `N분`·`N초`·`N시간`을 초로 환산. `3분씩`은 한 면 기준, `2분 볶다가 30초 더`는 합산 |
| `kit` | 단계 문장의 도구(냄비·팬·에어프라이어·전자레인지·찜기·믹서·체)와 재료(달걀·물·밥)를 보고 3~8개 |
| `pack` | 마트 단위 문자열(`600g 1팩`, `1kg`)을 파싱해 팩 수 환산용으로 저장 |
| `allergens` | 재료명 → 알레르기 표시명 매핑으로 자동 판정 |
| `rescue` / `caution` | **자동이 아님** — 아래 `RESCUE` / `CAUTION` 딕셔너리에 slug별로 적는다(검증기가 1~2개를 요구) |

- `RESCUE` 는 `(상황, 대처)` 튜플 1~2개, `CAUTION` 은 주의 문장 1~2개입니다.
- `"own": True` 를 넣으면 `images/steps/{slug}-{n}.webp` 전용 컷을 씁니다(지금은 기존 14종).
- 그 외에는 `images/steps/shared/{동작}.webp` 12종을 조리 단계에 맞춰 매칭합니다 → **새 레시피마다 단계 컷 4장을 만들지 않아도 깨지는 이미지가 0건**입니다.
- 새 재료(식품)를 쓰면 `FOOD`(100g당 kcal·단백질·지방·탄수·당류)에 값을 추가합니다. 검증기가 이 표로 영양을 다시 계산해 저장값과 대조합니다.

### 태그·FAQ·영양 검증 규칙 (자동)

| 태그 | 검증기가 요구하는 조건 |
|---|---|
| `high-protein` 고단백 | 1인분 단백질 ≥ 20g |
| `low-sugar` 혈당·저당 | 첨가당(설탕·물엿·꿀·매실청·올리고당) 없음 + 당류 ≤ 8g |
| `low-salt` 저염·담백 | 김치 없음 + 간장·미소 ≤ 6 + 소금 약간 |
| `ten-min` 10분 컷 | `time` 이 5·8·10분 |
| FAQ | 레시피마다 2~3개 (마지막 1개는 열량·단백질·당류 자동 문항) |
| 타이머 | 시간 언급이 있는 단계에는 반드시 `timer`(5초~60분) |
| 준비물 | 3~8개, 중복 0, 재료명이 아닌 도구·용기 |
| 복구/주의 | rescue 1~2 · caution 1~2, 대처 문장 15자 이상 |

## 5. SEO 구성

| 항목 | 내용 |
|---|---|
| 개별 URL | `recipes/{slug}.html` — 레시피 1종 = HTML 1장 (JS 없이도 전체 내용 표시) |
| title | `{요리명} 레시피 — {목적} {kcal}kcal·{시간}` |
| description | 부제 + 열량·단백질·당류 + 태그 (60~160자) |
| canonical / OG | 페이지마다 자기 URL·이미지. og:image 는 카톡·SNS용 `images/og/{slug}.jpg`(600×400 JPEG q55), 본문 사진은 WebP |
| JSON-LD | `Recipe`(재료·단계·영양·시간) + `FAQPage`(2~3문항) + `BreadcrumbList` |
| 허브 | 목적·재료·상황·도구별 `CollectionPage` + `ItemList` + `FAQPage` |
| 내부 링크 | 레시피 ↔ 허브(빵부스러기·태그) ↔ 관련 레시피 3장, 메인 하단 전체 목록 |
| sitemap | 122개 URL(메인·목록·레시피 103·허브 17) + lastmod |
| robots | 전체 허용 + sitemap 위치 |
| 메인 | `WebSite` + `SearchAction`, 하단 크롤러용 전체 목록(스크립트 없이 링크 노출) |

## 6. 검증

```bash
python3 tools/validate.py        # 데이터·이미지·페이지·링크·JSON-LD·계량/집계·OG 썸네일 전수 (28,625항목)
python3 tools/verify_browser.py  # 61페이지 순회 + 메인 인터랙션 + v5 기능 + 스크린샷
```

`verify_browser.py` 실행에는 Chromium 라이브러리·폰트 경로가 필요합니다.

```bash
LD_LIBRARY_PATH=/workspace/.browserlibs/usr/lib/x86_64-linux-gnu \
FONTCONFIG_FILE=/workspace/.fonts/fonts.conf \
python3 tools/verify_browser.py
```

최근 결과는 `VERIFY.md`에 있습니다.

## 7. 영양 수치 기준

- 100g당 성분: 농촌진흥청 국가표준식품성분표(10개정)·식약처 식품영양성분 DB
- 비타민D: 농촌진흥청 보도자료(2018-06-20) **가식부 60g 기준** — 달걀 13μg, 연어 20μg
- 기준량: 「2025 한국인 영양소 섭취기준」 비타민D 충분섭취량 10μg(12~64세), 상한 100μg
- 표시값은 1인분 **조리 전 원료 중량**으로 계산한 추정값이며, 상세·개별 페이지에 `영양 계산: 국가표준식품성분표 10개정 · 업데이트 2026-11-30`으로 표기합니다.

## 8. 제휴 링크 (수익화 스위치)

| 위치 | 필드 | 비어 있을 때 | 채우면 |
|---|---|---|---|
| 각 재료 | `coupangUrl` | 기본 검색 템플릿(`buy.coupangUrl`)으로 이동 — 로켓배송·낮은가격순·`lptag` 포함 | 재료 전용 링크(그대로 사용) |
| 각 재료 | `connectUrl` | 네이버 쇼핑 검색으로 이동, 배지 '연결 대기' 톤 | 쇼핑커넥트 링크(배지 진하게, `rel="sponsored"`) |
| 장보기 줄 | 위 두 필드 | `쿠팡`·`커넥트` 소형 버튼 | 같은 링크를 소형 버튼으로 |
| 각 레시피 | `mealkit.url` | 네이버 쇼핑 검색 + '링크 준비 중' | 밀키트 링크(CTA 활성) |

쿠팡 링크는 `lptag`가 붙어 있으면 재료 전용 링크든 검색 템플릿이든 같은 제휴 링크로 보고 `rel="sponsored"`·진한 배지를 쓴다(예전에는 20키만 진했고 나머지 457행은 '연결 대기' 톤이었다). 네이버 커넥트 링크는 아직 검색 템플릿뿐이라 '연결 대기' 톤 그대로다.

## 9. 유튜브 참고 영상 슬롯

레시피 객체의 `youtube` 는 `{id, channel, title, timestamps[]}` 입니다.

- `id` 가 있으면: 상세 페이지·허브 카드에서 "참고 영상 · 유튜브에서 열기" 카드 + 타임스탬프 칩(`watch?v=ID&t=초`)
- `id` 가 비면: "슬롯 준비 중" 안내 + 유튜브 검색 링크 (빈 카드·깨진 임베드 없음)
- 지금은 백종원 두부조림, 김현옥 닭가슴살 스테이크 등 **oembed로 존재를 확인한 2편**만 채워져 있습니다.

## 10. 접근성·호환

- 모바일 우선 반응형(390 / 700 / 940 / 1280), 키보드 포커스 표시, `aria-pressed`·`aria-live`
- 타이머·조리 모드는 버튼(키보드 조작 가능), 조리 모드는 `Esc` 닫기·`←/→` 단계 이동
- 화면 꺼짐 방지: `navigator.wakeLock`(https·localhost). 미지원·거부 브라우저에는 안내 문구를 보여 주고 나머지 기능은 그대로 동작
- 알림음은 사용자가 타이머를 누른 뒤(사용자 제스처) WebAudio로 재생, `navigator.vibrate`가 있으면 함께 진동
- 사진 `alt`·`width/height`, 대표 컷 `fetchpriority="high"`, 나머지 `loading="lazy"`
- `prefers-color-scheme` 다크모드, `prefers-reduced-motion` 존중
- 최신 Chrome·Safari·Edge·삼성 인터넷 기준 (fetch + ES6). `preview.html`은 `file://`에서도 동작
- 모바일 하단 퀵 바는 손가락 44px 안팎, `env(safe-area-inset-bottom)` 반영. 찜·해 먹었어요·공유 버튼은 `aria-pressed`로 상태를 알린다

## 11. 비공개 집계 — GA4 · Clarity 슬롯

목적은 **정규 님 계정에서만** 실사용자·구매 클릭을 보는 것이고, 사이트 화면에는 아무것도 드러내지 않는다.

| 위치 | 값 |
|---|---|
| `data/meals.json` → `site.analytics.ga4Id` | GA4 측정 ID(`G-XXXXXXXXXX`). 기본 `""` |
| `data/meals.json` → `site.analytics.clarityId` | Microsoft Clarity 프로젝트 ID. 기본 `""` |

- 두 값이 **비어 있으면** `js/analytics.js` 는 외부 스크립트를 넣지 않고 네트워크 요청도, 콘솔 출력도 없다. 이벤트는 메모리 기록만 남는다.
- 값을 채우고 `build_data.py → build_site.py` 를 다시 돌리면 정적 페이지에는 `window.MEAL_ANALYTICS`, 메인 앱에는 `DATA.site.analytics` 로 설정이 들어가 GA4·Clarity가 켜진다.
- 보내는 이벤트: `page_view`(페이지뷰) · `view_recipe`(상세 조회) · `search`(검색어·결과 수) · `affiliate_click`(`platform`=coupang|connect|mealkit, `recipe_id`, `item_name`) · `add_planner`(식단 담기·끼니·인분·오늘/요일) · `start_cook_mode`(조리 모드).
- 제휴 클릭은 `data-aff` 속성 위임으로 앱·정적 페이지 모두 같은 규칙으로 잡는다(`js/analytics.js`).
- 화면·UI에는 방문자 수·클릭 통계·관리자 버튼이 없다(`validate.py`·`verify_browser.py`가 문구·스크립트 삽입 여부를 검사).
