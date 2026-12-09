# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다 (초안)

모듈의 `harness\CONTRACT-N.md`와 같은 역할이다. 올리기 전에 한 장 쓰고, 기준점 커밋 뒤에는 「완료 기준」과 「지킬 기능」을 고치지 않는다.

## 목표 (올리기가 끝나면 참인 것 — 판 번호로)
- `.\.venv312\Scripts\python.exe --version` → Python 3.12.x
- `.\.venv312\Scripts\python.exe -m pip show wagtail django` → Wagtail 8.1(.x) · Django 6.x
- `.\.venv312\Scripts\python.exe -m pip check` → 충돌 없음
- 원본 가상환경 `.venv`(3.10.22 · Wagtail 2.16.3 · Django 4.0.10)와 태그 `legacy-start`는 그대로다.

## 지킬 기능
`notes/keep.md`의 25줄이 전부다. 줄마다 테스트 하나가 붙고(4부), 기대값은 원본이 실제로 낸 출력이다(`tests/expected/`).

| 구분 | keep.md | 테스트에서 확인할 것(글 · 순서 · 링크로) |
|---|---|---|
| 메뉴 | 1~2 | 메뉴 6개 이름과 순서, ☰ 단추 존재(열림은 화면 확인) |
| 블로그 | 3~6 | 글 6편의 순서, 태그 8개, 태그별 글 수(yeast 3 · soda 1), 없는 태그 302 → /blog/ |
| 빵 | 7~9 | 11개와 순서, page 값 처리(2 · 999 · abc), 빵마다 원산지 · 종류 |
| 매장 | 10~13 | 6곳 목록, 상세의 영업시간 · 영업 상태(시각 고정), /locations/london/ = 제목 "Vik"(원본 특이점) |
| 검색 | 14~16 | q=bread 6건, 빈 검색어 문구, 쪽당 10건 |
| 문의 | 17 | 제출 → "Thanks!" 문구 + 저장 기록 |
| 기타 | 18~20 | 갤러리 그림 11개, /about/, /sitemap.xml 200 |
| API | 21~24 | pages 30 · images 37 · documents 0, 항목 이름(키) 목록 |
| 데이터 | 25 | 페이지 30 · 이미지 37 |

원본의 버그나 특이점(12번)은 지킨다. 새 판이 다르게 내면 멈추고 사람이 정한다(`notes/decisions.md`).

## 일부러 깨 보기 결과 (기준점, 2026-12-09)
앱 임시 복사본에 버그를 하나씩 넣고 테스트를 돌렸다. **22개 모두 FAIL**(잡았다): 메뉴 글자·☰ class·블로그 순서·태그 필터·없는 태그 이동·저자·빵 순서·쪽 크기·원산지·매장 순서·영업 상태 반전·휴무 표시·지도·검색 빵 누락·빈 검색 문구·검색 쪽 크기·문의 감사 문구·갤러리·sitemap·API 3종.
뮤테이션으로 확인하지 못한 줄: keep 12(원본 특이점)·19(About)·25(데이터 수)는 앱 코드가 아니라 예제 데이터에 달려 있다. 기대값과 직접 비교하는 테스트가 지킨다.

## 완료 기준 (내가 돌릴 명령과 기대하는 결과)
| 확인 | 명령(명령 창, modernize\bakerydemo) | 기대 |
|---|---|---|
| 기준점 | `.\.venv\Scripts\python.exe manage.py test` | 모두 통과, **테스트 24개**(2026-12-09 기준점, 약 15초) |
| 올린 판 | `.\.venv312\Scripts\python.exe manage.py test` | 모두 통과, 테스트 수 ≥ 24, 건너뛴 것 0 |
| 점검 | `.\.venv312\Scripts\python.exe manage.py check` | 오류 0 |
| 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | 빠진 것 없음 |
| 데이터 | 올리기 전후 페이지 · 이미지 수 | 30 · 37 그대로 |
| 화면 | 새 서버에서 1부의 화면 다시 보기 + 400px ☰ | 원본과 같다 |
| 기대값 | `git diff legacy-start..HEAD -- tests/expected` | 기준점 이후 변화 없음 |
| 커밋 | `git log --oneline` · `git status` | 기준점 태그와 올린 커밋, 남은 변경 없음 |

## 변경 범위
고쳐도 되는 것
- `bakerydemo/` 앱 코드 중 `notes/problems.md` 문제 H1~H7에 해당하는 파일: settings · urls · 각 앱의 models.py · blocks.py · wagtail_hooks.py · search/views.py · templatetags · migrations(필요할 때)
- `requirements/` · `requirements.txt`(묻고 고친다) · 새 가상환경 `.venv312`
- `notes/` 전부

고치면 안 되는 것
- `tests/expected/` 와 기준점 커밋 뒤의 `tests/` (기대값과 테스트)
- 원본 가상환경 `.venv`, 태그 `legacy-start`, 예제 데이터 `bakerydemo/base/fixtures/`
- 실제 DB `bakerydemodb` — 백업(`..\bakerydemodb.before`) 뒤, 테스트가 통과하고 사람이 승인했을 때만 올린다
- 이 저장소 밖의 파일

커밋에 끼면 안 되는 것(`.gitignore`가 막는다): `.venv*/`, `bakerydemodb`, `bakerydemo/collect_static/`, `.claude/settings.local.json`, `node_modules/`

## 하네스 점검 — 알려진 구멍 (아직 고치지 않았다. 사용자가 막을지 정한다)
- `tests/expected/` 쓰기: Edit · Write와 명령 이름에 `tests/expected`가 든 Bash · PowerShell은 막았다. 하지만 경로를 변수로 조립하거나 다른 폴더로 가서 쓰는 명령은 규칙으로 막기 어렵다 → `git diff legacy-start..HEAD -- tests/expected`로 사후에 확인한다(위 「기대값」 행).
- 원본 `.venv` 변경: Edit · Write와 `rm -rf *.venv*`는 막았다. 그러나 `.venv`의 Python으로 `pip install`을 돌리는 길은 「묻는다」 묶음에 있다. 사람이 답에서 거절해야 한다.
- 실제 DB 변경: 명령에 `bakerydemodb`가 든 것은 막았다. 그러나 `manage.py migrate`는 설정에 적힌 DB를 쓰므로 「묻는다」 묶음이다. 사람이 `.venv312` 설정이 어느 DB를 가리키는지 확인하고 승인한다.
- 「됐다」의 근거: 말이 아니라 위 「완료 기준」 표의 명령 출력이다.
