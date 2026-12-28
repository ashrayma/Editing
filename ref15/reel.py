#!/usr/bin/env python3
"""TheCricketLounge reel: "3 problems India can't ignore before WC 2027" (1080x1920). Creator's Hinglish VO (build_vo.py),
numbers from the IND v SL ODI series, Dec 2026 (script.md). Creator's photos, cap/helmet crests blurred (prep_photos.py).
Scene times are on the REEL clock (cut VO), so R() is identity."""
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
    return t


def BT(src):
    """interview time -> reel time (bites play at 1x)."""
    for a, b, n, _ in B["bites"]:
        if a - 0.05 <= src <= b + 0.05:
            return round(n + src - a, 2)
    raise ValueError(src)


M = R
R = lambda t: t  # noqa: E731  (times below are already on the reel clock)
CAP_END = 80.4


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

POS = {"trio_walk": "50% 40%", "shreyas_hi5": "62% 30%", "trio_caps": "50% 20%", "kohli_ton": "50% 20%", "rohit_ton": "55% 20%",
       "gill_ton": "45% 30%", "walk_off": "55% 35%", "rahul_gill_ishan": "45% 30%", "shreyas_ishan": "50% 30%", "ind_celeb": "55% 30%",
       "nets_talk": "60% 25%", "bowl_sit": "50% 30%", "sl_pair": "55% 30%", "mendis_ton": "50% 25%", "rohit_shake": "40% 25%", "sl_bats": "50% 30%"}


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
    (0.0, "India can *lose* the *2027* World Cup,"), (2.16, "and there are just *3 reasons*."),
    (3.24, "Yes, India beat Sri Lanka *2-1* in the ODIs,"), (5.9, "but honestly? This series rang *3 alarm bells*."),
    (8.0, "The top 3 all made centuries:"), (10.28, "Kohli *136*,"), (11.76, "Rohit *179*,"), (13.08, "Gill *172 not out*."),
    (13.86, "Three centuries, all from the *top three*."), (15.72, "Sounds great. But that's *problem #1*:"),
    (17.84, "we depend *too much* on the top three."), (19.96, "In the first match Kohli made *136*,"),
    (22.26, "and India still couldn't bat 50 overs:"), (23.82, "*340 all out*, and we *lost*."),
    (26.26, "No shortage of class in the middle order:"), (27.62, "*KL Rahul*, *Shreyas Iyer*, pocket dynamite *Ishan Kishan*."),
    (30.82, "But they have to learn to *finish matches together*,"), (33.3, "or on one bad World Cup day, it all *falls apart*."),
    (35.96, "Problem #2, and this is *my opinion*:"), (38.0, "a new combination, a new *experiment*, every series."),
    (40.0, "Keep a pool of *20*, no problem,"), (42.12, "but *fix 12* players and let them play."),
    (45.14, "One year before a World Cup you need a *settled team*."),
    (47.36, "Before problem #3: if you're a *true cricket fan*, follow this page."),
    (51.5, "3 matches, and Sri Lanka crossed *300* in all three:"), (54.34, "*345*, *301*, *311*."),
    (56.1, "That's *957 runs* off India's bowlers,"), (58.68, "in just *3 matches*."),
    (59.68, "1st ODI: Kusal Mendis and Pavan Rathnayake added *243*,"),
    (63.32, "the *highest* partnership for any wicket against India in ODIs."),
    (66.24, "And Sri Lanka chased down *341*,"), (68.14, "their *biggest* successful chase against India."),
    (70.56, "Siraj: *83* in 9 overs. Brar: *80* in 8."), (73.58, "And remember: this was a *home series*, not the World Cup."),
    (75.66, "So tell me: what's India's *biggest problem*?"), (77.96, "One word: *batting*, *bowling* or *selection*?"),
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


# ----------------------------------------------------------------------------- the flowing line (edit idea from the "playing XI" reference)
# One continuous line snakes down a tall "world"; the camera follows it node to node. Each node: round photo + burst ring
# + sparkle + curved label, text on the other side (lowercase title, big number, small italic caption). Past nodes fade.

NR = 205                       # photo circle radius
NODE_GAP = 1180                # world px between nodes
CAM_Y = 840                    # where a node's centre sits on screen
RING = {"y": Y, "w": "#F2F2F2", "r": "#FF6B57", "g": "#3DDC97"}


def _cub(p0, p1, p2, p3, n=80):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


def line_path(nodes):
    """Build the SVG path through all nodes and the drawn fraction at each node's exit. Returns (d, fracs, world_h)."""
    segs, P = [], np.array([540.0, -260.0])
    marks = []
    for k, nd in enumerate(nodes):
        cx, cy = nd["cx"], nd["cy"]
        E = np.array([cx, cy - NR - 6.0])
        sw = -1 if k % 2 else 1
        if nd.get("loop"):
            M = np.array([np.clip((P[0] + E[0]) / 2 + sw * 260, 120, 960), (P[1] + E[1]) / 2])
            segs.append((P, P + [sw * 420, 260], M + [-sw * 200, -220], M))
            L = 62
            segs.append((M, M + [L * 1.2, 0], M + [L * 1.2, -L * 1.7], M + [0, -L * 1.7]))
            segs.append((M + [0, -L * 1.7], M + [-L * 1.2, -L * 1.7], M + [-L * 1.2, 0], M))
            segs.append((M, M + [sw * 200, 220], E + [-sw * 300, -300], E))
        else:
            segs.append((P, P + [sw * 460, 340], E + [-sw * 460, -380], E))
        X = np.array([cx, cy + NR + 6.0])
        segs.append((E, E + [0, 30], X + [0, -30], X))   # hidden behind the photo
        marks.append(len(segs))
        P = X
    segs.append((P, P + [200, 300], P + [-200, 500], P + [0, 900]))
    lens = [np.sum(np.linalg.norm(np.diff(_cub(*s), axis=0), axis=1)) for s in segs]
    tot = float(np.sum(lens))
    fracs = [float(np.sum(lens[:m])) / tot for m in marks]
    d = f"M{segs[0][0][0]:.1f},{segs[0][0][1]:.1f} " + " ".join(
        f"C{a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f} {c[0]:.1f},{c[1]:.1f}" for _, a, b, c in segs)
    return d, fracs, P[1] + 1000


