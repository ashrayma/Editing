#!/usr/bin/env python3
"""TheCricketLounge reel: Workload Watch, 230 Corollas (Jamieson x Henry). Engine from gambhir_replies.
Old header: Gambhir fired, 3 replies in 3 styles: Shastri savage, Bhogle classy, Gavaskar silent (1080x1920, ~86 s).

    python3 reel_vo.py   ->  out/vo_reel.wav + out/beats.json
    python3 reel.py      ->  reel/index.html + out/reel_soundtrack.wav, then render (see make_reel.sh)

Part 2 of the Gambhir reel. New here: brand-styled X cards (real tweet text) with timed highlights, a "perfect leave"
animation and the 3-style board. Facts: script.md.
"""
import html
import json
import os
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
from soundtrack import WARM, arps, norm, pad, pulse, reverb, section  # noqa: E402

OUT = os.path.join(HERE, "reel")
MEDIA = os.path.join(OUT, "media")
ASSETS = os.path.join(HERE, "reel_assets")
W, H, FPS = 1080, 1920, 30
Y, INK, RED = "#FEDE5C", "#121214", "#E5484D"
SR = sfx.SR
LEAD, GAP, END_HOLD = 0.25, 0.3, 1.8
BAND_X, BAND_Y = 64, 1130  # all on-screen text lives in this lower band, clear of faces and the IG buttons

LINES = [
    ("hook", "Kyle Jamieson took the weight of 230 Toyota Corollas in just two series."),
    ("proof", "Not my words. The Perth Test broadcast showed it: Workload Watch. Henry 175 Corollas, Jamieson 230."),
    ("why", "So where did a Corolla come from in cricket? Simple:"),
    ("foot", "when a fast bowler slams his front foot down, the ground pushes back just as hard."),
    ("research", "Research says that push can be 4 to 9 times body weight."),
    ("gforce", "That's the G-force on screen. Matt Henry 4.42. Jamieson, more explosive, 5.06."),
    ("perball", "Multiply by body weight: about 376 kg on Henry's body every ball, and 455 kg on Jamieson. Every single ball."),
    ("follow", "The real maths is still to come. True cricket fan? Follow this page."),
    ("balls", "India and Australia series combined: Henry 607 balls, Jamieson 658."),
    ("total", "Balls times force per ball: Jamieson's total is about 3 lakh kilos."),
    ("corolla", "To make it easy, the broadcast divided it by one Corolla, about 1,300 kg."),
    ("result", "Henry: 175 Corollas. Jamieson: 230."),
    ("maza", "Jamieson bowled just 51 balls more, but carried 55 Corollas more."),
    ("park", "Together: 405 Corollas. A full car park!"),
    ("injury", "And it's no joke. Jamieson was out for long in 2023 with a back stress fracture, so teams now count the load of every ball."),
    ("ask", "So tell me: Jamieson or Henry?"),
    ("outro", "Learnt something new? Follow this page."),
]

os.makedirs(MEDIA, exist_ok=True)
els, js, events = [], [], []
_n = [0]


def nid(p):
    _n[0] += 1
    return f"{p}{_n[0]}"


def add(h):
    els.append(h)


def anim(a):
    js.append(a)


# ----------------------------------------------------------------------------- timing

NO_VO = set()


def load_times():
    """{line_id: (start, end)} on the reel timeline, plus total length."""
    path = os.path.join(HERE, "out", "beats.json")
    if os.path.exists(path):
        b = json.load(open(path))
        times = {k: tuple(v) for k, v in b["lines"].items()}
        NO_VO.update(b.get("no_vo", []))
        return times, round(b["vo_end"] + END_HOLD, 2), True
    t, times = LEAD, {}
    for lid, txt in LINES:
        d = len(txt.split()) / 2.6 + 0.2
        times[lid] = (round(t, 2), round(t + d, 2))
        t += d + GAP
    return times, round(t - GAP + END_HOLD, 2), False


T, TOTAL, HAS_VO = load_times()


def at(lid, off=0.0):
    s, e = T[lid]
    return round((e + off) if off < 0 else (s + off), 2)


def span(lid, frac):
    s, e = T[lid]
    return round(s + (e - s) * frac, 2)


def until_next(lid):
    """From this line's start to the next line's start (scenes hold through the gap)."""
    ids = [k for k, _ in LINES]
    k = ids.index(lid)
    end = T[ids[k + 1]][0] if k + 1 < len(ids) else TOTAL
    return round(end - T[lid][0], 2)


# ----------------------------------------------------------------------------- assets

def asset(slot):
    for ext in (".mp4", ".png", ".jpg", ".jpeg", ".webp"):
        p = os.path.join(ASSETS, slot + ext)
        if os.path.exists(p):
            dst = os.path.join(MEDIA, slot + ext)
            if not os.path.exists(dst) or os.path.getmtime(p) > os.path.getmtime(dst):
                shutil.copy(p, dst)
            return "media/" + slot + ext, ext == ".mp4"
    return None, False


def media_html(slot, start, dur, hint, cls=""):
    rel, video = asset(slot)
    if rel is None:
        return (f'<div class="ph {cls}"><svg viewBox="0 0 100 100"><circle cx="50" cy="36" r="17"/>'
                f'<path d="M14 100c2-26 18-38 36-38s34 12 36 38z"/></svg><span>{html.escape(hint)}</span></div>')
    if video:
        return (f'<video class="clip {cls}" src="{rel}" muted playsinline data-start="{start}" data-duration="{dur}" '
                f'data-media-start="0"></video>')
    return f'<img class="{cls}" src="{rel}">'


# ----------------------------------------------------------------------------- components

def scene(start, dur, kind="dark"):
    """Background panel. 'yellow' scenes wipe in on a diagonal; dark ones fade."""
    i = nid("bg")
    add(f'<div id="{i}" class="bg {kind} clip" data-start="{start}" data-duration="{dur}"><div class="band"></div></div>')
    if kind == "yellow":
        anim(f'tl.fromTo("#{i}",{{clipPath:"polygon(0 0,0 0,0 100%,0 100%)"}},'
             f'{{clipPath:"polygon(0 0,130% 0,100% 100%,-30% 100%)",duration:0.55,ease:"expo.inOut"}},{start})')
    else:
        anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')


def photo(slot, start, dur, hint, x, y, w, h, tag=None, tilt=0, z=20, enter="up"):
    i = nid("ph")
    events.append((start, "whoosh"))
    tg = f'<div class="ptag">{html.escape(tag)}</div>' if tag else ""
    add(f'<div id="{i}" class="photo clip" data-start="{start}" data-duration="{dur}" '
        f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z};transform:rotate({tilt}deg)">'
        f'<div class="pframe">{media_html(slot, start, dur, hint)}</div>{tg}</div>')
    frm = {"up": "y:240,opacity:0", "left": "x:-700,opacity:0", "right": "x:700,opacity:0", "pop": "scale:0.6,opacity:0"}[enter]
    anim(f'tl.fromTo("#{i}",{{{frm}}},{{x:0,y:0,scale:1,opacity:1,duration:0.75,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i} .pframe > *",{{scale:1.12}},{{scale:1,duration:{dur},ease:"none"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-120,duration:0.35,ease:"power2.in"}},{round(start + dur - 0.35, 2)})')
    return i


def fullbleed(slot, start, dur, hint, pos="50% 50%", fg_h=1200, fg_top=270, tag=None, force_front=False, extra=""):
    """Media filling the whole 9:16 frame. Portrait media covers it; landscape media sits large in front of a
    blurred, darkened copy of itself (no upscaling past what the source can hold). Dark fades top and bottom
    keep the logo, text and captions readable."""
    i = nid("fb")
    events.append((start, "whoosh"))
    rel, video = asset(slot)
    portrait = False
    if rel and not video:
        from PIL import Image
        with Image.open(os.path.join(OUT, rel)) as im:
            portrait = im.width / im.height < 0.75 and not force_front
    elif rel and video:
        portrait = True
    tg = f'<div class="fbtag">{html.escape(tag)}</div>' if tag else ""
    if portrait:
        inner = f'<div class="fbcover" id="{i}m">{media_html(slot, start, dur, hint)}</div>'
    else:
        back = f'<img class="fbback" src="{rel}">' if rel else ""
        inner = (f'{back}<div class="fbfront" id="{i}m" style="top:{fg_top}px;height:{fg_h}px">'
                 f'{media_html(slot, start, dur, hint).replace("<img ", f"<img style=\"object-position:{pos}\" ", 1)}</div>')
    shade = "fbshade cover" if portrait else "fbshade"
    add(f'<div id="{i}" class="fb {extra} clip" data-start="{start}" data-duration="{dur}">{inner}<div class="{shade}"></div>{tg}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.35}},{start})')
    anim(f'tl.fromTo("#{i}m",{{scale:1.1}},{{scale:1,duration:{dur},ease:"none"}},{start})')
    if tag:
        anim(f'tl.fromTo("#{i} .fbtag",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{round(start + 0.3, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def cutout(slot, start, dur, hint, x, y, h, z=15):
    """A player cut-out (assets/<slot>.png with transparency) standing on the bottom of the media area."""
    i = nid("co")
    rel, _ = asset(slot)
    if rel:
        from PIL import Image
        with Image.open(os.path.join(OUT, rel)) as im:
            x = round((W - h * im.width / im.height) / 2)  # centre real cut-outs
    inner = (f'<img src="{rel}" style="height:{h}px">' if rel else
             f'<div class="ph cut" style="height:{h}px;width:{round(h * 0.62)}px"><svg viewBox="0 0 100 100"><circle cx="50" cy="30" r="15"/>'
             f'<path d="M12 100c3-34 18-50 38-50s35 16 38 50z"/></svg><span>{html.escape(hint)}</span></div>')
    add(f'<div id="{i}" class="cutout clip" data-start="{start}" data-duration="{dur}" style="left:{x}px;top:{y}px;z-index:{z}">{inner}</div>')
    anim(f'tl.fromTo("#{i}",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.8,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.05,duration:{dur},ease:"none"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def words(lines, start, dur, y, size=120, colors=None, font="anton", align="center", stagger=0.12, z=30, sfx_kind="soft", ink=False):
    """Stacked headline lines that rise in from behind a mask."""
    i = nid("w")
    events.append((start + 0.1, sfx_kind))
    colors = colors or ["#fff"] * len(lines)
    style = lambda c: f"color:transparent;-webkit-text-stroke:6px {INK}" if c == "outline" else f"color:{c}"  # noqa: E731
    rows = "".join(f'<div class="mask"><div class="ln" id="{i}l{k}" style="{style(c)}">{t}</div></div>'
                   for k, (t, c) in enumerate(zip(lines, colors)))
    cls = "tband" if align == "band" else ""
    add(f'<div id="{i}" class="words {font} {cls} clip" data-start="{start}" data-duration="{dur}" '
        f'style="top:{y}px;font-size:{size}px;text-align:{"left" if cls else align};z-index:{z}">{rows}</div>')
    for k in range(len(lines)):
        anim(f'tl.fromTo("#{i}l{k}",{{yPercent:110}},{{yPercent:0,duration:0.7,ease:"expo.out"}},{round(start + 0.05 + stagger * k, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')
    return i


def label(txt, start, dur, y, color=Y, bg=None, size=34, z=31, band=False):
    i = nid("lb")
    style = (f"left:{BAND_X}px;transform:none;" if band else "") + f"top:{y}px;font-size:{size}px;color:{color};" + (f"background:{bg};padding:10px 22px;border-radius:10px;" if bg else "")
    add(f'<div id="{i}" class="label clip" data-start="{start}" data-duration="{dur}" style="{style}z-index:{z}">{html.escape(txt)}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def squad_card(start, dur, team, event, fmt, rows, y=520, stamp=None, stamp_at=None, tag=None):
    """Paper team-sheet card. rows: list of (text, kind) where kind is name/cap/vc/in/empty."""
    i = nid("sq")
    events.append((start, "whoosh"))
    body = []
    for k, (txt, kind) in enumerate(rows):
        badge = {"cap": '<b class="cb">C</b>', "vc": '<b class="cb">VC</b>', "in": '<b class="cb in">IN</b>'}.get(kind, "")
        body.append(f'<div class="srow {kind}" id="{i}r{k}">{html.escape(txt)}{badge}</div>')
    st = f'<div class="stamp" id="{i}x">{html.escape(stamp)}</div>' if stamp else ""
    tg = f'<div class="sqtag" id="{i}t">{html.escape(tag)}</div>' if tag else ""
    add(f'<div id="{i}" class="squad clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{tg}'
        f'<div class="shead">{html.escape(team)}</div><div class="sev">{html.escape(event)}</div>'
        f'<div class="sfmt">{html.escape(fmt)}</div><div class="sbody">{"".join(body)}</div>{st}'
        f'<div class="sfoot">SQUAD</div></div>')
    anim(f'tl.fromTo("#{i}",{{y:300,opacity:0,rotation:-4}},{{y:0,opacity:1,rotation:0,duration:0.8,ease:"expo.out"}},{start})')
    if tag:
        anim(f'tl.fromTo("#{i}t",{{scale:0,rotation:-20}},{{scale:1,rotation:-4,duration:0.5,ease:"back.out(2)"}},{round(start + 0.5, 2)})')
    for k in range(len(rows)):
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.4,ease:"expo.out"}},{round(start + 0.45 + 0.18 * k, 2)})')
    if stamp:
        t = stamp_at or round(start + dur * 0.55, 2)
        events.append((t, "stamp"))
        anim(f'tl.fromTo("#{i}x",{{scale:2.6,opacity:0,rotation:-14}},{{scale:1,opacity:1,rotation:-8,duration:0.35,ease:"power4.in"}},{t})')
        anim(f'tl.to("#{i}",{{x:"+=8",duration:0.05,yoyo:true,repeat:3}},{round(t + 0.33, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-140,duration:0.35,ease:"power2.in"}},{round(start + dur - 0.35, 2)})')
    return i


def big_number(num, sub, start, dur, y=520, size=520, color="#fff", strike_at=None, outline_at=None):
    i = nid("bn")
    events.append((start + 0.05, "impact"))
    add(f'<div id="{i}" class="bign clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="bnum anton" id="{i}n" style="font-size:{size}px;color:{color}">{num}</div>'
        f'<div class="bsub" id="{i}s">{html.escape(sub)}</div><div class="strike" id="{i}k"></div></div>')
    anim(f'tl.fromTo("#{i}n",{{scale:1.5,opacity:0}},{{scale:1,opacity:1,duration:0.55,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}s",{{opacity:0,letterSpacing:"30px"}},{{opacity:1,letterSpacing:"14px",duration:0.8,ease:"expo.out"}},{round(start + 0.2, 2)})')
    if outline_at:
        anim(f'tl.to("#{i}n",{{color:"rgba(0,0,0,0)",webkitTextStroke:"5px #fff",duration:0.3}},{outline_at})')
    if strike_at:
        events.append((strike_at, "pop"))
        anim(f'tl.fromTo("#{i}k",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"expo.out"}},{strike_at})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')
    return i


