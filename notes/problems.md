# 문제 기록 — 초안 (Claude가 notes/gap.md · notes/keep.md로 묶었다. 무엇을 풀지는 사용자가 고른다)

- 목표: Wagtail 8.1 · Django 6 · Python 3.12, 유저 기능은 그대로 (notes/request.md)
- 근거의 [확인]/[추측] 표시는 notes/gap.md를 따른다. [추측]이 남은 문제는 4부에서 실제로 설치해 확인한다.
- 문제 하나에 넷을 적는다: 문제 · 근거 · 완료 상태 · 확인 방법.

## 풀 문제 후보

### H1. 판 사슬: Python · Django · Wagtail · 의존성이 서로 묶여 한 번에 올려야 한다 — 함께 풀 문제(H2·H3과 얽힘)
- 문제: 의존성이 2022년 범위에 묶여 있어 하나씩 올릴 수 없다. Wagtail 8.1은 Django >=5.2·Python >=3.11을 요구하고, Django 6은 Python >=3.12를 요구한다. Pillow 9.5는 3.12용 설치 파일이 없다.
- 근거: requirements/base.txt:1,3 · setup/lock-2022.txt(django 4.0.10, wagtail 2.16.3, pillow 9.5.0, taggit 2.1.0, filter 21.1, willow 1.4.1 …) · 8.1 `requires_dist` (gap.md P1~P3, P7)
- 완료 상태: 새 가상환경(.venv312)의 Python이 3.12이고 `pip show`에 Wagtail 8.1 · Django 6이 나온다. `pip check`에 충돌이 없다.
- 확인 방법: `.\.venv312\Scripts\python.exe --version` · `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe -m pip check`

### H2. 서버가 뜨지 못한다: 8.1에 없는 모듈을 import하고 앱으로 등록한다
- 문제: `wagtail.core`, `wagtail.admin.edit_handlers`, `wagtail.snippets.edit_handlers`, `wagtail.contrib.modeladmin`이 8.1에 없다. 코드 import 11곳과 `INSTALLED_APPS`가 이것을 쓴다. 패널 클래스 이름(`StreamFieldPanel` 등 53곳)도 바뀌었을 것이다 [추측]. 설정의 `USE_L10N`도 Django 5에서 없어졌다 [추측].
- 근거: settings/base.py:57,60,152 · urls.py:9 · base/models.py:8,16-17 · base/blocks.py:3 · blog/models.py:13-15,18 · breads/models.py:7,10-11 · locations/models.py:9-11 · search/views.py:5 · base/templatetags/navigation_tags.py:3 · base/wagtail_hooks.py:1 · 8.1 휠 파일 목록 (gap.md C1~C6, C8)
- 완료 상태: `manage.py check`가 오류 없이 끝나고 서버가 8040에서 뜬다. 관리 메뉴용 앱(modeladmin)을 어떻게 할지는 사용자가 정한다(8.1에 없다. 관리 화면은 범위 밖).
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py check` · `.\.venv312\Scripts\python.exe manage.py runserver 8040` 후 / 열기

### H3. 서버 기동을 막는 낡은 부품: debug toolbar · wagtailfontawesome · django-dotenv · setuptools 의존
- 문제: `urls.py:5`가 `debug_toolbar`를 무조건 import하고, 설치된 판(>=3.2,<4)이 Django 6을 지원하지 않을 수 있다 [추측]. wagtailfontawesome(`{% fontawesome_css %}`)과 django-dotenv도 8.1·3.12에서 되는지 모른다 [추측]. 지금은 setuptools==81이 있어야 서버가 뜬다.
- 근거: requirements/base.txt:2,4,5 · urls.py:5,24 · settings/base.py:66,78 · templates/includes/head.html:30-31 · setup/lock-2022.txt 2행 (gap.md P4~P7)
- 완료 상태: setuptools를 따로 고정하지 않아도 새 가상환경에서 서버가 뜨고, 홈의 아이콘이 원본처럼 보인다.
- 확인 방법: `.\.venv312\Scripts\python.exe -m pip list`에 setuptools 고정이 없고, 서버를 켜 홈(/)과 아이콘 확인

### H4. 데이터: 본문(StreamField)과 DB가 새 판에서 그대로 읽힌다
- 문제: `StreamField` 7곳이 옛 저장 방식이라 변환이 필요할 수 있다 [추측]. 앱 마이그레이션 24개가 옛 `wagtail.core`를 가리킨다. 실제 DB를 새 판에서 migrate해야 한다.
- 근거: base/models.py:124,174,306,350 · blog/models.py:70 · breads/models.py:101 · locations/models.py:142 · */migrations/*.py 24개 (gap.md D1~D3). 기준값: 페이지 30 · 이미지 37 (keep.md 25번). 백업: ..\bakerydemodb.before
- 완료 상태: `migrate` 후 페이지 30 · 이미지 37이 그대로이고, 빵 · 블로그 · 매장 본문이 올리기 전과 같이 화면에 나온다. `makemigrations --check --dry-run`에 빠진 마이그레이션이 없다.
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` · Django shell로 `Page.objects.count()`와 `Image.objects.count()` · keep.md 3~11번 화면