def burst(kind, color, size=640):
    c, s = size / 2, []
    if kind == "rays":
        for k in range(44):
            s.append(f'<rect x="{c - 7}" y="{c - NR - 95}" width="14" height="70" rx="7" fill="{color}" transform="rotate({k * 360 / 44:.1f} {c} {c})"/>')
    elif kind == "petals":
        for k in range(5):
            s.append(f'<ellipse cx="{c}" cy="{c - NR + 10}" rx="62" ry="120" fill="{color}" transform="rotate({k * 72 + 18} {c} {c})"/>')
    elif kind == "dash":
        s.append(f'<circle cx="{c}" cy="{c}" r="{NR + 48}" fill="none" stroke="{color}" stroke-width="56" stroke-dasharray="5 13"/>')
    else:  # blob
        for k in range(8):
            s.append(f'<circle cx="{c + (NR + 20) * np.cos(k * np.pi / 4):.0f}" cy="{c + (NR + 20) * np.sin(k * np.pi / 4):.0f}" r="70" fill="{color}"/>')
    return f'<svg class="bst" width="{size}" height="{size}" viewBox="0 0 {size} {size}">{"".join(s)}</svg>'


STAR = "M0,-40 C6,-6 6,-6 40,0 C6,6 6,6 0,40 C-6,6 -6,6 -40,0 C-6,-6 -6,-6 0,-40Z"


def node(nd, t, lines):
    """nd: dict(cx, cy, img, ring, color, label, grey). lines: [(t, cls, text)] text column entries, shown at their times."""
    i = nid("nd")
    col = RING[nd.get("color", "y")]
    side = "r" if nd["cx"] > 540 else "l"
    tx = (f"right:{1080 - nd['cx'] + 300}px;text-align:right" if side == "r" else f"left:{nd['cx'] + 300}px;text-align:left")
    rows = "".join(f'<div class="nl {c}" id="{i}t{k}">{html.escape(s)}{"<i></i>" if c == "sk" else ""}</div>' for k, (_, c, s) in enumerate(lines))
    lab = (f'<svg class="nlab" width="560" height="560" viewBox="0 0 560 560"><defs><path id="{i}p" d="M280,280 m-238,0 a238,238 0 1,0 476,0 a238,238 0 1,0 -476,0"/></defs>'
           f'<text fill="{col}"><textPath href="#{i}p" startOffset="{6 if side == "r" else 30}%">{html.escape(nd.get("label", ""))} •</textPath></text></svg>') if nd.get("label") else ""
    gs = "filter:grayscale(1) brightness(.75)" if nd.get("grey") else ""
    star_x = nd["cx"] + (NR * 0.8 if side == "l" else -NR * 0.85)
    add(f'<div class="node" id="{i}" style="left:{nd["cx"] - 320}px;top:{nd["cy"] - 320}px">{burst(nd.get("ring", "rays"), col)}'
        f'<div class="nph"><img src="{media(nd["img"])}" style="object-position:{nd.get("pos", "50% 30%")};{gs}"></div>{lab}</div>'
        f'<svg class="nstar" id="{i}s" style="left:{star_x - 30:.0f}px;top:{nd["cy"] - NR - 30}px" width="60" height="60" viewBox="-40 -40 80 80"><path d="{STAR}" fill="{RING["g" if nd.get("color") != "g" else "y"]}"/></svg>'
        f'<div class="ntx" id="{i}x" style="{tx};top:{nd["cy"] - 260}px">{rows}</div>')
    W_ANIM.append(f'tl.fromTo("#{i} .bst",{{scale:0,rotation:-60}},{{scale:1,rotation:0,duration:0.8,ease:"back.out(1.6)"}},{r2(t)})')
    W_ANIM.append(f'tl.to("#{i} .bst",{{rotation:40,duration:12,ease:"none"}},{r2(t + 0.8)})')
    W_ANIM.append(f'tl.fromTo("#{i} .nph",{{scale:0}},{{scale:1,duration:0.6,ease:"back.out(2)"}},{r2(t + 0.1)})')
    W_ANIM.append(f'tl.fromTo("#{i} .nph img",{{scale:1.25}},{{scale:1.0,duration:4,ease:"power2.out"}},{r2(t + 0.1)})')
    W_ANIM.append(f'tl.fromTo("#{i} .nlab",{{rotation:-90,opacity:0}},{{rotation:0,opacity:1,duration:0.9,ease:"expo.out"}},{r2(t + 0.3)})')
    W_ANIM.append(f'tl.fromTo("#{i}s",{{scale:0,rotation:-90}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(3)"}},{r2(t + 0.45)})')
    W_ANIM.append(f'tl.to("#{i}s",{{scale:0.7,duration:0.6,yoyo:true,repeat:7,ease:"sine.inOut"}},{r2(t + 0.95)})')
    for k, (tt, c, _) in enumerate(lines):
        W_ANIM.append(f'tl.fromTo("#{i}t{k}",{{y:40,opacity:0,clipPath:"inset(0 0 100% 0)"}},{{y:0,opacity:1,clipPath:"inset(0 0 0% 0)",duration:0.5,ease:"expo.out"}},{r2(tt)})')
        if "big" in c:
            events.append((tt, "impact"))
    events.append((t, "whoosh"))
    return i


W_ANIM, W_ELS = [], []


