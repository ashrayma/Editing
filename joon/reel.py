#!/usr/bin/env python3
"""Siddharth Joon reel (1080x1920, ~58 s): "Rohit aur Bumrah se zyada salary".

    python3 build_vo.py      ->  out/vo.wav + out/beats.json (clean takes from the user's recording)
    python3 build_assets.py  ->  DPL shots, poster, cut-outs (once)
    python3 reel.py          ->  reel/index.html + out/soundtrack.wav, then render with HyperFrames (see make.sh)

Layout follows the user's ABD 2015 reel: dark stage, yellow-circle cut-outs, frosted stat cards, one-word
English captions, a "TRUE CRICKET FAN?" follow card and a two-option question at the end. Components are the
Sehwag reel's (today/reel.py) plus a few new ones for this story (salary bars, transfer, bidding, twin check).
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
from soundtrack import norm, section  # noqa: E402

OUT = os.path.join(HERE, "reel")
MEDIA = os.path.join(OUT, "media")
ASSETS = os.path.join(HERE, "assets")
W, H, FPS = 1080, 1920, 30
Y, INK, RED = "#FEDE5C", "#121214", "#E5484D"
LSG_C, DC_C, DC_R = "#1D6FD8", "#17479E", "#EF1B23"
SR = sfx.SR
LEAD, GAP, END_HOLD = 0.15, 0.22, 1.8
BAND_X, BAND_Y = 64, 1130

LINES = [
    ("who", "Kaun hai Siddharth Joon?"),
    ("salary", "Woh ladka jise IPL mein Rohit aur Jasprit Bumrah, dono se zyada salary milegi."),
    ("hook", "20 saal ka ladka. Delhi ke liye ek bhi senior match nahi khela. Aur LSG ne usse khareeda, 19 crore 75 lakh mein."),
    ("base", "Base price sirf 30 lakh tha. Yaani apni keemat se 65 guna zyada."),
    ("record", "IPL history ka sabse mehenga uncapped player."),
    ("prev", "Pichla record 14 crore aur 20 lakh ka tha."),
    ("profile", "Left-handed batter, top order, wicket keeper."),
    ("dpl", "Delhi Premier League 2026 mein 34 chhakke maare. Poore season mein uska strike rate 200 se upar tha."),
    ("pant", "June mein LSG ne Rishabh Pant ko wapas Delhi bhej diya."),
    ("pant27", "Wahi Pant jise unhone 27 crore mein khareeda tha."),
    ("gone", "Delhi ka left-handed keeper gaya,"),
    ("mirror", "toh LSG ne Delhi ka hi ek aur left-handed batter keeper dhoondh liya."),
    ("rival", "Aur bidding mein saamne kaun tha? Delhi Capitals."),
    ("test", "Ek ne India ko Test match jitaaye hain."),
    ("noball", "Doosre ne abhi tak IPL ki gend tak nahi kheli hai."),
    ("vote", "Steal ya gamble? Ek word mein comment karo."),
    ("follow", "And if you are a true cricket fan, you must follow this page."),
]

# one-word English captions (ABD reel style), at their spoken time in the raw take
KEYWORDS = {
    "who": [(2.30, "WHO IS"), (2.74, "SIDDHARTH JOON?")],
    "salary": [(4.04, "THE BOY"), (5.06, "WHO'LL EARN"), (5.18, "ROHIT"), (5.68, "BUMRAH"), (6.52, "MORE THAN BOTH")],
    "hook": [(8.16, "20 YEARS OLD"), (9.24, "DELHI"), (9.82, "NOT ONE"), (10.18, "SENIOR MATCH"), (11.32, "LSG"), (11.98, "BOUGHT HIM"), (12.42, "₹19.75 CRORE")],
    "base": [(14.70, "BASE PRICE"), (15.82, "₹30 LAKH"), (16.58, "THAT'S"), (17.74, "65X MORE")],
    "record": [(21.80, "IPL HISTORY'S"), (22.74, "MOST EXPENSIVE"), (23.54, "UNCAPPED")],
    "prev": [(25.93, "PREVIOUS RECORD"), (26.94, "₹14.20 CRORE")],
    "profile": [(32.00, "LEFT-HANDED"), (33.06, "TOP ORDER"), (33.86, "KEEPER")],
    "dpl": [(35.40, "DPL 2026"), (37.08, "34 SIXES"), (38.04, "WHOLE SEASON"), (38.98, "STRIKE RATE"), (39.82, "200+")],
    "pant": [(54.00, "JUNE"), (54.42, "LSG"), (55.02, "RISHABH PANT"), (55.60, "BACK TO DELHI")],
    "pant27": [(59.16, "THE SAME PANT"), (60.32, "₹27 CRORE")],
    "gone": [(61.94, "DELHI'S"), (62.48, "LEFTY KEEPER"), (63.32, "GONE")],
    "mirror": [(63.95, "SO LSG"), (64.96, "FROM DELHI"), (65.84, "ANOTHER"), (66.18, "LEFTY KEEPER")],
    "rival": [(68.04, "IN THE BIDDING"), (68.96, "WHO WAS AGAINST?"), (69.76, "DELHI CAPITALS")],
    "test": [(70.80, "ONE"), (71.18, "WON INDIA"), (71.62, "TEST MATCHES")],
    "noball": [(73.08, "THE OTHER"), (73.84, "HASN'T FACED"), (74.30, "ONE IPL BALL")],
    "vote": [(75.86, "STEAL"), (76.32, "OR"), (76.44, "GAMBLE?"), (76.96, "ONE WORD"), (77.42, "COMMENT")],
    "follow": [(79.36, "TRUE CRICKET FAN?"), (80.96, "FOLLOW"), (81.42, "THIS PAGE")],
}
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
        f'<div class="efol" id="{i}f">+ FOLLOW</div><div class="esub" id="{i}s">for every cricket memory</div></div>')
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



# ----------------------------------------------------------------------------- components new in the Joon reel

RAW = json.load(open(os.path.join(HERE, "out", "beats.json")))["raw"] if HAS_VO else {}


def rt(lid, raw):
    """A time in the user's raw recording -> the same moment on the reel timeline."""
    return round(T[lid][0] + raw - RAW[lid], 2) if lid in RAW else at(lid)


