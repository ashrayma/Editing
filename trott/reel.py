"""TheCricketLounge reel: Sachin 2003 (673) vs Kohli 2023 (765), the World Cup record (1080x1920, ~83 s).

    python3 reel.py   ->  reel/index.html + out/reel_soundtrack.wav, then render with HyperFrames (see make_reel.sh)

Voice: the creator's own take, denoised and cut to 79.5 s (../reels/sachin_vs_kohli_wc/VO_90s.m4a -> out/vo_reel.wav);
line timings in out/beats.json. Component system from ../gambhir/reel.py. Clips: prep_clips.sh. Facts: ../reels/sachin_vs_kohli_wc/script_90s.md.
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
LEAD, GAP, END_HOLD = 0.0, 0.0, 0.0
BAND_X, BAND_Y = 64, 1130

LINES = [("reel", "")]   # no voiceover: the story is on-screen text (see script.md)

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
        f'<div class="efol" id="{i}f">+ FOLLOW</div><div class="esub" id="{i}s">Every cricket story, decoded</div></div>')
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


def bars_faces(rows, start, dur, y, times, hi=None, hi_at=None):
    """Run bars, each row led by a round face. rows: (face_slot, name, runs, colour)."""
    i = nid("bf")
    mx = max(r[2] for r in rows)
    body = ""
    for k, (slot, nm, n, col) in enumerate(rows):
        rel, _ = asset(slot)
        body += (f'<div class="bfr" id="{i}r{k}"><div class="bfa"><img src="{rel}"></div><div class="bfn anton">{html.escape(nm)}</div>'
                 f'<div class="bft"><div class="bff" id="{i}f{k}" style="width:{round(100 * n / mx)}%;background:{col}"></div></div>'
                 f'<div class="bfv anton" id="{i}v{k}" style="color:{col}">{n}</div></div>')
    add(f'<div id="{i}" class="barsf clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{body}</div>')
    for k, t in enumerate(times):
        events.append((t, "tick"))
        anim(f'tl.fromTo("#{i}r{k}",{{x:-160,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"expo.out"}},{t})')
        anim(f'tl.fromTo("#{i}f{k}",{{scaleX:0}},{{scaleX:1,duration:0.8,ease:"expo.out"}},{round(t + 0.1, 2)})')
    if hi is not None:
        events.append((hi_at, "pop"))
        anim(f'tl.to("#{i}r{hi}",{{scale:1.06,duration:0.35,ease:"back.out(2)"}},{hi_at})')
        anim(f'tl.to("#{i}f{hi}",{{backgroundColor:"#fff",duration:0.3}},{hi_at})')
        anim(f'tl.to("#{i}v{hi}",{{color:"#fff",duration:0.3}},{hi_at})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


# Trott reel: scene components + timeline. Spliced into reel.py by patch_reel.py (keeps the shared engine in one file).

PAV_BASE = 1250   # ground line of the pavilion scene


def pavilion_svg(i):
    """Lord's-style pavilion at dusk: brick block, two towers with pyramid roofs, lit arched windows, chimneys."""
    win = []
    for row, y in enumerate((1020, 1100, 1180)):
        for k in range(9):
            x = 330 + k * 48
            win.append(f'<path d="M{x} {y + 46}v-30a12 12 0 0 1 24 0v30z" fill="#FEDE5C" opacity="{0.55 + 0.1 * ((k + row) % 3)}"/>')
        for x in (170, 220, 800, 850):
            win.append(f'<path d="M{x} {y + 46}v-30a12 12 0 0 1 24 0v30z" fill="#FEDE5C" opacity=".7"/>')
    balc = "".join(f'<rect x="300" y="{y}" width="480" height="5" fill="#e9dcc4" opacity=".8"/>' for y in (1068, 1148, 1228))
    return (f'<svg id="{i}s" class="pavsvg" viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice">'
            f'<defs><linearGradient id="{i}sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1424"/>'
            f'<stop offset=".45" stop-color="#2a2740"/><stop offset=".62" stop-color="#8a4c3a"/><stop offset=".66" stop-color="#d98b45"/></linearGradient>'
            f'<linearGradient id="{i}gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f6b34"/><stop offset="1" stop-color="#0d2611"/></linearGradient></defs>'
            f'<rect width="1080" height="1920" fill="url(#{i}sky)"/>'
            f'<rect y="{PAV_BASE}" width="1080" height="670" fill="url(#{i}gr)"/>'
            + "".join(f'<rect y="{PAV_BASE + 40 + k * 120}" width="1080" height="60" fill="rgba(255,255,255,.035)"/>' for k in range(6)) +
            # main block + roof + chimneys
            f'<rect x="290" y="985" width="500" height="{PAV_BASE - 985}" fill="#5a2a22"/>'
            f'<polygon points="280,990 540,930 800,990" fill="#3b1c17"/>'
            f'<rect id="{i}ch1" x="470" y="900" width="26" height="70" fill="#3b1c17"/><rect x="466" y="894" width="34" height="10" fill="#2a1410"/>'
            f'<rect id="{i}ch2" x="584" y="900" width="26" height="70" fill="#3b1c17"/><rect x="580" y="894" width="34" height="10" fill="#2a1410"/>'
            # towers
            f'<rect x="140" y="880" width="160" height="{PAV_BASE - 880}" fill="#64302a"/><polygon points="130,884 220,770 310,884" fill="#3b1c17"/>'
            f'<rect x="780" y="880" width="160" height="{PAV_BASE - 880}" fill="#64302a"/><polygon points="770,884 860,770 950,884" fill="#3b1c17"/>'
            + "".join(win) + balc +
            f'<rect x="0" y="{PAV_BASE - 6}" width="1080" height="10" fill="#e9dcc4" opacity=".5"/>'
            f'<path id="{i}tr" d="" fill="none" stroke="#FEDE5C" stroke-width="10" stroke-linecap="round" opacity=".9"/>'
            f'</svg>')


