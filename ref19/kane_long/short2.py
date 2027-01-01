#!/usr/bin/env python3
"""9:16 Short cut from the Sir Kane long form: "Sir Bradman, Sir Viv, Sir Kane... so why no Sir Sachin?"

    python3 short.py  ->  out/short_vo.wav, hf_short/c0/index.html, out/short_events.json

VO = pieces of the long form's edited VO (out/vo.wav). Segment times below are in the long form's v1 timeline
(the times doc.py is written in); doc.MAP turns them into out/vo.wav times.
"""
import json
import os
import shutil
import subprocess

import numpy as np

import doc
import engine as E
from engine import BLUE, INK, RED, Y, anim, card, cue, enter, esc, headline, nid, note, num, put, small, stamp, strike, txt

HERE = E.HERE
SR = 48000
VO = os.path.join(HERE, "out", "short_vo2.wav")   # the user's own Short VO, retakes cut (see vo_short_edit below)
ANCH = {  # label -> [(v1 long-form time, time in the Short VO)]
    "hook": [(23.17, 0.0), (26.95, 4.36), (27.3, 4.8), (27.98, 6.0)],
    "constitution": [(224.85, 6.0), (228.0, 6.1), (229.6, 7.6), (232.4, 9.0)],
    "cta": [(36.40, 9.05), (40.25, 12.85)],
    "art18": [(233.05, 12.87), (233.6, 13.0), (239.9, 17.6), (243.95, 22.0)],
    "equal": [(245.1, 22.0), (252.5, 25.95)],
    "bharat": [(252.82, 26.0), (256.9, 28.0), (259.62, 30.4)],
    "sc": [(260.16, 30.5), (266.2, 35.0), (268.9, 36.6), (272.95, 38.15)],
    "wait": [(273.27, 38.19), (274.5, 39.1), (275.6, 39.6), (278.15, 41.3)],
    "vizzy": [(278.52, 41.31), (282.98, 45.0)],
    "knight": [(291.83, 45.02), (293.2, 45.2), (293.6, 45.6), (293.9, 45.9), (296.2, 46.6), (300.6, 48.4)],
    "1947": [(300.95, 48.41), (304.6, 48.6), (305.2, 49.2), (306.4, 51.3), (308.16, 52.9)],
    "question": [(330.37, 53.0), (333.2, 56.9), (334.0, 57.4), (334.4, 57.7), (336.7, 58.6), (338.7, 61.0)],
}
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VO], capture_output=True, text=True).stdout)
END = 1.6
TOTAL = round(VO_LEN + END, 2)
SUBS2 = [
    (0.0, 3.6, "Sir Don Bradman, Sir Viv Richards, and now Sir Kane Williamson."),
    (4.36, 6.0, "So why not Sir Sachin?"),
    (6.08, 9.0, "The answer is one line, written in our Constitution."),
    (9.11, 12.85, "But first: if you're a true cricket fan, you must follow this page."),
    (12.87, 17.55, "Article 18: apart from military and academic distinctions, the Indian State can't give any title."),
    (17.57, 22.0, "And no Indian citizen can accept a title from a foreign State."),
    (22.0, 26.0, "After independence, India wanted everyone equal. No Sir, no Rai Bahadur."),
    (26.0, 30.33, "That's why Sachin got the Bharat Ratna, the first sportsperson to receive it."),
    (30.53, 35.0, "But in 1995 the Supreme Court made it clear: the Bharat Ratna is not a title."),
    (35.02, 38.1, "So even 'Bharat Ratna Sachin Tendulkar' can't be written officially."),
    (38.19, 41.3, "But wait. An Indian cricketer really was a Sir."),
    (41.31, 44.7, "1936, captain of the England tour: Vizzy."),
    (45.02, 48.4, "He was knighted in the middle of the tour."),
    (48.41, 52.69, "And in 1947, after independence, Vizzy gave up the title himself."),
    (53.0, 56.9, "So if there were no Article 18, who would be India's first Sir?"),
    (56.93, 58.5, "Sachin or Gavaskar?"),
    (58.55, 61.0, "Just one name in the comments, and follow for part 2."),
]


def T(v1):
    """v1 long-form time -> time in the Short VO (piecewise linear per beat)."""
    for pts in ANCH.values():
        if pts[0][0] - 0.3 <= v1 <= pts[-1][0] + 0.3:
            v1 = min(max(v1, pts[0][0]), pts[-1][0])
            for (a, x), (b, y) in zip(pts, pts[1:]):
                if a <= v1 <= b:
                    return x + (y - x) * (v1 - a) / max(1e-6, b - a)
    raise ValueError(v1)


def S(lab):
    return ANCH[lab][0][1]


