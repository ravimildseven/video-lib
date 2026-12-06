"""First Rain: a 12 s film made with the make-the-film method.

Rain finally reaches a seed buried in cracked, sun-baked soil. It drinks, splits, and pushes a shoot up
through the mud that opens two leaves just as the clouds part.

Picture (pycairo) and sound (NumPy) are both driven from the TIMELINE below, so they share one clock.
    python film.py still <t> <out.png> [scale]
    python film.py frames <t1,t2,...> <out.png> [scale]      contact sheet
    python film.py film <out.mp4> [scale]                     picture + sound, 30 fps
"""
import math, subprocess, sys, wave
import cairo
import numpy as np
from scipy import signal

W, H, FPS, DUR = 1080, 1920, 30, 12.0
GROUND = 880.0
SEED = (540.0, 1250.0)

# ---------------- the one clock ----------------
TL = dict(
    first_hit=1.0,      # the first drop lands
    flash=1.95, thunder=2.25,
    rain_on=(1.3, 3.2), rain_off=(7.8, 9.6),
    clouds_in=(0.8, 3.0), clouds_out=(8.8, 10.2),
    front_reach_seed=4.2,
    swell=(4.2, 5.0), split=5.0,
    root=(5.1, 7.6), shoot=(5.8, 8.2), bulge=(7.5, 8.2), breach=8.2,
    rise=(8.2, 9.6), straighten=(8.6, 9.6), unfold=(9.6, 10.8),
    birds=(10.2, 10.65),
    drop_form=(10.8, 11.2), drop_fall=(11.2, 11.45),
)

