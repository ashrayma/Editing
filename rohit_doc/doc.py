#!/usr/bin/env python3
"""Rohit Sharma documentary: 16:9 (1920x1080, 30 fps) HyperFrames composition, cut to the ElevenLabs VO.

    python3 doc.py   ->  hf/c<k>/index.html for each render chunk (+ hf/media/), out/events.json (SFX cues),
                         out/chunks.json (chunk start/end)

Scenes are keyed to script sentences (out/timeline.json from align.py), so the cut follows the voice.
Look: charcoal + grain + faint grid, theCricketLounge yellow, Inter Display. Small source photos are shown as
framed cards (never stretched past 2x), text always sits on the other side of the frame from the photo, so no
type touches a face. Small clean subtitles at the bottom, a small always-on subscribe line top-left.
"""
import html
import json
import os
import re
import shutil
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HF = os.path.join(HERE, "hf")
MEDIA = os.path.join(HF, "media")
W, H, FPS = 1920, 1080, 30
Y = "#FEDE5C"
TL = json.load(open(os.path.join(HERE, "out", "timeline.json")))
S = TL["sents"]
END_CARD = 4.0
TOTAL = round(TL["duration"] + END_CARD, 2)
FACES = json.load(open(os.path.join(HERE, "assets", "faces.json")))
os.makedirs(MEDIA, exist_ok=True)

els, js, events = [], [], []
_n = [0]
_z = [10]
OFF = [0.0]  # chunk offset: every helper writes times relative to the chunk


def nid(p):
    _n[0] += 1
    return f"{p}{_n[0]}"


def z():
    _z[0] += 1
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
    els.append(h)


def anim(a):
    js.append(a)


def cue(t, kind, gain=1.0):
    events.append((round(t, 3), kind, gain))


def clip_attrs(t0, dur):
    return f'data-start="{L(t0)}" data-duration="{round(dur, 3)}"'


_vlen = {}


def vlen(name):
    if name not in _vlen:
        _vlen[name] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                            os.path.join(HERE, "clipsn", name + ".mp4")], capture_output=True, text=True).stdout)
    return _vlen[name]


def vsize(name):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                        os.path.join(HERE, "clipsn", name + ".mp4")], capture_output=True, text=True).stdout.strip()
    return tuple(int(v) for v in o.split(",")[:2])


def psize(name):
    return Image.open(os.path.join(HERE, "assets", "hi", name + ".png")).size


def fit(w, h, bw, bh, cap=1.0):
    """Scale (w, h) into a bw x bh box, never above `cap` x its own pixel size."""
    s = min(bw / w, bh / h, cap)
    return round(w * s), round(h * s)


CREDIT = {  # photo -> credit line
    "asiacup18_trophy": "BCCI", "asiacup18_trophy_b": "BCCI", "asiacup23_trophy": "BCCI", "dhoni_rohit_caps": "BCCI",
    "dhoni_rohit_hug": "BCCI", "dhoni_rohit_ipl_toss": "BCCI / IPL", "gill_captain_graphic": "BCCI", "gill_odi_captain_rohit_inset": "BCCI",
    "hardik_mi_fist": "BCCI / IPL", "hardik_mi_unveil": "MUMBAI INDIANS", "kohli_rohit_asiacup22": "BCCI", "rohit_92_grid": "ICC",
    "rohit_asiacup22_trophy": "BCCI", "rohit_captain_point": "BCCI", "rohit_ct25_potm": "ICC", "rohit_mi_45_back": "BCCI / IPL",
    "rohit_mi_bat_raise": "BCCI / IPL", "rohit_sydney_balcony": "BCCI", "rohit_sydney_bench": "BCCI", "rohit_trophy_2025": "BCCI",
    "rohit_wc19_shot": "ICC", "rohit_wc19_six_pak": "ICC", "rohit_wc19_ton_flags": "ICC", "rohit_wc19_ton_raise": "ICC", "rohit_wc19_ton_sa": "ICC",
}
VCREDIT = {
    "nz_pune_2024": "BCCI", "asiacup18_final": "ACC / BCCI", "young_rohit_edit": "CRICKET AUSTRALIA", "mi_throne_king": "MUMBAI INDIANS",
    "mi_5_trophies": "MUMBAI INDIANS", "ahmedabad_dejected": "ICC", "wc23_final_out": "ICC", "knock_264": "BCCI", "rohit_ritika": "BCCI",
    "young_20yo": "ICC", "dinesh_lad": "PODCAST / SPORTS TAK", "barbados_interview": "JIOHOTSTAR",
    "lost_captaincy": "JIOHOTSTAR / STAR SPORTS",
}


# ----------------------------------------------------------------------------- building blocks

def backdrop(t0, dur, img=None, vid=None, vin=0.0, op=0.22):
    """Charcoal stage with a slow-drifting grid; optionally a heavily darkened picture for colour."""
    i = nid("bg")
    pic = ""
    if img:
        pic = f'<img class="bgpic" src="{media("assets/hi/" + img + ".png")}" style="opacity:{op}">'
    elif vid:
        pic = (f'<video src="{media("clipsn/" + vid + ".mp4")}" muted playsinline {clip_attrs(t0, min(dur, vlen(vid) - vin))} '
               f'data-media-start="{vin}" class="clip bgpic" style="opacity:{op}"></video>')
    add(f'<div id="{i}" class="clip layer" {clip_attrs(t0, dur)} style="z-index:{z()}">'
        f'<div class="stagebg"></div>{pic}<div class="gridbg" id="{i}g"></div><div class="glow"></div><div class="vig"></div></div>')
    anim(f'tl.fromTo("#{i}g",{{x:0,y:0}},{{x:-80,y:-60,duration:{max(0.5, dur):.2f},ease:"none"}},{L(t0)})')
    return i


def textblock(t0, dur, side, tag=None, head=None, sub=None, x=None, width=720, top=None, size=74):
    """Tag + headline + sub on one side of the frame (the side away from the picture)."""
    if not (tag or head or sub):
        return
    i = nid("tx")
    left = x if x is not None else (120 if side == "left" else W - 120 - width)
    parts = []
    if tag:
        parts.append(f'<div class="tag" id="{i}a">{esc(tag)}</div>')
    if head:
        parts.append(f'<div class="head" id="{i}b" style="font-size:{size}px">{head}</div>')
    if sub:
        parts.append(f'<div class="sub" id="{i}c">{esc(sub)}</div>')
    tp = f"top:{top}px" if top is not None else "top:50%;transform:translateY(-55%)"
    add(f'<div class="clip tblock" {clip_attrs(t0, dur)} style="left:{left}px;width:{width}px;{tp};z-index:{z()}">{"".join(parts)}</div>')
    k = 0.15
    for p, d in (("a", -30), ("b", 40), ("c", 30)):
        if (p == "a" and tag) or (p == "b" and head) or (p == "c" and sub):
            anim(f'tl.fromTo("#{i}{p}",{{opacity:0,y:{d}}},{{opacity:1,y:0,duration:0.55,ease:"power3.out"}},{L(t0 + k)})')
            k += 0.14


def credit(t0, dur, txt, card_id=None):
    add(f'<div class="clip credit" {clip_attrs(t0, dur)} style="z-index:{z()}">{esc(txt)}</div>')


def card_frame(i, w, h, cx, cy, inner, rot):
    return (f'<div id="{i}" class="card" style="left:{cx - w / 2:.0f}px;top:{cy - h / 2:.0f}px;width:{w}px;height:{h}px;'
            f'transform:rotate({rot}deg)"><div class="cin" id="{i}i">{inner}</div><div class="cbar"></div></div>')


