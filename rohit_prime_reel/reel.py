#!/usr/bin/env python3
"""Rohit reel "Prime at 39?" (rohit_prime_reel): 9:16 HyperFrames composition, editorial data style.

    python3 reel.py  ->  hf/index.html (+ hf/media/) and out/events.json (SFX cues for soundtrack.py)

Look (adapted from a reference reel, re-skinned to theCricketLounge): charcoal paper, one yellow accent, a thin
frame line and a small header. The sentence being said is typed word by word at the top; the key word lands big in
a tall condensed face (Anton) or an elegant script (Pinyon Script). Pictures are cut-outs that rise out of yellow
shapes (arch, circle, rounded square, slant) or tilted white-bordered photos that slide in and stack; full-screen
yellow wipes carry the turns; numbers are shown as growing bars, popping dots and stat blocks.
Everything is timed off out/timeline.json (build_vo.py + align.py), so a new voice take re-times the whole edit.
"""
import html
import json
import os
import re
import shutil

from PIL import Image

from scenes import SCENES, SCORES, TITLES

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "hf")
MEDIA = os.path.join(OUT, "media")
W, H, FPS = 1080, 1920, 30
Y, INK, PAPER = "#FEDE5C", "#141518", "#f3f1ea"
TL = json.load(open(os.path.join(HERE, "out", "timeline.json")))
LINES = TL["lines"]
LINE = {ln["id"]: ln for ln in LINES}
END_HOLD = 2.2
TOTAL = round(TL["duration"] + END_HOLD, 2)
VIS_BOT = 1700  # bottom of the picture area (follow line below it)
TITLE_TOP = 318

os.makedirs(MEDIA, exist_ok=True)
els, js, events = [], [], []
_n, _z = [0], [10]


def nid(p):
    _n[0] += 1
    return f"{p}{_n[0]}"


def z(k=1):
    _z[0] += k
    return _z[0]


def ca(start, dur):
    return f'data-start="{round(start, 3)}" data-duration="{round(max(dur, 0.05), 3)}"'


def add(h):
    els.append(h)


def anim(a):
    js.append(a)


def cue(t, kind, gain=1.0):
    events.append((round(t, 3), kind, gain))


def media(src):
    name = os.path.relpath(src, HERE).replace("/", "_")
    dst = os.path.join(MEDIA, name)
    if not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst):
        shutil.copy(src, dst)
    return "media/" + name


norm = lambda w: re.sub(r"[^a-z0-9+]", "", w.lower())


def t_at(a):
    """Anchor -> seconds: "line" (its start) or ("line", "word") (when that word is said)."""
    if isinstance(a, tuple):
        ln = LINE[a[0]]
        want = norm(a[1])
        for w, s, _ in ln["words"]:
            if norm(w).startswith(want):
                return s
        raise KeyError(a)
    return 0.0 if a == LINES[0]["id"] else LINE[a]["start"] - 0.06


def fmt(t):
    return round(t, 3)


# ----------------------------------------------------------------------------- scene timing

SC = []  # (start, end, elements)
for k, (a, items) in enumerate(SCENES):
    s = t_at(a)
    e = t_at(SCENES[k + 1][0]) if k + 1 < len(SCENES) else TOTAL
    SC.append((s, e, items))
WIPES = [(s, e) for s, e, items in SC if any(i["k"] == "wipe" for i in items)]


def in_wipe(t):
    return any(s - 0.01 <= t < e for s, e in WIPES)


# ----------------------------------------------------------------------------- picture elements

def credit(text, x, y, w, start, end, align="center", dark=False):
    i = nid("cr")
    col = "rgba(20,21,24,.6)" if dark else "rgba(255,255,255,.55)"
    add(f'<div id="{i}" class="clip credit" {ca(start, end - start)} style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;'
        f'text-align:{align};color:{col};z-index:{z()}">{html.escape(text)}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.4}},{fmt(start + 0.45)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.2}},{fmt(end - 0.25)})')


def cut_size(name, h):
    with Image.open(os.path.join(HERE, "assets", "cut", f"cut_{name}.png")) as im:
        iw, ih = im.size
    return iw * h / ih, h


