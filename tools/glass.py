#!/usr/bin/env python3
"""Local (no-credit) "लिखा हुआ सच" scene renderer — procedural surfaces drawn in code, text written ON them.
Made 31 Dec 2026 when ElevenLabs credits ran out (reset 4 Jan). Modes:
  fog  — night city bokeh behind a fogged window; the lines are wiped into the fog by a finger (clear glass shows through),
         drips run from the letters, a few rain drops slide down.  palette = list of bokeh colours, sky = [top, bottom].
  neon — dark brick wall at night; the lines are neon tubes that flicker on row by row and light the bricks.
  chalk — classroom chalkboard in window light (1 Jan).  sand — wet sand at golden hour, written with a stick (2 Jan).
Usage: python3 tools/glass.py <id> [<id>...]   (items in tools/glass_items.json; rows from samples/ov/local/<id>_r1.png ...)
Output: reels/<id>.mp4 (8 s, 1080x1920, 30 fps, -14 LUFS), covers/<id>.jpg"""
import json, os, sys, subprocess, tempfile, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, maximum_filter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W, H, FPS = 1080, 1920, 30

def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255

def load_rows(it):
    d = os.path.join(ROOT, "samples", "ov", "local")
    rows = [np.asarray(Image.open(f"{d}/{it['id']}_r{i}.png").convert("RGBA"))[..., 3].astype(np.float32) / 255 for i in range(1, 5)]
    sig = np.asarray(Image.open(f"{d}/{it['id']}_sig.png").convert("RGBA"))[..., 3].astype(np.float32) / 255
    return rows, sig

def resize_a(a, s):
    h, w = a.shape
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)).astype(np.float32) / 255

def layout(it, rows, sig):
    """Place rows on a full-frame canvas. Returns list of (full-frame mask, x0, x1) for r1..r4 + sig."""
    s = it.get("maxw", 780) / max(r.shape[1] for r in rows)
    cx, y = it.get("cx", 540), it.get("y0", 470)
    out = []
    for i, r in enumerate(rows):
        a = resize_a(r, s); h, w = a.shape
        x = int(cx - w / 2 + it.get("jitter", [0, 18, -10, 14])[i])
        m = np.zeros((H, W), np.float32); m[y:y+h, x:x+w] = a
        out.append((m, x, x + w)); y += int(h * 0.86) + (int(h * 0.30) if i == 1 else 0)
    a = resize_a(sig, it.get("sigw", 330) / sig.shape[1]); h, w = a.shape
    x = int(cx + it.get("maxw", 780) / 2 - w); y += int(h * 0.15)
    m = np.zeros((H, W), np.float32); m[y:y+h, x:x+w] = a
    out.append((m, x, x + w))
    return out

# reveal times (s): line 1 already there; line 2 written on; then the signature
def wipe_p(t, a, b): return float(np.clip((t - a) / (b - a), 0, 1))
TIMES = [None, None, (0.45, 1.45), (1.50, 2.70), (3.05, 3.90)]

def colmask(x0, x1, p, soft=28):
    xs = np.arange(W, dtype=np.float32); edge = x0 + (x1 - x0 + soft) * p
    return np.clip((edge - xs) / soft, 0, 1)[None, :]