def kw_captions(skip=()):
    """One English word or phrase at a time, bottom centre (ABD reel)."""
    ids = [k for k, _ in LINES]
    for lid in ids:
        if lid in skip or lid not in KEYWORDS:
            continue
        items = [(rt(lid, r), w) for r, w in KEYWORDS[lid]]
        end = T[lid][1] + 0.15
        for k, (t, w) in enumerate(items):
            t1 = items[k + 1][0] if k + 1 < len(items) else end
            i = nid("kw")
            hi = any(c.isdigit() for c in w) or w.endswith("?")
            add(f'<div id="{i}" class="kw anton clip" data-start="{t}" data-duration="{round(max(0.2, t1 - t), 2)}"'
                f'{" style=\"color:" + Y + "\"" if hi else ""}>{html.escape(w)}</div>')
            anim(f'tl.fromTo("#{i}",{{scale:0.8,opacity:0}},{{scale:1,opacity:1,duration:0.16,ease:"back.out(2.5)"}},{t})')


def circle_cut(slot, start, dur, cy=900, r=330, h=None, color=Y, enter="up", x_off=0, z=30, out_left=None):
    """ABD reel: yellow disc with the player cut-out standing in front of it, head breaking out of the top."""
    i = nid("cc")
    events.append((start, "whoosh"))
    rel, _ = asset(slot)
    from PIL import Image
    with Image.open(os.path.join(OUT, rel)) as im:
        ar = im.width / im.height
    h = h or round(r * 2.45)
    w = round(h * ar)
    cx = W // 2 + x_off
    add(f'<div id="{i}" class="ccut clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<div class="cdisc" id="{i}d" style="left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px;background:{color}"></div>'
        f'<div class="cimg" id="{i}p" style="left:{cx - w // 2}px;top:{cy + r - h + 40}px;width:{w}px;height:{h}px">'
        f'<img src="{rel}"></div></div>')
    anim(f'tl.fromTo("#{i}d",{{scale:0}},{{scale:1,duration:0.6,ease:"back.out(1.6)"}},{start})')
    frm = {"up": "y:300,opacity:0", "left": "x:-700,opacity:0", "right": "x:700,opacity:0"}[enter]
    anim(f'tl.fromTo("#{i}p",{{{frm}}},{{x:0,y:0,opacity:1,duration:0.75,ease:"expo.out"}},{round(start + 0.1, 2)})')
    anim(f'tl.to("#{i}p",{{scale:1.04,duration:{max(0.5, dur - 0.9)},ease:"none"}},{round(start + 0.85, 2)})')
    if out_left:
        events.append((out_left, "whoosh"))
        anim(f'tl.to("#{i}",{{x:-1200,duration:0.5,ease:"power3.in"}},{out_left})')
    else:
        anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')
    return i