def world(nodes, times, line_moods):
    """nodes: list of node dicts (with 'lines'); times: reel time each node arrives; line_moods: [(t, 'dim'|'lit')]."""
    for k, nd in enumerate(nodes):
        nd["cx"] = 300 if k % 2 == 0 else 780
        nd["cy"] = 900 + k * NODE_GAP
    d, fracs, wh = line_path(nodes)
    global els
    keep, els = els, []
    ids = [node(nd, times[k], nd["lines"]) for k, nd in enumerate(nodes)]
    inner, els = "\n".join(els), keep
    add(f'<div id="world" class="clip" data-start="0" data-duration="{TOTAL}" style="height:{wh:.0f}px">'
        f'<svg id="wline" width="1080" height="{wh:.0f}" viewBox="0 0 1080 {wh:.0f}"><path id="wpath" d="{d}" pathLength="1000"/></svg>{inner}</div>')
    js.extend(W_ANIM)
    anim(f'tl.set("#world",{{y:{CAM_Y - nodes[0]["cy"] + 520}}},0)')
    anim('tl.set("#wpath",{strokeDashoffset:1000},0)')
    prev_f = 0.0
    for k, nd in enumerate(nodes):
        t = times[k]
        anim(f'tl.to("#world",{{y:{CAM_Y - nd["cy"]},duration:1.0,ease:"power3.inOut"}},{r2(t - 0.75)})')
        anim(f'tl.fromTo("#wpath",{{strokeDashoffset:{1000 * (1 - prev_f):.1f}}},{{strokeDashoffset:{1000 * (1 - fracs[k]):.1f},duration:1.0,ease:"power2.inOut",immediateRender:false}},{r2(t - 0.8)})')
        if k:
            anim(f'tl.to("#{ids[k - 1]},#{ids[k - 1]}s,#{ids[k - 1]}x",{{opacity:0.22,duration:0.6}},{r2(t - 0.6)})')
        prev_f = fracs[k]
    for t, mood in line_moods:
        if mood == "dim":
            anim(f'tl.to("#wpath",{{stroke:"#4a4a52",strokeWidth:6,duration:0.8}},{r2(t)})')
        else:
            anim(f'tl.to("#wpath",{{stroke:"{Y}",strokeWidth:15,duration:0.3}},{r2(t)})')
            events.append((t, "impact"))
    return ids


def strike(sel, t):
    anim(f'tl.fromTo("{sel} .sk",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"power3.out"}},{r2(t)})')


def bars(start, dur, t_riz, t_ish, t_rec):
    """Full-frame bar race: Rizwan 1,326 (2021) vs Ishan 1,343 (2026). Axis starts at 1,200 so the gap reads."""
    i = nid("br")
    rows = ""
    for k, (img, nm, yr, v, col) in enumerate([("rizwan", "rizwan", "2021", 1326, "#F2F2F2"), ("cuttack_celeb", "ishan kishan", "2026", 1343, Y)]):
        rows += (f'<div class="brow" id="{i}r{k}"><div class="bph"><img src="{media(img)}" style="object-position:{POS.get(img, "50% 25%")}"></div><div class="bcol"><div class="bnm">{nm} <span>{yr}</span></div>'
                 f'<div class="btrk"><div class="bbar" id="{i}b{k}" style="background:{col}"></div></div><div class="bv anton" id="{i}v{k}" style="color:{col}">1200</div></div></div>')
    box(i, start, dur, "bars", "z-index:42", f'<div class="bhd">MOST T20I RUNS IN A CALENDAR YEAR</div><div class="bsub">FULL MEMBER BATTERS</div>{rows}'
        f'<div class="bax">axis starts at 1,200</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.35}},{r2(start)})')
    for k, (tt, v) in enumerate([(t_riz, 1326), (t_ish, 1343)]):
        w = (v - 1200) / (1343 - 1200)
        anim(f'tl.fromTo("#{i}r{k}",{{x:-200,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{r2(tt)})')
        anim(f'tl.fromTo("#{i}b{k}",{{scaleX:0}},{{scaleX:{w:.3f},duration:1.2,ease:"power3.out"}},{r2(tt + 0.2)})')
        anim(f'tl.fromTo({{v:1200}},{{v:1200}},{{v:{v},duration:1.2,ease:"power3.out",onUpdate:function(){{'
             f'document.getElementById("{i}v{k}").textContent=Math.round(this.targets()[0].v).toLocaleString("en-IN")}}}},{r2(tt + 0.2)})')
        events.append((tt + 0.2, "roll"))
    anim(f'tl.to("#{i}r0",{{opacity:0.45,duration:0.4}},{r2(t_ish + 1.3)})')
    stamp("RECORD", t_ish + 1.35, start + dur - t_ish - 1.35, 620, 1150, color=Y, rot=-8, size=100)
    tag("HIGHEST EVER · FULL MEMBER", t_rec, start + dur - t_rec, 70, 1290, size=40)
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')


def minis(start, dur, items):
    """Small round faces that get crossed out (Rizwan, Surya)."""
    for k, (img, nm, t, x) in enumerate(items):
        i = nid("mn")
        box(i, t, start + dur - t, "mini", f"left:{x}px;top:1040px;z-index:44",
            f'<div class="mph"><img src="{media(img)}" style="object-position:{POS.get(img, "50% 25%")}"></div><div class="mnm">{nm}</div><div class="mx"></div>')
        anim(f'tl.fromTo("#{i}",{{scale:0}},{{scale:1,duration:0.45,ease:"back.out(2.2)"}},{r2(t)})')
        anim(f'tl.fromTo("#{i} .mx",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"power4.in"}},{r2(t + 0.45)})')
        anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{r2(start + dur - 0.25)})')
        events.append((t + 0.7, "stamp"))



def sticker(name, start, dur, x, y, h, z=26, enter="up", rot=0):
    """Player cut-out with a baked white outline (prep_photos.sticker), pops in like the reference reel."""
    i = nid("sk")
    box(i, start, dur, "cut", f"left:{x}px;top:{y}px;z-index:{z}", f'<img src="{media("cut_" + name)}" style="height:{h}px">')
    frm = {"up": "y:260,opacity:0,rotation:%d" % (rot - 8), "pop": "scale:0.4,opacity:0,rotation:%d" % (rot - 10),
           "left": "x:-500,opacity:0,rotation:%d" % (rot - 10), "right": "x:500,opacity:0,rotation:%d" % (rot + 10)}[enter]
    anim(f'tl.fromTo("#{i}",{{{frm}}},{{x:0,y:0,scale:1,opacity:1,rotation:{rot},duration:0.7,ease:"back.out(1.5)"}},{r2(start)})')
    anim(f'tl.to("#{i} img",{{scale:1.05,duration:{r2(dur)},ease:"none"}},{r2(start)})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-40,duration:0.3}},{r2(start + dur - 0.3)})')
    events.append((start, "whoosh"))
    return i


