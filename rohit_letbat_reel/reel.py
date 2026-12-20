#!/usr/bin/env python3
"""Rohit reel "Let the man bat" (rohit_letbat_reel) — 9:16 HyperFrames composition.

    python3 reel.py  ->  hf/index.html (+ hf/media/) and out/events.json (SFX cues for soundtrack.py)

Every picture is a large rounded card (photos are low-res, so they are never shown above 2x their original size)
over a blurred, darkened copy of itself. Each card enters with a soft rise, then keeps moving (alternating slow
push-in / pull-out with a drift), and hands over to the next one every 2-4 s. Nothing is repeated. The struggle
section is black-and-white; colour comes back on "But Rohit didn't need to remind his fans". Small clean
subtitles in the lower third, the follow line always on, logo top right, a credit under every picture.
Everything is timed off out/timeline.json (build_vo.py), so a new voice take re-times the edit.
"""
import html
import json
import os
import re
import shutil

from PIL import Image

from shots import CLIPS, CREDITS, PHOTO_CREDIT, SHOTS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "hf")
MEDIA = os.path.join(OUT, "media")
W, H, FPS = 1080, 1920, 30
Y = "#FEDE5C"
TL = json.load(open(os.path.join(HERE, "out", "timeline.json")))
LINE = {ln["id"]: ln for ln in TL["lines"]}
END_CARD = 2.6
TOTAL = round(TL["duration"] + END_CARD, 2)
FACES = json.load(open(os.path.join(HERE, "..", "rohit_doc", "assets", "faces.json")))
FACES["hi/rohit_crown"] = [[0.44, 0.36, 0.17, 0.2]]
XFADE = 0.42  # outgoing card overlaps the incoming one by this much
TOP, BOT = 330, 1350  # card area (captions from 1400, follow line 1594)

os.makedirs(MEDIA, exist_ok=True)
els, js, events = [], [], []
_n, _z = [0], [10]


def nid(p):
    _n[0] += 1
    return f"{p}{_n[0]}"


def z():
    _z[0] += 1
    return _z[0]


def ca(start, dur):
    return f'data-start="{round(start, 3)}" data-duration="{round(dur, 3)}"'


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


def t_at(a):
    if isinstance(a, tuple):
        ln = LINE[a[0]]
        return round(ln["start"] + (ln["end"] - ln["start"]) * a[1], 3)
    return LINE[a]["start"] if a != "h1" else 0.0


def focus(key):
    fs = FACES.get(key) or []
    if not fs:
        return 0.5, 0.35
    x, y, w, h = max(fs, key=lambda f: f[2] * f[3])
    return x + w / 2, y + h / 2


# ----------------------------------------------------------------------------- one shot

