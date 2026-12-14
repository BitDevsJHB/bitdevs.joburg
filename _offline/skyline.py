#!/usr/bin/env python3
"""Generate _includes/skyline.svg: a dot-matrix Johannesburg-Pretoria skyline.

Joburg on the left, the Union Buildings in Pretoria on the right, and the
Gautrain between them: underground from Park Station through the Joburg
tunnel, out at a portal, up onto a viaduct (like the long one through
Centurion) and down to ground level in Pretoria.

Also writes assets/css/_gautrain.scss, the train's animation path.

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
for x in range(174, COLS):          # the hill, with terraced gardens
    h = round(7 * math.sin(math.pi * (x - 173) / (COLS - 173)))
    for y in range(h):
        put(x, y, 'sk-hill')

ub = 6                               # base of the building, on the hilltop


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


wing(183, 192)
wing(206, 215)
tower(194)
tower(204)
for x in range(196, 203):           # the curved colonnade between the towers
    for y in range(ub, ub + 4):
        put(x, y, 'sk-sand' if y == ub + 3 or x % 2 == 0 else 'sk-hill')

# --- the Gautrain line ----------------------------------------------------
# track(x) is the row the rails sit on (the train rides one row above).
# -1 is street level; below that is underground.
PARK, PRETORIA = 96, 190        # train centre at each terminus


def track(x):
    if x <= 129: return -4                       # tunnel under the Joburg CBD
    if x <= 135: return -4 + (x - 129) // 2      # portal ramp up to the surface
    if x <= 140: return -1                       # at grade
    if x <= 148: return -1 + (x - 140)           # climbing onto the viaduct
    if x <= 177: return 7                        # the viaduct
    if x <= 185: return 7 - (x - 177)            # down again
    return -1                                    # Pretoria, at grade


for x in range(COLS):                    # street level, the roof of the tunnel
    put(x, -1, 'sk-ground')
for x in range(PARK - 8, PRETORIA + 8):
    t = track(x)
    put(x, t, 'sk-tunnel' if t < -1 else 'sk-rail')
for x in range(150, 178, 5):            # viaduct piers
    for y in range(0, track(x)):
        put(x, y, 'sk-pier')
for y in (-3, -2):                       # the tunnel portal
    put(130, y, 'sk-pier')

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

# --- render ----------------------------------------------------------------
W, H = COLS * STEP, (ROWS + GROUND) * STEP


def cy(y):
    """Row y (0 = city ground level) to an SVG y coordinate."""
    return H - ((y + GROUND) * STEP + STEP / 2)


def cx(x):
    return x * STEP + STEP / 2


out = [
    f'<svg class="Skyline" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax meet" '
    'role="img" aria-labelledby="skyline-title" xmlns="http://www.w3.org/2000/svg">',
    '<title id="skyline-title">Johannesburg and Pretoria in dots: the Nelson Mandela Bridge, '
    'Ponte City, the Hillbrow Tower, the Carlton Centre, the Sentech Tower, a mine dump and '
    'the Union Buildings, with the Gautrain running between them</title>',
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

# The Gautrain: a gold train drawn at Park Station. The generated keyframes
# move it one dot at a time along track(), centre column by centre column.
TRAIN_LEN = 12
x0 = PARK - TRAIN_LEN // 2
base0 = track(PARK) + 1
out.append('<g class="sk-train">')
out.append(f'<rect class="sk-train-bg" x="{x0 * STEP:g}" y="{cy(base0 + 1) - STEP / 2:g}" '
           f'width="{TRAIN_LEN * STEP:g}" height="{2 * STEP:g}"/>')
for i in range(TRAIN_LEN):
    x = x0 + i
    out.append(f'<circle class="sk-train-body" cx="{cx(x):g}" cy="{cy(base0):g}" r="{R}"/>')
    if 0 < i < TRAIN_LEN - 1:
        win = 'sk-train-win' if i % 2 else 'sk-train-body'
        out.append(f'<circle class="{win}" cx="{cx(x):g}" cy="{cy(base0 + 1):g}" r="{R}"/>')
out.append('</g>')
out.append('</svg>')

# --- train keyframes --------------------------------------------------------
# 0-10% dwell at Park, 10-45% to Pretoria, 45-55% dwell, 55-90% back, 90-100% dwell.
cols = list(range(PARK, PRETORIA + 1))


def frame(c):
    dx = (c - PARK) * STEP
    dy = -(track(c) - track(PARK)) * STEP
    underground = track(c) < -1
    return f'transform: translate({dx}px, {dy}px); opacity: {0.35 if underground else 1};'


lines = ['// Generated by _offline/skyline.py. Do not edit by hand.',
         '// The Gautrain: Park Station (underground) -> portal -> viaduct -> Pretoria.',
         '@keyframes sk-gautrain {']
n = len(cols) - 1
for i, c in enumerate(cols):                     # outbound
    lines.append(f'  {10 + 35 * i / n:.3f}% {{ {frame(c)} }}')
for i, c in enumerate(reversed(cols)):           # return
    lines.append(f'  {55 + 35 * i / n:.3f}% {{ {frame(c)} }}')
lines.append(f'  0% {{ {frame(PARK)} }}')
lines.append(f'  100% {{ {frame(PARK)} }}')
lines.append('}')
with open('assets/css/_gautrain.scss', 'w') as f:
    f.write('\n'.join(lines) + '\n')
print(f'train path: {len(cols)} steps each way')

with open('_includes/skyline.svg', 'w') as f:
    f.write('\n'.join(out) + '\n')
print(f'{len(grid)} dots')
