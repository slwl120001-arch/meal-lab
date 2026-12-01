# OG 이미지(카카오톡 공유 썸네일) 검증 — 2026-11-30

## 왜

레시피 사진을 WebP(800×534)로 경량화한 뒤, 카카오톡이 `og:image` WebP를 읽지 못해
공유 미리보기 썸네일이 비어 보였다. 본문 사진은 WebP 그대로 두고, `og:image`·`twitter:image`
만 카카오톡이 읽는 **소형 JPEG**로 따로 만들었다.

## 생성물

| 항목 | 값 |
|---|---|
| 파일 | `images/og/{slug}.jpg` 103장 + `images/og/main.jpg` 1장 = 104장 |
| 규격 | 600×400 (3:2 가운데 크롭) · JPEG progressive · q55 (48KB 초과 시 q52→q50) |
| 용량 | 총 2.65MB · 장당 평균 26.1KB · 최소 9.0KB · 최대 45.6KB |
| 원본 | `images/dishes/{slug}.webp` 그대로 (본문·카드 사진 변경 없음) |

계획서의 “장당 8~12KB·총 ~1MB”는 단색 위주 그림 기준 추정이었다. 음식 실사 사진을
600×400 JPEG로 저장하면 q50에서도 장당 20~30KB가 나온다. 화질을 지키려 품질을 더
낮추지 않았고, 대신 이미지 총용량 한도를 WebP 4.83MB + OG 2.65MB = 7.48MB를 덮는
**8MB**로 잡았다(기존 6MB).

## 자동화

- `tools/build_og.py` — `data/meals.json`의 모든 레시피에 대해 OG JPEG를 생성하고,
  원본 WebP보다 오래된 파일만 다시 만든다. 대표 사진이 없는 레시피는 즉시 중단.
  레시피 목록에 없는 고아 `.jpg`는 삭제.
- `tools/build_site.py` — 시작할 때 `build_og.build(data)`를 먼저 실행한 뒤 페이지를 쓴다.
  앞으로 새 식단을 `build_data.py`에 추가하고 `build_site.py`를 돌리면 `images/og/`도
  같이 생기고 `og:image`가 자동으로 그 JPEG를 가리킨다.
- 메타: 모든 페이지(레시피·허브·목록·사진 출처)에
  `og:image:type=image/jpeg` · `og:image:width=600` · `og:image:height=400` · `og:image:alt=페이지 제목`.
  메인 `index.html`은 정적 head에 `images/og/main.jpg`와 `twitter:image`를 함께 넣었다.

## 검증 (`python3 tools/validate.py`)

검사 항목 28,625개 · 통과 28,625 · **오류 0건**

추가·변경한 검사:

- `OG 썸네일 참조=파일 104장` — 대표 사진 103 + main.jpg와 `images/og/` 파일이 1:1
- `OG 썸네일 JPEG 600×400` — 104장 전부 PIL로 포맷·크기 확인
- `OG 장당 48KB 이하`
- `이미지 총용량 8MB 이하 (WebP+OG)` → 7.48MB (WebP 4.83 + OG 2.65)
- 레시피 103 · 허브 17 페이지: `og:image`가 `/images/og/{slug}.jpg`인지, 그 파일이 실제 있는지,
  규격 메타 3종이 있는지, `.webp`가 아닌지
- index: `og:image`=`/images/og/main.jpg` + 파일 존재 + `twitter:image`

빌드 순서: `build_site.py` → `build_preview.py`(8.83MB) → `validate.py` — 모두 통과.

## 배포·라이브 확인

- 커밋 `89e6ba4` → `main` 푸시, GitHub Pages `built` 확인.
- 라이브 HTML 7개(메인·레시피 2·허브 2·레시피 목록·사진 출처)에서 `og:image`가 모두
  `https://slwl120001-arch.github.io/meal-lab/images/og/*.jpg`, `og:image:type=image/jpeg`,
  `width=600` 확인.
- JPEG URL 5건 직접 요청: 전부 `HTTP 200` · `Content-Type: image/jpeg` · 로컬 파일과 바이트 일치.
  - `main.jpg` 27,283B · `beef-steak.jpg` 41,185B · `salmon-avocado-salad.jpg` 29,825B ·
    `chicken-broccoli-stirfry.jpg` 27,283B · `beef-bean-sprout-stirfry.jpg` 24,573B

## 남은 것

- 카카오톡은 공유 시 썸네일을 캐시한다. 이미 공유한 링크는 예전(빈 썸네일) 캐시가 남을 수 있다.
  카카오 디버거(developers.kakao.com/tool/debugger/shared)에 URL을 넣고 캐시를 초기화하거나,
  새 링크로 공유하면 새 JPEG가 쓰인다.
- 이미지가 15장 이상 늘어 총용량이 8MB에 가까워지면 `validate.py`의 한도를 다시 조정해야 한다
  (레시피 1종당 WebP ~45KB + OG ~26KB).