# ----------------------------------------------------------------------------- vertical setup
W, H = 1080, 1920
E.W, E.H = W, H
E.CSS = E.CSS.replace("width:1920px;height:1080px", f"width:{W}px;height:{H}px")
E.MAP[0] = lambda t: t
E.HF = os.path.join(HERE, "hf_short2")
E.MEDIA = os.path.join(E.HF, "media")
E.EXTRA_CSS[0] = doc.EXTRA + f"""
.subt{{bottom:420px}}.subt span{{max-width:900px;font-size:31px;padding:7px 16px}}
.brand{{right:40px;top:150px}}
.pin{{position:absolute;left:50%;top:62px;transform:translateX(-50%);z-index:960;white-space:nowrap;padding:12px 26px;border-radius:40px;
  background:{INK};color:#F3EFE6;font-family:"IDisp";font-weight:800;font-size:27px;letter-spacing:.02em;box-shadow:0 8px 24px rgba(0,0,0,.25)}}
.pin b{{color:{Y};font-weight:800}}
.page{{width:880px;padding:50px 56px}}.page p{{font-size:44px}}.pgh{{font-size:76px}}
"""
BOARDS = []


def board(lab, mode="paper", trans="in", off=0.0):
    def deco(f):
        BOARDS.append((0.0 if lab == "hook" else S(lab) + off, mode, trans, f))
        return f
    return deco


# ----------------------------------------------------------------------------- boards (times in v1 via T())

@board("hook", "paper", "cut")
def h_hook(a, b):
    txt(a, "Sir Don. Sir Viv. Sir Kane.", 540, 250, size=70, w=980, align="center", anchor="tc")
    for k, (img, lab, pos, t) in enumerate((("bradman", "Sir Don Bradman", "50% 15%", None), ("viv_richards", "Sir Viv Richards", "50% 30%", None),
                                             ("kane_cap_smile", "Sir Kane Williamson", "50% 40%", None))):
        x, y = (300, 600) if k == 0 else (780, 600) if k == 1 else (300, 1080)
        card(a, img, x, y, 400, 420, rot=[-3, 2, 2][k], kind=None, credit=doc.C(img), pos=pos, cap=lab)
    card(T(26.95), "sachin_shades", 780, 1080, 400, 420, rot=-2, kind="slam", credit=doc.C("sachin_shades"), pos="50% 20%", cap="**Sir Sachin?**")
    put('<div id="hq" class="tx" style="left:930px;top:800px;font-size:200px;font-weight:900;color:#C2362B;z-index:12">?</div>')
    enter("#hq", T(27.3), "pop", 0.4)
    E.cam_set(1.0, 540, 960)


@board("cta", "yel", "circle")
def h_cta(a, b):
    put(f'<div id="lg" class="lgw" style="top:560px"><img src="{E.media("assets/logo.png")}" style="width:640px"></div>')
    enter("#lg", a + 0.05, "pop", 0.5)
    txt(a + 0.3, "If you're a true cricket fan,", 540, 820, size=58, w=980, align="center", anchor="tc", color=INK)
    txt(a + 1.5, "you **must** follow this page.", 540, 900, size=58, w=980, align="center", anchor="tc", color=INK)


@board("constitution", "paper", "slideL")
def h_const(a, b):
    txt(a + 0.1, "The answer is **one line**…", 540, 260, size=60, w=960, align="center", anchor="tc")
    txt(T(228.0), "The reason is in our //own// **Constitution**.", 540, 420, size=56, w=960, align="center", anchor="tc")
    put('<div id="bk" class="book" style="left:340px;top:640px"><div class="bk1">THE</div><div class="bk2">CONSTITUTION</div>'
        '<div class="bk1">OF INDIA</div><div class="bkl"></div></div>')
    enter("#bk", T(229.6), "rise", 0.8)
    cue(T(229.6), "impact", 0.4)


@board("art18", "paper", "out")
def h_art18(a, b):
    put('''<div id="pg" class="page" style="left:100px;top:330px"><div class="pgh">Article 18</div><div class="pgs">Abolition of titles</div>
  <p id="a1"><b>(1)</b> No title, not being a military or academic distinction, shall be conferred by the State.</p>
  <p id="a2"><b>(2)</b> No citizen of India shall accept any title from any foreign State.</p></div>''')
    enter("#pg", a + 0.05, "fade", 0.4)
    anim(f'tl.fromTo("#a1",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:2.4,ease:"none"}},{T(233.6):.3f})')
    anim(f'tl.fromTo("#a2",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:2.0,ease:"none"}},{T(239.9):.3f})')
    E.cam_set(2.0, 400, 500)
    E.cam(a + 0.1, 1.08, 540, 760, 1.2, "power3.out")