def photo(name, t0, t1, side="right", tag=None, head=None, sub=None, box=None, size=74, bg=True):
    """A framed photo card on one side, words on the other. side='center' for a big centred card, no words."""
    dur = round(t1 - t0, 3)
    if bg:
        backdrop(t0, dur, img=name, op=0.16)
    pw, ph = psize(name)
    if side == "center":
        bw, bh = box or (1500, 820)
        cx = W / 2
    else:
        bw, bh = box or (1000, 760)
        cx = W - 120 - bw / 2 if side == "right" else 120 + bw / 2
    w, h = fit(pw, ph, bw, bh)
    cy = 500
    i = nid("pc")
    rot = {"right": 1.2, "left": -1.2, "center": 0}[side]
    img = f'<img src="{media("assets/hi/" + name + ".png")}" style="width:100%;height:100%;object-fit:cover">'
    add(f'<div class="clip layer" {clip_attrs(t0, dur)} style="z-index:{z()}">{card_frame(i, w, h, cx, cy, img, rot)}</div>')
    dx = {"right": 140, "left": -140, "center": 0}[side]
    anim(f'tl.fromTo("#{i}",{{opacity:0,x:{dx},scale:0.94}},{{opacity:1,x:0,scale:1,duration:0.7,ease:"expo.out"}},{L(t0)})')
    anim(f'tl.fromTo("#{i}i",{{scale:1.0}},{{scale:1.07,duration:{max(0.5, dur):.2f},ease:"none"}},{L(t0)})')
    cue(t0 - 0.05, "whoosh", 0.35)
    other = "left" if side == "right" else "right"
    textblock(t0, dur, other, tag, head, sub, width=W - 120 - 120 - bw - 90, size=size)
    credit(t0, dur, "PHOTO: " + CREDIT.get(name, "BCCI"))


def vcard(name, t0, t1, vin=0.0, side="right", tag=None, head=None, sub=None, box=None, size=74, cap=2.0):
    """A clip in a framed card (for small / vertical / square sources), words on the other side."""
    dur = round(t1 - t0, 3)
    vin = max(0.0, min(vin, vlen(name) - 0.5))
    backdrop(t0, dur, vid=name, vin=vin, op=0.14)
    vw, vh = vsize(name)
    if side == "center":
        bw, bh = box or (1500, 820)
        cx = W / 2
    else:
        bw, bh = box or (1000, 760)
        cx = W - 120 - bw / 2 if side == "right" else 120 + bw / 2
    w, h = fit(vw, vh, bw, bh, cap)
    i = nid("vc")
    rot = {"right": 1.0, "left": -1.0, "center": 0}[side]
    play = min(dur, vlen(name) - vin)
    inner = (f'<img src="{media("clipsn/" + name + "_last.jpg")}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
             f'<video src="{media("clipsn/" + name + ".mp4")}" muted playsinline class="clip" {clip_attrs(t0, play)} data-media-start="{vin}" '
             f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>')
    add(f'<div class="clip layer" {clip_attrs(t0, dur)} style="z-index:{z()}">{card_frame(i, w, h, cx, 500, inner, rot)}</div>')
    dx = {"right": 140, "left": -140, "center": 0}[side]
    anim(f'tl.fromTo("#{i}",{{opacity:0,x:{dx},scale:0.94}},{{opacity:1,x:0,scale:1,duration:0.7,ease:"expo.out"}},{L(t0)})')
    anim(f'tl.fromTo("#{i}i",{{scale:1.0}},{{scale:1.05,duration:{max(0.5, dur):.2f},ease:"none"}},{L(t0)})')
    cue(t0 - 0.05, "whoosh", 0.35)
    other = "left" if side == "right" else "right"
    textblock(t0, dur, other, tag, head, sub, width=W - 120 - 120 - bw - 90, size=size)
    credit(t0, dur, "VIDEO: " + VCREDIT.get(name, "BROADCAST"))


def vfull(name, t0, t1, vin=0.0, tag=None):
    """A 16:9 clip, full frame, slow push. Only a small tag (top-left) so nothing sits on faces."""
    dur = round(t1 - t0, 3)
    vin = max(0.0, min(vin, vlen(name) - 0.5))
    play = min(dur, vlen(name) - vin)
    i = nid("vf")
    add(f'<div class="clip layer" {clip_attrs(t0, dur)} style="z-index:{z()};background:#000;overflow:hidden"><div id="{i}" style="position:absolute;inset:0">'
        f'<img src="{media("clipsn/" + name + "_last.jpg")}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
        f'<video src="{media("clipsn/" + name + ".mp4")}" muted playsinline class="clip" {clip_attrs(t0, play)} data-media-start="{vin}" '
        f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video></div><div class="shade"></div></div>')
    anim(f'tl.fromTo("#{i}",{{scale:1.0}},{{scale:1.06,duration:{max(0.5, dur):.2f},ease:"none"}},{L(t0)})')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.35,ease:"power1.out"}},{L(t0)})')
    cue(t0 - 0.05, "whoosh", 0.3)
    if tag:
        j = nid("ft")
        add(f'<div class="clip ftag" id="{j}" {clip_attrs(t0, dur)} style="z-index:{z()}">{esc(tag)}</div>')
        anim(f'tl.fromTo("#{j}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{L(t0 + 0.2)})')
    credit(t0, dur, "VIDEO: " + VCREDIT.get(name, "BROADCAST"))


def stat(t0, t1, big, label, sub=None, img=None, vid=None, vin=0.0, side="right", color=Y, size=300, quick=False):
    """A big number on the left; optional picture card (photo or clip) on the right."""
    dur = round(t1 - t0, 3)
    if img or vid:
        if img:
            photo(img, t0, t1, side=side, bg=True, box=(860, 700))
        else:
            vcard(vid, t0, t1, vin=vin, side=side, box=(860, 700))
        x, width = (120, 760) if side == "right" else (W - 120 - 760, 760)
    else:
        backdrop(t0, dur)
        x, width = 0, W
    i = nid("st")
    align = "left" if (img or vid) else "center"
    add(f'<div class="clip statbox" {clip_attrs(t0, dur)} style="left:{x}px;width:{width}px;text-align:{align};z-index:{z()}">'
        f'<div class="big" id="{i}a" style="color:{color};font-size:{size}px">{esc(big)}</div>'
        f'<div class="blab" id="{i}b">{esc(label)}</div>' + (f'<div class="bsub" id="{i}c">{esc(sub)}</div>' if sub else "") + '</div>')
    anim(f'tl.fromTo("#{i}a",{{opacity:0,scale:1.25,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.6,ease:"expo.out"}},{L(t0 + 0.1)})')
    anim(f'tl.fromTo("#{i}a",{{letterSpacing:"-0.04em"}},{{letterSpacing:"0.0em",duration:{max(0.5, dur):.2f},ease:"none"}},{L(t0 + 0.1)})')
    anim(f'tl.fromTo("#{i}b",{{opacity:0,y:30}},{{opacity:1,y:0,duration:{0.25 if quick else 0.5},ease:"power3.out"}},{L(t0 + (0.12 if quick else 0.35))})')
    if sub:
        anim(f'tl.fromTo("#{i}c",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{L(t0 + 0.55)})')
    cue(t0 + 0.08, "impact", 0.4)


def words(t0, t1, lines, tag=None, img=None, vid=None, vin=0.0, size=120, color="#fff", hi=()):
    """Typographic card: one to three big lines, centred, over a darkened picture."""
    dur = round(t1 - t0, 3)
    backdrop(t0, dur, img=img, vid=vid, vin=vin, op=0.3 if (img or vid) else 0.22)
    i = nid("wd")
    rows = []
    for k, ln in enumerate(lines):
        t = esc(ln)
        for h_ in hi:
            t = t.replace(esc(h_), f'<span style="color:{Y}">{esc(h_)}</span>')
        rows.append(f'<div class="wl" id="{i}l{k}"><span style="color:{color}">{t}</span></div>')
    tg = f'<div class="tag" id="{i}t" style="margin:0 auto 34px">{esc(tag)}</div>' if tag else ""
    add(f'<div class="clip wbox" {clip_attrs(t0, dur)} style="z-index:{z()};font-size:{size}px">{tg}{"".join(rows)}</div>')
    if tag:
        anim(f'tl.fromTo("#{i}t",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{L(t0 + 0.05)})')
    for k in range(len(lines)):
        anim(f'tl.fromTo("#{i}l{k} span",{{yPercent:110}},{{yPercent:0,duration:0.7,ease:"expo.out"}},{L(t0 + 0.15 + 0.16 * k)})')
    cue(t0 + 0.1, "soft", 0.5)


