#!/usr/bin/env python3
"""TheCricketLounge reel: Kohli's bat-point celebrations after Gambhir's "so-called great captains" remark (1080x1920).
Style Kit v2 (ref3/reel.py). VO: ElevenLabs read + follow pickup (build_vo.py). Facts: script.md / vo_map.md.
All scene times are written on the ORIGINAL VO clock and mapped with R()."""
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
FOL = B["follow"]


def R(t):
    """original ElevenLabs time -> reel time (follow pickup inserted at B['cut'], sped up)."""
    t = t + (B["ins"] if t >= B["cut"] else 0)
    return round(t / B["speed"] + B["lead"], 2)


M = R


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
    nr = os.path.join(ROOT, "newref", "reel_assets")
    cands = [os.path.join(A, "u", name + ".jpg"), os.path.join(A, "v", name + ".mp4"), os.path.join(nr, name + ".jpg"), os.path.join(ROOT, "newref", "src", "in", name + ".jpg"),
             os.path.join(ROOT, "socalled", "reel_assets", name + ".jpg"), os.path.join(ROOT, "kohli_leave", "assets", "ai", name + ".jpg")]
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

def still(name, start, dur, dim=0.45, blur=0, push=(1.14, 1.0), drift=(0, -40), z=2, grade="", fin=0.4, fout=0.35):
    """Full-frame still with a slow camera move (push + drift) and the house grade."""
    i = nid("st")
    box(i, start, dur, "still", f"z-index:{z}",
        f'<img id="{i}i" src="{media(name)}" style="filter:blur({blur}px) brightness({1 - dim}) contrast(1.12) saturate(1.05) {grade}">'
        f'<div class="vig"></div>')
    anim(f'tl.fromTo("#{i}i",{{scale:{push[0]},x:0,y:0}},{{scale:{push[1]},x:{drift[0]},y:{drift[1]},duration:{r2(dur)},ease:"none"}},{r2(start)})')
    fade(i, start, dur, fin, fout)
    return i


def card(name, start, dur, x, y, w, h, rot=-12, z=20, tag=None, enter="right", pos="50% 30%", glow=False, out="back", filt=""):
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
    box(i, start, dur, "kicker", "", f'<span class="kn">CHAPTER {num}</span><span class="kt">{html.escape(title)}</span>')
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
    (0.0, "Gambhir *indirectly* challenged Virat Kohli."), (4.1, "BCCI *reportedly* told Kohli:"), (6.2, "say *nothing* about it."),
    (8.7, "And Virat replied…"), (10.0, "*136* runs off *96* balls!"), (14.1, "But the best part isn't the *136*…"),
    (18.7, "it's the *two celebrations*"), (21.3, "that got the cricket world *talking*."),
    (25.0, "It started in *New Zealand*."), (27.1, "Test series *drawn*,"), (29.3, "and at the press conference, Gambhir"),
    (31.5, "was defending *Shubman Gill's* captaincy."), (34.0, "Then he said:"),
    (35.6, "*“So-called great captains* have come here and lost series.”"), (39.1, "He took *no names*,"),
    (41.5, "but fans connected the dots *instantly*."), (45.2, "India's last Test series loss in NZ:"),
    (48.2, "*0-2*, under *Virat Kohli*."), (51.3, "Then reports said BCCI asked Kohli"), (55.6, "not to react *publicly*."),
    (59.0, "Think about it."), (60.2, "The world knows his *aggression*."), (62.4, "A statement that big,"),
    (65.5, "and he said *not one word*."), (67.5, "No interview. No statement."), (70.3, "He just reached *Vizag*"),
    (72.9, "and walked out in the *1st ODI* v Sri Lanka."), (76.4, "What came wasn't just a century."),
    (79.5, "Fifty in *41 balls*,"), (82.7, "and he pointed straight at his *bat*."), (86.8, "As if to say: the *answer* is here."),
    ("F", "True cricket fan? *Follow* now,"), ("F2", "the *real* moment is next."),
    (89.8, "Then came the *real* moment."), (91.9, "He reached his *century*,"), (94.1, "and the celebration got *fiercer*."),
    (97.1, "Helmet off. Pointing at the *bat*."), (99.9, "The familiar *angry Kohli*."), (102.8, "*136* runs. Just *96* balls."),
    (106.1, "*14* fours. *6* sixes."), (108.5, "His *87th* international century."), (111.8, "But understand one thing."),
    (114.3, "BCCI later *denied* the gag-order reports,"), (119.6, "and Kohli never confirmed the celebration"),
    (122.4, "was about *Gambhir*."), (124.9, "But look at the *timing*."), (126.4, "A statement. Then *silence*."),
    (128.2, "Then *this* on the field."), (130.0, "Maybe it was just his *usual* celebration."),
    (133.8, "But one thing is *certain*:"), (135.7, "Kohli didn't pick up a *microphone*."), (138.9, "He picked up his *bat*."),
    (140.1, "So tell me: just a *celebration*…"), (143.6, "or a *silent reply* to Gambhir?"),
]


