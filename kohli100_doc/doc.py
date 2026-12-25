#!/usr/bin/env python3
"""Kohli 88 -> 100: 16:9 (1920x1080, 30 fps) long-form HyperFrames composition on the creator's VO.

    python3 doc.py  ->  hf/c<k>/index.html per render chunk (+ hf/media/), out/events.json (SFX), out/chunks.json

Editing plan: STYLE.md (the "TOP. The Other Perspective" grammar redone in theCricketLounge colours).
Three backgrounds rotate beat by beat (charcoal = story, paper = explanation, yellow = punch), soft bokeh drifts on all
of them, an italic serif lead-in + big condensed caps payoff land on the words as they are said, polaroids with
name + one-line description, TV-set frames for match moments, counters, tiles, a calendar, a checklist, a road
illustration and a scoreboard. Text never sits on a face: photos take one side, words the other.
"""
import html
import json
import os
import re
import subprocess
import shutil

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HF = os.path.join(HERE, "hf")
MEDIA = os.path.join(HF, "media")
W, H, FPS = 1920, 1080, 30
Y, INK, PAPER = "#FEDE5C", "#141518", "#F4F1EA"
TL = json.load(open(os.path.join(HERE, "out", "timeline.json")))
LINES = TL["lines"]
LINE = {l["id"]: l for l in LINES}
NEXT = {a["id"]: b["start"] for a, b in zip(LINES, LINES[1:])}
END_CARD = 4.0
TOTAL = round(TL["duration"] + END_CARD, 2)
os.makedirs(MEDIA, exist_ok=True)

els, js, events = [], [], []
_n = [0]
_z = [10]
OFF = [0.0]
BCCI, ICC = "PHOTO: BCCI", "PHOTO: ICC"
CREDIT = {"wc2011": ICC, "kohli_wank_bow": ICC, "kohli_wank_leap": ICC, "mcg_shot": ICC, "kohli_mcg_roar": ICC, "kohli_mcg_six": ICC,
          "mcg_wave": ICC, "kohli_dubai": ICC, "kohli_ct_walk": ICC}


def nid(p):
    _n[0] += 1
    return f"{p}{_n[0]}"


def z(k=1):
    _z[0] += k
    return _z[0]


def L(t):
    return round(t - OFF[0], 3)


def esc(t):
    return html.escape(t)


def media(path):
    src = os.path.join(HERE, path)
    name = path.replace("/", "_")
    dst = os.path.join(MEDIA, name)
    if not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst):
        shutil.copy(src, dst)
    return "../media/" + name


def add(h):
    m = re.match(r"<\w+([^>]*)>", h)
    attrs = m.group(1) if m else ""
    if SCENE.get("on") and 'class="clip' in attrs and not re.search(r'class="clip (bg|subt|credit|subchip|wstripe)', attrs):
        zi = re.search(r"z-index:(\d+)", attrs)
        w = nid("ex")
        h = f'<div class="exw" id="{w}" style="z-index:{zi.group(1) if zi else 10}">{h}</div>'
        SCENE["ids"].append(w)
    els.append(h)


def anim(a):
    js.append(a)


def cue(t, kind, gain=1.0):
    events.append((round(t, 3), kind, gain))


def ca(t0, dur):
    return f'data-start="{L(t0)}" data-duration="{round(max(0.05, dur), 3)}"'


def ph(name):
    if name.startswith("st:"):
        p = os.path.join("assets", "st", name[3:] + ".jpg")
        with Image.open(os.path.join(HERE, p)) as im:
            return p, im.size
    p = next(os.path.join("assets", "ph", name + e) for e in (".jpg", ".png", ".webp")
             if os.path.exists(os.path.join(HERE, "assets", "ph", name + e)))
    with Image.open(os.path.join(HERE, p)) as im:
        return p, im.size


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def A(lid, word=None, n=1):
    """Anchor time: line start, or when `word` (nth match in the English subtitle) is said."""
    ln = LINE[lid]
    if word is None:
        return round(max(0.0, ln["start"] - 0.08), 3)
    want, k = norm(word), 0
    for w, s, _ in ln["words"]:
        if norm(w).startswith(want):
            k += 1
            if k == n:
                return round(s - 0.05, 3)
    raise KeyError((lid, word))


def rich(text, mode):
    """*word* -> highlighted key word (yellow on charcoal, yellow marker on paper, white marker on yellow)."""
    cls = {"ink": "kY", "paper": "kM", "yel": "kW"}[mode]
    return re.sub(r"\*(.+?)\*", lambda m: f'<span class="{cls}">{m.group(1)}</span>', esc(text))


def fg(mode):
    return "#fff" if mode == "ink" else INK


# ----------------------------------------------------------------------------- building blocks

def bg(t0, t1, mode, trans=None):
    i = nid("bg")
    dots = "".join(f'<i style="left:{x}%;top:{y}%;width:{s}px;height:{s}px"></i>'
                   for x, y, s in ((8, 14, 220), (78, 10, 160), (64, 66, 260), (22, 74, 140), (44, 30, 110), (90, 52, 190)))
    add(f'<div id="{i}" class="clip bg bg-{mode}" {ca(t0, t1 - t0)} style="z-index:{z()}"><div class="bok" id="{i}b">{dots}</div></div>')
    anim(f'tl.fromTo("#{i}b",{{x:0,y:0}},{{x:-60,y:-30,duration:{max(0.5, t1 - t0):.2f},ease:"none"}},{L(t0)})')
    if trans:
        T0 = L(t0)
        cx, cy = [(50, 50), (85, 20), (15, 80), (70, 70), (30, 30)][_n[0] % 5]
        fr, to = {
            "circle": (f'"circle(0% at {cx}% {cy}%)"', f'"circle(150% at {cx}% {cy}%)"'),
            "wipeL": ('"inset(0% 100% 0% 0%)"', '"inset(0% 0% 0% 0%)"'),
            "wipeR": ('"inset(0% 0% 0% 100%)"', '"inset(0% 0% 0% 0%)"'),
            "wipeUp": ('"inset(100% 0% 0% 0%)"', '"inset(0% 0% 0% 0%)"'),
            "diag": ('"polygon(0% 0%, 0% 0%, 0% 0%)"', '"polygon(0% 0%, 260% 0%, 0% 260%)"'),
            "diag2": ('"polygon(100% 100%, 100% 100%, 100% 100%)"', '"polygon(100% 100%, -160% 100%, 100% -160%)"'),
        }[trans]
        anim(f'tl.fromTo("#{i}",{{clipPath:{fr}}},{{clipPath:{to},duration:0.6,ease:"power3.inOut"}},{T0})')
        anim(f'tl.set("#{i}",{{clipPath:"none"}},{L(t0 + 0.62)})')
        if trans in ("wipeL", "wipeR", "wipeUp"):
            j = nid("ws")
            vert = trans == "wipeUp"
            st = "left:0;right:0;height:26px;top:100%" if vert else "top:0;bottom:0;width:26px;left:" + ("0%" if trans == "wipeL" else "100%")
            add(f'<div id="{j}" class="clip wstripe" {ca(t0, 0.7)} style="{st};z-index:{z()}"></div>')
            prop = ("top", "100%", "-3%") if vert else ("left", "-2%", "100%") if trans == "wipeL" else ("left", "100%", "-2%")
            anim(f'tl.fromTo("#{j}",{{{prop[0]}:"{prop[1]}"}},{{{prop[0]}:"{prop[2]}",duration:0.6,ease:"power3.inOut"}},{T0})')
        cue(t0, "whoosh", 0.35)
    return i


SCENE = {"start": 0.0, "first": True, "late": [], "ids": [], "on": False, "txt": "up", "k": 0}
_pk = [0]
POLA_STYLES = ["drop", "flip", "slide", "zoom", "spin", "rise", "slide", "flip"]
TXT_STYLES = ["wipe", "up", "blur", "wipe", "rise", "up"]
EXITS = ["up", "left", "scale", "right", "blur", "down"]
TRANS = ["circle", "wipeL", "diag", "wipeUp", "circle", "wipeR", "diag2"]
EXIT_TW = {"up": "{y:-80,opacity:0}", "left": "{x:-260,opacity:0}", "right": "{x:260,opacity:0}", "scale": "{scale:0.84,opacity:0}",
           "blur": '{opacity:0,filter:"blur(16px)"}', "down": "{y:110,opacity:0}"}


def early(t):
    """Never leave a scene empty: its first element lands within 0.4 s."""
    if SCENE["first"]:
        SCENE["first"] = False
        if t > SCENE["start"] + 0.2:
            SCENE["late"].append((round(SCENE["start"], 2), round(t - SCENE["start"], 2)))
            return SCENE["start"] + 0.2
    return t


def enter(sel, t, kind="up", d=0.55):
    t = early(t)
    if kind == "slide":
        kind = "slideL"
    fr = {"up": "{opacity:0,y:46}", "left": "{opacity:0,x:-70}", "right": "{opacity:0,x:70}", "pop": "{opacity:0,scale:.6}",
          "drop": "{opacity:0,y:-120,rotation:8}", "fade": "{opacity:0}",
          "flip": "{opacity:0,rotationY:-95,transformPerspective:1400}", "slideL": "{opacity:0,x:-820,rotation:-14}",
          "slideR": "{opacity:0,x:820,rotation:14}", "zoom": '{opacity:0,scale:1.45,filter:"blur(16px)"}',
          "spin": "{opacity:0,scale:.25,rotation:-35}", "rise": "{opacity:0,y:200}",
          "wipe": '{clipPath:"inset(-30% 100% -30% -5%)",x:-36}', "blur": '{opacity:0,filter:"blur(14px)",y:18}',
          "fadeL": "{opacity:0,x:-44}", "slam": '{opacity:0,scale:2.3,filter:"blur(10px)"}',
          "power": '{scaleY:0.02,filter:"brightness(4)"}'}[kind]
    to = {"up": "{opacity:1,y:0", "left": "{opacity:1,x:0", "right": "{opacity:1,x:0", "pop": "{opacity:1,scale:1",
          "drop": "{opacity:1,y:0,rotation:0", "fade": "{opacity:1",
          "flip": "{opacity:1,rotationY:0", "slideL": "{opacity:1,x:0,rotation:0", "slideR": "{opacity:1,x:0,rotation:0",
          "zoom": '{opacity:1,scale:1,filter:"blur(0px)"', "spin": "{opacity:1,scale:1,rotation:0", "rise": "{opacity:1,y:0",
          "wipe": '{clipPath:"inset(-30% -5% -30% -5%)",x:0', "blur": '{opacity:1,filter:"blur(0px)",y:0', "fadeL": "{opacity:1,x:0",
          "slam": '{opacity:1,scale:1,filter:"blur(0px)"', "power": '{scaleY:1,filter:"brightness(1)"'}[kind]
    ease = {"pop": "back.out(1.7)", "drop": "back.out(1.5)", "spin": "back.out(1.4)", "slam": "expo.out", "power": "power4.out",
            "slideL": "expo.out", "slideR": "expo.out", "flip": "back.out(1.2)"}.get(kind, "power3.out")
    if t <= 0.05 + OFF[0] and OFF[0] == 0:  # the very first frame shows everything already in place
        return
    anim(f'tl.fromTo("{sel}",{fr},{to},duration:{d},ease:"{ease}"}},{L(t)})')


