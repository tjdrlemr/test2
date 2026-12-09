"""기능 중심 테스트 — notes/keep.md의 줄마다 테스트 하나(notes/test-plan.md 표).

기대값 tests/expected/*.json은 2022년 원본(Wagtail 2.16.3 · Django 4.0.10)이 실제로 낸 출력이다.
「옳은 동작」이 아니라 「지금 동작」을 지킨다. 원본의 특이점은 이름에 quirk를 붙였다.
테스트마다 바로 위 주석에 keep.md의 줄 번호와 기능 이름을 적었다.
"""
from django.test import TestCase

from tests import support


class FeatureTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        support.load_data()

    def got(self, name):
        return support.jsonable(support.COLLECTORS[name](self.client))

    def check(self, name):
        """원본이 낸 기대값과 같은지 본다(다르면 어느 기능인지 이름으로 알려 준다)."""
        self.assertEqual(self.got(name), support.read_expected(name), 'keep.md 기능: ' + name)

    # keep.md 1 — 홈에서 메뉴로 모든 화면에 간다
    def test_menu_items(self):
        got = self.got('menu_items')
        self.assertEqual([m[0] for m in got['menu']],
                         ['Breads', 'Locations', 'Blog', 'Gallery', 'Contact Us', 'About'])
        self.assertEqual(got['home_h1'], 'Welcome to the Wagtail Bakery!')
        self.check('menu_items')

    # keep.md 2 — 좁은 화면에서 ☰ 단추로 메뉴가 열린다(열림 자체는 화면에서 확인한다)
    def test_menu_toggle_markup(self):
        got = self.got('menu_toggle_markup')
        self.assertTrue(got['button'])
        self.assertTrue(got['nav_present'])
        self.check('menu_toggle_markup')

    # keep.md 3 — 블로그 글 목록의 순서
    def test_blog_order(self):
        got = self.got('blog_order')
        self.assertEqual([p['title'] for p in got], [
            'The Great Icelandic Baking Show', 'Desserts with Benefits', 'Bread and Circuses',
            'The Joy of (Baking) Soda', 'The Greatest Thing Since Sliced Bread', 'Tracking Wild Yeast'])
        self.check('blog_order')

    # keep.md 4 — 태그를 누르면 그 태그의 글만 남는다
    def test_blog_tags(self):
        got = self.got('blog_tags')
        self.assertEqual([t[0] for t in got['tags']],
                         ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast'])
        self.assertEqual(got['per_tag']['yeast']['titles'],
                         ['Tracking Wild Yeast', 'Bread and Circuses', 'The Joy of (Baking) Soda'])
        self.assertEqual(got['per_tag']['soda']['titles'], ['The Joy of (Baking) Soda'])
        self.check('blog_tags')

    # keep.md 5 — 없는 태그는 안내 메시지와 함께 블로그 목록으로 돌아간다
    def test_blog_unknown_tag_redirect(self):
        got = self.got('blog_unknown_tag_redirect')
        self.assertEqual((got['status'], got['location']), (302, '/blog/'))
        self.assertTrue(got['message_shown'])
        self.check('blog_unknown_tag_redirect')

    # keep.md 6 — 글에 저자가 보인다
    def test_blog_authors(self):
        self.check('blog_authors')

    # keep.md 7 — 빵 목록(11개, 순서)
    def test_breads_list(self):
        got = self.got('breads_list')
        self.assertEqual(len(got), 11)
        self.assertEqual([b['title'] for b in got][:3], ['Bolani', 'Black bread', 'Bhakri'])
        self.check('breads_list')

    # keep.md 8 — page 값(2 · 999 · abc)은 1쪽과 같은 화면이다
    def test_breads_page_param(self):
        got = self.got('breads_page_param')
        first = got['none']['titles']
        for key in ('?page=1', '?page=2', '?page=999', '?page=abc'):
            self.assertEqual(got[key]['titles'], first, key)
        self.check('breads_page_param')

    # keep.md 9 — 빵마다 원산지와 종류가 보인다
    def test_bread_detail_origin_type(self):
        got = self.got('bread_detail_origin_type')
        self.assertEqual(len(got), 11)
        self.check('bread_detail_origin_type')

    # keep.md 10 — 매장 6곳 목록(목록에는 영업시간이 없다)
    def test_locations_list(self):
        got = self.got('locations_list')
        self.assertEqual([loc['title'] for loc in got['locations']],
                         ['Akranes', 'Hof', 'Höfn', 'Reykjavik', 'Selfoss', 'Vik'])
        self.assertFalse(got['shows_hours'])
        self.check('locations_list')

    # keep.md 11 — 매장 상세의 영업시간과 영업 상태 문구(시각을 고정해서 본다)
    def test_location_hours_and_open_status(self):
        got = self.got('location_hours_and_open_status')
        akranes = got['/locations/akranes/']
        self.assertEqual(akranes['hours'][0], 'MON: 9 a.m. - 6 p.m.')
        self.assertEqual(akranes['open_status_at']['mon_12:00'], 'This location is currently open')
        self.assertEqual(akranes['open_status_at']['sun_10:00'], 'Sorry, this location is currently closed')
        self.check('location_hours_and_open_status')

    # keep.md 12 — [원본 특이점] 주소(slug)와 제목이 어긋난다: /locations/london/ 은 제목 "Vik"
    def test_quirk_location_slug_title(self):
        got = self.got('quirk_location_slug_title')
        self.assertEqual(got['/locations/london/'], 'Vik')
        self.check('quirk_location_slug_title')

    # keep.md 13 — 매장 상세에 지도가 나온다(키 값은 비교하지 않는다)
    def test_location_map_in_page(self):
        self.check('location_map_in_page')

    # keep.md 14 — 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_search_results(self):
        got = self.got('search_results')
        self.assertEqual(len(got['bread']['items']), 6)
        self.assertEqual([i['title'] for i in got['bread']['items']][:2], ['Bagel', 'Black bread'])
        self.assertTrue(got['zzzz']['no_results'])
        self.check('search_results')

    # keep.md 15 — 검색어가 없으면 "You didn't search for anything!"
    def test_search_empty(self):
        got = self.got('search_empty')
        self.assertTrue(got['nothing_searched'])
        self.assertEqual(got['items'], [])
        self.check('search_empty')

    # keep.md 16 — 쪽 나누기(쪽당 10건). 예제 데이터에는 10건을 넘는 검색어가 없어
    # 지금은 「잘못된 page 값이 마지막 쪽이 된다」만 확인할 수 있다
    def test_search_page_size(self):
        got = self.got('search_page_size')
        for q, sizes in got.items():
            self.assertLessEqual(sizes['page1'], 10, q)
            self.assertEqual(sizes['page2'], sizes['page1'], q)
        self.check('search_page_size')

    # keep.md 17 — 문의를 보내면 감사 화면이 뜬다
    def test_contact_form_thanks(self):
        got = self.got('contact_form_thanks')
        self.assertIn("We've received your message and will get back to you shortly.", got['thanks_text'])
        self.assertEqual(got['submissions_added'], 1)
        self.check('contact_form_thanks')

    # keep.md 18 — 갤러리 그림 11개
    def test_gallery(self):
        got = self.got('gallery')
        self.assertEqual(len(got['captions']), 11)
        self.check('gallery')

    # keep.md 19 — 일반 페이지(About)
    def test_about_page(self):
        got = self.got('about_page')
        self.assertTrue(got['text_starts_welcome'])
        self.check('about_page')

    # keep.md 20 — sitemap.xml
    def test_sitemap(self):
        got = self.got('sitemap')
        self.assertEqual(got['status'], 200)
        self.assertEqual(len(got['locs']), 30)
        self.check('sitemap')

    # keep.md 21 — 외부 연동 API: pages (항목 이름과 값이 그대로)
    def test_api_pages(self):
        got = self.got('api_pages')
        self.assertEqual(got['list']['json']['meta']['total_count'], 30)
        self.assertEqual(got['limit_error']['status'], 400)
        self.check('api_pages')

    # keep.md 22 — 외부 연동 API: images
    def test_api_images(self):
        got = self.got('api_images')
        self.assertEqual(got['list']['json']['meta']['total_count'], 37)
        self.check('api_images')

    # keep.md 23 — 외부 연동 API: documents(0건, 응답 꼴만 지킨다)
    def test_api_documents(self):
        got = self.got('api_documents')
        self.assertEqual(got['list']['json']['meta']['total_count'], 0)
        self.check('api_documents')

    # keep.md 25 — DB의 이미지 37개(페이지는 API 기준 30개 + 루트 1개)
    def test_data_counts(self):
        got = self.got('data_counts')
        self.assertEqual(got['images'], 37)
        self.assertEqual(got['pages_in_db'], 31)
        self.check('data_counts')
