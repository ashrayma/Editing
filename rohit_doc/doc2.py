#!/usr/bin/env python3
"""Rohit Sharma, "Captain Again" v2: 16:9 (1920x1080, 30 fps) long-form in the Kohli-doc v2 style.

    python3 doc2.py  ->  hf2/c<k>/index.html per render chunk (+ hf2/media/), out/events2.json (SFX), out/chunks2.json

New 40 s hook (hook VO: vo_raw/hook.*, timed by hook_align.py -> out/hook_timeline.json; a char-count estimate until then),
then the original VO from the subscribe line (sentence 15) to the end. The old 50 s teaser (sentences 0-14) is dropped.
Three backgrounds rotate (charcoal story, paper explanation, yellow punch) with clip-path wipes; polaroids and TV sets
come in with varied entrances and leave with exits; a photo or clip on every screen; text never on a face.
"""
import html
import json
import os
import re
import subprocess
import shutil

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HF = os.path.join(HERE, "hf2")
MEDIA = os.path.join(HF, "media")
W, H, FPS = 1920, 1080, 30
Y, INK, PAPER = "#FEDE5C", "#141518", "#F4F1EA"
_TL = json.load(open(os.path.join(HERE, "out", "timeline.json")))
OLD = _TL["sents"]
CUT_I = 15  # first old sentence kept (the subscribe line)
HOOK = [
    "15 December 2023. Mumbai Indians ne apne sabse successful captain ko hata diya.",
    "Paanch IPL trophies\u2026 aur ek announcement mein sab khatam.",
    "October 2025. India ki ODI captaincy bhi chali gayi.",
    "Champions Trophy jeetne ke sirf saat mahine baad.",
    "Duniya ne kaha: \u201cRohit ka captaincy chapter khatam.\u201d",
    "Lekin November 2026 mein\u2026 wahi Mumbai Indians, jo 9th position par aa chuki thi, unhone Rohit ko phone kiya.",
    "Aur Rohit ka pehla jawab tha: \u201cMain taiyaar nahi hoon.\u201d",
    "Toh phir aisa kya hua ki 40 saal ki umar mein, jis team ne unhe hataya tha\u2026 usi team ke captain woh phir se ban gaye?",
    "Iska jawaab samajhne ke liye\u2026 is kahani ko shuru se samajhna hoga.",
]
_HP = os.path.join(HERE, "out", "hook_timeline.json")
if os.path.exists(_HP):
    HT = json.load(open(_HP))
else:  # estimate until the hook VO arrives: ~40 s split by spoken length
    _w = [len(re.sub(r"[^A-Za-z0-9]", "", h)) + 6 for h in HOOK]
    _r, _t, _l = (40.0 - 0.45 * len(HOOK)) / sum(_w), 0.2, []
    for _k, _x in enumerate(_w):
        _l.append({"i": f"h{_k}", "text": HOOK[_k], "start": round(_t, 3), "end": round(_t + _x * _r, 3)})
        _t += _x * _r + 0.45
    HT = {"duration": round(_t, 3), "sents": _l, "estimate": True}
HS = HT["sents"]
GAP = 0.6
BODY0 = OLD[CUT_I]["start"] - 0.3          # cut point in the old VO
SHIFT = HT["duration"] + GAP - BODY0       # old time -> new time
DUR = round(HT["duration"] + GAP + _TL["duration"] - BODY0, 3)
SUBS = [dict(h) for h in HS] + [dict(s, start=round(s["start"] + SHIFT, 3), end=round(s["end"] + SHIFT, 3)) for s in OLD[CUT_I:]]
END_CARD = 4.0
TOTAL = round(DUR + END_CARD, 2)
os.makedirs(MEDIA, exist_ok=True)

els, js, events = [], [], []
_n = [0]
_z = [10]
OFF = [0.0]
BCCI = "PHOTO: BCCI"
_C = {"asiacup18_trophy": "BCCI", "asiacup18_trophy_b": "BCCI", "asiacup23_trophy": "BCCI", "dhoni_rohit_caps": "BCCI",
      "dhoni_rohit_hug": "BCCI", "dhoni_rohit_ipl_toss": "BCCI / IPL", "gill_captain_graphic": "BCCI", "gill_odi_captain_rohit_inset": "BCCI",
      "hardik_mi_fist": "BCCI / IPL", "hardik_mi_unveil": "MUMBAI INDIANS", "kohli_rohit_asiacup22": "BCCI", "rohit_92_grid": "ICC",
      "rohit_asiacup22_trophy": "BCCI", "rohit_captain_point": "BCCI", "rohit_ct25_potm": "ICC", "rohit_mi_45_back": "BCCI / IPL",
      "rohit_mi_bat_raise": "BCCI / IPL", "rohit_sydney_balcony": "BCCI", "rohit_sydney_bench": "BCCI", "rohit_trophy_2025": "BCCI",
      "rohit_wc19_shot": "ICC", "rohit_wc19_six_pak": "ICC", "rohit_wc19_ton_flags": "ICC", "rohit_wc19_ton_raise": "ICC", "rohit_wc19_ton_sa": "ICC"}
CREDIT = {k: "PHOTO: " + v for k, v in _C.items()}
VCREDIT = {
    "nz_pune_2024": "BCCI", "asiacup18_final": "ACC / BCCI", "young_rohit_edit": "CRICKET AUSTRALIA", "mi_throne_king": "MUMBAI INDIANS",
    "mi_5_trophies": "MUMBAI INDIANS", "ahmedabad_dejected": "ICC", "wc23_final_out": "ICC", "knock_264": "BCCI", "rohit_ritika": "BCCI",
    "young_20yo": "ICC", "dinesh_lad": "PODCAST / SPORTS TAK", "barbados_interview": "JIOHOTSTAR",
    "lost_captaincy": "JIOHOTSTAR / STAR SPORTS",
}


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
    p = next(os.path.join("assets", d, name + e) for d in ("hi", "photos") for e in (".jpg", ".png", ".webp")
             if os.path.exists(os.path.join(HERE, "assets", d, name + e)))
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
        elif kind == "q":
            inner = f'<div class="w-ser" style="font-size:var(--q,68px);line-height:1.2;color:{fg(mode)}">{rich(text, mode)}</div>'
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
        style = "slam" if kind == "num" else "fadeL" if kind == "ser" else "blur" if kind == "q" else "pop" if kind == "tag" else SCENE["txt"]
        enter(f"#{i}p{k}", max(t0, at), style, 0.6 if style in ("wipe", "slam") else 0.55)
        cue(max(t0, at), "impact" if kind in ("num", "big") else "soft", 0.5 if kind in ("num", "big") else 0.3)
    return i


def counter(i, target, t, d=1.0, dec=0, comma=False, suffix=""):
    fmt = f'(o.v).toFixed({dec})' if not comma else 'Math.round(o.v).toLocaleString("en-US")'
    anim(f'(()=>{{const o={{v:0}},e=document.getElementById("{i}");tl.to(o,{{v:{target},duration:{d},ease:"power2.out",'
         f'onUpdate:()=>{{e.textContent={fmt}+"{suffix}"}}}},{L(t)})}})()')


def credit_for(name):
    if name.startswith("st:"):
        return "VIDEO STILL: " + VCREDIT.get(name[3:].rsplit("_", 1)[0], "BCCI")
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
                                          os.path.join(HERE, "clipsn", name + ".mp4")], capture_output=True, text=True).stdout)
    return _vl[name]




SHOTS = json.load(open(os.path.join(HERE, "out", "shots.json")))
BAD = {  # (from, to) seconds: graphics, black, logos, commentators, other players' name straps, lap/hand close-ups, 2-shots
    "asiacup18_final": [(41, 57), (165, 169)],
    "barbados_interview": [(11, 26), (39, 53)],
    "dinesh_lad": [(0, 68), (81, 88), (101, 115), (128, 135)],   # keeps Lad's single medium shots only
    "knock_264": [(35, 37.5), (58, 61)],
    "lost_captaincy": [(48, 52)],
    "mi_throne_king": [(7, 8.2)],
    "nz_pune_2024": [(65, 67)],
    "young_20yo": [(0, 2.2), (6, 7.2), (14, 49.5), (51, 53.5), (59, 60.5), (90, 94.5), (106, 107.5)],
}
INTERVIEW = {"dinesh_lad", "lost_captaincy", "barbados_interview"}
USED_SEG = {}
_vs, _sf = {}, {}
_SFP = os.path.join(HERE, "out", "segfaces.json")   # YuNet (models/yunet.onnx, opencv/face_detection_yunet on Hugging Face)
if os.path.exists(_SFP):
    _sf.update(json.load(open(_SFP)))


