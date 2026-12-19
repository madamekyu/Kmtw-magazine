"""Inject the premium editorial layer into every page. Idempotent. Usage: python3 tools/apply_premium.py file1.html ..."""
import re, sys
css = open('tools/premium.css').read()
fonts = '<link id="premium-fonts" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;0,6..96,500;1,6..96,400;1,6..96,500&family=Noto+Serif+KR:wght@400;900&display=swap" rel="stylesheet">'
for p in sys.argv[1:]:
    t = open(p).read()
    t = re.sub(r'<link id="premium-fonts"[^>]*>\n?', '', t)
    t = re.sub(r'<style id="premium">.*?</style>\n?', '', t, flags=re.S)
    t = t.replace('</head>', fonts + '\n<style id="premium">' + css + '</style>\n</head>', 1)
    open(p, 'w').write(t)
