#!/usr/bin/env python3
"""TheCricketLounge reel: Sunil Narine, "15 years, 55 seasons, never above 8" (1080x1920). Style Kit v2.

    python3 build_vo.py   ->  out/vo_reel.wav + out/beats.json
    python3 reel.py       ->  reel/index.html + out/reel_soundtrack.wav   (render: make_reel.sh)

Style Kit v2 (from plans/reference_review.md): one look (near-black, yellow accent, Inter + Anton), chapter kicker +
progress bar, ONE caption line (word-by-word, keyword in yellow), graphics carry numbers only, tilted 3D cards with
depth, glowing counters, a data chart as the shareable shot, a timeline that draws itself, light-leak flashes only at
chapter changes, film grain, a slow camera drift on every still. Facts and sources: script.md.
"""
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
L = {k: tuple(v) for k, v in B["lines"].items()}
TOTAL = round(B["vo_end"] + END_HOLD, 2)

_ANC = [(0, 0), (16.53, 16.53), (16.59, 17.16), (41.65, 42.22), (43.8, 44.42), (45.6, 45.78), (47.71, 47.74),
        (73.46, 73.49), (77.6, 77.63), (77.8, 78.3), (79.45, 79.12), (81.4, 80.45), (82.6, 81.6), (90, 89)]


def M(t):
    """v1 timeline -> current VO timeline (piecewise linear between word anchors)."""
    for (a0, b0), (a1, b1) in zip(_ANC, _ANC[1:]):
        if t <= a1:
            return round(b0 + (t - a0) * (b1 - b0) / (a1 - a0), 2)
    return t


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
    src = {"narine": os.path.join(A, "narine_2x.jpg"), "cut": os.path.join(A, "cut_narine.png"),
           "caribbean": os.path.join(ROOT, "kohli_leave", "assets", "ai", "ai_caribbean.jpg"),
           "trophy": os.path.join(ROOT, "kohli_leave", "assets", "ai", "ai_spotlight_trophy.jpg"),
           "storm": os.path.join(ROOT, "kohli_leave", "assets", "ai", "ai_storm.jpg"),
           "newsroom": os.path.join(ROOT, "kohli_leave", "assets", "ai", "ai_newspapers.jpg")}.get(name)
    lib = {"lights": "ai_ipl_night", "crowd": "ai_mcg_night", "pitch": "ai_cracked_pitch", "bat": "ai_bat_stumps",
           "stumps": "ai_stumps", "spin": "ai_dubai", "ground": "ai_empty_test"}
    if name in lib:
        src = os.path.join(ROOT, "kohli_leave", "assets", "ai", lib[name] + ".jpg")
    if name.startswith("u_"):
        src = os.path.join(A, "u", name[2:] + ".jpg")
    src = src or os.path.join(A, "ai", name + ".jpg")
    ext = os.path.splitext(src)[1]
    dst = os.path.join(MEDIA, name + ext)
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
    (0.10, "15 years. 55 *franchise* seasons."), (2.50, "And one thing never changed:"), (4.45, "Sunil Narine's *economy*."),
    (6.00, "Think about it."), (6.85, "Bowling rules got *tougher*,"), (8.45, "batters started to *rule*,"),
    (10.55, "bats got *heavier*,"), (11.55, "boundaries got *shorter*,"), (12.85, "the *Impact Player* arrived,"),
    (14.55, "and T20 scores crossed *250*."), (16.62, "But in 55 seasons,"), (18.75, "his economy never went above *8*."),
    (21.00, "Not even *once*."), (22.15, "Now go back to the start."), (23.25, "*2012*: an unknown West Indian spinner"),
    (25.95, "arrives in the IPL,"), (26.85, "wins *MVP* in his first season,"), (28.85, "and gets one name:"),
    (30.45, "the *mystery spinner*."), (31.55, "But wait. Here's the *twist*."), (33.85, "2014 Champions League: action *reported*."),
    (36.65, "The 2015 *World Cup* slips away."), (38.65, "April 2015: his off-break is *banned*."),
    (41.65, "The ball his whole career stood on"), (43.75, "is the ball that gets *banned*."),
    (45.65, "Anyone else's career ends *there*."), (47.78, "But Narine *didn't* stop."), (49.60, "What he did next…"),
    (51.00, "but before that,"), (52.15, "true cricket fan? *Follow* now."), (54.55, "Less *mystery*. More *control*."),
    (56.45, "He *rebuilt* his action and came back."), (58.65, "And what a comeback:"), (59.45, "2nd *MVP* in 2018,"),
    (61.55, "3rd in *2024*,"), (62.75, "the most in IPL history,"), (64.55, "and on 3 May 2026,"),
    (66.20, "the first overseas bowler to *200* IPL wickets."), (69.40, "T20 cricket changed completely,"),
    (71.10, "but his economy stayed *under 8*."), (73.50, "So next time the scorecard says"), (75.05, "*SP Narine*,"),
    (76.05, "know that *magic* happened there."), (77.80, "So tell me:"), (79.45, "T20's greatest spinner?"),
    (81.40, "*Narine* or *Rashid*?"),
]