def disc_layer(rng, n, palette, rmin, rmax, w, h, gain):
    L = np.zeros((h, w, 3), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(n):
        r = rng.uniform(rmin, rmax); x = rng.uniform(0, w); y = rng.uniform(0, h) ** 1.0
        c = hexc(palette[rng.integers(len(palette))]) * rng.uniform(0.35, 1.0) * gain
        x0, x1, y0, y1 = int(max(0, x - r - 2)), int(min(w, x + r + 2)), int(max(0, y - r - 2)), int(min(h, y + r + 2))
        if x1 <= x0 or y1 <= y0: continue
        d = np.sqrt((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2) / r
        a = np.clip((1 - d) * r / 2.2, 0, 1) * (0.75 + 0.25 * np.clip(d, 0, 1) ** 4)   # soft disc, brighter rim
        L[y0:y1, x0:x1] += a[..., None] * c * 0.55
    return L

def render_fog(it, rows, sig, rng):
    pal, sky = it["palette"], it["sky"]
    PAD = 120; w, h = W + 2 * PAD, H + 2 * PAD
    g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    base = hexc(sky[0]) * (1 - g) + hexc(sky[1]) * g
    base = np.broadcast_to(base, (h, w, 3)).copy()
    far = disc_layer(rng, it.get("n_far", 110), pal, 10, 38, w, h, 1.0)
    near = disc_layer(rng, it.get("n_near", 28), pal, 50, 130, w, h, 0.8)
    if it.get("fireworks"):
        for _ in range(3):
            cx, cy = rng.uniform(150, w - 150), rng.uniform(200, 700)
            c = it["fireworks"][rng.integers(len(it["fireworks"]))]
            for k in range(36):
                ang = rng.uniform(0, 2 * np.pi); rr = rng.uniform(40, 190)
                x, y = cx + rr * np.cos(ang), cy + rr * np.sin(ang)
                yy, xx = np.ogrid[int(y)-22:int(y)+22, int(x)-22:int(x)+22]
                if int(y) - 22 < 0 or int(x) - 22 < 0 or int(y) + 22 > h or int(x) + 22 > w: continue
                d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / rng.uniform(8, 18)
                far[int(y)-22:int(y)+22, int(x)-22:int(x)+22] += np.clip(1 - d, 0, 1)[..., None] * hexc(c) * 0.9
    sharp_far = gaussian_filter(far, (2.2, 2.2, 0)); sharp_near = gaussian_filter(near, (1.5, 1.5, 0))
    blur_far = gaussian_filter(base + far, (26, 26, 0)); blur_near = gaussian_filter(near, (30, 30, 0))
    fogc = hexc(it.get("fog", "#9aa7b4"))
    tex = gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 1.6) * 0.06 + \
          gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 40) * 0.9
    # condensation beads on the fog
    beads = np.zeros((H, W), np.float32)
    idx = rng.integers(0, H * W, 26000); beads.flat[idx] = rng.uniform(0.3, 1, idx.size)
    beads = gaussian_filter(beads, 0.9) * 2.2
    # finger mask (wider than the pen stroke) + drips under some letters
    fingers = []
    for (m, x0, x1) in rows_l(rows, sig, it):
        f = gaussian_filter(maximum_filter(m, 3), 1.4)
        f = np.clip(f * 1.6, 0, 1)
        ys, xs = np.nonzero(m > 0.6)
        if len(xs):
            for _ in range(it.get("drips", 2)):
                j = rng.integers(len(xs)); x = xs[j]; col = ys[xs == x]; yb = col.max()
                L = int(rng.uniform(25, 110)); f[yb:yb+L, max(0, x-2):x+3] = np.maximum(f[yb:yb+L, max(0, x-2):x+3], np.linspace(0.9, 0.2, min(L, H - yb))[:, None])
                f[yb+L-4:yb+L+3, max(0, x-4):x+5] = np.maximum(f[yb+L-4:yb+L+3, max(0, x-4):x+5], 0.8)
        fingers.append((np.clip(gaussian_filter(f, 1.0), 0, 1), x0, x1))
    drops = [(rng.uniform(60, W - 60), rng.uniform(-200, H * 0.7), rng.uniform(40, 140), rng.uniform(5, 9)) for _ in range(4)]
    yy = np.arange(H, dtype=np.float32)[:, None]; xxr = np.arange(W, dtype=np.float32)[None, :]
    vign = 1 - 0.55 * np.clip(((xxr - 540) / 620) ** 2 + ((yy - 900) / 1150) ** 2, 0, 1) ** 1.3

    def frame(t):
        ox, oy = int(PAD + 14 * np.sin(t * 0.35)), int(PAD - 12 * (t - 4))
        on, oy2 = int(PAD + 30 * np.sin(t * 0.5 + 1)), int(PAD - 24 * (t - 4))
        B = base[oy:oy+H, ox:ox+W] * 1.15 + (sharp_far[oy:oy+H, ox:ox+W] + sharp_near[oy2:oy2+H, on:on+W]) * it.get("clear_gain", 1.7)
        Bb = blur_far[oy:oy+H, ox:ox+W] + blur_near[oy2:oy2+H, on:on+W]
        fog = Bb * 0.75 + fogc * (it.get("fog_lift", 0.33) + tex[..., None]) + beads[..., None] * 0.10
        M = np.zeros((H, W), np.float32)
        for k, (f, x0, x1) in enumerate(fingers):
            p = 1.0 if TIMES[k] is None else wipe_p(t, *TIMES[k])
            if p > 0: M = np.maximum(M, f * (colmask(x0, x1, p) if p < 1 else 1))
        for (x, y0, v, r) in drops:
            y = y0 + v * t
            if y < 0 or y > H: continue
            a, b = int(max(0, y0)), int(y)
            if b > a: M[a:b, int(x) - 2:int(x) + 3] = np.maximum(M[a:b, int(x) - 1:int(x) + 2][:, :M[a:b, int(x) - 2:int(x) + 3].shape[1]] if False else M[a:b, int(x) - 2:int(x) + 3], 0.28)
            Y, X = np.ogrid[int(y)-12:int(y)+12, int(x)-12:int(x)+12]
            if int(y) - 12 >= 0 and int(y) + 12 <= H:
                M[int(y)-12:int(y)+12, int(x)-12:int(x)+12] = np.maximum(M[int(y)-12:int(y)+12, int(x)-12:int(x)+12], np.clip(1.4 - np.sqrt((X - x) ** 2 + (Y - y) ** 2) / r, 0, 1))
        rim = np.clip(gaussian_filter(M, 5) - M, 0, 1) * 0.55
        out = fog * (1 - M[..., None]) + np.minimum(B * 0.5, 0.30) * M[..., None] + rim[..., None] * fogc * 0.9
        return out * vign[..., None]
    return frame

