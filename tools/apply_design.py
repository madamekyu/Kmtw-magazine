"""Inject the CHROMA TABLE design layer into every page. Idempotent.
Usage (repo root): python3 tools/apply_design.py  -> all pages.
Removes the older premium layer if present. Series colour per page via body data-s."""
import re, glob, json, os, sys
sys.path.insert(0, 'tools')
import sys as _s; _s.path.insert(0,'tools')
from fabric import linen
css = ':root{--linen:' + linen() + ';--linen-l:' + linen(base=249, amp=.55) + '}\n' + open('tools/newsprint.css').read()
fonts = '<link id="design-fonts" href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,900;1,400;1,900&family=Noto+Serif+KR:wght@400;700;900&family=IBM+Plex+Sans+KR:wght@500;600;700&display=swap" rel="stylesheet">'
SER = {'street-and-tavern':'st','seasons-and-feasts':'sf','ingredient-and-place':'ip','around-the-home-table':'ht'}
TICK = ('<div class="tick" aria-hidden="true"><div>' + ''.join(
    '<span>ONE FOOD</span><i>★</i><span>TWO CULTURES</span><i>★</i><span>A THOUSAND STORIES</span><i>★</i><span>TWO TABLES</span><i>★</i>'
    for _ in range(4)) + '</div></div>')
# Top bar and end-of-page buttons (EIC 2026-12-22): Home on every page except home, Instagram on every page
HOME = '<a class="tohome" href="{}"><span aria-hidden="true">←</span> {}</a>'
INSTA = json.load(open('tools/instagram.json'))  # account, and each article's own post once it is up
USER = INSTA['account']
GLYPH = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle class="dot" cx="17.2" cy="6.8" r="1.2"/></svg>'
PLANE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 3 10.5 13.5M21 3l-6.8 18-3.7-7.5L3 9.8z"/></svg>'
# Korean edition (EIC 2026-12-31): /ko/ mirrors the English addresses. English is the default; podcast and Instagram stay English.
WORDS = {
 'en': dict(home='Home', back='Back to the front page', dm='Send a DM', dm_label=f'Send a DM to @{USER} on Instagram', tab='opens in a new tab',
            links='Page links', site='Site links', lang='Language', ask='What do you think?', join='Join the conversation on Instagram',
            post="Leave a comment on this story's Instagram post, or write to Madame.K directly.",
            nopost='Follow us on Instagram and tell us there, or write to Madame.K directly.'),
 'ko': dict(home='홈', back='첫 화면으로', dm='DM 보내기', dm_label=f'인스타그램에서 @{USER}에게 DM 보내기', tab='새 탭에서 열림',
            links='페이지 링크', site='사이트 링크', lang='언어', ask='어떻게 생각하세요?', join='인스타그램에서 이야기 나누기',
            post='이 기사의 인스타그램 게시물에 댓글을 남기거나, Madame.K에게 직접 메시지를 보내 주세요.',
            nopost='인스타그램에서 이야기를 들려주시거나, Madame.K에게 직접 메시지를 보내 주세요.'),
}
def switch(p):
    """EN | 한국어 button: the same page in the other language. Left out while that page does not exist."""
    ko = p.startswith('ko/')
    if not os.path.exists(p[3:] if ko else 'ko/' + p):
        return ''
    en_url = '/' + (p[3:] if ko else p)[:-len('index.html')]
    def item(code, text, url, on):
        return (f'<b lang="{code}" aria-current="true">{text}</b>' if on else f'<a href="{url}" lang="{code}" hreflang="{code}">{text}</a>')
    return (f'<span class="lang" role="group" aria-label="{WORDS["ko" if ko else "en"]["lang"]}">'
            + item('en', 'EN', en_url, not ko) + item('ko', '한국어', '/ko' + en_url, ko) + '</span>')
def insta(cls, url, icon, text, label):
    return f'<a class="tohome ig{cls}" href="{url}" target="_blank" rel="noopener" aria-label="{label} ({W["tab"]})">{icon}<span class="tx">{text}</span></a>'
def profile(text):
    return insta('', f'https://www.instagram.com/{USER}/', GLYPH, text, f'Instagram: @{USER}')
def dm():
    return insta('', f'https://ig.me/m/{USER}', PLANE, W['dm'], W['dm_label'])
def talk(slug):
    """End-of-article invitation. Links to the article's own post, or to the profile until that post exists."""
    post = INSTA['posts'].get(slug)
    main = insta(' main', post or f'https://www.instagram.com/{USER}/', GLYPH, W['join'], W['join'])
    return (f'<section class="talk col" id="conversation"><h2>{W["ask"]}</h2>'
            f'<p>{W["post" if post else "nopost"]}</p><div class="talkb">{main}{dm()}</div></section>\n')
def bar(cls, *links):
    return f'<nav class="homebar{cls}" aria-label="{W["links" if cls else "site"]}">' + ''.join(links) + '</nav>\n'
pages = ['index.html'] + glob.glob('series/*/index.html') + glob.glob('0*/index.html')
pages += glob.glob('ko/**/index.html', recursive=True)
for p in pages:
    ko = p.startswith('ko/')
    W = WORDS['ko' if ko else 'en']
    t = open(p).read()
    for pat in (r'<link id="(premium|design)-fonts"[^>]*>\n?', r'<style id="(premium|design)">.*?</style>\n?', r'<div class="tick".*?</div></div>\n?', r'<svg class="ill [^"]*".*?</svg>'):
        t = re.sub(pat, '', t, flags=re.S)
    t = t.replace('</head>', fonts + '\n<style id="design">' + css + '</style>\n</head>', 1)
    m = re.search(r'<header class="mast">.*?href="(?:/ko)?/series/([^/"]+)/"', t, re.S)  # an article names its series in the masthead
    s = next((v for k, v in SER.items() if k in (m[1] if m else p)), 'st')
    t = re.sub(r'<body[^>]*>', f'<body data-s="{s}">', t, count=1)
    t = re.sub(r'<div class="paper">\n?', '', t); t = t.replace('</div><!--/paper-->\n', '')
    t = re.sub(r'(<body[^>]*>)', r'\1\n<div class="paper">', t, count=1)
    t = t.replace('</body>', '</div><!--/paper-->\n</body>', 1)
    t = re.sub(r'<nav class="homebar.*?</nav>\n?', '', t, flags=re.S)
    home = p in ('index.html', 'ko/index.html')
    t = t.replace('<div class="paper">', '<div class="paper">\n' + bar('', *([] if home else [HOME.format('/ko/' if ko else '/', W['home'])]), profile('Instagram'), switch(p)).rstrip('\n'), 1)
    t = re.sub(r'<section class="talk.*?</section>\n?', '', t, flags=re.S)
    article = '<section class="src' in t
    if article:
        t = t.replace('<section class="src', talk(os.path.basename(os.path.dirname(p))) + '<section class="src', 1)
    t = t.replace('<footer>', bar(' end', *([] if home else [HOME.format('/ko/' if ko else '/', W['back'])]), profile('@' + USER), *([] if article else [dm()])) + '<footer>', 1)
    open(p, 'w').write(t)
    print('styled', p, s)
