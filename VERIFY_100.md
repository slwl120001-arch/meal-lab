# meal-lab v7 100종 라이브 검증 기록 (2026-11-30)

대상: https://slwl120001-arch.github.io/meal-lab/
배포: `slwl120001-arch/meal-lab` main — e8db9f5 (Pages 빌드 상태 `built`, 같은 커밋)
도구: `tools/validate.py`(정적) + Playwright headless Chromium(라이브, `tools/verify_live_100.py`)

## 1. 정적 전수 검증
- `python3 tools/validate.py` → **검사 27,315항목 · 통과 27,315 · 실패 0**, 오류 0건
- 경고 1: 재료 조합별 편차(닭고기 8·8, 나머지 6개 재료 7·7) — 합계는 건강식 50 / 다이어트식 50
- 레시피 100종 · 재료 행 658 · FAQ 300 · 상황 4 · 도구 4
- 이미지 총용량 7.88MB(레시피 대표 100장 900×600, 단계 컷 56 + 공용 12)

## 2. 구성 (v6 42종 → v7 100종)
| 구분 | 건강식 | 다이어트식 | 합계 |
|---|---|---|---|
| 닭고기 | 8 | 8 | 16 |
| 돼지·소고기 | 7 | 7 | 14 |
| 연어·생선 | 7 | 7 | 14 |
| 달걀 | 7 | 7 | 14 |
| 두부·콩 | 7 | 7 | 14 |
| 그릭요거트 | 7 | 7 | 14 |
| 버섯·채소 | 7 | 7 | 14 |
| **합계** | **50** | **50** | **100** |

- sitemap 119 URL = 메인 1 + 레시피 100 + 목록 1 + 허브 17

## 3. 실사 사진 (신규 58장)
- 전부 **Wikimedia Commons 실사** 중 CC0·Public domain·CC BY·CC BY-SA(변경 허용·상업 이용 허용)만 사용
- 후보 수집 → 컨택트시트 육안 선별 → 원본 1800px(요청 폭 1600) 다운로드 → 3:2 크롭(1000×667) → 최적화
- `data/image_credits.json` 95건(기존 37 + 신규 58) · `credits.html` 자동 생성(95장)
- 화면 확인: 대표 사진 깨짐 0장(라이브 119페이지 순회)

## 4. 유튜브 실영상
- `data/youtube_links.json` **100/100** — 신규 58편 포함, `youtube.com/oembed` 200 확인
- 레시피 상세 카드에 제목·채널 노출(예: `chicken-curry` → 닭가슴살 카레 영상)

## 5. 쿠팡 파트너스 실링크
- `data/coupang_links.json` — **밀키트 100/100**, **재료 20키**(기존 17 + 고등어·새우·유부)
- `partners.coupang.com` 로그인 세션에서 `간편 링크 만들기`로 생성, 링크 형식 `https://link.coupang.com/a/...`
- 표본 확인: `302` → `https://www.coupang.com/np/search?...&lptag=AF4983873` (추적 파라미터 포함)
- 대가성 문구는 모든 레시피 페이지 하단에 그대로 표기

## 6. 라이브 검증 (2026-11-30)
| 항목 | 결과 |
|---|---|
| 홈 PC 1280×1000 | 카드 50(기본 건강식) · "100가지 레시피" · 콘솔오류 0 · 이미지 깨짐 0 |
| 홈 모바일 390×844 @2x | 카드 50 · 콘솔오류 0 · 이미지 깨짐 0 |
| 목적 전환 | 건강식 50 · 다이어트식 50 |
| 상세 `chicken-curry` | 이미지 900px · 유튜브 카드 O · 쿠팡 링크 3개 · 오류 0 |
| 상세 `tofu-yubu-riceball` | 이미지 1000px · 유튜브 O · 쿠팡 4개 · 오류 0 |
| 상세 `mackerel-grill` | 이미지 900px · 유튜브 O · 쿠팡 3개 · 오류 0 |
| sitemap 119 URL 크롤 | HTTP 200 119/119 · 404 0 · 콘솔/pageerror 0 |

## 7. 스크린샷
- `downloads/meal_lab_100_live_pc.png` (PC 1280)
- `downloads/meal_lab_100_live_mobile.png` (모바일 390 @2x)
- `downloads/meal_lab_100_live_recipe_pc.png` (신규 레시피 상세 PC)
- 검증 JSON: `work/verify_live_100.json`