def salary_bars(title, rows, start, dur, y, times, unit="CR"):
    """Frosted card of horizontal bars: rows (name, value, slot or None, colour). Each bar grows at its time."""
    i = nid("sb")
    vmax = max(v for _, v, _, _ in rows)
    body = []
    for k, (name, v, slot, col) in enumerate(rows):
        ph = f'<img class="sbph" src="{asset(slot)[0]}">' if slot else ""
        body.append(f'<div class="sbrow" id="{i}r{k}">{ph}<div class="sbmain"><div class="sbname">{html.escape(name)}</div>'
                    f'<div class="sbtrack"><div class="sbfill" id="{i}f{k}" style="background:{col};width:{v / vmax * 100:.1f}%"></div>'
                    f'<div class="sbval anton" id="{i}v{k}">₹{f"{v:.2f}".replace(".00", "")} {unit}</div></div></div></div>')
    add(f'<div id="{i}" class="sbars clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="sbtitle">{html.escape(title)}</div>{"".join(body)}</div>')
    anim(f'tl.fromTo("#{i}",{{y:160,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{start})')
    for k, t in enumerate(times):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0.25}},{{opacity:1,duration:0.2}},{t})')
        anim(f'tl.fromTo("#{i}f{k}",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},{t})')
        anim(f'tl.fromTo("#{i}v{k}",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.4}},{round(t + 0.25, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')
    return i