def shot(k, start, dur, kind, src, o):
    bw = o.get("bw")
    big = o.get("big")
    if kind == "ph":
        path = os.path.join(HERE, "assets", "hi", src + ".png")
        with Image.open(path) as im:
            iw, ih = im.size
        ow = iw / 2  # hi = 2x EDSR of the original
        fx, fy = focus("hi/" + src)
        credit = CREDITS.get(src, PHOTO_CREDIT)
    else:
        path = os.path.join(HERE, "clips", src + ".mp4")
        with Image.open(os.path.join(HERE, "clips", src + "_f.png")) as im:
            iw, ih = im.size
        ow = iw
        fx, fy = 0.5, 0.4
        credit = CLIPS[src][3]
    oh = ih * ow / iw
    cap = (BOT - 720) if big else (BOT - TOP)
    # as big as possible inside 1000 x cap, never above 1.75x the original (the slow push adds up to 1.14x more)
    s_ = min(1.75, max(1000 / ow, cap / oh))
    cw, ch = min(1000, ow * s_), min(cap, oh * s_)
    top = (BOT - ch) if big else max(TOP, (TOP + BOT) / 2 - ch / 2 - 20)
    left = (W - cw) / 2
    dw, dh = ow * s_, oh * s_
    px = 0.5 if dw <= cw + 1 else min(1, max(0, (cw / 2 - fx * dw) / (cw - dw)))
    py = 0.5 if dh <= ch + 1 else min(1, max(0, (ch / 2 - fy * dh) / (ch - dh)))
    end = dur + XFADE
    grey = "grayscale(1) contrast(1.12) brightness(.92)" if bw else "none"

    # background: blurred copy, slow drift
    b = nid("bg")
    add(f'<div id="{b}" class="clip" {ca(start, end)} style="position:absolute;inset:0;z-index:{z()};overflow:hidden">'
        f'<img id="{b}i" src="{media(os.path.join(HERE, "assets", "fill", src + ".jpg"))}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:{grey}"></div>')
    anim(f'tl.fromTo("#{b}",{{opacity:0}},{{opacity:1,duration:{XFADE},ease:"none"}},{start})')
    anim(f'tl.fromTo("#{b}i",{{scale:1.18,x:{-30 if k % 2 else 30}}},{{scale:1.05,x:0,duration:{end},ease:"none"}},{start})')

    # the card
    c = nid("cd")
    if kind == "ph":
        inner = (f'<img src="{media(path)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;'
                 f'object-position:{px * 100:.1f}% {py * 100:.1f}%">')
    else:
        inner = (f'<video class="clip" src="{media(path)}" muted playsinline {ca(start, end)} data-media-start="0" '
                 f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{px * 100:.1f}% {py * 100:.1f}%"></video>')
    add(f'<div id="{c}" class="clip card" {ca(start, end)} style="left:{left:.0f}px;top:{top:.0f}px;width:{cw:.0f}px;height:{ch:.0f}px;z-index:{z()}">'
        f'<div id="{c}m" class="cm" style="transform-origin:{fx * 100:.0f}% {fy * 100:.0f}%;filter:{grey}">{inner}</div>'
        f'<div class="edge"></div></div>')
    cr = nid("cr")
    add(f'<div id="{cr}" class="clip credit" {ca(start, end)} style="left:{left:.0f}px;width:{cw:.0f}px;top:{top + ch + 12:.0f}px;z-index:{z()}">{html.escape(credit)}</div>')
    # entrance: a soft rise out of a blur; exit: drift up and fade under the next card
    anim(f'tl.fromTo("#{c}",{{y:80,scale:.93,opacity:0,filter:"blur(14px)"}},{{y:0,scale:1,opacity:1,filter:"blur(0px)",duration:0.55,ease:"power3.out"}},{start})')
    anim(f'tl.to("#{c}",{{y:-50,scale:1.03,opacity:0,duration:{XFADE},ease:"power1.in"}},{start + dur})')
    anim(f'tl.fromTo("#{cr}",{{opacity:0}},{{opacity:1,duration:0.4}},{start + 0.3})')
    anim(f'tl.to("#{cr}",{{opacity:0,duration:0.25}},{start + dur})')
    # inside the card the picture never stops: alternate push-in / pull-out, with a little drift
    zin = k % 2 == 0
    s0, s1 = (1.0, 1.14) if zin else (1.14, 1.0)
    dx = (-1) ** k * 18
    anim(f'tl.fromTo("#{c}m",{{scale:{s0},x:{-dx}}},{{scale:{s1},x:{dx},duration:{end},ease:"sine.inOut"}},{start})')
    if o.get("tocolor"):
        anim(f'tl.to(["#{c}m","#{b}i"],{{filter:"grayscale(0) contrast(1) brightness(1)",duration:{dur * 0.8},ease:"power1.inOut"}},{start + 0.3})')
    if o.get("leak"):
        leak(start)
    if big:
        bigtext(big, o.get("sub"), start, dur)
    cue(start - 0.05, "whoosh", 0.5 if not bw else 0.35)


def leak(t):
    i = nid("lk")
    add(f'<div id="{i}" class="clip leak" {ca(t - 0.1, 1.2)} style="z-index:{z() + 300}"></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,x:-260}},{{opacity:.9,x:0,duration:0.35,ease:"power2.out"}},{t - 0.1})')
    anim(f'tl.to("#{i}",{{opacity:0,x:260,duration:0.75,ease:"power2.in"}},{t + 0.25})')


def bigtext(txt, sub, start, dur):
    i = nid("bt")
    size = 300 if len(txt) <= 4 else 104
    sb = f'<div class="bsub" id="{i}s">{html.escape(sub)}</div>' if sub else ""
    add(f'<div id="{i}" class="clip big" {ca(start, dur + XFADE)} style="z-index:{z() + 200};top:{TOP + 10}px;height:{720 - TOP - 20}px">'
        f'<div id="{i}t" style="font-size:{size}px">{html.escape(txt)}</div>{sb}</div>')
    cue(start + 0.05, "impact", 0.8)
    anim(f'tl.fromTo("#{i}t",{{scale:1.3,opacity:0,filter:"blur(16px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{start + 0.05})')
    anim(f'tl.fromTo("#{i}t",{{y:0}},{{y:-14,duration:{dur},ease:"none"}},{start})')
    if sub:
        anim(f'tl.fromTo("#{i}s",{{opacity:0,letterSpacing:"0.6em"}},{{opacity:1,letterSpacing:"0.32em",duration:0.7,ease:"power2.out"}},{start + 0.35})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:{XFADE}}},{start + dur})')


# ----------------------------------------------------------------------------- captions

def captions():
    """Small clean subtitles: short phrases (<= 5 words, split at punctuation), the word being said turns yellow."""
    for ln in TL["lines"]:
        ws = ln["words"]
        groups, cur = [], []
        for w in ws:
            cur.append(w)
            if len(cur) >= 5 or re.search(r"[,.?!…]$", w[0]):
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        # avoid a 1-word tail
        if len(groups) > 1 and len(groups[-1]) == 1 and len(groups[-2]) < 6:
            tail = groups.pop()
            groups[-1] += tail
        for g, grp in enumerate(groups):
            t0 = grp[0][1]
            t1 = groups[g + 1][0][1] if g + 1 < len(groups) else ln["end"] + 0.12
            i = nid("cp")
            spans = "".join(f'<span id="{i}w{k}">{html.escape(w)}</span> ' for k, (w, _, _) in enumerate(grp))
            add(f'<div id="{i}" class="clip cap" {ca(t0, t1 - t0)}>{spans.strip()}</div>')
            anim(f'tl.fromTo("#{i}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.18,ease:"power2.out"}},{t0})')
            for k, (w, a, b) in enumerate(grp):
                num = any(ch.isdigit() for ch in w)
                anim(f'tl.set("#{i}w{k}",{{color:"{Y}"}},{a})')
                if not num:
                    anim(f'tl.set("#{i}w{k}",{{color:"#fff"}},{min(t1, b + 0.05)})')


# ----------------------------------------------------------------------------- the edit

def edit():
    ts = [t_at(a) for a, *_ in SHOTS] + [TL["duration"] + 0.05]
    for k, (a, kind, src, o) in enumerate(SHOTS):
        start, nxt = ts[k], ts[k + 1]
        dur = (TOTAL - start) if k == len(SHOTS) - 1 else nxt - start
        shot(k, start, dur, kind, src, o)
    # end card over the last shot
    t = TL["duration"] + 0.05
    i = nid("end")
    add(f'<div id="{i}" class="clip endc" {ca(t, TOTAL - t)} style="z-index:{z() + 600}">'
        f'<img src="media/logo.png" style="width:520px"><div class="e2">Follow for more cricket stories</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.5}},{t})')
    anim(f'tl.fromTo("#{i} img",{{scale:.9}},{{scale:1,duration:{TOTAL - t},ease:"power2.out"}},{t})')
    cue(t, "soft", 0.7)
    # always-on follow line
    f = nid("fl")
    add(f'<div id="{f}" class="clip ctl" {ca(0, TOTAL)}><i></i>If you\'re a true cricket fan, you must follow this page</div>')


FONTS = {600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
FONT_CSS = "".join(f'@font-face{{font-family:"IDisp";font-weight:{w};src:url(media/InterDisplay-{n}.otf)}}' for w, n in FONTS.items())
CSS = FONT_CSS + f"""
html,body{{margin:0;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#0b0b0c;font-family:"IDisp",system-ui,sans-serif}}
#cam{{position:absolute;inset:0;transform-origin:50% 45%}}
.card{{position:absolute;border-radius:30px;overflow:hidden;background:#111;box-shadow:0 40px 90px rgba(0,0,0,.65),0 8px 24px rgba(0,0,0,.4)}}
.cm{{position:absolute;inset:0}}
.edge{{position:absolute;inset:0;border-radius:30px;box-shadow:inset 0 0 0 2px rgba(255,255,255,.14);pointer-events:none}}
.credit{{position:absolute;text-align:right;font:600 17px "IDisp";letter-spacing:.16em;color:rgba(255,255,255,.62);text-shadow:0 1px 6px rgba(0,0,0,.8)}}
.cap{{position:absolute;left:70px;right:70px;top:1408px;text-align:center;font:800 50px/1.22 "IDisp";color:#fff;letter-spacing:-0.01em;
  text-shadow:0 3px 14px rgba(0,0,0,.85),0 1px 2px rgba(0,0,0,.9);z-index:900}}
.ctl{{position:absolute;left:0;right:0;top:1594px;text-align:center;font:600 27px "IDisp";color:rgba(255,255,255,.92);letter-spacing:.01em;
  text-shadow:0 2px 10px rgba(0,0,0,.85);z-index:950}}
.ctl i{{display:inline-block;width:8px;height:8px;border-radius:50%;background:{Y};margin-right:12px;vertical-align:middle;position:relative;top:-3px}}
.big{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;
  font-weight:900;color:{Y};letter-spacing:-0.04em;line-height:.95;text-shadow:0 10px 40px rgba(0,0,0,.6)}}
.bsub{{font:800 40px "IDisp";color:#fff;letter-spacing:.32em;margin-top:18px;padding-left:.32em}}
.leak{{position:absolute;inset:-300px;background:radial-gradient(38% 50% at 40% 45%,rgba(255,180,60,.8),rgba(254,222,92,.35) 45%,rgba(0,0,0,0) 72%);mix-blend-mode:screen;pointer-events:none}}
.endc{{position:absolute;inset:0;background:rgba(8,8,10,.86);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:30px}}
.endc .e2{{font:700 40px "IDisp";color:rgba(255,255,255,.85)}}
.brand{{position:absolute;right:52px;top:185px;z-index:950;opacity:.95}}
.brand img{{width:230px;filter:drop-shadow(0 2px 6px rgba(0,0,0,.6))}}
#grain{{position:absolute;inset:-60px;background:url(media/grain.png);opacity:.06;z-index:880;pointer-events:none;mix-blend-mode:overlay}}
.vig{{position:absolute;inset:0;background:radial-gradient(130% 85% at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.6) 100%);z-index:870;pointer-events:none}}
"""


def build():
    edit()
    captions()
    shutil.copy(os.path.join(HERE, "..", "doc_video", "node_modules", "gsap", "dist", "gsap.min.js"), os.path.join(OUT, "gsap.min.js"))
    shutil.copy(os.path.join(HERE, "..", "kohlitons_reel", "assets", "grain.png"), os.path.join(MEDIA, "grain.png"))
    shutil.copy(os.path.join(HERE, "..", "kohli_countdown", "assets", "logo.png"), os.path.join(MEDIA, "logo.png"))
    for w, n in FONTS.items():
        shutil.copy(f"/usr/share/fonts/opentype/inter/InterDisplay-{n}.otf", os.path.join(MEDIA, f"InterDisplay-{n}.otf"))
    # the camera breathes all the time
    anim(f'tl.fromTo("#cam",{{scale:1.0,rotation:-0.25}},{{scale:1.025,rotation:0.25,duration:3.4,ease:"sine.inOut",repeat:{int(TOTAL / 3.4) + 1},yoyo:true}},0)')
    anim(f'tl.fromTo("#grain",{{x:0,y:0}},{{x:-48,y:-36,duration:{TOTAL},ease:"steps({int(TOTAL * 12)})"}},0)')
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-width="{W}" data-height="{H}" data-fps="{FPS}" data-duration="{TOTAL}">
<div id="cam">
{chr(10).join(els)}
</div>
<div class="vig"></div><div id="grain"></div>
<div class="brand"><img src="media/logo.png"></div>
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
    print(f"reel {TOTAL:.1f}s, {len(SHOTS)} shots, {len(els)} layers, {len(events)} sfx cues")


if __name__ == "__main__":
    build()
