"""기능 중심 테스트의 공통 부품.

- load_data(): 테스트 DB에 원본 서버와 같은 예제 데이터를 넣는다(이미지 파일은 bakerydemo/media에 이미 있다).
- COLLECTORS: 기능마다 「유저가 보는 결과」를 JSON으로 뽑는 함수. 글 · 순서 · 링크로만 뽑고 HTML 구조(class · 태그)에는 기대지 않는다.
  같은 함수를 (1) 원본에서 한 번 돌려 tests/expected/*.json을 만들 때, (2) 새 판에서 비교할 때 쓴다.
- 이 파일은 Wagtail 2.16과 8.1 양쪽에서 돌아야 하므로 판에 따라 바뀌는 import(wagtail.core 등)를 쓰지 않는다.
"""
import json
import os
import re
from datetime import datetime
from unittest import mock

from bs4 import BeautifulSoup
from django.apps import apps
from django.conf import settings
from django.core import mail
from django.core.management import call_command

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED_DIR = os.path.join(HERE, 'expected')


def load_data():
    fixture = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures', 'bakerydemo.json')
    # load_initial_data와 같게: 마이그레이션이 만든 기본 Site · 페이지를 지우고 예제 데이터를 넣는다
    site_model = apps.get_model('wagtailcore', 'Site')
    page_model = apps.get_model('wagtailcore', 'Page')
    if site_model.objects.filter(hostname='localhost').exists():
        site_model.objects.get(hostname='localhost').delete()
    if page_model.objects.filter(title='Welcome to your new Wagtail site!').exists():
        page_model.objects.get(title='Welcome to your new Wagtail site!').delete()
    call_command('loaddata', fixture, verbosity=0)
    call_command('update_index', verbosity=0)


def norm(text):
    return ' '.join(text.split())


def soup(resp):
    return BeautifulSoup(resp.content.decode('utf-8'), 'html.parser')


def links(s, selector):
    return [(norm(a.get_text()), a.get('href')) for a in s.select(selector)]


# ---- 메뉴 -------------------------------------------------------------

def c_menu_items(client):
    s = soup(client.get('/'))
    h1 = s.find('h1')
    return {
        'home_h1': norm(h1.get_text()) if h1 else None,
        'menu': links(s, '#main-navigation li.presentation > a'),
        'has_search_box': s.select_one('input[name=q]') is not None,
    }


def c_menu_toggle_markup(client):
    s = soup(client.get('/'))
    btn = s.select_one('button.navbar-toggle')
    return {
        'button': btn is not None,
        'target': btn.get('data-target') if btn else None,
        'aria_label': btn.get('aria-label') if btn else None,
        'nav_present': s.select_one('#main-navigation') is not None,
    }


# ---- 블로그 -----------------------------------------------------------

def _blog_posts(s):
    out = []
    for li in s.select('li.blog-list-item'):
        a = li.find('a')
        out.append({
            'title': norm(li.select_one('h2.blog-list-title').get_text()),
            'href': a.get('href'),
            'footer': norm(li.select_one('.footer').get_text()),
        })
    return out


def c_blog_order(client):
    return _blog_posts(soup(client.get('/blog/')))


def c_blog_tags(client):
    s = soup(client.get('/blog/'))
    tags = links(s, 'ul.blog-tags li a')
    per_tag = {}
    for text, href in tags:
        # 원본의 태그 링크는 끝에 /가 없어 301로 /가 붙은 주소로 간다 — 리디렉션까지 지킨다
        resp = client.get(href, follow=True)
        ts = soup(resp)
        outline = ts.select_one('span.outline')
        per_tag[text] = {
            'redirect_chain': [[url, code] for url, code in resp.redirect_chain],
            'status': resp.status_code,
            'viewing': norm(outline.get_text()) if outline else None,
            'titles': [p['title'] for p in _blog_posts(ts)],
        }
    return {'tags': tags, 'per_tag': per_tag}


def c_blog_unknown_tag(client):
    resp = client.get('/blog/tags/zzz/')
    followed = client.get('/blog/tags/zzz/', follow=True)
    return {
        'status': resp.status_code,
        'location': resp.get('Location'),
        'message_shown': 'There are no blog posts tagged with' in followed.content.decode('utf-8'),
        'final_titles': [p['title'] for p in _blog_posts(soup(followed))],
    }


def c_blog_authors(client):
    out = {}
    for post in _blog_posts(soup(client.get('/blog/'))):
        s = soup(client.get(post['href']))
        out[post['title']] = {
            'authors': [norm(a.get_text()) for a in s.select('.blog-avatars .author')],
            'byline': [norm(b.get_text()) for b in s.select('.blog-byline')],
            'tags': links(s, 'a.btn.btn-sm'),
        }
    return out


# ---- 빵 ---------------------------------------------------------------

def _breads(s):
    out = []
    for a in s.select('a.bread-list-item'):
        out.append({
            'title': norm(a.find('h2').get_text()),
            'href': a.get('href'),
            'meta': [norm(li.get_text()) for li in a.select('ul.bread-meta li')],
        })
    return out


