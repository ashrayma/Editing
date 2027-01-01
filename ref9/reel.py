#!/usr/bin/env python3
"""TheCricketLounge reel: Kohli's 57th ODI hundred (88th international), a tribute in the creator's own English VO (1080x1920).
Style Kit v2. VO: best takes (build_vo.py). Facts: script.md. Photos: creator's own, helmet/cap crests blurred (prep_photos.py);
broadcast clip cropped to remove channel bugs + scorebar, muted. All scene times are on the ORIGINAL VO clock, mapped with R()."""
import html
import json
import os
import random
import shutil
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kohli_countdown"))
sys.path.insert(0, os.path.join(ROOT, "doc_video"))
import music  # noqa: E402
import sfx  # noqa: E402
from soundtrack import A_MINOR, D_MINOR, WARM, arps, norm, pad, pulse, reverb, section  # noqa: E402

OUT = os.path.join(HERE, "reel")
MEDIA = os.path.join(OUT, "media")
A = os.path.join(HERE, "assets")
W, H, FPS = 1080, 1920, 30
Y, INK, RED = "#FEDE5C", "#0B0B0D", "#E5484D"
SR = sfx.SR
END_HOLD = 3.0

B = json.load(open(os.path.join(HERE, "out", "beats.json")))
TOTAL = round(B["vo_end"] + END_HOLD, 2)



def R(t):
    """creator VO time (raw phone take) -> reel time. Pieces may be out of raw order (the CTA was moved), so first
    look for the piece that contains t; otherwise snap to the next piece in raw time."""
    for a, b, n in B["map"]:
        if a - 0.05 <= t <= b + 0.05:
            return round(n + max(0.0, t - a) / B["speed"], 2)
    nxt = min((p for p in B["map"] if p[0] > t), key=lambda p: p[0], default=None)
    if nxt:
        return nxt[2]
    a, b, n = max(B["map"], key=lambda p: p[1])
    return round(n + (b - a) / B["speed"], 2)


def BT(src):
    """interview time -> reel time (bites play at 1x)."""
    for a, b, n, _ in B["bites"]:
        if a - 0.05 <= src <= b + 0.05:
            return round(n + src - a, 2)
    raise ValueError(src)


M = R
CAP_END = R(109.6)


els, js, events = [], [], []
_n = [0]


def nid(p):
    _n[0] += 1
    return f"{p}{_n[0]}"


def add(h):
    els.append(h)


def anim(a):
    js.append(a)


def r2(x):
    return round(x, 2)


def media(name):
    cands = [os.path.join(A, "u", name + ".jpg"), os.path.join(A, "u", name + ".png"), os.path.join(A, "v", name + ".mp4")]
    src = next(p for p in cands if os.path.exists(p))
    ext = os.path.splitext(src)[1]
    dst = os.path.join(MEDIA, name + ext)
    if not os.path.exists(dst):
        shutil.copy(src, dst)
    return "media/" + name + ext


def box(i, start, dur, cls, style, inner):
    add(f'<div id="{i}" class="clip {cls}" data-start="{r2(start)}" data-duration="{r2(dur)}" style="{style}">{inner}</div>')


def fade(i, start, dur, fin=0.35, fout=0.3):
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:{fin},ease:"power2.out"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:{fout},ease:"power2.in"}},{r2(start + dur - fout)})')


# ----------------------------------------------------------------------------- building blocks

POS = {"pune_fall": "85% 50%", "pune_close": "40% 50%", "finger": "42% 50%", "pune_limp": "46% 50%", "bowl_load": "44% 50%"}


def still(name, start, dur, dim=0.45, blur=0, push=(1.14, 1.0), drift=(0, -40), z=2, grade="", fin=0.4, fout=0.35, pos=None):
    """Full-frame still with a slow camera move (push + drift) and the house grade."""
    i = nid("st")
    box(i, start, dur, "still", f"z-index:{z}",
        f'<img id="{i}i" src="{media(name)}" style="object-position:{pos or POS.get(name, "50% 50%")};filter:blur({blur}px) brightness({1 - dim}) contrast(1.12) saturate(1.05) {grade}">'
        f'<div class="vig"></div>')
    anim(f'tl.fromTo("#{i}i",{{scale:{push[0]},x:0,y:0}},{{scale:{push[1]},x:{drift[0]},y:{drift[1]},duration:{r2(dur)},ease:"none"}},{r2(start)})')
    fade(i, start, dur, fin, fout)
    return i


def card(name, start, dur, x, y, w, h, rot=-12, z=20, tag=None, enter="right", pos="50% 30%", glow=False, out="back", filt="", zoom=True):
    """Tilted 3D photo card: swings in with blur, drifts while on screen, pushes back on exit."""
    i = nid("cd")
    events.append((start, "whoosh"))
    tg = f'<div class="ctag">{html.escape(tag)}</div>' if tag else ""
    gl = " glow" if glow else ""
    box(i, start, dur, f"card{gl}", f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z}",
        f'<div class="cin"><img id="{i}i" src="{media(name)}" style="object-position:{pos};{filt}"></div>{tg}')
    sx = {"right": 520, "left": -520, "up": 0}[enter]
    sy = 380 if enter == "up" else 60
    anim(f'tl.fromTo("#{i}",{{x:{sx},y:{sy},rotationY:{rot * 3},rotationZ:{-rot / 4},opacity:0,filter:"blur(18px)"}},'
         f'{{x:0,y:0,rotationY:{rot},rotationZ:0,opacity:1,filter:"blur(0px)",duration:0.75,ease:"expo.out"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{rotationY:{rot * 0.45},y:-24,duration:{r2(max(0.3, dur - 0.75))},ease:"sine.inOut"}},{r2(start + 0.75)})')
    if zoom:
        anim(f'tl.fromTo("#{i}i",{{scale:1.16}},{{scale:1.0,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    if out == "back":
        anim(f'tl.to("#{i}",{{scale:0.86,opacity:0,z:-300,filter:"blur(10px)",duration:0.35,ease:"power2.in"}},{r2(start + dur - 0.35)})')
    else:
        anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{r2(start + dur - 0.25)})')
    if tag:
        anim(f'tl.fromTo("#{i} .ctag",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"expo.out"}},{r2(start + 0.3)})')
    return i


def cutout(start, dur, x, y, h, z=22, rim=True, enter="up"):
    i = nid("co")
    box(i, start, dur, "cut" + (" rim" if rim else ""), f"left:{x}px;top:{y}px;z-index:{z}",
        f'<img src="{media("cut")}" style="height:{h}px">')
    frm = "y:220,opacity:0" if enter == "up" else "scale:1.25,opacity:0"
    anim(f'tl.fromTo("#{i}",{{{frm}}},{{y:0,scale:1,opacity:1,duration:0.8,ease:"expo.out"}},{r2(start)})')
    anim(f'tl.to("#{i} img",{{scale:1.06,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')
    return i


def counter(to, start, dur, y, label="", size=260, roll=1.2, suffix="", x=None, w=None, glow=True, color=Y, frm=0, sub=None):
    i = nid("ct")
    events.append((start, "roll"))
    pos = f"left:{x}px;width:{w}px;" if x is not None else "left:0;right:0;"
    lb = f'<div class="clab">{html.escape(label)}</div>' if label else ""
    sb = f'<div class="csub">{html.escape(sub)}</div>' if sub else ""
    box(i, start, dur, "counter" + (" g" if glow else ""), f"{pos}top:{y}px;z-index:40",
        f'<div class="cnum anton" style="font-size:{size}px;color:{color}"><span id="{i}n">{frm}</span>{suffix}</div>{lb}{sb}')
    anim(f'tl.fromTo("#{i}",{{opacity:0,scale:0.7,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{r2(start)})')
    anim(f'tl.fromTo({{v:{frm}}},{{v:{frm}}},{{v:{to},duration:{roll},ease:"power3.out",onUpdate:function(){{'
         f'document.getElementById("{i}n").textContent=Math.round(this.targets()[0].v)}}}},{r2(start)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')
    return i


def chips(names, start, dur, cx=540, cy=700, rx=430, ry=520):
    """League chips that pop in around the player like orbiting badges."""
    out = []
    for k, n in enumerate(names):
        a = -1.9 + k * (2 * np.pi / len(names))
        x, y = cx + rx * np.cos(a), cy + ry * np.sin(a)
        i = nid("ch")
        box(i, start, dur, "chip", f"left:{x:.0f}px;top:{y:.0f}px;z-index:30", html.escape(n))
        t = start + 0.07 * k
        anim(f'tl.fromTo("#{i}",{{scale:0,opacity:0,xPercent:-50,yPercent:-50}},{{scale:1,opacity:1,xPercent:-50,yPercent:-50,duration:0.45,ease:"back.out(2.2)"}},{r2(t)})')
        anim(f'tl.to("#{i}",{{y:"-=26",duration:{r2(dur - 0.6 - 0.07 * k)},ease:"sine.inOut"}},{r2(t + 0.45)})')
        anim(f'tl.to("#{i}",{{opacity:0,scale:0.6,duration:0.25}},{r2(start + dur - 0.3)})')
        out.append(i)
    events.append((start, "pops"))
    return out


def kicker(num, title, start, dur):
    i = nid("kk")
    events.append((start, "whoosh"))
    box(i, start, dur, "kicker", "", f'<span class="kn">{num}</span><span class="kt">{html.escape(title)}</span>')
    anim(f'tl.fromTo("#{i}",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.6,ease:"expo.out"}},{r2(start + 0.15)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')


