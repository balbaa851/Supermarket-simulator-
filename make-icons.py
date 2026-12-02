#!/usr/bin/env python3
"""
Builds every icon from your logo, automatically.

  logo.png                    (required)  square logo, 1024x1024 recommended
  logo-foreground.png  (optional)  same logo on a transparent background, with
                                          extra padding - used for Android adaptive icons

Outputs:
  www/icon-192.png, icon-512.png, icon-maskable-512.png   (website / PWA)
  android/app/src/main/res/mipmap-*                       (APK launcher icons, if android/ exists)

To change the logo: replace assets/logo.png (and logo-foreground.png), push, done.
"""
import os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
A = ROOT
logo_path = os.path.join(A, 'logo.png')
if not os.path.exists(logo_path):
    sys.exit('logo.png not found')

logo = Image.open(logo_path).convert('RGBA')
fg_path = os.path.join(A, 'logo-foreground.png')
if os.path.exists(fg_path):
    fg = Image.open(fg_path).convert('RGBA')
else:  # fallback: shrink the logo onto a transparent canvas
    fg = Image.new('RGBA', logo.size, (0, 0, 0, 0))
    k = int(logo.width * .66)
    small = logo.resize((k, k), Image.LANCZOS)
    fg.paste(small, ((logo.width - k) // 2,) * 2, small)

# background colour for adaptive icons = colour at the top-centre of the logo
px = logo.getpixel((logo.width // 2, max(2, logo.height // 50)))
bg_hex = '#%02X%02X%02X' % px[:3]

def sized(im, n): return im.resize((n, n), Image.LANCZOS)

def circle(im):
    n = im.width
    m = Image.new('L', (n * 4, n * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, n * 4 - 1, n * 4 - 1), fill=255)
    m = m.resize((n, n), Image.LANCZOS)
    out = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out

# ---- website icons ----
www = os.path.join(ROOT, 'www')
if os.path.isdir(www):
    sized(logo, 192).save(os.path.join(www, 'icon-192.png'))
    sized(logo, 512).save(os.path.join(www, 'icon-512.png'))
    mask = Image.new('RGBA', (512, 512), px)           # full-bleed for maskable
    f = sized(fg, 512); mask.alpha_composite(f)
    mask.save(os.path.join(www, 'icon-maskable-512.png'))
    print('web icons written')

# ---- android icons ----
res = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res')
if os.path.isdir(res):
    for name, n in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
        d = os.path.join(res, f'mipmap-{name}'); os.makedirs(d, exist_ok=True)
        sized(logo, n).save(os.path.join(d, 'ic_launcher.png'))
        circle(sized(logo, n)).save(os.path.join(d, 'ic_launcher_round.png'))
    for name, n in {'mdpi': 108, 'hdpi': 162, 'xhdpi': 216, 'xxhdpi': 324, 'xxxhdpi': 432}.items():
        d = os.path.join(res, f'mipmap-{name}'); os.makedirs(d, exist_ok=True)
        sized(fg, n).save(os.path.join(d, 'ic_launcher_foreground.png'))
    vals = os.path.join(res, 'values'); os.makedirs(vals, exist_ok=True)
    with open(os.path.join(vals, 'ic_launcher_background.xml'), 'w') as fh:
        fh.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
                 f'    <color name="ic_launcher_background">{bg_hex}</color>\n</resources>\n')
    print('android icons written, background', bg_hex)