def rows_l(rows, sig, it):
    return layout(it, rows, sig)

def render_neon(it, rows, sig, rng):
    # brick wall albedo
    bw, bh, mort = 150, 54, 9
    alb = np.zeros((H, W, 3), np.float32); mm = np.ones((H, W), np.float32)
    bc, mc = hexc(it.get("brick", "#5a2a26")), hexc(it.get("mortar", "#2a2624"))
    for r in range(H // bh + 1):
        off = (bw // 2) * (r % 2)
        for c in range(-1, W // bw + 2):
            x0, y0 = c * bw + off, r * bh
            xa, xb, ya, yb = max(0, x0 + mort // 2), min(W, x0 + bw - mort // 2), max(0, y0 + mort // 2), min(H, y0 + bh - mort // 2)
            if xb <= xa or yb <= ya: continue
            alb[ya:yb, xa:xb] = bc * rng.uniform(0.7, 1.25) * (1 + rng.uniform(-0.08, 0.08, 3)); mm[ya:yb, xa:xb] = 0
    alb = alb * (1 - mm[..., None]) + mc * mm[..., None]
    alb *= (1 + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 1.2)[..., None] * 0.18 +
            gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 25)[..., None] * 1.5)
    edge = gaussian_filter(mm, 2.0); shade = 1 - 0.35 * edge
    alb = np.clip(alb * shade[..., None], 0, 1)
    L = layout(it, rows, sig)
    cols = [hexc(c) for c in it["neon"]]  # [line1, line2, sig]
    rowcol = [cols[0], cols[0], cols[1], cols[1], cols[2]]
    pre = []
    for (m, x0, x1) in L:
        core = gaussian_filter(np.clip(m * 1.3, 0, 1), 0.8)
        pre.append((core, gaussian_filter(m, 7), gaussian_filter(m, 22), gaussian_filter(m, 90)))
    yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
    vign = 1 - 0.6 * np.clip(((xx - 540) / 650) ** 2 + ((yy - 850) / 1100) ** 2, 0, 1) ** 1.2
    amb = hexc(it.get("ambient", "#1b2233")) * 0.9
    FL = [(0.00, 1), (0.05, 0), (0.12, 1), (0.16, 0), (0.24, 1), (0.27, 0.4), (0.31, 1)]
    def inten(t, k):
        if TIMES[k] is None:
            t0 = 0.15 if k < 2 else 0
            if t < t0: return 1.0
        else: t0 = TIMES[k][0] + (0.25 if k == 2 else 0.35)
        if t < t0: return 0.0
        dt = t - t0; v = 1.0
        for a, val in FL:
            if dt >= a: v = val
        return v * (0.97 + 0.03 * np.sin(t * 50 + k))
    def frame(t):
        light = np.zeros((H, W, 3), np.float32); add = np.zeros((H, W, 3), np.float32)
        for k, ((core, h1, h2, h3), c) in enumerate(zip(pre, rowcol)):
            v = inten(t, k)
            tube_off = core[..., None] * np.float32(0.10)
            if v > 0.01:
                light += (h3[..., None] * 9 + h2[..., None] * 1.5) * c * v
                add += (core[..., None] * (0.55 * c + 0.45) * 1.35 + h1[..., None] * c * 1.4 + h2[..., None] * c * 0.55) * v
            add += tube_off * (1 - v)
        out = alb * (amb + light * 0.9) + add
        return out * vign[..., None]
    return frame

def render_chalk(it, rows, sig, rng):
    """Classroom chalkboard in warm window light (added 1 Jan 2027). Board fills the middle; wooden frame,
    chalk tray with two sticks, cream wall above/below, ghost smudges of erased writing, a diagonal sun beam."""
    bx0, bx1, by0, by1 = it.get("board", [50, 1030, 250, 1560])
    yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
    wall = hexc(it.get("wall", "#d9c7a3")); wood = hexc(it.get("wood", "#6b3f22")); board = hexc(it.get("board_col", "#2e4a3b"))
    img = np.broadcast_to(wall, (H, W, 3)).copy()
    img *= (1 + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 30)[..., None] * 1.2)
    fr = 34
    inb = ((xx >= bx0) & (xx < bx1) & (yy >= by0) & (yy < by1)).astype(np.float32)
    inf = ((xx >= bx0 - fr) & (xx < bx1 + fr) & (yy >= by0 - fr) & (yy < by1 + fr)).astype(np.float32)
    grain = gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), (1, 14))  # wood grain
    woodc = wood * (1 + grain[..., None] * 1.6) * (1 + 0.15 * np.sin(xx / 7.0)[..., None] * 0)
    img = img * (1 - inf[..., None]) + woodc * inf[..., None]
    # board: mottled slate green + erased ghost strokes
    bt = board * (1 + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 50)[..., None] * 2.2
                  + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 1.2)[..., None] * 0.10)
    ghost = np.zeros((H, W), np.float32)
    for _ in range(it.get("ghosts", 14)):
        x, y = rng.uniform(bx0 + 40, bx1 - 200), rng.uniform(by0 + 60, by1 - 60); L = rng.uniform(150, 520)
        ghost[int(y):int(y) + int(rng.uniform(30, 70)), int(x):int(min(bx1, x + L))] += rng.uniform(0.3, 1)
    for _ in range(5):  # eraser swipes (arcs)
        cx, cy, r = rng.uniform(bx0, bx1), rng.uniform(by0, by1), rng.uniform(150, 380)
        d = np.abs(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) - r)
        ghost += np.clip(1 - d / 45, 0, 1) * rng.uniform(0.4, 0.9)
    ghost = gaussian_filter(ghost, 12) * 0.09
    bt = bt + ghost[..., None] * hexc("#e8efe6")
    img = img * (1 - inb[..., None]) + bt * inb[..., None]
    # inner frame shadow
    sh = gaussian_filter(1 - inb, 10) * inb
    img *= (1 - 0.5 * sh)[..., None]
    # chalk tray + two sticks
    ty = by1 + fr
    img[ty:ty + 30, bx0 - fr - 10:bx1 + fr + 10] = wood * 0.75
    img[ty + 26:ty + 40, bx0 - fr - 10:bx1 + fr + 10] *= 0.5
    for (sx, c) in ((bx0 + 160, "#f4f1e6"), (bx0 + 250, "#f6d55c")):
        img[ty - 14:ty + 2, sx:sx + 70] = hexc(c) * 0.92
    # sun beam (diagonal warm band) + vignette
    beam = np.clip(1 - np.abs((xx - 0.55 * yy) - it.get("beam_x", 180)) / 300, 0, 1) ** 1.5
    img = img * (0.78 + 0.5 * beam[..., None] * hexc("#ffe1a8"))
    vign = 1 - 0.5 * np.clip(((xx - 540) / 640) ** 2 + ((yy - 900) / 1150) ** 2, 0, 1) ** 1.3
    img *= vign[..., None]
    L = layout(it, rows, sig)
    cols = [hexc(c) for c in it.get("chalk", ["#f4f1e6", "#f6d55c", "#f4f1e6"])]
    rowcol = [cols[0], cols[0], cols[1], cols[1], cols[2]]
    tex = np.clip(0.55 + rng.standard_normal((H, W)).astype(np.float32) * 0.35, 0, 1)
    tex = np.clip(gaussian_filter(tex, 0.6) * 1.5 - 0.15, 0, 1)
    pre = [(np.clip(m * 1.15, 0, 1) * tex, x0, x1) for (m, x0, x1) in L]
    dust = [gaussian_filter(m, 6) * 0.18 for (m, _, _) in L]
    def frame(t):
        out = img.copy()
        for k, ((m, x0, x1), c) in enumerate(zip(pre, rowcol)):
            p = 1.0 if TIMES[k] is None else wipe_p(t, *TIMES[k])
            if p <= 0: continue
            cm = colmask(x0, x1, p, soft=10) if p < 1 else 1
            a = (m * cm)[..., None] * 0.93; dd = (dust[k] * cm)[..., None]
            out = out * (1 - a) + c * a + c * dd * 0.6
        return out
    return frame

