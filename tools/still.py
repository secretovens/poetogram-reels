#!/usr/bin/env python3
"""its_poetogram v6 "sketchbook" still reels (from 28 Nov 2026).
One ink illustration (cream paper, one red object) + two lines (line 1 ink, line 2 red) + handwritten signature,
slow 4% push-in, soft original music, ~10 s. Text is set by code (never AI-drawn).
Input: lines.json items {id, line1, line2, hook? (short on-screen hook at the top, shown from frame 0), art (path to the illustration png/jpg), mood?, seed?, caption}
Usage: python3 tools/still.py lines.json ID [ID ...] | all   -> reels/ID.mp4, covers/ID.jpg"""
import json, os, sys, html, subprocess
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); FONTS = os.path.join(HERE, "fonts")
W, H = 1080, 1920; DUR = 10.0
INK, RED = "#1c1915", "#a3161c"
e = html.escape

def page(it):
    art = "file://" + os.path.abspath(os.path.join(ROOT, it["art"]))
    ff = "file://" + FONTS
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:NSD;src:url('{ff}/NotoSerifDevanagari%5Bwdth,wght%5D.ttf');font-weight:100 900}}
@font-face{{font-family:Cav;src:url('{ff}/Caveat%5Bwght%5D.ttf');font-weight:400 700}}
html,body{{margin:0}} .p{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:#efe6d3}}
.art{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.txt{{position:absolute;left:90px;right:90px;top:300px;height:520px;display:flex;flex-direction:column;justify-content:center;text-align:center;font-family:NSD}}
.l1{{color:{INK};font-weight:600;line-height:1.42;text-wrap:balance}} .l2{{color:{RED};font-weight:700;line-height:1.42;margin-top:.35em;text-wrap:balance}}
.sig{{position:absolute;left:0;right:0;bottom:120px;text-align:center;font:600 50px Cav;color:{INK};opacity:.85;transform:rotate(-3deg)}}
.sig b{{color:{RED};font-weight:600}}
.hook{{position:absolute;left:90px;right:90px;top:205px;text-align:center;font:600 48px NSD;color:{INK};opacity:.8;text-wrap:balance}}
.hook:after{{content:'';display:block;width:120px;height:4px;margin:22px auto 0;background:{RED};border-radius:2px;opacity:.85}}
</style></head><body><div class="p"><img class="art" src="{art}">
{('<div class="hook">'+e(it['hook'])+'</div>') if it.get('hook') else ''}
<div class="txt" id="t" style="font-size:{it.get('size',76)}px"><div class="l1">{e(it['line1'])}</div><div class="l2">{e(it['line2'])}</div></div>
<div class="sig">its<b>_</b>poetogram</div></div>
<script>document.fonts.ready.then(()=>{{const t=document.getElementById('t');let s=parseInt(t.style.fontSize);
while(t.scrollHeight>t.clientHeight+1&&s>36){{s-=2;t.style.fontSize=s+'px';}}
document.body.dataset.ready=1;}});</script></body></html>"""

def build(it, b, tmp):
    fh = f"{tmp}/{it['id']}.html"; open(fh, "w").write(page(it))
    pg = b.new_page(viewport={"width": W, "height": H}); pg.goto("file://" + fh)
    pg.wait_for_selector("body[data-ready]", timeout=15000); pg.wait_for_timeout(150)
    png = f"{tmp}/{it['id']}.png"; pg.screenshot(path=png)
    rv = it.get("reveal")   # seconds: line 2 (the turn) fades in after line 1 has been read
    if rv:
        pg.evaluate("document.querySelector('.l2').style.visibility='hidden'"); pg.wait_for_timeout(50)
        png1 = f"{tmp}/{it['id']}_l1.png"; pg.screenshot(path=png1)
    pg.close()
    DUR = float(it.get("dur", 10.0))
    wav = f"{tmp}/{it['id']}.wav"
    subprocess.run(["python3", os.path.join(HERE, "music3.py"), wav, str(it.get("seed", 7)), f"{DUR}", "", it.get("mood", "dark"), "soft"],
                   check=True, capture_output=True)
    N = int(DUR * 30); out = os.path.join(ROOT, "reels", it["id"] + ".mp4")
    vf = (f"scale=2160:3840,zoompan=z='1+0.04*on/{N}':d={N}:x='iw/2-(iw/zoom/2)':y='ih*0.42-(ih/zoom*0.42)':s=1080x1920:fps=30,"
          f"format=yuv420p")
    if rv:
        ins = ["-loop", "1", "-framerate", "30", "-t", f"{DUR}", "-i", png1, "-loop", "1", "-framerate", "30", "-t", f"{DUR}", "-i", png, "-i", wav]
        zp = vf.replace("scale=2160:3840,", "").replace(f"d={N}", "d=1")
        fl = ["-filter_complex", f"[0:v]scale=2160:3840[a];[1:v]scale=2160:3840,format=rgba,fade=in:st={rv}:d=0.7:alpha=1[b];[a][b]overlay=format=auto,{zp}[v]",
              "-map", "[v]", "-map", "2:a"]
    else:
        ins = ["-loop", "1", "-framerate", "30", "-t", f"{DUR}", "-i", png, "-i", wav]; fl = ["-vf", vf]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins,
                    *fl, "-t", f"{DUR}", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "6M", "-bufsize", "12M",
                    "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={DUR-1.4}:d=1.4", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", png, "-q:v", "2", os.path.join(ROOT, "covers", it["id"] + ".jpg")], check=True)
    print("ok", it["id"], flush=True)

# 5 Dec night (v7.3 "stop" mode, item field stop: true) — skip rate was 40–55%: the hook was 54 px grey-ish text with a
# 4% push-in over 16 s, so frame 0 looked static. Now: hook 84 px bold ink at the top, red underline that draws itself
# and a pop-in scale in the first 0.4 s (frame 0 already shows the full hook), plus a fast push-in on the drawing in
# the first second (z 1 → ~1.055) before the slow drift. Beats sit right under the hook.
STOP_CSS = """.stop .ser{top:118px;font-size:30px}
.stop .hook{top:170px;left:72px;right:72px;font:800 84px NSD;line-height:1.24;transform-origin:50% 0;transform:scale(var(--k,1))}
.stop .hook:after{width:var(--u,190px);height:7px;margin:22px auto 0;opacity:1}
.stop .b{font-weight:600}"""


# 8 Dec 2026 (v9 "दीवार पे लिखा"): item field wall: [x, y, w, h] — the turn is painted inside the drawing's plaster
# box in Kalam Bold red (multiply blend so the wall texture shows through), revealed line by line like fresh paint,
# with a small "— its_poetogram" wall credit. The story text block keeps hook + beats; the end card shows the send ask.
WALL_CSS = f"""@font-face{{font-family:Kal;src:url('file://{FONTS}/Kalam-Bold.ttf')}}
.wl{{position:absolute;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;font-family:Kal;color:{RED};
line-height:1.18;mix-blend-mode:multiply;transform:rotate(-1.2deg);filter:url(#rough)}}
.wl #turn{{width:100%}} .wl .ln{{display:block;text-wrap:balance}} .wl .cr{{display:block;text-align:right;padding-right:30px;font:700 32px Kal;color:{INK};opacity:.8;margin-top:.4em}}"""

# 9 Dec 2026 (two-liner): a wall item with beats: [] = hook (line 1) bigger and lower, centred in the open space above
# the wall; the turn (line 2) is painted at ~1.3 s; the send ask arrives as the end card under the hook.
TWO_CSS = """.stop .ser{top:330px} .stop .hook{top:400px;font-size:104px;line-height:1.22}
.p .nx{font-size:48px;padding:20px 38px;margin-top:.7em} .p .nx small{font-size:30px;margin-top:10px}"""

def wall_html(it):
    if not it.get("wall"): return ""
    x, y, w, h = it["wall"]
    lines = "".join(f'<span class="ln" id="tl{k}">{e(t)}</span>' for k, t in enumerate(it["turn"].split("\n")))
    svg = ('<svg width="0" height="0" style="position:absolute"><filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/>'
           '<feDisplacementMap in="SourceGraphic" scale="2.2"/></filter></svg>')
    return (f'{svg}<div class="wl" id="wl" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{it.get("wall_size", 80)}px">'
            f'<div id="turn">{lines}<span class="cr" id="tcr">— its_poetogram</span></div></div>')

# ---------- v7 (3 Dec 2026): story reels — hook → beats revealed one by one → red turn → "अगला पन्ना" ----------
# item: {id, hook, beats:[...], turn, art, series_no, part? ('भाग 1/3'), next? (end-card line), next_sub?, beat? (s/beat, default 2.7), times?:[start of beat1.., turn, end-tag], dur?, mood?, seed?, size?}
def story_page(it):
    art = "file://" + os.path.abspath(os.path.join(ROOT, it["art"])); ff = "file://" + FONTS
    br = lambda t: e(t).replace("\n", "<br>")   # '\n' in a beat/turn = a deliberate line break
    beats = "".join(f'<div class="b" id="b{k}">{br(t)}</div>' for k, t in enumerate(it["beats"]))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:NSD;src:url('{ff}/NotoSerifDevanagari%5Bwdth,wght%5D.ttf');font-weight:100 900}}
@font-face{{font-family:Cav;src:url('{ff}/Caveat%5Bwght%5D.ttf');font-weight:400 700}}
html,body{{margin:0}} .p{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:#efe6d3}}
.art{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.ser{{position:absolute;left:0;right:0;top:150px;text-align:center;font:600 34px NSD;color:{RED};letter-spacing:1px;opacity:.85}}
.hook{{position:absolute;left:80px;right:80px;top:215px;text-align:center;font:700 54px NSD;color:{INK};line-height:1.35;text-wrap:balance}}
.hook:after{{content:'';display:block;width:120px;height:4px;margin:20px auto 0;background:{RED};border-radius:2px;opacity:.85}}
.txt{{position:absolute;left:100px;right:100px;top:390px;height:570px;display:flex;flex-direction:column;justify-content:flex-start;text-align:center;font-family:NSD}}
.b{{color:{INK};font-weight:500;line-height:1.38;text-wrap:balance}} .b.old{{opacity:.5}}
.t{{color:{RED};font-weight:700;line-height:1.38;margin-top:.45em;text-wrap:balance}}
.nx{{align-self:center;color:{INK};font:600 38px NSD;margin-top:1.1em;padding:14px 34px;border:3px solid {RED};border-radius:14px;background:rgba(239,230,211,.85)}}
.nx small{{display:block;font:500 30px NSD;color:{RED};margin-top:4px}}
.sig{{position:absolute;left:0;right:0;bottom:120px;text-align:center;font:600 50px Cav;color:{INK};opacity:.85;transform:rotate(-3deg)}} .sig b{{color:{RED};font-weight:600}}
.h{{visibility:hidden}} .gone{{display:none}} #nx{{display:none}} #nx.on{{display:block}}
{STOP_CSS if it.get('stop') else ''}
{WALL_CSS if it.get('wall') else ''}
{TWO_CSS if it.get('wall') and not it['beats'] else ''}
{'.nx{font-size:60px;font-weight:700;padding:26px 44px;line-height:1.35;margin-top:1.4em;text-wrap:balance} .nx small{font-size:34px;margin-top:14px}' if it.get('wall') else ''}
</style></head><body class="{'stop' if it.get('stop') else ''}"><div class="p"><img class="art" src="{art}">
<div class="ser">{e(it['series_label']) if it.get('series_label') else '2 AM डायरी · पन्ना ' + str(it.get('series_no', 1))}{(' · ' + e(it['part'])) if it.get('part') else ''}</div>
<div class="hook">{e(it['hook'])}</div>
<div class="txt" id="t" style="font-size:{it.get('size', 72 if it.get('stop') else 64)}px">{beats}{'' if it.get('wall') else '<div class="t" id="turn">' + br(it['turn']) + '</div>'}<div class="nx" id="nx">{br(it.get('next','अगला पन्ना — कल रात।'))}<small>{e(it.get('next_sub','हर रात एक पन्ना · 2 AM डायरी'))}</small></div></div>
<div class="sig">its<b>_</b>poetogram</div>{wall_html(it)}</div>
<script>document.fonts.ready.then(()=>{{const t=document.getElementById('t');let s=parseInt(t.style.fontSize);
const wl=document.getElementById('wl');if(wl){{let ws=parseInt(wl.style.fontSize);while((wl.scrollHeight>wl.clientHeight+1||wl.scrollWidth>wl.clientWidth+1)&&ws>34){{ws-=2;wl.style.fontSize=ws+'px';}}}}
if(document.body.classList.contains('stop')){{const hk=document.querySelector('.hook');let hs=parseInt(getComputedStyle(hk).fontSize);
while(hk.getBoundingClientRect().height>300&&hs>60){{hs-=4;hk.style.fontSize=hs+'px';}}
const top=hk.getBoundingClientRect().bottom+44;t.style.top=top+'px';t.style.height=(985-top)+'px';}}
while(t.scrollHeight>t.clientHeight+1&&s>34){{s-=2;t.style.fontSize=s+'px';}}
document.body.dataset.ready=1;}});</script></body></html>"""

def build_story(it, b, tmp):
    n = len(it["beats"]); m = len(it["turn"].split("\n")) if it.get("wall") else 1; fh = f"{tmp}/{it['id']}.html"; open(fh, "w").write(story_page(it))
    pg = b.new_page(viewport={"width": W, "height": H}); pg.goto("file://" + fh)
    pg.wait_for_selector("body[data-ready]", timeout=15000); pg.wait_for_timeout(150)
    # stages: 0 = hook only, 1..n = beats, n+1 = turn, n+2 = next-page tag
    pngs = []
    for st in range(n + m + 2):
        pg.evaluate("""([st,n,m])=>{for(let k=0;k<n;k++){const el=document.getElementById('b'+k);
            el.classList.toggle('h',k>=st); el.classList.toggle('old',k<st-1 && st<=n);}
            document.getElementById('turn').classList.toggle('h',st<n+1);
            for(let k=0;k<m;k++){const l=document.getElementById('tl'+k); if(l) l.classList.toggle('h',st<n+1+k);}
            const cr=document.getElementById('tcr'); if(cr) cr.classList.toggle('h',st<n+m);
            for(let k=0;k<n;k++) document.getElementById('b'+k).classList.toggle('gone',st==n+m+1);
            document.getElementById('nx').classList.toggle('on',st==n+m+1);}""", [st, n, m])
        pg.wait_for_timeout(40); p = f"{tmp}/{it['id']}_s{st}.png"; pg.screenshot(path=p); pngs.append(p)
    intro = []
    if it.get("stop"):   # hook pop-in + underline draw, 12 frames @30 fps on stage 0
        pg.evaluate("""([n])=>{for(let k=0;k<n;k++){const el=document.getElementById('b'+k);el.classList.add('h');el.classList.remove('gone','old');}
            document.getElementById('turn').classList.add('h');document.getElementById('nx').classList.remove('on');}""", [n])
        for f in range(12):
            u = 1 - (1 - f/11) ** 3
            pg.evaluate("([k,u])=>{const h=document.querySelector('.hook');h.style.setProperty('--k',k);h.style.setProperty('--u',u+'px');}", [0.88 + 0.12*u, 190*u])
            pg.wait_for_timeout(15); q = f"{tmp}/{it['id']}_i{f:02d}.png"; pg.screenshot(path=q); intro.append(q)
    pg.close()
    # 4 Dec: beats 2.7 s (readable at ≤8 words), turn held 5.2 s, end card 2.6 s → 4 beats ≈ 20 s
    # 5 Dec (v7.2): avg watch on v7 was ~8.6 s, so the turn must land before ~9 s → new items use 3 beats,
    # hook_t 1.2, beat 2.4, hold 4.8 (≈ 16 s). Old items keep the defaults.
    bt = float(it.get("beat", 2.7)); h0 = float(it.get("hook_t", 1.4)); hold = float(it.get("hold", 5.2))
    tt = h0 + bt*n + 0.3; lg = float(it.get("line_gap", 0.55))
    T = it.get("times") or [h0 + bt*k for k in range(n)] + [tt + lg*k for k in range(m)] + [tt + hold]
    starts = [0.0] + T; DUR = float(it.get("dur", starts[-1] + 2.6)); F = 0.35
    wav = f"{tmp}/{it['id']}.wav"
    subprocess.run(["python3", os.path.join(HERE, "music3.py"), wav, str(it.get("seed", 7)), f"{DUR}", "", it.get("mood", "dark"), "soft"], check=True, capture_output=True)
    ins = []; off = 0; chain = []
    if intro:
        ins += ["-framerate", "30", "-i", f"{tmp}/{it['id']}_i%02d.png"]; off = 1
    for k, p in enumerate(pngs):
        L = (starts[k+1] - starts[k] + F) if k + 1 < len(starts) else DUR - starts[k]
        if k == 0 and intro: L -= 0.4
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{L:.2f}", "-i", p]
    ins += ["-i", wav]
    N = int(DUR * 30); last = f"[{off}:v]"
    if intro: chain.append(f"[0:v][1:v]concat=n=2:v=1:a=0,settb=AVTB,fps=30[s0]"); last = "[s0]"
    for k in range(1, len(pngs)):
        o = f"[x{k}]"; chain.append(f"{last}[{k+off}:v]xfade=transition=fade:duration={F}:offset={starts[k]:.2f}{o}"); last = o
    zexpr = f"1+0.055*(1-exp(-on/11))+0.03*on/{N}" if it.get("stop") else f"1+0.04*on/{N}"
    chain.append(f"{last}scale=2160:3840,zoompan=z='{zexpr}':d=1:x='iw/2-(iw/zoom/2)':y='ih*0.42-(ih/zoom*0.42)':s=1080x1920:fps=30,format=yuv420p[v]")
    out = os.path.join(ROOT, "reels", it["id"] + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(chain), "-map", "[v]", "-map", f"{len(pngs)+off}:a",
                    "-t", f"{DUR}", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "6M", "-bufsize", "12M",
                    "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={DUR-1.4}:d=1.4", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True, capture_output=True)
    # cover = hook + full story + turn (what a profile visitor should read)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pngs[n+m], "-q:v", "2", os.path.join(ROOT, "covers", it["id"] + ".jpg")], check=True)
    print("ok", it["id"], f"{DUR:.1f}s", flush=True)

if __name__ == "__main__":
    items = json.load(open(sys.argv[1]))["items"]; want = set(sys.argv[2:])
    tmp = "/tmp/still"; os.makedirs(tmp, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for it in items:
            if it["id"] in want or "all" in want: (build_story if (it.get("beats") or it.get("wall")) else build)(it, b, tmp)
        b.close()