def words(t0, t1, items, mode, x=150, width=1620, align="left", top=None, gap=10):
    """Stacked type. items: (kind, text, at) with kind ser | cap | big | num | tag | strike; at = seconds."""
    i = nid("tw")
    parts = []
    for k, (kind, text, at) in enumerate(items):
        if kind == "num":
            inner = f'<div class="w-num" style="color:{Y if mode == "ink" else INK}">{esc(text)}</div>'
        elif kind == "tag":
            inner = f'<div class="w-tag tag-{mode}">{esc(text)}</div>'
        elif kind == "ser":
            inner = f'<div class="w-ser" style="color:{fg(mode)}">{rich(text, mode)}</div>'
        elif kind == "big":
            inner = f'<div class="w-cap" style="font-size:var(--big,150px);color:{fg(mode)}">{rich(text, mode)}</div>'
        elif kind == "strike":
            inner = f'<div class="w-cap w-strike" style="color:{fg(mode)}">{rich(text, mode)}<b id="{i}s{k}"></b></div>'
        else:
            inner = f'<div class="w-cap" style="color:{fg(mode)}">{rich(text, mode)}</div>'
        parts.append(f'<div id="{i}p{k}" style="margin-bottom:{gap}px">{inner}</div>')
    pos = f"top:{top}px" if top is not None else "top:50%;transform:translateY(-54%)"
    if width < 700:
        pos += ";--cap:86px;--big:100px"
    elif width < 900:
        pos += ";--cap:94px;--big:112px"
    elif width < 1200:
        pos += ";--cap:104px;--big:122px"
    add(f'<div class="clip wbox" {ca(t0, t1 - t0)} style="left:{x}px;width:{width}px;text-align:{align};{pos};z-index:{z(5)}">{"".join(parts)}</div>')
    for k, (kind, text, at) in enumerate(items):
        if isinstance(at, tuple):  # strike-through: (appear, strike)
            at, st = at
            anim(f'tl.fromTo("#{i}s{k}",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"power2.out"}},{L(st)})')
            anim(f'tl.to("#{i}p{k}",{{opacity:.45,duration:0.3}},{L(st)})')
            cue(st, "whoosh", 0.4)
        style = "slam" if kind == "num" else "fadeL" if kind == "ser" else "pop" if kind == "tag" else SCENE["txt"]
        enter(f"#{i}p{k}", max(t0, at), style, 0.6 if style in ("wipe", "slam") else 0.55)
        cue(max(t0, at), "impact" if kind in ("num", "big") else "soft", 0.5 if kind in ("num", "big") else 0.3)
    return i


def counter(i, target, t, d=1.0, dec=0, comma=False, suffix=""):
    fmt = f'(o.v).toFixed({dec})' if not comma else 'Math.round(o.v).toLocaleString("en-US")'
    anim(f'(()=>{{const o={{v:0}},e=document.getElementById("{i}");tl.to(o,{{v:{target},duration:{d},ease:"power2.out",'
         f'onUpdate:()=>{{e.textContent={fmt}+"{suffix}"}}}},{L(t)})}})()')


def credit_for(name):
    if name.startswith("st:"):
        src = name[3:].split("_")[0]
        return "VIDEO STILL: " + {"wc23": "ICC", "mcg22": "ICC", "ac22": "ACC"}.get(src, "BCCI")
    return CREDIT.get(name, BCCI)


def credit(t0, t1, txt, mode):
    seen = SCENE.setdefault("cr", {})
    if seen.get("_s") != SCENE["start"]:
        seen.clear()
        seen["_s"] = SCENE["start"]
    if txt in seen:
        return
    n = len(seen) - 1
    seen[txt] = n
    add(f'<div class="clip credit cr-{mode}" {ca(t0, t1 - t0)} style="z-index:{z()};margin-bottom:{n * 24}px">{esc(txt)}</div>')


def pola(name, t0, t1, at, cx, cy, w, mode, label=None, desc=None, rot=0.0, bw=False, dim=None, maxh=720, style=None):
    """Polaroid card: white border, name in caps below, one italic line under it. Never upscaled past 2x."""
    p, (iw, ih) = ph(name)
    w = min(w, iw * 2)
    h = min(w * ih / iw, maxh)
    if h == maxh:
        w = h * iw / ih
    i = nid("pl")
    at = early(at)
    cap = ""
    if label:
        cap += f'<div class="p-lab" style="color:{fg(mode)}">{esc(label)}</div>'
    if desc:
        cap += f'<div class="p-desc" style="color:{fg(mode)}">{esc(desc)}</div>'
    flt = "grayscale(1) contrast(1.1)" if bw else "none"
    add(f'<div id="{i}" class="clip pola" {ca(at, t1 - at)} style="left:{cx - w / 2 - 14:.0f}px;top:{cy - h / 2 - 14:.0f}px;z-index:{z(3)}">'
        f'<div class="p-card" style="width:{w:.0f}px;height:{h:.0f}px;transform:rotate({rot}deg)"><div class="p-in" id="{i}m" style="filter:{flt}">'
        f'<img src="{media(p)}"></div></div><div class="p-cap" id="{i}c">{cap}</div></div>')
    if style is None:
        style = POLA_STYLES[_pk[0] % len(POLA_STYLES)]
        _pk[0] += 1
    if style == "slide":
        style = "slideR" if cx > W / 2 else "slideL"
    enter(f"#{i}", at, style, 0.75)
    if label or desc:
        enter(f"#{i}c", at + 0.4, "wipe", 0.5)
    dx = -22 if cx > W / 2 else 22
    anim(f'tl.fromTo("#{i} .p-card",{{x:0,y:0}},{{x:{dx},y:-8,duration:{max(0.5, t1 - at - 0.8):.2f},ease:"sine.inOut"}},{L(at + 0.8)})')
    anim(f'tl.fromTo("#{i}m img",{{scale:1}},{{scale:1.07,duration:{max(0.5, t1 - at):.2f},ease:"none"}},{L(at)})')
    if dim:
        anim(f'tl.to("#{i}",{{opacity:.35,filter:"grayscale(1)",duration:0.4}},{L(dim)})')
    cue(at, "click", 0.5)
    credit(at, t1, credit_for(name), mode)
    return i


def tv(name, t0, t1, cx, cy, w, mode, source):
    """A TV set (dark bezel + stand) with the picture slowly zooming inside, source line in small caps under it."""
    p, (iw, ih) = ph(name)
    w = min(w, iw * 2 + 40)
    sw, sh = w - 40, (w - 40) * 9 / 16
    i = nid("tv")
    add(f'<div id="{i}" class="clip tvset" {ca(t0, t1 - t0)} style="left:{cx - w / 2:.0f}px;top:{cy - (sh + 40) / 2:.0f}px;width:{w:.0f}px;z-index:{z(3)}">'
        f'<div class="tv-bez" style="height:{sh + 40:.0f}px"><div class="tv-scr" style="width:{sw:.0f}px;height:{sh:.0f}px">'
        f'<img id="{i}m" src="{media(p)}"></div><i class="tv-led"></i></div><div class="tv-stand"></div>'
        f'<div class="tv-src" style="color:{fg(mode)}">{esc(source)}</div></div>')
    enter(f"#{i}", t0, "up", 0.6)
    anim(f'tl.fromTo("#{i}m",{{scale:1.02,x:0}},{{scale:1.12,x:-20,duration:{max(0.5, t1 - t0):.2f},ease:"none"}},{L(t0)})')
    cue(t0, "whoosh", 0.4)
    credit(t0, t1, CREDIT.get(name, BCCI), mode)
    return i


_vl = {}


def vlen(name):
    if name not in _vl:
        _vl[name] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                          os.path.join(HERE, "clips", name + ".mp4")], capture_output=True, text=True).stdout)
    return _vl[name]


VCREDIT = {"wc": "ICC", "mcg": "ICC", "ac": "ACC"}


def tvclip(name, t0, t1, cx, cy, w, mode, source, vin=0.0, pos="50% 40%", zoom=1.0):
    """A clip playing inside the TV set: the set rises in, the screen powers on, the picture slowly pushes in."""
    sw, sh = w - 40, (w - 40) * 9 / 16
    i = nid("tc")
    t0 = early(t0)
    play = min(t1 - t0, vlen(name) - vin)
    add(f'<div id="{i}" class="clip tvset" {ca(t0, t1 - t0)} style="left:{cx - w / 2:.0f}px;top:{cy - (sh + 40) / 2:.0f}px;width:{w:.0f}px;z-index:{z(3)}">'
        f'<div class="tv-bez" style="height:{sh + 40:.0f}px"><div class="tv-scr" id="{i}s" style="width:{sw:.0f}px;height:{sh:.0f}px">'
        f'<div id="{i}m" style="position:absolute;inset:0;transform:scale({zoom});transform-origin:50% 25%">'
        f'<img src="{media("clips/" + name + "_last.jpg")}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{pos}">'
        f'<video src="{media("clips/" + name + ".mp4")}" muted playsinline class="clip" {ca(t0, play)} data-media-start="{vin}" '
        f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{pos}"></video></div>'
        f'<div class="tv-glare"></div></div><i class="tv-led"></i></div><div class="tv-stand"></div>'
        f'<div class="tv-src" style="color:{fg(mode)}">{esc(source)}</div></div>')
    enter(f"#{i}", t0, "rise", 0.6)
    enter(f"#{i}s", t0 + 0.25, "power", 0.45)
    anim(f'tl.fromTo("#{i}m",{{scale:{zoom}}},{{scale:{zoom * 1.08:.3f},duration:{max(0.5, t1 - t0):.2f},ease:"none"}},{L(t0)})')
    cue(t0, "whoosh", 0.4)
    cue(t0 + 0.25, "click", 0.4)
    credit(t0, t1, "VIDEO: " + VCREDIT.get(name.split("_")[0], "BCCI"), mode)
    return i


def bignum(t0, t1, at, value, label, mode, x=None, size=380, lead=None, count=True, dec=0, comma=False, suffix="", top=None):
    i = nid("bn")
    col = Y if mode == "ink" else INK
    num = float(re.sub(r"[^0-9.]", "", value) or 0)
    sfx = value[len(re.match(r"[0-9.,]+", value).group(0)):] if re.match(r"[0-9.,]+", value) else ""
    ld = f'<div class="w-ser" style="color:{fg(mode)};margin-bottom:6px">{rich(lead, mode)}</div>' if lead else ""
    xs = f"left:{x}px" if x is not None else "left:0;right:0;text-align:center"
    if top is not None:
        xs += f";top:{top}px;transform:none"
    add(f'<div class="clip nbox" {ca(t0, t1 - t0)} style="{xs};z-index:{z(5)}" id="{i}b">{ld}<div class="n-big" style="font-size:{size}px;color:{col}">'
        f'<span id="{i}">{esc(value)}</span></div><div class="w-tag tag-{mode}" style="display:inline-block">{esc(label)}</div></div>')
    enter(f"#{i}b", at, "slam", 0.7)
    rx = f"left:{x}px;width:{size * 0.5 * len(value):.0f}px" if x is not None else "left:0;right:0"
    add(f'<div class="clip ring2" id="{i}r" {ca(at, 1.4)} style="{rx};z-index:{z()}"><i></i></div>')
    anim(f'tl.fromTo("#{i}r i",{{scale:0.2,opacity:0.9}},{{scale:1.9,opacity:0,duration:1.2,ease:"power2.out"}},{L(at + 0.05)})')
    if count and num > 0:
        counter(i, num, at, 1.0 if num < 200 else 1.4, dec, comma, sfx)
    cue(at, "impact", 0.6)
    return i


def tiles(t0, t1, items, mode, top=380, total=None):
    """Row of number tiles; items: (label, value, at, stamp, stamp_at)."""
    i = nid("tl")
    cells = "".join(f'<div class="tile" id="{i}t{k}"><div class="t-v">{esc(v)}</div><div class="t-l">{esc(lab)}</div>'
                    f'<div class="t-stamp" id="{i}s{k}">{esc(st or "")}</div></div>' for k, (lab, v, at, st, sat) in enumerate(items))
    tot = f'<div class="t-total" id="{i}tot" style="color:{fg(mode)}">TOTAL <span>{esc(total[0])}</span></div>' if total else ""
    add(f'<div class="clip tiles" {ca(t0, t1 - t0)} style="top:{top}px;z-index:{z(5)}"><div class="t-row">{cells}</div>{tot}</div>')
    for k, (lab, v, at, st, sat) in enumerate(items):
        enter(f"#{i}t{k}", at, "pop", 0.5)
        cue(at, "click", 0.5)
        if st:
            anim(f'tl.fromTo("#{i}s{k}",{{opacity:0,scale:2.2,rotation:-24}},{{opacity:1,scale:1,rotation:-12,duration:0.35,ease:"power3.in"}},{L(sat)})')
            anim(f'tl.to("#{i}t{k}",{{opacity:.55,duration:0.3}},{L(sat + 0.3)})')
            cue(sat + 0.3, "impact", 0.5)
    if total:
        enter(f"#{i}tot", total[1], "up", 0.5)
        cue(total[1], "impact", 0.6)