def vsize(name):
    if name not in _vs:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                            os.path.join(HERE, "clipsn", name + ".mp4")], capture_output=True, text=True).stdout.strip().split(",")
        _vs[name] = (int(o[0]), int(o[1]))
    return _vs[name]


def segface(name, t):
    """Biggest face at time t of a clip: [cx, cy, h] as fractions, or None (cached in out/segfaces.json)."""
    key = f"{name}@{t:.1f}"
    if key not in _sf:
        import cv2
        jp = "/tmp/_seg.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", os.path.join(HERE, "clipsn", name + ".mp4"), "-frames:v", "1", jp])
        im = cv2.imread(jp)
        f = None
        if im is not None:
            H_, W_ = im.shape[:2]
            det = cv2.FaceDetectorYN.create(os.path.join(HERE, "models", "yunet.onnx"), "", (W_, H_), 0.7)
            _, fs = det.detect(im)
            fs = [r for r in (fs if fs is not None else []) if r[3] > H_ * 0.06]
            if len(fs):
                x, y, w_, h_ = max(fs, key=lambda r: r[2] * r[3])[:4]
                f = [round(float(x + w_ / 2) / W_, 3), round(float(y + h_ / 2) / H_, 3), round(float(h_) / H_, 3)]
        _sf[key] = f
        json.dump(_sf, open(_SFP, "w"))
    return _sf[key]