def c_breads_list(client):
    return _breads(soup(client.get('/breads/')))


def c_breads_page_param(client):
    out = {}
    for param in ('', '?page=1', '?page=2', '?page=999', '?page=abc'):
        resp = client.get('/breads/' + param)
        out[param or 'none'] = {'status': resp.status_code,
                                'titles': [b['title'] for b in _breads(soup(resp))]}
    return out


def c_bread_detail_origin_type(client):
    out = {}
    for bread in _breads(soup(client.get('/breads/'))):
        s = soup(client.get(bread['href']))
        meta = {}
        for li in s.select('ul.bread-meta > li'):
            h4 = li.find('h4')
            if h4:
                ul = li.find('ul')
                meta[norm(h4.get_text())] = (
                    [norm(i.get_text()) for i in ul.find_all('li')] if ul
                    else norm(li.find('p').get_text()))
        out[bread['title']] = {'h1': norm(s.find('h1').get_text()), 'meta': meta}
    return out


# ---- 매장 -------------------------------------------------------------

def _locations(s):
    out = []
    for div in s.select('div.location-list-item'):
        a = div.find('a')
        out.append({
            'title': norm(div.select_one('span.title').get_text()),
            'href': a.get('href'),
            'address': norm(div.find('address').get_text()),
        })
    return out


def c_locations_list(client):
    resp = client.get('/locations/')
    s = soup(resp)
    return {'locations': _locations(s), 'shows_hours': 'Opening hours' in resp.content.decode('utf-8')}


def _location_detail(client, href):
    s = soup(client.get(href))
    h1 = s.find('h1')
    stand = s.select_one('p.stand-first')
    return {
        'h1': norm(h1.get_text()) if h1 else None,
        'status_text': norm(stand.get_text()) if stand else None,
        'hours': [norm(t.get_text()) for t in s.select('time.location-time')],
        'address': norm(s.select_one('.location-address address').get_text()),
    }


class _FixedClock(datetime):
    fixed = None

    @classmethod
    def now(cls, tz=None):
        return cls.fixed


# 시각을 고정해 영업 상태를 본다(월 · 금 · 토 · 일, 낮과 밤)
FIXED_TIMES = {
    'mon_12:00': datetime(2026, 12, 7, 12, 0),
    'fri_12:00': datetime(2026, 12, 11, 12, 0),
    'sat_23:30': datetime(2026, 12, 12, 23, 30),
    'sun_10:00': datetime(2026, 12, 13, 10, 0),
    'wed_06:30': datetime(2026, 12, 9, 6, 30),
}


def c_location_hours_and_open_status(client):
    out = {}
    hrefs = [loc['href'] for loc in _locations(soup(client.get('/locations/')))]
    for href in hrefs:
        detail = _location_detail(client, href)
        statuses = {}
        for name, when in FIXED_TIMES.items():
            _FixedClock.fixed = when
            with mock.patch('bakerydemo.locations.models.datetime', _FixedClock):
                statuses[name] = _location_detail(client, href)['status_text']
        out[href] = {'hours': detail['hours'], 'open_status_at': statuses}
    return out


def c_quirk_location_slug_title(client):
    """원본의 특이점: 예제 데이터에서 주소(slug)와 제목이 어긋난다."""
    out = {}
    for loc in _locations(soup(client.get('/locations/'))):
        out[loc['href']] = _location_detail(client, loc['href'])['h1']
    return out


def c_location_map_in_page(client):
    out = {}
    for loc in _locations(soup(client.get('/locations/'))):
        html = client.get(loc['href']).content.decode('utf-8')
        out[loc['href']] = {
            'map_div': 'id="map"' in html,
            'maps_script': 'maps.googleapis.com/maps/api/js' in html,
            'has_key_param': re.search(r'maps/api/js\?key=[^&"]+&', html) is not None,
        }
    return out


# ---- 검색 -------------------------------------------------------------

SEARCH_QUERIES = ['bread', 'baking', 'the', 'sweet', 'a', 'yeast', 'cake', 'icelandic', 'zzzz', '']


def _search(client, query, page=None):
    url = '/search/?q=' + query + ('&page=%s' % page if page else '')
    resp = client.get(url)
    s = soup(resp)
    items = []
    for li in s.select('ul li h4'):
        a = li.find('a')
        label = norm(li.get_text().replace(a.get_text(), '')) if a else norm(li.get_text())
        items.append({'kind': label, 'title': norm(a.get_text()) if a else None,
                      'href': a.get('href') if a else None})
    text = norm(soup(resp).get_text())
    return {
        'status': resp.status_code,
        'items': items,
        'no_results': 'No results found' in text,
        'nothing_searched': 'search for anything' in text,
    }


def c_search_results(client):
    return {q or '(empty)': _search(client, q) for q in SEARCH_QUERIES}


def c_search_empty(client):
    return _search(client, '')