def render_sand(it, rows, sig, rng):
    """Wet sand at golden hour (added 2 Jan 2027). Sea + moving foam line at the top, glossy wet sand reflecting the
    warm sky, drier ripple sand lower down; the lines are drawn INTO the sand with a stick (dark grooves, lit lower lip,
    pushed-up rim), sun glints twinkle on the wet sand, a stick lies at the bottom."""
    yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
    sea_y = it.get("sea_y", 330)
    sky0, sky1 = hexc(it.get("sea_top", "#2f5f73")), hexc(it.get("sea_bot", "#e0a15e"))
    g = np.clip(yy / sea_y, 0, 1)[..., None]
    sea = sky0 * (1 - g) + sky1 * g
    sea = np.broadcast_to(sea, (H, W, 3)).copy()
    sea *= (1 + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), (1.5, 18))[..., None] * 0.9)
    # sun path: bright column of glints on the water
    col = np.exp(-((xx - it.get("sun_x", 700)) / 160) ** 2)
    gl = (rng.random((H, W)) > 0.985).astype(np.float32) * col
    sea += gaussian_filter(gl, (0.6, 2.5))[..., None] * hexc("#fff1c9") * 5
    wet = hexc(it.get("wet", "#8a6a4c")); dry = hexc(it.get("dry", "#d6b48a"))
    gd = np.clip((yy - sea_y) / (H - sea_y), 0, 1)[..., None] ** 1.3
    sand = wet * (1 - gd) + dry * gd
    warp = gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 30) * 260
    rip = np.sin((yy + warp) / 11.0) * 0.5 + 0.5
    rip = gaussian_filter(rip, 1.2) * np.clip((yy - 1250) / 400, 0, 1)        # ripples only on the drier lower sand
    sand = sand * (1 + (rip[..., None] - 0.5) * 0.16)
    sand *= (1 + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 0.8)[..., None] * 0.07
             + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 60)[..., None] * 1.3)
    sheen = np.clip(1 - (yy - sea_y) / 900, 0, 1) ** 2 * np.exp(-((xx - it.get("sun_x", 700)) / 420) ** 2)
    sand = sand + sheen[..., None] * hexc("#ffcf8a") * 0.35
    sparks = [(rng.uniform(0, W), rng.uniform(sea_y + 60, sea_y + 900), rng.uniform(0, 6.3), rng.uniform(1.5, 4)) for _ in range(70)]
    # stick at the bottom
    stick = np.zeros((H, W), np.float32)
    for k in range(260):
        x = 640 + k * 1.3; y = 1735 - k * 0.42
        stick[int(y) - 5:int(y) + 6, int(x):int(x) + 3] = 1
    stick = gaussian_filter(stick, 1.2)
    L = layout(it, rows, sig)
    grooves = []
    for (m, x0, x1) in L:
        d = gaussian_filter(np.clip(m * 1.4, 0, 1), 1.6)
        gy = np.gradient(gaussian_filter(m, 3.0), axis=0)
        rim = np.clip(gaussian_filter(m, 7) * 1.6 - d * 1.2, 0, 1)
        grooves.append((d, gy, rim, x0, x1))
    vign = 1 - 0.5 * np.clip(((xx - 540) / 640) ** 2 + ((yy - 900) / 1150) ** 2, 0, 1) ** 1.3
    def frame(t):
        fy = sea_y + 38 * np.sin(t * 0.8) + 18 * np.sin(xx / 90 + t * 1.3) + gaussian_filter(np.zeros(1), 1)[0]
        wetband = np.clip((fy + 40 - yy) / 40, 0, 1)                 # water over the sand
        foam = np.clip(1 - np.abs(yy - fy) / 16, 0, 1) * (0.7 + 0.3 * np.sin(xx / 13 + t * 3)) 
        out = sand * (1 - wetband[..., None]) + sea * wetband[..., None]
        out = out + foam[..., None] * hexc("#fff8ee") * 0.9
        for k, (d, gy, rim, x0, x1) in enumerate(grooves):
            p = 1.0 if TIMES[k] is None else wipe_p(t, *TIMES[k])
            if p <= 0: continue
            cm = colmask(x0, x1, p, soft=12) if p < 1 else 1
            dd, gg, rr = d * cm, gy * cm, rim * cm
            out = out * (1 - 0.62 * dd[..., None]) + np.clip(gg, 0, None)[..., None] * 9 * hexc("#ffd9a0") \
                  - np.clip(-gg, 0, None)[..., None] * 6 * 0.3 + rr[..., None] * hexc("#f3d2a2") * 0.10
        tw = np.zeros((H, W), np.float32)
        for (x, y, ph, r) in sparks:
            a = max(0.0, np.sin(t * 2.2 + ph)) ** 6
            if a < 0.05: continue
            tw[int(y) - 1:int(y) + 2, int(x) - int(r * 3):int(x) + int(r * 3)] += a
            tw[int(y) - int(r * 2):int(y) + int(r * 2), int(x) - 1:int(x) + 2] += a * 0.7
        out = out + gaussian_filter(tw, 1.0)[..., None] * hexc("#fff3d6") * 1.2
        out = out * (1 - 0.8 * stick[..., None]) + stick[..., None] * hexc("#5b3b22") * 0.8
        return np.clip(out, 0, 1.2) * vign[..., None]
    return frame

