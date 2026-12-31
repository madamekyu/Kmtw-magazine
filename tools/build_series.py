"""Rebuild series pages, the home "Latest" story and the home series row. Run from repo root: python3 tools/build_series.py
Each article is a dict in SERIES. The highest number becomes the Latest story on the home page.
Cover photos are read from images/KMTW-<no>_cover-<country code>.jpg (4:5), Korea first.

Korean edition: wording in KO and KO_ARTICLES. It writes ko/series/ and the story and series row of ko/index.html.
A story without a page under ko/ links to the English one and says so."""
import re, os, html, shutil
SERIES = [
 ('street-and-tavern','STREET & TAVERN','Street','Market stalls, night counters',
  'Markets, street stalls, late-night counters and the plates that arrive with a drink. We set the stall and tavern food of Korea beside that of other countries, and ask who cooked it, who it fed and what was poured alongside.',
  'Jokbal vs. Schweinshaxe, sundae vs. haggis, hotteok vs. pancakes',
  []),
 ('seasons-and-feasts','SEASONS & FEASTS','Seasons','Same day, different tables',
  'Christmas, New Year, harvest, midsummer. What do people in Korea and around the world eat at the same time of year? We set the seasonal and holiday tables of different countries side by side.',
  'Christmas food, Seollal vs. New Year dishes around the world, Chuseok and harvest foods, Boknal and summer food',[]),
 ('ingredient-and-place','INGREDIENT & PLACE','Ingredient','Where one ingredient grows',
  'Rice, soybeans, potatoes, buckwheat. We follow one ingredient to where it grows and see how it becomes different dishes from region to region, along with the farming, climate and markets that shape a local taste.',
  'Rice, buckwheat, soybeans, potatoes, local markets',[]),
 ('around-the-home-table','AROUND THE HOME TABLE','Home','Everyday food at home',
  'Not the restaurant table, but the one at home. We look at how everyday meals and family cooking come together.',
  'Home cooking, dosirak lunchboxes, banchan',
  [dict(no='002', url='/002-gamja-jeon-rosti/', title='Grated fine, shredded coarse', foods='Gamja-jeon vs. rösti', countries='Korea × Switzerland', date='December 29, 2026',
        summary='Gamja-jeon and rösti. Two potato cakes from two home kitchens: one saves the starch, the other crisps the strands.',
        pair=[('kr', 'Gamja-jeon', 'Korea', 'Three round, pale-gold gamja-jeon overlapping on a dark plate'), ('ch', 'Rösti', 'Switzerland', 'A round rösti on a red plate')]),
   dict(no='001', url='/001-sujebi-gnocchi/', title='Torn by hand, rolled off a fork', foods='Sujebi vs. potato gnocchi', countries='Korea × Italy', date='December 20, 2026',
        summary='Sujebi and potato gnocchi. Both are boiled pieces of dough, so why do they end up on such different tables?',
        pair=[('kr', 'Sujebi', 'Korea', 'A bowl of sujebi'), ('it', 'Gnocchi', 'Italy', 'A bowl of ridged gnocchi')])]),
]
# Korean edition. Series: short name, tagline, intro, coming up. English series names stay as the brand names.
KO = {
 'street-and-tavern': ('길거리·술집', '시장 좌판, 밤의 술상',
  '시장과 노점, 늦은 밤 포장마차, 그리고 술과 함께 나오는 한 접시. 한국의 길거리·술집 음식을 다른 나라의 것과 나란히 놓고, 누가 만들고 누가 먹었으며 어떤 술을 곁들였는지 묻습니다.',
  '족발 vs. 슈바인스학세, 순대 vs. 해기스, 호떡 vs. 팬케이크'),
 'seasons-and-feasts': ('시즌·명절', '같은 날, 다른 상차림',
  '크리스마스와 새해, 추수철과 한여름. 같은 시기에 한국과 세계 사람들은 무엇을 먹을까요? 여러 나라의 계절 음식과 명절 상차림을 나란히 놓아 봅니다.',
  '크리스마스 음식, 설날과 세계의 새해 음식, 추석과 추수 음식, 복날과 여름 음식'),
 'ingredient-and-place': ('재료·지역', '한 가지 재료가 자라는 곳',
  '쌀, 콩, 감자, 메밀. 한 가지 재료를 그것이 자라는 땅까지 따라가, 지역마다 어떻게 다른 음식이 되는지 살펴봅니다. 그 고장의 입맛을 만든 농사와 기후, 시장 이야기도 함께 담습니다.',
  '쌀, 메밀, 콩, 감자, 지역 시장'),
 'around-the-home-table': ('집밥', '집에서 먹는 매일의 음식',
  '식당이 아니라 집의 식탁입니다. 매일의 끼니와 가족의 요리가 어떻게 차려지는지 들여다봅니다.',
  '집밥, 도시락, 반찬'),
}
KO_ARTICLES = {
 '002': dict(title='곱게 갈거나,<br>굵게 채 치거나', foods='감자전 vs. 뢰스티', countries='한국 × 스위스', date='2026년 12월 29일',
        summary='감자전과 뢰스티. 두 나라의 집 부엌에서 부쳐 낸 감자 요리입니다. 한쪽은 가라앉은 전분을 살리고, 다른 한쪽은 굵은 감자채를 바삭하게 굽습니다.',
        pair=[('kr', '감자전', '한국', '짙은 색 접시에 겹쳐 담은 둥글고 노릇한 감자전 세 장'), ('ch', '뢰스티', '스위스', '빨간 접시에 담은 둥근 뢰스티')]),
 '001': dict(title='손으로 뜯거나,<br>포크에 굴리거나', foods='수제비 vs. 감자 뇨키', countries='한국 × 이탈리아', date='2026년 12월 20일',
        summary='수제비와 감자 뇨키. 둘 다 삶은 반죽 조각인데, 왜 이렇게 다른 식탁에 오르게 되었을까요?',
        pair=[('kr', '수제비', '한국', '수제비 한 그릇'), ('it', '뇨키', '이탈리아', '줄무늬 뇨키 한 그릇')]),
}
home = open('index.html').read()
CSS = re.search(r'<style>(.*?)</style>', home, re.S).group(1)
def ul(cur=None):
    return '<ul class="series">' + ''.join(
        f'<li class="{"on" if s[0]==cur else ""}"><a href="/series/{s[0]}/"><span class="k">{s[2]}</span>'
        f'<span class="e">{html.escape(s[1])}</span><span class="n">{str(len(s[6]))+(" story" if len(s[6])==1 else " stories") if s[6] else "Coming soon"}</span></a></li>'
        for s in SERIES) + '</ul>'