def progress(t0, t1, at, val, mode, top=640, label="INTERNATIONAL HUNDREDS", gap_at=None, left=180):
    i = nid("pg")
    add(f'<div class="clip pbar" {ca(t0, t1 - t0)} style="top:{top}px;left:{left}px;z-index:{z(5)}"><div class="pb-lab" style="color:{fg(mode)}">{esc(label)}</div>'
        f'<div class="pb-track pb-{mode}"><div class="pb-fill" id="{i}f"></div><div class="pb-mark" style="left:{val}%"></div></div>'
        f'<div class="pb-nums" style="color:{fg(mode)}"><span style="left:{val}%" id="{i}n">{val}</span><span class="pb-end">100</span>'
        f'<em id="{i}g" style="left:{(val + 100) / 2}%">{100 - val} TO GO</em></div></div>')
    anim(f'tl.fromTo("#{i}f",{{width:"0%"}},{{width:"{val}%",duration:1.4,ease:"power2.out"}},{L(at)})')
    enter(f"#{i}n", at + 1.0, "up", 0.4)
    enter(f"#{i}g", gap_at or at + 1.6, "pop", 0.45)
    cue(at, "whoosh", 0.5)
    cue(gap_at or at + 1.6, "impact", 0.4)


def rows(t0, t1, items, mode, x=980, top=300, width=800):
    """List rows; items: (text, at, mark, circle) — mark ✕/✓/'', circle=True rings the number."""
    i = nid("rw")
    body = ""
    for k, (txt, at, mark, circ) in enumerate(items):
        m = f'<b class="r-m r-{"x" if mark == "x" else "ok"}">{"✕" if mark == "x" else "✓"}</b>' if mark else ""
        body += f'<div class="row row-{mode}" id="{i}r{k}">{m}<span>{rich(txt, mode)}</span>{f"<i class=ring id={i}c{k}></i>" if circ else ""}</div>'
    add(f'<div class="clip rows" {ca(t0, t1 - t0)} style="left:{x}px;top:{top}px;width:{width}px;z-index:{z(5)}">{body}</div>')
    for k, (txt, at, mark, circ) in enumerate(items):
        enter(f"#{i}r{k}", at, "left", 0.45)
        cue(at, "click", 0.45)
        if circ:
            anim(f'tl.fromTo("#{i}c{k}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"}},{L(at + 0.5)})')


def calendar(t0, t1, a, b, days_at, mode):
    i = nid("cal")
    add(f'<div class="clip cal" {ca(t0, t1 - t0)} style="z-index:{z(5)}"><div class="c-card" id="{i}a"><div class="c-top">MARCH 2011</div>'
        f'<div class="c-day">12</div><div class="c-sub">{esc(a)}</div></div><div class="c-arrow" id="{i}r">→</div>'
        f'<div class="c-card" id="{i}b"><div class="c-top">MARCH 2012</div><div class="c-day">16</div><div class="c-sub">{esc(b)}</div></div>'
        f'<div class="c-days" id="{i}d"><span id="{i}n">0</span> DAYS</div></div>')
    enter(f"#{i}a", t0, "drop", 0.5)
    enter(f"#{i}r", t0 + 0.5, "left", 0.4)
    enter(f"#{i}b", days_at - 0.4, "drop", 0.5)
    enter(f"#{i}d", days_at, "pop", 0.5)
    counter(f"{i}n", 370, days_at, 1.3)
    cue(days_at, "impact", 0.6)


def road(t0, t1, at, mode, frm=88, to=100, label="12 TO GO", top=720):
    """Flat illustration: a road of milestones from `frm` to `to`, a marker standing at `frm`."""
    i = nid("rd")
    n = to - frm
    dots = "".join(f'<i class="rd-dot{" rd-on" if k == 0 else ""}" style="left:{k / n * 100}%" id="{i}d{k}"><b>{frm + k if k in (0, n) else ""}</b></i>'
                   for k in range(n + 1))
    add(f'<div class="clip road rd-{mode}" {ca(t0, t1 - t0)} style="top:{top}px;z-index:{z(5)}"><div class="rd-line" id="{i}l"></div>{dots}'
        f'<div class="rd-flag" id="{i}f" style="left:100%">🏁</div><div class="rd-man" id="{i}m"></div><div class="rd-lab" id="{i}t">{esc(label)}</div></div>')
    anim(f'tl.fromTo("#{i}l",{{scaleX:0}},{{scaleX:1,duration:0.9,ease:"power2.out"}},{L(at)})')
    for k in range(n + 1):
        anim(f'tl.fromTo("#{i}d{k}",{{scale:0}},{{scale:1,duration:0.25,ease:"back.out(2)"}},{L(at + 0.3 + k * 0.06)})')
    enter(f"#{i}f", at + 0.3, "pop", 0.4)
    enter(f"#{i}m", at + 0.4, "drop", 0.5)
    anim(f'tl.to("#{i}m",{{x:30,duration:{max(0.5, t1 - at - 0.9):.2f},ease:"none"}},{L(at + 0.9)})')
    enter(f"#{i}t", at + 1.2, "pop", 0.45)
    cue(at, "whoosh", 0.45)


def checklist(t0, t1, items, mode, x=980, top=360):
    i = nid("ck")
    body = "".join(f'<div class="ck-row" id="{i}r{k}"><i class="ck-box"><b id="{i}k{k}">✓</b></i><span>{esc(t)}</span></div>' for k, (t, at) in enumerate(items))
    add(f'<div class="clip ck ck-{mode}" {ca(t0, t1 - t0)} style="left:{x}px;top:{top}px;z-index:{z(5)}">{body}</div>')
    for k, (t, at) in enumerate(items):
        enter(f"#{i}r{k}", min(at, t0 + 0.2 + k * 0.15), "left", 0.4)
        anim(f'tl.fromTo("#{i}k{k}",{{scale:0}},{{scale:1,duration:0.35,ease:"back.out(3)"}},{L(at)})')
        cue(at, "click", 0.55)


def chips(t0, t1, items, mode, top=560, x=150):
    """Cards in a row; items: (text, at, style) style = plain | strike | hi."""
    i = nid("cp")
    body = "".join(f'<div class="chip chip-{mode} chip-{st}" id="{i}c{k}"><span>{esc(t)}</span><b id="{i}x{k}"></b></div>' for k, (t, at, st) in enumerate(items))
    add(f'<div class="clip chips" {ca(t0, t1 - t0)} style="left:{x}px;top:{top}px;z-index:{z(5)}">{body}</div>')
    for k, (t, at, st) in enumerate(items):
        enter(f"#{i}c{k}", at, "pop", 0.45)
        cue(at, "click", 0.5)
        if st == "strike":
            anim(f'tl.fromTo("#{i}x{k}",{{scaleX:0}},{{scaleX:1,duration:0.3}},{L(at + 0.45)})')


def balls(t0, t1, items, mode, top=640, label=None):
    """Ball-by-ball circles; items: (text, at, hot)."""
    i = nid("bl")
    body = "".join(f'<i class="ball{" ball-hot" if hot else ""} ball-{mode}" id="{i}b{k}">{esc(t)}</i>' for k, (t, at, hot) in enumerate(items))
    lab = f'<div class="w-tag tag-{mode}" style="margin-bottom:24px">{esc(label)}</div>' if label else ""
    add(f'<div class="clip balls" {ca(t0, t1 - t0)} style="top:{top}px;z-index:{z(5)}">{lab}<div class="b-row">{body}</div></div>')
    for k, (t, at, hot) in enumerate(items):
        enter(f"#{i}b{k}", at, "pop", 0.4)
        cue(at, "impact" if hot else "click", 0.6 if hot else 0.3)


def scoreboard(t0, t1, at, mode):
    i = nid("sb")
    add(f'<div class="clip sboard" {ca(t0, t1 - t0)} style="z-index:{z(5)}"><div class="sb-in"><div class="sb-name">V. KOHLI</div>'
        f'<div class="sb-score"><span id="{i}">88</span></div><div class="sb-lab">INTERNATIONAL HUNDREDS</div></div></div>')
    enter(f".sboard", t0, "pop", 0.5)
    anim(f'(()=>{{const o={{v:88}},e=document.getElementById("{i}");tl.to(o,{{v:100,duration:2.2,ease:"power1.inOut",'
         f'onUpdate:()=>{{e.textContent=Math.round(o.v)}}}},{L(at)})}})()')
    anim(f'tl.fromTo("#{i}",{{color:"#e9e2c8",textShadow:"0 0 0 rgba(0,0,0,0)"}},{{color:"{Y}",textShadow:"0 0 40px rgba(254,222,92,.8)",duration:0.4}},{L(at + 2.2)})')
    cue(at + 2.2, "boom", 0.8)


def subscribe_chip(t0, dur=4.0):
    i = nid("sc")
    add(f'<div class="clip subchip" {ca(t0, dur)} style="z-index:960" id="{i}"><i>▶</i><span id="{i}t">SUBSCRIBE</span></div>')
    enter(f"#{i}", t0, "pop", 0.45)
    anim(f'tl.call(()=>{{document.getElementById("{i}t").textContent="SUBSCRIBE"}},null,{L(t0)})')
    anim(f'tl.call(()=>{{document.getElementById("{i}t").textContent="SUBSCRIBED ✓"}},null,{L(t0 + 1.6)})')
    anim(f'tl.to("#{i}",{{background:"#2a2b30",duration:0.2}},{L(t0 + 1.6)})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-20,duration:0.4}},{L(t0 + dur - 0.45)})')
    cue(t0 + 1.6, "click", 0.7)


def end_card(t0, t1):
    bg(t0, t1, "ink")
    i = nid("ec")
    add(f'<div class="clip endc" {ca(t0, t1 - t0)} style="z-index:{z(5)}" id="{i}"><img src="../media/logo.png"><div class="ec-sub">Subscribe for more cricket stories.</div></div>')
    enter(f"#{i}", t0 + 0.1, "pop", 0.6)
    cue(t0 + 0.1, "boom", 0.6)


# ----------------------------------------------------------------------------- subtitles (small, clean, bottom)

def subtitles(c0, c1):
    for ln in LINES:
        if ln["end"] <= c0 or ln["start"] >= c1:
            continue
        ws = ln["words"]
        pieces, cur = [], []
        for w in ws:
            if cur and len(" ".join(x[0] for x in cur + [w])) > 66:
                pieces.append(cur)
                cur = [w]
            else:
                cur.append(w)
            if w[0].endswith((".", "?", "!")) and len(" ".join(x[0] for x in cur)) > 24:
                pieces.append(cur)
                cur = []
        if cur:
            pieces.append(cur)
        while len(pieces) > 1 and len(" ".join(x[0] for x in pieces[-1])) < 22:
            tail = pieces.pop()
            pieces[-1] = pieces[-1] + tail
        for k in range(len(pieces) - 1, 0, -1):
            if len(" ".join(x[0] for x in pieces[k - 1])) < 22:
                nxt = pieces.pop(k)
                pieces[k - 1] = pieces[k - 1] + nxt
        for k, p in enumerate(pieces):
            a = p[0][1]
            b = pieces[k + 1][0][1] if k + 1 < len(pieces) else min(ln["end"] + 0.25, NEXT.get(ln["id"], 1e9) - 0.02)
            a, b = max(a, c0), min(b, c1)
            if b - a > 0.1:
                add(f'<div class="clip subt" {ca(a, b - a)} style="z-index:900"><span>{esc(" ".join(x[0] for x in p))}</span></div>')