def shape(kind, start, end, cx, w, h, bottom, cy=None):
    """A yellow shape that grows in and shrinks away. Returns its box (left, top, w, h)."""
    i = nid("sh")
    if kind == "circle":
        top = cy - w / 2
        style = f"left:{cx - w / 2:.0f}px;top:{top:.0f}px;width:{w}px;height:{w}px;border-radius:50%"
        h = w
        a0, a1 = "{scale:0,rotation:-20}", "{scale:1,rotation:0,duration:0.7,ease:\"expo.out\"}"
        out = "{scale:0,duration:0.38,ease:\"power3.in\"}"
        org = "50% 50%"
    else:
        top = bottom - h
        rad = {"arch": f"{w / 2:.0f}px {w / 2:.0f}px 0 0", "rsq": "90px", "slant": "0"}[kind]
        clip = ";clip-path:polygon(22% 0,100% 0,78% 100%,0 100%)" if kind == "slant" else ""
        style = f"left:{cx - w / 2:.0f}px;top:{top:.0f}px;width:{w}px;height:{h}px;border-radius:{rad}{clip}"
        a0, a1 = "{scaleY:0}", "{scaleY:1,duration:0.65,ease:\"expo.out\"}"
        out = "{scaleY:0,duration:0.38,ease:\"power3.in\"}"
        org = "50% 100%"
    add(f'<div id="{i}" class="clip shape" {ca(start, end - start)} style="{style};transform-origin:{org};z-index:{z()}"></div>')
    anim(f'tl.fromTo("#{i}",{a0},{a1},{fmt(start)})')
    anim(f'tl.to("#{i}",{out},{fmt(end - 0.36)})')
    cue(start, "soft", 0.45)
    return cx - w / 2, top, w, h


def cutout(name, start, end, cx, h, bottom, bw=False, clip_bottom=True):
    h = min(h, bottom + 30 - 790)
    cw, ch = cut_size(name, h)
    i = nid("ct")
    flt = "grayscale(1) contrast(1.1)" if bw else "none"
    # wrapper clips the picture at the shape's bottom edge (feet never dangle into the follow line)
    wrap = f'clip-path:inset(-200px -200px {H - bottom:.0f}px -200px)' if clip_bottom else ""
    add(f'<div id="{i}w" class="clip" {ca(start, end - start)} style="position:absolute;inset:0;{wrap};z-index:{z()}">'
        f'<img id="{i}" src="{media(os.path.join(HERE, "assets", "cut", f"cut_{name}.png"))}" class="cut" '
        f'style="left:{cx - cw / 2:.0f}px;top:{bottom - ch + 30:.0f}px;width:{cw:.0f}px;height:{ch:.0f}px;filter:{flt} drop-shadow(0 24px 40px rgba(0,0,0,.45))"></div>')
    anim(f'tl.fromTo("#{i}",{{y:300,opacity:0}},{{y:0,opacity:1,duration:0.8,ease:"power3.out"}},{fmt(start + 0.12)})')
    anim(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.05,duration:{fmt(end - start)},ease:"sine.inOut",transformOrigin:"50% 100%"}},{fmt(start)})')
    anim(f'tl.to("#{i}",{{y:260,opacity:0,duration:0.34,ease:"power2.in"}},{fmt(end - 0.38)})')
    return cw, ch


