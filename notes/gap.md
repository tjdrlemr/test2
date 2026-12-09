# 차이 분석 — 2022년 원본(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22) → Wagtail 8.1 · Django 6 · Python 3.12

조사만 했다. 아무것도 고치거나 설치하지 않았다(휠은 별도 폴더에 받아 목록만 열었다).
근거 표시: **[확인]** = 이 PC에서 명령이나 파일로 직접 본 것, **[추측]** = 릴리스 노트나 실제 실행으로 아직 확인하지 못한 것(올릴 때 확인).

## 목표 판이 요구하는 것 (PyPI, 2026-12-09)
| 항목 | 값 | 근거 |
|---|---|---|
| Wagtail 8.1 | Python >=3.11, Django >=5.2 | [확인] pypi.org/pypi/wagtail/8.1/json `requires_python`, `requires_dist` |
| Wagtail 8.1 새 의존성 | django-modelcluster >=6.5, django-taggit >=5.0, django-treebeard >=4.8, djangorestframework >=3.18, django-filter >=23.3, draftjs_exporter >=7.3, Willow >=1.11, beautifulsoup4 >=4.13.3, laces, django-tasks, modelsearch, swapper, django-ninja, pydantic, django-permissionedforms | [확인] 같은 응답 |
| Django 6.x | Python >=3.12 | [확인] pypi.org/pypi/django/6.0/json |
| 최신 Wagtail | 8.1.1 | [확인] pypi.org/pypi/wagtail/json |

## 1. 패키지 — 올리기를 막는 것
| # | 막는 것 | 근거 | 확인 |
|---|---|---|---|
| P1 | `requirements/base.txt`가 Django `>=4.0,<4.1`, Wagtail `>=2.16,<2.17`로 묶어 둔다. 8.1은 Django >=5.2를 요구하므로 둘 다 충돌한다 | requirements/base.txt:1,3 · 8.1 요구 범위 | [확인] |
| P2 | 설치된 판이 전부 2022년 묶음이다: django-modelcluster 5.3, django-taggit 2.1.0, django-treebeard 4.7.1, djangorestframework 3.15.1, django-filter 21.1, draftjs-exporter 2.1.7, willow 1.4.1, beautifulsoup4 4.9.3. 8.1은 각각 더 높은 판을 요구한다(위 표) | setup/lock-2022.txt | [확인] |
| P3 | Pillow 9.5.0은 Python 3.12용 설치 파일이 없다. Wagtail 2.16이 Pillow를 10 아래로 묶는다 | lock-2022.txt `pillow==9.5.0`, 교안 1부 | [확인](교안) · 설치 실패는 [추측] |
| P4 | `wagtailfontawesome>=1.1.3,<1.2`는 Wagtail 2.x용이다. 8.1에서 쓸 수 있는 판이 있는지, 템플릿의 `{% fontawesome_css %}`가 계속 되는지 모른다 | requirements/base.txt:4, templates/includes/head.html:30-31 | [추측] |
| P5 | `django-debug-toolbar>=3.2,<4`는 Django 6을 지원하지 않을 가능성이 크다. 그리고 `urls.py:5,24`가 `import debug_toolbar`를 무조건 한다. 설치가 안 되면 서버가 못 뜬다 | requirements/base.txt:5, urls.py:5,24, settings/base.py:66,78 | [추측] |
| P6 | `django-dotenv==1.4.1`은 낡은 패키지다. 실행 때 `dotenv.py:56` 경고가 이미 난다. 3.12에서 동작하는지 모른다 | requirements/base.txt:2 | [추측] |
| P7 | 설치 목록에 `setuptools==81.0.0`을 일부러 넣어야 서버가 뜬다(`pkg_resources` 때문). 새 가상환경에서도 같은 문제가 난다 | lock-2022.txt 2행, wagtailfontawesome의 `pkg_resources` 경고 | [확인](경고 출력) |
| P8 | 운영용 `requirements/production.txt`도 옛 판에 묶여 있다: elasticsearch==5.5.3, boto3==1.9.189, google-cloud-storage==1.20.0, django-storages<1.9, whitenoise<5.1, psycopg2<3, uwsgi<2.1, dj-database-url==0.4.1, botocore<1.13. 3.12/Django 6에서 설치되거나 동작하는지 모른다 | requirements/production.txt | [추측] — 이 챌린지의 로컬 실행에는 안 쓰이므로 올리기 범위에 넣을지는 결정할 일 |