def prints(a):
    """The two cover photos lying side by side, each labelled with dish and country."""
    return '<div class="ph">' + ''.join(
        f'<figure class="{side}"><img src="/images/KMTW-{a["no"]}_cover-{cc}.jpg" alt="{html.escape(alt)}" width="1200" height="1500"><b class="lbl">{html.escape(dish)} <i>{html.escape(land)}</i></b></figure>'
        for side, (cc, dish, land, alt) in zip(('kr', 'xx'), a['pair'])) + '</div>'
def meta(a):
    return f'<div class="m">Editor-in-Chief · Madame.K · {a["date"]}</div>'
ARROW = 'Read the story <span class="ar" aria-hidden="true">→</span>'
def latest():
    """Home lead story. One "Read the story" button only, above the photos (EIC 2026-12-22)."""
    a, name = max(((a, s[1]) for s in SERIES for a in s[6]), key=lambda x: x[0]['no'])
    return (f'<h2>Latest<a class="cta top" href="{a["url"]}">{ARROW}</a></h2>\n<a class="card" href="{a["url"]}">\n  {prints(a)}\n'
            f'  <div class="tx"><div class="s">{html.escape(name)} · {html.escape(a["countries"])}</div><h3>{html.escape(a["title"])}</h3><p>{html.escape(a["summary"])}</p>{meta(a)}</div>\n</a>')
