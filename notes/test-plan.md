# 기능 중심 테스트 계획 — keep.md의 어느 줄이 어느 테스트가 되나 (아직 만들지 않았다)

## 방식
- 위치: `tests/` (테스트), `tests/expected/` (기대값 JSON — 원본 `.venv`가 낸 실제 출력만, 만들 때 한 번만 쓴다)
- 데이터: 테스트 DB에 `bakerydemo/base/fixtures/bakerydemo.json`을 `loaddata`하고 `update_index`를 돌린다. 이미지 파일은 이미 `bakerydemo/media/`에 있어 복사하지 않는다(`load_initial_data`는 쓰지 않는다 — 파일을 복사하므로).
- 확인은 유저가 보는 글 · 순서 · 링크로 한다. HTML 세부(class · 태그 구조)는 보지 않는다. 그래서 8.1에서 마크업이 조금 바뀌어도 깨지지 않는다.
- 시각: 영업 상태는 `bakerydemo.locations.models.datetime`을 고정한 시각으로 바꿔 시험한다(월요일 12:00 등).
- 원본의 버그·특이점은 지키고 테스트 이름에 `quirk`를 붙인다.
- 기대값 만들기: 한 번만 도는 스크립트(`tests/make_expected.py`)가 원본 `.venv`로 응답을 뽑아 JSON으로 쓴다. 이 스크립트도 기준점 커밋 뒤에는 고치지 않는다.

## 기능 → 테스트
| keep.md | 테스트 | 확인하는 것 | 기대값의 출처 |
|---|---|---|---|
| 1 | test_menu_items | / 의 메뉴 이름과 순서(BREADS · LOCATIONS · BLOG · GALLERY · CONTACT US · ABOUT), 제목 "Welcome to the Wagtail Bakery!" | 원본 / 응답 |
| 2 | test_menu_toggle_markup (+ 화면 확인) | ☰ 단추(`button.navbar-toggle`)와 `#main-navigation`이 있다. 열림 자체는 테스트로 못 보므로 4부 완료 확인에서 화면으로 본다 | 원본 / 응답 |
| 3 | test_blog_order | /blog/ 글 6편의 제목 순서 | 원본 /blog/ |
| 4 | test_blog_tags | 태그 8개, yeast → 3편, soda → 1편, 태그 링크 주소 | 원본 /blog/tags/* |
| 5 | test_blog_unknown_tag_redirect | /blog/tags/zzz/ → 302 /blog/ + 안내 메시지 | 원본 응답 |
| 6 | test_blog_authors | 글마다 저자 이름 | 원본 글 상세 |
| 7 | test_breads_list | 빵 11개와 순서 | 원본 /breads/ |
| 8 | test_breads_page_param | page=2 · 999 · abc → 1쪽과 같다 | 원본 응답 |
| 9 | test_bread_detail_origin_type | 빵마다 원산지 · 종류 | 원본 빵 상세 11개 |
| 10 | test_locations_list | 매장 6곳(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik)과 순서, 목록에 영업시간 없음 | 원본 /locations/ |
| 11 | test_location_hours_and_open_status | 상세의 요일별 영업시간 + 고정 시각(월 12:00 · 금 12:00 · 일 12:00 등)별 영업 중/아님 문구 | 원본 상세 응답(시각 고정) |
| 12 | test_quirk_location_slug_title | /locations/london/ → 제목 "Vik" | 원본 응답 |
| 13 | test_location_map_key_in_page | 상세에 지도 스크립트가 있고 키가 템플릿 변수로 들어간다(키 값은 비교하지 않는다) | 원본 응답 |
| 14 | test_search_results | q=bread → 6건의 제목 · 종류 · 순서 | 원본 /search/?q=bread |
| 15 | test_search_empty | q= → 「You didn't search for anything!」 | 원본 응답 |
| 16 | test_search_page_size | 한 쪽 최대 10건(결과가 10건 넘는 검색어로) | 원본 응답 |
| 17 | test_contact_form_thanks | 제출 → 같은 주소에 "Thanks!" 문구 + 제출 기록 1건 저장 | 원본 POST 응답 |
| 18 | test_gallery | 그림 11개와 설명 문구 | 원본 /gallery/ |
| 19 | test_about_page | 200, 첫 문장 "Welcome to the Wagtail Demo Site!" | 원본 /about/ |
| 20 | test_sitemap | 200, 주소 목록 | 원본 /sitemap.xml |
| 21 | test_api_pages | total_count 30, 첫 항목, 항목 키 목록, limit 20 초과 에러 문구 | 원본 /api/v2/pages/ |
| 22 | test_api_images | total_count 37, 첫 항목, 키 목록 | 원본 /api/v2/images/ |
| 23 | test_api_documents | total_count 0, 응답 키 목록 | 원본 /api/v2/documents/ |
| 24 | (21~23에 포함) | 항목 이름(키)이 그대로 | 원본 응답 |
| 25 | test_data_counts | 페이지 30 · 이미지 37 | 원본 DB |

## 미리 정할 것 (사용자 확인)
- 14 · 16: 검색 결과가 10건을 넘는 검색어가 있는지는 원본에서 찾아야 한다. 없으면 16번은 코드 근거(search/views.py:48)만 남기고 테스트에서 뺀다.
- 13: 지도 키 값을 비교하지 않는 이유 — 키는 공개 레포에 올리기 전에 환경변수로 바꿀 예정이라 값이 바뀐다(notes/decisions.md).
- 21: 첫 항목 id · 제목처럼 DB 값에 달린 것은 지키고, `meta.detail_url` 같은 주소 꼴은 원본 그대로 비교한다. 8.1이 꼴을 바꾸면 테스트가 실패하므로 그때 사용자가 정한다.