def eq(start, dur, rows, y=760):
    """The equation board: rows of (t, left, result, note, colour) that slam in one by one."""
    i = nid("eq")
    inner = ""
    for k, (t, lft, res, note, col) in enumerate(rows):
        inner += (f'<div class="eqr" id="{i}r{k}"><span class="eql anton">{html.escape(lft)}</span>'
                  f'<span class="eqv anton" style="color:{col}">{html.escape(res)}</span><span class="eqn" style="background:{col}">{html.escape(note)}</span></div>')
    box(i, start, dur, "eqb", f"top:{y}px;z-index:42", inner)
    for k, (t, *_r) in enumerate(rows):
        anim(f'tl.fromTo("#{i}r{k}",{{x:-160,opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{r2(t)})')
        anim(f'tl.fromTo("#{i}r{k} .eqv",{{scale:1.8}},{{scale:1,duration:0.35,ease:"power4.in"}},{r2(t + 0.2)})')
        events.append((t + 0.5, "impact"))
        shake(t + 0.5, 8)
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')


def lboard(start, dur, title, sub, rows, vmax, rec=None):
    """Leaderboard bars from 0. rows: (t, img, name, yr, value, colour, dashed)."""
    i = nid("lb")
    html_rows = ""
    for k, (t, img, nm, yr, v, col, dash) in enumerate(rows):
        bar = f'border:5px dashed {col};background:transparent' if dash else f'background:{col}'
        html_rows += (f'<div class="brow" id="{i}r{k}"><div class="bph"><img src="{media(img)}" style="object-position:{POS.get(img, "50% 25%")}"></div><div class="bcol"><div class="bnm">{nm} <span>{yr}</span></div>'
                      f'<div class="btrk"><div class="bbar" id="{i}b{k}" style="{bar}"></div></div><div class="bv anton" id="{i}v{k}" style="color:{col}">0</div></div></div>')
    box(i, start, dur, "bars" + (" c" if len(rows) > 2 else ""), "z-index:42", f'<div class="bhd">{html.escape(title)}</div><div class="bsub">{html.escape(sub)}</div>{html_rows}')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.35}},{r2(start)})')
    for k, (t, img, nm, yr, v, col, dash) in enumerate(rows):
        anim(f'tl.fromTo("#{i}r{k}",{{x:-200,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{r2(t)})')
        anim(f'tl.fromTo("#{i}b{k}",{{scaleX:0}},{{scaleX:{v / vmax:.3f},duration:0.9,ease:"power3.out"}},{r2(t + 0.15)})')
        anim(f'tl.fromTo({{v:0}},{{v:0}},{{v:{v},duration:0.9,ease:"power3.out",onUpdate:function(){{'
             f'document.getElementById("{i}v{k}").textContent=Math.round(this.targets()[0].v)}}}},{r2(t + 0.15)})')
        events.append((t + 0.15, "roll"))
    if rec:
        txt, t, x, yy = rec
        stamp(txt, t, start + dur - t, x, yy, color=Y, rot=-8, size=76)
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')


def scrim(start, dur, a=0.82, z=30):
    i = nid("sc")
    box(i, start, dur, "still", f"z-index:{z};background:rgba(11,11,13,{a})", "")
    fade(i, start, dur, 0.3, 0.3)


def slam(txt, t, dur, y, size=150, color="#fff", z=36, sh=10):
    """Hard text slam: scales down from big with blur, small shake."""
    i = nid("sl")
    box(i, t, dur, "big anton", f"top:{y}px;font-size:{size}px;z-index:{z};color:{color}", html.escape(txt))
    anim(f'tl.fromTo("#{i}",{{scale:2.2,opacity:0,filter:"blur(14px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:0.28,ease:"power4.in"}},{r2(t)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{r2(t + dur - 0.25)})')
    events.append((t + 0.26, "stamp"))
    shake(t + 0.26, sh)
    return i


def quote(start, dur, words, hot=(), y=560, src="Virat Kohli on X · 27 Dec 2026"):
    """Our own quote card (not a tweet): big quote marks, exact words revealed word by word, attribution line."""
    i = nid("qt")
    ws = words.split()
    inner = " ".join(f'<span class="qw{" hot" if k in hot else ""}" id="{i}w{k}">{html.escape(w)}</span>' for k, w in enumerate(ws))
    box(i, start, dur, "qcard", f"top:{y}px;z-index:44",
        f'<div class="qm anton">&ldquo;</div><div class="qtx">{inner}</div><div class="qsrc">— {html.escape(src)}</div>')
    anim(f'tl.fromTo("#{i}",{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{r2(start)})')
    step = min(0.16, max(0.07, (dur * 0.45) / max(1, len(ws))))
    for k in range(len(ws)):
        anim(f'tl.fromTo("#{i}w{k}",{{opacity:0.08}},{{opacity:1,duration:0.18}},{r2(start + 0.25 + step * k)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')
    events.append((start, "whoosh"))


