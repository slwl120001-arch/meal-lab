# meal-lab 109종 업데이트 검증 기록 (2026-12-03)

하리보2(@halibo24) 님의 개인 비서가 12-03 13:30에 전달한 12월 초 트렌드 3종을 `build_data.py` 원본 스키마로 반영했다.
기존 106종 → **109종**(건강식 55 · 다이어트식 54). `version` 5.2.0 → **5.3.0**, `updated` 2026-12-03.

## 1. 추가한 레시피

| slug | 요리명 | 목적·재료 | 시간 | 영양(1인분) | 태그 | 도구 |
|---|---|---|---|---|---|---|
| `cabbage-steak` | 양배추 스테이크 | 다이어트식 · 버섯채소 | 20분 | 203 kcal · 단백질 4.0g · 지방 15.5g · 탄수 14.4g · 당류 6.9g | 혈당저당 · 저염담백 | 프라이팬 |
| `sweet-potato-chicken-salad` | 고구마 닭가슴살 샐러드 | 건강식 · 닭고기 | 25분 | 407 kcal · 단백질 27.2g · 지방 9.1g · 탄수 52.7g · 당류 17.7g | 고단백 · 저염담백 | 에어프라이어 |
| `perilla-mushroom-rice-bowl` | 들깨 버섯 덮밥 | 건강식 · 버섯채소 | 20분 | 436 kcal · 단백질 14.7g · 지방 14.1g · 탄수 67.3g · 당류 4.5g | 혈당저당 · 저염담백 | 프라이팬 |

- 신규 재료 6종을 `FOOD`(100g당)에 추가: 버터 717 · 홀그레인 머스터드 90 · 느타리버섯 33 · 깻잎 34 · 들깨가루 590 · 다시마물 2. 고구마는 기존 값(128 kcal)을 그대로 썼다.
- 전달문서는 조리 전 원료 중량을 다른 표(고구마 111 kcal 등)로 계산해 206·382·433 kcal이었고, **사이트 식품성분표 기준으로 다시 계산해 203·407·436 kcal**로 표기했다. 하이라이트·팁·FAQ의 모든 숫자는 이 계산값과 일치한다.
- 3종 모두 4단계 조리법 + 단계 타이머(양배추 5:00·6:00·1:00 / 샐러드 5:00·6:00·12:00·5:00 / 들깨 10:00·6:00·4:00), 준비물 8개, 실패 복구 2개, 안전 주의 2개, FAQ 3문항(자동 영양 문항 포함), 대체 팁 3~4개.
- 태그는 기존 4종 안에서만: 양배추·들깨 `low-sugar`+`low-salt`, 샐러드 `high-protein`+`low-salt`. **신규 태그 없음.**
- `low-salt` 기준(간장 6ml 이하·김치 없음) 충족: 양배추 간장 5ml, 들깨 간장 5ml. `low-sugar` 기준(당류 8g 이하·첨가당 없음) 충족: 6.9g·4.5g.
- 알레르기 자동 판정: 양배추 대두·우유·참깨 / 샐러드 토마토·닭고기·겨자 / 들깨 대두·참깨(들깨가루는 참깨과로 묶고, 문구에서는 들깨 알레르기 주의를 따로 적었다).
- 검색 동의어 3조 추가(양배추스테이크·고구마/웜샐러드·들깨/버섯덮밥).

## 2. 이미지 (AI 생성 없음 · 전부 실사)

| slug | 출처 | 라이선스 | 저작자 | 파일 |
|---|---|---|---|---|
| `cabbage-steak` | Wikimedia Commons `Charred Hispi Cabbage - Bill's, Lewes` | CC0 | Andy Li | 800×534 · 44KB |
| `sweet-potato-chicken-salad` | Flickr `Sweet Potato & Chicken Salad-2` | CC BY 2.0 | jules:stonesoup | 800×534 · 35KB |
| `perilla-mushroom-rice-bowl` | Wikimedia Commons `Pyogo-beoseot-bap.jpg` | CC BY-SA 2.0 | Sungmin Yun | 800×534 · 18KB |