def chapter(t0, t1, num, title, year=None, img=None, vid=None, vin=0.0):
    dur = round(t1 - t0, 3)
    backdrop(t0, dur, img=img, vid=vid, vin=vin, op=0.25)
    i = nid("ch")
    yr = f'<div class="chyear" id="{i}y">{esc(year)}</div>' if year else ""
    add(f'<div class="clip chbox" {clip_attrs(t0, dur)} style="z-index:{z()}">{yr}<div class="chnum" id="{i}n">CHAPTER {num:02d}</div>'
        f'<div class="chline" id="{i}r"></div><div class="chtitle" id="{i}t"><span>{esc(title)}</span></div></div>')
    if year:
        anim(f'tl.fromTo("#{i}y",{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:{max(1, dur):.2f},ease:"power2.out"}},{L(t0)})')
    anim(f'tl.fromTo("#{i}n",{{opacity:0,letterSpacing:"0.6em"}},{{opacity:1,letterSpacing:"0.32em",duration:0.8,ease:"power3.out"}},{L(t0 + 0.1)})')
    anim(f'tl.fromTo("#{i}r",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},{L(t0 + 0.25)})')
    anim(f'tl.fromTo("#{i}t span",{{yPercent:110}},{{yPercent:0,duration:0.8,ease:"expo.out"}},{L(t0 + 0.35)})')
    cue(t0, "boom", 0.55)


def quote(t0, t1, text, who, img=None, side="right", size=64):
    dur = round(t1 - t0, 3)
    if img:
        photo(img, t0, t1, side=side, box=(760, 700))
        x, width = (120, 880) if side == "right" else (W - 120 - 880, 880)
    else:
        backdrop(t0, dur)
        x, width = 240, W - 480
    i = nid("qt")
    add(f'<div class="clip qbox" {clip_attrs(t0, dur)} style="left:{x}px;width:{width}px;z-index:{z()}">'
        f'<div class="qm" id="{i}m">&ldquo;</div><div class="qt" id="{i}t" style="font-size:{size}px">{esc(text)}</div>'
        f'<div class="qw" id="{i}w">{esc(who)}</div></div>')
    anim(f'tl.fromTo("#{i}m",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.6,ease:"back.out(2)"}},{L(t0 + 0.05)})')
    anim(f'tl.fromTo("#{i}t",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.7,ease:"power3.out"}},{L(t0 + 0.2)})')
    anim(f'tl.fromTo("#{i}w",{{opacity:0}},{{opacity:1,duration:0.6}},{L(t0 + 0.6)})')
    cue(t0 + 0.05, "soft", 0.5)


def listing(t0, t1, items, title=None, times=None, img=None, vid=None, vin=0.0, strike=False, mark="•"):
    """Items appear one by one (at `times` if given, else evenly); strike=True crosses them out (failures)."""
    dur = round(t1 - t0, 3)
    backdrop(t0, dur, img=img, vid=vid, vin=vin, op=0.2 if (img or vid) else 0.22)
    i = nid("ls")
    rows = "".join(f'<div class="li" id="{i}r{k}"><span class="lm">{mark}</span><span class="lt">{esc(t)}</span>'
                   + (f'<i class="lx" id="{i}x{k}"></i>' if strike else "") + '</div>' for k, t in enumerate(items))
    tt = f'<div class="tag" id="{i}h" style="margin-bottom:34px">{esc(title)}</div>' if title else ""
    add(f'<div class="clip lbox" {clip_attrs(t0, dur)} style="z-index:{z()}">{tt}{rows}</div>')
    if title:
        anim(f'tl.fromTo("#{i}h",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{L(t0 + 0.05)})')
    n = len(items)
    ts = times or [t0 + 0.3 + k * (dur - 1.0) / max(1, n) for k in range(n)]
    for k, t in enumerate(ts):
        anim(f'tl.fromTo("#{i}r{k}",{{opacity:0,x:-50}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{L(t)})')
        if strike:
            anim(f'tl.fromTo("#{i}x{k}",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"power2.out"}},{L(t + 0.45)})')
        cue(t, "tick", 0.5)


def years_row(t0, t1, yrs, times, label, vid=None, vin=0.0):
    dur = round(t1 - t0, 3)
    backdrop(t0, dur, vid=vid, vin=vin, op=0.3)
    i = nid("yr")
    chips = "".join(f'<div class="yc" id="{i}c{k}"><i class="ytro">&#127942;</i><span>{y}</span></div>' for k, y in enumerate(yrs))
    add(f'<div class="clip yrow" {clip_attrs(t0, dur)} style="z-index:{z()}"><div class="yrw">{chips}</div><div class="ylab2" id="{i}l">{esc(label)}</div></div>')
    for k, t in enumerate(times):
        anim(f'tl.fromTo("#{i}c{k}",{{opacity:0,y:60,scale:0.8}},{{opacity:1,y:0,scale:1,duration:0.55,ease:"back.out(1.8)"}},{L(t)})')
        cue(t, "tick", 0.6)
    anim(f'tl.fromTo("#{i}l",{{opacity:0}},{{opacity:1,duration:0.6}},{L(times[-1] + 0.5)})')


def versus(t0, t1, a, b, img=None):
    """a, b = (number, name, sub). Two big columns with a divider."""
    dur = round(t1 - t0, 3)
    backdrop(t0, dur, img=img, op=0.25)
    i = nid("vs")
    def col(k, v):
        num, name, sub = v
        fs = 200 if len(num) <= 5 else 130
        return (f'<div class="vcol" id="{i}{k}"><div class="vnum" style="font-size:{fs}px">{esc(num)}</div><div class="vname">{esc(name)}</div>'
                f'<div class="vsub">{esc(sub)}</div></div>')
    add(f'<div class="clip vbox" {clip_attrs(t0, dur)} style="z-index:{z()}">{col("a", a)}<div class="vdiv" id="{i}d">VS</div>{col("b", b)}</div>')
    anim(f'tl.fromTo("#{i}a",{{opacity:0,x:-80}},{{opacity:1,x:0,duration:0.7,ease:"expo.out"}},{L(t0 + 0.1)})')
    anim(f'tl.fromTo("#{i}b",{{opacity:0,x:80}},{{opacity:1,x:0,duration:0.7,ease:"expo.out"}},{L(t0 + 0.5)})')
    anim(f'tl.fromTo("#{i}d",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(2)"}},{L(t0 + 0.3)})')
    cue(t0 + 0.1, "impact", 0.4)


def subscribe(t0, t1, line, sub=None):
    dur = round(t1 - t0, 3)
    backdrop(t0, dur)
    i = nid("sb")
    add(f'<div class="clip sbox2" {clip_attrs(t0, dur)} style="z-index:{z()}"><img class="slogo" id="{i}g" src="../media/logo.png">'
        f'<div class="sline" id="{i}l">{esc(line)}</div>' + (f'<div class="ssub" id="{i}s">{esc(sub)}</div>' if sub else "") +
        f'<div class="sbtn" id="{i}b"><span id="{i}bt">SUBSCRIBE</span></div><div class="sbell" id="{i}e">&#128276;</div></div>')
    anim(f'tl.fromTo("#{i}g",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.6,ease:"back.out(1.6)"}},{L(t0 + 0.05)})')
    anim(f'tl.fromTo("#{i}l",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.6,ease:"power3.out"}},{L(t0 + 0.3)})')
    if sub:
        anim(f'tl.fromTo("#{i}s",{{opacity:0}},{{opacity:1,duration:0.6}},{L(t0 + 0.6)})')
    anim(f'tl.fromTo("#{i}b",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(2)"}},{L(t0 + 0.8)})')
    tc = t0 + min(2.6, dur * 0.45)
    anim(f'tl.to("#{i}b",{{scale:0.92,duration:0.12,yoyo:true,repeat:1}},{L(tc)})')
    anim(f'tl.to("#{i}b",{{backgroundColor:"#2b2c30",duration:0.1}},{L(tc + 0.12)})')
    anim(f'tl.to("#{i}bt",{{color:"#bbb",duration:0.1}},{L(tc + 0.12)})')
    anim(f'tl.call(()=>{{document.getElementById("{i}bt").textContent="SUBSCRIBED"}},null,{L(tc + 0.12)})')
    anim(f'tl.fromTo("#{i}e",{{opacity:0,rotation:0}},{{opacity:1,rotation:18,duration:0.15,yoyo:true,repeat:5}},{L(tc + 0.5)})')
    cue(tc, "click", 0.6)