def route(start, dur, t_go, t_back, t_tags):
    """Our own trip graphic: AIRPORT pin -> dashed route -> KABINI pin; then a second arrow back. No map imagery."""
    i = nid("rt")
    d = "M200,1240 C330,980 760,1120 860,760"
    box(i, start, dur, "route", "z-index:34",
        f'<svg width="1080" height="1920" viewBox="0 0 1080 1920"><path id="{i}bg" d="{d}" class="rbg"/>'
        f'<path id="{i}go" d="{d}" class="rgo" pathLength="1000"/>'
        f'<path id="{i}bk" d="{d}" class="rbk" pathLength="1000"/>'
        f'<circle cx="200" cy="1240" r="26" class="rpin"/><circle cx="860" cy="760" r="34" class="rpin y"/></svg>'
        f'<div class="rlab" style="left:120px;top:1290px">AIRPORT</div><div class="rlab y" style="left:690px;top:640px">KABINI</div>'
        f'<div class="rsub" style="left:690px;top:700px">KARNATAKA</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.4}},{r2(start)})')
    anim(f'tl.fromTo("#{i}go",{{strokeDashoffset:1000}},{{strokeDashoffset:0,duration:1.0,ease:"power2.inOut"}},{r2(t_go)})')
    anim(f'tl.fromTo("#{i}bk",{{strokeDashoffset:-1000}},{{strokeDashoffset:0,duration:1.0,ease:"power2.inOut",immediateRender:false}},{r2(t_back)})')
    anim(f'tl.set("#{i}bk",{{strokeDashoffset:-1000}},0)')
    for t, txt, y in t_tags:
        tag(txt, t, start + dur - t, 70, y, size=42)
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(start + dur - 0.3)})')
    events.extend([(t_go, "whoosh"), (t_back, "whoosh")])


def kids(t1, t2, end):
    """Two soft circles with ages only. Never photos of the children."""
    for k, (t, num, lab, x) in enumerate([(t1, "5", "DAUGHTER", 230), (t2, "2", "SON", 610)]):
        i = nid("kd")
        box(i, t, end - t, "kid", f"left:{x}px;top:860px;z-index:40", f'<div class="kc anton">{num}</div><div class="kl">{lab}</div>')
        anim(f'tl.fromTo("#{i}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.5,ease:"back.out(2)"}},{r2(t)})')
        anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{r2(end - 0.3)})')
        events.append((t, "pop"))


def prob(n, title, t, dur, size2=100, col2="#fff"):
    """Problem title: big yellow PROBLEM #n, then the problem in white."""
    slam(f"PROBLEM #{n}", t, dur, 470, size=120, color=Y)
    slam(title, t + 0.45, dur - 0.45, 630, size=size2, color=col2)


