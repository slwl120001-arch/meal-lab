# meal-lab 103종 업데이트 검증 기록 (2026-11-30)

하리보2(@halibo24) 님의 개인 비서가 전달한 트렌드 식단 3종을 `build_data.py` 원본 스키마로 반영했다.
기존 100종 → **103종**(건강식 50 · 다이어트식 53).

## 1. 추가한 레시피

| slug | 요리명 | 목적·재료 | 시간 | 영양(1인분) | 태그 | 도구 |
|---|---|---|---|---|---|---|
| `magic-soup` | 마녀스프 다이어트 | 다이어트식 · 돼지·소고기 | 30분 | 313 kcal · 단백질 21.3g · 지방 9.4g · 탄수 37.5g · 당류 16.1g | 고단백 · 저염 | 프라이팬(냄비) |
| `konjac-pasta` | 곤약면 파스타 | 다이어트식 · 버섯·채소 | 15분 | 192 kcal · 단백질 15.7g · 지방 7.5g · 탄수 15.5g · 당류 5.5g | 혈당·저당 · 저염 | 프라이팬 |
| `cucumber-gimbap` | 오이 김밥 | 다이어트식 · 버섯·채소 | 10분 | 254 kcal · 단백질 5.8g · 지방 7.1g · 탄수 42.5g · 당류 2.1g | 10분 컷 · 혈당·저당 · 저염 | 볼/노볼 |

- 신규 재료 9종을 `FOOD`(100g당 kcal·단백질·지방·탄수·당류)에 추가: 실곤약면 9 kcal · 칵테일새우 99 · 파르미지아노 치즈 392 · 바질 23 · 사과 52 · 토마토퓨레 35 · 김밥용 김 177 · 월계수잎 313 · 식초 6.
- 3종 모두 4단계 조리법 + 단계 타이머(마녀스프 2:30·5:00·20:00 / 곤약 3:00·2:10·3:00·2:00 / 김밥 3:00), 준비물 7~8개, 실패 복구 2개, 안전 주의 2개, FAQ 3문항(자동 영양 문항 포함), 대체 팁 3개.
- 숟가락·종이컵 계량 병기: 토마토퓨레 40g(2½큰술)·30g(약 1¾큰술), 올리브오일 5ml(1작은술), 파르미지아노 5g(1큰술), 참기름·식초 5ml(1작은술), 통깨 2g(⅔작은술).
- `version` 5.0.0 → **5.1.0**, 검색 동의어 3조 추가(마녀스프·곤약면·김밥).

## 2. 이미지 (AI 생성 없음 · 전부 실사)

| slug | 출처 | 라이선스 | 저작자 | 원본 | 파일 |
|---|---|---|---|---|---|
| `magic-soup` | Wikimedia Commons `02022 0015 La soupe aux choux.jpg` | CC BY-SA 4.0 | Silar | 4397×3095 | 800×534 · 52KB |
| `konjac-pasta` | Wikimedia Commons `Shirataki noodle dish.jpg` | CC BY-SA 2.0 | Craig Dugas | 2121×1698 | 800×534 · 40KB |
| `cucumber-gimbap` | Wikimedia Commons `Gimbap (pixabay).jpg` | CC0 | changupn (Pixabay) | 2696×1961 | 800×534 · 63KB |

`data/image_credits.json` 98건 · `credits.html` 98장. 3:2 크롭 · progressive JPEG · 전체 이미지 용량 7.98MB(한도 8MB).

## 3. 유튜브 · 제휴 링크

- `oembed` 200 3편: `_v39nMBIOhM` 므나므나(마녀스프) · `E4iRsgBKqMU` 최블링의 다이어트키친(곤약파스타) · `O3CrW57_EEk` 찜밥상(오이김밥). 반환 제목·채널이 페이지 표기와 일치.
- 재료 링크: 기존 658행 + 신규 34행 = **692행 전부** `sorter=salePriceAsc` + `filterType=rocket_wow` + `lptag=AF4983873`.
- 밀키트: 기존 100종은 `link.coupang.com` 단축 링크 유지, 신규 3종은 같은 파라미터의 쿠팡 검색 링크(`np/search?q=…`).

## 4. 빌드 · 검증

```
python3 tools/build_data.py    # 레시피 103종
python3 tools/build_site.py    # 122개 파일 (recipes 103 · 허브 17 · sitemap/robots · index)
python3 tools/validate.py      # 검사 28,268항목 · 실패 0 (경고 1: 조합별 편차)
```

- `validate.py` 오류 0건. 경고 1건은 조합별 레시피 수 차이(7~9)로 이전부터 있던 항목.
- sitemap **122 URL** = 메인 1 + 레시피 103 + 목록 1 + 허브 17. 중복 0, 잉여 0.

## 5. 라이브 (GitHub Pages `built`)

| 확인 | 결과 |
|---|---|
| `recipes/magic-soup.html` · `konjac-pasta.html` · `cucumber-gimbap.html` | HTTP 200 |
| 대표 사진 3장 | HTTP 200 · `image/jpeg` |
| sitemap 전수 122 URL | 전부 HTTP 200 |
| 쿠팡 버튼 파라미터 누락 | 0 (마녀스프 15 · 곤약 12 · 김밥 7) |
| 쿠팡 '연결 대기' 톤 | 0 (커넥트 버튼은 기존 사이트와 같이 대기 톤) |
| 화면 | 제목·영양·재료·타이머·준비물·FAQ·유튜브·밀키트 모두 렌더, 콘솔 오류 0 |
| 메인 | 카드·전체 목록에 3종 노출, "전체 레시피 103종" 표기 |
