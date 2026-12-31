"""Write search and share tags into every page, plus sitemap.xml and robots.txt. Idempotent.

Usage (repo root), always as the last step, after build_series.py and apply_design.py:
    python3 tools/build_seo.py

Wording per page lives in tools/seo.json. A new article folder (NNN-slug/index.html) is picked up
without an entry there: its description then comes from the opening paragraph (.dek) and its
date from the byline. Left out of the sitemap: pages with a noindex tag, and series pages that
still say "Coming soon".

Stops with an error if an article lacks one of the five sections, so none can go missing unnoticed.
"""
import datetime, glob, html, json, os, re, sys
from xml.sax.saxutils import escape

CFG = json.load(open('tools/seo.json', encoding='utf-8'))
SITE, NAME = CFG['site'].rstrip('/'), CFG['name']
BLOCK = re.compile(r'<!--seo-->.*?<!--/seo-->\n?', re.S)
MONTHS = 'January February March April May June July August September October November December'.split()
SECTIONS = {'en': ['THE CONNECTION', 'SAME, BUT DIFFERENT', 'THE CULTURAL CONTEXT', 'FROM THE KITCHEN', 'THE LAST BITE'],
            'ko': ['연결점', '닮은 듯 다른', '문화의 배경', '부엌에서', '마지막 한 입']}


def text(fragment):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', fragment))).strip()


def first(pattern, page):
    m = re.search(pattern, page, re.S)
    return text(m.group(1)) if m else ''


def shorten(s, limit=158):
    return s if len(s) <= limit else s[:limit - 1].rsplit(' ', 1)[0].rstrip(' ,;:.') + '…'


def check_recipes(page, path):
    """Standard recipe sheets (tools/templates/recipes.html): each pinned by a magnet shaped like the article's own food."""
    sheets = re.findall(r'<article class="rc">(.*?)</article>', page, re.S)
    if not sheets:
        sys.exit(f'{path}: no recipe sheets. Use tools/templates/recipes.html.')
    for sheet in sheets:
        name = first(r'<h3>(.*?)</h3>', sheet)
        m = re.search(r'<img class="magnet" src="/images/magnets/dough-([\w-]+)\.png"', sheet)
        if not m:
            sys.exit(f'{path}: recipe "{name}" has no food magnet. See tools/templates/recipes.html.')
        if m[1] not in path:
            sys.exit(f'{path}: recipe "{name}" uses the magnet of another food ({m[1]}).')
        if not os.path.exists(f'images/magnets/dough-{m[1]}.png'):
            sys.exit(f'{path}: images/magnets/dough-{m[1]}.png is missing. Add it to tools/dough_magnets.js and run it.')
        lines, steps = (len(re.findall('<li>', first_raw(tag, sheet))) for tag in ('ul', 'ol'))
        if lines > 3 or steps > 5:
            print(f'{path}: recipe "{name}" is long ({lines} ingredient lines, {steps} steps); aim for 2-3 and about 4.')


def first_raw(tag, fragment):
    m = re.search(rf'<{tag}>(.*?)</{tag}>', fragment, re.S)
    return m.group(1) if m else ''


def byline_date(page, path):
    line = first(r'<div class="byline">(.*?)</div>', page)
    m = re.search(r'(\d{4})년 (\d{1,2})월 (\d{1,2})일', line)  # Korean edition
    if m:
        return datetime.date(*map(int, m.groups())).isoformat()
    m = re.search(r'(%s) (\d{1,2}), (\d{4})' % '|'.join(MONTHS), line)
    if not m:
        sys.exit(f'{path}: no date like "January 5, 2027" in the byline')
    return datetime.date(int(m[3]), MONTHS.index(m[1]) + 1, int(m[2])).isoformat()


def meta(key, value, attr='property'):
    return f'<meta {attr}="{key}" content="{html.escape(value)}">'


def series_link(page):
    """The series page an article links to in its masthead, as (path, name)."""
    m = re.search(r'<a class="sbd" href="((?:/ko)?/series/[^"]+)">(.*?)</a>', page, re.S)
    return (m[1], text(m[2])) if m else None


