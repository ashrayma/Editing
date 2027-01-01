"""Editorial explainer engine (cream paper, serif type, photo cards, a camera that zooms in and out).

Style learnt from the user's reference (ref19/long/ref/ref_edit.mp4): lowercase serif lines with one bold word,
small framed photo cards that slide in side by side, tiny notes with drawn arrows, every idea its own animation,
push into a picture to open the next frame, pull out to show everything together, dark frames for the turns.

Scenes are "boards" (one per beat). Each board: <div board> > <div drift> > <div stage> > elements.
drift = a slow constant push so no frame is ever still; stage = explicit camera moves (cam()).
"""
import html
import json
import os
import re
import shutil

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HF = os.path.join(HERE, "hf")
MEDIA = os.path.join(HF, "media")
W, H, FPS = 1920, 1080, 30
PAPER, INK, RED, BLUE, Y = "#EFEBE2", "#17181B", "#C2362B", "#2E44A6", "#FEDE5C"

els, js, events = [], [], []
_n = [0]
OFF = [0.0]
CUR = {"board": None, "stage": None, "dark": False, "a": 0.0, "b": 0.0}


def nid(p="e"):
    _n[0] += 1
    return f"{p}{_n[0]}"


MAP = [lambda t: t]


def L(t):
    return round(MAP[0](t) - OFF[0], 3)


def esc(t):
    return html.escape(t)


def media(path):
    src = os.path.join(HERE, path)
    name = path.replace("/", "_")
    dst = os.path.join(MEDIA, name)
    os.makedirs(MEDIA, exist_ok=True)
    if not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst):
        shutil.copy(src, dst)
    return "../media/" + name


def anim(a):
    js.append(a)


def cue(t, kind, gain=1.0):
    events.append((round(MAP[0](t), 3), kind, gain))


def put(h):
    """Add an element to the current board's stage."""
    CUR["stage"].append(h)


def fg():
    return "#F3EFE6" if CUR["dark"] else INK


def rich(s):
    """**bold**, __yellow marker__, ~~red strike~~, //italic//."""
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r'<b>\1</b>', s)
    s = re.sub(r"__(.+?)__", r'<span class="mk">\1</span>', s)
    s = re.sub(r"~~(.+?)~~", r'<span class="st">\1</span>', s)
    s = re.sub(r"//(.+?)//", r'<i>\1</i>', s)
    return s


def ph(name):
    for e in (".png", ".jpg"):
        p = os.path.join("assets", "ph", name + e)
        if os.path.exists(os.path.join(HERE, p)):
            with Image.open(os.path.join(HERE, p)) as im:
                return p, im.size
    raise FileNotFoundError(name)


# ----------------------------------------------------------------------------- entrances

FROM = {"up": "{opacity:0,y:40}", "down": "{opacity:0,y:-40}", "left": "{opacity:0,x:-120}", "right": "{opacity:0,x:120}",
        "pop": "{opacity:0,scale:.6}", "fade": "{opacity:0}", "drop": "{opacity:0,y:-160,rotation:-6}",
        "slideL": "{opacity:0,x:-700,rotation:-8}", "slideR": "{opacity:0,x:700,rotation:8}", "zoom": '{opacity:0,scale:1.35,filter:"blur(12px)"}',
        "rise": "{opacity:0,y:240}", "flip": "{opacity:0,rotationY:-90,transformPerspective:1400}", "wipe": '{clipPath:"inset(0% 100% 0% 0%)"}',
        "wipeD": '{clipPath:"inset(0% 0% 100% 0%)"}', "slam": '{opacity:0,scale:2.2,filter:"blur(8px)"}', "blur": '{opacity:0,filter:"blur(14px)"}'}