def captions():
    caps = []
    for t, x in CAPS:
        if t == "F":
            caps.append((FOL[0], x))
        elif t == "F2":
            caps.append((round((FOL[0] + FOL[1]) / 2 + 0.2, 2), x))
        else:
            caps.append((R(t), x))
    for k, (t, txt) in enumerate(caps):
        nxt = caps[k + 1][0] if k + 1 < len(caps) else R(146.4)
        end = min(nxt, t + 4.0)
        i = nid("cp")
        ws = []
        for j, w in enumerate(txt.split()):
            hot = w.startswith("*") or w.rstrip(",.:?!”").endswith("*")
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

def build_scenes():
    """Times in R(...) are on the original ElevenLabs clock."""
    box("glowbg", 0, TOTAL, "glowbg", "", '<div id="gb1"></div><div id="gb2"></div>')
    anim(f'tl.to("#gb1",{{x:260,y:520,duration:{TOTAL / 2:.1f},yoyo:true,repeat:1,ease:"sine.inOut"}},0)')
    anim(f'tl.to("#gb2",{{x:-300,y:-420,duration:{TOTAL / 2:.1f},yoyo:true,repeat:1,ease:"sine.inOut"}},0)')
    S = lambda a, b: (R(a), r2(R(b) - R(a)))  # noqa: E731

    # ---------------- HOOK: the angry stare on frame 0, the jibe, the gag, the reply
    still("fifty_crowd", 0, R(8.7), dim=0.72, blur=9, push=(1.25, 1.05), fin=0.01)
    c = nid("hero")
    box(c, 0, R(8.6), "card glow", "left:120px;top:300px;width:840px;height:980px;z-index:20",
        f'<div class="cin"><img id="{c}i" src="{media("hundred_photo")}" style="object-position:50% 18%"></div><div class="ctag">VIRAT KOHLI</div>')
    anim(f'tl.fromTo("#{c}",{{rotationY:-14}},{{rotationY:-4,duration:{R(8.6)},ease:"sine.out"}},0)')
    anim(f'tl.fromTo("#{c}i",{{scale:1.28}},{{scale:1.02,duration:{R(8.6)},ease:"none"}},0)')
    anim(f'tl.to("#{c}i",{{filter:"grayscale(.85) brightness(.75)",duration:0.5}},{R(4.1)})')
    anim(f'tl.to("#{c}i",{{filter:"grayscale(0) brightness(1)",duration:0.3}},{R(8.7) - 0.3})')
    anim(f'tl.to("#{c}",{{scale:0.8,opacity:0,z:-400,filter:"blur(10px)",duration:0.3,ease:"power2.in"}},{R(8.6) - 0.3})')
    tag("“SO-CALLED GREAT CAPTAINS”", R(1.0), R(4.0) - R(1.0), 90, 1170, size=40, color="#fff")
    tag("GAMBHIR → KOHLI?", R(2.3), R(4.0) - R(2.3), 90, 1250, size=34)
    tag("REPORT: “SAY NOTHING”", R(4.4), R(8.5) - R(4.4), 90, 1170, color=RED, ink="#fff", size=40)
    mute(R(6.2), R(8.5) - R(6.2), x=780, y=250)
    flash(R(8.7))
    still("hundred_tv", R(8.7), R(14.1) - R(8.7), dim=0.35, push=(1.0, 1.18), drift=(0, -30), fin=0.05)
    counter(136, R(10.0), R(14.0) - R(10.0), 700, "RUNS", size=330, roll=1.6)
    tag("OFF 96 BALLS", R(11.1), R(14.0) - R(11.1), 365, 1110, size=48)
    events.append((R(12.2), "impact"))
    shake(R(12.2), 14)
    # not the 136, the TWO celebrations
    still("fifty_crowd", R(14.1), R(25.0) - R(14.1), dim=0.7, blur=8, push=(1.1, 1.25), drift=(0, 0))
    big("136", R(14.1), R(18.6) - R(14.1), 560, size=360, color=Y)
    x = nid("xx")
    box(x, R(16.5), R(18.6) - R(16.5), "bigx", "", '<div class="xa" style="top:740px"></div>')
    anim(f'tl.fromTo("#{x} .xa",{{scaleX:0,rotation:-12}},{{scaleX:1,rotation:-12,duration:0.3,ease:"power3.out"}},{R(16.6)})')
    events.append((R(16.6), "stamp"))
    card("fifty_tv_a", R(18.7), R(25.0) - R(18.7), 50, 330, 500, 640, rot=12, tag="#1 · FIFTY", enter="left", pos="50% 30%", out="cut")
    card("hundred_tv", R(19.6), R(25.0) - R(19.6), 520, 560, 520, 640, rot=-12, tag="#2 · HUNDRED", enter="right", pos="55% 30%", out="cut", z=24, glow=True)
    tag("CELEBRATION… OR REPLY?", R(21.3), R(25.0) - R(21.3), 200, 1290, size=44)

    # ---------------- CHAPTER 1 · THE REMARK
    flash(R(25.0))
    kicker(1, "THE REMARK", R(25.0), R(51.2) - R(25.0))
    still("s_nz2020", R(25.0), R(29.3) - R(25.0), dim=0.6, blur=4, push=(1.2, 1.05))
    big("NEW ZEALAND", R(25.4), R(29.2) - R(25.4), 520, size=150, color="#fff")
    big("0-0", R(27.1), R(29.2) - R(27.1), 700, size=330, color=Y)
    tag("TEST SERIES DRAWN", R(28.0), R(29.2) - R(28.0), 300, 1090, size=44)
    still("gambhir_still", R(29.3), R(45.2) - R(29.3), dim=0.75, blur=14, push=(1.1, 1.2), drift=(0, 0))
    vwin("drew", R(29.3), R(31.5) - R(29.3), 40, 420, 1000, 552, tag="GAMBHIR · PRESS CONFERENCE", rot=-8)
    card("gg_gill_test", R(31.5), R(34.0) - R(31.5), 140, 360, 800, 720, rot=10, tag="CAPTAIN · SHUBMAN GILL", enter="right", pos="50% 30%")
    vwin("captains", R(34.0), R(39.1) - R(34.0), 40, 330, 1000, 552, rot=-6, glow=True, mstart=0.0)
    quote(R(34.4), R(41.4) - R(34.4), (R(35.6), R(38.9)), y=960)
    stamp("NO NAMES", R(39.6), R(41.4) - R(39.6), 300, 580, rot=-10)
    card("kohli_portrait", R(41.5), R(45.2) - R(41.5), 260, 330, 560, 720, rot=-10, tag="FANS READ: KOHLI", enter="up", pos="50% 30%", glow=True)
    ln = nid("dl")
    box(ln, R(42.4), R(45.1) - R(42.4), "dots", "z-index:30", '<svg width="1080" height="1920"><path id="dlp" d="M200 1300 C 300 1150, 320 1120, 420 1060" '
        'stroke="#FEDE5C" stroke-width="8" stroke-dasharray="4 18" stroke-linecap="round" fill="none"/></svg>')
    anim(f'tl.fromTo("#{ln}",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.8}},{R(42.4)})')
    # 2020
    still("s_nz2020", R(45.2), R(51.3) - R(45.2), dim=0.45, push=(1.05, 1.2), drift=(0, -30))
    compare(R(46.0), R(51.3) - R(46.0), R(46.3), R(49.6))
    # BCCI reports
    still("ai_boardroom", R(51.3), R(59.0) - R(51.3), dim=0.62, blur=3, push=(1.15, 1.02))
    news(R(51.3), R(59.0) - R(51.3), "MEDIA REPORTS · DEC 2026", "BCCI asks Kohli not to react publicly to Gambhir’s remarks", "Reported, citing BCCI sources", y=420)
    card("kohli_walk", R(55.6), R(59.0) - R(55.6), 300, 980, 480, 380, rot=8, enter="up", pos="50% 25%")
    mute(R(56.9), R(59.0) - R(56.9), x=720, y=920, size=150)

    # ---------------- AGGRESSION, then nothing
    for k, (n, p) in enumerate([("wc_roar", "50% 30%"), ("wc_arms", "50% 30%"), ("k_kneel", "50% 30%"), ("wc_kneel", "50% 30%")]):
        t0 = R(59.0) + k * (R(62.4) - R(59.0)) / 4
        still(n, t0, (R(62.4) - R(59.0)) / 4 + 0.05, dim=0.35, push=(1.22, 1.05), fin=0.05, fout=0.05)
    events.append((R(60.2), "impact"))
    big("AGGRESSION", R(60.6), R(62.4) - R(60.6), 1180, size=150, color=Y)
    still("kohli_portrait", R(62.4), R(70.3) - R(62.4), dim=0.55, push=(1.0, 1.25), drift=(0, -20), grade="grayscale(1)")
    counter(0, R(65.5), R(67.4) - R(65.5), 560, "WORDS", size=420, roll=0.2, glow=False, color="#fff")
    xlist([("INTERVIEW", R(67.6)), ("PUBLIC STATEMENT", R(69.1))], R(67.5), R(70.3) - R(67.5), y=700)

    # ---------------- CHAPTER 2 · VIZAG
    flash(R(70.3))
    kicker(2, "VIZAG", R(70.3), R(89.8) - R(70.3))
    still("fifty_crowd", R(70.3), R(76.4) - R(70.3), dim=0.7, blur=8, push=(1.2, 1.05))
    vwin("handshake", R(70.3), R(72.9) - R(70.3), 190, 330, 700, 843, tag="VIZAG · PRACTICE", rot=-6)
    card("fifty_crowd", R(72.9), R(76.4) - R(72.9), 200, 320, 680, 1000, rot=10, tag="1st ODI · v SRI LANKA", enter="right", pos="50% 60%")
    big("NOT JUST", R(76.4), R(79.4) - R(76.4), 560, size=200, color="#fff")
    big("A CENTURY", R(76.9), R(79.4) - R(76.9), 780, size=200, color=Y)
    still("fifty_crowd", R(79.5), R(86.8) - R(79.5), dim=0.7, blur=8, push=(1.05, 1.2))
    counter(50, R(79.5), R(82.6) - R(79.5), 520, "RUNS", size=360, roll=1.0, sub="41 BALLS")
    card("fifty_tv_a", R(82.7), R(86.8) - R(82.7), 140, 290, 800, 1000, rot=-8, enter="up", pos="50% 35%", glow=True)
    ring(R(84.9), R(86.7) - R(84.9), 430, 300, 250, 780)
    tag("POINTS TO THE BAT", R(85.3), R(86.7) - R(85.3), 260, 1330, size=44)
    card("fifty_tv_b", R(86.8), FOL[0] - R(86.8), 140, 330, 800, 1000, rot=8, tag="REPLY #1", enter="right", pos="50% 40%")

    # ---------------- FOLLOW (pickup line)
    still("fifty_crowd", FOL[0] - 0.05, R(89.8) - FOL[0] + 0.1, dim=0.72, blur=6, push=(1.0, 1.15))
    follow_cta(FOL[0] + 0.05, R(89.8) - FOL[0] - 0.1)

    # ---------------- CHAPTER 3 · THE HUNDRED
    flash(R(89.8))
    kicker(3, "THE HUNDRED", R(89.8), R(111.8) - R(89.8))
    still("hundred_tv", R(89.8), R(91.9) - R(89.8), dim=0.75, blur=12, push=(1.3, 1.1))
    big("100", R(89.9), R(91.8) - R(89.9), 640, size=420, color=Y, outline=True)
    flash(R(91.9), "rgba(255,255,255,.9)")
    shake(R(91.95), 20)
    events.append((R(91.95), "impact"))
    still("hundred_tv", R(91.9), R(97.1) - R(91.9), dim=0.25, push=(1.05, 1.32), drift=(-40, -60), fin=0.05)
    tag("REPLY #2", R(92.3), R(97.0) - R(92.3), 80, 330, size=44)
    stamp("FIERCER", R(95.8), R(97.0) - R(95.8), 520, 1180, color=Y, rot=-8)
    still("hundred_photo", R(97.1), R(99.9) - R(97.1), dim=0.2, push=(1.0, 1.25), drift=(0, 60), fin=0.05)
    ring(R(98.1), R(99.8) - R(98.1), 700, 120, 300, 1200)
    tag("HELMET OFF", R(97.3), R(99.8) - R(97.3), 80, 330, color=RED, ink="#fff", size=40)
    card("wc_roar", R(99.9), R(102.8) - R(99.9), 40, 360, 500, 760, rot=12, tag="THEN", enter="left", pos="50% 30%", out="cut")
    card("hundred_photo", R(100.3), R(102.8) - R(100.3), 540, 420, 500, 760, rot=-12, tag="NOW", enter="right", pos="50% 20%", out="cut", glow=True, z=24)
    events.append((R(101.0), "impact"))
    # numbers
    still("fifty_crowd", R(102.8), R(111.8) - R(102.8), dim=0.75, blur=10, push=(1.2, 1.05))
    counter(136, R(102.8), R(106.1) - R(102.8), 420, "RUNS", size=300, roll=1.2)
    counter(96, R(104.5), R(106.1) - R(104.5), 860, "BALLS", size=200, roll=0.8, glow=False, color="#fff")
    counter(14, R(106.1), R(108.4) - R(106.1), 520, "FOURS", size=260, roll=0.6, x=80, w=440)
    counter(6, R(106.9), R(108.4) - R(106.9), 520, "SIXES", size=260, roll=0.4, x=560, w=440)
    card("shot_drive", R(106.1), R(108.4) - R(106.1), 140, 920, 800, 450, rot=-6, enter="up", pos="40% 40%")
    counter(87, R(108.5), R(111.8) - R(108.5), 520, "INTERNATIONAL HUNDREDS", size=420, roll=1.3)
    events.append((R(109.8), "impact"))

    # ---------------- CHAPTER 4 · THE OTHER SIDE
    flash(R(111.8), "rgba(200,210,255,.7)")
    kicker(4, "THE OTHER SIDE", R(111.8), R(130.0) - R(111.8))
    still("ai_press_room", R(111.8), R(124.9) - R(111.8), dim=0.66, blur=4, push=(1.1, 1.25), drift=(0, -20), grade="grayscale(.5)")
    n1 = news(R(112.2), R(119.5) - R(112.2), "MEDIA REPORTS · DEC 2026", "BCCI asks Kohli not to react publicly to Gambhir’s remarks", "Reported, citing BCCI sources", y=380)
    news(R(115.6), R(119.5) - R(115.6), "BCCI · LATER", "No instruction was given to Kohli, says BCCI", "Board denies the reports", y=760)
    stamp("DENIED", R(116.1), R(119.4) - R(116.1), 300, 520, rot=-14, size=120)
    card("kohli_portrait", R(119.6), R(124.9) - R(119.6), 240, 330, 600, 780, rot=-8, tag="KOHLI: NO COMMENT", enter="up", pos="50% 30%")
    tag("NEVER SAID IT WAS FOR GAMBHIR", R(122.4), R(124.8) - R(122.4), 110, 1230, size=36)
    timeline(R(124.9), R(130.0) - R(124.9), [(R(125.2), "THE REMARK", "“SO-CALLED GREAT CAPTAINS”", "New Zealand presser", False),
                                             (R(127.3), "THE SILENCE", "NO WORDS", "Reports: BCCI said stay quiet", True),
                                             (R(128.4), "THE BAT", "136 OFF 96", "Vizag · bat pointed twice", False)])

    # ---------------- MIC vs BAT
    still("fifty_crowd", R(130.0), R(133.8) - R(130.0), dim=0.6, blur=6, push=(1.0, 1.15))
    card("shot_pull", R(130.0), R(133.8) - R(130.0), 120, 400, 840, 620, rot=10, tag="USUAL CELEBRATION?", enter="right", pos="50% 30%")
    still("hundred_photo", R(133.8), R(135.7) - R(133.8), dim=0.7, blur=10, push=(1.3, 1.1))
    big("ONE THING IS CERTAIN", R(133.8), R(135.6) - R(133.8), 640, size=110, color="#fff")
    still("kohli_mic19", R(135.7), R(138.9) - R(135.7), dim=0.5, push=(1.2, 1.05), grade="grayscale(.9)")
    xx = nid("xx")
    box(xx, R(136.9), R(138.85) - R(136.9), "bigx", "", '<div class="xa" style="top:860px"></div><div class="xb" style="top:860px"></div>')
    anim(f'tl.fromTo("#{xx} .xa",{{scaleX:0,rotation:38}},{{scaleX:1,rotation:38,duration:0.25,ease:"power3.out"}},{R(137.4)})')
    anim(f'tl.fromTo("#{xx} .xb",{{scaleX:0,rotation:-38}},{{scaleX:1,rotation:-38,duration:0.25,ease:"power3.out"}},{R(137.6)})')
    events.extend([(R(137.4), "stamp"), (R(137.6), "stamp")])
    tag("MICROPHONE", R(136.0), R(138.85) - R(136.0), 360, 1230, color=RED, ink="#fff", size=46)
    flash(R(138.9))
    still("hundred_photo", R(138.9), R(140.1) - R(138.9), dim=0.15, push=(1.35, 1.1), drift=(-60, 80), fin=0.05)
    tag("THE BAT", R(139.3), R(140.05) - R(139.3), 380, 1230, size=56)
    shake(R(139.3), 16)
    events.append((R(139.3), "impact"))

    # ---------------- END: vote
    vote2(R(140.1), TOTAL - R(140.1), R(140.3), R(143.6))
    ec = nid("ec")
    box(ec, R(146.4), TOTAL - R(146.4), "endq", "", '<div class="eqq">COMMENT ONE WORD</div><div class="eqf">FOLLOW FOR MORE</div>')
    events.append((R(146.4), "ding"))
    anim(f'tl.fromTo("#{ec}",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{R(146.4)})')

    marks = [0, R(25.0), R(70.3), R(89.8), R(111.8), TOTAL]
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
    """Royalty-free score, all synthesised: tense Am pad + pulse for the hook and the changes, cold Dm drone for the
    ban (pulse drops out), near-silence on 'career ends there', a riser into the comeback where warm chords, arps and a
    driving pulse take over, and a soft outro under the vote. SFX only on transitions and reveals."""
    n = int(SR * TOTAL)
    vo = np.zeros(n, np.float32)
    v = load_vo()
    vo[: min(n, len(v))] = v[:n]
    seg = lambda x, a, b, fi=0.6, fo=0.8: section(x[: int(SR * (b - a))], a, TOTAL, fi, fo)[:n]  # noqa: E731
    T = {k: R(v) for k, v in dict(bcci=51.3, vizag=70.3, real=89.8, hund=91.9, other=111.8, timing=124.9, end=140.1).items()}
    tense = norm(reverb(pad(A_MINOR, T["real"] + 2, bar=2.0, cutoff=1300), 2.0, 0.35))
    m = seg(tense, 0, T["real"] + 0.5, 0.05, 0.8) * 0.55
    m += seg(norm(pulse(T["bcci"], 104, lambda t: min(1, 0.4 + t / 30))), 0.0, T["bcci"], 0.05, 1.2) * 0.55
    cold = norm(reverb(pad(D_MINOR, T["vizag"] - T["bcci"] + 2, bar=4.0, cutoff=700), 2.5, 0.45))
    m += seg(cold, T["bcci"], T["vizag"], 0.5, 1.0) * 0.55
    m += seg(norm(pulse(T["real"] - T["vizag"] + 1, 112, lambda t: min(1, 0.3 + t / 14))), T["vizag"], T["real"], 0.6, 0.3) * 0.55
    warm = norm(reverb(pad(WARM, T["other"] - T["hund"] + 2, bar=2.0, cutoff=1900), 2.0, 0.3))
    m += seg(warm, T["hund"], T["other"], 0.05, 1.2) * 0.55
    m += seg(norm(arps(WARM, T["other"] - T["hund"] + 1, bar=2.0, step=0.25, gain=0.2)), T["hund"], T["other"], 0.1, 0.8) * 0.45
    m += seg(norm(pulse(T["other"] - T["hund"] + 1, 122, lambda t: min(1, 0.7 + t / 10))), T["hund"], T["other"], 0.05, 0.8) * 0.65
    m += seg(cold, T["other"], T["timing"], 0.6, 0.8) * 0.5
    m += seg(norm(pulse(T["end"] - T["timing"] + 1, 112, lambda t: min(1, 0.3 + t / 10))), T["timing"], T["end"], 0.5, 0.4) * 0.55
    m += seg(norm(reverb(pad(A_MINOR, TOTAL - T["end"] + 2, bar=4.0, cutoff=900), 2.5, 0.4)), T["end"], TOTAL, 0.4, 2.0) * 0.5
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

    put("riser", T["hund"] - 2.0, 0.10)
    put("riser", R(25.0) - 1.6, 0.06)
    put("riser", T["end"] - 1.8, 0.07)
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