# ----------------------------------------------------------------------------- subtitles

def subtitles(c0, c1):
    for s in S:
        if s["end"] <= c0 or s["start"] >= c1:
            continue
        text = s["text"]
        pieces, cur = [], ""
        for tok in re.split(r"(?<=,)\s+|\s+", text):
            if cur and len(cur) + 1 + len(tok) > 62:
                pieces.append(cur)
                cur = tok
            else:
                cur = (cur + " " + tok).strip()
        if cur:
            pieces.append(cur)
        # avoid a lonely 1-2 word last piece
        if len(pieces) > 1 and len(pieces[-1]) < 14:
            last = pieces.pop()
            pieces[-1] += " " + last
        tot = sum(len(p) for p in pieces)
        t = s["start"]
        span = s["end"] - s["start"]
        nxt = next((x["start"] for x in S if x["start"] > s["start"]), s["end"] + 1.0)
        for k, p in enumerate(pieces):
            d = span * len(p) / tot
            tail = min(0.35, max(0.0, nxt - s["end"] - 0.02)) if k == len(pieces) - 1 else 0.0
            a, b = max(t, c0), min(t + d + tail, c1)
            if b - a > 0.1:
                add(f'<div class="clip subt" {clip_attrs(a, b - a)} style="z-index:900"><span>{esc(p)}</span></div>')
            t += d


# ----------------------------------------------------------------------------- the edit

def T(i, off=0.0):
    """Cut point: a beat before sentence i starts (+off seconds)."""
    return round(max(0.0, S[i]["start"] - 0.12 + off), 3)


def E(i):
    return round(S[i]["end"], 3)


