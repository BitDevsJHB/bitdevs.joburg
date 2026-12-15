#!/usr/bin/env python3
"""Generate the favicons from one pixel-grid Bitcoin sign.

Matches the header logo mark: a dark ₿ on an amber rounded square. Drawn as
pixels rather than with a font, so it looks the same everywhere and stays
sharp at 16px.

Writes favicon.svg, favicon.ico (16, 32, 48) and apple-touch-icon.png (180).
Run from the repo root:  python3 _offline/favicon.py   (needs Pillow)
"""
from PIL import Image, ImageDraw

AMBER = (0xff, 0xb5, 0x47, 255)    # $signal
INK = (0x1f, 0x13, 0x00, 255)      # $signal-ink

GLYPH = [                           # 7 x 9
    '.x.x...',
    'xxxxx..',
    '.x...x.',
    '.x...x.',
    '.xxxxx.',
    '.x...x.',
    '.x...x.',
    'xxxxx..',
    '.x.x...',
]
GW, GH = len(GLYPH[0]), len(GLYPH)


def png(size, scale, radius):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=AMBER)
    ox, oy = (size - GW * scale) // 2, (size - GH * scale) // 2
    for y, row in enumerate(GLYPH):
        for x, c in enumerate(row):
            if c == 'x':
                d.rectangle((ox + x * scale, oy + y * scale,
                             ox + (x + 1) * scale - 1, oy + (y + 1) * scale - 1), fill=INK)
    return im


# favicon.ico: each size drawn at its own integer scale, so nothing is blurred
sizes = {16: (1, 3), 32: (3, 6), 48: (4, 9)}
frames = [png(s, sc, r) for s, (sc, r) in sizes.items()]
frames[-1].save('favicon.ico', sizes=[(s, s) for s in sizes],
                append_images=frames[:-1])

# apple-touch-icon: iOS rounds the corners itself, so a full square
png(180, 14, 0).save('apple-touch-icon.png')

# favicon.svg: same grid at 32 units
rects = ''.join(f'<rect x="{5.5 + x * 3:g}" y="{2.5 + y * 3:g}" width="3" height="3"/>'
                for y, row in enumerate(GLYPH) for x, c in enumerate(row) if c == 'x')
with open('favicon.svg', 'w') as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
            '<rect width="32" height="32" rx="6" fill="#ffb547"/>'
            f'<g fill="#1f1300">{rects}</g></svg>\n')
print('wrote favicon.svg, favicon.ico, apple-touch-icon.png')