## 2026-12-01 — 메인 공유 썸네일을 배너(1200×630)로 교체

- 기존 `images/og/main.jpg`는 600×400 음식 사진 1장이라 링크 미리보기에서 글자가 없었고,
  이미 공유된 링크는 캐시가 붙잡고 있었다. 그래서 **새 파일명**으로 배너를 만들었다.
- 산출물: `images/og/main_v2.jpg` — 1200×630 JPEG(progressive, q90, 4:4:4, 134KB).
  - 구성: 왼쪽 흰 여백 + 민트(브랜드 `#0f9d76` / `#ecfdf5`) 배지·포인트, 오른쪽 실사 카드.
  - 사진은 `images/dishes/salmon-poke.webp`(800×533)에서 3:4 크롭 — AI 생성 없음.
  - 문구: `🥗 먹고 노는 식단연구소` / `건강식 · 다이어트식` / `103종 무료 식단` /
    `목적·재료만 고르면 오늘 한 끼 + 장보기 끝` + 고단백·저염·10분 컷 칩.
  - 렌더: HTML/CSS → Chromium 3배 렌더(3600×1890) → 1200×630 LANCZOS 축소.
    폰트는 Pretendard(오픈 라이선스) — 저장소에 폰트 파일은 넣지 않았다.
- 메타 갱신(3장): `index.html` · `credits.html` · `preview.html`
  - `og:image`·`twitter:image` → `.../images/og/main_v2.jpg`
  - `og:image:width=1200` · `og:image:height=630`
- 레시피 103장과 허브 17장의 `og:image`(레시피별 `images/og/{slug}.jpg`)는 그대로 둔다.
  요리별 사진이 들어간 미리보기가 그 페이지들에는 더 맞다.
- `tools/build_site.head()`는 사진이 없는 페이지에 `main.jpg`(600×400)를 쓰도록 되어 있어,
  다시 빌드하면 `credits.html` 미리보기는 예전 값으로 돌아간다 → `main_v2.jpg`·1200×630 으로 맞춤.

## 2026-12-01 (2차) — 오른쪽 사진을 블로그 프로필(수채화 캐릭터)로 교체

- 사용자 요청: 배너 오른쪽 연어 포케 실사 사진 대신 우리 블로그 프로필 사진으로. 캐시를 다시
  비껴가도록 파일명도 새로 → `images/og/main_v3.jpg`.
- 산출물: `images/og/main_v3.jpg` — 1200×630 JPEG(progressive, q90, 4:4:4, **105KB**).
  - 왼쪽 문구·배지·칩은 `main_v2.jpg`와 동일(폰트 Pretendard, 브랜드 `#0f9d76`).
  - 오른쪽: 연어 포케 카드 + `연어 포케 · 426 kcal` 캡션 제거 → 프로필 그림
    (`blog_health_hand_profile.png`, 1254×1254 수채화 캐릭터)을 **지름 452px 원형 프레임**에
    `object-fit: cover`·`object-position: 50% 48%`로 배치. 흰 테두리 9px + 은은한 그림자 +
    뒤쪽 민트 헤일로. 얼굴·아보카도·물병 모두 잘리지 않고, 사각 원본의 여백이 원형 크롭과
    자연스럽게 맞물린다(원본 네 모서리 색이 배경 크림색과 동일해 이음매 없음).
  - 렌더: HTML/CSS → Chromium **2배 렌더(2400×1260)** → 1200×630 LANCZOS 축소.
    ※ 이번엔 3배가 아니라 2배를 썼다(축소 후 글자 획이 더 또렷하고 용량도 105KB로 줄었다).
- 메타 갱신(3장): `index.html` · `credits.html` · `preview.html`
  - `og:image`·`twitter:image` → `.../images/og/main_v3.jpg` (width/height 1200/630 유지)
- `main_v2.jpg`는 지우지 않고 남겨 뒀다. 이미 공유한 링크의 스크랩 캐시가 그 URL을 붙잡고
  있어도 404가 나지 않게 하기 위함이다. 새 스크랩은 모두 `main_v3.jpg`를 쓴다.
- 스크립트 정합(다시 빌드해도 되돌아가지 않게):
  - `tools/build_og.py` — 고아 정리 keep 목록에 `main_v3.jpg` 추가(v2도 유지).
  - `tools/build_site.py` — 사진 없는 페이지의 기본 `og:image`를 `main_v3.jpg`로,
    `og:image:width/height` 판정은 `main_v*.jpg` 접두사로 바꿔 다음 배너에도 자동 적용.
  - `tools/validate.py` — 참조=파일 집합에 v3 추가, 배너 검사를 `main_v3.jpg`(1200×630·200KB
    이하)로 옮기고 `index.og:image`·`twitter:image` 기대값을 v3로 변경.
- 검증: `python3 tools/validate.py` — 검사 28,626개 · 실패 0 · **오류 0건**.
