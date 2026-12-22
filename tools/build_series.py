"""Rebuild series pages and the home series row. Run from repo root: python3 tools/build_series.py"""
import re, os, html, shutil
SERIES = [
 ('same-but-different','SAME, BUT DIFFERENT','Compare','K-food and its look-alikes',
  'We set two look-alike dishes side by side and follow the differences in ingredients, technique, texture and the way they are served. Looking alike is never taken as proof of a shared origin.',
  'Sujebi vs. gnocchi, mandu vs. ravioli, kimchi vs. sauerkraut',
  [('001','/001-sujebi-gnocchi/','Torn by hand, rolled off a fork','Sujebi vs. potato gnocchi · Korea × Italy','December 20, 2026')]),
 ('seasons-and-feasts','SEASONS & FEASTS','Seasons','Same day, different tables',
  'Christmas, New Year, harvest, midsummer. What do people in Korea and around the world eat at the same time of year? We set the seasonal and holiday tables of different countries side by side.',
  'Christmas food, Seollal vs. New Year dishes around the world, Chuseok and harvest foods, Boknal and summer food',[]),
 ('ingredient-and-place','INGREDIENT & PLACE','Ingredient','Where one ingredient grows',
  'Rice, soybeans, potatoes, buckwheat. We follow one ingredient to where it grows and see how it becomes different dishes from region to region, along with the farming, climate and markets that shape a local taste.',
  'Rice, buckwheat, soybeans, potatoes, local markets',[]),
 ('around-the-home-table','AROUND THE HOME TABLE','Home','Everyday food at home',
  'Not the restaurant table, but the one at home. We look at how everyday meals and family cooking come together.',
  'Home cooking, dosirak lunchboxes, banchan',[]),
]
home = open('index.html').read()
CSS = re.search(r'<style>(.*?)</style>', home, re.S).group(1)
def ul(cur=None):
    return '<ul class="series">' + ''.join(
        f'<li class="{"on" if s[0]==cur else ""}"><a href="/series/{s[0]}/"><span class="k">{s[2]}</span>'
        f'<span class="e">{html.escape(s[1])}</span><span class="n">{str(len(s[6]))+(" story" if len(s[6])==1 else " stories") if s[6] else "Coming soon"}</span></a></li>'
        for s in SERIES) + '</ul>'
def page(s):
    slug, name, short, ko, intro, ex, arts = s
    body = ''.join(
        f'<a class="card" href="{u}" style="margin-bottom:16px"><div class="ph"><figure class="kr"><img src="/images/KMTW-001_cover-kr.jpg" alt="A bowl of sujebi" width="1200" height="1500"><b class="lbl">Sujebi <i>Korea</i></b></figure><figure class="xx"><img src="/images/KMTW-001_cover-it.jpg" alt="A bowl of potato gnocchi" width="1280" height="1600"><b class="lbl">Gnocchi <i>Italy</i></b></figure></div>'
        f'<div class="tx"><div class="s">{n} · {html.escape(sub)}</div><h3>{html.escape(t)}</h3><span class="cta">Read the story <span class="ar" aria-hidden="true">→</span></span>'
        f'<div class="m">Editor-in-Chief · Madame.K · {d}</div></div></a>' for n, u, t, sub, d in arts
    ) or '<div class="soon"><b>Coming soon</b>The first story in this series is in the works.</div>'
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)} — KOREA MEETS THE WORLD</title><meta name="description" content="{html.escape(ko)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=IBM+Plex+Sans+KR:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><div class="wrap"><div class="crumb"><a href="/">KOREA MEETS THE WORLD</a> · Series</div>
<h1 class="s">{html.escape(name)}</h1><div class="sub">{html.escape(ko)}</div></div></header>
<main class="wrap"><h2 style="margin-top:28px">Series</h2>{ul(slug)}<p class="intro">{html.escape(intro)}</p><p class="ex">Coming up: {html.escape(ex)}</p>
<h2>Stories</h2>{body}
</main><footer>KOREA MEETS THE WORLD · Editor-in-Chief Madame.K</footer></body></html>'''
if os.path.isdir('series'): shutil.rmtree('series')
for s in SERIES:
    os.makedirs(f'series/{s[0]}'); open(f'series/{s[0]}/index.html', 'w').write(page(s))
open('index.html', 'w').write(re.sub(r'<ul class="series">.*?</ul>', ul(), home, flags=re.S))