def ss(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def win(t, a, b): return ss((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def mixc(c1, c2, k): return tuple(lerp(a, b, k) for a, b in zip(c1, c2))

def rain_density(t):
    return win(t, *TL["rain_on"]) * (1 - 0.85 * win(t, 7.8, 9.0)) * (1 - win(t, 9.0, 9.6))
def cloud(t): return win(t, *TL["clouds_in"]) * (1 - win(t, *TL["clouds_out"]))
def clear(t): return win(t, 9.4, 10.6)
def front_y(t):  # how deep the water has soaked: reaches the seed at 4.1 s
    if t < 1.3: return GROUND
    if t < 4.1: return GROUND + (1300 - GROUND) * ss((t - 1.3) / 2.8)
    return 1300 + 220 * ss((t - 4.1) / 4.0)

# camera keys: (time, centre x, centre y, zoom). Wide on the dry world, down to the seed as the water
# arrives, up with the shoot, close on the sprout at the end.
CAM = [(0, 540, 960, 1.0), (3.0, 540, 960, 1.0), (4.5, 548, 1215, 1.8), (6.0, 548, 1190, 1.8),
       (8.2, 552, 960, 1.65), (9.7, 548, 830, 1.6), (12.0, 548, 805, 1.7)]
def camera(t):
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(CAM, CAM[1:]):
        if t <= t1:
            k = ss((t - t0) / (t1 - t0)); return lerp(x0, x1, k), lerp(y0, y1, k), lerp(z0, z1, k)
    return CAM[-1][1:]

# rain drops: one deterministic pool
rng = np.random.default_rng(7)
DROPS = []
for _ in range(1400):
    ts = rng.uniform(1.2, 9.6)
    if rng.uniform() < rain_density(ts + 0.3):
        x0 = rng.uniform(-120, W + 40); y0 = rng.uniform(-260, -40); v = rng.uniform(2300, 2800)
        th = ts + (GROUND - y0) / v
        DROPS.append((ts, x0, y0, v, th, rng.uniform(0.35, 0.8)))
SEEP = [(rng.uniform(80, 1000), rng.uniform(0, 3.0)) for _ in range(46)]
PEBBLES = [(rng.uniform(0, W), rng.uniform(GROUND + 30, H), rng.uniform(6, 22), rng.uniform(0.3, 1.0), rng.uniform(-1, 1)) for _ in range(90)]
CRACKS = []
for cx in (120, 260, 400, 690, 840, 980):
    pts, x, y = [], cx, GROUND
    for k in range(5):
        pts.append((x, y)); x += rng.uniform(-14, 14); y += rng.uniform(20, 34)
    CRACKS.append(pts)
CRUMBS = [(rng.uniform(-260, 260), rng.uniform(-520, -300), rng.uniform(5, 9)) for _ in range(6)]

# ---------------- picture ----------------
def sky(ctx, t):
    c, k = cloud(t), clear(t)
    c = win(t, *TL["clouds_in"])  # once the storm has come, the sky goes on to fresh blue, never back to dry
    top = mixc(mixc(hexc("#E9B872"), hexc("#4F5B6B"), c), hexc("#7DB9E3"), k)
    bot = mixc(mixc(hexc("#F6DDB0"), hexc("#8D97A3"), c), hexc("#DCEFF8"), k)
    g = cairo.LinearGradient(0, 0, 0, GROUND); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g); ctx.rectangle(0, 0, W, GROUND + 2); ctx.fill()
    # sun: harsh at first, hidden by cloud, back and gentle at the end
    sa = max(0.0, 1 - 1.4 * cloud(t))
    if sa > 0.01:
        sx, sy = 820, 300
        glow = cairo.RadialGradient(sx, sy, 40, sx, sy, 330)
        warm = mixc(hexc("#FFE7A8"), hexc("#FFF6D8"), k)
        glow.add_color_stop_rgba(0, *warm, 0.75 * sa); glow.add_color_stop_rgba(1, *warm, 0)
        ctx.set_source(glow); ctx.arc(sx, sy, 330, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*mixc(hexc("#FFF1C2"), hexc("#FFFBEA"), k), sa); ctx.arc(sx, sy, 88, 0, 2 * math.pi); ctx.fill()
        if t < 3:  # heat shimmer rays while dry
            ctx.set_line_width(5); ctx.set_source_rgba(1, 0.93, 0.7, 0.35 * sa)
            for i in range(12):
                a = i * math.pi / 6 + t * 0.4
                r1 = 118 + 10 * math.sin(t * 6 + i)
                ctx.move_to(sx + r1 * math.cos(a), sy + r1 * math.sin(a)); ctx.line_to(sx + (r1 + 40) * math.cos(a), sy + (r1 + 40) * math.sin(a)); ctx.stroke()
    # clouds roll in from both sides
    c = cloud(t)
    if c > 0.01:
        for side, base_y, shade in ((-1, 170, "#5C6675"), (1, 120, "#66717F"), (-1, 300, "#717C8A"), (1, 360, "#56606E")):
            off = (1 - c) * 900 * side + 30 * math.sin(t * 0.4 + base_y)
            cx = (300 if side < 0 else 780) + off + (base_y - 200) * 0.6
            ctx.set_source_rgba(*hexc(shade), min(1, 1.2 * c))
            for dx, dy, r in ((-170, 20, 80), (-80, -30, 110), (30, -10, 120), (140, 15, 90), (-40, 40, 100), (90, 45, 85)):
                ctx.arc(cx + dx, base_y + dy, r, 0, 2 * math.pi); ctx.fill()
    # lightning flash
    f = t - TL["flash"]
    if 0 <= f < 0.35:
        ctx.set_source_rgba(1, 1, 1, 0.55 * math.exp(-f * 12)); ctx.rectangle(0, 0, W, GROUND); ctx.fill()

def surface_y(x, t):
    bump = 0.0
    b = win(t, *TL["bulge"]) * (1 - win(t, 8.2, 8.5))
    bump -= 26 * b * math.exp(-((x - 560) / 60) ** 2)
    return GROUND + 3 * math.sin(x * 0.05) + bump

def soil(ctx, t):
    dry, wet = hexc("#C8915B"), hexc("#6E4529")
    ctx.set_source_rgb(*dry)
    ctx.move_to(0, H); ctx.line_to(0, surface_y(0, t))
    for x in range(0, W + 1, 12): ctx.line_to(x, surface_y(x, t))
    ctx.line_to(W, H); ctx.close_path(); ctx.fill()
    # depth bands
    for i, (y0, a) in enumerate(((1180, 0.06), (1480, 0.08), (1750, 0.1))):
        ctx.set_source_rgba(0.25, 0.12, 0.05, a); ctx.rectangle(0, y0, W, H - y0); ctx.fill()
    # the wet front, soaking down with a ragged edge
    fy = front_y(t)
    if fy > GROUND + 1:
        ctx.set_source_rgba(*wet, 0.92)
        ctx.move_to(0, surface_y(0, t))
        for x in range(0, W + 1, 12): ctx.line_to(x, surface_y(x, t))
        for x in range(W, -1, -12):
            ctx.line_to(x, fy + 16 * math.sin(x * 0.021 + 1.3) + 9 * math.sin(x * 0.067 + t * 0.6))
        ctx.close_path(); ctx.fill()
    # first drop's wet spot
    if t >= TL["first_hit"]:
        k = win(t, TL["first_hit"], TL["first_hit"] + 0.25)
        ctx.save(); ctx.translate(560, GROUND); ctx.scale(1, 0.6)
        ctx.set_source_rgba(*wet, 0.92 * k); ctx.arc(0, 0, 110 * k + 10, 0, math.pi); ctx.fill(); ctx.restore()
    for (px, py, r, sh, rot) in PEBBLES:
        dark = 0.5 if py < fy else 0.0
        ctx.save(); ctx.translate(px, py); ctx.rotate(rot); ctx.scale(1, 0.65)
        ctx.set_source_rgba(*mixc(hexc("#A87346"), hexc("#4E2F1C"), dark), 0.55 * sh); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    # cracks close as the surface soaks
    ca = 1 - win(t, 2.0, 3.6)
    if ca > 0.01:
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for pts in CRACKS:
            ctx.set_source_rgba(*hexc("#7A4A28"), ca)
            ctx.set_line_width(9 * ca + 1)
            ctx.move_to(*pts[0])
            for p in pts[1:]: ctx.line_to(*p)
            ctx.stroke()
    # seepage: water travelling down to the front
    if 1.4 < t < 8.5:
        for (sx, ph) in SEEP:
            y = GROUND + ((t * 140 + ph * 300) % max(10, fy - GROUND))
            if y < fy - 8:
                ctx.set_source_rgba(0.6, 0.78, 0.92, 0.55 * min(1, rain_density(t) + 0.3)); ctx.arc(sx, y, 4.5, 0, 2 * math.pi); ctx.fill()
    # tufts of grass at the edges: dry, then green
    g = win(t, 9.6, 11.0)
    for bx in (70, 160, 960, 1030):
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * 0.28 + 0.05 * math.sin(t * 2 + bx)
            L = (40 + 14 * k % 3 * 8) * (0.7 + 0.5 * g)
            ctx.set_source_rgb(*mixc(hexc("#BFA36A"), hexc("#6FA544"), g)); ctx.set_line_width(6)
            sy = surface_y(bx, t); ctx.move_to(bx, sy); ctx.curve_to(bx, sy - L * 0.5, bx + L * math.cos(a) * 0.6, sy + L * math.sin(a) * 0.8, bx + L * math.cos(a), sy + L * math.sin(a)); ctx.stroke()

def stem_path(t):
    """Points of the stem from the seed to its tip, and the tip direction."""
    bx, by = SEED[0] + 4, SEED[1] - 26
    grow = win(t, *TL["shoot"])
    rise = win(t, *TL["rise"])
    top = lerp(by, GROUND - 8, grow) if t < TL["breach"] else lerp(GROUND - 8, 700, rise)
    s = win(t, *TL["straighten"])
    sway = 6 * math.sin(t * 1.7) * win(t, 9.6, 11)
    pts = []
    n = 24
    for i in range(n + 1):  # vertical part
        y = lerp(by, top, i / n)
        pts.append((bx + 10 * math.sin((y - by) * 0.012) * (1 - s) + sway * (i / n) ** 2, y))
    # the hook: turns right and down by (1-s)*170 deg over a fixed arc length
    hook = (1 - s) * math.radians(170)
    L, m = 70 * min(1, grow * 3), 12
    ang = -math.pi / 2
    x, y = pts[-1]
    for i in range(m):
        ang += hook / m; x += (L / m) * math.cos(ang); y += (L / m) * math.sin(ang); pts.append((x, y))
    return pts, ang

def plant(ctx, t):
    # seed: swells, splits, halves part
    sw = 1 + 0.22 * win(t, *TL["swell"])
    # draw the seed as one ellipse with a split line (simpler to read than two halves)
    ctx.save(); ctx.translate(SEED[0], SEED[1]); ctx.rotate(-0.25); ctx.scale(sw * 1.55, sw)
    g = cairo.RadialGradient(-10, -10, 4, 0, 0, 32)
    g.add_color_stop_rgb(0, *hexc("#B07A44")); g.add_color_stop_rgb(1, *hexc("#7A4B22"))
    ctx.set_source(g); ctx.arc(0, 0, 30, 0, 2 * math.pi); ctx.fill()
    if t >= TL["split"]:
        k = win(t, TL["split"], TL["split"] + 0.4)
        ctx.set_source_rgb(*hexc("#3B220F")); ctx.set_line_width(3.5 / sw)
        ctx.move_to(-26 * k, 0); ctx.curve_to(-8 * k, -6, 8 * k, 6, 26 * k, 0); ctx.stroke()
    ctx.restore()
    # root
    r = win(t, *TL["root"])
    if r > 0:
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        L = 420 * r
        pts = [(SEED[0] - 10 + 14 * math.sin(i * 0.25) * (i / 30), SEED[1] + 20 + L * i / 30) for i in range(31)]
        for i in range(30):
            ctx.set_line_width(lerp(13, 4, i / 30)); ctx.set_source_rgb(*hexc("#F1EADA"))
            ctx.move_to(*pts[i]); ctx.line_to(*pts[i + 1]); ctx.stroke()
        hairs = win(t, 6.8, 8.0)
        ctx.set_line_width(2); ctx.set_source_rgba(*hexc("#F1EADA"), 0.9)
        for i in range(6, 28, 3):
            x, y = pts[i]; s = 1 if i % 2 else -1
            ctx.move_to(x, y); ctx.line_to(x + s * 26 * hairs, y + 10 * hairs); ctx.stroke()
    # shoot
    if t >= TL["shoot"][0]:
        pts, ang = stem_path(t)
        green = win(t, 8.4, 9.8)
        col = mixc(hexc("#EAE3B4"), hexc("#7DB547"), green)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(19); ctx.set_source_rgb(*mixc(col, (0, 0, 0), 0.18))
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.stroke()
        ctx.set_line_width(14); ctx.set_source_rgb(*col)
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.stroke()
        # the two seed leaves at the tip: folded, then open
        u = win(t, *TL["unfold"])
        tx, ty = pts[-1]
        size = 1.0 + 0.5 * u
        lcol = mixc(hexc("#D9DDA0"), hexc("#5FB03A"), max(green, u))
        for sgn in (-1, 1):
            a = ang + sgn * math.radians(10 + 62 * u)
            ctx.save(); ctx.translate(tx, ty); ctx.rotate(a)
            ctx.scale(size, size)
            ctx.move_to(0, 0); ctx.curve_to(18, -sgn * 24, 62, -sgn * 22, 78, 0); ctx.curve_to(60, sgn * 12, 20, sgn * 10, 0, 0)
            ctx.set_source_rgb(*lcol); ctx.fill_preserve()
            ctx.set_source_rgba(0, 0.2, 0, 0.25); ctx.set_line_width(2 / size); ctx.stroke()
            ctx.move_to(6, 0); ctx.line_to(66, -sgn * 2); ctx.set_source_rgba(1, 1, 0.85, 0.5); ctx.set_line_width(2.5 / size); ctx.stroke()
            ctx.restore()
        return pts, ang
    return None, None

def leaf_tip(t):
    pts, ang = stem_path(t)
    u = win(t, *TL["unfold"]); size = 1.0 + 0.5 * u
    a = ang + math.radians(10 + 62 * u)
    return pts[-1][0] + 78 * size * math.cos(a), pts[-1][1] + 78 * size * math.sin(a)

def rain(ctx, t):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (ts, x0, y0, v, th, a) in DROPS:
        if ts <= t <= th:
            y = y0 + v * (t - ts); x = x0 + 0.12 * (y - y0)
            ctx.set_source_rgba(0.85, 0.9, 0.96, a); ctx.set_line_width(3.2)
            ctx.move_to(x, y); ctx.line_to(x + 0.12 * 46, y + 46); ctx.stroke()
        elif th < t < th + 0.2:
            k = (t - th) / 0.2; x = x0 + 0.12 * (GROUND - y0)
            ctx.set_source_rgba(0.88, 0.93, 0.98, a * (1 - k)); ctx.set_line_width(2.5)
            ctx.save(); ctx.translate(x, GROUND); ctx.scale(1, 0.35); ctx.arc(0, 0, 6 + 26 * k, math.pi, 2 * math.pi); ctx.restore(); ctx.stroke()
    # the first drop: visible from frame one, accelerating
    if t < TL["first_hit"]:
        y = 120 + (GROUND - 120 - 30) * (t / TL["first_hit"]) ** 2
        ctx.save(); ctx.translate(560, y); ctx.scale(2.3, 2.3)
        ctx.set_source_rgba(0.82, 0.9, 0.98, 0.95)
        ctx.move_to(0, -26); ctx.curve_to(18, 0, 12, 22, 0, 22); ctx.curve_to(-12, 22, -18, 0, 0, -26); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(-5, 6, 4, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    else:
        k = t - TL["first_hit"]
        if k < 0.55:  # crown splash: droplets thrown up and out, and a ring
            for i in range(11):
                a = math.pi + (i + 0.5) * math.pi / 11
                v = 520 + 140 * ((i * 7) % 3)
                x = 560 + v * 0.55 * k * math.cos(a); yy = GROUND - 4 + v * k * math.sin(a) + 1500 * k * k
                if yy < GROUND + 2:
                    ctx.set_source_rgba(0.88, 0.94, 1.0, 1 - k / 0.55); ctx.arc(x, yy, 9 - 6 * k, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(0.9, 0.95, 1.0, 0.9 * (1 - k / 0.55)); ctx.set_line_width(5)
            ctx.save(); ctx.translate(560, GROUND); ctx.scale(1, 0.3); ctx.arc(0, 0, 20 + 260 * k, math.pi, 2 * math.pi); ctx.restore(); ctx.stroke()

def crumbs(ctx, t):
    k = t - TL["breach"]
    if 0 <= k < 0.9:
        for (vx, vy, r) in CRUMBS:
            x = 560 + vx * k; y = GROUND - 4 + vy * k + 1400 * k * k
            if y < GROUND + 4:
                ctx.set_source_rgb(*hexc("#5E3A22")); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def _drop(ctx, x, y, r):
    ctx.set_source_rgba(0.55, 0.75, 0.95, 0.95); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.25, 0.45, 0.7, 0.8); ctx.set_line_width(2.5); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.28, 0, 2 * math.pi); ctx.fill()

def leaf_drop(ctx, t):
    a, b = TL["drop_form"]; f0, f1 = TL["drop_fall"]
    if a <= t < f0:
        x, y = leaf_tip(t); r = 3 + 10 * win(t, a, f0)
        _drop(ctx, x, y + r, r)
    elif f0 <= t < f1:
        x, y0 = leaf_tip(f0); k = (t - f0) / (f1 - f0)
        y = lerp(y0 + 13, GROUND - 6, k * k)
        _drop(ctx, x, y, 13)
    elif f1 <= t < f1 + 0.35:
        x, _ = leaf_tip(f0); k = (t - f1) / 0.35
        ctx.set_source_rgba(0.85, 0.93, 1.0, 1 - k); ctx.set_line_width(3)
        ctx.save(); ctx.translate(x, GROUND); ctx.scale(1, 0.3); ctx.arc(0, 0, 8 + 40 * k, math.pi, 2 * math.pi); ctx.restore(); ctx.stroke()

def frame(t, scale=1.0):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * scale), int(H * scale))
    ctx = cairo.Context(surf); ctx.scale(scale, scale)
    # camera: a slow push-in, a small kick on the thunder
    cx, cy, z = camera(t)
    kick = 5 * math.exp(-max(0, t - TL["thunder"]) * 8) * math.sin(t * 90) if t > TL["thunder"] else 0
    ctx.translate(W / 2, H / 2 + kick); ctx.scale(z, z); ctx.translate(-cx, -cy)
    sky(ctx, t); rain(ctx, t); soil(ctx, t); plant(ctx, t); crumbs(ctx, t); leaf_drop(ctx, t)
    # soft vignette
    ctx.identity_matrix(); ctx.scale(scale, scale)
    v = cairo.RadialGradient(W / 2, H * 0.48, H * 0.35, W / 2, H * 0.48, H * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0.08, 0.04, 0.02, 0.45)
    ctx.set_source(v); ctx.paint()
    return surf

