"""Generate the linen weave tile (PNG data URI) for the fabric layer. Deterministic. Usage: python3 tools/fabric.py"""
import base64, io
import numpy as np
from PIL import Image, ImageFilter
def linen(size=160, seed=5, base=238, amp=1.0):
    r = np.random.default_rng(seed)
    warp = r.normal(0, 1, size)[None, :].repeat(size, 0)      # vertical threads
    weft = r.normal(0, 1, size)[:, None].repeat(size, 1)      # horizontal threads
    slub = r.normal(0, 1, (size // 8, size)).repeat(8, 0)     # slubs along threads
    v = base + (warp * 5 + weft * 6 + slub * 2 + r.normal(0, 3, (size, size))) * amp
    # fine over-under weave
    y, x = np.mgrid[:size, :size]
    v += ((x + y) % 2) * 3 - 1.5
    im = Image.fromarray(v.clip(205, 255).astype('uint8'), 'L').filter(ImageFilter.GaussianBlur(.35))
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'url("data:image/png;base64,' + base64.b64encode(b.getvalue()).decode() + '")'
if __name__ == '__main__':
    print(len(linen()))
