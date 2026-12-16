# VERIFY 2026-12-16 — 첫 화면 1탭 시작 바 · 네이버 서치어드바이저 · 구글 색인 요청

- 사이트: https://slwl120001-arch.github.io/meal-lab/ (v5.15.0 · 145종)
- 커밋: `3350b3d`(본체) → `a61f033`(PC 안내문 정렬 폴리시) / 16ee67e·6f0aa03은 390px 확인용 임시 하네스 생성·삭제
- 검증: `build_data.py` → `build_site.py` → `validate.py` **41,693항목 0실패**

## 1. 첫 화면 맨 위 '1탭 시작' 바 (냉장고 재료 2개 → 오늘 메뉴)

### 무엇을 넣었나
- `index.html` `<main>` 첫 블록에 `.quickstart` 섹션. 상단바 바로 아래, 히어로(H1·검색)보다 위.
  - `1탭 시작` 배지 + 제목 "냉장고 재료 **2개**만 고르면 오늘 메뉴를 골라 드려요" + 안내문
  - 재료 칩 7종(`#quickChips`, 최소 높이 50px): 닭고기 / 돼지·소고기 / 연어·생선 / 달걀 / 두부·콩 / 그릭요거트 / 버섯·채소
  - 풀폭 CTA `#quickGo`(56px) "🍳 이 재료로 메뉴 보기" + 상태 안내 `#quickNote`
- `tools/build_site.py`
  - `Site.quick_start()` — 재료 축(`data/meals.json` 의 `ingredients`)에서 칩을 생성, `<!-- quickstart:start -->` 마커에 주입 → **재료가 늘면 칩도 자동 반영**
  - `NAVER_SITE_VERIFICATION` 상수 + 모든 생성 페이지 head 에 `naver-site-verification` 메타
- `js/app.js`
  - `syncQuickStart()` — 선택 상태(`state.ingredients`)를 퀵 바 칩·버튼·안내문에 반영(필터 칩과 상태 공유, `renderChips()`에서 호출)
  - `quickGo()` — 선택 재료로 결과로 이동 + 건수 토스트 + `quick_start` GA4 이벤트
  - 칩 이벤트 위임에 `#quickstart` 분기 추가: 퀵 바에서 고를 때는 결과로 내려가지 않고, **두 번째 재료를 고르는 순간** 결과로 이동
- `css/style.css` — `.quickstart`/`.qchip`/`.quickstart__go`/`.quickstart__note`, 720px·360px 분기(아주 좁은 화면에서도 두 줄로 접힘)
- `tools/validate.py` — 1탭 바 컨테이너·재료 칩 수(data와 일치)·네이버 태그·JS 함수 존재 검사 추가(11항목)

### 라이브 확인 (2026-12-16 13:30)
- 390×844 실제 렌더: 카드·버튼·H1·검색창이 첫 화면(844px) 안에 들어옴. 가로 넘침·겹침 없음.
- 360×740: 칩이 두 줄로 접히고 버튼 폭 유지.
- 탭 동작(390px에서 직접 클릭): 닭고기 → 칩 `✓`·필터 동기화·"고른 재료: 닭고기 · 하나 더 누르면 더 잘 맞아요" / 달걀 → 자동으로 결과로 이동, "다이어트식 · 닭고기 + 달걀 · 20가지 골랐어요", 추천 2장 + 목록 18가지.
- PC(1920): 칩 7개가 한 줄, CTA 420px, 안내문이 버튼 아래 정렬. 깨짐 없음.
- 증빙: `downloads/meal_lab_mobile_ux_1216.png` (390×844), `browser/meal_lab_desktop_top-*.png` (PC)

## 2. 네이버 서치어드바이저 (계정 ajk15/먹깨비)

**등록은 2026-11-30에 이미 완료된 상태였다** (11-30 등록 → 루트 저장소 `slwl120001-arch.github.io` 생성 후 소유확인 통과).
- 사이트: `https://slwl120001-arch.github.io` (네이버는 호스트 단위만 등록) — 등록일 26.11.30, 소유확인 통과
- 소유확인 파일 라이브 200: `https://slwl120001-arch.github.io/naverd2a99b5f37c4415d234e9f8575ceb32a.html`
- 2026-12-16 조치
  - 사이트맵 `meal-lab/sitemap.xml` **삭제 후 재제출** 26.12.16 13:30:43 (lastmod 2026-12-15 · 164개 URL 반영)
  - 웹 페이지 수집 요청 **7건** 추가: `/meal-lab/`(13:22, 13:31), `/meal-lab/recipes/`, `tofu-braised`, `egg-steam`, `chicken-steak`, `kongnamul-muchim` — 한도 초과 오류 없음
- 수집 현황 리포트는 여전히 사실상 0 → 등록만 되어 있고 실제 수집이 없던 것이 원인. 수집 요청·사이트맵 재제출 후 네이버 재방문 대기.
- 증빙: `downloads/meal_lab_naver_sa_1216.png`, `downloads/meal_lab_naver_sitemap_1216.png`

## 3. Google Search Console (계정 slwl12001@gmail.com)

- 속성: URL 접두어 `https://slwl120001-arch.github.io/meal-lab/`
- 사이트맵 `/sitemap.xml` **재제출 2026.12.16** (제출 열 날짜 갱신 확인)
  - 상태는 아직 `가져올 수 없음`, 마지막으로 읽은 날짜 없음 — 11-30 첫 제출 이후 구글이 한 번도 읽지 못한 상태가 그대로 표시됨. 라이브 사이트맵은 Googlebot UA로 **200 · application/xml · 164 URL · XML 파싱 정상**이므로, 재제출 후 다음 읽기 주기(보통 1~3일)에 상태가 바뀌는지 확인 필요.
- URL 검사 → 색인 생성 요청 **10건** (전부 "색인 생성 요청됨 · 우선순위 크롤링 대기열에 추가되었습니다" 확인, 할당량 초과 메시지 없음)
  1. `/meal-lab/` (이미 색인됨, 재요청)
  2. `/meal-lab/recipes/`
  3. `/meal-lab/recipes/egg-steam.html`
  4. `/meal-lab/recipes/tofu-braised.html`
  5. `/meal-lab/recipes/kongnamul-muchim.html`
  6. `/meal-lab/recipes/pork-kimchi-stew.html`
  7. `/meal-lab/recipes/chicken-steak.html`
  8. `/meal-lab/goals/health.html`
  9. `/meal-lab/goals/diet.html`
  10. `/meal-lab/recipes/sundubu-egg-soup.html`
- 색인 현황(요청 전): 색인 1개 / 미색인 0개 (나머지 163개는 구글이 모르는 상태)
- 증빙: `downloads/meal_lab_gsc_done_1216.png`(사이트맵 재제출), `downloads/meal_lab_gsc_index_request_1216.png`(색인 생성 요청 완료)

## 4. 남은 확인 (며칠 뒤)
- GSC 사이트맵 상태가 `성공`으로 바뀌고 발견 페이지가 164로 채워지는지
- GSC 색인 페이지 수 증가(1 → 수십)
- 네이버 수집 현황에 방문·수집 페이지가 잡히는지, 네이버 검색 `site:` 노출