def flash(t, color="rgba(254,222,92,.85)"):
    i = nid("fl")
    events.append((t, "flash"))
    box(i, t - 0.2, 0.75, "leak", f"background:radial-gradient(60% 45% at 30% 40%,{color},rgba(255,255,255,.0) 70%),"
        f"radial-gradient(50% 40% at 80% 70%,rgba(255,240,200,.75),rgba(255,255,255,0) 70%)", "")
    anim(f'tl.fromTo("#{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:0.22,ease:"power2.out"}},{r2(t - 0.2)})')
    anim(f'tl.to("#{i}",{{opacity:0,x:140,duration:0.45,ease:"power2.in"}},{r2(t + 0.05)})')


def shake(t, amt=14):
    anim(f'tl.to("#stage",{{keyframes:[{{x:{amt},y:{-amt / 2}}},{{x:{-amt},y:{amt / 2}}},{{x:{amt / 2},y:0}},{{x:0,y:0}}],duration:0.28,ease:"none"}},{r2(t)})')


def tag(txt, start, dur, x, y, color=Y, ink=INK, size=30, z=45, align="left"):
    i = nid("tg")
    box(i, start, dur, "tag", f"left:{x}px;top:{y}px;background:{color};color:{ink};font-size:{size}px;z-index:{z}", html.escape(txt))
    anim(f'tl.fromTo("#{i}",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.45,ease:"expo.out"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{r2(start + dur - 0.25)})')
    return i


def big(txt, start, dur, y, size=200, color="#fff", z=35, outline=False):
    i = nid("bg")
    st = f"color:transparent;-webkit-text-stroke:4px {color}" if outline else f"color:{color}"
    box(i, start, dur, "big anton", f"top:{y}px;font-size:{size}px;z-index:{z}", f'<div class="mk"><div id="{i}t" style="{st}">{html.escape(txt)}</div></div>')
    anim(f'tl.fromTo("#{i}t",{{yPercent:105}},{{yPercent:0,duration:0.7,ease:"expo.out"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')
    return i


# ----------------------------------------------------------------------------- data graphics

LEAGUES = [("CLT20", 4.68), ("CPL", 5.45), ("BPL", 5.61), ("MLC", 5.85), ("SA20", 5.87), ("PSL", 6.22),
           ("ILT20", 6.28), ("IPL", 6.78), ("THE HUNDRED", 6.90), ("T20 BLAST", 6.92), ("BBL", 7.42)]


def econ_chart(start, dur, line_at, glow_at, zero_at, y0=380, compact=False):
    """Career economy in each league (ESPNcricinfo), every bar short of the yellow 8.00 line."""
    i = nid("ec")
    x0, wmax, rowh = 300, 680, (62 if compact else 78)
    rows = []
    for k, (n, v) in enumerate(LEAGUES):
        rows.append(f'<div class="erow" style="top:{k * rowh}px"><div class="en">{n}</div>'
                    f'<div class="eb" id="{i}b{k}" style="left:{x0}px;width:{v / 10 * wmax:.0f}px"></div>'
                    f'<div class="ev" id="{i}v{k}" style="left:{x0 + v / 10 * wmax + 14:.0f}px">{v:.2f}</div></div>')
    lx = x0 + 0.8 * wmax
    hgt = len(LEAGUES) * rowh
    inner = (f'<div class="ehead">CAREER ECONOMY · EVERY T20 LEAGUE</div>'
             f'<div class="erows" style="height:{hgt}px">{"".join(rows)}'
             f'<div class="eline" id="{i}l" style="left:{lx:.0f}px;height:{hgt + 40}px"></div>'
             f'<div class="elab" id="{i}lb" style="left:{lx - 60:.0f}px;top:{hgt + 46}px">8.00</div></div>'
             f'<div class="esrc">Source: ESPNcricinfo</div>')
    box(i, start, dur, "echart", f"top:{y0}px;z-index:30", inner)
    fade(i, start, dur, 0.3, 0.3)
    for k in range(len(LEAGUES)):
        t = start + 0.15 + 0.07 * k
        anim(f'tl.fromTo("#{i}b{k}",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.out"}},{r2(t)})')
        anim(f'tl.fromTo("#{i}v{k}",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.4}},{r2(t + 0.3)})')
    anim(f'tl.fromTo("#{i}l",{{scaleY:0}},{{scaleY:1,duration:0.7,ease:"expo.inOut"}},{r2(line_at)})')
    anim(f'tl.fromTo("#{i}lb",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.4}},{r2(line_at + 0.4)})')
    events.append((line_at, "whoosh"))
    if glow_at:
        anim(f'tl.to("#{i}l",{{boxShadow:"0 0 50px 12px rgba(254,222,92,.8)",duration:0.25,yoyo:true,repeat:3}},{r2(glow_at)})')
        events.append((glow_at, "impact"))
    if zero_at:
        tag("TIMES ABOVE 8.00:  0", zero_at, start + dur - zero_at, 170, y0 + hgt + 72, size=44)
        events.append((zero_at, "stamp"))
        shake(zero_at, 10)
    return i


def timeline(start, dur, nodes):
    """Vertical timeline that draws itself node by node: nodes = [(t, year, title, sub, red)]."""
    i = nid("tl")
    top, step = 400, 300
    parts = [f'<div class="tlrail" id="{i}r" style="height:{step * (len(nodes) - 1)}px"></div>']
    for k, (t, yr, ti, sb, red) in enumerate(nodes):
        c = RED if red else Y
        parts.append(f'<div class="tln" id="{i}n{k}" style="top:{k * step}px"><div class="tdot" style="background:{c};box-shadow:0 0 30px {c}"></div>'
                     f'<div class="tyr" style="color:{c}">{yr}</div><div class="tti">{html.escape(ti)}</div><div class="tsb">{html.escape(sb)}</div></div>')
    box(i, start, dur, "tline", f"top:{top}px;z-index:30", "".join(parts))
    fade(i, start, dur, 0.3, 0.3)
    for k, (t, *_r) in enumerate(nodes):
        anim(f'tl.fromTo("#{i}n{k}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.55,ease:"expo.out"}},{r2(t)})')
        events.append((t, "pop"))
        if k:
            anim(f'tl.fromTo("#{i}r",{{scaleY:{(k - 1) / (len(nodes) - 1):.3f}}},{{scaleY:{k / (len(nodes) - 1):.3f},duration:0.5,ease:"power2.inOut"}},{r2(t - 0.3)})')
        else:
            anim(f'tl.set("#{i}r",{{scaleY:0}},{r2(start)})')
    return i


def news(start, dur, src, head, date, y=380, strike_at=None):
    """A real headline (verbatim) as a clean card with source and date."""
    i = nid("nw")
    events.append((start, "whoosh"))
    box(i, start, dur, "news", f"top:{y}px;z-index:35",
        f'<div class="nsrc">{html.escape(src)}</div><div class="nhd">{html.escape(head)}</div><div class="ndt">{html.escape(date)}</div>'
        f'<div class="nstrike" id="{i}s"></div>')
    anim(f'tl.fromTo("#{i}",{{rotationX:40,y:200,opacity:0}},{{rotationX:8,y:0,opacity:1,duration:0.8,ease:"expo.out"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{rotationX:0,rotationY:-6,duration:{r2(dur - 0.8)},ease:"sine.inOut"}},{r2(start + 0.8)})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-80,duration:0.3}},{r2(start + dur - 0.3)})')
    return i


def medals(start, dur, lit):
    """Three MVP medals (2012, 2018, 2024); each lights up at its time in `lit`."""
    i = nid("md")
    yrs = ["2012", "2018", "2024"]
    inner = "".join(f'<div class="med" id="{i}m{k}"><div class="mring"><div class="mv anton">MVP</div><div class="my">{y}</div></div></div>'
                    for k, y in enumerate(yrs))
    box(i, start, dur, "medals", "top:520px;z-index:35", inner)
    fade(i, start, dur, 0.3, 0.3)
    for k, t in enumerate(lit):
        anim(f'tl.fromTo("#{i}m{k}",{{rotationY:-180,opacity:0.25,scale:0.8}},{{rotationY:0,opacity:1,scale:1,duration:0.8,ease:"back.out(1.6)"}},{r2(t)})')
        anim(f'tl.fromTo("#{i}m{k} .mring",{{boxShadow:"0 0 0px rgba(254,222,92,0)"}},{{boxShadow:"0 0 80px rgba(254,222,92,.75)",duration:0.5}},{r2(t + 0.2)})')
        events.append((t, "impact" if k else "pop"))
    return i


def meters(start, dur, t1, t2):
    """Mystery goes down, control goes up."""
    i = nid("mt")
    box(i, start, dur, "meters", "top:560px;z-index:35",
        f'<div class="mrow"><div class="mlab">MYSTERY</div><div class="mtrack"><div class="mfill" id="{i}a" style="background:#9aa0aa"></div></div></div>'
        f'<div class="mrow"><div class="mlab" style="color:{Y}">CONTROL</div><div class="mtrack"><div class="mfill" id="{i}b" style="background:{Y}"></div></div></div>')
    fade(i, start, dur, 0.3, 0.3)
    anim(f'tl.fromTo("#{i}a",{{width:"90%"}},{{width:"30%",duration:0.9,ease:"power3.inOut"}},{r2(t1)})')
    anim(f'tl.fromTo("#{i}b",{{width:"25%"}},{{width:"95%",duration:0.9,ease:"power3.inOut"}},{r2(t2)})')
    events.extend([(t1, "whoosh"), (t2, "pop")])


