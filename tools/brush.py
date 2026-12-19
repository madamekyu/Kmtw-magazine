"""Generate a dry-brush stroke shape (SVG) used as a CSS mask for brush accents. Deterministic."""
import random, urllib.parse
def stroke(seed=7, w=1000, h=100):
    r = random.Random(seed); pts_top = []; pts_bot = []
    n = 60
    for i in range(n + 1):
        x = w * i / n
        taper = min(1, i / 6, (n - i) / 9)
        top = 14 + r.uniform(-5, 5) + (1 - taper) * 26
        bot = 86 + r.uniform(-5, 5) - (1 - taper) * 22
        pts_top.append((x, top)); pts_bot.append((x, bot))
    d = 'M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in pts_top) + ' L' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in reversed(pts_bot)) + 'Z'
    # dry-brush streaks: thin gaps that open toward the right end
    for k in range(4):
        y = 30 + k * 13 + r.uniform(-2, 2); x0 = r.uniform(w * .72, w * .9); x1 = w + 5
        th = r.uniform(1.5, 3.5)
        d += f' M{x0:.0f} {y:.1f} L{x1:.0f} {y+r.uniform(-2,2):.1f} L{x1:.0f} {y+th+1:.1f} L{x0+30:.0f} {y+th:.1f}Z'
    for k in range(2):
        y = 38 + k * 22 + r.uniform(-2, 2); x1 = r.uniform(w * .04, w * .1)
        d += f' M-5 {y:.1f} L{x1:.0f} {y:.1f} L{x1-25:.0f} {y+1.6:.1f} L-5 {y+2:.1f}Z'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="none"><path fill-rule="evenodd" d="{d}"/></svg>'
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg, safe=' :/=,.-') + '")'
if __name__ == '__main__':
    print(stroke())