TO = {"up": "opacity:1,y:0", "down": "opacity:1,y:0", "left": "opacity:1,x:0", "right": "opacity:1,x:0", "pop": "opacity:1,scale:1",
      "fade": "opacity:1", "drop": "opacity:1,y:0,rotation:0", "slideL": "opacity:1,x:0,rotation:0", "slideR": "opacity:1,x:0,rotation:0",
      "zoom": 'opacity:1,scale:1,filter:"blur(0px)"', "rise": "opacity:1,y:0", "flip": "opacity:1,rotationY:0",
      "wipe": 'clipPath:"inset(0% 0% 0% 0%)"', "wipeD": 'clipPath:"inset(0% 0% 0% 0%)"', "slam": 'opacity:1,scale:1,filter:"blur(0px)"',
      "blur": 'opacity:1,filter:"blur(0px)"'}
EASE = {"pop": "back.out(1.7)", "drop": "back.out(1.4)", "slideL": "expo.out", "slideR": "expo.out", "slam": "expo.out", "flip": "back.out(1.2)"}


def enter(sel, t, kind="up", d=0.6):
    if kind is None:
        return
    anim(f'tl.fromTo("{sel}",{FROM[kind]},{{{TO[kind]},duration:{d},ease:"{EASE.get(kind, "power3.out")}"}},{L(t)})')


def leave(sel, t, kind="fade", d=0.35):
    tw = {"fade": "{opacity:0}", "up": "{opacity:0,y:-40}", "down": "{opacity:0,y:60}", "left": "{opacity:0,x:-200}",
          "right": "{opacity:0,x:200}", "shrink": "{opacity:0,scale:.7}"}[kind]
    anim(f'tl.to("{sel}",{{...{tw},duration:{d},ease:"power2.in"}},{L(t)})')


# ----------------------------------------------------------------------------- elements

def txt(t, s, x, y, size=58, w=1100, align="left", italic=False, color=None, word=True, lh=1.18, anchor="tl", cls=""):
    """Serif line(s). Words come in one by one (the reference's typing feel)."""
    i = nid("t")
    parts = re.split(r"(\s+)", s)
    if word:
        out, k = [], 0
        # keep markup runs together: split on spaces outside ** __ ~~
        toks = re.findall(r"(?:\*\*.+?\*\*|__.+?__|~~.+?~~|//.+?//)\S*|\S+", s)
        for tok in toks:
            out.append(f'<span class="w" id="{i}w{k}">{rich(tok)}</span>')
            k += 1
        inner = " ".join(out)
        n = k
    else:
        inner, n = rich(s), 0
    tx = {"tl": "", "c": "transform:translate(-50%,-50%);", "tc": "transform:translateX(-50%);", "tr": "transform:translateX(-100%);"}[anchor]
    put(f'<div class="tx {cls}" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;{tx}font-size:{size}px;line-height:{lh};text-align:{align};'
        f'color:{color or fg()};{"font-style:italic;" if italic else ""}">{inner}</div>')
    if word and n:
        g = min(0.07, 0.9 / max(1, n))
        anim(f'tl.fromTo("#{i} .w",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.35,ease:"power2.out",stagger:{g:.3f}}},{L(t)})')
    else:
        enter(f"#{i}", t, "up", 0.5)
    return i


def small(t, s, x, y, w=600, align="left", anchor="tl", color=None, size=24):
    """Small caps label (Inter), e.g. captions, sources."""
    i = nid("s")
    tx = {"tl": "", "c": "transform:translate(-50%,-50%);", "tc": "transform:translateX(-50%);", "tr": "transform:translateX(-100%);"}[anchor]
    put(f'<div class="sm" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;{tx}text-align:{align};font-size:{size}px;color:{color or fg()}">{rich(s)}</div>')
    enter(f"#{i}", t, "fade", 0.5)
    return i


