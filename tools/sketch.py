#!/usr/bin/env python3
"""Code-drawn ink-sketch illustrations for its_poetogram v6 (cream paper, black ink, ONE red object).
Each scene returns SVG (1080x1920); drawing lives in the lower ~55% so the text sits on empty paper above.
Wobbly hand-drawn line via feTurbulence + feDisplacementMap; hatching via clipped line patterns.
Usage: python3 tools/sketch.py SCENE out.png [seed]"""
import sys, math, random, os
from playwright.sync_api import sync_playwright

W, H = 1080, 1920
INK, RED, PAPER = "#1d1a16", "#a3161c", "#efe6d2"

def defs(seed):
    return f"""<defs>
<filter id="ink" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="{seed}"/>
<feDisplacementMap in="SourceGraphic" scale="5"/></filter>
<filter id="wash" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="3" seed="{seed+3}"/>
<feDisplacementMap in="SourceGraphic" scale="14"/><feGaussianBlur stdDeviation="1.2"/></filter>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" seed="{seed+9}"/>
<feColorMatrix values="0 0 0 0 .45 0 0 0 0 .38 0 0 0 0 .28 0 0 0 .10 0"/></filter>
<filter id="blot"><feTurbulence type="fractalNoise" baseFrequency=".006" numOctaves="2" seed="{seed+5}"/>
<feColorMatrix values="0 0 0 0 .55 0 0 0 0 .45 0 0 0 0 .30 0 0 0 .5 -.18"/></filter>
<pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><line x1="0" y1="0" x2="0" y2="9" stroke="{INK}" stroke-width="1.6"/></pattern>
<pattern id="hatch2" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-50)"><line x1="0" y1="0" x2="0" y2="8" stroke="{INK}" stroke-width="1.4"/></pattern>
<pattern id="rhatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="7" stroke="{RED}" stroke-width="2"/></pattern>
</defs>"""

def paper():
    return (f'<rect width="{W}" height="{H}" fill="{PAPER}"/><rect width="{W}" height="{H}" filter="url(#blot)"/>'
            f'<rect width="{W}" height="{H}" filter="url(#paper)"/>')

def stroke(d, w=4, col=INK, op=1, fill="none"):
    return f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'

def scribble_lines(r, x0, y0, x1, y1, n, w=2, ang=40, col=INK, op=.8):
    s = []
    for i in range(n):
        t = i / max(1, n - 1); x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        L = r.uniform(18, 40); a = math.radians(ang)
        s.append(stroke(f"M{x:.0f},{y:.0f} l{L*math.cos(a):.0f},{L*math.sin(a):.0f}", w, col, op))
    return "".join(s)

def rain(r, n=170, y0=1000, y1=1850, x0=30, x1=1050):
    return "".join(stroke(f"M{(x:=r.uniform(x0,x1)):.0f},{(y:=r.uniform(y0,y1)):.0f} l-8,{r.uniform(26,48):.0f}", 1.6, INK, r.uniform(.25,.6)) for _ in range(n))

def person_stand(x, base, sc=1.0, facing=1, hood=True, arm_up=False, hatch="hatch"):
    """standing figure, feet at (x, base); returns svg. facing 1 = right."""
    f = facing; s = sc
    def P(dx, dy): return f"{x + dx*s*f:.0f},{base + dy*s:.0f}"
    head = f'<circle cx="{x + 4*s*f:.0f}" cy="{base-300*s:.0f}" r="{26*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{4*s:.1f}"/>'
    hair = stroke(f"M{P(-24,-306)} Q{P(-8,-340)} {P(26,-318)} Q{P(8,-328)} {P(-20,-300)} Z", 3*s, INK, 1, INK)
    body = stroke(f"M{P(-30,-262)} Q{P(-44,-180)} {P(-34,-128)} L{P(36,-128)} Q{P(44,-200)} {P(28,-262)} Q{P(0,-276)} {P(-30,-262)} Z", 4*s, INK, 1, f"url(#{hatch})")
    if hood: body += stroke(f"M{P(-28,-262)} Q{P(-36,-300)} {P(-14,-318)}", 4*s)
    legs = (stroke(f"M{P(-22,-130)} L{P(-26,-8)} L{P(-4,-4)} L{P(-2,-128)}", 4*s, INK, 1, PAPER)
            + stroke(f"M{P(4,-130)} L{P(14,-8)} L{P(38,-4)} L{P(28,-128)}", 4*s, INK, 1, PAPER)
            + stroke(f"M{P(-28,-2)} L{P(0,-2)} M{P(12,-2)} L{P(44,-2)}", 6*s))
    arm = stroke(f"M{P(20,-250)} Q{P(70,-230)} {P(82,-300)}", 5*s) if arm_up else stroke(f"M{P(22,-250)} Q{P(40,-200)} {P(30,-150)}", 5*s)
    return legs + body + arm + head + hair

def person_small(x, base, sc, r, facing=1, fill="hatch2"):
    f = facing; s = sc
    def P(dx, dy): return f"{x + dx*s*f:.0f},{base + dy*s:.0f}"
    return (stroke(f"M{P(-18,-130)} L{P(-20,-4)} M{P(14,-130)} L{P(18,-4)}", 4*s)
            + stroke(f"M{P(-26,-250)} Q{P(-38,-180)} {P(-28,-126)} L{P(30,-126)} Q{P(38,-190)} {P(24,-250)} Q{P(0,-262)} {P(-26,-250)} Z", 3.5*s, INK, 1, f"url(#{fill})")
            + f'<circle cx="{x:.0f}" cy="{base-282*s:.0f}" r="{24*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{3.5*s:.1f}"/>'
            + stroke(f"M{P(-22,-288)} Q{P(0,-318)} {P(24,-290)}", 6*s))

# ---------------- scenes ----------------
def sc_umbrella(r):
    g = [rain(r)]
    gx = 640; base = 1720
    # group under umbrella
    for i, (dx, sc, fc) in enumerate([(-120, .92, 1), (-40, 1.0, -1), (50, .95, 1), (130, .9, -1)]):
        g.append(person_small(gx + dx, base - i % 2 * 6, sc, r, fc, "hatch2" if i % 2 else "hatch"))
    # umbrella held by the lone man at left, he stands outside it
    mx = 300
    g.append(person_stand(mx, base + 4, 1.05, 1, True, True))
    hx, hy = mx + 86, base - 318          # hand
    cx, cy = 640, 1250                   # canopy centre
    g.append(stroke(f"M{hx},{hy} L{cx-10},{cy+10}", 5))
    canopy = f"M{cx-300},{cy+70} Q{cx-260},{cy-150} {cx},{cy-170} Q{cx+260},{cy-150} {cx+300},{cy+70} Q{cx+225},{cy+40} {cx+150},{cy+70} Q{cx+75},{cy+40} {cx},{cy+70} Q{cx-75},{cy+40} {cx-150},{cy+70} Q{cx-225},{cy+40} {cx-300},{cy+70} Z"
    g.append(f'<path d="{canopy}" fill="{RED}" opacity=".88" filter="url(#wash)"/>')
    g.append(f'<path d="{canopy}" fill="url(#rhatch)" opacity=".35"/>')
    g.append(stroke(canopy, 4))
    for k in (-150, 0, 150): g.append(stroke(f"M{cx},{cy-170} Q{cx+k*.6},{cy-60} {cx+k},{cy+70}", 2.5))
    g.append(stroke(f"M{cx},{cy-170} l0,-26", 5))
    # dry ground under group, puddles near him
    g.append(stroke(f"M80,{base+2} L1000,{base+2}", 3, INK, .7))
    for px in (220, 360):
        g.append(f'<ellipse cx="{px}" cy="{base+26}" rx="70" ry="9" fill="none" stroke="{INK}" stroke-width="2" opacity=".6"/>')
    g.append(scribble_lines(r, 230, 1430, 370, 1470, 12, 2, 70, INK, .5))  # rain hitting his shoulders
    return "".join(g)