# ---------------- sound, on the same clock ----------------
SR = 48000
def sound(path):
    n = int(SR * DUR); t = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)
    r = np.random.default_rng(3)
    def add(sig, start, pan=0.0, gain=1.0):
        i = int(start * SR); j = min(n, i + len(sig))
        if j <= i: return
        s = sig[: j - i] * gain
        L[i:j] += s * math.sqrt((1 - pan) / 2); R[i:j] += s * math.sqrt((1 + pan) / 2)
    def bp(x, lo, hi, order=2):
        b, a = signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], "band"); return signal.lfilter(b, a, x)
    def lp(x, f, order=2):
        b, a = signal.butter(order, f / (SR / 2)); return signal.lfilter(b, a, x)
    env = lambda f: np.array([f(x) for x in t[:: SR // 100]]).repeat(SR // 100)[:n]
    # dry heat: wind and cicadas, fading as the clouds come
    dry = 1 - env(lambda x: win(x, 1.0, 3.0))
    wind = lp(r.standard_normal(n), 500) * 0.06 * dry
    cic = np.sin(2 * np.pi * 4800 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 34 * t))) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t)) * 0.018 * dry
    L += wind + cic * 0.7; R += wind * 0.9 + cic
    # first drop: a single plink
    k = np.arange(int(0.25 * SR)) / SR
    plink = np.sin(2 * np.pi * (1400 * k - 1500 * k * k)) * np.exp(-k * 28) * 0.45
    add(plink, TL["first_hit"], 0.05)
    # thunder
    m = int(2.6 * SR); k = np.arange(m) / SR
    th = lp(r.standard_normal(m), 140, 4) * (1 - np.exp(-k * 9)) * np.exp(-k * 1.4) * 2.2
    th += lp(r.standard_normal(m), 900) * np.exp(-k * 7) * 0.25
    add(th, TL["thunder"], -0.2)
    # rain: a hiss that follows the density, plus a tick for every drop that lands
    dens = env(rain_density)
    hiss = bp(r.standard_normal(n), 900, 7000) * 0.07 * dens
    L += hiss; R += bp(r.standard_normal(n), 900, 7000) * 0.07 * dens
    tick_n = int(0.012 * SR); kk = np.arange(tick_n) / SR
    for (ts, x0, y0, v, thit, a) in DROPS:
        tick = r.standard_normal(tick_n) * np.exp(-kk * 500) * 0.05 * a
        add(tick, thit, max(-1, min(1, (x0 / W) * 2 - 1)))
    # seed cracks open
    for i, dt in enumerate((0, 0.05, 0.13, 0.2)):
        c = r.standard_normal(int(0.01 * SR)) * np.exp(-np.arange(int(0.01 * SR)) / SR * 400) * 0.25
        add(bp(c, 1500, 6000), TL["split"] + dt, 0.0)
    # growth: a low creak under the soil
    a0, a1 = TL["root"][0], TL["breach"]
    m = int((a1 - a0) * SR); k = np.arange(m) / SR
    creak = np.sin(2 * np.pi * (70 * k + 6 * np.sin(2 * np.pi * 0.7 * k))) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * k)) * 0.05
    creak *= np.minimum(1, k / 0.5) * np.minimum(1, (a1 - a0 - k) / 0.3)
    add(creak, a0)
    # breach: a soft pop and falling crumbs
    m = int(0.2 * SR); k = np.arange(m) / SR
    add(np.sin(2 * np.pi * (220 * k - 300 * k * k)) * np.exp(-k * 30) * 0.4, TL["breach"])
    for dt in (0.35, 0.45, 0.6, 0.72):
        c = r.standard_normal(int(0.015 * SR)) * np.exp(-np.arange(int(0.015 * SR)) / SR * 300) * 0.08
        add(lp(c, 2500), TL["breach"] + dt, 0.1)
    # the sun returns: a warm swell
    m = int((DUR - 9.3) * SR); k = np.arange(m) / SR
    pad = sum(np.sin(2 * np.pi * f * k) * g for f, g in ((220, 0.5), (277.2, 0.35), (329.6, 0.35), (440, 0.2)))
    pad *= np.minimum(1, k / 1.2) * np.minimum(1, (DUR - 9.3 - k) / 0.8) * 0.06
    add(pad, 9.3)
    # birds
    for i, b0 in enumerate(TL["birds"]):
        m = int(0.16 * SR); k = np.arange(m) / SR
        chirp = np.sin(2 * np.pi * (3200 * k + 9000 * k * k)) * np.sin(np.pi * k / 0.16) * 0.12
        add(chirp, b0, 0.5 if i else -0.4)
    # the last drop off the leaf
    m = int(0.3 * SR); k = np.arange(m) / SR
    add(np.sin(2 * np.pi * (1900 * k - 2000 * k * k)) * np.exp(-k * 26) * 0.35, TL["drop_fall"][1], 0.15)
    # fades, headroom
    fade = np.minimum(1, t / 0.15) * np.minimum(1, (DUR - t) / 0.6)
    L *= fade; R *= fade
    peak = max(np.abs(L).max(), np.abs(R).max()); L *= 0.5 / peak; R *= 0.5 / peak
    st = (np.stack([L, R], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

# ---------------- entry ----------------
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        frame(float(sys.argv[2]), float(sys.argv[4]) if len(sys.argv) > 4 else 0.5).write_to_png(sys.argv[3])
    elif mode == "frames":
        from PIL import Image
        ts = [float(x) for x in sys.argv[2].split(",")]; sc = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
        ims = []
        for tt in ts:
            s = frame(tt, sc); ims.append(Image.frombuffer("RGBA", (s.get_width(), s.get_height()), bytes(s.get_data()), "raw", "BGRA", s.get_stride(), 1))
        sheet = Image.new("RGB", (sum(i.width for i in ims) + 6 * (len(ims) - 1), ims[0].height), "white")
        x = 0
        for im in ims: sheet.paste(im.convert("RGB"), (x, 0)); x += im.width + 6
        sheet.save(sys.argv[3])
    elif mode == "film":
        out = sys.argv[2]; sc = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
        wav = out.rsplit(".", 1)[0] + ".wav"; sound(wav)
        w, h = int(W * sc), int(H * sc)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                              "-i", wav, "-map", "0:v", "-map", "1:a", "-vf", "noise=alls=5:allf=t,format=yuv420p",
                              "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                              "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            s = frame(i / FPS, sc); p.stdin.write(bytes(s.get_data()))
        p.stdin.close(); p.wait()
        print("wrote", out)
