#!/usr/bin/env python3
"""Generate _includes/skyline.svg: a dot-matrix Johannesburg-Pretoria skyline.

Joburg on the left, the Union Buildings in Pretoria on the right, and the
Gautrain between them, all at street level: from Park Station by the Nelson
Mandela Bridge, through the city, into a blue portal after the Sentech Tower
and out of an orange one in Pretoria, past the Lukasrand Tower and the
Voortrekker Monument to the Union Buildings. The track spans the full width.

Also writes assets/css/_skyline-generated.scss: the step-by-step keyframes
for the train, derived from the same geometry.

Run from the repo root:  python3 _offline/skyline.py

Every element is a dot on a fixed grid. Classes drive the styling and the
CSS animations in assets/css/_skyline.scss (no inline styles: the CSP
forbids them).
"""
import random

COLS, ROWS = 222, 56         # grid size in dots (top rows are sky for lightning)
GROUND = 1                   # one row below the city for the Gautrain rail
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
                 (112, 6, 17), (118, 4, 11), (122, 5, 21), (127, 4, 13)):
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

# --- Pretoria ---------------------------------------------------------------
import math

# Lukasrand Tower: a braced shaft of three concrete columns, a boxy head with
# the observation deck, and an antenna on top.
lx = 163
for y in range(0, 22):
    put(lx - 1, y, 'sk-body')
    put(lx + 1, y, 'sk-body')
    if y % 3 == 0:
        put(lx, y, 'sk-body')
for y in range(22, 27):
    for x in range(lx - 2, lx + 3):
        put(x, y, 'sk-lit' if y in (23, 25) and x != lx else 'sk-body')
for x in (lx - 1, lx, lx + 1):
    put(x, 27, 'sk-body')
for y in range(28, 32):
    put(lx, y, 'sk-mast')
put(lx, 32, 'sk-beacon')


def hill(x):
    """Height of Meintjieskop at column x (0 outside the hill)."""
    if x < 181:
        return 0
    return max(0, round(7 * math.sin(math.pi * (x - 180) / (COLS - 180))))


# Voortrekker Monument hill: separate from Meintjieskop and a little higher,
# with a flat top for the monument and its laager wall.
vm, vtop = 174, 9


def vhill(x):
    d = abs(x - vm)
    return 0 if d > 8 else vtop if d <= 5 else vtop - (d - 5) * 2


for x in range(vm - 8, COLS):
    for y in range(max(hill(x), vhill(x))):
        put(x, y, 'sk-hill')

# The monument: a square granite block, about as tall as it is wide, with a
# tall arched window on its face, a statue of a Voortrekker leader at each
# outer corner, and a low stepped dome on top. Around it, the laager wall of
# 64 granite ox-wagons.
for x in range(vm - 6, vm + 7):
    put(x, vtop, 'sk-granite' if (x - vm) % 2 == 0 else 'sk-granite-dark')
for y in range(vtop + 1, vtop + 9):
    for x in range(vm - 4, vm + 5):
        arch = (abs(x - vm) <= 1 and vtop + 2 <= y <= vtop + 6) or (x == vm and y == vtop + 7)
        put(x, y, 'sk-granite-dark' if arch else 'sk-granite')
for x in (vm - 5, vm + 5):                     # corner statues
    put(x, vtop + 1, 'sk-granite')
    put(x, vtop + 2, 'sk-granite')
for x in range(vm - 3, vm + 4):                # stepped dome
    put(x, vtop + 9, 'sk-granite')
for x in range(vm - 1, vm + 2):
    put(x, vtop + 10, 'sk-granite')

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


# Jacarandas: Pretoria is the Jacaranda City. Each tree is a trunk and a
# round purple canopy, standing on the hillside where there is one.
def jacaranda(x0, r, seed, base=None):
    rnd = random.Random(seed)
    base = hill(x0) if base is None else base
    trunk = 2 if r < 3 else 3
    for y in range(base, base + trunk):
        put(x0, y, 'sk-trunk')
    cy0 = base + trunk + r - 1
    for x in range(x0 - r - 1, x0 + r + 2):
        for y in range(cy0 - r, cy0 + r + 1):
            if (x - x0) ** 2 / (r + 1.2) ** 2 + (y - cy0) ** 2 / (r + 0.3) ** 2 <= 1:
                put(x, y, 'sk-jac-bloom' if rnd.random() < 0.3 else 'sk-jac')