## 2. 코드 — 8.1에서 없어졌거나 옮겨진 것
8.1 휠(wagtail-8.1-py3-none-any.whl)의 파일 목록을 직접 열어 본 결과다.

| # | 막는 것 | 근거 | 확인 |
|---|---|---|---|
| C1 | `wagtail.core`가 8.1에 없다(`wagtail/core/` 0개). 새 위치는 `wagtail.models`(20개)·`wagtail.fields`·`wagtail.blocks` | 8.1 휠 목록. 쓰는 곳: settings/base.py:60(`INSTALLED_APPS`), urls.py:9, base/models.py:16-17, base/blocks.py:3, blog/models.py:14-15, breads/models.py:10-11, locations/models.py:9,11, search/views.py:5, base/templatetags/navigation_tags.py:3, base/management/commands/load_initial_data.py:8 | [확인] |
| C2 | `wagtail.admin.edit_handlers`가 없다(0개). 새 위치는 `wagtail.admin.panels`(14개) | 8.1 휠 목록. 쓰는 곳: base/models.py:8, blog/models.py:13, breads/models.py:7, locations/models.py:10 | [확인] |
| C3 | `wagtail.snippets.edit_handlers`가 없다(0개) | 8.1 휠 목록. 쓰는 곳: blog/models.py:18 | [확인] |
| C4 | `wagtail.contrib.modeladmin`이 8.1에 없다(0개). 관리 메뉴 "Wagtail Bakery"(빵 재료·종류·나라·사람·푸터)가 이 앱으로 만들어진다 | 8.1 휠 목록. 쓰는 곳: settings/base.py:57, base/wagtail_hooks.py:1-40. 관리 화면은 범위 밖이지만, 앱이 없으면 `INSTALLED_APPS`에서 서버가 안 뜬다 | [확인] |
| C5 | `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`은 이름이 바뀌었거나 없어졌을 것이다. 53곳에서 패널을 쓴다 | blog/models.py:13-18, base/models.py:8-19 등 `*Panel` 53곳 | [추측] — 8.1에서 `wagtail.admin.panels`를 열어 확인 |
| C6 | `wagtail.images.edit_handlers`는 파일이 남아 있다(1개). 옛 이름 호환용인지 알 수 없다 | 8.1 휠 목록 | [확인](존재) · 내용은 [추측] |
| C7 | `wagtail.search`는 남아 있다(index.py, models.py, query.py …). 하지만 8.1이 `modelsearch`를 새로 요구하므로 내부가 바뀌었다. `search/views.py`는 `Query.get()`, `.search()`, `Query.add_hit()`를 쓴다 | 8.1 휠 목록, search/views.py:6,38-40 | 존재 [확인] · 동작 [추측] |
| C8 | 설정에 `USE_L10N = True`가 있다. Django 5에서 없어진 설정이다 | settings/base.py:152 | [추측] |
| C9 | 운영 설정에 `STATICFILES_STORAGE`가 있다. Django 5.1에서 `STORAGES`로 바뀌었다 | settings/production.py:92 | [추측] |
| C10 | `django-ninja`·`pydantic`이 8.1의 새 요구다. 외부 API에 영향이 있는지 모른다 | 8.1 `requires_dist` | [확인](요구) · 영향 [추측] |