def follow_cta(start, dur):
    i = nid("fw")
    box(i, start, dur, "follow", "z-index:60",
        f'<div class="fpill"><img src="media/logo.png"><div class="fbtn" id="{i}b">FOLLOW</div></div><div class="hand" id="{i}h"></div>')
    anim(f'tl.fromTo("#{i} .fpill",{{y:120,opacity:0,scale:0.9}},{{y:0,opacity:1,scale:1,duration:0.6,ease:"expo.out"}},{r2(start)})')
    tt = start + 2.6
    anim(f'tl.fromTo("#{i}h",{{opacity:0,x:120,y:160}},{{opacity:1,x:0,y:0,duration:0.5,ease:"power3.out"}},{r2(tt - 0.5)})')
    anim(f'tl.to("#{i}h",{{scale:0.85,duration:0.12,yoyo:true,repeat:1}},{r2(tt)})')
    anim(f'tl.to("#{i}b",{{backgroundColor:"#2a2a2e",color:"#fff",duration:0.15}},{r2(tt + 0.1)})')
    anim(f'tl.set("#{i}b",{{textContent:"FOLLOWING ✓"}},{r2(tt + 0.1)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')
    events.append((tt, "pop"))


def scorecard(start, dur, hi_at):
    """A plain scorecard bowling header with the name row lit. No figures: the point is the name."""
    i = nid("sc")
    rows = "".join(f'<div class="srow{" hi" if n == "SP Narine" else ""}" id="{i}r{k}"><span>{n}</span><span class="sdots">·  ·  ·  ·</span></div>'
                   for k, n in enumerate(["Bowler", "SP Narine", "Bowler", "Bowler"]))
    box(i, start, dur, "score", "top:470px;z-index:35", f'<div class="shead"><span>BOWLING</span><span>O  M  R  W  ECON</span></div>{rows}')
    anim(f'tl.fromTo("#{i}",{{rotationX:30,y:160,opacity:0}},{{rotationX:6,y:0,opacity:1,duration:0.7,ease:"expo.out"}},{r2(start)})')
    anim(f'tl.fromTo("#{i}r1",{{backgroundColor:"rgba(254,222,92,0)",color:"#fff"}},{{backgroundColor:"rgba(254,222,92,1)",color:"{INK}",duration:0.35}},{r2(hi_at)})')
    anim(f'tl.fromTo("#{i}r1",{{scale:1}},{{scale:1.08,duration:0.35,ease:"back.out(3)"}},{r2(hi_at)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')
    events.append((hi_at, "impact"))


def vote(start, dur, t_left, t_right):
    i = nid("vt")
    box(i, start, dur, "vote", "z-index:40",
        f'<div class="vh l" id="{i}l"><img src="{media("u_narine_kkr_bowl")}" style="object-position:85% 30%"><div class="vg"></div><div class="vn anton">NARINE</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div>'
        f'<div class="vh r" id="{i}r"><img src="{media("u_rashid")}" style="object-position:45% 25%"><div class="vg"></div><div class="vn anton">RASHID</div></div>')
    anim(f'tl.fromTo("#{i}l",{{xPercent:-100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_left)})')
    anim(f'tl.fromTo("#{i}r",{{xPercent:100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_right)})')
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-20}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{r2(t_right + 0.25)})')
    anim(f'tl.fromTo("#{i} .vh img",{{scale:1.15}},{{scale:1,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.2}},{r2(start)})')
    events.extend([(t_left, "whoosh"), (t_right, "whoosh"), (t_right + 0.25, "impact")])


# ----------------------------------------------------------------------------- captions (the only text layer)

CAPS = [
    (5.4, "What a *man*, what a *player*,"), (7.45, "what a *legend*."),
    (8.45, "*88* international hundreds,"), (10.0, "*57* ODI hundreds."),
    (12.05, "And this time, in a *run chase* vs Sri Lanka,"), (14.65, "the *chase master* strikes again."),
    (22.25, "Those magnificent *cover drives*,"), (23.95, "those breathtaking *back-foot punches*,"),
    (26.25, "those effortless *flicks*,"), (27.85, "and those outrageous *boundaries*."),
    (30.3, "What *timing*, what *placement*, what *class*."),
    (33.55, "Every shot has a different *story*,"), (35.5, "every boundary a different *statement*,"),
    (37.65, "and every run reminds me why this man"), (39.7, "is in a *league of his own*."),
    (42.65, "Absolutely *phenomenal*, ridiculously *magnificent*,"), (47.8, "outrageously *brilliant*, unbelievably *consistent*."),
    (51.2, "And the most beautiful thing?"), (52.85, "He's not even batting the *same way* anymore."),
    (55.5, "A different approach, a different temperament,"), (57.7, "more *calculated*, *composed*, *mature*."),
    (60.45, "But that *hunger* to dominate"), (62.4, "is still *untouched*."),
    (64.3, "The passion, the aggression, the elegance,"), (66.3, "the confidence, the *madness*:"), (67.5, "everything is just *different*."),
    (72.3, "At *38*,"), (73.1, "when most players think about *slowing down*,"),
    (75.4, "this man is *redefining* and *ruling* modern-day cricket."),
    (79.0, "He's not just *breaking* records,"), (81.15, "he's *destroying* them."),
    (82.4, "A walking, talking, breathing"), (84.6, "definition of *excellence*."),
    (86.45, "For some, he is *Virat Kohli*."), (88.5, "For us, he's an *emotion*, an *obsession*,"),
    (91.25, "a feeling words can never truly describe."),
    (94.6, "The *king*, the *GOAT*,"), (95.85, "the *chase master*, the *run machine*,"), (97.75, "the pride of a *billion hearts*."),
    (99.0, "*88* international hundreds,"), (101.1, "and we still want *more*."),
    (103.1, "Kohli bhai, you absolute *beauty*."), (107.8, "We're so *lucky* to witness you."),
]


def captions():
    caps = [(R(c[0]), c[-1]) for c in CAPS]
    caps.sort(key=lambda c: c[0])
    for k, (t, txt) in enumerate(caps):
        nxt = caps[k + 1][0] if k + 1 < len(caps) else CAP_END
        end = min(nxt, t + 4.0, CAP_END if t < CAP_END else TOTAL)
        i = nid("cp")
        ws = []
        for j, w in enumerate(txt.split()):
            hot = w.lstrip("“").startswith("*") or w.rstrip(",.:?!”…").endswith("*")
            ws.append(f'<span class="cw{" hot" if hot else ""}" id="{i}w{j}">{html.escape(w.replace("*", ""))}</span>')
        box(i, t, end - t, "cap", "", " ".join(ws))
        for j in range(len(ws)):
            anim(f'tl.fromTo("#{i}w{j}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.22,ease:"power2.out"}},{r2(t + 0.07 * j)})')


# ----------------------------------------------------------------------------- reel-specific pieces

def vwin(name, start, dur, x, y, w, h, tag=None, rot=-6, z=24, glow=False, mstart=0.0, rate=1.0):
    """A video clip in a tilted rounded window (same motion as card)."""
    i = nid("vw")
    events.append((start, "whoosh"))
    tg = f'<div class="ctag">{html.escape(tag)}</div>' if tag else ""
    box(i, start, dur, "card" + (" glow" if glow else ""), f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z}",
        f'<div class="cin"><video class="clip" src="{media(name)}" muted playsinline data-start="{r2(start)}" data-duration="{r2(dur)}" '
        f'data-media-start="{mstart}" style="width:100%;height:100%;object-fit:cover"></video></div>{tg}')
    anim(f'tl.fromTo("#{i}",{{y:300,rotationX:30,opacity:0,filter:"blur(14px)"}},{{y:0,rotationX:0,opacity:1,filter:"blur(0px)",duration:0.7,ease:"expo.out"}},{r2(start)})')
    anim(f'tl.fromTo("#{i}",{{rotationY:{rot}}},{{rotationY:{rot * 0.3},duration:{r2(dur)},ease:"sine.inOut"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{scale:0.86,opacity:0,filter:"blur(10px)",duration:0.3,ease:"power2.in"}},{r2(start + dur - 0.3)})')
    if tag:
        anim(f'tl.fromTo("#{i} .ctag",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"expo.out"}},{r2(start + 0.3)})')
    return i


def quote(start, dur, words_at, y=1000, src="Gambhir · post-series press conference · as reported"):
    """The remark, typed word by word on a paper card."""
    i = nid("qt")
    q = "“So-called great captains have come here and lost series.”"
    ws = q.split()
    inner = "".join(f'<span id="{i}w{k}">{html.escape(w)} </span>' for k, w in enumerate(ws))
    box(i, start, dur, "quote", f"top:{y}px;z-index:36", f'<div class="qtx">{inner}</div><div class="qsrc">{html.escape(src)}</div>')
    anim(f'tl.fromTo("#{i}",{{y:160,opacity:0,rotationX:30}},{{y:0,opacity:1,rotationX:0,duration:0.6,ease:"expo.out"}},{r2(start)})')
    step = (words_at[1] - words_at[0]) / len(ws)
    for k in range(len(ws)):
        anim(f'tl.fromTo("#{i}w{k}",{{opacity:0.12}},{{opacity:1,duration:0.15}},{r2(words_at[0] + k * step)})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-60,duration:0.3}},{r2(start + dur - 0.3)})')
    return i