plinth(183, 215)
wing(183, 192)
wing(206, 215)
tower(194)
tower(204)
for x in range(196, 203):           # the curved colonnade between the towers
    for y in range(ub, ub + 4):
        put(x, y, 'sk-sand' if y == ub + 3 or x % 2 == 0 else 'sk-plinth')

# Jacarandas, drawn last so they stand in front of the hills: at the foot of
# the monument hill, in the Union Buildings' terraced gardens (small, below
# the building), and at the right edge.
jacaranda(168, 2, 1, base=0)
jacaranda(179, 2, 2, base=0)
for n, x in enumerate((186, 192, 200, 208, 213)):
    jacaranda(x, 1, 10 + n, base=2)
jacaranda(219, 2, 4)

# --- the Gautrain line ----------------------------------------------------
# One level all the way: the rails sit on row -1 and the train rides on rows
# 0-1, in front of the city. Between the portals it is inside the tunnel.
CARS, CAR_LEN = 4, 6             # a four-car Gautrain set
TRAIN_LEN = CARS * CAR_LEN + CARS - 1   # one-dot coupler gaps
# train centre at each terminus: the ends of the train touch the edges
WEST, EAST = TRAIN_LEN // 2, COLS - 1 - TRAIN_LEN // 2
# Two-column gaps: Sentech Tower | blue portal ... orange portal | Lukasrand.
PORTAL_IN, PORTAL_OUT = 143, 156


GAP = PORTAL_OUT - PORTAL_IN    # columns the tunnel skips


def in_tunnel(x):
    return PORTAL_IN <= x <= PORTAL_OUT


for x in range(COLS):
    put(x, -1, 'sk-ground')
for x in range(COLS):
    if not in_tunnel(x):            # no track shows between the portals
        put(x, -1, 'sk-rail')
PORTALS = ((PORTAL_IN, 'in'), (PORTAL_OUT, 'out'))   # blue in, orange out


def arch(px):
    """Dots of a 3-wide arch over the line: (rim, mouth)."""
    rim = [(px - 1, y) for y in range(3)] + [(px + 1, y) for y in range(3)] + \
          [(x, 3) for x in (px - 1, px, px + 1)]
    return rim, [(px, y) for y in range(3)]


def halo(px):
    """A ring of dots one step outside the arch."""
    return [(px - 2, y) for y in range(4)] + [(px + 2, y) for y in range(4)] + \
           [(x, 4) for x in (px - 1, px, px + 1)]


for px, side in PORTALS:                # the arch over the line
    rim, mouth = arch(px)
    for x, y in rim:
        put(x, y, f'sk-portal-{side}')
    for x, y in mouth:
        put(x, y, 'sk-portal-mouth')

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
bolt(163, 33, branch_at=46, seed=11)     # strikes the Lukasrand antenna

# --- render ----------------------------------------------------------------
W, H = COLS * STEP, (ROWS + GROUND) * STEP


def cy(y):
    """Row y (0 = city ground level) to an SVG y coordinate."""
    return H - ((y + GROUND) * STEP + STEP / 2)


def cx(x):
    return x * STEP + STEP / 2


# Two stacked SVGs with the same viewBox: the static city, then the train on
# its own layer. Moving that as a whole element lets the browser composite it
# on the GPU instead of repainting ~3000 dots per step.
SVG_OPEN = (f'viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax meet" '
            'xmlns="http://www.w3.org/2000/svg"')