def segments(name):
    """Usable pieces of a clip: shots minus BAD ranges, long shots split into ~3 s pieces (different moments)."""
    out = []
    for sh in SHOTS[name]:
        a, b = sh["a"] + 0.15, sh["b"] - 0.1
        for x, y in BAD.get(name, []):
            if a < y and b > x:
                if a >= x and b <= y:
                    a = b
                elif a >= x:
                    a = y
                else:
                    b = x
        while b - a >= 1.0:
            n = 1 if b - a < 4.5 else int((b - a) // 3.0)
            step = (b - a) / n
            for k in range(n):
                out.append((round(a + k * step, 2), round(a + (k + 1) * step, 2)))
            break
    return out


def plan(name, vin, dur):
    """Distinct pieces for `dur` seconds, starting near `vin`, never reusing a piece shown earlier in the video.
    vin=(from, until) keeps to one window of the clip (e.g. only the 2013 title in a 5-titles montage)."""
    seg = segments(name)
    if isinstance(vin, tuple):
        seg = [s for s in seg if vin[0] - 0.3 <= s[0] < vin[1]] or seg
        vin = vin[0]
    if not seg:
        return [(vin, dur)]
    start = next((k for k, (a, b) in enumerate(seg) if b > vin + 0.5), 0)
    order = seg[start:] + seg[:start]
    fresh = [s for s in order if USED_SEG.get((name, s[0]), 0) == 0]
    pool = fresh + sorted([s for s in order if s not in fresh], key=lambda s: USED_SEG[(name, s[0])])
    out, left = [], dur
    for a, b in pool:
        if left <= 0.05:
            break
        d = min(b - a, 3.2 if dur > 4.0 else dur, left)
        if left - d < 0.9:   # never leave a sliver: this piece runs to the end of the scene
            d = left
        out.append((a, round(d, 3)))
        USED_SEG[(name, a)] = USED_SEG.get((name, a), 0) + 1
        left -= d
    if left > 0.05:  # ran out: stretch the last piece (frozen on its poster frame at worst)
        a, d = out[-1]
        out[-1] = (a, round(d + left, 3))
    return out


def framing(name, t, sw, sh):
    """object-position + zoom + origin so the face sits about 40% down, chest-up for interviews; capped against blur."""
    vw, vh = vsize(name)
    sc = max(sw / vw, sh / vh)
    SW, SH = vw * sc, vh * sc
    f = segface(name, t)
    if not f:
        return "50% 40%", 1.0, "50% 45%"
    fx, fy, fh = f
    px = min(1, max(0, (fx * SW - 0.5 * sw) / (SW - sw))) if SW > sw + 1 else 0.5
    py = min(1, max(0, (fy * SH - 0.40 * sh) / (SH - sh))) if SH > sh + 1 else 0.5
    X = (fx * SW - px * (SW - sw)) / sw
    Y = (fy * SH - py * (SH - sh)) / sh
    hs = fh * SH / sh
    want = 0.42 if name in INTERVIEW else 0.24
    zz = min(max(1.0, want / max(hs, 0.01)), 2.4 / sc, 1.9 if name in INTERVIEW else 1.3)
    return f"{px * 100:.0f}% {py * 100:.0f}%", round(max(1.0, zz), 3), f"{X * 100:.0f}% {Y * 100:.0f}%"


def tvclip(name, t0, t1, cx, cy, w, mode, source, vin=0.0, pos="50% 40%", zoom=1.0):
    """A clip in the TV set (a portrait frame for vertical clips): the set rises in, the screen powers on, then it cuts
    between different shots of the clip every ~3 s, each framed on the face and gently pushed in."""
    vw, vh = vsize(name)
    vert = vw / vh < 0.8
    if vert:
        sh = min(780, (w - 40) * 9 / 16 * 1.45)
        sw = sh * 9 / 16
        w = sw + 40
    else:
        sw, sh = w - 40, (w - 40) * 9 / 16
    i = nid("tc")
    t0 = early(t0)
    pieces = plan(name, vin, t1 - t0)
    vids, t = "", t0
    for k, (a, d) in enumerate(pieces):
        op, zz, org = framing(name, a + min(d, 3.0) / 2, sw, sh)
        vids += (f'<div class="clip" id="{i}v{k}" {ca(t, d + (0.0 if k == len(pieces) - 1 else 0.04))} style="position:absolute;inset:0;'
                 f'transform-origin:{org}"><video src="{media("clipsn/" + name + ".mp4")}" muted playsinline class="clip" {ca(t, d)} '
                 f'data-media-start="{a}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{op}"></video></div>')
        anim(f'tl.fromTo("#{i}v{k}",{{scale:{zz}}},{{scale:{zz * 1.05:.3f},duration:{max(0.3, d):.2f},ease:"none"}},{L(t)})')
        if k:
            anim(f'tl.fromTo("#{i}v{k}",{{opacity:0}},{{opacity:1,duration:0.12}},{L(t)})')
        t += d
    poster = media("clipsn/" + name + "_last.jpg")
    add(f'<div id="{i}" class="clip tvset" {ca(t0, t1 - t0)} style="left:{cx - w / 2:.0f}px;top:{cy - (sh + 40) / 2:.0f}px;width:{w:.0f}px;z-index:{z(3)}">'
        f'<div class="tv-bez" style="height:{sh + 40:.0f}px"><div class="tv-scr" id="{i}s" style="width:{sw:.0f}px;height:{sh:.0f}px">'
        f'<div id="{i}m" style="position:absolute;inset:0">'
        f'<img src="{poster}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">{vids}</div>'
        f'<div class="tv-glare"></div></div><i class="tv-led"></i></div><div class="tv-stand"></div>'
        f'<div class="tv-src" style="color:{fg(mode)}">{esc(source)}</div></div>')
    enter(f"#{i}", t0, "rise", 0.6)
    enter(f"#{i}s", t0 + 0.25, "power", 0.45)
    cue(t0, "whoosh", 0.4)
    cue(t0 + 0.25, "click", 0.4)
    credit(t0, t1, "VIDEO: " + VCREDIT.get(name, "BCCI"), mode)
    return i


def bignum(t0, t1, at, value, label, mode, x=None, size=380, lead=None, count=True, dec=0, comma=False, suffix="", top=None, sub=None):
    i = nid("bn")
    col = Y if mode == "ink" else INK
    num = float(re.sub(r"[^0-9.]", "", value) or 0)
    sfx = value[len(re.match(r"[0-9.,]+", value).group(0)):] if re.match(r"[0-9.,]+", value) else ""
    ld = f'<div class="w-ser" style="color:{fg(mode)};margin-bottom:6px">{rich(lead, mode)}</div>' if lead else ""
    xs = f"left:{x}px" if x is not None else "left:0;right:0;text-align:center"
    if top is not None:
        xs += f";top:{top}px;transform:none"
    add(f'<div class="clip nbox" {ca(t0, t1 - t0)} style="{xs};z-index:{z(5)}" id="{i}b">{ld}<div class="n-big" style="font-size:{size}px;color:{col}">'
        f'<span id="{i}">{esc(value)}</span></div>' + (f'<div class="w-tag tag-{mode}" style="display:inline-block">{esc(label)}</div>' if label else "")
        + (f'<div class="w-ser" id="{i}u" style="color:{fg(mode)};margin-top:18px;font-size:46px">{rich(sub, mode)}</div>' if sub else "") + '</div>')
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


def rows(t0, t1, items, mode, x=980, top=300, width=800, fs=72):
    """List rows; items: (text, at, mark, circle) — mark ✕/✓/'', circle=True rings the number."""
    i = nid("rw")
    body = ""
    for k, (txt, at, mark, circ) in enumerate(items):
        m = f'<b class="r-m r-{"x" if mark == "x" else "ok"}">{"✕" if mark == "x" else "✓"}</b>' if mark else ""
        body += f'<div class="row row-{mode}" id="{i}r{k}">{m}<span>{rich(txt, mode)}</span>{f"<i class=ring id={i}c{k}></i>" if circ else ""}</div>'
    add(f'<div class="clip rows" {ca(t0, t1 - t0)} style="left:{x}px;top:{top}px;width:{width}px;--fs:{fs}px;z-index:{z(5)}">{body}</div>')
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
    return i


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
    for n, sx in enumerate(SUBS):
        if sx["end"] <= c0 or sx["start"] >= c1:
            continue
        pieces, cur = [], ""
        for tok in re.split(r"\s+", sx["text"]):
            if cur and len(cur) + 1 + len(tok) > 62:
                pieces.append(cur)
                cur = tok
            else:
                cur = (cur + " " + tok).strip()
        if cur:
            pieces.append(cur)
        if len(pieces) > 1 and len(pieces[-1]) < 14:
            last = pieces.pop()
            pieces[-1] += " " + last
        tot = sum(len(p) for p in pieces)
        t, span = sx["start"], sx["end"] - sx["start"]
        nxt = SUBS[n + 1]["start"] if n + 1 < len(SUBS) else sx["end"] + 1.0
        for k, p in enumerate(pieces):
            d = span * len(p) / tot
            tail = min(0.35, max(0.0, nxt - sx["end"] - 0.02)) if k == len(pieces) - 1 else 0.0
            a, b = max(t, c0), min(t + d + tail, c1)
            if b - a > 0.1:
                add(f'<div class="clip subt" {ca(a, b - a)} style="z-index:900"><span>{esc(p)}</span></div>')
            t += d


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



# ----------------------------------------------------------------------------- Rohit: photo pools + adapters

def T(i, off=0.0):
    """New-time cut point a beat before old sentence i (i >= CUT_I)."""
    return round(max(0.0, OLD[i]["start"] + SHIFT - 0.12 + off), 3)


def HT_(k, frac=0.0):
    h = HS[k]
    return round(h["start"] + frac * (h["end"] - h["start"]), 3)


ST = lambda *n: ["st:" + x for x in n]  # noqa: E731
POOLS = {
    "young": ST("young_20yo_46.9", "young_20yo_73.7", "young_20yo_113.9",
                "young_20yo_100.5", "young_20yo_127.3"),
    "lad": ST("dinesh_lad_46.7", "dinesh_lad_100.1", "dinesh_lad_73.4", "dinesh_lad_86.8"),
    "opener": ["dhoni_rohit_hug", "dhoni_rohit_caps"] + ST("knock_264_21.1", "rohit_ritika_37.7", "rohit_ritika_8.7", "knock_264_33.2", "knock_264_9.1"),
    "wc19": ["rohit_wc19_shot", "rohit_wc19_six_pak", "rohit_wc19_ton_raise", "rohit_wc19_ton_flags", "rohit_wc19_ton_sa"],
    "test": ST("nz_pune_2024_29.9", "nz_pune_2024_43.1"),
    "mi": ["rohit_mi_bat_raise", "rohit_mi_45_back"] + ST("mi_throne_king_7.9", "mi_5_trophies_7.7", "mi_5_trophies_1.1",
                                                                          "mi_throne_king_11.0", "mi_5_trophies_9.9", "mi_throne_king_1.6"),
    "india": ["rohit_captain_point", "kohli_rohit_asiacup22", "rohit_asiacup22_trophy", "asiacup23_trophy", "asiacup18_trophy",
              "asiacup18_trophy_b"] + ST("asiacup18_final_143.1", "wc23_final_out_8.2", "wc23_final_out_24.6"),
    "ahd": ST("ahmedabad_dejected_12.4", "ahmedabad_dejected_32.3", "ahmedabad_dejected_2.5", "ahmedabad_dejected_22.4",
              "wc23_final_out_19.1", "ahmedabad_dejected_27.3"),
    "snub": ["hardik_mi_unveil", "hardik_mi_fist", "rohit_mi_45_back", "dhoni_rohit_ipl_toss", "rohit_mi_bat_raise"],
    "barb": ["rohit_92_grid"] + ST("barbados_interview_11.3", "barbados_interview_33.8", "barbados_interview_3.8", "barbados_interview_48.8"),
    "fall": ST("nz_pune_2024_3.3", "nz_pune_2024_49.8", "nz_pune_2024_56.4") + ["rohit_sydney_balcony", "rohit_sydney_bench",
                                                                               "gill_captain_graphic", "gill_odi_captain_rohit_inset"],
    "answer": ["rohit_trophy_2025", "rohit_ct25_potm", "rohit_captain_point", "rohit_asiacup22_trophy"] + ST("barbados_interview_11.3"),
    "legacy": ["rohit_wc19_ton_raise", "rohit_asiacup22_trophy", "rohit_trophy_2025", "rohit_wc19_ton_flags", "rohit_92_grid", "dhoni_rohit_caps",
               "rohit_ct25_potm", "rohit_captain_point", "dhoni_rohit_hug", "dhoni_rohit_ipl_toss"] + ST("barbados_interview_11.3", "mi_throne_king_7.9"),
}
USE, RECENT, POOL = {}, [], ["young"]
_side = [0]


def mark(name):
    USE[name] = USE.get(name, 0) + 1
    RECENT.append(name)
    del RECENT[:-8]


def pick(pool=None):
    cands = POOLS[pool or POOL[0]]
    fresh = [c for c in cands if c not in RECENT] or cands
    best = min(fresh, key=lambda c: (USE.get(c, 0), cands.index(c)))
    mark(best)
    return best


def want(img):
    """An explicitly chosen photo, unless it was on screen in the last few scenes (then a fresh one from the pool)."""
    if img in RECENT[-5:]:
        return pick()
    mark(img)
    return img


def U(t):
    return html.unescape(t)


def hl(line, hi):
    line = U(line)
    for h in hi:
        h = U(h)
        if h in line:
            line = line.replace(h, f"*{h}*", 1)
    return line


def nextside():
    _side[0] += 1
    return "right" if _side[0] % 2 else "left"


TXT_L, TXT_R = (120, 800), (1080, 740)   # text columns beside a side photo (photo cx 1390 / 530, w 800)


def media_side(a, b, mode, pos, img=None, vid=None, vin=0.0, label=None, w=800, dim=None):
    """Photo (polaroid) or clip (TV set) on one side. Nothing given: a fresh photo from the chapter pool."""
    if vid:
        tw = 1020 if w >= 800 else 880
        cx = 1920 - 40 - tw / 2 if pos == "right" else 40 + tw / 2
        return tvclip(vid, a, b, cx, 500, tw, mode, label or "", vin=vin, pos="50% 35%")
    if img == "none":   # nothing relevant to show: the type takes the whole frame, centred
        NOMEDIA[0] = True
        return None
    name = want(img) if img else pick()
    return side(name, a, b, pos=pos, mode=mode, label=label, w=w, dim=dim)


NOMEDIA = [False]


def text_col(a, b, items, mode, pos, top=None):
    if NOMEDIA[0]:
        return words(a, b, items, mode, x=260, width=1400, align="center", top=top)
    x, width = TXT_L if pos == "left" else TXT_R
    return words(a, b, items, mode, x=x, width=width, top=top)


def stagger(a, b, n, first=0.15, gap=None):
    g = gap if gap is not None else min(0.9, max(0.3, (b - a) * 0.45 / max(1, n)))
    return [round(a + first + k * g, 3) for k in range(n)]


# old scene types, redone -----------------------------------------------------

def photo(name, a, b, side_="right", tag=None, head=None, sub=None, box=None, size=74, bg=True, mode="ink"):
    pos = "right" if side_ in ("right", "center") else "left"
    media_side(a, b, mode, pos, img=name, label=U(tag) if tag else None)
    items, ts = [], stagger(a, b, 3, 0.35, 0.5)
    if head:
        items.append(("cap", U(head), ts[0]))
    if sub:
        items.append(("ser", U(sub), ts[1]))
    if items:
        text_col(a, b, items, mode, "left" if pos == "right" else "right")


def vcard(name, a, b, vin=0.0, side_="right", tag=None, head=None, sub=None, box=None, size=74, cap=2.0, mode="ink"):
    if side_ == "center" or not (tag or head or sub):
        tvclip(name, a, b, 960, 500, 1400, mode, VCREDIT.get(name, ""), vin=vin, pos="50% 35%")
        return
    pos = "right" if side_ == "right" else "left"
    media_side(a, b, mode, pos, vid=name, vin=vin)
    items, ts = [], stagger(a, b, 3, 0.3, 0.45)
    if tag:
        items.append(("tag", U(tag), ts[0]))
    if head:
        items.append(("cap", U(head), ts[1]))
    if sub:
        items.append(("ser", U(sub), ts[2]))
    x, width = (100, 780) if pos == "right" else (1100, 760)
    words(a, b, items, mode, x=x, width=width)


def vfull(name, a, b, vin=0.0, tag=None, mode="ink"):
    tvclip(name, a, b, 960, 505, 1400, mode, VCREDIT.get(name, ""), vin=vin, pos="50% 35%")
    if tag:
        words(a, b, [("tag", U(tag), a + 0.5)], mode, x=280, width=1400, top=40)


def _numsize(big, size, avail=800):
    return int(min(size, avail / (0.5 * max(2, len(big)))))


def stat(a, b, big, label, sub=None, img=None, vid=None, vin=0.0, side_="right", color=Y, size=300, quick=False, mode="ink"):
    pos = side_ if side_ in ("left", "right") else "right"
    media_side(a, b, mode, pos, img=img, vid=vid, vin=vin)
    count = bool(re.fullmatch(r"\d+\*?", big)) and not re.fullmatch(r"(19|20)\d\d", big)
    bignum(a, b, a + 0.25, U(big), U(label).upper(), mode, x=None if NOMEDIA[0] else 120 if pos == "right" else 1090,
           size=_numsize(big, size + 40, 1500 if NOMEDIA[0] else 800),
           count=count, sub=U(sub) if sub else None)


def wordsc(a, b, lines, tag=None, img=None, vid=None, vin=0.0, size=120, color="#fff", hi=(), mode="paper"):
    pos = nextside()
    media_side(a, b, mode, pos, img=img, vid=vid, vin=vin)
    lines = [hl(x, hi) for x in lines]
    ts = stagger(a, b, len(lines) + 1, 0.2)
    items = ([("tag", U(tag), ts[0])] if tag else [])
    big = sum(len(x) for x in lines) <= 18
    items += [("big" if big else "cap", ln, ts[k + 1]) for k, ln in enumerate(lines)]
    text_col(a, b, items, mode, "left" if pos == "right" else "right")


def chapter(a, b, num, title, year=None, img=None, vid=None, vin=0.0, mode="yel"):
    media_side(a, b, mode, "right", img=img, vid=vid, vin=vin)
    items = [("tag", f"CHAPTER {num}", a + 0.15), ("big", U(title), a + 0.45)]
    if year and year.isdigit():
        items.append(("ser", year, a + 0.9))
    text_col(a, b, items, mode, "left")


def quote(a, b, text, who, img=None, side_="right", size=64, mode="paper"):
    pos = "left" if side_ == "right" else "right"   # photo opposite the quote
    media_side(a, b, mode, pos, img=img)
    items = [("q", "\u201c" + U(text).strip("\u201c\u201d\"") + "\u201d", a + 0.3), ("tag", U(who), a + 1.0)]
    text_col(a, b, items, mode, "right" if pos == "left" else "left")


def listing(a, b, items, title=None, times=None, img=None, vid=None, vin=0.0, strike=False, mark="\u2022", mode="paper"):
    media_side(a, b, mode, "left", img=img, vid=vid, vin=vin, w=700)
    times = times or stagger(a, b, len(items))
    m = "x" if strike else ("ok" if mark in ("&#10003;", "&#127942;") else "")
    longest = max(len(U(x)) for x in items)
    fs = 76 if longest <= 18 else 62 if longest <= 26 else 52 if longest <= 36 else 46
    if len(items) >= 5:
        fs = min(fs, 56)
    h = len(items) * fs * 1.38
    top = int(560 - h / 2)
    lx = 510 if NOMEDIA[0] else 960
    if title:
        words(a, b, [("tag", U(title), a + 0.1)], mode, x=lx, width=900, top=top - 90)
    rows(a, b, [(U(x), max(a + 0.2, t), m, False) for x, t in zip(items, times)], mode, x=lx, top=top, width=900, fs=fs)


def years_row(a, b, yrs, times, label, vid=None, vin=0.0, mode="ink"):
    tvclip(vid, a, b, 960, 330, 1000, mode, U(label), vin=vin, pos="50% 35%")
    w = len(yrs) * 240 + (len(yrs) - 1) * 34
    chips(a, b, [(y, max(a + 0.2, t), "hi" if k == len(yrs) - 1 else "plain") for k, (y, t) in enumerate(zip(yrs, times))], mode,
          top=740, x=int(960 - w / 2))


def versus(a, b, A_, B_, img=None, mode="ink"):
    media_side(a, b, mode, "left", img=img, w=700)
    i = nid("vs")
    card = lambda k, v: (f'<div class="vs-card vs-{mode}" id="{i}c{k}"><div class="vs-big">{esc(U(v[0]))}</div>'  # noqa: E731
                         f'<div><div class="vs-name">{esc(U(v[1]))}</div><div class="vs-sub">{esc(U(v[2]))}</div></div></div>')
    add(f'<div class="clip vsw" {ca(a, b - a)} style="z-index:{z(5)}">{card(0, A_)}<div class="vs-vs" id="{i}v">VS</div>{card(1, B_)}</div>')
    enter(f"#{i}c0", a + 0.15, "slideR", 0.6)
    enter(f"#{i}v", a + 0.6, "pop", 0.4)
    enter(f"#{i}c1", a + 0.9, "slideR", 0.6)
    cue(a + 0.6, "impact", 0.5)


def subscribe(a, b, line, sub=None, mode="ink", img=None):
    media_side(a, b, mode, "right", img=img)
    items = [("cap", U(line), a + 0.2)] + ([("ser", U(sub), a + 0.8)] if sub else [])
    text_col(a, b, items, mode, "left")
    subscribe_chip(a + 0.4, min(4.0, b - a - 0.2))


# ----------------------------------------------------------------------------- the new hook

def hook_title(a, b):
    side("rohit_captain_point", a, b, pos="right", mode="ink", style="zoom")
    mark("rohit_captain_point")
    words(a, b, [("cap", "REMOVED *TWICE\u2026*", a), ("big", "CAPTAIN AGAIN? \U0001F633", a)], "ink", x=TXT_L[0], width=TXT_L[1])


def hook_dec23(a, b):
    side("rohit_mi_45_back", a, b, pos="right", mode="paper", label="MUMBAI INDIANS")
    mark("rohit_mi_45_back")
    text_col(a, b, [("tag", "15 DECEMBER 2023", a + 0.1), ("cap", "Removed as", a + 0.4), ("big", "*MI captain*", a + 0.7)], "paper", "left")


def hook_trophies(a, b):
    tvclip("mi_5_trophies", a, b, 960, 330, 1000, "ink", "5 IPL TITLES AS CAPTAIN", vin=3.0, pos="50% 35%")
    yrs = ["2013", "2015", "2017", "2019", "2020"]
    t_end = HT_(1, 0.78)
    ts = [round(a + 0.3 + k * min(0.45, (t_end - a - 0.6) / 5), 3) for k in range(5)]
    w = 5 * 240 + 4 * 34
    i = chips(a, b, [(y, t, "x") for y, t in zip(yrs, ts)], "ink", top=740, x=int(960 - w / 2))
    for k in range(5):
        anim(f'tl.fromTo("#{i}x{k}",{{scaleX:0}},{{scaleX:1,duration:0.25,ease:"power2.out"}},{L(t_end + k * 0.07)})')
        anim(f'tl.to("#{i}c{k}",{{opacity:.45,duration:0.3}},{L(t_end + k * 0.07)})')
    cue(t_end, "impact", 0.7)


def hook_oct25(a, b):
    side("gill_odi_captain_rohit_inset", a, b, pos="right", mode="yel", label="NEW ODI CAPTAIN: GILL")
    mark("gill_odi_captain_rohit_inset")
    text_col(a, b, [("tag", "OCTOBER 2025", a + 0.1), ("cap", "India ODI captaincy:", a + 0.4), ("big", "*GONE.*", HT_(2, 0.6))], "yel", "left")


def hook_7months(a, b):
    side("rohit_trophy_2025", a, b, pos="right", mode="ink", label="CHAMPIONS TROPHY 2025")
    mark("rohit_trophy_2025")
    bignum(a, b, a + 0.3, "7", "MONTHS LATER", "ink", x=TXT_L[0], size=380, sub="after winning the *Champions Trophy*")


def hook_world(a, b):
    i = side("rohit_sydney_bench", a, b, pos="left", mode="paper", dim=HT_(4, 0.55))
    mark("rohit_sydney_bench")
    text_col(a, b, [("tag", "THE WORLD SAID", a + 0.1), ("q", "\u201cHis captaincy chapter is *over*.\u201d", a + 0.5)], "paper", "right")


def hook_call(a, b):
    t9, tc = HT_(5, 0.42), HT_(5, 0.78)
    p, _ = ph("rohit_mi_bat_raise")
    mark("rohit_mi_bat_raise")
    i = nid("ph")
    add(f'<div class="clip phone" id="{i}" {ca(a, b - a)} style="z-index:{z(5)}"><div class="ph-scr"><img src="{media(p)}">'
        f'<div class="ph-call" id="{i}c"><div class="ph-in">INCOMING CALL</div>'
        f'<div class="ph-who">MUMBAI<br>INDIANS</div><div class="ph-bt"><i class="ph-no">\u2715</i><i class="ph-ok" id="{i}k">\u260E</i></div></div></div></div>')
    enter(f"#{i}", a + 0.1, "rise", 0.7)
    anim(f'tl.fromTo("#{i}c",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.45,ease:"power3.out"}},{L(tc)})')
    n = max(1, int((b - tc - 0.4) / 0.9))
    anim(f'tl.fromTo("#{i}",{{rotation:0}},{{keyframes:[{{rotation:-3,duration:0.06}},{{rotation:3,duration:0.06}},{{rotation:-3,duration:0.06}},'
         f'{{rotation:2,duration:0.06}},{{rotation:0,duration:0.06}}],repeat:{n},repeatDelay:0.6}},{L(tc + 0.3)})')
    anim(f'tl.fromTo("#{i}k",{{scale:1}},{{scale:1.18,duration:0.45,yoyo:true,repeat:{2 * n + 1},ease:"sine.inOut"}},{L(tc + 0.3)})')
    for k in range(n + 1):
        cue(tc + 0.3 + k * 0.9, "tick", 0.5)
    credit(a, b, "PHOTO: MUMBAI INDIANS", "ink")
    bignum(a, b, a + 0.3, "9th", "MUMBAI INDIANS, IPL 2026", "ink", x=TXT_L[0], size=360, count=False, lead="November 2026\u2026")


def hook_answer(a, b):
    side("st:lost_captaincy_25.4", a, b, pos="right", mode="yel", style="flip")
    mark("st:lost_captaincy_25.4")
    text_col(a, b, [("tag", "HIS FIRST ANSWER", a + 0.1), ("big", "\u201cI'M NOT", HT_(6, 0.55)), ("big", "*READY.*\u201d", HT_(6, 0.7))], "yel", "left")


def hook_40(a, b):
    side("rohit_mi_45_back", a, b, pos="right", mode="ink", label="MUMBAI INDIANS")
    mark("rohit_mi_45_back")
    bignum(a, b, HT_(7, 0.2), "40", "YEARS OLD", "ink", x=TXT_L[0], size=340, top=150)
    words(a, b, [("cap", "Captain of the team", HT_(7, 0.55)), ("big", "that *dropped him?*", HT_(7, 0.75))], "ink", x=TXT_L[0], width=TXT_L[1], top=600)


def hook_rewind(a, b):
    i = nid("rw")
    add(f'<div class="clip wbox" {ca(a, b - a)} style="left:0;right:0;top:330px;text-align:center;z-index:{z(5)}">'
        f'<div class="w-tag tag-paper" id="{i}t">\u23EA REWIND</div><div class="w-num" style="color:{INK};font-size:340px" id="{i}">2026</div><div class="w-ser" style="color:{INK};font-size:52px;margin-top:10px">Where it all began.</div></div>')
    enter(f"#{i}t", a + 0.1, "pop", 0.4)
    anim(f'(()=>{{const o={{v:2026}},e=document.getElementById("{i}");tl.to(o,{{v:1987,duration:{max(1.0, min(2.4, b - a - 0.8)):.2f},'
         f'ease:"power2.inOut",onUpdate:()=>{{e.textContent=Math.round(o.v)}}}},{L(a + 0.4)})}})()')
    for k in range(10):
        cue(a + 0.4 + k * 0.22, "tick", 0.35)


# ----------------------------------------------------------------------------- the edit

DEFAULT_MODE = {"photo": ["ink", "paper"], "vcard": ["ink"], "vfull": ["ink"], "stat": ["yel", "ink"], "words": ["paper", "ink"],
                "chapter": ["yel"], "quote": ["paper"], "listing": ["paper", "ink"], "years_row": ["ink"], "versus": ["ink", "paper"],
                "subscribe": ["ink"]}
FN = {"photo": photo, "vcard": vcard, "vfull": vfull, "stat": stat, "words": wordsc, "chapter": chapter, "quote": quote,
      "listing": listing, "years_row": years_row, "versus": versus, "subscribe": subscribe}


def scenes():
    sc = []
    ctr = {}

    def at(t, typ, *args, pool=None, **kw):
        sc.append([t, typ, args, kw, pool])

    def hk(t, mode, f):
        sc.append([t, "hook", (f,), {"_mode": mode}, None])

    P = lambda t, *a, **k: at(t, "photo", *a, **k)  # noqa: E731

    # ---------------- NEW HOOK
    hk(0.0, "ink", hook_title)
    hk(max(2.9, HT_(0, 0.62)), "paper", hook_dec23)
    hk(HT_(1), "ink", hook_trophies)
    hk(HT_(2), "yel", hook_oct25)
    hk(HT_(3), "ink", hook_7months)
    hk(HT_(4), "paper", hook_world)
    hk(HT_(5), "ink", hook_call)
    hk(HT_(6), "yel", hook_answer)
    hk(HT_(7), "ink", hook_40)
    hk(HT_(8), "paper", hook_rewind)
    # ---------------- CTA + into the story
    at(T(15), "subscribe", "If you're a true cricket fan, you must follow this page.", "Subscribe to The Cricket Lounge.", pool="mi", img="asiacup18_trophy")
    at(T(16), "words", ["Not just a career.", "A comeback story."], hi=("comeback story.",), img="none")
    # ---------------- 1: THE BEGINNING
    at(T(17), "chapter", 1, "The Beginning", "1987", img="none", pool="young")
    at(T(18), "vfull", "young_20yo", 71.0, tag="NO TROPHIES. NO CAPTAINCY. NO GUARANTEE.")
    at(T(19), "stat", "30 April 1987", "Born in Nagpur", sub="Raised in Borivali, Mumbai", size=170, img="none")
    at(T(20), "words", ["Money was tight.", "Raised by grandparents", "and his uncle."], hi=("grandparents", "uncle"), img="none")
    at(T(21), "words", ["He wanted to be", "an OFF-SPINNER."], hi=("OFF-SPINNER.",), tag="THE FIRST DREAM", img="none")
    at(T(22), "vcard", "dinesh_lad", 30.0, "right", tag="THE COACH", head="Dinesh Lad", pool="lad")
    at(T(23), "vcard", "dinesh_lad", 55.0, "left", head="No money for fees.", sub="Lad sir got him a scholarship.")
    at(T(24), "vcard", "dinesh_lad", 84.0, "right", head="A new turn")
    at(T(25), "words", ["BOWLER", "\u2193 BATTER"], hi=("BATTER",), vid="young_20yo", vin=100, pool="young")
    at(T(26), "vcard", "young_20yo", 60.0, "right", tag="MUMBAI", head="Runs everywhere", sub="School cricket, then domestic cricket.")
    at(T(27), "stat", "2007", "India debut", img="st:young_20yo_46.9")
    at(T(28), "vcard", "young_20yo", 36.0, "left", tag="T20 WORLD CUP 2007", head="Making a name")
    at(T(29), "stat", "30*", "vs Pakistan, T20 World Cup final", vid="young_20yo", vin=64)
    at(T(30), "words", ["A World Cup winner", "at 20."], hi=("at 20.",), img="st:young_20yo_113.9")
    # ---------------- 2: TALENT vs CONSISTENCY
    at(T(31), "chapter", 2, "Talent vs Consistency", "2008", vid="young_20yo", vin=113.0)
    at(T(32), "vfull", "young_20yo", 54.0, tag="TALENT. TIMING. RANGE.")
    at(T(33), "words", ["Brilliant one day.", "Struggling the next."], hi=("Struggling",), img="none")
    at(T(34), "listing", ["Middle order", "Opening experiments", "Dropped from the XI"], title="TEAM MANAGEMENT",
       times=[T(34, 1.0), T(34, 3.6), T(34, 6.5)], img="none")
    at(T(35), "stat", "2011", "A World Cup at home", img="none")
    at(T(36), "listing", ["Sachin Tendulkar", "Virender Sehwag", "Gautam Gambhir", "Virat Kohli", "Rohit Sharma"], title="2011 WORLD CUP SQUAD",
       times=[T(36, 0.2), T(36, 0.6), T(36, 1.0), T(36, 1.4), T(36, 2.2)], mark="\u2014")
    at(T(36, 3.4), "words", ["NOT IN", "THE SQUAD."], hi=("THE SQUAD.",))
    at(T(37), "vcard", "young_20yo", 92.0, "right", head="A World Cup winner in 2007.", sub="Left out at home in 2011.")
    at(T(38), "words", ["India: world champions.", "Rohit: watching."], hi=("watching.",))
    at(T(39), "words", ["Talent is not enough.", "You prove it again", "and again."], hi=("again",))
    # ---------------- 3: THE OPENER
    at(T(40), "chapter", 3, "The Opener", "2013", img="dhoni_rohit_hug", pool="opener")
    P(T(41), "dhoni_rohit_caps", "right", tag="CHAMPIONS TROPHY 2013", head="Dhoni's big decision")
    at(T(42), "words", ["MIDDLE ORDER", "\u2192 OPENER"], hi=("\u2192 OPENER",))
    P(T(43), "dhoni_rohit_hug", "left", head="A huge gamble", sub="He was known for being inconsistent.")
    at(T(44), "vcard", "knock_264", 3.0, "right", head="The game changed")
    at(T(45), "listing", ["Field restrictions in the powerplay", "Time to build an innings", "Freedom to play his natural game"],
       title="WHY OPENING WORKED", times=[T(45, 0.4), T(45, 3.6), T(45, 7.0)], vid="knock_264", vin=12)
    at(T(46), "stat", "2013", "Champions Trophy won", sub="Opening with Shikhar Dhawan", img="dhoni_rohit_caps")
    at(T(47), "words", ["The real", "transformation\u2026"], hi=("transformation\u2026",))
    at(T(48), "stat", "209", "vs Australia, Bengaluru 2013", sub="His first ODI double hundred", img="st:knock_264_21.1")
    at(T(49), "stat", "264", "vs Sri Lanka, Kolkata 2014", sub="Still the highest score in ODI history", vid="knock_264", vin=25)
    at(T(50), "stat", "208*", "vs Sri Lanka, Mohali 2017", vid="rohit_ritika", vin=16)
    at(T(51), "stat", "3", "ODI double hundreds", sub="A record that is incredibly hard to break", img="st:rohit_ritika_37.7", size=360)
    P(T(53), "rohit_wc19_shot", "right", head="Not just big scores", pool="wc19")
    P(T(54), "rohit_wc19_six_pak", "left", tag="2019 WORLD CUP", head="A tournament for history")
    at(T(55), "stat", "5", "centuries in one World Cup", img="rohit_wc19_ton_raise", size=360)
    P(T(56), "rohit_wc19_ton_flags", "left", head="Nobody had ever done it", sub="Most hundreds in a single World Cup.")
    at(T(57), "stat", "648", "runs at the 2019 World Cup", img="rohit_wc19_ton_sa")
    at(T(58), "words", ["One more challenge\u2026"], pool="test")
    at(T(59), "words", ["TEST CRICKET."], hi=("TEST CRICKET.",))
    at(T(60), "words", ["White-ball star.", "Test spot? Not secure."], hi=("Not secure.",))
    at(T(61), "listing", ["A chance in the middle order", "Injuries", "Questions over his form"], title="IN AND OUT",
       times=[T(61, 0.3), T(61, 2.6), T(61, 5.4)])
    at(T(62), "stat", "2019", "Opening in Tests", sub="vs South Africa, Visakhapatnam", img="none")
    at(T(63), "stat", "176 & 127", "A hundred in both innings", sub="His first Test as an opener", size=200, img="none")
    at(T(64), "words", ["Not just a", "white-ball specialist."], hi=("white-ball specialist.",))
    # ---------------- 4: THE CAPTAIN
    at(T(66), "chapter", 4, "The Captain", "2013", vid="mi_5_trophies", vin=(0.0, 2.6), pool="mi")
    P(T(67), "rohit_mi_bat_raise", "right", head="A new chapter: captaincy")
    at(T(68), "vfull", "mi_5_trophies", (2.6, 5.2), tag="MUMBAI INDIANS CAPTAIN, 2013")
    at(T(69), "words", ["First IPL title.", "The same year."], hi=("The same year.",), img="none")
    at(T(70), "years_row", ["2013", "2015", "2017", "2019", "2020"], [T(70, 0.1), T(70, 1.2), T(70, 2.2), T(70, 3.2), T(70, 4.4)],
       "IPL TITLES AS CAPTAIN", vid="mi_5_trophies", vin=3)
    at(T(71), "stat", "5", "IPL titles", sub="Joint-most by any captain", vid="mi_throne_king", vin=8, size=360)
    at(T(73), "words", ["Not just star players."])
    P(T(74), "rohit_captain_point", "right", tag="HIS STYLE", head="Calm. Backs his players.", sub="Trusts the ones other teams would not.")
    at(T(76), "listing", ["Jasprit Bumrah", "Hardik Pandya", "Suryakumar Yadav"], title="GREW UP AT MI",
       times=[T(76, 0.2), T(76, 1.4), T(76, 2.6)], img="hardik_mi_fist")
    P(T(77), "rohit_mi_45_back", "left", head="Team first")
    P(T(78), "kohli_rohit_asiacup22", "right", head="India captain", pool="india")
    at(T(79), "vfull", "asiacup18_final", 133.0, tag="ASIA CUP 2018")
    P(T(80), "rohit_asiacup22_trophy", "right", tag="2022", head="Full-time India captain")
    at(T(81), "words", ["A different vision."])
    at(T(82), "words", ["FEARLESS."], hi=("FEARLESS.",), vid="wc23_final_out", vin=10)
    at(T(83), "vcard", "wc23_final_out", 8.0, "right", head="Pressure from ball 1", sub="Not saving wickets for the end.")
    at(T(84), "stat", "2023", "World Cup at home", img="rohit_captain_point")
    at(T(85), "vcard", "wc23_final_out", 12.0, "left", head="Fast starts", sub="The captain leading from the front.")
    at(T(86), "stat", "10", "wins in a row", sub="2023 World Cup", size=360)
    P(T(87), "asiacup23_trophy", "right", head="Dominant everywhere", sub="Batting. Bowling. Fielding.")
    # ---------------- 5: AHMEDABAD
    at(T(89), "chapter", 5, "19 November 2023", None, vid="ahmedabad_dejected", vin=0, pool="ahd")
    at(T(90), "words", ["AHMEDABAD."], vid="wc23_final_out", vin=0)
    at(T(91), "vcard", "wc23_final_out", 0.0, "center")
    at(T(93), "vcard", "wc23_final_out", 26.0, "right", head="Australia win the final")
    at(T(94), "stat", "47", "off 31 balls in the final", vid="wc23_final_out", vin=14)
    at(T(95), "vfull", "ahmedabad_dejected", 0.0)
    at(T(96, 5.0), "vfull", "ahmedabad_dejected", 12.0)
    at(T(97), "vfull", "ahmedabad_dejected", 24.0, tag="SO CLOSE")
    at(T(98), "subscribe", "Records are only half the story.", "Subscribe. The most unexpected chapter is still to come.")
    # ---------------- 6: THE SNUB
    at(T(100), "chapter", 6, "The Snub", "2024", img="hardik_mi_unveil", pool="snub")
    P(T(101), "hardik_mi_unveil", "right", tag="DECEMBER 2023", head="Hardik Pandya named MI captain")
    P(T(102), "rohit_mi_45_back", "left", head="5 titles. No longer captain.")
    at(T(103), "words", ["Fans divided."], hi=("divided.",), img="hardik_mi_fist")
    P(T(105), "rohit_mi_bat_raise", "right", tag="IPL 2024", head="Wankhede", sub="The home crowd turned uncomfortable.")
    P(T(107), "dhoni_rohit_ipl_toss", "left", head="No noise. Just cricket.")
    # ---------------- 7: BARBADOS
    at(T(108), "chapter", 7, "Barbados", "2024", vid="barbados_interview", vin=4, pool="barb")
    at(T(109), "words", ["One more shot at", "a World Cup."], hi=("a World Cup.",))
    P(T(110), "rohit_92_grid", "left", head="Aggressive from ball 1")
    at(T(111), "stat", "92", "off 41 balls vs Australia", img="st:barbados_interview_33.8", size=340)
    at(T(112), "words", ["Semi-final vs England.", "Rohit delivers again."], hi=("again.",))
    at(T(113), "vcard", "barbados_interview", 0.0, "right", tag="FINAL vs SOUTH AFRICA", head="Barbados")
    at(T(115), "words", ["The chance he missed", "in Ahmedabad."], hi=("Ahmedabad.",), vid="ahmedabad_dejected", vin=18)
    at(T(116), "vcard", "barbados_interview", 4.0, "left", tag="29 JUNE 2024", head="T20 World Cup champions")
    at(T(117), "vcard", "barbados_interview", 30.0, "right", head="Goodbye, T20Is", sub="Retired with the trophy.")
    at(T(118), "vcard", "barbados_interview", 36.0, "left", head="Where it started.", sub="Where it ended. With a World Cup.")
    # ---------------- 8: THE FALL
    at(T(119), "chapter", 8, "The Fall", "2025", vid="nz_pune_2024", vin=0, pool="fall")
    at(T(120), "vfull", "nz_pune_2024", 3.0, tag="INDIA vs NEW ZEALAND, 2024")
    at(T(121), "stat", "0\u20133", "at home vs New Zealand", sub="A historic low", vid="nz_pune_2024", vin=36)
    at(T(122), "vfull", "nz_pune_2024", 27.0, tag="QUESTIONS OVER THE CAPTAIN")
    P(T(123), "rohit_sydney_balcony", "right", tag="AUSTRALIA 2024\u201325", head="Form deserted him")
    P(T(124), "rohit_sydney_bench", "left", tag="SYDNEY TEST", head="He left himself out")
    at(T(125), "quote", "I have stood down from this Test, but I am not going anywhere.", "ROHIT SHARMA, JANUARY 2025", img="rohit_sydney_balcony")
    at(T(126), "words", ["The speculation grew."])
    at(T(127), "stat", "May 2025", "Retires from Test cricket", img="st:nz_pune_2024_3.3", size=150)
    at(T(128), "words", ["Goodbye to", "his second innings."], hi=("second innings.",))
    P(T(129), "gill_odi_captain_rohit_inset", "right", tag="OCTOBER 2025", head="Shubman Gill: new ODI captain")
    P(T(130), "gill_captain_graphic", "left", head="Rohit: senior player")
    at(T(131), "words", ["Is this the end?"], hi=("end?",))
    P(T(132), "rohit_trophy_2025", "right", head="He answered with the bat", pool="answer")
    at(T(133), "quote", "I'm enjoying my game since the last couple of years\u2026 since October, when I lost my captaincy.", "ROHIT SHARMA",
       img="rohit_ct25_potm")
    at(T(135), "words", ["\u201cI LOST", "MY CAPTAINCY.\u201d"], hi=("LOST",), vid="lost_captaincy", vin=10)
    at(T(136), "words", ["Not \u201cI left it.\u201d"])
    at(T(137), "words", ["\u201cI LOST", "MY CAPTAINCY.\u201d"], hi=("LOST",), vid="lost_captaincy", vin=30)
    P(T(138), "rohit_trophy_2025", "right", head="The weight of one line", sub="From a captain who won India ICC trophies.")
    P(T(139), "rohit_captain_point", "left", head="All he wanted: to play")
    # ---------------- 9: THE ANSWER
    at(T(140), "chapter", 9, "The Answer", "2025", img="rohit_trophy_2025")
    at(T(141), "stat", "121*", "vs Australia, Sydney", sub="Never take Rohit lightly", img="none")
    P(T(142), "rohit_ct25_potm", "right", tag="CHAMPIONS TROPHY 2025", head="Leading India again")
    at(T(143), "stat", "76", "in the final vs New Zealand", sub="Player of the Match", img="rohit_ct25_potm", size=340)
    at(T(144), "listing", ["T20 World Cup 2024", "Champions Trophy 2025"], title="ICC TROPHIES AS CAPTAIN",
       times=[T(144, 0.4), T(144, 2.6)], img="rohit_trophy_2025", mark="&#127942;")
    at(T(145), "chapter", 10, "Still Here", "2026", img="rohit_captain_point", pool="legacy")
    P(T(146), "rohit_captain_point", "right", tag="2026", head="Still in the conversation")
    at(T(147), "listing", ["His future?", "His form?", "The 2027 World Cup?"], title="THE QUESTIONS", times=[T(147, 0.3), T(147, 2.8), T(147, 5.2)])
    P(T(148), "rohit_trophy_2025", "right", head="Count him out", sub="At your own risk.")
    at(T(150), "chapter", 11, "Back to Mumbai", "2027", vid="mi_throne_king", vin=0, pool="mi")
    at(T(151), "stat", "9th", "Mumbai Indians in IPL 2026", img="rohit_mi_45_back")
    P(T(152), "rohit_mi_bat_raise", "left", head="An unexpected situation")
    at(T(153), "words", ["Built a dynasty.", "Removed as captain.", "Now they want him back."], hi=("back.",), vid="mi_5_trophies", vin=2)
    at(T(154), "words", ["IPL 2027.", "The call."], hi=("The call.",))
    at(T(155), "quote", "I'm not prepared for this right now.", "ROHIT SHARMA", img="rohit_mi_45_back")
    at(T(156), "vfull", "mi_5_trophies", 4.0, tag="5 TITLES. YEARS AS LEADER.")
    P(T(157), "rohit_mi_bat_raise", "right", tag="IPL 2027", head="Captaincy accepted")
    at(T(158), "vfull", "mi_throne_king", 8.0, tag="A NEW CHAPTER")
    at(T(159), "versus", ("2027", "World Cup", "the race for a place"), ("MI", "Captain", "leading again"), img="rohit_captain_point")
    at(T(160), "stat", "40", "Rohit's age in April 2027", size=380)
    P(T(161), "rohit_wc19_ton_raise", "right", head="Comebacks over age")
    at(T(163), "words", ["The biggest challenge", "is still to come."], hi=("still to come.",))
    at(T(164), "stat", "2027", "ODI World Cup", sub="The final chapter, or one more comeback?", size=320)
    at(T(166), "subscribe", "Never underestimate Rohit Sharma.", "Subscribe. We'll cover every moment of this journey.")
    # ---------------- 12: LEGACY
    at(T(167), "chapter", 12, "Legacy", None, img="rohit_wc19_ton_flags", pool="legacy")
    at(T(168), "listing", ["ODI double centuries", "World Cup records", "IPL trophies", "Asia Cup", "T20 World Cup", "Champions Trophy"],
       title="WHAT HE WON", times=[T(168, 0.2), T(168, 1.6), T(168, 2.9), T(168, 4.0), T(168, 4.9), T(169, 0.1)],
       img="rohit_asiacup22_trophy", mark="&#10003;")
    at(T(170), "listing", ["Left out of the 2011 World Cup", "Struggles in Test cricket", "Losing the 2023 World Cup final",
                           "Losing the MI captaincy", "0\u20133 at home vs New Zealand", "Test retirement"],
       title="WHAT HE LOST", times=[T(170, 0.3), T(171, 0.1), T(171, 2.4), T(171, 4.6), T(171, 7.0), T(171, 10.2)], strike=True,
       img="st:ahmedabad_dejected_32.3")
    at(T(172), "versus", ("3", "MS Dhoni", "major ICC trophies"), ("2", "Rohit Sharma", "major ICC trophies"), img="dhoni_rohit_caps")
    P(T(173), "dhoni_rohit_ipl_toss", "right", head="Dhoni's impact: extraordinary")
    P(T(174), "dhoni_rohit_hug", "left", head="But look through a different lens")
    at(T(176), "listing", ["Middle order \u2192 world-class opener", "Inconsistent \u2192 an ODI great",
                           "MI captain \u2192 ICC trophy winner", "Lost the captaincy \u2192 kept going"],
       title="HE REBUILT HIMSELF", times=[T(177), T(178), T(179), T(180)])
    at(T(181), "words", ["Greatest captain? A debate.", "His resilience? No debate."], hi=("No debate.",), img="rohit_wc19_ton_raise")
    at(T(182), "vcard", "barbados_interview", 26.0, "right", head="Every time they wrote him off", sub="A new chapter.")
    at(T(183), "words", ["Greatness is not", "never falling."])
    at(T(184), "words", ["It is how many times", "you get back up."], hi=("get back up.",))
    P(T(185), "rohit_asiacup22_trophy", "right", head="Rohit has shown it, again and again")
    at(T(186), "versus", ("RECORDS", "The batter", "3 double tons, 264"), ("TROPHIES", "The captain", "5 IPL, 2 ICC"), img="rohit_wc19_ton_flags")
    at(T(188), "versus", ("DHONI", "", ""), ("ROHIT", "", ""), img="dhoni_rohit_caps")
    at(T(189), "words", ["Tell us in the comments."], hi=("comments.",))
    at(T(190), "subscribe", "The stories behind the records.", "Subscribe to The Cricket Lounge.")
    at(T(191), "words", ["Records are remembered.", "Stories make legends."], hi=("legends.",), img="rohit_wc19_ton_raise")

    # modes: by scene type, never the same background twice in a row
    out, prev = [], None
    for k, (t, typ, args, kw, pool) in enumerate(sc):
        if typ == "hook":
            mode = kw["_mode"]
        else:
            opts = DEFAULT_MODE[typ]
            ctr[typ] = ctr.get(typ, 0) + 1
            mode = opts[ctr[typ] % len(opts)]
            if mode == prev:
                mode = next((m for m in opts + ["ink", "paper"] if m != prev), mode)
        prev = mode

        def run(a, b, typ=typ, args=args, kw=kw, pool=pool, mode=mode):
            NOMEDIA[0] = False
            if pool:
                POOL[0] = pool
            if typ == "hook":
                return args[0](a, b)
            return FN[typ](*args[:1], a, b, *args[1:], mode=mode, **kw) if typ in ("photo", "vcard", "vfull") else \
                FN[typ](a, b, *args, mode=mode, **kw)
        out.append((round(t, 3), mode, run))
    return out


def chunk_bounds(sc, target=150.0):
    """Chunk 0 is the hook alone, so the body chunks render the same whatever the hook VO's length."""
    he = T(CUT_I)
    bounds, last = [0.0, he], he
    for t, _, _ in sc[1:]:
        if t > he and t - last >= target:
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
.row{{position:relative;display:flex;align-items:center;gap:26px;font-family:"Anton";font-size:var(--fs,72px);line-height:1.08;margin-bottom:calc(var(--fs,72px)*.3);width:fit-content}}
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
.vsw{{position:absolute;left:960px;top:50%;transform:translateY(-52%);width:880px}}
.vs-card{{display:flex;align-items:center;gap:36px;padding:28px 40px;border-radius:24px;box-shadow:0 24px 60px rgba(0,0,0,.3)}}
.vs-ink{{background:#26272c;color:#fff}}.vs-paper,.vs-yel{{background:#fff;color:{INK}}}
.vs-big{{font-family:"Anton";font-size:112px;line-height:1;color:{Y};min-width:150px}}
.vs-paper .vs-big,.vs-yel .vs-big{{color:{INK}}}
.vs-name{{font-family:"Anton";font-size:54px;line-height:1.05;text-transform:uppercase}}
.vs-sub{{font-family:"PF";font-style:italic;font-size:34px;opacity:.85}}
.vs-vs{{margin:18px 0 18px 60px;font-family:"Anton";font-size:64px;color:#e0483e}}
.phone{{position:absolute;left:1250px;top:120px;width:420px;height:820px;border-radius:64px;background:#0c0c0e;padding:18px;box-sizing:border-box;box-shadow:0 40px 90px rgba(0,0,0,.6),inset 0 0 0 3px #2a2b30;transform-origin:50% 60%}}
.ph-scr{{position:relative;width:100%;height:100%;border-radius:48px;overflow:hidden;background:#000}}
.ph-scr img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.55)}}
.ph-time{{position:absolute;top:70px;left:0;right:0;text-align:center;font-family:"Anton";font-size:64px;color:#fff;letter-spacing:.04em}}
.ph-call{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,75,160,.92),rgba(0,40,100,.96));text-align:center;color:#fff}}
.ph-in{{margin-top:120px;font-weight:800;font-size:22px;letter-spacing:.3em;opacity:.8}}
.ph-who{{margin-top:26px;font-family:"Anton";font-size:76px;line-height:1.02}}
.ph-bt{{position:absolute;left:0;right:0;bottom:90px;display:flex;justify-content:space-around}}
.ph-bt i{{width:100px;height:100px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:48px}}
.ph-no{{background:#e0483e}}.ph-ok{{background:#2fbf5b}}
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
    for f in os.listdir(os.path.join(HERE, "assets", "fonts")):
        shutil.copy(os.path.join(HERE, "assets", "fonts", f), os.path.join(MEDIA, f))
    for n in ("SemiBold", "ExtraBold"):
        shutil.copy(f"/usr/share/fonts/opentype/inter/InterDisplay-{n}.otf", os.path.join(MEDIA, f"InterDisplay-{n}.otf"))
    sc = scenes()
    sc.append((round(DUR + 0.3, 3), "ink", lambda a, b: end_card(a, b)))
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
    json.dump({"total": TOTAL, "events": sorted(events)}, open(os.path.join(HERE, "out", "events2.json"), "w"))
    json.dump(chunks, open(os.path.join(HERE, "out", "chunks2.json"), "w"))
    print("scenes whose first element was pulled earlier:", SCENE["late"])
    print(f"doc {TOTAL:.1f}s, {len(sc)} scenes, {len(chunks)} chunks, {len(events)} sfx")


if __name__ == "__main__":
    build()

