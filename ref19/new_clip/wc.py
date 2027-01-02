#!/usr/bin/env python3
"""9:16 reel: "Kya India 2027 World Cup jeetega?"  (engine from ../kane_long)

    python3 vo_edit.py   ->  out/vo.wav (retakes cut)
    python3 wc.py        ->  hf/c0/index.html, out/events.json
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KL = os.path.join(HERE, "..", "kane_long")
sys.path.insert(0, KL)
import doc  # noqa: E402
import engine as E  # noqa: E402
from engine import INK, RED, Y, anim, card, cue, enter, esc, headline, nid, num, put, small, stamp, strike, txt  # noqa: E402

E.HERE = HERE
VO = os.path.join(HERE, "out", "vo.wav")
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VO],
                              capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 1.6, 2)

# v1 edit times (all times below) -> raw recording -> v2 VO (tighter, 5% faster; see vo_edit2.py)
_P1 = json.load(open(os.path.join(HERE, "out", "pieces_v1.json")))
_M2 = json.load(open(os.path.join(HERE, "out", "map.json")))


def _raw(t):
    for a, b, s in _P1:
        if t <= s + (b - a) + 0.06:
            r = a + max(0.0, t - s)
            if 19.2 <= r <= 22.56:  # v1 used the 3rd take of the opening question; v2 uses the 1st
                r = 8.94 + (max(r, 19.54) - 19.54) * (11.62 - 8.94) / (22.56 - 19.54)
            return r
    a, b, s = _P1[-1]
    return a + t - s


def M(t):
    r = _raw(t)
    for a, b, x, y in _M2:
        if r < a:
            return x
        if r <= b:
            return x + (r - a) * (y - x) / (b - a)
    return _M2[-1][3] + (r - _M2[-1][1])


def _mt(t):
    return round(min(M(t), TOTAL), 3)

CR = {"ct25": "ICC", "ind_wc23": "X / @JAYSHAH", "wc27": "ICC", "rohit_now": "ICC", "kohli_now": "BCCI", "ind_team": "BCCI",
      "rohit_kohli": "BCCI", "gill_kohli": "BCCI", "pitch": "SOCIAL MEDIA", "zim": "ZIMBABWE CRICKET"}


def C(n):
    return "PHOTO: " + CR.get(n, "GETTY IMAGES")


SUBS = [
    (0.08, 3.5, "Will India win the 2027 ODI World Cup?"),
    (3.9, 7.4, "The ranking says yes. But the South Africa record says something else."),
    (7.55, 11.4, "Before the story: if you're a true cricket fan, you must follow this page."),
    (11.62, 15.75, "First, the case for India. India is the world No. 1 in ODIs today."),
    (15.89, 19.9, "Won the Champions Trophy in 2025. Won 10 in a row at the 2023 World Cup."),
    (20.56, 24.4, "And in South Africa itself, in 2003, India played the World Cup final."),
    (24.52, 29.75, "In 2018 India won the ODI series there 5-1, and Kohli alone scored 558 runs."),
    (29.96, 36.45, "But there's another side. From 1992 to 2017, India didn't win a single ODI series in South Africa."),
    (36.55, 38.95, "In 2022 they lost 0-3 there."),
    (39.07, 42.6, "And the preparation? All at home, on flat pitches."),
    (42.72, 46.95, "West Indies came without Hetmyer and Brandon King. Series: 2-1."),
    (47.06, 50.25, "Then Sri Lanka. Vizag, Bengaluru, Ahmedabad."),
    (50.36, 53.35, "India's batters scored 1,051 runs in 3 matches."),
    (53.48, 55.65, "But the bowlers gave away 953."),
    (55.75, 58.4, "In the first match, they couldn't even defend 340."),
    (58.45, 61.45, "Sri Lanka pulled off their biggest ever chase against India."),
    (61.57, 66.35, "Now Zimbabwe: on the flat pitches of Eden Gardens, Hyderabad and Wankhede."),
    (66.49, 70.35, "By the World Cup, Rohit will be 40 and Kohli 39."),
    (70.46, 74.75, "And waiting: South Africa at home, with Rabada, Jansen and Ngidi."),
    (74.83, 77.95, "Many experts call South Africa the hot favourites."),
    (78.05, 82.9, "The real answer comes in August-September, when India play an ODI series in South Africa."),
    (83.02, 83.9, "That's the trailer."),
    (83.99, 88.4, "So tell me: will India win or not? Just one word, in the comments."),
]

# ----------------------------------------------------------------------------- vertical setup (same as the Sir Kane Short)
W, H = 1080, 1920
E.W, E.H = W, H
E.CSS = E.CSS.replace("width:1920px;height:1080px", f"width:{W}px;height:{H}px")
E.MAP[0] = _mt
E.HF = os.path.join(HERE, "hf")
E.MEDIA = os.path.join(E.HF, "media")
E.EXTRA_CSS[0] = doc.EXTRA + f"""
.subt{{bottom:420px}}.subt span{{max-width:900px;font-size:31px;padding:7px 16px}}
.brand{{right:40px;top:150px}}
.pin{{position:absolute;left:50%;top:62px;transform:translateX(-50%);z-index:960;white-space:nowrap;padding:12px 26px;border-radius:40px;
  background:{INK};color:#F3EFE6;font-family:"IDisp";font-weight:800;font-size:27px;letter-spacing:.02em;box-shadow:0 8px 24px rgba(0,0,0,.25)}}
.pin b{{color:{Y};font-weight:800}}
.ptag{{position:absolute;padding:14px 30px;background:{INK};color:#F3EFE6;font-family:"IDisp";font-weight:800;font-size:40px;white-space:nowrap;z-index:6;border-radius:6px}}
.ptag.y{{background:{Y};color:{INK}}}
.score{{position:absolute;left:540px;transform:translateX(-50%);display:flex;gap:0;font-family:"IDisp";font-weight:800;z-index:7;box-shadow:0 14px 34px rgba(0,0,0,.25)}}
.score div{{padding:16px 28px;font-size:46px;white-space:nowrap}}
.score .a{{background:#F3EFE6;color:{INK}}}.score .s{{background:{Y};color:{INK}}}.score .b{{background:{INK};color:#F3EFE6}}
.btn{{position:absolute;padding:26px 70px;border-radius:60px;font-family:"IDisp";font-weight:800;font-size:76px;z-index:7;transform:translateX(-50%)}}
"""
BOARDS = []


def board(t, mode="paper", trans="in"):
    def deco(f):
        BOARDS.append((t, mode, trans, f))
        return f
    return deco


def tag(t, s, x, y, cls="", kind="drop"):
    i = nid("g")
    put(f'<div id="{i}" class="ptag {cls}" style="left:{x}px;top:{y}px;transform:translateX(-50%)">{esc(s)}</div>')
    enter(f"#{i}", t, kind, 0.4)
    cue(t, "tick", 0.4)
    return i


def score(t, a, s, b, y, kind="pop"):
    i = nid("s")
    put(f'<div id="{i}" class="score" style="top:{y}px"><div class="a">{esc(a)}</div><div class="s">{esc(s)}</div><div class="b">{esc(b)}</div></div>')
    enter(f"#{i}", t, kind, 0.5)
    cue(t, "impact", 0.5)
    return i


# ----------------------------------------------------------------------------- boards

@board(0.0, "paper", "cut")
def b_hook(a, b):
    txt(a, "Will India win the **2027 World Cup**?", 540, 240, size=72, w=980, align="center", anchor="tc")
    card(a, "rohit_kohli", 540, 860, 940, 760, rot=-1.5, kind=None, credit=C("rohit_kohli"), pos="50% 30%")
    E.cam_set(1.0, 540, 960)
    E.cam(0.3, 1.06, 540, 860, 3.4, "none")


@board(3.9, "paper", "slideL")
def b_rank(a, b):
    small(a + 0.05, "ICC ODI ranking", 540, 240, w=900, anchor="tc", align="center", size=26)
    txt(a + 0.1, "Ranking says **yes**.", 540, 280, size=74, w=980, align="center", anchor="tc")
    card(5.2, "sa_yellow", 540, 860, 920, rot=1.5, kind="slideR", credit=C("sa_yellow"), pos="50% 30%")
    txt(5.6, "South Africa says… **something else**.", 540, 1250, size=52, w=960, align="center", anchor="tc")


@board(7.55, "yel", "circle")
def b_cta(a, b):
    put(f'<div id="lg" class="lgw" style="top:560px"><img src="{E.media("assets/logo.png")}" style="width:640px"></div>')
    enter("#lg", a + 0.05, "pop", 0.5)
    txt(a + 0.3, "If you're a true cricket fan,", 540, 820, size=58, w=980, align="center", anchor="tc", color=INK)
    txt(a + 2.2, "you **must** follow this page.", 540, 900, size=58, w=980, align="center", anchor="tc", color=INK)


@board(11.62, "paper", "slideL")
def b_for(a, b):
    small(a + 0.05, "The case for India", 540, 240, w=900, anchor="tc", align="center", size=28)
    card(a + 0.2, "ind_team", 540, 640, 940, rot=-1.5, kind="drop", credit=C("ind_team"), pos="50% 30%")
    num(13.9, "No. 1", 540, 1130, size=170, count=False, label="ICC ODI team ranking")


@board(15.89, "paper", "in")
def b_titles(a, b):
    card(a + 0.05, "ct25", 540, 560, 920, 500, rot=-1.5, kind="slideL", credit=C("ct25"), pos="50% 30%", cap="**Champions Trophy 2025** · won")
    card(17.2, "ind_wc23", 540, 1110, 760, 460, rot=2, kind="slideR", credit=C("ind_wc23"), pos="50% 40%", cap="**2023 World Cup** · 10 wins in a row")


@board(20.56, "paper", "wipe")
def b_2003(a, b):
    small(a + 0.05, "2003 World Cup", 540, 240, w=900, anchor="tc", align="center", size=28)
    txt(a + 0.2, "A final, in **South Africa**.", 540, 290, size=70, w=980, align="center", anchor="tc")
    card(a + 0.3, "sachin03", 540, 900, 560, 780, rot=-2, kind="rise", credit=C("sachin03"), pos="50% 20%", cap="Sachin · 2003 World Cup")


@board(24.52, "paper", "slideL")
def b_2018(a, b):
    card(a + 0.05, "kohli_2018", 540, 760, 940, rot=1.5, kind="drop", credit=C("kohli_2018"), pos="50% 30%")
    small(a + 0.1, "2018 · ODI series in South Africa", 540, 240, w=900, anchor="tc", align="center", size=26)
    num(25.3, "5-1", 540, 340, size=130, count=False, color=INK)
    num(27.4, "558", 540, 1230, size=150, label="Kohli's runs in 6 innings")


@board(29.96, "dark", "in")
def b_against(a, b):
    txt(a + 0.05, "The **other** side.", 540, 240, size=74, w=980, align="center", anchor="tc")
    card(a + 0.4, "ind_sa", 540, 620, 860, rot=-1.5, kind="rise", credit=C("ind_sa"), pos="50% 30%")
    num(32.2, "0", 540, 1010, size=190, label="ODI series won in South Africa · 1992–2017", color="#F3EFE6", lw=900)
    score(36.7, "South Africa", "3–0", "India", 1240)
    small(36.9, "2022 · ODI series in South Africa", 540, 1340, w=900, anchor="tc", align="center", size=24)


@board(39.07, "paper", "slideL")
def b_home(a, b):
    small(a + 0.05, "The preparation", 540, 240, w=900, anchor="tc", align="center", size=28)
    txt(a + 0.2, "All at **home**.", 540, 280, size=74, w=980, align="center", anchor="tc")
    card(a + 0.4, "pitch", 540, 860, 560, 720, rot=2, kind="rise", credit=C("pitch"), pos="50% 60%")
    txt(41.3, "On __flat__ pitches.", 540, 1250, size=60, w=980, align="center", anchor="tc")


@board(42.72, "paper", "in")
def b_wi(a, b):
    small(a + 0.05, "West Indies in India · 2026", 540, 240, w=900, anchor="tc", align="center", size=26)
    card(a + 0.1, "wi_bat", 540, 640, 900, rot=-1.5, kind="slideR", credit=C("wi_bat"), pos="50% 30%")
    g1 = tag(44.3, "Hetmyer", 320, 980)
    g2 = tag(45.1, "Brandon King", 730, 980)
    strike(44.7, f"#{g1}", RED, 7)
    strike(45.5, f"#{g2}", RED, 7)
    small(44.0, "Missing", 540, 940, w=600, anchor="tc", align="center", size=24)
    score(46.0, "India", "2–1", "West Indies", 1170)


@board(47.06, "paper", "slideL")
def b_sl(a, b):
    small(a + 0.05, "Sri Lanka in India · Dec 2026", 540, 240, w=900, anchor="tc", align="center", size=26)
    for k, (v, t) in enumerate((("Vizag", 47.9), ("Bengaluru", 48.6), ("Ahmedabad", 49.3))):
        tag(t, v, [230, 540, 850][k], 300, "y" if k == 1 else "")
    card(a + 0.3, "gill_kohli", 540, 700, 700, rot=-2, kind="pop", credit=C("gill_kohli"), pos="50% 30%", cap="Gill & Kohli, Ahmedabad")
    num(51.6, "1,051", 540, 1170, size=150, label="runs by India's batters · 3 ODIs")


@board(53.48, "dark", "in")
def b_953(a, b):
    small(a + 0.05, "Same 3 ODIs", 540, 250, w=900, anchor="tc", align="center", size=28)
    num(54.5, "953", 540, 470, size=260, label="runs given away by India's bowlers", color="#E05A47", lw=960)
    card(a + 0.3, "sl_bat_sq", 540, 1000, 480, rot=2, kind="rise", credit=C("sl_bat_sq"), pos="50% 30%")


@board(55.75, "paper", "slideL")
def b_chase(a, b):
    txt(a + 0.1, "**340** wasn't enough.", 540, 240, size=76, w=980, align="center", anchor="tc")
    card(a + 0.3, "sl_bat_ind", 540, 720, 940, rot=-1.5, kind="drop", credit=C("sl_bat_ind"), pos="50% 30%")
    headline(58.5, "Sri Lanka's highest successful ODI chase against India", "1st ODI · Visakhapatnam · 13 Dec 2026", 110, 1060, w=860, size=40, kind="up")


@board(61.57, "paper", "in")
def b_zim(a, b):
    small(a + 0.05, "Next · 3–9 January", 540, 240, w=900, anchor="tc", align="center", size=26)
    txt(a + 0.1, "**Zimbabwe**", 540, 280, size=90, w=980, align="center", anchor="tc")
    card(a + 0.3, "zim", 540, 760, 940, rot=1.5, kind="slideR", credit=C("zim"), pos="50% 30%")
    for k, (v, t) in enumerate((("Eden Gardens", 62.9), ("Hyderabad", 63.7), ("Wankhede", 64.5))):
        tag(t, v, [300, 780, 540][k], [1090, 1090, 1190][k], "y" if k == 2 else "")


@board(66.49, "paper", "wipe")
def b_age(a, b):
    small(a + 0.05, "At the 2027 World Cup", 540, 240, w=900, anchor="tc", align="center", size=28)
    card(a + 0.2, "rohit_now", 290, 720, 460, 600, rot=-2, kind="slideL", credit=C("rohit_now"), pos="50% 15%", cap="**Rohit**")
    card(a + 0.5, "kohli_now", 790, 720, 460, 600, rot=2, kind="slideR", credit=C("kohli_now"), pos="62% 20%", cap="**Kohli**")
    num(68.4, "40", 290, 1200, size=170, count=False)
    num(69.9, "39", 790, 1200, size=170, count=False)


@board(70.46, "dark", "slideL")
def b_sa(a, b):
    txt(a + 0.1, "South Africa. **At home.**", 540, 240, size=70, w=980, align="center", anchor="tc")
    card(a + 0.3, "sa_green", 540, 700, 940, rot=-1.5, kind="drop", credit=C("sa_green"), pos="50% 30%")
    for k, (v, t) in enumerate((("Rabada", 72.6), ("Jansen", 73.3), ("Ngidi", 74.0))):
        tag(t, v, [240, 540, 840][k], 1060, "y")


@board(74.83, "paper", "in")
def b_fav(a, b):
    small(a + 0.05, "Many experts", 540, 240, w=900, anchor="tc", align="center", size=28)
    txt(a + 0.1, "Hot favourites: **South Africa**", 540, 280, size=64, w=980, align="center", anchor="tc")
    card(a + 0.3, "sa_yellow_ahm", 540, 800, 940, rot=1.5, kind="rise", credit=C("sa_yellow_ahm"), pos="50% 30%")
    stamp(76.6, "FAVOURITES", 540, 1170, rot=-6, size=64)


@board(78.05, "paper", "slideL")
def b_trailer(a, b):
    small(a + 0.05, "The real test", 540, 240, w=900, anchor="tc", align="center", size=28)
    txt(a + 0.1, "**Aug–Sep 2027**", 540, 280, size=86, w=980, align="center", anchor="tc")
    txt(79.6, "India in **South Africa**: an ODI series", 540, 400, size=46, w=980, align="center", anchor="tc")
    card(a + 0.4, "kohli_sa_small", 540, 860, 700, rot=-2, kind="rise", credit=C("kohli_sa_small"), pos="50% 30%")
    txt(83.0, "That's the __trailer__.", 540, 1200, size=64, w=980, align="center", anchor="tc")


@board(83.99, "paper", "in")
def b_q(a, b):
    txt(a + 0.1, "Will India win?", 540, 240, size=88, w=980, align="center", anchor="tc")
    card(a + 0.2, "wc27", 540, 700, 860, rot=-1.5, kind="pop", credit=C("wc27"), pos="50% 40%", cap="ICC Men's Cricket World Cup 2027")
    for k, (v, c) in enumerate((("Haan", Y), ("Na", INK))):
        i = nid("q")
        put(f'<div id="{i}" class="btn" style="left:{[330, 750][k]}px;top:1040px;background:{c};color:{INK if k == 0 else "#F3EFE6"}">{v}</div>')
        enter(f"#{i}", 85.6 + k * 0.4, "pop", 0.45)
        cue(85.6 + k * 0.4, "impact", 0.5)
    small(87.3, "One word · in the comments", 540, 1230, w=900, anchor="tc", align="center", size=30)


def subs_html():
    out = [f'<div class="clip subt" data-start="{M(s0):.3f}" data-duration="{M(e0) + 0.1 - M(s0):.3f}"><span>{esc(t)}</span></div>' for s0, e0, t in SUBS]
    out.append('<div class="pin">If you\'re a true cricket fan, <b>you must follow this page</b></div>')
    return "\n".join(out)


def build():
    os.makedirs(E.MEDIA, exist_ok=True)
    src = os.path.join(KL, "hf_short2", "media")
    for f in os.listdir(src):
        if not f.startswith("assets_"):
            shutil.copy(os.path.join(src, f), os.path.join(E.MEDIA, f))
    os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
    shutil.copy(os.path.join(KL, "assets", "logo.png"), os.path.join(HERE, "assets", "logo.png"))
    E.events.clear()
    E.js.clear()
    E.OFF[0] = 0.0
    sc = sorted(BOARDS, key=lambda x: x[0])
    bodies, prev = [], None
    for j, (a, mode, trans, f) in enumerate(sc):
        b = sc[j + 1][0] if j + 1 < len(sc) else 999
        bid, did, sid = nid("B"), nid("D"), nid("S")
        E.CUR.update(stage=[], sid=sid, dark=(mode == "dark"), a=a, b=b)
        f(a, b)
        a, b = (0.0 if a == 0 else _mt(a)), (TOTAL if b == 999 else _mt(b))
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
    json.dump({"total": TOTAL, "events": sorted(E.events)}, open(os.path.join(HERE, "out", "events.json"), "w"))
    json.dump([[0.0, TOTAL]], open(os.path.join(HERE, "out", "chunks.json"), "w"))
    print(f"reel {TOTAL:.1f}s, {len(sc)} boards")


if __name__ == "__main__":
    build()
