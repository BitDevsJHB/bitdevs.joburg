#!/usr/bin/env python3
"""Generate _includes/skyline.svg: a dot-matrix Johannesburg-Pretoria skyline.

Joburg on the left, the Union Buildings in Pretoria on the right, and the
Gautrain between them: from Park Station by the Nelson Mandela Bridge,
through the city and over a short viaduct, into a tunnel portal after the
mine dump and out of another at the foot of the Union Buildings. A plane
tows a BitDevs JHB banner across the sky.

Also writes assets/css/_skyline-generated.scss: the step-by-step keyframes
for the train and the plane, derived from the same geometry.

Run from the repo root:  python3 _offline/skyline.py

Every element is a dot on a fixed grid. Classes drive the styling and the
CSS animations in assets/css/_skyline.scss (no inline styles: the CSP
forbids them).
"""
import random

COLS, ROWS = 222, 56         # grid size in dots (top rows are sky for lightning)
GROUND = 4                   # rows below street level, for the Gautrain tunnel
STEP = 6                     # px between dots
R = 1.7                      # dot radius
random.seed(2023)            # deterministic output

# grid[(x, y)] = css class, y = 0 is the ground row (drawn at the bottom)
grid = {}


def put(x, y, cls):
    if 0 <= x < COLS and -GROUND <= y < ROWS:
        grid[(x, y)] = cls


def building(x0, width, height, windows=0.35, fins=False):
    """A block: dim body dots with a scattering of lit windows."""
    for x in range(x0, x0 + width):
        for y in range(height):
            edge = x in (x0, x0 + width - 1) or y == height - 1
            if fins and not edge and (x - x0) % 2 == 0:
                put(x, y, 'sk-fin')
            elif not edge and y > 0 and random.random() < windows:
                twinkle = random.random() < 0.12
                put(x, y, f'sk-win sk-tw{random.randrange(8)}' if twinkle else 'sk-lit')
            else:
                put(x, y, 'sk-body')


def line(x0, y0, x1, y1, cls):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        put(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), cls)


# --- Nelson Mandela Bridge (cable-stayed, two pylons) ---------------------
deck = 5
for x in range(2, 40):
    put(x, deck, 'sk-deck')
for px, ph in ((13, 19), (28, 14)):
    for y in range(deck, ph + 1):
        put(px, y, 'sk-body')
    for dx in (-10, -6, 6, 10):
        line(px, ph - 1, px + dx, deck + 1, 'sk-cable')
for x in range(2, 40, 6):          # deck piers
    for y in range(deck):
        put(x, y, 'sk-body')

# --- low rise filler between landmarks -------------------------------------
for x0, w, h in ((42, 5, 8), (47, 4, 12), (88, 5, 14), (93, 4, 10),
                 (112, 6, 17), (118, 4, 11), (122, 5, 21), (127, 4, 13),
                 (145, 5, 9), (150, 3, 6)):
    building(x0, w, h, windows=0.3)

# --- Ponte City: the hollow cylinder with its lit crown --------------------
building(52, 11, 31, windows=0.45)
for x in range(52, 63):
    for y in (31, 32, 33):
        put(x, y, f'sk-crown sk-ch{(x - 52) % 6}')

# --- Hillbrow Tower: shaft, pod, mast and beacon ---------------------------
hx = 72
for y in range(0, 33):
    put(hx, y, 'sk-body')
    put(hx + 1, y, 'sk-body')
for y in range(25, 30):
    for x in range(hx - 3, hx + 5):
        put(x, y, 'sk-lit' if y in (26, 28) and x not in (hx - 3, hx + 4) else 'sk-body')
for y in range(33, 41):
    put(hx, y, 'sk-mast')
put(hx, 41, 'sk-beacon')

# CBD blocks around Hillbrow
building(62, 6, 15)
building(76, 7, 23, windows=0.4)
building(83, 5, 18)

# --- Carlton Centre: tall slab with vertical fins --------------------------
building(98, 12, 35, fins=True)

# --- Sentech Tower: tapering lattice mast ----------------------------------
sx = 136
for y in range(0, 38):
    half = 2 if y < 10 else 1 if y < 24 else 0
    for x in range(sx - half, sx + half + 1):
        if x in (sx - half, sx + half) or y % 4 == 0:
            put(x, y, 'sk-body')
for y in range(30, 33):
    for x in range(sx - 2, sx + 3):
        put(x, y, 'sk-lit')
put(sx, 38, 'sk-beacon sk-beacon--late')

# --- mine dump: the flat-topped gold tailings heap -------------------------
for y in range(7):
    for x in range(153 + y, 171 - y):
        put(x, y, 'sk-dump')

# --- Pretoria: the Union Buildings on Meintjieskop -------------------------
import math


