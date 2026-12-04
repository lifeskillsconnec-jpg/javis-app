"""Generate icons, stamp the service-worker version and add icon links to www/index.html.
Run before packaging: python tools/prepare_web.py [build-number]"""
import os, re, sys, math
from PIL import Image, ImageDraw, ImageFilter

W = os.path.join(os.path.dirname(__file__), '..', 'www')
BUILD = sys.argv[1] if len(sys.argv) > 1 else '0'
BG, CY, BL = (5, 10, 20), (25, 227, 255), (43, 123, 255)

def icon(size, safe=1.0):
    s = size * 4
    im = Image.new('RGB', (s, s), BG)
    d = ImageDraw.Draw(im)
    c = s // 2
    R = int(s * 0.40 * safe)
    glow = Image.new('RGB', (s, s), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse([c - R // 2, c - R // 2, c + R // 2, c + R // 2], fill=(10, 90, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(s // 14))
    im = Image.blend(im, Image.composite(glow, im, glow.convert('L')), 1)
    d = ImageDraw.Draw(im)
    for r, w, col in [(R, s // 60, CY), (int(R * .78), s // 90, BL), (int(R * .56), s // 70, CY)]:
        d.ellipse([c - r, c - r, c + r, c + r], outline=col, width=w)
    for i in range(36):  # tick marks on the outer ring
        a = i / 36 * 2 * math.pi
        r1, r2 = R * 1.08, R * (1.16 if i % 3 == 0 else 1.12)
        d.line([c + math.cos(a) * r1, c + math.sin(a) * r1, c + math.cos(a) * r2, c + math.sin(a) * r2], fill=BL, width=s // 120)
    k = int(R * 0.30)
    d.ellipse([c - k, c - k, c + k, c + k], fill=(225, 250, 255))
    return im.resize((size, size), Image.LANCZOS)

def save(name, im):
    im.save(os.path.join(W, name), 'PNG')

save('icon-192.png', icon(192))
save('icon-512.png', icon(512))
save('icon-maskable-512.png', icon(512, 0.78))  # extra padding for adaptive-icon masks

sw = os.path.join(W, 'sw.js')
if os.path.exists(sw):
    t = open(sw).read().replace('__BUILD__', BUILD)
    open(sw, 'w').write(t)

idx = os.path.join(W, 'index.html')
if os.path.exists(idx):
    t = open(idx, encoding='utf-8').read()
    if 'apple-touch-icon' not in t:
        t = t.replace('<link rel="manifest" href="manifest.json">',
                      '<link rel="manifest" href="manifest.json">\n<link rel="icon" type="image/png" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-192.png">', 1)
        open(idx, 'w', encoding='utf-8').write(t)
print('web assets prepared, build', BUILD)
