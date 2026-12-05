#!/usr/bin/env python3
"""its_poetogram v8 "premium" quote reels (from 5 Dec 2026, owner feedback: look professional, value-add, few lines).
Cinematic painted illustration (full bleed, subject in lower half) + one short quote set by code:
gold opening mark, bold white serif lines, the key phrase in gold, thin ornament rules, small brand mark.
Motion: quote body visible from frame 0, gold key phrase fades in at `reveal` s, slow 5% push-in, soft music.
Item: {id, lines:[...], gold (the key phrase, shown last), art, kicker? (small label above), mood?, seed?, dur? (9), reveal? (2.2), size?}
Usage: python3 tools/premium.py premium.json ID [ID ...] | all  -> reels/ID.mp4, covers/ID.jpg"""
import json, os, sys, html, subprocess
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); FONTS = os.path.join(HERE, "fonts")
W, H = 1080, 1920; GOLD = "#f2c14e"
e = html.escape

def page(it):
    art = "file://" + os.path.abspath(os.path.join(ROOT, it["art"])); ff = "file://" + FONTS
    lines = "".join(f'<div class="l">{e(t)}</div>' for t in it["lines"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:NSD;src:url('{ff}/NotoSerifDevanagari%5Bwdth,wght%5D.ttf');font-weight:100 900}}