urls = []
files = ['index.html'] + sorted(glob.glob('[0-9][0-9][0-9]-*/index.html')) + sorted(glob.glob('series/*/index.html'))
files += sorted(glob.glob('ko/**/index.html', recursive=True))  # Korean edition, same addresses under /ko/
for f in files:
    page = BLOCK.sub('', open(f, encoding='utf-8').read())
    path = '/' + f[:-len('index.html')]
    lang = 'ko' if path.startswith('/ko/') else 'en'
    en_path = path[3:] if lang == 'ko' else path
    other = ('ko' + en_path if lang == 'en' else en_path[1:]) + 'index.html'
    article = en_path[1:4].isdigit()
    conf = CFG['pages'].get(path, {})
    url = SITE + path
    title = conf.get('title') or first(r'<title>(.*?)</title>', page)
    old = re.search(r'<meta name="description" content="([^"]*)">', page)
    desc = conf.get('description') or shorten(
        first(r'<div class="dek">(.*?)</div>', page) or (html.unescape(old[1]) if old else ''))
    photos = re.findall(r'<img src="(/images/[^"]+\.jpg)"', page)
    image = conf.get('image') or CFG['pages'].get(en_path, {}).get('image') or (photos[0] if photos else CFG['pages']['/']['image'])
    if not os.path.exists(image[1:]):
        sys.exit(f'{path}: share image {image} does not exist')

    tags = [meta('description', desc, 'name')]
    noindex = bool(re.search(r'<meta name="robots"[^>]*noindex', page))
    if not noindex:
        tags.append(meta('robots', 'max-image-preview:large', 'name'))
    if path == '/' and CFG['google_verification']:
        tags.append(meta('google-site-verification', CFG['google_verification'], 'name'))
    tags += [f'<link rel="canonical" href="{url}">',
             meta('og:site_name', NAME), meta('og:type', 'article' if article else 'website'),
             meta('og:locale', 'ko_KR' if lang == 'ko' else 'en_US'), meta('og:title', title), meta('og:description', desc),
             meta('og:url', url), meta('og:image', SITE + image),
             meta('twitter:card', 'summary_large_image', 'name')]
    if os.path.exists(other):  # tell search engines about the other language; English is the default
        tags += [f'<link rel="alternate" hreflang="{code}" href="{SITE + url_}">' for code, url_ in
                 (('en', en_path), ('ko', '/ko' + en_path), ('x-default', en_path))]
    modified, data = None, None
    if article:
        missing = [n for n in SECTIONS[lang] if not re.search(r'<div class="kicker"[^>]*><i[^>]*>\d</i>' + n + '</div>', page)]
        if missing:
            sys.exit(f'{path}: section missing: {", ".join(missing)}. Every article needs all five.')
        check_recipes(page, path)
        published = byline_date(page, path)
        modified = conf.get('modified') or CFG['pages'].get(en_path, {}).get('modified', published)
        tags += [meta('article:published_time', published), meta('article:modified_time', modified)]
        org = {'@type': 'Organization', 'name': NAME, 'url': SITE + '/'}
        crumbs = [('/ko/' if lang == 'ko' else '/', NAME)] + [s for s in [series_link(page)] if s] + [(path, first(r'<h1[^>]*>(.*?)</h1>', page))]
        data = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'Article', 'headline': title, 'description': desc, 'inLanguage': lang,
             'mainEntityOfPage': url, 'image': [SITE + p for p in photos[:2]] or [SITE + image],
             'datePublished': published, 'dateModified': modified,
             'author': {'@type': 'Organization', 'name': 'Two Tables Editors', 'url': SITE + '/'},
             'editor': {'@type': 'Person', 'name': 'Madame.K', 'jobTitle': 'Editor-in-Chief'},
             'publisher': org},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': i, 'name': n, 'item': SITE + p}
                for i, (p, n) in enumerate(crumbs, 1)]}]}
    elif en_path == '/':
        data = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME,
                'alternateName': 'Two Tables', 'url': url, 'inLanguage': lang}
    if data:
        tags.append('<script type="application/ld+json">'
                    + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + '</script>')

    page = re.sub(r'<meta name="description"[^>]*>\n?', '', page)
    page = re.sub(r'<title>.*?</title>\n?', lambda _: f'<title>{html.escape(title)}</title>\n<!--seo-->\n'
                  + '\n'.join(tags) + '\n<!--/seo-->\n', page, count=1, flags=re.S)
    open(f, 'w', encoding='utf-8').write(page)
    listed = not noindex and 'class="soon"' not in page
    if listed:
        urls.append((path, modified, page))
    print('in sitemap ' if listed else 'left out   ', path)

# The home page and a series page change when a story they link to is added or updated.
dates = {p: d for p, d, _ in urls if d}
rows = []
for path, modified, page in urls:
    modified = modified or max((d for p, d in dates.items() if f'href="{p}"' in page), default=None)
    rows.append(f'  <url><loc>{escape(SITE + path)}</loc>' + (f'<lastmod>{modified}</lastmod>' if modified else '') + '</url>')
open('sitemap.xml', 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + '\n'.join(rows) + '\n</urlset>\n')
open('robots.txt', 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