def scenes():
    """(start, callable(t0, t1)) in order; each scene runs until the next one starts."""
    P = photo
    sc = []

    def at(t, f):
        sc.append((t, f))

    # ---------------- COLD OPEN
    at(0.0, lambda a, b: vfull("mi_5_trophies", a, b, 0.0, tag="5 IPL TROPHIES"))
    at(T(1), lambda a, b: P("rohit_mi_45_back", a, b, "right", tag="DECEMBER 2023", head="Removed as captain"))
    at(T(2), lambda a, b: P("hardik_mi_unveil", a, b, "left", tag="THE REPLACEMENT", head="Hardik Pandya"))
    at(T(3), lambda a, b: P("hardik_mi_fist", a, b, "right", head="The fans are angry"))
    at(T(4), lambda a, b: P("rohit_mi_bat_raise", a, b, "left", head="The team struggles"))
    at(T(5), lambda a, b: vfull("mi_throne_king", a, b, 0.0, tag="3 YEARS LATER"))
    at(T(6), lambda a, b: quote(a, b, "I'm not prepared for this right now.", "ROHIT SHARMA, ON THE MI CAPTAINCY OFFER", img="rohit_mi_45_back", size=72))
    at(T(9), lambda a, b: P("rohit_captain_point", a, b, "right", head="Why would he hesitate?", sub="He has already won everything with Mumbai Indians."))
    at(T(10), lambda a, b: vfull("ahmedabad_dejected", a, b, 6.0))
    at(T(11), lambda a, b: P("rohit_sydney_bench", a, b, "left", head="&ldquo;His time is over.&rdquo;", sub="Said again and again."))
    at(T(12), lambda a, b: vcard("barbados_interview", a, b, 4.0, "right", head="Proved everyone wrong", box=(560, 860)))
    at(T(13), lambda a, b: words(a, b, ["\u201cROHIT KHATAM.\u201d"], size=170))
    at(T(14), lambda a, b: P("rohit_ct25_potm", a, b, "left", head="And every time, he came back", size=70))
    at(T(15), lambda a, b: subscribe(a, b, "True cricket fan? Subscribe to The Cricket Lounge", "Then let's begin."))
    at(T(16), lambda a, b: vfull("young_rohit_edit", a, b, 2.0, tag="NOT JUST A CAREER. A COMEBACK STORY."))
    # ---------------- 1: THE BEGINNING
    at(T(17), lambda a, b: chapter(a, b, 1, "The Beginning", "1987", vid="young_rohit_edit", vin=0))
    at(T(18), lambda a, b: vfull("young_rohit_edit", a, b, 0.0, tag="NO TROPHIES. NO CAPTAINCY. NO GUARANTEE."))
    at(T(19), lambda a, b: stat(a, b, "30 April 1987", "Born in Nagpur. Raised in Borivali, Mumbai.", size=170))
    at(T(20), lambda a, b: words(a, b, ["Money was tight.", "Raised by grandparents", "and his uncle."], hi=("grandparents", "uncle"), size=96))
    at(T(21), lambda a, b: words(a, b, ["He wanted to be", "an OFF-SPINNER."], hi=("OFF-SPINNER.",), tag="THE FIRST DREAM", size=120))
    at(T(22), lambda a, b: vcard("dinesh_lad", a, b, 30.0, "right", tag="THE COACH", head="Dinesh Lad"))
    at(T(23), lambda a, b: vcard("dinesh_lad", a, b, 55.0, "left", head="No money for fees.", sub="Lad sir got him a scholarship."))
    at(T(24), lambda a, b: vcard("dinesh_lad", a, b, 84.0, "right", head="A new turn"))
    at(T(25), lambda a, b: words(a, b, ["BOWLER", "\u2193", "BATTER"], hi=("BATTER",), vid="young_20yo", vin=20, size=130))
    at(T(26), lambda a, b: vcard("young_20yo", a, b, 60.0, "right", tag="MUMBAI", head="Runs everywhere", sub="School cricket, then domestic cricket."))
    at(T(27), lambda a, b: stat(a, b, "2007", "India debut", vid="young_20yo", vin=48))
    at(T(28), lambda a, b: vcard("young_20yo", a, b, 36.0, "left", tag="T20 WORLD CUP 2007", head="Making a name"))
    at(T(29), lambda a, b: stat(a, b, "30*", "vs Pakistan, T20 World Cup final", vid="young_20yo", vin=64))
    at(T(30), lambda a, b: words(a, b, ["A World Cup winner", "at 20."], hi=("at 20.",), vid="young_20yo", vin=120, size=120))
    # ---------------- 2: TALENT vs CONSISTENCY
    at(T(31), lambda a, b: chapter(a, b, 2, "Talent vs Consistency", "2008", vid="young_rohit_edit", vin=10))
    at(T(32), lambda a, b: vfull("young_rohit_edit", a, b, 2.0, tag="TALENT. TIMING. RANGE."))
    at(T(33), lambda a, b: vfull("young_rohit_edit", a, b, 34.0, tag="BRILLIANT ONE DAY. STRUGGLING THE NEXT."))
    at(T(34), lambda a, b: listing(a, b, ["Middle order", "Opening experiments", "Dropped from the XI"], title="TEAM MANAGEMENT",
                                   times=[T(34, 1.0), T(34, 3.6), T(34, 6.5)], vid="young_rohit_edit", vin=20))
    at(T(35), lambda a, b: stat(a, b, "2011", "A World Cup at home", img="dhoni_rohit_caps"))
    at(T(36), lambda a, b: listing(a, b, ["Sachin Tendulkar", "Virender Sehwag", "Gautam Gambhir", "Virat Kohli", "Rohit Sharma"],
                                   title="2011 WORLD CUP SQUAD", times=[T(36, 0.2), T(36, 0.6), T(36, 1.0), T(36, 1.4), T(36, 2.2)],
                                   strike=False, mark="\u2014"))
    at(T(36, 3.4), lambda a, b: words(a, b, ["NOT IN", "THE SQUAD."], hi=("THE SQUAD.",), size=170))
    at(T(37), lambda a, b: vcard("young_20yo", a, b, 92.0, "right", head="A World Cup winner in 2007.", sub="Left out at home in 2011."))
    at(T(38), lambda a, b: words(a, b, ["India: world champions.", "Rohit: watching."], hi=("watching.",), size=110))
    at(T(39), lambda a, b: words(a, b, ["Talent is not enough.", "You prove it again", "and again."], hi=("again",), size=100))
    # ---------------- 3: THE OPENER
    at(T(40), lambda a, b: chapter(a, b, 3, "The Opener", "2013", img="dhoni_rohit_hug"))
    at(T(41), lambda a, b: P("dhoni_rohit_caps", a, b, "right", tag="CHAMPIONS TROPHY 2013", head="Dhoni's big decision"))
    at(T(42), lambda a, b: words(a, b, ["MIDDLE ORDER", "\u2192 OPENER"], hi=("\u2192 OPENER",), img="dhoni_rohit_hug", size=130))
    at(T(43), lambda a, b: P("dhoni_rohit_hug", a, b, "left", head="A huge gamble", sub="He was known for being inconsistent."))
    at(T(44), lambda a, b: vcard("knock_264", a, b, 3.0, "right", head="The game changed"))
    at(T(45), lambda a, b: listing(a, b, ["Field restrictions in the powerplay", "Time to build an innings", "Freedom to play his natural game"],
                                   title="WHY OPENING WORKED", times=[T(45, 0.4), T(45, 3.6), T(45, 7.0)], vid="knock_264", vin=12))
    at(T(46), lambda a, b: stat(a, b, "2013", "Champions Trophy won", sub="Opening with Shikhar Dhawan", img="dhoni_rohit_caps", side="right"))
    at(T(47), lambda a, b: words(a, b, ["The real", "transformation\u2026"], hi=("transformation\u2026",), size=130))
    at(T(48), lambda a, b: stat(a, b, "209", "vs Australia, Bengaluru 2013", sub="His first ODI double hundred"))
    at(T(49), lambda a, b: stat(a, b, "264", "vs Sri Lanka, Kolkata 2014", sub="Still the highest score in ODI history", vid="knock_264", vin=25))
    at(T(50), lambda a, b: stat(a, b, "208*", "vs Sri Lanka, Mohali 2017", vid="rohit_ritika", vin=16))
    at(T(51), lambda a, b: stat(a, b, "3", "ODI double hundreds", sub="A record that is incredibly hard to break", size=360))
    at(T(53), lambda a, b: P("rohit_wc19_shot", a, b, "right", head="Not just big scores"))
    at(T(54), lambda a, b: P("rohit_wc19_six_pak", a, b, "left", tag="2019 WORLD CUP", head="A tournament for history"))
    at(T(55), lambda a, b: stat(a, b, "5", "centuries in one World Cup", img="rohit_wc19_ton_raise", size=360))
    at(T(56), lambda a, b: P("rohit_wc19_ton_flags", a, b, "left", head="Nobody had ever done it", sub="Most hundreds in a single World Cup."))
    at(T(57), lambda a, b: stat(a, b, "648", "runs at the 2019 World Cup", img="rohit_wc19_ton_sa"))
    at(T(58), lambda a, b: words(a, b, ["One more challenge\u2026"], size=110))
    at(T(59), lambda a, b: words(a, b, ["TEST CRICKET."], hi=("TEST CRICKET.",), size=180))
    at(T(60), lambda a, b: words(a, b, ["White-ball star.", "Test spot? Not secure."], hi=("Not secure.",), size=100))
    at(T(61), lambda a, b: listing(a, b, ["A chance in the middle order", "Injuries", "Questions over his form"], title="IN AND OUT",
                                   times=[T(61, 0.3), T(61, 2.6), T(61, 5.4)]))
    at(T(62), lambda a, b: stat(a, b, "2019", "Opening in Tests", sub="vs South Africa, Visakhapatnam"))
    at(T(63), lambda a, b: stat(a, b, "176 & 127", "A hundred in both innings", sub="His first Test as an opener", size=200))
    at(T(64), lambda a, b: words(a, b, ["Not just a", "white-ball specialist."], hi=("white-ball specialist.",), size=110))
    # ---------------- 4: THE CAPTAIN
    at(T(66), lambda a, b: chapter(a, b, 4, "The Captain", "2013", vid="mi_5_trophies", vin=0))
    at(T(67), lambda a, b: P("rohit_mi_bat_raise", a, b, "right", head="A new chapter: captaincy", size=68))
    at(T(68), lambda a, b: vfull("mi_5_trophies", a, b, 0.0, tag="MUMBAI INDIANS CAPTAIN, 2013"))
    at(T(69), lambda a, b: vfull("mi_throne_king", a, b, 2.0, tag="FIRST IPL TITLE, THE SAME YEAR"))
    at(T(70), lambda a, b: years_row(a, b, ["2013", "2015", "2017", "2019", "2020"], [T(70, 0.1), T(70, 1.2), T(70, 2.2), T(70, 3.2), T(70, 4.4)],
                                     "IPL TITLES AS CAPTAIN", vid="mi_5_trophies", vin=3))
    at(T(71), lambda a, b: stat(a, b, "5", "IPL titles", sub="Joint-most by any captain", vid="mi_throne_king", vin=8, size=360))
    at(T(73), lambda a, b: words(a, b, ["Not just star players."], size=110))
    at(T(74), lambda a, b: P("rohit_captain_point", a, b, "right", tag="HIS STYLE", head="Calm. Backs his players.", sub="Trusts the ones other teams would not."))
    at(T(76), lambda a, b: listing(a, b, ["Jasprit Bumrah", "Hardik Pandya", "Suryakumar Yadav"], title="GREW UP AT MI",
                                   times=[T(76, 0.2), T(76, 1.4), T(76, 2.6)], img="hardik_mi_fist"))
    at(T(77), lambda a, b: P("rohit_mi_45_back", a, b, "left", head="Team first"))
    at(T(78), lambda a, b: P("kohli_rohit_asiacup22", a, b, "right", head="India captain"))
    at(T(79), lambda a, b: vfull("asiacup18_final", a, b, 133.0, tag="ASIA CUP 2018"))
    at(T(80), lambda a, b: P("rohit_asiacup22_trophy", a, b, "right", tag="2022", head="Full-time India captain"))
    at(T(81), lambda a, b: words(a, b, ["A different vision."], size=120))
    at(T(82), lambda a, b: words(a, b, ["FEARLESS."], hi=("FEARLESS.",), vid="wc23_final_out", vin=10, size=200))
    at(T(83), lambda a, b: vcard("wc23_final_out", a, b, 8.0, "right", head="Pressure from ball 1", sub="Not saving wickets for the end.", box=(760, 760)))
    at(T(84), lambda a, b: stat(a, b, "2023", "World Cup at home", img="rohit_captain_point"))
    at(T(85), lambda a, b: vcard("wc23_final_out", a, b, 12.0, "left", head="Fast starts", sub="The captain leading from the front.", box=(760, 760)))
    at(T(86), lambda a, b: stat(a, b, "10", "wins in a row", sub="2023 World Cup", size=360))
    at(T(87), lambda a, b: P("asiacup23_trophy", a, b, "right", head="Dominant everywhere", sub="Batting. Bowling. Fielding."))
    # ---------------- 5: AHMEDABAD
    at(T(89), lambda a, b: chapter(a, b, 5, "19 November 2023", "AHD", vid="ahmedabad_dejected", vin=0))
    at(T(90), lambda a, b: words(a, b, ["AHMEDABAD."], size=190, vid="wc23_final_out", vin=0))
    at(T(91), lambda a, b: vcard("wc23_final_out", a, b, 0.0, "center", box=(880, 880)))
    at(T(93), lambda a, b: vcard("wc23_final_out", a, b, 26.0, "right", head="Australia win the final", box=(760, 760)))
    at(T(94), lambda a, b: stat(a, b, "47", "off 31 balls in the final", vid="wc23_final_out", vin=14))
    at(T(95), lambda a, b: vfull("ahmedabad_dejected", a, b, 0.0))
    at(T(96, 5.0), lambda a, b: vfull("ahmedabad_dejected", a, b, 12.0))
    at(T(97), lambda a, b: vfull("ahmedabad_dejected", a, b, 24.0, tag="SO CLOSE"))
    at(T(98), lambda a, b: subscribe(a, b, "Records are only half the story.", "Subscribe. The most unexpected chapter is still to come."))
    # ---------------- 6: THE SNUB
    at(T(100), lambda a, b: chapter(a, b, 6, "The Snub", "2024", img="hardik_mi_unveil"))
    at(T(101), lambda a, b: P("hardik_mi_unveil", a, b, "right", tag="DECEMBER 2023", head="Hardik Pandya named MI captain", size=66))
    at(T(102), lambda a, b: P("rohit_mi_45_back", a, b, "left", head="5 titles. No longer captain."))
    at(T(103), lambda a, b: words(a, b, ["Fans divided."], hi=("divided.",), img="hardik_mi_fist", size=150))
    at(T(105), lambda a, b: P("rohit_mi_bat_raise", a, b, "right", tag="IPL 2024", head="Wankhede", sub="The home crowd turned uncomfortable."))
    at(T(107), lambda a, b: P("dhoni_rohit_ipl_toss", a, b, "left", head="No noise. Just cricket."))
    # ---------------- 7: BARBADOS
    at(T(108), lambda a, b: chapter(a, b, 7, "Barbados", "2024", vid="barbados_interview", vin=4))
    at(T(109), lambda a, b: words(a, b, ["One more shot at", "a World Cup."], hi=("a World Cup.",), size=120))
    at(T(110), lambda a, b: P("rohit_92_grid", a, b, "left", head="Aggressive from ball 1", box=(860, 820)))
    at(T(111), lambda a, b: stat(a, b, "92", "off 41 balls vs Australia", img="rohit_92_grid", size=340))
    at(T(112), lambda a, b: words(a, b, ["Semi-final vs England.", "Rohit delivers again."], hi=("again.",), size=110))
    at(T(113), lambda a, b: vcard("barbados_interview", a, b, 0.0, "right", tag="FINAL vs SOUTH AFRICA", head="Barbados", box=(560, 860)))
    at(T(115), lambda a, b: words(a, b, ["The chance he missed", "in Ahmedabad."], hi=("Ahmedabad.",), vid="ahmedabad_dejected", vin=18, size=110))
    at(T(116), lambda a, b: vcard("barbados_interview", a, b, 4.0, "left", tag="29 JUNE 2024", head="T20 World Cup champions", box=(560, 860)))
    at(T(117), lambda a, b: vcard("barbados_interview", a, b, 30.0, "right", head="Goodbye, T20Is", sub="Retired with the trophy.", box=(560, 860)))
    at(T(118), lambda a, b: vcard("barbados_interview", a, b, 36.0, "left", head="Where it started.", sub="Where it ended. With a World Cup.", box=(560, 860)))
    # ---------------- 8: THE FALL
    at(T(119), lambda a, b: chapter(a, b, 8, "The Fall", "2025", vid="nz_pune_2024", vin=0))
    at(T(120), lambda a, b: vfull("nz_pune_2024", a, b, 3.0, tag="INDIA vs NEW ZEALAND, 2024"))
    at(T(121), lambda a, b: stat(a, b, "0\u20133", "at home vs New Zealand", sub="A historic low", vid="nz_pune_2024", vin=36))
    at(T(122), lambda a, b: vfull("nz_pune_2024", a, b, 27.0, tag="QUESTIONS OVER THE CAPTAIN"))
    at(T(123), lambda a, b: P("rohit_sydney_balcony", a, b, "right", tag="AUSTRALIA 2024\u201325", head="Form deserted him"))
    at(T(124), lambda a, b: P("rohit_sydney_bench", a, b, "left", tag="SYDNEY TEST", head="He left himself out"))
    at(T(125), lambda a, b: quote(a, b, "I have stood down from this Test, but I am not going anywhere.", "ROHIT SHARMA, JANUARY 2025", img="rohit_sydney_balcony", size=60))
    at(T(126), lambda a, b: words(a, b, ["The speculation grew."], size=120))
    at(T(127), lambda a, b: stat(a, b, "May 2025", "Retires from Test cricket", img="rohit_sydney_bench", size=128))
    at(T(128), lambda a, b: words(a, b, ["Goodbye to", "his second innings."], hi=("second innings.",), img="rohit_sydney_balcony", size=110))
    at(T(129), lambda a, b: P("gill_odi_captain_rohit_inset", a, b, "right", tag="OCTOBER 2025", head="Shubman Gill: new ODI captain", size=64))
    at(T(130), lambda a, b: P("gill_captain_graphic", a, b, "left", head="Rohit: senior player", box=(700, 820)))
    at(T(131), lambda a, b: words(a, b, ["Is this the end?"], hi=("end?",), size=150))
    at(T(132), lambda a, b: P("rohit_trophy_2025", a, b, "right", head="He answered with the bat"))
    at(T(133), lambda a, b: quote(a, b, "I'm enjoying my game since the last couple of years\u2026 since October, when I lost my captaincy.",
                                  "ROHIT SHARMA", img="rohit_ct25_potm", size=56))
    at(T(135), lambda a, b: words(a, b, ["\u201cI LOST", "MY CAPTAINCY.\u201d"], hi=("LOST",), size=150))
    at(T(136), lambda a, b: words(a, b, ["Not \u201cI left it.\u201d"], size=140, color="#9a9aa2"))
    at(T(137), lambda a, b: words(a, b, ["\u201cI LOST", "MY CAPTAINCY.\u201d"], hi=("LOST",), size=150))
    at(T(138), lambda a, b: P("rohit_ct25_potm", a, b, "right", head="The weight of one line", sub="From a captain who won India ICC trophies."))
    at(T(139), lambda a, b: P("rohit_captain_point", a, b, "left", head="All he wanted: to play"))
    # ---------------- 9: THE ANSWER
    at(T(140), lambda a, b: chapter(a, b, 9, "The Answer", "2025", img="rohit_trophy_2025"))
    at(T(141), lambda a, b: stat(a, b, "121*", "vs Australia, Sydney", sub="Never take Rohit lightly"))
    at(T(142), lambda a, b: P("rohit_ct25_potm", a, b, "right", tag="CHAMPIONS TROPHY 2025", head="Leading India again"))
    at(T(143), lambda a, b: stat(a, b, "76", "in the final vs New Zealand", sub="Player of the Match", img="rohit_ct25_potm", size=340))
    at(T(144), lambda a, b: listing(a, b, ["T20 World Cup 2024", "Champions Trophy 2025"], title="ICC TROPHIES AS CAPTAIN",
                                   times=[T(144, 0.4), T(144, 2.6)], img="rohit_trophy_2025", mark="&#127942;"))
    at(T(145), lambda a, b: chapter(a, b, 10, "Still Here", "2026", img="rohit_captain_point"))
    at(T(146), lambda a, b: P("rohit_captain_point", a, b, "right", tag="2026", head="Still in the conversation"))
    at(T(147), lambda a, b: listing(a, b, ["His future?", "His form?", "The 2027 World Cup?"], title="THE QUESTIONS",
                                   times=[T(147, 0.3), T(147, 2.8), T(147, 5.2)]))
    at(T(148), lambda a, b: P("rohit_trophy_2025", a, b, "right", head="Count him out", sub="At your own risk."))
    at(T(150), lambda a, b: chapter(a, b, 11, "Back to Mumbai", "2027", vid="mi_throne_king", vin=0))
    at(T(151), lambda a, b: stat(a, b, "9th", "Mumbai Indians in IPL 2026", img="rohit_mi_45_back"))
    at(T(152), lambda a, b: P("rohit_mi_bat_raise", a, b, "left", head="An unexpected situation"))
    at(T(153), lambda a, b: words(a, b, ["Built a dynasty.", "Removed as captain.", "Now they want him back."], hi=("back.",), vid="mi_5_trophies", vin=2, size=100))
    at(T(154), lambda a, b: words(a, b, ["IPL 2027.", "The call."], hi=("The call.",), img="rohit_mi_45_back", size=140))
    at(T(155), lambda a, b: quote(a, b, "I'm not prepared for this right now.", "ROHIT SHARMA", img="rohit_mi_45_back", size=72))
    at(T(156), lambda a, b: vfull("mi_5_trophies", a, b, 4.0, tag="5 TITLES. YEARS AS LEADER."))
    at(T(157), lambda a, b: P("rohit_mi_bat_raise", a, b, "right", tag="IPL 2027", head="Captaincy accepted"))
    at(T(158), lambda a, b: vfull("mi_throne_king", a, b, 8.0, tag="A NEW CHAPTER"))
    at(T(159), lambda a, b: versus(a, b, ("2027", "World Cup", "the race for a place"), ("MI", "Captain", "leading again"), img="rohit_captain_point"))
    at(T(160), lambda a, b: stat(a, b, "40", "Rohit's age in April 2027", size=380))
    at(T(161), lambda a, b: P("rohit_wc19_ton_raise", a, b, "right", head="Comebacks over age"))
    at(T(163), lambda a, b: words(a, b, ["The biggest challenge", "is still to come."], hi=("still to come.",), size=110))
    at(T(164), lambda a, b: stat(a, b, "2027", "ODI World Cup", sub="The final chapter, or one more comeback?", size=320))
    at(T(166), lambda a, b: subscribe(a, b, "Never underestimate Rohit Sharma.", "Subscribe. We'll cover every moment of this journey."))
    # ---------------- 12: LEGACY
    at(T(167), lambda a, b: chapter(a, b, 12, "Legacy", None, img="rohit_wc19_ton_flags"))
    at(T(168), lambda a, b: listing(a, b, ["ODI double centuries", "World Cup records", "IPL trophies", "Asia Cup", "T20 World Cup", "Champions Trophy"],
                                   title="WHAT HE WON", times=[T(168, 0.2), T(168, 1.6), T(168, 2.9), T(168, 4.0), T(168, 4.9), T(169, 0.1)],
                                   img="rohit_asiacup22_trophy", mark="&#10003;"))
    at(T(170), lambda a, b: listing(a, b, ["Left out of the 2011 World Cup", "Struggles in Test cricket", "Losing the 2023 World Cup final",
                                           "Losing the MI captaincy", "0\u20133 at home vs New Zealand", "Test retirement"],
                                   title="WHAT HE LOST", times=[T(170, 0.3), T(171, 0.1), T(171, 2.4), T(171, 4.6), T(171, 7.0), T(171, 10.2)],
                                   strike=True, mark="\u2715"))
    at(T(172), lambda a, b: versus(a, b, ("3", "MS Dhoni", "major ICC trophies"), ("2", "Rohit Sharma", "major ICC trophies"), img="dhoni_rohit_caps"))
    at(T(173), lambda a, b: P("dhoni_rohit_ipl_toss", a, b, "right", head="Dhoni's impact: extraordinary"))
    at(T(174), lambda a, b: P("dhoni_rohit_hug", a, b, "left", head="But look through a different lens"))
    at(T(176), lambda a, b: listing(a, b, ["Middle-order batter \u2192 world-class opener", "Inconsistent \u2192 one of the greatest ODI batters",
                                           "Franchise captain \u2192 ICC trophy-winning captain", "Lost the captaincy \u2192 kept going"],
                                   title="HE REBUILT HIMSELF", times=[T(177), T(178), T(179), T(180)], mark="\u2192"))
    at(T(181), lambda a, b: words(a, b, ["Greatest captain? A debate.", "His resilience? No debate."], hi=("No debate.",), img="rohit_wc19_ton_raise", size=96))
    at(T(182), lambda a, b: vcard("barbados_interview", a, b, 26.0, "right", head="Every time they wrote him off", sub="A new chapter.", box=(560, 860)))
    at(T(183), lambda a, b: words(a, b, ["Greatness is not never falling."], size=100))
    at(T(184), lambda a, b: words(a, b, ["It is how many times", "you get back up."], hi=("get back up.",), size=120))
    at(T(185), lambda a, b: P("rohit_asiacup22_trophy", a, b, "right", head="Rohit has shown it, again and again"))
    at(T(186), lambda a, b: versus(a, b, ("RECORDS", "the batter", "3 double tons, 264"), ("TROPHIES", "the captain", "5 IPL, 2 ICC"), img="rohit_wc19_ton_flags"))
    at(T(188), lambda a, b: versus(a, b, ("DHONI", "", "?"), ("ROHIT", "", "?"), img="dhoni_rohit_caps"))
    at(T(189), lambda a, b: words(a, b, ["Tell us in the comments."], hi=("comments.",), size=120))
    at(T(190), lambda a, b: subscribe(a, b, "The stories behind the records.", "Subscribe to The Cricket Lounge."))
    at(T(191), lambda a, b: words(a, b, ["Records are remembered.", "Stories make legends."], hi=("legends.",), img="rohit_wc19_ton_raise", size=110))
    return sc