def hill(x):
    """Height of Meintjieskop at column x (0 outside the hill)."""
    if x < 174:
        return 0
    return max(0, round(7 * math.sin(math.pi * (x - 173) / (COLS - 173))))


for x in range(174, COLS):          # the hill, with terraced gardens
    for y in range(hill(x)):
        put(x, y, 'sk-hill')

ub = 6                               # base of the building


def plinth(x0, x1):
    """Stone terrace from the hillside up to the building, so nothing floats."""
    for x in range(x0, x1 + 1):
        for y in range(min(hill(x), ub), ub):
            put(x, y, 'sk-plinth')


def wing(x0, x1):
    """Long sandstone wing: windows, with a red tiled roof line."""
    for x in range(x0, x1 + 1):
        for y in range(ub, ub + 6):
            if y == ub + 5:
                put(x, y, 'sk-roof')
            elif y in (ub + 1, ub + 3) and x not in (x0, x1) and (x - x0) % 2:
                put(x, y, 'sk-lit')
            else:
                put(x, y, 'sk-sand')


def tower(cx):
    """Square tower topped with a cupola and finial."""
    for y in range(ub, ub + 13):
        for x in (cx - 1, cx, cx + 1):
            put(x, y, 'sk-lit' if x == cx and y % 3 == 1 else 'sk-sand')
    for x in (cx - 1, cx, cx + 1):
        put(x, ub + 13, 'sk-roof')
    put(cx, ub + 14, 'sk-roof')
    put(cx, ub + 15, 'sk-sand')


plinth(183, 215)
wing(183, 192)
wing(206, 215)
tower(194)
tower(204)
for x in range(196, 203):           # the curved colonnade between the towers
    for y in range(ub, ub + 4):
        put(x, y, 'sk-sand' if y == ub + 3 or x % 2 == 0 else 'sk-plinth')

# --- the Gautrain line ----------------------------------------------------
# track(x) is the row the rails sit on (the train rides one row above).
# -1 is street level; below that is underground.
WEST, EAST = 22, 202            # train centre at each terminus
TRAIN_LEN = 12
PORTAL_IN, PORTAL_OUT = 171, 190


def track(x):
    if x <= 131: return -1                       # at grade from Park Station
    if x <= 139: return -1 + (x - 131)           # up onto a viaduct
    if x <= 148: return 7                        # elevated past the Sentech Tower
    if x <= 156: return 7 - (x - 148)            # back down
    if x <= 170: return -1                       # past the mine dump
    if x <= 173: return -1 - (x - 170)           # into the tunnel portal
    if x <= PORTAL_OUT: return -4                # the tunnel
    if x <= PORTAL_OUT + 3: return -4 + (x - PORTAL_OUT)   # out at the Union Buildings
    return -1


for x in range(COLS):                    # street level, the roof of the tunnel
    put(x, -1, 'sk-ground')
