"""Rebuild series pages, the home "Latest" story and the home series row. Run from repo root: python3 tools/build_series.py
Each article is a dict in SERIES. The highest number becomes the Latest story on the home page.
Cover photos are read from images/KMTW-<no>_cover-<country code>.jpg (4:5), Korea first."""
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
