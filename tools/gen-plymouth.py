#!/usr/bin/env python3
"""VoidOS boot splash images (Plymouth): Pillow + numpy, no fonts needed.

  background.png  the «Шёлк ночь» wallpaper, heavily blurred and dimmed, so the boot flows
                  into the login screen (which shows the same wallpaper, sharp); a soft night
                  glow when the wallpaper is not there
  glow.png        a warm-violet halo that pulses behind the logo
  track.png       the glass track of the progress bar
  bar.png         its orange → violet fill (scaled by the script)
The logo and the wordmark stay as they are.
Usage: gen-plymouth.py OVERLAY
"""
import os, subprocess, sys

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:      # GitHub Actions: install on the fly
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--user', '--break-system-packages',
                    'numpy', 'pillow'], check=False)
    import site, importlib
    importlib.reload(site)
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
D = os.path.join(ROOT, 'usr/share/plymouth/themes/voidos')
WALL = os.path.join(ROOT, 'usr/share/voidos/wallpapers/Шёлк ночь.jpg')
os.makedirs(D, exist_ok=True)
W, H = 1920, 1080


def night_glow():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x /= W
    y /= H
    img = np.zeros((H, W, 3), np.float32) + np.array([7, 9, 26], np.float32)
    for cx, cy, r, col, k in ((0.18, 0.85, 0.55, (255, 122, 69), 0.30), (0.85, 0.15, 0.60, (122, 92, 255), 0.35),
                              (0.55, 0.55, 0.45, (60, 40, 140), 0.30)):
        d = ((x - cx) ** 2 + ((y - cy) * H / W) ** 2) / (r * r)
        img += np.exp(-d * 3)[..., None] * np.array(col, np.float32) * k
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def background():
    if os.path.exists(WALL):
        im = Image.open(WALL).convert('RGB')
        s = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)), Image.LANCZOS)
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
        # frosted: blur at quarter size, then dim so the white logo stands out
        small = im.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(14))
        im = small.resize((W, H), Image.BICUBIC)
        a = np.asarray(im).astype(np.float32) * 0.55 + np.array([4, 5, 14], np.float32)
    else:
        a = np.asarray(night_glow()).astype(np.float32)
    # vignette and a little grain against banding
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.35 * (((x / W - 0.5) * 1.6) ** 2 + ((y / H - 0.5) * 1.6) ** 2)
    a = a * np.clip(v, 0.55, 1)[..., None] + np.random.default_rng(7).normal(0, 1.4, a.shape)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(D, 'background.png'))


def glow():
    S = 520
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S - 0.5
    d = np.sqrt(x * x + y * y) * 2
    a = np.exp(-(d / 0.75) ** 2 * 2.2) * 0.62
    t = np.clip((x + y + 1) / 2, 0, 1)[..., None]      # orange at the lower left, violet at the upper right
    col = (1 - t) * np.array([255, 150, 90], np.float32) + t * np.array([142, 124, 255], np.float32)
    rgba = np.dstack([col, (a * 255)[..., None]])
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, 'glow.png'))


def pill(w, h, fill, path, gradient=None):
    k = 4                                     # supersampled for smooth round ends
    im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius=h * k // 2, fill=(255, 255, 255, 255))
    mask = np.asarray(im.resize((w, h), Image.LANCZOS))[..., 3].astype(np.float32) / 255
    if gradient:
        t = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
        col = (1 - t) * np.array(gradient[0], np.float32) + t * np.array(gradient[1], np.float32)
        col = np.repeat(col, h, axis=0)
        alpha = mask * 255
    else:
        col = np.zeros((h, w, 3), np.float32) + np.array(fill[:3], np.float32)
        alpha = mask * fill[3]
    Image.fromarray(np.dstack([col, alpha[..., None]]).astype(np.uint8), 'RGBA').save(path)


background()
glow()
pill(220, 6, (255, 255, 255, 46), os.path.join(D, 'track.png'))
pill(220, 6, None, os.path.join(D, 'bar.png'), gradient=((255, 154, 92), (142, 124, 255)))
print('boot splash images in', D)