## 3. 데이터 · 마이그레이션
| # | 위험 | 근거 | 확인 |
|---|---|---|---|
| D1 | `StreamField` 7곳이 모두 옛 방식(`use_json_field` 없음)이다. 본문 데이터(빵·블로그·매장·홈·갤러리·문의)가 옛 저장 방식으로 DB에 들어 있다. 올릴 때 변환이 필요하고 틀리면 본문이 깨진다 | base/models.py:124,174,306,350, blog/models.py:70, breads/models.py:101, locations/models.py:142 | 사용처 [확인] · 변환 필요 [추측] |
| D2 | 앱 마이그레이션 24개가 옛 `wagtail.core`를 가리킨다. 모델 import가 바뀌면 마이그레이션도 맞춰야 한다 | */migrations/*.py 24개 | 개수 [확인] · 영향 [추측] |
| D3 | 실제 DB(`bakerydemodb`, 1,228,800바이트)를 새 판에서 `migrate`해야 한다. 기준값: 페이지 30, 이미지 37. 되돌릴 백업은 `..\bakerydemodb.before` | notes/keep.md 21-25번 | [확인](백업 해시 일치) |
| D4 | 검색 색인은 DB 백엔드다. 올린 뒤 색인을 다시 만들지 않으면 검색 결과가 비거나 달라질 수 있다 | settings/base.py:179 | [추측] |

## 4. 프런트
| # | 위험 | 근거 | 확인 |
|---|---|---|---|
| F1 | ☰ 메뉴 접기가 jQuery 1.12.4와 bootstrap.js 3.3.7에 기댄다. 지원이 끝난 JS이고 CSS도 bootstrap 3.x다. 이 JS를 새 것으로 바꾸면 ☰가 안 열릴 수 있다. 지금 동작은 확인했다(keep.md 2번) | templates/base.html:42-43, templates/includes/header.html:8(`data-toggle="collapse"`) | [확인] |
| F2 | IE8용 html5shiv·respond와 FontAwesome 글꼴이 남아 있다 | templates/includes/head.html:27,30-31,46-47 | [확인] |
| F3 | 템플릿은 `{% load static %}`을 쓴다. 이 부분은 Django 6에서도 그대로일 것이다 | templates/base.html:41, head.html:1 | [확인](사용) · 호환 [추측] |

## 5. 지킬 기능별 위험 (notes/keep.md 줄마다)
| keep.md | 기능 | 위험 | 막는 것 |
|---|---|---|---|
| 1, 2 | 메뉴·☰ | 중 | F1, P4(아이콘) |
| 3~6 | 블로그 순서·태그·저자 | 중 | C1, D1, P2(django-taggit 2.1→5.x, 태그 URL이 그대로인지), C5 |
| 7~9 | 빵 목록·쪽 나누기·원산지/종류 | 중 | C1, D1, D2 |
| 10~13 | 매장·영업 상태 | 중 | C1, D1, 영업 상태는 `datetime.now()`(시간대 없음, locations/models.py:185-198)이라 Django 6에서도 같게 나올지 [추측] |
| 14~16 | 검색 | **높음** | C7, D4, P2 |
| 17 | 문의 폼 | 중 | `wagtail.contrib.forms`가 8.1에서 바뀌었는지 [추측], base/models.py:330-367 |
| 18, 19 | 갤러리·일반 페이지 | 중 | D1(본문 StreamField) |
| 20 | sitemap.xml | 낮음 | `django.contrib.sitemaps`는 Django에 있다 [추측] |
| 21~24 | 외부 API | **높음** | C10(django-ninja·pydantic 새로 들어옴), `wagtail.api.v2`는 8.1에 남아 있으나(휠 `wagtail/documents/api/v2/` 확인) 응답 꼴이 그대로인지 [추측] |
| 25 | 데이터 페이지 30·이미지 37 | **높음** | D1~D3 |

## 6. 같이 풀어야 하는 것(서로 얽힘)
- P1·P2·P3은 한 덩어리다. Wagtail을 올리려면 Django를 올려야 하고, Python 3.12가 되려면 Pillow를 올려야 한다. 따로 올릴 수 없다.
- C1~C4(import와 설정)를 고쳐야 서버가 뜬다. 서버가 떠야 D1~D4를 시험할 수 있다.
- P5(debug toolbar)가 설치되지 않으면 `urls.py:5` 때문에 서버가 뜨지 않는다. 가장 먼저 풀어야 할 막힘이다.

## 7. 아직 확인하지 못한 것(올릴 때 확인)
- C5, C8, C9, D1, D2, D4, P4~P6, P8, C7·C10의 동작
- 확인 방법: 4부에서 새 가상환경(.venv312)에 8.1을 설치하고 `manage.py check`, `makemigrations --check --dry-run`, 테스트를 돌려 에러 원문으로 확인한다. Wagtail 공식 문서 「Upgrade considerations」도 읽는다.
