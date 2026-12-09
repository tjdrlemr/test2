"""원본(태그 legacy-start · .venv)이 실제로 낸 출력을 tests/expected/*.json으로 쓴다.

한 번만 돈다. 기준점 커밋 뒤에는 이 파일도 기대값도 고치지 않는다.
실행(명령 창, modernize\\bakerydemo): .\\.venv\\Scripts\\python.exe tests\\make_expected.py
실제 DB(bakerydemodb)는 건드리지 않는다 — 테스트 DB(메모리)에 예제 데이터를 넣어 뽑는다.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bakerydemo.settings.dev')

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402

from tests import support  # noqa: E402


def main():
    import wagtail
    runner = DiscoverRunner(verbosity=0, interactive=False)
    runner.setup_test_environment()
    old = runner.setup_databases()
    try:
        support.load_data()
        client = Client()
        os.makedirs(support.EXPECTED_DIR, exist_ok=True)
        for name, collect in support.COLLECTORS.items():
            value = support.jsonable(collect(client))
            with open(support.expected_path(name), 'w', encoding='utf-8', newline='\n') as f:
                json.dump(value, f, ensure_ascii=False, indent=2, sort_keys=True)
                f.write('\n')
            print('wrote', name)
        print('wagtail', wagtail.__version__, 'django', django.get_version())
    finally:
        runner.teardown_databases(old)
        runner.teardown_test_environment()


if __name__ == '__main__':
    main()