### H5. 검색이 같은 결과를 낸다
- 문제: 8.1이 검색 내부를 바꿔 `Query.get()` · `.search()` 동작이 달라질 수 있다 [추측]. 마이그레이션 뒤 색인을 다시 만들지 않으면 결과가 비거나 달라진다.
- 근거: search/views.py:6,17-40 · settings/base.py:179 · 8.1 휠(wagtail/search, modelsearch 요구) (gap.md C7, D4)
- 완료 상태: /search/?q=bread가 올리기 전과 같은 6건이고, ?q= 는 「You didn't search for anything!」이다.
- 확인 방법: keep.md 14~16번을 새 서버에서 다시 보기, 기능 중심 테스트

### H6. 외부 연동 API 응답이 그대로다
- 문제: 8.1이 django-ninja · pydantic을 새로 요구하고 API 쪽이 바뀌었다 [추측]. `/api/v2/` 응답의 항목 이름과 값이 달라지면 외부 시스템이 깨진다.
- 근거: bakerydemo/api.py:1-11(pages · images · documents 등록) · 8.1 휠(wagtail/documents/api/v2 존재) · keep.md 21~24번 (gap.md C10)
- 완료 상태: /api/v2/pages/ total_count 30, images 37, documents 0이고, 항목 이름(키)이 올리기 전과 같다.
- 확인 방법: 원본 응답 기록(tests/expected/)과 새 응답을 비교하는 테스트

### H7. 화면: ☰ 메뉴가 계속 열린다
- 문제: ☰ 접기가 jQuery 1.12.4와 bootstrap.js 3.3.7에 기댄다. 새 판에서는 건드리지 않아도 되지만, 이 JS를 바꾸게 되면 메뉴가 안 열릴 수 있다(원본 동작은 확인했다).
- 근거: templates/base.html:42-43 · templates/includes/header.html:8 · keep.md 2번 (gap.md F1)
- 완료 상태: 400px 창에서 ☰ 누르면 메뉴 6개가 펼쳐진다.
- 확인 방법: 브라우저에서 창을 좁혀 ☰ 클릭(원본 스크린샷과 비교)

### H8. 테스트가 하나도 없다 — 올리기 전에 먼저 풀 문제
- 문제: 저장소에 테스트가 0개라 올리다 깨져도 알 수 없다.
- 근거: find로 test*.py 없음(2026-12-09) · 교안 1부
- 완료 상태: keep.md 25줄이 테스트로 있고, 원본(legacy-start · .venv)에서 모두 통과하며, 일부러 넣은 버그마다 FAIL이 뜬다.
- 확인 방법: `.\.venv\Scripts\python.exe manage.py test` 통과 + 뮤테이션 표

## 올리지 않은 줄 (gap.md에서 문제로 안 뽑은 것 — 이유)
- P8 production.txt의 옛 운영 의존성(elasticsearch 5.5.3, boto3 1.9, whitenoise 5.0 등) — 로컬 실행 · 테스트에 쓰이지 않는다. 운영 배포는 이 챌린지의 완료 조건 밖이다. (결정 필요: 범위에 넣을지)
- C9 `STATICFILES_STORAGE`(production.py:92) — 운영 설정에만 있다.
- F2 IE8용 html5shiv · respond, FontAwesome 글꼴 — 새 판에서 막지 않는다.
- F3 `{% load static %}` — 새 판에서도 쓸 수 있을 것이다 [추측].
- 하드코딩된 `SECRET_KEY`(settings/base.py:23)와 Google Maps 키(settings/base.py:176) — 올리기를 막지 않는다. 다만 공개 레포에 올릴 때 노출되므로 push 전에 따로 정한다(보안 점검).

## 풀 순서 제안 (사용자가 바꿀 수 있다)
H8(테스트) → H1·H2·H3(한 번에) → H4(데이터) → H5·H6·H7(테스트가 지켜 준다)