def card(t, img, x, y, w, h=None, rot=0.0, kind="drop", credit=None, pos="50% 30%", cap=None, fit="cover", d=0.7, frame=True, z=3):
    """Photo card centred at (x, y). Pass h to crop; otherwise the photo's own aspect."""
    p, (iw, ih) = ph(img)
    if h is None:
        h = w * ih / iw
    i = nid("c")
    cp = f'<div class="cap" style="color:{fg()}">{rich(cap)}</div>' if cap else ""
    cr = f'<div class="cr">{esc(credit)}</div>' if credit else ""
    put(f'<div class="card{"" if frame else " nof"}" id="{i}" style="left:{x - w / 2:.0f}px;top:{y - h / 2:.0f}px;width:{w:.0f}px;'
        f'height:{h:.0f}px;z-index:{z}"><div class="rot" style="transform:rotate({rot}deg)"><div class="ci" id="{i}i">'
        f'<img src="{media(p)}" style="object-fit:{fit};object-position:{pos}"></div>{cr}</div>{cp}</div>')
    enter(f"#{i}", t, kind, d)
    anim(f'tl.fromTo("#{i}i img",{{scale:1.0}},{{scale:1.07,duration:8,ease:"none"}},{L(t)})')
    cue(t, "whoosh", 0.25)
    return i


def cutout(t, img, x, y, h, kind="rise", d=0.7, flip=False, z=4):
    """Cut-out person (PNG), bottom-centre at (x, y)."""
    p, (iw, ih) = ph(img)
    w = h * iw / ih
    i = nid("k")
    put(f'<div class="cut" id="{i}" style="left:{x - w / 2:.0f}px;top:{y - h:.0f}px;width:{w:.0f}px;height:{h:.0f}px;z-index:{z}">'
        f'<img src="{media(p)}" style="{"transform:scaleX(-1)" if flip else ""}"></div>')
    enter(f"#{i}", t, kind, d)
    cue(t, "soft", 0.25)
    return i


def vid(t, t1, src, x, y, w, h, ms, pos="50% 50%", credit=None, kind="pop", rot=0.0, scale=1.0):
    i = nid("v")
    cr = f'<div class="cr">{esc(credit)}</div>' if credit else ""
    put(f'<div class="card" id="{i}" style="left:{x - w / 2:.0f}px;top:{y - h / 2:.0f}px;width:{w:.0f}px;height:{h:.0f}px;z-index:5">'
        f'<div class="rot" style="transform:rotate({rot}deg)"><div class="ci"><video src="{media(src)}" class="clip" data-start="{L(t)}" '
        f'data-duration="{MAP[0](t1) - MAP[0](t):.3f}" data-media-start="{ms}" muted playsinline style="object-position:{pos};transform:scale({scale});'
        f'transform-origin:{pos}"></video></div>{cr}</div></div>')
    enter(f"#{i}", t, kind, 0.6)
    return i


def note(t, s, x, y, ax, ay, size=30, w=320, color=None, bend=0.3):
    """Small italic note at (x, y) (top-left) with a drawn arrow to (ax, ay)."""
    i = nid("n")
    col = color or fg()
    put(f'<div class="note" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;color:{col}">{rich(s)}</div>')
    enter(f"#{i}", t, "fade", 0.4)
    sx, sy = (x + w + 8, y + size * 0.7) if ax > x + w / 2 else (x - 8, y + size * 0.7)
    mx, my = (sx + ax) / 2 + (ay - sy) * bend, (sy + ay) / 2 - (ax - sx) * bend
    j = nid("a")
    put(f'<svg class="arw" style="left:0;top:0" width="{W}" height="{H}"><path id="{j}" d="M{sx:.0f},{sy:.0f} Q{mx:.0f},{my:.0f} {ax:.0f},{ay:.0f}" '
        f'stroke="{col}" stroke-width="2.2" fill="none" stroke-dasharray="900" stroke-dashoffset="900"/>'
        f'<circle id="{j}d" cx="{ax:.0f}" cy="{ay:.0f}" r="5" fill="{col}" opacity="0"/></svg>')
    anim(f'tl.to("#{j}",{{strokeDashoffset:0,duration:0.6,ease:"power2.out"}},{L(t + 0.15)})')
    anim(f'tl.to("#{j}d",{{opacity:1,duration:0.15}},{L(t + 0.7)})')
    return i


