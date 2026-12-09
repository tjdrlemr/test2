# 한 번에 올리기 계획 (승인 전 — 아직 아무것도 설치하거나 고치지 않았다)

목표: Wagtail 8.1 · Django 6 · Python 3.12. 근거: notes/gap.md, 기준점 태그 baseline-tests(테스트 24개, 원본에서 모두 통과).

## 지킬 것
- 원본 가상환경 `.venv`와 태그 legacy-start · baseline-tests는 건드리지 않는다.
- 테스트와 기대값(tests/)은 고치지 않는다. 실패하면 앱 코드만 고친다. 막히면 멈추고 보고한다.
- 예제 데이터 `bakerydemo/base/fixtures/`는 고치지 않는다.
- 실제 DB(bakerydemodb)는 이 단계에서 올리지 않는다(테스트가 모두 통과한 뒤 별도 승인).

## PyPI에서 확인한 것 (2026-12-09)
| 패키지 | 최신 | 비고 |
|---|---|---|
| wagtail | 8.1.1 | Python >=3.11, Django >=5.2 |
| django | 6.1.4 | Python >=3.12 |
| django-debug-toolbar | 9.0.0 | django >=5.2 (기존 <4는 불가) |
| django-taggit | 7.0.0 | django >=5.2. 단, Wagtail 8.1은 taggit <7을 요구한다 → 6.x가 설치될 것 |
| wagtail-modeladmin | 2.5.0 | Wagtail >=7.0. 8.1에서 없어진 modeladmin을 대신하는 별도 패키지 |
| wagtailfontawesome | 1.2.1 | 요구 범위는 넓다(Django >=1.7.1). 8.1에서 실제로 동작하는지는 설치해 봐야 안다 [추측] |
| django-dotenv | 1.4.2 | 요구 범위 없음 |
| pillow | 13.0.0 | Python >=3.11 (Wagtail 8.1은 >=9.1) |
| whitenoise, psycopg2 등 운영용 | — | 이번 범위 밖(decisions.md) |

## 순서
1. **준비**: 서버가 꺼져 있는지, `..\bakerydemodb.before` 백업이 있는지 확인한다.
2. **새 가상환경**(확인 창이 뜬다): 키트 Python 3.12로 `.venv312`를 만든다.
   `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312`
3. **의존성 고치기**(`requirements/base.txt`, 확인 창이 뜬다): Django 6 · Wagtail 8.1 · debug-toolbar 최신 · (결정 1) wagtail-modeladmin · django-dotenv 최신. 범위는 `>=`로 두고 resolver가 맞는 판을 고르게 한다.
4. **설치**(확인 창이 뜬다): `.\.venv312\Scripts\python.exe -m pip install -r requirements/base.txt` → `pip check`. 충돌하면 어느 패키지가 어느 범위를 요구하는지 보고하고 멈춘다.
5. **코드 고치기**(gap.md C1~C10, 앱 코드만, 한 번에 하나씩 `manage.py check`로 확인):
   - 모든 `wagtail.core.*` import → `wagtail.models` · `wagtail.fields` · `wagtail.blocks` (11곳 + 옛 마이그레이션의 import)
   - `wagtail.admin.edit_handlers` → `wagtail.admin.panels`, `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel` → `FieldPanel` (53곳)
   - `settings/base.py`: `'wagtail.core'` 앱 등록 제거/교체, `USE_L10N` 제거, (결정 1)에 따라 modeladmin 앱, debug toolbar 처리
   - `urls.py`: `wagtail.core.urls` → 새 위치, debug toolbar import
   - `search/views.py`: 검색 호출이 8.1에서 그대로 되는지 확인(`Query`)
   - `StreamField`: `use_json_field` 등 8.1 요구에 맞추고, 새 마이그레이션이 필요하면 만든다(결정 2)
6. **점검**: `manage.py check` → `makemigrations --check --dry-run` → 빠진 마이그레이션 처리.
7. **테스트**: `.\.venv312\Scripts\python.exe manage.py test` — 24개가 모두 통과할 때까지 5번으로 돌아간다. 실패하면 테스트·기대값은 두고 원인부터 본다.
8. **보고**: 설치된 판, 테스트 결과, 바꾼 파일 표. 새 판이 원본과 다른 결과를 내면(예: 태그 링크 · API 꼴) 임의로 정하지 않고 사용자에게 묻는다(notes/decisions.md에 기록).
9. **그 뒤**(별도 승인): 실제 DB 올리기 — 백업 확인, `migrate`, 검색 색인 다시 만들기, 페이지 30(DB 31) · 이미지 37 비교. 그다음 ☰ 메뉴와 화면을 브라우저(CDP)로 확인한다.

## 결정이 필요한 것 (제 추천)
1. 관리 메뉴용 modeladmin(빵 재료·종류·나라·사람·푸터): **`wagtail-modeladmin` 2.5.0을 설치해 유지(추천)** / 앱에서 빼기. 관리 화면은 범위 밖이지만, 빼면 `base/wagtail_hooks.py`의 메뉴가 사라진다.
2. `StreamField` 본문 저장 방식: **8.1이 요구하는 대로 JSON 방식으로 올리고, 새 마이그레이션이 만들어지면 그대로 쓴다(추천)**. 실제 DB의 본문이 깨지는지는 DB를 올릴 때 확인한다.
3. 막히면 교안대로 기준점으로 돌아가 판을 나눠 올린다(순서는 Wagtail 지원 표). 지금은 한 번에 시도한다.

## 위험(추측)
- wagtailfontawesome 1.2.1이 8.1에서 안 뜰 수 있다. 그러면 대체(아이콘 CSS를 직접 넣기 등)를 정해야 한다.
- 옛 마이그레이션 24개가 `wagtail.core.*`를 import하면 8.1에서 import 오류가 난다. 마이그레이션 파일의 import만 고치는 것이 안전한지 확인한다.
- 태그 링크, API 응답 꼴, 검색 결과 순서가 8.1에서 달라질 수 있다.
