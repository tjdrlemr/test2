# 지킬 기능 체크리스트 — 2022년 원본(태그 legacy-start, Wagtail 2.16.3)의 실제 동작

한 줄 = 유저가 하는 일 → 보이는 결과. 줄 끝의 값은 원본이 실제로 낸 것이며 테스트 기대값의 출처다.
확인: 2026-12-09, 원본 서버(8040)를 실제 Chrome(CDP)과 HTTP로 확인. [화면] = 브라우저로 봄, [HTTP] = 응답 본문으로 봄.
관리 화면(/admin/, /django-admin/)과 /__debug__/는 범위 밖.

## 메뉴
1. 홈(/)에서 메뉴로 모든 화면에 간다 → 메뉴는 BREADS · LOCATIONS · BLOG · GALLERY · CONTACT US · ABOUT, 검색창이 있다. 홈 제목 "Welcome to the Wagtail Bakery!" [화면]
2. 좁은 화면(400px)에서 처음엔 ☰ 단추만 보이고, 누르면 위 메뉴 6개가 펼쳐진다 [화면]

## 블로그
3. /blog/ → 글 6편이 이 순서로 나온다: The Great Icelandic Baking Show, Desserts with Benefits, Bread and Circuses, The Joy of (Baking) Soda, The Greatest Thing Since Sliced Bread, Tracking Wild Yeast [HTTP]
4. 태그는 8개다: baking, dessert, fermentation, fire, grain, sandwich, soda, yeast. 태그 링크는 끝에 /가 없는 /blog/tags/<태그> 이고(원본의 특이점), 301로 /blog/tags/<태그>/ 가 된 뒤 그 태그의 글만 남는다 [HTTP · 테스트]
   - 태그별 글 수: baking 1 · dessert 1 · fermentation 2 · fire 1 · grain 2 · sandwich 1 · soda 1 · yeast 3
   - yeast → Tracking Wild Yeast, Bread and Circuses, The Joy of (Baking) Soda (3편)
   - soda → The Joy of (Baking) Soda (1편)
5. 없는 태그(/blog/tags/zzz/) → 안내 메시지와 함께 302로 /blog/ 로 돌아간다 [HTTP]
6. 글에 저자가 보인다 → (저자 이름은 테스트 만들 때 원본에서 뽑는다)

## 빵
7. /breads/ → 빵 11개가 한 쪽에 나온다(첫 줄 Bolani, Black bread, Bhakri…). 쪽당 12개 [HTTP]
8. ?page=2, ?page=999, ?page=abc 는 모두 같은 화면이다(11개라 마지막 쪽 = 1쪽, 숫자 아닌 값은 1쪽) [HTTP]
9. 빵마다 원산지와 종류가 보인다 → (값은 테스트 만들 때 원본에서 뽑는다)

## 매장
10. /locations/ → 매장 6곳 목록: Akranes, Hof, Höfn, Reykjavik, Selfoss, Vik. 목록에는 영업시간이 없다 [HTTP]
11. 매장 상세에 "This location is currently open"(또는 닫힘) 문구와 요일별 영업시간이 나온다. 예: /locations/london/ 의 MON : 6 a.m. - 8 p.m., FRI : Closed [HTTP]
    - 영업 상태는 서버의 현재 시각(시간대 없음)과 요일로 정해진다 → 테스트에서 시각을 고정해야 한다
12. [원본의 특이점 — 지금 동작이라 지킨다] 매장 주소(slug)와 제목이 어긋난 예제 데이터다 [HTTP · 테스트]: /locations/akranes/ = Akranes, /hofn/ = Höfn, /london/ = **Vik**, /new-york/ = **Hof**, /reykjavik/ = Reykjavik, /wellington/ = **Selfoss**
13. 매장 상세에 지도가 나온다(Google Maps API 키로) → (지도 자체는 외부 서비스라 테스트 대상 아님, 키가 템플릿에 들어가는지만)

## 검색
14. /search/?q=bread → 6건이 나온다(예: Bread Bagel, Bread Black bread …) → (6건의 전체 제목은 테스트 만들 때 원본에서 뽑는다) [HTTP]
15. /search/?q= (검색어 없음) → "You didn't search for anything!" [HTTP]
16. 쪽당 10건이다(search/views.py:48). 예제 데이터에는 10건을 넘는 검색어가 없다(가장 많은 cake가 8건). 그래서 10건 쪽 나누기 자체는 시험하지 못하고, 「잘못된 page 값은 마지막 쪽이 된다」만 테스트로 지킨다 [테스트]

## 문의
17. /contact-us/ 에서 제목 · 이름 · 이메일 · 목적(Comment · Question · Feedback) · 본문을 채워 보내면 같은 주소에서 "Thanks! We've received your message and will get back to you shortly." 가 뜬다. 제출 기록 1건이 저장되고 메일 1통이 나간다 [화면 · 테스트]

## 기타 화면
18. /gallery/ → 그림 11개와 설명 "Some of our best-baked images, from around the world." [화면/HTTP]
19. /about/ → 200, "Welcome to the Wagtail Demo Site!" 로 시작하는 일반 페이지 [HTTP]
20. /sitemap.xml → 200 [HTTP]

## 외부 연동 API
21. /api/v2/pages/ → total_count 30, 첫 항목 id 60 "Welcome to the Wagtail Bakery!". 한 번에 최대 20개(limit 20 초과는 에러 메시지) [HTTP]
22. /api/v2/images/ → total_count 37, 첫 항목 id 8 "Roberta Johnson" [HTTP]
23. /api/v2/documents/ → total_count 0 (값이 아니라 응답 꼴만 지킨다) [HTTP]
24. 세 응답의 항목 이름(키)이 그대로다 → (키 목록은 테스트 만들 때 원본에서 뽑는다)

## 데이터
25. DB의 이미지 37개와 페이지가 올린 뒤에도 그대로다. 페이지는 API 기준 30개이고 DB에는 루트 1개가 더해져 31개다 [테스트] (실제 DB 백업: ..\bakerydemodb.before)

## 세부 값은 어디에 있나
3 · 6 · 9 · 14 · 24번의 세부 값(저자, 빵 원산지·종류, 검색 6건 제목, API 키 목록)은 원본이 실제로 낸 출력으로 `tests/expected/*.json`에 있다. 테스트가 그것과 비교한다.