def chips(items, start, dur, y, times, color=Y):
    """Stacked pills that slide in one by one (left-handed / top order / keeper)."""
    i = nid("ch")
    rows = "".join(f'<div class="chip" id="{i}{k}" style="background:{color}">{html.escape(t)}</div>' for k, t in enumerate(items))
    add(f'<div id="{i}" class="chips clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{rows}</div>')
    for k, t in enumerate(times):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}{k}",{{x:-500,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"expo.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def transfer(start, dur, y, t_move):
    """LSG -> DC badge with Pant's name sliding along the arrow."""
    i = nid("tr")
    add(f'<div id="{i}" class="xfer clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="xb" style="background:{LSG_C}">LSG</div><div class="xarrow"><div class="xline" id="{i}l"></div>'
        f'<div class="xtag" id="{i}t">TRADED</div></div><div class="xb" id="{i}d" style="background:{DC_C};box-shadow:inset 0 -10px 0 {DC_R}">DC</div></div>')
    anim(f'tl.fromTo("#{i}",{{y:100,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{start})')
    events.append((t_move, "whoosh"))
    anim(f'tl.fromTo("#{i}l",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.inOut"}},{t_move})')
    anim(f'tl.fromTo("#{i}t",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.4}},{round(t_move + 0.2, 2)})')
    anim(f'tl.fromTo("#{i}d",{{scale:1}},{{scale:1.15,duration:0.2,yoyo:true,repeat:1}},{round(t_move + 0.55, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def twin_check(start, dur, y, times):
    """PANT | JOON side by side with three matching ticks."""
    i = nid("tw")
    rows = ["LEFT-HANDED", "FROM DELHI", "WICKETKEEPER"]
    head = (f'<div class="twhead"><div class="twp"><img src="{asset("cut_pant")[0]}"><span>PANT</span></div>'
            f'<div class="twp"><img src="{asset("cut_joon")[0]}"><span>JOON</span></div></div>')
    body = "".join(f'<div class="twrow" id="{i}r{k}"><b>✓</b><span>{r}</span><b>✓</b></div>' for k, r in enumerate(rows))
    add(f'<div id="{i}" class="twin clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{head}{body}</div>')
    anim(f'tl.fromTo("#{i}",{{y:200,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{start})')
    for k, t in enumerate(times):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def bidding(start, dur, y, reveal):
    """Auction paddles: LSG and DC raising in turn while the price climbs ₹0.30 -> ₹19.75 CR; DC lights up at `reveal`."""
    i = nid("bd")
    add(f'<div id="{i}" class="bid clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="bprice"><span class="bpl">CURRENT BID</span><span class="bpv anton" id="{i}n">₹0.30 CR</span></div>'
        f'<div class="paddles"><div class="pad" id="{i}a" style="background:{LSG_C}"><span>LSG</span></div>'
        f'<div class="pad" id="{i}b" style="background:{DC_C};box-shadow:inset 0 -14px 0 {DC_R}"><span>DC</span></div></div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,y:120}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{start})')
    climb = round(reveal - start + 0.6, 2)
    anim(f';(()=>{{const o={{v:0.3}};const el=document.getElementById("{i}n");tl.to(o,{{v:19.75,duration:{climb},ease:"power2.in",'
         f'onUpdate:()=>{{el.textContent="₹"+o.v.toFixed(2)+" CR";}}}},{round(start + 0.2, 2)});}})()')
    k, t = 0, start + 0.3
    while t < reveal + 0.3:
        p = "a" if k % 2 == 0 else "b"
        events.append((round(t, 2), "tick"))
        anim(f'tl.to("#{i}{p}",{{y:-70,duration:0.16,yoyo:true,repeat:1,ease:"power2.out"}},{round(t, 2)})')
        t += max(0.22, 0.5 - 0.04 * k)
        k += 1
    events.append((reveal, "impact"))
    anim(f'tl.to("#{i}b",{{scale:1.18,y:-40,duration:0.35,ease:"back.out(2)"}},{reveal})')
    anim(f'tl.to("#{i}a",{{opacity:0.45,duration:0.3}},{reveal})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def choice(start, dur, y, a="STEAL", b="GAMBLE"):
    """Two answer buttons with a typing comment pill (ABD 'Agree or Disagree?')."""
    i = nid("vo")
    add(f'<div id="{i}" class="choice clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="cbtns"><div class="cbtn y" id="{i}a">🔥 {a}</div><div class="cbtn" id="{i}b">🎲 {b}</div></div>'
        f'<div class="cmt"><span class="cav"></span><div><div class="cu">you</div><div class="ct2" id="{i}t"></div></div></div>'
        f'<div class="chint">Tell me in the comments 👇</div></div>')
    anim(f'tl.fromTo("#{i}a",{{x:-500,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}b",{{x:500,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{round(start + 0.12, 2)})')
    events.append((start, "whoosh"))
    word = "Steal 🔥"
    for k in range(1, len(word) + 1):
        t = round(start + 1.0 + 0.11 * k, 2)
        anim(f'tl.set("#{i}t",{{textContent:{json.dumps(word[:k])}}},{t})')
        if k % 2:
            events.append((t, "tick"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


# ----------------------------------------------------------------------------- the reel

def build_scenes():
    BLUE, PURPLE, RED_G, GOLD, DCB = ("rgba(40,90,255,.55)", "rgba(140,60,255,.5)", "rgba(230,50,60,.5)",
                                      "rgba(254,190,40,.45)", "rgba(23,71,158,.75)")

    # 0:00 the auction poster (₹19.75 CR on his face), then where that salary sits
    sal_end = at("hook")
    fb("poster", 0.0, sal_end, front=True)
    words(["WHO IS", "SIDDHARTH JOON?"], 0.08, at("salary") - 0.08 + 0.15, 1400, size=104, colors=["#fff", Y], align="band", z=45, sfx_kind="impact")
    s = at("salary")
    salary_bars("IPL 2027 SALARY", [("SIDDHARTH JOON", 19.75, "cut_joon", Y), ("JASPRIT BUMRAH", 18, "cut_bumrah", "#5a8cff"),
                                     ("ROHIT SHARMA", 16.30, "cut_rohit", "#5a8cff")],
                s, sal_end - s, 1080, [rt("salary", 6.52), rt("salary", 5.68), rt("salary", 5.18)])

    # 20 years old, no senior match, then the hammer
    s = at("hook")
    sold = rt("hook", 12.30)
    fb("j_face", s, 1.75)
    mid = round(s + 1.75 + (sold - s - 1.75) / 2, 2)
    fb("j_six1", s + 1.75, round(mid - s - 1.75, 2))
    fb("j_six1b", mid, round(sold - mid, 2))
    pill_top("20 YEARS OLD", s + 0.1, sold - s - 0.1, y=300)
    stat_card(0, "SENIOR MATCHES FOR DELHI", rt("hook", 9.82), round(sold - rt("hook", 9.82), 2), 1060, width=620, size=170)
    d = until_next("hook") - (sold - s)
    glow(sold, d, BLUE)
    circle_cut("cut_joon", sold, d, cy=820, r=320)
    big_italic("₹19.75 CR", sold + 0.15, d - 0.15, 1240, size=190, color=Y, sub="SOLD TO LSG")
    stamp("SOLD", round(sold + 0.5, 2), round(d - 0.5, 2), 420, color=RED, rot=-10, size=110)

    # 30 lakh -> 19.75 crore = 65x
    s, d = at("base"), until_next("base")
    fb("j_shot4", s, d, blur=True)
    headline(["Base price", "₹30 lakh."], s, d, size=96, y=290)
    stat_card(30, "BASE PRICE", rt("base", 15.82), round(s + d - rt("base", 15.82), 2), 640, prefix="₹", suffix=" LAKH", width=640, size=130)
    giant("65X", rt("base", 17.74), round(s + d - rt("base", 17.74), 2), 960, size=420, color=Y)

    # most expensive uncapped player, previous record
    s, d = at("record"), until_next("record")
    fb("j_shot5", s, d)
    pill_top("IPL HISTORY", s + 0.1, d - 0.1, y=300)
    headline(["Most expensive", "uncapped player."], s + 0.2, d - 0.2, size=92, y=360)
    s, d = at("prev"), until_next("prev")
    glow(s, d, PURPLE)
    headline(["Uncapped", "record."], s, d, size=96, y=300)
    salary_bars("MOST EXPENSIVE UNCAPPED BUY", [("PRASHANT VEER / KARTIK SHARMA · 2026", 14.20, None, "#8f8f99"),
                                                ("SIDDHARTH JOON · 2027", 19.75, None, Y)],
                s, d, 720, [rt("prev", 26.94), round(rt("prev", 26.94) + 0.9, 2)])

    # profile
    s, d = at("profile"), until_next("profile")
    fb("j_face3", s, d)
    chips(["LEFT-HANDED", "TOP ORDER", "WICKETKEEPER"], s, d, 1080,
          [rt("profile", 32.0), rt("profile", 33.06), rt("profile", 33.86)])

    # DPL 2026 sixes + strike rate, three hits
    s, d = at("dpl"), until_next("dpl")
    a, b = round(s + 1.6, 2), round(s + 3.2, 2)
    fb("j_shot6", s, a - s)
    fb("j_shot8", a, b - a)
    fb("j_fist", b, round(s + d - b, 2))
    pill_top("DELHI PREMIER LEAGUE 2026", s + 0.1, d - 0.1, y=300)
    t1, t2 = rt("dpl", 37.08), rt("dpl", 39.82)
    stat_card(34, "SIXES · MOST IN THE SEASON", t1, round(t2 - t1 - 0.05, 2), 1040, width=600, size=190)
    stat_card(200, "STRIKE RATE", t2, round(s + d - t2, 2), 1040, suffix="+", width=600, size=190)

    # the twist: Pant gone back to Delhi
    s = at("pant")
    gone_end = at("mirror")
    glow(s, gone_end - s, DCB)
    date_flip("JUNE", "2026", s, until_next("pant"), y=290)
    circle_cut("cut_pant", s, round(gone_end - s, 2), cy=880, r=310, color=Y, out_left=round(rt("gone", 63.32) + 0.1, 2))
    transfer(s + 0.3, until_next("pant") - 0.3, 1330, rt("pant", 55.60))
    s, d = at("pant27"), until_next("pant27")
    stat_card(27, "LSG PAID · 2025 AUCTION", rt("pant27", 60.32), round(s + d - rt("pant27", 60.32), 2), 1300, prefix="₹", suffix=" CR", width=600, size=170)
    s, d = at("gone"), until_next("gone")
    chips(["LEFT-HANDED · DELHI · KEEPER"], s, d, 1330, [s + 0.05], color="#fff")
    stamp("GONE", rt("gone", 63.32), round(s + d - rt("gone", 63.32), 2), 640, color=RED, rot=-10, size=130)

    # ... so they bought the same profile again
    s, d = at("mirror"), until_next("mirror")
    glow(s, d, GOLD)
    headline(["So LSG bought", "the same profile."], s, d, size=84, y=290)
    twin_check(s + 0.15, d - 0.15, 560, [rt("mirror", 64.96) - 0.3, rt("mirror", 64.96) + 0.4, rt("mirror", 66.18) + 0.4])

    # who were they bidding against? Delhi Capitals
    s, d = at("rival"), until_next("rival")
    glow(s, d, DCB)
    headline(["Bidding against", "LSG?"], s, rt("rival", 69.76) - s, size=96, y=290)
    reveal = rt("rival", 69.76)
    words(["DELHI", "CAPITALS"], reveal, round(s + d - reveal, 2), 290, size=150, colors=["#fff", DC_R], align="band", z=46, sfx_kind="impact")
    bidding(s + 0.1, d - 0.1, 760, reveal)

    # one won India Test matches, the other has never faced an IPL ball
    s, d = at("test"), until_next("test")
    fb("pant_test", s, d, front=True)
    pill_top("RISHABH PANT", s + 0.1, d - 0.1, y=300)
    big_italic("TEST MATCH WINNER", s + 0.3, d - 0.3, 1180, size=110, color=Y, sub="FOR INDIA")
    s, d = at("noball"), until_next("noball")
    fb("j_face3", s, d, extra_mono=True)
    pill_top("SIDDHARTH JOON", s + 0.1, d - 0.1, y=300)
    giant("0", s + 0.2, d - 0.2, 900, size=420, color=Y)
    big_italic("IPL BALLS FACED", s + 0.5, d - 0.5, 1360, size=90, color="#fff")

    # steal or gamble?
    s, d = at("vote"), until_next("vote")
    glow(s, d, GOLD)
    words(["STEAL", "or GAMBLE?"], s, d, 260, size=140, colors=["#fff", Y], align="center", z=46, sfx_kind="impact")
    circle_cut("cut_joon", s + 0.1, d - 0.1, cy=800, r=260)
    choice(s + 0.3, d - 0.3, 1150)

    # true cricket fan? follow
    s = at("follow")
    glow(s, TOTAL - s, BLUE)
    words(["TRUE CRICKET", "FAN?"], s, TOTAL - s, 330, size=130, colors=["#fff", Y], align="center", z=46)
    follow_tap(s + 0.2, round(TOTAL - s - 0.2, 2), y=760)

    kw_captions(skip=("who", "salary", "vote", "follow"))


build_scenes()
FONTS = os.path.join(ROOT, "rajat", "node_modules", "@fontsource")
CSS = f"""
@font-face{{font-family:Anton;src:url(media/anton.woff2)}}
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
"""


CSS += f"""
/* Joon reel (ABD 2015 reel look) */
.kw{{position:absolute;left:40px;right:40px;top:1610px;text-align:center;z-index:70;font-size:84px;color:#fff;letter-spacing:1px;
  text-transform:uppercase;-webkit-text-stroke:3px #000;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.6)}}
.ccut{{position:absolute;inset:0;pointer-events:none}}
.cdisc{{position:absolute;border-radius:50%;box-shadow:0 0 120px rgba(254,222,92,.35)}}
.cimg{{position:absolute;-webkit-mask-image:linear-gradient(180deg,#000 82%,transparent 100%);filter:drop-shadow(0 30px 40px rgba(0,0,0,.45))}}
.cimg img{{width:100%;height:100%;object-fit:contain;object-position:bottom}}
.sbars{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46;background:rgba(18,18,22,.82);backdrop-filter:blur(14px);
  border:1px solid rgba(255,255,255,.12);border-radius:28px;padding:28px 30px 30px;box-shadow:0 30px 70px rgba(0,0,0,.55)}}
.sbtitle{{font:900 26px "Inter Display";letter-spacing:5px;color:{Y};margin-bottom:18px}}
.sbrow{{display:flex;align-items:center;gap:20px;margin-top:16px}}
.sbph{{width:104px;height:104px;border-radius:50%;object-fit:cover;object-position:50% 12%;background:#2a2a2f;flex:none;border:4px solid rgba(255,255,255,.15)}}
.sbmain{{flex:1}}
.sbname{{font:900 26px "Inter Display";letter-spacing:3px;color:rgba(255,255,255,.85);margin-bottom:8px}}
.sbtrack{{position:relative;height:70px;margin-right:230px}}
.sbfill{{position:absolute;left:0;top:0;bottom:0;border-radius:12px;transform-origin:left}}
.sbval{{position:absolute;right:-230px;width:215px;top:0;line-height:70px;font-size:54px;color:#fff;white-space:nowrap}}
.chips{{position:absolute;left:{BAND_X}px;z-index:46;display:flex;flex-direction:column;align-items:flex-start;gap:20px}}
.chip{{color:{INK};font:400 76px Anton;letter-spacing:2px;padding:10px 30px;border-radius:14px;box-shadow:0 20px 40px rgba(0,0,0,.45)}}
.xfer{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46;display:flex;align-items:center;gap:24px}}
.xb{{width:220px;height:150px;border-radius:24px;color:#fff;font:400 92px Anton;display:flex;align-items:center;justify-content:center;flex:none}}
.xarrow{{flex:1;position:relative;height:150px}}
.xline{{position:absolute;left:0;right:30px;top:69px;height:12px;border-radius:6px;background:{Y};transform-origin:left}}
.xline:after{{content:"";position:absolute;right:-30px;top:-18px;border-left:40px solid {Y};border-top:24px solid transparent;border-bottom:24px solid transparent}}
.xtag{{position:absolute;left:0;right:0;top:4px;text-align:center;font:900 30px "Inter Display";letter-spacing:6px;color:#fff}}
.twin{{position:absolute;left:110px;right:110px;z-index:46;background:rgba(18,18,22,.82);border:1px solid rgba(255,255,255,.12);
  border-radius:30px;padding:30px 34px;box-shadow:0 30px 70px rgba(0,0,0,.55)}}
.twhead{{display:flex;justify-content:space-between;margin-bottom:16px}}
.twp{{display:flex;flex-direction:column;align-items:center;gap:10px;width:240px}}
.twp img{{width:220px;height:220px;border-radius:50%;object-fit:cover;object-position:50% 10%;background:{Y}}}
.twp span{{font:400 56px Anton;color:#fff;letter-spacing:2px}}
.twrow{{display:flex;align-items:center;justify-content:space-between;padding:22px 0;border-top:2px solid rgba(255,255,255,.1)}}
.twrow b{{width:90px;height:90px;border-radius:50%;background:{Y};color:{INK};font:900 56px "Inter Display";display:flex;align-items:center;justify-content:center;margin:0 75px}}
.twrow span{{font:400 58px Anton;color:#fff;letter-spacing:2px}}
.bid{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46;display:flex;flex-direction:column;align-items:center;gap:60px}}
.bprice{{background:rgba(18,18,22,.85);border-radius:24px;padding:22px 40px;text-align:center;border:1px solid rgba(255,255,255,.12)}}
.bpl{{display:block;font:900 24px "Inter Display";letter-spacing:6px;color:rgba(255,255,255,.7)}}
.bpv{{display:block;font-size:150px;color:{Y};line-height:1.05}}
.paddles{{display:flex;gap:120px}}
.pad{{width:260px;height:260px;border-radius:50%;display:flex;align-items:center;justify-content:center;position:relative;box-shadow:0 30px 60px rgba(0,0,0,.5)}}
.pad:after{{content:"";position:absolute;left:50%;top:100%;width:34px;height:200px;margin-left:-17px;background:#c9a46a;border-radius:0 0 12px 12px;z-index:-1}}
.pad span{{font:400 110px Anton;color:#fff}}
.choice{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46;display:flex;flex-direction:column;align-items:center;gap:40px}}
.cbtns{{display:flex;gap:40px}}
.cbtn{{font:400 84px Anton;color:#fff;background:rgba(255,255,255,.12);border:3px solid rgba(255,255,255,.3);padding:16px 44px;border-radius:22px;letter-spacing:2px}}
.cbtn.y{{background:{Y};color:{INK};border-color:{Y}}}
.cmt{{display:flex;align-items:center;gap:20px;background:rgba(18,18,22,.9);border:1px solid rgba(255,255,255,.12);border-radius:22px;padding:20px 30px;min-width:600px}}
.cav{{width:64px;height:64px;border-radius:50%;background:{Y};flex:none}}
.cu{{font:700 24px "Inter Display";color:rgba(255,255,255,.6)}}
.ct2{{font:800 44px "Inter Display";color:#fff;min-height:54px}}
.chint{{font:700 32px "Inter Display";color:rgba(255,255,255,.7)}}
"""


# ----------------------------------------------------------------------------- audio

def load_vo():
    p = os.path.join(HERE, "out", "vo.wav")
    if not os.path.exists(p):
        return np.zeros(int(SR * TOTAL), np.float32)
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def build_audio():
    n = int(SR * TOTAL)
    vo = np.zeros(n, np.float32)
    v = load_vo()
    vo[: min(n, len(v))] = v[:n]
    # auction-night beat (the Kohli countdown track), ducked under the voice; it drops out for the twist
    m = music.track(TOTAL + 0.5)[:n]
    m = np.pad(m, (0, max(0, n - len(m))))
    gd = np.ones(n)
    a, b = int((at("pant") - 0.3) * SR), int((at("pant") + 1.2) * SR)
    gd[a:b] = 0.35
    m *= np.convolve(gd, np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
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

    gains = {"whoosh": ("whoosh", -0.12, 0.08), "impact": ("impact", 0.0, 0.13), "soft": ("pop", 0.0, 0.05),
             "pop": ("pop", 0.0, 0.08), "stamp": ("impact", 0.0, 0.16), "tick": ("tick", 0.0, 0.10),
             "ding": ("ding", 0.0, 0.10)}
    for t, kind in events:
        if kind == "roll":
            for k in range(8):
                put("tick", t + 0.05 * k, 0.06)
        else:
            name, off, g = gains[kind]
            put(name, t + off, g)
    mix = vo * 0.95 + m * 0.22 + fx * 0.55
    mix = np.tanh(mix * 1.05) / np.tanh(1.05)
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with wave.open(os.path.join(HERE, "out", "soundtrack.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())


def build_page():
    shutil.copy(os.path.join(ROOT, "doc_video", "node_modules", "gsap", "dist", "gsap.min.js"), os.path.join(OUT, "gsap.min.js"))
    shutil.copy(os.path.join(ROOT, "kohli_countdown", "assets", "logo.png"), os.path.join(MEDIA, "logo.png"))
    shutil.copy(os.path.join(FONTS, "anton", "files", "anton-latin-400-normal.woff2"), os.path.join(MEDIA, "anton.woff2"))
    shutil.copy(os.path.join(FONTS, "playfair-display", "files", "playfair-display-latin-400-italic.woff2"), os.path.join(MEDIA, "playfair-i.woff2"))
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