def sc_phone(r):
    g = []
    # window with crescent moon
    wx, wy = 640, 1060
    g.append(stroke(f"M{wx},{wy} L{wx+300},{wy} L{wx+300},{wy+360} L{wx},{wy+360} Z M{wx+150},{wy} L{wx+150},{wy+360} M{wx},{wy+180} L{wx+300},{wy+180}", 5))
    g.append(f'<path d="M{wx+5},{wy+5} h290 v350 h-290 Z" fill="url(#hatch)" opacity=".55"/>')
    g.append(f'<circle cx="{wx+215}" cy="{wy+80}" r="38" fill="{PAPER}"/><circle cx="{wx+232}" cy="{wy+68}" r="34" fill="url(#hatch)"/>')
    # bed
    by = 1620
    g.append(stroke(f"M120,{by} L980,{by} L980,{by+90} L120,{by+90} Z", 5, INK, 1, PAPER))
    g.append(stroke(f"M120,{by+90} L120,{by+190} M980,{by+90} L980,{by+190}", 6))
    g.append(scribble_lines(r, 140, by + 60, 960, by + 60, 40, 1.8, 20, INK, .45))
    # phone glow (red) on the sheet + phone face down
    px, py = 640, by - 6
    g.append(f'<ellipse cx="{px}" cy="{py+8}" rx="120" ry="26" fill="{RED}" opacity=".55" filter="url(#wash)"/>')
    g.append(stroke(f"M{px-46},{py-6} L{px+46},{py-6} L{px+52},{py+8} L{px-52},{py+8} Z", 4, INK, 1, INK))
    # man sitting on bed edge, seen from behind, elbows on knees, head bowed
    mx, my = 360, by
    g.append(stroke(f"M{mx-70},{my-10} Q{mx-80},{my-150} {mx-40},{my-250} Q{mx},{my-280} {mx+40},{my-250} Q{mx+80},{my-150} {mx+70},{my-10} Z", 5, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{mx-38},{my-250} Q{mx},{my-268} {mx+38},{my-250}", 4))
    g.append(f'<circle cx="{mx+6}" cy="{my-290}" r="40" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>')
    g.append(stroke(f"M{mx-34},{my-300} Q{mx+6},{my-350} {mx+46},{my-296} Q{mx+6},{my-318} {mx-34},{my-300} Z", 3, INK, 1, INK))
    g.append(stroke(f"M{mx-60},{my-190} Q{mx-110},{my-110} {mx-60},{my-60} M{mx+60},{my-190} Q{mx+110},{my-110} {mx+60},{my-60}", 5))
    g.append(stroke(f"M{mx-70},{my-4} L{mx-70},{my+180} M{mx+70},{my-4} L{mx+70},{my+180}", 6))
    # floor
    g.append(stroke(f"M60,{by+192} L1020,{by+192}", 3, INK, .7))
    return "".join(g)

def sc_tape(r):
    g = []
    cx, base = 520, 1700
    # loops of red tape around him
    for i in range(7):
        rx = 240 + i * 26 + r.uniform(-10, 10); ry = 120 + i * 30; cy = 1440 - i * 18
        rot = r.uniform(-18, 18)
        g.append(f'<ellipse cx="{cx+r.uniform(-20,20):.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="none" stroke="{RED}" stroke-width="{r.uniform(3,5):.1f}" opacity=".85" transform="rotate({rot:.0f} {cx} {cy:.0f})" filter="url(#wash)"/>')
    # man sitting on floor hugging knees (side view)
    def P(dx, dy): return f"{cx+dx:.0f},{base+dy:.0f}"
    g.append(stroke(f"M{P(-110,0)} Q{P(-130,-120)} {P(-90,-230)} Q{P(-60,-260)} {P(-20,-240)} L{P(30,-110)} L{P(-40,0)} Z", 5, INK, 1, "url(#hatch)"))  # back/torso
    g.append(stroke(f"M{P(-40,-4)} L{P(60,-170)} L{P(100,-170)} L{P(110,0)}", 6, INK, 1, PAPER))   # legs/knees
    g.append(stroke(f"M{P(-40,-170)} Q{P(40,-200)} {P(80,-150)}", 6))                              # arm around knees
    g.append(f'<circle cx="{cx-40}" cy="{base-285}" r="42" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>')
    g.append(stroke(f"M{P(-80,-290)} Q{P(-50,-345)} {P(0,-300)} Q{P(-40,-318)} {P(-80,-290)} Z", 3, INK, 1, INK))
    # cassette on floor
    kx, ky = cx + 230, base - 40
    g.append(stroke(f"M{kx},{ky} l150,0 l0,80 l-150,0 Z", 4, INK, 1, PAPER))
    g.append(f'<circle cx="{kx+45}" cy="{ky+38}" r="16" fill="none" stroke="{INK}" stroke-width="3"/><circle cx="{kx+105}" cy="{ky+38}" r="16" fill="none" stroke="{INK}" stroke-width="3"/>')
    g.append(stroke(f"M{kx+45},{ky+80} Q{kx-40},{ky+150} {cx},{base+40} Q{cx-300},{base+10} {cx-260},{base-120}", 4, RED, .9))
    g.append(stroke(f"M60,{base+2} L1020,{base+2}", 3, INK, .7))
    return "".join(g)

def sc_candle(r):
    g = []; cx, base = 540, 1700
    g.append(stroke(f"M120,{base} L960,{base}", 3, INK, .7))
    # table
    g.append(stroke(f"M260,{base-200} L820,{base-200} M300,{base-200} L300,{base} M780,{base-200} L780,{base}", 6))
    # melting candle (short, wax pooled) with RED flame
    top = base - 330
    g.append(stroke(f"M{cx-40},{base-200} L{cx-40},{top} Q{cx-20},{top-10} {cx},{top+4} Q{cx+20},{top-8} {cx+40},{top} L{cx+40},{base-200}", 5, INK, 1, PAPER))
    g.append(stroke(f"M{cx-40},{top+20} q-14,40 -4,70 M{cx+40},{top+30} q16,50 6,90", 4))
    g.append(stroke(f"M{cx-120},{base-200} Q{cx-60},{base-226} {cx},{base-212} Q{cx+70},{base-230} {cx+130},{base-200}", 5, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{cx},{top} l0,-22", 4))
    g.append(f'<circle cx="{cx}" cy="{top-70}" r="120" fill="{RED}" opacity=".12" filter="url(#wash)"/>')
    g.append(f'<path d="M{cx},{top-120} C{cx+34},{top-70} {cx+32},{top-30} {cx},{top-22} C{cx-32},{top-30} {cx-34},{top-70} {cx},{top-120}Z" fill="{RED}" filter="url(#wash)"/>')
    # light rays on the room (hatched shadows far away)
    for a in range(-60, 241, 30):
        if 20 < a < 160: continue
        ra = math.radians(a); g.append(stroke(f"M{cx+150*math.cos(ra):.0f},{top-70-150*math.sin(ra):.0f} l{80*math.cos(ra):.0f},{-80*math.sin(ra):.0f}", 2, INK, .4))
    # small figure sitting in the light, reading
    return "".join(g)

def sc_bench(r):
    g = []; base = 1700
    g.append(stroke(f"M60,{base} L1020,{base}", 3, INK, .7))
    # bench
    g.append(stroke(f"M220,{base-170} L860,{base-170} L860,{base-150} L220,{base-150} Z", 4, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M220,{base-260} L860,{base-260} M240,{base-150} L240,{base} M840,{base-150} L840,{base} M260,{base-260} L260,{base-170} M820,{base-260} L820,{base-170}", 5))
    # two people at the ends, turned away from each other
    for x, f in ((330, -1), (750, 1)):
        g.append(stroke(f"M{x-50},{base-170} Q{x-56},{base-300} {x-20},{base-380} Q{x},{base-396} {x+20},{base-380} Q{x+56},{base-300} {x+50},{base-170} Z", 4, INK, 1, "url(#hatch)"))
        g.append(f'<circle cx="{x+14*f}" cy="{base-420}" r="34" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>')
        g.append(stroke(f"M{x-20},{base-170} L{x-24},{base} M{x+20},{base-170} L{x+24},{base}", 5))
    # red scarf on one, trailing into the gap between them
    g.append(stroke(f"M735,{base-385} Q700,{base-360} 690,{base-320} Q660,{base-250} 600,{base-230} Q560,{base-220} 540,{base-240}", 9, RED, .9))
    # leaves on ground
    for _ in range(14):
        x, y = r.uniform(80, 1000), r.uniform(base - 20, base + 40)
        g.append(stroke(f"M{x:.0f},{y:.0f} q10,-10 20,0 q-10,10 -20,0", 2, INK, .6))
    return "".join(g)

def sc_calendar(r):
    g = []; cx = 540; top = 1080
    g.append(stroke(f"M{cx-260},{top} L{cx+260},{top} L{cx+260},{top+520} L{cx-260},{top+520} Z", 5, INK, 1, PAPER))
    g.append(f'<path d="M{cx-256},{top+4} h512 v70 h-512 Z" fill="url(#hatch)"/>')
    for i in range(-3, 4): g.append(f'<circle cx="{cx+i*70}" cy="{top}" r="10" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>')
    # grid of days; every cell has a small 'kal' squiggle
    for row in range(5):
        for col in range(7):
            x = cx - 240 + col * 69; y = top + 100 + row * 82
            g.append(stroke(f"M{x},{y} l60,0 l0,70 l-60,0 Z", 2, INK, .6))
            g.append(stroke(f"M{x+12},{y+40} q8,-14 16,0 q8,14 16,0", 2, INK, .55))
    # one day circled in red — today
    g.append(f'<ellipse cx="{cx-240+3*69+30}" cy="{top+100+2*82+35}" rx="52" ry="46" fill="none" stroke="{RED}" stroke-width="7" filter="url(#wash)" transform="rotate(-8 {cx-240+3*69+30} {top+100+2*82+35})"/>')
    # pen lying below
    g.append(stroke(f"M{cx+120},{top+600} l220,-60 l12,14 l-220,60 Z", 4, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M{cx-300},{top+640} L{cx+380},{top+640}", 3, INK, .6))
    return "".join(g)

SCENES = {"umbrella": sc_umbrella, "phone": sc_phone, "tape": sc_tape, "candle": sc_candle, "bench": sc_bench, "calendar": sc_calendar}

# ---------- v2 helpers (29 Nov): finer figures ----------
def figure(x, base, s=1.0, f=1, arm=None, hatch="hatch", op=1):
    """standing faceless figure with neck, shoulders, sleeves, trousers, shoes. arm: None|'up'|'reach'|'pocket'"""
    def P(dx, dy): return f"{x + dx*s*f:.0f},{base + dy*s:.0f}"
    g = []
    # legs (trousers) + shoes
    g.append(stroke(f"M{P(-30,-150)} L{P(-32,-14)} L{P(-6,-14)} L{P(-2,-120)} L{P(4,-120)} L{P(10,-14)} L{P(34,-14)} L{P(30,-150)} Z", 4*s, INK, op, PAPER))
    g.append(stroke(f"M{P(-2,-118)} L{P(-4,-20)}", 2*s, INK, .6*op))
    g.append(stroke(f"M{P(-36,-14)} Q{P(-40,0)} {P(-30,0)} L{P(-2,0)} L{P(-4,-14)} Z M{P(8,-14)} L{P(8,0)} L{P(44,0)} Q{P(46,-10)} {P(34,-14)} Z", 3.5*s, INK, op, INK))
    # coat / torso
    g.append(stroke(f"M{P(-34,-268)} Q{P(-48,-230)} {P(-44,-140)} L{P(44,-140)} Q{P(48,-230)} {P(34,-268)} Q{P(0,-282)} {P(-34,-268)} Z", 4*s, INK, op, f"url(#{hatch})"))
    g.append(stroke(f"M{P(0,-270)} L{P(2,-142)}", 2.5*s, INK, .7*op))
    # neck + head + hair
    g.append(stroke(f"M{P(-7,-284)} L{P(-7,-270)} M{P(9,-284)} L{P(9,-270)}", 4*s, INK, op))
    g.append(f'<ellipse cx="{x+2*s*f:.0f}" cy="{base-312*s:.0f}" rx="{24*s:.0f}" ry="{29*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{4*s:.1f}" opacity="{op}"/>')
    g.append(stroke(f"M{P(-24,-318)} Q{P(-22,-348)} {P(4,-344)} Q{P(30,-342)} {P(27,-312)} Q{P(14,-332)} {P(-8,-326)} Q{P(-18,-322)} {P(-24,-306)} Z", 3*s, INK, op, INK))
    # ear on the far side hint
    g.append(stroke(f"M{P(22,-314)} q6,4 0,12", 2.5*s, INK, op))
    # arms
    back = stroke(f"M{P(-34,-262)} Q{P(-52,-200)} {P(-46,-150)}", 9*s, INK, op) + stroke(f"M{P(-34,-262)} Q{P(-52,-200)} {P(-46,-150)}", 4*s, PAPER, op)
    g.insert(1, back)
    if arm == "up":
        g.append(stroke(f"M{P(30,-262)} Q{P(70,-260)} {P(78,-330)}", 9*s, INK, op) + stroke(f"M{P(30,-262)} Q{P(70,-260)} {P(78,-330)}", 4*s, PAPER, op))
        g.append(f'<circle cx="{x+79*s*f:.0f}" cy="{base-338*s:.0f}" r="{9*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{3*s:.1f}" opacity="{op}"/>')
    elif arm == "reach":
        g.append(stroke(f"M{P(30,-262)} Q{P(70,-230)} {P(104,-236)}", 9*s, INK, op) + stroke(f"M{P(30,-262)} Q{P(70,-230)} {P(104,-236)}", 4*s, PAPER, op))
        g.append(f'<circle cx="{x+112*s*f:.0f}" cy="{base-236*s:.0f}" r="{9*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{3*s:.1f}" opacity="{op}"/>')
    else:
        g.append(stroke(f"M{P(32,-262)} Q{P(52,-200)} {P(44,-150)}", 9*s, INK, op) + stroke(f"M{P(32,-262)} Q{P(52,-200)} {P(44,-150)}", 4*s, PAPER, op))
    return "".join(g)

def floor(y, x0=60, x1=1020, op=.7):
    return stroke(f"M{x0},{y} L{x1},{y}", 3, INK, op) + stroke(f"M{x0+40},{y+14} L{x1-200},{y+14}", 1.5, INK, op*.5)

def sc_smile(r):
    """घर आकर सबसे पहले मुस्कान उतारते हैं — entryway, a red smile hung on a coat hook, shoes still on."""
    g = []; base = 1760
    # wall line, skirting, floor boards
    g.append(floor(base)); g.append(stroke(f"M60,{base-40} L1020,{base-40}", 2, INK, .45))
    # door (open, right) with dark interior beyond
    dx = 760
    g.append(stroke(f"M{dx},{base} L{dx},{base-560} L{dx+220},{base-560} L{dx+220},{base}", 6))
    g.append(f'<path d="M{dx+4},{base-556} h212 v552 h-212 Z" fill="url(#hatch)" opacity=".75"/>')
    g.append(f'<path d="M{dx+4},{base-556} h212 v552 h-212 Z" fill="url(#hatch2)" opacity=".45"/>')
    g.append(stroke(f"M{dx},{base-560} L{dx-90},{base-520} L{dx-90},{base+30} L{dx},{base}", 5, INK, 1, PAPER))   # door leaf swung in
    g.append(f'<circle cx="{dx-70}" cy="{base-270}" r="7" fill="{INK}"/>')
    # keys on the floor-side table? a small shoe rack under the hooks with two pairs neatly kept
    rx = 140
    g.append(stroke(f"M{rx},{base-90} L{rx+250},{base-90} M{rx+10},{base-90} L{rx+10},{base} M{rx+240},{base-90} L{rx+240},{base} M{rx},{base-40} L{rx+250},{base-40}", 4))
    for k in range(2): g.append(stroke(f"M{rx+30+k*110},{base-92} q10,-26 40,-26 l30,0 q10,0 10,26 Z", 3, INK, .9, "url(#hatch2)"))
    # hook rail
    hy = base - 470
    g.append(stroke(f"M110,{hy} L470,{hy} L470,{hy+26} L110,{hy+26} Z", 4, INK, 1, "url(#hatch2)"))
    hooks = [160, 250, 340, 430]
    for hx in hooks: g.append(stroke(f"M{hx},{hy+26} l0,22 q0,16 14,10", 4))
    # coat on first hook, bag on last
    g.append(stroke(f"M160,{hy+50} Q118,{hy+70} 120,{hy+230} L200,{hy+236} Q204,{hy+80} 160,{hy+50} Z", 4, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M430,{hy+50} L404,{hy+130} M430,{hy+50} L456,{hy+130} M392,{hy+128} L468,{hy+128} L462,{hy+220} L398,{hy+220} Z", 4, INK, 1, PAPER))
    g.append(stroke(f"M404,{hy+160} L456,{hy+160}", 2, INK, .6))
    # THE RED SMILE: a smiling mask hung on hook 3 by its elastic
    sx, sy = 330, hy + 150
    g.append(stroke(f"M340,{hy+50} Q{sx-60},{sy-70} {sx-64},{sy-10} M340,{hy+50} Q{sx+60},{sy-70} {sx+64},{sy-10}", 2.2, INK, .85))
    mask = f"M{sx},{sy-78} C{sx+60},{sy-78} {sx+70},{sy-20} {sx+64},{sy+20} C{sx+56},{sy+70} {sx+24},{sy+92} {sx},{sy+92} C{sx-24},{sy+92} {sx-56},{sy+70} {sx-64},{sy+20} C{sx-70},{sy-20} {sx-60},{sy-78} {sx},{sy-78} Z"
    g.append(f'<g transform="rotate(-6 {sx} {sy})"><path d="{mask}" fill="{RED}" filter="url(#wash)"/>'
             + stroke(mask, 3.5)
             + f'<path d="M{sx-38},{sy-14} q12,-14 24,0 q-12,8 -24,0 Z M{sx+14},{sy-14} q12,-14 24,0 q-12,8 -24,0 Z" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
             + f'<path d="M{sx-36},{sy+26} Q{sx},{sy+70} {sx+36},{sy+26} Q{sx},{sy+48} {sx-36},{sy+26} Z" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
             + '</g>')
    # the figure, just let go of it, back half-turned to us, shoes still on
    g.append(figure(540, base - 2, 1.12, -1, "up"))
    g.append(stroke("M420,1380 q-12,-14 -26,-8 M428,1388 q-8,-18 -22,-18", 2, INK, .6))
    # a little drop of tiredness: shadow under him
    g.append(f'<ellipse cx="520" cy="{base+6}" rx="90" ry="10" fill="url(#hatch)" opacity=".6"/>')
    return "".join(g)

def sc_strings(r):
    """पहली बार 'ना' कहा — cut puppet strings, people walking away, red scissors at his feet."""
    g = []; base = 1770; cx = 540
    g.append(floor(base))
    # control bar (cross) up top
    by = 1060
    g.append(stroke(f"M{cx-170},{by} L{cx+170},{by} M{cx},{by-50} L{cx},{by+60} M{cx-70},{by+46} L{cx+70},{by+46}", 9))
    g.append(stroke(f"M{cx-170},{by} L{cx+170},{by}", 3, PAPER, .9))
    s = 1.15; top = base - 344 * s
    low = []
    hands = [(cx-170, by, cx-44*s, base-150*s), (cx+170, by, cx+44*s, base-150*s), (cx, by+60, cx+2, top), (cx-70, by+46, cx-40*s, base-262*s), (cx+70, by+46, cx+40*s, base-262*s)]
    for (x0, y0, x1, y1) in hands:
        cut = by + 170 + r.uniform(-30, 40)
        # upper piece: straight down from the bar, ends in a frayed cut
        ux = x0 + (x1 - x0) * .35
        g.append(stroke(f"M{x0},{y0} Q{(x0+ux)/2+r.uniform(-8,8):.0f},{(y0+cut)/2:.0f} {ux:.0f},{cut:.0f}", 2.4, INK, .9))
        g.append(stroke(f"M{ux:.0f},{cut:.0f} l-6,10 M{ux:.0f},{cut:.0f} l5,11 M{ux:.0f},{cut:.0f} l0,12", 1.4, INK, .8))
        # lower piece: limp, falls from the body and curls toward the floor (drawn after the figure)
        sw = 1 if x1 >= cx else -1
        low.append(stroke(f"M{x1:.0f},{y1:.0f} Q{x1+sw*70:.0f},{y1+30:.0f} {x1+sw*56:.0f},{min(base-6, y1+150):.0f} Q{x1+sw*10:.0f},{min(base-4, y1+220):.0f} {x1+sw*70:.0f},{min(base-2, y1+260):.0f}", 2.8, INK, .9))
    g.append(figure(cx, base - 2, s, 1, None, "hatch")); g.extend(low)
    # people walking away at both edges, smaller and fading
    for x, f, sc, op in ((140, -1, .62, .55), (240, -1, .7, .7), (930, 1, .66, .6), (1010, 1, .56, .45)):
        g.append(figure(x, base - 2, sc, f, None, "hatch2", op))
    for x, f in ((190, -1), (975, 1)):
        g.append(stroke(f"M{x},{base-170} l{-40*f},0 M{x},{base-150} l{-60*f},0", 2, INK, .35))   # motion marks
    # RED scissors on the floor, open
    sx, sy = cx + 190, base - 22
    sc = (f'<g transform="rotate(-28 {sx} {sy})">'
          f'<path d="M{sx},{sy} L{sx+150},{sy-44} Q{sx+156},{sy-40} {sx+150},{sy-34} L{sx+6},{sy+8} Z" fill="{RED}"/>'
          f'<path d="M{sx},{sy} L{sx+146},{sy+30} Q{sx+150},{sy+38} {sx+142},{sy+40} L{sx-4},{sy+8} Z" fill="{RED}"/>'
          f'<ellipse cx="{sx-44}" cy="{sy-22}" rx="34" ry="20" fill="none" stroke="{RED}" stroke-width="10"/>'
          f'<ellipse cx="{sx-44}" cy="{sy+26}" rx="34" ry="20" fill="none" stroke="{RED}" stroke-width="10"/>'
          f'<circle cx="{sx+2}" cy="{sy+4}" r="5" fill="{INK}"/></g>')
    g.append(f'<g filter="url(#wash)">{sc}</g>')
    g.append(f'<ellipse cx="{cx}" cy="{base+6}" rx="80" ry="9" fill="url(#hatch)" opacity=".6"/>')
    return "".join(g)

def sc_lines(r):
    """दूसरों की ग़लती पर 'चलता है', अपनी पर पूरी रात सज़ा — writing punishment lines on a long scroll at night, red pen."""
    g = []; base = 1760
    g.append(floor(base))
    # window with night + clock on wall
    g.append(stroke(f"M720,1060 L960,1060 L960,1330 L720,1330 Z M840,1060 L840,1330 M720,1195 L960,1195", 5))
    g.append(f'<path d="M724,1064 h232 v262 h-232 Z" fill="url(#hatch)" opacity=".6"/>')
    for _ in range(6): g.append(f'<circle cx="{r.uniform(735,945):.0f}" cy="{r.uniform(1075,1315):.0f}" r="3" fill="{PAPER}"/>')
    ccx, ccy = 300, 1130
    g.append(f'<circle cx="{ccx}" cy="{ccy}" r="62" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>')
    for k in range(12):
        a = math.radians(k*30); g.append(stroke(f"M{ccx+50*math.cos(a):.0f},{ccy+50*math.sin(a):.0f} L{ccx+56*math.cos(a):.0f},{ccy+56*math.sin(a):.0f}", 3))
    g.append(stroke(f"M{ccx},{ccy} L{ccx+30},{ccy+14} M{ccx},{ccy} L{ccx-4},{ccy-44}", 5))   # ~3 AM
    # low desk lamp glow (ink only)
    # long paper scroll from the desk, pooling on floor, full of the same line repeated
    dy = base - 230
    g.append(stroke(f"M300,{dy} L820,{dy} M330,{dy} L330,{base} M790,{dy} L790,{base}", 6))
    g.append(stroke(f"M300,{dy} L820,{dy} L820,{dy+18} L300,{dy+18} Z", 3, INK, 1, "url(#hatch2)"))
    scroll = f"M600,{dy-4} L760,{dy-4} Q840,{dy+30} 850,{dy+140} Q860,{base-40} 930,{base-20} Q1000,{base} 960,{base+30} L560,{base+30} Q520,{base+10} 560,{base-10} Q640,{base-20} 690,{dy+150} Q700,{dy+40} 600,{dy-4} Z"
    g.append(stroke(scroll, 3.5, INK, 1, PAPER))
    for i in range(8):   # written rows on the hanging part
        y = dy + 30 + i * 24; x0 = 700 + i*2; L = 120 + i * 8
        g.append(stroke(f"M{x0},{y} q10,-8 20,0 t20,0 t20,0 t20,0 t20,0 t20,0", 1.6, INK, .55))
    for i in range(3):
        y = base - 8 + i*12; g.append(stroke(f"M{600+i*30},{y} q10,-6 20,0 t20,0 t20,0 t20,0 t20,0 t20,0 t20,0 t20,0", 1.5, INK, .5))
    # the figure seated on a stool, hunched over the desk, writing
    fx = 520; sy = base - 150
    g.append(stroke(f"M{fx-60},{sy} L{fx+40},{sy} M{fx-50},{sy} L{fx-56},{base} M{fx+30},{sy} L{fx+36},{base}", 5))
    g.append(stroke(f"M{fx-40},{sy-4} Q{fx-70},{sy-120} {fx-10},{sy-230} Q{fx+40},{sy-262} {fx+90},{sy-220} L{fx+110},{sy-150} Q{fx+40},{sy-110} {fx+20},{sy-4} Z", 4.5, INK, 1, "url(#hatch)"))
    g.append(f'<ellipse cx="{fx+112}" cy="{sy-250}" rx="30" ry="34" fill="{PAPER}" stroke="{INK}" stroke-width="4.5" transform="rotate(30 {fx+112} {sy-250})"/>')
    g.append(stroke(f"M{fx+84},{sy-270} Q{fx+96},{sy-300} {fx+130},{sy-282} Q{fx+140},{sy-272} {fx+138},{sy-262} Q{fx+110},{sy-276} {fx+84},{sy-262} Z", 3, INK, 1, INK))
    # legs bent under desk
    g.append(stroke(f"M{fx+10},{sy} L{fx+110},{sy+10} L{fx+110},{base-14} L{fx+150},{base-6} M{fx-20},{sy+6} L{fx+80},{sy+30} L{fx+76},{base-10}", 5, INK, 1))
    # arm to paper + RED pen
    g.append(stroke(f"M{fx+60},{sy-200} Q{fx+150},{sy-120} {fx+190},{dy-6}", 9) + stroke(f"M{fx+60},{sy-200} Q{fx+150},{sy-120} {fx+190},{dy-6}", 4, PAPER))
    g.append(f'<path d="M{fx+186},{dy-4} L{fx+236},{dy-74} L{fx+248},{dy-66} L{fx+196},{dy+2} Z" fill="{RED}" stroke="{INK}" stroke-width="2" filter="url(#wash)"/>')
    # rows on the desk part of paper
    for i in range(3): g.append(stroke(f"M{610},{dy-8-i*0} l0,0", 1))
    # crumpled paper balls
    for (x, y) in ((420, base-14), (250, base-12), (980, base-60)):
        g.append(stroke(f"M{x-14},{y} q4,-16 16,-14 q14,0 12,14 q-2,12 -16,10 q-14,-2 -12,-10", 2.5, INK, .8))
    return "".join(g)

def sc_letters(r):
    """'कोई बात नहीं' कहने वालों के पास सबसे ज़्यादा बातें — a quiet figure beside a towering pile of unsent letters, one red envelope in hand."""
    g = []; base = 1770
    g.append(floor(base))
    # pile of envelopes, a mound bigger than him
    px, pw_, ph = 720, 260, 620
    rows = 30
    for i in range(rows):
        y = base - 12 - i * (ph / rows)
        w = pw_ * (1 - (i / rows) ** 1.6) + 40
        n = max(1, int(w / 34))
        for k in range(n):
            ex = px - w + 30 + k * ((2 * w - 60) / max(1, n - 1) if n > 1 else 0) + r.uniform(-10, 10); ey = y + r.uniform(-6, 6); a = r.uniform(-14, 14)
            env = f"M{ex-34:.0f},{ey-20:.0f} h68 v40 h-68 Z"
            g.append(f'<g transform="rotate({a:.0f} {ex:.0f} {ey:.0f})">' + stroke(env, 2.4, INK, .95, PAPER)
                     + stroke(f"M{ex-34:.0f},{ey-20:.0f} L{ex:.0f},{ey+2:.0f} L{ex+34:.0f},{ey-20:.0f}", 1.8, INK, .7) + '</g>')
    # a few envelopes slipping off the top
    for (x, y, a) in ((px + 70, base - ph - 50, 24), (px - 90, base - ph - 10, -30), (px + 300, base - 120, 70), (px + 250, base - 30, 8)):
        g.append(f'<g transform="rotate({a} {x} {y})">' + stroke(f"M{x-34},{y-20} h68 v40 h-68 Z", 2.4, INK, 1, PAPER) + stroke(f"M{x-34},{y-20} L{x},{y+2} L{x+34},{y-20}", 1.8, INK, .7) + '</g>')
    # chair + seated figure at left, profile facing right towards the pile, hands in lap
    cx = 230; seat = base - 190
    g.append(stroke(f"M{cx-80},{seat} L{cx+60},{seat} L{cx+60},{seat+16} L{cx-80},{seat+16} Z", 4, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M{cx-70},{seat+16} L{cx-74},{base} M{cx+50},{seat+16} L{cx+54},{base} M{cx-80},{seat} L{cx-96},{seat-230}", 5))
    g.append(stroke(f"M{cx-60},{seat-4} Q{cx-76},{seat-120} {cx-40},{seat-210} Q{cx},{seat-236} {cx+34},{seat-206} Q{cx+50},{seat-120} {cx+30},{seat-4} Z", 4.5, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{cx+20},{seat-6} L{cx+120},{seat-2} L{cx+124},{base-16} M{cx+10},{seat+10} L{cx+100},{seat+16} L{cx+100},{base-16}", 6, INK, 1))
    g.append(stroke(f"M{cx+92},{base-14} l44,0 M{cx+116},{base-16} l44,0", 7))
    g.append(f'<ellipse cx="{cx+8}" cy="{seat-246}" rx="30" ry="35" fill="{PAPER}" stroke="{INK}" stroke-width="4.5"/>')
    g.append(stroke(f"M{cx-22},{seat-250} Q{cx-22},{seat-290} {cx+10},{seat-284} Q{cx+38},{seat-280} {cx+36},{seat-256} Q{cx+16},{seat-268} {cx-4},{seat-262} Q{cx-14},{seat-258} {cx-22},{seat-236} Z", 3, INK, 1, INK))
    # arm resting forward to lap, holding the RED envelope
    g.append(stroke(f"M{cx+10},{seat-190} Q{cx+40},{seat-110} {cx+90},{seat-40}", 9) + stroke(f"M{cx+10},{seat-190} Q{cx+40},{seat-110} {cx+90},{seat-40}", 4, PAPER))
    ex, ey = cx + 120, seat - 40
    g.append(f'<g transform="rotate(-12 {ex} {ey})"><path d="M{ex-40},{ey-24} h80 v48 h-80 Z" fill="{RED}" filter="url(#wash)"/>'
             + stroke(f"M{ex-40},{ey-24} h80 v48 h-80 Z", 2.5) + stroke(f"M{ex-40},{ey-24} L{ex},{ey+4} L{ex+40},{ey-24}", 2, PAPER, .9) + '</g>')
    return "".join(g)

SCENES = {"umbrella": sc_umbrella, "phone": sc_phone, "tape": sc_tape, "candle": sc_candle, "bench": sc_bench, "calendar": sc_calendar,
          "smile": sc_smile, "strings": sc_strings, "lines": sc_lines, "letters": sc_letters}

SHIFT = {"smile": -90, "strings": -90, "lines": -90, "letters": -90}

# ---------- v3 helpers (30 Nov): bigger, bolder scenes ----------
def arm(p0, c, p1, s=1.0, op=1):
    """sleeved arm: thick ink outline with paper core."""
    d = f"M{p0} Q{c} {p1}"
    return stroke(d, 10*s, INK, op) + stroke(d, 4.5*s, PAPER, op)

def hand(x, y, s=1.0, op=1):
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{10*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{3*s:.1f}" opacity="{op}"/>'

def head(x, y, s=1.0, tilt=0, f=1):
    """faceless head with hair cap and ear, tilt in degrees."""
    return (f'<g transform="rotate({tilt} {x:.0f} {y:.0f})">'
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{25*s:.0f}" ry="{30*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{4*s:.1f}"/>'
            + stroke(f"M{x-25*s:.0f},{y-4*s:.0f} Q{x-24*s:.0f},{y-36*s:.0f} {x+2*s:.0f},{y-33*s:.0f} Q{x+28*s:.0f},{y-30*s:.0f} {x+26*s:.0f},{y-2*s:.0f} Q{x+12*s*f:.0f},{y-20*s:.0f} {x-6*s*f:.0f},{y-16*s:.0f} Q{x-18*s:.0f},{y-12*s:.0f} {x-25*s:.0f},{y+8*s:.0f} Z", 3*s, INK, 1, INK)
            + stroke(f"M{x-12*s*f:.0f},{y-2*s:.0f} q{-7*s*f:.0f},4 0,{13*s:.0f}", 2.5*s) + '</g>')

def sc_shadow(r):
    """उसका जवाब ज़रा देर से आया — he sits on the floor with a red-lit phone; his shadow on the wall grows into a giant."""
    g = []; base = 1690
    g.append(floor(base)); g.append(stroke(f"M60,{base-34} L1020,{base-34}", 2, INK, .4))
    # window, night, top right
    g.append(stroke("M780,1010 L980,1010 L980,1240 L780,1240 Z M880,1010 L880,1240 M780,1125 L980,1125", 5))
    g.append('<path d="M784,1014 h192 v222 h-192 Z" fill="url(#hatch)" opacity=".6"/>')
    g.append(f'<circle cx="935" cy="1060" r="22" fill="{PAPER}"/><circle cx="946" cy="1052" r="20" fill="url(#hatch)"/>')
    # THE SHADOW: huge, stretched, hunched, long fingers reaching forward
    shp = ('<ellipse cx="330" cy="1128" rx="92" ry="104"/><rect x="290" y="1200" width="80" height="40"/>'
           '<path d="M150,1700 Q110,1460 190,1300 Q240,1220 330,1214 Q430,1218 480,1290 Q520,1350 540,1420 Q560,1560 590,1700 Z"/>'
           '<path d="M420,1260 Q560,1200 690,1236 L700,1270 Q570,1250 450,1320 Z"/>')
    fingers = "".join(f'<path d="M680,{y0} Q{740+k*6},{y0-14+k*8} {790+k*8},{y0+6+k*16}" stroke="black" stroke-width="16" stroke-linecap="round" fill="none"/>' for k, y0 in enumerate((1236, 1248, 1260, 1270)))
    g.append(f'<mask id="shm"><rect width="{W}" height="{H}" fill="black"/><g fill="white">{shp}</g><g>{fingers.replace("black","white")}</g></mask>')
    g.append(f'<g mask="url(#shm)" filter="url(#wash)"><rect width="{W}" height="{H}" fill="url(#hatch)" opacity=".85"/><rect width="{W}" height="{H}" fill="url(#hatch2)" opacity=".6"/></g>')
    # the man, seated on the floor, side view facing right, knees up, phone at knees
    cx = 500; s = 1.25
    def P(dx, dy): return f"{cx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(stroke(f"M{P(-80,0)} Q{P(-100,-110)} {P(-70,-210)} Q{P(-40,-250)} {P(10,-236)} L{P(40,-120)} L{P(-10,0)} Z", 4.5*s, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{P(-20,-4)} L{P(80,-150)} L{P(120,-148)} L{P(138,-10)} L{P(176,-6)} M{P(-6,-40)} L{P(90,-160)}", 6*s, INK, 1, PAPER))
    g.append(stroke(f"M{P(130,-14)} q24,-2 50,6", 7*s))
    g.append(head(cx + 6*s, base - 270*s, s, 24, 1))
    g.append(arm(P(0, -222), P(40, -180), P(104, -176), s))
    # RED phone + glow on his face
    px, py = cx + 118*s, base - 186*s
    g.append(f'<ellipse cx="{px:.0f}" cy="{py-10:.0f}" rx="70" ry="50" fill="{RED}" opacity=".16" filter="url(#wash)"/>')
    g.append(f'<g transform="rotate(-30 {px:.0f} {py:.0f})"><rect x="{px-16:.0f}" y="{py-30:.0f}" width="32" height="58" rx="6" fill="{RED}" stroke="{INK}" stroke-width="3"/></g>')
    g.append(hand(px - 10, py + 10, s))
    # the waiting bubble: three dots, "typing..." that never ends
    bx, by_ = px + 150, py - 190
    g.append(stroke(f"M{bx-70},{by_-36} h140 q20,0 20,20 v32 q0,20 -20,20 h-96 l-26,22 l4,-22 h-22 q-20,0 -20,-20 v-32 q0,-20 20,-20 Z", 3.5, INK, 1, PAPER))
    for k in (-34, 0, 34): g.append(f'<circle cx="{bx+k}" cy="{by_}" r="8" fill="{INK}" opacity="{.35 if k else .6}"/>')
    # clock on floor-side table: late
    return "".join(g)

def sc_tea(r):
    """माफ़ी माँगनी थी, तो बस पहले से ज़्यादा ख़याल रखने लगे — he quietly sets a red cup of tea beside the one he hurt."""
    g = []; base = 1700
    g.append(floor(base))
    # window behind the table
    g.append(stroke("M610,1030 L930,1030 L930,1330 L610,1330 Z M770,1030 L770,1330 M610,1180 L930,1180", 5))
    g.append('<path d="M614,1034 h312 v292 h-312 Z" fill="url(#hatch2)" opacity=".35"/>')
    g.append(stroke("M590,1030 Q620,1170 590,1340 M950,1030 Q920,1170 950,1340", 3, INK, .7))   # curtains
    # table
    ty = base - 250
    g.append(stroke(f"M520,{ty} L1000,{ty} L1000,{ty+20} L520,{ty+20} Z", 4, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M550,{ty+20} L550,{base} M970,{ty+20} L970,{base}", 6))
    # seated person (the hurt one), facing the window, back to him, head resting on hand
    sx = 800; s = 1.2
    def Q(dx, dy): return f"{sx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(stroke(f"M{Q(-90,-160)} L{Q(40,-160)} M{Q(-80,-160)} L{Q(-84,0)} M{Q(30,-160)} L{Q(34,0)} M{Q(-90,-160)} L{Q(-104,-330)}", 5))
    g.append(stroke(f"M{Q(-70,-164)} Q{Q(-88,-280)} {Q(-50,-350)} Q{Q(-10,-376)} {Q(30,-344)} Q{Q(54,-270)} {Q(30,-164)} Z", 4.5*s, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M{Q(0,-160)} L{Q(70,-150)} L{Q(74,-12)} M{Q(-20,-150)} L{Q(56,-140)} L{Q(56,-12)}", 5*s, INK, 1, PAPER))
    g.append(head(sx - 2*s, base - 392*s, s, 18, 1))
    g.append(arm(Q(10, -330), Q(60, -290), Q(56, -250) if False else f"{sx+30*s:.0f},{ty-4:.0f}", s))   # elbow on table
    # him: standing at left, leaning a little, setting the cup down — never a word
    g.append(figure(360, base - 2, 1.38, 1, "reach", "hatch"))
    # RED cup with steam, on the table edge near the seated one
    cx, cy = 360 + 118*1.38, ty - 4
    cup = f"M{cx-6:.0f},{cy-62} L{cx+62:.0f},{cy-62} L{cx+54:.0f},{cy} L{cx+2:.0f},{cy} Z"
    g.append(f'<g filter="url(#wash)"><path d="{cup}" fill="{RED}"/></g>' + stroke(cup, 3))
    g.append(stroke(f"M{cx+62:.0f},{cy-50} q26,6 18,26 q-6,12 -22,8", 5, RED, 1))
    g.append(stroke(f"M{cx-20:.0f},{cy} L{cx+86:.0f},{cy}", 3))   # saucer
    for k in (12, 32, 50):
        g.append(stroke(f"M{cx+k:.0f},{cy-76} q-12,-24 0,-44 q12,-20 0,-44", 2.2, INK, .55))
    # a folded note left unsent on the floor near his feet (the apology he never said)
    nx, ny = 210, base - 12
    g.append(f'<g transform="rotate(-14 {nx} {ny})">' + stroke(f"M{nx-36},{ny-16} h72 v28 h-72 Z", 2.5, INK, .9, PAPER) + stroke(f"M{nx-26},{ny-4} q8,-6 16,0 t16,0 t16,0", 1.6, INK, .6) + '</g>')
    return "".join(g)

def sc_burden(r):
    """सबसे भारी बोझ, वो फ़ैसला जो हम लेते ही नहीं — at a fork in the road, bent under a red sack, not moving."""
    g = []; base = 1700; vx = 540
    hz = 1180
    g.append(stroke(f"M60,{hz} L1020,{hz}", 2, INK, .45))
    g.append(stroke(f"M200,{base+40} Q480,1520 560,1420 Q470,1300 300,{hz}", 4))
    g.append(stroke(f"M900,{base+40} Q700,1520 680,1420 Q760,1300 880,{hz}", 4))
    g.append(stroke(f"M620,1400 Q560,1300 420,{hz} M620,1400 Q680,1300 770,{hz}", 3.5))
    for (x, y) in ((560, 1330), (520, 1270), (480, 1220), (690, 1330), (725, 1270), (750, 1220)):
        g.append(stroke(f"M{x},{y} l{-8 if x < 620 else 8},-18", 3, INK, .5))
    g.append(stroke(f"M540,1440 L540,1410", 0.1))
    for k in range(4):
        t = k / 4
        g.append(stroke(f"M{620+20*k:.0f},{base+20-80*k:.0f} l{-4},-30", 4, INK, .5))
    g.append(stroke(f"M60,{hz} Q160,{hz-60} 260,{hz-10} M780,{hz-6} Q900,{hz-70} 1020,{hz-20}", 3, INK, .6))
    # signpost: two blank arrows
    sx = 880
    g.append(stroke(f"M{sx},{base-30} L{sx},{base-520}", 7))
    g.append(stroke(f"M{sx-6},{base-500} L{sx+170},{base-500} L{sx+200},{base-470} L{sx+170},{base-440} L{sx-6},{base-440} Z", 4, INK, 1, PAPER))
    g.append(stroke(f"M{sx+6},{base-420} L{sx-150},{base-420} L{sx-180},{base-390} L{sx-150},{base-360} L{sx+6},{base-360} Z", 4, INK, 1, PAPER))
    g.append(stroke(f"M{sx+30},{base-470} q20,-8 40,0 t40,0 M{sx-40},{base-390} q-20,-8 -40,0 t-40,0", 2, INK, .45))
    # him: bent forward, knees soft, carrying a red sack bigger than himself
    fx = 330; s = 1.1
    def P(dx, dy): return f"{fx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(stroke(f"M{P(-30,-150)} L{P(-46,-14)} L{P(-14,-14)} L{P(-4,-110)} L{P(10,-110)} L{P(24,-14)} L{P(54,-14)} L{P(30,-150)} Z", 4*s, INK, 1, PAPER))
    g.append(stroke(f"M{P(-50,-14)} Q{P(-56,0)} {P(-44,0)} L{P(-12,0)} L{P(-14,-14)} Z M{P(22,-14)} L{P(22,0)} L{P(64,0)} Q{P(66,-10)} {P(54,-14)} Z", 3.5*s, INK, 1, INK))
    torso = f"M{P(-34,-150)} L{P(36,-150)} Q{P(70,-210)} {P(84,-262)} L{P(20,-300)} Q{P(-30,-230)} {P(-34,-150)} Z"
    # sack first (behind torso)
    sk = f"M{P(-150,-260)} Q{P(-200,-420)} {P(-60,-520)} Q{P(60,-600)} {P(150,-500)} Q{P(210,-420)} {P(110,-300)} Q{P(20,-220)} {P(-60,-230)} Q{P(-130,-230)} {P(-150,-260)} Z"
    g.append(f'<path d="{sk}" fill="{PAPER}"/><g filter="url(#wash)"><path d="{sk}" fill="{RED}"/></g>')
    g.append(f'<path d="{sk}" fill="url(#rhatch)" opacity=".4"/>' + stroke(sk, 4))
    g.append(stroke(f"M{P(-40,-480)} Q{P(10,-500)} {P(60,-470)} M{P(-100,-380)} Q{P(-60,-400)} {P(-20,-372)}", 2.5, INK, .5))
    g.append(stroke(f"M{P(150,-500)} Q{P(176,-540)} {P(196,-520)} Q{P(186,-500)} {P(160,-496)}", 4))   # tied knot
    g.append(stroke(torso, 4*s, INK, 1, "url(#hatch)"))
    g.append(head(fx + 108*s, base - 286*s, s, 52, 1))
    # strap over shoulder + both hands gripping it at chest
    g.append(stroke(f"M{P(70,-260)} Q{P(40,-330)} {P(-10,-300)}", 6, INK))
    g.append(arm(P(60, -250), P(96, -200), P(66, -176), s))
    g.append(hand(fx + 64*s, base - 172*s, s))
    g.append(f'<ellipse cx="{fx+8}" cy="{base+8}" rx="120" ry="10" fill="url(#hatch)" opacity=".6"/>')
    return "".join(g)

def sc_sieve(r):
    """तारीफ़ पर शक, कमी पर फ़ौरन यक़ीन — praise slips fall through his sieve; the one red stone stays."""
    g = []; base = 1710; cx = 540; s = 1.42
    g.append(floor(base))
    # falling paper slips above (praise), tiny stars doodled on them
    slips = [(380, 1010, 20), (520, 960, -14), (660, 1030, 34), (470, 1110, -30), (610, 1150, 10), (720, 1110, -6), (400, 1190, 40)]
    for (x, y, a) in slips:
        g.append(f'<g transform="rotate({a} {x} {y})">' + stroke(f"M{x-30},{y-18} h60 v36 h-60 Z", 2.6, INK, .95, PAPER)
                 + stroke(f"M{x-6},{y-8} l4,8 l9,1 l-7,6 l2,9 l-8,-5 l-8,5 l2,-9 l-7,-6 l9,-1 Z", 1.6, INK, .7) + '</g>')
    # him, holding a big sieve at his waist with both hands
    g.append(figure(cx, base - 2, s, 1, None, "hatch"))
    sy = base - 190*s; rx, ry = 210, 58
    # slips that already fell through, lying below the sieve and drifting
    for (x, y, a) in ((360, base - 14, 8), (450, base - 8, -20), (700, base - 12, 26), (780, base - 10, -8), (610, base - 300, 50), (300, base - 220, -40)):
        g.append(f'<g transform="rotate({a} {x} {y})">' + stroke(f"M{x-28},{y-16} h56 v32 h-56 Z", 2.4, INK, .85, PAPER)
                 + stroke(f"M{x-6},{y-7} l4,7 l8,1 l-6,5 l2,8 l-8,-4 l-7,4 l2,-8 l-6,-5 l8,-1 Z", 1.4, INK, .6) + '</g>')
    # sieve: rim + mesh (clipped), drawn in front of him
    g.append(f'<clipPath id="mesh"><ellipse cx="{cx}" cy="{sy:.0f}" rx="{rx-6}" ry="{ry-6}"/></clipPath>')
    g.append(f'<ellipse cx="{cx}" cy="{sy:.0f}" rx="{rx}" ry="{ry}" fill="{PAPER}" opacity=".85"/>')
    mesh = "".join(stroke(f"M{x},{sy-ry:.0f} L{x},{sy+ry:.0f}", 1.3, INK, .6) for x in range(cx - rx, cx + rx, 14))
    mesh += "".join(stroke(f"M{cx-rx},{y:.0f} L{cx+rx},{y:.0f}", 1.3, INK, .6) for y in [sy - ry + k*12 for k in range(11)])
    g.append(f'<g clip-path="url(#mesh)">{mesh}</g>')
    g.append(f'<ellipse cx="{cx}" cy="{sy:.0f}" rx="{rx}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="7"/>')
    g.append(f'<path d="M{cx-rx},{sy:.0f} L{cx-rx+4},{sy+26:.0f} Q{cx},{sy+ry+40:.0f} {cx+rx-4},{sy+26:.0f} L{cx+rx},{sy:.0f}" fill="none" stroke="{INK}" stroke-width="5"/>')
    # THE RED STONE, caught in the mesh
    st = f"M{cx+10},{sy-34:.0f} Q{cx+58},{sy-40:.0f} {cx+62},{sy-8:.0f} Q{cx+60},{sy+18:.0f} {cx+16},{sy+18:.0f} Q{cx-30},{sy+16:.0f} {cx-34},{sy-8:.0f} Q{cx-30},{sy-34:.0f} {cx+10},{sy-34:.0f} Z"
    g.append(f'<g filter="url(#wash)"><path d="{st}" fill="{RED}"/></g>' + stroke(st, 3.5))
    g.append(stroke(f"M{cx-10},{sy-20:.0f} q14,-6 26,-2", 2, PAPER, .8))
    # hands on the rim
    for hx in (cx - rx + 10, cx + rx - 10):
        g.append(arm(f"{cx + (-40 if hx < cx else 40)*s:.0f},{base-262*s:.0f}", f"{hx + (40 if hx < cx else -40):.0f},{sy-70:.0f}", f"{hx:.0f},{sy-4:.0f}", s*.9))
        g.append(hand(hx, sy - 2, s))
    g.append(f'<ellipse cx="{cx}" cy="{base+6}" rx="90" ry="10" fill="url(#hatch)" opacity=".6"/>')
    return "".join(g)

SCENES.update({"shadow": sc_shadow, "tea": sc_tea, "burden": sc_burden, "sieve": sc_sieve})
SHIFT.update({"shadow": -40, "tea": -40, "burden": -40, "sieve": -40})

# ---------- v4 (30 Nov night): pg015–pg018 ----------
def red_fill(d, extra=""):
    return f'<path d="{d}" fill="{PAPER}"/><g filter="url(#wash)"><path d="{d}" fill="{RED}"/></g>' + stroke(d, 3.5) + extra

def chair(x, y, s=1.0, op=1):
    """empty folding chair seen from the front-back, feet at y."""
    def P(dx, dy): return f"{x+dx*s:.0f},{y+dy*s:.0f}"
    return (stroke(f"M{P(-34,-150)} L{P(34,-150)} L{P(34,-96)} L{P(-34,-96)} Z", 3*s, INK, op, "url(#hatch2)")
            + stroke(f"M{P(-38,-70)} L{P(38,-70)}", 5*s, INK, op)
            + stroke(f"M{P(-32,-150)} L{P(-36,0)} M{P(32,-150)} L{P(36,0)} M{P(-34,-70)} L{P(-20,0)} M{P(34,-70)} L{P(22,0)}", 3*s, INK, op))

def seated_back(x, base, s=1.0, f=1):
    """figure seated on a low wall, back three-quarter to viewer, shoulders dropped, looking down at its lap."""
    def P(dx, dy): return f"{x+dx*s*f:.0f},{base+dy*s:.0f}"
    g = [stroke(f"M{P(-10,-150)} L{P(70,-146)} L{P(78,-14)} L{P(104,-12)} M{P(-6,-120)} L{P(50,-118)} L{P(54,-14)} L{P(80,-12)}", 5*s, INK, 1, "url(#hatch2)")]
    g.append(stroke(f"M{P(-44,-150)} Q{P(-58,-260)} {P(-20,-330)} Q{P(14,-350)} {P(40,-326)} Q{P(56,-250)} {P(36,-150)} Z", 4.5*s, INK, 1, "url(#hatch)"))
    g.append(head(x + 18*s*f, base - 364*s, s, 34*f, f))
    g.append(arm(P(24, -318), P(54, -250), P(60, -190), s))
    return "".join(g)

def sc_tincan(r):
    """हर बार पहला मैसेज मेरा ही गया — he speaks into a red tin-can phone; the other can lies in the grass, string slack."""
    g = []; base = 1700
    g.append(floor(base)); g.append(stroke(f"M60,{base-40} Q300,{base-52} 560,{base-44} T1020,{base-50}", 2, INK, .35))
    for _ in range(46):
        x = r.uniform(70, 1010); h = r.uniform(10, 24)
        g.append(stroke(f"M{x:.0f},{base} l{r.uniform(-6,6):.0f},{-h:.0f}", 1.8, INK, .55))
    # a low wall on the right; the other one sits on it, back turned, lost in their own screen
    g.append(stroke(f"M720,{base} L720,{base-130} L1000,{base-130} L1000,{base}", 4.5, INK, 1, "url(#hatch2)"))
    for y in range(base-110, base, 34): g.append(stroke(f"M724,{y} L996,{y}", 1.5, INK, .5))
    g.append(seated_back(800, base - 130 + 150*0.95, 0.95, 1))
    g.append(f'<ellipse cx="905" cy="{base-312}" rx="40" ry="26" fill="{PAPER}" opacity=".0"/>')
    # their tin can, ink only, tipped over in the grass below the wall
    cx2, cy2 = 640, base - 18
    g.append(f'<g transform="rotate(-78 {cx2} {cy2})">' + stroke(f"M{cx2-22},{cy2-34} L{cx2-22},{cy2+20} Q{cx2},{cy2+30} {cx2+22},{cy2+20} L{cx2+22},{cy2-34}", 3.5, INK, 1, PAPER)
             + f'<ellipse cx="{cx2}" cy="{cy2-34}" rx="22" ry="8" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>' + '</g>')
    # him on the left, can to his mouth
    fx = 250; s = 1.38
    g.append(figure(fx, base - 2, s, 1, None, "hatch"))
    def P(dx, dy): return f"{fx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(arm(P(30, -262), P(70, -240), P(40, -282), s))
    # the RED can, held at his face
    kx, ky = fx + 34*s, base - 300*s
    can = f"M{kx-4:.0f},{ky-40:.0f} L{kx+48:.0f},{ky-46:.0f} L{kx+52:.0f},{ky+16:.0f} L{kx:.0f},{ky+22:.0f} Z"
    g.append(red_fill(can))
    g.append(f'<ellipse cx="{kx+50:.0f}" cy="{ky-15:.0f}" rx="9" ry="31" fill="{RED}" stroke="{INK}" stroke-width="3"/>')
    for k in (-20, 0): g.append(stroke(f"M{kx+2:.0f},{ky+k:.0f} L{kx+50:.0f},{ky+k-4:.0f}", 1.6, PAPER, .7))
    g.append(hand(kx + 8, ky + 18, s))
    # the string: taut out of his can, then dropping slack to the fallen can
    sx0, sy0 = kx + 58, ky - 14
    g.append(stroke(f"M{sx0:.0f},{sy0:.0f} Q{(sx0+620)/2:.0f},{sy0+120:.0f} 560,{base-60} Q600,{base-6} {cx2-30},{base-14}", 2.6, INK, .9))
    # three little sound-marks leaving his can: he keeps talking
    for k, (dx, dy) in enumerate(((84, -60), (104, -30), (90, 4))):
        g.append(stroke(f"M{kx+dx:.0f},{ky+dy:.0f} q10,-8 18,0", 2.4, INK, .55))
    g.append(f'<ellipse cx="{fx+10}" cy="{base+6}" rx="110" ry="10" fill="url(#hatch)" opacity=".6"/>')
    return "".join(g)

def sc_sunbrella(r):
    """अच्छा वक़्त आते ही डर — a clear, sunny day; he walks under an open red umbrella, glancing up."""
    g = []; base = 1700
    # sun, top right of the drawing area
    sx, sy = 860, 1060
    g.append(f'<circle cx="{sx}" cy="{sy}" r="58" fill="{PAPER}" stroke="{INK}" stroke-width="4.5"/>')
    for k in range(14):
        a = 2*math.pi*k/14 + .2; r0, r1 = 78, 78 + (34 if k % 2 else 52)
        g.append(stroke(f"M{sx+r0*math.cos(a):.0f},{sy+r0*math.sin(a):.0f} L{sx+r1*math.cos(a):.0f},{sy+r1*math.sin(a):.0f}", 3.5, INK, .85))
    # birds, open sky
    for (bx, by) in ((180, 1070), (240, 1040), (300, 1095)):
        g.append(stroke(f"M{bx-16},{by} q8,-10 16,0 q8,-10 16,0", 2.6, INK, .8))
    # park path + grass, a tree, a lamp post: an ordinary good afternoon
    g.append(floor(base))
    g.append(stroke(f"M60,{base-36} L1020,{base-36}", 1.6, INK, .35))
    tx = 860
    g.append(stroke(f"M{tx-14},{base} Q{tx-6},{base-160} {tx-18},{base-300} M{tx+14},{base} Q{tx+8},{base-160} {tx+20},{base-300}", 4.5))
    crown = f"M{tx-150},{base-300} Q{tx-180},{base-420} {tx-80},{base-460} Q{tx-30},{base-540} {tx+60},{base-490} Q{tx+170},{base-470} {tx+150},{base-360} Q{tx+170},{base-280} {tx+60},{base-280} Q{tx},{base-250} {tx-60},{base-280} Q{tx-140},{base-260} {tx-150},{base-300} Z"
    g.append(stroke(crown, 4, INK, 1, "url(#hatch2)"))
    g.append(f'<ellipse cx="{tx+30}" cy="{base+4}" rx="170" ry="14" fill="url(#hatch)" opacity=".55"/>')
    for _ in range(40):
        x = r.uniform(70, 1010); h = r.uniform(8, 20)
        g.append(stroke(f"M{x:.0f},{base} l{r.uniform(-5,5):.0f},{-h:.0f}", 1.6, INK, .5))
    for (fx_, fy_) in ((150, base-6), (700, base-4), (1000, base-6)):
        g.append(stroke(f"M{fx_},{fy_} l0,-34", 2.4) + f'<circle cx="{fx_}" cy="{fy_-40}" r="9" fill="{PAPER}" stroke="{INK}" stroke-width="2.6"/>')
    # him: walking right, umbrella up, head tilted up at the sky
    fx = 430; s = 1.3
    def P(dx, dy): return f"{fx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(figure(fx, base - 2, s, 1, "up", "hatch"))
    # head tilted back (over the figure's head)
    g.append(head(fx + 4*s, base - 312*s, s, -22, 1))
    hx, hy = fx + 79*s, base - 338*s
    top = (fx + 40*s, base - 520*s)
    g.append(stroke(f"M{hx:.0f},{hy+30:.0f} L{top[0]:.0f},{top[1]:.0f}", 5))
    g.append(stroke(f"M{hx:.0f},{hy+30:.0f} q0,22 -16,22 q-12,0 -12,-12", 5))
    cx, cy = top[0], top[1] + 14
    can = (f"M{cx-230:.0f},{cy+90:.0f} Q{cx-200:.0f},{cy-40:.0f} {cx:.0f},{cy-50:.0f} Q{cx+200:.0f},{cy-40:.0f} {cx+230:.0f},{cy+90:.0f} "
           f"Q{cx+190:.0f},{cy+70:.0f} {cx+150:.0f},{cy+92:.0f} Q{cx+110:.0f},{cy+70:.0f} {cx+75:.0f},{cy+94:.0f} Q{cx+38:.0f},{cy+72:.0f} {cx:.0f},{cy+96:.0f} "
           f"Q{cx-38:.0f},{cy+72:.0f} {cx-75:.0f},{cy+94:.0f} Q{cx-110:.0f},{cy+70:.0f} {cx-150:.0f},{cy+92:.0f} Q{cx-190:.0f},{cy+70:.0f} {cx-230:.0f},{cy+90:.0f} Z")
    ribs = "".join(stroke(f"M{cx:.0f},{cy-50:.0f} Q{cx+k*0.6:.0f},{cy+10:.0f} {cx+k:.0f},{cy+94:.0f}", 2.2, INK, .55) for k in (-150, -75, 75, 150))
    g.append(red_fill(can, ribs))
    g.append(stroke(f"M{cx:.0f},{cy-50:.0f} l0,-24", 5))
    # his shadow on the dry ground (no rain anywhere)
    g.append(f'<ellipse cx="{fx+20}" cy="{base+6}" rx="200" ry="14" fill="url(#hatch)" opacity=".6"/>')
    return "".join(g)

def sc_doorstep(r):
    """अब कोई नहीं कहता 'पहुँचकर बता देना' — night, his own door, he still looks at his (red) phone."""
    g = []; base = 1700
    # night sky marks: moon + a few stars
    g.append(f'<circle cx="200" cy="1060" r="40" fill="{PAPER}" stroke="{INK}" stroke-width="4"/><circle cx="218" cy="1050" r="36" fill="url(#hatch)" opacity=".9"/>')
    for (x, y) in ((330, 1030), (420, 1100), (120, 1160), (520, 1050)):
        g.append(stroke(f"M{x-9},{y} L{x+9},{y} M{x},{y-9} L{x},{y+9}", 2.2, INK, .7))
    # building wall with door at right
    g.append(stroke(f"M640,{base} L640,1010 M640,1010 L1040,1010", 4.5))
    for y in range(1040, base, 38):
        off = 0 if (y // 38) % 2 else 40
        g.append(stroke(f"M646,{y} L1030,{y}", 1.2, INK, .35))
        for x in range(660 + off, 1030, 80): g.append(stroke(f"M{x},{y} l0,38", 1.2, INK, .3))
    dx0, dx1, dtop = 760, 960, 1240
    g.append(f'<rect x="{dx0}" y="{dtop}" width="{dx1-dx0}" height="{base-60-dtop}" fill="{PAPER}"/>')
    g.append(stroke(f"M{dx0},{base-60} L{dx0},{dtop} L{dx1},{dtop} L{dx1},{base-60}", 6, INK, 1))
    g.append(f'<path d="M{dx0+16},{dtop+16} h{dx1-dx0-32} v{base-60-dtop-16} h-{dx1-dx0-32} Z" fill="url(#hatch)" opacity=".85"/>')
    g.append(stroke(f"M{dx0+30},{dtop+40} h{dx1-dx0-60} v120 h-{dx1-dx0-60} Z M{dx0+30},{dtop+200} h{dx1-dx0-60} v180 h-{dx1-dx0-60} Z", 2.5, INK, .8))
    g.append(f'<circle cx="{dx0+30}" cy="{dtop+250}" r="8" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    # steps
    g.append(stroke(f"M700,{base-60} L1020,{base-60} L1020,{base-30} L700,{base-30} Z M670,{base-30} L1040,{base-30} L1040,{base} L670,{base} Z", 4, INK, 1, PAPER))
    # lamp above the door: the only light, a small hatched cone
    g.append(stroke(f"M860,1150 L860,1200 M830,1200 L890,1200 L878,1222 L842,1222 Z", 4))
    g.append(f'<path d="M842,1222 L878,1222 L960,1430 L760,1430 Z" fill="url(#hatch2)" opacity=".18"/>')
    g.append(floor(base, 60, 1040))
    # him: standing on the pavement just short of the steps, facing the door side, head bowed to the phone
    fx = 500; s = 1.36
    def P(dx, dy): return f"{fx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(figure(fx, base - 2, s, 1, None, "hatch"))
    # bag strap and bag on the far hip
    g.append(stroke(f"M{P(-28,-268)} L{P(36,-170)}", 6))
    g.append(stroke(f"M{P(-74,-196)} q-10,70 8,80 h40 q12,-8 6,-80 Z", 4, INK, 1, PAPER) + stroke(f"M{P(-70,-160)} h40", 2.5, INK, .7))
    g.append(head(fx + 10*s, base - 306*s, s, 38, 1))
    g.append(arm(P(30, -262), P(58, -220), P(44, -206), s))
    # the RED phone, screen up, held at chest
    px, py = fx + 50*s, base - 222*s
    g.append(f'<ellipse cx="{px:.0f}" cy="{py-40:.0f}" rx="58" ry="40" fill="{RED}" opacity=".14" filter="url(#wash)"/>')
    g.append(f'<g transform="rotate(-18 {px:.0f} {py:.0f})">' + red_fill(f"M{px-17:.0f},{py-30:.0f} h34 v60 h-34 Z") + '</g>')
    g.append(hand(px - 6, py + 18, s))
    # the key, still in his other hand
    g.append(stroke(f"M{P(-46,-150)} l-10,22 M{P(-52,-142)} l8,4", 3))
    g.append(f'<ellipse cx="{fx+6}" cy="{base+6}" rx="100" ry="10" fill="url(#hatch)" opacity=".6"/>')
    return "".join(g)

def sc_trophy(r):
    """मेरी हार पर सबने फ़ोन किया, जीत पर… — a small stage, a red trophy raised, rows of empty chairs."""
    g = []; base = 1700
    # stage at the back
    sy = 1330
    g.append(stroke(f"M180,{sy} L900,{sy} L940,{sy+60} L140,{sy+60} Z", 4.5, INK, 1, PAPER))
    g.append(f'<path d="M140,{sy+60} L940,{sy+60} L940,{sy+120} L140,{sy+120} Z" fill="url(#hatch)" opacity=".8"/>' + stroke(f"M140,{sy+60} L940,{sy+60} L940,{sy+120} L140,{sy+120} Z", 4.5))
    # curtain edges
    g.append(stroke("M120,1010 Q170,1200 140,1390 M960,1010 Q910,1200 940,1390", 4))
    g.append('<path d="M60,1010 L120,1010 Q170,1200 140,1390 L60,1390 Z M1020,1010 L960,1010 Q910,1200 940,1390 L1020,1390 Z" fill="url(#hatch2)" opacity=".7"/>')
    for x in (80, 100): g.append(stroke(f"M{x},1020 Q{x+30},1200 {x+10},1380", 1.6, INK, .5))
    for x in (1000, 980): g.append(stroke(f"M{x},1020 Q{x-30},1200 {x-10},1380", 1.6, INK, .5))
    # spotlight cone onto him
    g.append('<path d="M500,920 L580,920 L700,1360 L380,1360 Z" fill="url(#hatch2)" opacity=".15"/>')
    # him on stage, trophy up
    fx = 540; s = 1.0
    g.append(figure(fx, sy + 28, s, 1, "up", "hatch"))
    hx, hy = fx + 79*s, sy + 28 - 338*s
    cup = f"M{hx-34:.0f},{hy-96:.0f} L{hx+34:.0f},{hy-96:.0f} Q{hx+30:.0f},{hy-40:.0f} {hx+6:.0f},{hy-30:.0f} L{hx+6:.0f},{hy-14:.0f} L{hx+20:.0f},{hy-6:.0f} L{hx-20:.0f},{hy-6:.0f} L{hx-6:.0f},{hy-14:.0f} L{hx-6:.0f},{hy-30:.0f} Q{hx-30:.0f},{hy-40:.0f} {hx-34:.0f},{hy-96:.0f} Z"
    handles = stroke(f"M{hx-32:.0f},{hy-86:.0f} q-24,4 -16,30 q6,12 18,8 M{hx+32:.0f},{hy-86:.0f} q24,4 16,30 q-6,12 -18,8", 4, RED)
    g.append(handles + red_fill(cup))
    g.append(hand(hx, hy, s))
    for k, a in enumerate((-60, -30, 30, 60)):
        t = math.radians(a - 90)
        g.append(stroke(f"M{hx+60*math.cos(t):.0f},{hy-60+60*math.sin(t):.0f} l{18*math.cos(t):.0f},{18*math.sin(t):.0f}", 2.6, INK, .7))
    # rows of empty chairs, nearest row biggest
    for row, (y, sc, xs) in enumerate(((1640, .8, range(210, 900, 98)), (1770, .95, range(160, 960, 116)))):
        for x in xs: g.append(chair(x, y + (row * 0), sc))
    return "".join(g)

SCENES.update({"tincan": sc_tincan, "sunbrella": sc_sunbrella, "doorstep": sc_doorstep, "trophy": sc_trophy})
SHIFT.update({"tincan": -40, "sunbrella": -10, "doorstep": -40, "trophy": -80})

# ---------- v5 (1 Dec): pg019–pg022, perspective + interiors ----------
def poster_wall(x0, y0, x1, y1, op=.35):
    return "".join(stroke(f"M{x0},{y} L{x1},{y}", 1.2, INK, op) for y in range(y0, y1, 34))

def sc_platform(r):
    """विदा करते वक़्त जो सबसे कम बोलता है — empty platform in perspective, the train already a dot, he still waves a red handkerchief."""
    g = []; VP = (930, 1215)
    def lerp(a, b, t): return (a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t)
    # canopy roof + its underside hatching
    roofL, roofR = (40, 985), (VP[0]-20, VP[1]-70)
    g.append(stroke(f"M{roofL[0]},{roofL[1]} L{roofR[0]},{roofR[1]}", 5))
    g.append(stroke(f"M{roofL[0]},{roofL[1]+34} L{roofR[0]},{roofR[1]+8}", 3, INK, .8))
    g.append(f'<path d="M{roofL[0]},{roofL[1]} L{roofR[0]},{roofR[1]} L{roofR[0]},{roofR[1]+8} L{roofL[0]},{roofL[1]+34} Z" fill="url(#hatch2)" opacity=".8"/>')
    # platform edge (front) and the back line where pillars stand
    edgeA = (40, 1700); backA = (40, 1470)
    g.append(stroke(f"M{edgeA[0]},{edgeA[1]} L{VP[0]},{VP[1]}", 5))
    g.append(stroke(f"M{edgeA[0]},{edgeA[1]+22} L{VP[0]},{VP[1]+4}", 2.5, INK, .7))
    g.append(f'<path d="M{edgeA[0]},{edgeA[1]} L{VP[0]},{VP[1]} L{VP[0]},{VP[1]+4} L{edgeA[0]},{edgeA[1]+22} Z" fill="url(#hatch)" opacity=".7"/>')
    # yellow-line dashes near the edge (ink)
    for k in range(14):
        t0 = k/14; t1 = t0 + .03
        a = lerp((60, 1668), VP, t0); b = lerp((60, 1668), VP, t1)
        g.append(stroke(f"M{a[0]:.0f},{a[1]:.0f} L{b[0]:.0f},{b[1]:.0f}", 3, INK, .45))
    # pillars, getting smaller toward the vanishing point
    for t in (.36, .58, .74, .85):
        top = lerp(roofL, roofR, t); bot = lerp(backA, VP, t)
        w = 18*(1-t) + 4
        g.append(stroke(f"M{top[0]-w:.0f},{top[1]+30*(1-t):.0f} L{bot[0]-w:.0f},{bot[1]:.0f} M{top[0]+w:.0f},{top[1]+30*(1-t):.0f} L{bot[0]+w:.0f},{bot[1]:.0f}", 3.5*(1-t)+1.5))
        g.append(f'<path d="M{top[0]-w:.0f},{top[1]+30*(1-t):.0f} L{bot[0]-w:.0f},{bot[1]:.0f} L{bot[0]-w*.2:.0f},{bot[1]:.0f} L{top[0]-w*.2:.0f},{top[1]+30*(1-t):.0f} Z" fill="url(#hatch2)" opacity=".7"/>')
    # a bench under the canopy, empty
    b0 = lerp(backA, VP, .44); b1 = lerp(backA, VP, .52)
    g.append(stroke(f"M{b0[0]:.0f},{b0[1]-60:.0f} L{b1[0]:.0f},{b1[1]-52:.0f} M{b0[0]:.0f},{b0[1]-40:.0f} L{b1[0]:.0f},{b1[1]-34:.0f} M{b0[0]+8:.0f},{b0[1]-40:.0f} l0,40 M{b1[0]-8:.0f},{b1[1]-34:.0f} l0,34", 3.5))
    # station board hanging from the roof (blank, just ruled lines)
    sb = lerp(roofL, roofR, .66)
    g.append(stroke(f"M{sb[0]-10:.0f},{sb[1]+30:.0f} l0,30 M{sb[0]+70:.0f},{sb[1]+20:.0f} l0,34", 2.5))
    g.append(stroke(f"M{sb[0]-30:.0f},{sb[1]+60:.0f} L{sb[0]+92:.0f},{sb[1]+52:.0f} L{sb[0]+92:.0f},{sb[1]+96:.0f} L{sb[0]-30:.0f},{sb[1]+104:.0f} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M{sb[0]-14:.0f},{sb[1]+78:.0f} L{sb[0]+74:.0f},{sb[1]+73:.0f} M{sb[0]-14:.0f},{sb[1]+90:.0f} L{sb[0]+50:.0f},{sb[1]+86:.0f}", 2.2, INK, .6))
    # rails + sleepers converging
    for xs in (300, 640):
        g.append(stroke(f"M{xs},1745 L{VP[0]},{VP[1]+6}", 3.5))
    for k in range(18):
        t = 1 - (k/18)**.6
        a = lerp((300, 1745), (VP[0], VP[1]+6), 1-t); b = lerp((640, 1745), (VP[0], VP[1]+6), 1-t)
        if a[1] > 1735: continue
        g.append(stroke(f"M{a[0]-6:.0f},{a[1]:.0f} L{b[0]+6:.0f},{b[1]:.0f}", 2.5*t+.8, INK, .7))
    # overhead wire + poles on the far side
    for t in (.15, .45, .7):
        p = lerp((1060, 1745), (VP[0]+20, VP[1]), t); h = 560*(1-t)+60
        g.append(stroke(f"M{p[0]:.0f},{p[1]:.0f} l0,{-h:.0f} M{p[0]:.0f},{p[1]-h+16:.0f} l{-60*(1-t)-10:.0f},0", 3*(1-t)+1.2))
    g.append(stroke(f"M1050,{1745-560*.85-60} Q980,1080 {VP[0]+10},{VP[1]-40}", 1.6, INK, .6))
    # the train: already tiny, its back end at the vanishing point
    tx, ty = VP[0]-8, VP[1]-34
    g.append(stroke(f"M{tx-26},{ty} L{tx+26},{ty} L{tx+26},{ty+40} L{tx-26},{ty+40} Z", 2.5, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{tx-14},{ty+8} h28", 2, PAPER, .9))
    for k in range(3): g.append(stroke(f"M{tx-36-k*16},{ty+10+k*8} l-26,{k*2}", 1.6, INK, .45))
    # him at the platform edge, arm up, waving
    fx = 210; s = 1.32; base = 1600
    g.append(f'<ellipse cx="{fx+8}" cy="{base+6}" rx="96" ry="10" fill="url(#hatch)" opacity=".55"/>')
    g.append(figure(fx, base, s, 1, "up", "hatch"))
    g.append(head(fx + 6*s, base - 312*s, s, 10, 1))
    hx, hy = fx + 79*s, base - 338*s
    # the RED handkerchief, flying from his hand toward the train
    hk = (f"M{hx+4:.0f},{hy-8:.0f} Q{hx+40:.0f},{hy-40:.0f} {hx+92:.0f},{hy-26:.0f} Q{hx+120:.0f},{hy-20:.0f} {hx+140:.0f},{hy-44:.0f} "
          f"Q{hx+132:.0f},{hy+4:.0f} {hx+96:.0f},{hy+16:.0f} Q{hx+52:.0f},{hy+26:.0f} {hx+10:.0f},{hy+10:.0f} Z")
    g.append(red_fill(hk, stroke(f"M{hx+40:.0f},{hy-14:.0f} Q{hx+80:.0f},{hy-6:.0f} {hx+118:.0f},{hy-20:.0f}", 1.8, PAPER, .7)))
    g.append(hand(hx, hy, s))
    for k, rr in enumerate((40, 62)):
        g.append(stroke(f"M{hx-rr*.9:.0f},{hy-rr*.2:.0f} Q{hx-rr*.6:.0f},{hy-rr*1.1:.0f} {hx+rr*.1:.0f},{hy-rr*1.25:.0f}", 2.2, INK, .5))
    # a dropped platform ticket at his feet
    g.append(f'<g transform="rotate(14 {fx-110} {base-6})">' + stroke(f"M{fx-130},{base-16} h44 v22 h-44 Z", 2.5, INK, .9, PAPER) + '</g>')
    return "".join(g)

def sc_udhaar(r):
    """उधार देते वक़्त मैं अच्छा दोस्त था — a street; he stands with an open palm, the friend walks off, red wallet in back pocket; a crack runs between them."""
    g = []; base = 1700
    # shops behind: one rolled-down shutter, one chai stall with two stools
    g.append(stroke(f"M60,{base-430} L1020,{base-430}", 3.5, INK, .8))
    g.append(stroke(f"M80,{base-430} L80,{base} M420,{base-430} L420,{base}", 3.5, INK, .8))
    for y in range(base-410, base-40, 18): g.append(stroke(f"M90,{y} L410,{y}", 1.4, INK, .45))
    g.append(stroke(f"M90,{base-40} L410,{base-40} M230,{base-40} l0,-14 h40 l0,14", 3, INK, .8))
    # chai stall (right back)
    g.append(stroke(f"M640,{base-430} L640,{base-170} M1000,{base-430} L1000,{base-170}", 3.5, INK, .8))
    g.append(stroke(f"M620,{base-430} Q700,{base-380} 760,{base-430} Q820,{base-380} 880,{base-430} Q940,{base-380} 1020,{base-430}", 3.5, INK, .9))
    for k in range(4): g.append(stroke(f"M{690+k*80},{base-330} l0,60", 2, INK, .5) + f'<circle cx="{690+k*80}" cy="{base-262}" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
    g.append(floor(base))
    # crack in the pavement, from between them
    crack = "M520,{b} L500,{b2} L530,{b3} L505,{b4} L522,{b5}".format(b=base, b2=base+14, b3=base+26, b4=base+36, b5=base+48)
    g.append(stroke(f"M470,{base} L488,{base-10} L460,{base-22} L492,{base-34} L470,{base-46} L496,{base-58}", 3.5, INK, .9))
    g.append(stroke(crack, 3, INK, .8))
    # him (left): palm open, reaching out, a step forward
    fx = 270; s = 1.34
    def P(dx, dy): return f"{fx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(f'<ellipse cx="{fx+10}" cy="{base+6}" rx="100" ry="10" fill="url(#hatch)" opacity=".55"/>')
    g.append(figure(fx, base - 2, s, 1, "reach", "hatch"))
    g.append(head(fx + 6*s, base - 312*s, s, 6, 1))
    px, py = fx + 112*s, base - 236*s
    g.append(stroke(f"M{px-6:.0f},{py-4:.0f} q18,-12 30,-4 M{px+2:.0f},{py+6:.0f} q18,-6 28,2", 2.6))
    # the friend (right): walking away, hands in pockets, shoulders up, slight stride
    gx = 780; t = 1.28
    def Q(dx, dy): return f"{gx+dx*t:.0f},{base+dy*t:.0f}"
    g.append(f'<ellipse cx="{gx+10}" cy="{base+6}" rx="96" ry="10" fill="url(#hatch)" opacity=".55"/>')
    g.append(stroke(f"M{Q(-30,-150)} L{Q(-48,-14)} L{Q(-22,-14)} L{Q(-6,-118)} L{Q(4,-118)} L{Q(26,-14)} L{Q(52,-14)} L{Q(30,-150)} Z", 4*t, INK, 1, PAPER))
    g.append(stroke(f"M{Q(-54,-14)} Q{Q(-58,0)} {Q(-48,0)} L{Q(-18,0)} L{Q(-20,-14)} Z M{Q(24,-14)} L{Q(24,0)} L{Q(60,0)} Q{Q(62,-10)} {Q(50,-14)} Z", 3.5*t, INK, 1, INK))
    g.append(stroke(f"M{Q(-34,-268)} Q{Q(-48,-230)} {Q(-44,-140)} L{Q(44,-140)} Q{Q(48,-230)} {Q(34,-268)} Q{Q(0,-282)} {Q(-34,-268)} Z", 4*t, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M{Q(-7,-284)} L{Q(-7,-270)} M{Q(9,-284)} L{Q(9,-270)}", 4*t))
    hx2, hy2 = gx + 2*t, base - 312*t
    g.append(f'<ellipse cx="{hx2:.0f}" cy="{hy2:.0f}" rx="{25*t:.0f}" ry="{30*t:.0f}" fill="{INK}" stroke="{INK}" stroke-width="{4*t:.1f}"/>')
    g.append(stroke(f"M{hx2-25*t:.0f},{hy2+4*t:.0f} q-7,-4 -6,10 M{hx2+25*t:.0f},{hy2+4*t:.0f} q7,-4 6,10", 3*t))
    g.append(stroke(f"M{hx2-20*t:.0f},{hy2+22*t:.0f} Q{hx2:.0f},{hy2+34*t:.0f} {hx2+20*t:.0f},{hy2+22*t:.0f}", 2*t, PAPER, .5))
    g.append(arm(Q(-34, -262), Q(-50, -210), Q(-30, -160), t) + arm(Q(32, -262), Q(48, -210), Q(30, -160), t))
    g.append(stroke(f"M{Q(-30,-150)} L{Q(30,-150)}", 3*t))
    # the RED wallet, sticking out of his back pocket (his back is to us)
    wx, wy = gx + 18*t, base - 128*t
    g.append(f'<g transform="rotate(-8 {wx:.0f} {wy:.0f})">' + red_fill(f"M{wx-20:.0f},{wy-26:.0f} h46 v44 h-46 Z", stroke(f"M{wx-14:.0f},{wy-14:.0f} h34", 1.8, PAPER, .7)) + '</g>')
    # motion marks behind the friend
    for k in range(3): g.append(stroke(f"M{gx-110-k*8:.0f},{base-300+k*60} l-40,0", 2.2, INK, .45))
    return "".join(g)

def sc_photo(r):
    """जिस पुरानी तस्वीर से नज़रें चुराता था — he holds an old photo in a red frame; on the wall, the pale patch where it hung face-in."""
    g = []; base = 1700
    # wall with faint wallpaper stripes, skirting, floor
    for x in range(80, 1020, 46): g.append(stroke(f"M{x},1000 L{x},{base-30}", 1, INK, .18))
    g.append(stroke(f"M60,{base-30} L1020,{base-30}", 3, INK, .8)); g.append(floor(base))
    # the pale patch + nail where the photo used to hang
    g.append(f'<rect x="640" y="1090" width="170" height="210" fill="{PAPER}"/>')
    g.append(stroke("M640,1090 h170 v210 h-170 Z", 2, INK, .45))
    g.append(stroke("M725,1070 l0,14", 4) + stroke("M700,1092 L725,1072 L750,1092", 1.6, INK, .5))
    # other frames on the wall, ink only, small
    g.append(stroke("M880,1120 h90 v70 h-90 Z M880,1230 h60 v80 h-60 Z", 3, INK, .9, "url(#hatch2)"))
    # a cardboard box on the floor with old things spilling
    bx = 820
    g.append(stroke(f"M{bx},{base} L{bx},{base-130} L{bx+180},{base-130} L{bx+180},{base} Z", 4, INK, 1, PAPER))
    g.append(stroke(f"M{bx},{base-130} L{bx-30},{base-180} M{bx+180},{base-130} L{bx+210},{base-170}", 4))
    g.append(stroke(f"M{bx+30},{base-130} l10,-40 h40 l-6,40 M{bx+100},{base-130} q20,-50 50,-30", 3, INK, .8))
    g.append(stroke(f"M{bx+20},{base-70} h140", 2, INK, .4))
    # him, close and big, head bowed to the frame
    fx = 400; s = 1.5
    def P(dx, dy): return f"{fx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(f'<ellipse cx="{fx+10}" cy="{base+6}" rx="120" ry="12" fill="url(#hatch)" opacity=".55"/>')
    g.append(figure(fx, base - 2, s, 1, None, "hatch"))
    g.append(head(fx + 12*s, base - 306*s, s, 30, 1))
    # the RED frame held in front of his chest with both hands
    cx, cy = fx + 70*s, base - 214*s
    fw, fh = 112, 140
    frame = f"M{cx-fw/2:.0f},{cy-fh/2:.0f} h{fw} v{fh} h-{fw} Z M{cx-fw/2+16:.0f},{cy-fh/2+16:.0f} v{fh-32} h{fw-32} v-{fh-32} Z"
    g.append(f'<g transform="rotate(-10 {cx:.0f} {cy:.0f})">'
             + f'<path d="M{cx-fw/2:.0f},{cy-fh/2:.0f} h{fw} v{fh} h-{fw} Z" fill="{PAPER}"/>'
             + f'<g filter="url(#wash)"><path d="{frame}" fill="{RED}" fill-rule="evenodd"/></g>' + stroke(f"M{cx-fw/2:.0f},{cy-fh/2:.0f} h{fw} v{fh} h-{fw} Z", 3.5) + stroke(f"M{cx-fw/2+16:.0f},{cy-fh/2+16:.0f} h{fw-32} v{fh-32} h-{fw-32} Z", 2.5)
             # inside: a small kid, arms up, mid-laugh (ink)
             + f'<circle cx="{cx:.0f}" cy="{cy-26:.0f}" r="13" fill="{PAPER}" stroke="{INK}" stroke-width="2.6"/>'
             + stroke(f"M{cx-14:.0f},{cy-30:.0f} q14,-16 28,0", 4)
             + stroke(f"M{cx-12:.0f},{cy-10:.0f} L{cx-16:.0f},{cy+24:.0f} L{cx+16:.0f},{cy+24:.0f} L{cx+12:.0f},{cy-10:.0f} Z", 2.4, INK, 1, "url(#hatch2)")
             + stroke(f"M{cx-12:.0f},{cy-8:.0f} l-16,-22 M{cx+12:.0f},{cy-8:.0f} l16,-22 M{cx-8:.0f},{cy+24:.0f} l-2,20 M{cx+8:.0f},{cy+24:.0f} l2,20", 2.6)
             + stroke(f"M{cx-40:.0f},{cy+48:.0f} h80", 1.6, INK, .5)
             + '</g>')
    g.append(arm(P(30, -262), P(58, -210), P((70*s - fw/2 + 6)/s, -200), s))
    g.append(arm(P(-34, -262), P(-6, -200), P((70*s + fw/2 - 10)/s, -232), s))
    g.append(hand(cx - fw/2 + 6, cy + 14, s) + hand(cx + fw/2 - 4, cy - 26, s))
    # dust motes in the window light
    for _ in range(10):
        x = r.uniform(520, 760); y = r.uniform(1080, 1350)
        g.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="2.2" fill="{INK}" opacity=".35"/>')
    return "".join(g)

def sc_twoam(r):
    """रात दो बजे तक फ़ोन — dark bedroom; he lies propped up, phone over his face; red alarm clock reads 2:00; office bag and ID card thrown on the floor."""
    g = []; base = 1700
    # night wall: loose cross hatching over the whole room, lighter near the phone
    g.append(f'<rect x="60" y="1000" width="960" height="{base-1000}" fill="url(#hatch2)" opacity=".28"/>')
    # window with moon and curtain
    g.append(f'<rect x="700" y="1030" width="220" height="230" fill="{PAPER}"/>')
    g.append(stroke("M700,1030 h220 v230 h-220 Z M810,1030 v230 M700,1145 h220", 5))
    g.append(f'<circle cx="860" cy="1085" r="26" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/><circle cx="872" cy="1078" r="23" fill="url(#hatch)"/>')
    g.append(stroke("M690,1020 Q670,1150 690,1290 L650,1290 Q640,1150 660,1020 Z M930,1020 Q950,1150 930,1290 L970,1290 Q980,1150 960,1020 Z", 3.5, INK, 1, "url(#hatch)"))
    g.append(floor(base))
    # bed: headboard left, mattress, legs
    g.append(stroke(f"M300,{base} L300,1330 Q300,1300 330,1300 L350,1300 Q370,1300 370,1330 L370,{base}", 4.5, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M370,1500 L980,1500 L980,1580 L370,1580 Z", 4.5, INK, 1, PAPER))
    g.append(stroke(f"M960,1580 L960,{base} M390,1580 L390,{base}", 5))
    # pillow
    g.append(stroke("M372,1420 Q470,1390 520,1430 Q530,1490 470,1500 L372,1500 Z", 4, INK, 1, PAPER))
    # him: head on the pillow, propped up, blanket over the body (knees up)
    hx, hy = 440, 1396
    blanket = (f"M420,1470 Q500,1420 600,1440 Q700,1450 760,1400 Q800,1370 840,1400 Q900,1450 980,1470 L985,1560 Q700,1580 400,1560 Z")
    g.append(stroke(blanket, 4.5, INK, 1, "url(#hatch)"))
    for k in range(4): g.append(stroke(f"M{560+k*90},1460 q20,40 0,90", 2, INK, .45))
    g.append(head(hx, hy, 1.15, -60, 1))
    # arms up, phone above the face
    g.append(arm("468,1452", "540,1400", "524,1334", 1.35))
    px, py = 512, 1300
    g.append(f'<g transform="rotate(-30 {px} {py})">' + stroke(f"M{px-38},{py-18} h76 v36 h-76 Z", 4, INK, 1, INK) + '</g>')
    g.append(hand(520, 1322, 1.1))
    # phone light falling on the face
    g.append(f'<path d="M500,1316 L430,1360 L470,1410 Z" fill="{PAPER}" opacity=".7"/>')
    for k in range(3): g.append(stroke(f"M{496-k*10},{1326+k*6} L{450-k*8},{1370+k*6}", 1.4, INK, .35))
    # bedside table + the RED alarm clock showing 2:00
    g.append(stroke(f"M110,1470 L280,1470 L280,1500 L110,1500 Z M124,1500 L124,{base} M266,1500 L266,{base} M124,1600 L266,1600", 4, INK, 1, PAPER))
    cx, cy = 195, 1405
    bells = stroke(f"M{cx-38},{cy-36} q-4,-22 18,-26 M{cx+38},{cy-36} q4,-22 -18,-26", 6, RED) + stroke(f"M{cx-24},{cy+40} l-14,20 M{cx+24},{cy+40} l14,20", 5)
    g.append(bells + red_fill(f"M{cx-50},{cy} a50,50 0 1,0 100,0 a50,50 0 1,0 -100,0 Z"))
    g.append(f'<circle cx="{cx}" cy="{cy}" r="36" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    for k in range(12):
        a = 2*math.pi*k/12; g.append(stroke(f"M{cx+30*math.sin(a):.0f},{cy-30*math.cos(a):.0f} L{cx+34*math.sin(a):.0f},{cy-34*math.cos(a):.0f}", 2))
    g.append(stroke(f"M{cx},{cy} L{cx},{cy-28} M{cx},{cy} L{cx+17},{cy-10}", 4))
    # on the floor: office bag slumped, lanyard ID, one shoe on its side
    g.append(stroke(f"M560,{base} L580,{base-90} Q640,{base-104} 700,{base-90} L716,{base} Z", 4, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M600,{base-90} q40,-60 80,0", 4))
    g.append(stroke(f"M760,{base-4} Q790,{base-40} 820,{base-10}", 2.2, INK, .8) + stroke(f"M816,{base-30} h34 v26 h-34 Z", 2.5, INK, 1, PAPER) + stroke(f"M822,{base-20} h20", 1.6, INK, .6))
    g.append(stroke(f"M880,{base-2} q-10,-30 14,-34 l40,4 q10,16 -4,30 Z", 3, INK, 1, INK))
    return "".join(g)

SCENES.update({"platform": sc_platform, "udhaar": sc_udhaar, "photo": sc_photo, "twoam": sc_twoam})
SHIFT.update({"platform": -40, "udhaar": -40, "photo": -40, "twoam": -40})

# ---------- v5 (2 Dec night): owner-inspired pg023–pg024 ----------
def sc_mithai(r):
    """काम था तो 'good morning' आता था — dusk, he sits on a low wall with his phone; beside him an empty RED mithai box, lid open, only crumbs left."""
    g = []; base = 1700
    # dusk sun low on the horizon, a few field rows + trees far away
    g.append(f'<circle cx="860" cy="1180" r="46" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>')
    for k in range(5): g.append(stroke(f"M{770-k*30},{1180+k*0} m0,0", 1))
    g.append(stroke("M60,1200 L1020,1200", 2.5, INK, .7))
    for x in (130, 210, 330, 610, 690, 980):
        g.append(stroke(f"M{x},1200 l0,-30", 2.5, INK, .7) + f'<ellipse cx="{x}" cy="1162" rx="26" ry="20" fill="url(#hatch2)" opacity=".7"/>')
    for k in range(6):
        y = 1225 + k*26; g.append(stroke(f"M{60+k*10},{y} Q540,{y-8} {1020-k*10},{y}", 1.4, INK, .35))
    # a distant figure walking away along the field road
    g.append(person_small(720, 1330, .42, r, -1))
    # the low wall he sits on
    g.append(stroke(f"M60,{base-150} L1020,{base-150} L1020,{base} L60,{base} Z", 4.5, INK, 1, PAPER))
    for y in range(base-150, base, 38):
        off = 0 if (y // 38) % 2 else 50
        g.append(stroke(f"M64,{y} L1016,{y}", 1.2, INK, .4))
        for x in range(90 + off, 1016, 100): g.append(stroke(f"M{x},{y} l0,38", 1.2, INK, .35))
    g.append(floor(base))
    # him, seated, back three-quarter, head bowed to the phone
    g.append(seated_back(360, base, 1.25, 1))
    g.append(f'<g transform="rotate(-25 438 {base-262})">' + stroke(f"M424,{base-284} h28 v44 h-28 Z", 3.5, INK, 1, INK) + '</g>')
    g.append(hand(436, base-250, 1.2))
    for k in range(3): g.append(stroke(f"M{420-k*8},{base-292-k*4} L{400-k*10},{base-340-k*6}", 1.4, INK, .3))
    # the RED mithai box on the wall beside him: open, lid tilted back, empty except crumbs
    bx, by = 690, base - 150
    g.append(red_fill(f"M{bx},{by} L{bx+180},{by} L{bx+168},{by-70} L{bx+12},{by-70} Z"))
    g.append(f'<g transform="rotate(-24 {bx+12} {by-70})">' + red_fill(f"M{bx+12},{by-70} L{bx+168},{by-70} L{bx+168},{by-146} L{bx+12},{by-146} Z") + '</g>')
    g.append(stroke(f"M{bx+20},{by-68} L{bx+160},{by-68}", 3, PAPER, .9))
    # paper liner cups, empty, and crumbs
    for k in range(3):
        cx = bx + 46 + k*44; g.append(stroke(f"M{cx-18},{by-70} q18,-14 36,0", 2.2, INK, .8))
    for _ in range(9):
        g.append(f'<circle cx="{r.uniform(bx-60, bx+230):.0f}" cy="{by - r.uniform(2,8):.0f}" r="{r.uniform(1.8,3.4):.1f}" fill="{INK}" opacity=".7"/>')
    # a string from the box, loose on the wall
    g.append(stroke(f"M{bx+180},{by-30} q40,10 30,40 q-10,30 30,40", 2.4, INK, .8))
    return "".join(g)

def sc_mirror(r):
    """वो सबसे कहता था 'देखना, ये कर लेगा' — he stands small in front of a mirror; a friend in a RED muffler rests a hand on his shoulder; in the mirror he stands tall."""
    g = []; base = 1700
    for x in range(80, 1020, 52): g.append(stroke(f"M{x},1000 L{x},{base-30}", 1, INK, .16))
    g.append(stroke(f"M60,{base-30} L1020,{base-30}", 3, INK, .8)); g.append(floor(base))
    # standing mirror, left, wooden frame leaning slightly
    mx0, mx1, my0, my1 = 110, 430, 1010, base - 6
    g.append(f'<g transform="rotate(-3 {mx0} {my1})">')
    g.append(stroke(f"M{mx0-22},{my0-22} H{mx1+22} V{my1} H{mx0-22} Z", 4, INK, 1, "url(#hatch2)"))
    g.append(f'<rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0-24}" fill="{PAPER}"/>')
    g.append(stroke(f"M{mx0},{my0} H{mx1} V{my1-24} H{mx0} Z", 3, INK, .9))
    # reflection: him, upright, chin up, bigger
    g.append(f'<clipPath id="mc"><rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0-24}"/></clipPath><g clip-path="url(#mc)">')
    rs = 1.55; rx = 272; rb = my1 - 30
    g.append(figure(rx, rb, rs, -1, None, "hatch2", .9))
    g.append(head(rx - 2*rs, rb - 312*rs, rs, -8, -1))
    g.append('</g>')
    g.append(stroke(f"M{mx0+30},{my0+40} l40,-30 M{mx0+30},{my0+80} l70,-52", 2, INK, .4))
    g.append('</g>')
    # him, real: smaller, shoulders dropped, head bowed, facing the mirror
    fx = 600; s = 1.12
    g.append(f'<ellipse cx="{fx}" cy="{base+6}" rx="90" ry="10" fill="url(#hatch)" opacity=".55"/>')
    g.append(figure(fx, base - 2, s, -1, None, "hatch"))
    g.append(head(fx - 4*s, base - 300*s, s, -34, -1))
    # friend behind him, facing left, hand on his shoulder
    gx = 830; t = 1.32
    g.append(f'<ellipse cx="{gx}" cy="{base+6}" rx="96" ry="10" fill="url(#hatch)" opacity=".55"/>')
    g.append(figure(gx, base - 2, t, -1, None, "hatch2"))
    g.append(head(gx - 2*t, base - 312*t, t, -6, -1))
    def Q(dx, dy): return f"{gx - dx*t:.0f},{base + dy*t:.0f}"
    sh = (fx + 30*s, base - 262*s)
    g.append(arm(Q(30, -262), f"{(gx-30*t + sh[0])/2:.0f},{sh[1]+6:.0f}", f"{sh[0]:.0f},{sh[1]-4:.0f}", t))
    g.append(hand(sh[0], sh[1] - 6, t))
    # the RED muffler on the friend: wrap at the neck + one tail down the chest
    nx, ny = gx, base - 276*t
    g.append(red_fill(f"M{nx-34},{ny-10} Q{nx},{ny+16} {nx+34},{ny-10} L{nx+36},{ny+14} Q{nx},{ny+40} {nx-36},{ny+14} Z"))
    g.append(red_fill(f"M{nx+6},{ny+18} L{nx+22},{ny+130} L{nx+2},{ny+136} L{nx-10},{ny+24} Z", stroke(f"M{nx+4},{ny+126} l-2,14 M{nx+12},{ny+126} l0,14 M{nx+20},{ny+124} l2,14", 2)))
    return "".join(g)

SCENES.update({"mithai": sc_mithai, "mirror": sc_mirror})
SHIFT.update({"mithai": -40, "mirror": -40})

def sc_sweets(r):
    """ज़रूरतें तय करती हैं, बोल कब तक मीठे रहेंगे — one man bows and offers a RED plate of laddoos; behind his back, the other hand hides a rolled-up file (the need)."""
    g = []; base = 1700
    for x in range(80, 1020, 52): g.append(stroke(f"M{x},1000 L{x},{base-30}", 1, INK, .14))
    g.append(stroke(f"M60,{base-30} L1020,{base-30}", 3, INK, .8)); g.append(floor(base))
    # a window with a plain frame, top left
    g.append(stroke("M120,1060 h200 v220 h-200 Z M220,1060 v220 M120,1170 h200", 4, INK, .9))
    # left: the one being asked, standing straight, hands at sides
    lx = 300; ls = 1.35
    g.append(f'<ellipse cx="{lx}" cy="{base+6}" rx="96" ry="10" fill="url(#hatch)" opacity=".55"/>')
    g.append(figure(lx, base - 2, ls, 1, None, "hatch2"))
    g.append(head(lx + 2*ls, base - 312*ls, ls, 4, 1))
    # right: the one who needs something, leaning in, head bowed, smiling posture
    rx = 700; rs = 1.35
    g.append(f'<ellipse cx="{rx}" cy="{base+6}" rx="96" ry="10" fill="url(#hatch)" opacity=".55"/>')
    def P(dx, dy): return f"{rx - dx*rs:.0f},{base + dy*rs:.0f}"
    # back arm first: bends behind him, hand at the small of his back holding a rolled file
    g.append(arm(P(-34, -262), P(-70, -200), P(-58, -176), rs))
    fx0, fy0 = rx + 50*rs, base - 196*rs
    g.append(f'<g transform="rotate(-28 {fx0:.0f} {fy0:.0f})">' + stroke(f"M{fx0-12:.0f},{fy0-70:.0f} h24 v140 h-24 Z", 3.5, INK, 1, PAPER)
             + f'<ellipse cx="{fx0:.0f}" cy="{fy0-70:.0f}" rx="12" ry="5" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
             + stroke(f"M{fx0-12:.0f},{fy0-10:.0f} h24 M{fx0-12:.0f},{fy0+4:.0f} h24", 2.5) + stroke(f"M{fx0+12:.0f},{fy0-40:.0f} l26,-10 l-8,22 Z", 2.5, INK, .9, PAPER) + '</g>')
    g.append(hand(rx + 58*rs, base - 176*rs, rs))
    g.append(f'<g transform="rotate(-8 {rx} {base})">' + figure(rx, base - 2, rs, -1, None, "hatch") + '</g>')
    g.append(head(rx - 30*rs, base - 300*rs, rs, -30, -1))
    # front arm reaching out with the RED plate of laddoos
    hx, hy = rx - 150*rs, base - 222*rs
    g.append(arm(P(30, -258), P(80, -228), f"{hx+14:.0f},{hy+10:.0f}", rs))
    plate = f"M{hx-70:.0f},{hy} Q{hx:.0f},{hy+26:.0f} {hx+70:.0f},{hy} Q{hx:.0f},{hy+8:.0f} {hx-70:.0f},{hy} Z"
    for (dx, dy) in ((-36, -16), (0, -18), (36, -16), (-18, -46), (18, -46), (0, -74)):
        g.append(red_fill(f"M{hx+dx-17:.0f},{hy+dy:.0f} a17,17 0 1,0 34,0 a17,17 0 1,0 -34,0 Z"))
        g.append(f'<circle cx="{hx+dx-5:.0f}" cy="{hy+dy-6:.0f}" r="3" fill="{PAPER}" opacity=".6"/>')
    g.append(red_fill(plate))
    g.append(hand(hx + 20, hy + 14, rs))
    # a few sweet sparkles above the plate
    for (dx, dy) in ((-60, -110), (40, -120), (80, -80)):
        g.append(stroke(f"M{hx+dx-8:.0f},{hy+dy} h16 M{hx+dx:.0f},{hy+dy-8} v16", 2, INK, .6))
    return "".join(g)

def sc_wings(r):
    """the importance of having the right people in your life — a friend stands right behind him, arms spread wide in RED sleeves; in the mirror, hidden behind him, those arms are his wings."""
    g = []; base = 1700
    for x in range(80, 1020, 52): g.append(stroke(f"M{x},1000 L{x},{base-30}", 1, INK, .14))
    g.append(stroke(f"M60,{base-30} L1020,{base-30}", 3, INK, .8)); g.append(floor(base))
    # standing mirror, left
    mx0, mx1, my0, my1 = 90, 470, 990, base - 6
    g.append(f'<g transform="rotate(-2 {mx0} {my1})">')
    g.append(stroke(f"M{mx0-22},{my0-22} H{mx1+22} V{my1} H{mx0-22} Z", 4, INK, 1, "url(#hatch2)"))
    g.append(f'<rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0-24}" fill="{PAPER}"/>')
    g.append(stroke(f"M{mx0},{my0} H{mx1} V{my1-24} H{mx0} Z", 3, INK, .9))
    g.append(f'<clipPath id="wc"><rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0-24}"/></clipPath><g clip-path="url(#wc)">')
    # reflection: him, facing out, with RED feathered wings from behind the shoulders
    rx = 280; rs = 1.3; rb = my1 - 34
    sy = rb - 250*rs
    for f in (-1, 1):
        w = (f"M{rx+20*f:.0f},{sy:.0f} Q{rx+110*f:.0f},{sy-120:.0f} {rx+180*f:.0f},{sy-110:.0f} "
             f"Q{rx+170*f:.0f},{sy-60:.0f} {rx+150*f:.0f},{sy-40:.0f} Q{rx+176*f:.0f},{sy-20:.0f} {rx+150*f:.0f},{sy+10:.0f} "
             f"Q{rx+166*f:.0f},{sy+40:.0f} {rx+130*f:.0f},{sy+60:.0f} Q{rx+130*f:.0f},{sy+90:.0f} {rx+90*f:.0f},{sy+100:.0f} Q{rx+50*f:.0f},{sy+70:.0f} {rx+20*f:.0f},{sy+40:.0f} Z")
        feathers = "".join(stroke(f"M{rx+40*f:.0f},{sy+k*14:.0f} Q{rx+100*f:.0f},{sy-40+k*20:.0f} {rx+(150-k*12)*f:.0f},{sy-70+k*34:.0f}", 2, INK, .7) for k in range(4))
        g.append(red_fill(w, feathers))
    g.append(figure(rx, rb, rs, 1, None, "hatch2", .95))
    g.append(head(rx + 2*rs, rb - 312*rs, rs, 0, 1))
    g.append('</g>')
    g.append(stroke(f"M{mx0+24},{my0+40} l40,-30 M{mx0+24},{my0+80} l70,-52", 2, INK, .4))
    g.append('</g>')
    # friend behind him: mostly hidden, only head top and the RED arms spread wide show
    fx = 742; fs = 1.42
    g.append(f'<ellipse cx="{fx+10}" cy="{base+4}" rx="120" ry="10" fill="url(#hatch)" opacity=".5"/>')
    g.append(figure(fx + 30, base - 6, fs, -1, None, "hatch"))
    g.append(head(fx + 34, base - 312*fs - 6, fs, 0, -1))
    shy = base - 262*fs
    for f in (-1, 1):
        sx = fx + 30 + 32*fs*f
        d = f"M{sx:.0f},{shy:.0f} Q{sx+80*f:.0f},{shy-10:.0f} {sx+170*f:.0f},{shy-60:.0f}"
        g.append(stroke(d, 26, INK) + f'<g filter="url(#wash)">' + stroke(d, 19, RED) + '</g>')
        g.append(hand(sx + 178*f, shy - 64, fs))
    # him in front, facing the mirror, standing up straight
    hx = 760; hs = 1.3
    g.append(figure(hx, base - 2, hs, -1, None, "hatch2"))
    g.append(head(hx - 2*hs, base - 312*hs, hs, -6, -1))
    return "".join(g)

SCENES.update({"sweets": sc_sweets, "wings": sc_wings})
SHIFT.update({"sweets": -40, "wings": -40})

# ---------- v6 (3 Dec): pg025–pg028 — back-view walker, floor-sitter, crowd, child ----------
def back_walker(x, base, t=1.0, f=1, hatch="hatch2", op=1, stride=1.0):
    """figure seen from behind, walking away (f = direction of travel, 1 = right). Returns (svg, right_hand_xy, left_hand_xy)."""
    def Q(dx, dy): return f"{x+dx*t*f:.0f},{base+dy*t:.0f}"
    g = []
    g.append(stroke(f"M{Q(-30,-150)} L{Q(-40-8*stride,-14)} L{Q(-14-8*stride,-14)} L{Q(-4,-118)} L{Q(4,-118)} L{Q(18+10*stride,-20)} L{Q(44+10*stride,-22)} L{Q(30,-150)} Z", 4*t, INK, op, PAPER))
    g.append(stroke(f"M{Q(-46-8*stride,-14)} Q{Q(-50-8*stride,0)} {Q(-40-8*stride,0)} L{Q(-10-8*stride,0)} L{Q(-12-8*stride,-14)} Z", 3.5*t, INK, op, INK))
    g.append(stroke(f"M{Q(16+10*stride,-22)} L{Q(20+10*stride,-6)} L{Q(54+10*stride,-10)} Q{Q(52+10*stride,-22)} {Q(42+10*stride,-24)} Z", 3.5*t, INK, op, INK))
    g.append(stroke(f"M{Q(-34,-268)} Q{Q(-48,-230)} {Q(-44,-140)} L{Q(44,-140)} Q{Q(48,-230)} {Q(34,-268)} Q{Q(0,-282)} {Q(-34,-268)} Z", 4*t, INK, op, f"url(#{hatch})"))
    g.append(stroke(f"M{Q(-7,-284)} L{Q(-7,-270)} M{Q(9,-284)} L{Q(9,-270)}", 4*t, INK, op))
    hx, hy = x + 2*t*f, base - 312*t
    g.append(f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="{25*t:.0f}" ry="{30*t:.0f}" fill="{INK}" stroke="{INK}" stroke-width="{4*t:.1f}" opacity="{op}"/>')
    g.append(stroke(f"M{hx-25*t:.0f},{hy+4*t:.0f} q-7,-4 -6,10 M{hx+25*t:.0f},{hy+4*t:.0f} q7,-4 6,10", 3*t, INK, op))
    g.append(stroke(f"M{hx-18*t:.0f},{hy+24*t:.0f} Q{hx:.0f},{hy+34*t:.0f} {hx+18*t:.0f},{hy+24*t:.0f}", 2*t, PAPER, .5*op))
    rh = (x + 52*t*f, base - 150*t); lh = (x - 54*t*f, base - 168*t)
    g.append(arm(Q(32, -262), Q(56, -210), f"{rh[0]:.0f},{rh[1]:.0f}", t, op))
    g.append(arm(Q(-34, -262), Q(-56, -220), f"{lh[0]:.0f},{lh[1]:.0f}", t, op))
    g.append(hand(*lh, t, op))
    return "".join(g), rh, lh

def tiffin(x, y, s=1.0):
    """red three-tier tiffin carrier hanging from a handle held at (x, y)."""
    g = [stroke(f"M{x-26*s:.0f},{y+10*s:.0f} L{x-26*s:.0f},{y-8*s:.0f} Q{x:.0f},{y-26*s:.0f} {x+26*s:.0f},{y-8*s:.0f} L{x+26*s:.0f},{y+10*s:.0f}", 4*s)]
    for k in range(3):
        t0 = y + 14*s + k*30*s
        g.append(red_fill(f"M{x-34*s:.0f},{t0:.0f} h{68*s:.0f} v{26*s:.0f} q0,4 -4,4 h{-60*s:.0f} q-4,0 -4,-4 Z"))
        g.append(stroke(f"M{x-34*s:.0f},{t0+8*s:.0f} h{68*s:.0f}", 1.6*s, PAPER, .8))
    g.append(stroke(f"M{x-30*s:.0f},{y+14*s:.0f} L{x-30*s:.0f},{y+104*s:.0f} M{x+30*s:.0f},{y+14*s:.0f} L{x+30*s:.0f},{y+104*s:.0f}", 3*s))
    return "".join(g)

def sc_tiffin(r):
    """'तू तो अपना है' — he stands in his doorway, hand half raised; the 'apna' walks off down the lane with HIS red tiffin, not looking back."""
    g = []; base = 1700
    # house front at left: wall with brick courses, door frame, nameplate, tulsi pot, shoes
    g.append(stroke(f"M60,1020 L420,1020 L420,{base}", 4.5))
    for y in range(1050, base, 40):
        off = 0 if (y // 40) % 2 else 36
        g.append(stroke(f"M64,{y} L416,{y}", 1.2, INK, .3))
        for x in range(80 + off, 416, 72): g.append(stroke(f"M{x},{y} l0,40", 1.2, INK, .25))
    dx0, dx1, dtop = 120, 340, 1160
    g.append(f'<rect x="{dx0}" y="{dtop}" width="{dx1-dx0}" height="{base-dtop}" fill="{PAPER}"/>')
    g.append(f'<rect x="{dx0}" y="{dtop}" width="{dx1-dx0}" height="{base-dtop}" fill="url(#hatch)" opacity=".75"/>')
    g.append(stroke(f"M{dx0-14},{base} L{dx0-14},{dtop-14} L{dx1+14},{dtop-14} L{dx1+14},{base}", 7))
    # open door leaf swung inward (left)
    g.append(stroke(f"M{dx0},{dtop} L{dx0+46},{dtop+20} L{dx0+46},{base-14} L{dx0},{base}", 4, INK, 1, PAPER))
    g.append(stroke(f"M{dx1+40},1230 h70 v34 h-70 Z", 3, INK, 1, PAPER) + stroke(f"M{dx1+52},1247 h46", 2, INK, .6))
    # him, in the doorway, facing right, one hand on the frame, other half raised
    fx = 236; s = 1.32
    def P(dx, dy): return f"{fx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(figure(fx, base - 2, s, 1, None, "hatch2"))
    g.append(head(fx + 6*s, base - 312*s, s, 10, 1))
    g.append(arm(P(30, -262), P(76, -250), P(84, -318), s))
    g.append(hand(fx + 86*s, base - 326*s, s))
    # steps
    g.append(stroke(f"M90,{base-24} L440,{base-24} L440,{base} L90,{base} Z", 3.5, INK, 1, PAPER))
    # chappals left on the step
    g.append(stroke(f"M380,{base-30} q16,-10 34,0 q-16,8 -34,0 Z M398,{base-38} q16,-10 34,0 q-16,8 -34,0 Z", 2.4, INK, 1, INK))
    # the lane: perspective lines towards a vanishing point at right, low wall, lamp post
    vx, vy = 1010, 1330
    g.append(stroke(f"M440,1420 L1020,1420", 2.5, INK, .6) + stroke(f"M440,1300 L1020,1300", 2, INK, .45))
    for x in range(470, 1020, 74): g.append(stroke(f"M{x},1300 L{x},1420", 1.3, INK, .3))
    for k in range(4): g.append(stroke(f"M{480+k*140},{base-70+k*6} l70,0", 1.4, INK, .3))
    g.append(stroke("M900,1340 L900,1050 Q900,1020 930,1020 L960,1020", 4) + stroke("M944,1020 l0,18 h30 l0,-18", 3))
    g.append(floor(base))
    # the 'apna', back to us, walking off right, tiffin swinging from his right hand
    gx = 720; t = 1.22
    fig, rh, lh = back_walker(gx, base - 40, t, 1, "hatch", 1, 1.0)
    g.append(f'<ellipse cx="{gx}" cy="{base-34}" rx="90" ry="9" fill="url(#hatch)" opacity=".5"/>')
    g.append(fig)
    g.append(tiffin(rh[0] + 4, rh[1] - 4, 1.05))
    g.append(hand(rh[0], rh[1], t))
    # phone in his other hand, already busy elsewhere
    g.append(stroke(f"M{lh[0]-14:.0f},{lh[1]-24:.0f} h16 v30 h-16 Z", 3, INK, 1, INK))
    for k in range(3): g.append(stroke(f"M{gx-120-k*10:.0f},{base-330+k*56} l-38,0", 2.2, INK, .45))
    return "".join(g)

def sc_landline(r):
    """'आवाज़ को क्या हुआ?' — night; he sits on the floor against the wall, knees up, head bowed into his knees, a RED old landline receiver at his ear, coiled cord to the phone on a stool."""
    g = []; base = 1700
    g.append(f'<rect x="60" y="1000" width="960" height="{base-1000}" fill="url(#hatch2)" opacity=".2"/>')
    # window with moon + curtains, top left
    g.append(f'<rect x="130" y="1030" width="220" height="230" fill="{PAPER}"/>')
    g.append(stroke("M130,1030 h220 v230 h-220 Z M240,1030 v230 M130,1145 h220", 5))
    g.append(f'<circle cx="180" cy="1080" r="24" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/><circle cx="192" cy="1073" r="21" fill="url(#hatch)"/>')
    for (x, y) in ((300, 1070), (280, 1200), (170, 1210)): g.append(stroke(f"M{x-7},{y} L{x+7},{y} M{x},{y-7} L{x},{y+7}", 2, INK, .6))
    g.append(stroke("M120,1020 Q100,1150 120,1290 L80,1290 Q70,1150 90,1020 Z", 3.5, INK, 1, "url(#hatch)"))
    # skirting + floor
    g.append(stroke(f"M60,{base-34} L1020,{base-34}", 3, INK, .8)); g.append(floor(base))
    # stool with the phone base on it (right)
    sx = 860
    g.append(stroke(f"M{sx-80},{base-170} h160 v22 h-160 Z", 4, INK, 1, PAPER) + stroke(f"M{sx-66},{base-148} L{sx-76},{base} M{sx+66},{base-148} L{sx+76},{base} M{sx-70},{base-70} h140", 4))
    g.append(stroke(f"M{sx-62},{base-170} L{sx-50},{base-226} Q{sx},{base-240} {sx+50},{base-226} L{sx+62},{base-170} Z", 4, INK, 1, "url(#hatch)"))
    g.append(f'<circle cx="{sx}" cy="{base-200}" r="18" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    for k in range(8):
        a = 2*math.pi*k/8; g.append(f'<circle cx="{sx+11*math.cos(a):.1f}" cy="{base-200+11*math.sin(a):.1f}" r="2.2" fill="{INK}"/>')
    # a mug on the floor, gone cold
    g.append(stroke(f"M{sx-200},{base-6} l-4,-50 h44 l-4,50 Z M{sx-160},{base-46} q18,4 4,24", 3, INK, 1, PAPER))
    # him: on the floor, back to the wall, knees up; elbow on the knee, the RED receiver pressed to his ear, head bowed
    cx = 400; k = 1.4
    def P(dx, dy): return f"{cx+dx*k:.0f},{base+dy*k:.0f}"
    g.append(f'<ellipse cx="{cx+90}" cy="{base+6}" rx="190" ry="12" fill="url(#hatch)" opacity=".5"/>')
    # far leg (behind), lighter
    g.append(stroke(f"M{P(-6,-30)} L{P(110,-176)} L{P(140,-150)} L{P(30,-6)} Z", 3.5*k, INK, .9, "url(#hatch2)"))
    # torso, leaning a little forward
    g.append(stroke(f"M{P(-62,0)} Q{P(-74,-120)} {P(-52,-196)} Q{P(-24,-238)} {P(14,-226)} Q{P(40,-190)} {P(34,-110)} L{P(20,0)} Z", 4.5*k, INK, 1, "url(#hatch)"))
    # near thigh + shin + shoe
    g.append(stroke(f"M{P(-4,-58)} Q{P(60,-150)} {P(122,-196)} Q{P(152,-196)} {P(154,-166)} Q{P(80,-90)} {P(30,-6)} Z", 4.5*k, INK, 1, PAPER))
    g.append(stroke(f"M{P(130,-190)} Q{P(150,-110)} {P(156,-16)} L{P(186,-16)} Q{P(176,-100)} {P(154,-170)}", 4.5*k, INK, 1, PAPER))
    g.append(stroke(f"M{P(150,-16)} L{P(150,0)} L{P(206,0)} Q{P(208,-14)} {P(190,-16)} Z", 3.5*k, INK, 1, INK))
    # neck + bowed head
    hx, hy = cx + 30*k, base - 262*k
    g.append(stroke(f"M{P(4,-228)} L{P(18,-240)} M{P(20,-222)} L{P(32,-236)}", 4*k))
    g.append(head(hx, hy, k, 40, 1))
    # near arm: shoulder -> elbow on the knee -> hand up at the ear
    ex, ey = cx + 120*k, base - 196*k
    g.append(arm(P(6, -214), P(70, -196), f"{ex:.0f},{ey:.0f}", k))
    hdx, hdy = hx + 26*k, hy + 14*k
    g.append(arm(f"{ex:.0f},{ey:.0f}", f"{ex-10*k:.0f},{ey-40*k:.0f}", f"{hdx:.0f},{hdy:.0f}", k))
    # the RED receiver along the side of the bowed head (earpiece at ear, mouthpiece toward the chin)
    rcx, rcy = hx + 12*k, hy + 16*k
    rec = (f"M{rcx-62:.0f},{rcy-6:.0f} Q{rcx-70:.0f},{rcy-30:.0f} {rcx-44:.0f},{rcy-30:.0f} L{rcx+44:.0f},{rcy-30:.0f} Q{rcx+70:.0f},{rcy-30:.0f} {rcx+62:.0f},{rcy-6:.0f}"
           f" L{rcx+50:.0f},{rcy+14:.0f} Q{rcx+36:.0f},{rcy+18:.0f} {rcx+28:.0f},{rcy+2:.0f} L{rcx-28:.0f},{rcy+2:.0f} Q{rcx-36:.0f},{rcy+18:.0f} {rcx-50:.0f},{rcy+14:.0f} Z")
    g.append(f'<g transform="rotate(118 {rcx:.0f} {rcy:.0f})">' + red_fill(rec) + '</g>')
    g.append(hand(hdx, hdy, k))
    # far hand resting on the floor behind
    g.append(hand(cx - 66*k, base - 10, k))
    # coiled cord: from the receiver's lower end, sagging over the floor, up to the phone
    x0, y0 = rcx - 10, rcy + 60; x1, y1 = sx - 52, base - 186
    pts = []; N = 26; M = N * 12
    for i in range(M + 1):
        u = i / M; bx = x0 + (x1 - x0)*u; by = y0 + (y1 - y0)*u + 150*math.sin(math.pi*u)
        th = 2*math.pi*N*u; pts.append((bx + 7*math.cos(th) + 4, by + 7*math.sin(th)))
    g.append(stroke("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), 2.4))
    return "".join(g)

def sc_scent(r):
    """वही ख़ुशबू किसी और से आई — a busy street in motion; one passer-by walks on, a RED wisp of scent trails from them; he has stopped dead, turned, in the middle of the road."""
    g = []; base = 1700
    # shop fronts + awnings, light
    g.append(stroke(f"M60,1080 L1020,1080", 2.5, INK, .55))
    for x0 in (60, 300, 560, 800):
        g.append(stroke(f"M{x0+20},1080 L{x0+20},1440 M{x0+220},1080 L{x0+220},1440", 2, INK, .45))
        g.append(stroke(f"M{x0+10},1120 Q{x0+60},1150 {x0+120},1120 Q{x0+180},1150 {x0+230},1120", 2.5, INK, .55))
        for y in range(1170, 1430, 26): g.append(stroke(f"M{x0+30},{y} L{x0+210},{y}", 1, INK, .2))
    g.append(stroke("M60,1440 L1020,1440", 2.5, INK, .6))
    # the crowd: smaller figures, in motion, both directions, ghost trails
    for (x, sc, f, op) in ((120, .62, 1, .75), (230, .58, -1, .6), (560, .6, -1, .7), (640, .56, 1, .55), (930, .64, -1, .75), (1000, .52, 1, .5), (450, .5, 1, .45)):
        yb = 1560 + r.uniform(-14, 14)
        g.append(f'<g opacity="{op}">' + person_small(x, yb, sc, r, f, "hatch2") + '</g>')
        for k in range(3): g.append(stroke(f"M{x - f*(34 + k*10):.0f},{yb - 150 + k*34:.0f} l{-f*40},0", 1.8, INK, .35))
    g.append(floor(base))
    for k in range(5): g.append(stroke(f"M{90+k*190},{base-110} l90,0", 1.4, INK, .3))
    # the passer-by (mid, walking right, back to us), smaller, not stopping
    gx = 790; t = 1.0
    fig, rh, lh = back_walker(gx, base - 70, t, 1, "hatch2", 1, 1.0)
    g.append(fig); g.append(hand(*rh, t))
    # him: foreground left, stopped mid-step, turned toward the passer-by, head lifted
    fx = 290; s = 1.42
    g.append(f'<ellipse cx="{fx+10}" cy="{base+6}" rx="110" ry="11" fill="url(#hatch)" opacity=".55"/>')
    g.append(figure(fx, base - 2, s, 1, None, "hatch"))
    g.append(head(fx + 10*s, base - 312*s, s, -14, 1))
    # the RED wisp: a ribbon of scent drifting from the passer-by's shoulder, looping back to him
    ctrl = [(gx - 6, base - 70 - 262*t), (700, 1150), (600, 1110), (520, 1170), (560, 1250), (500, 1290), (fx + 46, base - 304*s)]
    def cr(p0, p1, p2, p3, u):
        return tuple(.5*((2*p1[i]) + (-p0[i]+p2[i])*u + (2*p0[i]-5*p1[i]+4*p2[i]-p3[i])*u*u + (-p0[i]+3*p1[i]-3*p2[i]+p3[i])*u**3) for i in (0, 1))
    P2 = [ctrl[0]] + ctrl + [ctrl[-1]]
    pts = [cr(P2[i], P2[i+1], P2[i+2], P2[i+3], j/16) for i in range(len(ctrl)-1) for j in range(16)] + [ctrl[-1]]
    def ribbon(w0, w1):
        up, dn = [], []
        n = len(pts)
        for i in range(n):
            x, y = pts[i]; a_ = pts[max(0, i-1)]; b_ = pts[min(n-1, i+1)]
            dx, dy = b_[0]-a_[0], b_[1]-a_[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy/L, dx/L
            k = i / (n-1); w = (w0 + (w1 - w0)*k) * (0.75 + 0.25*math.sin(k*11))
            up.append((x + nx*w, y + ny*w)); dn.append((x - nx*w, y - ny*w))
        return "M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in up) + " L" + " L".join(f"{a:.0f},{b:.0f}" for a, b in reversed(dn)) + " Z"
    d = ribbon(15, 2)
    g.append(stroke("M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts[8:-10]), 1.6, RED, .5).replace('d="M', 'transform="translate(0 26)" d="M'))
    g.append(f'<g filter="url(#wash)"><path d="{d}" fill="{RED}" opacity=".9"/></g>')
    for k in range(5):
        x = r.uniform(440, 720); y = r.uniform(1140, 1300)
        g.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(2.5,4.5):.1f}" fill="{RED}" opacity=".7"/>')
    return "".join(g)

def child(x, base, s=1.0, f=1, op=1):
    """small child, shorts, big head; returns svg and the near hand position (reaching forward)."""
    def P(dx, dy): return f"{x+dx*s*f:.0f},{base+dy*s:.0f}"
    g = []
    g.append(stroke(f"M{P(-18,-96)} L{P(-20,-8)} M{P(14,-96)} L{P(16,-8)}", 7*s, INK, op) + stroke(f"M{P(-18,-96)} L{P(-20,-8)} M{P(14,-96)} L{P(16,-8)}", 2.5*s, PAPER, op))
    g.append(stroke(f"M{P(-28,-8)} h18 M{P(8,-8)} h22", 7*s, INK, op))
    g.append(stroke(f"M{P(-26,-124)} L{P(26,-124)} L{P(28,-90)} L{P(-28,-90)} Z", 3.5*s, INK, op, PAPER))
    g.append(stroke(f"M{P(-24,-200)} Q{P(-34,-160)} {P(-28,-120)} L{P(28,-120)} Q{P(34,-160)} {P(22,-200)} Q{P(0,-210)} {P(-24,-200)} Z", 3.5*s, INK, op, "url(#hatch2)"))
    hx, hy = x + 4*s*f, base - 236*s
    g.append(f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="{27*s:.0f}" ry="{30*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{3.5*s:.1f}" opacity="{op}"/>')
    g.append(stroke(f"M{hx-27*s:.0f},{hy-2*s:.0f} Q{hx-26*s:.0f},{hy-38*s:.0f} {hx:.0f},{hy-34*s:.0f} Q{hx+28*s:.0f},{hy-34*s:.0f} {hx+27*s:.0f},{hy:.0f} Q{hx+10*s*f:.0f},{hy-18*s:.0f} {hx-10*s*f:.0f},{hy-14*s:.0f} Z", 3*s, INK, op, INK))
    g.append(stroke(f"M{P(-22,-194)} Q{P(-36,-160)} {P(-30,-130)}", 8*s, INK, op) + stroke(f"M{P(-22,-194)} Q{P(-36,-160)} {P(-30,-130)}", 3*s, PAPER, op))
    hand_xy = (x + 70*s*f, base - 168*s)
    g.append(stroke(f"M{P(20,-194)} Q{P(44,-170)} {hand_xy[0]:.0f},{hand_xy[1]:.0f}", 8*s, INK, op) + stroke(f"M{P(20,-194)} Q{P(44,-170)} {hand_xy[0]:.0f},{hand_xy[1]:.0f}", 3*s, PAPER, op))
    return "".join(g), hand_xy

def paper_boat(x, y, s=1.0):
    d = f"M{x-60*s:.0f},{y-10*s:.0f} L{x+60*s:.0f},{y-10*s:.0f} L{x+40*s:.0f},{y+18*s:.0f} L{x-40*s:.0f},{y+18*s:.0f} Z"
    sail = f"M{x-30*s:.0f},{y-10*s:.0f} L{x:.0f},{y-62*s:.0f} L{x+30*s:.0f},{y-10*s:.0f} Z"
    return red_fill(sail) + red_fill(d) + stroke(f"M{x:.0f},{y-62*s:.0f} L{x:.0f},{y-10*s:.0f}", 2*s, PAPER, .8)

def sc_boat(r):
    """बचपन वाला मैं आज मुझसे मिले — after rain; the grown-up him sits on a step with his office bag; his child self stands beside him and holds out a RED paper boat."""
    g = []; base = 1700
    # wall + a drainpipe + wet street
    g.append(stroke(f"M60,1060 L1020,1060", 2.5, INK, .5))
    for y in range(1090, base-150, 40):
        off = 0 if (y // 40) % 2 else 40
        g.append(stroke(f"M64,{y} L1016,{y}", 1, INK, .22))
        for x in range(80 + off, 1016, 80): g.append(stroke(f"M{x},{y} l0,40", 1, INK, .2))
    g.append(stroke(f"M960,1040 L960,{base-160} q0,20 -24,26", 6) + stroke(f"M944,{base-150} l-6,14 M934,{base-140} l-4,14", 2, INK, .6))
    g.append(rain(r, 70, 1000, 1440, 60, 1020))
    # step he sits on
    g.append(stroke(f"M60,{base-192} L360,{base-192} L360,{base} L60,{base} Z", 4, INK, 1, PAPER))
    for y in (base-128, base-64): g.append(stroke(f"M64,{y} L356,{y}", 1.4, INK, .4))
    g.append(floor(base))
    # puddle on the street with ripples + reflection
    g.append(f'<ellipse cx="760" cy="{base+6}" rx="230" ry="26" fill="url(#hatch2)" opacity=".35"/>')
    g.append(stroke(f"M560,{base+6} Q760,{base-26} 960,{base+6} Q760,{base+36} 560,{base+6} Z", 2.5, INK, .7))
    for k in range(3): g.append(f'<ellipse cx="820" cy="{base+4}" rx="{24+k*22}" ry="{4+k*3}" fill="none" stroke="{INK}" stroke-width="1.6" opacity="{.6-k*.15}"/>')
    # grown-up him: seated on the step, back three-quarter, facing right, bag beside him
    g.append(f'<ellipse cx="470" cy="{base+4}" rx="60" ry="8" fill="url(#hatch)" opacity=".5"/>')
    g.append(seated_back(300, base, 1.3, 1))
    g.append(stroke(f"M80,{base-192} L94,{base-286} Q148,{base-302} 198,{base-286} L210,{base-192} Z", 4, INK, 1, "url(#hatch2)") + stroke(f"M118,{base-286} q30,-46 60,0", 4))
    g.append(stroke(f"M128,{base-238} h50", 2, INK, .6))
    # child self, standing on the street at the step's edge, facing him, holding the RED boat out
    kx = 610; k = 1.32
    ch, kh = child(kx, base - 4, k, -1)
    g.append(f'<ellipse cx="{kx}" cy="{base+2}" rx="60" ry="8" fill="url(#hatch)" opacity=".5"/>')
    g.append(ch)
    g.append(paper_boat(kh[0] - 18, kh[1] - 14, 1.0))
    g.append(hand(kh[0], kh[1], 1.1))
    return "".join(g)

SCENES.update({"tiffin": sc_tiffin, "landline": sc_landline, "scent": sc_scent, "boat": sc_boat})
SHIFT.update({"tiffin": -40, "landline": -40, "scent": -40, "boat": -40})

# ---------- v7 (3 Dec): "2 AM डायरी" story reels ----------
def ear_call(x, base, s=1.0, f=1):
    """front arm bent up so the hand holds a phone against the ear (call pose)."""
    def P(dx, dy): return f"{x+dx*s*f:.0f},{base+dy*s:.0f}"
    a = f"M{P(32,-262)} Q{P(62,-220)} {P(46,-300)}"
    return (stroke(a, 9*s, INK) + stroke(a, 4*s, PAPER)
            + f'<rect x="{x+(26 if f>0 else -46)*s:.0f}" y="{base-346*s:.0f}" width="{20*s:.0f}" height="{44*s:.0f}" rx="5" fill="{INK}"/>'
            + f'<circle cx="{x+44*s*f:.0f}" cy="{base-306*s:.0f}" r="{9*s:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{3*s:.1f}"/>')

def sc_twocalls(r):
    """'खाना खाया? हाँ।' — split frame: left, him in a small rented room (city window, EMPTY plate on the table);
    right, maa at home (village window, moon, pill strip on the stool). Both phones at the ear, joined by ONE red call-thread."""
    g = []; base = 1700
    g.append(floor(base))
    # centre divider: a torn-paper seam = the distance between two homes
    seam = "M540,1000 " + " ".join(f"L{540 + (9 if k % 2 else -9) + r.randint(-4,4)},{1000 + k*28}" for k in range(1, 26))
    g.append(stroke(seam, 3, INK, .55)); g.append(stroke(seam.replace("M540", "M548"), 1.5, INK, .3))
    # LEFT room: city window with building silhouettes + a bare bulb
    g.append(f'<rect x="110" y="1010" width="210" height="200" fill="{PAPER}"/>')
    for bx, bh in [(118, 120), (160, 160), (205, 95), (245, 140), (282, 110)]:
        g.append(f'<rect x="{bx}" y="{1210-bh}" width="{36}" height="{bh}" fill="url(#hatch)" opacity=".8"/>')
    g.append(stroke("M110,1010 h210 v200 h-210 Z M215,1010 v200", 5))
    g.append(stroke("M420,1000 L420,1040", 2, INK, .7)); g.append(f'<circle cx="420" cy="1056" r="16" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    # small table with an EMPTY plate and an upturned glass
    tx = 405
    g.append(stroke(f"M{tx-80},{base-170} L{tx+80},{base-170} M{tx-70},{base-170} L{tx-74},{base} M{tx+70},{base-170} L{tx+74},{base}", 5))
    g.append(f'<ellipse cx="{tx-15}" cy="{base-182}" rx="52" ry="11" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>')
    g.append(f'<ellipse cx="{tx-15}" cy="{base-183}" rx="30" ry="5" fill="none" stroke="{INK}" stroke-width="1.5" opacity=".6"/>')
    g.append(stroke(f"M{tx+45},{base-172} l6,-36 h22 l6,36 Z", 3, INK, 1, PAPER))
    # him, phone pressed to his ear (arm bent up to the head)
    hx = 220
    g.append(figure(hx, base, 1.0, 1, arm=None, hatch="hatch"))
    g.append(ear_call(hx, base, 1.0, 1))
    # RIGHT home: village window, moon, curtain
    g.append(f'<rect x="760" y="1010" width="200" height="200" fill="{PAPER}"/>')
    g.append(f'<circle cx="905" cy="1060" r="26" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/><circle cx="918" cy="1052" r="23" fill="url(#hatch)"/>')
    g.append(stroke("M760,1010 h200 v200 h-200 Z M760,1110 h200 M860,1010 v200", 5))
    g.append(stroke("M748,1000 Q780,1100 752,1230 M972,1000 Q940,1100 968,1230", 3, INK, .7))
    # stool with a pill strip and a steel tumbler
    sx = 640
    g.append(stroke(f"M{sx-55},{base-120} L{sx+55},{base-120} M{sx-45},{base-120} L{sx-55},{base} M{sx+45},{base-120} L{sx+55},{base}", 5))
    g.append(stroke(f"M{sx-40},{base-128} h44 v-12 h-44 Z", 2.5, INK, 1, PAPER))
    for k in range(4): g.append(f'<circle cx="{sx-34+k*11}" cy="{base-134}" r="3.2" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    g.append(stroke(f"M{sx+18},{base-122} l4,-34 h22 l4,34 Z", 3, INK, 1, "url(#hatch2)"))
    # maa: facing left, saree to the feet, pallu over the head
    mx = 830; s = .93
    hcx, hcy = mx - 2*s, base - 312*s
    g.append(f'<ellipse cx="{hcx:.0f}" cy="{hcy-4:.0f}" rx="{34*s:.0f}" ry="{40*s:.0f}" fill="url(#hatch)" stroke="{INK}" stroke-width="3.5"/>')
    g.append(figure(mx, base, s, -1, arm=None, hatch="hatch2"))
    g.append(stroke(f"M{mx-46*s:.0f},{base-150*s:.0f} L{mx-58*s:.0f},{base-4} L{mx+58*s:.0f},{base-4} L{mx+46*s:.0f},{base-150*s:.0f} Z", 4, INK, 1, PAPER))
    g.append(stroke(f"M{mx-46*s:.0f},{base-150*s:.0f} L{mx-58*s:.0f},{base-4} L{mx+58*s:.0f},{base-4} L{mx+46*s:.0f},{base-150*s:.0f} Z", 0, INK, .9, "url(#hatch)"))
    g.append(stroke(f"M{mx-40*s:.0f},{base-60*s:.0f} Q{mx:.0f},{base-50*s:.0f} {mx+52*s:.0f},{base-62*s:.0f}", 2.5, INK, .8))
    g.append(stroke(f"M{mx+30*s:.0f},{hcy+10:.0f} Q{mx+44*s:.0f},{base-210*s:.0f} {mx-36*s:.0f},{base-150*s:.0f}", 9, INK, 1) + stroke(f"M{mx+30*s:.0f},{hcy+10:.0f} Q{mx+44*s:.0f},{base-210*s:.0f} {mx-36*s:.0f},{base-150*s:.0f}", 4, PAPER, 1))
    g.append(ear_call(mx, base, s, -1))
    # ONE red object: the call-thread from his phone to hers, arcing over the seam
    p0 = (hx + 40, base - 330); p1 = (mx - 40*s, base - 330*s)
    d = f"M{p0[0]},{p0[1]} C{p0[0]+120},{p0[1]-200} {p1[0]-120},{p1[1]-200} {p1[0]:.0f},{p1[1]:.0f}"
    g.append(f'<g filter="url(#wash)">' + stroke(d, 6, RED, .95) + '</g>')
    return "".join(g)

SCENES.update({"twocalls": sc_twocalls}); SHIFT.update({"twocalls": -40})

# ---------- v8 (4 Dec): 2 AM डायरी pages 2–6 — the friend who holds the group (3 parts), typing bubble, father's list ----------
def mat(x0, x1, y, op=1):
    """woven durrie on the ground (perspective strip)."""
    g = [stroke(f"M{x0},{y} L{x1},{y} L{x1-30},{y-60} L{x0+30},{y-60} Z", 3.5, INK, op, PAPER)]
    for k in range(1, 6):
        xx = x0 + (x1 - x0) * k / 6
        g.append(stroke(f"M{xx:.0f},{y} L{xx + (k-3)*4:.0f},{y-60}", 1.4, INK, .45*op))
    g.append(stroke(f"M{x0+14},{y-20} L{x1-14},{y-20} M{x0+22},{y-42} L{x1-22},{y-42}", 1.2, INK, .35*op))
    return "".join(g)

def glass(x, y, s=1.0, op=1):
    """cutting-chai glass."""
    return stroke(f"M{x-10*s:.0f},{y-30*s:.0f} L{x-7*s:.0f},{y:.0f} L{x+7*s:.0f},{y:.0f} L{x+10*s:.0f},{y-30*s:.0f}", 2.6*s, INK, op, PAPER) + stroke(f"M{x-9*s:.0f},{y-14*s:.0f} L{x+9*s:.0f},{y-14*s:.0f}", 1.4*s, INK, .6*op)

def sc_canopy(r):
    """भाग 1/3 — friends sit dry on a durrie under a cloth canopy, laughing, phones out; the canopy stands only because
    ONE friend stands outside in the rain holding its RED pole up with both hands. Nobody under it sees him."""
    g = []; base = 1700
    g.append(floor(base))
    # rain everywhere except under the canopy
    g.append(rain(r, 90, 1000, 1690, 780, 1030)); g.append(rain(r, 40, 1060, 1690, 40, 175))
    # left support: a tree trunk the canopy is tied to
    g.append(stroke(f"M150,{base} Q160,1400 140,1090 M182,{base} Q186,1400 196,1100", 5))
    g.append(stroke("M140,1090 Q110,1040 70,1030 M196,1100 Q230,1050 270,1046 M168,1095 Q170,1040 160,1000", 4))
    for k in range(7): g.append(stroke(f"M{150 + r.randint(-8,8)},{1200 + k*60} l10,18", 1.5, INK, .5))
    # canopy cloth: tied at the tree (left) and held up at the pole (right)
    px, ptop = 760, 1150
    cloth = f"M176,1180 Q470,1250 {px},{ptop} L{px-10},{ptop+46} Q470,1300 180,1226 Z"
    g.append(stroke(cloth, 4, INK, 1, PAPER)); g.append(stroke(cloth, 0, INK, .5, "url(#hatch2)"))
    g.append(stroke(f"M176,1180 l-6,24 M180,1196 l-14,8", 2.5))
    for k in range(6):   # rain bouncing off the cloth
        x = 260 + k*90; y = 1196 + (x-176)*0.02
        g.append(stroke(f"M{x},{y-40} l-6,22 M{x+20},{y-24} l6,-10", 1.4, INK, .5))
    # the durrie + three friends sitting dry, a glass of chai, one phone
    g.append(mat(220, 700, base))
    sb = base - 8 - 150*.82   # a long wooden bench on the durrie
    g.append(stroke(f"M236,{sb:.0f} L690,{sb:.0f} L690,{sb+16:.0f} L236,{sb+16:.0f} Z", 3.5, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M256,{sb+16:.0f} L252,{base-8} M670,{sb+16:.0f} L674,{base-8} M462,{sb+16:.0f} L462,{base-8}", 5))
    g.append(seated_back(290, base - 8, .82, 1)); g.append(seated_back(600, base - 8, .82, -1)); g.append(seated_back(440, base - 8, .78, 1))
    g.append(glass(500, base - 14, 1.0)); g.append(glass(650, base - 16, .9))
    g.append(f'<rect x="598" y="{base-230}" width="20" height="34" rx="4" fill="{INK}" transform="rotate(-14 608 {base-213})"/>')
    # ONE red object: the pole, from the canopy corner to the ground, held by him
    g.append(red_fill(f"M{px-7},{ptop-8} L{px+7},{ptop-8} L{px+9},{base} L{px-9},{base} Z"))
    g.append(f'<ellipse cx="{px}" cy="{base+2}" rx="30" ry="6" fill="url(#hatch)" opacity=".5"/>')
    # him: outside, in the rain, facing the pole (left), both hands gripping it
    mx = 860; s = 1.08
    def P(dx, dy): return f"{mx - dx*s:.0f},{base + dy*s:.0f}"
    g.append(figure(mx, base, s, -1, arm=None, hatch="hatch2"))
    g.append(arm(P(30, -262), P(70, -300), f"{px+10},{base-330*s:.0f}", s)); g.append(hand(px + 12, base - 330*s, 1.1))
    g.append(arm(P(30, -250), P(66, -220), f"{px+10},{base-238*s:.0f}", s)); g.append(hand(px + 12, base - 238*s, 1.1))
    # water streaming off him
    for k in range(5): g.append(stroke(f"M{mx + r.randint(-40,40)},{base - r.randint(20,260)} l0,{r.randint(14,26)}", 2, INK, .55))
    g.append(f'<ellipse cx="{mx+10}" cy="{base+6}" rx="90" ry="10" fill="none" stroke="{INK}" stroke-width="1.6" opacity=".5"/>')
    return "".join(g)

def sc_fallen(r):
    """भाग 2/3 — the rain has stopped. The durrie is empty: three chai glasses left behind, the cloth heaped on the ground.
    He sits alone on the wet ground beside the RED pole, now lying flat. Stars, no one."""
    g = []; base = 1700
    g.append(floor(base))
    g.append(stroke(f"M150,{base} Q160,1400 140,1090 M182,{base} Q186,1400 196,1100", 5))
    g.append(stroke("M140,1090 Q110,1040 70,1030 M196,1100 Q230,1050 270,1046 M168,1095 Q170,1040 160,1000", 4))
    # crescent moon + a few stars, top right
    g.append(f'<circle cx="900" cy="1060" r="34" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/><circle cx="916" cy="1050" r="30" fill="{PAPER}"/>')
    for x, y in [(780, 1030), (980, 1150), (700, 1110), (850, 1180)]: g.append(stroke(f"M{x-8},{y} L{x+8},{y} M{x},{y-8} L{x},{y+8}", 2, INK, .6))
    # the cloth slumped from the tree to the ground
    heap = f"M176,1180 Q200,1420 260,{base-80} Q380,{base-30} 520,{base-40} Q600,{base-30} 640,{base-10} L230,{base-6} Q190,1500 176,1226 Z"
    g.append(stroke(heap, 4, INK, 1, PAPER)); g.append(stroke(heap, 0, INK, .45, "url(#hatch2)"))
    g.append(stroke(f"M300,{base-60} q40,-30 90,-6 M420,{base-44} q50,-26 100,4", 2, INK, .6))
    # empty durrie edge peeking out + three glasses left behind + slippers prints
    g.append(glass(420, base - 4, 1.0, .9)); g.append(glass(470, base - 2, .95, .9)); g.append(glass(560, base - 6, 1.0, .9))
    for k in range(4): g.append(f'<ellipse cx="{620 + k*60}" cy="{base+12 + (k%2)*10}" rx="12" ry="5" fill="url(#hatch)" opacity=".5"/>')
    # ONE red object: the pole lying on the ground
    g.append(red_fill(f"M600,{base-18} L1000,{base-30} L1002,{base-16} L602,{base-4} Z"))
    # puddles
    g.append(f'<ellipse cx="880" cy="{base+16}" rx="120" ry="12" fill="none" stroke="{INK}" stroke-width="1.6" opacity=".5"/>')
    # him: sitting on the ground, knees up, head down, facing left, beside the pole
    # an upturned crate he sits on
    g.append(stroke(f"M690,{base} L690,{base-140} L840,{base-140} L840,{base} Z", 4, INK, 1, PAPER))
    for k in (1, 2): g.append(stroke(f"M690,{base-140+k*46} L840,{base-140+k*46}", 2, INK, .6))
    g.append(stroke(f"M700,{base-136} L830,{base-4}", 2, INK, .5))
    g.append(seated_back(780, base + 10, 1.0, -1))
    return "".join(g)

def brackets(x0, y0, x1, y1, L=60, w=6):
    return stroke(f"M{x0},{y0+L} L{x0},{y0} L{x0+L},{y0} M{x1-L},{y0} L{x1},{y0} L{x1},{y0+L} M{x1},{y1-L} L{x1},{y1} L{x1-L},{y1} M{x0+L},{y1} L{x0},{y1} L{x0},{y1-L}", w)

def sc_frame(r):
    """भाग 3/3 — four friends pose inside the camera frame (viewfinder brackets), arms over shoulders, one waving.
    Outside the frame, alone at the right, the one who planned it all holds the RED camera to his face."""
    g = []; base = 1700
    g.append(floor(base))
    # a sea-side railing behind them (the trip he planned)
    g.append(stroke("M60,1420 L1020,1420 M60,1450 L1020,1450", 3, INK, .55))
    for x in range(80, 1020, 70): g.append(stroke(f"M{x},1420 L{x},{base-150}", 2.5, INK, .45))
    g.append(stroke("M60,1300 Q200,1290 340,1302 T620,1300 T900,1296 T1020,1300", 2, INK, .4))
    g.append(f'<circle cx="230" cy="1210" r="44" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    for k in range(6): a = k*30 - 150; g.append(stroke(f"M{230+60*math.cos(math.radians(a)):.0f},{1210+60*math.sin(math.radians(a)):.0f} l{18*math.cos(math.radians(a)):.0f},{18*math.sin(math.radians(a)):.0f}", 2.5, INK, .5))
    # the group inside the viewfinder
    xs = [190, 300, 410, 520]
    for k, x in enumerate(xs):
        g.append(f'<ellipse cx="{x}" cy="{base+4}" rx="46" ry="7" fill="url(#hatch)" opacity=".45"/>')
        g.append(figure(x, base, .9, 1 if k < 2 else -1, arm=("up" if k == 0 else None), hatch=("hatch" if k % 2 else "hatch2")))
    for a, b in zip(xs, xs[1:]):   # arms over each other's shoulders
        g.append(arm(f"{a+28},{base-236}", f"{(a+b)/2:.0f},{base-262}", f"{b-26},{base-236}", .9))
    g.append(brackets(110, 1080, 620, base + 30))
    g.append(f'<circle cx="590" cy="1110" r="9" fill="{INK}"/>')
    # him, OUTSIDE the frame, facing left, camera to his face
    mx = 850; s = 1.06
    g.append(f'<ellipse cx="{mx}" cy="{base+4}" rx="56" ry="8" fill="url(#hatch)" opacity=".5"/>')
    g.append(figure(mx, base, s, -1, arm=None, hatch="hatch2"))
    cx, cy = mx - 70*s, base - 318*s
    g.append(arm(f"{mx - 30*s:.0f},{base-262*s:.0f}", f"{mx-70*s:.0f},{base-240*s:.0f}", f"{cx+18:.0f},{cy+30:.0f}", s))
    g.append(red_fill(f"M{cx-46:.0f},{cy-28:.0f} L{cx+30:.0f},{cy-28:.0f} L{cx+30:.0f},{cy+30:.0f} L{cx-46:.0f},{cy+30:.0f} Z"))
    g.append(stroke(f"M{cx-30:.0f},{cy-28:.0f} l6,-12 h20 l6,12", 3))
    g.append(f'<circle cx="{cx-14:.0f}" cy="{cy+1:.0f}" r="17" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/><circle cx="{cx-14:.0f}" cy="{cy+1:.0f}" r="8" fill="{INK}"/>')
    g.append(hand(cx + 22, cy + 32, 1.1))
    return "".join(g)

def sc_typing(r):
    """'एक बात बोलूँ?' — 2 AM, he sits up on the edge of his bed, phone in both hands; over his head, hanging from the
    ceiling by a thin thread like a weight, a huge RED speech bubble with three 'typing…' dots."""
    g = []; base = 1700
    g.append(floor(base))
    # window with moon (left), wall clock at 2
    g.append(stroke("M110,1060 h200 v230 h-200 Z M210,1060 v230 M110,1175 h200", 5))
    g.append(f'<circle cx="160" cy="1105" r="22" fill="{PAPER}" stroke="{INK}" stroke-width="3"/><circle cx="170" cy="1099" r="19" fill="url(#hatch)"/>')
    g.append(f'<circle cx="900" cy="1110" r="46" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>' + stroke("M900,1110 L900,1080 M900,1110 L926,1096", 4))
    for k in range(12): a = math.radians(k*30); g.append(stroke(f"M{900+38*math.cos(a):.0f},{1110+38*math.sin(a):.0f} l{4*math.cos(a):.0f},{4*math.sin(a):.0f}", 2))
    # bed: frame, mattress, crumpled sheet, pillow
    T = base - 150
    g.append(stroke(f"M300,{base} L300,{T-110} L330,{T-110} L330,{T} M330,{T} L940,{T} L940,{base} M300,{base-60} L940,{base-60}", 5))
    g.append(stroke(f"M330,{T} Q630,{T-40} 940,{T-4} L940,{T}", 4, INK, 1, PAPER))
    g.append(stroke(f"M340,{T-30} Q380,{T-70} 450,{T-44} Q430,{T-10} 345,{T-6} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M760,{T-16} Q830,{T-50} 920,{T-12}", 2.5, INK, .6))
    # him: sitting on the bed edge, back three-quarter, head bent over the phone
    hx = 600
    g.append(seated_back(hx, base, 1.0, 1))
    g.append(f'<rect x="{hx+50}" y="{base-210}" width="24" height="38" rx="5" fill="{INK}" transform="rotate(24 {hx+62} {base-191})"/>')
    # ONE red object: the 'typing…' bubble hanging over his head on a thread from the ceiling
    bx, by = hx + 20, 1150
    g.append(stroke(f"M{bx},1000 L{bx},{by-96}", 2, INK, .8))
    bub = f"M{bx-150},{by-40} Q{bx-150},{by-96} {bx-90},{by-96} L{bx+90},{by-96} Q{bx+150},{by-96} {bx+150},{by-40} L{bx+150},{by+20} Q{bx+150},{by+76} {bx+90},{by+76} L{bx-30},{by+76} L{bx-70},{by+118} L{bx-64},{by+76} L{bx-90},{by+76} Q{bx-150},{by+76} {bx-150},{by+20} Z"
    g.append(red_fill(bub))
    for k in (-60, 0, 60): g.append(f'<circle cx="{bx+k}" cy="{by-10}" r="17" fill="{PAPER}"/>')
    return "".join(g)

def sc_almirah(r):
    """'बाद में' — papa's steel almirah stands open: his shirts still on hangers, folded dhoti, an unopened gift box.
    Taped inside the door, a RED list with empty boxes — not one line struck off. The son stands before it, back to us."""
    g = []; base = 1700
    g.append(floor(base))
    x0, x1, y0 = 360, 720, 1100
    # body of the almirah
    g.append(stroke(f"M{x0},{y0} L{x1},{y0} L{x1},{base} L{x0},{base} Z", 5, INK, 1, PAPER))
    g.append(stroke(f"M{x0+14},{y0+14} L{x1-14},{y0+14} L{x1-14},{base-14} L{x0+14},{base-14} Z", 2, INK, .6))
    # rod + 3 shirts on hangers
    g.append(stroke(f"M{x0+20},{y0+60} L{x1-20},{y0+60}", 4))
    for k, sx in enumerate([440, 540, 640]):
        g.append(stroke(f"M{sx},{y0+60} q-4,-14 8,-14 M{sx},{y0+60} L{sx-46},{y0+86} M{sx},{y0+60} L{sx+46},{y0+86}", 3))
        shirt = f"M{sx-46},{y0+86} L{sx-58},{y0+130} L{sx-40},{y0+136} L{sx-40},{y0+330} L{sx+40},{y0+330} L{sx+40},{y0+136} L{sx+58},{y0+130} L{sx+46},{y0+86} Q{sx},{y0+100} {sx-46},{y0+86} Z"
        g.append(stroke(shirt, 3.5, INK, 1, "url(#hatch2)" if k == 1 else PAPER))
        g.append(stroke(f"M{sx},{y0+94} L{sx},{y0+330}", 1.6, INK, .7))
        for b in range(4): g.append(f'<circle cx="{sx+5}" cy="{y0+130+b*48}" r="3" fill="{INK}"/>')
    # shelf with folded clothes + gift box still wrapped
    sy = y0 + 420
    g.append(stroke(f"M{x0+14},{sy} L{x1-14},{sy}", 4))
    for k in range(3): g.append(stroke(f"M{x0+40},{sy-16-k*22} h140 v20 h-140 Z", 2.5, INK, 1, PAPER))
    g.append(stroke(f"M{x0+220},{sy} v-70 h110 v70 Z M{x0+275},{sy} v-70 M{x0+220},{sy-36} h110", 3, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{x0+262},{sy-70} q13,-20 13,0 q0,-20 13,0", 2.5))
    sy2 = sy + 150; g.append(stroke(f"M{x0+14},{sy2} L{x1-14},{sy2}", 4))
    g.append(stroke(f"M{x0+60},{sy2-14} q30,-40 70,0 Z M{x0+180},{sy2} v-40 h70 v40", 3))   # old shoes box + cap
    # left door swung open (perspective), right door swung open with the list
    g.append(stroke(f"M{x0},{y0} L{x0-150},{y0+40} L{x0-150},{base-30} L{x0},{base} Z", 5, INK, 1, PAPER))
    g.append(stroke(f"M{x0-20},{y0+380} L{x0-20},{y0+470}", 6))
    g.append(stroke(f"M{x1},{y0} L{x1+170},{y0+40} L{x1+170},{base-30} L{x1},{base} Z", 5, INK, 1, PAPER))
    # ONE red object: the 'बाद में' list taped inside the right door — boxes all empty
    lx, ly = x1 + 30, y0 + 110
    g.append(red_fill(f"M{lx},{ly} L{lx+116},{ly+22} L{lx+116},{ly+300} L{lx},{ly+284} Z"))
    for k in range(6):
        yy = ly + 46 + k*40
        g.append(f'<rect x="{lx+12}" y="{yy + k*3}" width="16" height="16" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
        g.append(stroke(f"M{lx+38},{yy+10+k*3} q30,-4 64,4", 2.5, PAPER, .9))
    g.append(stroke(f"M{lx+30},{ly-6} l40,10 M{lx+80},{ly+296} l30,6", 6, INK, .35))   # tape
    # the son, back to us, at the left, one hand on the open door
    sx = 200
    g.append(f'<ellipse cx="{sx}" cy="{base+4}" rx="60" ry="8" fill="url(#hatch)" opacity=".5"/>')
    sv, rh, lh = back_walker(sx, base, 1.12, 1, stride=0.0)
    g.append(sv); g.append(hand(*rh, 1.1))
    return "".join(g)

SCENES.update({"canopy": sc_canopy, "fallen": sc_fallen, "frame": sc_frame, "typing": sc_typing, "almirah": sc_almirah})
SHIFT.update({"canopy": -40, "fallen": -40, "frame": -40, "typing": -40, "almirah": -40})

# ---------- v7.2 (5 Dec 2026): pg035–pg039 ----------
def letter(x, y, w=120, h=86, rot=0):
    """RED folded letter / offer letter held up, top-left at (x, y)."""
    d = f"M{x},{y} L{x+w},{y} L{x+w},{y+h} L{x},{y+h} Z"
    lines = "".join(stroke(f"M{x+14},{y+22+k*16} L{x+w-14 - (30 if k == 3 else 0)},{y+22+k*16}", 2, PAPER, .85) for k in range(4))
    return f'<g transform="rotate({rot} {x+w/2} {y+h/2})">' + red_fill(d) + lines + stroke(f"M{x},{y+h*.33} L{x+w},{y+h*.33}", 1.5, INK, .5) + '</g>'

def phone_hold(x, base, s=1.0, f=1):
    """front arm bent so a phone is held at chest height, screen toward the face; head bowed over it."""
    def P(dx, dy): return f"{x+dx*s*f:.0f},{base+dy*s:.0f}"
    px, py = x + 46*s*f, base - 236*s
    return (arm(P(30, -262), P(60, -200), f"{px:.0f},{py:.0f}", s) + hand(px, py + 4, s)
            + f'<rect x="{px - 11*s:.0f}" y="{py - 26*s:.0f}" width="{22*s:.0f}" height="{36*s:.0f}" rx="4" fill="{INK}" transform="rotate({-20*f} {px:.0f} {py:.0f})"/>'
            + head(x + 8*s*f, base - 306*s, s, 26*f, f))

def sc_boast(r):
    """पापा ने बस 'ठीक है' कहा — but at the chai stall, back turned to the lane, papa holds up the son's RED offer letter
    to three neighbours. The son watches from behind the lane wall; papa can't see him."""
    g = []; base = 1700
    g.append(floor(base))
    # chai stall at the right: counter, kettle on a stove, hanging glasses, awning
    g.append(stroke("M780,1240 L1030,1220 L1030,1262 L780,1280 Z", 4, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M800,1280 L800,{base} M1010,1262 L1010,{base}", 4))
    g.append(stroke(f"M790,{base-190} L1020,{base-190} L1020,{base} L790,{base} Z", 4, INK, 1, PAPER))
    for k in range(3): g.append(stroke(f"M806,{base-150+k*46} L1004,{base-150+k*46}", 1.5, INK, .5))
    g.append(stroke(f"M880,{base-190} l0,-26 h60 l0,26 M890,{base-216} q20,-60 40,0 M940,{base-206} q24,-6 26,-26", 3.5, INK, 1, PAPER))
    for k in range(3): g.append(stroke(f"M{850 + k*24},{1300} l0,24 M{842 + k*24},{1300} l4,30 l12,0 l4,-30", 2, INK, .7))
    for k in range(3): g.append(stroke(f"M{905 + k*8},{base-232 - k*16} q-8,-10 0,-20", 2, INK, .45))
    # bench with two neighbours (seated, facing left toward papa) + one standing with a glass
    g.append(stroke(f"M560,{base-120} L770,{base-120} L770,{base-104} L560,{base-104} Z", 3.5, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M576,{base-104} L572,{base} M754,{base-104} L758,{base}", 5))
    g.append(seated_back(640, base - 104 + 30, .74, -1)); g.append(seated_back(730, base - 104 + 30, .72, -1))
    g.append(glass(600, base - 112, .9))
    # papa: facing right (to them), kurta, glasses on head, one arm high holding the RED letter
    px = 420; s = 1.1
    g.append(f'<ellipse cx="{px}" cy="{base+6}" rx="70" ry="9" fill="url(#hatch)" opacity=".5"/>')
    g.append(figure(px, base, s, 1, None, "hatch2"))
    def P(dx, dy): return f"{px+dx*s:.0f},{base+dy*s:.0f}"
    g.append(stroke(f"M{P(-40,-150)} L{P(-44,-90)} L{P(44,-90)} L{P(40,-150)}", 4*s, INK, 1, "url(#hatch2)"))   # kurta hem
    g.append(stroke(f"M{P(-22,-336)} q10,-8 20,0 q10,-8 20,0", 2.5*s))   # glasses pushed up on the head
    hx, hy = px + 96*s, base - 372*s
    g.append(arm(P(30, -262), P(80, -290), f"{hx:.0f},{hy:.0f}", s))
    g.append(letter(hx - 30, hy - 112, 128, 92, 8)); g.append(hand(hx, hy, s))
    g.append(stroke(f"M{hx+110},{hy-130} l18,-18 M{hx+126},{hy-96} l26,-4 M{hx+88},{hy-150} l4,-24", 3, INK, .7))   # 'look!' marks
    # the son at the far left, half hidden by the corner of the lane wall, facing right, watching
    sx = 96; t = 1.02
    g.append(figure(sx, base, t, 1, None, "hatch")); g.append(head(sx + 6*t, base - 312*t, t, 8, 1))
    g.append(stroke(f"M30,1080 L110,1080 L110,{base} L30,{base} Z", 5, INK, 1, PAPER))
    for k in range(10): g.append(stroke(f"M30,{1110 + k*58} L110,{1110 + k*58}", 2, INK, .5))
    for k in range(10): g.append(stroke(f"M{70 if k % 2 else 50},{1110 + k*58} l0,58", 2, INK, .5))
    g.append(hand(116, base - 252*t, t)); g.append(hand(116, base - 200*t, t))
    return "".join(g)

def paper_plane(x, y, s=1.0, rot=-12):
    d1 = f"M{x-70*s:.0f},{y:.0f} L{x+70*s:.0f},{y-26*s:.0f} L{x-30*s:.0f},{y+14*s:.0f} Z"
    d2 = f"M{x-30*s:.0f},{y+14*s:.0f} L{x+70*s:.0f},{y-26*s:.0f} L{x-16*s:.0f},{y+40*s:.0f} Z"
    return f'<g transform="rotate({rot} {x} {y})">' + red_fill(d2) + red_fill(d1) + '</g>'

def sc_reelplane(r):
    """दोस्ती → 'reel भेजना' — two old friends stand at the far ends of the page, backs half turned, heads down over phones.
    A long empty bench between them that once held both. The only thing that crosses: a tiny RED paper plane (a reel)."""
    g = []; base = 1700
    g.append(floor(base))
    # the long bench in the middle, empty, two chai rings on it
    g.append(stroke(f"M300,{base-130} L780,{base-130} L780,{base-112} L300,{base-112} Z", 4, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M322,{base-112} L318,{base} M758,{base-112} L762,{base} M540,{base-112} L540,{base}", 5))
    g.append(f'<ellipse cx="470" cy="{base-136}" rx="16" ry="4" fill="none" stroke="{INK}" stroke-width="2" opacity=".6"/><ellipse cx="610" cy="{base-136}" rx="16" ry="4" fill="none" stroke="{INK}" stroke-width="2" opacity=".6"/>')
    g.append(stroke(f"M360,{base-150} q10,-14 30,-8", 1.5, INK, .4))
    # three calendar leaves drifting down between them: JAN … JUN … DEC
    for (x, y, rot, lab) in [(380, 1230, -14, "JAN"), (540, 1330, 10, "JUN"), (700, 1430, -8, "DEC")]:
        g.append(f'<g transform="rotate({rot} {x} {y})">' + stroke(f"M{x-40},{y-50} L{x+40},{y-50} L{x+40},{y+46} L{x-40},{y+46} Z", 3, INK, 1, PAPER)
                 + stroke(f"M{x-40},{y-28} L{x+40},{y-28}", 2) + f'<text x="{x}" y="{y-34}" font-family="serif" font-size="18" text-anchor="middle" fill="{INK}">{lab}</text>'
                 + "".join(f'<rect x="{x-32 + (k % 5)*14}" y="{y-18 + (k//5)*16}" width="8" height="8" fill="none" stroke="{INK}" stroke-width="1.2" opacity=".6"/>' for k in range(15)) + '</g>')
    # left friend (facing left, away), right friend (facing right, away), both bent over phones
    g.append(f'<ellipse cx="150" cy="{base+6}" rx="66" ry="9" fill="url(#hatch)" opacity=".5"/>')
    g.append(figure(150, base, 1.06, -1, None, "hatch2")); g.append(phone_hold(150, base, 1.06, -1))
    g.append(f'<ellipse cx="930" cy="{base+6}" rx="66" ry="9" fill="url(#hatch)" opacity=".5"/>')
    g.append(figure(930, base, 1.06, 1, None, "hatch")); g.append(phone_hold(930, base, 1.06, 1))
    # the dotted flight path over the bench, from one phone to the other, and the RED plane mid-way
    g.append(stroke("M196,1440 Q540,1060 884,1440", 2.5, INK, .55).replace('stroke-linecap="round"', 'stroke-dasharray="4 16" stroke-linecap="round"'))
    g.append(paper_plane(560, 1176, 1.0, 4))
    return "".join(g)

def sc_rehearse(r):
    """नहाते वक़्त बहस जीतना — bathroom mirror. In the mirror he stands tall, chest out, finger pointing, the mug held like
    a RED mic. In front of the mirror, the real him: towel on the shoulder, head bowed, the same mug hanging in his hand."""
    g = []; base = 1700
    for x in range(60, 1030, 80): g.append(stroke(f"M{x},1000 L{x},{base}", 1.2, INK, .18))
    for y in range(1000, base, 80): g.append(stroke(f"M60,{y} L1020,{y}", 1.2, INK, .18))
    g.append(floor(base))
    # basin under the mirror
    g.append(stroke(f"M150,{base-330} L520,{base-330} Q500,{base-250} 335,{base-246} Q170,{base-250} 150,{base-330} Z", 4, INK, 1, PAPER))
    g.append(stroke(f"M335,{base-246} L335,{base} M320,{base-246} L320,{base}", 4))
    g.append(stroke(f"M330,{base-330} l0,-34 l30,0", 4)); g.append(stroke(f"M200,{base-344} h40 v14 h-40 Z", 2.5, INK, 1, "url(#hatch)"))
    # mirror
    mx0, mx1, my0, my1 = 160, 510, 1000, base - 360
    g.append(stroke(f"M{mx0-16},{my0-16} H{mx1+16} V{my1+16} H{mx0-16} Z", 5, INK, 1, "url(#hatch2)"))
    g.append(f'<rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0}" fill="{PAPER}"/>')
    g.append(f'<clipPath id="rh"><rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0}"/></clipPath><g clip-path="url(#rh)">')
    rs = 1.42; rx = 330; rb = my1 + 210
    g.append(figure(rx, rb, rs, 1, "up", "hatch2"))
    g.append(head(rx + 2*rs, rb - 312*rs, rs, -10, 1))
    # the mug as a mic, raised to his mouth (other hand) — the ONE red object
    mxh, myh = rx - 40*rs, rb - 300*rs
    g.append(arm(f"{rx-34*rs:.0f},{rb-262*rs:.0f}", f"{rx-70*rs:.0f},{rb-230*rs:.0f}", f"{mxh:.0f},{myh:.0f}", rs))
    g.append(red_fill(f"M{mxh-22:.0f},{myh-38:.0f} L{mxh+22:.0f},{myh-38:.0f} L{mxh+18:.0f},{myh+16:.0f} L{mxh-18:.0f},{myh+16:.0f} Z",
                      stroke(f"M{mxh+22:.0f},{myh-26:.0f} q22,4 16,26 q-4,8 -18,6", 4)))
    g.append(hand(mxh, myh + 10, rs))
    for k in range(3): g.append(stroke(f"M{rx+120},{my0+60+k*34} l{30+k*10},-{8+k*6}", 3, INK, .6))
    g.append('</g>')
    g.append(stroke(f"M{mx0+20},{my0+40} l50,-34 M{mx0+20},{my0+90} l90,-62", 2, INK, .35))
    # the real him: right of the basin, facing the mirror (left), small, head bowed, towel on the shoulder, ink mug hanging
    fx = 720; s = 1.08
    g.append(f'<ellipse cx="{fx}" cy="{base+6}" rx="80" ry="10" fill="url(#hatch)" opacity=".5"/>')
    g.append(figure(fx, base, s, -1, None, "hatch"))
    g.append(head(fx - 4*s, base - 298*s, s, -30, -1))
    g.append(stroke(f"M{fx-36*s:.0f},{base-270*s:.0f} Q{fx:.0f},{base-292*s:.0f} {fx+38*s:.0f},{base-266*s:.0f} L{fx+44*s:.0f},{base-170*s:.0f} L{fx+20*s:.0f},{base-174*s:.0f} L{fx+16*s:.0f},{base-250*s:.0f} Z", 3.5, INK, 1, PAPER))
    for k in range(4): g.append(stroke(f"M{fx+22*s:.0f},{base-(240-k*18)*s:.0f} l18,2", 1.5, INK, .6))
    hx, hy = fx - 46*s, base - 150*s
    g.append(stroke(f"M{hx-16:.0f},{hy:.0f} L{hx+16:.0f},{hy:.0f} L{hx+13:.0f},{hy+40:.0f} L{hx-13:.0f},{hy+40:.0f} Z", 3, INK, 1, "url(#hatch2)") + stroke(f"M{hx-16:.0f},{hy+8:.0f} q-16,4 -12,22 q4,6 12,4", 3))
    g.append(hand(hx, hy - 4, s))
    # a bucket at his feet
    g.append(stroke(f"M880,{base-110} L1000,{base-110} L984,{base} L896,{base} Z M878,{base-110} Q940,{base-180} 1002,{base-110}", 4, INK, 1, PAPER))
    g.append(stroke(f"M890,{base-80} L990,{base-80}", 1.6, INK, .6))
    return "".join(g)

def sc_eldest(r):
    """'तू तो समझदार है' — a small boy in his father's oversized coat, sleeves past his hands, carries a RED office briefcase
    and holds his little sister's hand on the way to school. Behind him, by the wall, his own kite and bat lie left behind."""
    g = []; base = 1700
    g.append(floor(base))
    # wall at the back with a school gate sign
    g.append(stroke(f"M60,{base-360} L1020,{base-360}", 3, INK, .55)); g.append(stroke(f"M60,{base-340} L1020,{base-340}", 1.5, INK, .4))
    for x in range(100, 1020, 120): g.append(stroke(f"M{x},{base-360} L{x},{base-150}", 1.5, INK, .3))
    # his things left behind: a kite on the ground with a tangled string, a bat leaning on the wall
    kx, ky = 170, base - 60
    g.append(stroke(f"M{kx},{ky-70} L{kx+60},{ky} L{kx},{ky+40} L{kx-60},{ky} Z M{kx},{ky-70} L{kx},{ky+40} M{kx-60},{ky} L{kx+60},{ky}", 3.5, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M{kx},{ky+40} q20,40 -10,30 q-40,-10 0,-20 q50,4 40,40 q-10,20 30,10", 2, INK, .7))
    g.append(stroke(f"M290,{base-6} L350,{base-260} L366,{base-256} L306,{base}", 3.5, INK, 1, PAPER)); g.append(stroke(f"M350,{base-260} L360,{base-310}", 6))
    # little sister (behind, smaller), holding his hand
    sv, sh = child(470, base, 1.08, 1); g.append(sv)
    g.append(stroke(f"M{470-20*1.08:.0f},{base-236*1.08-20:.0f} q-30,10 -26,40 M{470+26*1.08:.0f},{base-236*1.08-20:.0f} q30,10 26,40", 4, INK, .9))   # two pigtails
    # him: child, but in an oversized adult coat down to the knees, sleeves too long
    cx = 660; s = 1.55
    cv, ch = child(cx, base, s, 1); g.append(cv)
    def P(dx, dy): return f"{cx+dx*s:.0f},{base+dy*s:.0f}"
    coat = f"M{P(-34,-206)} Q{P(-52,-150)} {P(-50,-60)} L{P(52,-60)} Q{P(54,-150)} {P(34,-206)} Q{P(0,-218)} {P(-34,-206)} Z"
    g.append(stroke(coat, 4, INK, 1, "url(#hatch)")); g.append(stroke(coat, 0, INK, 1, "none"))
    g.append(stroke(f"M{P(0,-210)} L{P(2,-60)} M{P(-6,-206)} L{P(-20,-170)} L{P(0,-150)} M{P(6,-206)} L{P(20,-170)} L{P(2,-150)}", 2.5, INK, .8))
    for b in range(3): g.append(f'<circle cx="{cx+8*s:.0f}" cy="{base-(140-b*26)*s:.0f}" r="4" fill="{INK}"/>')
    g.append(head(cx + 4*s, base - 236*s, s, 4, 1))
    # long sleeve forward to the briefcase handle, long sleeve back to his sister's hand
    bx, by = cx + 90*s, base - 120*s
    g.append(arm(P(28, -196), P(64, -150), f"{bx:.0f},{by:.0f}", 1.5))
    g.append(arm(P(-28, -196), P(-58, -150), f"{sh[0]+6:.0f},{sh[1]+4:.0f}", 1.4)); g.append(hand(sh[0] + 4, sh[1] + 6, .9))
    # the RED briefcase, almost as big as his torso, dragging him to one side
    g.append(red_fill(f"M{bx-58:.0f},{by+18:.0f} L{bx+70:.0f},{by+18:.0f} L{bx+70:.0f},{by+112:.0f} L{bx-58:.0f},{by+112:.0f} Z",
                      stroke(f"M{bx-20:.0f},{by+18:.0f} l0,-14 q0,-8 8,-8 h22 q8,0 8,8 l0,14", 4) + stroke(f"M{bx-58:.0f},{by+50:.0f} L{bx+70:.0f},{by+50:.0f}", 2, PAPER, .8)))
    g.append(hand(bx, by + 2, 1.2))
    return "".join(g)

def sc_smallbed(r):
    """'घर में बैठे-बैठे घर जाना है' — a grown man sits hunched on his small childhood bed under a lamp. On the wall
    his shadow is a CHILD's. Height marks on the door frame stop at a child's height. By his foot: his old RED spinning top."""
    g = []; base = 1700
    g.append(floor(base))
    # door frame at the left with pencil height marks (they stop low)
    g.append(stroke(f"M90,1000 L90,{base} M150,1000 L150,{base} M90,1000 L150,1000", 4))
    for k, y in enumerate([1600, 1560, 1515, 1474, 1440]): g.append(stroke(f"M150,{y} l34,0", 2.5)); g.append(f'<text x="190" y="{y+6}" font-family="Caveat,cursive" font-size="22" fill="{INK}" opacity=".7">{6+k*2}</text>')
    # lamp on a stool, left of the bed (the light source)
    g.append(stroke(f"M270,{base} L270,{base-170} M240,{base} L300,{base} M222,{base-170} L318,{base-170}", 4))
    g.append(stroke(f"M270,{base-170} L270,{base-250}", 3)); g.append(stroke(f"M230,{base-250} L310,{base-250} L290,{base-310} L250,{base-310} Z", 3.5, INK, 1, PAPER))
    for k in range(5): a = math.radians(-60 + k*30); g.append(stroke(f"M{270+60*math.cos(a):.0f},{base-270+60*math.sin(a):.0f} l{20*math.cos(a):.0f},{20*math.sin(a):.0f}", 2, INK, .45))
    # the shadow on the wall: a small CHILD sitting, hugging his knees (soft ink silhouette)
    sx, sy = 690, 1515
    sil = (f'<circle cx="{sx}" cy="{sy-150}" r="36"/>'
           f'<path d="M{sx-38},{sy-110} Q{sx-58},{sy-40} {sx-40},{sy+20} L{sx+90},{sy+20} L{sx+96},{sy+110} L{sx+128},{sy+110} L{sx+120},{sy-14} L{sx+20},{sy-20} Q{sx+34},{sy-80} {sx+30},{sy-110} Q{sx},{sy-124} {sx-38},{sy-110} Z"/>'
           f'<path d="M{sx+18},{sy-96} Q{sx+80},{sy-70} {sx+100},{sy-30} L{sx+86},{sy-18} Q{sx+60},{sy-56} {sx+12},{sy-70} Z"/>')
    g.append(f'<g fill="{INK}" opacity=".26">{sil}</g>')
    # the small bed: low, short, a pillow with a star print and an old blanket
    bx0, bx1, bt = 340, 800, base - 160
    g.append(stroke(f"M{bx0},{base} L{bx0},{bt-90} L{bx0+26},{bt-90} L{bx0+26},{bt} M{bx0},{bt} L{bx1},{bt} L{bx1},{base} M{bx0},{base-40} L{bx1},{base-40}", 5))
    g.append(stroke(f"M{bx0+26},{bt} Q{(bx0+bx1)/2},{bt-30} {bx1},{bt-2} L{bx1},{bt}", 4, INK, 1, PAPER))
    g.append(stroke(f"M{bx0+34},{bt-24} Q{bx0+70},{bt-60} {bx0+130},{bt-36} Q{bx0+112},{bt-8} {bx0+38},{bt-6} Z", 3, INK, 1, PAPER))
    for k in range(3): g.append(stroke(f"M{bx0+60+k*24},{bt-30} l4,-8 l4,8 l-8,-4 h8 Z", 1.5, INK, .7))
    # him: grown man sitting on the edge, knees too high for the low bed, head bowed
    g.append(seated_back(540, base, 1.08, 1))
    # his old RED spinning top on the floor by his feet
    tx, ty = 760, base - 8
    g.append(red_fill(f"M{tx-34},{ty-52} Q{tx},{ty-74} {tx+34},{ty-52} Q{tx+30},{ty-20} {tx},{ty} Q{tx-30},{ty-20} {tx-34},{ty-52} Z",
                      stroke(f"M{tx},{ty-66} L{tx},{ty-86}", 4) + stroke(f"M{tx-30},{ty-44} Q{tx},{ty-34} {tx+30},{ty-44}", 2, PAPER, .8)))
    g.append(stroke(f"M{tx+40},{ty-70} q40,-20 60,10 q10,24 40,10", 2, INK, .7))   # its string
    return "".join(g)

SCENES.update({"boast": sc_boast, "reelplane": sc_reelplane, "rehearse": sc_rehearse, "eldest": sc_eldest, "smallbed": sc_smallbed})
SHIFT.update({"boast": -40, "reelplane": -40, "rehearse": -40, "eldest": -40, "smallbed": -40})

# ---------- v9 (5 Dec night): reset — share-first scenes with a twist ----------
def sc_gorounder(r):
    """ग्रुप में पहला मैसेज किसका — park merry-go-round: four friends ride it laughing, phones up; ONE friend runs
    outside it, bent forward, pushing it alone, his RED scarf streaming behind. He is the only one not on the ride."""
    g = []; base = 1700
    g.append(floor(base))
    # a few park trees / lamp far behind
    for tx in (110, 960):
        g.append(stroke(f"M{tx},{base} L{tx},{base-330}", 6))
        g.append(f'<ellipse cx="{tx}" cy="{base-400}" rx="80" ry="90" fill="url(#hatch2)" opacity=".5" stroke="{INK}" stroke-width="3"/>')
    # merry-go-round: disc in perspective + centre pole + handle bars
    cx, cy, rx, ry = 560, base - 110, 300, 70
    g.append(f'<ellipse cx="{cx}" cy="{cy+22}" rx="{rx}" ry="{ry}" fill="url(#hatch)" opacity=".55"/>')
    g.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>')
    g.append(stroke(f"M{cx-rx},{cy} L{cx-rx},{cy+22} M{cx+rx},{cy} L{cx+rx},{cy+22}", 4))
    g.append(stroke(f"M{cx-rx},{cy+22} Q{cx},{cy+22+ry*1.25} {cx+rx},{cy+22}", 4))
    for k in range(8):
        a = math.pi * k / 4
        g.append(stroke(f"M{cx},{cy} L{cx+rx*math.cos(a):.0f},{cy+ry*math.sin(a):.0f}", 1.6, INK, .45))
    g.append(stroke(f"M{cx},{cy} L{cx},{cy-260}", 7))
    for a in (0.35, 1.2, 2.3, 2.95):
        x = cx + rx*.82*math.cos(a+math.pi); y = cy + ry*.82*math.sin(a+math.pi)
        g.append(stroke(f"M{x:.0f},{y:.0f} L{x:.0f},{y-150:.0f} L{cx},{cy-250}", 3.5, INK, .8))
    # four friends sitting on the disc, facing in, two with phones up (selfie) — little laugh marks
    def sitter(x, y, sc, f, phone=False):
        # cross-legged on the disc: knees blob, torso, head tilted back laughing, one arm up with a phone or on a bar
        q = []
        q.append(f'<ellipse cx="{x}" cy="{y-10*sc:.0f}" rx="{58*sc:.0f}" ry="{20*sc:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="{4*sc:.1f}"/>')
        q.append(stroke(f"M{x-30*sc:.0f},{y-14*sc:.0f} Q{x-44*sc:.0f},{y-110*sc:.0f} {x-10*sc:.0f},{y-150*sc:.0f} Q{x+20*sc:.0f},{y-160*sc:.0f} {x+34*sc:.0f},{y-130*sc:.0f} Q{x+42*sc:.0f},{y-60*sc:.0f} {x+30*sc:.0f},{y-14*sc:.0f} Z", 4*sc, INK, 1, "url(#hatch2)"))
        q.append(head(x + 6*sc*f, y - 186*sc, sc, -22*f, f))
        if phone:
            ax, ay = x + 50*sc*f, y - 250*sc
            q.append(arm(f"{x+18*sc*f:.0f},{y-140*sc:.0f}", f"{x+56*sc*f:.0f},{y-170*sc:.0f}", f"{ax:.0f},{ay:.0f}", sc))
            q.append(f'<rect x="{ax-9:.0f}" y="{ay-34:.0f}" width="18" height="30" rx="4" fill="{INK}"/>'); q.append(hand(ax, ay, sc))
        else:
            q.append(arm(f"{x-18*sc*f:.0f},{y-140*sc:.0f}", f"{x-60*sc*f:.0f},{y-120*sc:.0f}", f"{x-70*sc*f:.0f},{y-70*sc:.0f}", sc))
        q.append(stroke(f"M{x-34*sc:.0f},{y-230*sc:.0f} l-10,-14 M{x-14*sc:.0f},{y-244*sc:.0f} l0,-18 M{x+8*sc:.0f},{y-238*sc:.0f} l10,-14", 2.5, INK, .7))
        return "".join(q)
    for (x, y, f, ph) in [(430, cy-14, 1, True), (690, cy-14, -1, False), (360, cy+34, 1, False), (600, cy+44, -1, True)]:
        g.append(sitter(x, y, .9, f, ph))
    # motion arcs on the disc rim
    g.append(stroke(f"M{cx-rx+30},{cy+ry+38} Q{cx},{cy+ry+80} {cx+rx-30},{cy+ry+38}", 2.5, INK, .5))
    g.append(stroke(f"M{cx+rx-60},{cy+ry+30} l30,10 l-26,16", 2.5, INK, .5))
    # the pusher: outside the ride at the right, body leaning hard forward (leftward), arms out to the bar, back leg far behind
    px, s = 905, 1.05
    def P(dx, dy): return f"{px+dx*s:.0f},{base+dy*s:.0f}"
    g.append(f'<ellipse cx="{px}" cy="{base+6}" rx="90" ry="10" fill="url(#hatch)" opacity=".5"/>')
    g.append(stroke(f"M{P(-10,-150)} L{P(-60,-10)} L{P(-36,-8)} L{P(10,-120)} L{P(30,-120)} L{P(80,-12)} L{P(104,-10)} L{P(44,-150)} Z", 4*s, INK, 1, PAPER))
    g.append(stroke(f"M{P(-68,-10)} l34,0 M{P(78,-10)} l34,0", 7*s))
    torso = f"M{P(-6,-152)} L{P(48,-150)} L{P(-20,-270)} Q{P(-60,-290)} {P(-86,-262)} Z"
    g.append(stroke(torso, 4*s, INK, 1, "url(#hatch2)"))
    g.append(head(px - 104*s, base - 300*s, s, -38, -1))
    hx, hy = cx + rx*.82*math.cos(0.35) + 18, cy - 120
    g.append(arm(P(-60, -262), P(-120, -240), f"{hx:.0f},{hy:.0f}", s))
    g.append(arm(P(-40, -250), P(-110, -210), f"{hx+6:.0f},{hy+24:.0f}", s))
    g.append(hand(hx, hy, s)); g.append(hand(hx + 6, hy + 24, s))
    for k in range(3): g.append(stroke(f"M{px+70+k*10},{base-300+k*40} l40,0", 2.5, INK, .55))   # effort marks
    # the RED scarf, wrapped at his neck and streaming behind him
    nx, ny = px - 80*s, base - 276*s
    d = (f"M{nx-14:.0f},{ny-10:.0f} Q{nx+60:.0f},{ny-40:.0f} {nx+130:.0f},{ny-20:.0f} Q{nx+200:.0f},{ny:.0f} {nx+240:.0f},{ny-30:.0f} "
         f"L{nx+236:.0f},{ny+4:.0f} Q{nx+190:.0f},{ny+30:.0f} {nx+128:.0f},{ny+12:.0f} Q{nx+60:.0f},{ny-4:.0f} {nx-4:.0f},{ny+18:.0f} Z")
    g.append(red_fill(d))
    return "".join(g)

def sc_packbag(r):
    """लौटते वक़्त बैग भारी — morning of leaving: maa kneels on the floor pressing one more steel box into his overflowing
    RED bag; her dupatta's end runs from her shoulder INTO the bag, tucked in with the boxes. He stands at the door, shoes on,
    looking at his watch."""
    g = []; base = 1700
    g.append(floor(base))
    # door frame on the right, open, light beyond
    g.append(stroke(f"M820,1010 L820,{base} M1000,1010 L1000,{base} M820,1010 L1000,1010", 5))
    for k in range(6): g.append(stroke(f"M{850+k*25},1040 l-20,40", 1.5, INK, .3))
    # a wall calendar with a ringed date and a hanging photo frame
    g.append(stroke("M120,1030 h120 v140 h-120 Z M120,1062 h120", 3, INK, 1, PAPER))
    for k in range(12): g.append(f'<rect x="{130+(k%4)*27}" y="{1074+(k//4)*30}" width="16" height="16" fill="none" stroke="{INK}" stroke-width="1.3" opacity=".6"/>')
    g.append(f'<ellipse cx="{130+3*27+8}" cy="{1074+2*30+8}" rx="16" ry="14" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    # the RED bag, open, overflowing: boxes, a pickle jar, a folded sweater
    bx, by, bw, bh = 380, base - 170, 300, 170
    bag = f"M{bx},{by} L{bx+bw},{by} L{bx+bw-14},{by+bh} L{bx+14},{by+bh} Z"
    # contents first (behind the bag front)
    g.append(stroke(f"M{bx+30},{by+10} l0,-60 l70,0 l0,60", 3.5, INK, 1, "url(#hatch2)"))           # steel box
    g.append(f'<ellipse cx="{bx+65}" cy="{by-50}" rx="35" ry="8" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    g.append(stroke(f"M{bx+120},{by+10} l0,-90 q30,-14 60,0 l0,90", 3.5, INK, 1, PAPER))               # pickle jar
    g.append(stroke(f"M{bx+118},{by-80} h64 v-18 h-64 Z", 3, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{bx+200},{by+10} q10,-50 90,-40 q10,20 0,44", 3.5, INK, 1, "url(#hatch)"))      # sweater
    g.append(red_fill(bag, stroke(f"M{bx+10},{by+40} L{bx+bw-10},{by+40}", 2, PAPER, .8)))
    # maa: kneeling at the left of the bag, leaning in, both hands pressing a box down
    mx, s = 250, 1.0
    def P(dx, dy): return f"{mx+dx*s:.0f},{base+dy*s:.0f}"
    g.append(stroke(f"M{P(-60,0)} Q{P(-70,-60)} {P(-30,-90)} L{P(70,-80)} Q{P(90,-40)} {P(60,0)} Z", 4, INK, 1, "url(#hatch)"))   # folded legs / saree
    g.append(stroke(f"M{P(-40,-80)} Q{P(-50,-190)} {P(0,-250)} Q{P(60,-262)} {P(80,-200)} L{P(70,-90)} Z", 4, INK, 1, "url(#hatch2)"))  # torso leaning
    g.append(f'<ellipse cx="{mx+50*s:.0f}" cy="{base-300*s:.0f}" rx="{36*s:.0f}" ry="{42*s:.0f}" fill="url(#hatch)" stroke="{INK}" stroke-width="3.5"/>')  # pallu over head
    g.append(head(mx + 56*s, base - 290*s, s*.95, 30, 1))
    g.append(stroke(f"M{mx+20*s:.0f},{base-330*s:.0f} Q{mx+96*s:.0f},{base-330*s:.0f} {mx+92*s:.0f},{base-260*s:.0f}", 4, INK, 1))
    hx, hy = bx + 66, by - 64
    g.append(arm(P(40, -230), P(110, -200), f"{hx-10:.0f},{hy:.0f}", s)); g.append(arm(P(20, -210), P(100, -150), f"{hx+12:.0f},{hy+6:.0f}", s))
    g.append(hand(hx - 10, hy, s)); g.append(hand(hx + 12, hy + 6, s))
    # the twist: the end of her dupatta runs from her shoulder down INTO the bag, tucked in among the boxes
    # a hatched cloth ribbon (same hatch as her pallu) from her shoulder, sagging, disappearing under the bag's lip
    x0, y0 = mx + 70*s, base - 240*s
    rib = (f"M{x0:.0f},{y0:.0f} Q{bx+60},{by-210} {bx+204},{by-14} L{bx+212},{by+6} L{bx+186},{by+6} "
           f"Q{bx+50},{by-180} {x0+2:.0f},{y0+20:.0f} Z")
    g.append(stroke(rib, 3.5, INK, 1, PAPER)); g.append(stroke(rib, 0, INK, 1, "url(#hatch)"))
    for k in range(3): g.append(stroke(f"M{bx+190+k*8},{by+2} l3,12", 1.8, INK, .8))   # fringe slipping inside
    g.append(stroke(f"M{bx+178},{by} L{bx+222},{by}", 5, RED, 1))   # bag lip over the cloth
    # him at the door: standing, shoes on, wrist raised to look at his watch, backpack strap
    fx, t = 900, 1.06
    g.append(f'<ellipse cx="{fx}" cy="{base+6}" rx="70" ry="9" fill="url(#hatch)" opacity=".5"/>')
    g.append(figure(fx, base, t, -1, None, "hatch"))
    g.append(head(fx - 6*t, base - 310*t, t, -18, -1))
    wx, wy = fx - 40*t, base - 250*t
    g.append(arm(f"{fx-30*t:.0f},{base-262*t:.0f}", f"{fx-70*t:.0f},{base-200*t:.0f}", f"{wx:.0f},{wy:.0f}", t))
    g.append(f'<circle cx="{wx+4:.0f}" cy="{wy+12:.0f}" r="9" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'); g.append(hand(wx, wy, t))
    g.append(stroke(f"M{fx-20*t:.0f},{base-276*t:.0f} L{fx+30*t:.0f},{base-150*t:.0f}", 6, INK, .9))
    return "".join(g)

def sc_homecall(r):
    """घर के फ़ोन पर acting — night, a small rented room. He stands at the window, phone at his ear, chest up, free hand
    waving like everything is great. Behind his back that hand's twin clutches a crumpled RED paper (the bad news).
    On the bed: an open laptop, files, an empty instant-noodle cup."""
    g = []; base = 1700
    g.append(floor(base))
    # window with city night (moon, building windows)
    g.append(f'<rect x="560" y="1000" width="380" height="300" fill="url(#hatch2)" opacity=".35"/>')
    for bx, bh in [(570, 140), (630, 200), (700, 120), (760, 230), (830, 160), (890, 190)]:
        g.append(f'<rect x="{bx}" y="{1300-bh}" width="52" height="{bh}" fill="url(#hatch)" opacity=".9"/>')
        for k in range(bh // 40): g.append(f'<rect x="{bx+10}" y="{1300-bh+12+k*40}" width="10" height="12" fill="{PAPER}"/><rect x="{bx+30}" y="{1300-bh+12+k*40}" width="10" height="12" fill="{PAPER}"/>')
    g.append(f'<circle cx="610" cy="1050" r="28" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>')
    g.append(stroke("M560,1000 h380 v300 h-380 Z M750,1000 v300", 6))
    # bed at the left with laptop, files, noodle cup
    g.append(stroke(f"M70,{base-150} L430,{base-150} L430,{base} M70,{base-150} L70,{base} M70,{base-60} L430,{base-60}", 5))
    g.append(stroke(f"M70,{base-150} L70,{base-260} L96,{base-260} L96,{base-150}", 5))
    g.append(stroke(f"M100,{base-150} Q250,{base-178} 430,{base-152}", 4, INK, 1, PAPER))
    g.append(stroke(f"M190,{base-168} l70,0 l14,-60 l-70,0 Z", 3.5, INK, 1, "url(#hatch)")); g.append(stroke(f"M180,{base-166} l100,0", 5))   # laptop
    for k in range(3): g.append(stroke(f"M{300+k*14},{base-162-k*6} l60,-8 l6,24 l-60,8 Z", 2.5, INK, 1, PAPER))                              # files
    g.append(stroke(f"M130,{base-160} l6,-40 h30 l6,40 Z", 3, INK, 1, PAPER)); g.append(stroke(f"M140,{base-200} l20,-24", 2.5))                 # noodle cup + fork
    # him: standing at the window, his BACK to us (so we see what the person on the phone can't), phone at ear
    fx, s = 700, 1.12
    g.append(f'<ellipse cx="{fx}" cy="{base+6}" rx="80" ry="10" fill="url(#hatch)" opacity=".5"/>')
    sv = back_walker(fx, base, s, 1, "hatch2", 1, 0.2)
    g.append(sv[0] if isinstance(sv, tuple) else sv)
    def P(dx, dy): return f"{fx+dx*s:.0f},{base+dy*s:.0f}"
    # phone arm up to the ear (right side)
    g.append(arm(P(30, -262), P(70, -230), P(44, -304), s))
    g.append(f'<rect x="{fx+34*s:.0f}" y="{base-350*s:.0f}" width="{18*s:.0f}" height="{40*s:.0f}" rx="4" fill="{INK}"/>')
    g.append(hand(fx + 44*s, base - 304*s, s))
    # sound marks of a cheerful voice toward the window
    for k in range(3): g.append(stroke(f"M{fx+80+k*18},{base-380*s+k*6:.0f} q14,14 0,28", 3, INK, .6))
    # left arm bent behind his back, fist clenched around the RED crumpled paper at the small of his back
    hx, hy = fx - 6*s, base - 170*s
    g.append(arm(P(-34, -262), P(-64, -200), f"{hx:.0f},{hy:.0f}", s))
    cr = (f"M{hx-34:.0f},{hy-20:.0f} L{hx-10:.0f},{hy-34:.0f} L{hx+8:.0f},{hy-24:.0f} L{hx+30:.0f},{hy-36:.0f} L{hx+38:.0f},{hy-8:.0f} "
          f"L{hx+30:.0f},{hy+14:.0f} L{hx+40:.0f},{hy+30:.0f} L{hx+6:.0f},{hy+38:.0f} L{hx-14:.0f},{hy+26:.0f} L{hx-36:.0f},{hy+30:.0f} L{hx-30:.0f},{hy+4:.0f} Z")
    g.append(red_fill(cr, stroke(f"M{hx-20:.0f},{hy-10:.0f} L{hx+6:.0f},{hy+4:.0f} L{hx+20:.0f},{hy-14:.0f} M{hx-10:.0f},{hy+20:.0f} L{hx+14:.0f},{hy+12:.0f}", 2, PAPER, .85)))
    g.append(hand(hx + 4, hy + 2, s))
    return "".join(g)

SCENES.update({"gorounder": sc_gorounder, "packbag": sc_packbag, "homecall": sc_homecall})
SHIFT.update({"gorounder": -40, "packbag": -40, "homecall": -40})

# ---------- v9 (8 Dec 2026): "दीवार पे लिखा" — the turn is PAINTED on a wall inside the drawing ----------
# Inspired by street-wall quote pages (owner, 8 Dec), redrawn in our sketchbook theme: a plaster wall fills the lower
# half; a recurring painter (always on the right, faceless, one RED paint bucket = the only red object) has just
# written the line. still.py (item field `wall`: [x, y, w, h]) paints the turn into the empty plaster box
# WALL_BOX = (120, 1075, 660, 350) in Kalam, line by line. Props sit bottom-left, below the box.
WALL_BOX = (120, 1075, 660, 350)

def wall_base(r, top=1030, base=1690, x0=60, x1=1020):
    g = []
    # plaster panel with a coping line on top, faint wash, chipped corners showing bricks, a few cracks
    g.append(f'<rect x="{x0}" y="{top}" width="{x1-x0}" height="{base-top}" fill="{INK}" opacity=".035"/>')
    g.append(stroke(f"M{x0-10},{top} L{x1+10},{top} M{x0-10},{top-16} L{x1+10},{top-16} M{x0-10},{top-16} L{x0-10},{top} M{x1+10},{top-16} L{x1+10},{top}", 4))
    g.append(stroke(f"M{x0},{top} L{x0},{base} M{x1},{top} L{x1},{base}", 3, INK, .6))
    def bricks(bx, by, cols, rows):
        out = []
        for j in range(rows):
            for i in range(cols):
                xx = bx + i*56 + (28 if j % 2 else 0); yy = by + j*26
                out.append(f'<rect x="{xx}" y="{yy}" width="50" height="20" fill="url(#hatch2)" stroke="{INK}" stroke-width="1.8" opacity=".75"/>')
        return "".join(out)
    g.append(bricks(x0 + 12, top + 14, 2, 3))
    g.append(stroke(f"M{x0+4},{top+6} Q{x0+150},{top+10} {x0+140},{top+60} Q{x0+120},{top+96} {x0+4},{top+100}", 2.5, INK, .7))
    g.append(bricks(x1 - 150, base - 120, 2, 3))
    g.append(stroke(f"M{x1-4},{base-140} Q{x1-170},{base-150} {x1-176},{base-90} Q{x1-170},{base-20} {x1-4},{base-10}", 2.5, INK, .7))
    for _ in range(3):
        cx, cy = r.uniform(x0+200, x1-200), r.uniform(top+380, base-60)
        d = f"M{cx:.0f},{cy:.0f}"
        for k in range(4): cx += r.uniform(-18, 18); cy += r.uniform(12, 26); d += f" L{cx:.0f},{cy:.0f}"
        g.append(stroke(d, 1.6, INK, .45))
    # ground
    g.append(stroke(f"M30,{base} L1050,{base}", 4)); g.append(stroke(f"M80,{base+16} L760,{base+16}", 1.6, INK, .45))
    return "".join(g)

def painter(x=905, base=1690, s=1.0):
    """the recurring wall-painter: faceless, kurta hatch, faces left, brush arm lowered after finishing, RED bucket."""
    g = [f'<ellipse cx="{x}" cy="{base+6}" rx="66" ry="9" fill="url(#hatch)" opacity=".45"/>']
    g.append(figure(x, base, s, -1, None, "hatch2"))
    g.append(head(x - 4*s, base - 310*s, s, -10, -1))
    # brush hand raised at chest height toward the wall, brush tip RED
    hx, hy = x - 96*s, base - 262*s
    g.append(arm(f"{x-30*s:.0f},{base-262*s:.0f}", f"{x-60*s:.0f},{base-210*s:.0f}", f"{hx:.0f},{hy:.0f}", s))
    g.append(stroke(f"M{hx+6:.0f},{hy+6:.0f} L{hx-40:.0f},{hy-30:.0f}", 6, INK))
    g.append(stroke(f"M{hx-38:.0f},{hy-28:.0f} L{hx-52:.0f},{hy-40:.0f}", 9, RED))
    g.append(hand(hx, hy, s))
    # RED paint bucket by his feet, with a handle and a drip
    bx, by = x + 58, base
    bk = f"M{bx-34},{by-70} L{bx+34},{by-70} L{bx+26},{by} L{bx-26},{by} Z"
    g.append(red_fill(bk, stroke(f"M{bx-36},{by-70} Q{bx},{by-118} {bx+36},{by-70}", 3) + f'<ellipse cx="{bx}" cy="{by-70}" rx="34" ry="7" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'))
    return "".join(g)

def sc_wall_calendar(r):
    """December: by the wall a dusty dumbbell with a cobweb, and a wall calendar whose every page is crossed out."""
    g = [wall_base(r)]; base = 1690
    # calendar nailed on the wall, bottom-left, pages curling, all crossed
    cx, cy = 150, 1470
    g.append(stroke(f"M{cx},{cy} h150 v170 h-150 Z", 3, INK, 1, PAPER)); g.append(stroke(f"M{cx},{cy+34} h150", 3))
    g.append(f'<circle cx="{cx+75}" cy="{cy-10}" r="5" fill="{INK}"/>' + stroke(f"M{cx+75},{cy-10} L{cx+20},{cy} M{cx+75},{cy-10} L{cx+130},{cy}", 2))
    for k in range(20):
        xx, yy = cx + 14 + (k % 5)*27, cy + 46 + (k // 5)*30
        g.append(stroke(f"M{xx},{yy} l16,16 M{xx+16},{yy} l-16,16", 1.8, INK, .75))
    for k in range(3): g.append(stroke(f"M{cx+4+k*6},{cy+2} l-30,-{14+k*10} l40,4", 2, INK, .5))   # torn stubs of old months
    # dumbbell on the ground with a cobweb
    dx = 420
    g.append(stroke(f"M{dx},{base-26} L{dx+120},{base-26}", 9))
    for ox in (dx-8, dx+112):
        g.append(f'<rect x="{ox}" y="{base-58}" width="22" height="58" rx="5" fill="url(#hatch)" stroke="{INK}" stroke-width="3"/>')
    g.append(stroke(f"M{dx+30},{base-26} L{dx+60},{base-90} L{dx+92},{base-26} M{dx+44},{base-56} Q{dx+60},{base-48} {dx+78},{base-56} M{dx+52},{base-74} Q{dx+60},{base-70} {dx+68},{base-74}", 1.4, INK, .55))
    g.append(painter()); return "".join(g)

def sc_wall_bench(r):
    """पहले मनाना: a bench against the wall; one person sits turned away, arms crossed; the other end has a cup of tea
    left for him, and a hand-written note folded beside it."""
    g = [wall_base(r)]; base = 1690
    g.append(stroke(f"M120,{base-110} L640,{base-110} M120,{base-96} L640,{base-96} M140,{base-96} L140,{base} M620,{base-96} L620,{base} M160,{base-96} L170,{base-50} M600,{base-96} L590,{base-50}", 5))
    g.append(seated_back(175, base - 96, .74, -1))
    # tea glass + folded note at the far end, offered
    g.append(glass(560, base - 112, 1.0))
    g.append(stroke(f"M480,{base-112} l44,-6 l4,-24 l-44,6 Z", 2.5, INK, 1, PAPER)); g.append(stroke(f"M482,{base-124} l40,-5", 1.4, INK, .6))
    g.append(painter()); return "".join(g)

def sc_wall_stones(r):
    """words hurt: a heap of small stones at the wall's foot (thrown, harmless), a crutch leaning, a healed plaster cast
    left on the ground — every wound that healed lies here."""
    g = [wall_base(r)]; base = 1690
    for _ in range(16):
        x, y = r.uniform(130, 360), base - r.uniform(6, 60); rx, ry = r.uniform(14, 26), r.uniform(9, 16)
        g.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#hatch2)" stroke="{INK}" stroke-width="2.5"/>')
    g.append(stroke(f"M470,{base} L560,{base-300} M470,{base} l-14,4 M548,{base-260} l34,8 M556,{base-300} q20,-14 36,4 l-6,10", 6))   # crutch
    g.append(stroke(f"M600,{base-8} q10,-46 60,-44 l40,6 q8,30 -6,42 Z", 3, INK, 1, PAPER))   # old cast
    for k in range(4): g.append(stroke(f"M{622+k*14},{base-44} l-6,30", 1.4, INK, .5))
    g.append(painter()); return "".join(g)

def sc_wall_pump(r):
    """ज़रूरत पर याद: a street hand-pump by the wall, a queue of empty buckets and lotas lined up in front of it —
    it is visited only when someone is thirsty."""
    g = [wall_base(r)]; base = 1690
    px = 560
    g.append(stroke(f"M{px-20},{base} L{px-20},{base-200} L{px+20},{base-200} L{px+20},{base}", 4, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{px-30},{base-200} h60 v-30 h-60 Z", 4, INK, 1, PAPER))
    g.append(stroke(f"M{px+20},{base-150} q40,0 44,30", 9)); g.append(stroke(f"M{px},{base-230} L{px-110},{base-300}", 8)); g.append(f'<circle cx="{px-112}" cy="{base-301}" r="9" fill="{INK}"/>')
    g.append(f'<ellipse cx="{px}" cy="{base}" rx="90" ry="12" fill="url(#hatch2)" opacity=".6"/>')
    for k, (bx, kind) in enumerate([(150, "b"), (240, "l"), (320, "b"), (410, "l")]):
        if kind == "b":
            g.append(stroke(f"M{bx-28},{base-62} L{bx+28},{base-62} L{bx+20},{base} L{bx-20},{base} Z", 3, INK, 1, PAPER))
            g.append(f'<ellipse cx="{bx}" cy="{base-62}" rx="28" ry="6" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>')
            g.append(stroke(f"M{bx-28},{base-62} Q{bx},{base-96} {bx+28},{base-62}", 2))
        else:
            g.append(stroke(f"M{bx-22},{base} Q{bx-34},{base-40} {bx-12},{base-56} L{bx-10},{base-70} L{bx+10},{base-70} L{bx+12},{base-56} Q{bx+34},{base-40} {bx+22},{base} Z", 3, INK, 1, "url(#hatch2)"))
    g.append(painter()); return "".join(g)

def sc_wall_night(r):
    """2 AM tension: night street, a small lit window high in the wall (someone still awake), crescent moon, a street
    lamp pooling light where the painter stands; a cat asleep on the ground — the world is fine."""
    g = []; base = 1690
    g.append(f'<rect x="0" y="560" width="1080" height="470" fill="url(#hatch2)" opacity=".10"/>')
    g.append(wall_base(r))
    # moon
    g.append(stroke("M940,1100 a44,44 0 1,0 30,70 a34,34 0 1,1 -30,-70 Z", 3.5, INK, 1, PAPER))
    # lamp post at the left with light cone
    g.append(stroke(f"M100,{base} L100,{1110} Q100,1080 140,1080 L170,1080", 6))
    g.append(stroke("M150,1080 l40,0 l-6,22 l-28,0 Z", 3, INK, 1, PAPER))
    for k in range(9): g.append(stroke(f"M{170},{1104} L{110+k*36},{base-8}", 1.2, INK, .22))
    # sleeping cat
    g.append(stroke(f"M380,{base} q-6,-44 50,-46 q46,0 50,46 Z", 3, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M470,{base-34} l10,-18 l6,16 l10,-14 l2,22", 3, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M380,{base-4} q-40,-4 -30,-30", 3))
    g.append(stroke(f"M520,{base-80} q10,-8 18,0 M540,{base-104} q12,-10 22,0", 2, INK, .6))   # z z
    g.append(painter()); return "".join(g)

def sc_wall_road(r):
    """सफ़र: a hill road — a milestone stone at the foot of the wall, a dusty backpack leaning on it with its tag still on,
    and far hills drawn above the wall's coping."""
    g = []; base = 1690
    g.append(stroke("M60,1010 Q220,900 360,980 Q480,890 640,970 Q800,880 1020,990", 3, INK, .5))
    g.append(wall_base(r))
    mx = 200
    g.append(stroke(f"M{mx-60},{base} L{mx-60},{base-120} Q{mx},{base-190} {mx+60},{base-120} L{mx+60},{base} Z", 4, INK, 1, PAPER))
    g.append(stroke(f"M{mx-60},{base-120} Q{mx},{base-190} {mx+60},{base-120} L{mx+60},{base-100} Q{mx},{base-170} {mx-60},{base-100} Z", 0, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{mx-30},{base-70} h60 M{mx-20},{base-46} h40", 3, INK, .6))
    # backpack leaning, tag dangling, dust lines
    bx = 400
    g.append(stroke(f"M{bx-50},{base} Q{bx-62},{base-120} {bx-20},{base-150} L{bx+40},{base-150} Q{bx+70},{base-110} {bx+56},{base} Z", 4, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M{bx-30},{base-90} h70 v40 h-70 Z", 3, INK, 1, PAPER)); g.append(stroke(f"M{bx-10},{base-150} q10,-40 30,0", 4))
    g.append(stroke(f"M{bx+50},{base-120} l26,40 l14,-6 l-12,-12 Z", 2, INK, 1, PAPER))
    for k in range(4): g.append(stroke(f"M{bx-40+k*28},{base-160-k%2*6} l14,-6", 1.4, INK, .5))
    g.append(painter()); return "".join(g)

SCENES.update({"wall_calendar": sc_wall_calendar, "wall_bench": sc_wall_bench, "wall_stones": sc_wall_stones,
               "wall_pump": sc_wall_pump, "wall_night": sc_wall_night, "wall_road": sc_wall_road})

def sc_wall_scale(r):
    """तौलना (9 Dec): a vendor's hand-balance on a wooden crate at the wall's foot — the left pan sinks under a heavy
    stone, the right pan floats up holding only a feather (others by their deeds, ourselves by our intentions)."""
    g = [wall_base(r)]; base = 1690
    # crate
    cx0, cx1, ctop = 130, 470, base - 100
    g.append(stroke(f"M{cx0},{base} L{cx0},{ctop} L{cx1},{ctop} L{cx1},{base} Z", 4, INK, 1, PAPER))
    for k in range(1, 2): g.append(stroke(f"M{cx0},{ctop+k*50} L{cx1},{ctop+k*50}", 2.5, INK, .7))
    g.append(stroke(f"M{cx0+6},{ctop+6} L{cx1-6},{base-6}", 2, INK, .45))
    g.append(f'<rect x="{cx0}" y="{ctop}" width="{cx1-cx0}" height="100" fill="url(#hatch2)" opacity=".35"/>')
    # stand + tilted beam
    px = (cx0 + cx1) // 2; ptop = ctop - 170
    g.append(stroke(f"M{px},{ctop} L{px},{ptop} M{px-50},{ctop} L{px+50},{ctop}", 6))
    g.append(f'<circle cx="{px}" cy="{ptop}" r="8" fill="{INK}"/>')
    import math
    a = math.radians(14); L = 150
    lx, ly = px - L*math.cos(a), ptop + L*math.sin(a); rx_, ry_ = px + L*math.cos(a), ptop - L*math.sin(a)
    g.append(stroke(f"M{lx:.0f},{ly:.0f} L{rx_:.0f},{ry_:.0f}", 6))
    g.append(stroke(f"M{px},{ptop-8} L{px},{ptop-40}", 4))   # pointer
    def pan(x, y, drop):
        py = y + drop
        out = [stroke(f"M{x:.0f},{y:.0f} L{x-46:.0f},{py:.0f} M{x:.0f},{y:.0f} L{x+46:.0f},{py:.0f} M{x:.0f},{y:.0f} L{x:.0f},{py:.0f}", 1.8, INK, .8)]
        out.append(stroke(f"M{x-56:.0f},{py:.0f} Q{x:.0f},{py+34:.0f} {x+56:.0f},{py:.0f} Z", 3.5, INK, 1, PAPER))
        return "".join(out), py
    d1, p1 = pan(lx, ly, 95); d2, p2 = pan(rx_, ry_, 95); g += [d1, d2]
    # heavy stone in the left pan, a lone feather in the right
    g.append(f'<ellipse cx="{lx:.0f}" cy="{p1-18:.0f}" rx="40" ry="26" fill="url(#hatch)" stroke="{INK}" stroke-width="3.5"/>')
    fx, fy = rx_, p2 - 10
    g.append(stroke(f"M{fx-40:.0f},{fy+2:.0f} Q{fx:.0f},{fy-26:.0f} {fx+42:.0f},{fy-14:.0f}", 2.4))
    for k in range(7):
        t = k / 6; bx = fx - 34 + 70*t; by = fy - 4 - 14*t
        g.append(stroke(f"M{bx:.0f},{by:.0f} l{-6+4*t:.0f},-16 M{bx:.0f},{by:.0f} l{8:.0f},10", 1.3, INK, .7))
    g.append(painter()); return "".join(g)

SCENES.update({"wall_scale": sc_wall_scale})

def sc_wall_stall(r):
    """फिर मिलते हैं (12 Dec): a shut tea-stall corner at the wall's foot — a kettle on a cold stove, two tea glasses
    on a plank (one still full, never picked up), two stools: one standing, one tipped over with a cobweb."""
    g = [wall_base(r)]; base = 1690
    # plank shelf on two bricks
    g.append(stroke(f"M110,{base-150} L390,{base-150} M110,{base-136} L390,{base-136}", 5))
    for bx in (140, 360):
        g.append(f'<rect x="{bx-22}" y="{base-136}" width="44" height="136" fill="url(#hatch2)" stroke="{INK}" stroke-width="3"/>')
    # two glasses on the plank: left empty, right still full (tea line + faint steam gone cold)
    g.append(glass(200, base - 152, 1.35)); g.append(glass(300, base - 152, 1.35))
    g.append(stroke(f"M282,{base-182} L318,{base-182}", 2.5, INK, .8))
    # kettle on a small stove at the plank's end
    kx = 470
    g.append(stroke(f"M{kx-40},{base} L{kx-40},{base-60} L{kx+40},{base-60} L{kx+40},{base} Z", 3.5, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{kx-34},{base-60} Q{kx-38},{base-120} {kx},{base-122} Q{kx+38},{base-120} {kx+34},{base-60} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M{kx+30},{base-86} q30,-6 40,-34", 5)); g.append(stroke(f"M{kx-22},{base-120} q22,-40 44,0", 3.5))
    # stool standing (left) and stool tipped over (right of plank) with a cobweb
    sx = 590
    g.append(stroke(f"M{sx-44},{base-80} L{sx+44},{base-80} M{sx-36},{base-80} L{sx-46},{base} M{sx+36},{base-80} L{sx+46},{base} M{sx-40},{base-36} L{sx+40},{base-36}", 4.5))
    tx = 720   # stool lying on its side: seat vertical, legs pointing right, a cobweb from seat to wall
    g.append(stroke(f"M{tx-40},{base-92} L{tx-40},{base}", 6))
    g.append(stroke(f"M{tx-40},{base-84} L{tx+42},{base-94} M{tx-40},{base-8} L{tx+42},{base-2} M{tx+4},{base-88} L{tx+4},{base-4}", 4.5))
    g.append(stroke(f"M{tx-40},{base-92} L{tx-70},{base-150} M{tx-40},{base-60} L{tx-90},{base-120} M{tx-58},{base-118} Q{tx-66},{base-96} {tx-52},{base-80} M{tx-66},{base-136} Q{tx-80},{base-120} {tx-74},{base-102}", 1.3, INK, .55))
    g.append(painter()); return "".join(g)

SCENES.update({"wall_stall": sc_wall_stall})

def sc_wall_ledger(r):
    """गिनाना (13 Dec): a shopkeeper's ledger (bahi-khata) left open on a low stool by the wall — every line a tally of
    favours done; a pen hangs on a string; beside it a gift box, its ribbon still tied, never opened."""
    g = [wall_base(r)]; base = 1690
    # low stool
    sx0, sx1, st = 130, 470, base - 110
    g.append(stroke(f"M{sx0},{st} L{sx1},{st} M{sx0},{st+14} L{sx1},{st+14} M{sx0+24},{st+14} L{sx0+14},{base} M{sx1-24},{st+14} L{sx1-14},{base} M{sx0+20},{base-40} L{sx1-20},{base-40}", 5))
    # open ledger, two pages fanned, ruled lines + tally marks
    lx, ly = 150, st - 6
    g.append(stroke(f"M{lx},{ly} L{lx+150},{ly-18} L{lx+150},{ly-140} L{lx},{ly-122} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M{lx+150},{ly-18} L{lx+300},{ly} L{lx+300},{ly-122} L{lx+150},{ly-140} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M{lx},{ly+4} L{lx+150},{ly-12} L{lx+300},{ly+4}", 3, INK, .8, "none"))
    for k in range(5):
        y0 = ly - 104 + k*20
        g.append(stroke(f"M{lx+14},{y0+k*0} L{lx+136},{y0-15}", 1.3, INK, .5))
        g.append(stroke(f"M{lx+164},{y0-15} L{lx+286},{y0}", 1.3, INK, .5))
        for t in range(3 + (k % 3)):
            xx = lx + 176 + t*14
            g.append(stroke(f"M{xx},{y0-12+ (xx-lx-164)*0.12:.0f} l2,-14", 1.8, INK, .8))
        g.append(stroke(f"M{lx+22},{y0-3} l{40+r.randint(0,40)},-5", 1.8, INK, .7))
    # pen on a string from the stool edge
    g.append(stroke(f"M{sx1-10},{st+6} Q{sx1+10},{st+70} {sx1-6},{st+92}", 1.4, INK, .7))
    g.append(stroke(f"M{sx1-20},{st+86} L{sx1+12},{st+130}", 5))
    # unopened gift box on the ground
    gx = 620
    g.append(stroke(f"M{gx-60},{base} L{gx-60},{base-90} L{gx+60},{base-90} L{gx+60},{base} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M{gx-66},{base-90} L{gx+66},{base-90} L{gx+66},{base-112} L{gx-66},{base-112} Z", 3.5, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M{gx},{base} L{gx},{base-112} M{gx},{base-112} q-34,-36 -40,-6 q10,14 40,6 q34,-36 40,-6 q-10,14 -40,6", 3))
    g.append(stroke(f"M{gx-30},{base-120} l-14,-10 M{gx+52},{base-128} l16,-8", 1.3, INK, .45))   # dust
    g.append(painter()); return "".join(g)

SCENES.update({"wall_ledger": sc_wall_ledger})

def sc_wall_flowers(r):
    """अगर वाली माफ़ी (14 Dec): at the wall's foot a paper-wrapped bunch of flowers lies on its side, heads drooping,
    a few petals fallen; a folded note tucked in the wrapping; one flower pot beside it, empty, with a cracked rim."""
    g = [wall_base(r)]; base = 1690
    # wrapped bouquet lying on the ground, cone of paper pointing left, flower heads to the right
    cx0, cy = 150, base - 40
    g.append(stroke(f"M{cx0},{cy+6} L{cx0+230},{cy-56} L{cx0+250},{cy+30} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M{cx0+40},{cy-2} L{cx0+236},{cy-30} M{cx0+70},{cy+10} L{cx0+240},{cy+4}", 1.4, INK, .5))
    # stems + drooping heads
    for k, (dx, dy) in enumerate([(300, -84), (334, -52), (326, -20), (296, 2)]):
        hx, hy = cx0 + dx, cy + dy
        g.append(stroke(f"M{cx0+236},{cy-14+k*10} Q{hx-30},{hy-20} {hx},{hy}", 2.5))
        for a in range(5):
            import math
            ang = a * 72 + k * 20
            px, py = hx + 16*math.cos(math.radians(ang)), hy + 16*math.sin(math.radians(ang)) + 6
            g.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="11" ry="7" transform="rotate({ang} {px:.0f} {py:.0f})" fill="{PAPER}" stroke="{INK}" stroke-width="2.4"/>')
        g.append(f'<circle cx="{hx}" cy="{hy+6}" r="6" fill="url(#hatch)" stroke="{INK}" stroke-width="2"/>')
    # fallen petals on the ground
    for k in range(6):
        px, py = cx0 + 360 + r.uniform(0, 140), base - r.uniform(4, 12)
        g.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="9" ry="4" fill="{PAPER}" stroke="{INK}" stroke-width="1.8"/>')
    # folded note tucked in the wrapping, with an unreadable scribble
    nx, ny = cx0 + 110, cy - 64
    g.append(stroke(f"M{nx},{ny} l70,-12 l8,40 l-70,12 Z", 2.5, INK, 1, PAPER))
    g.append(stroke(f"M{nx+10},{ny+10} q12,-8 22,-2 t24,-6", 1.4, INK, .6))
    # empty pot with a cracked rim
    px = 690
    g.append(stroke(f"M{px-50},{base-110} L{px+50},{base-110} L{px+36},{base} L{px-36},{base} Z", 3.5, INK, 1, "url(#hatch2)"))
    g.append(stroke(f"M{px-56},{base-110} L{px+56},{base-110} L{px+56},{base-128} L{px-56},{base-128} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M{px+10},{base-128} l-8,22 l12,16 l-6,20", 1.8, INK, .8))
    g.append(painter()); return "".join(g)

SCENES.update({"wall_flowers": sc_wall_flowers})

def sc_wall_drip(r):
    """हर बार वही बात (15 Dec): an old tap sticks out of the wall at the left and drips; under it a flat stone has a
    hollow worn into it at exactly one spot — not by force, by the same drop again and again."""
    g = [wall_base(r)]; base = 1690
    # pipe along the wall + tap
    tx, ty = 230, 1470
    g.append(stroke(f"M70,{ty-20} L{tx-30},{ty-20} M70,{ty+4} L{tx-30},{ty+4}", 4))
    g.append(stroke(f"M{tx-30},{ty-30} L{tx-10},{ty-30} L{tx-10},{ty+14} L{tx-30},{ty+14} Z", 3, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M{tx-10},{ty-16} L{tx+40},{ty-16} Q{tx+64},{ty-16} {tx+64},{ty+10} L{tx+64},{ty+28} L{tx+44},{ty+28} L{tx+44},{ty+10} Q{tx+44},{ty+2} {tx+36},{ty+2} L{tx-10},{ty+2} Z", 3.5, INK, 1, PAPER))
    g.append(stroke(f"M{tx+12},{ty-16} L{tx+12},{ty-44} M{tx-6},{ty-44} L{tx+30},{ty-44}", 5))
    # falling drops
    dxx = tx + 54
    for k, yy in enumerate([ty + 60, ty + 120, ty + 170]):
        sz = 9 - k
        g.append(stroke(f"M{dxx},{yy-sz*2} Q{dxx+sz},{yy} {dxx},{yy+sz*0.6:.0f} Q{dxx-sz},{yy} {dxx},{yy-sz*2} Z", 2.4, INK, 1, PAPER))
    # flat stone with a worn hollow exactly under the tap, ripple rings
    sx0, sx1, st = dxx - 150, dxx + 150, base - 46
    g.append(stroke(f"M{sx0},{base} Q{sx0-10},{st} {sx0+30},{st-4} L{dxx-40},{st-6} Q{dxx},{st+22} {dxx+40},{st-6} L{sx1-30},{st-4} Q{sx1+10},{st} {sx1},{base} Z", 3.5, INK, 1, "url(#hatch2)"))
    g.append(f'<ellipse cx="{dxx}" cy="{st+2}" rx="34" ry="9" fill="{PAPER}" stroke="{INK}" stroke-width="2.6"/>')
    g.append(f'<ellipse cx="{dxx}" cy="{st+2}" rx="18" ry="4" fill="none" stroke="{INK}" stroke-width="1.6" opacity=".6"/>')
    for k in range(5):
        x0 = sx0 + 30 + k * 50
        if abs(x0 - dxx) > 50: g.append(stroke(f"M{x0},{st+12} l18,-3", 1.4, INK, .45))
    # a few wet marks on the wall under the tap
    g.append(stroke(f"M{tx+50},{ty+34} q6,30 -2,60 M{tx+70},{ty+34} q4,20 0,40", 1.4, INK, .35))
    g.append(painter()); return "".join(g)

SCENES.update({"wall_drip": sc_wall_drip})


def sc_wall_shoes(r):
    """उस जगह पर (17 Dec): a pair of worn-out chappals left on a stone step at the foot of the wall — soles worn thin
    at the heel, one strap snapped and tied back with thread. Everyone advises about a road; few have walked it in these."""
    g = [wall_base(r)]; base = 1690
    def chappal(x, y, s=1.0, broken=False):
        # side view: thin sole, thicker at the toe, worn almost flat at the heel; strap arch over the front half
        L = 190*s
        sole = (f"M{x:.0f},{y:.0f} L{x+L-20*s:.0f},{y:.0f} Q{x+L+6*s:.0f},{y-2:.0f} {x+L:.0f},{y-18*s:.0f} "
                f"Q{x+L-30*s:.0f},{y-20*s:.0f} {x+L*0.45:.0f},{y-14*s:.0f} L{x+10*s:.0f},{y-6*s:.0f} Q{x-4*s:.0f},{y-5*s:.0f} {x:.0f},{y:.0f} Z")
        out = [stroke(sole, 3.2, INK, 1, "url(#hatch2)")]
        tx = x + L - 46*s; ty = y - 18*s; mx = x + L*0.42
        if not broken:
            out.append(stroke(f"M{tx:.0f},{ty:.0f} Q{tx-30*s:.0f},{ty-62*s:.0f} {mx:.0f},{y-14*s:.0f}", 6))
        else:
            out.append(stroke(f"M{tx:.0f},{ty:.0f} Q{tx-6*s:.0f},{ty-40*s:.0f} {tx-26*s:.0f},{ty-52*s:.0f}", 6))
            out.append(stroke(f"M{tx-40*s:.0f},{ty-50*s:.0f} Q{mx+8*s:.0f},{ty-40*s:.0f} {mx:.0f},{y-14*s:.0f}", 6))
            # thread tying the snapped strap
            kx, ky = tx - 33*s, ty - 52*s
            out.append(stroke(f"M{kx-12:.0f},{ky-2:.0f} L{kx+12:.0f},{ky+2:.0f} M{kx-10:.0f},{ky+6:.0f} L{kx+10:.0f},{ky-6:.0f} M{kx+2:.0f},{ky+4:.0f} q6,14 -2,26 M{kx-2:.0f},{ky+4:.0f} q-8,12 0,22", 1.8))
        out.append(f'<circle cx="{tx:.0f}" cy="{ty+2:.0f}" r="{5*s:.0f}" fill="{INK}"/>')
        return "".join(out)
    # a low stone step against the wall
    g.append(stroke(f"M140,{base} L140,{base-44} L600,{base-44} L600,{base} Z", 3.5, INK, 1, "url(#hatch)"))
    g.append(stroke(f"M152,{base-30} l120,0 M340,{base-30} l90,0", 1.4, INK, .45))
    g.append(chappal(190, base - 46, 1.0, False))
    g.append(chappal(390, base - 46, 1.0, True))
    # a little dust beside them
    for k in range(6):
        dx = 200 + k * 70 + r.uniform(-10, 10)
        g.append(stroke(f"M{dx:.0f},{base-50} l10,-3", 1.3, INK, .4))
    g.append(painter()); return "".join(g)

SCENES.update({"wall_shoes": sc_wall_shoes})

def render(scene, out, seed=11):
    r = random.Random(seed)
    dy = SHIFT.get(scene, 0)   # keep the bottom band (y > ~1700) clear for the signature
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{defs(seed)}{paper()}<g transform="translate(0 {dy})"><g filter="url(#ink)">{SCENES[scene](r)}</g></g></svg>'
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(f'<html><body style="margin:0">{svg}</body></html>'); pg.wait_for_timeout(200)
        pg.screenshot(path=out); b.close()

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 11)