def polaroid(o, start, end, k):
    src = o["src"]
    w = o.get("w", 720)
    if src.startswith("clip:"):
        name = src[5:]
        path = os.path.join(HERE, "assets", "clips", name + ".mp4")
        with Image.open(os.path.join(HERE, "assets", "clips", name + "_f.png")) as im:
            iw, ih = im.size
    else:
        path = os.path.join(HERE, "assets", "ph", ("" if src.startswith("gill") else "rohit_") + src + ".png")
        with Image.open(path) as im:
            iw, ih = im.size
    pw = w - 32
    ph = min(pw * ih / iw, 760)
    hgt = ph + 32
    cx = W / 2 + o.get("dx", 0)
    cy = 1235 + o.get("dy", 0)
    rot = o.get("rot", 0)
    i = nid("pl")
    flt = "grayscale(1) contrast(1.12) brightness(.95)" if o.get("bw") else "none"
    if src.startswith("clip:"):
        inner = (f'<video class="clip" src="{media(path)}" muted playsinline {ca(start, end - start)} data-media-start="0" '
                 f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>')
    else:
        inner = f'<img src="{media(path)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 30%">'
    add(f'<div id="{i}" class="clip pola" {ca(start, end - start)} style="left:{cx - w / 2:.0f}px;top:{cy - hgt / 2:.0f}px;width:{w:.0f}px;height:{hgt:.0f}px;z-index:{z()}">'
        f'<div class="pin" style="width:{pw:.0f}px;height:{ph:.0f}px"><div id="{i}m" style="position:absolute;inset:0;filter:{flt}">{inner}</div></div></div>')
    side = 1 if k % 2 == 0 else -1
    anim(f'tl.fromTo("#{i}",{{x:{side * 900},y:120,rotation:{rot + side * 16}}},{{x:0,y:0,rotation:{rot},duration:0.75,ease:"back.out(1.25)"}},{fmt(start)})')
    anim(f'tl.fromTo("#{i}m",{{scale:1.0}},{{scale:1.09,duration:{fmt(end - start)},ease:"sine.inOut"}},{fmt(start)})')
    anim(f'tl.to("#{i}",{{y:1300,rotation:{rot - side * 12},duration:0.45,ease:"power2.in"}},{fmt(end - 0.4)})')
    cue(start, "whoosh", 0.4)
    return i, (cx, cy, w, hgt, rot)


def wave(start, end):
    i = nid("wv")
    add(f'<div id="{i}" class="clip wave" {ca(start, end - start)} style="z-index:{z()}"></div>')
    anim(f'tl.fromTo("#{i}",{{y:620}},{{y:0,duration:0.7,ease:"expo.out"}},{fmt(start)})')
    anim(f'tl.to("#{i}",{{y:620,duration:0.4,ease:"power3.in"}},{fmt(end - 0.38)})')
    anim(f'tl.to(".fol",{{color:"{INK}",duration:0.3}},{fmt(start + 0.2)})')
    anim(f'tl.to(".fol",{{color:"#fff",duration:0.3}},{fmt(end - 0.3)})')


def wipe(start, end, mark):
    i = nid("wp")
    add(f'<div id="{i}" class="clip wipe" {ca(start, end - start + 0.5)} style="z-index:{z(5)}">'
        f'<div id="{i}t" class="mark">{html.escape(mark)}</div></div>')
    anim(f'tl.fromTo("#{i}",{{clipPath:"inset(100% 0% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.55,ease:"expo.inOut"}},{fmt(start - 0.1)})')
    anim(f'tl.fromTo("#{i}t",{{x:140,opacity:0}},{{x:-60,opacity:1,duration:{fmt(end - start)},ease:"power1.out"}},{fmt(start + 0.1)})')
    anim(f'tl.to("#{i}",{{clipPath:"inset(0% 0% 100% 0%)",duration:0.5,ease:"expo.inOut"}},{fmt(end - 0.1)})')
    cue(start - 0.1, "whoosh", 0.65)
    # header, frame, follow line and logo turn dark while the page is yellow
    anim(f'tl.to(".ink",{{color:"{INK}",borderColor:"rgba(20,21,24,.35)",duration:0.3}},{fmt(start + 0.05)})')
    anim(f'tl.to(".ink",{{color:"#fff",borderColor:"rgba(254,222,92,.3)",duration:0.3}},{fmt(end + 0.05)})')
    anim(f'tl.to("#brand",{{opacity:0,duration:0.2}},{fmt(start)})')
    anim(f'tl.to("#brand",{{opacity:1,duration:0.3}},{fmt(end + 0.1)})')


def logo_card(start, end):
    i = nid("lg")
    add(f'<div id="{i}" class="clip logoc" {ca(start, end - start)} style="z-index:{z(10)}"><img src="media/logo.png"></div>')
    anim(f'tl.fromTo("#{i}",{{y:80,opacity:0,scale:.9}},{{y:0,opacity:1,scale:1,duration:0.6,ease:"back.out(1.4)"}},{fmt(t_at(("c1", "follow")))})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{fmt(end - 0.3)})')


def scores(o, start, end):
    t0 = t_at(o["at"])
    thi = t_at(o["hi"])
    cw, chh, gap = 430, 300, 36
    x0 = (W - 2 * cw - gap) / 2
    y0 = 1010
    for k, (runs, venue, when) in enumerate(SCORES):
        i = nid("sc")
        x = x0 + (k % 2) * (cw + gap)
        y = y0 + (k // 2) * (chh + gap)
        add(f'<div id="{i}" class="clip scard" {ca(start, end - start)} style="left:{x:.0f}px;top:{y:.0f}px;width:{cw}px;height:{chh}px;z-index:{z()}">'
            f'<div class="sr">{runs}</div><div class="sv">{venue}</div><div class="sw">{when}</div></div>')
        anim(f'tl.fromTo("#{i}",{{y:200,opacity:0,rotation:{(-1) ** k * 6}}},{{y:0,opacity:1,rotation:{(-1) ** k * 1.5},duration:0.6,ease:"back.out(1.5)"}},{fmt(t0 + k * 0.16)})')
        cue(t0 + k * 0.16, "click", 0.5)
        if k >= 2:
            anim(f'tl.to("#{i}",{{scale:1.07,backgroundColor:"{Y}",duration:0.45,ease:"power2.out"}},{fmt(thi)})')
        else:
            anim(f'tl.to("#{i}",{{opacity:.28,scale:.94,duration:0.45}},{fmt(thi)})')
        anim(f'tl.to("#{i}",{{y:900,rotation:{(-1) ** k * 10},duration:0.45,ease:"power2.in"}},{fmt(end - 0.42 + k * 0.03)})')
    credit("2026 ODI HUNDREDS", x0, y0 + 2 * chh + gap + 22, 2 * cw + gap, start, end)


def versus(start, end):
    for k, (yr, sub) in enumerate([("2019", "the prime"), ("2026", "this run")]):
        i = nid("vs")
        x = 96 + k * 508
        add(f'<div id="{i}" class="clip vcard{" vhi" if k else ""}" {ca(start, end - start)} style="left:{x}px;top:960px;z-index:{z()}">'
            f'<div class="vy">{yr}</div><div class="vsub">{sub}</div></div>')
        anim(f'tl.fromTo("#{i}",{{x:{-700 if k == 0 else 700},rotation:{-14 if k == 0 else 14}}},{{x:0,rotation:{-3 if k == 0 else 3},duration:0.7,ease:"back.out(1.3)"}},{fmt(start + 0.1 + 0.18 * k)})')
        anim(f'tl.to("#{i}",{{y:1000,duration:0.42,ease:"power2.in"}},{fmt(end - 0.4)})')
        cue(start + 0.1 + 0.18 * k, "whoosh", 0.35)
    i = nid("vv")
    add(f'<div id="{i}" class="clip vvs" {ca(start, end - start)} style="z-index:{z(5)}">vs</div>')
    anim(f'tl.fromTo("#{i}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.5,ease:"back.out(2)"}},{fmt(start + 0.5)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.2}},{fmt(end - 0.35)})')


def bars(o, start, end):
    rows = o["rows"]
    top = 880
    rh = 118 if len(rows) > 3 else 170
    i = nid("bc")
    add(f'<div id="{i}" class="clip clab" {ca(start, end - start)} style="top:{top - 70}px;z-index:{z()}">{html.escape(o["title"])}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,letterSpacing:"0.5em"}},{{opacity:1,letterSpacing:"0.3em",duration:0.6}},{fmt(start + 0.1)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{fmt(end - 0.35)})')
    full = 560
    for k, (lab, v, txt, a) in enumerate(rows):
        t = max(start + 0.2, t_at(a))
        y = top + 40 + k * rh
        r = nid("br")
        hi = lab == o.get("hi")
        bw = max(10, full * v / o["vmax"]) if v else 0
        dot = '<div class="bzero"></div>' if not v else ""
        add(f'<div id="{r}" class="clip brow" {ca(start, end - start)} style="top:{y}px;z-index:{z()}">'
            f'<div class="blab">{lab}</div><div class="btrack">{dot}<div id="{r}b" class="bbar" style="width:{bw:.0f}px;background:{Y if hi else "#d8d4c6"}"></div>'
            f'<div id="{r}v" class="bval" style="left:{bw + 24:.0f}px;color:{Y if hi else "#fff"}">{txt}</div></div></div>')
        anim(f'tl.fromTo("#{r}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.4,ease:"power2.out"}},{fmt(start + 0.15 + 0.07 * k)})')
        anim(f'tl.fromTo("#{r}b",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out",transformOrigin:"0% 50%"}},{fmt(t)})')
        anim(f'tl.fromTo("#{r}v",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.45,ease:"power3.out"}},{fmt(t + 0.25)})')
        anim(f'tl.to("#{r}",{{opacity:0,x:60,duration:0.3,ease:"power2.in"}},{fmt(end - 0.38 + 0.03 * k)})')
        cue(t, "tick", 0.6)


def dots(o, start, end):
    i = nid("dc")
    top = 900
    add(f'<div id="{i}" class="clip clab" {ca(start, end - start)} style="top:{top - 70}px;z-index:{z()}">{html.escape(o["title"])}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,letterSpacing:"0.5em"}},{{opacity:1,letterSpacing:"0.3em",duration:0.6}},{fmt(start + 0.1)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{fmt(end - 0.35)})')
    s, cols = o["size"], o["cols"]
    gap = 34
    y = top + 30
    for lab, n, a in o["rows"]:
        t = max(start + 0.2, t_at(a))
        lw = 210 if lab else 0
        gw = cols * s + (cols - 1) * gap
        x0 = (W - gw - lw) / 2 + lw
        if lab:
            r = nid("dl")
            add(f'<div id="{r}" class="clip dlab" {ca(start, end - start)} style="left:{x0 - lw:.0f}px;top:{y + s / 2 - 46:.0f}px;z-index:{z()}">{lab}</div>')
            anim(f'tl.fromTo("#{r}",{{opacity:0}},{{opacity:1,duration:0.4}},{fmt(t - 0.2)})')
            anim(f'tl.to("#{r}",{{opacity:0,duration:0.25}},{fmt(end - 0.35)})')
        for k in range(n):
            d = nid("dt")
            xx = x0 + (k % cols) * (s + gap)
            yy = y + (k // cols) * (s + gap)
            add(f'<div id="{d}" class="clip dot" {ca(start, end - start)} style="left:{xx:.0f}px;top:{yy:.0f}px;width:{s}px;height:{s}px;z-index:{z()}"></div>')
            anim(f'tl.fromTo("#{d}",{{scale:0}},{{scale:1,duration:0.42,ease:"back.out(2.4)"}},{fmt(t + 0.09 * k)})')
            anim(f'tl.to("#{d}",{{scale:0,duration:0.25,ease:"power2.in"}},{fmt(end - 0.38 + 0.02 * k)})')
            cue(t + 0.09 * k, "click", 0.35)
        y += ((n - 1) // cols + 1) * (s + gap) + 40


def stats(o, start, end):
    i = nid("sc")
    add(f'<div id="{i}" class="clip clab" {ca(start, end - start)} style="top:900px;z-index:{z()}">{html.escape(o["title"])}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,letterSpacing:"0.5em"}},{{opacity:1,letterSpacing:"0.3em",duration:0.6}},{fmt(start + 0.1)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{fmt(end - 0.35)})')
    n = len(o["items"])
    cw = 300
    x0 = (W - n * cw) / 2
    for k, (v, lab) in enumerate(o["items"]):
        s = nid("st")
        last = k == n - 1
        add(f'<div id="{s}" class="clip stat" {ca(start, end - start)} style="left:{x0 + k * cw:.0f}px;top:990px;width:{cw}px;z-index:{z()}">'
            f'<div class="stv" style="color:{Y if last else "#fff"}">{v}</div><div class="stl">{lab}</div></div>')
        t = start + 0.35 + 0.45 * k
        anim(f'tl.fromTo("#{s}",{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.55,ease:"back.out(1.6)"}},{fmt(t)})')
        anim(f'tl.to("#{s}",{{y:80,opacity:0,duration:0.3,ease:"power2.in"}},{fmt(end - 0.38)})')
        cue(t, "tick", 0.6)
        if k:
            dv = nid("sd")
            add(f'<div id="{dv}" class="clip sdiv" {ca(start, end - start)} style="left:{x0 + k * cw:.0f}px;z-index:{z()}"></div>')
            anim(f'tl.fromTo("#{dv}",{{scaleY:0}},{{scaleY:1,duration:0.5}},{fmt(t)})')
            anim(f'tl.to("#{dv}",{{opacity:0,duration:0.25}},{fmt(end - 0.38)})')


def scene_layer():
    for k, (start, end, items) in enumerate(SC):
        last = k == len(SC) - 1
        if last:
            end = TOTAL + 1
        pk = 0
        for o in items:
            s = t_at(o["at"]) if "at" in o else start
            kd = o["k"]
            if kd == "arch":
                w, h = o.get("w", 620), 820
                shape("arch", s, end, W / 2, w, h, VIS_BOT)
                cutout(o["cut"], s, end, W / 2, o["h"], VIS_BOT, o.get("bw"))
                credit(o["credit"], W / 2 + w / 2 - 300, VIS_BOT + 10, 300, s, end, "right")
            elif kd == "rsq":
                shape("rsq", s, end, W / 2, 680, 760, VIS_BOT)
                cutout(o["cut"], s, end, W / 2 + 30, o["h"], VIS_BOT, o.get("bw"))
                credit(o["credit"], W / 2 + 340 - 300, VIS_BOT + 10, 300, s, end, "right")
            elif kd == "slant":
                shape("slant", s, end, W / 2, 860, 820, VIS_BOT)
                cutout(o["cut"], s, end, W / 2 - 40, o["h"], VIS_BOT, o.get("bw"))
                credit(o["credit"], W / 2 + 430 - 300, VIS_BOT + 10, 300, s, end, "right")
            elif kd == "circle":
                d = o.get("d", 640)
                cy = VIS_BOT - d / 2 - 40 if any(i["k"] == "cutc" for i in items) else 1235
                shape("circle", s, end, W / 2, d, d, 0, cy=cy)
            elif kd == "cutc":  # cut-out standing in a circle, cropped at the circle's lower edge region
                d = next(i.get("d", 640) for i in items if i["k"] == "circle")
                cutout(o["cut"], s, end, W / 2, o["h"], VIS_BOT, o.get("bw"))
                credit(o["credit"], W / 2 + d / 2 - 300, VIS_BOT + 10, 300, s, end, "right")
            elif kd == "pola":
                _, (cx, cy, pw, phh, rot) = polaroid(o, s, end, pk)
                credit(o["credit"], cx - pw / 2, cy + phh / 2 + 26, pw, s, end, "right", dark=any(i["k"] == "wave" for i in items))
                pk += 1
            elif kd == "wave":
                wave(s, end)
            elif kd == "wipe":
                wipe(s, end, o["mark"])
            elif kd == "logo":
                logo_card(s, end)
            elif kd == "scores":
                scores(o, start, end)
            elif kd == "versus":
                versus(s, end)
            elif kd == "bars":
                bars(o, s, end)
            elif kd == "dots":
                dots(o, s, end)
            elif kd == "stats":
                stats(o, s, end)


# ----------------------------------------------------------------------------- words

def fit(text, style):
    n = len(text)
    if style == "anton":
        return min(176, int(930 / (n * 0.43 + 0.3)))
    if style == "script":
        return min(176, int(940 / (n * 0.40 + 0.5)))
    if style == "sscript":
        return min(78, int(900 / (n * 0.36 + 0.5)))
    return 30


def running_text():
    """The sentence being said, typed in word by word near the top (the subtitles)."""
    for k, ln in enumerate(LINES):
        t0 = ln["words"][0][1] - 0.05
        t1 = (LINES[k + 1]["words"][0][1] - 0.08) if k + 1 < len(LINES) else TOTAL
        i = nid("rt")
        dark = in_wipe(t0 + 0.2)
        spans = " ".join(f'<span id="{i}w{j}">{html.escape(w)}</span>' for j, (w, _, _) in enumerate(ln["words"]))
        add(f'<div id="{i}" class="clip run" {ca(t0, t1 - t0)} style="color:{INK if dark else "#fff"};z-index:{z(2) + 400}">{spans}</div>')
        for j, (w, a, _) in enumerate(ln["words"]):
            anim(f'tl.fromTo("#{i}w{j}",{{opacity:0,y:8}},{{opacity:1,y:0,duration:0.16,ease:"power2.out"}},{fmt(max(t0, a - 0.03))})')
        anim(f'tl.to("#{i}",{{opacity:0,duration:0.1}},{fmt(t1 - 0.1)})')


def titles():
    blocks = []  # [start, items[(t, style, text)], dark, line ids]
    for ln in LINES:
        spec = TITLES.get(ln["id"])
        if not spec:
            continue
        cur = None
        for j, (word, style, text) in enumerate(spec):
            t = t_at((ln["id"], word))
            if j == 0 and style.startswith("+") and blocks:
                cur = blocks[-1]
                cur[3].append(ln["id"])
            elif cur is None or style.endswith("!"):
                cur = [t, [], in_wipe(t + 0.05), [ln["id"]]]
                blocks.append(cur)
            cur[1].append((t, style.strip("+!"), text))
    ids = [l["id"] for l in LINES]
    first = {l["id"]: l["words"][0][1] for l in LINES}
    for k, (t0, items, dark, owners) in enumerate(blocks):
        nxt = blocks[k + 1][0] if k + 1 < len(blocks) else TOTAL + 1
        # a block holds through its own line(s) and any following lines that have no title of their own
        li = ids.index(owners[-1]) + 1
        while li < len(ids) and not TITLES.get(ids[li]):
            li += 1
        hold = first[ids[li]] - 0.1 if li < len(ids) else TOTAL + 1
        t1 = min(nxt - 0.02, hold)
        b = nid("tb")
        inner = []
        for j, (t, style, text) in enumerate(items):
            fs = fit(text, style)
            col = INK if dark else (Y if style == "anton" else "#fff")
            if style == "sscript" and not dark:
                col = "rgba(255,255,255,.9)"
            inner.append(f'<div class="tw t-{style}" style="font-size:{fs}px;color:{col}"><div id="{b}i{j}">{html.escape(text)}</div></div>')
        add(f'<div id="{b}" class="clip tblock" {ca(t0 - 0.05, t1 - t0 + 0.05)} style="top:{TITLE_TOP}px;z-index:{z(2) + 450}">{"".join(inner)}</div>')
        for j, (t, style, text) in enumerate(items):
            if style == "anton":
                anim(f'tl.fromTo("#{b}i{j}",{{yPercent:105}},{{yPercent:0,duration:0.5,ease:"expo.out"}},{fmt(t - 0.04)})')
                cue(t - 0.04, "impact", 0.32)
            elif style == "label":
                anim(f'tl.fromTo("#{b}i{j}",{{opacity:0,letterSpacing:"0.6em"}},{{opacity:1,letterSpacing:"0.3em",duration:0.5}},{fmt(t)})')
            else:
                anim(f'tl.fromTo("#{b}i{j}",{{clipPath:"inset(-30% 100% -40% -15%)",x:-14}},{{clipPath:"inset(-30% -10% -40% -15%)",x:0,duration:{0.75 if style == "script" else 0.5},ease:"power2.out"}},{fmt(t - 0.04)})')
                if style == "script":
                    cue(t - 0.04, "soft", 0.3)
        anim(f'tl.to("#{b}",{{opacity:0,y:-24,duration:0.28,ease:"power2.in"}},{fmt(t1 - 0.28)})')


# ----------------------------------------------------------------------------- page

FONTS = {500: "Medium", 600: "SemiBold", 700: "Bold"}
FONT_CSS = "".join(f'@font-face{{font-family:"In";font-weight:{w};src:url(media/Inter-{n}.otf)}}' for w, n in FONTS.items())
FONT_CSS += '@font-face{font-family:"Anton";src:url(media/anton.woff2)}@font-face{font-family:"Pin";src:url(media/script.woff2)}'
CSS = FONT_CSS + f"""
html,body{{margin:0;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#17181b;font-family:"In",system-ui,sans-serif}}
#cam{{position:absolute;inset:0;transform-origin:50% 55%}}
.paper{{position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 35%,#24262b 0%,#17181b 60%,#101114 100%)}}
#grain{{position:absolute;inset:-60px;background:url(media/grain.png);opacity:.10;z-index:880;pointer-events:none;mix-blend-mode:overlay}}
.frame{{position:absolute;left:34px;right:34px;top:34px;bottom:34px;border:1.5px solid rgba(254,222,92,.3);z-index:860;pointer-events:none}}
.hdr{{position:absolute;top:62px;font:600 21px "In";letter-spacing:.34em;color:#fff;opacity:.62;z-index:870}}
#brand{{position:absolute;right:66px;top:112px;z-index:870}}
#brand img{{width:200px}}
.fol{{position:absolute;left:0;right:0;top:1772px;text-align:center;font:600 26px "In";color:#fff;opacity:.78;z-index:870;letter-spacing:.01em}}
.fol i{{display:inline-block;width:8px;height:8px;border-radius:50%;background:{Y};margin-right:12px;vertical-align:middle;position:relative;top:-3px}}
.run{{position:absolute;left:96px;right:96px;top:206px;text-align:center;font:500 37px/1.32 "In";letter-spacing:-.005em}}
.tblock{{position:absolute;left:40px;right:40px;display:flex;flex-direction:column;align-items:center;text-align:center}}
.tw{{white-space:nowrap;padding:0 .12em}}.tw.t-anton{{overflow:hidden}}
.t-anton{{font-family:"Anton";line-height:1.02;letter-spacing:.005em;padding-top:.04em}}
.t-script{{font-family:"Pin";line-height:1.25;margin:-.12em 0 -.18em}}
.t-sscript{{font-family:"Pin";line-height:1.35;margin:-.1em 0 -.12em}}
.t-label{{font:700 30px "In";letter-spacing:.3em;margin-top:14px;color:#fff !important}}
.shape{{position:absolute;background:{Y}}}
.cut{{position:absolute;transform-origin:50% 100%}}
.credit{{position:absolute;font:600 15px "In";letter-spacing:.18em}}
.pola{{position:absolute;background:#fbfaf6;box-shadow:0 30px 60px rgba(0,0,0,.5),0 6px 16px rgba(0,0,0,.35)}}
.pin{{position:absolute;left:16px;top:16px;overflow:hidden;background:#222}}
.wave{{position:absolute;left:-200px;width:1480px;top:1290px;height:900px;background:{Y};border-radius:50% 50% 0 0/220px 220px 0 0}}
.wipe{{position:absolute;inset:0;background:{Y}}}
.mark{{position:absolute;left:-40px;top:880px;font:400 420px/1 "Pin";color:rgba(20,21,24,.12);white-space:nowrap}}
.logoc{{position:absolute;left:190px;width:700px;top:1080px;height:250px;border-radius:30px;background:{INK};display:flex;align-items:center;justify-content:center;box-shadow:0 30px 60px rgba(0,0,0,.25)}}
.logoc img{{width:560px}}
.scard{{position:absolute;background:{PAPER};border-radius:6px;box-shadow:0 24px 50px rgba(0,0,0,.45);display:flex;flex-direction:column;align-items:center;justify-content:center;color:{INK}}}
.sr{{font:400 150px/1 "Anton"}}.sv{{font:700 26px "In";letter-spacing:.24em;margin-top:12px}}.sw{{font:600 20px "In";letter-spacing:.2em;margin-top:10px;opacity:.55}}
.vcard{{position:absolute;width:380px;height:520px;background:{PAPER};border-radius:6px;box-shadow:0 24px 50px rgba(0,0,0,.45);display:flex;flex-direction:column;align-items:center;justify-content:center;color:{INK}}}
.vhi{{background:{Y}}}
.vy{{font:400 150px/1 "Anton"}}.vsub{{font:400 64px/1 "Pin";margin-top:22px}}
.vvs{{position:absolute;left:470px;width:140px;top:1150px;height:140px;border-radius:50%;background:{INK};color:{Y};font:400 64px/140px "Pin";text-align:center;box-shadow:0 10px 30px rgba(0,0,0,.4)}}
.clab{{position:absolute;left:0;right:0;text-align:center;font:700 25px "In";letter-spacing:.3em;color:rgba(255,255,255,.6)}}
.brow{{position:absolute;left:110px;right:80px;height:96px}}
.blab{{position:absolute;left:0;top:0;width:190px;font:400 68px/96px "Pin";color:#fff}}
.btrack{{position:absolute;left:210px;top:18px;height:60px;right:0}}
.bbar{{position:absolute;left:0;top:0;height:60px;border-radius:2px}}
.bzero{{position:absolute;left:0;top:0;width:3px;height:60px;background:rgba(255,255,255,.35)}}
.bval{{position:absolute;top:-6px;font:400 64px/72px "Anton"}}
.dot{{position:absolute;border-radius:50%;background:{Y};box-shadow:0 8px 20px rgba(0,0,0,.35)}}
.dlab{{position:absolute;width:200px;font:400 76px/92px "Pin";color:#fff}}
.stat{{position:absolute;text-align:center}}
.stv{{font:400 124px/1 "Anton"}}.stl{{font:700 24px "In";letter-spacing:.28em;color:rgba(255,255,255,.65);margin-top:14px}}
.sdiv{{position:absolute;top:1000px;width:2px;height:150px;background:rgba(255,255,255,.2)}}
"""


def build():
    scene_layer()
    running_text()
    titles()
    shutil.copy(os.path.join(HERE, "..", "doc_video", "node_modules", "gsap", "dist", "gsap.min.js"), os.path.join(OUT, "gsap.min.js"))
    shutil.copy(os.path.join(HERE, "..", "kohlitons_reel", "assets", "grain.png"), os.path.join(MEDIA, "grain.png"))
    shutil.copy(os.path.join(HERE, "..", "kohli_countdown", "assets", "logo.png"), os.path.join(MEDIA, "logo.png"))
    for f in ("anton.woff2", "script.woff2"):
        shutil.copy(os.path.join(OUT, "fonts", f), os.path.join(MEDIA, f))
    for w, n in FONTS.items():
        shutil.copy(f"/usr/share/fonts/opentype/inter/Inter-{n}.otf", os.path.join(MEDIA, f"Inter-{n}.otf"))
    anim(f'tl.fromTo("#cam",{{scale:1.0}},{{scale:1.018,duration:4,ease:"sine.inOut",repeat:{int(TOTAL / 4) + 1},yoyo:true}},0)')
    anim(f'tl.fromTo("#grain",{{x:0,y:0}},{{x:-48,y:-36,duration:{TOTAL},ease:"steps({int(TOTAL * 12)})"}},0)')
    # the end: the logo comes back big under the last question
    t = TL["duration"] + 0.1
    anim(f'tl.to("#brand",{{scale:1.5,x:-40,y:10,duration:0.6,ease:"power3.out"}},{fmt(t)})')
    cue(t, "soft", 0.6)
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-width="{W}" data-height="{H}" data-fps="{FPS}" data-duration="{TOTAL}">
<div class="paper"></div>
<div id="cam">
{chr(10).join(els)}
</div>
<div id="grain"></div>
<div class="frame ink"></div>
<div class="hdr ink" style="left:72px">ROHIT SHARMA · ODI</div><div class="hdr ink" style="right:72px">2019 — 2026</div>
<div id="brand"><img src="media/logo.png"></div>
<div class="fol ink"><i></i>If you're a true cricket fan, you must follow this page</div>
</div>
<script src="gsap.min.js"></script>
<script>
const tl = gsap.timeline({{paused:true}});
{(";" + chr(10)).join(js)};
tl.set({{}},{{}},{TOTAL});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script></body></html>"""
    open(os.path.join(OUT, "index.html"), "w").write(page)
    json.dump({"total": TOTAL, "events": sorted(events)}, open(os.path.join(HERE, "out", "events.json"), "w"))
    print(f"reel {TOTAL:.1f}s, {len(SC)} scenes, {len(els)} layers, {len(events)} sfx cues")


if __name__ == "__main__":
    build()
