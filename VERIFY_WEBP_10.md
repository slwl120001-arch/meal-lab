# 이미지 WebP 경량화 + 인기 10종 단일 상품 링크 검증 기록 (2026-11-30)

대상: https://slwl120001-arch.github.io/meal-lab/
배포 커밋: `1753dae` (WebP·단일 상품 링크) → `0a813b8` (메인 og:image 누락분) · Pages `status: built`

## 1. 이미지 경량화 (7.98MB → 4.83MB)

| 구분 | 이전 | 이후 |
|---|---|---|
| 대표 사진 103장 | JPEG 6.22MB (900×600·1000×667, q82) | **WebP 3.84MB** (800×534, q65) |
| 레시피 전용 단계 컷 56장 | JPEG 1.48MB (480×320) | **WebP 0.82MB** (480×320, q65) |
| 공용 단계 컷 12장 | JPEG 0.29MB (480×320) | **WebP 0.17MB** (480×320, q65) |
| **합계** | **7.98MB** (8MB 한도 여유 8KB) | **4.83MB** (여유 3.17MB) |

- 규격 유지: 3:2 비율(800×533 = 1.5009, 검증 허용 1.5±0.02) · 대표 사진 폭 800px(validate 허용 800~1200) · 단계 컷 480×320 · EXIF 등 메타데이터 없음 · progressive 불필요(WebP)
- 도구: `tools/convert_webp.py` — 800/480 리사이즈 + q65 인코딩, 결과가 기준(대표 45KB·단계 20KB)을 넘는 사진만 q62→55로 자동 하향. 노이즈가 많은 17장이 하향 대상(예: `broccoli-tofu-muchim` q55 114KB).
- 원본 JPEG 171장은 `images/_jpg_backup/`에 보관 후 검증 완료 뒤 삭제(깃 이력 `6ea03fc`에 남아 있음).
- 화면 품질: 대표 사진·단계 컷을 1:1 크롭으로 원본과 대조 — 육안 차이 없음. 라이브 `recipes/tofu-braised.html` 히어로 800px 표시에서도 흐림·깨짐 없음(스크린샷 `browser/live-tofu-braised-2026-11-30-141653.png`).

### 코드 변경

| 파일 | 변경 |
|---|---|
| `tools/build_data.py` | `image.src`·`stepImages.src` 확장자 `.jpg` → `.webp` |
| `tools/build_site.py` | 기본 og 이미지·credits 썸네일 `.webp`, 카드·히어로 `width/height` 1000×667 → 800×534 |
| `tools/validate.py` | 경로 규칙 `.webp`, 파일 집합 검사 `.webp`, 총용량 한도 8MB → 6MB, `images/` 안 구형 jpg·png 금지 검사, 메인 og:image WebP 검사 추가 |
| `index.html` | 정적 템플릿의 `og:image` 를 `.webp` 로 (빌드가 덮어쓰지 않는 부분) |
| `README.md` | 이미지 규격·도구·검증 항목 수 갱신 |

## 2. 인기 대표 메뉴 10종 단일 상품 링크

`data/coupang_links.json` 에 `ingredientByRecipe`(레시피 id → {재료명: 단축 링크})를 추가하고, `build_data.apply_affiliate_links()` 가 **그 레시피의 그 재료 칸만** 단일 상품 단축 링크로 바꾼다. 나머지 682개 재료 행은 기존 로켓배송+낮은가격순+`lptag=AF4983873` 검색 링크 유지. `build_site.py`·`js/app.js` 의 제휴 판정은 `lptag=` 또는 `https://link.coupang.com/a/` 이면 제휴 링크로 보도록 보완(단축 링크가 '연결 대기'로 보이던 문제 방지).

