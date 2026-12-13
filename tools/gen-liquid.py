#!/usr/bin/env python3
"""VoidOS «Liquid» wallpapers (JPEG; the file names are the names shown in Settings).

Pure maths (numpy + Pillow): a soft glowing sky, then layered glass folds, each with a gradient
body, a sheen under its edge, a bright rim and a shadow on the fold behind it; gentle vignette
and fine grain against banding.
Usage: gen-liquid.py OVERLAY [WIDTH HEIGHT]
"""
import os, subprocess, sys

try:
    import numpy as np
    from PIL import Image
except ImportError:      # GitHub Actions: install on the fly
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--user', '--break-system-packages',
                    'numpy', 'pillow'], check=False)
    import site, importlib
    importlib.reload(site)
    import numpy as np
    from PIL import Image

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
W = int(sys.argv[2]) if len(sys.argv) > 2 else 2560
H = int(sys.argv[3]) if len(sys.argv) > 3 else 1600
D = os.path.join(ROOT, 'usr/share/voidos/wallpapers')
os.makedirs(D, exist_ok=True)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32) / 255


# name: sky base, sky blobs [(x, y, radius, colour, strength)],
#       folds back→front [(top colour, bottom colour, y, amplitude, frequency, phase, rim colour)]
LIQUID = {
    'Туманность': ('#070A1C',
               [(0.20, 0.15, 0.45, '#2B1D6B', 1.0), (0.85, 0.10, 0.40, '#16306E', 0.9), (0.55, 0.35, 0.28, '#FF8A4C', 0.45)],
               [('#3A2A8C', '#120E3A', 0.46, 0.10, 1.3, 0.3, '#B9A6FF'),
                ('#7A2E7A', '#1E0F33', 0.56, 0.09, 1.7, 2.1, '#FF9AD5'),
                ('#FF7A45', '#5A1838', 0.66, 0.08, 1.2, 4.0, '#FFD2B0'),
                ('#22236A', '#090B22', 0.78, 0.07, 1.9, 1.2, '#8FB0FF')]),
    'Пастель':  ('#F7EFF3',
               [(0.15, 0.15, 0.50, '#FFDCC8', 0.9), (0.90, 0.20, 0.45, '#E6DBFF', 0.9)],
               [('#FFE2D2', '#F6BFAE', 0.48, 0.10, 1.4, 0.6, '#FFFFFF'),
                ('#E9DEFF', '#C8B6F2', 0.58, 0.08, 1.8, 2.4, '#FFFFFF'),
                ('#FFD0DF', '#F09ABA', 0.68, 0.08, 1.2, 4.2, '#FFFFFF'),
                ('#DCEBFF', '#AFC9F2', 0.80, 0.06, 2.0, 1.0, '#FFFFFF')]),
    'Лагуна': ('#03121A',
               [(0.15, 0.20, 0.45, '#0B4B5C', 1.0), (0.85, 0.15, 0.45, '#123E7A', 0.9)],
               [('#127A8A', '#06303F', 0.47, 0.10, 1.4, 0.9, '#9FFFF0'),
                ('#1E5FC8', '#0A2152', 0.57, 0.08, 1.8, 2.7, '#A8D0FF'),
                ('#2FD0B0', '#0A4A4A', 0.68, 0.08, 1.3, 4.4, '#D8FFF6'),
                ('#0E2E5A', '#04111F', 0.80, 0.06, 2.0, 1.5, '#7FB8FF')]),
    'Сумерки': ('#160A1E',
               [(0.25, 0.15, 0.45, '#5A1A4A', 1.0), (0.80, 0.20, 0.40, '#8A2A3A', 0.9), (0.55, 0.30, 0.25, '#FFC07A', 0.4)],
               [('#C2366B', '#4A1030', 0.47, 0.10, 1.3, 0.2, '#FFB0D0'),
                ('#FF7A45', '#7A2030', 0.57, 0.09, 1.7, 2.2, '#FFD7A8'),
                ('#FFB35C', '#B24A2A', 0.68, 0.07, 1.2, 4.1, '#FFF0D0'),
                ('#5A1838', '#1A0812', 0.80, 0.06, 1.9, 1.3, '#FF9FC0')]),
    'Графит': ('#0B0C10',
                 [(0.25, 0.20, 0.50, '#23252F', 1.0), (0.80, 0.25, 0.45, '#2A2834', 0.9)],
                 [('#3A3A48', '#15151C', 0.48, 0.10, 1.4, 0.5, '#D9D5E8'),
                  ('#4A4658', '#1A1922', 0.58, 0.08, 1.8, 2.5, '#FFFFFF'),
                  ('#FF9A5C', '#3A2018', 0.69, 0.06, 1.3, 4.3, '#FFD2B0'),
                  ('#202028', '#0A0A0E', 0.80, 0.06, 2.0, 1.1, '#9A97B0')]),
}