def num(t, value, x, y, size=220, label=None, count=True, color=None, anchor="c", sub=None, lw=700, comma=False):
    """Big serif number (counts up), label below in small caps."""
    i = nid("b")
    tx = {"c": "transform:translate(-50%,-50%);text-align:center;", "tl": "", "tr": "transform:translateX(-100%);text-align:right;"}[anchor]
    lab = f'<div class="nl">{rich(label)}</div>' if label else ""
    sb = f'<div class="ns" style="color:{fg()}">{rich(sub)}</div>' if sub else ""
    put(f'<div class="nbox" id="{i}" style="left:{x}px;top:{y}px;width:{lw}px;{tx}"><div class="nb" style="font-size:{size}px;color:{color or fg()}">'
        f'<span id="{i}v">{esc(value)}</span></div>{lab}{sb}</div>')
    enter(f"#{i}", t, "slam", 0.6)
    m = re.match(r"^([\d,]+)(.*)$", value)
    if count and m:
        v = int(m.group(1).replace(",", ""))
        rest = m.group(2)
        cm = "true" if comma or "," in m.group(1) else "false"
        anim(f'(()=>{{const o={{v:0}},e=document.getElementById("{i}v");tl.to(o,{{v:{v},duration:{1.0 if v < 300 else 1.4},ease:"power2.out",'
             f'onUpdate:()=>{{const n=Math.round(o.v);e.textContent=({cm}?n.toLocaleString("en-US"):String(n))+"{esc(rest)}"}}}},{L(t)})}})()')
    cue(t, "impact", 0.45)
    return i


def strike(t, sel, color=RED, w=6):
    """Draw a strike line across an element."""
    j = nid("x")
    anim(f'(()=>{{const e=document.querySelector("{sel}");const s=document.createElement("i");s.id="{j}";s.className="strk";'
         f's.style.background="{color}";s.style.height="{w}px";e.appendChild(s)}})()')
    anim(f'tl.fromTo("#{j}",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"power2.out"}},{L(t)})')
    cue(t, "tick", 0.5)


def stamp(t, s, x, y, rot=-8, size=60, color=RED):
    i = nid("p")
    put(f'<div class="stamp" id="{i}" style="left:{x}px;top:{y}px;font-size:{size}px;color:{color};border-color:{color};'
        f'transform:translate(-50%,-50%) rotate({rot}deg)">{esc(s)}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:0.35,ease:"power4.in"}},{L(t)})')
    cue(t + 0.3, "impact", 0.6)
    return i


def headline(t, title, src, x, y, w=520, kind="rise", rot=0.0, size=34):
    i = nid("h")
    put(f'<div class="hl" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg)">'
        f'<div class="hlt" style="font-size:{size}px">{rich(title)}</div><div class="hls">{esc(src)}</div></div>')
    enter(f"#{i}", t, kind, 0.6)
    cue(t, "soft", 0.3)
    return i


def line(t, x0, y0, x1, y1, d=0.8, color=None, w=3, dash=False):
    i = nid("l")
    ln = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    import math
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    put(f'<i class="ln" id="{i}" style="left:{x0}px;top:{y0 - w / 2}px;width:{ln:.0f}px;height:{w}px;transform:rotate({ang:.2f}deg);'
        f'background:{"transparent" if dash else (color or fg())};{f"border-top:{w}px dashed {color or fg()};height:0;" if dash else ""}"></i>')
    anim(f'tl.fromTo("#{i}",{{scaleX:0}},{{scaleX:1,duration:{d},ease:"power2.inOut"}},{L(t)})')
    return i


def dot(t, x, y, r=9, color=None, kind="pop"):
    i = nid("d")
    put(f'<i class="dt" id="{i}" style="left:{x - r}px;top:{y - r}px;width:{2 * r}px;height:{2 * r}px;background:{color or fg()}"></i>')
    enter(f"#{i}", t, kind, 0.35)
    return i