| 레시피 | 슬롯 재료 | 단일 상품 (가격) | 쿠팡 상품번호 | 단축 링크 |
|---|---|---|---|---|
| 닭가슴살 볶음 | 닭가슴살 | 곰곰 무항생제 인증 닭가슴살 (냉장) 400g (4,660원) | 8466648312 | https://link.coupang.com/a/i5Ps71ZQLk |
| 돼지고기 불고기 | 돼지고기 앞다리 | 도드람한돈 앞다리 불고기용 1등급 (냉장) 1kg (16,550원) | 1407471893 | https://link.coupang.com/a/i5PyrjyUeG |
| 두부조림 | 두부(부침용) | CJ제일제당 국산콩 두부 부침용 380g (2,690원) | 111307954 | https://link.coupang.com/a/i5PBxBl93c |
| 달걀 채소 계란말이 | 달걀 | 곰곰 무항생제 신선한 대란 30구 (8,390원) | 1271064981 | https://link.coupang.com/a/i5PDtE8mke |
| 연어구이 샐러드 | 연어 | 모위 프리미엄 생연어 횟감용 (냉장) 500g (21,980원) | 8674894406 | https://link.coupang.com/a/i5PEL5GNb2 |
| 순두부 달걀탕 | 순두부 | 풀무원 특등급 국산콩 순두부 350g (1,880원) | 227331335 | https://link.coupang.com/a/i5PF5L3rPw |
| 마녀스프 다이어트 | 양배추 | 국내산 양배추 1개입 (3,190원) | 4778232493 | https://link.coupang.com/a/i5PHJxfzXw |
| 곤약면 파스타 | 실곤약면 | 삼호 곤약면 200g×6 (8,700원) | 8380352714 | https://link.coupang.com/a/i5PJzb344y |
| 오이 김밥 | 김밥용 김 | 동원 양반 구운김밥김 22g (2,550원) | 8989661683 | https://link.coupang.com/a/i5PKVfzihg |
| 닭가슴살 양배추 쌈 | 양배추 | 국내산 양배추 1개입 (3,190원) — 마녀스프와 같은 상품 | 4778232493 | https://link.coupang.com/a/i5PHJxfzXw |

선정 기준: 쿠팡 파트너스 상품검색(로켓 필터) 쿠팡랭킹순 상위 + 로켓프레시/로켓배송 배지. 상품 페이지에서 확인한 평판: 곰곰 닭가슴살 8,291개 상품평·한 달 1만명 이상 구매 / 도드람 앞다리 69,843개 상품평·한 달 2만명 이상 구매 / 모위 연어 33,214개 상품평·한 달 2만명 이상 구매. 나머지 6종은 랭킹·로켓 배지 기준으로 선정(개별 평점 수치는 이번에 조회하지 않음).

## 3. 빌드·검증

- `python3 tools/build_data.py` → 레시피 103종, 제휴 링크 반영: 유튜브 · 재료 682행 · 단일 상품 10행 · 밀키트 103종
- `python3 tools/build_site.py` → 122개 파일 4.04MB
- `python3 tools/build_preview.py` → preview.html 8.83MB (이미지 171장 WebP data URI 인라인)
- `python3 tools/validate.py` → **검사 28,275항목 · 통과 28,275 · 실패 0**, 오류 0건 (경고 1: 기존 조합별 편차)
  - 레시피 104개 HTML의 쿠팡 검색 href 685개 전부 `sorter`·`filterType`·`lptag` 3종 일치, 단축 href 110개(재료 10 + 밀키트 100)

## 4. 라이브 검증

- 171장 이미지 HTTP GET: **전부 200 · Content-Type image/webp · 합계 4.83MB** (실패 0)
- `index.html` og:image → `images/dishes/chicken-broccoli-stirfry.webp`
- 레시피 페이지 표본: `tofu-braised`·`cucumber-gimbap`·`salmon-avocado-salad` 200, 단축 링크 노출 확인
- 단축 링크 9개 HTTP 302 추적: 전부 의도한 상품 페이지(`/vp/products/{상품번호}`)로 이동, `lptag=AF4983873` 유지
- 라이브 화면: 두부조림 히어로 사진 800px 표시 정상, 제휴 문구 노출 정상

## 5. 남은 것 / 판단 필요

- **og:image 가 WebP** — 카카오톡·페이스북 미리보기는 WebP 를 읽지 않아 썸네일이 빈칸으로 나올 수 있다(구글·X는 표시). 필요하면 레시피별 og 전용 JPEG(600×400 q50, 약 10KB×103 ≈ 1MB)를 따로 만들어 og 에만 물리는 방식으로 보완 가능 — 총용량이 5.9MB대가 된다.
- 10종 중 '닭가슴살 양배추 쌈'은 메뉴명 그대로 양배추 단일 상품을 마녀스프와 공유한다(상품 1개, 링크 1개).
- 오이 김밥의 슬롯은 오이 대신 '김밥용 김'으로 잡았다(김밥에서 실제로 사야 하는 품목). 오이로 바꾸길 원하면 교체 가능.
- 밀키트·나머지 재료 링크, 네이버 커넥트는 종전 그대로.