def xlist(items, start, dur, y=1040, x=170):
    i = nid("xl")
    rows = "".join(f'<div class="xrow" id="{i}r{k}"><span>{html.escape(n)}</span><b>✕</b></div>' for k, (n, _) in enumerate(items))
    box(i, start, dur, "xlist", f"left:{x}px;top:{y}px;z-index:40", rows)
    for k, (_, t) in enumerate(items):
        anim(f'tl.fromTo("#{i}r{k}",{{x:-80,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"expo.out"}},{r2(t)})')
        anim(f'tl.fromTo("#{i}r{k} b",{{scale:3,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2)"}},{r2(t + 0.25)})')
        events.append((t + 0.25, "stamp"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')


def mute(start, dur, x=760, y=330, size=170):
    i = nid("mu")
    box(i, start, dur, "mute", f"left:{x}px;top:{y}px;width:{size}px;height:{size}px;z-index:42",
        '<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="48" fill="#E5484D"/><path d="M28 40h12l14-12v44L40 60H28z" fill="#fff"/>'
        '<path d="M64 40l14 20M78 40L64 60" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>')
    anim(f'tl.fromTo("#{i}",{{scale:0,rotation:-40}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.4)"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{scale:0.6,opacity:0,duration:0.25}},{r2(start + dur - 0.25)})')
    events.append((start, "pop"))


def stamp(txt, t, dur, x, y, color=RED, rot=-12, size=96):
    i = nid("sm")
    box(i, t, dur, "stamp anton", f"left:{x}px;top:{y}px;color:{color};border-color:{color};font-size:{size}px;z-index:48", html.escape(txt))
    anim(f'tl.fromTo("#{i}",{{scale:2.6,opacity:0,rotation:{rot}}},{{scale:1,opacity:1,rotation:{rot},duration:0.28,ease:"power4.in"}},{r2(t)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{r2(t + dur - 0.25)})')
    events.append((t + 0.26, "stamp"))
    shake(t + 0.26, 12)


def ring(t, dur, x, y, w, h):
    """Yellow focus ring drawn around a detail (the bat)."""
    i = nid("rg")
    box(i, t, dur, "ring", f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:46", "")
    anim(f'tl.fromTo("#{i}",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.45,ease:"back.out(2)"}},{r2(t)})')
    anim(f'tl.to("#{i}",{{boxShadow:"0 0 70px 14px rgba(254,222,92,.75)",duration:0.3,yoyo:true,repeat:3}},{r2(t + 0.45)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{r2(t + dur - 0.25)})')
    events.append((t, "pop"))


def compare(start, dur, t1, t2, y=1080):
    i = nid("cmp")
    box(i, start, dur, "cmp", f"top:{y}px;z-index:40",
        f'<div class="crow" id="{i}a"><span class="cy">2020</span><span class="cr anton" style="color:{RED}">LOST 0-2</span><span class="cc">CAPT: KOHLI</span></div>'
        f'<div class="crow" id="{i}b"><span class="cy">2026</span><span class="cr anton">DRAWN 0-0</span><span class="cc">CAPT: GILL</span></div>'
        f'<div class="csrc">India · Tests in New Zealand</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.2}},{r2(start)})')
    for k, t in ((0, t1), (1, t2)):
        anim(f'tl.fromTo("#{i}{"ab"[k]}",{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{r2(t)})')
        events.append((t, "impact" if k == 0 else "pop"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')


def vote2(start, dur, t_left, t_right):
    i = nid("vt")
    box(i, start, dur, "vote", "z-index:40",
        f'<div class="vh l" id="{i}l"><img src="{media("fifty_crowd")}" style="object-position:50% 50%;object-fit:cover"><div class="vg"></div><div class="vn anton" style="font-size:150px">CELEBRATION</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div>'
        f'<div class="vh r" id="{i}r"><img src="{media("hundred_photo")}" style="object-position:50% 20%"><div class="vg"></div><div class="vn anton">REPLY</div></div>')
    anim(f'tl.fromTo("#{i}l",{{xPercent:-100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_left)})')
    anim(f'tl.fromTo("#{i}r",{{xPercent:100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_right)})')
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-20}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{r2(t_right + 0.25)})')
    anim(f'tl.fromTo("#{i} .vh img",{{scale:1.15}},{{scale:1,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    events.extend([(t_left, "whoosh"), (t_right, "whoosh"), (t_right + 0.25, "impact")])


# ----------------------------------------------------------------------------- the edit

def vote3(start, dur, t_left, t_right):
    i = nid("vt")
    box(i, start, dur, "vote", "z-index:40",
        f'<div class="vh l" id="{i}l"><img src="{media("kirsten26")}" style="object-position:50% 30%"><div class="vg"></div><div class="vn anton">KIRSTEN</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div>'
        f'<div class="vh r" id="{i}r"><img src="{media("gb_still")}" style="object-position:40% 30%"><div class="vg"></div><div class="vn anton">GAMBHIR</div></div>')
    anim(f'tl.fromTo("#{i}l",{{xPercent:-100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_left)})')
    anim(f'tl.fromTo("#{i}r",{{xPercent:100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_right)})')
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-20}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{r2(t_right + 0.25)})')
    anim(f'tl.fromTo("#{i} .vh img",{{scale:1.15}},{{scale:1,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    events.extend([(t_left, "whoosh"), (t_right, "whoosh"), (t_right + 0.25, "impact")])


def vfull(name, start, dur, dim=0.3, mstart=0.0, pos="50% 50%", z=3):
    """Full-frame video (9:16 crop) with a slow push."""
    i = nid("vf")
    box(i, start, dur, "still", f"z-index:{z}",
        f'<video id="{i}v" class="clip" src="{media(name)}" muted playsinline data-start="{r2(start)}" data-duration="{r2(dur)}" data-media-start="{mstart}" '
        f'style="width:100%;height:100%;object-fit:cover;object-position:{pos};filter:brightness({1 - dim}) contrast(1.1) saturate(1.05)"></video><div class="vig"></div>')
    anim(f'tl.fromTo("#{i}v",{{scale:1.12}},{{scale:1.0,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    fade(i, start, dur, 0.05, 0.1)
    return i


def vote4(start, dur, t_left, t_right):
    i = nid("vt")
    box(i, start, dur, "vote", "z-index:40",
        f'<div class="vh l" id="{i}l"><img src="{media("ton_vizag")}" style="object-position:60% 25%"><div class="vg"></div><div class="vn anton">BATTER</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div>'
        f'<div class="vh r" id="{i}r"><img src="{media("t20wc_trophy")}" style="object-position:40% 30%"><div class="vg"></div><div class="vn anton">CAPTAIN</div></div>')
    anim(f'tl.fromTo("#{i}l",{{xPercent:-100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_left)})')
    anim(f'tl.fromTo("#{i}r",{{xPercent:100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_right)})')
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-20}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{r2(t_right + 0.25)})')
    anim(f'tl.fromTo("#{i} .vh img",{{scale:1.15}},{{scale:1,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    events.extend([(t_left, "whoosh"), (t_right, "whoosh"), (t_right + 0.25, "impact")])


def bite(k, dim=0.08, pos="50% 30%", label=True):
    """Rohit's interview, full frame, synced: k = index into B['bites']."""
    a, b, n, tagn = B["bites"][k]
    i = vfull("interview_" + tagn, n, b - a, dim=dim, mstart=a, pos=pos, z=6)
    events.append((n, "whoosh"))
    if label:
        tag("ROHIT · POST-MATCH", n + 0.2, min(2.6, b - a - 0.2), 70, 300, size=34, color="#fff")
    return i


def vote_kh(start, dur, t_left, t_right):
    """Closing question: KAPIL or HARDIK (pairing legends)."""
    i = nid("vt")
    box(i, start, dur, "vote", "z-index:40",
        f'<div class="vh l" id="{i}l"><img src="{media("kapil")}" style="object-position:50% 25%"><div class="vg"></div><div class="vn anton">KAPIL</div></div>'
        f'<div class="vor anton" id="{i}o">→</div>'
        f'<div class="vh r" id="{i}r"><img src="{media("wc24_trophy_icc")}" style="object-position:50% 20%"><div class="vg"></div><div class="vn anton">HARDIK?</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.2}},{r2(start)})')
    anim(f'tl.fromTo("#{i}l",{{xPercent:-100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_left)})')
    anim(f'tl.fromTo("#{i}r",{{xPercent:100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_right)})')
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-20}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{r2(t_right + 0.25)})')
    anim(f'tl.fromTo("#{i} .vh img",{{scale:1.15}},{{scale:1,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    events.extend([(t_left, "whoosh"), (t_right, "whoosh"), (t_right + 0.25, "impact")])


def tri(start, dur, lit):
    """Three stacked panels BAT / BALL / FIELD; each one lights up yellow at its time in `lit`."""
    i = nid("tr")
    pics = [("bat_ramp", "BAT", "50% 20%"), ("bowl_dubai", "BALL", "55% 30%"), ("jog", "FIELD", "50% 30%")]
    inner = ""
    for k, (p, w, pos) in enumerate(pics):
        inner += (f'<div class="tp" id="{i}p{k}" style="top:{300 + k * 345}px"><img src="{media(p)}" style="object-position:{pos}">'
                  f'<div class="tg"></div><div class="tw anton">{w}</div></div>')
    box(i, start, dur, "tri", "z-index:38", inner)
    fade(i, start, dur, 0.25, 0.3)
    for k in range(3):
        anim(f'tl.fromTo("#{i}p{k}",{{xPercent:{-100 if k % 2 == 0 else 100}}},{{xPercent:0,duration:0.55,ease:"expo.out"}},{r2(start + 0.12 * k)})')
    for k, t in enumerate(lit):
        anim(f'tl.to("#{i}p{k}",{{filter:"grayscale(0) brightness(1)",scale:1.04,duration:0.3,ease:"back.out(2)"}},{r2(t)})')
        anim(f'tl.to("#{i}p{k} .tw",{{color:"{Y}",textShadow:"0 0 50px rgba(254,222,92,.8)",duration:0.3}},{r2(t)})')
        events.append((t, "impact" if k == 2 else "pop"))


def slots(start, dur, empty_at):
    """2023 final: five bowlers used, the sixth slot empty."""
    i = nid("sl")
    names = ["BUMRAH", "SHAMI", "SIRAJ", "KULDEEP", "JADEJA"]
    rows = "".join(f'<div class="srw" id="{i}r{k}"><span class="sn">{k + 1}</span>{n}</div>' for k, n in enumerate(names))
    rows += f'<div class="srw emp" id="{i}r5"><span class="sn">6</span>NO OPTION</div>'
    box(i, start, dur, "slots", "top:430px;z-index:38", f'<div class="sh">2023 FINAL · BOWLERS USED</div>{rows}')
    fade(i, start, dur, 0.25, 0.3)
    for k in range(5):
        anim(f'tl.fromTo("#{i}r{k}",{{x:-90,opacity:0}},{{x:0,opacity:1,duration:0.4,ease:"expo.out"}},{r2(start + 0.15 + 0.12 * k)})')
    anim(f'tl.fromTo("#{i}r5",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"power4.in"}},{r2(empty_at)})')
    events.extend([(start + 0.15, "pops"), (empty_at + 0.28, "stamp")])
    shake(empty_at + 0.28, 10)


def split(start, dur, t_left, t_right, li, lpos, ln, ri, rpos, rn, mid="→"):
    """Two stacked panels (yellow / white) that slide in: THEN vs NOW, KING or GOAT."""
    i = nid("vt")
    box(i, start, dur, "vote", "z-index:40",
        f'<div class="vh l" id="{i}l"><img src="{media(li)}" style="object-position:{lpos}"><div class="vg"></div><div class="vn anton">{ln}</div></div>'
        f'<div class="vor anton" id="{i}o">{mid}</div>'
        f'<div class="vh r" id="{i}r"><img src="{media(ri)}" style="object-position:{rpos}"><div class="vg"></div><div class="vn anton">{rn}</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.2}},{r2(start)})')
    anim(f'tl.fromTo("#{i}l",{{xPercent:-100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_left)})')
    anim(f'tl.fromTo("#{i}r",{{xPercent:100}},{{xPercent:0,duration:0.6,ease:"expo.out"}},{r2(t_right)})')
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-20}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{r2(t_right + 0.25)})')
    anim(f'tl.fromTo("#{i} .vh img",{{scale:1.15}},{{scale:1,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    events.extend([(t_left, "whoosh"), (t_right, "whoosh"), (t_right + 0.25, "impact")])


def build_scenes():
    """All times are on the creator's raw VO clock, mapped with R()."""
    box("glowbg", 0, TOTAL, "glowbg", "", '<div id="gb1"></div><div id="gb2"></div>')
    anim(f'tl.to("#gb1",{{x:260,y:520,duration:{TOTAL / 2:.1f},yoyo:true,repeat:1,ease:"sine.inOut"}},0)')
    anim(f'tl.to("#gb2",{{x:-300,y:-420,duration:{TOTAL / 2:.1f},yoyo:true,repeat:1,ease:"sine.inOut"}},0)')

    # ---------------- HOOK: Kohli's raised bat on frame 0, then the two numbers
    still("ton_raise", 0, R(7.45), dim=0.15, push=(1.3, 1.05), drift=(0, -30), fin=0.01)
    tag("57TH ODI HUNDRED · vs SRI LANKA", R(5.4), R(8.4) - R(5.4), 70, 330, size=40)
    flash(R(7.45))
    still("ton_helmet", R(7.45), R(8.45) - R(7.45), dim=0.2, push=(1.35, 1.15), drift=(0, -20), fin=0.05)
    still("helmet_off", R(8.45), R(12.05) - R(8.45), dim=0.55, push=(1.2, 1.05), drift=(0, -30), fin=0.05)
    counter(88, R(8.45), R(12.05) - R(8.45), 430, "INTERNATIONAL HUNDREDS", size=300, roll=1.0)
    counter(57, R(10.0), R(12.05) - R(10.0), 900, "ODI HUNDREDS", size=230, roll=0.8, color="#fff", glow=False)

    # ---------------- the chase: the real moment (broadcast clip, bugs/scorebar cropped, muted)
    still("gill_bow", R(12.05), R(17.6) - R(12.05), dim=0.7, blur=10, push=(1.15, 1.0), fin=0.05)
    vwin("ton", R(12.05), R(17.6) - R(12.05), 40, 640, 1000, 420, tag="3RD ODI · AHMEDABAD", rot=-5, glow=True, mstart=0.4)
    tag("IN A RUN CHASE", R(12.1), R(14.6) - R(12.1), 70, 330, size=44)
    big("CHASE MASTER", R(14.65), R(17.6) - R(14.65), 1110, size=150, color=Y)
    tag("100* OFF 104 BALLS", R(15.9), R(17.6) - R(15.9), 70, 420, size=40, color="#fff")

    # ---------------- the shots
    flash(R(22.25))
    still("drive_her", R(22.25), R(23.95) - R(22.25), dim=0.15, push=(1.3, 1.1), drift=(0, -20), fin=0.05, pos="50% 30%")
    tag("COVER DRIVES", R(22.3), R(23.95) - R(22.3), 70, 330, size=44)
    still("tv_shot", R(23.95), R(26.25) - R(23.95), dim=0.6, blur=12, push=(1.1, 1.0), fin=0.05)
    card("tv_shot", R(23.95), R(26.25) - R(23.95), 90, 520, 900, 784, rot=-8, tag="BACK-FOOT PUNCH", pos="50% 40%")
    still("flick_look", R(26.25), R(27.85) - R(26.25), dim=0.15, push=(1.3, 1.1), drift=(0, -20), fin=0.05, pos="35% 30%")
    tag("FLICKS", R(26.3), R(27.85) - R(26.3), 70, 330, size=44)
    still("gill_bow", R(27.85), R(30.3) - R(27.85), dim=0.7, blur=10, push=(1.15, 1.0), fin=0.05)
    vwin("ton", R(27.85), R(30.3) - R(27.85), 40, 700, 1000, 420, tag="BOUNDARIES", rot=6, mstart=0.6)
    still("young_ton", R(30.3), R(33.55) - R(30.3), dim=0.45, push=(1.25, 1.05), drift=(0, -30), fin=0.05, pos="50% 25%")
    big("TIMING", R(30.3), R(33.55) - R(30.3), 560, size=170, color="#fff")
    big("PLACEMENT", R(31.6), R(33.55) - R(31.6), 760, size=170, color="#fff")
    big("CLASS", R(32.55), R(33.55) - R(32.55), 960, size=200, color=Y)

    # ---------------- a league of his own
    still("gill_smile", R(33.55), R(37.65) - R(33.55), dim=0.3, push=(1.3, 1.05), drift=(30, -10), fin=0.05, pos="60% 40%")
    tag("EVERY SHOT · A STORY", R(33.6), R(35.5) - R(33.6), 70, 330, size=44)
    tag("EVERY BOUNDARY · A STATEMENT", R(35.5), R(37.65) - R(35.5), 70, 330, size=40)
    still("helmet_off", R(37.65), R(42.65) - R(37.65), dim=0.35, push=(1.1, 1.3), drift=(0, -20), fin=0.05)
    big("A LEAGUE", R(39.7), R(42.65) - R(39.7), 700, size=190, color="#fff")
    big("OF HIS OWN", R(40.6), R(42.65) - R(40.6), 900, size=170, color=Y)

    # ---------------- the adjectives, each one stamped
    flash(R(42.65))
    still("ton_helmet", R(42.65), R(46.5) - R(42.65), dim=0.25, push=(1.3, 1.05), drift=(0, -20), fin=0.05, pos="50% 40%")
    stamp("PHENOMENAL", R(43.6), R(46.5) - R(43.6), 160, 1000, color=Y, rot=-8, size=110)
    stamp("MAGNIFICENT", R(45.05), R(46.5) - R(45.05), 150, 1180, color="#fff", rot=5, size=100)
    still("gill_punch", R(46.5), R(51.15) - R(46.5), dim=0.25, push=(1.3, 1.05), drift=(-30, 0), fin=0.05, pos="30% 40%")
    stamp("BRILLIANT", R(47.8), R(51.15) - R(47.8), 200, 1000, color=Y, rot=-6, size=120)
    stamp("CONSISTENT", R(49.4), R(51.15) - R(49.4), 160, 1180, color="#fff", rot=4, size=110)

    # ---------------- then vs now
    split(R(51.15), R(57.7) - R(51.15), R(51.2), R(52.0), "young_raise", "50% 45%", "THEN", "ton_raise", "55% 45%", "NOW")
    tag("A DIFFERENT APPROACH", R(55.5), R(56.9) - R(55.5), 70, 1330, size=40)
    tag("A DIFFERENT TEMPERAMENT", R(56.9), R(57.7) - R(56.9), 70, 1330, size=40)
    still("helmet_off", R(57.7), R(60.45) - R(57.7), dim=0.5, push=(1.35, 1.15), drift=(0, -20), fin=0.05, pos="50% 30%")
    big("CALCULATED", R(57.75), R(60.45) - R(57.75), 560, size=150, color="#fff")
    big("COMPOSED", R(58.6), R(60.45) - R(58.6), 740, size=150, color="#fff")
    big("MATURE", R(59.5), R(60.45) - R(59.5), 920, size=170, color=Y)
    flash(R(60.45))
    still("young_raise", R(60.45), R(64.3) - R(60.45), dim=0.25, push=(1.3, 1.05), drift=(0, -20), fin=0.05, pos="50% 50%")
    big("THE HUNGER", R(60.8), R(64.3) - R(60.8), 1080, size=160, color="#fff")
    stamp("UNTOUCHED", R(62.4), R(64.3) - R(62.4), 210, 1270, color=Y, rot=-6, size=110)

    # ---------------- rapid-fire words, one picture each
    rapid = [(64.3, "gill_punch", "PASSION", "30% 40%"), (65.0, "young_raise", "AGGRESSION", "50% 50%"),
             (65.75, "drive_her", "ELEGANCE", "50% 30%"), (66.3, "ton_helmet", "CONFIDENCE", "50% 40%"), (66.95, "gill_bow", "MADNESS", "15% 40%")]
    for k, (t, p, w, ps) in enumerate(rapid):
        t2 = rapid[k + 1][0] if k + 1 < len(rapid) else 72.3
        still(p, R(t), R(t2) - R(t), dim=0.35, push=(1.35, 1.15), drift=(0, -15), fin=0.03, fout=0.05, pos=ps)
        big(w, R(t), R(t2) - R(t), 760, size=170, color=Y if k % 2 == 0 else "#fff")
        events.append((R(t), "whoosh"))
    big("EVERYTHING · DIFFERENT", R(67.5), R(72.3) - R(67.5), 1000, size=90, color="#fff")

    # ---------------- at 38
    flash(R(72.3))
    still("helmet_off", R(72.3), R(75.4) - R(72.3), dim=0.55, push=(1.1, 1.3), drift=(0, -20), fin=0.05)
    counter(38, R(72.3), R(75.4) - R(72.3), 520, "YEARS OLD", size=330, roll=0.6)
    tag("MOST ARE SLOWING DOWN…", R(73.2), R(75.4) - R(73.2), 70, 330, size=40, color="#fff")
    still("gill_bow", R(75.4), R(79.0) - R(75.4), dim=0.7, blur=10, push=(1.15, 1.0), fin=0.05)
    vwin("ton", R(75.4), R(79.0) - R(75.4), 40, 640, 1000, 420, tag="REDEFINING MODERN CRICKET", rot=-5, glow=True, mstart=3.9)

    # ---------------- records: pairing the legends (Sachin 49 -> Kohli, passed in the 2023 World Cup semi-final)
    flash(R(79.0))
    still("sachin", R(79.0), R(82.35) - R(79.0), dim=0.4, push=(1.25, 1.05), drift=(-20, 0), fin=0.05, pos="45% 40%")
    tag("NOT JUST BREAKING RECORDS", R(79.05), R(81.15) - R(79.05), 70, 330, size=40)
    counter(49, R(79.6), R(82.35) - R(79.6), 760, "SACHIN · ODI 100s", size=200, roll=0.7, x=40, w=500, color="#fff", glow=False)
    counter(57, R(81.15), R(82.35) - R(81.15), 760, "KOHLI · ODI 100s", size=200, roll=0.6, x=540, w=500)
    stamp("DESTROYED", R(81.5), R(82.35) - R(81.5) + 0.1, 230, 1150, color=RED, rot=-8, size=110)

    # ---------------- follow, right before the emotional reveal
    still("gill_smile", R(82.35), R(86.45) - R(82.35), dim=0.7, blur=6, push=(1.1, 1.0), fin=0.1)
    follow_cta(R(82.35) + 0.2, R(86.45) - R(82.35) - 0.2)
    tag("TRUE CRICKET FAN?", R(82.45), R(86.45) - R(82.45), 70, 330, size=44)

    # ---------------- the reveal: an emotion
    flash(R(86.45))
    still("ton_helmet", R(86.45), R(91.25) - R(86.45), dim=0.3, push=(1.35, 1.05), drift=(0, -20), fin=0.05, pos="50% 40%")
    big("VIRAT KOHLI", R(87.7), R(88.5) - R(87.7) + 0.2, 1050, size=150, color="#fff")
    big("AN EMOTION", R(88.6), R(91.25) - R(88.6), 1050, size=170, color=Y)
    big("AN OBSESSION", R(89.8), R(91.25) - R(89.8), 1230, size=120, color="#fff")
    still("young_ton", R(91.25), R(94.6) - R(91.25), dim=0.5, push=(1.1, 1.3), drift=(0, -20), fin=0.1, pos="50% 25%")
    tag("BEYOND WORDS", R(92.0), R(94.6) - R(92.0), 70, 330, size=44)

    # ---------------- titles, rapid
    titles = [(94.6, "ton_raise", "THE KING", "55% 45%"), (95.25, "young_raise", "THE GOAT", "50% 50%"), (95.85, "drive_her", "CHASE MASTER", "50% 30%"),
              (96.85, "flick_look", "RUN MACHINE", "35% 30%"), (97.75, "gill_smile", "PRIDE OF A BILLION", "60% 40%")]
    for k, (t, p, w, ps) in enumerate(titles):
        t2 = titles[k + 1][0] if k + 1 < len(titles) else 99.0
        still(p, R(t), R(t2) - R(t), dim=0.3, push=(1.35, 1.15), drift=(0, -15), fin=0.03, fout=0.05, pos=ps)
        big(w, R(t), R(t2) - R(t), 760, size=(120 if len(w) > 14 else 150) if len(w) > 10 else 190, color=Y if k % 2 == 0 else "#fff")
        flash(R(t)) if k == 0 else events.append((R(t), "whoosh"))

    # ---------------- 88 and we want more
    still("gill_bow", R(99.0), R(103.1) - R(99.0), dim=0.75, blur=10, push=(1.15, 1.0), fin=0.05)
    vwin("ton", R(99.0), R(103.1) - R(99.0), 40, 900, 1000, 420, rot=5, mstart=3.6)
    counter(88, R(99.0), R(103.1) - R(99.0), 330, "INTERNATIONAL HUNDREDS", size=280, roll=1.0)
    stamp("WE WANT MORE", R(101.2), R(103.1) - R(101.2), 160, 1350, color=Y, rot=-5, size=100)

    # ---------------- Kohli bhai, you absolute beauty
    flash(R(103.1))
    still("ton_raise", R(103.1), R(108.0) - R(103.1), dim=0.15, push=(1.05, 1.3), drift=(0, -30), fin=0.05, pos="55% 45%")
    tag("KOHLI BHAI ♥", R(103.2), R(108.0) - R(103.2), 70, 330, size=48)

    # ---------------- END: one word
    split(R(107.85), TOTAL - R(107.85), R(107.85), R(108.4), "ton_helmet", "50% 40%", "KING", "young_raise", "50% 45%", "GOAT", mid="OR")
    ec = nid("ec")
    box(ec, CAP_END, TOTAL - CAP_END, "endq", "", '<div class="eqq">ONE WORD FOR KOHLI?</div><div class="eqf">FOLLOW FOR MORE</div>')
    events.append((CAP_END, "ding"))
    anim(f'tl.fromTo("#{ec}",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{CAP_END})')

    marks = [0, R(22.2), R(51.15), R(79.0), R(94.6), TOTAL]
    ticks = "".join(f'<i style="left:{(m / TOTAL) * 100:.2f}%"></i>' for m in marks[1:-1])
    box("prog", 0, TOTAL, "prog", "", f'<div id="progf"></div>{ticks}')
    anim(f'tl.fromTo("#progf",{{scaleX:0}},{{scaleX:1,duration:{TOTAL},ease:"none"}},0)')
    box("grain", 0, TOTAL, "grain", "", "")
    rnd = random.Random(7)
    for k in range(int(TOTAL * 12)):
        anim(f'tl.set("#grain",{{backgroundPosition:"{rnd.randint(0, 200)}px {rnd.randint(0, 200)}px"}},{k / 12:.3f})')
    captions()


# ----------------------------------------------------------------------------- page

FONTS = os.path.join(ROOT, "anderson", "node_modules", "@fontsource")
GRAIN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'>"
         "<feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter>"
         "<rect width='100%' height='100%' filter='url(%23n)' opacity='.55'/></svg>")
