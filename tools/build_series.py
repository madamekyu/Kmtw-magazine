"""Rebuild series pages and the home series row. Run from repo root: python3 tools/build_series.py"""
import re, os, html, shutil
SERIES = [
 ('same-but-different','SAME, BUT DIFFERENT','비교','한국 음식과 해외 음식 비교',
  '닮아 보이는 두 음식을 나란히 놓고, 재료와 조리법, 식감, 차리는 방식의 차이를 따라갑니다. 비슷하다고 해서 같은 데서 나왔다고 가정하지 않습니다.',
  '수제비 vs. 뇨끼, 만두 vs. 라비올리, 김치 vs. 사우어크라우트',
  [('001','/001-sujebi-gnocchi/','손으로 뜯는 반죽, 포크로 굴리는 반죽','수제비 vs. 감자 뇨끼 · Korea × Italy','2026년 12월 20일')]),
 ('seasons-and-feasts','SEASONS & FEASTS','시즌·명절','같은 날, 다른 식탁',
  '크리스마스, 새해, 추수, 한여름. 같은 시기에 한국과 여러 나라 사람들은 무엇을 먹을까요? 계절과 명절의 식탁을 나라별로 나란히 놓고 비교합니다.',
  '크리스마스 음식, 설날 vs. 세계의 새해 음식, 추석과 세계의 추수 음식, 복날과 여름 음식',[]),
 ('ingredient-and-place','INGREDIENT & PLACE','재료·지역','한 재료가 나는 곳',
  '쌀, 콩, 감자, 메밀. 하나의 재료가 어디서 나고, 지역마다 어떻게 다른 음식이 되는지 추적합니다. 농업과 기후, 시장이 만드는 지역의 맛을 함께 살핍니다.',
  '쌀, 메밀, 콩, 감자, 지역 시장',[]),
 ('around-the-home-table','AROUND THE HOME TABLE','집밥','집밥과 가정 식문화',
  '레스토랑이 아닌 집의 식탁. 매일 먹는 밥상과 가족의 요리가 어떻게 만들어지는지 들여다봅니다.',
  '가정식, 도시락, 반찬',[]),
]
home = open('index.html').read()
CSS = re.search(r'<style>(.*?)</style>', home, re.S).group(1)
def ul(cur=None):
    return '<ul class="series">' + ''.join(
        f'<li class="{"on" if s[0]==cur else ""}"><a href="/series/{s[0]}/"><span class="k">{s[2]}</span>'
        f'<span class="e">{html.escape(s[1])}</span><span class="n">{"기사 "+str(len(s[6]))+"편" if s[6] else "곧 공개"}</span></a></li>'
        for s in SERIES) + '</ul>'
def page(s):
    slug, name, short, ko, intro, ex, arts = s
    body = ''.join(
        f'<a class="card" href="{u}" style="margin-bottom:16px"><div class="ph"><span>KR</span><span>WORLD</span></div>'
        f'<div class="tx"><div class="s">{n} · {html.escape(sub)}</div><h3>{html.escape(t)}</h3>'
        f'<div class="m">편집장 · Madame.K · {d}</div></div></a>' for n, u, t, sub, d in arts
    ) or '<div class="soon"><b>곧 공개</b>이 시리즈의 첫 기사를 준비하고 있어요.</div>'
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)} — KOREA MEETS THE WORLD</title><meta name="robots" content="noindex">
<meta name="description" content="{html.escape(ko)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=IBM+Plex+Sans+KR:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><div class="wrap"><div class="crumb"><a href="/">KOREA MEETS THE WORLD</a> · 시리즈</div>
<h1 class="s">{html.escape(name)}</h1><div class="sub">{html.escape(ko)}</div></div></header>
<main class="wrap"><h2 style="margin-top:28px">시리즈</h2>{ul(slug)}<p class="intro">{html.escape(intro)}</p><p class="ex">다룰 예: {html.escape(ex)}</p>
<h2>기사</h2>{body}
</main><footer>KOREA MEETS THE WORLD · 편집장 Madame.K</footer></body></html>'''
if os.path.isdir('series'): shutil.rmtree('series')
for s in SERIES:
    os.makedirs(f'series/{s[0]}'); open(f'series/{s[0]}/index.html', 'w').write(page(s))
open('index.html', 'w').write(re.sub(r'<ul class="series">.*?</ul>', ul(), home, flags=re.S))