out = [
    '<div class="Skyline">',
    f'<svg class="Skyline-base" role="img" aria-labelledby="skyline-title" {SVG_OPEN}>',
    '<title id="skyline-title">Johannesburg and Pretoria in dots: the Nelson Mandela Bridge, '
    'Ponte City, the Hillbrow Tower, the Carlton Centre, the Sentech Tower, the Lukasrand Tower, '
    'the Voortrekker Monument, the Union Buildings and a jacaranda, with the Gautrain running between them</title>',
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

# The Gautrain. The tunnel has no visible length: the train is drawn twice,
# the east copy GAP columns further along, and each copy is clipped to its own
# side of the tunnel. Both move together, so the moment a dot vanishes into
# the west portal, its twin appears out of the east portal. The clips sit on
# static wrappers; the trains inside them are composited layers.
x0 = WEST - TRAIN_LEN // 2
out.append('</svg>')

# Portal glow: two composited layers per portal (the halo and the mouth),
# pulsing out of step. Only their opacity animates, so the browser never
# repaints the city for it. They sit under the train, which passes in front.
for px, side in PORTALS:
    rim, mouth = arch(px)
    for part, pts in (('halo', halo(px)), ('core', mouth + rim)):
        out.append(f'<svg class="Skyline-layer sk-glow sk-glow-{part} sk-glow-{side}" '
                   f'aria-hidden="true" {SVG_OPEN}>')
        for x, y in pts:
            out.append(f'<circle cx="{cx(x):g}" cy="{cy(y):g}" r="{R + (0.4 if part == "halo" else 0.2):g}"/>')
        out.append('</svg>')


def train_svg(offset, extra_cls):
    o = [f'<svg class="Skyline-layer sk-train {extra_cls}" aria-hidden="true" {SVG_OPEN}>']
    for car in range(CARS):
        start = x0 + offset + car * (CAR_LEN + 1)
        o.append(f'<rect class="sk-train-bg" x="{start * STEP:g}" y="{cy(1) - STEP / 2:g}" '
                 f'width="{CAR_LEN * STEP:g}" height="{2 * STEP:g}"/>')
        for i in range(CAR_LEN):
            x = start + i
            o.append(f'<circle class="sk-train-body" cx="{cx(x):g}" cy="{cy(0):g}" r="{R}"/>')
            # the end cars get a sloped cab nose: no top dot at the very end
            nose = (car == 0 and i == 0) or (car == CARS - 1 and i == CAR_LEN - 1)
            if not nose:
                win = 'sk-train-win' if 0 < i < CAR_LEN - 1 and i % 2 else 'sk-train-body'
                o.append(f'<circle class="{win}" cx="{cx(x):g}" cy="{cy(1):g}" r="{R}"/>')
        if car < CARS - 1:                      # coupler between cars
            x = start + CAR_LEN
            o.append(f'<circle class="sk-train-coupler" cx="{cx(x):g}" cy="{cy(0):g}" r="{R * 0.6:g}"/>')
    o.append('</svg>')
    return o


out.append('<div class="Skyline-clip sk-clip-west">')
out += train_svg(0, 'sk-train--west')
out.append('</div>')
out.append('<div class="Skyline-clip sk-clip-east">')
out += train_svg(GAP, 'sk-train--east')
out.append('</div>')
out.append('</div>')

# --- generated styles -------------------------------------------------------
TRAIN_S = 18        # round trip, seconds
DWELL = 0.12        # fraction of the cycle spent at each terminus


def pct(px, total):
    return f'{100 * px / total:.4f}%'


# The cut is at each portal's mouth: a dot vanishes into the west mouth on the
# same step its twin appears in the east mouth, so the train is always whole.
west_edge = PORTAL_IN * STEP                        # px
east_edge = PORTAL_OUT * STEP
travel_cols = (EAST - GAP) - WEST                    # tunnel skipped
travel = travel_cols * STEP
d = DWELL * 100
leg = (100 - 4 * d) / 2

lines = ['// Generated by _offline/skyline.py. Do not edit by hand.',
         '',
         f'$sk-train-duration: {TRAIN_S}s;',
         '',
         '// Each train copy is only visible on its own side of the tunnel.',
         f'.Skyline .sk-clip-west {{ clip-path: inset(0 {pct(W - west_edge, W)} 0 0); }}',
         f'.Skyline .sk-clip-east {{ clip-path: inset(0 0 0 {pct(east_edge, W)}); }}',
         '',
         '// Park Station -> portal ... portal -> Union Buildings, and back, one dot per step.',
         '@keyframes sk-gautrain {',
         f'  0% {{ transform: translateX(0); animation-timing-function: steps(1, end); }}',
         f'  {d:.3f}% {{ transform: translateX(0); animation-timing-function: steps({travel_cols}, end); }}',
         f'  {d + leg:.3f}% {{ transform: translateX({pct(travel, W)}); animation-timing-function: steps(1, end); }}',
         f'  {3 * d + leg:.3f}% {{ transform: translateX({pct(travel, W)}); animation-timing-function: steps({travel_cols}, end); }}',
         f'  {3 * d + 2 * leg:.3f}% {{ transform: translateX(0); }}',
         '  100% { transform: translateX(0); }',
         '}']

# Electrical arcing between the portals while the train is passing through.
# A few fixed zigzags, blue and orange, each on its own composited layer;
# their opacity flickers on and off only in the pass windows.
x_lo, x_hi = PORTAL_IN + 2, PORTAL_OUT - 2     # between the portal mouths
rnd = random.Random(521)


def zigzag(seed):
    r = random.Random(seed)
    y, pts = r.randint(1, 3), []
    for x in range(x_lo, x_hi + 1):
        ny = min(4, max(0, y + r.choice((-2, -1, -1, 0, 1, 1, 2))))
        for yy in range(min(y, ny), max(y, ny) + 1):   # keep the arc joined up
            pts.append((x, yy))
        y = ny
    return pts


ARCS = [('in' if i % 2 == 0 else 'out', zigzag(100 + i)) for i in range(6)]
arc_svg = []
for i, (side, pts) in enumerate(ARCS):
    arc_svg.append(f'<svg class="Skyline-layer sk-arc sk-arc{i} sk-arc-{side}" '
                   f'aria-hidden="true" {SVG_OPEN}>')
    for x, y in dict.fromkeys(pts):
        arc_svg.append(f'<circle cx="{cx(x):g}" cy="{cy(y):g}" r="{R:g}"/>')
    arc_svg.append('</svg>')
out[-1:-1] = arc_svg                            # inside the .Skyline wrapper

# Steps k (train offset in columns) during which the train straddles the cut,
# padded so the arcing starts just before and lingers just after.
PAD = 4
k_lo = PORTAL_IN - x0 - TRAIN_LEN + 1 - PAD
k_hi = PORTAL_IN - x0 - 1 + PAD
n = travel_cols
windows = [(d + leg * k_lo / n, d + leg * (k_hi + 1) / n),                       # out
           (3 * d + leg + leg * (n - k_hi) / n, 3 * d + leg + leg * (n - k_lo + 1) / n)]  # back
FLICK = 0.3                                     # % of the cycle per flicker (54ms)
frames = []                                     # (pct, [on/off per arc])
for a, b in windows:
    t = a
    while t < b:
        on = [rnd.random() < 0.45 for _ in ARCS]
        if not any(on):
            on[rnd.randrange(len(ARCS))] = True
        frames.append((t, on))
        t += FLICK
    frames.append((b, [False] * len(ARCS)))

lines += ['', '// Arcing between the portals while the train passes through.']
for i in range(len(ARCS)):
    lines.append(f'.Skyline .sk-arc{i} {{ animation: sk-arc{i} $sk-train-duration step-end infinite; }}')
    lines.append(f'@keyframes sk-arc{i} {{')
    lines.append('  0% { opacity: 0; }')
    for t, on in frames:
        lines.append(f'  {t:.3f}% {{ opacity: {1 if on[i] else 0}; }}')
    lines.append('}')

with open('assets/css/_skyline-generated.scss', 'w') as f:
    f.write('\n'.join(lines) + '\n')

with open('_includes/skyline.svg', 'w') as f:
    f.write('\n'.join(out) + '\n')
print(f'{len(grid)} dots; train {travel_cols} steps each way (tunnel of {GAP} skipped)')