CSS = f"""
@font-face{{font-family:Anton;src:url(media/anton.woff2)}}
@font-face{{font-family:I;font-weight:500;src:url(media/inter500.woff2)}}
@font-face{{font-family:I;font-weight:800;src:url(media/inter800.woff2)}}
@font-face{{font-family:I;font-weight:900;src:url(media/inter900.woff2)}}
html,body{{margin:0;background:{INK}}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{INK};font-family:I,sans-serif;color:#fff}}
#stage{{position:absolute;inset:0;perspective:1800px;perspective-origin:50% 40%}}
.clip{{position:absolute}}
.anton{{font-family:Anton,I,sans-serif;letter-spacing:1px}}
.glowbg{{inset:0;z-index:0;background:radial-gradient(120% 70% at 50% 40%,#1b1b20,{INK})}}
#gb1,#gb2{{position:absolute;width:900px;height:900px;border-radius:50%;filter:blur(140px)}}
#gb1{{left:-300px;top:120px;background:rgba(254,222,92,.16)}}
#gb2{{right:-320px;bottom:80px;background:rgba(70,110,255,.12)}}
.still{{inset:0;overflow:hidden}}
.still img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.vig{{position:absolute;inset:0;background:radial-gradient(90% 70% at 50% 45%,rgba(0,0,0,0) 40%,rgba(0,0,0,.75)),
  linear-gradient(180deg,rgba(11,11,13,.85) 0%,rgba(11,11,13,0) 18%,rgba(11,11,13,0) 62%,rgba(11,11,13,.95) 100%)}}
.card{{transform-style:preserve-3d;transform-origin:50% 50%}}
.cin{{position:absolute;inset:0;border-radius:38px;overflow:hidden;background:#15161a;
  box-shadow:0 70px 140px rgba(0,0,0,.7),0 0 0 2px rgba(255,255,255,.10),inset 0 0 0 1px rgba(255,255,255,.06)}}
.cin img{{width:100%;height:100%;object-fit:cover;display:block}}
.card.glow .cin{{box-shadow:0 70px 140px rgba(0,0,0,.7),0 0 0 3px rgba(254,222,92,.85),0 0 90px rgba(254,222,92,.28)}}
.heroin{{background:radial-gradient(90% 70% at 50% 35%,#2a3a6a,#101320)}}
.ctag{{position:absolute;left:34px;bottom:-30px;background:{Y};color:{INK};font:900 34px I;letter-spacing:3px;padding:12px 22px;border-radius:10px;
  box-shadow:0 18px 40px rgba(0,0,0,.5)}}
.cut img{{display:block;filter:drop-shadow(0 40px 60px rgba(0,0,0,.6))}}
.cut.rim img{{filter:drop-shadow(0 0 3px rgba(254,222,92,.95)) drop-shadow(0 0 40px rgba(254,222,92,.35)) drop-shadow(0 40px 60px rgba(0,0,0,.6))}}
.counter{{text-align:center}}
.cnum{{line-height:1}}
.counter.g .cnum{{text-shadow:0 0 40px rgba(254,222,92,.55),0 0 110px rgba(254,222,92,.35)}}
.clab{{font:900 34px I;letter-spacing:6px;color:#fff;margin-top:8px}}
.csub{{font:800 30px I;letter-spacing:4px;color:rgba(255,255,255,.65);margin-top:10px}}
.chip{{background:rgba(20,20,24,.82);border:2px solid rgba(254,222,92,.75);color:#fff;font:900 28px I;letter-spacing:2px;
  padding:12px 20px;border-radius:999px;white-space:nowrap;box-shadow:0 14px 30px rgba(0,0,0,.45)}}
.sliceline{{left:0;right:0;z-index:40}}
.sl{{height:8px;background:{Y};box-shadow:0 0 30px rgba(254,222,92,.9);transform-origin:0 50%}}
.slab{{text-align:center;font-size:84px;color:{Y};margin-top:22px;text-shadow:0 0 40px rgba(254,222,92,.5)}}
.kicker{{right:60px;top:206px;z-index:70;font:900 28px I;letter-spacing:4px;display:flex;gap:14px;align-items:center}}
.kn{{background:{Y};color:{INK};padding:8px 14px;border-radius:6px}}
.kt{{color:#fff}}
.leak{{inset:-200px;z-index:90;mix-blend-mode:screen;filter:blur(30px)}}
.tag{{font:900 I;font-family:I;font-weight:900;letter-spacing:3px;padding:12px 24px;border-radius:10px;box-shadow:0 18px 40px rgba(0,0,0,.5);white-space:nowrap}}
.big{{left:0;right:0;text-align:center;line-height:1}}
.mk{{overflow:hidden;padding:10px 0}}
.ground{{left:140px;top:420px;width:800px;transform-origin:50% 60%}}
.gtag{{position:absolute;left:30px;top:-40px;background:{Y};color:{INK};font:900 34px I;letter-spacing:3px;padding:12px 22px;border-radius:10px}}
.subboard{{left:190px;top:520px;width:700px;height:620px;background:#111;border:6px solid #2b2b31;border-radius:30px;
  box-shadow:0 70px 140px rgba(0,0,0,.7);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}}
.sbin{{font-size:150px;color:#38d27a;line-height:1;text-shadow:0 0 40px rgba(56,210,122,.6)}}
.sbout{{font-size:150px;color:{RED};line-height:1;text-shadow:0 0 40px rgba(229,72,77,.6)}}
.sbarrow{{font-size:90px;color:#fff;line-height:1}}
.sbt{{font:900 30px I;letter-spacing:4px;color:{Y};margin-top:18px}}
.echart{{left:40px;right:40px}}
.ehead{{font:900 34px I;letter-spacing:4px;color:{Y};margin:0 0 30px 20px}}
.erows{{position:relative}}
.erow{{position:absolute;left:0;right:0;height:60px}}
.en{{position:absolute;left:20px;width:250px;font:900 32px I;letter-spacing:1px;line-height:56px;color:#fff;white-space:nowrap}}
.eb{{position:absolute;top:8px;height:42px;border-radius:0 10px 10px 0;background:linear-gradient(90deg,#3d3f47,#9aa0aa);transform-origin:0 50%}}
.ev{{position:absolute;font:900 30px I;line-height:56px;color:#fff}}
.eline{{position:absolute;top:-20px;width:6px;background:{Y};transform-origin:50% 0;box-shadow:0 0 24px rgba(254,222,92,.8)}}
.elab{{position:absolute;width:126px;text-align:center;font:900 40px I;color:{Y}}}
.esrc{{font:500 24px I;color:rgba(255,255,255,.55);margin:84px 0 0 20px}}
.tline{{left:110px;right:60px}}
.tlrail{{position:absolute;left:22px;top:20px;width:6px;background:linear-gradient(180deg,{Y},{RED});transform-origin:50% 0}}
.tln{{position:absolute;left:0;right:0}}
.tdot{{position:absolute;left:4px;top:8px;width:42px;height:42px;border-radius:50%}}
.tyr{{margin-left:90px;font:900 66px Anton;line-height:1}}
.tti{{margin-left:90px;font:900 40px I;letter-spacing:3px;color:#fff;margin-top:10px}}
.tsb{{margin-left:90px;font:500 36px I;color:rgba(255,255,255,.72);margin-top:6px}}
.news{{left:110px;right:110px;background:#f4f1ea;color:#111;border-radius:22px;padding:44px 44px 40px;box-shadow:0 70px 140px rgba(0,0,0,.7);transform-origin:50% 100%}}
.nsrc{{font:900 26px I;letter-spacing:3px;color:#8a1c1f}}
.nhd{{font:900 64px I;line-height:1.08;margin-top:18px;letter-spacing:-1px}}
.ndt{{font:500 24px I;color:#666;margin-top:22px}}
.bigx{{inset:0;z-index:30}}
.bigx div{{position:absolute;left:150px;top:820px;width:780px;height:34px;background:{RED};border-radius:20px;box-shadow:0 0 40px rgba(229,72,77,.8);transform-origin:50% 50%}}

.qmark{{left:0;right:0;top:420px;text-align:center;font-size:640px;color:{Y};opacity:.9;z-index:30;text-shadow:0 0 80px rgba(254,222,92,.5)}}
.mvpbadge{{left:640px;top:380px;z-index:40}}
.medals{{left:0;right:0;display:flex;justify-content:center;gap:34px;perspective:1200px}}
.med .mring,.mvpbadge .mring{{width:280px;height:280px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff3b0,{Y} 45%,#b8931c);
  display:flex;flex-direction:column;align-items:center;justify-content:center;color:{INK};border:8px solid rgba(255,255,255,.6)}}
.mv{{font-size:110px;line-height:1}}
.my{{font:900 34px I;letter-spacing:3px}}
.meters{{left:110px;right:110px}}
.mrow{{margin-bottom:70px}}
.mlab{{font:900 54px I;letter-spacing:6px;margin-bottom:18px;color:#c9ccd3}}
.mtrack{{height:46px;background:rgba(255,255,255,.12);border-radius:30px;overflow:hidden}}
.mfill{{height:100%;border-radius:30px}}
.follow{{inset:0}}
.fpill{{position:absolute;left:120px;right:120px;top:700px;background:rgba(20,20,24,.92);border:2px solid rgba(254,222,92,.6);border-radius:40px;
  padding:50px;display:flex;flex-direction:column;align-items:center;gap:40px;box-shadow:0 60px 120px rgba(0,0,0,.6)}}
.fpill img{{width:520px}}
.fbtn{{background:{Y};color:{INK};font:900 52px I;letter-spacing:6px;padding:24px 80px;border-radius:20px}}
.hand{{position:absolute;left:620px;top:1080px;width:110px;height:110px;border-radius:50%;background:rgba(255,255,255,.85);
  box-shadow:0 0 0 18px rgba(255,255,255,.25)}}
.score{{left:90px;right:90px;background:#121318;border-radius:26px;padding:30px 0;box-shadow:0 70px 140px rgba(0,0,0,.7),0 0 0 2px rgba(255,255,255,.1)}}
.shead{{display:flex;justify-content:space-between;padding:0 40px 22px;font:900 30px I;letter-spacing:3px;color:rgba(255,255,255,.55);border-bottom:2px solid rgba(255,255,255,.1)}}
.srow{{display:flex;justify-content:space-between;padding:26px 40px;font:800 46px I;color:rgba(255,255,255,.35);transform-origin:50% 50%}}
.srow.hi{{color:#fff;font-weight:900}}
.sdots{{letter-spacing:4px}}
.sparks{{inset:0;z-index:45}}
.sparks i{{position:absolute;width:22px;height:22px;background:{Y};border-radius:50%;box-shadow:0 0 30px 10px rgba(254,222,92,.7)}}
.vote{{inset:0}}
.vh{{position:absolute;left:0;right:0;height:460px;display:flex;align-items:center;padding:0 70px;overflow:hidden}}
.vh img{{position:absolute;left:0;top:0;width:62%;height:100%;object-fit:cover}}
.vg{{position:absolute;inset:0}}
.vn{{position:relative}}
.vh.l{{top:310px;background:{Y};color:{INK};justify-content:flex-end}}
.vh.l .vg{{background:linear-gradient(90deg,rgba(254,222,92,0) 25%,{Y} 60%)}}
.vh.r{{top:800px;background:#f2f2f2;color:{INK};justify-content:flex-end}}
.vh.r .vg{{background:linear-gradient(90deg,rgba(242,242,242,0) 25%,#f2f2f2 60%)}}
.vn{{font-size:200px;line-height:1}}
.vor{{position:absolute;left:0;right:0;top:705px;text-align:center;font-size:120px;color:#fff;z-index:3;text-shadow:0 10px 40px rgba(0,0,0,.6)}}
.tri{{inset:0}}
.tp{{position:absolute;left:40px;right:40px;height:320px;border-radius:28px;overflow:hidden;filter:grayscale(.85) brightness(.6);box-shadow:0 30px 80px rgba(0,0,0,.6)}}
.tp img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.tg{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(11,11,13,0) 35%,rgba(11,11,13,.85) 75%)}}
.tw{{position:absolute;right:50px;top:50%;transform:translateY(-50%);font-size:170px;color:#fff;line-height:1}}
.slots{{left:110px;right:110px}}
.sh{{font:900 34px I;letter-spacing:5px;color:{Y};margin-bottom:22px}}
.srw{{font:900 58px I;color:#fff;background:rgba(20,20,24,.85);border-radius:16px;padding:16px 28px;margin-bottom:14px;display:flex;align-items:center;gap:26px;letter-spacing:2px}}
.srw .sn{{font:400 54px Anton;color:{Y};width:40px}}
.srw.emp{{background:transparent;border:6px dashed {RED};color:{RED}}}
.srw.emp .sn{{color:{RED}}}
.endq{{left:0;right:0;top:1400px;text-align:center;z-index:46}}
.eqq{{font:900 46px I;letter-spacing:5px;color:#fff}}
.eqf{{display:inline-block;margin-top:20px;background:{Y};color:{INK};font:900 34px I;letter-spacing:5px;padding:12px 26px;border-radius:10px}}
.prog{{left:60px;right:60px;top:176px;height:6px;background:rgba(255,255,255,.18);border-radius:6px;z-index:70}}
#progf{{position:absolute;inset:0;background:{Y};border-radius:6px;transform-origin:0 50%}}
.prog i{{position:absolute;top:-6px;width:4px;height:18px;background:#fff;border-radius:2px}}
.brand{{position:absolute;left:52px;top:200px;z-index:72}}
.brand img{{width:160px;display:block}}
.grain{{inset:0;z-index:95;pointer-events:none;background-image:url("{GRAIN}");opacity:.09;mix-blend-mode:overlay}}
.quote{{left:90px;right:90px;background:#f4f1ea;color:#111;border-radius:22px;padding:40px 44px;box-shadow:0 70px 140px rgba(0,0,0,.7);transform-origin:50% 100%}}
.qtx{{font:900 62px I;line-height:1.12;letter-spacing:-1px}}
.qsrc{{font:600 24px I;color:#8a1c1f;letter-spacing:2px;margin-top:20px;text-transform:uppercase}}
.xlist{{display:flex;flex-direction:column;gap:30px}}
.xrow{{display:flex;align-items:center;gap:30px;font:900 64px I;letter-spacing:3px;color:#fff}}
.xrow b{{color:{RED};font-size:80px;display:inline-block}}
.mute svg{{width:100%;height:100%;filter:drop-shadow(0 20px 40px rgba(0,0,0,.6))}}
.stamp{{border:10px solid;border-radius:18px;padding:6px 30px;line-height:1.05;background:rgba(11,11,13,.35);white-space:nowrap}}
.ring{{border:8px solid {Y};border-radius:40px;box-shadow:0 0 40px rgba(254,222,92,.5)}}
.dots{{inset:0}}
.cmp{{left:80px;right:80px;background:rgba(18,19,24,.92);border-radius:28px;padding:20px 0;box-shadow:0 70px 140px rgba(0,0,0,.7),0 0 0 2px rgba(255,255,255,.1)}}
.crow{{display:flex;align-items:center;justify-content:space-between;padding:26px 40px;border-bottom:2px solid rgba(255,255,255,.08)}}
.cy{{font:900 52px I;color:rgba(255,255,255,.7)}}
.cr{{font-size:92px;color:{Y}}}
.cc{{font:900 30px I;letter-spacing:3px;color:#fff}}
.csrc{{font:500 24px I;color:rgba(255,255,255,.5);padding:18px 40px 4px}}
.cap{{left:70px;right:70px;top:1430px;z-index:80;text-align:center;font:900 50px I;line-height:1.25;letter-spacing:.5px;
  text-shadow:0 4px 18px rgba(0,0,0,.9),0 0 3px rgba(0,0,0,.9)}}
.cw{{display:inline-block;color:#fff}}
.cw.hot{{color:{Y}}}
"""


