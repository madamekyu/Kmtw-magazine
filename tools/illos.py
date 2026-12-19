"""KMTW house illustrations: bold rough black marker lines, flat palette fills. Graphic and grown-up: no faces.
Original KMTW style. Used by apply_design.py."""
K = '#111'
R, C, M, B, P = '#E8412C', '#FF4FA0', '#8ED9C0', '#FFB3D1', '#F7F4EE'
L = '#EEFF41'
def _svg(id_, vb, body, label, cls):
    return (f'<svg class="ill {cls}" viewBox="{vb}" role="img" aria-label="{label}">'
            f'<defs><filter id="r{id_}"><feTurbulence type="fractalNoise" baseFrequency=".04" numOctaves="2" seed="{len(id_)*7}"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="3.2"/></filter></defs>'
            f'<g filter="url(#r{id_})" stroke="{K}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')
def face(x, y, s=1, cheek=B):
    return ''
    return (f'<circle cx="{x-11*s}" cy="{y}" r="{3.2*s}" fill="{K}" stroke="none"/><circle cx="{x+11*s}" cy="{y}" r="{3.2*s}" fill="{K}" stroke="none"/>'
            f'<path d="M{x-7*s} {y+8*s} Q{x} {y+15*s} {x+7*s} {y+8*s}" fill="none" stroke-width="{4.5*s}"/>'
            f'<ellipse cx="{x-20*s}" cy="{y+8*s}" rx="{6*s}" ry="{3.5*s}" fill="{cheek}" stroke="none"/><ellipse cx="{x+20*s}" cy="{y+8*s}" rx="{6*s}" ry="{3.5*s}" fill="{cheek}" stroke="none"/>')
def bowl(x, y, w, fill, cheek=B):
    h = w*.55
    return (f'<path d="M{x-w/2} {y} Q{x-w/2} {y+h} {x} {y+h} Q{x+w/2} {y+h} {x+w/2} {y} Z" fill="{fill}"/>'
            f'<path d="M{x-w*.18} {y+h} L{x-w*.2} {y+h+10} L{x+w*.2} {y+h+10} L{x+w*.18} {y+h}" fill="{fill}"/>'
            + face(x, y+h*.45, w/150, cheek))
def steam(x, y):
    return ''.join(f'<path d="M{x+d} {y} q-9 -12 0 -24 q9 -12 0 -24" fill="none" stroke-width="5"/>' for d in (-22, 0, 22))
def hero():
    b = (steam(100, 78) +
         # sujebi bowl: broth + torn dough
         '<ellipse cx="100" cy="98" rx="70" ry="14" fill="#F3D9A8"/>'
         '<path d="M66 94 q10 -10 22 -2 q-4 9 -22 2z M98 90 q14 -6 22 4 q-12 6 -22 -4z M126 98 q8 -8 18 0 q-8 7 -18 0z" fill="#FFF6E6" stroke-width="4"/>'
         + bowl(100, 100, 140, P, B) +
         # gnocchi plate
         '<ellipse cx="300" cy="150" rx="92" ry="24" fill="#fff"/><ellipse cx="300" cy="146" rx="62" ry="14" fill="none" stroke-width="4"/>'
         + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="15" ry="10" fill="#F6D58B" stroke-width="5"/><path d="M{x-7} {y-4} v8 M{x} {y-5} v10 M{x+7} {y-4} v8" stroke-width="3"/>' for x, y in ((268,132),(298,126),(328,134),(284,146),(316,148)))
         + '<path d="M336 112 q22 -22 34 -6 q-14 20 -34 6z" fill="' + M + '" stroke-width="5"/><path d="M340 112 l22 -10" stroke-width="3"/>'
         + face(300, 186, .55, B)
         # chopsticks + fork crossing
         + '<path d="M182 40 L232 176" stroke-width="7"/><path d="M196 34 L240 172" stroke-width="7"/>'
         + '<path d="M258 30 L214 170" stroke-width="7"/><path d="M246 18 l-6 22 q-2 12 10 15 q12 3 16 -9 l6 -22 M256 21 l-5 18 M266 24 l-5 18" fill="none" stroke-width="5"/>'
         + '<path d="M218 60 l6 -16 l6 16 l16 2 l-12 10 l4 16 l-14 -9 l-14 9 l4 -16 l-12 -10z" fill="' + M + '" stroke-width="4"/>')
    return _svg('hero', '0 0 400 220', b, '수제비 그릇과 뇨키 접시, 젓가락과 포크 드로잉', 'hero')
ICONS = {
 'sbd': ('비교: 그릇과 접시', bowl(42, 56, 56, R) + '<ellipse cx="88" cy="82" rx="26" ry="9" fill="#fff"/><ellipse cx="88" cy="74" rx="12" ry="7" fill="#F6D58B" stroke-width="5"/>'),
 'sf': ('시즌·명절: 웃는 보름달과 별', f'<circle cx="54" cy="62" r="34" fill="{L}"/>' + face(54, 60, .75, B) + f'<path d="M96 18 l5 12 l13 1 l-10 8 l3 13 l-11 -7 l-11 7 l3 -13 l-10 -8 l13 -1z" fill="{M}" stroke-width="4"/>'),
 'ip': ('재료·지역: 마늘', f'<path d="M60 22 C54 36 26 48 26 72 C26 94 42 104 60 104 C78 104 94 94 94 72 C94 48 66 36 60 22Z" fill="#FFF6E6"/><path d="M60 26 C52 50 50 80 56 102 M60 26 C68 50 70 80 64 102" fill="none" stroke-width="4"/><path d="M58 22 l-2 -12 M62 22 l3 -12" />' + face(60, 70, .6, B)),
 'ht': ('집밥: 밥 한 공기와 수저', '<path d="M24 56 Q24 34 60 34 Q96 34 96 56 Z" fill="#fff"/>' + bowl(60, 56, 76, C, B) + '<path d="M100 14 L84 60" stroke-width="5"/><ellipse cx="104" cy="12" rx="7" ry="9" fill="#fff" stroke-width="4"/>'),
}
def icon(k):
    label, body = ICONS[k]
    return _svg('i' + k, '0 0 120 120', body, label, 'ico')
