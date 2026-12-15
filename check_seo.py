"""Offline regression checks for generated AiraSilicon pages."""
import json
from datetime import date, datetime
from zoneinfo import ZoneInfo
import re
from source.handshake import compare
from html import unescape
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

site_date = datetime.now(ZoneInfo('Asia/Kolkata')).date()
base = 'https://www.airasilicon.in/'
robots = RobotFileParser()
robots.parse(Path('robots.txt').read_text().splitlines())
assert base+'sitemap.xml' in robots.site_maps()
locations = ElementTree.parse('sitemap.xml').findall('.//{*}loc')
urls = {node.text for node in locations}
assert len(urls) == len(locations)
files = {base+('' if f.name=='index.html' else f.stem):f for f in Path('.').glob('*.html')}
assert urls == files.keys(), urls.symmetric_difference(files)
github = 'https://github.com/AiraSilicon'
repos = {github+'/'+name for name in ('rtl-verification','fpga-prototyping','embedded-firmware','silicon-validation')}
titles, descriptions, links = set(), set(), {}
for url, file in files.items():
    html = file.read_text()
    def one(pattern):
        matches = re.findall(pattern, html, re.S)
        assert len(matches)==1 and matches[0].strip(), (file,pattern)
        return unescape(matches[0])
    for agent in ('*','Googlebot','bingbot','OAI-SearchBot','Claude-SearchBot','PerplexityBot'):
        assert robots.can_fetch(agent,url), (file,agent)
    assert 'https://airasilicon.in/' not in html, file
    assert 'noindex' not in html.lower(), file
    assert len(re.findall(r'<h1\b',html)) == 1, file
    image = one('<meta property="og:image" content="(.*?)">')
    assert image.startswith(base) and Path(image[len(base):]).is_file(), file
    one('<meta property="og:image:alt" content="(.*?)">')
    for icon in ('/favicon.ico', '/brand/icons/favicon-48.png', '/brand/icons/icon-192.png',
                 '/brand/icons/apple-touch-icon.png', '/brand/icons/site.webmanifest'):
        assert f'href="{icon}"' in html and Path(icon[1:]).is_file(), (file, icon)
    assert one('<link rel="canonical" href="(.*?)">') == url
    one('<h1.*?>(.*?)</h1>')
    title = one('<title>(.*?)</title>')
    desc = one('<meta name="description" content="(.*?)">')
    assert title not in titles and desc not in descriptions, file
    titles.add(title)
    descriptions.add(desc)
    for prop, value in [('url',url),('title',title),('description',desc)]:
        assert one(f'<meta property="og:{prop}" content="(.*?)">')==value, file
    graph = json.loads(one('<script type="application/ld[+]json">(.*?)</script>'))['@graph']
    profile = 'https://www.linkedin.com/company/airasilicon/'
    org = next(node for node in graph if node['@type']=='Organization')
    assert org['email'] == 'contact@airasilicon.in', file
    assert {profile,github} <= set(org['sameAs']), file
    assert f'href="{github}"' in html.split('<footer>')[1], file
    main = html.split('<main id="content">')[1].split('</main>')[0]
    if file.stem in ('about','insights'):
        assert f'href="{github}"' in main, file
    if file.stem=='insights':
        assert all(f'href="{repo}"' in main for repo in repos), file
    if file.stem=='ready-valid-stalls':
        assert f'href="{github}/rtl-verification/blob/main/handshake.py"' in main, file
    assert f'href="{profile}"' in html.split('<footer>')[1], file
    if file.stem.startswith('careers-'):
        role=file.stem.removeprefix('careers-')
        assert f'href="https://hiring.airasilicon.in/application?role={role}"' in html, file
    if file.stem=='careers':
        assert 'href="https://hiring.airasilicon.in/track"' in html
    if file.stem in ('contact', 'careers'):
        assert f'href="{profile}"' in html.split('<main id="content">')[1].split('</main>')[0], file
    current = next(item for item in graph if item['@id']==url+'#page')
    assert current['name']==title and current['description']==desc and current['url']==url
    for entry in current.get('breadcrumb',{}).get('itemListElement',[]):
        assert entry['item'] in urls, file
    if url != base:
        assert current['breadcrumb']['itemListElement'][-1]['item']==url
    entity = current.get('mainEntity',{})
    if file.stem.startswith('careers-'):
        assert entity['@type']=='JobPosting' and entity['url']==url, file
        assert entity['title']==one('<h1>(.*?)</h1>'), file
        assert entity['hiringOrganization']['@id']==org['@id'], file
        assert entity['jobLocation']['address']['addressCountry']=='IN', file
        assert entity['employmentType']=='FULL_TIME' and 'Full-time' in html, file
        posted = entity['datePosted']
        assert date.fromisoformat(posted)<=site_date and f'datetime="{posted}"' in html, file
        visible = html.split('<main id="content">')[1].split('</main>')[0]
        paragraphs = re.findall('<p>(.*?)</p>',entity['description'],re.S)
        assert len(paragraphs)>=5 and all(p in visible for p in paragraphs), file
    else:
        assert 'JobPosting' not in html, file
    if entity.get('@type')=='ItemList':
        entries = entity['itemListElement']
        assert [e['position'] for e in entries]==list(range(1,len(entries)+1))
        for entry in entries:
            assert entry['url'] in urls and f'href="{urlsplit(entry["url"]).path}"' in html.split('<main id="content">')[1].split('</main>')[0]
    if entity.get('@type')=='TechArticle':
        assert f'datetime="{entity["dateModified"]}"' in html, file
        assert entity['headline'] == one('<h1>(.*?)</h1>'), file
        assert entity['url'] == url and entity['description'] == desc, file
        assert 'associatedMedia' not in entity and '#worksheet' not in html, file
        assert '<article>' in html and 'By AiraSilicon' in html, file
    for asset in re.findall(r'(?:src|href)="([^"]+[.](?:woff2|css|js|svg|webp))"',html):
        assert Path(asset).is_file(), (file,asset)
    for srcset in re.findall('srcset="([^"]+)"',html):
        for candidate in srcset.split(','):
            assert Path(candidate.split()[0]).is_file(), (file,candidate)
    navigation = one('<nav id="links" aria-label="Main">(.*?)</nav>')
    assert navigation.count('<details name="primary"') == 6, file
    for panel in re.findall('<div class="destinations">(.*?)</div>', navigation):
        assert panel.count('<span>') >= 3, file
    links[url]=set()
    for href in re.findall('<a [^>]*href="([^"]+)"',html):
        dest=urlsplit(urljoin(url,href))
        if dest.hostname != urlsplit(base).hostname:
            continue
        assert not dest.path.endswith('.html'), (file,href)
        target = base+dest.path.lstrip('/')
        assert target in urls, (file,href)
        if dest.fragment:
            assert f'id="{dest.fragment}"' in files[target].read_text(), (file,href)
        links[url].add(target)