# ----------------------------------------------------------------------------- the edit

def side(name, a, b, at=None, pos="right", mode="ink", label=None, desc=None, w=800, maxh=700, cy=480, style=None, rot=None, dim=None, bw=False):
    """Photo on one side of the frame (the words take the other side)."""
    cx = 1390 if pos == "right" else 530
    r = rot if rot is not None else (2.5 if pos == "right" else -2.5)
    return pola(name, a, b, a + 0.05 if at is None else at, cx, cy, w, mode, label, desc, rot=r, maxh=maxh, style=style, dim=dim, bw=bw)


def TX(a, b, items, mode, pos="left", top=None):
    """Words beside a side photo."""
    x, width = (130, 840) if pos == "left" else (990, 820)
    return words(a, b, items, mode, x=x, width=width, top=top)


def TVL(name, a, b, mode, source, vin=0.0, pos="50% 40%", zoom=1.0, cx=650, w=1200):
    return tvclip(name, a, b, cx, 520, w, mode, source, vin=vin, pos=pos, zoom=zoom)


def scenes():
    S = []

    def sc(t, mode, f):
        S.append((t, mode, f))

    # 1 — the hook ------------------------------------------------------------------------------------------
    sc(0.0, "ink", lambda a, b: (TVL("ahm_raise", a, b, "ink", "IND v SL · 3RD ODI · AHMEDABAD · 19 DEC 2026", pos="50% 62%"),
                                words(a, b, [("ser", "19 December 2026,", a), ("cap", "AHMEDABAD.", A("a01", "Ahmedabad")),
                                             ("tag", "TARGET  312", A("a01", "312"))], "ink", x=1300, width=560)))
    sc(A("a02"), "paper", lambda a, b: (bignum(a, b, a + 0.1, "172*", "SHUBMAN GILL", "paper", x=180, size=280, lead="At one end,"),
                                       tvclip("ahm_gill", a, b, 1250, 480, 1120, "paper", "GILL'S HUNDRED · AHMEDABAD 2026", pos="50% 70%"),
                                       words(a, b, [("tag", "STAND · 273", A("a03", "Kohli"))], "paper", x=180, width=600, top=860)))
    sc(A("a03", "India"), "ink", lambda a, b: (TX(a, b, [("ser", "India win by", a), ("cap", "*9* WICKETS.", A("a03", "9"))], "ink"),
                                              side("st:ahm26_18.0", a, b, mode="ink", label="AHMEDABAD", desc="a full house celebrates")))
    sc(A("a03", "88th"), "yel", lambda a, b: (side("kohli26_walkout", a, b, pos="left", mode="yel", label="VIRAT KOHLI", desc="107 not out"),
                                             bignum(a, b, a + 0.05, "88", "INTERNATIONAL CENTURY", "yel", x=1000, size=420, lead="Kohli's")))
    sc(A("a04"), "ink", lambda a, b: (TX(a, b, [("ser", "But the question isn't", a), ("strike", "ANOTHER CENTURY.", (A("a04", "another"), A("a04", "It's"))),
                                                ("ser", "It's whether he can break", A("a04", "break")), ("cap", "THE *BIGGEST* RECORD.", A("a04", "biggest"))], "ink"),
                                     side("L_kohli_cap_glasses", a, b, mode="ink", w=640)))
    sc(A("a05"), "yel", lambda a, b: (side("sachin_raise", a, b, pos="left", mode="yel", label="SACHIN TENDULKAR", desc="the only man with 100", w=460),
                                     bignum(a, b, a + 0.05, "100", "INTERNATIONAL CENTURIES", "yel", x=900, size=420)))
    sc(A("a06"), "paper", lambda a, b: (TX(a, b, [("ser", "A number no batter, it once seemed,", a), ("cap", "WOULD EVEN GET *CLOSE* TO.", A("a06", "close"))], "paper"),
                                       side("L_st_nz_raise", a, b, mode="paper", label="SACHIN", desc="out on his own")))
    sc(A("a07"), "ink", lambda a, b: (pola("L_st_raise_tall", a, b, a, 470, 500, 420, "ink", "SACHIN TENDULKAR", "100 international hundreds", rot=-2),
                                     words(a, b, [("ser", "14 years later,", A("a07", "14")), ("cap", "*12* AWAY.", A("a07", "12"))], "ink", x=900, width=880, top=250),
                                     progress(a, b, A("a07", "one"), 88, "ink", top=600, label="ONE MAN · INTL HUNDREDS", left=900)))
    sc(A("a08"), "paper", lambda a, b: (words(a, b, [("ser", "But there's", a), ("cap", "A *TWIST*.", A("a08", "twist"))], "paper", top=220, width=900),
                                       chips(a, b, [("TESTS", A("a08", "Tests"), "strike"), ("T20Is", A("a08", "T20"), "strike"), ("ODIs ONLY", A("a08", "Only"), "hi")], "paper", top=600),
                                       pola("kohli_test_back", a, b, a + 0.05, 1560, 420, 440, "paper", "NO MORE WHITES", "Tests: retired", rot=3, maxh=520)))
    sc(A("a09"), "yel", lambda a, b: (side("L_kohli_hands", a, b, pos="left", mode="yel", label="VIRAT KOHLI", desc="born 5 November 1988"),
                                     bignum(a, b, a + 0.05, "38", "YEARS OLD", "yel", x=1050, size=420, lead="And he is now")))
    sc(A("a10"), "ink", lambda a, b: (TX(a, b, [("ser", "So,", a), ("cap", "CAN HE REALLY", a + 0.3), ("cap", "REACH *100*?", A("a10", "100"))], "ink"),
                                     side("L_kohli_t20_lookup", a, b, mode="ink")))
    sc(A("a11"), "paper", lambda a, b: (TX(a, b, [("ser", "Or are we fans chasing", a), ("cap", "THE *IMPOSSIBLE*?", A("a11", "impossible"))], "paper", pos="right"),
                                       side("L_kohli_odi_bat_raise", a, b, pos="left", mode="paper")))
    sc(A("a12"), "ink", lambda a, b: (TX(a, b, [("ser", "To answer that,", a), ("cap", "GO BACK TO", A("a12", "back")), ("cap", "*CENTURY NO. 1*.", A("a12", "first"))], "ink"),
                                     side("st:kol09_0.8", a, b, mode="ink", label="2009", desc="where it all began", style="zoom"),
                                     subscribe_chip(a + 0.4)))
    # 2 — where it began ------------------------------------------------------------------------------------
    sc(A("b01"), "ink", lambda a, b: (TVL("kol_bat", a, b, "ink", "IND v SL · 4TH ODI · EDEN GARDENS · 24 DEC 2009", pos="50% 30%"),
                                     words(a, b, [("ser", "24 December 2009,", a), ("cap", "EDEN GARDENS.", A("b01", "Eden")), ("tag", "TARGET  316", A("b01", "316"))], "ink", x=1300, width=560)))
    sc(A("b01", "Sachin"), "paper", lambda a, b: (pola("sachin_helmet", a, b, a, 560, 470, 520, "paper", "SACHIN TENDULKAR", "gone for 8", rot=-3, dim=A("b01", "out")),
                                                 pola("kohli_hobart_fist", a, b, A("b01", "out"), 1360, 470, 560, "paper", "VIRAT KOHLI", "aged 21", rot=3)))
    sc(A("b02"), "ink", lambda a, b: (TX(a, b, [("ser", "Nobody knew then that this boy would", a), ("cap", "CHALLENGE *SACHIN'S*", A("b02", "challenge")), ("cap", "BIGGEST RECORDS.", A("b02", "biggest"))], "ink"),
                                     side("st:kol09_25.5", a, b, mode="ink", label="THE BOY", desc="Kolkata, 2009")))
    sc(A("b03"), "yel", lambda a, b: (tvclip("kol_100", a, b, 600, 500, 1060, "yel", "KOHLI · MAIDEN ODI HUNDRED · 2009", pos="50% 30%"),
                                     bignum(a, b, a + 0.3, "107", "OFF 114 BALLS", "yel", x=1200, size=320, lead="His first ODI hundred:")))
    sc(A("b04"), "paper", lambda a, b: (pola("gambhir", a, b, a, 520, 470, 380, "paper", "GAUTAM GAMBHIR", "150 at the other end", rot=-3),
                                       words(a, b, [("tag", "PLAYER OF THE MATCH", A("b04", "Player")), ("ser", "…but he", A("b04", "shared")), ("cap", "*SHARED* IT", A("b04", "shared")),
                                                    ("cap", "WITH KOHLI.", A("b04", "Kohli"))], "paper", x=900, width=900)))
    sc(A("b05"), "ink", lambda a, b: (TX(a, b, [("ser", "Imagine: a first ODI hundred,", a), ("ser", "and a career that would be compared with", A("b05", "career")),
                                                ("big", "THE *GREATEST*.", A("b05", "greatest"))], "ink"),
                                     side("st:kol09_44.6", a, b, mode="ink", label="THE MAIDEN HUNDRED", desc="congratulated by Sri Lanka")))
    sc(A("b06"), "paper", lambda a, b: (pola("kohli_2012", a, b, a, 520, 450, 680, "paper", "2009", "1st international hundred: 107", rot=-3),
                                       pola("kohli26_follow", a, b, A("b06", "17"), 1400, 450, 680, "paper", "2026", "88th international hundred: 107", rot=3),
                                       words(a, b, [("big", "107", A("b06", "107", 2))], "paper", x=760, width=400, align="center", top=360)))
    sc(A("b07"), "ink", lambda a, b: (TX(a, b, [("cap", "SAME OPPONENT.", a), ("cap", "SAME FORMAT.", A("b07", "format")), ("ser", "and between them, one of the most", A("b07", "between")),
                                                ("cap", "*EXTRAORDINARY* JOURNEYS.", A("b07", "extraordinary"))], "ink", pos="right"),
                                     side("st:ahm26_9.5", a, b, pos="left", mode="ink", label="v SRI LANKA", desc="17 years later, Ahmedabad")))
    # 3 — Sachin's 100th ------------------------------------------------------------------------------------
    sc(A("c01"), "paper", lambda a, b: (TX(a, b, [("ser", "To understand the pressure of 100,", a), ("cap", "UNDERSTAND", A("c01", "understand", 2)), ("cap", "*SACHIN*.", A("c01", "Sachin"))], "paper"),
                                       side("sachin_lookup", a, b, mode="paper", w=620)))
    sc(A("c02"), "ink", lambda a, b: (side("L_sachin_drive", a, b, pos="left", mode="ink", label="SACHIN TENDULKAR", desc="World Cup 2011", w=480),
                                     words(a, b, [("ser", "World Cup,", a), ("cap", "12 MARCH 2011.", a + 0.2)], "ink", x=900, width=960, top=170),
                                     bignum(a, b, A("c02", "99th"), "99", "INTERNATIONAL HUNDREDS", "ink", x=1000, size=300, top=420, lead="v South Africa, Nagpur")))
    sc(A("c03"), "paper", lambda a, b: (TX(a, b, [("ser", "The whole country felt", a), ("cap", "THE 100TH WAS", A("c03", "100th")), ("cap", "*AROUND THE CORNER*.", A("c03", "corner"))], "paper", pos="right"),
                                       side("L_sachin_99", a, b, pos="left", mode="paper", label="ONE TO GO", desc="99 and counting")))
    sc(A("c04"), "ink", lambda a, b: (pola("wc2011", a, b, a, 560, 500, 440, "ink", "WORLD CUP 2011", "carried on their shoulders", rot=-3),
                                     words(a, b, [("ser", "But even after the World Cup,", A("c04", "even")), ("cap", "NO *100TH*.", A("c04", "didn't"))], "ink", x=980, width=820)))
    sc(A("c05"), "paper", lambda a, b: (pola("sachin_dejected", a, b, A("c05", "November"), 450, 500, 360, "paper", "WANKHEDE · NOV 2011", "out for 94", rot=-3),
                                       rows(a, b, [("ENGLAND TOUR", a + 0.1, "x", False), ("AUSTRALIA TOUR", A("c05", "Australia"), "x", False),
                                                   ("v WEST INDIES · *94*", A("c05", "94"), "x", True)], "paper", x=900, top=330)))
    sc(A("c06"), "ink", lambda a, b: (TX(a, b, [("ser", "The whole stadium", a), ("big", "WAS *WAITING*.", A("c06", "waiting"))], "ink"),
                                     side("L_sachin_bat", a, b, mode="ink", label="EVERY BALL", desc="a nation holding its breath")))
    sc(A("c07"), "paper", lambda a, b: (words(a, b, [("ser", "Every innings, one question:", A("c07", "every", 2)), ("big", "*TODAY*?", A("c07", "today"))], "paper", width=900, top=200),
                                       chips(a, b, [("PRESSURE ↑", A("c07", "pressure"), "plain"), ("HEADLINES", A("c07", "headlines"), "plain")], "paper", top=700, x=150),
                                       side("L_st_nz_tall", a, b, mode="paper")))
    sc(A("c08"), "ink", lambda a, b: (tv("sachin_100", a, b, 650, 520, 1200, "ink", "BAN v IND · ASIA CUP · MIRPUR · 16 MAR 2012"),
                                     words(a, b, [("ser", "Finally,", a), ("cap", "MIRPUR.", A("c08", "Mirpur")), ("big", "*100*.", A("c08", "100th"))], "ink", x=1300, width=560)))
    sc(A("c09"), "yel", lambda a, b: calendar(a, b, "99th", "100th", a + 0.6, "yel"))
    sc(A("c10"), "paper", lambda a, b: (TX(a, b, [("ser", "And here's", a), ("big", "A *COINCIDENCE*.", A("c10", "coincidence"))], "paper"),
                                       side("st:mir183_0.4", a, b, mode="paper", label="v PAKISTAN", desc="Mirpur, 2 days later")))
    sc(A("c10", "Just"), "ink", lambda a, b: (TVL("mir_100", a, b, "ink", "IND v PAK · ASIA CUP · MIRPUR · 18 MAR 2012", pos="50% 35%"),
                                             words(a, b, [("ser", "Just 2 days later,", a), ("num", "183", A("c10", "183"))], "ink", x=1300, width=560)))
    sc(A("c11"), "paper", lambda a, b: (tvclip("mir_sachin", a, b, 620, 500, 1120, "paper", "SACHIN & KOHLI · MIRPUR 2012 · SACHIN'S LAST ODI", pos="50% 35%"),
                                       words(a, b, [("tag", "TARGET  330", A("c11", "330")), ("ser", "Kohli showed the world", A("c11", "showed")), ("cap", "THE *NEXT*", A("c11", "next")),
                                                    ("cap", "SUPERSTAR.", A("c11", "superstar"))], "paper", x=1240, width=620)))
    # 4 — Kohli's own drought -------------------------------------------------------------------------------
    sc(A("d01"), "ink", lambda a, b: (words(a, b, [("ser", "Scoring a century and waiting for one", a)], "ink", top=230, width=1000),
                                     chips(a, b, [("SCORING", A("d01", "scoring"), "plain"), ("≠", A("d01", "waiting"), "plain"), ("WAITING", A("d01", "waiting"), "hi")], "ink", top=480, x=150),
                                     side("L_kohli_test_lookup", a, b, mode="ink", w=560)))
    sc(A("d02"), "paper", lambda a, b: (TVL("k70", a, b, "paper", "IND v BAN · PINK-BALL TEST · KOLKATA · 23 NOV 2019", zoom=1.14),
                                       bignum(a, b, A("d03"), "70", "INTERNATIONAL HUNDREDS", "paper", x=1260, size=340)))
    sc(A("d03", "No"), "ink", lambda a, b: (TX(a, b, [("ser", "No one imagined the next would take", a), ("big", "ALMOST *3 YEARS*.", A("d03", "3"))], "ink"),
                                           side("st:kol70_23.5", a, b, mode="ink", label="THE 70TH", desc="Kolkata, November 2019")))
    sc(A("d04"), "paper", lambda a, b: (pola("kohli_bw", a, b, a, 560, 500, 640, "paper", rot=-2, bw=True),
                                       rows(a, b, [("CAPTAINCY", A("d04", "captaincy"), "x", False), ("FORM", A("d04", "form"), "x", False), ("CRITICS ↑", A("d04", "critics"), "", False)], "paper", x=1100, top=360, width=700)))
    sc(A("d05"), "ink", lambda a, b: (words(a, b, [("ser", "Once, a century every other match.", a), ("ser", "Now, even", A("d05", "found")), ("cap", "70 → 71", A("d05", "70"))], "ink", top=170, width=1000),
                                     pola("L_k16_bat_helmet", a, b, a + 0.05, 1540, 330, 460, "ink", "2016–2019", "a hundred every other match", rot=3, maxh=360),
                                     road(a, b, a + 0.4, "ink", 70, 71, "THE LONGEST GAP", top=780)))
    sc(A("d06"), "paper", lambda a, b: (TVL("ac_100", a, b, "paper", "ASIA CUP · IND v AFG · DUBAI · 8 SEP 2022", pos="50% 25%"),
                                       words(a, b, [("ser", "8 September 2022,", a), ("tag", "T20 INTERNATIONAL", A("d06", "T20")), ("ser", "off 61 balls,", A("d06", "61")),
                                                    ("num", "122*", A("d06", "122"))], "paper", x=1300, width=560)))
    sc(A("d07"), "yel", lambda a, b: (side("st:ac22_15.6", a, b, pos="left", mode="yel", label="THE RING KISS", desc="Dubai, 8 Sep 2022"),
                                     bignum(a, b, a + 0.05, "71", "INTERNATIONAL HUNDRED", "yel", x=1080, size=440)))
    sc(A("d08"), "ink", lambda a, b: (side("st:ac22_12.8", a, b, pos="left", mode="ink", label="THE WAIT ENDS", desc="bat raised, helmet off"),
                                     bignum(a, b, a + 0.05, "1,020", "DAYS OF WAITING", "ink", x=920, size=330, comma=True, lead="after")))
    sc(A("d09"), "paper", lambda a, b: (words(a, b, [("ser", "If 70 → 71 took that long,", a), ("cap", "88 → 100 WON'T BE", A("d09", "88")), ("cap", "*SIMPLE*.", A("d09", "simple"))], "paper", top=150, width=1100),
                                       pola("L_k_mcg_back", a, b, a + 0.05, 1560, 330, 320, "paper", "THE ROAD AHEAD", rot=3, maxh=420),
                                       road(a, b, A("d09", "road"), "paper", top=800)))
    # 5 — Sachin's record, in front of Sachin --------------------------------------------------------------
    sc(A("e01"), "ink", lambda a, b: (TX(a, b, [("ser", "But in 2023, Kohli did", a), ("big", "THE *IMPOSSIBLE*.", A("e01", "impossible"))], "ink"),
                                     side("st:wc23_6.2", a, b, mode="ink", label="WORLD CUP 2023", desc="Wankhede, Mumbai")))
    sc(A("e02"), "paper", lambda a, b: (TVL("wc_50", a, b, "paper", "WORLD CUP SEMI-FINAL · IND v NZ · WANKHEDE · 15 NOV 2023", cx=620, w=1140),
                                       words(a, b, [("ser", "15 November 2023,", a), ("cap", "WANKHEDE.", A("e02", "Wankhede"))], "paper", x=1300, width=560, top=200),
                                       pola("st:wc23_20.6", a, b, A("e02", "Sachin"), 1520, 640, 420, "paper", "IN THE STANDS", "Sachin Tendulkar", rot=3, maxh=300)))
    sc(A("e03"), "yel", lambda a, b: (side("st:wc23_22.3", a, b, pos="left", mode="yel", label="117 v NEW ZEALAND", desc="the record breaks"),
                                     bignum(a, b, A("e03", "50th"), "50", "ODI HUNDREDS", "yel", x=1080, size=440)))
    sc(A("e04"), "ink", lambda a, b: (tiles(a, A("e04", "beautiful"), [("SACHIN", "49", a + 0.1, "", 0), ("KOHLI", "50", A("e04", "past"), "", 0)], "ink", top=330),
                                     words(a, A("e04", "beautiful"), [("tag", "ODI HUNDREDS", a)], "ink", top=230, align="center"),
                                     pola("L_st_odi_2003", a, A("e04", "beautiful"), a + 0.05, 300, 540, 440, "ink", rot=-4, maxh=540),
                                     pola("st:wc23_24.3", a, A("e04", "beautiful"), A("e04", "past"), 1620, 540, 440, "ink", rot=4, maxh=540)))
    sc(A("e04", "beautiful"), "paper", lambda a, b: (pola("kohli_wank_bow", a, b, a + 0.1, 760, 480, 980, "paper", "THE BOW", "Kohli to Sachin, Wankhede 2023", rot=-1),
                                                    words(a, b, [("cap", "*BOWED*.", A("e04", "bowed"))], "paper", x=1430, width=420, top=420)))
    sc(A("e05"), "ink", lambda a, b: (TX(a, b, [("strike", "JUST A RECORD.", (a, A("e05", "It", 2))), ("ser", "One generation's", A("e05", "generation")), ("big", "*TRIBUTE*.", A("e05", "tribute"))], "ink"),
                                     tvclip("wc_sachin", a, b, 1380, 500, 900, "ink", "SACHIN APPLAUDS · WANKHEDE 2023", pos="50% 30%")))
    sc(A("e06"), "paper", lambda a, b: (words(a, b, [("ser", "Now, Sachin's biggest record:", a)], "paper", top=260, width=1000),
                                       pola("sachin_young", a, b, a + 0.05, 1560, 300, 380, "paper", rot=3, maxh=330),
                                       progress(a, b, A("e06", "100"), 88, "paper", top=620, label="100 INTERNATIONAL HUNDREDS")))
    # 6 — only one format left -----------------------------------------------------------------------------
    sc(A("f01"), "ink", lambda a, b: (TX(a, b, [("ser", "And this is where", a), ("big", "THE MATHS GETS *HARD*.", A("f01", "hard"))], "ink"),
                                     side("L_kohli_odi_helmet_bat", a, b, mode="ink")))
    sc(A("f01", "June"), "paper", lambda a, b: (words(a, b, [("tag", "WHAT'S LEFT", a)], "paper", top=200, align="center"),
                                               tiles(a, b, [("T20Is", "1", a + 0.1, "RETIRED", A("f01", "retired")), ("TESTS", "30", a + 0.25, "RETIRED", A("f02", "goodbye")),
                                                            ("ODIs", "57", a + 0.4, "", 0)], "paper", top=320, total=("88", A("f05"))),
                                               chips(A("f02", "only"), b, [("ONLY ODIs LEFT", A("f02", "only"), "hi")], "paper", top=840, x=740)))
    sc(A("f05", "12"), "yel", lambda a, b: (TX(a, b, [("cap", "88 + *12* = 100", a), ("ser", "to equal Sachin", a + 0.3), ("cap", "88 + *13* = 101", A("f05", "13")), ("ser", "to beat him", A("f05", "13"))], "yel"),
                                           side("L_kohli_point_wc", a, b, mode="yel")))
    sc(A("f06"), "ink", lambda a, b: (tiles(a, b, [("KOHLI · ODI", "57", a, "", 0), ("SACHIN · ODI", "49", a + 0.2, "", 0), ("KOHLI · ALL", "88", A("f06", "overall"), "", 0),
                                                   ("SACHIN · ALL", "100", A("f06", "overall") + 0.2, "", 0)], "ink", top=380),
                                     words(a, b, [("tag", "HUNDREDS", a)], "ink", top=260, align="center")))
    # 7 — is he still the same player? -----------------------------------------------------------------------
    sc(A("g01"), "paper", lambda a, b: (TX(a, b, [("ser", "Now,", a), ("big", "AN *UNCOMFORTABLE*", a + 0.4), ("big", "QUESTION.", a + 0.8)], "paper"),
                                       side("L_kohli_2023_hands", a, b, mode="paper")))
    sc(A("g02"), "ink", lambda a, b: (pola("kohli_star", a, b, a, 520, 470, 720, "ink", "2016–2019", "centuries on repeat", rot=-3),
                                     pola("kohli_lookup", a, b, A("g02", "Kohli", 2), 1400, 470, 600, "ink", "TODAY", "38 years old", rot=3),
                                     words(a, b, [("big", "?", A("g02", "2019"))], "ink", x=760, width=400, align="center", top=360)))
    sc(A("g03"), "paper", lambda a, b: (TX(a, b, [("ser", "The years when centuries became", a), ("big", "*ROUTINE*.", A("g03", "routine")), ("ser", "2018, v West Indies:", A("g03", "2018")),
                                                  ("cap", "3 IN A ROW.", A("g03", "row"))], "paper"),
                                       side("L_k16_pune", a, b, mode="paper", label="PUNE · OCT 2018", desc="the 3rd in a row")))
    sc(A("g04"), "ink", lambda a, b: (words(a, b, [("tag", "v WEST INDIES · OCTOBER 2018", a)], "ink", top=230, align="center"),
                                     tiles(a, b, [("GUWAHATI", "140", A("g04", "140"), "", 0), ("VISAKHAPATNAM", "157*", A("g04", "157"), "", 0), ("PUNE", "107", A("g04", "107"), "", 0)], "ink", top=340,
                                           total=("3 IN 3", A("g04", "3")))))
    sc(A("g05"), "paper", lambda a, b: (TX(a, b, [("ser", "That's the standard", a), ("cap", "FANS STILL *EXPECT*.", A("g05", "fans"))], "paper", pos="right"),
                                       side("L_kohli_odi_celebrate_wide", a, b, pos="left", mode="paper", w=640)))
    sc(A("g06"), "ink", lambda a, b: (TX(a, b, [("ser", "The most dangerous thing in cricket:", a), ("big", "PAST ≠ *FUTURE*.", A("g06", "past"))], "ink"),
                                     side("L_k16_raise", a, b, mode="ink", label="THE PAST", desc="2016")))
    sc(A("g06", "Kohli"), "paper", lambda a, b: (pola("kohli_dubai", a, b, a, 520, 490, 420, "paper", "STILL WORLD-CLASS", "Dubai, 2025", rot=-3),
                                                words(a, b, [("ser", "But world-class alone", A("g06", "But")), ("cap", "WON'T GET HIM", A("g06", "won't")), ("cap", "TO *100*.", A("g06", "100"))], "paper", x=950, width=860)))
    sc(A("g07"), "ink", lambda a, b: (words(a, b, [("tag", "TO GET TO 100", a)], "ink", x=980, width=800, top=240),
                                     checklist(a, b, [("Keep converting starts", A("g07", "converting")), ("Stay fit", A("g07", "fit")), ("Keep getting games", A("g07", "games"))], "ink", x=980, top=340),
                                     pola("kohli_arms", a, b, a, 500, 500, 560, "ink", rot=-2)))
    # 8 — an innings bigger than 100 ---------------------------------------------------------------------------
    sc(A("h01"), "paper", lambda a, b: (TX(a, b, [("ser", "Should greatness be measured", a), ("big", "ONLY IN *CENTURIES*?", A("h01", "centuries"))], "paper"),
                                       side("L_kohli_fists_wc", a, b, mode="paper", w=640)))
    sc(A("h02"), "ink", lambda a, b: (TVL("mcg_six", a, b, "ink", "T20 WORLD CUP · IND v PAK · MCG · 23 OCT 2022", pos="50% 30%"),
                                     words(a, b, [("ser", "23 October 2022,", a), ("cap", "MELBOURNE.", A("h02", "Melbourne")), ("tag", "IND v PAK", A("h02", "Pakistan"))], "ink", x=1300, width=560)))
    sc(A("h03"), "yel", lambda a, b: (side("L_kohli_mcg_helmet", a, b, pos="left", mode="yel", label="MCG · 2022", desc="the top order gone"),
                                     bignum(a, b, A("h03", "31"), "31/4", "CHASING 160", "yel", x=1000, size=400, count=False, lead="India were")))
    sc(A("h04"), "paper", lambda a, b: (pola("kohli_mcg_roar", a, b, a, 560, 490, 680, "paper", rot=-2),
                                       words(a, b, [("ser", "Pakistan in control.", a), ("ser", "Then, the innings", A("h04", "then")), ("cap", "FANS MAY *NEVER*", A("h04", "never")), ("cap", "FORGET.", A("h04", "forget"))], "paper", x=1020, width=800)))
    sc(A("h05"), "ink", lambda a, b: (balls(a, b, [("•", a + 0.1, False), ("1", a + 0.2, False), ("1", a + 0.3, False), ("2", a + 0.4, False),
                                                    ("6", A("h05", "sixes"), True), ("6", A("h05", "sixes") + 0.35, True)], "ink", top=130, label="HARIS RAUF · 19TH OVER"),
                                     tvclip("mcg_end", a, b, 580, 650, 940, "ink", "KOHLI · 82* · MCG 2022", pos="50% 30%"),
                                     bignum(a, b, A("h05", "82"), "82*", "KOHLI · NOT OUT", "ink", x=1150, size=260, count=True, top=470)))
    sc(A("h06"), "paper", lambda a, b: (TX(a, b, [("cap", "INDIA WON.", a), ("strike", "A CENTURY.", (A("h06", "It"), A("h06", "wasn't"))), ("ser", "but its impact was", A("h06", "impact")),
                                                  ("cap", "*BIGGER*.", A("h06", "bigger"))], "paper"),
                                       side("st:mcg22_57.5", a, b, mode="paper", label="82 NOT OUT", desc="bigger than a hundred")))
    sc(A("h06", "100", 2), "yel", lambda a, b: (TX(a, b, [("ser", "100 hundreds is extraordinary.", a), ("ser", "But Kohli's greatness", A("h06", "greatness")), ("big", "ISN'T A *NUMBER*.", A("h06", "number"))], "yel", pos="right"),
                                               side("mcg_wave", a, b, pos="left", mode="yel", label="THE MCG", desc="a night fans never forget")))
    # 9 — the real challenge -----------------------------------------------------------------------------------
    sc(A("i01"), "ink", lambda a, b: (words(a, b, [("ser", "Back to", a), ("cap", "THE *REAL* QUESTION.", A("i01", "real")), ("ser", "time for 12 more?", A("i01", "time"))], "ink", top=150, width=1100),
                                     pola("L_kohli_oppo_roar", a, b, a + 0.05, 1540, 320, 480, "ink", rot=3, maxh=360),
                                     road(a, b, A("i01", "12"), "ink", top=800)))
    sc(A("i02"), "paper", lambda a, b: (chips(a, b, [("ODIs ONLY", a + 0.1, "hi"), ("2027 WORLD CUP →", A("i02", "2027"), "plain")], "paper", top=300, x=150),
                                       pola("L_wc2027_launch", a, b, A("i02", "2027"), 1300, 560, 900, "paper", "WORLD CUP 2027", "South Africa · Zimbabwe · Namibia", rot=2, maxh=480)))
    sc(A("i03"), "ink", lambda a, b: (words(a, b, [("ser", "Not every series gives a chance at 100.", a)], "ink", top=200, width=1000),
                                     chips(a, b, [("TOUGH CONDITIONS", A("i03", "conditions"), "plain"), ("BETTER OPPOSITION", A("i03", "opposition"), "plain"),
                                                  ("A 50 OR 70 WILL DO", A("i03", "50"), "hi")], "ink", top=420, x=150),
                                     side("L_k_odi_drive", a, b, mode="ink", w=560, cy=560)))
    sc(A("i04"), "paper", lambda a, b: (side("L_k_test_sky", a, b, pos="left", mode="paper", label="AGE 38", desc="it can't be ignored"),
                                       words(a, b, [("num", "38", a + 0.1), ("ser", "Playing at 38,", A("i04", "Playing")), ("ser", "and performing for years more:", A("i04", "performing")),
                                                    ("cap", "*TWO* CHALLENGES.", A("i04", "two"))], "paper", x=900, width=900)))
    sc(A("i05"), "ink", lambda a, b: (pola("kohli_ct_walk", a, b, a, 560, 490, 760, "ink", rot=-2),
                                     bignum(a, b, A("i05", "57"), "57", "ODI CENTURIES", "ink", x=1200, size=340, lead="In his favour:")))
    sc(A("i06"), "paper", lambda a, b: (TX(a, b, [("ser", "Extraordinary in chases,", a), ("ser", "and a hunger you can still see:", A("i06", "hunger")), ("big", "THE *HUNGER*.", A("i06", "still"))], "paper"),
                                       side("L_kohli_test_roar", a, b, mode="paper")))
    sc(A("i07"), "ink", lambda a, b: (TVL("ahm_walk", a, b, "ink", "IND v SL · AHMEDABAD · 19 DEC 2026", pos="50% 60%"),
                                     words(a, b, [("ser", "The latest example:", a), ("num", "107*", A("i07", "107")), ("tag", "v SRI LANKA", A("i07", "Sri"))], "ink", x=1300, width=560)))
    sc(A("i08"), "paper", lambda a, b: (words(a, b, [("strike", "MOST AGGRESSIVE.", (a, A("i08", "But"))), ("ser", "But it had", A("i08", "But"))], "paper", x=150, width=800),
                                       checklist(a, b, [("Maturity", A("i08", "maturity")), ("Game awareness", A("i08", "awareness")), ("Building a partnership", A("i08", "partnership"))], "paper", x=1000, top=380)))
    sc(A("i09"), "yel", lambda a, b: (TX(a, b, [("strike", "100 OFF 100 BALLS.", (a, A("i09", "It's"))), ("ser", "Greatness is", A("i09", "It's")), ("big", "TAKING THE TEAM", A("i09", "taking")),
                                                ("big", "*OVER THE LINE*.", A("i09", "line"))], "yel"),
                                     side("L_k_mohali_knees", a, b, mode="yel", label="MOHALI 2016", desc="chase done, team home", w=640)))
    # 10 — the two 107s ----------------------------------------------------------------------------------------
    sc(A("j01"), "ink", lambda a, b: (words(a, b, [("ser", "Kolkata 2009. Ahmedabad 2026.", a), ("big", "107 · 107", a + 0.6)], "ink", top=400, align="center"),
                                     pola("st:kol09_28.3", a, b, a + 0.05, 260, 300, 380, "ink", rot=-5, maxh=300),
                                     pola("st:ahm26_14.6", a, b, a + 0.2, 1660, 300, 380, "ink", rot=5, maxh=300)))
    sc(A("j01", "look"), "paper", lambda a, b: (pola("kohli_roar_young", a, b, a + 0.1, 520, 470, 720, "paper", "21 YEARS OLD", "the first 107", rot=-3),
                                               pola("kohli_celebrate", a, b, A("j02"), 1400, 470, 720, "paper", "38 YEARS OLD", "the hunger is the same", rot=3),
                                               words(a, b, [("ser", "the difference", a)], "paper", x=760, width=400, align="center", top=880)))
    sc(A("j03"), "ink", lambda a, b: (TX(a, b, [("ser", "One told the world:", a), ("cap", "A NEW *SUPERSTAR*.", A("j03", "superstar")), ("ser", "The other:", A("j03", "other")),
                                                ("cap", "THE *HUNGER* STAYS.", A("j03", "hunger"))], "ink"),
                                     side("st:mir183_46.5", a, b, mode="ink", label="THE SUPERSTAR", desc="Mirpur, 2012")))
    sc(A("j04"), "paper", lambda a, b: (tiles(a, b, [("YEARS", "17", a + 0.1, "", 0), ("INTL HUNDREDS", "88", A("j04", "88"), "", 0), ("ODI HUNDREDS", "57", A("j04", "57"), "", 0)], "paper", top=220),
                                       progress(a, b, A("j04", "number"), 88, "paper", top=700, label="STILL AHEAD: 100")))
    # 11 — the final question ----------------------------------------------------------------------------------
    sc(A("k01"), "yel", lambda a, b: (TX(a, b, [("ser", "So,", a), ("big", "CAN HE REACH", a + 0.3), ("big", "*100*?", A("k01", "100"))], "yel"),
                                     side("st:ac22_0.3", a, b, mode="yel", style="zoom")))
    sc(A("k02"), "ink", lambda a, b: (words(a, b, [("cap", "NOT IMPOSSIBLE.", A("k02", "impossible")), ("cap", "NOT *EASY*.", A("k02", "easy"))], "ink", top=230, width=1000),
                                     chips(a, b, [("12 MORE", A("k02", "12"), "hi"), ("ODIs ONLY", A("k02", "only"), "plain")], "ink", top=640, x=150),
                                     side("L_kohli_ac22_helmet", a, b, mode="ink", w=640)))
    sc(A("k03"), "paper", lambda a, b: (checklist(a, A("k03", "But"), [("Fitness", A("k03", "fitness")), ("Form", A("k03", "form")), ("Consistency", A("k03", "consistency"))], "paper", x=1000, top=330),
                                       side("L_kohli_kiss2", a, A("k03", "But"), pos="left", mode="paper")))
    sc(A("k03", "But"), "ink", lambda a, b: (TX(a, b, [("ser", "And if he doesn't get there,", a), ("big", "LESS *GREAT*?", A("k03", "great"))], "ink"),
                                            side("L_kohli_trophy_kiss", a, b, mode="ink")))
    sc(A("k04"), "paper", lambda a, b: (words(a, b, [("big", "*NOT AT ALL*.", a)], "paper", top=110, align="center"),
                                       pola("sachin_trophy", a, b, A("k04", "Sachin's"), 560, 600, 380, "paper", "A MONUMENT", "Sachin's 100 hundreds", rot=-3, maxh=520),
                                       pola("kohli_byjus", a, b, A("k04", "Kohli"), 1360, 600, 620, "paper", "MORE THAN A NUMBER", "Kohli's career", rot=3, maxh=520)))
    sc(A("k05"), "ink", lambda a, b: (words(a, b, [("ser", "But imagine. One day…", a)], "ink", top=170, align="center"), scoreboard(a, b, A("k05", "scoreboard"), "ink"),
                                     pola("st:ac22_10.5", a, b, a + 0.1, 290, 560, 360, "ink", rot=-4, maxh=440),
                                     pola("L_kohli_mcg_fist", a, b, a + 0.3, 1630, 560, 360, "ink", rot=4, maxh=440)))
    sc(A("k06"), "paper", lambda a, b: (TX(a, b, [("strike", "JUST A RECORD.", (a, A("k06", "It", 2))), ("ser", "the final chapter of", A("k06", "final")), ("big", "A *17-YEAR* JOURNEY.", A("k06", "17"))], "paper"),
                                       side("st:kol70_19.5", a, b, mode="paper", label="17 YEARS", desc="and still smiling")))
    sc(A("k07"), "ink", lambda a, b: (pola("kohli_hobart_jump", a, b, a, 560, 480, 760, "ink", "THE BOY", "who idolised Sachin", rot=-3),
                                     pola("sachin_delhi_raise", a, b, A("k07", "idol's"), 1400, 480, 500, "ink", "HIS IDOL", "100 hundreds", rot=3)))
    sc(A("k08"), "paper", lambda a, b: (words(a, b, [("ser", "Now it's", a), ("big", "YOUR *CALL*.", a + 0.4)], "paper", top=170, align="center"),
                                       chips(a, b, [("100 ✓", A("k08", "equal"), "hi"), ("88 ✕", A("k08", "88"), "plain")], "paper", top=520, x=760),
                                       pola("L_st_2010_sa", a, b, a + 0.1, 330, 560, 420, "paper", "SACHIN", "100", rot=-4, maxh=420),
                                       pola("st:ac22_6.5", a, b, a + 0.3, 1590, 560, 420, "paper", "KOHLI", "88 and counting", rot=4, maxh=420),
                                       words(a, b, [("tag", "COMMENT YOUR PREDICTION ↓", A("k08", "Tell"))], "paper", top=840, align="center")))
    sc(A("k09"), "ink", lambda a, b: (TX(a, b, [("ser", "If you're a fan of this journey,", a), ("big", "*SUBSCRIBE*.", A("k09", "subscribe"))], "ink"),
                                     side("st:wc23_13.2", a, b, mode="ink")))
    return S


