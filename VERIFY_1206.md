# 공유 배너(og:image)에서 레시피 수 숫자 제거 (2026-12-06)

메인 페이지를 스레드·카톡에 공유할 때 뜨는 OG 미리보기 이미지에서 레시피 수 숫자를 없앴다.

## 1. 왜

- 메인 OG 제목은 `... 교차 식단 115종`인데, 스레드 미리보기 이미지는 `106종 무료 식단`으로 보였다. 12-03·12-04 두 회차에 `main_v4_109.jpg`처럼 **다른 파일명으로만** 배너를 다시 그린 적이 있어 실제 `og:image`인 `main_v4.jpg`가 106종 상태로 남아 있던 것이 원인이다(VERIFY_1204 47행).
- 레시피가 매일 3종씩 늘어나는 구조라, 숫자를 넣으면 **배너를 다시 그리고 SNS 캐시가 풀릴 때까지 또 어긋난다**. 그래서 숫자를 아예 빼고 영구 문구로 고정했다.

## 2. 무엇을 바꿨나

| 항목 | 이전 | 이후 |
|---|---|---|
| 배너 2행 문구 | `115종 무료 식단` (115 = 초록) | **`맞춤 무료 식단`** (`맞춤` = 초록 · `무료 식단` = 진회색) |
| 파일 | `images/og/main_v4.jpg` | **`images/og/main_v5.jpg`** (새 파일명 = SNS 캐시 우회) |
| 규격 | 1200×630 JPEG progressive · 98,940B | 1200×630 JPEG progressive · **101,024B**(99KB) — 200KB 상한 이내 |

- 디자인·레이아웃·캐릭터(원형 사진)·배지·부제·태그·색은 v4와 동일하고 **2행 문구만** 교체했다(Pretendard Black 80px, 자간 -3.6).
- 1행 `건강식 · 다이어트식`은 그대로. 2행에서 강조색 자리를 지키려고 `맞춤`을 초록으로 그렸다.
- 생성 파일을 직접 열어 오타·잘림·겹침이 없고, 600×315 축소(스레드 썸네일 크기)에서도 두 줄 모두 읽히는 것을 확인했다.

## 3. 생성·참조 정리(다시 숫자가 들어가지 않도록)

| 파일 | 수정 |
|---|---|
| `tools/build_banner.py` | 출력 `main_v5.jpg`. **레시피 수 인자 제거**(`python3 tools/build_banner.py 112` 같은 호출이 더는 숫자를 넣지 못한다). 문구는 `맞춤` + ` 무료 식단` 고정 |
| `index.html` | `og:image` · `twitter:image` → `images/og/main_v5.jpg` (width/height 1200/630 유지, `og:image:alt`는 원래 숫자 없음) |
| `credits.html` · `preview.html` | 같은 경로 교체 |
| `tools/build_site.py` | 사진 없는 페이지의 기본 `og:image` → `main_v5.jpg` (허브 페이지는 대표 음식 사진을 쓰므로 숫자 없는 배너를 쓰지 않는다) |
| `tools/build_og.py` | 고아 파일 정리 keep 목록에 `main_v5.jpg` 추가 |
| `tools/validate.py` | 배너 검사 대상 `main_v5.jpg` · 참조=파일 집합·index `og:image`/`twitter:image` 기대값을 v5로 |

- `main_v4.jpg`(115종)는 **지우지 않고 남겼다**. 이미 공유된 링크·스크랩이 v4를 물고 있어도 404가 나지 않게 하기 위함이다(VERIFY_OG의 v2·v3과 같은 처리).

## 4. 검증 (로컬)

```
python3 tools/build_banner.py   # images/og/main_v5.jpg 101,024B
python3 tools/validate.py       # 검사 32,333항목 · 통과 32,333 · 실패 0 (경고 1: 조합별 편차)
```

- `106종` 문자열이 남은 HTML/JS 없음(정적 카피는 이미 115 기준).

## 5. 라이브 확인 (GitHub Pages)

커밋 `9aa20fe` 푸시 → Pages `built` 후 `https://slwl120001-arch.github.io/meal-lab/` 에서 확인했다.

| 항목 | 결과 |
|---|---|
| 메인 `og:image` · `twitter:image` | `.../images/og/main_v5.jpg` (라이브 HTML 확인) |
| 새 이미지 URL | HTTP **200** · 101,024B · `image/jpeg` · 1200×630. 내려받아 직접 열어 `맞춤 무료 식단` 문구·캐릭터·레이아웃 확인 |
| `credits.html` | `og:image` → `main_v5.jpg` |
| 배포 상태 | `gh api repos/slwl120001-arch/meal-lab/pages` → `status: built` |

## 6. 남는 것 (SNS 캐시)

- 스레드·카카오·X는 URL 단위로 OG를 캐시한다. `main_v5.jpg`는 새 URL이라 **새로 공유하는 링크부터** 바로 반영된다.
- **이미 올라간 스레드 글의 카드는 즉시 바뀌지 않는다**(스레드 서버가 옛 카드를 물고 있음). 그 글은 새로 공유하거나 스레드 카드가 갱신될 때 바뀐다.