def captions():
    caps = [(M(t), x) for t, x in CAPS]
    for k, (t, txt) in enumerate(caps):
        nxt = caps[k + 1][0] if k + 1 < len(caps) else TOTAL
        end = min(nxt, t + 3.2) if k + 1 < len(caps) else M(82.55)
        i = nid("cp")
        ws = []
        for j, w in enumerate(txt.split()):
            hot = w.startswith("*") or w.rstrip(",.:?").endswith("*")
            w2 = w.replace("*", "")
            ws.append(f'<span class="cw{" hot" if hot else ""}" id="{i}w{j}">{html.escape(w2)}</span>')
        box(i, t, end - t, "cap", "", " ".join(ws))
        for j in range(len(ws)):
            anim(f'tl.fromTo("#{i}w{j}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.22,ease:"power2.out"}},{r2(t + 0.07 * j)})')


# ----------------------------------------------------------------------------- the edit

def build_scenes():
    """All times are written on the v1 timeline and mapped with M() onto the current VO cut."""
    s = lambda k: L[k][0]  # noqa: E731
    box("glowbg", 0, TOTAL, "glowbg", "", '<div id="gb1"></div><div id="gb2"></div>')
    anim(f'tl.to("#gb1",{{x:260,y:520,duration:{TOTAL / 2:.1f},yoyo:true,repeat:1,ease:"sine.inOut"}},0)')
    anim(f'tl.to("#gb2",{{x:-300,y:-420,duration:{TOTAL / 2:.1f},yoyo:true,repeat:1,ease:"sine.inOut"}},0)')

    # ---------------- HOOK: action at frame 0, numbers roll, he is everywhere (leagues + cards), the 8.00 line
    still("u_stadium", 0, M(6.1), dim=0.7, blur=7, push=(1.2, 1.05), fin=0.01)
    c = nid("hero")
    box(c, 0, 2.5, "card glow", "left:90px;top:300px;width:900px;height:860px;z-index:20",
        f'<div class="cin"><img id="{c}i" src="{media("u_narine_kkr_bowl")}" style="object-position:82% 40%"></div><div class="ctag">SUNIL NARINE</div>')
    anim(f'tl.fromTo("#{c}",{{rotationY:-14}},{{rotationY:-5,duration:2.5,ease:"sine.out"}},0)')
    anim(f'tl.fromTo("#{c}i",{{scale:1.25}},{{scale:1.05,duration:2.5,ease:"none"}},0)')
    anim(f'tl.to("#{c}",{{scale:0.8,opacity:0,z:-400,filter:"blur(10px)",duration:0.3,ease:"power2.in"}},2.2)')
    counter(15, 0.10, 2.3, 1180, "YEARS", size=150, roll=0.6, x=80, w=300)
    counter(55, 1.15, 1.25, 1180, "SEASONS", size=150, roll=0.9, x=390, w=300)
    counter(11, 1.85, 0.55, 1180, "LEAGUES", size=150, roll=0.4, x=700, w=300)
    card("u_narine_surrey", 2.4, 2.1, 60, 300, 560, 760, rot=12, tag="ENGLAND", enter="left", pos="50% 25%", out="cut")
    card("u_narine_wi", 2.65, 1.85, 400, 640, 640, 460, rot=-12, tag="WEST INDIES", enter="right", pos="60% 30%", out="cut", z=24)
    events.append((2.5, "pops"))
    card("u_wkts_shot", 4.4, 1.6, 110, 360, 860, 800, rot=-8, enter="up", pos="55% 30%", glow=True)
    ln = nid("ln")
    box(ln, 4.4, 1.6, "sliceline", "top:1250px", '<div class="sl"></div><div class="slab anton">ECONOMY · 8.00</div>')
    anim(f'tl.fromTo("#{ln} .sl",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.inOut"}},4.45)')
    anim(f'tl.fromTo("#{ln} .slab",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4}},4.9)')
    anim(f'tl.to("#{ln}",{{opacity:0,duration:0.25}},5.75)')
    events.append((5.45, "impact"))

    # ---------------- CHANGES: T20 changed around him
    still("u_crowd", 5.9, M(16.6) - 5.9, dim=0.72, blur=10, push=(1.1, 1.25), drift=(0, 0))
    card("pitch", 5.95, 2.65, 150, 380, 780, 900, rot=-14, tag="BOWLING RULES TIGHTER", enter="right")
    card("u_batter_srh", 8.45, 2.25, 150, 380, 780, 900, rot=12, tag="BATTERS IN CHARGE", enter="left", pos="50% 30%")
    card("u_dhoni_slog", 10.55, 1.15, 150, 380, 780, 900, rot=-12, tag="HEAVIER BATS", enter="right", pos="55% 25%", out="cut")
    gr = nid("gr")
    box(gr, 11.55, 1.4, "ground", "z-index:28",
        '<svg viewBox="0 0 800 900" width="800" height="900"><ellipse cx="400" cy="450" rx="370" ry="420" fill="#1f5a2c" stroke="#2f7a3e" stroke-width="6"/>'
        '<ellipse id="grb" cx="400" cy="450" rx="350" ry="400" fill="none" stroke="#fff" stroke-width="10" stroke-dasharray="26 14"/>'
        '<rect x="385" y="380" width="30" height="140" fill="#c9a66b"/></svg><div class="gtag">SHORTER BOUNDARIES</div>')
    anim(f'tl.fromTo("#{gr}",{{scale:0.7,opacity:0,rotationX:50}},{{scale:1,opacity:1,rotationX:35,duration:0.5,ease:"expo.out"}},11.55)')
    anim(f'tl.fromTo("#grb",{{attr:{{rx:350,ry:400}}}},{{attr:{{rx:255,ry:300}},duration:0.8,ease:"power3.inOut"}},11.85)')
    anim(f'tl.to("#{gr}",{{opacity:0,duration:0.2}},12.75)')
    events.append((11.55, "whoosh"))
    ip = nid("ip")
    box(ip, 12.85, 1.8, "subboard", "z-index:30",
        '<div class="sbin anton">IN</div><div class="sbarrow">⇅</div><div class="sbout anton">OUT</div><div class="sbt">IMPACT PLAYER · SINCE 2023</div>')
    anim(f'tl.fromTo("#{ip}",{{rotationY:90,opacity:0}},{{rotationY:0,opacity:1,duration:0.6,ease:"back.out(1.5)"}},12.85)')
    anim(f'tl.fromTo("#{ip} .sbarrow",{{rotation:0}},{{rotation:180,duration:0.8,ease:"power2.inOut"}},13.4)')
    anim(f'tl.to("#{ip}",{{opacity:0,duration:0.25}},14.4)')
    events.append((12.85, "whoosh"))
    card("u_score287", 14.55, M(16.6) - 14.55, 70, 400, 940, 560, rot=-8, tag="SRH v RCB · IPL 2024", enter="up", pos="45% 60%", glow=True)
    counter(250, 15.7, M(16.6) - 15.7, 1040, "RUNS", size=200, roll=0.7, frm=200, suffix="+")
    events.append((15.9, "impact"))

    # ---------------- NEVER: the shareable shot
    econ_chart(M(16.6), M(22.15) - M(16.6), line_at=M(18.7), glow_at=M(20.15), zero_at=M(21.0))

    # ---------------- CHAPTER 1 · THE MYSTERY
    flash(s("start"))
    kicker(1, "THE MYSTERY", s("start"), s("twist") - s("start"))
    still("caribbean", s("start"), 2.4, dim=0.5, push=(1.25, 1.08), drift=(-60, 0))
    big("2012", M(23.25), 1.6, 520, size=330, color=Y, outline=True)
    card("u_narine_wi", M(24.35), 2.55, 90, 380, 900, 720, rot=14, tag="WEST INDIES · SPINNER", enter="right", pos="60% 30%")
    still("u_champs2012", M(26.85), 2.0, dim=0.55, blur=8, push=(1.2, 1.1))
    card("u_champs2012", M(26.85), 2.0, 60, 420, 960, 560, rot=-10, tag="KKR · IPL 2012", enter="up", pos="50% 40%")
    md = nid("mvp1")
    box(md, M(27.2), 1.65, "mvpbadge", "", '<div class="mring"><div class="mv anton">MVP</div><div class="my">IPL 2012</div></div>')
    anim(f'tl.fromTo("#{md}",{{scale:0,rotation:-30}},{{scale:0.8,rotation:-8,duration:0.6,ease:"back.out(2)"}},{M(27.2)})')
    anim(f'tl.to("#{md}",{{opacity:0,duration:0.25}},{M(28.6)})')
    events.append((M(27.2), "impact"))
    still("stumps", M(28.75), 2.9, dim=0.35, push=(1.0, 1.22), drift=(0, 30), fin=0.3)
    qm = nid("qm")
    box(qm, M(29.3), 2.2, "qmark anton", "", "?")
    anim(f'tl.fromTo("#{qm}",{{scale:0.4,opacity:0,rotation:-25}},{{scale:1,opacity:0.9,rotation:8,duration:0.7,ease:"back.out(2)"}},{M(29.3)})')
    anim(f'tl.to("#{qm}",{{rotation:-6,duration:1.2,ease:"sine.inOut"}},{M(30.0)})')
    anim(f'tl.to("#{qm}",{{opacity:0,duration:0.25}},{M(31.25)})')

    # ---------------- CHAPTER 2 · THE BAN (cold grade, red accents)
    flash(s("twist"), "rgba(229,72,77,.8)")
    kicker(2, "THE BAN", s("twist"), s("comeback") - s("twist") - 4.9)
    tw = card("u_narine_serious", s("twist"), 2.4, 60, 420, 960, 700, rot=-6, enter="up", pos="50% 30%")
    anim(f'tl.fromTo("#{tw}i",{{filter:"grayscale(0)"}},{{filter:"grayscale(1) contrast(1.15)",duration:1.0}},{M(32.0)})')
    anim(f'tl.to("#{tw} .cin",{{boxShadow:"0 70px 140px rgba(0,0,0,.7),0 0 0 3px rgba(229,72,77,.9),0 0 90px rgba(229,72,77,.4)",duration:0.8}},{M(32.0)})')
    still("storm", M(31.5), M(41.7) - M(31.5), dim=0.68, blur=3, push=(1.08, 1.22), drift=(0, -30), grade="grayscale(.6)")
    timeline(M(33.6), M(41.65) - M(33.6), [(M(33.85), "2014", "CHAMPIONS LEAGUE", "Action reported", False),
                                           (M(36.65), "2015", "WORLD CUP", "Misses the tournament", False),
                                           (M(38.65), "APR 2015", "BCCI", "Off-break banned", True)])
    events.append((M(40.8), "stamp"))
    shake(M(40.8), 16)
    news(M(41.65), M(43.75) - M(41.65), "ESPNcricinfo · April 2015", "BCCI bans Narine from bowling off-breaks", "Headline, verbatim")
    g2 = still("stumps", M(43.75), M(47.75) - M(43.75), dim=0.45, push=(1.05, 1.3), drift=(0, -20), grade="grayscale(1)", fin=0.2)
    x = nid("xx")
    box(x, M(43.85), M(47.7) - M(43.85), "bigx", "", '<div class="xa"></div><div class="xb"></div>')
    anim(f'tl.fromTo("#{x} .xa",{{scaleX:0,rotation:38}},{{scaleX:1,rotation:38,duration:0.25,ease:"power3.out"}},{M(44.6)})')
    anim(f'tl.fromTo("#{x} .xb",{{scaleX:0,rotation:-38}},{{scaleX:1,rotation:-38,duration:0.25,ease:"power3.out"}},{M(44.8)})')
    anim(f'tl.to("#{x}",{{opacity:0,duration:0.3}},{M(47.4)})')
    tag("OFF-BREAK", M(44.0), M(47.6) - M(44.0), 360, 520, color=RED, ink="#fff", size=46)
    events.extend([(M(44.6), "stamp"), (M(44.8), "stamp")])
    anim(f'tl.to("#{g2}",{{filter:"brightness(.35)",duration:1.6}},{M(45.7)})')
    # NOT-DO: colour snaps back, Narine bowling again
    flash(s("notdo"))
    card("u_narine_surrey", s("notdo"), s("follow") - s("notdo") + 0.1, 170, 340, 740, 980, rot=10, enter="up", pos="50% 20%", glow=True)
    shake(s("notdo") + 0.05, 12)

    # ---------------- FOLLOW
    still("u_stadium", s("follow") - 0.05, s("comeback") - s("follow") + 0.15, dim=0.72, blur=6, push=(1.0, 1.15))
    follow_cta(s("follow") + 0.1, s("comeback") - s("follow") - 0.15)

    # ---------------- CHAPTER 3 · THE COMEBACK
    flash(s("comeback"))
    kicker(3, "THE COMEBACK", s("comeback"), s("still") - s("comeback"))
    still("u_crowd", s("comeback"), M(58.65) - s("comeback"), dim=0.6, blur=3, push=(1.3, 1.05), drift=(0, -20))
    meters(s("comeback"), M(56.45) - s("comeback") + 0.1, M(55.05), M(55.75))
    card("u_narine_kkr_bowl", M(56.45), M(58.6) - M(56.45), 60, 400, 960, 720, rot=-12, tag="ACTION REBUILT", enter="left", pos="82% 40%")
    still("u_champs2024", M(58.6), M(64.5) - M(58.6), dim=0.66, blur=6, push=(1.2, 1.0))
    card("u_mvp2024_trophy", M(58.6), M(61.5) - M(58.6), 150, 300, 780, 660, rot=10, tag="MVP · 2024", enter="right", pos="50% 30%", glow=True, out="cut")
    card("u_champs2024", M(61.5), M(64.5) - M(61.5), 60, 300, 960, 640, rot=-8, tag="KKR · CHAMPIONS 2024", enter="up", pos="50% 50%", glow=True)
    md = medals(M(58.65), M(64.5) - M(58.65), [M(58.9), M(59.5), M(61.6)])
    anim(f'tl.set("#{md}",{{top:1000,scale:0.78}},{M(58.65)})')
    tag("MOST MVPs IN IPL HISTORY", M(62.75), M(64.5) - M(62.75), 250, 1250, size=40)
    still("u_wkts_shot", M(64.5), s("still") - M(64.5), dim=0.7, blur=8, push=(1.2, 1.05))
    card("u_wkts_shot", M(64.5), s("still") - M(64.5), 110, 290, 860, 540, rot=-8, enter="up", pos="55% 30%", glow=True)
    counter(200, M(65.9), s("still") - M(65.9), 930, "IPL WICKETS", size=300, roll=1.2, sub="3 MAY 2026")
    tag("FIRST OVERSEAS BOWLER", M(67.35), s("still") - M(67.35), 290, 850, size=40)
    events.append((M(67.1), "impact"))
    shake(M(67.1), 10)

    # ---------------- STILL: everything changed, he didn't
    for k, n in enumerate(["u_batter_srh", "u_dhoni_slog", "u_score287", "u_stadium"]):
        still(n, s("still") + 0.42 * k, 0.5, dim=0.45, blur=2 if n == "u_stadium" else 0, push=(1.2, 1.0), fin=0.05, fout=0.05)
    events.append((s("still"), "whoosh"))
    econ_chart(M(71.05), s("end") - M(71.05), line_at=M(71.3), glow_at=M(72.45), zero_at=None, y0=430, compact=True)
    tag("STILL UNDER 8", M(72.5), s("end") - M(72.5), 330, 1270, size=54)

    # ---------------- END: the name on the scorecard, then the vote
    flash(s("end"))
    still("u_stadium", s("end"), M(77.85) - s("end"), dim=0.72, blur=6)
    scorecard(s("end"), M(77.75) - s("end"), M(75.05))
    sp = nid("sp")
    box(sp, M(76.05), 1.6, "sparks", "", "".join(f'<i style="left:{random.Random(k).randint(160, 900)}px;top:{random.Random(k + 50).randint(520, 860)}px"></i>' for k in range(14)))
    anim(f'tl.fromTo("#{sp} i",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.3,stagger:0.05,ease:"back.out(3)"}},{M(76.9)})')
    anim(f'tl.to("#{sp}",{{opacity:0,duration:0.3}},{M(77.4)})')
    events.append((M(77.0), "ding"))
    vote(M(77.75), TOTAL - M(77.75), M(77.9), M(81.4))
    ec = nid("ec")
    box(ec, M(82.6), TOTAL - M(82.6), "endq", "", '<div class="eqq">COMMENT ONE NAME</div><div class="eqf">FOLLOW FOR MORE</div>')
    events.append((M(82.6), "ding"))
    anim(f'tl.fromTo("#{ec}",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{M(82.6)})')

    marks = [0, s("start"), s("twist"), s("comeback"), s("end"), TOTAL]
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
    s = lambda k: L[k][0]  # noqa: E731
    seg = lambda x, a, b, fi=0.6, fo=0.8: section(x[: int(SR * (b - a))], a, TOTAL, fi, fo)[:n]  # noqa: E731
    tense = norm(reverb(pad(A_MINOR, 32, bar=2.0, cutoff=1300), 2.0, 0.35))
    m = seg(tense, 0, s("twist") + 0.2, 0.05, 0.6) * 0.6
    m += seg(norm(pulse(s("twist") - 0.2, 112, lambda t: min(1, 0.35 + t / 18))), 0.0, s("twist") - 0.2, 0.05, 0.4) * 0.55
    cold = norm(reverb(pad(D_MINOR, 20, bar=4.0, cutoff=700), 2.5, 0.45))
    m += seg(cold, s("twist"), s("notdo") - 0.4, 0.3, 1.5) * 0.55
    m += seg(norm(pulse(10, 70, lambda t: 0.2, hats=False)), s("twist") + 1.0, s("ball"), 0.6, 0.6) * 0.35
    warm = norm(reverb(pad(WARM, 40, bar=2.0, cutoff=1800), 2.0, 0.3))
    m += seg(warm, s("notdo"), s("end") + 1.0, 0.2, 1.2) * 0.5
    m += seg(norm(arps(WARM, 20, bar=2.0, step=0.25, gain=0.2)), s("comeback"), s("still"), 0.4, 0.6) * 0.45
    m += seg(norm(pulse(22, 118, lambda t: min(1, 0.5 + t / 8))), s("comeback"), s("end"), 0.2, 0.6) * 0.6
    m += seg(norm(reverb(pad(A_MINOR, 14, bar=4.0, cutoff=900), 2.5, 0.4)), s("end"), TOTAL, 0.5, 2.0) * 0.45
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

    put("riser", s("comeback") - 2.0, 0.09)
    put("riser", M(59.45) - 2.0, 0.08)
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
