# meal-lab 112종 업데이트 검증 기록 (2026-12-04)

하리보2(@halibo24) 님의 개인 비서가 12-04 13:40에 전달한 겨울 국물·전골 3종을 `build_data.py` 원본 스키마로 반영했다.
기존 109종 → **112종**(건강식 57 · 다이어트식 55). `version` 5.3.0 → **5.4.0**, `updated` 2026-12-04.

## 1. 추가한 레시피

| slug | 요리명 | 목적·재료 | 시간 | 영양(1인분) | 태그 | 도구 |
|---|---|---|---|---|---|---|
| `kongbiji-jjigae` | 콩비지찌개 | 건강식 · 두부콩 | 20분 | 364 kcal · 단백질 28.7g · 지방 17.7g · 탄수 24.9g · 당류 5.7g | 고단백 · 혈당저당 | 프라이팬 |
| `beef-shabu-shabu` | 소고기 샤브샤브 | 다이어트식 · 돼지소고기 | 25분 | 310 kcal · 단백질 36.0g · 지방 9.0g · 탄수 20.2g · 당류 8.5g | 고단백 · 저염담백 | 프라이팬 |
| `bugeo-guk` | 북엇국 | 건강식 · 연어생선 | 25분 | 325 kcal · 단백질 36.9g · 지방 13.6g · 탄수 13.5g · 당류 4.3g | 고단백 · 저염담백 | 프라이팬 |

- 신규 재료 5종을 `FOOD`(100g당)에 추가: 콩비지 65 kcal·단백질 6.0g / 북어채 339 kcal·73.2g·지방 3.1g / 유자청 251 kcal·당류 58.8g / 청양고추 29 kcal / 물 0. 값은 식약처 식품영양성분DB(콩비지·유자청·북어 제품·성분표 평균)와 농촌진흥청 국가표준식품성분표(북어 말린 것, 유자청) 100g 기준이다.
- 전달문서의 영양값과 달라진 곳 2건 — **콩비지 100g 55 kcal·단백질 4.0g → 65 kcal·6.0g**, **북어 100g 267 kcal → 339 kcal(단백질 73.2g 유지)**. 55×2.5=137.5 kcal로는 문서의 단백질 22.1g과 열량이 서로 맞지 않았고, 북어 267 kcal는 단백질 73g(292 kcal)보다 낮아 성립하지 않는다. 사이트 기준으로 다시 계산해 콩비지찌개 351→**364 kcal·단백질 22.1→28.7g**, 북엇국 296→**325 kcal·단백질 36.1→36.9g**이 됐고, 헤드라인·하이라이트·팁·FAQ·대체 팁의 숫자를 모두 이 값으로 맞췄다.
- 소고기 샤브샤브는 사이트 `소고기 우둔` 값(135 kcal·단백질 21g)으로 계산해 317→**310 kcal·34.2→36.0g**.
- **태그 1건 변경**: 전달문서는 샤브샤브를 `high-protein`+`low-sugar`로 적었지만, 유자청 5g에서 첨가당 2.9g이 나와 사이트 `low-sugar` 기준(첨가당 없이 당류 8g 이하)에 맞지 않는다. `high-protein`+`low-salt`(간장 6ml·김치 없음·국물 무간)로 달았다.
- 3종 모두 4단계 조리법 + 단계 타이머(콩비지 5:00·4:00·5:30·3:00 / 샤브샤브 10:00·—·5:00·1:15 / 북엇국 0:10·3:00·13:00·1:00), 준비물 7~8개, 실패 복구 2개, 안전 주의 2개, FAQ 2문항(+자동 영양 문항), 대체 팁 3개.
- 검색 동의어 3조 추가(콩비지·비지찌개 / 샤브샤브·유자폰즈 / 북엇국·황태국).

## 2. 이미지 (AI 생성 없음 · 전부 실사)

| slug | 출처 | 라이선스·저작자 | 원본 | 파일 |
|---|---|---|---|---|
| `kongbiji-jjigae` | Wikimedia Commons `Biji-jjigae 1.jpg` | CC BY 4.0 · 차차PD | 1280×720 | 800×533 · 37KB |
| `beef-shabu-shabu` | Wikimedia Commons `A portion of Korean Shabu-Shabu.jpg` | CC BY-SA 3.0 · Teacher83 | 1888×2648 | 800×533 · 31KB |
| `bugeo-guk` | Wikimedia Commons `Bugeo-guk 2.jpg` | CC BY-SA 2.0 KR · 국립국어원 | 1207×1207 | 800×533 · 11KB |

- 라이선스·저작자는 Commons API `extmetadata`로 다시 확인했다(3건 모두 문서 기재와 일치).
- 샤브샤브는 세로 컷이라 3:2 크롭을 위에서 56% 지점으로 잡아 고기 접시와 야채가 카드 안에 다 들어오게 했다(문서 제안 65%는 접시 아랫부분이 잘려 56%로 조정).
- `data/image_credits.json` **107건** · `credits.html` 107장. 세 건 모두 `credit` 한 줄을 넣어 레시피 사진 아래 `dish__credit`으로 저작자·라이선스를 표기한다.

## 3. 유튜브

| slug | video id | 채널 |
|---|---|---|
| `kongbiji-jjigae` | `yhXIbkq-iaw` | 쿡피아 Cookpia |
| `beef-shabu-shabu` | `cLZjHNGqILY` | 부산아지매레시피 |
| `bugeo-guk` | `64DTVMneqZ8` | 엄마의손맛 |

- 전달문서의 `oembed` 200 검증값을 그대로 사용했고, 기존 109종의 `youtube.id`와 겹치지 않는다.

## 4. 문구·카운트

- `len(meals)` 동적 생성: 허브·목록·푸터의 "전체 레시피 N종", 페이지 제목·설명, sitemap은 자동으로 112가 된다.
- **정적 카피 수정**: `index.html`의 title·description·og:title·twitter:title·본문 "109 → 112".
- **공유 배너 교체**: `images/og/main_v4.jpg`를 "112종 무료 식단"으로 다시 그렸다(1200×630 · 99KB). 직전 회차에는 109 배너를 `main_v4_109.jpg`로만 저장해 실제 `og:image`인 `main_v4.jpg`가 **106종** 상태로 남아 있었다 — 이번에 함께 바로잡았다.
- `preview.html` 재생성(9.59MB).

## 5. 빌드 · 검증 (로컬)

```
python3 tools/build_data.py    # 레시피 112종
python3 tools/build_site.py    # 131개 파일 (recipes 112 · 허브 17 · sitemap/robots · index · credits)
python3 tools/build_preview.py
python3 tools/validate.py      # 검사 31,528항목 · 실패 0 (경고 1: 조합별 편차)
```

- 재료 행 797개(기존 759 + 38), FAQ 336문항, sitemap 131 URL.

## 6. 라이브 확인 (GitHub Pages)

| 항목 | 결과 |
|---|---|
| 배포 | `data/meals.json` **5.4.0 / 2026-12-04 / 112종** |
| sitemap | 131 URL — 131/131 HTTP 200 |
| 신규 3종 페이지 | 3/3 HTTP 200 |
| 신규 3종 이미지(webp·og jpg) | 6/6 HTTP 200 |
| 메인·credits | 200 · 제목 "112종" · credits 107장에 신규 3건 노출 |
| 배너 | `images/og/main_v4.jpg` 99KB · "112종 무료 식단" |