def build_page():
    os.makedirs(MEDIA, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "anderson", "node_modules", "gsap", "dist", "gsap.min.js"), os.path.join(OUT, "gsap.min.js"))
    shutil.copy(os.path.join(ROOT, "kohli_countdown", "assets", "logo.png"), os.path.join(MEDIA, "logo.png"))
    shutil.copy(os.path.join(FONTS, "anton", "files", "anton-latin-400-normal.woff2"), os.path.join(MEDIA, "anton.woff2"))
    for wt in ("500", "800", "900"):
        shutil.copy(os.path.join(FONTS, "inter", "files", f"inter-latin-{wt}-normal.woff2"), os.path.join(MEDIA, f"inter{wt}.woff2"))
    build_scenes()
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-width="{W}" data-height="{H}" data-fps="{FPS}" data-duration="{TOTAL}">
<div id="stage">
{chr(10).join(els)}
</div>
<div class="brand"><img src="media/logo.png"></div>
</div>
<script src="gsap.min.js"></script>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
tl.set({{}},{{}},{TOTAL});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script></body></html>"""
    with open(os.path.join(OUT, "index.html"), "w") as f:
        f.write(page)


# ----------------------------------------------------------------------------- sound

def load_vo():
    with wave.open(os.path.join(HERE, "out", "vo_reel.wav")) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def build_audio():
    """Royalty-free score, all synthesised (doc_video/soundtrack + kohli_countdown sfx). SFX only on transitions and reveals."""
    n = int(SR * TOTAL)
    vo = np.zeros(n, np.float32)
    v = load_vo()
    vo[: min(n, len(v))] = v[:n]
    seg = lambda x, a, b, fi=0.6, fo=0.8: section(x[: int(SR * (b - a))], a, TOTAL, fi, fo)[:n]  # noqa: E731
    # tribute: warm, driving from frame 0 -> softer under the follow card -> big warm lift for "an emotion" and the titles
    # -> soft outro under the KING / GOAT question
    T = dict(cta=R(82.35), rev=R(86.45), mid=R(51.15), end=R(107.85))
    warm1 = norm(reverb(pad(WARM, T["cta"] + 2, bar=2.0, cutoff=1500), 2.0, 0.3))
    m = seg(warm1, 0, T["cta"] + 0.3, 0.05, 0.8) * 0.5
    m += seg(norm(arps(WARM, T["cta"] + 1, bar=2.0, step=0.25, gain=0.2)), 0.0, T["cta"], 0.05, 0.6) * 0.35
    m += seg(norm(pulse(T["cta"], 112, lambda t: min(1, 0.45 + t / 30))), 0.0, T["cta"], 0.05, 0.6) * 0.55
    m += seg(norm(reverb(pad(A_MINOR, T["rev"] - T["cta"] + 2, bar=4.0, cutoff=800), 2.5, 0.45)), T["cta"], T["rev"], 0.4, 0.3) * 0.5
    warm2 = norm(reverb(pad(WARM, T["end"] - T["rev"] + 2, bar=2.0, cutoff=2100), 2.0, 0.3))
    m += seg(warm2, T["rev"], T["end"], 0.05, 1.2) * 0.6
    m += seg(norm(arps(WARM, T["end"] - T["rev"] + 1, bar=2.0, step=0.125, gain=0.2)), T["rev"], T["end"], 0.05, 0.8) * 0.45
    m += seg(norm(pulse(T["end"] - T["rev"] + 1, 124, lambda t: min(1, 0.7 + t / 12))), T["rev"], T["end"], 0.05, 0.8) * 0.65
    m += seg(norm(reverb(pad(WARM, TOTAL - T["end"] + 2, bar=4.0, cutoff=900), 2.5, 0.4)), T["end"], TOTAL, 0.4, 2.0) * 0.5
    # duck under the voice
    hop = 441
    env = np.abs(vo[: len(vo) // hop * hop]).reshape(-1, hop).max(1)
    env = np.convolve(env > 0.03, np.ones(30), "same") > 0
    duck = np.convolve(np.repeat(np.where(env, 0.45, 1.0), hop), np.ones(4410) / 4410, "same")
    m[: len(duck)] *= duck
    fx = np.zeros(n)
    cache = {}

    def put(name, t, g):
        if name not in cache:
            cache[name] = getattr(sfx, name)()
        music.add(fx, cache[name], max(0, t), g)

    put("riser", T["rev"] - 2.0, 0.10)
    put("riser", T["mid"] - 1.6, 0.05)
    put("riser", T["end"] - 1.8, 0.06)
    gains = {"whoosh": ("whoosh", -0.12, 0.07), "impact": ("impact", 0.0, 0.14), "stamp": ("impact", 0.0, 0.17),
             "pop": ("pop", 0.0, 0.07), "ding": ("ding", 0.0, 0.07), "flash": ("whoosh", -0.2, 0.09)}
    for t, kind in events:
        if kind == "roll":
            for k in range(10):
                put("tick", t + 0.06 * k, 0.05)
        elif kind == "pops":
            for k in range(11):
                put("pop", t + 0.07 * k, 0.035)
        else:
            name, off, g = gains[kind]
            put(name, t + off, g)
    mix = vo * 0.95 + m * 0.2 + fx * 0.55
    mix = np.tanh(mix * 1.05) / np.tanh(1.05)
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
    with wave.open(os.path.join(HERE, "out", "reel_soundtrack.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    build_page()
    build_audio()
    print(f"reel {TOTAL:.1f}s, {len(els)} elements, {len(events)} sfx events")