def ruler(start, dur, frm, to, y=1120, step_at=None):
    """Age ruler sliding so `to` lands under the centre marker."""
    i = nid("ru")
    events.append((start + 0.1, "roll"))
    lo, hi, px = 24, 40, 170
    ticks = "".join(f'<div class="tk{" maj" if a % 1 == 0 else ""}" style="left:{(a - lo) * px}px"><span>{a}</span></div>'
                    for a in range(lo, hi + 1))
    minor = "".join(f'<div class="tm" style="left:{(a - lo) * px + px * f}px"></div>' for a in range(lo, hi) for f in (0.25, 0.5, 0.75))
    add(f'<div id="{i}" class="ruler clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="rtrack" id="{i}t">{ticks}{minor}</div><div class="rmark"></div></div>')
    pos = lambda a: W / 2 - (a - lo) * px  # noqa: E731
    anim(f'tl.fromTo("#{i}t",{{x:{pos(frm)}}},{{x:{pos(to[0])},duration:1.4,ease:"expo.out"}},{start + 0.1})')
    for k, a in enumerate(to[1:]):
        t = (step_at or [])[k]
        events.append((t, "tick"))
        anim(f'tl.to("#{i}t",{{x:{pos(a)},duration:0.6,ease:"expo.out"}},{t})')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def tiles(start, dur, y=640, hi=None, hi_at=None, door=None, door_at=None, dim_others=True):
    """TEST / ODI / T20 format tiles; `hi` gets the yellow check, `door` swings open like a door."""
    i = nid("ti")
    events.append((start, "whoosh"))
    spec = [("TEST", "5 DAYS"), ("ODI", "50 OVERS"), ("T20", "20 OVERS")]
    cards = "".join(f'<div class="tile" id="{i}{k}"><div class="tt anton">{a}</div><div class="ts">{b}</div>'
                    f'<div class="tick" id="{i}{k}c">✓</div></div>' for k, (a, b) in enumerate(spec))
    add(f'<div id="{i}" class="tiles clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{cards}</div>')
    for k in range(3):
        anim(f'tl.fromTo("#{i}{k}",{{y:160,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{round(start + 0.1 * k, 2)})')
    if hi is not None:
        t = hi_at or round(start + 0.8, 2)
        events.append((t, "pop"))
        anim(f'tl.to("#{i}{hi}",{{scale:1.12,backgroundColor:"{Y}",color:"{INK}",duration:0.4,ease:"back.out(2)"}},{t})')
        anim(f'tl.fromTo("#{i}{hi}c",{{scale:0}},{{scale:1,duration:0.4,ease:"back.out(3)"}},{round(t + 0.15, 2)})')
        if dim_others:
            for k in range(3):
                if k != hi:
                    anim(f'tl.to("#{i}{k}",{{opacity:0.35,duration:0.4}},{t})')
    if door is not None:
        t = door_at or round(start + 0.9, 2)
        events.append((t, "whoosh"))
        anim(f'tl.to("#{i}{door}",{{opacity:1,boxShadow:"0 0 80px rgba(254,222,92,.9)",duration:0.3}},{t})')
        anim(f'tl.to("#{i}{door}",{{rotationY:-58,duration:0.9,ease:"power3.inOut"}},{round(t + 0.25, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')
    return i


def checklist(items, start, dur, y, times):
    """items: (text, ok). Each row ticks or crosses at its time."""
    i = nid("ck")
    rows = "".join(f'<div class="crow {"ok" if ok else "no"}" id="{i}{k}"><span class="cm">{"✓" if ok else "✕"}</span>'
                   f'<span class="ct">{html.escape(t)}</span></div>' for k, (t, ok) in enumerate(items))
    add(f'<div id="{i}" class="check clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{rows}</div>')
    for k, t in enumerate(times):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}{k}",{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def captions(lid):
    """Bottom subtitles: the line split into 2-4 word chunks spread over the spoken time."""
    s, e = T[lid]
    txt = dict(LINES)[lid].upper()
    ws = txt.split()
    chunks, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= 3 or w.endswith((",", ".", "?")):
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        chunks.append(" ".join(cur))
    total_chars = sum(len(c) for c in chunks)
    t = s
    for c in chunks:
        d = (e - s) * len(c) / total_chars
        i = nid("cap")
        add(f'<div id="{i}" class="subt clip" data-start="{round(t, 2)}" data-duration="{round(d, 2)}">{html.escape(c)}</div>')
        anim(f'tl.fromTo("#{i}",{{scale:0.86,opacity:0}},{{scale:1,opacity:1,duration:0.18,ease:"back.out(2)"}},{round(t, 2)})')
        t += d


# ----------------------------------------------------------------------------- components new in this reel

def fb(slot, start, dur, hint="", pos="50% 50%", tag=None, front=False, blur=False, extra_mono=False):
    """Full-screen media (see fullbleed). front=True forces the blurred-backdrop + large-front layout for small
    photos; blur=True turns the media into a soft, dark backdrop for graphics."""
    fullbleed(slot, start, dur, hint, pos=pos, tag=tag, force_front=front, extra=("blurred" if blur else "") + (" mono" if extra_mono else ""))


def date_flip(a, b, start, dur, y=380):
    i = nid("df")
    events.append((start, "tick"))
    add(f'<div id="{i}" class="dflip clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="dbar" id="{i}b"></div><div class="d1" id="{i}a">{html.escape(a)}</div>'
        f'<div class="d2" id="{i}c">{html.escape(b)}</div></div>')
    anim(f'tl.fromTo("#{i}b",{{scaleY:0}},{{scaleY:1,duration:0.45,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}a",{{rotationX:-95,opacity:0}},{{rotationX:0,opacity:1,duration:0.8,ease:"expo.out"}},{round(start + 0.1, 2)})')
    anim(f'tl.fromTo("#{i}c",{{rotationX:-95,opacity:0}},{{rotationX:0,opacity:1,duration:0.8,ease:"expo.out"}},{round(start + 0.25, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def odo(num, start, dur, y, size=360, label=None, color=Y, gold=False, band=True):
    """Rolling-digit number (Centurion reel style)."""
    i = nid("od")
    events.append((start + 0.1, "roll"))
    cols = []
    for k, ch in enumerate(num):
        if ch.isdigit():
            strip = "".join(f"<span>{d}</span>" for d in "0123456789")
            cols.append(f'<span class="dcol"><span class="dstrip" id="{i}d{k}">{strip}</span></span>')
            anim(f'tl.fromTo("#{i}d{k}",{{yPercent:0}},{{yPercent:{-int(ch) * 10},duration:{1.1 + 0.15 * k},ease:"expo.out"}},{round(start + 0.1, 2)})')
        else:
            cols.append(f'<span>{html.escape(ch)}</span>')
    lab = f'<div class="olab">{html.escape(label)}</div>' if label else ""
    add(f'<div id="{i}" class="odo anton clip{" gold" if gold else ""}" data-start="{start}" data-duration="{dur}" '
        f'style="top:{y}px;font-size:{size}px;color:{color}{";left:" + str(BAND_X) + "px;text-align:left" if band else ""}"><div class="digits">{"".join(cols)}</div>{lab}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:0.4,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def stamp(txt, t, dur, y, color=RED, rot=-8, size=120):
    i = nid("st")
    events.append((t, "stamp"))
    add(f'<div id="{i}" class="stampx anton clip" data-start="{t}" data-duration="{dur}" '
        f'style="top:{y}px;color:{color};border-color:{color};font-size:{size}px">{html.escape(txt)}</div>')
    anim(f'tl.fromTo("#{i}",{{scale:2.6,opacity:0,rotation:{rot - 8}}},{{scale:1,opacity:1,rotation:{rot},duration:0.32,ease:"power4.in"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(t + dur - 0.25, 2)})')


def manual(start, dur, stamp_at, y=520):
    """The coaching manual: a book card whose rules get stamped 'CAN'T EXPLAIN'."""
    i = nid("mn")
    events.append((start, "whoosh"))
    rules = ["Leave the ball outside off", "See off the new ball", "Respect the first hour", "Never hit in the air early"]
    rows = "".join(f'<div class="mrow" id="{i}r{k}"><b>{k + 1}</b>{html.escape(r)}</div>' for k, r in enumerate(rules))
    add(f'<div id="{i}" class="manual clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="mhead">THE COACHING MANUAL</div><div class="msub">OPENING BATTING · CHAPTER 1</div>{rows}</div>')
    anim(f'tl.fromTo("#{i}",{{rotationY:-70,opacity:0,x:-200}},{{rotationY:0,opacity:1,x:0,duration:0.8,ease:"expo.out"}},{start})')
    for k in range(len(rules)):
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.35}},{round(start + 0.35 + 0.15 * k, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-120,duration:0.3}},{round(start + dur - 0.3, 2)})')
    stamp("CAN'T EXPLAIN", stamp_at, start + dur - stamp_at, y + 560, size=96)