def chunk_bounds(sc, target=150.0):
    bounds, last = [0.0], 0.0
    for t, _, _ in sc[1:]:
        if t - last >= target:
            bounds.append(t)
            last = t
    if TOTAL - bounds[-1] < 40 and len(bounds) > 1:
        bounds.pop()
    return bounds + [TOTAL]


CSS = f"""
@font-face{{font-family:"Anton";src:url(../media/anton.woff2)}}
@font-face{{font-family:"PF";font-style:italic;font-weight:400;src:url(../media/playfair-display-latin-400-italic.woff2)}}
@font-face{{font-family:"PF";font-style:italic;font-weight:700;src:url(../media/playfair-display-latin-700-italic.woff2)}}
@font-face{{font-family:"PF";font-style:normal;font-weight:400;src:url(../media/playfair-display-latin-400-normal.woff2)}}
@font-face{{font-family:"IDisp";font-weight:600;src:url(../media/InterDisplay-SemiBold.otf)}}
@font-face{{font-family:"IDisp";font-weight:800;src:url(../media/InterDisplay-ExtraBold.otf)}}
html,body{{margin:0;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{INK};font-family:"IDisp",system-ui,sans-serif}}
#cam{{position:absolute;inset:-16px;transform-origin:50% 50%}}
#world{{position:absolute;inset:16px}}
.bg{{position:absolute;inset:0;overflow:hidden}}
.bg-ink{{background:radial-gradient(90% 90% at 50% 40%,#1d1e22 0%,{INK} 75%)}}
.bg-paper{{background:radial-gradient(90% 90% at 50% 40%,#fbf9f4 0%,#ece8de 100%)}}
.bg-yel{{background:radial-gradient(90% 90% at 50% 40%,#ffe676 0%,#f6d44a 100%)}}
.bok{{position:absolute;inset:-80px}}
.bok i{{position:absolute;border-radius:50%;filter:blur(3px)}}
.bg-ink .bok i{{background:rgba(255,255,255,.035)}}
.bg-paper .bok i{{background:rgba(20,21,24,.045)}}
.bg-yel .bok i{{background:rgba(255,255,255,.2)}}
.wbox{{position:absolute}}
.exw{{position:absolute;inset:0;pointer-events:none}}
.wstripe{{position:absolute;background:{Y};box-shadow:0 0 30px rgba(254,222,92,.6)}}
.ring2{{position:absolute;top:50%;height:0;pointer-events:none}}
.ring2 i{{position:absolute;left:50%;top:0;width:520px;height:520px;margin:-260px 0 0 -260px;border:6px solid {Y};border-radius:50%}}
.tv-glare{{position:absolute;inset:0;background:linear-gradient(125deg,rgba(255,255,255,.10) 0%,rgba(255,255,255,0) 38%);pointer-events:none}}
.tv-scr{{position:relative}}
.w-ser{{font-family:"PF";font-style:italic;font-size:58px;line-height:1.18}}
.w-cap{{position:relative;display:inline-block;font-family:"Anton";font-size:var(--cap,124px);line-height:1.02;letter-spacing:.005em;text-transform:uppercase}}
.w-strike b{{position:absolute;left:-2%;right:-2%;top:52%;height:12px;background:#e0483e;transform-origin:left;transform:scaleX(0)}}
.w-num{{font-family:"Anton";font-size:300px;line-height:.95}}
.w-tag{{display:inline-block;padding:10px 20px;border-radius:8px;font-family:"IDisp";font-weight:800;font-size:26px;letter-spacing:.2em}}
.tag-ink{{background:{Y};color:{INK}}}
.tag-paper{{background:{INK};color:{Y}}}
.tag-yel{{background:{INK};color:#fff}}
.kY{{color:{Y}}}
.kM{{background:linear-gradient(transparent 58%,{Y} 58%,{Y} 92%,transparent 92%);padding:0 .06em}}
.kW{{background:linear-gradient(transparent 58%,#fff 58%,#fff 92%,transparent 92%);padding:0 .06em}}
.nbox{{position:absolute;top:50%;transform:translateY(-56%)}}
.n-big{{font-family:"Anton";line-height:.95;margin-bottom:18px}}
.credit{{position:absolute;right:46px;bottom:22px;font-size:14px;font-weight:800;letter-spacing:.18em}}
.cr-ink{{color:rgba(255,255,255,.55)}}.cr-paper,.cr-yel{{color:rgba(20,21,24,.55)}}
.pola{{position:absolute}}
.p-card{{background:#fff;padding:14px;box-shadow:0 26px 60px rgba(0,0,0,.35),0 2px 6px rgba(0,0,0,.2)}}
.p-in{{width:100%;height:100%;overflow:hidden}}
.p-in img{{width:100%;height:100%;object-fit:cover;object-position:50% 28%}}
.p-cap{{margin-top:26px;padding-left:6px}}
.p-lab{{font-family:"Anton";font-size:46px;letter-spacing:.02em}}
.p-desc{{font-family:"PF";font-style:italic;font-size:30px;opacity:.85;margin-top:2px}}
.tvset{{position:absolute}}
.tv-bez{{position:relative;background:linear-gradient(180deg,#1c1d21,#0c0c0e);border-radius:20px;padding:20px;box-sizing:border-box;box-shadow:0 30px 80px rgba(0,0,0,.45),inset 0 0 0 2px rgba(255,255,255,.06)}}
.tv-scr{{overflow:hidden;border-radius:6px;background:#000}}
.tv-scr img{{width:100%;height:100%;object-fit:cover;object-position:50% 30%}}
.tv-led{{position:absolute;right:26px;bottom:6px;width:8px;height:8px;border-radius:50%;background:#e0483e}}
.tv-stand{{width:180px;height:26px;margin:0 auto;background:linear-gradient(180deg,#0c0c0e,#26272b);clip-path:polygon(20% 0,80% 0,100% 100%,0 100%)}}
.tv-src{{margin-top:16px;text-align:center;font-size:17px;font-weight:800;letter-spacing:.2em;opacity:.6}}
.tiles{{position:absolute;left:0;right:0;text-align:center}}
.t-row{{display:inline-flex;gap:40px}}
.tile{{position:relative;width:340px;height:330px;border-radius:22px;background:{INK};box-shadow:0 24px 60px rgba(0,0,0,.3);display:flex;flex-direction:column;align-items:center;justify-content:center}}
.t-v{{font-family:"Anton";font-size:170px;line-height:1;color:{Y}}}
.t-l{{margin-top:14px;font-size:24px;font-weight:800;letter-spacing:.2em;color:#fff}}
.t-stamp{{position:absolute;left:40px;right:40px;top:62%;padding:6px 0;border:5px solid #e0483e;color:#e0483e;font-family:"Anton";font-size:52px;letter-spacing:.1em;opacity:0;background:rgba(20,21,24,.85)}}
.t-stamp:empty{{display:none}}
.t-total{{margin-top:44px;font-size:30px;font-weight:800;letter-spacing:.25em}}
.t-total span{{font-family:"Anton";font-size:110px;letter-spacing:0;vertical-align:middle;margin-left:18px}}
.pbar{{position:absolute;left:180px;right:180px}}
.pb-lab{{font-size:24px;font-weight:800;letter-spacing:.22em;margin-bottom:22px}}
.pb-track{{position:relative;height:46px;border-radius:23px}}
.pb-ink{{background:rgba(255,255,255,.1)}}.pb-paper{{background:rgba(20,21,24,.1)}}.pb-yel{{background:rgba(20,21,24,.12)}}
.pb-fill{{position:absolute;left:0;top:0;bottom:0;border-radius:23px;background:{Y};box-shadow:0 0 0 3px {INK} inset}}
.pb-mark{{position:absolute;top:-14px;bottom:-14px;width:4px;background:{INK};display:none}}
.pb-nums{{position:relative;height:120px;margin-top:16px}}
.pb-nums span{{position:absolute;transform:translateX(-50%);font-family:"Anton";font-size:76px}}
.pb-nums .pb-end{{left:100% !important;transform:translateX(24px) !important;top:-98px}}
.pb-nums em{{white-space:nowrap;position:absolute;top:-150px;transform:translateX(-50%);font-style:normal;padding:8px 18px;border-radius:8px;background:#e0483e;color:#fff;font-weight:800;font-size:26px;letter-spacing:.18em}}
.rows{{position:absolute}}
.row{{position:relative;display:flex;align-items:center;gap:26px;font-family:"Anton";font-size:72px;margin-bottom:22px;width:fit-content}}
.row-ink{{color:#fff}}.row-paper,.row-yel{{color:{INK}}}
.r-m{{font-family:"IDisp";font-size:48px;width:64px;height:64px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff}}
.r-x{{background:#e0483e}}.r-ok{{background:#2f9e5b}}
.ring{{position:absolute;right:-26px;top:-14px;width:150px;height:110px;border:6px solid #e0483e;border-radius:50%}}
.cal{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:60px;padding-bottom:120px}}
.c-card{{width:420px;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,.25);text-align:center;padding-bottom:26px}}
.c-top{{background:#e0483e;color:#fff;font-weight:800;font-size:30px;letter-spacing:.2em;padding:18px 0}}
.c-day{{font-family:"Anton";font-size:220px;line-height:1.05;color:{INK}}}
.c-sub{{font-family:"PF";font-style:italic;font-size:40px;color:{INK}}}
.c-arrow{{font-family:"Anton";font-size:120px;color:{INK}}}
.c-days{{position:absolute;bottom:110px;left:0;right:0;text-align:center;font-family:"Anton";font-size:110px;color:{INK}}}
.road{{position:absolute;left:260px;right:260px;height:160px}}
.rd-line{{position:absolute;left:0;right:0;top:60px;height:10px;border-radius:5px;transform-origin:left}}
.rd-ink .rd-line{{background:rgba(255,255,255,.25)}}.rd-paper .rd-line,.rd-yel .rd-line{{background:rgba(20,21,24,.25)}}
.rd-dot{{position:absolute;top:50px;width:30px;height:30px;margin-left:-15px;border-radius:50%;background:#fff;box-shadow:0 0 0 5px {INK} inset}}
.rd-paper .rd-dot{{background:{PAPER}}}
.rd-on{{background:{Y} !important}}
.rd-dot b{{position:absolute;top:44px;left:50%;transform:translateX(-50%);font-family:"Anton";font-size:46px;font-weight:400;white-space:nowrap}}
.rd-ink .rd-dot b{{color:#fff}}.rd-paper .rd-dot b{{color:{INK}}}
.rd-flag{{position:absolute;top:-30px;margin-left:-10px;font-size:64px}}
.rd-man{{position:absolute;left:-14px;top:-40px;width:36px;height:90px;background:{Y};border-radius:18px 18px 8px 8px;box-shadow:0 0 0 4px {INK}}}
.rd-man::before{{content:"";position:absolute;left:4px;top:-34px;width:28px;height:28px;border-radius:50%;background:{Y};box-shadow:0 0 0 4px {INK}}}
.rd-lab{{position:absolute;left:50%;top:-70px;transform:translateX(-50%);padding:10px 22px;border-radius:8px;background:#e0483e;color:#fff;font-weight:800;font-size:28px;letter-spacing:.2em;white-space:nowrap}}
.ck{{position:absolute}}
.ck-row{{display:flex;align-items:center;gap:30px;margin-bottom:34px;font-family:"PF";font-style:italic;font-size:62px}}
.ck-ink .ck-row{{color:#fff}}.ck-paper .ck-row{{color:{INK}}}
.ck-box{{width:74px;height:74px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-style:normal;flex:none}}
.ck-ink .ck-box{{box-shadow:inset 0 0 0 5px rgba(255,255,255,.7)}}.ck-paper .ck-box{{box-shadow:inset 0 0 0 5px {INK}}}
.ck-box b{{font-family:"IDisp";font-size:58px;font-weight:800;color:#2f9e5b}}
.chips{{position:absolute;display:flex;gap:34px;flex-wrap:wrap}}
.chip{{position:relative;padding:34px 48px;border-radius:22px;font-family:"Anton";font-size:84px;line-height:1;box-shadow:0 20px 50px rgba(0,0,0,.25)}}
.chip-ink{{background:#26272c;color:#fff}}.chip-paper,.chip-yel{{background:#fff;color:{INK}}}
.chip-hi{{background:{Y} !important;color:{INK} !important}}
.chip b{{position:absolute;left:8%;right:8%;top:50%;height:10px;background:#e0483e;transform:scaleX(0);transform-origin:left}}
.chip-plain b,.chip-hi b{{display:none}}
.balls{{position:absolute;left:0;right:0;text-align:center}}
.b-row{{display:inline-flex;gap:30px}}
.ball{{width:120px;height:120px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-style:normal;font-family:"Anton";font-size:64px}}
.ball-ink{{background:#2a2b30;color:#fff}}.ball-paper{{background:#fff;color:{INK}}}
.ball-hot{{background:#e0483e !important;color:#fff !important;box-shadow:0 0 40px rgba(224,72,62,.6)}}
.sboard{{position:absolute;left:50%;top:330px;transform:translateX(-50%);padding:24px;border-radius:24px;background:#08090a;box-shadow:0 40px 90px rgba(0,0,0,.6),inset 0 0 0 3px #2a2b30}}
.sb-in{{padding:30px 90px;border-radius:14px;background:repeating-linear-gradient(0deg,#0f1012 0 4px,#121316 4px 8px);text-align:center}}
.sb-name{{font-family:"Anton";font-size:60px;letter-spacing:.12em;color:#e9e2c8}}
.sb-score{{font-family:"Anton";font-size:300px;line-height:1;color:#e9e2c8;font-variant-numeric:tabular-nums}}
.sb-lab{{font-size:24px;font-weight:800;letter-spacing:.24em;color:rgba(233,226,200,.7)}}
.subchip{{position:absolute;right:52px;top:120px;display:flex;align-items:center;gap:12px;padding:14px 24px;border-radius:30px;background:#e62117;color:#fff;font-weight:800;font-size:24px;letter-spacing:.12em;box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.endc{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.endc img{{width:760px}}
.ec-sub{{margin-top:30px;font-family:"PF";font-style:italic;font-size:46px;color:#fff}}
.subt{{position:absolute;left:0;right:0;bottom:30px;text-align:center}}
.subt span{{display:inline-block;max-width:1400px;padding:6px 16px;border-radius:8px;background:rgba(14,15,17,.74);color:#fff;font-size:27px;font-weight:600;line-height:1.3}}
.brand{{position:absolute;right:40px;top:30px;z-index:950;padding:8px 14px;border-radius:10px;background:rgba(20,21,24,.85)}}
.brand img{{width:180px;display:block}}
"""