RENDER = {"fog": render_fog, "neon": render_neon, "chalk": render_chalk, "sand": render_sand}

def main(it):
    rng = np.random.default_rng(it.get("seed", 1))
    rows, sig = load_rows(it)
    frame = RENDER[it["mode"]](it, rows, sig, rng)
    dur = it.get("dur", 8); tmp = tempfile.mkdtemp()
    raw, wav = os.path.join(tmp, "v.mp4"), os.path.join(tmp, "m.wav")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", raw], stdin=subprocess.PIPE)
    grain_rng = np.random.default_rng(3); cover = None; ct = it.get("cover_t", 6.5)
    for i in range(int(dur * FPS)):
        t = i / FPS
        f = frame(t)
        f = f + grain_rng.standard_normal((H, W, 1)).astype(np.float32) * 0.012
        img = Image.fromarray((np.clip(f, 0, 1) ** (1 / it.get("gamma", 1.0)) * 255).astype(np.uint8))
        z = 1 + 0.06 * t / dur; cw, ch = W / z, H / z; cx, cy = W / 2, max(ch / 2, H * 0.5 - (H / 2 - ch / 2) * 0.4)
        img = img.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
        if abs(t - ct) < 0.5 / FPS: cover = img.copy()
        ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait()
    subprocess.run(["python3", os.path.join(ROOT, "tools", "music3.py"), wav, str(it.get("seed", 1)), str(dur + 1), "", it.get("mood", "dark"), "soft"], check=True, capture_output=True)
    out = os.path.join(ROOT, "reels", f"{it['id']}.mp4")
    af = "loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.4,afade=t=out:st=%.2f:d=0.8" % (dur - 0.8)
    if it["mode"] == "fog":
        fc = f"anoisesrc=d={dur}:c=pink:a=0.4,lowpass=f=2200,highpass=f=300,volume=0.08[r];[1:a][r]amix=inputs=2:normalize=0,{af}[a]"
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", wav, "-filter_complex", fc, "-map", "0:v", "-map", "[a]"]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", wav, "-af", af, "-map", "0:v", "-map", "1:a"]
    subprocess.run(cmd + ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", str(dur), "-movflags", "+faststart", out], check=True)
    cover.convert("RGB").save(os.path.join(ROOT, "covers", f"{it['id']}.jpg"), quality=90)
    print(it["id"], os.path.getsize(out) // 1024, "KB")

def still(it, t, path):
    rng = np.random.default_rng(it.get("seed", 1)); rows, sig = load_rows(it)
    f = RENDER[it["mode"]](it, rows, sig, rng)(t)
    Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).save(path, quality=88)

if __name__ == "__main__":
    items = {i["id"]: i for i in json.load(open(os.path.join(ROOT, "tools", "glass_items.json")))}
    if sys.argv[1] == "--still":
        still(items[sys.argv[2]], float(sys.argv[3]), sys.argv[4])
    else:
        for vid in sys.argv[1:]: main(items[vid])