def split(top, bottom, start, dur, bottom_at, strike_at):
    """Two stacked clips: the careful opener (grey) and Viru (colour)."""
    i = nid("sp")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="split clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="half top">{media_html(top, start, dur, "")}<div class="hshade"></div>'
        f'<div class="htag">OTHER OPENERS</div><div class="hword anton" id="{i}w1">SURVIVE<span class="hstrike" id="{i}k"></span></div></div>'
        f'<div class="half bot" id="{i}b">{media_html(bottom, bottom_at, start + dur - bottom_at, "")}<div class="hshade"></div>'
        f'<div class="htag y">VIRU</div><div class="hword anton y" id="{i}w2">DESTROY</div></div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    anim(f'tl.fromTo("#{i}w1",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{round(start + 0.2, 2)})')
    events.append((bottom_at, "whoosh"))
    anim(f'tl.fromTo("#{i}b",{{clipPath:"inset(100% 0 0 0)"}},{{clipPath:"inset(0% 0 0 0)",duration:0.5,ease:"expo.inOut"}},{bottom_at})')
    anim(f'tl.fromTo("#{i}w2",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.45,ease:"expo.out"}},{round(bottom_at + 0.25, 2)})')
    events.append((round(bottom_at + 0.3, 2), "impact"))
    events.append((strike_at, "pop"))
    anim(f'tl.fromTo("#{i}k",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"expo.out"}},{strike_at})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def tv(slot, start, dur, y=520):
    """A 2000s CRT television playing a Sehwag clip."""
    i = nid("tv")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="tv clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="tvant"></div><div class="tvbody"><div class="tvscreen">{media_html(slot, start, dur, "")}'
        f'<div class="scan"></div><div class="glare"></div></div><div class="tvknobs"><i></i><i></i></div></div></div>')
    anim(f'tl.fromTo("#{i}",{{scale:0.7,opacity:0,y:120}},{{scale:1,opacity:1,y:0,duration:0.8,ease:"back.out(1.4)"}},{start})')
    anim(f'tl.fromTo("#{i} .tvscreen",{{filter:"brightness(4)"}},{{filter:"brightness(1)",duration:0.5}},{round(start + 0.2, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def wc_strip(start, dur, y, times):
    """2011 World Cup: 8 matches, a four off the first ball in five of them."""
    i = nid("wc")
    teams = ["BAN", "ENG", "IRE", "NED", "SA", "", "", ""]
    cells = "".join(f'<div class="wcell" id="{i}c{k}"><div class="wt">{t or "·"}</div><div class="wball" id="{i}b{k}">4</div></div>'
                    for k, t in enumerate(teams))
    add(f'<div id="{i}" class="wcs clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="wchead">WORLD CUP 2011 · FIRST BALL</div><div class="wgrid">{cells}</div>'
        f'<div class="wcount anton" id="{i}n">5 / 8</div></div>')
    anim(f'tl.fromTo("#{i}",{{y:200,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{start})')
    for k in range(8):
        anim(f'tl.fromTo("#{i}c{k}",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2)"}},{round(start + 0.2 + 0.05 * k, 2)})')
    for k, t in enumerate(times):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}b{k}",{{scale:0}},{{scale:1,duration:0.35,ease:"back.out(3)"}},{t})')
        anim(f'tl.to("#{i}c{k}",{{backgroundColor:"{Y}",color:"{INK}",duration:0.2}},{t})')
    anim(f'tl.fromTo("#{i}n",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{round(times[-1] + 0.3, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def follow_tap(start, dur, y=620):
    """Logo card with a FOLLOW button that gets tapped and turns into FOLLOWING."""
    i = nid("ft")
    events.append((start, "whoosh"))
    tap = round(start + dur * 0.55, 2)
    add(f'<div id="{i}" class="ftap clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<img src="media/logo.png" class="flogo"><div class="fbtn" id="{i}b"><span id="{i}t1">+ FOLLOW</span>'
        f'<span id="{i}t2" class="fdone">FOLLOWING ✓</span></div><div class="finger" id="{i}f">👆</div>'
        f'<div class="fbell" id="{i}l">🔔</div></div>')
    anim(f'tl.fromTo("#{i}",{{scale:0.8,opacity:0}},{{scale:1,opacity:1,duration:0.6,ease:"back.out(1.6)"}},{start})')
    anim(f'tl.fromTo("#{i}f",{{x:260,y:260,opacity:0}},{{x:0,y:0,opacity:1,duration:0.6,ease:"power3.out"}},{round(tap - 0.6, 2)})')
    events.append((tap, "pop"))
    anim(f'tl.to("#{i}b",{{scale:0.9,duration:0.08,yoyo:true,repeat:1}},{tap})')
    anim(f'tl.to("#{i}b",{{backgroundColor:"#2a2a2f",color:"#fff",duration:0.2}},{round(tap + 0.1, 2)})')
    anim(f'tl.to("#{i}t1",{{opacity:0,duration:0.1}},{round(tap + 0.1, 2)})')
    anim(f'tl.fromTo("#{i}t2",{{opacity:0}},{{opacity:1,duration:0.2}},{round(tap + 0.15, 2)})')
    anim(f'tl.to("#{i}f",{{opacity:0,duration:0.3}},{round(tap + 0.4, 2)})')
    events.append((round(tap + 0.3, 2), "ding"))
    anim(f'tl.fromTo("#{i}l",{{scale:0,rotation:0}},{{scale:1,rotation:0,duration:0.3,ease:"back.out(3)"}},{round(tap + 0.3, 2)})')
    anim(f'tl.to("#{i}l",{{rotation:18,duration:0.08,yoyo:true,repeat:5}},{round(tap + 0.6, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def follow_pop(t, dur=2.2):
    """Small 'true cricket fans follow' pill sliding in from the right (no voiceover)."""
    i = nid("fp")
    events.append((t, "pop"))
    add(f'<div id="{i}" class="fpop clip" data-start="{t}" data-duration="{dur}"><span class="fpb">+ FOLLOW</span>'
        f'<span>True cricket fans follow <b>TheCricketLounge</b></span></div>')
    anim(f'tl.fromTo("#{i}",{{x:700}},{{x:0,duration:0.5,ease:"expo.out"}},{t})')
    anim(f'tl.to("#{i}",{{x:700,duration:0.4,ease:"power2.in"}},{round(t + dur - 0.4, 2)})')


def name_tag(name, sub, start, dur, y=1180):
    i = nid("nt")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="ntag clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="nbar"></div><div><div class="nn anton">{html.escape(name)}</div><div class="ns">{html.escape(sub)}</div></div></div>')
    anim(f'tl.fromTo("#{i}",{{x:-500,opacity:0}},{{x:0,opacity:1,duration:0.6,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def subtitle(txt, start, dur, y=1330):
    i = nid("sb")
    add(f'<div id="{i}" class="subtl clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{txt}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.3}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.2}},{round(start + dur - 0.2, 2)})')


def vote(left, right, start, dur):
    """Diagonal split: Sehwag vs Gayle with an OR badge."""
    i = nid("vt")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="vote clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="vl" id="{i}l">{media_html(left, start, dur, "")}<div class="vname anton">SEHWAG</div></div>'
        f'<div class="vr" id="{i}r">{media_html(right, start, dur, "")}<div class="vname anton">GAYLE</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div></div>')
    anim(f'tl.fromTo("#{i}l",{{x:-600}},{{x:0,duration:0.6,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}r",{{x:600}},{{x:0,duration:0.6,ease:"expo.out"}},{round(start + 0.15, 2)})')
    events.append((round(start + 0.55, 2), "impact"))
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{round(start + 0.5, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def end_card(start, dur):
    i = nid("ec")
    add(f'<div id="{i}" class="endc clip" data-start="{start}" data-duration="{dur}"><img src="media/logo.png" class="elogo" id="{i}l">'
        f'<div class="efol" id="{i}f">+ FOLLOW</div><div class="esub" id="{i}s">Part 3 coming soon</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    anim(f'tl.fromTo("#{i}l",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.8,ease:"expo.inOut"}},{round(start + 0.1, 2)})')
    anim(f'tl.fromTo("#{i}f",{{scale:0}},{{scale:1,duration:0.5,ease:"back.out(2.5)"}},{round(start + 0.6, 2)})')
    anim(f'tl.fromTo("#{i}s",{{opacity:0}},{{opacity:1,duration:0.5}},{round(start + 0.9, 2)})')


# ----------------------------------------------------------------------------- the reel

def glow(start, dur, color):
    """Dark stage with a coloured radial glow behind the player (Kohli 101 reference look)."""
    i = nid("gl")
    add(f'<div id="{i}" class="glow clip" data-start="{start}" data-duration="{dur}" '
        f'style="background:radial-gradient(70% 45% at 55% 55%,{color},rgba(8,8,10,0) 70%),#08080a"></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.35}},{start})')


def headline(lines, start, dur, colors=None, size=84, y=300):
    """Top-left two-line headline, revealed line by line."""
    return words(lines, start, dur, y, size=size, colors=colors or ["#fff", Y], align="band", stagger=0.14, z=45)


def player(slot, start, dur, h=1250, x=None, bottom=1750, enter="up", z=30, flip=False):
    """Big cut-out standing on the bottom of the frame; enters with a rise, slow push-in while on screen."""
    i = nid("pl")
    events.append((start, "whoosh"))
    rel, _ = asset(slot)
    from PIL import Image
    with Image.open(os.path.join(OUT, rel)) as im:
        w = round(h * im.width / im.height)
    left = round((W - w) / 2) if x is None else x
    add(f'<div id="{i}" class="player clip" data-start="{start}" data-duration="{dur}" '
        f'style="left:{left}px;top:{bottom - h}px;width:{w}px;height:{h}px;z-index:{z}">'
        f'<img src="{rel}" style="{"transform:scaleX(-1);" if flip else ""}"></div>')
    frm = {"up": "y:260,opacity:0", "left": "x:-500,opacity:0", "right": "x:500,opacity:0"}[enter]
    anim(f'tl.fromTo("#{i}",{{{frm},scale:0.96}},{{x:0,y:0,opacity:1,scale:1,duration:0.8,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}",{{scale:1.04,duration:{max(0.5, dur - 0.8)},ease:"none"}},{round(start + 0.8, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def giant(txt, start, dur, y, size=520, color=Y, outline=False, fill_at=None, z=20):
    """Huge word behind the player (the Rajat reel's T20 / BCCI move): slams in, outline can fill later."""
    i = nid("gi")
    events.append((start + 0.05, "impact"))
    st = f"color:transparent;-webkit-text-stroke:5px {color}" if outline else f"color:{color}"
    add(f'<div id="{i}" class="giant anton clip" data-start="{start}" data-duration="{dur}" '
        f'style="top:{y}px;font-size:{size}px;z-index:{z};{st}">{html.escape(txt)}</div>')
    anim(f'tl.fromTo("#{i}",{{scale:1.35,opacity:0}},{{scale:1,opacity:1,duration:0.55,ease:"expo.out"}},{start})')
    if fill_at:
        events.append((fill_at, "pop"))
        anim(f'tl.to("#{i}",{{color:"{color}",duration:0.3}},{fill_at})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def tracker(marks):
    """Persistent bottom bar: 'THE VIRU YEARS' with the year of each chapter ticking over (1999-2013)."""
    yrs = "".join(f'<span class="tyr" id="ty{k}">{html.escape(y)}</span>' for k, (t, y) in enumerate(marks))
    add(f'<div class="tracker"><div class="tlab">THE VIRU YEARS</div><div class="tyrs">{yrs}</div>'
        f'<div class="tbar"><div class="tfill" id="tfill"></div></div><div class="tends"><span>1999</span><span>2013</span></div></div>')
    anim('tl.fromTo(".tracker",{y:120,opacity:0},{y:0,opacity:1,duration:0.6,ease:"expo.out"},0.3)')
    prev = None
    for k, (t, y) in enumerate(marks):
        frac = {"1999": 0.03, "2000s": 0.15, "2004": 0.36, "2008": 0.64, "2011": 0.86}.get(y, 1.0)
        if prev is not None:
            anim(f'tl.to("#ty{prev}",{{yPercent:-100,opacity:0,duration:0.3}},{t})')
        anim(f'tl.fromTo("#ty{k}",{{yPercent:100,opacity:0}},{{yPercent:0,opacity:1,duration:0.4,ease:"expo.out"}},{t})')
        anim(f'tl.to("#tfill",{{scaleX:{frac},duration:0.8,ease:"expo.out"}},{t})')
        prev = k


def stat_card(value, label, start, dur, y, tag=None, prefix="", suffix="", decimals=0, width=640, size=150):
    """Frosted stat card with a counting number (Kohli 13k reference)."""
    i = nid("sc")
    events.append((start, "whoosh"))
    events.append((start + 0.2, "roll"))
    tg = f'<div class="sctag">{html.escape(tag)}</div>' if tag else ""
    add(f'<div id="{i}" class="scard clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;width:{width}px;margin-left:-{width // 2}px">'
        f'{tg}<div class="scnum" id="{i}n" style="font-size:{size}px">{prefix}0{suffix}</div><div class="sclab">{html.escape(label)}</div></div>')
    anim(f'tl.fromTo("#{i}",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{start})')
    anim(f';(()=>{{const o={{v:0}};const el=document.getElementById("{i}n");tl.to(o,{{v:{value},duration:1.3,ease:"expo.out",'
         f'onUpdate:()=>{{el.textContent="{prefix}"+o.v.toLocaleString("en-US",{{minimumFractionDigits:{decimals},maximumFractionDigits:{decimals}}})+"{suffix}";}}}},{round(start + 0.2, 2)});}})()')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def big_italic(txt, start, dur, y, size=170, color=Y, sub=None):
    i = nid("bi")
    events.append((start + 0.05, "impact"))
    sb = f'<div class="bisub">{html.escape(sub)}</div>' if sub else ""
    add(f'<div id="{i}" class="bital clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="bitx" id="{i}t" style="font-size:{size}px;color:{color}">{html.escape(txt)}</div>{sb}</div>')
    anim(f'tl.fromTo("#{i}t",{{y:80,opacity:0,skewX:-12}},{{y:0,opacity:1,skewX:0,duration:0.6,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def pill_top(txt, start, dur, y=300):
    label(txt, start, dur, y, color=INK, bg=Y, size=26, band=True, z=46)


def vs_split(top, bottom, start, dur, rows, names=("SEHWAG", "GAYLE")):
    """Top/bottom photo comparison with a VS badge and stat rows that count up on each half."""
    i = nid("vs")
    events.append((start, "whoosh"))
    def half(slot, cls, name, vals):
        cells = "".join(f'<div class="vcell"><div class="vk">{html.escape(k)}</div><div class="vv" id="{i}{cls}{n}">{html.escape(v)}</div></div>'
                        for n, (k, v) in enumerate(vals))
        return (f'<div class="vhalf {cls}" id="{i}{cls}"><img src="{asset(slot)[0]}"><div class="vshade"></div>'
                f'<div class="vpanel"><div class="vnm">{html.escape(name)}</div><div class="vrow">{cells}</div></div></div>')
    add(f'<div id="{i}" class="vsplit clip" data-start="{start}" data-duration="{dur}">'
        f'{half(top, "t", names[0], [(k, a) for k, a, b in rows])}{half(bottom, "b", names[1], [(k, b) for k, a, b in rows])}'
        f'<div class="vsb anton" id="{i}x">VS</div></div>')
    anim(f'tl.fromTo("#{i}t",{{x:-1080}},{{x:0,duration:0.6,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}b",{{x:1080}},{{x:0,duration:0.6,ease:"expo.out"}},{round(start + 0.15, 2)})')
    events.append((round(start + 0.6, 2), "impact"))
    anim(f'tl.fromTo("#{i}x",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{round(start + 0.55, 2)})')
    for n in range(len(rows)):
        t = round(start + 0.9 + 0.45 * n, 2)
        events.append((t, "pop"))
        for c in "tb":
            anim(f'tl.fromTo("#{i}{c}{n}",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.35}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def layered(slot, word, start, dur, y, size=380, color=Y, outline=False, pos="50% 30%", fill_at=None):
    """Portrait photo filling the frame, a giant word BEHIND Sachin, the cut-out of the same photo on top in the same
    place. The cut-out only masks the word; bat, gloves and helmet always come from the real photo."""
    i = nid("ly")
    events.append((start, "whoosh"))
    events.append((start + 0.1, "impact"))
    rel, _ = asset(slot)
    cut, _ = asset("cut_" + slot[2:])
    st = f"color:transparent;-webkit-text-stroke:6px {color}" if outline else f"color:{color}"
    add(f'<div id="{i}" class="layer clip" data-start="{start}" data-duration="{dur}">'
        f'<img class="lyl lybase" src="{rel}" style="object-position:{pos}"><div class="lyshade"></div>'
        f'<div class="giant anton" id="{i}w" style="top:{y}px;font-size:{size}px;z-index:2;{st}">{html.escape(word)}</div>'
        f'<img class="lyl lytop" src="{cut}" style="object-position:{pos}"></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.25}},{start})')
    anim(f'tl.fromTo("#{i} .lyl",{{scale:1.1}},{{scale:1,duration:{dur},ease:"none"}},{start})')
    anim(f'tl.fromTo("#{i}w",{{scale:1.4,opacity:0}},{{scale:1,opacity:1,duration:0.6,ease:"expo.out"}},{round(start + 0.1, 2)})')
    if fill_at:
        events.append((fill_at, "pop"))
        anim(f'tl.to("#{i}w",{{color:"{color}",duration:0.3}},{fill_at})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def progress(val, target, start, dur, y, unit, stamp_txt, stamp_at, color=Y):
    """A bar that fills to `val` and stops short of a dashed `target` line, then gets stamped."""
    i = nid("pg")
    events.append((start + 0.2, "roll"))
    frac = val / target
    add(f'<div id="{i}" class="prog clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="pgtop"><span class="anton pgv" id="{i}v">0</span><span class="pgu">{html.escape(unit)}</span></div>'
        f'<div class="pgtrack"><div class="pgfill" id="{i}f" style="background:{color}"></div>'
        f'<div class="pgline"><span>{target}</span></div></div></div>')
    anim(f'tl.fromTo("#{i}",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}f",{{scaleX:0}},{{scaleX:{frac * 0.86:.3f},duration:1.6,ease:"expo.out"}},{round(start + 0.2, 2)})')
    anim(f';(()=>{{const o={{v:0}};const el=document.getElementById("{i}v");tl.to(o,{{v:{val},duration:1.6,ease:"expo.out",'
         f'onUpdate:()=>{{el.textContent=Math.round(o.v)+"{"*" if val == 248 else ""}";}}}},{round(start + 0.2, 2)});}})()')
    stamp(stamp_txt, stamp_at, round(start + dur - stamp_at, 2), y + 360, size=110)
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def honours(start, dur, rows, hi, hi_at, y=560):
    """Lord's honours-board card: Sachin's 9 Test innings there, the 37 circled."""
    i = nid("hb")
    events.append((start, "whoosh"))
    body = "".join(f'<div class="hbr" id="{i}r{k}"><span>{html.escape(a)}</span><b id="{i}b{k}">{html.escape(b)}</b></div>'
                   for k, (a, b) in enumerate(rows))
    add(f'<div id="{i}" class="hboard clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="hbh anton">LORD\'S</div><div class="hbs">S. R. TENDULKAR · TEST INNINGS</div>{body}'
        f'<div class="hbf">9 INNINGS · 195 RUNS · AVG 21.67</div></div>')
    anim(f'tl.fromTo("#{i}",{{y:260,opacity:0,rotation:-3}},{{y:0,opacity:1,rotation:0,duration:0.7,ease:"expo.out"}},{start})')
    per = min(0.22, (hi_at - start - 0.5) / len(rows))
    for k in range(len(rows)):
        events.append((round(start + 0.4 + per * k, 2), "tick"))
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.3}},{round(start + 0.4 + per * k, 2)})')
    events.append((hi_at, "stamp"))
    anim(f'tl.to("#{i}b{hi}",{{backgroundColor:"{RED}",color:"#fff",scale:1.25,duration:0.3,ease:"back.out(3)"}},{hi_at})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-120,duration:0.3}},{round(start + dur - 0.3, 2)})')


def ladder(start, dur, t3, t4, t0, y=520):
    """Batting order 1-7 with Sachin's Test innings at each spot; No. 3 stays empty and ends on a red 0."""
    i = nid("ld")
    spec = [("1", 0), ("2", 1), ("3", 0), ("4", 275), ("5", 29), ("6", 20), ("7", 4)]
    rows = []
    for k, (p, n) in enumerate(spec):
        w = 0 if n == 0 else max(14, round(560 * (n / 275) ** 0.5))
        rows.append(f'<div class="ldr{" three" if p == "3" else ""}" id="{i}r{k}"><span class="ldp anton">{p}</span>'
                    f'<div class="ldbar"><div class="ldf" id="{i}f{k}" style="width:{w}px"></div></div>'
                    f'<span class="ldn anton" id="{i}n{k}">{n if n else ""}</span></div>')
    add(f'<div id="{i}" class="ladder clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="ldh">TEST INNINGS BY BATTING POSITION</div>{"".join(rows)}'
        f'<div class="ldzero anton" id="{i}z">0</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,y:100}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{start})')
    for k in range(7):
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.3}},{round(start + 0.15 + 0.07 * k, 2)})')
        if k != 3:
            anim(f'tl.fromTo("#{i}f{k}",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},{round(start + 0.3 + 0.07 * k, 2)})')
    events.append((t3, "pop"))
    anim(f'tl.to("#{i}r2",{{backgroundColor:"rgba(229,72,77,.22)",boxShadow:"0 0 0 3px {RED}",duration:0.3}},{t3})')
    events.append((t4, "roll"))
    anim(f'tl.fromTo("#{i}f3",{{scaleX:0}},{{scaleX:1,duration:1.0,ease:"expo.out"}},{t4})')
    events.append((t0, "stamp"))
    anim(f'tl.fromTo("#{i}z",{{scale:3,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"power4.in"}},{t0})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def tally(marks):
    """Bottom strip, all reel long: THE IMPOSSIBLE LIST with four slots that fill in as each record lands."""
    slots = "".join(f'<div class="tslot" id="ts{k}"><span class="tq">?</span><span class="tv anton" id="tv{k}">{html.escape(v)}</span>'
                    f'<i class="tx" id="tx{k}">NEVER</i></div>' for k, (t, v) in enumerate(marks))
    add(f'<div class="tally clip" data-start="{marks[0][0] - 8:.2f}" data-duration="{TOTAL - END_HOLD - marks[0][0] + 8:.2f}" id="tally">'
        f'<div class="tlab2">THE IMPOSSIBLE LIST</div><div class="tslots">{slots}</div></div>')
    anim(f'tl.fromTo("#tally",{{y:160,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{marks[0][0] - 7.5:.2f})')
    for k, (t, v) in enumerate(marks):
        events.append((t, "pop"))
        anim(f'tl.to("#ts{k} .tq",{{opacity:0,duration:0.15}},{t})')
        anim(f'tl.fromTo("#tv{k}",{{scale:2,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"}},{t})')
        anim(f'tl.fromTo("#tx{k}",{{scale:2.4,opacity:0,rotation:-14}},{{scale:1,opacity:1,rotation:-10,duration:0.3,ease:"power4.in"}},{round(t + 0.35, 2)})')


def vote4(start, dur, times):
    """End question: the four numbers as vote pills, then a comment bubble."""
    i = nid("v4")
    pills = "".join(f'<div class="v4p anton" id="{i}p{k}">{html.escape(t)}</div>' for k, t in enumerate(["248", "493", "37", "No. 3"]))
    add(f'<div id="{i}" class="vote4 clip" data-start="{start}" data-duration="{dur}">{pills}'
        f'<div class="v4c" id="{i}c">💬 <span>Comment the number</span></div></div>')
    for k, t in enumerate(times):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}p{k}",{{scale:0,rotation:-12}},{{scale:1,rotation:0,duration:0.45,ease:"back.out(2.5)"}},{t})')
    anim(f'tl.fromTo("#{i}c",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{round(times[-1] + 0.5, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def ball_counter(marks):
    """Top-right odometer: BALLS BOWLED, rolling up to each total as the voice adds them."""
    add(f'<div class="bcount clip" id="bcount" data-start="{marks[0][0] - 0.3:.2f}" data-duration="{TOTAL - END_HOLD - marks[0][0] + 0.3:.2f}">'
        f'<div class="bclab">BALLS BOWLED</div><div class="bcnum anton" id="bcn">0</div></div>')
    anim(f'tl.fromTo("#bcount",{{x:300,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{marks[0][0] - 0.3:.2f})')
    prev = 0
    for t, v in marks:
        events.append((t, "roll"))
        anim(f';(()=>{{const o={{v:{prev}}};const el=document.getElementById("bcn");tl.to(o,{{v:{v},duration:1.2,ease:"expo.out",'
             f'onUpdate:()=>{{el.textContent=Math.round(o.v).toLocaleString("en-US");}}}},{t:.2f});}})()')
        anim(f'tl.fromTo("#bcount",{{scale:1}},{{scale:1.12,duration:0.15,yoyo:true,repeat:1}},{t:.2f})')
        prev = v


def blocks(items, start, dur, times, y=560):
    """Delivery blocks stacking up: one row per bucket, width proportional to the balls."""
    i = nid("bk")
    mx = max(n for _, n in items)
    rows = "".join(f'<div class="bkr" id="{i}r{k}"><div class="bkl">{html.escape(l)}</div>'
                   f'<div class="bkb" id="{i}b{k}" style="width:{max(70, round(820 * n / mx))}px"><span class="anton">{n:,}</span></div></div>'
                   for k, (l, n) in enumerate(items))
    add(f'<div id="{i}" class="blocks clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{rows}</div>')
    for k, t in enumerate(times):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.4,ease:"expo.out"}},{t:.2f})')
        anim(f'tl.fromTo("#{i}b{k}",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},{t:.2f})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def bars2(rows, start, dur, y=700, hi=1):
    """Two horizontal bars (Test caps): the highlighted one in yellow."""
    i = nid("b2")
    mx = max(n for _, n in rows)
    body = "".join(f'<div class="b2r"><div class="b2n anton">{html.escape(nm)}</div><div class="b2t"><div class="b2f" id="{i}f{k}" '
                   f'style="width:{round(100 * n / mx)}%;background:{Y if k == hi else "rgba(255,255,255,.35)"}"></div></div>'
                   f'<div class="b2v anton">{n}</div></div>' for k, (nm, n) in enumerate(rows))
    add(f'<div id="{i}" class="bars2 clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{body}</div>')
    for k in range(len(rows)):
        events.append((round(start + 0.2 + 0.4 * k, 2), "tick"))
        anim(f'tl.fromTo("#{i}f{k}",{{scaleX:0}},{{scaleX:1,duration:0.9,ease:"expo.out"}},{round(start + 0.2 + 0.4 * k, 2)})')
    anim(f'tl.fromTo("#{i}",{{opacity:0,y:80}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def exit_card(start, dur, stamp_at, y=560):
    """Lancashire paper sheet: 2002-2026, 2026 numbers, then NOT RETAINED."""
    i = nid("xc")
    events.append((start, "whoosh"))
    rows = [("CLUB", "LANCASHIRE"), ("YEARS", "2002 – 2026"), ("2026 WICKETS", "50"), ("2026 AVERAGE", "17.68"), ("AWARD", "PLAYER OF THE YEAR")]
    body = "".join(f'<div class="xr" id="{i}r{k}"><span>{a}</span><b>{b}</b></div>' for k, (a, b) in enumerate(rows))
    add(f'<div id="{i}" class="xcard clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="xh anton">CONTRACT 2027</div>{body}</div>')
    anim(f'tl.fromTo("#{i}",{{y:260,opacity:0,rotation:-3}},{{y:0,opacity:1,rotation:0,duration:0.7,ease:"expo.out"}},{start})')
    for k in range(len(rows)):
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.3}},{round(start + 0.3 + 0.18 * k, 2)})')
    stamp("NOT RETAINED", stamp_at, round(start + dur - stamp_at, 2), y + 640, size=104)
    anim(f'tl.to("#{i}",{{opacity:0,y:-120,duration:0.3}},{round(start + dur - 0.3, 2)})')