def page(s):
    slug, name, short, ko, intro, ex, arts = s
    body = ''.join(
        f'<a class="card" href="{a["url"]}" style="margin-bottom:16px">{prints(a)}'
        f'<div class="tx"><div class="s">{a["no"]} · {html.escape(a["foods"])} · {html.escape(a["countries"])}</div><h3>{html.escape(a["title"])}</h3><span class="cta">{ARROW}</span>'
        f'{meta(a)}</div></a>' for a in arts
    ) or '<div class="soon"><b>Coming soon</b>The first story in this series is in the works.</div>'
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)} | TWO TABLES: Korea &amp; the World</title><meta name="description" content="{html.escape(ko)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=IBM+Plex+Sans+KR:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><div class="wrap"><div class="crumb"><a href="/">TWO TABLES: Korea &amp; the World</a> · Series</div>
<h1 class="s">{html.escape(name)}</h1><div class="sub">{html.escape(ko)}</div></div></header>
<main class="wrap"><h2 style="margin-top:28px">Series</h2>{ul(slug)}<p class="intro">{html.escape(intro)}</p><p class="ex">Coming up: {html.escape(ex)}</p>
<h2>Stories</h2>{body}
</main><footer>TWO TABLES: Korea &amp; the World · Editor-in-Chief Madame.K</footer></body></html>'''
if os.path.isdir('series'): shutil.rmtree('series')
for s in SERIES:
    os.makedirs(f'series/{s[0]}'); open(f'series/{s[0]}/index.html', 'w').write(page(s))
home = re.sub(r'<ul class="series">.*?</ul>', lambda m: ul(), home, flags=re.S)
home, n = re.subn(r'<h2>Latest.*?</h2>\s*<a class="card".*?</a>', lambda m: latest(), home, count=1, flags=re.S)
assert n == 1, 'Latest story not found in index.html'
open('index.html', 'w').write(home)

# ---------- Korean edition ----------
def ko_url(url):
    """The Korean page if it exists, else the English one."""
    return '/ko' + url if os.path.exists('ko' + url + 'index.html') else url
def ko_stories(s):
    return [dict(KO_ARTICLES[a['no']], no=a['no'], url=ko_url(a['url'])) for a in s[6] if a['no'] in KO_ARTICLES]
def ko_ul(cur=None):
    return '<ul class="series">' + ''.join(
        f'<li class="{"on" if s[0]==cur else ""}"><a href="/ko/series/{s[0]}/"><span class="k">{KO[s[0]][0]}</span>'
        f'<span class="e">{html.escape(s[1])}</span><span class="n">{f"기사 {len(ko_stories(s))}편" if ko_stories(s) else "곧 공개"}</span></a></li>'
        for s in SERIES) + '</ul>'
def ko_cta(a):
    return ('기사 읽기' if a['url'].startswith('/ko/') else '영어 기사 읽기') + ' <span class="ar" aria-hidden="true">→</span>'
def ko_meta(a):
    return f'<div class="m">편집장 · Madame.K · {a["date"]}{"" if a["url"].startswith("/ko/") else " · 기사 본문은 영어"}</div>'
def ko_latest():
    a, name = max(((a, KO[s[0]][0]) for s in SERIES for a in ko_stories(s)), key=lambda x: x[0]['no'])
    return (f'<h2>최신 기사<a class="cta top" href="{a["url"]}">{ko_cta(a)}</a></h2>\n<a class="card" href="{a["url"]}">\n  {prints(a)}\n'
            f'  <div class="tx"><div class="s">{name} · {a["countries"]}</div><h3>{a["title"]}</h3><p>{a["summary"]}</p>{ko_meta(a)}</div>\n</a>')
def ko_page(s):
    short, tag, intro, ex = KO[s[0]]
    body = ''.join(
        f'<a class="card" href="{a["url"]}" style="margin-bottom:16px">{prints(a)}'
        f'<div class="tx"><div class="s">{a["no"]} · {a["foods"]} · {a["countries"]}</div><h3>{a["title"]}</h3><span class="cta">{ko_cta(a)}</span>'
        f'{ko_meta(a)}</div></a>' for a in ko_stories(s)
    ) or '<div class="soon"><b>곧 공개</b>이 시리즈의 첫 기사를 준비하고 있습니다.</div>'
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{short} | TWO TABLES: Korea &amp; the World</title><meta name="description" content="{tag}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=IBM+Plex+Sans+KR:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><div class="wrap"><div class="crumb"><a href="/ko/">TWO TABLES: Korea &amp; the World</a> · 시리즈</div>
<h1 class="s">{short}</h1><div class="sub">{html.escape(s[1])}</div><p>{tag}</p></div></header>
<main class="wrap"><h2 style="margin-top:28px">시리즈</h2>{ko_ul(s[0])}<p class="intro">{intro}</p><p class="ex">다음 이야기: {ex}</p>
<h2>기사</h2>{body}
</main><footer>TWO TABLES: Korea &amp; the World · 편집장 Madame.K</footer></body></html>'''
if os.path.isdir('ko/series'): shutil.rmtree('ko/series')
for s in SERIES:
    os.makedirs(f'ko/series/{s[0]}'); open(f'ko/series/{s[0]}/index.html', 'w').write(ko_page(s))
home = open('ko/index.html').read()
home = re.sub(r'<ul class="series">.*?</ul>', lambda m: ko_ul(), home, flags=re.S)
home, n = re.subn(r'<h2>최신 기사.*?</h2>\s*<a class="card".*?</a>', lambda m: ko_latest(), home, count=1, flags=re.S)
assert n == 1, 'Latest story not found in ko/index.html'
home = re.sub(r'(<a class="podcard" href=")(?:/ko)?(/\d{3}-[^/]+/)', lambda m: m[1] + ko_url(m[2]), home)
open('ko/index.html', 'w').write(home)
for a in (a for s in SERIES for a in s[6] if a['no'] not in KO_ARTICLES):
    print(f'{a["no"]}: no Korean wording in KO_ARTICLES, so it is not on the Korean pages')