for x in range(WEST - TRAIN_LEN // 2, EAST + TRAIN_LEN // 2 + 1):
    t = track(x)
    put(x, t, 'sk-tunnel' if t < -1 else 'sk-rail')
for x in range(135, 154, 4):             # viaduct piers
    for y in range(0, track(x)):
        put(x, y, 'sk-pier')
for px in (PORTAL_IN, PORTAL_OUT + 2):   # tunnel portals: an arch over the mouth
    for y in range(-3, 2):
        put(px - 1, y, 'sk-pier')
        put(px + 1, y, 'sk-pier')
    put(px, 1, 'sk-pier')

# --- Highveld thunderstorm: lightning bolts -------------------------------
# Each bolt is a jagged dot path from the top of the sky down to a target.
# They live outside `grid` so they draw on top and can be animated as groups.
bolts = []


def bolt(target_x, y_end, branch_at=None, seed=0):
    x = target_x
    rnd = random.Random(seed)
    main, fork = [], []
    y = ROWS - 1
    while y >= y_end:
        main.append((x, y))
        if branch_at and y == branch_at:
            fx, fy = x, y
            for _ in range(rnd.randrange(5, 8)):
                fx += rnd.choice((1, 1, 2))
                fy -= 1
                fork.append((fx, fy))
        x += rnd.choice((-1, 0, 1, 1)) if y % 2 else 0
        y -= 1
    # shift the whole bolt so its tip lands exactly on the target column
    dx = target_x - main[-1][0]
    bolts.append([(px + dx, py) for px, py in main + fork])


bolt(72, 42, branch_at=50, seed=7)       # strikes the Hillbrow mast
bolt(104, 35, seed=3)                    # hits the Carlton Centre roof
bolt(160, 30, branch_at=46, seed=11)     # forks into the sky over the dump

# --- the banner plane ------------------------------------------------------
# A 5x7 dot font, just the glyphs we need. '#' is a dot.
FONT = {
    '₿': ['.#.#.', '####.', '#...#', '####.', '#...#', '####.', '.#.#.'],
    'B': ['####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
    'i': ['.#.', '...', '##.', '.#.', '.#.', '.#.', '###'],
    't': ['.#..', '.#..', '####', '.#..', '.#..', '.#.#', '..#.'],
    'D': ['###..', '#..#.', '#...#', '#...#', '#...#', '#..#.', '###..'],
    'e': ['.....', '.....', '.###.', '#...#', '#####', '#....', '.###.'],
    'v': ['.....', '.....', '#...#', '#...#', '#...#', '.#.#.', '..#..'],
    's': ['.....', '.....', '.####', '#....', '.###.', '....#', '####.'],
    'J': ['..###', '...#.', '...#.', '...#.', '...#.', '#..#.', '.##..'],
    'H': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    ' ': ['..', '..', '..', '..', '..', '..', '..'],
}
BANNER_TEXT = '₿ BitDevs JHB'
BANNER_X, BANNER_TOP = 18, 53            # left column and top row (drawn position)

text = []                                # (dx, dy) of text dots, dy down from top
cursor = 0
for ch in BANNER_TEXT:
    glyph = FONT[ch]
    for gy, row in enumerate(glyph):
        for gx, c in enumerate(row):
            if c == '#':
                text.append((cursor + gx, gy))
    cursor += len(glyph[0]) + 1
BANNER_W, BANNER_H = cursor + 3, 9       # 2 dots padding left, 1 right (+gap)
text_dots = {(BANNER_X + 2 + dx, BANNER_TOP - 1 - dy) for dx, dy in text}

# Gold letters on a dark banner with a dotted gold border, like the headline.
banner = []
b_left, b_right = BANNER_X, BANNER_X + BANNER_W - 1
b_bottom, b_top = BANNER_TOP - BANNER_H + 1, BANNER_TOP
for x in range(b_left, b_right + 1):
    for y in range(b_bottom, b_top + 1):
        if (x, y) in text_dots:
            banner.append((x, y, 'sk-banner-text'))
        elif x in (b_left, b_right) or y in (b_bottom, b_top):
            banner.append((x, y, 'sk-banner-edge'))

mid = BANNER_TOP - BANNER_H // 2
tow_x0 = BANNER_X + BANNER_W
for i in range(5):                        # tow rope
    if i % 2 == 0:
        banner.append((tow_x0 + i, mid, 'sk-tow'))
PLANE = ['##...........',                # tail fin
         '###......##..',                # cockpit
         '#############',                # fuselage
         '.############',
         '......###....']                # wing
px0 = tow_x0 + 5
for py, row in enumerate(PLANE):
    for dx, c in enumerate(row):
        if c == '#':
            banner.append((px0 + dx, mid + 2 - py, 'sk-plane'))
for py in (1, 2, 3):                     # spinning propeller at the nose
    banner.append((px0 + len(PLANE[0]), mid + 2 - py, 'sk-plane sk-prop'))
PLANE_SPAN = px0 + len(PLANE[0]) + 1 - BANNER_X     # banner + rope + plane

# --- render ----------------------------------------------------------------
W, H = COLS * STEP, (ROWS + GROUND) * STEP


def cy(y):
    """Row y (0 = city ground level) to an SVG y coordinate."""
    return H - ((y + GROUND) * STEP + STEP / 2)


def cx(x):
    return x * STEP + STEP / 2


# Three stacked SVGs with the same viewBox: the static city, then the plane
# and the train on their own layers. Moving those as whole elements lets the
# browser composite them on the GPU instead of repainting ~3000 dots per step.
SVG_OPEN = (f'viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax meet" '
            'xmlns="http://www.w3.org/2000/svg"')
out = [
    '<div class="Skyline">',
    f'<svg class="Skyline-base" role="img" aria-labelledby="skyline-title" {SVG_OPEN}>',
    '<title id="skyline-title">Johannesburg and Pretoria in dots: the Nelson Mandela Bridge, '
    'Ponte City, the Hillbrow Tower, the Carlton Centre, the Sentech Tower, a mine dump and '
    'the Union Buildings, with the Gautrain running between them and a plane towing a '
    'BitDevs JHB banner</title>',
]

for (x, y), cls in sorted(grid.items(), key=lambda kv: (kv[0][0], kv[0][1])):
    out.append(f'<circle class="{cls}" cx="{cx(x):g}" cy="{cy(y):g}" r="{R}"/>')

# blocks crossing the bridge deck (animated in CSS)
deck_y = cy(deck) - STEP
out.append('<g class="sk-blocks">')
for i in range(3):
    out.append(f'<rect class="sk-block sk-block{i}" x="{2 * STEP}" y="{deck_y - 2:g}" '
               f'width="{STEP - 1}" height="{STEP - 1}" rx="1"/>')
out.append('</g>')

for i, pts in enumerate(bolts):
    out.append(f'<g class="sk-bolt sk-strike{i}">')
    for x, y in pts:
        out.append(f'<circle cx="{cx(x):g}" cy="{cy(y):g}" r="{R + 0.3:g}"/>')
    out.append('</g>')

# The Gautrain, drawn at Park Station beside the bridge. The generated
# keyframes move it one dot at a time along track().
x0 = WEST - TRAIN_LEN // 2
base0 = track(WEST) + 1
out.append('</svg>')

# layer: the banner plane
out.append(f'<svg class="Skyline-layer sk-flyby" aria-hidden="true" {SVG_OPEN}>')
out.append(f'<rect class="sk-banner-bg" x="{BANNER_X * STEP:g}" y="{cy(BANNER_TOP) - STEP / 2:g}" '
           f'width="{BANNER_W * STEP:g}" height="{BANNER_H * STEP:g}"/>')
for x, y, cls in banner:
    out.append(f'<circle class="{cls}" cx="{cx(x):g}" cy="{cy(y):g}" r="{R}"/>')
out.append('</svg>')

# layer: the Gautrain
out.append(f'<svg class="Skyline-layer sk-train" aria-hidden="true" {SVG_OPEN}>')
out.append(f'<rect class="sk-train-bg" x="{x0 * STEP:g}" y="{cy(base0 + 1) - STEP / 2:g}" '
           f'width="{TRAIN_LEN * STEP:g}" height="{2 * STEP:g}"/>')
for i in range(TRAIN_LEN):
    x = x0 + i
    out.append(f'<circle class="sk-train-body" cx="{cx(x):g}" cy="{cy(base0):g}" r="{R}"/>')
    if 0 < i < TRAIN_LEN - 1:
        win = 'sk-train-win' if i % 2 else 'sk-train-body'
        out.append(f'<circle class="{win}" cx="{cx(x):g}" cy="{cy(base0 + 1):g}" r="{R}"/>')
out.append('</svg>')
out.append('</div>')

# --- generated keyframes ----------------------------------------------------
TRAIN_S = 18        # round trip, seconds
DWELL = 0.12        # fraction of the cycle spent at each terminus
cols = list(range(WEST, EAST + 1))


def pct(px, total):
    return f'{100 * px / total:.4f}%'


def frame(c):
    dx = (c - WEST) * STEP
    dy = -(track(c) - track(WEST)) * STEP
    underground = track(c) < -1
    return f'transform: translate({pct(dx, W)}, {pct(dy, H)}); opacity: {0.3 if underground else 1};'


leg = (100 - 4 * DWELL * 100) / 2      # % of the cycle for each direction
d = DWELL * 100
lines = ['// Generated by _offline/skyline.py. Do not edit by hand.',
         '',
         f'$sk-train-duration: {TRAIN_S}s;',
         '',
         '// The Gautrain: Park Station -> viaduct -> tunnel -> Union Buildings, and back.',
         '@keyframes sk-gautrain {',
         f'  0% {{ {frame(WEST)} }}']
n = len(cols) - 1
for i, c in enumerate(cols):                     # outbound
    lines.append(f'  {d + leg * i / n:.3f}% {{ {frame(c)} }}')
for i, c in enumerate(reversed(cols)):           # return
    lines.append(f'  {3 * d + leg + leg * i / n:.3f}% {{ {frame(c)} }}')
lines.append(f'  100% {{ {frame(WEST)} }}')
lines.append('}')

# The plane enters from off the left edge, crosses, and leaves off the right,
# one dot per step; then the sky stays clear until the next pass.
start = -(BANNER_X + PLANE_SPAN) * STEP
end = (COLS - BANNER_X) * STEP
steps = (end - start) // STEP
lines += ['',
          '// The banner plane: one pass, then a clear sky until the next.',
          '@keyframes sk-flyby {',
          f'  0% {{ transform: translateX({pct(start, W)}); animation-timing-function: steps({steps}, end); }}',
          f'  70% {{ transform: translateX({pct(end, W)}); }}',
          f'  100% {{ transform: translateX({pct(end, W)}); }}',
          '}']
with open('assets/css/_skyline-generated.scss', 'w') as f:
    f.write('\n'.join(lines) + '\n')

with open('_includes/skyline.svg', 'w') as f:
    f.write('\n'.join(out) + '\n')
print(f'{len(grid)} dots; train {len(cols)} steps each way; banner {BANNER_W}x{BANNER_H}, flyby {steps} steps')