@board("equal", "dark", "slideL")
def h_equal(a, b):
    txt(a + 0.1, "After 1947: **everyone equal**.", 540, 300, size=70, w=980, align="center", anchor="tc")
    for k, (w_, t) in enumerate((("Sir", 24.1), ("Rai Bahadur", 24.9))):
        i = f"tg{k}"
        put(f'<div id="{i}" class="tag" style="left:540px;top:{620 + k * 220}px;transform:translateX(-50%)">{w_}</div>')
        enter(f"#{i}", t - 0.3, "drop", 0.4)
        strike(t + 0.15, f"#{i}", RED, 8)


@board("bharat", "paper", "in")
def h_bharat(a, b):
    card(a + 0.1, "sachin_bharat_ratna_pranab", 540, 900, 760, rot=1.5, kind="slideR", credit=doc.C("sachin_bharat_ratna_pranab"), pos="50% 35%")
    small(a + 0.2, "2014", 540, 250, w=600, anchor="tc", align="center", size=26)
    txt(a + 0.3, "**Bharat Ratna**", 540, 300, size=96, w=980, align="center", anchor="tc")
    txt(a + 1.1, "India's highest civilian honour", 540, 430, size=42, w=980, align="center", anchor="tc", italic=True)
    headline(T(256.9), "The first sportsperson to receive it", "Sachin Tendulkar", 190, 1210, w=700, size=36, kind="up")


@board("sc", "paper", "wipe")
def h_sc(a, b):
    headline(a + 0.1, "Supreme Court, 1995: Bharat Ratna and Padma awards are not titles, and must not be used with a name",
             "Balaji Raghavan v. Union of India", 90, 230, w=900, size=42, kind="drop", rot=-1)
    card(a + 0.6, "sachin_bharat_ratna", 540, 760, 360, rot=2, kind="rise", credit=doc.C("sachin_bharat_ratna"), pos="50% 25%")
    put('<div id="np" class="nplate" style="left:540px;top:1060px;transform:translateX(-50%);font-size:52px"><span id="np1">Bharat Ratna</span> Sachin Tendulkar</div>')
    enter("#np", T(266.2), "up", 0.5)
    strike(T(268.9), "#np1", RED, 7)
    put('<div id="np2" class="nplate" style="left:540px;top:1180px;transform:translateX(-50%);font-size:52px"><span id="np3">Sir</span> Sachin</div>')
    enter("#np2", T(269.6), "up", 0.5)
    strike(T(270.3), "#np3", RED, 7)


@board("wait", "dark", "in")
def h_wait(a, b):
    txt(a + 0.05, "But **wait.**", 540, 260, size=110, w=980, align="center", anchor="tc")
    txt(T(274.5), "An Indian cricketer really //was// a **Sir**.", 540, 420, size=54, w=960, align="center", anchor="tc")
    put('<div id="vz" class="card" style="left:240px;top:620px;width:600px;height:600px"><div class="rot" style="transform:rotate(2deg)">'
        f'<div class="ci"><img id="vzi" src="{E.media("assets/ph/vizzy_1936.jpg")}" style="object-fit:cover;filter:blur(22px) grayscale(1) brightness(.8)"></div>'
        '<div class="cr">PHOTO: ARCHIVE</div></div></div>')
    enter("#vz", a + 0.2, "zoom", 0.7)
    anim(f'tl.to("#vzi",{{filter:"blur(0px) grayscale(1) brightness(1)",duration:1.4,ease:"power2.out"}},{T(275.6):.3f})')
    cue(T(275.6), "boom", 0.5)


@board("vizzy", "paper", "slideL")
def h_vizzy(a, b):
    small(a + 0.1, "1936 · India's tour of England", 540, 250, w=900, anchor="tc", align="center", size=26)
    txt(a + 0.2, "Captain: **Vizzy**", 540, 300, size=90, w=980, align="center", anchor="tc")
    txt(a + 1.6, "the Maharajkumar of Vizianagram", 540, 430, size=42, w=980, align="center", anchor="tc", italic=True)
    card(a + 0.1, "vizzy_1936", 540, 900, 640, rot=-1.5, kind="drop", credit=doc.C("vizzy_1936"), pos="50% 30%")


@board("knight", "paper", "in")
def h_knight(a, b):
    card(a + 0.1, "vizzy_smile", 540, 930, 470, rot=-2, kind="rise", credit=doc.C("vizzy_smile"), pos="50% 20%")
    small(a + 0.2, "Mid-tour · 1936", 540, 250, w=700, anchor="tc", align="center", size=26)
    put('<div id="svz" class="tx" style="left:540px;top:290px;transform:translateX(-50%);font-size:110px;white-space:nowrap">'
        '<span id="svs" class="mk" style="font-weight:800">Sir</span> Vizzy</div>')
    enter("#svz", T(293.2), "up", 0.5)
    anim(f'tl.fromTo("#svs",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:.4,ease:"power4.in"}},{T(293.6):.3f})')
    cue(T(293.9), "impact", 0.5)
    txt(T(296.2), "Knighted during an //active// Test career.", 540, 1360, size=46, w=960, align="center", anchor="tc")


