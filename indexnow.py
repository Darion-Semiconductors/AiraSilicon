"""Preview changed sitemap pages since a Git revision. Use --submit after deployment."""
import argparse
import json
from pathlib import Path
import subprocess
import time
from urllib.request import Request, urlopen

from check_live import base, check, routes

KEY = '1c62d9ede4d2418799e9a415a5661c49'
HISTORY = 'source/page-revisions.json'


def changed_pages(before):
    old = json.loads(subprocess.check_output(['git', 'show', f'{before}:{HISTORY}']))
    current = json.loads(Path(HISTORY).read_text())
    return [path for path in routes
            if current[base + path]['hash'] != old.get(base + path, {}).get('hash')]


def notify(paths):
    if not paths:
        return
    # Retry only deployment checks. Never resend a batch automatically.
    for attempt in range(6):
        if all(check(path) for path in [KEY + '.txt', 'sitemap.xml', *paths]):
            break
        if attempt == 5:
            raise SystemExit('Deployment mismatch. No notification sent.')
        time.sleep(30)
    payload = {'host': 'www.airasilicon.in', 'key': KEY, 'urlList': [base + p for p in paths]}
    request = Request('https://api.indexnow.org/indexnow', data=json.dumps(payload).encode(),
                      headers={'Content-Type': 'application/json; charset=utf-8'})
    with urlopen(request, timeout=30) as reply:
        if reply.status not in (200, 202):
            raise SystemExit(f'Unexpected IndexNow response {reply.status}')
        print(f'IndexNow received {len(paths)} URLs (HTTP {reply.status}). Indexing unconfirmed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', nargs='?', default='HEAD^')
    parser.add_argument('--submit', action='store_true')
    args = parser.parse_args()
    if Path(KEY + '.txt').read_text().strip() != KEY:
        raise SystemExit('Invalid public IndexNow key file.')
    paths = changed_pages(args.before)
    print(f'{len(paths)} changed public pages')
    for path in paths:
        print(base + path)
    if args.submit:
        notify(paths)
