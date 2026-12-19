"""Inject the CHROMA TABLE design layer into every page. Idempotent.
Usage (repo root): python3 tools/apply_design.py  -> all pages.
Removes the older premium layer if present. Series colour per page via body data-s."""
import re, glob, sys
sys.path.insert(0, 'tools')
css = open('tools/chroma.css').read()
fonts = '<link id="design-fonts" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,800;62..125,900&family=Black+Han+Sans&family=IBM+Plex+Sans+KR:wght@400;500;600;700&display=swap" rel="stylesheet">'
SER = {'same-but-different':'sbd','seasons-and-feasts':'sf','ingredient-and-place':'ip','around-the-home-table':'ht'}
TICK = ('<div class="tick" aria-hidden="true"><div>' + ''.join(
    '<span>ONE FOOD</span><i>★</i><span>TWO CULTURES</span><i>★</i><span>A THOUSAND STORIES</span><i>★</i><span>KOREA MEETS THE WORLD</span><i>★</i>'
    for _ in range(4)) + '</div></div>')
pages = ['index.html'] + glob.glob('series/*/index.html') + glob.glob('0*/index.html')
for p in pages:
    t = open(p).read()
    for pat in (r'<link id="(premium|design)-fonts"[^>]*>\n?', r'<style id="(premium|design)">.*?</style>\n?', r'<div class="tick".*?</div></div>\n?', r'<svg class="ill [^"]*".*?</svg>'):
        t = re.sub(pat, '', t, flags=re.S)
    t = t.replace('</head>', fonts + '\n<style id="design">' + css + '</style>\n</head>', 1)
    s = next((v for k, v in SER.items() if k in p), 'sbd')
    t = re.sub(r'<body[^>]*>', f'<body data-s="{s}">', t, count=1)
    if not p.startswith('0'):
        t = t.replace('</header>', '</header>\n' + TICK, 1)
    open(p, 'w').write(t)
    print('styled', p, s)
