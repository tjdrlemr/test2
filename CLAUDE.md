# bakerydemo 현대화 — 2022 → Wagtail 8.1 · Django 6 · Python 3.12

2022-04-11 원본(태그 `legacy-start`)을 현행 판으로 올린다. 유저가 쓰는 기능과 외부 연동 API는 그대로다. 관리 화면(/admin/)은 범위 밖이다.

## 목표
- 올린 뒤: Wagtail 8.1 · Django 6 · Python 3.12 (새 가상환경 `.venv312`)
- 그대로 둘 것: `notes/request.md`(8줄)와 `notes/keep.md`(25줄). 기대값은 2022 원본이 실제로 낸 출력이다.
- 진행 기록: 요청 `notes/request.md` · 지킬 기능 `notes/keep.md` · 차이 분석 `notes/gap.md` · 풀 문제 `notes/problems.md` · 검증 기준 `harness/CONTRACT.md` · 내가 정한 판단 `notes/decisions.md`

## 실행 환경
명령은 이 폴더(`modernize\bakerydemo`)에서 실행한다. 가상환경은 활성화하지 않고 Python을 경로로 부른다.

| 구분 | 앱 Python |
|---|---|
| 원본(2022, 건드리지 않는다) | `.\.venv\Scripts\python.exe` (3.10.22 · Wagtail 2.16.3 · Django 4.0.10) |
| 올린 판(새로 만든다) | `.\.venv312\Scripts\python.exe` (3.12) |

- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040` (올린 뒤에는 `.venv312`)
- 테스트: `.\.venv\Scripts\python.exe manage.py test` · 경고까지: `-Wa manage.py test`
- 점검: `manage.py check` · `manage.py makemigrations --check --dry-run`
- 판 확인: `.\.venv312\Scripts\python.exe -m pip show wagtail django`
- `.venv`가 pip 없는 환경이면 판 목록은 `py -3.12 ..\setup\kituv.py pip list -p .venv`로 본다.
- 키트 Python 3.12: `..\.tools\python\cpython-3.12.16-*\python.exe`
- 이 폴더 밖에 파일을 만들지 않는다. 예외: DB 백업 `..\bakerydemodb.before`(이미 있음).
- 답과 보고는 한국어로 쓴다.

## 폴더 규칙
| 폴더 | 역할 | Claude |
|---|---|---|
| `notes/` | 기록 | 묻지 않고 쓴다 |
| `tests/` | 기능 중심 테스트 | 테스트 스킬로 만들 때만 쓴다. 기준점 커밋 뒤에는 고치지 않는다 |
| `tests/expected/` | 원본이 낸 기대값 | **고치지 않는다.** 만들 때 한 번만, 원본(`.venv`)의 실제 출력에서만 쓴다 |
| `requirements/` · `requirements.txt` | 의존성 | 묻고 고친다 |
| `.claude/` · `CLAUDE.md` · `harness/` | 하네스 | 사람이 확인하며 쓴다 |
| `bakerydemo/`(앱 코드) | 앱 | 올리기 단계에서만, 문제 범위 안의 파일만 고친다 |
| `.venv` · `bakerydemodb` · `bakerydemo/base/fixtures/` | 원본 가상환경 · 실제 DB · 예제 데이터 | 건드리지 않는다. DB는 백업 뒤 사람이 승인할 때만 올린다 |

## 공통 규칙
- 목표 판으로 **한 번에** 올린다. 새 가상환경 `.venv312`에 설치하고 원본 `.venv`와 태그 `legacy-start`는 건드리지 않는다.
- 테스트가 실패하면 **테스트와 기대값은 그대로 두고** 멈춰서 원인부터 보고한다. 앱 코드만 고친다.
- 기대값은 업무 규칙이 아니라 원본이 실제로 낸 출력이다. 원본의 버그도 지키고 표시만 한다.
- 새 판이 원본과 다른 결과를 내면(새 판의 버그 수정 포함) 임의로 정하지 않고 사람에게 묻는다. 결정은 `notes/decisions.md`에 까닭과 함께 한 줄로 적는다.
- 실제 DB(`bakerydemodb`)는 올리기 전에 백업이 있는지 확인하고, 테스트가 모두 통과한 뒤 사람이 승인하면 올린다.
- 커밋 · 태그 · push는 **사람이 요청할 때만** 한다(2026-12-09 사용자가 Claude에게 맡기기로 했다 — notes/decisions.md). 요청받지 않으면 하지 않고, 태그 `legacy-start`는 옮기거나 지우지 않는다.
- 확인하지 못한 것은 「추측」이라고 쓴다.

## 보고 형식
1. 결론 한 줄
2. 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 읽을 곳: 이번에 바꾼 파일과 절
4. 사람이 판단할 것 1~3줄
- 테스트 결과는 명령 출력에서만 옮긴다.