def c_search_page_size(client):
    out = {}
    for q in SEARCH_QUERIES:
        if not q:
            continue
        first = _search(client, q)
        out[q] = {'page1': len(first['items']),
                  'page2': len(_search(client, q, 2)['items']),
                  'page999': len(_search(client, q, 999)['items'])}
    return out


# ---- 문의 -------------------------------------------------------------

def c_contact_form_thanks(client):
    resp = client.get('/contact-us/')
    s = soup(resp)
    purposes = [o.get('value') for o in s.select('select[name=purpose] option')]
    fields = sorted(i.get('name') for i in s.select('form input, form select, form textarea')
                    if i.get('name') and i.get('name') != 'csrfmiddlewaretoken'
                    and i.get('type') != 'submit' and i.get('name') != 'q')
    submission = apps.get_model('wagtailforms', 'FormSubmission')
    before = submission.objects.count()
    mail.outbox = []
    post = client.post('/contact-us/', {
        'subject': 'keep-check', 'your_name': 'Tester', 'your_email': 'tester@example.com',
        'purpose': purposes[0] if purposes else '', 'body': 'legacy baseline check',
    })
    ps = soup(post)
    h1 = ps.find('h1')
    return {
        'form_fields': fields,
        'purposes': purposes,
        'status': post.status_code,
        'h1': norm(h1.get_text()) if h1 else None,
        'thanks_text': [norm(p.get_text()) for p in ps.select('.container p')
                        if 'received your message' in p.get_text() or 'Thanks' in p.get_text()],
        'submissions_added': submission.objects.count() - before,
        'emails_sent': len(mail.outbox),
    }


# ---- 기타 화면 --------------------------------------------------------

def c_gallery(client):
    resp = client.get('/gallery/')
    s = soup(resp)
    intro = s.select_one('p.intro')
    return {
        'status': resp.status_code,
        'intro': norm(intro.get_text()) if intro else None,
        'captions': [norm(f.get_text()) for f in s.select('figure.gallery-figure figcaption')],
    }


def c_about_page(client):
    resp = client.get('/about/')
    s = soup(resp)
    first = s.select_one('.container p, .container .intro')
    return {'status': resp.status_code, 'h1': norm(s.find('h1').get_text()) if s.find('h1') else None,
            'starts_with': norm(first.get_text())[:60] if first else None,
            'text_starts_welcome': 'Welcome to the Wagtail Demo Site!' in norm(s.get_text())}


def c_sitemap(client):
    resp = client.get('/sitemap.xml')
    return {'status': resp.status_code,
            'locs': re.findall(r'<loc>(.*?)</loc>', resp.content.decode('utf-8'))}


# ---- 외부 연동 API ----------------------------------------------------

def _api(client, url):
    resp = client.get(url)
    return {'status': resp.status_code, 'json': json.loads(resp.content.decode('utf-8'))}


def c_api_pages(client):
    return {'list': _api(client, '/api/v2/pages/'),
            'limit_error': _api(client, '/api/v2/pages/?limit=100')}


def c_api_images(client):
    return {'list': _api(client, '/api/v2/images/')}


def c_api_documents(client):
    return {'list': _api(client, '/api/v2/documents/')}


# ---- 데이터 -----------------------------------------------------------

def c_data_counts(client):
    return {
        'pages_in_db': apps.get_model('wagtailcore', 'Page').objects.count(),
        'live_pages': apps.get_model('wagtailcore', 'Page').objects.live().count(),
        'images': apps.get_model('wagtailimages', 'Image').objects.count(),
        'documents': apps.get_model('wagtaildocs', 'Document').objects.count(),
    }


COLLECTORS = {
    'menu_items': c_menu_items,
    'menu_toggle_markup': c_menu_toggle_markup,
    'blog_order': c_blog_order,
    'blog_tags': c_blog_tags,
    'blog_unknown_tag_redirect': c_blog_unknown_tag,
    'blog_authors': c_blog_authors,
    'breads_list': c_breads_list,
    'breads_page_param': c_breads_page_param,
    'bread_detail_origin_type': c_bread_detail_origin_type,
    'locations_list': c_locations_list,
    'location_hours_and_open_status': c_location_hours_and_open_status,
    'quirk_location_slug_title': c_quirk_location_slug_title,
    'location_map_in_page': c_location_map_in_page,
    'search_results': c_search_results,
    'search_empty': c_search_empty,
    'search_page_size': c_search_page_size,
    'contact_form_thanks': c_contact_form_thanks,
    'gallery': c_gallery,
    'about_page': c_about_page,
    'sitemap': c_sitemap,
    'api_pages': c_api_pages,
    'api_images': c_api_images,
    'api_documents': c_api_documents,
    'data_counts': c_data_counts,
}


def expected_path(name):
    return os.path.join(EXPECTED_DIR, name + '.json')


def read_expected(name):
    with open(expected_path(name), encoding='utf-8') as f:
        return json.load(f)


def jsonable(value):
    """비교를 위해 JSON을 한 번 거친다(튜플 → 리스트 등)."""
    return json.loads(json.dumps(value, ensure_ascii=False))