def boxgrid(t, n, cols, x, y, size, gap, hi=(), color=None, hicolor=BLUE, stagger=0.02, labels=None, lsize=18, empty=False):
    i = nid("g")
    cells = []
    for k in range(n):
        r, c = divmod(k, cols)
        bgc = hicolor if k in hi else (("transparent" if empty else (color or fg())))
        brd = f"border:2px solid {color or fg()};" if empty and k not in hi else ""
        lab = f'<span style="font-size:{lsize}px">{esc(labels[k])}</span>' if labels else ""
        cells.append(f'<i class="gc" style="left:{c * (size + gap)}px;top:{r * (size + gap)}px;width:{size}px;height:{size}px;background:{bgc};{brd}">{lab}</i>')
    put(f'<div class="grid" id="{i}" style="left:{x}px;top:{y}px">{"".join(cells)}</div>')
    anim(f'tl.fromTo("#{i} .gc",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(2)",stagger:{stagger}}},{L(t)})')
    return i


def raw(t, h, kind="fade", d=0.5, sel=None):
    """Raw HTML block (must carry its own id as first attribute)."""
    put(h)
    if kind and sel:
        enter(sel, t, kind, d)


# ----------------------------------------------------------------------------- camera

def cam(t, scale, cx, cy, d=1.2, ease="power2.inOut"):
    """Move the board camera so board point (cx, cy) sits at screen centre, at `scale`."""
    s = CUR["sid"]
    x, y = W / 2 - cx * scale, H / 2 - cy * scale
    anim(f'tl.to("#{s}",{{scale:{scale},x:{x:.1f},y:{y:.1f},duration:{d},ease:"{ease}"}},{L(t)})')


def cam_set(scale, cx, cy):
    s = CUR["sid"]
    x, y = W / 2 - cx * scale, H / 2 - cy * scale
    anim(f'tl.set("#{s}",{{scale:{scale},x:{x:.1f},y:{y:.1f}}},{L(CUR["a"])})')


# ----------------------------------------------------------------------------- page

