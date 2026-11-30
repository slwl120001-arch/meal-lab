# 재료 658행 쿠팡 링크 통일 검증 기록 (2026-11-30)

대상: https://slwl120001-arch.github.io/meal-lab/
배포: `slwl120001-arch/meal-lab` main — `ddaaee7` (Pages `status: built`, 같은 커밋)
목적: 부재료·양념 457행까지 **로켓배송(`filterType=rocket_wow`) + 낮은가격순(`sorter=salePriceAsc`) + 파트너스 태그(`lptag=AF4983873`)** 를 주재료 20키와 똑같이 맞춘다.

## 1. 코드 변경

| 파일 | 변경 |
|---|---|
| `tools/build_data.py` | `COUPANG_SEARCH_BASE`·`COUPANG_SEARCH_PARAMS`·`coupang_search_url()` 추가. `buy.coupangUrl` 템플릿을 `https://www.coupang.com/np/search?q={query}&sorter=salePriceAsc&filterType=rocket_wow&lptag=AF4983873` 로 생성. `apply_affiliate_links()` 가 `coupang_links.json` 의 직접 링크에도 같은 헬퍼를 적용(이미 있는 파라미터는 중복으로 붙이지 않음, `link.coupang.com` 밀키트 단축 링크는 그대로) |
| `tools/build_site.py` | 재료 쿠팡 버튼의 '연결 대기' 판정을 "직접 링크 여부" → "`lptag=` 포함 여부"로 변경. 태그가 붙은 검색 링크는 `rel="sponsored nofollow noopener"` + 진한 배지, '제휴 링크 연결 대기' 툴팁 제거. 네이버 커넥트는 종전대로 '연결 대기' |
| `js/app.js` | `brandHref()` 도 같은 규칙(쿠팡은 `lptag=` 유무로 pending 판정) — 장보기 목록 미니 버튼이 정적 페이지와 동일 |
| `README.md` | 4·4-1행과 8절(제휴 링크)을 658행 기준으로 갱신 |

## 2. 정적 전수 검증

- `python3 tools/validate.py` → **검사 27,315항목 · 통과 27,315 · 실패 0**, 오류 0건
  - 경고 1(기존): 재료 조합별 레시피 수 편차 — 이번 변경과 무관
- `data/meals.json` 재료 행 **658** = 직접 링크 201행(20키) + 템플릿 457행
  - 세 파라미터 누락 **0행**, 중복 부착 **0건**
- 생성 HTML(레시피 100 + 허브 + index) 쿠팡 href **658개** — 누락 0, `sorter`·`filterType`·`lptag` 각 1회씩
- 밀키트 `link.coupang.com` 단축 링크 **100개** 유지

## 3. 라이브 검증 (HTTP GET)

100개 레시피 페이지 전수 조회 → **쿠팡 버튼 658개 · 파라미터 누락 0 · '연결 대기' 톤 0 · 요청 실패 0**

표본 (부재료·양념 포함):

| 페이지 | 쿠팡 버튼 | 예시 href |
|---|---|---|
| `recipes/chicken-airfryer.html` | 7 | `...search?q=파프리카&sorter=salePriceAsc&filterType=rocket_wow&lptag=AF4983873` |
| `recipes/chicken-curry.html` | 7 | `...search?q=닭가슴살&sorter=...&filterType=rocket_wow&lptag=AF4983873` |
| `recipes/tofu-yubu-riceball.html` | 7 | `...search?q=유부&sorter=...&filterType=rocket_wow&lptag=AF4983873` |
| `recipes/tuna-bibimbap.html` | 7 | `...search?q=참치캔&sorter=...&filterType=rocket_wow&lptag=AF4983873` |
| `recipes/mushroom-salad.html` | 7 | `...search?q=새송이버섯&sorter=...&filterType=rocket_wow&lptag=AF4983873` |

- 정적 페이지의 재료 링크는 `rel="sponsored nofollow noopener"`, '연결 대기' 툴팁 없음
- 앱(JS) 경로: 레시피 상세에서 '아침에 담기' → 장보기 목록 미니 버튼도 세 파라미터 + `sponsored` 확인(브라우저 실행)

## 4. 도착 페이지 확인

쿠팡은 셸 `curl` 을 403으로 막지만, 브라우저로 `표고버섯` 링크를 열어 실제 결과를 확인:

- 검색창 `표고버섯`, **선택한 필터: 로켓와우**, 정렬 라디오 **낮은가격순 [checked]**
- 결과가 1,980원 → 2,530원 → 3,680원 순으로 오름차순, 전 상품 '내일(화) 새벽 도착'(로켓배송)
- URL에 `lptag=AF4983873` 유지

## 5. 남은 것

- `lptag` 가 붙은 검색 링크는 파트너스 실적 집계 대상이지만, 실제 커미션 발생은 쿠팡 파트너스 리포트에서 사후 확인 필요(사이트에서 검증 불가).
- 네이버 쇼핑커넥트(`connectUrl`)는 여전히 검색 템플릿 — '연결 대기' 톤 유지.
- 도구 `tools/verify_live_100.py` 의 쿠팡 카운트 기준을 `link.coupang.com` → `lptag=AF4983873` 로 갱신(이제 재료 링크가 직접 검색 URL).