@board("1947", "dark", "slideL")
def h_1947(a, b):
    num(T(304.6), "1947", 540, 700, size=230, count=False, color="#F3EFE6")
    small(T(305.2), "India is free", 540, 840, w=600, anchor="tc", align="center", size=26)
    txt(T(306.4), "Vizzy gives up his **title**.", 540, 940, size=56, w=960, align="center", anchor="tc")


@board("question", "paper", "in")
def h_q(a, b):
    txt(a + 0.1, "No Article 18…", 540, 230, size=64, w=980, align="center", anchor="tc")
    txt(a + 1.0, "who'd be India's **first Sir**?", 540, 320, size=64, w=980, align="center", anchor="tc")
    card(T(333.2), "sachin_shades", 300, 800, 420, 520, rot=-2, kind="slideL", credit=doc.C("sachin_shades"), pos="50% 20%", cap="**Sachin**")
    card(T(334.4), "gavaskar", 780, 800, 420, 520, rot=2, kind="slideR", credit=doc.C("gavaskar"), pos="52% 30%", cap="**Gavaskar**")
    put('<div id="or" class="tx" style="left:540px;top:1180px;transform:translate(-50%,-50%);font-size:80px;font-style:italic">or</div>')
    enter("#or", T(334.0), "pop", 0.4)
    small(T(336.7), "One name · in the comments", 540, 1270, w=900, anchor="tc", align="center", size=28)
    txt(59.6, "Follow for **part 2**", 540, 1320, size=48, w=900, align="center", anchor="tc")


def subs_html():
    out = [f'<div class="clip subt" data-start="{s0:.3f}" data-duration="{e0 + 0.12 - s0:.3f}"><span>{esc(t)}</span></div>' for s0, e0, t in SUBS2]
    out.append('<div class="pin">If you\'re a true cricket fan, <b>you must follow this page</b></div>')
    return "\n".join(out)


def build():
    os.makedirs(E.MEDIA, exist_ok=True)
    for f in os.listdir(os.path.join(HERE, "hf", "media")):
        if not f.startswith("assets_"):
            shutil.copy(os.path.join(HERE, "hf", "media", f), os.path.join(E.MEDIA, f))
    E.events.clear()
    E.js.clear()
    E.OFF[0] = 0.0
    sc = sorted(BOARDS, key=lambda x: x[0])
    bodies, prev = [], None
    for j, (a, mode, trans, f) in enumerate(sc):
        b = sc[j + 1][0] if j + 1 < len(sc) else TOTAL
        bid, did, sid = nid("B"), nid("D"), nid("S")
        E.CUR.update(stage=[], sid=sid, dark=(mode == "dark"), a=a, b=b)
        f(a, b)
        end = min(b + 0.75, TOTAL)
        bodies.append(f'<div id="{bid}" class="clip board {mode}" data-start="{a:.3f}" data-duration="{end - a:.3f}" style="z-index:{10 + j}">'
                      f'<div class="grain"></div><div class="drift" id="{did}"><div class="stage" id="{sid}">{"".join(E.CUR["stage"])}</div></div></div>')
        anim(f'tl.fromTo("#{did}",{{scale:1}},{{scale:1.04,duration:{end - a:.2f},ease:"none"}},{a:.3f})')
        tr = doc.TRANS_IN.get(trans) if a > 0.01 else None
        if tr:
            anim(f'tl.fromTo("#{bid}",{tr[0]},{tr[1]},{a:.3f})')
            cue(a, "whoosh", 0.35)
            if prev and trans in doc.TRANS_PREV:
                anim(f'tl.to("#{prev}",{doc.TRANS_PREV[trans]},{a:.3f})')
        prev = bid
    d = os.path.join(E.HF, "c0")
    os.makedirs(d, exist_ok=True)
    html = E.page(0.0, TOTAL, "\n".join(bodies), subs_html()).replace("translateX(1920", "translateX(1080")
    html = html.replace("x:1920}", "x:1080}").replace("y:1080}", "y:1920}")
    open(os.path.join(d, "index.html"), "w").write(html)
    json.dump({"total": TOTAL, "events": sorted(E.events)}, open(os.path.join(HERE, "out", "short2_events.json"), "w"))
    json.dump([[0.0, TOTAL]], open(os.path.join(HERE, "out", "short2_chunks.json"), "w"))
    print(f"short {TOTAL:.1f}s, {len(sc)} boards")


if __name__ == "__main__":
    build()