@font-face{{font-family:Cor;src:url('{ff}/CormorantGaramond%5Bwght%5D.ttf');font-weight:300 700}}
html,body{{margin:0;background:#000}} .p{{width:{W}px;height:{H}px;position:relative;overflow:hidden}}
.art{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.sh{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.78) 0%,rgba(0,0,0,.55) 38%,rgba(0,0,0,0) 62%,rgba(0,0,0,.35) 100%)}}
.box{{position:absolute;left:96px;right:96px;top:250px;height:760px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}}
.kick{{font:600 30px Cor;letter-spacing:8px;color:{GOLD};text-transform:uppercase;opacity:.9;margin-bottom:26px}}
.q{{font:700 190px/0.6 Cor;color:{GOLD};height:90px;margin-bottom:10px}}
.rule{{display:flex;align-items:center;gap:18px;width:62%;margin:34px auto}} .rule i{{flex:1;height:2px;background:{GOLD};opacity:.75}}
.rule b{{width:12px;height:12px;background:{GOLD};transform:rotate(45deg)}}
.txt{{font-family:NSD;color:#fbf7ef;text-shadow:0 2px 18px rgba(0,0,0,.6)}}
.l{{font-weight:600;line-height:1.36;text-wrap:balance}}
.g{{font-weight:800;line-height:1.36;color:{GOLD};margin-top:.18em;text-wrap:balance}}
.brand{{position:absolute;left:0;right:0;bottom:140px;text-align:center;font:600 34px Cor;letter-spacing:6px;color:#fbf7ef;opacity:.85}}
.brand b{{color:{GOLD};font-weight:600}}
.h{{visibility:hidden}}
</style></head><body><div class="p"><img class="art" src="{art}"><div class="sh"></div>
<div class="box">{('<div class="kick">'+e(it['kicker'])+'</div>') if it.get('kicker') else ''}<div class="q">&ldquo;</div>
<div class="txt" id="t" style="font-size:{it.get('size',74)}px">{lines}<div class="g" id="g">{e(it['gold'])}</div></div>
<div class="rule"><i></i><b></b><i></i></div></div>
<div class="brand">— its<b>_</b>poetogram —</div></div>
<script>document.fonts.ready.then(()=>{{const t=document.getElementById('t');let s=parseInt(t.style.fontSize);
while(t.scrollHeight>520&&s>40){{s-=2;t.style.fontSize=s+'px';}}document.body.dataset.ready=1;}});</script></body></html>"""

BG = {  # code-made backgrounds for the simple styles (owner references, 5 Dec)
 "paper": "background:#c9c9c7",
 "cloth": "background:repeating-linear-gradient(0deg,rgba(0,0,0,.10) 0 2px,transparent 2px 5px),repeating-linear-gradient(90deg,rgba(255,255,255,.05) 0 2px,transparent 2px 5px),radial-gradient(ellipse at 50% 40%,#7a2424,#4a1212 75%)",
 "photo": "background:#0b0d10",
}
def bokeh(seed):
    import random; r = random.Random(seed); cols = ["#ffb347", "#ffd27a", "#9fc3ff", "#ff8a65", "#fff1c1"]
    c = "".join(f'<circle cx="{r.randint(0,1080)}" cy="{r.randint(900,1900)}" r="{r.randint(30,120)}" fill="{r.choice(cols)}" opacity="{r.uniform(.12,.4):.2f}"/>' for _ in range(34))
    return f'<svg class="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg"><defs><filter id="b"><feGaussianBlur stdDeviation="22"/></filter><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07080b"/><stop offset="1" stop-color="#1a1714"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#g)"/><g filter="url(#b)">{c}</g></svg>'
GRAIN = '<svg class="art" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2"/><feColorMatrix values="0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 0 0 0 .13 0"/></filter><rect width="1080" height="1920" filter="url(#n)"/></svg>'

def simple_page(it):
    st = it["style"]; ff = "file://" + FONTS
    ink = {"paper": "#1e1e1e", "cloth": "#fbf3ea", "photo": "#ffffff"}[st]
    key = {"paper": "#1e1e1e", "cloth": "#ffd9a8", "photo": "#ffd23f"}[st]
    w1, w2 = (500, 600) if st == "paper" else (600, 700)
    lines = "".join(f'<div class="l">{e(t)}</div>' for t in it["lines"])
    back = bokeh(it.get("seed", 3)) if st == "photo" else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:NSD;src:url('{ff}/NotoSerifDevanagari%5Bwdth,wght%5D.ttf');font-weight:100 900}}
@font-face{{font-family:Cor;src:url('{ff}/CormorantGaramond%5Bwght%5D.ttf');font-weight:300 700}}
html,body{{margin:0}} .p{{width:{W}px;height:{H}px;position:relative;overflow:hidden;{BG[st]}}}
.art{{position:absolute;inset:0;width:100%;height:100%}} .sh{{position:absolute;inset:0;background:rgba(0,0,0,{'.35' if st=='photo' else '0'})}}
.box{{position:absolute;left:90px;right:90px;top:560px;height:620px;display:flex;flex-direction:column;justify-content:center;text-align:center}}
.txt{{font-family:NSD;color:{ink};{'text-shadow:0 2px 14px rgba(0,0,0,.55);' if st!='paper' else ''}}}
.l{{font-weight:{w1};line-height:1.45;text-wrap:balance}} .g{{font-weight:{w2};line-height:1.45;color:{key};margin-top:.25em;text-wrap:balance}}
.em{{font-size:64px;margin-top:30px}}
.brand{{position:absolute;left:0;right:0;bottom:150px;text-align:center;font:600 32px Cor;letter-spacing:6px;color:{ink};opacity:.7}}
.h{{visibility:hidden}}
</style></head><body><div class="p">{back}<div class="sh"></div>{GRAIN}
<div class="box"><div class="txt" id="t" style="font-size:{it.get('size',68)}px">{lines}<div class="g" id="g">{e(it['gold'])}{('<div class="em">'+it['emoji']+'</div>') if it.get('emoji') else ''}</div></div></div>
<div class="brand">its_poetogram</div></div>
<script>document.fonts.ready.then(()=>{{const t=document.getElementById('t');let s=parseInt(t.style.fontSize);
while(t.scrollHeight>600&&s>40){{s-=2;t.style.fontSize=s+'px';}}document.body.dataset.ready=1;}});</script></body></html>"""

def build(it, b, tmp):
    fh = f"{tmp}/{it['id']}.html"; open(fh, "w").write(simple_page(it) if it.get("style") in BG else page(it))
    pg = b.new_page(viewport={"width": W, "height": H}); pg.goto("file://" + fh)
    pg.wait_for_selector("body[data-ready]", timeout=15000); pg.wait_for_timeout(150)
    full = f"{tmp}/{it['id']}.png"; pg.screenshot(path=full)
    pg.evaluate("document.getElementById('g').classList.add('h')"); pg.wait_for_timeout(40)
    body = f"{tmp}/{it['id']}_a.png"; pg.screenshot(path=body); pg.close()
    DUR = float(it.get("dur", 9.0)); rv = float(it.get("reveal", 2.2)); N = int(DUR * 30)
    wav = f"{tmp}/{it['id']}.wav"
    subprocess.run(["python3", os.path.join(HERE, "music3.py"), wav, str(it.get("seed", 7)), f"{DUR}", "", it.get("mood", "dark"), "soft"], check=True, capture_output=True)
    zp = f"zoompan=z='1+0.05*on/{N}':d=1:x='iw/2-(iw/zoom/2)':y='ih*0.5-(ih/zoom*0.5)':s=1080x1920:fps=30,format=yuv420p"
    out = os.path.join(ROOT, "reels", it["id"] + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                    "-loop", "1", "-framerate", "30", "-t", f"{DUR}", "-i", body, "-loop", "1", "-framerate", "30", "-t", f"{DUR}", "-i", full, "-i", wav,
                    "-filter_complex", f"[0:v]scale=2160:3840[a];[1:v]scale=2160:3840,format=rgba,fade=in:st={rv}:d=0.8:alpha=1[b];[a][b]overlay=format=auto,{zp}[v]",
                    "-map", "[v]", "-map", "2:a", "-t", f"{DUR}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "7M", "-bufsize", "14M",
                    "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={DUR-1.4}:d=1.4", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", full, "-q:v", "2", os.path.join(ROOT, "covers", it["id"] + ".jpg")], check=True)
    print("ok", it["id"], flush=True)

if __name__ == "__main__":
    items = json.load(open(sys.argv[1]))["items"]; want = set(sys.argv[2:])
    tmp = "/tmp/premium"; os.makedirs(tmp, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for it in items:
            if it["id"] in want or "all" in want: build(it, b, tmp)
        b.close()
