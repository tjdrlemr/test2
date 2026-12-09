# 내가 정한 판단 (한 줄씩, 까닭과 함께)

- 2026-12-09 풀 문제와 순서: H8(테스트) → H1·H2·H3(한 번에) → H4(데이터) → H5·H6·H7. 까닭: 테스트가 없으면 올리다 깨져도 모른다(교안 1부). H1~H3은 서로 얽혀 따로 올릴 수 없다(gap.md 6장).
- 2026-12-09 운영용 옛 의존성(requirements/production.txt, gap.md P8)은 이번 범위에서 뺀다. 까닭: 완료 조건(판 번호·기능 테스트·API·데이터·커밋)에 운영 배포가 없고, 로컬에서 실행되지 않아 확인할 수 없다. 올린 뒤 남은 일로 기록한다.
- 2026-12-09 원본의 특이점(keep.md 12번, /locations/london/ → 제목 "Vik")은 지킨다. 까닭: 「지금 동작」을 지키는 챌린지이고, 고칠지는 올리기가 끝난 뒤 따로 정할 일이다. 테스트에 「원본 특이점」으로 표시한다.
- 2026-12-09 하네스의 알려진 구멍 3개(CONTRACT.md 맨 아래)는 규칙으로 막지 않고 사후 확인으로 둔다. 까닭: 경로를 조립하는 명령은 규칙으로 막기 어렵고, `git diff legacy-start..HEAD -- tests/expected`와 DB 수 비교가 완료 기준에 들어 있다.
- 2026-12-09 스킬은 모듈 앱 스킬 넷(analyze-cause · feature-tests · fix-issue · review-diff)과 optional-skills의 upgrade-wagtail · tdd를 쓴다(아직 옮기지 않았다). 까닭: 교안이 되풀이할 일(분석 · 테스트 · 수정 · 리뷰 · 판 올리기)에 맞는다.
- 2026-12-09 커밋 · 태그 · push는 사용자가 요청할 때 Claude가 한다(교안은 사람이 하라고 하지만 사용자가 맡기기로 했다). 그래서 .claude/settings.json의 deny에서 git commit · tag · push 규칙만 뺐다. tests/expected · reset --hard · clean 차단은 그대로다.
- 2026-12-09 (보안 점검 정정) 하드코딩된 SECRET_KEY · Maps 키는 환경변수로 바꾸는 커밋을 따로 만들어도 첫 커밋(legacy-start)의 기록에 남는다. 두 값은 공개된 upstream(wagtail/bakerydemo) 값이고 사용자의 비밀이 아니므로 이번 push는 그대로 올린다. 아래 줄은 그 판단 전의 계획이다.
- 2026-12-09 하드코딩된 SECRET_KEY · Google Maps 키는 올리기 단계에서는 건드리지 않는다. GitHub push 전에 환경변수로 바꾸는 별도 커밋을 만든다. 까닭: 올리기를 막지 않고, 원본(legacy-start)을 그대로 두어야 기준점이 유지된다. 대상 레포 tjdrlemr/test2는 공개라 노출을 피한다.