def render(base, blobs, folds, seed):
    rng = np.random.default_rng(seed)
    # work at half size (all shapes are smooth), upscale, then add full-size grain
    w, h = W // 2, H // 2
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    ar = W / H
    u, v = x / w * ar, y / h
    img = np.ones((h, w, 3), np.float32) * hexc(base)
    for bx, by, r, col, s in blobs:
        d2 = (u - bx * ar) ** 2 + (v - by) ** 2
        a = s * np.exp(-d2 / (2 * (r * 0.55) ** 2))[..., None]
        img = img * (1 - a) + hexc(col) * a
    edge = 1.2 / h                                   # anti-aliased edge, about one pixel
    light = hexc(base).mean() > 0.5
    for k, (top, bot, yc, amp, fr, ph, rim) in enumerate(folds):
        # the fold's upper edge: a sweeping, slightly uneven wave (looks like poured glass),
        # folds lean alternately left and right
        slope = (0.22, -0.18, 0.14, -0.10, 0.08)[k % 5]
        c = (yc - 0.06 + slope * (u / ar - 0.5) + 1.6 * amp * np.sin(1.4 * fr * u + ph)
             + amp * 0.5 * np.sin(2.9 * fr * u + 1.7 * ph))
        depth = v - c                                 # > 0 inside the fold
        # soft shadow the fold casts on what is behind it
        sh = np.where(depth < 0, np.exp(depth / 0.035), 1.0) * (0.16 if light else 0.45)
        img *= (1 - sh * (depth < 0))[..., None]
        mask = np.clip(0.5 + depth / (2 * edge), 0, 1)[..., None]
        t = np.clip(depth / 0.32, 0, 1)[..., None]   # gradient from the edge downwards
        body = hexc(top) * (1 - t) + hexc(bot) * t
        # glass sheen: lighter band just under the edge, specular rim on the edge
        body = body + (hexc(rim) - body) * (0.30 * np.exp(-np.clip(depth, 0, None) / 0.02))[..., None]
        rimline = np.exp(-(depth / (2.2 * edge)) ** 2)[..., None] * 0.85
        img = img * (1 - mask) + body * mask
        img = img + (hexc(rim) - img) * rimline
    vg = 1 - 0.18 * (((u / ar - 0.5) ** 2 + (v - 0.5) ** 2) * 2)
    img *= vg[..., None]
    up = np.stack([np.asarray(Image.fromarray(img[..., c], 'F').resize((W, H), Image.BICUBIC)) for c in range(3)], -1)
    up += rng.normal(0, 1.2 / 255, up.shape).astype(np.float32)    # grain: no banding in gradients
    return Image.fromarray((np.clip(up, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')


def silk(dark, seed):
    """Satin folds lit from the upper left (macOS-style): a height field with a few crossing
    waves and a crease, shaded with diffuse light and a soft specular sheen."""
    w, h = W // 2, H // 2
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = x / h, y / h
    wu = u + 0.25 * np.sin(1.3 * v + 0.7) + 0.12 * np.sin(2.1 * u - 0.4)
    wv = v + 0.20 * np.sin(1.1 * u + 1.9)
    hgt = (0.55 * np.sin(2.2 * wu + 3.1 * wv) + 0.35 * np.sin(3.6 * wu - 1.2 * wv + 1.3)
           + 0.22 * np.sin(5.3 * wu + 2.4 * wv + 0.6) + 0.10 * np.sin(8.7 * wu + 5.1 * wv + 2.2)
           + 0.30 * (1 - np.abs(np.sin(1.7 * wu + 2.6 * wv + 0.9))) ** 3)
    gy, gx = np.gradient(hgt)
    gx *= h * 0.55
    gy *= h * 0.55
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    L = np.array([-0.45, -0.6, 0.66], np.float32)
    L /= np.linalg.norm(L)
    diff = np.clip((n * L).sum(-1), 0, 1)
    hv = L + np.array([0, 0, 1], np.float32)
    hv /= np.linalg.norm(hv)
    spec = np.clip((n * hv).sum(-1), 0, 1) ** 22
    if dark:
        base, lit, warm = hexc('#1A1A29'), hexc('#6B6694'), hexc('#8C5240')
    else:
        base, lit, warm = hexc('#CDC5BE'), hexc('#FFFBF6'), hexc('#FADCC7')
    t = np.clip(u / (W / H), 0, 1)[..., None]
    lit2 = lit * (1 - 0.5 * t) + warm * 0.5 * t            # a little warmer towards the right
    img = base + (lit2 - base) * (diff[..., None] ** 1.4) + spec[..., None] * (0.30 if dark else 0.20)
    img *= (1 - 0.12 * (((x / w - 0.5) ** 2 + (y / h - 0.5) ** 2) * 2))[..., None]
    up = np.stack([np.asarray(Image.fromarray(img[..., c].astype(np.float32), 'F').resize((W, H), Image.BICUBIC))
                   for c in range(3)], -1)
    up += np.random.default_rng(seed).normal(0, 1.1 / 255, up.shape).astype(np.float32)
    return Image.fromarray((np.clip(up, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')


for i, (name, (base, blobs, folds)) in enumerate(LIQUID.items()):
    render(base, blobs, folds, i).save(os.path.join(D, f'{name}.jpg'), quality=92, optimize=True, subsampling=0)
for name, dark in (('Шёлк', False), ('Шёлк ночь', True)):
    silk(dark, 7).save(os.path.join(D, f'{name}.jpg'), quality=92, optimize=True, subsampling=0)
print('liquid wallpapers in', D)