seen=set()
todo=[base]
while todo:
    url=todo.pop()
    seen.add(url)
    todo.extend(links[url]-seen)
assert seen==urls, urls-seen
print(f'{len(seen)} pages passed offline SEO checks.')

# Check the approved brand on every page, including the two responsive sizes.
from hashlib import sha256
mark = Path('logo.svg').read_bytes()
assert sha256(mark).hexdigest() == 'ce3bba8ffadc31ff142c071aae820ef02986eda1de15b282763f5361ce54bdab'
assert mark == Path('brand/logo.svg').read_bytes()
path_data = ElementTree.fromstring(mark)[0].get('d')
for file in files.values():
    content = file.read_text()
    assert content.count(f'<path d="{path_data}"/>\n</svg>AiraSilicon</a>') == 2, file
    assert '<link rel="icon" href="/brand/icons/icon-192.png" type="image/png" sizes="192x192">' in content
assert Path('favicon.ico').read_bytes() == Path('brand/icons/favicon.ico').read_bytes()
icons = Path('brand/icons')
for icon in json.loads((icons/'site.webmanifest').read_text())['icons']:
    assert (icons/icon['src']).is_file(), icon
css = Path('site.css').read_text()
for rule in ('--blue:#1d4ed8', '.logo{font:700 28px Space;letter-spacing:-1.6px;gap:7px}',
             '.logo{font-size:22px}', '.logo svg{width:32px}'):
    assert rule in css, rule
print('Approved logo and wordmark checks passed.')

# Keep core destinations visible outside the collapsible navigation.
homepage = Path('index.html').read_text().split('<main id="content">')[1]
intro = homepage.split('<div id="capabilities">')[0]
assert '<title>AiraSilicon – Semiconductor &amp; Systems Engineering</title>' in files[base].read_text()
for destination, label in {
    'capabilities': 'Engineering Capabilities', 'insights': 'Engineering Insights',
    'careers': 'Careers at AiraSilicon', 'about': 'About AiraSilicon', 'contact': 'Contact Us',
}.items():
    anchor = re.search(f'<a [^>]*href="/{destination}"[^>]*>(.*?)</a>', intro, re.S)
    assert anchor and label in re.sub('<[^>]+>', '', anchor[1]), destination
    assert f'<title>{label}' in files[base + destination].read_text(), destination

assert compare() == (256,255,247), 'Recheck the transaction monitor results'
study = Path('ready-valid-stalls.html').read_text()
assert 'id="monitor-study"' in study
assert unescape(study.split('<pre tabindex="0" aria-label="Python experiment source"><code>')[1].split('</code>')[0]) == Path('source/handshake.py').read_text()
assert '<td>1</td><td>255</td>' in study and '<td>9</td><td>247</td>' in study

for slug in ('index', 'capabilities', 'prototype-plan', 'boot-time-measurement'):
    main = Path(slug+'.html').read_text().split('<main id="content">')[1].split('</main>')[0]
    assert 'href="/firmware"' in main, slug
assert 'href="/contact?scope=firmware"' in Path('firmware.html').read_text()

assert 'Content-Signal: search=yes, ai-train=no' in Path('robots.txt').read_text().splitlines()
revisions = json.loads(Path('source/page-revisions.json').read_text())
assert revisions.keys() == urls
for entry in ElementTree.parse('sitemap.xml').getroot():
    url = entry.findtext('{*}loc')
    modified = entry.findtext('{*}lastmod')
    assert modified == revisions[url]['lastmod'], url
    assert date.fromisoformat(modified) <= site_date, url
for guide in ('llms.txt', 'home.md'):
    text = Path(guide).read_text()
    assert 'mailto:contact@airasilicon.in' in text
    destinations = set(re.findall(r'\]\((https://[^)]+)\)', text))
    assert destinations - urls == repos | {github}, (guide, destinations - urls)
    for slug in ('capabilities', 'insights', 'contact', 'careers'):
        assert base + slug in destinations, (guide, slug)
card = json.loads(Path('.well-known/mcp/server-card.json').read_text())
assert card == json.loads(Path('.well-known/mcp.json').read_text())
assert card['transport']['endpoint'] == base+'api/mcp'
assert card['resources'][0]['uri'] == base+'llms.txt'