def page(c0, c1):
    dur = round(c1 - c0, 3)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-width="{W}" data-height="{H}" data-fps="{FPS}" data-duration="{dur}">
<div id="cam"><div id="world">
{chr(10).join(els)}
</div></div>
<div class="brand"><img src="../media/logo.png"></div>
</div>
<script src="../media/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{paused:true}});
{(";" + chr(10)).join(js)};
tl.set({{}},{{}},{dur});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script></body></html>"""


def build():
    shutil.copy(os.path.join(HERE, "..", "doc_video", "node_modules", "gsap", "dist", "gsap.min.js"), os.path.join(MEDIA, "gsap.min.js"))
    shutil.copy(os.path.join(HERE, "..", "kohli_countdown", "assets", "logo.png"), os.path.join(MEDIA, "logo.png"))
    for n in ("SemiBold", "ExtraBold"):
        shutil.copy(f"/usr/share/fonts/opentype/inter/InterDisplay-{n}.otf", os.path.join(MEDIA, f"InterDisplay-{n}.otf"))
    sc = scenes()
    sc.append((round(TL["duration"] + 0.3, 3), "ink", lambda a, b: end_card(a, b)))
    for k in range(1, len(sc)):
        assert sc[k][0] > sc[k - 1][0], f"scene {k} starts before scene {k - 1}: {sc[k][0]} <= {sc[k - 1][0]}"
    bounds = chunk_bounds(sc)
    events.clear()
    chunks = []
    for k in range(len(bounds) - 1):
        c0, c1 = bounds[k], bounds[k + 1]
        els.clear()
        js.clear()
        OFF[0] = c0
        for j, (t, mode, f) in enumerate(sc):
            t1 = sc[j + 1][0] if j + 1 < len(sc) else TOTAL
            if c0 <= t < c1:
                t1 = min(t1, c1)
                SCENE["on"] = False
                bg(t, min(t1 + 0.65, c1), mode, None if t <= c0 + 0.01 else TRANS[j % len(TRANS)])
                SCENE.update(start=t, first=True, ids=[], on=True, txt=TXT_STYLES[j % len(TXT_STYLES)])
                f(t, t1)
                SCENE["on"] = False
                if t1 - t > 1.4 and j + 1 < len(sc):
                    ex = EXITS[j % len(EXITS)]
                    ids = SCENE["ids"]
                    for n, w in enumerate(ids):
                        st = t1 - 0.3 - min(0.12, 0.035 * (len(ids) - 1 - n))
                        anim(f'tl.fromTo("#{w}",{{x:0,y:0,scale:1,opacity:1,filter:"blur(0px)"}},'
                             f'{{...{EXIT_TW[ex]},duration:0.28,ease:"power2.in",immediateRender:false}},{L(st)})')
        subtitles(c0, c1)
        anim(f'tl.fromTo("#cam",{{scale:1.0,x:-4}},{{scale:1.01,x:4,duration:5.0,ease:"sine.inOut",repeat:{int((c1 - c0) / 5) + 1},yoyo:true}},0)')
        d = os.path.join(HF, f"c{k}")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w") as fh:
            fh.write(page(c0, c1))
        chunks.append([round(c0, 3), round(c1, 3)])
        print(f"chunk {k}: {c0:7.2f}-{c1:7.2f}  {len(els)} layers")
    json.dump({"total": TOTAL, "events": sorted(events)}, open(os.path.join(HERE, "out", "events.json"), "w"))
    json.dump(chunks, open(os.path.join(HERE, "out", "chunks.json"), "w"))
    print("scenes whose first element was pulled earlier:", SCENE["late"])
    print(f"doc {TOTAL:.1f}s, {len(sc)} scenes, {len(chunks)} chunks, {len(events)} sfx")


if __name__ == "__main__":
    build()
