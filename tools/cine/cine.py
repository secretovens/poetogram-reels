#!/usr/bin/env python3
"""Render an its_poetogram "Cine" reel: procedural cinematic backdrop + kinetic Hindi type (Chromium canvas) + original score.
Usage: python3 tools/cine/cine.py <id>   (reads cine.json at repo root) -> reels/<id>.mp4, covers/<id>.jpg"""
import json, os, sys, base64, subprocess, tempfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FPS = 30

def render(item):
    vid = item["id"]; dur = item["dur"]
    tmp = tempfile.mkdtemp()
    raw = os.path.join(tmp, "v.mp4"); wav = os.path.join(tmp, "m.wav")
    subprocess.run(["python3", os.path.join(ROOT, "tools", "music3.py"), wav, str(item.get("seed", 7)), str(dur),
                    "", item.get("mood", "dark"), "soft"], check=True, capture_output=True)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", raw], stdin=subprocess.PIPE)
    cover = None
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files","--use-angle=swiftshader","--enable-unsafe-swiftshader","--enable-gpu-rasterization","--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto("file://" + os.path.join(HERE, "cine.html"))
        pg.evaluate("document.fonts.ready.then(()=>1)")
        pg.evaluate("""async()=>{for(const f of ['700 90px NotoSerifDev','500 70px NotoSerifDev','600 50px Caveat']) await document.fonts.load(f,'अ a');}""")
        pg.evaluate("it=>setup(it)", item)
        n = int(dur * FPS)
        for i in range(n):
            t = i / FPS
            pg.evaluate("t=>frame(t)", t)
            jpg = pg.screenshot(type="jpeg", quality=92)
            ff.stdin.write(jpg)
            if abs(t - item.get("cover_t", dur - 3.0)) < 0.5 / FPS: cover = jpg
        b.close()
    ff.stdin.close(); ff.wait()
    out = os.path.join(ROOT, "reels", f"{vid}.mp4")
    amb = item.get("ambience")
    if amb == "rain":
        flt = f"anoisesrc=d={dur}:c=pink:a=0.5,lowpass=f=2400,highpass=f=300,volume=0.10[r];[1:a]volume=1.0[m];[m][r]amix=inputs=2:normalize=0[a]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", wav, "-filter_complex", flt, "-map", "0:v", "-map", "[a]",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    with open(os.path.join(ROOT, "covers", f"{vid}.jpg"), "wb") as f: f.write(cover)
    print(vid, os.path.getsize(out) // 1024, "KB")

if __name__ == "__main__":
    items = {i["id"]: i for i in json.load(open(os.path.join(ROOT, "cine.json")))}
    for vid in sys.argv[1:]: render(items[vid])