def build_scenes():
    """All times on the reel clock (cut VO, out/vo16.wav transcript)."""
    box("glowbg", 0, TOTAL, "glowbg", "", '<div id="gb1"></div><div id="gb2"></div>')
    anim(f'tl.to("#gb1",{{x:260,y:520,duration:{TOTAL / 2:.1f},yoyo:true,repeat:1,ease:"sine.inOut"}},0)')
    anim(f'tl.to("#gb2",{{x:-300,y:-420,duration:{TOTAL / 2:.1f},yoyo:true,repeat:1,ease:"sine.inOut"}},0)')

    # ---------------- HOOK: India can lose WC 2027 -> 3 reasons
    still("trio_walk", 0, 3.24, dim=0.3, push=(1.25, 1.05), drift=(0, -40), fin=0.01)
    slam("INDIA CAN LOSE", 0.05, 3.2, 470, size=140)
    slam("WORLD CUP 2027", 0.75, 2.5, 630, size=128, color=Y)
    slam("3 REASONS", 2.3, 0.94, 1080, size=170, color=RED)
    flash(3.24)
    still("shreyas_hi5", 3.24, 5.9 - 3.24, dim=0.4, push=(1.2, 1.05), drift=(-30, -20), fin=0.05)
    tag("IND v SL · ODI SERIES · DEC 2026", 3.3, 5.9 - 3.3, 70, 330, size=40)
    slam("2-1", 3.9, 5.9 - 3.9, 500, size=280, color=Y)
    still("shreyas_hi5", 5.9, 8.0 - 5.9, dim=0.7, blur=4, push=(1.1, 1.0), grade="grayscale(1)", fin=0.05)
    slam("BUT…", 6.0, 8.0 - 6.0, 470, size=130)
    slam("3 ALARM BELLS", 6.75, 8.0 - 6.75, 640, size=130, color=RED)

    # ---------------- the top three: 136 · 179 · 172*
    still("trio_caps", 8.0, 10.28 - 8.0, dim=0.45, push=(1.2, 1.05), drift=(0, -20), fin=0.05)
    tag("TOP 3 · 3 CENTURIES", 8.05, 10.28 - 8.05, 70, 330, size=44)
    still("kohli_ton", 10.28, 11.76 - 10.28, dim=0.35, push=(1.25, 1.1), fin=0.05)
    counter(136, 10.3, 11.76 - 10.3, 900, label="KOHLI · 1st ODI", size=240, roll=0.8)
    still("rohit_ton", 11.76, 13.08 - 11.76, dim=0.35, push=(1.25, 1.1), fin=0.05)
    counter(179, 11.78, 13.08 - 11.78, 900, label="ROHIT · 2nd ODI", size=240, roll=0.8)
    still("gill_ton", 13.08, 15.72 - 13.08, dim=0.35, push=(1.25, 1.1), fin=0.05)
    counter(172, 13.1, 13.86 - 13.1, 900, label="GILL · 3rd ODI", size=240, roll=0.6, suffix="*")
    scrim(13.86, 15.72 - 13.86, a=0.8, z=30)
    sticker("kohli_ton", 13.9, 15.72 - 13.9, 10, 600, 300, z=40, enter="left", rot=-4)
    sticker("rohit_ton", 14.05, 15.72 - 14.05, 400, 470, 430, z=41, enter="up")
    sticker("gill_ton", 14.2, 15.72 - 14.2, 770, 440, 470, z=42, enter="right", rot=4)
    tag("136", 14.3, 15.72 - 14.3, 150, 960, size=64)
    tag("179", 14.4, 15.72 - 14.4, 520, 960, size=64)
    tag("172*", 14.5, 15.72 - 14.5, 840, 960, size=64)
    tag("ALL FROM THE TOP 3", 14.6, 15.72 - 14.6, 70, 330, size=44)

    # ---------------- PROBLEM #1: top-order reliance
    flash(15.72)
    still("trio_caps", 15.72, 19.96 - 15.72, dim=0.62, push=(1.15, 1.0), drift=(0, -20), fin=0.05)
    prob(1, "TOP-ORDER RELIANCE", 16.6, 19.96 - 16.6)
    kicker("#1", "TOP ORDER", 16.6, 35.96 - 16.6)
    still("kohli_ton", 19.96, 23.82 - 19.96, dim=0.55, push=(1.15, 1.0), fin=0.05)
    tag("1st ODI · VISAKHAPATNAM", 20.0, 23.82 - 20.0, 70, 330, size=42)
    counter(136, 20.8, 23.82 - 20.8, 520, label="KOHLI", size=230, roll=0.8)
    flash(23.82, "rgba(229,72,77,.8)")
    still("walk_off", 23.82, 26.26 - 23.82, dim=0.5, push=(1.2, 1.05), fin=0.05, grade="saturate(.6)")
    slam("340 ALL OUT", 23.9, 26.26 - 23.9, 500, size=150)
    tag("IN 49.5 OVERS", 24.4, 26.26 - 24.4, 380, 690, size=40)
    stamp("LOST", 25.55, 26.26 - 25.55, 340, 820, size=140)

    # ---------------- the middle order
    still("rahul_gill_ishan", 26.26, 28.3 - 26.26, dim=0.4, push=(1.2, 1.05), drift=(-20, 0), fin=0.05)
    tag("THE MIDDLE ORDER", 26.3, 30.82 - 26.3, 70, 330, size=44, z=50)
    tag("KL RAHUL", 27.62, 28.3 - 27.62, 70, 960, size=54)
    still("shreyas_ishan", 28.3, 29.3 - 28.3, dim=0.4, push=(1.04, 1.0), drift=(10, 40), fin=0.05, pos="22% 30%")
    still("shreyas_ishan", 29.3, 30.82 - 29.3, dim=0.4, push=(1.2, 1.05), drift=(-20, 0), fin=0.05, pos="80% 30%")
    tag("SHREYAS IYER", 28.4, 29.3 - 28.4, 70, 900, size=54)
    tag("ISHAN KISHAN · POCKET DYNAMITE", 29.3, 30.82 - 29.3, 70, 990, size=46)
    still("ind_celeb", 30.82, 33.3 - 30.82, dim=0.5, push=(1.2, 1.05), fin=0.05)
    slam("FINISH", 31.4, 33.3 - 31.4, 480, size=170, color=Y)
    slam("TOGETHER.", 31.9, 33.3 - 31.9, 670, size=150)
    still("ind_celeb", 33.3, 35.96 - 33.3, dim=0.7, blur=4, push=(1.1, 1.0), grade="grayscale(1)", fin=0.05)
    slam("ONE BAD DAY", 33.9, 35.96 - 33.9, 480, size=150, color=RED)
    slam("IT ALL FALLS APART", 35.0, 35.96 - 35.0, 680, size=96)

    # ---------------- PROBLEM #2: too many experiments
    flash(35.96)
    still("nets_talk", 35.96, 40.0 - 35.96, dim=0.55, push=(1.2, 1.05), drift=(-20, -10), fin=0.05)
    prob(2, "TOO MANY EXPERIMENTS", 36.0, 37.95 - 36.0, size2=92)
    kicker("#2", "EXPERIMENTS", 36.0, 47.36 - 36.0)
    tag("MY OPINION", 36.95, 40.0 - 36.95, 70, 330, color="#F2F2F2", size=40)
    slam("NEW COMBINATION", 38.0, 40.0 - 38.0, 520, size=110)
    slam("NEW EXPERIMENT", 39.5, 40.0 - 39.5, 680, size=110, color=RED)
    still("nets_talk", 40.0, 45.14 - 40.0, dim=0.78, blur=6, push=(1.1, 1.0), fin=0.05)
    counter(20, 40.2, 45.14 - 40.2, 500, label="PLAYER POOL", size=260, roll=0.8, x=40, w=500, glow=False, color="#fff")
    counter(12, 42.38, 45.14 - 42.38, 500, label="FIX THEM", size=260, roll=0.8, x=540, w=500)
    tag("…AND LET THEM PLAY", 43.84, 45.14 - 43.84, 330, 900, size=46)
    still("ind_celeb", 45.14, 47.36 - 45.14, dim=0.5, push=(1.2, 1.05), fin=0.05)
    slam("1 YEAR TO GO", 45.7, 47.36 - 45.7, 480, size=140, color=Y)
    slam("SETTLED TEAM.", 46.9, 47.36 - 46.9, 660, size=120)

    # ---------------- follow, right before the biggest one
    still("trio_walk", 47.36, 51.5 - 47.36, dim=0.6, blur=3, push=(1.15, 1.0), fin=0.05)
    tag("BEFORE PROBLEM #3…", 47.4, 51.5 - 47.4, 70, 330, size=44)
    scrim(48.4, 51.5 - 48.4, a=0.55, z=30)
    follow_cta(48.5, 51.5 - 48.5)
    tag("TRUE CRICKET FAN?", 48.5, 51.5 - 48.5, 70, 410, size=40)

    # ---------------- PROBLEM #3: bowling (the shareable number)
    flash(51.5, "rgba(229,72,77,.8)")
    still("bowl_sit", 51.5, 56.1 - 51.5, dim=0.7, blur=3, push=(1.15, 1.0), fin=0.05)
    prob(3, "BOWLING", 51.6, 53.55 - 51.6, size2=150, col2=RED)
    kicker("#3", "BOWLING", 51.6, 75.66 - 51.6)
    slam("300+ IN ALL 3", 53.6, 54.3 - 53.6, 560, size=130, color=Y)
    eq(54.3, 56.1 - 54.3, [(54.34, "ODI 1", "345", "SL WON", RED), (55.04, "ODI 2", "301", "ALL OUT", Y), (55.52, "ODI 3", "311", "5 DOWN", Y)], y=480)
    scrim(56.1, 59.68 - 56.1, a=0.88, z=30)
    counter(957, 56.15, 59.68 - 56.15, 560, label="RUNS CONCEDED", size=330, roll=1.3, sub="IN JUST 3 ODIs")
    shake(57.5, 16)
    still("sl_pair", 59.68, 63.3 - 59.68, dim=0.45, push=(1.2, 1.05), fin=0.05)
    tag("1st ODI · MENDIS & RATHNAYAKE", 59.75, 66.24 - 59.75, 70, 330, size=40, z=50)
    counter(243, 61.7, 66.24 - 61.7, 520, label="PARTNERSHIP", size=260, roll=0.9)
    still("sl_bats", 63.3, 66.24 - 63.3, dim=0.55, push=(1.2, 1.05), fin=0.05)
    stamp("HIGHEST vs INDIA", 64.5, 66.24 - 64.5, 120, 900, color=Y, rot=-6, size=76)
    still("mendis_ton", 66.24, 68.14 - 66.24, dim=0.45, push=(1.2, 1.05), fin=0.05)
    counter(341, 66.85, 68.14 - 66.85, 520, label="CHASED DOWN", size=260, roll=0.8, color=RED, glow=False)
    still("rohit_shake", 68.14, 70.56 - 68.14, dim=0.5, push=(1.2, 1.05), fin=0.05)
    stamp("SL'S BIGGEST CHASE vs IND", 69.3, 70.56 - 69.3, 70, 560, color=RED, rot=-5, size=58)
    still("bowl_sit", 70.56, 73.58 - 70.56, dim=0.75, blur=5, push=(1.1, 1.0), fin=0.05)
    eq(70.56, 73.58 - 70.56, [(70.7, "SIRAJ", "83", "IN 9 OVERS", RED), (72.0, "BRAR", "80", "IN 8 OVERS", RED)], y=520)
    still("walk_off", 73.58, 75.66 - 73.58, dim=0.65, blur=2, push=(1.15, 1.0), grade="grayscale(1)", fin=0.05)
    slam("HOME SERIES.", 74.3, 75.66 - 74.3, 520, size=140)
    slam("NOT THE WORLD CUP.", 75.0, 75.66 - 75.0, 700, size=100, color=RED)

    # ---------------- END: one word
    flash(75.66)
    still("trio_walk", 75.66, TOTAL - 75.66, dim=0.72, blur=4, push=(1.15, 1.0), fin=0.05)
    slam("BIGGEST PROBLEM?", 76.6, TOTAL - 76.6, 400, size=110)
    slam("BATTING", 79.06, TOTAL - 79.06, 600, size=150, color=Y, sh=6)
    slam("BOWLING", 79.48, TOTAL - 79.48, 770, size=150, color=RED, sh=6)
    slam("SELECTION", 79.9, TOTAL - 79.9, 940, size=150, color="#fff", sh=6)
    ec = nid("ec")
    box(ec, CAP_END, TOTAL - CAP_END, "endq", "", '<div class="eqq">ONE WORD IN THE COMMENTS</div><div class="eqf">FOLLOW FOR MORE</div>')
    events.append((CAP_END, "ding"))
    anim(f'tl.fromTo("#{ec}",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{CAP_END})')

    marks = [0, 15.72, 35.96, 51.5, 75.66, TOTAL]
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
#world{{position:absolute;left:0;top:0;width:1080px;z-index:5}}
#wline{{position:absolute;left:0;top:0;overflow:visible}}
#wpath{{fill:none;stroke:{Y};stroke-width:15;stroke-linecap:round;stroke-dasharray:1000 1000;filter:drop-shadow(0 0 18px rgba(254,222,92,.45))}}
.node{{position:absolute;width:640px;height:640px}}
.node .bst{{position:absolute;left:0;top:0}}
.nph{{position:absolute;left:{320 - 205}px;top:{320 - 205}px;width:410px;height:410px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 8px {INK},0 30px 80px rgba(0,0,0,.7)}}
.nph img{{width:100%;height:100%;object-fit:cover}}
.nlab{{position:absolute;left:40px;top:40px;overflow:visible}}
.nlab text{{font:900 27px I;letter-spacing:5px}}
.nstar{{position:absolute;z-index:3}}
.ntx{{position:absolute;width:420px;z-index:4}}
.nl{{color:#fff;line-height:1.05}}
.nl.date{{display:inline-block;background:{Y};color:{INK};font:900 30px I;letter-spacing:4px;padding:8px 18px;border-radius:8px;margin-bottom:18px}}
.nl.ttl{{font:900 60px I;letter-spacing:-1.5px;margin-bottom:10px}}
.nl.big{{font-family:Anton;font-size:170px;color:{Y};line-height:1}}
.nl.big.red{{color:#FF6B57}}
.nl.mid.red{{color:#FF6B57 !important}}
.nl.mid{{font-family:Anton;font-size:96px;color:{Y};line-height:1.05}}
.nl.cap{{font:italic 500 34px I;color:rgba(255,255,255,.72);margin-top:10px}}
.nl.sk{{position:relative;font:900 46px I;color:rgba(255,255,255,.85)}}
.nl.sk i{{position:absolute;left:-6px;right:-6px;top:50%;height:8px;margin-top:-4px;background:#FF6B57;border-radius:6px;transform-origin:0 50%}}
.bars{{inset:0;background:radial-gradient(120% 70% at 50% 40%,#1b1b20,{INK});padding:330px 70px 0}}
.bhd{{font:900 50px I;color:#fff;letter-spacing:1px;line-height:1.1}}
.bsub{{font:900 30px I;color:{Y};letter-spacing:6px;margin:14px 0 60px}}
.brow{{display:flex;align-items:center;gap:34px;margin-bottom:56px}}
.bph{{width:190px;height:190px;border-radius:50%;overflow:hidden;flex:none;box-shadow:0 0 0 6px rgba(255,255,255,.15)}}
.bph img{{width:100%;height:100%;object-fit:cover;object-position:50% 25%}}
.bcol{{flex:1}}
.bnm{{font:900 46px I;color:#fff}}
.bnm span{{font-weight:500;color:rgba(255,255,255,.55);margin-left:10px}}
.btrk{{height:44px;margin:14px 0 8px;background:rgba(255,255,255,.08);border-radius:22px;overflow:hidden}}
.bbar{{height:100%;border-radius:22px;transform-origin:0 50%}}
.bv{{font-size:110px;line-height:1}}
.bars.c{{padding-top:280px}}
.bars.c .brow{{margin-bottom:22px;gap:26px}}
.bars.c .bph{{width:130px;height:130px}}
.bars.c .bv{{font-size:72px}}
.bars.c .btrk{{height:34px;margin:8px 0 4px}}
.bars.c .bsub{{margin-bottom:34px}}
.bax{{font:italic 500 26px I;color:rgba(255,255,255,.4);margin-top:-20px}}
.mini{{width:230px;text-align:center}}
.mph{{width:200px;height:200px;margin:0 auto;border-radius:50%;overflow:hidden;box-shadow:0 0 0 6px {INK},0 0 0 10px rgba(255,255,255,.6)}}
.mph img{{width:100%;height:100%;object-fit:cover;object-position:50% 25%;filter:grayscale(.6)}}
.mnm{{font:900 34px I;color:#fff;margin-top:12px;letter-spacing:3px}}
.mx{{position:absolute;left:30px;top:-10px;width:170px;height:220px;background:linear-gradient(45deg,transparent 46%,#FF6B57 46%,#FF6B57 54%,transparent 54%),linear-gradient(-45deg,transparent 46%,#FF6B57 46%,#FF6B57 54%,transparent 54%)}}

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
.eqb{{position:absolute;left:60px;right:60px}}
.qcard{{position:absolute;left:70px;right:70px;padding:40px 46px 36px;background:rgba(11,11,13,.78);border-left:10px solid {Y};backdrop-filter:blur(6px)}}
.qm{{font-size:200px;line-height:.6;color:{Y};height:90px}}
.qcard .qtx{{font:800 82px/1.16 I;color:#fff;letter-spacing:-.5px}}
.qw.hot{{color:{Y}}}
.qcard .qsrc{{font:700 34px I;color:#cfcfcf;margin-top:26px;letter-spacing:1px;text-transform:none}}
.route svg{{position:absolute;inset:0}}
.rbg{{fill:none;stroke:rgba(255,255,255,.12);stroke-width:10;stroke-dasharray:4 22;stroke-linecap:round}}
.rgo{{fill:none;stroke:{Y};stroke-width:12;stroke-dasharray:1000 1000;stroke-linecap:round}}
.rbk{{fill:none;stroke:{RED};stroke-width:6;stroke-dasharray:1000 1000;stroke-linecap:round;transform:translate(18px,14px)}}
.rpin{{fill:#fff}} .rpin.y{{fill:{Y}}}
.rlab{{position:absolute;font:900 54px I;color:#fff;letter-spacing:2px}} .rlab.y{{color:{Y}}}
.rsub{{position:absolute;font:700 28px I;color:rgba(255,255,255,.6);letter-spacing:6px}}
.kid{{position:absolute;width:240px;text-align:center}}
.kc{{width:240px;height:240px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff3c4,{Y});color:{INK};font-size:150px;line-height:240px}}
.kl{{font:900 34px I;color:#fff;letter-spacing:6px;margin-top:20px}}
.eqr{{display:flex;align-items:baseline;flex-wrap:wrap;gap:22px;margin-bottom:46px}}
.eql{{font-size:110px;color:#fff;line-height:1}}
.eqv{{font-size:190px;line-height:1;display:inline-block}}
.eqn{{font:800 34px/1 Inter,sans-serif;color:#0B0B0D;padding:10px 16px;letter-spacing:.04em}}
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
    # hook (warm, driving) -> the fall (cold, sparse) -> the comeback (rising) -> drop under the follow card
    # -> Cuttack + record (big, warm) -> soft outro under the question
    # tender hook -> tense incident -> quotes (cold, sparse) -> resolve (warm) -> soft outro. Kept low: this is a serious one.
    T = dict(p1=15.72, p2=35.96, fol=47.36, p3=51.5, end=75.66)
    m = seg(norm(reverb(pad(WARM, T["p1"] + 2, bar=2.0, cutoff=1500), 2.0, 0.35)), 0, T["p1"], 0.05, 0.4) * 0.55
    m += seg(norm(pulse(T["p1"] + 1, 104, lambda t: min(1, 0.5 + t / 10))), 0, T["p1"], 0.05, 0.4) * 0.5
    m += seg(norm(reverb(pad(D_MINOR, T["p2"] - T["p1"] + 2, bar=2.0, cutoff=1000), 2.0, 0.35)), T["p1"], T["p2"], 0.3, 0.4) * 0.55
    m += seg(norm(pulse(T["p2"] - T["p1"] + 1, 104, lambda t: 0.6)), T["p1"], T["p2"], 0.3, 0.4) * 0.45
    m += seg(norm(reverb(pad(A_MINOR, T["fol"] - T["p2"] + 2, bar=2.0, cutoff=900), 2.0, 0.4)), T["p2"], T["fol"], 0.3, 0.4) * 0.55
    m += seg(norm(pulse(T["fol"] - T["p2"] + 1, 100, lambda t: 0.5)), T["p2"], T["fol"], 0.3, 0.4) * 0.4
    m += seg(norm(reverb(pad(WARM, T["p3"] - T["fol"] + 2, bar=4.0, cutoff=700), 2.5, 0.5)), T["fol"], T["p3"], 0.3, 0.3) * 0.45
    m += seg(norm(reverb(pad(D_MINOR, T["end"] - T["p3"] + 2, bar=2.0, cutoff=1300), 2.0, 0.35)), T["p3"], T["end"], 0.05, 0.5) * 0.55
    m += seg(norm(pulse(T["end"] - T["p3"] + 1, 112, lambda t: min(1, 0.6 + t / 30))), T["p3"], T["end"], 0.05, 0.5) * 0.5
    m += seg(norm(reverb(pad(WARM, TOTAL - T["end"] + 2, bar=4.0, cutoff=900), 2.5, 0.45)), T["end"], TOTAL, 0.3, 2.0) * 0.5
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

    for k in ("p1", "p3", "end"):
        put("riser", T[k] - 1.8, 0.06)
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