def pavilion(start, dur, fly_at, fly_dur=1.5, chimney=False, z=10):
    """The pavilion scene with a ball launched from the foreground over the roof (or onto the chimney)."""
    i = nid("pv")
    add(f'<div id="{i}" class="pav clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">{pavilion_svg(i)}'
        f'<div class="ball" id="{i}b"></div><div class="burst" id="{i}x"></div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    anim(f'tl.fromTo("#{i}s",{{scale:1.08}},{{scale:1,duration:{dur},ease:"none"}},{start})')
    # quadratic bezier P0 -> P1 (control) -> P2
    p0, p1, p2 = ((240, 1800), (430, 120), (590, 905)) if chimney else ((240, 1800), (470, 40), (900, 760))
    d = f"M{p0[0]} {p0[1]} Q{p1[0]} {p1[1]} {p2[0]} {p2[1]}"
    events.append((fly_at, "whoosh"))
    events.append((fly_at - 0.02, "crack"))
    anim(f';(()=>{{const tr=document.getElementById("{i}tr");tr.setAttribute("d","{d}");const L=tr.getTotalLength();'
         f'tr.style.strokeDasharray=L;tr.style.strokeDashoffset=L;const b=document.getElementById("{i}b");const o={{t:0}};'
         f'const put=()=>{{const t=o.t,u=1-t;const x={p0[0]}*u*u+2*{p1[0]}*u*t+{p2[0]}*t*t,y={p0[1]}*u*u+2*{p1[1]}*u*t+{p2[1]}*t*t;'
         f'b.style.transform=`translate(${{x-26}}px,${{y-26}}px) scale(${{1.5-0.9*t}})`;tr.style.strokeDashoffset=L*(1-t);}};put();'
         f'tl.to(o,{{t:1,duration:{fly_dur},ease:"power1.out",onUpdate:put}},{fly_at});}})()')
    anim(f'tl.fromTo("#{i}b",{{opacity:0}},{{opacity:1,duration:0.05}},{fly_at})')
    end = round(fly_at + fly_dur, 2)
    if chimney:
        events.append((end, "impact"))
        anim(f'tl.fromTo("#{i}x",{{scale:0,opacity:1}},{{scale:2.4,opacity:0,duration:0.5,ease:"expo.out"}},{end})')
        anim(f'tl.to("#{i}b",{{y:"+=140",x:"+=40",scale:0.3,opacity:0,duration:0.6,ease:"power2.in"}},{end})')
        anim(f'tl.to("#{i}s",{{x:8,duration:0.05,yoyo:true,repeat:3}},{end})')
    else:
        anim(f'tl.to("#{i}b",{{opacity:0,duration:0.25}},{end})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')
    return i


def ship(start, dur):
    """A steamship crossing from AUSTRALIA to ENGLAND along a dotted route."""
    i = nid("sh")
    events.append((start, "whoosh"))
    waves = "".join(f'<path d="M-200 {y} ' + " ".join(f"q 60 -24 120 0 t 120 0" for _ in range(14)) + f'" stroke="rgba(254,222,92,{a})" stroke-width="6" fill="none"/>'
                    for y, a in ((1240, .35), (1320, .22), (1400, .14)))
    add(f'<div id="{i}" class="shipsc clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="route"><span class="rp anton">AUSTRALIA</span><span class="rl" id="{i}l"></span><span class="rp anton">ENGLAND</span></div>'
        f'<svg class="sea" viewBox="0 0 1080 1920"><g id="{i}w">{waves}</g>'
        f'<g id="{i}s"><polygon points="0,1180 420,1180 380,1250 40,1250" fill="#0b0b0e" stroke="{Y}" stroke-width="5"/>'
        f'<rect x="90" y="1120" width="260" height="60" fill="#1d1d22" stroke="{Y}" stroke-width="4"/>'
        f'<rect x="150" y="1030" width="40" height="90" fill="{Y}"/><rect x="240" y="1030" width="40" height="90" fill="{Y}"/>'
        f'<circle cx="170" cy="1000" r="26" fill="rgba(255,255,255,.25)" id="{i}p1"/><circle cx="260" cy="990" r="30" fill="rgba(255,255,255,.2)" id="{i}p2"/></g></svg></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    anim(f'tl.fromTo("#{i}s",{{x:-480}},{{x:1180,duration:{dur},ease:"none"}},{start})')
    anim(f'tl.fromTo("#{i}w",{{x:0}},{{x:-240,duration:{dur},ease:"none"}},{start})')
    anim(f'tl.fromTo("#{i}l",{{scaleX:0}},{{scaleX:1,duration:{dur - 0.6},ease:"none"}},{start + 0.3})')
    anim(f'tl.fromTo("#{i}p1,#{i}p2",{{y:0,opacity:.6}},{{y:-160,opacity:0,duration:1.4,repeat:{int(dur / 1.4)},ease:"none"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def stumps(start, dur, n, times, y=760, labels=True, hat=None):
    """n sets of stumps in a row; set k falls at times[k] (bails fly). hat: indices drawn in red (hat-trick)."""
    i = nid("st")
    gap = 1080 / (n + 1)
    sets = []
    for k in range(n):
        col = RED if hat and k in hat else "#f2ead8"
        lab = f'<div class="slab anton">{k + 1}</div>' if labels else ""
        sets.append(f'<div class="wk" style="left:{round(gap * (k + 1) - 60)}px"><div class="bail b1" id="{i}b{k}a"></div><div class="bail b2" id="{i}b{k}b"></div>'
                    + "".join(f'<div class="stp" id="{i}s{k}{m}" style="left:{m * 46}px;background:{col}"></div>' for m in range(3)) + f'{lab}</div>')
    add(f'<div id="{i}" class="stumps clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{"".join(sets)}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},{start})')
    rot = [(-28, 6, 31), (-12, 22, 35), (-34, -8, 18), (-20, 14, 40), (-30, 10, 26), (-16, 20, 32), (-26, -4, 30)]
    for k, t in enumerate(times):
        events.append((t, "stump"))
        for m in range(3):
            anim(f'tl.to("#{i}s{k}{m}",{{rotation:{rot[k % 7][m]},y:{abs(rot[k % 7][m]) // 3},duration:0.35,ease:"power3.out"}},{t})')
        anim(f'tl.to("#{i}b{k}a",{{x:-90,y:-260,rotation:-260,opacity:0,duration:0.8,ease:"power2.out"}},{t})')
        anim(f'tl.to("#{i}b{k}b",{{x:110,y:-300,rotation:300,opacity:0,duration:0.8,ease:"power2.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def coins(start, dur, mode="in", n=26, t0=None):
    """Gold coins pour in (pile) or drain out (fall off the bottom)."""
    i = nid("co")
    import random
    r = random.Random(7)
    cs = []
    for k in range(n):
        x, rot = r.randint(80, 920), r.randint(-40, 40)
        yy = 1180 - (k % 6) * 46 - r.randint(0, 30)
        cs.append((x, yy, rot))
    body = "".join(f'<div class="coin" id="{i}c{k}" style="left:{x}px;top:{yy}px;transform:rotate({rot}deg)">£</div>' for k, (x, yy, rot) in enumerate(cs))
    add(f'<div id="{i}" class="coins clip" data-start="{start}" data-duration="{dur}">{body}</div>')
    t0 = t0 or start
    for k in range(n):
        tk = round(t0 + 0.04 * k, 2)
        if mode == "in":
            if k % 4 == 0:
                events.append((tk, "coin"))
            anim(f'tl.fromTo("#{i}c{k}",{{y:-1300,opacity:1}},{{y:0,duration:0.7,ease:"bounce.out"}},{tk})')
        else:
            anim(f'tl.fromTo("#{i}c{k}",{{y:0,opacity:1}},{{y:1100,rotation:"+=200",opacity:0.2,duration:0.9,ease:"power2.in"}},{tk})')
    if mode == "out":
        events.append((t0, "drain"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def ground_rule(start, dur, ball_at, verdict_at):
    """Top view of the ground: rope, fence, pavilion. The ball arcs over the pavilion and lands inside the fence."""
    i = nid("gr")
    add(f'<div id="{i}" class="grule clip" data-start="{start}" data-duration="{dur}">'
        f'<svg viewBox="0 0 1080 1920" class="grsvg">'
        f'<ellipse cx="540" cy="1000" rx="470" ry="560" fill="#0f2e16" stroke="#e9dcc4" stroke-width="10"/>'
        f'<ellipse cx="540" cy="1040" rx="380" ry="440" fill="#1f5a2a" stroke="#fff" stroke-width="6" stroke-dasharray="18 14"/>'
        f'<rect x="500" y="930" width="80" height="230" fill="#c9b27a"/>'
        f'<rect x="400" y="520" width="280" height="90" rx="8" fill="#5a2a22" stroke="{Y}" stroke-width="5"/>'
        f'<text x="540" y="578" text-anchor="middle" font-family="Anton" font-size="44" fill="{Y}">PAVILION</text>'
        f'<path id="{i}arc" d="M540 960 Q 520 300 600 470" fill="none" stroke="{Y}" stroke-width="9" stroke-dasharray="20 14"/>'
        f'<g id="{i}x"><line x1="580" y1="450" x2="620" y2="490" stroke="{RED}" stroke-width="10"/><line x1="620" y1="450" x2="580" y2="490" stroke="{RED}" stroke-width="10"/></g>'
        f'</svg>'
        f'<div class="grl anton" style="top:1270px">ROPE = 4</div>'
        f'<div class="grl anton" style="top:1585px;color:{Y}">OUT OF THE GROUND = 6</div>'
        f'<div class="grtag" id="{i}t">LANDED HERE: STILL INSIDE</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,scale:0.92}},{{opacity:1,scale:1,duration:0.5,ease:"expo.out"}},{start})')
    anim(f';(()=>{{const p=document.getElementById("{i}arc");const L=p.getTotalLength();p.style.strokeDasharray="20 14";'
         f'tl.fromTo(p,{{strokeDashoffset:L,opacity:0}},{{strokeDashoffset:0,opacity:1,duration:1.0,ease:"power1.out"}},{ball_at});}})()')
    events.append((ball_at, "whoosh"))
    events.append((verdict_at, "pop"))
    anim(f'tl.fromTo("#{i}x",{{scale:0,transformOrigin:"600px 470px"}},{{scale:1,duration:0.35,ease:"back.out(3)"}},{verdict_at})')
    anim(f'tl.fromTo("#{i}t",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.4,ease:"expo.out"}},{verdict_at})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def quote(txt, who, start, dur, y=620):
    i = nid("qt")
    events.append((start, "soft"))
    add(f'<div id="{i}" class="quote clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="qm">“</div><div class="qtx" id="{i}t">{txt}</div><div class="qwho" id="{i}w">{html.escape(who)}</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.4}},{start})')
    anim(f'tl.fromTo("#{i}t",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.8,ease:"expo.out"}},{start + 0.15})')
    anim(f'tl.fromTo("#{i}w",{{opacity:0}},{{opacity:1,duration:0.5}},{start + 0.9})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def archive(slot, start, dur, pos="50% 30%"):
    """Old photo, full frame: sepia-toned, film grain, slow push-in."""
    fb(slot, start, dur, pos=pos, front=True, extra_mono=True)


EXTRA_CSS = f"""
.pav{{position:absolute;inset:0;overflow:hidden}}
.pavsvg{{position:absolute;inset:0;width:100%;height:100%}}
.ball{{position:absolute;left:0;top:0;width:52px;height:52px;border-radius:50%;z-index:3;opacity:0;
  background:radial-gradient(circle at 35% 35%,#ff6a5e,#b3121c 60%,#5c0a0f);box-shadow:0 0 30px rgba(254,222,92,.8)}}
.burst{{position:absolute;left:557px;top:855px;width:90px;height:90px;border-radius:50%;border:8px solid {Y};opacity:0}}
.shipsc{{position:absolute;inset:0;z-index:12;background:radial-gradient(90% 60% at 50% 40%,#1b2433,#07090d)}}
.sea{{position:absolute;inset:0;width:100%;height:100%}}
.route{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;top:860px;display:flex;align-items:center;gap:20px}}
.rp{{font-size:58px;color:#fff}}
.rl{{flex:1;height:8px;background:repeating-linear-gradient(90deg,{Y} 0 22px,transparent 22px 38px);transform-origin:left}}
.stumps{{position:absolute;left:0;right:0;height:420px;z-index:40}}
.wk{{position:absolute;top:60px;width:120px;height:320px}}
.stp{{position:absolute;bottom:40px;width:18px;height:260px;border-radius:9px;transform-origin:50% 100%;box-shadow:0 8px 20px rgba(0,0,0,.5)}}
.bail{{position:absolute;top:0;width:56px;height:14px;border-radius:7px;background:#f2ead8}}
.bail.b1{{left:2px}}.bail.b2{{left:58px}}
.slab{{position:absolute;bottom:-30px;left:0;right:0;text-align:center;font-size:52px;color:rgba(255,255,255,.6)}}
.coins{{position:absolute;inset:0;z-index:22;pointer-events:none}}
.coin{{position:absolute;width:84px;height:84px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff3b0,#f0c33c 45%,#a8751a);
  border:4px solid #8a5d10;color:#7a4f0c;font:900 46px "Inter Display";display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(0,0,0,.5)}}
.grule{{position:absolute;inset:0;z-index:20;background:#07090d}}
.grsvg{{position:absolute;inset:0;width:100%;height:100%}}
.grl{{position:absolute;left:0;right:0;text-align:center;font-size:56px;color:#fff;letter-spacing:2px}}
.grtag{{position:absolute;left:150px;top:410px;background:{RED};color:#fff;font:900 30px "Inter Display";padding:10px 16px;border-radius:8px;letter-spacing:1px}}
.quote{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46}}
.qm{{font:400 260px/0.7 Playfair;color:{Y};height:150px}}
.qtx{{font-family:Playfair;font-style:italic;font-size:92px;line-height:1.1;color:#fff}}
.qtx b{{color:{Y};font-style:italic;font-weight:400}}
.qwho{{margin-top:40px;font:900 34px "Inter Display";letter-spacing:4px;color:rgba(255,255,255,.7)}}
.fb.mono .fbfront img,.fb.mono .fbcover img{{filter:sepia(.35) contrast(1.08) brightness(.95)}}
.fb.mono .fbback{{filter:blur(38px) brightness(.35) sepia(.6)}}
"""


def build_scenes():
    GOLD, RED_G, BLUE, SEPIA = "rgba(254,190,40,.42)", "rgba(230,50,60,.45)", "rgba(40,120,230,.42)", "rgba(190,140,80,.4)"

    # 0:00 HOOK: ball over the pavilion + the payoff "4" inside 3 s
    pavilion(0.0, 2.5, fly_at=0.15, fly_dur=1.6)
    headline(["ONLY 1 MAN EVER", "CLEARED LORD'S PAVILION"], 0.0, 2.5, colors=["#fff", Y], size=76, y=330)
    glow(2.5, 2.1, RED_G)
    giant("4", 2.5, 2.1, 430, size=720, color=RED)
    label("RUNS. THAT'S ALL HE GOT.", 2.75, 1.85, 1180, color="#fff", size=50)

    # who
    archive("albert", 4.6, 2.8, pos="50% 25%")
    headline(["ALBERT TROTT", "CRICKET'S UNLUCKIEST GENIUS"], 4.6, 2.8, colors=["#fff", Y], size=96, y=1060)

    # debut
    glow(7.4, 5.2, GOLD)
    pill_top("TEST DEBUT · ADELAIDE 1895", 7.4, 5.2, y=330)
    stat_card(38, "RUNS · NOT OUT", 7.5, 2.4, 470, width=440, size=150, suffix="*")
    stat_card(72, "RUNS · NOT OUT", 8.1, 1.8, 760, width=440, size=150, suffix="*")
    label("BATTING AT No. 10", 8.8, 1.1, 1080, color=INK, bg=Y, size=40)
    giant("8/43", 9.95, 2.65, 520, size=360, color=Y)
    label("THEN WITH THE BALL", 10.2, 2.4, 960, color="#fff", size=48)

    # snub
    glow(12.6, 3.0, RED_G)
    squad_card(12.65, 2.95, "AUSTRALIA", "1896 TOUR OF ENGLAND", "SQUAD", [("H. TROTT (CAPT)", "cap"), ("…", "name"), ("A. TROTT", "name")],
               y=420, stamp="NOT PICKED", stamp_at=13.9)
    archive("harry", 15.6, 2.6, pos="50% 25%")
    headline(["THE CAPTAIN?", "HIS OWN BROTHER"], 15.6, 2.6, colors=["#fff", RED], size=110, y=1060)
    label("HARRY TROTT", 16.1, 2.1, 1310, color=INK, bg=Y, size=40)

    # went anyway
    ship(18.2, 4.4)
    headline(["SO HE WENT", "ANYWAY."], 18.25, 2.2, colors=["#fff", Y], size=130, y=330)
    headline(["JOINED THE", "LORD'S GROUND STAFF"], 20.45, 2.15, colors=["#fff", Y], size=100, y=330)

    # the double, twice
    glow(22.6, 5.6, BLUE)
    headline(["1,000 RUNS +", "200 WICKETS"], 22.6, 5.6, colors=["#fff", Y], size=110, y=300)
    stat_card(1175, "RUNS · 1899", 23.0, 5.2, 600, width=440, size=110)
    stat_card(239, "WICKETS · 1899", 23.3, 4.9, 820, width=440, size=110)
    stat_card(1337, "RUNS · 1900", 24.6, 3.6, 1040, width=440, size=110)
    stat_card(211, "WICKETS · 1900", 24.9, 3.3, 1260, width=440, size=110)
    label("FIRST TO DO IT TWO SEASONS IN A ROW", 26.0, 2.2, 1480, color=INK, bg=Y, size=34)

    # follow, right before the biggest reveal
    glow(28.2, 2.8, GOLD)
    headline(["True cricket fan?", "FOLLOW"], 28.2, 2.8, size=110, y=380)
    follow_tap(28.4, 2.6, y=760)

    # 31 July 1899
    glow(31.0, 2.6, SEPIA)
    date_flip("MCC v AUSTRALIANS", "31 JULY 1899", 31.05, 2.55, y=640)
    archive("noble", 33.6, 2.6, pos="50% 30%")
    headline(["THE BOWLER:", "MONTY NOBLE"], 33.6, 2.6, colors=["#fff", Y], size=110, y=1060)
    pavilion(36.2, 3.8, fly_at=36.35, fly_dur=1.45, chimney=True)
    headline(["OVER THE PAVILION.", "OFF A CHIMNEY."], 36.2, 1.9, colors=["#fff", Y], size=96, y=330)
    headline(["NEVER", "DONE AGAIN."], 38.1, 1.9, colors=["#fff", Y], size=130, y=330)

    # the rule
    ground_rule(40.0, 3.4, ball_at=40.5, verdict_at=41.6)
    pill_top("1899 RULE", 40.0, 3.4, y=300)
    glow(43.4, 2.0, RED_G)
    giant("4", 43.4, 2.0, 420, size=700, color="#fff")
    stamp("NOT A SIX", 43.9, 1.5, 1180, size=120)

    # the real twist
    glow(45.4, 2.2, RED_G)
    words(["THE REAL", "TWIST"], 45.45, 2.15, 520, size=230, colors=["#fff", RED], z=45)
    glow(47.6, 2.4, GOLD)
    headline(["1907: HIS", "BENEFIT MATCH"], 47.6, 2.4, colors=["#fff", Y], size=110, y=300)
    label("= HIS PAYDAY FROM THE GATE MONEY", 47.9, 2.1, 560, color=INK, bg=Y, size=36)
    coins(47.6, 2.4, "in", t0=48.0)
    glow(50.0, 3.0, RED_G)
    headline(["4 WICKETS", "IN 4 BALLS"], 50.0, 3.0, colors=["#fff", Y], size=130, y=300)
    stumps(50.0, 3.0, 4, [50.5, 51.0, 51.5, 52.0])
    glow(53.0, 2.4, RED_G)
    headline(["+ A HAT-TRICK.", "SAME INNINGS."], 53.0, 2.4, colors=[Y, "#fff"], size=120, y=300)
    stumps(53.0, 2.4, 3, [53.4, 53.8, 54.2], hat=[0, 1, 2])
    glow(55.4, 2.6, BLUE)
    headline(["MATCH OVER EARLY.", "GATE MONEY: GONE."], 55.4, 2.6, colors=["#fff", RED], size=104, y=300)
    coins(55.4, 2.6, "out", t0=55.7)
    glow(58.0, 3.0, SEPIA)
    quote("He joked he had <b>“bowled himself into the workhouse.”</b>", "— AS REPORTED, 1907", 58.05, 2.95, y=560)

    # end
    glow(61.0, 3.0, "rgba(120,120,140,.3)")
    player("albert_cut", 61.0, 3.0, h=1100, bottom=1920)
    words(["DIED 1914.", "AGED JUST 41."], 61.1, 2.9, 380, size=140, colors=["#fff", Y], z=45)
    glow(64.0, round(TOTAL - 64.0, 2), GOLD)
    words(["SHOULD LORD'S", "GIVE HIM", "THE SIX?"], 64.05, round(TOTAL - 64.05, 2), 420, size=140, colors=["#fff", "#fff", Y], z=45)
    label("YES or NO? COMMENT 👇", 64.6, round(TOTAL - 64.6, 2), 1000, color=INK, bg=Y, size=48)
    label("NEXT: CRICKET'S STRANGEST RULES", 65.2, round(TOTAL - 65.2, 2), 1130, color="#fff", bg="rgba(255,255,255,.12)", size=34)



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
"""


# ----------------------------------------------------------------------------- audio

def load_vo():
    p = os.path.join(HERE, "out", "vo_reel.wav")
    if not os.path.exists(p):
        return np.zeros(int(SR * TOTAL), np.float32)
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def build_audio():
    """No voiceover: music carries it. Dark pad + building pulse to the hit (36 s), a short drop for the rule,
    full pulse + arps for the benefit-match twist, then a sparse tail for the death line and the question."""
    n = int(SR * TOTAL)
    from soundtrack import A_MINOR, D_MINOR  # noqa: E402
    m = norm(reverb(pad(A_MINOR, TOTAL + 2, bar=4.0, cutoff=1200), 2.5, 0.4))[:n] * 0.5
    m += section(norm(pulse(36.4, 96, lambda t: min(1, 0.25 + t / 30))) * 0.75, 0.0, TOTAL, 0.05, 0.4)[:n]
    m += section(norm(arps(WARM, 18, bar=4.0, step=0.25, gain=0.2)) * 0.32, 18.2, TOTAL, 1.0, 1.0)[:n]
    m += section(norm(pulse(15.6, 112, lambda t: 0.85)) * 0.85, 45.4, TOTAL, 0.05, 1.2)[:n]
    from soundtrack import ticker  # noqa: E402
    m += section(norm(ticker(8.6, bpm=120)) * 0.5, 36.3, TOTAL, 0.1, 0.3)[:n]
    m += section(norm(pulse(8.6, 96, lambda t: 0.45, hats=False)) * 0.5, 36.3, TOTAL, 0.3, 0.3)[:n]
    m += section(norm(arps(D_MINOR, 15.6, bar=2.0, step=0.25, gain=0.22)) * 0.35, 45.4, TOTAL, 0.3, 1.2)[:n]
    m += section(norm(reverb(pad(D_MINOR, 9, bar=4.5, cutoff=800), 3.0, 0.5)) * 0.35, 59.0, TOTAL, 2.0, 2.0)[:n]
    # dips: under the follow card, a breath before the chimney hit, silence-ish before the "REAL TWIST"
    g = np.ones(n)
    for t0, t1, lv in ((28.2, 31.0, 0.55), (36.0, 36.3, 0.35), (44.9, 45.4, 0.25), (61.0, 64.0, 0.6)):
        i0, i1 = int(t0 * SR), int(t1 * SR)
        g[i0:i1] = np.minimum(g[i0:i1], lv)
    g = np.convolve(g, np.ones(2205) / 2205, "same")
    m = section(m * g, 0.0, TOTAL, 0.02, 1.5)
    fx = np.zeros(n)
    cache = {}

    def put(name, t, gn):
        if name not in cache:
            cache[name] = getattr(sfx, name)()
        music.add(fx, cache[name], max(0, t), gn)

    gains = {"boom": ("impact", 0.0, 0.35), "whoosh": ("whoosh", -0.1, 0.16), "impact": ("impact", 0.0, 0.4), "soft": ("pop", 0.0, 0.1),
             "pop": ("pop", 0.0, 0.14), "stamp": ("impact", 0.0, 0.3), "tick": ("tick", 0.0, 0.18), "ding": ("ding", 0.0, 0.16),
             "crack": ("camera_shutter", 0.0, 0.35), "stump": ("impact", 0.0, 0.22), "coin": ("ding", 0.0, 0.07), "drain": ("whoosh", 0.0, 0.2)}
    for t, kind in events:
        if kind == "roll":
            for k in range(8):
                put("tick", t + 0.05 * k, 0.1)
        else:
            name, off, gn = gains[kind]
            put(name, t + off, gn)
    put("riser", 43.3, 0.25)   # into "THE REAL TWIST"
    mix = m * 0.62 + fx * 0.6
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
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
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA_CSS}</style></head><body>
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

