"""Compare the deployed public website with generated SEO signals."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from urllib.error import URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree

base = 'https://www.airasilicon.in/'
routes = [loc.text.removeprefix(base) for loc in ElementTree.parse('sitemap.xml').findall('.//{*}loc')]

icons = ['favicon.ico'] + ['brand/icons/'+name for name in (
    'favicon-48.png', 'icon-192.png', 'apple-touch-icon.png',
    'icon-512.png', 'maskable-512.png', 'site.webmanifest')]

def check(path):
    url = base + path
    problems = []
    try:
        with urlopen(url, timeout=15) as response:
            if response.status != 200 or response.url != url:
                problems.append(f'{response.status} at {response.url}')
            if path in routes and 'noindex' in response.headers.get('X-Robots-Tag','').lower():
                problems.append('noindex header')
            raw = response.read()
            if path in icons and raw != Path(path).read_bytes():
                problems.append('different icon or manifest')
            body = '' if path in icons else raw.decode()
        if path in routes:
            local = Path((path or 'index')+'.html').read_text()
            if body != local:
                problems.append("HTML differs from build")
            for pattern in ('<title>.*?</title>', '<link rel="canonical".*?>', '<meta name="description".*?>',
                            '<script type="application/ld[+]json">.*?</script>'):
                if re.findall(pattern,body,re.S) != re.findall(pattern,local,re.S):
                    problems.append('different '+pattern.split('>')[0])
            if re.search(r'<meta[^>]*noindex',body,re.I):
                problems.append('noindex tag')
        elif path not in icons and body.strip() != Path(path).read_text().strip():
            problems.append('different public file')
    except (URLError, TimeoutError, UnicodeError) as error:
        problems.append(str(error))
    print(url, ', '.join(problems) or 'OK')
    return not problems

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(check, routes + icons + ['robots.txt','sitemap.xml','site.css','site.js','llms.txt','home.md','.well-known/mcp.json','.well-known/mcp/server-card.json']))
    with urlopen(Request(base, headers={'Accept':'text/markdown'}), timeout=15) as response:
        assert response.headers.get_content_type() == 'text/markdown', response.headers
        assert response.read() == Path('home.md').read_bytes()
        assert 'llms.txt' in response.headers.get('Link', '')
        assert 'accept' in response.headers.get('Vary', '').lower()
    print('Homepage Markdown and discovery headers OK')
    raise SystemExit(0 if all(results) else 1)