def chunk_bounds(sc, target=150.0):
    starts = [t for t, _ in sc]
    bounds, last = [0.0], 0.0
    for t in starts[1:]:
        if t - last >= target:
            bounds.append(t)
            last = t
    if TOTAL - bounds[-1] < 40 and len(bounds) > 1:
        bounds.pop()
    return bounds + [TOTAL]


FONTS = {400: "Regular", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
FONT_CSS = "".join(f'@font-face{{font-family:"IDisp";font-weight:{w};font-style:{st};src:url(../media/InterDisplay-{n}{"Italic" if st == "italic" else ""}.otf)}}'
                   for w, n in FONTS.items() for st in ("normal", "italic"))

CSS = FONT_CSS + f"""
html,body{{margin:0;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#0d0e10;font-family:"IDisp",system-ui,sans-serif;color:#fff}}
#cam{{position:absolute;inset:-20px;transform-origin:50% 50%}}
#world{{position:absolute;inset:20px}}
.layer{{position:absolute;inset:0}}
.stagebg{{position:absolute;inset:0;background:radial-gradient(90% 90% at 50% 40%,#1a1b1f 0%,#0d0e10 70%)}}
.bgpic{{position:absolute;inset:-40px;width:calc(100% + 80px);height:calc(100% + 80px);object-fit:cover;filter:blur(26px) saturate(.7) brightness(.8)}}
.gridbg{{position:absolute;inset:-140px;background-image:linear-gradient(rgba(255,255,255,.035) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.035) 2px,transparent 2px);background-size:120px 120px}}
.glow{{position:absolute;inset:0;background:radial-gradient(40% 50% at 18% 30%,rgba(254,222,92,.07),rgba(0,0,0,0) 70%)}}
.vig{{position:absolute;inset:0;background:radial-gradient(120% 100% at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.6) 100%)}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.45) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 72%,rgba(0,0,0,.55) 100%)}}
.grain{{position:absolute;inset:-60px;background:url(../media/grain.png);opacity:.06;mix-blend-mode:overlay;z-index:880;pointer-events:none}}
.card{{position:absolute;border-radius:18px;overflow:hidden;box-shadow:0 40px 110px rgba(0,0,0,.75),0 0 0 2px rgba(255,255,255,.08);background:#111}}
.cin{{position:absolute;inset:0}}
.cbar{{position:absolute;left:0;top:0;bottom:0;width:8px;background:{Y}}}
.tblock{{position:absolute}}
.tag{{display:inline-block;padding:9px 18px;border-radius:10px;background:{Y};color:#111;font-size:24px;font-weight:900;letter-spacing:.12em;margin-bottom:22px;white-space:nowrap}}
.head{{font-weight:900;letter-spacing:-0.03em;line-height:1.04;color:#fff;text-shadow:0 8px 40px rgba(0,0,0,.5)}}
.sub{{margin-top:22px;font-size:32px;font-weight:600;line-height:1.3;color:rgba(255,255,255,.72)}}
.credit{{position:absolute;right:44px;top:92px;font-size:15px;font-weight:700;letter-spacing:.16em;color:rgba(255,255,255,.6);text-shadow:0 2px 8px rgba(0,0,0,.8)}}
.ftag{{position:absolute;left:44px;top:92px;padding:9px 18px;border-radius:10px;background:{Y};color:#111;font-size:22px;font-weight:900;letter-spacing:.12em;white-space:nowrap}}
.statbox{{position:absolute;top:50%;transform:translateY(-58%)}}
.big{{font-weight:900;line-height:.92;letter-spacing:-0.04em;text-shadow:0 16px 60px rgba(0,0,0,.5);white-space:nowrap}}
.blab{{margin-top:22px;font-size:44px;font-weight:800;color:#fff;letter-spacing:-0.01em}}
.bsub{{margin-top:12px;font-size:30px;font-weight:600;color:rgba(255,255,255,.65)}}
.wbox{{position:absolute;left:120px;right:120px;top:50%;transform:translateY(-58%);text-align:center;font-weight:900;letter-spacing:-0.035em;line-height:1.02}}
.wl{{overflow:hidden;padding:0 .05em .08em}}
.wl span{{display:inline-block;text-shadow:0 10px 50px rgba(0,0,0,.5)}}
.chbox{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:60px}}
.chyear{{position:absolute;left:0;right:0;top:50%;transform:translateY(-58%);text-align:center;font-size:440px;font-weight:900;letter-spacing:-0.05em;color:transparent;-webkit-text-stroke:2px rgba(254,222,92,.22);line-height:1}}
.chnum{{position:relative;font-size:28px;font-weight:800;letter-spacing:.32em;color:{Y}}}
.chline{{position:relative;width:120px;height:4px;background:{Y};margin:24px 0 26px;transform-origin:center}}
.chtitle{{position:relative;overflow:hidden;font-size:118px;font-weight:900;letter-spacing:-0.035em;line-height:1.05;padding:0 .05em .08em}}
.chtitle span{{display:inline-block}}
.qbox{{position:absolute;top:50%;transform:translateY(-55%)}}
.qm{{font-size:260px;line-height:.6;font-weight:900;color:{Y};height:120px;transform-origin:left top}}
.qt{{font-weight:800;font-style:italic;letter-spacing:-0.02em;line-height:1.12;color:#fff}}
.qw{{margin-top:30px;font-size:24px;font-weight:800;letter-spacing:.16em;color:rgba(255,255,255,.6)}}
.lbox{{position:absolute;left:240px;right:240px;top:50%;transform:translateY(-56%)}}
.li{{position:relative;display:flex;align-items:center;gap:26px;font-size:58px;font-weight:800;letter-spacing:-0.02em;margin-bottom:18px;width:fit-content}}
.lm{{color:{Y};width:60px;text-align:center}}
.lx{{position:absolute;left:80px;right:-10px;top:52%;height:6px;background:#e5484d;transform-origin:left}}
.yrow{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:60px}}
.yrw{{display:flex;gap:34px}}
.yc{{width:250px;height:250px;border-radius:26px;background:rgba(254,222,92,.12);box-shadow:inset 0 0 0 3px {Y};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px}}
.yc i{{font-style:normal;font-size:80px}}
.yc span{{font-size:66px;font-weight:900;color:{Y};letter-spacing:-0.02em}}
.ylab2{{margin-top:44px;font-size:34px;font-weight:800;letter-spacing:.22em;color:#fff}}
.vbox{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:90px;padding-bottom:70px}}
.vcol{{width:620px;text-align:center}}
.vnum{{font-size:200px;font-weight:900;color:{Y};letter-spacing:-0.04em;line-height:1}}
.vname{{margin-top:16px;font-size:54px;font-weight:900}}
.vsub{{margin-top:8px;font-size:30px;font-weight:600;color:rgba(255,255,255,.65)}}
.vdiv{{width:120px;height:120px;border-radius:50%;background:#fff;color:#111;display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900}}
.sbox2{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:70px}}
.slogo{{width:560px;margin-bottom:30px}}
.sline{{font-size:62px;font-weight:900;letter-spacing:-0.02em;text-align:center;max-width:1500px}}
.ssub{{margin-top:16px;font-size:32px;font-weight:600;color:rgba(255,255,255,.7);text-align:center}}
.sbtn{{margin-top:40px;padding:20px 54px;border-radius:14px;background:#e62117;color:#fff;font-size:36px;font-weight:900;letter-spacing:.08em}}
.sbell{{position:absolute;left:calc(50% + 230px);bottom:calc(50% - 190px);font-size:56px}}
.subt{{position:absolute;left:0;right:0;bottom:44px;text-align:center}}
.subt span{{display:inline-block;max-width:1500px;padding:7px 18px;border-radius:8px;background:rgba(10,10,12,.62);color:#fff;font-size:31px;font-weight:600;line-height:1.3}}
.brand{{position:absolute;right:40px;top:30px;z-index:950;opacity:.95}}
.brand img{{width:210px}}
.follow{{position:absolute;left:44px;top:36px;z-index:950;display:flex;align-items:center;gap:10px;font-size:20px;font-weight:600;color:rgba(255,255,255,.78);text-shadow:0 2px 8px rgba(0,0,0,.8)}}
.follow i{{width:9px;height:9px;border-radius:50%;background:{Y};box-shadow:0 0 10px {Y}}}
"""


def end_card(t0, t1):
    subscribe(t0, t1, "Thanks for watching.", "Subscribe for more cricket stories.")


def page(c0, c1):
    dur = round(c1 - c0, 3)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-width="{W}" data-height="{H}" data-fps="{FPS}" data-duration="{dur}">
<div id="cam"><div id="world">
{chr(10).join(els)}
</div></div>
<div class="grain" id="grainTop"></div>
<div class="follow"><i></i>True cricket fan? Subscribe to theCricketLounge</div>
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
    shutil.copy(os.path.join(HERE, "..", "kohlitons_reel", "assets", "grain.png"), os.path.join(MEDIA, "grain.png"))
    shutil.copy(os.path.join(HERE, "..", "kohli_countdown", "assets", "logo.png"), os.path.join(MEDIA, "logo.png"))
    for w, n in FONTS.items():
        for it in ("", "Italic"):
            f = f"InterDisplay-{n}{it}.otf".replace("RegularItalic", "Italic")
            shutil.copy(f"/usr/share/fonts/opentype/inter/{f}", os.path.join(MEDIA, f"InterDisplay-{n}{it}.otf"))
    sc = scenes()
    sc.append((round(TL["duration"] + 0.2, 3), lambda a, b: end_card(a, b)))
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
        for j, (t, f) in enumerate(sc):
            t1 = sc[j + 1][0] if j + 1 < len(sc) else TOTAL
            if c0 <= t < c1:
                f(t, min(t1, c1))
        subtitles(c0, c1)
        anim(f'tl.fromTo("#cam",{{scale:1.0,x:-4}},{{scale:1.012,x:4,duration:4.0,ease:"sine.inOut",repeat:{int((c1 - c0) / 4) + 1},yoyo:true}},0)')
        anim(f'tl.fromTo("#grainTop",{{x:0,y:0}},{{x:-48,y:-36,duration:{c1 - c0:.2f},ease:"steps({int((c1 - c0) * 12)})"}},0)')
        d = os.path.join(HF, f"c{k}")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w") as fh:
            fh.write(page(c0, c1))
        chunks.append([round(c0, 3), round(c1, 3)])
        print(f"chunk {k}: {c0:7.2f}-{c1:7.2f}  {len(els)} layers")
    json.dump({"total": TOTAL, "events": sorted(events)}, open(os.path.join(HERE, "out", "events.json"), "w"))
    json.dump(chunks, open(os.path.join(HERE, "out", "chunks.json"), "w"))
    print(f"doc {TOTAL:.1f}s, {len(sc)} scenes, {len(chunks)} chunks, {len(events)} sfx")


if __name__ == "__main__":
    build()