def vote2(start, dur, t1, t2):
    i = nid("v2")
    add(f'<div id="{i}" class="vote2 clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="v2p anton" id="{i}a">SAHI</div><div class="v2or anton">YA</div><div class="v2p red anton" id="{i}b">GALAT</div>'
        f'<div class="v4c" id="{i}c">💬 <span>Gambhir: sahi ya galat? One word</span></div></div>')
    for k, t in (("a", t1), ("b", t2)):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}{k}",{{scale:0,rotation:-10}},{{scale:1,rotation:0,duration:0.45,ease:"back.out(2.5)"}},{t:.2f})')
    anim(f'tl.fromTo("#{i}c",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{round(t2 + 0.6, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def ledger(start, dur, reveal, marks, y=330):
    """India in NZ report card: 11 rows (year · captain · result). reveal: time all rows appear (stagger).
    marks: [(t, [row indexes], kind)] kind 'won' (yellow glow), 'lost' (red), 'gill' (green, unbeaten)."""
    rows = [("1968", "PATAUDI", "WON 3-1", "won"), ("1976", "BEDI / GAVASKAR", "DRAWN 1-1", ""), ("1981", "GAVASKAR", "LOST 0-1", "lost"),
            ("1990", "AZHARUDDIN", "LOST 0-1", ""), ("1994", "AZHARUDDIN", "DRAWN 0-0", ""), ("1999", "AZHARUDDIN", "LOST 0-1", ""),
            ("2003", "GANGULY", "LOST 0-2", "lost"), ("2009", "DHONI", "WON 1-0", "won"), ("2014", "DHONI", "LOST 0-1", "lost"),
            ("2020", "KOHLI", "LOST 0-2", "lost"), ("2026", "GILL", "DRAWN 0-0", "gill")]
    i = nid("lg")
    events.append((start, "whoosh"))
    body = "".join(f'<div class="lgr" id="{i}r{k}"><b>{a}</b><span>{html.escape(c)}</span><em>{r}</em></div>' for k, (a, c, r, _) in enumerate(rows))
    add(f'<div id="{i}" class="ledger clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="lgh">INDIA IN NEW ZEALAND · TEST SERIES</div>{body}</div>')
    anim(f'tl.fromTo("#{i}",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{start})')
    for k in range(len(rows)):
        anim(f'tl.fromTo("#{i}r{k}",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.35,ease:"expo.out"}},{round(reveal + 0.09 * k, 2)})')
    for t, idx, kind in marks:
        events.append((t, "stamp" if kind == "lost" else "pop"))
        for k in idx:
            anim(f'tl.call(()=>document.getElementById("{i}r{k}").classList.add("{kind}"),null,{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def tweet(slot, name, handle, lines, start, dur, hi, y=520, z=46):
    """Brand-styled X post. lines: list of text spans (one per row of meaning); hi: [(t, idx)] highlights span idx in yellow."""
    i = nid("tw")
    events.append((start, "whoosh"))
    rel, _ = asset(slot)
    body = " ".join(f'<span class="twl" id="{i}l{k}">{html.escape(t)}</span>' for k, t in enumerate(lines))
    add(f'<div id="{i}" class="tweet clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;z-index:{z}">'
        f'<div class="twh"><img src="{rel}"><div><b>{html.escape(name)} <i>✓</i></b><span>{html.escape(handle)}</span></div><em>𝕏</em></div>'
        f'<div class="twb">{body}</div></div>')
    anim(f'tl.fromTo("#{i}",{{y:160,opacity:0,rotationX:14}},{{y:0,opacity:1,rotationX:0,duration:0.7,ease:"expo.out"}},{start})')
    for k in range(len(lines)):
        anim(f'tl.fromTo("#{i}l{k}",{{opacity:0}},{{opacity:1,duration:0.25}},{round(start + 0.3 + 0.12 * k, 2)})')
    for t, k in hi:
        events.append((t, "pop"))
        anim(f'tl.to("#{i}l{k}",{{backgroundColor:"{Y}",color:"{INK}",duration:0.25}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,y:-80,duration:0.3}},{round(start + dur - 0.3, 2)})')


def leave(start, dur, y=560):
    """Stumps from the batter's end; a ball swings past off stump, 'LEFT' — Harsha's perfect leave."""
    i = nid("lv")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="leave clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="lvpitch"></div><div class="lvst"><i></i><i></i><i></i><b></b></div>'
        f'<div class="lvball" id="{i}b"></div><div class="lvoff">OFF STUMP</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    anim(f'tl.fromTo("#{i}b",{{x:-60,y:-520,scale:0.35}},{{x:330,y:120,scale:1.15,duration:0.9,ease:"power1.in"}},{round(start + 0.3, 2)})')
    anim(f'tl.to("#{i}b",{{x:520,y:260,scale:1.3,opacity:0,duration:0.35,ease:"none"}},{round(start + 1.2, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def styles3(start, dur, times, y=560):
    """Three reply tiles: photo + style word."""
    i = nid("s3")
    tiles = [("s_shastri", "SAVAGE", RED), ("s_bhogle", "CLASSY", Y), ("s_gavaskar", "SILENT", "#9aa0a6")]
    h = "".join(f'<div class="s3t" id="{i}t{k}"><img src="{asset(sl)[0]}"><b class="anton" style="background:{c};color:{INK if c != RED else "#fff"}">{w}</b></div>'
                for k, (sl, w, c) in enumerate(tiles))
    add(f'<div id="{i}" class="styles3 clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{h}</div>')
    for k, t in enumerate(times):
        events.append((t, "impact"))
        anim(f'tl.fromTo("#{i}t{k}",{{y:200,opacity:0,rotation:{(k - 1) * 4}}},{{y:0,opacity:1,duration:0.55,ease:"back.out(1.8)"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def vote3(start, dur, times):
    i = nid("v3")
    opts = [("1", "SHASTRI"), ("2", "HARSHA"), ("3", "GAVASKAR")]
    h = "".join(f'<div class="v3p" id="{i}p{k}"><b class="anton">{n}</b><span>{t}</span></div>' for k, (n, t) in enumerate(opts))
    add(f'<div id="{i}" class="vote3 clip" data-start="{start}" data-duration="{dur}">{h}'
        f'<div class="v4c" id="{i}c">💬 <span>Best reply? Comment 1, 2 or 3</span></div></div>')
    for k, t in enumerate(times):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}p{k}",{{scale:0,rotation:-10}},{{scale:1,rotation:0,duration:0.45,ease:"back.out(2.5)"}},{t})')
    anim(f'tl.fromTo("#{i}c",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{round(times[-1] + 0.5, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


# ----------------------------------------------------------------------------- Workload Watch scenes (spliced into reel.py by patch_reel.py)
# v2: visuals follow the words. Word times come from out/beats.json ("words", mapped onto the reel timeline).

CAR_SVG = ("<svg viewBox='0 0 120 50' xmlns='http://www.w3.org/2000/svg'><path fill='%23FEDE5C' d='M8 34c0-6 3-9 9-10l14-3 13-10c3-2 6-3 10-3h22c4 0 7 1 10 4l11 10 12 2c5 1 7 4 7 8v6c0 2-1 3-3 3h-9a11 11 0 0 0-21 0H40a11 11 0 0 0-21 0h-8c-2 0-3-1-3-3z'/>"
           "<path fill='%23121214' d='M48 14h14v9H37zM66 14h16l9 9H66z'/><circle cx='29' cy='42' r='7' fill='%23121214'/><circle cx='89' cy='42' r='7' fill='%23121214'/></svg>")
CAR_URL = f'url("data:image/svg+xml;utf8,{CAR_SVG}")'

_B = json.load(open(os.path.join(HERE, "out", "beats.json")))
WORDS = {}
for _w in _B.get("words", []):
    WORDS.setdefault(_w["line"], []).append(_w)


def wd(lid, token, nth=0, off=0.0):
    """Reel time of the nth word in line lid containing token."""
    hits = [w["t"] for w in WORDS.get(lid, []) if token in w["w"]]
    return round(hits[nth] + off, 2)


# --- the broadcast graphic (3688x2136 screenshot); cell boxes measured on a 1999-wide copy, scaled by K
GK = 3688 / 1999
GW, GH = 3688, 2136
COL = {"balls": (290, 395), "gs": (415, 535), "force": (545, 705), "cor": (735, 865), "name": (50, 260)}
ROW = {"h": (785, 832), "j": (835, 882), "c": (885, 937), "head": (728, 782)}
TABLE = (40, 645, 885, 945)
SERIES = (125, 697, 480, 724)


def cell(c, r):
    return (COL[c][0], ROW[r][0], COL[c][1], ROW[r][1])


def focus_tf(rect, cy=820, tw=1000, smax=1.0):
    x0, y0, x1, y1 = [v * GK for v in rect]
    s = min(smax, tw / (x1 - x0))
    return round(540 - s * (x0 + x1) / 2, 1), round(cy - s * (y0 + y1) / 2, 1), round(s, 4)


def gfx(start, dur, steps, tag="ON THE BROADCAST"):
    """The real Workload Watch frame: camera moves between views, rings pop on the numbers as they're said.
    steps = [(t, view_rect or None, [ring_rect, ...]), ...]; view None keeps the previous framing."""
    i = nid("gx")
    events.append((start, "whoosh"))
    rings = ""
    ring_anims = []
    for k, (t, _, rs) in enumerate(steps):
        for m, r in enumerate(rs):
            rid = f"{i}r{k}_{m}"
            x0, y0, x1, y1 = [v * GK for v in r]
            pad = 14
            rings += (f'<div class="gring" id="{rid}" style="left:{x0 - pad:.0f}px;top:{y0 - pad:.0f}px;'
                      f'width:{x1 - x0 + 2 * pad:.0f}px;height:{y1 - y0 + 2 * pad:.0f}px"></div>')
            ring_anims.append((round(t + 0.15 * m, 2), rid))
    add(f'<div id="{i}" class="gfx clip" data-start="{start}" data-duration="{dur}"><img class="gback" src="media/graphic.jpg">'
        f'<div class="gimg" id="{i}g" style="width:{GW}px;height:{GH}px"><img src="media/graphic.jpg">{rings}</div>'
        f'<div class="gtag">{html.escape(tag)}</div></div>')
    asset("graphic")
    x, y, s = focus_tf((0, 0, 1999, 1158), cy=760, tw=1080)
    anim(f'tl.set("#{i}g",{{x:{x},y:{y},scale:{s}}},{start})')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.25}},{start})')
    for t, view, _ in steps:
        if view:
            x, y, s = focus_tf(view)
            anim(f'tl.to("#{i}g",{{x:{x},y:{y},scale:{s},duration:0.7,ease:"power3.inOut"}},{t})')
    for t, rid in ring_anims:
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{rid}",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2)"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def foot_zoom(start, dur, zoom_at, arrow_at):
    """Jamieson's run-up -> slow-mo landing -> hold; push in on the planted front foot, ring it, arrow shoots up."""
    i = nid("fz")
    events.append((start, "whoosh"))
    rel, _ = asset("jam_foot")
    v = f'<video class="clip" src="{rel}" muted playsinline data-start="{start}" data-duration="{dur}" data-media-start="0"></video>'
    add(f'<div id="{i}" class="fzoom clip" data-start="{start}" data-duration="{dur}">'
        f'{v.replace('class="clip"', 'class="clip fback"')}<div class="fzin" id="{i}z">{v}</div>'
        f'<div class="fring" id="{i}r"></div><div class="ftag" id="{i}t">FRONT FOOT</div>'
        f'<div class="farrow" id="{i}a"><div class="fshaft"></div><div class="fhead"></div></div>'
        f'<div class="fatxt" id="{i}x">GROUND PUSHES BACK</div></div>')
    # foot sits at (375, 1725) in the 1080x1920 frame; bring it to (540, 1180) at 2.2x
    s = 2.2
    anim(f'tl.to("#{i}z",{{x:{540 - s * 375},y:{1180 - s * 1725},scale:{s},duration:0.9,ease:"power3.inOut"}},{zoom_at})')
    events.append((round(zoom_at + 0.6, 2), "impact"))
    anim(f'tl.fromTo("#{i}r",{{scale:2,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"}},{round(zoom_at + 0.7, 2)})')
    anim(f'tl.fromTo("#{i}t",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.4}},{round(zoom_at + 0.8, 2)})')
    events.append((arrow_at, "boom"))
    anim(f'tl.fromTo("#{i}a",{{scaleY:0}},{{scaleY:1,duration:0.45,ease:"expo.out"}},{arrow_at})')
    anim(f'tl.fromTo("#{i}x",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.4}},{round(arrow_at + 0.2, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def car(start, dur, y, w=520, label=None, sub=None):
    i = nid("car")
    events.append((start, "whoosh"))
    lb = f'<div class="carlab anton">{html.escape(label)}</div>' if label else ""
    sb = f'<div class="carsub">{html.escape(sub)}</div>' if sub else ""
    add(f'<div id="{i}" class="carbig clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="caricon" id="{i}c" style="width:{w}px;height:{round(w * 50 / 120)}px"></div>{lb}{sb}</div>')
    anim(f'tl.fromTo("#{i}c",{{x:-900}},{{x:0,duration:0.7,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i} .carlab, #{i} .carsub",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,stagger:0.12}},{round(start + 0.4, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def stack(n, start, dur, y, cols=6, size=150, fill=0.9):
    i = nid("stk")
    cells = "".join(f'<div class="scar"></div>' for _ in range(n))
    add(f'<div id="{i}" class="stack clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;'
        f'grid-template-columns:repeat({cols},{size}px)">{cells}</div>')
    anim(f'tl.fromTo("#{i} .scar",{{y:-1400,opacity:0}},{{y:0,opacity:1,duration:0.45,ease:"bounce.out",stagger:{round(fill / n, 3)}}},{start})')
    events.append((round(start + 0.4, 2), "roll"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def park(n, start, dur, y, cols=15, size=62, fill=1.4):
    i = nid("pk")
    cells = "".join('<div class="pcar"></div>' for _ in range(n))
    add(f'<div id="{i}" class="park clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;grid-template-columns:repeat({cols},{size}px)">{cells}</div>')
    anim(f'tl.fromTo("#{i} .pcar",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.15,stagger:{round(fill / n, 4)}}},{round(start + 0.1, 2)})')
    for k in range(8):
        events.append((round(start + 0.1 + k * fill / 8, 2), "tick"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def calc(start, dur, rows, y=480, size=150):
    i = nid("cl")
    body = "".join(f'<div class="cline anton" id="{i}l{k}" style="color:{c};font-size:{size}px">{html.escape(tx)}</div>' for k, (tx, c, _) in enumerate(rows))
    add(f'<div id="{i}" class="calc clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{body}</div>')
    for k, (_, _, t) in enumerate(rows):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}l{k}",{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.4,ease:"expo.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def vs_vote(start, dur, left, right, ln, rn):
    i = nid("vt")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="vote clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="vl" id="{i}l">{media_html(left, start, dur, "")}<div class="vname anton">{ln}</div></div>'
        f'<div class="vr" id="{i}r">{media_html(right, start, dur, "")}<div class="vname anton">{rn}</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div><div class="vq" id="{i}q">💬 Who\'s the bigger beast?</div></div>')
    anim(f'tl.fromTo("#{i}l",{{x:-600}},{{x:0,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}r",{{x:600}},{{x:0,duration:0.5,ease:"expo.out"}},{round(start + 0.12, 2)})')
    events.append((round(start + 0.45, 2), "impact"))
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.45,ease:"back.out(2.5)"}},{round(start + 0.4, 2)})')
    anim(f'tl.fromTo("#{i}q",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"expo.out"}},{round(start + 0.8, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def build_scenes():
    GOLD, BLUE = "rgba(254,190,40,.45)", "rgba(40,110,255,.45)"
    NB = lambda lid: until_next(lid)  # noqa: E731
    TBL = TABLE

    # HOOK (0:00): Jamieson running in, 230 Corollas stack up
    s, d = at("hook"), NB("hook")
    fb("jam_run", 0.0, d + s)
    words(["230", "COROLLAS"], 0.0, round(d + s, 2), 300, size=210, colors=[Y, "#fff"], align="band", z=45, sfx_kind="impact")
    stack(30, wd("hook", "230", off=-0.1), round(s + d - wd("hook", "230", off=-0.1), 2), 1120, cols=6, size=150, fill=1.4)

    # PROOF: "Perth Test ke broadcast pe" -> captains photo; "screen pe aaya" -> the real frame; rings on 175 / 230
    s = at("proof")
    t_scr = wd("proof", "स्टैर्ट", off=-0.2)
    fb("perth", s, round(t_scr - s, 2), pos="50% 40%")
    headline(["PERTH TEST", "AUS v NZ · DAY 1"], s, round(t_scr - s, 2), colors=["#fff", Y], size=110, y=300)
    gfx(t_scr, round(at("why") - t_scr, 2), [
        (wd("proof", "वर्क्लोर्ड", off=-0.1), TBL, [(48, 655, 660, 724)]),
        (wd("proof", "हैंरी", off=0.1), None, [cell("cor", "h")]),
        (wd("proof", "230", off=-0.1), None, [cell("cor", "j")]),
    ])

    # WHY COROLLAS?
    s, d = at("why"), NB("why")
    glow(s, d, GOLD)
    words(["WHY", "COROLLAS?"], s, d, 360, size=200, colors=["#fff", Y], align="band", z=45)
    car(round(s + 0.4, 2), round(d - 0.4, 2), 900, w=640)

    # FRONT FOOT: run-up -> landing (slow) on "patakta hai" -> zoom + ring -> arrow on "wapas dhakka"
    s, d = at("foot"), NB("foot")
    foot_zoom(s, d, zoom_at=wd("foot", "पटकता", off=-0.3), arrow_at=round(at("foot") + d * 0.7, 2))

    # RESEARCH: 4-9x body weight, over the held landing frame
    s, d = at("research"), NB("research")
    fb("jam_foot_still", s, d, blur=True)
    big_number("4–9×", "BODY WEIGHT", wd("research", "धक्का", off=-0.2), round(s + d - wd("research", "धक्का", off=-0.2), 2), y=560, size=330, color=Y)
    label("RESEARCH ON FAST BOWLERS", round(s + 0.1, 2), round(d - 0.1, 2), 330, color=INK, bg=Y, size=36, band=True)

    # G-FORCE: back to the screen. "G-force" -> column; Henry 4.42 ring; "front foot explosive" -> Jamieson clip; 5.06 ring
    s = at("gforce")
    t_jam = wd("gforce", "front", off=-0.1)
    t_506 = wd("gforce", "5", off=-0.35)
    gfx(s, round(t_jam - s, 2), [
        (round(s + 0.05, 2), (40, 645, 540, 945), [cell("gs", "head")]),
        (wd("gforce", "4", off=-0.1), None, [cell("gs", "h")]),
    ])
    fb("jam_nets_bowl", t_jam, round(t_506 - t_jam, 2))
    headline(["MORE EXPLOSIVE", "FRONT FOOT"], t_jam, round(t_506 - t_jam, 2), colors=["#fff", Y], size=100, y=300)
    gfx(t_506, round(at("perball") - t_506, 2), [
        (round(t_506, 2), (40, 645, 540, 945), [cell("gs", "h")]),
        (round(t_506 + 0.3, 2), None, [cell("gs", "j")]),
    ])

    # PER BALL: G x body weight -> force column rings -> "har ek ball pe" stumps slow-mo
    s = at("perball")
    t_h = wd("perball", "Henry", off=-0.1)
    t_every = wd("perball", "हर", nth=1, off=-0.1)
    glow(s, round(t_h - s, 2), BLUE)
    calc(s, round(t_h - s, 2), [("G-FORCE", "#fff", round(s + 0.1, 2)), ("× BODY WEIGHT", Y, wd("perball", "weight", off=-0.2))], y=640, size=140)
    gfx(t_h, round(t_every - t_h, 2), [
        (round(t_h, 2), (40, 645, 710, 945), [cell("force", "head")]),
        (wd("perball", "376", off=-0.1), None, [cell("force", "h")]),
        (wd("perball", "455", off=-0.1), None, [cell("force", "j")]),
    ])
    fb("hen_stumps", t_every, round(at("follow") - t_every, 2))
    giant("EVERY. SINGLE.", round(t_every, 2), round(at("follow") - t_every, 2), 640, size=150, color="#fff", z=47)
    giant("BALL.", round(t_every + 0.3, 2), round(at("follow") - t_every - 0.3, 2), 800, size=200, color=Y, z=47)

    # FOLLOW (before the big reveal)
    s, d = at("follow"), NB("follow")
    glow(s, d, GOLD)
    headline(["THE REAL MATHS", "IS STILL TO COME"], s, d, size=100, y=330)
    follow_tap(round(s + 0.3, 2), round(d - 0.3, 2), y=760)

    # BALLS: "India aur Australia series" -> series line ring; 607 / 658 rings
    s = at("balls")
    gfx(s, round(at("total") - s, 2), [
        (round(s + 0.05, 2), TBL, [SERIES]),
        (wd("balls", "607", off=-0.4), (40, 645, 400, 945), [cell("balls", "h")]),
        (wd("balls", "658", off=-0.1), None, [cell("balls", "j")]),
    ])

    # TOTAL: 658 x 455 kg = ~3 lakh kg
    s, d = at("total"), NB("total")
    glow(s, d, BLUE)
    headline(["JAMIESON'S", "TOTAL LOAD"], s, d, size=110, y=300)
    calc(s, d, [("658 BALLS", "#fff", round(s + 0.1, 2)), ("× 455 KG", "#fff", span("total", 0.3)),
                ("= 2,99,390 KG", Y, span("total", 0.55)), ("≈ 3 LAKH KG", Y, span("total", 0.75))], y=560)

    # ONE COROLLA = 1,300 KG
    s, d = at("corolla"), NB("corolla")
    glow(s, d, GOLD)
    headline(["TOO BIG TO PICTURE?", "DIVIDE BY A COROLLA"], s, d, size=90, y=300)
    car(span("corolla", 0.3), round(d - (span("corolla", 0.3) - s), 2), 620, w=760, label="1 COROLLA ≈ 1,300 KG", sub="total load ÷ 1,300 kg")

    # RESULT: back to the screen, rings on 175 / 230
    s = at("result")
    gfx(s, round(at("maza") - s, 2), [
        (round(s + 0.05, 2), (40, 645, 885, 945), [cell("cor", "h")]),
        (wd("result", "230", off=-0.1), None, [cell("cor", "j")]),
    ])

    # MAZA: +51 balls -> +55 Corollas (the shareable number)
    s, d = at("maza"), NB("maza")
    glow(s, d, GOLD)
    label("JAMIESON vs HENRY", round(s + 0.1, 2), round(d - 0.1, 2), 330, color=INK, bg=Y, size=40, band=True)
    calc(s, d, [("+51 BALLS", "#fff", wd("maza", "इंकावन", off=-0.1)), ("= +55", Y, wd("maza", "लेकिन", off=0.1)),
                ("COROLLAS", Y, wd("maza", "लेकिन", off=0.4))], y=520, size=190)

    # PARK: 405 ring on the screen, then the car park fills
    s = at("park")
    t_pk = wd("park", "एक", off=-0.3)
    gfx(s, round(t_pk - s, 2), [(round(s + 0.05, 2), (40, 645, 885, 945), [cell("cor", "c")])])
    glow(t_pk, round(at("injury") - t_pk, 2), GOLD)
    headline(["405 COROLLAS", "ONE FULL CAR PARK"], t_pk, round(at("injury") - t_pk, 2), colors=[Y, "#fff"], size=100, y=260)
    park(405, t_pk, round(at("injury") - t_pk, 2), 560, cols=15, size=62, fill=1.2)

    # INJURY: why teams count every ball
    s, d = at("injury"), NB("injury")
    fb("jam_nets_bowl", s, round(d * 0.5, 2))
    fb("jam_nets_run", round(s + d * 0.5, 2), round(d * 0.5, 2))
    headline(["2023:", "BACK STRESS FRACTURE"], s, round(d * 0.55, 2), colors=["#fff", RED], size=100, y=300)
    headline(["SO TEAMS NOW", "COUNT EVERY BALL"], round(s + d * 0.55, 2), round(d * 0.45, 2), colors=["#fff", Y], size=100, y=300)

    # ASK + OUTRO
    s = at("ask")
    vs_vote(s, round(at("outro") - s, 2), "jam_face_c", "henry_face", "JAMIESON", "HENRY")
    s = at("outro")
    d = round(TOTAL - s, 2)
    glow(s, d, GOLD)
    headline(["LEARNT SOMETHING?", "FOLLOW."], s, round(d - END_HOLD + 0.3, 2), size=110, y=380)
    follow_tap(round(s + 0.2, 2), round(d - END_HOLD + 0.1, 2), y=780)
    end_card(round(TOTAL - END_HOLD + 0.2, 2), round(END_HOLD - 0.2, 2))

    for lid, _ in LINES:
        if lid != "ask":
            captions(lid)


build_scenes()


FONTS = os.path.join(ROOT, "anderson", "node_modules", "@fontsource")
CSS = f"""
@font-face{{font-family:Anton;src:url(media/anton.woff2)}}
@font-face{{font-family:"Inter Display";font-weight:500;src:url(media/inter500.woff2)}}
@font-face{{font-family:"Inter Display";font-weight:800;src:url(media/inter800.woff2)}}
@font-face{{font-family:"Inter Display";font-weight:900;src:url(media/inter900.woff2)}}
@font-face{{font-family:Playfair;font-style:italic;font-weight:400;src:url(media/playfair-i.woff2)}}
html,body{{margin:0;background:{INK}}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{INK};font-family:"Inter Display","Inter",sans-serif;perspective:1600px}}
.anton{{font-family:Anton,"Inter Display",sans-serif}}
.bg{{position:absolute;inset:0;z-index:1;overflow:hidden}}
.bg.dark{{background:radial-gradient(120% 75% at 50% 38%,#26262b,#0d0d0f)}}
.bg.yellow{{background:{Y}}}
.band{{position:absolute;left:-20%;right:-20%;top:58%;height:30%;transform:rotate(-8deg);background:rgba(0,0,0,.07)}}
.bg.dark .band{{background:rgba(254,222,92,.05)}}
.brand{{position:absolute;left:50%;top:232px;transform:translateX(-50%);z-index:80;background:rgba(18,18,20,.88);padding:12px 22px;border-radius:12px}}
.brand img{{width:210px;display:block}}
.photo{{position:absolute}}
.pframe{{width:100%;height:100%;border-radius:28px;overflow:hidden;background:#222;box-shadow:0 40px 90px rgba(0,0,0,.55),0 0 0 8px #fff}}
.pframe img,.pframe video{{width:100%;height:100%;object-fit:cover;display:block}}
.ptag{{position:absolute;left:28px;top:-26px;background:{Y};color:{INK};font:900 30px "Inter Display";letter-spacing:2px;padding:10px 18px;border-radius:8px}}
.ph{{width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;
  background:repeating-linear-gradient(45deg,#2a2a2f 0 22px,#232327 22px 44px);color:rgba(255,255,255,.75);font:800 28px "Inter Display";text-align:center;padding:24px;box-sizing:border-box}}
.ph svg{{width:42%;fill:rgba(255,255,255,.18)}}
.ph.cut{{background:rgba(0,0,0,.18);border:4px dashed rgba(0,0,0,.35);border-radius:30px;color:rgba(0,0,0,.6)}}
.ph.cut svg{{fill:rgba(0,0,0,.25)}}
.fb{{position:absolute;inset:0;z-index:12;overflow:hidden;background:#0d0d0f}}
.fbcover{{position:absolute;inset:0}}
.fbcover video,.fbcover img,.fbcover .ph{{width:100%;height:100%;object-fit:cover;display:block}}
.fbback{{position:absolute;inset:-60px;width:calc(100% + 120px);height:calc(100% + 120px);object-fit:cover;filter:blur(38px) brightness(.45) saturate(1.2)}}
.fbfront{{position:absolute;left:0;right:0;-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 9%,#000 72%,transparent 100%)}}
.fbfront img,.fbfront video,.fbfront .ph{{width:100%;height:100%;object-fit:cover;display:block}}
.fbshade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(13,13,15,.75) 0%,rgba(13,13,15,0) 22%,rgba(13,13,15,0) 52%,rgba(13,13,15,.92) 78%,rgba(13,13,15,.96) 100%)}}
.fbshade.cover{{background:linear-gradient(180deg,rgba(13,13,15,.55) 0%,rgba(13,13,15,0) 18%,rgba(13,13,15,0) 55%,rgba(13,13,15,.55) 75%,rgba(13,13,15,.8) 100%)}}
.fbtag{{position:absolute;left:60px;top:340px;background:{Y};color:{INK};font:900 34px "Inter Display";letter-spacing:2px;padding:12px 20px;border-radius:8px}}
.cutout{{position:absolute;filter:drop-shadow(0 30px 40px rgba(0,0,0,.45))}}
.words{{position:absolute;left:50px;right:50px;line-height:.98;letter-spacing:-0.01em}}
.words.anton{{text-transform:uppercase}}
.words.serif{{font-family:Playfair,serif;font-style:italic;letter-spacing:-0.02em;line-height:1.02}}
.words .mask{{overflow:hidden;padding:0 .04em .06em}}
.words .ln{{display:block}}
.label{{position:absolute;left:50%;transform:translateX(-50%);white-space:nowrap;font-family:"Inter Display";font-weight:900;letter-spacing:4px}}
.squad{{position:absolute;left:110px;width:860px;background:#F4EFE3;border-radius:22px;padding:40px 46px 30px;box-sizing:border-box;
  box-shadow:0 40px 90px rgba(0,0,0,.45);text-align:center;color:{INK};z-index:20}}
.shead{{font:400 110px Anton;line-height:1}}
.sev{{font:900 30px "Inter Display";letter-spacing:3px;margin-top:12px}}
.sfmt{{display:inline-block;margin-top:14px;background:{INK};color:{Y};font:900 26px "Inter Display";letter-spacing:3px;padding:6px 16px;border-radius:6px}}
.sbody{{margin-top:28px;display:flex;flex-direction:column;gap:16px}}
.srow{{border:3px dashed rgba(0,0,0,.35);border-radius:12px;padding:22px;font:400 58px Anton;letter-spacing:2px;position:relative}}
.srow.cap,.srow.vc,.srow.in{{border-style:solid;border-color:{INK}}}
.cb{{position:absolute;right:-22px;top:50%;transform:translateY(-50%);background:{Y};color:{INK};border:4px solid {INK};border-radius:50%;
  min-width:62px;height:62px;line-height:54px;font:900 30px "Inter Display";box-sizing:border-box;padding:0 8px}}
.cb.in{{background:#33c27a;color:#fff;border-radius:31px}}
.stamp{{position:absolute;left:50%;top:58%;margin-left:-330px;width:660px;text-align:center;font:400 120px Anton;color:{RED};
  border:10px solid {RED};border-radius:16px;background:rgba(244,239,227,.92);letter-spacing:4px}}
.sfoot{{margin-top:22px;font:800 22px "Inter Display";letter-spacing:8px;opacity:.45}}
.sqtag{{position:absolute;left:-14px;top:-30px;background:{INK};color:#fff;font:900 30px "Inter Display";letter-spacing:2px;padding:12px 20px;border-radius:10px}}
.bign{{position:absolute;left:0;right:0;text-align:center;z-index:30}}
.bnum{{line-height:1}}
.bsub{{font:900 54px "Inter Display";letter-spacing:14px;color:rgba(255,255,255,.85);margin-top:10px}}
.strike{{position:absolute;left:170px;right:170px;top:46%;height:26px;border-radius:13px;background:{RED};transform-origin:left;transform:scaleX(0) rotate(-8deg)}}
.ruler{{position:absolute;left:0;right:0;height:170px;z-index:30;overflow:hidden}}
.rtrack{{position:absolute;left:0;top:0;height:100%}}
.tk{{position:absolute;top:30px;width:6px;height:70px;background:currentColor;margin-left:-3px;color:#fff}}
.tk span{{position:absolute;top:84px;left:50%;transform:translateX(-50%);font:400 60px Anton}}
.tm{{position:absolute;top:44px;width:4px;height:42px;background:rgba(255,255,255,.45);margin-left:-2px}}
.bg.yellow ~ .ruler .tk{{color:{INK}}}
.rmark{{position:absolute;left:50%;top:0;width:34px;height:34px;margin-left:-17px;border-radius:50%;background:{RED};box-shadow:0 0 0 8px rgba(229,72,77,.25)}}
.tiles{{position:absolute;left:90px;right:90px;display:flex;gap:30px;z-index:30;perspective:1200px}}
.tile{{flex:1;height:420px;border-radius:24px;background:#F4EFE3;color:{INK};display:flex;flex-direction:column;align-items:center;justify-content:center;
  position:relative;transform-origin:left center;box-shadow:0 30px 60px rgba(0,0,0,.4)}}
.tt{{font-size:130px;line-height:1}}
.ts{{font:900 28px "Inter Display";letter-spacing:3px;margin-top:14px;opacity:.7}}
.tick{{position:absolute;top:-30px;right:-24px;width:84px;height:84px;border-radius:50%;background:{INK};color:{Y};font:900 52px "Inter Display";
  display:flex;align-items:center;justify-content:center;transform:scale(0)}}
.check{{position:absolute;left:110px;right:110px;display:flex;flex-direction:column;gap:40px;z-index:30}}
.crow{{display:flex;align-items:center;gap:34px;background:rgba(255,255,255,.07);border-radius:24px;padding:34px 40px}}
.cm{{width:110px;height:110px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:900 70px "Inter Display";flex:none}}
.ct{{font:400 92px Anton;color:#fff;letter-spacing:1px}}
.crow.ok .cm{{background:{Y};color:{INK}}}
.crow.no .cm{{background:{RED};color:#fff}}
.crow.no .ct{{text-decoration:line-through;text-decoration-color:{RED};text-decoration-thickness:10px;color:rgba(255,255,255,.55)}}
.subt{{position:absolute;left:60px;right:60px;top:1395px;text-align:center;z-index:70;font:400 64px Anton;color:#fff;letter-spacing:1px;
  -webkit-text-stroke:3px #000;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.6)}}

.fb.blurred .fbcover > *,.fb.blurred .fbfront{{filter:blur(22px) brightness(.55) saturate(1.25)}}
.brand{{display:flex;align-items:center;gap:14px}}
.bfol{{background:{Y};color:{INK};font:900 22px "Inter Display";letter-spacing:1px;padding:7px 12px;border-radius:7px}}
.dflip{{position:absolute;left:120px;z-index:32;perspective:800px}}
.dflip .dbar{{position:absolute;left:-40px;top:6px;width:14px;height:92%;border-radius:7px;background:{Y};transform-origin:top}}
.dflip .d1{{font:400 120px Anton;color:#fff;line-height:1;transform-origin:50% 100%;text-shadow:0 8px 30px rgba(0,0,0,.6)}}
.dflip .d2{{font:400 170px Anton;color:{Y};line-height:1;transform-origin:50% 100%;text-shadow:0 8px 30px rgba(0,0,0,.6)}}
.odo{{position:absolute;left:0;right:0;text-align:center;line-height:1;z-index:31;text-shadow:0 10px 40px rgba(0,0,0,.65)}}
.odo .digits{{display:inline-flex}}
.odo .dcol{{display:inline-block;height:1.16em;overflow:hidden}}
.odo .dstrip{{display:flex;flex-direction:column}}
.odo .dstrip span{{height:1.16em;line-height:1.16em}}
.odo .olab{{font:900 46px "Inter Display";letter-spacing:14px;color:#fff;margin-top:14px}}
.stampx{{position:absolute;left:50%;margin-left:-420px;width:840px;text-align:center;border:12px solid;border-radius:18px;
  background:rgba(244,239,227,.94);z-index:40;letter-spacing:4px;line-height:1.15}}
.manual{{position:absolute;left:120px;width:840px;background:#F4EFE3;border-radius:16px;padding:46px 50px 40px;box-sizing:border-box;
  color:{INK};z-index:30;box-shadow:0 40px 90px rgba(0,0,0,.6),inset 18px 0 0 #d9d1bd;transform-origin:left center}}
.mhead{{font:400 76px Anton;line-height:1}}
.msub{{font:800 24px "Inter Display";letter-spacing:4px;opacity:.55;margin:10px 0 26px}}
.mrow{{font:700 40px "Inter Display";padding:14px 0;border-top:2px dashed rgba(0,0,0,.2);display:flex;gap:22px}}
.mrow b{{color:{RED}}}
.split{{position:absolute;inset:0;z-index:20}}
.half{{position:absolute;left:0;right:0;height:960px;overflow:hidden}}
.half.top{{top:0}}
.half.bot{{top:960px;border-top:8px solid {Y}}}
.half video,.half img{{width:100%;height:100%;object-fit:cover}}
.half.top video{{filter:grayscale(1) brightness(.7)}}
.hshade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.1),rgba(0,0,0,.55))}}
.htag{{position:absolute;left:70px;bottom:250px;font:900 40px "Inter Display";letter-spacing:6px;color:#fff}}
.half.top .htag{{bottom:250px}}
.half.bot .htag{{top:90px;bottom:auto}}
.htag.y{{color:{Y}}}
.hword{{position:absolute;left:62px;font-size:200px;color:#fff;line-height:1;bottom:30px}}
.half.bot .hword{{top:150px;bottom:auto}}
.hword.y{{color:{Y}}}
.hstrike{{position:absolute;left:-10px;right:-10px;top:50%;height:22px;background:{RED};border-radius:11px;transform-origin:left;transform:scaleX(0)}}
.tv{{position:absolute;left:110px;width:860px;z-index:30}}
.tvbody{{background:linear-gradient(180deg,#3b3530,#221e1b);border-radius:46px;padding:40px 40px 110px;box-shadow:0 50px 100px rgba(0,0,0,.7);position:relative}}
.tvscreen{{position:relative;height:600px;border-radius:60px/40px;overflow:hidden;background:#000;box-shadow:inset 0 0 60px rgba(0,0,0,.9)}}
.tvscreen video,.tvscreen img{{width:100%;height:100%;object-fit:cover;filter:saturate(.8) contrast(1.1) sepia(.15)}}
.scan{{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.18) 0 3px,transparent 3px 6px)}}
.glare{{position:absolute;inset:0;background:radial-gradient(80% 60% at 30% 20%,rgba(255,255,255,.18),transparent 60%)}}
.tvknobs{{position:absolute;right:60px;bottom:30px;display:flex;gap:26px}}
.tvknobs i{{width:46px;height:46px;border-radius:50%;background:#111;box-shadow:inset 0 0 0 6px #555}}
.tvant{{position:absolute;left:50%;top:-120px;width:240px;height:130px;margin-left:-120px;
  background:linear-gradient(60deg,transparent 47%,#666 47% 50%,transparent 50%),linear-gradient(-60deg,transparent 47%,#666 47% 50%,transparent 50%)}}
.wcs{{position:absolute;left:80px;right:80px;z-index:30;background:rgba(18,18,20,.88);border-radius:28px;padding:34px;box-shadow:0 40px 90px rgba(0,0,0,.6)}}
.wchead{{font:900 34px "Inter Display";letter-spacing:5px;color:{Y};text-align:center;margin-bottom:24px}}
.wgrid{{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}}
.wcell{{background:#2a2a2f;border-radius:18px;height:170px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;gap:8px}}
.wt{{font:900 36px "Inter Display";letter-spacing:3px}}
.wball{{width:70px;height:70px;border-radius:50%;background:{INK};color:{Y};font:400 46px Anton;display:flex;align-items:center;justify-content:center;transform:scale(0)}}
.wcount{{text-align:center;font-size:120px;color:#fff;margin-top:18px;line-height:1}}
.ftap{{position:absolute;left:140px;right:140px;z-index:32;background:rgba(18,18,20,.92);border-radius:36px;padding:60px 40px;
  display:flex;flex-direction:column;align-items:center;gap:40px;box-shadow:0 40px 100px rgba(0,0,0,.6)}}
.flogo{{width:560px}}
.fbtn{{position:relative;background:{Y};color:{INK};font:900 64px "Inter Display";letter-spacing:2px;padding:26px 70px;border-radius:20px;min-width:440px;text-align:center}}
.fdone{{position:absolute;left:0;right:0;top:26px;opacity:0}}
.finger{{position:absolute;left:58%;top:300px;font-size:130px}}
.fbell{{position:absolute;right:40px;top:30px;font-size:90px;transform:scale(0)}}
.fpop{{position:absolute;right:0;top:420px;z-index:65;display:flex;align-items:center;gap:16px;background:rgba(18,18,20,.92);
  color:#fff;font:700 32px "Inter Display";padding:16px 26px 16px 18px;border-radius:18px 0 0 18px;border-left:8px solid {Y}}}
.fpop b{{color:{Y}}}
.fpb{{background:{Y};color:{INK};font:900 26px "Inter Display";padding:8px 12px;border-radius:8px}}
.ntag{{position:absolute;left:70px;z-index:32;display:flex;gap:24px;align-items:stretch}}
.nbar{{width:14px;border-radius:7px;background:{Y}}}
.nn{{font-size:110px;color:#fff;line-height:1}}
.ns{{font:800 36px "Inter Display";letter-spacing:4px;color:{Y};margin-top:8px}}
.subtl{{position:absolute;left:60px;right:60px;text-align:center;z-index:60;font:800 62px "Inter Display";color:#fff;line-height:1.2;
  text-shadow:0 4px 18px rgba(0,0,0,.9),0 0 4px #000}}
.subtl b{{color:{Y}}}
.vote{{position:absolute;inset:0;z-index:20;background:#0d0d0f;overflow:hidden}}
.vl,.vr{{position:absolute;top:0;bottom:0;width:62%}}
.vl{{left:0;clip-path:polygon(0 0,100% 0,62% 100%,0 100%)}}
.vr{{right:0;clip-path:polygon(38% 0,100% 0,100% 100%,0 100%)}}
.vl img,.vr img{{width:100%;height:100%;object-fit:cover}}
.vname{{position:absolute;bottom:560px;font-size:120px;color:#fff;text-shadow:0 8px 30px rgba(0,0,0,.8)}}
.vl .vname{{left:60px}}
.vr .vname{{right:60px}}
.vor{{position:absolute;left:50%;top:860px;width:200px;height:200px;margin-left:-100px;border-radius:50%;background:{Y};color:{INK};
  font-size:110px;display:flex;align-items:center;justify-content:center;z-index:5;box-shadow:0 0 0 14px rgba(254,222,92,.25)}}
.endc{{position:absolute;inset:0;z-index:70;background:radial-gradient(90% 60% at 50% 45%,#1d1d21,#08080a);display:flex;flex-direction:column;
  align-items:center;justify-content:center;gap:40px}}
.elogo{{width:800px}}
.efol{{background:{Y};color:{INK};font:900 70px "Inter Display";padding:24px 70px;border-radius:22px}}
.esub{{font:700 40px "Inter Display";color:rgba(255,255,255,.7)}}

/* clean pass: smaller type, one text band, logo top-left */
.brand{{left:44px;top:196px;transform:none;background:rgba(18,18,20,.55);padding:8px 12px;border-radius:10px;gap:10px;opacity:.92}}
.brand img{{width:150px}}
.bfol{{font-size:17px;padding:5px 9px;border-radius:6px}}
.fbshade{{background:linear-gradient(180deg,rgba(13,13,15,.55) 0%,rgba(13,13,15,0) 16%,rgba(13,13,15,0) 46%,rgba(13,13,15,.78) 60%,rgba(13,13,15,.95) 74%,rgba(13,13,15,.97) 100%)}}
.fbshade.cover{{background:linear-gradient(180deg,rgba(13,13,15,.5) 0%,rgba(13,13,15,0) 16%,rgba(13,13,15,0) 46%,rgba(13,13,15,.75) 60%,rgba(13,13,15,.93) 76%,rgba(13,13,15,.96) 100%)}}
.words.tband{{left:{BAND_X}px;right:170px}}
.words{{text-shadow:0 4px 24px rgba(0,0,0,.55)}}
.odo .olab{{font-size:30px;letter-spacing:10px;margin-top:6px}}
.stampx{{left:{BAND_X}px;margin-left:0;width:auto;padding:0 28px;border-width:8px;border-radius:12px}}
.fpop{{top:1680px;left:44px;right:auto;border-radius:10px;border-left:6px solid {Y};font-size:24px;padding:10px 16px 10px 10px;gap:10px}}
.fpb{{font-size:18px;padding:5px 8px}}
.subtl{{left:{BAND_X}px;right:170px;text-align:left;font-size:46px;line-height:1.25}}
.ntag .nn{{font-size:84px}}
.ntag .ns{{font-size:28px}}
.ntag{{left:{BAND_X}px}}
.manual{{left:170px;width:740px;padding:36px 40px 30px}}
.mhead{{font-size:60px}}
.mrow{{font-size:32px;padding:11px 0}}
.wcs{{left:{BAND_X}px;right:170px;padding:22px}}
.wchead{{font-size:24px;margin-bottom:14px;letter-spacing:4px}}
.wgrid{{gap:12px}}
.wcell{{height:104px;border-radius:12px;gap:4px}}
.wt{{font-size:24px}}
.wball{{width:46px;height:46px;font-size:30px}}
.wcount{{font-size:70px;margin-top:10px}}
.hword{{font-size:150px}}
.htag{{font-size:30px}}
.vname{{font-size:70px;bottom:auto;top:330px}}
.vor{{width:150px;height:150px;margin-left:-75px;top:700px;font-size:80px}}
.ftap{{left:200px;right:200px;padding:44px 30px;gap:30px}}
.flogo{{width:420px}}
.fbtn{{font-size:48px;padding:20px 50px;min-width:340px}}
.fdone{{top:20px}}
.finger{{font-size:100px;top:230px}}
.tv{{left:150px;width:780px}}
.tvscreen{{height:520px}}

/* full-frame pass */
.glow{{position:absolute;inset:0;z-index:2}}
.player{{position:absolute;transform-origin:50% 100%;filter:drop-shadow(0 30px 50px rgba(0,0,0,.55))}}
.player img{{width:100%;height:100%;object-fit:contain;object-position:bottom}}
.giant{{position:absolute;left:0;right:0;text-align:center;line-height:.9;letter-spacing:-0.01em}}
.tracker{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;top:1770px;z-index:66}}
.tlab{{font:900 22px "Inter Display";letter-spacing:6px;color:rgba(255,255,255,.75)}}
.tyrs{{position:absolute;right:0;top:-34px;height:64px;width:260px;overflow:hidden;text-align:right}}
.tyr{{position:absolute;right:0;top:0;font:400 60px Anton;color:{Y};line-height:64px;opacity:0}}
.tbar{{margin-top:14px;height:14px;border-radius:7px;background:rgba(255,255,255,.12);overflow:hidden}}
.tfill{{height:100%;width:100%;background:linear-gradient(90deg,#2f6bff,{Y});transform-origin:left;transform:scaleX(0)}}
.tends{{display:flex;justify-content:space-between;font:800 18px "Inter Display";color:rgba(255,255,255,.45);margin-top:6px;letter-spacing:3px}}
.endc{{z-index:75}}

/* mixed pass: full photos + stat cards + VS split */
.fb.mono .fbcover > *,.fb.mono .fbfront{{filter:grayscale(1) brightness(.8) contrast(1.1)}}
.scard{{position:absolute;left:50%;z-index:46;background:rgba(18,18,22,.72);backdrop-filter:blur(12px);border:1px solid rgba(255,255,255,.12);
  border-radius:24px;padding:26px 30px 22px;text-align:center;box-shadow:0 30px 70px rgba(0,0,0,.5)}}
.sctag{{position:absolute;left:50%;top:-20px;transform:translateX(-50%);background:{Y};color:{INK};font:900 22px "Inter Display";letter-spacing:2px;
  padding:6px 14px;border-radius:999px;white-space:nowrap}}
.scnum{{font-family:"Inter Display";font-weight:900;font-style:italic;color:{Y};line-height:1;letter-spacing:-0.02em;text-shadow:0 0 40px rgba(254,222,92,.35)}}
.sclab{{font:900 24px "Inter Display";letter-spacing:4px;color:rgba(255,255,255,.85);margin-top:10px}}
.bital{{position:absolute;left:0;right:0;text-align:center;z-index:45}}
.bitx{{font-family:"Inter Display";font-weight:900;font-style:italic;letter-spacing:-0.02em;line-height:1;text-shadow:0 10px 40px rgba(0,0,0,.6)}}
.bisub{{font:900 26px "Inter Display";letter-spacing:6px;color:rgba(255,255,255,.8);margin-top:12px}}
.vsplit{{position:absolute;inset:0;z-index:20;background:#08080a}}
.vhalf{{position:absolute;left:0;right:0;height:958px;overflow:hidden}}
.vhalf.t{{top:0}}
.vhalf.b{{top:962px}}
.vhalf img{{width:100%;height:100%;object-fit:cover;object-position:50% 25%}}
.vshade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35),rgba(0,0,0,0) 30%,rgba(0,0,0,.25) 60%,rgba(0,0,0,.85))}}
.vhalf.t .vshade{{background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,0) 35%,rgba(0,0,0,.2) 55%,rgba(0,0,0,.88))}}
.vpanel{{position:absolute;left:{BAND_X}px;right:170px;bottom:40px}}
.vhalf.t .vpanel{{bottom:120px}}
.vhalf.b .vpanel{{bottom:330px}}
.vnm{{display:inline-block;background:{Y};color:{INK};font:900 24px "Inter Display";letter-spacing:3px;padding:6px 12px;border-radius:6px;margin-bottom:12px}}
.vrow{{display:flex;gap:16px;background:rgba(18,18,22,.75);border-radius:16px;padding:14px 18px}}
.vcell{{flex:1}}
.vk{{font:800 18px "Inter Display";letter-spacing:3px;color:rgba(255,255,255,.6)}}
.vv{{font-family:"Inter Display";font-weight:900;font-style:italic;font-size:64px;color:#fff;line-height:1.05}}
.vsb{{position:absolute;left:50%;top:900px;width:130px;height:130px;margin-left:-65px;border-radius:50%;background:{Y};color:{INK};
  font-size:66px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 12px rgba(254,222,92,.25);z-index:5}}

/* sachin records reel */
.layer{{position:absolute;inset:0;z-index:10;overflow:hidden;background:#08080a}}
.lyl{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform-origin:50% 40%}}
.lybase{{z-index:1;filter:brightness(.78)}}
.lyshade{{position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(8,8,10,.45) 0%,rgba(8,8,10,0) 18%,rgba(8,8,10,0) 50%,rgba(8,8,10,.85) 66%,rgba(8,8,10,.97) 100%)}}
.lytop{{z-index:3}}
.layer .giant{{z-index:2;text-shadow:0 10px 50px rgba(0,0,0,.35)}}
.prog{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46}}
.pgtop{{display:flex;align-items:baseline;gap:18px}}
.pgv{{font-size:240px;color:{Y};line-height:1}}
.pgu{{font:900 26px "Inter Display";letter-spacing:5px;color:rgba(255,255,255,.8)}}
.pgtrack{{position:relative;height:56px;margin-top:20px;border-radius:28px;background:rgba(255,255,255,.12)}}
.pgfill{{position:absolute;left:0;top:0;bottom:0;width:100%;border-radius:28px;transform-origin:left;transform:scaleX(0)}}
.pgline{{position:absolute;left:86%;top:-30px;bottom:-30px;border-left:5px dashed #fff}}
.pgline span{{position:absolute;left:12px;top:-44px;font:400 44px Anton;color:#fff}}
.hboard{{position:absolute;left:150px;right:150px;z-index:46;background:linear-gradient(180deg,#1f3d2a,#14281c);border:6px solid #c9a65a;
  border-radius:18px;padding:30px 40px 26px;box-shadow:0 40px 90px rgba(0,0,0,.55)}}
.hbh{{text-align:center;color:#e9cf8a;font-size:96px;letter-spacing:6px;line-height:1}}
.hbs{{text-align:center;color:#e9cf8a;font:800 22px "Inter Display";letter-spacing:5px;margin:6px 0 18px}}
.hbr{{display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(233,207,138,.25);padding:9px 6px;color:#f3e6c2;font:700 34px "Inter Display"}}
.hbr b{{font:400 46px Anton;padding:0 16px;border-radius:10px;display:inline-block}}
.hbf{{text-align:center;color:#e9cf8a;font:900 22px "Inter Display";letter-spacing:4px;margin-top:14px}}
.ladder{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46}}
.ldh{{font:900 24px "Inter Display";letter-spacing:5px;color:rgba(255,255,255,.8);margin-bottom:18px}}
.ldr{{display:flex;align-items:center;gap:22px;padding:10px 16px;border-radius:14px;margin-bottom:10px;background:rgba(255,255,255,.05)}}
.ldp{{width:70px;font-size:76px;color:#fff;text-align:center;line-height:1}}
.ldbar{{flex:1;height:40px}}
.ldf{{height:100%;border-radius:10px;background:{Y};transform-origin:left}}
.ldn{{width:130px;text-align:right;font-size:60px;color:{Y}}}
.ldr.three .ldp{{color:{RED}}}
.ldzero{{position:absolute;left:300px;top:212px;font-size:190px;color:{RED};line-height:1;text-shadow:0 0 40px rgba(229,72,77,.6);opacity:0}}
.tally{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;top:1700px;z-index:66}}
.tlab2{{font:900 22px "Inter Display";letter-spacing:6px;color:rgba(255,255,255,.75);margin-bottom:10px}}
.tslots{{display:flex;gap:14px}}
.tslot{{position:relative;flex:1;height:96px;border-radius:14px;background:rgba(18,18,22,.82);border:1px solid rgba(255,255,255,.14);display:flex;align-items:center;justify-content:center}}
.tq{{font:400 56px Anton;color:rgba(255,255,255,.35)}}
.tv{{position:absolute;font-size:58px;color:{Y};opacity:0}}
.tx{{position:absolute;right:-6px;top:-14px;font:900 17px "Inter Display";font-style:normal;letter-spacing:2px;color:#fff;background:{RED};padding:3px 8px;border-radius:6px;opacity:0}}
.vote4{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;top:640px;z-index:46;display:grid;grid-template-columns:1fr 1fr;gap:26px}}
.v4p{{height:250px;border-radius:26px;background:{Y};color:{INK};font-size:150px;display:flex;align-items:center;justify-content:center;box-shadow:0 30px 60px rgba(0,0,0,.45)}}
.v4c{{grid-column:1 / 3;margin-top:14px;padding:24px 30px;border-radius:999px;background:rgba(255,255,255,.12);color:#fff;font:800 40px "Inter Display";text-align:center}}

/* anderson reel */
.bcount{{position:absolute;right:44px;top:190px;z-index:80;background:rgba(18,18,22,.82);border:1px solid rgba(255,255,255,.14);border-radius:14px;
  padding:10px 16px;text-align:right;transform-origin:right top}}
.bclab{{font:900 16px "Inter Display";letter-spacing:4px;color:rgba(255,255,255,.7)}}
.bcnum{{font-size:56px;color:{Y};line-height:1.05}}
.blocks{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46}}
.bkr{{margin-bottom:26px}}
.bkl{{font:900 24px "Inter Display";letter-spacing:5px;color:rgba(255,255,255,.85);margin-bottom:8px}}
.bkb{{height:92px;border-radius:14px;background:{Y};transform-origin:left;display:flex;align-items:center;padding-left:20px;box-shadow:0 20px 50px rgba(0,0,0,.4)}}
.bkb span{{font-size:66px;color:{INK}}}
.bars2{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46}}
.b2r{{display:flex;align-items:center;gap:20px;margin-bottom:36px}}
.b2n{{width:300px;font-size:64px;color:#fff}}
.b2t{{flex:1;height:70px;border-radius:12px;background:rgba(255,255,255,.08);overflow:hidden}}
.b2f{{height:100%;transform-origin:left}}
.b2v{{width:150px;text-align:right;font-size:96px;color:{Y}}}
.xcard{{position:absolute;left:120px;right:120px;z-index:46;background:#f2ede3;border-radius:16px;padding:30px 40px;box-shadow:0 40px 90px rgba(0,0,0,.55)}}
.xh{{font-size:74px;color:#7a1220;letter-spacing:3px;border-bottom:4px solid #7a1220;padding-bottom:8px;margin-bottom:12px}}
.xr{{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid rgba(0,0,0,.12);padding:12px 4px;font:700 28px "Inter Display";color:#444}}
.xr b{{font:400 46px Anton;color:{INK}}}
.fb.mono img,.fb.mono video{{filter:grayscale(1) contrast(1.05)}}
.tweet{{position:absolute;left:56px;right:56px;background:#fff;color:#0f1419;border-radius:30px;padding:34px 38px 40px;box-shadow:0 40px 90px rgba(0,0,0,.55)}}
.twh{{display:flex;align-items:center;gap:20px;margin-bottom:22px}}
.twh img{{width:96px;height:96px;border-radius:50%;object-fit:cover;object-position:50% 20%}}
.twh b{{display:block;font:900 40px "Inter Display"}} .twh b i{{font-style:normal;color:#1d9bf0}}
.twh span{{font:500 32px "Inter Display";color:#536471}} .twh em{{margin-left:auto;font-style:normal;font:900 52px "Inter Display"}}
.twb{{font:500 54px/1.3 "Inter Display"}}
.twl{{border-radius:8px;padding:0 4px;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.leave{{position:absolute;left:0;right:0;height:760px;z-index:40}}
.lvpitch{{position:absolute;left:290px;right:290px;top:80px;bottom:0;background:linear-gradient(180deg,rgba(214,190,140,.15),rgba(214,190,140,.55));clip-path:polygon(38% 0,62% 0,100% 100%,0 100%)}}
.lvst{{position:absolute;left:430px;top:420px;width:220px;height:300px;display:flex;justify-content:space-between}}
.lvst i{{width:26px;height:300px;border-radius:13px;background:#f3efe6;box-shadow:0 10px 24px rgba(0,0,0,.5)}}
.lvst b{{position:absolute;left:-6px;right:-6px;top:-14px;height:14px;border-radius:7px;background:#f3efe6}}
.lvball{{position:absolute;left:420px;top:380px;width:90px;height:90px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ff6b6b,#a3161b 70%);box-shadow:0 0 30px rgba(255,80,80,.6)}}
.lvoff{{position:absolute;left:660px;top:740px;font:900 30px "Inter Display";letter-spacing:3px;color:{Y}}}
.styles3{{position:absolute;left:44px;right:44px;z-index:44;display:flex;gap:22px}}
.s3t{{flex:1;border-radius:26px;overflow:hidden;background:#222;box-shadow:0 30px 60px rgba(0,0,0,.5);position:relative;height:560px}}
.s3t img{{width:100%;height:100%;object-fit:cover;object-position:50% 20%}}
.s3t b{{position:absolute;left:0;right:0;bottom:0;text-align:center;font-size:64px;padding:14px 0}}
.vote3{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;top:620px;z-index:46;display:flex;flex-direction:column;gap:22px}}
.v3p{{height:170px;border-radius:26px;background:{Y};color:{INK};display:flex;align-items:center;gap:40px;padding:0 50px;box-shadow:0 30px 60px rgba(0,0,0,.45)}}
.v3p b{{font-size:130px}} .v3p span{{font:900 64px "Inter Display";letter-spacing:2px}}
.ledger{{position:absolute;left:64px;right:64px;z-index:44;background:rgba(14,14,16,.9);border-radius:28px;padding:30px 34px;box-shadow:0 30px 80px rgba(0,0,0,.5),inset 0 0 0 2px rgba(255,255,255,.08)}}
.lgh{{font:900 30px "Inter Display";letter-spacing:4px;color:{Y};margin-bottom:16px}}
.lgr{{display:flex;align-items:center;gap:22px;padding:5px 16px;border-radius:12px;font:800 34px "Inter Display";color:rgba(255,255,255,.72)}}
.lgr b{{font:400 40px Anton;width:110px;color:#fff}} .lgr span{{flex:1}} .lgr em{{font-style:normal;font-weight:900}}
.lgr.won{{background:{Y};color:{INK}}} .lgr.won b{{color:{INK}}}
.lgr.lost{{background:rgba(229,72,77,.9);color:#fff}}
.lgr.gill{{background:#3ddc84;color:{INK}}} .lgr.gill b{{color:{INK}}}
.vote2{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;top:700px;z-index:46;display:flex;flex-direction:column;align-items:stretch;gap:24px}}
.v2p{{height:230px;border-radius:26px;background:{Y};color:{INK};font-size:160px;display:flex;align-items:center;justify-content:center;box-shadow:0 30px 60px rgba(0,0,0,.45)}}
.v2p.red{{background:{RED};color:#fff}}
.v2or{{text-align:center;font-size:70px;color:rgba(255,255,255,.7);line-height:1}}
/* ---- workload additions ---- */
.carbig{{position:absolute;left:0;right:0;z-index:40;display:flex;flex-direction:column;align-items:center;gap:26px}}
.caricon{{background:{CAR_URL} center/contain no-repeat;filter:drop-shadow(0 20px 40px rgba(0,0,0,.6))}}
.carlab{{font-size:88px;color:#fff}}
.carsub{{font:800 36px "Inter Display";color:{Y};letter-spacing:2px}}
.stack{{position:absolute;left:0;right:0;z-index:40;display:grid;justify-content:center;gap:6px 12px}}
.scar,.pcar,.rcar{{background:{CAR_URL} center/contain no-repeat}}
.scar{{height:62px}}
.park{{position:absolute;left:0;right:0;z-index:40;display:grid;justify-content:center;gap:4px 4px}}
.pcar{{height:26px}}
.race{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46;display:flex;flex-direction:column;gap:60px}}
.rrow{{display:flex;flex-direction:column;gap:14px}}
.rname{{font-size:70px;color:#fff}}
.ricons{{display:flex;flex-wrap:wrap;gap:6px;min-height:120px}}
.rcar{{display:inline-block;width:72px;height:30px}}
.rval{{font-size:150px;line-height:1}}
.rkey{{font:600 26px "Inter Display";color:#aaa;letter-spacing:2px}}
.calc{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46;display:flex;flex-direction:column;gap:10px}}
.cline{{font-size:150px;line-height:1.05}}
.parrow{{position:absolute;left:0;right:0;height:560px;z-index:40}}
.pground{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;bottom:0;height:10px;background:#fff;border-radius:5px}}
.pshaft{{position:absolute;left:50%;margin-left:-14px;bottom:10px;width:28px;height:420px;background:{Y};transform-origin:bottom}}
.phead{{position:absolute;left:50%;margin-left:-60px;bottom:420px;width:0;height:0;border-left:60px solid transparent;border-right:60px solid transparent;border-bottom:90px solid {Y}}}
.ptxt{{position:absolute;left:0;right:0;bottom:-90px;text-align:center;font:900 48px "Inter Display";letter-spacing:6px;color:#fff;text-shadow:0 4px 20px #000}}
.vq{{position:absolute;left:0;right:0;bottom:430px;text-align:center;font:900 52px "Inter Display";color:#fff;z-index:5;text-shadow:0 6px 24px #000}}
.vote .vname{{text-shadow:0 8px 30px rgba(0,0,0,.9)}}
.gfx{{position:absolute;inset:0;z-index:12;background:#0b0d0c;overflow:hidden}}
.gfx .gback{{position:absolute;inset:-80px;width:calc(100% + 160px);height:calc(100% + 160px);object-fit:cover;filter:blur(50px) brightness(.35)}}
.gimg{{position:absolute;left:0;top:0;transform-origin:0 0;box-shadow:0 40px 120px rgba(0,0,0,.7)}}
.gimg img{{width:100%;height:100%;display:block}}
.gring{{position:absolute;border:12px solid {Y};border-radius:40px;box-shadow:0 0 40px rgba(254,222,92,.8),inset 0 0 30px rgba(254,222,92,.35)}}
.gtag{{position:absolute;left:{BAND_X}px;top:170px;background:{Y};color:{INK};font:900 32px "Inter Display";letter-spacing:3px;padding:10px 18px;border-radius:8px;z-index:3}}
.fzoom{{position:absolute;inset:0;z-index:12;background:#000;overflow:hidden}}
.fzin{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;transform-origin:0 0}}
.fzin video{{width:100%;height:100%;object-fit:cover}}
.fring{{position:absolute;left:430px;top:1070px;width:220px;height:220px;border-radius:50%;border:12px solid {Y};box-shadow:0 0 40px rgba(254,222,92,.8)}}
.ftag{{position:absolute;left:670px;top:1150px;background:{Y};color:{INK};font:900 40px "Inter Display";letter-spacing:3px;padding:10px 18px;border-radius:8px}}
.farrow{{position:absolute;left:510px;top:640px;width:60px;height:420px;transform-origin:bottom}}
.fshaft{{position:absolute;left:16px;top:80px;bottom:0;width:28px;background:{Y};box-shadow:0 0 30px rgba(254,222,92,.7)}}
.fhead{{position:absolute;left:-30px;top:0;width:0;height:0;border-left:60px solid transparent;border-right:60px solid transparent;border-bottom:90px solid {Y}}}
.fatxt{{position:absolute;left:0;right:0;top:540px;text-align:center;font:900 54px "Inter Display";letter-spacing:6px;color:#fff;text-shadow:0 4px 24px #000}}
.fzoom .fback{{position:absolute;inset:-80px;width:calc(100% + 160px);height:calc(100% + 160px);object-fit:cover;filter:blur(40px) brightness(.45)}}
"""


# ----------------------------------------------------------------------------- audio

def load_vo():
    p = os.path.join(HERE, "out", "vo_reel.wav")
    if not os.path.exists(p):
        return np.zeros(int(SR * TOTAL), np.float32)
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def build_audio():
    n = int(SR * TOTAL)
    vo = np.zeros(n, np.float32)
    v = load_vo()
    vo[: min(n, len(v))] = v[:n]
    # tense bed: a pulse that builds through the courts, drops for the question
    from soundtrack import A_MINOR  # noqa: E402
    m = norm(reverb(pad(A_MINOR, TOTAL + 2, bar=4.0, cutoff=1100), 2.5, 0.4)) * 0.55
    t0, t1 = at("proof"), at("ask")
    m = m[:n] + section(norm(pulse(t1 - t0 + 1, 100, lambda t: min(1, 0.3 + t / 30))) * 0.5, t0, TOTAL, 0.6, 1.0)[:n]
    m = section(m, 0.0, TOTAL, 0.2, 1.2)
    hop = 441
    env = np.abs(vo[: len(vo) // hop * hop]).reshape(-1, hop).max(1)
    env = np.convolve(env > 0.03, np.ones(30), "same") > 0
    duck = np.convolve(np.repeat(np.where(env, 0.5, 1.0), hop), np.ones(4410) / 4410, "same")
    m[: len(duck)] *= duck
    fx = np.zeros(n)
    cache = {}

    def put(name, t, g):
        if name not in cache:
            cache[name] = getattr(sfx, name)()
        music.add(fx, cache[name], max(0, t), g)

    # SFX kept low (about half the Centurion reel): user asked for quieter whooshes and drops
    gains = {"boom": ("impact", 0.0, 0.2), "whoosh": ("whoosh", -0.12, 0.08), "impact": ("impact", 0.0, 0.13), "soft": ("pop", 0.0, 0.05),
             "pop": ("pop", 0.0, 0.08), "stamp": ("impact", 0.0, 0.16), "tick": ("tick", 0.0, 0.12),
             "ding": ("ding", 0.0, 0.10)}
    for t, kind in events:
        if kind == "roll":
            for k in range(8):
                put("tick", t + 0.05 * k, 0.06)
        else:
            name, off, g = gains[kind]
            put(name, t + off, g)
    mix = vo * 0.95 + m * 0.2 + fx * 0.55
    mix = np.tanh(mix * 1.05) / np.tanh(1.05)
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with wave.open(os.path.join(HERE, "out", "reel_soundtrack.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())


def build_page():
    shutil.copy(os.path.join(ROOT, "anderson", "node_modules", "gsap", "dist", "gsap.min.js"), os.path.join(OUT, "gsap.min.js"))
    shutil.copy(os.path.join(ROOT, "kohli_countdown", "assets", "logo.png"), os.path.join(MEDIA, "logo.png"))
    shutil.copy(os.path.join(FONTS, "anton", "files", "anton-latin-400-normal.woff2"), os.path.join(MEDIA, "anton.woff2"))
    shutil.copy(os.path.join(FONTS, "playfair-display", "files", "playfair-display-latin-400-italic.woff2"), os.path.join(MEDIA, "playfair-i.woff2"))
    for wt in ("500", "800", "900"):
        shutil.copy(os.path.join(FONTS, "inter", "files", f"inter-latin-{wt}-normal.woff2"), os.path.join(MEDIA, f"inter{wt}.woff2"))
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-width="{W}" data-height="{H}" data-fps="{FPS}" data-duration="{TOTAL}">
<div class="brand"><img src="media/logo.png"><span class="bfol" id="bfol">+ FOLLOW</span></div>
{chr(10).join(els)}
</div>
<script src="gsap.min.js"></script>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
for (let t = 3; t < {TOTAL} - 3; t += 6) tl.to("#bfol",{{scale:1.18,duration:0.25,yoyo:true,repeat:1,ease:"power2.out"}},t);
tl.set({{}},{{}},{TOTAL});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script></body></html>"""
    with open(os.path.join(OUT, "index.html"), "w") as f:
        f.write(page)


if __name__ == "__main__":
    build_page()
    build_audio()
    print(f"reel {TOTAL:.1f}s ({'voiceover timing' if HAS_VO else 'estimated timing, no voiceover yet'})")
    print(", ".join(f"{k} {v[0]}-{v[1]}" for k, v in T.items()))

