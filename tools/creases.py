"""Generate the soft fabric-crease tile that lies over the paper (images/fabric-creases.webp).
Seamless and deterministic: transparent, black = fold shadow, white = fold highlight.
Usage (repo root): python3 tools/creases.py"""
import numpy as np
from PIL import Image

N = 1200
rng = np.random.default_rng(21)
fy = np.fft.fftfreq(N)[:, None] * N
fx = np.fft.fftfreq(N)[None, :] * N

def noise(freq, angle=0.0, stretch=1.0):
    """Periodic gaussian-filtered noise; stretch > 1 draws it out along `angle`."""
    u = fx * np.cos(angle) + fy * np.sin(angle)
    v = -fx * np.sin(angle) + fy * np.cos(angle)
    k = np.exp(-((u * stretch) ** 2 + v ** 2) / (2 * freq ** 2))
    n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(N, N))) * k).real
    return (n - n.mean()) / n.std()

def blur(a, sigma):
    k = np.exp(-2 * (np.pi * sigma / N) ** 2 * (fx ** 2 + fy ** 2))
    return np.fft.ifft2(np.fft.fft2(a) * k).real

def folds(freq, angle, stretch, width):
    """Rounded ridges along the zero lines of stretched noise, fading in and out."""
    ridge = np.exp(-(noise(freq, angle, stretch) / width) ** 2)
    fade = np.clip(noise(2.2) * .6 + .25, 0, 1)
    return ridge * fade

height = (noise(2.6, .5, 1.6) * 16
          + blur(folds(3.2, .55, 2.6, .30), 5) * 15
          + blur(folds(4.0, -.75, 2.4, .26), 4) * 10
          + blur(folds(6.0, 1.2, 2.2, .24), 3) * 5)
# light from the upper left
shade = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * .6 + (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * .8
shade = np.tanh(shade / (2.2 * shade.std()))
rgba = np.zeros((N, N, 4), 'uint8')
rgba[..., :3] = np.where((shade > 0)[..., None], 255, (62, 50, 34))  # warm shadow
rgba[..., 3] = np.where(shade > 0, shade * 130, -shade * 36).astype('uint8')
# soft shapes: 800px stretched to 1200px in CSS looks the same and loads faster
Image.fromarray(rgba, 'RGBA').resize((800, 800), Image.LANCZOS).save('images/fabric-creases.webp', quality=70, alpha_quality=80, method=6)