- `data/image_credits.json` **104건** · `credits.html` 104장. 3:2 크롭 · 800×534 WebP · 전체 이미지 용량 한도(8MB) 이내.
- **저작자 표시 의무 처리**: `image_credits.json`에 `credit` 한 줄을 넣고, `build_site.py`가 레시피 사진 바로 아래에 `dish__credit`으로 출력한다. CC BY 사진은 `출처: jules:stonesoup / Flickr / CC BY 2.0` 그대로 노출(대장 요청 ②).
- 사진과 레시피의 차이는 카드 문구로 밝혔다: 샐러드 사진의 페타 치즈는 대체 팁에 "사진처럼 15g을 올리면 약 40 kcal·나트륨 180mg 증가(선택 재료)"로 적었다.

## 3. 유튜브

| slug | video id | 채널 | 제목 |
|---|---|---|---|
| `cabbage-steak` | `ltu1bY4Da-I` | 성시경 SUNG SI KYUNG | [성시경 레시피] 양배추 스테이크 |
| `sweet-potato-chicken-salad` | `sshKFrzxbQA` | bububap | 드레싱이 맛있는 닭가슴살 고구마 샐러드 만들기 (329 Calories) |
| `perilla-mushroom-rice-bowl` | `YhOLlNG0Oa0` | 한의사의 건강한식탁Healthytable_Lemontree | 들깨버섯덮밥 |

- 전달문서의 `oembed` 검증값(3편 200)을 그대로 사용했고, 사이트 106종에 이미 쓰인 영상과 겹치지 않는다.

## 4. 문구·카운트

- `len(meals)` 동적 생성: 허브·목록·푸터의 "전체 레시피 N종", 페이지 제목·설명, sitemap은 자동으로 109가 된다.
- **정적 카피 수정**: `index.html`의 title·description·og:title·twitter:title·본문 "106 → 109", 공유 배너 `images/og/main_v4.jpg`의 "106종 → 109종"까지 교체(배너는 Pretendard Black 79px로 마지막 자리만 다시 그려 이음새 없이 맞췄다).
- `preview.html` 재생성(9.35MB).

## 5. 빌드 · 검증 (로컬)

```
python3 tools/build_data.py    # 레시피 109종
python3 tools/build_site.py    # 128개 파일 (recipes 109 · 허브 17 · sitemap/robots · index · credits)
python3 tools/build_preview.py
python3 tools/validate.py      # 검사 30,520항목 · 실패 0 (경고 1: 조합별 편차)
```

- 재료 행 759개(기존 725 + 34), FAQ 327문항.
- 경고: 재료×목적 조합별 7~10종 편차(chicken·veg/health 10, veg/diet 10). 이전부터 있던 균형 경고이며 실패 아님.

## 6. 라이브 확인 (GitHub Pages)

| 항목 | 결과 |
|---|---|
| 배포 | `6a6d674` → main, `data/meals.json` **5.3.0 / 2026-12-03 / 109종** |
| sitemap | 128 URL (메인·목록·레시피 109·허브 17) — **128/128 HTTP 200** |
| 신규 3종 페이지 | 3/3 HTTP 200 |
| 신규 3종 이미지(webp·og jpg) | 6/6 HTTP 200 (`image/webp`·`image/jpeg`) |
| 신규 3종 페이지 내부 링크·이미지 | 30/30 HTTP 200 |
| 메인·credits | 200 · 제목 "109종" · credits 104장에 신규 3건 노출 |
| 배너 | `images/og/main_v4.jpg` 97,613B · "109종 무료 식단" |

- 라이브 화면: 레시피 3종 상세(사진·출처 한 줄·알레르기·타이머·준비물) 정상, 메인 검색 `들깨` → 들깨 버섯 덮밥 카드 1건, 무작위 버튼 "건강식 55종" 표기 확인.
