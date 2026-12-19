# Writes Hindi lines INTO a scene (chalkboard / wall) and animates them being written.
# Usage A (presets): python3 scene_text.py <chalk|wall> <scene.png> <music.mp3> <out.mp4> <cover.jpg> <rowdir>
# Usage B (any location): python3 scene_text.py cfg.json   (keys below; rows = <rowdir>/<prefix>_r1.png..., <prefix>_sig.png)
#   cfg: scene, music, out, cover, rowdir, prefix, rows, line1, crop [x0,y0,x1,y1 on the 1080x1920 scene], box [x0,y0,x1,y1 in view],
#        maxw (px, widest row), sigw, dur (seconds, default 10), blend screen|multiply|normal, texture chalk|paint|ink|neon, rot (deg)
import sys, json, subprocess, numpy as np
from PIL import Image, ImageFilter

if sys.argv[1].endswith(".json"):
    C = json.load(open(sys.argv[1]))
    scene, music, out, cover, rowdir = C["scene"], C["music"], C["out"], C["cover"], C["rowdir"]
    kind = C["prefix"]
else:
    kind, scene, music, out, cover, rowdir = sys.argv[1:7]
    C = None
W, H, FPS, DUR, S = 1080, 1920, 30, float((C or {}).get("dur", 10.0)), 1.5   # work at 1.5x, output 1080x1920; cfg "dur" (s)
BW, BH = int(W * S), int(H * S)
rng = np.random.default_rng(7)

CFG = {
    # crop = (x0, y0, x1, y1) of the scene after scaling it to 1080x1920; box = text area in view coords
    "chalk": dict(crop=(180, 150, 1080, 1750), box=(300, 300, 960, 1150), rows=6, line1=3, maxw=600,
                  sigw=300, blend="screen", rot=-1.2),
    "wall":  dict(crop=(0, 0, 1080, 1920), box=(200, 440, 860, 1150), rows=6, line1=2, maxw=620,
                  sigw=280, blend="multiply", rot=-0.8),
}.get(kind) if C is None else None
if C is not None:
    CFG = dict(crop=tuple(C.get("crop", (0, 0, 1080, 1920))), box=tuple(C["box"]), rows=C["rows"], line1=C["line1"],
               maxw=C.get("maxw", 620), sigw=C.get("sigw", 280), blend=C.get("blend", "normal"), rot=C.get("rot", -1.0),
               texture=C.get("texture", "paint"))
else:
    CFG["texture"] = "chalk" if kind == "chalk" else "paint"

# ---- scene view
im = Image.open(scene).convert("RGB").resize((W, H), Image.LANCZOS)
im = im.crop(CFG["crop"]).resize((BW, BH), Image.LANCZOS)
bg = np.asarray(im).astype(np.float32) / 255

def grain(shape, blur):
    n = (rng.random(shape) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(n).filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255

rows = [Image.open(f"{rowdir}/{kind}_r{i}.png").convert("RGBA") for i in range(1, CFG["rows"] + 1)]
sig = Image.open(f"{rowdir}/{kind}_sig.png").convert("RGBA")
x0, y0, x1, y1 = [v * S for v in CFG["box"]]
sc = CFG["maxw"] * S / max(r.width for r in rows)
lh = rows[0].height * sc * 0.86
gap = lh * 0.35
cx = (x0 + x1) / 2

def place(img, scale, cx, top, anchor="center"):
    w, h = int(img.width * scale), int(img.height * scale)
    r = img.resize((w, h), Image.LANCZOS).rotate(CFG["rot"], resample=Image.BICUBIC, expand=True)
    left = cx - r.width / 2 if anchor == "center" else cx - r.width
    return r, int(left), int(top)

total = lh * len(rows) + gap
layers, y = [], (y0 + y1) / 2 - total / 2 - lh * 0.3
for i, r in enumerate(rows):
    if i == CFG["line1"]:
        y += gap
    layers.append(place(r, sc, cx, y))
    y += lh
sigl = place(sig, CFG["sigw"] * S / sig.width, x1, y + gap * 0.6, anchor="right")

def apply(base, layer):
    img, L, T = layer
    a = np.asarray(img).astype(np.float32) / 255
    col, al = a[..., :3], a[..., 3]
    tex = CFG["texture"]
    g = grain(al.shape, 0.7 if tex == "chalk" else 1.4)
    if tex == "chalk":
        al = al * np.clip((g - 0.22) * 2.4, 0, 1) * 0.93
    elif tex == "ink":
        al = al * 0.92
    elif tex == "neon":
        glow = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32) / 255
        al = np.clip(al + glow * 0.9, 0, 1)
        col = np.clip(col + (1 - col) * (a[..., 3:4] > 0.5) * 0.55, 0, 1)
    else:
        al = al * np.clip(0.78 + (g - 0.5) * 0.7, 0, 1) * 0.94
    al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
    h, w = al.shape
    T2, L2 = max(T, 0), max(L, 0)
    h2, w2 = min(h, BH - T2), min(w, BW - L2)
    region = base[T2:T2 + h2, L2:L2 + w2]
    al, col = al[:h2, :w2, None], col[:h2, :w2]
    if CFG["blend"] == "screen":
        mixed = 1 - (1 - region) * (1 - col)
    elif CFG["blend"] == "multiply":
        mixed = region * col
    else:
        mixed = col
    base[T2:T2 + h2, L2:L2 + w2] = region * (1 - al) + mixed * al
    return (L2, T2, w2, h2)

full = bg.copy()
boxes = [apply(full, l) for l in layers]
sigbox = apply(full, sigl)

# base frame = scene + line 1 only (visible from frame 0)
base = bg.copy()
for b in boxes[:CFG["line1"]]:
    L, T, w, h = b
    base[T:T + h, L:L + w] = full[T:T + h, L:L + w]

# write-on schedule for line 2 rows and signature
sched, t = [], 0.9
for b in boxes[CFG["line1"]:]:
    sched.append((b, t, t + 0.95)); t += 1.0
sched.append((sigbox, t + 0.4, t + 1.0))

Image.fromarray((full * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS).save(cover, quality=92)
if C is not None and C.get("cover_only"):
    print("cover", cover); sys.exit(0)

zx, zy = cx, (y0 + y) / 2
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", music, "-filter_complex",
                       f"[1:a]atrim=0:{DUR},afade=t=in:st=0:d=0.2,afade=t=out:st={DUR-1.6}:d=1.6,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                       "-map", "0:v", "-map", "[a]", "-t", str(DUR), "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", out],
                      stdin=subprocess.PIPE)
cur = base.copy()
for f in range(int(DUR * FPS)):
    tt = f / FPS
    for (L, T, w, h), a, b in sched:
        if a <= tt:
            p = min(1.0, (tt - a) / (b - a))
            p = p * p * (3 - 2 * p)
            edge = int(L + w * p)
            cur[T:T + h, L:edge] = full[T:T + h, L:edge]
    z = 1.0 + 0.06 * (tt / DUR)
    cw, ch = BW / z, BH / z
    lx = min(max(zx - cw / 2, 0), BW - cw); ty = min(max(zy - ch / 2, 0), BH - ch)
    fr = Image.fromarray((cur * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC, box=(lx, ty, lx + cw, ty + ch))
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
print("done", kind, out)
