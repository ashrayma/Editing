#!/usr/bin/env python3
"""Kirsten x Kohli x Gambhir story reel (1080x1920, ~99 s), for TheCricketLounge.

    python3 build_assets.py  ->  photos in assets/ (cut from incoming/ref.mp4)
    python3 beats.py         ->  out/vo_reel.wav + out/beats.json from the ElevenLabs VO (incoming/vo.mp3)
    python3 reel.py          ->  reel/index.html + out/soundtrack.wav, then render with HyperFrames (see make.sh)

Story: Kohli's first India coach now coaches Sri Lanka. Kohli's debut (Dambulla 2008) and first ODI hundred
(Eden Gardens 2009, 107; Gambhir 150* gave him the match award) both came against Sri Lanka under Kirsten; in
the 2011 final Kirsten's two students rebuilt from 31/2 with an 83-run stand, and Kirsten was carried on the
lap of honour. Today Kirsten (Sri Lanka) faces Kohli (batter) and Gambhir (India coach).
Same animation system as the Sehwag reel (today/reel.py): full-screen photos, top-left headline, stat cards,
date flips, rolling numbers, a running tracker and follow pills.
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
ASSETS = os.path.join(HERE, "assets")
W, H, FPS = 1080, 1920, 30
Y, INK, RED = "#FEDE5C", "#121214", "#E5484D"
SR = sfx.SR
LEAD, GAP, END_HOLD = 0.1, 0.3, 1.8
BAND_X, BAND_Y = 64, 1130

# English on-screen meaning of each Hinglish VO line (used only for estimated timing without beats.json)
LINES = [
    ("hook", "Virat Kohli's first coach is coaching Sri Lanka today."),
    ("filmy", "And this story is so filmy you won't believe it."),
    ("debut", "2008. A 19-year-old plays his first ODI in Dambulla."),
    ("whom", "Against whom? Sri Lanka."),
    ("coach", "And the head coach in that dressing room? Gary Kirsten."),
    ("eden", "Then December 2009, Eden Gardens. Kohli hits his first ODI century."),
    ("r107", "107 runs. Against Sri Lanka again."),
    ("gambhir", "The same match where Gautam Gambhir scored 150 not out."),
    ("award", "He won Man of the Match and gave the award to young Kohli."),
    ("today", "Yes, the same Gambhir who is India's head coach today."),
    ("same", "These two grew up under the same man. Gary Kirsten."),
    ("wait", "But the real story is still to come."),
    ("follow", "If you're a true cricket fan, follow. Because this is the best part."),
    ("final", "2 April 2011, Wankhede, World Cup final."),
    ("score", "India 31 for 2."),
    ("pav", "Sachin and Sehwag both back in the pavilion."),
    ("crease", "And who was at the crease? Gambhir and Kohli."),
    ("stand", "Both Kirsten's students. Together they added 83 and pulled the match back."),
    ("six", "Dhoni hits the six. The 28-year wait is over."),
    ("lap", "On the lap of honour, Kirsten was lifted on the shoulders along with Sachin."),
    ("now", "And today, Kirsten is Sri Lanka's coach."),
    ("students", "And in front of him stand his two old students. A batter and a coach."),
    ("vote", "So you tell me, who is the best coach for Kohli? Kirsten or Gambhir?"),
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


def fullbleed(slot, start, dur, hint, pos="50% 50%", fg_h=1200, fg_top=270, tag=None, force_front=False, extra="", force_cover=False, first=False):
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
            portrait = (im.width / im.height < 0.75 or force_cover) and not force_front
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
    if not first:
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


def checklist(items, start, dur, y, times, cls="small"):
    """items: (text, ok). Each row ticks or crosses at its time."""
    i = nid("ck")
    rows = "".join(f'<div class="crow {"ok" if ok else "no"}" id="{i}{k}"><span class="cm">{"✓" if ok else "✕"}</span>'
                   f'<span class="ct">{html.escape(t)}</span></div>' for k, (t, ok) in enumerate(items))
    add(f'<div id="{i}" class="check {cls} clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{rows}</div>')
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


def fb(slot, start, dur, hint="", pos="50% 50%", tag=None, front=False, blur=False, extra_mono=False, cover=False,
       fg_top=520, fg_h=740, first=False):
    """Full-screen media (see fullbleed). Landscape photos sit large (fg_top/fg_h) in front of a blurred copy;
    cover=True fills the frame; blur=True turns the media into a soft, dark backdrop for graphics."""
    fullbleed(slot, start, dur, hint, pos=pos, tag=tag, force_front=front, fg_top=fg_top, fg_h=fg_h, force_cover=cover, first=first,
              extra=("blurred" if blur else "") + (" mono" if extra_mono else ""))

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


def end_card(start, dur):
    i = nid("ec")
    add(f'<div id="{i}" class="endc clip" data-start="{start}" data-duration="{dur}"><img src="media/logo.png" class="elogo" id="{i}l">'
        f'<div class="efol" id="{i}f">+ FOLLOW</div><div class="esub" id="{i}s">stories like this, every day</div></div>')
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



def tracker(marks):
    """Persistent bottom bar: 'THE KIRSTEN STORY', the chapter year ticking over, the bar filling 2008 -> today."""
    yrs = "".join(f'<span class="tyr" id="ty{k}">{html.escape(y)}</span>' for k, (t, y, f) in enumerate(marks))
    add(f'<div class="tracker"><div class="tlab">THE KIRSTEN STORY</div><div class="tyrs">{yrs}</div>'
        f'<div class="tbar"><div class="tfill" id="tfill"></div></div><div class="tends"><span>2008</span><span>TODAY</span></div></div>')
    anim('tl.fromTo(".tracker",{y:120,opacity:0},{y:0,opacity:1,duration:0.6,ease:"expo.out"},0.3)')
    prev = None
    for k, (t, y, frac) in enumerate(marks):
        if prev is not None:
            anim(f'tl.to("#ty{prev}",{{yPercent:-100,opacity:0,duration:0.3}},{t})')
        anim(f'tl.fromTo("#ty{k}",{{yPercent:100,opacity:0}},{{yPercent:0,opacity:1,duration:0.4,ease:"expo.out"}},{t})')
        anim(f'tl.to("#tfill",{{scaleX:{frac},duration:0.8,ease:"expo.out"}},{t})')
        prev = k


def award(start, dur, give_at, y=640):
    """Man of the Match card: the trophy slides from GAMBHIR 150* across to KOHLI 107."""
    i = nid("aw")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="award clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="ahead">MAN OF THE MATCH</div><div class="asub">INDIA vs SRI LANKA · EDEN GARDENS · 2009</div>'
        f'<div class="arow"><div class="aname" id="{i}g"><b class="anton">GAMBHIR</b><span>150*</span></div>'
        f'<div class="aarrow" id="{i}a">→</div>'
        f'<div class="aname k" id="{i}k"><b class="anton">KOHLI</b><span>107</span></div></div>'
        f'<div class="atro" id="{i}t">🏆</div><div class="agive" id="{i}v">GIVEN AWAY</div></div>')
    anim(f'tl.fromTo("#{i}",{{y:220,opacity:0}},{{y:0,opacity:1,duration:0.7,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}t",{{scale:0,x:-200}},{{scale:1,x:-200,duration:0.5,ease:"back.out(2.5)"}},{round(start + 0.5, 2)})')
    anim(f'tl.fromTo("#{i}a",{{scaleX:0}},{{scaleX:1,duration:0.4,ease:"expo.out"}},{round(give_at - 0.2, 2)})')
    events.append((give_at, "whoosh"))
    anim(f'tl.to("#{i}t",{{x:200,duration:0.8,ease:"power3.inOut"}},{give_at})')
    anim(f'tl.to("#{i}g",{{opacity:0.45,duration:0.4}},{give_at})')
    events.append((round(give_at + 0.8, 2), "ding"))
    anim(f'tl.to("#{i}k",{{backgroundColor:"{Y}",color:"{INK}",scale:1.08,duration:0.35,ease:"back.out(2)"}},{round(give_at + 0.75, 2)})')
    anim(f'tl.fromTo("#{i}v",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.4}},{round(give_at + 0.9, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def tree(start, dur, reveal_at, y=560):
    """Two students on top, lines running down to one teacher who is revealed on 'Gary Kirsten'."""
    i = nid("tr")
    events.append((start, "whoosh"))
    rel = asset("kirsten_sa")[0]
    add(f'<div id="{i}" class="tree clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="tkids"><div class="tkid" id="{i}a"><b class="anton">KOHLI</b><span>THE BATTER</span></div>'
        f'<div class="tkid" id="{i}b"><b class="anton">GAMBHIR</b><span>THE COACH</span></div></div>'
        f'<svg class="tlines" viewBox="0 0 900 260"><path id="{i}l1" d="M215 0 C215 140 450 120 450 260"/>'
        f'<path id="{i}l2" d="M685 0 C685 140 450 120 450 260"/></svg>'
        f'<div class="tboss" id="{i}c"><div class="tq anton" id="{i}q">?</div><img src="{rel}" id="{i}p">'
        f'<div class="tname anton" id="{i}n">GARY KIRSTEN</div></div></div>')
    anim(f'tl.fromTo("#{i}a",{{x:-300,opacity:0}},{{x:0,opacity:1,duration:0.6,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}b",{{x:300,opacity:0}},{{x:0,opacity:1,duration:0.6,ease:"expo.out"}},{round(start + 0.15, 2)})')
    for k in (1, 2):
        anim(f'tl.fromTo("#{i}l{k}",{{strokeDashoffset:400}},{{strokeDashoffset:0,duration:1.0,ease:"power2.inOut"}},{round(start + 0.7, 2)})')
    anim(f'tl.fromTo("#{i}c",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.5,ease:"back.out(2)"}},{round(start + 1.5, 2)})')
    events.append((reveal_at, "impact"))
    anim(f'tl.to("#{i}q",{{opacity:0,duration:0.2}},{reveal_at})')
    anim(f'tl.fromTo("#{i}p",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:0.5,ease:"expo.out"}},{reveal_at})')
    anim(f'tl.fromTo("#{i}n",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{round(reveal_at + 0.1, 2)})')
    anim(f'tl.to("#{i}c",{{boxShadow:"0 0 0 10px {Y}, 0 0 90px rgba(254,222,92,.7)",duration:0.4}},{reveal_at})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def build_scenes():
    BLUE, PURPLE, RED_G, GREEN, GOLD, TEAL = ("rgba(40,90,255,.55)", "rgba(140,60,255,.5)", "rgba(230,50,60,.5)",
                                               "rgba(40,180,90,.45)", "rgba(254,190,40,.45)", "rgba(20,170,200,.45)")
    def nx(lid):
        return until_next(lid)

    # 0:00 Kirsten (Sri Lanka kit) laughing with Kohli: face first, claim first
    s, d = at("hook"), nx("hook")
    fb("sl_laugh", 0.0, s + d, first=True)
    headline(["Virat's first coach", "now coaches SRI LANKA."], 0.0, s + d)
    pill_top("GARY KIRSTEN · INDIA 2008-11 → SRI LANKA", span("hook", 0.45), s + d - span("hook", 0.45), y=1320)

    # filmy
    s, d = at("filmy"), nx("filmy")
    fb("sl_heads", s, d)
    headline(["This story is", "too filmy to believe."], s, d)
    giant("FILMY", s + 0.3, d - 0.3, 1290, size=300, color=Y, outline=True, fill_at=span("filmy", 0.55))

    # debut 2008: date, age, then Kirsten's dressing room
    s, d = at("debut"), nx("debut")
    m = span("debut", 0.5)
    glow(s, m - s, BLUE)
    date_flip("AUGUST 2008", "DAMBULLA", s, m - s, y=470)
    odo("19", round(s + 0.9, 2), round(m - s - 0.9, 2), 900, size=360, label="YEARS OLD · ODI DEBUT")
    follow_pop(round(s + 1.0, 2), 2.4)
    fb("dhoni_kirsten", m, s + d - m, cover=True, pos="50% 30%")
    headline(["A 19-year-old's", "first ODI."], m, s + d - m)

    # against whom? Sri Lanka
    s, d = at("whom"), nx("whom")
    glow(s, d, RED_G)
    headline(["Against whom?"], s, d)
    giant("SRI LANKA", span("whom", 0.5), s + d - span("whom", 0.5), 820, size=230, color=Y)

    # head coach: Gary Kirsten
    s, d = at("coach"), nx("coach")
    fb("kirsten_point", s, d, cover=True, pos="50% 20%")
    headline(["India's head coach", "in that dressing room?"], s, d)
    name_tag("GARY KIRSTEN", "INDIA HEAD COACH · 2008-11", span("coach", 0.62), s + d - span("coach", 0.62), y=1300)

    # Eden Gardens 2009: first ODI hundred
    s, d = at("eden"), nx("eden")
    m = span("eden", 0.55)
    glow(s, d, GOLD)
    date_flip("DECEMBER 2009", "EDEN GARDENS", s, m - s, y=470)
    headline(["Kohli's first", "ODI hundred."], m, s + d - m)
    giant("100", m, s + d - m, 640, size=560, color=Y, outline=True, fill_at=round(m + 0.8, 2))

    # 107 vs Sri Lanka, again
    s, d = at("r107"), nx("r107")
    glow(s, d, BLUE)
    odo("107", s, d, 600, size=420, label="RUNS")
    pill_top("vs SRI LANKA · AGAIN", span("r107", 0.4), s + d - span("r107", 0.4), y=1180)

    # same match: Gambhir 150*
    s, d = at("gambhir"), nx("gambhir")
    fb("kirsten_gambhir_old", s, d, pos="50% 30%")
    headline(["Same match:", "Gambhir, 150 not out."], s, d)
    stat_card(150, "GAUTAM GAMBHIR · NOT OUT", span("gambhir", 0.45), s + d - span("gambhir", 0.45), 1320, suffix="*", width=620)

    # the award handed over
    s, d = at("award"), nx("award")
    glow(s, d, GOLD)
    headline(["His Man of the Match?", "Handed to young Kohli."], s, d)
    award(s + 0.1, d - 0.1, span("award", 0.55), y=700)

    # same Gambhir, India's coach today
    s, d = at("today"), nx("today")
    fb("kirsten_gambhir_new", s, d, pos="50% 30%")
    headline(["The same Gambhir.", "India's head coach today."], s, d)
    pill_top("GAUTAM GAMBHIR · HEAD COACH, INDIA", span("today", 0.4), s + d - span("today", 0.4), y=1320)

    # two students, one teacher
    s, d = at("same"), nx("same")
    glow(s, d, PURPLE)
    headline(["Two boys.", "One teacher."], s, d)
    tree(s + 0.1, d - 0.1, round(T["same"][1] - 1.0, 2), y=560)

    # but the real story...
    s, d = at("wait"), nx("wait")
    fb("lap_crowd", s, d, blur=True)
    headline(["But the real story", "is still to come..."], s, d)
    giant("2011", s + 0.4, d - 0.4, 760, size=420, color=Y, outline=True)

    # follow ask (spoken)
    s, d = at("follow"), nx("follow")
    glow(s, d, GOLD)
    headline(["True cricket fans", "follow this page."], s, d)
    follow_tap(s + 0.2, d - 0.2, y=700)

    # 2 April 2011, Wankhede
    s, d = at("final"), nx("final")
    fb("wc_trophy", s, d, blur=True, cover=True)
    date_flip("2 APRIL 2011", "WANKHEDE", s, d, y=470)
    pill_top("WORLD CUP FINAL · vs SRI LANKA", span("final", 0.5), s + d - span("final", 0.5), y=1060)

    # 31/2
    s, d = at("score"), nx("score")
    glow(s, d, RED_G)
    pill_top("INDIA · CHASING 275", s, d, y=470)
    odo("31/2", s, d, 640, size=380, color="#fff", label="TROUBLE")

    # Sehwag, Sachin gone
    s, d = at("pav"), nx("pav")
    fb("sehwag_sachin", s, d, extra_mono=True, pos="50% 30%")
    headline(["Sehwag. Sachin.", "Both back in the pavilion."], s, d)
    checklist([("SEHWAG 0", False), ("SACHIN 18", False)], s, d, 1290, [round(s + 0.2, 2), round(s + 0.9, 2)])

    # at the crease: Gambhir and Kohli
    s, d = at("crease"), nx("crease")
    fb("kohli_gambhir", s, d, pos="60% 30%")
    headline(["And at the crease?"], s, d)
    words(["GAMBHIR & KOHLI"], span("crease", 0.5), s + d - span("crease", 0.5), 1300, size=120, colors=[Y], align="band", z=45, sfx_kind="impact")

    # both Kirsten's students: the 83 stand
    s, d = at("stand"), nx("stand")
    m = span("stand", 0.5)
    glow(s, d, BLUE)
    headline(["Both Kirsten's", "students."], s, m - s)
    headline(["They pulled", "the match back."], m, s + d - m)
    stat_card(83, "RUN STAND · 3RD WICKET", span("stand", 0.3), s + d - span("stand", 0.3), 760, tag="THE PARTNERSHIP", width=700, size=220)
    pill_top("GAMBHIR 97 · KOHLI 35", round(m + 0.2, 2), round(s + d - m - 0.2, 2), y=1240)

    # Dhoni six, 28 years over
    s, d = at("six"), nx("six")
    m = span("six", 0.45)
    fb("dhoni_yuvi", s, m - s, pos="40% 30%")
    headline(["Dhoni.", "Six."], s, m - s)
    fb("wc_trophy", m, s + d - m, cover=True)
    odo("28", m, s + d - m, 1180, size=300, label="YEARS · WAIT OVER")

    # lap of honour: Kirsten on Kohli's shoulders
    s, d = at("lap"), nx("lap")
    m = span("lap", 0.4)
    fb("lap_crowd", s, m - s, pos="55% 40%")
    headline(["The lap of honour."], s, m - s)
    fb("lap_kohli", m, s + d - m, cover=True, pos="50% 30%")
    headline(["Sachin on their shoulders.", "And Kirsten too."], m, s + d - m, y=1240)
    pill_top("KOHLI CARRYING HIS COACH", round(m + 0.6, 2), round(s + d - m - 0.6, 2), y=1560)

    # today
    s, d = at("now"), nx("now")
    fb("kirsten_sl", s, d, cover=True, pos="50% 25%")
    headline(["Today, Kirsten", "coaches Sri Lanka."], s, d, y=1240)
    pill_top("HEAD COACH · SRI LANKA", span("now", 0.35), s + d - span("now", 0.35), y=1460)

    # facing him: his two old students
    s, d = at("students"), nx("students")
    m = span("students", 0.55)
    fb("sl_laugh", s, m - s)
    headline(["Facing him:", "two old students."], s, m - s)
    fb("kohli_gambhir", m, s + d - m, pos="60% 30%")
    headline(["One batter.", "One coach."], m, s + d - m)
    label("KOHLI · THE BATTER", round(m + 0.3, 2), round(s + d - m - 0.3, 2), 1290, color=INK, bg=Y, size=30, band=True, z=46)
    label("GAMBHIR · THE COACH", round(m + 0.9, 2), round(s + d - m - 0.9, 2), 1370, color=INK, bg=Y, size=30, band=True, z=46)

    # the question
    s = at("vote")
    d = round(TOTAL - s - END_HOLD + 0.2, 2)
    vs_split("kirsten_point", "gambhir_now", s, d, [("WITH KOHLI", "2008-11", "2024-"), ("BIG WIN", "WC 2011", "CT 2025")],
             names=("GARY KIRSTEN", "GAUTAM GAMBHIR"))
    headline(["Kohli's best", "coach?"], span("vote", 0.15), s + d - span("vote", 0.15), size=80, y=290)
    label("💬  ONE WORD: KIRSTEN OR GAMBHIR?", span("vote", 0.6), s + d - span("vote", 0.6), 1650, color=INK, bg=Y, size=30, z=47)
    end_card(round(TOTAL - END_HOLD - 0.1, 2), round(END_HOLD + 0.1, 2))

    tracker([(0.4, "TODAY", 1.0), (at("debut"), "2008", 0.05), (at("eden"), "2009", 0.15), (at("final"), "2011", 0.35),
             (at("now"), "TODAY", 1.0)])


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
/* Kirsten reel */
.award{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:40;background:#F4EFE3;color:{INK};border-radius:28px;padding:40px 40px 46px;
  text-align:center;box-shadow:0 40px 90px rgba(0,0,0,.55)}}
.ahead{{font:400 92px Anton;line-height:1}}
.asub{{font:800 22px "Inter Display";letter-spacing:3px;opacity:.55;margin:10px 0 40px}}
.arow{{display:flex;align-items:center;justify-content:space-between;gap:20px}}
.aname{{flex:1;border:4px solid {INK};border-radius:18px;padding:20px 10px;display:flex;flex-direction:column;gap:6px}}
.aname b{{font-size:72px;line-height:1;font-weight:400}}
.aname span{{font:900 44px "Inter Display";font-style:italic}}
.aarrow{{font:900 80px "Inter Display";transform-origin:left;color:{RED}}}
.atro{{font-size:120px;margin-top:26px;line-height:1}}
.agive{{display:inline-block;margin-top:14px;background:{INK};color:{Y};font:900 28px "Inter Display";letter-spacing:4px;padding:8px 18px;border-radius:8px}}
.tree{{position:absolute;left:90px;width:900px;z-index:40}}
.tkids{{display:flex;justify-content:space-between}}
.tkid{{width:400px;background:rgba(18,18,22,.85);border:2px solid rgba(255,255,255,.15);border-radius:22px;padding:22px 0;text-align:center;color:#fff}}
.tkid b{{display:block;font-size:84px;font-weight:400;line-height:1}}
.tkid span{{font:900 22px "Inter Display";letter-spacing:5px;color:{Y}}}
.tlines{{display:block;width:900px;height:260px}}
.tlines path{{fill:none;stroke:{Y};stroke-width:7;stroke-dasharray:400;stroke-dashoffset:400;stroke-linecap:round}}
.tboss{{position:relative;margin:0 auto;width:380px;height:380px;border-radius:50%;background:#1d1d22;overflow:visible;
  box-shadow:0 0 0 6px rgba(255,255,255,.25)}}
.tboss img{{position:absolute;inset:0;width:100%;height:100%;border-radius:50%;object-fit:cover;object-position:50% 20%;opacity:0}}
.tq{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:240px;color:rgba(255,255,255,.4)}}
.tname{{position:absolute;left:50%;top:400px;transform:translateX(-50%);white-space:nowrap;font-size:110px;color:{Y};text-shadow:0 8px 30px rgba(0,0,0,.6)}}
.check.small{{gap:18px;left:{BAND_X}px;right:360px}}
.check.small .crow{{padding:14px 20px;gap:20px;border-radius:16px}}
.check.small .cm{{width:64px;height:64px;font-size:40px}}
.check.small .ct{{font-size:60px}}
.vnm{{font-size:30px}}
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
    # warm bed; a pulse lifts it from the World Cup final to the six, warm again to the close
    m = norm(reverb(pad(WARM, TOTAL + 2, bar=4.0, cutoff=1500), 2.5, 0.4)) * 0.5
    m = m[:n] + norm(reverb(arps(WARM, TOTAL + 2, step=0.5, gain=0.16), 1.5, 0.3))[:n] * 0.35
    t0, t1 = at("final"), at("lap")
    m += section(norm(pulse(t1 - t0 + 1, 100, lambda t: min(1, t / 6))) * 0.45, t0, TOTAL, 0.8, 1.2)[:n]
    m = section(m, 0.0, TOTAL, 0.4, 1.2)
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
    gains = {"whoosh": ("whoosh", -0.12, 0.08), "impact": ("impact", 0.0, 0.13), "soft": ("pop", 0.0, 0.05),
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