CSS = f"""
@font-face{{font-family:"PF";font-weight:400;src:url(../media/pf-400.woff2)}}
@font-face{{font-family:"PF";font-weight:700;src:url(../media/pf-700.woff2)}}
@font-face{{font-family:"PF";font-weight:800;src:url(../media/pf-800.woff2)}}
@font-face{{font-family:"PF";font-weight:900;src:url(../media/pf-900.woff2)}}
@font-face{{font-family:"PF";font-style:italic;font-weight:400;src:url(../media/pf-400i.woff2)}}
@font-face{{font-family:"PF";font-style:italic;font-weight:700;src:url(../media/pf-700i.woff2)}}
@font-face{{font-family:"HW";font-weight:600;src:url(../media/caveat-600.woff2)}}
@font-face{{font-family:"IDisp";font-weight:600;src:url(../media/InterDisplay-SemiBold.otf)}}
@font-face{{font-family:"IDisp";font-weight:800;src:url(../media/InterDisplay-ExtraBold.otf)}}
html,body{{margin:0;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{PAPER};font-family:"PF",serif}}
.board{{position:absolute;inset:0;overflow:hidden;transform-origin:50% 50%}}
.paper{{background:{PAPER}}}
.paper:before{{content:"";position:absolute;inset:0;background:radial-gradient(120% 90% at 50% 40%,rgba(255,255,255,.55),rgba(0,0,0,.06));z-index:0}}
.dark{{background:#1B1C1F}}
.dark:before{{content:"";position:absolute;inset:0;background:radial-gradient(110% 90% at 50% 40%,rgba(255,255,255,.06),rgba(0,0,0,.35));z-index:0}}
.grain{{position:absolute;inset:0;z-index:1;opacity:.22;pointer-events:none;background-image:url(../media/grain.png)}}
.drift,.stage{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;transform-origin:0 0}}
.drift{{transform-origin:50% 50%}}
.tx{{position:absolute;font-weight:400;letter-spacing:-.005em;z-index:6}}
.tx b{{font-weight:800}}.tx i{{font-style:italic}}
.w{{display:inline-block}}
.mk{{background:linear-gradient(transparent 58%,{Y} 58%,{Y} 92%,transparent 92%);padding:0 .08em}}
.st{{position:relative;display:inline-block}}
.st:after{{content:"";position:absolute;left:-4%;right:-4%;top:54%;height:.08em;background:{RED}}}
.sm{{position:absolute;font-family:"IDisp";font-weight:600;letter-spacing:.14em;text-transform:uppercase;z-index:6;opacity:.8}}
.card{{position:absolute;z-index:3}}
.card .rot{{position:absolute;inset:0}}
.ci{{position:absolute;inset:0;overflow:hidden;background:#ddd;box-shadow:0 0 0 8px #fff,0 18px 40px rgba(0,0,0,.28),0 4px 10px rgba(0,0,0,.18)}}
.nof .ci{{box-shadow:0 18px 40px rgba(0,0,0,.28)}}
.ci img,.ci video{{position:absolute;inset:0;width:100%;height:100%;display:block}}
.cr{{position:absolute;right:2px;bottom:-34px;font-family:"IDisp";font-weight:600;font-size:13px;letter-spacing:.16em;color:#8a8579;text-transform:uppercase;white-space:nowrap}}
.dark .cr{{color:#8d8a84}}
.cap{{position:absolute;left:0;right:0;top:calc(100% + 22px);text-align:center;font-size:30px}}
.cut{{position:absolute}}.cut img{{width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 16px 26px rgba(0,0,0,.25))}}
.note{{position:absolute;font-family:"HW";font-weight:600;line-height:1.05;z-index:7}}
.arw{{position:absolute;overflow:visible;z-index:7;pointer-events:none}}
.nbox{{position:absolute;z-index:6}}
.nb{{font-weight:900;line-height:.95;letter-spacing:-.02em}}
.nl{{display:inline-block;margin-top:14px;padding:6px 14px;background:{INK};color:{PAPER};font-family:"IDisp";font-weight:800;font-size:22px;letter-spacing:.16em;text-transform:uppercase}}
.dark .nl{{background:{PAPER};color:{INK}}}
.ns{{margin-top:12px;font-style:italic;font-size:36px}}
.strk{{position:absolute;left:-6%;right:-6%;top:50%;transform-origin:0 50%;display:block;z-index:9}}
.stamp{{position:absolute;padding:10px 26px;border:6px double;font-family:"IDisp";font-weight:800;letter-spacing:.12em;text-transform:uppercase;z-index:12;
  background:rgba(239,235,226,.15);white-space:nowrap}}
.hl{{position:absolute;padding:22px 26px 18px;background:#fff;box-shadow:0 14px 34px rgba(0,0,0,.2);z-index:6}}
.hlt{{font-family:"IDisp";font-weight:800;line-height:1.16;color:{INK}}}
.hls{{margin-top:12px;font-family:"IDisp";font-weight:600;font-size:15px;letter-spacing:.14em;text-transform:uppercase;color:#8a8579}}
.ln{{position:absolute;transform-origin:0 50%;display:block;z-index:4}}
.dt{{position:absolute;border-radius:50%;display:block;z-index:5}}
.grid{{position:absolute;z-index:5}}.gc{{position:absolute;display:flex;align-items:center;justify-content:center;font-family:"IDisp";font-weight:800;color:#fff;font-style:normal}}
.subt{{position:absolute;left:0;right:0;bottom:26px;text-align:center;z-index:900}}
.subt span{{display:inline-block;max-width:1300px;padding:5px 14px;border-radius:6px;background:rgba(23,24,27,.78);color:#F3EFE6;font-family:"IDisp";font-size:25px;font-weight:600;line-height:1.3}}
.brand{{position:absolute;right:36px;top:28px;z-index:950;padding:7px 12px;border-radius:8px;background:rgba(23,24,27,.86)}}
.brand img{{width:150px;display:block}}
.pno{{position:absolute;left:44px;top:34px;z-index:950;font-family:"IDisp";font-weight:600;font-size:15px;letter-spacing:.2em;text-transform:uppercase;opacity:.55}}
"""


def page(c0, c1, body, subs):
    dur = round(c1 - c0, 3)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA_CSS[0]}</style></head><body>
<div id="root" data-composition-id="root" data-width="{W}" data-height="{H}" data-fps="{FPS}" data-duration="{dur}">
{body}
{subs}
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


EXTRA_CSS = [""]
