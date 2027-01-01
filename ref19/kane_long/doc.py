#!/usr/bin/env python3
"""Sir Kane: how and why he was knighted, and why India's greats can't be "Sir". 16:9 long form, editorial style.

    python3 doc.py  ->  hf/c<k>/index.html per render chunk, out/events.json (SFX), out/chunks.json

Times are on the edited VO (out/vo.wav, made by vo_edit.py). One board per beat; each board has its own animation idea.
"""
import json
import os
import shutil

import engine as E
from engine import (BLUE, H, INK, PAPER, RED, W, Y, anim, boxgrid, cam, cam_set, card, cue, cutout, dot, enter, esc, headline,
                    leave, line, nid, note, num, put, rich, small, stamp, strike, txt, vid)

HERE = E.HERE


def _mk_map():
    """Old edit times (out/pieces_v1.json) -> new edit times (out/pieces.json), through the raw recording."""
    p1 = os.path.join(HERE, "out", "pieces_v1.json")
    new = json.load(open(os.path.join(HERE, "out", "pieces.json")))
    old = json.load(open(p1)) if os.path.exists(p1) else new
    def raw2new(r, clip):
        best = None
        for q in new:
            if q.get("clip") != clip:
                continue
            if q["raw"][0] - 1e-6 <= r <= q["raw"][1] + 1e-6:
                return q["new"][0] + r - q["raw"][0]
            d = min(abs(r - q["raw"][0]), abs(r - q["raw"][1]))
            if best is None or d < best[0]:
                best = (d, q["new"][0] if abs(r - q["raw"][0]) < abs(r - q["raw"][1]) else q["new"][1])
        return best[1]
    pts = []
    for q in old:
        for f in (0.0, 1.0):
            t = q["new"][0] + f * (q["new"][1] - q["new"][0])
            pts.append((t, raw2new(q["raw"][0] + f * (q["raw"][1] - q["raw"][0]), q.get("clip"))))
        # interior points so a cut inside a piece maps sensibly
        k = q["new"][0] + 0.25
        while k < q["new"][1] - 0.1:
            pts.append((k, raw2new(q["raw"][0] + k - q["new"][0], q.get("clip"))))
            k += 0.25
    pts.sort()
    return pts, new[-1]["new"][1]


_PTS, _VEND = _mk_map()


def MAP(t):
    if t <= _PTS[0][0]:
        return t
    for (a, x), (b, y) in zip(_PTS, _PTS[1:]):
        if a <= t <= b:
            return x + (y - x) * (t - a) / max(1e-6, b - a)
    return _PTS[-1][1] + t - _PTS[-1][0]


E.MAP[0] = MAP


def INV(t):
    lo, hi = -50.0, 500.0
    for _ in range(60):
        m = (lo + hi) / 2
        if MAP(m) < t:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2
VO_LEN = _VEND
END_CARD = 4.2
TOTAL = round(VO_LEN + 0.4 + END_CARD, 2)

CR = {"wtc_mace_team": "ICC", "icc_no1": "ICC", "knighting_sadiq": "PA", "knighting_beckham": "PA", "kane_debut_2010": "REUTERS",
      "eng_champions_2019": "ICC", "kane_2019_consoled": "GETTY IMAGES", "sachin_bharat_ratna": "PIB", "sachin_bharat_ratna_pranab": "PIB",
      "vizzy_1936": "ARCHIVE", "vizzy_smile": "ARCHIVE", "amarnath_1936": "ARCHIVE", "viv_richards": "ARCHIVE", "bradman": "ARCHIVE",
      "kane_cap_smile": "NZC", "kane_look_up": "NZC", "sir_kane_poster": "NZC", "dhoni": "WIKIMEDIA COMMONS",
      "sachin_shades": "WIKIMEDIA COMMONS", "gavaskar": "GETTY IMAGES", "hadlee_wiki": "WIKIMEDIA COMMONS", "hadlee_trophy": "SPORT NATION", "kane_ton_helmet": "NZC"}


def C(name):
    return "PHOTO: " + CR.get(name, "ICC")


# ----------------------------------------------------------------------------- subtitles (English)
SUBS = [
    (0.53, 5.28, "Picture this: you open your inbox and there's an email saying you're being awarded a knighthood."),
    (5.58, 9.53, "What do you do? Ignore it, because it looks like spam, right?"),
    (10.13, 11.92, "Kane Williamson did exactly that."),
    (12.29, 14.35, "Sorry, Sir Kane Williamson."),
    (14.90, 19.49, "But behind that one email hide two big questions. First: how does a cricketer become a Sir?"),
    (20.07, 22.00, "And why Kane? And the second one,"),
    (22.45, 26.45, "the one every Indian fan has: Sir Don Bradman, Sir Viv Richards, now Sir Kane…"),
    (26.92, 27.98, "so why not Sir Sachin?"),
    (28.40, 35.98, "Today you get both answers. And there's a twist, because India once had a real cricketing Sir."),
    (36.45, 40.20, "But first: if you're a true cricket fan, you must follow this page."),
    (40.88, 43.01, "So first, how does a knighthood actually work?"),
    (43.43, 46.24, "In New Zealand it's called the New Zealand Royal Honours."),
    (46.76, 52.56, "And here's the interesting part: anyone can nominate. You, me, a fan, a neighbour."),
    (52.83, 55.37, "One rule: you can't nominate yourself."),
    (55.91, 61.20, "The form needs at least 2 support letters, from people who know your work."),
    (61.65, 65.03, "Then the file goes to the Honours Unit in the Prime Minister's department."),
    (65.38, 71.65, "A committee meets twice a year, and the lists come out at New Year and on the King's Birthday."),
    (72.06, 73.73, "And the final approval? The King himself."),
    (74.16, 78.94, "Now a twist: New Zealand once stopped making Sirs."),
    (79.42, 84.25, "In 2000 the government ended knighthoods. In 2009 the next government brought them back."),
    (84.70, 91.89, "Kane got the KNZM: Knight Companion of the New Zealand Order of Merit. The second-highest level of the Order,"),
    (92.37, 95.25, "and from this level, 'Sir' goes before your name."),
    (95.63, 99.43, "It was all announced in the 2027 New Year Honours."),
    (99.90, 103.60, "The email went to Kane's old Hotmail. Yes, Hotmail!"),
    (104.05, 110.19, "\u201cI actually thought it was like a spam sort of email, so I didn't really jump into it.\u201d"),
    (110.69, 112.91, "2 days later someone nudged him, and then he read it."),
    (113.41, 118.15, "Now the big question: why Kane? The citation says: 'for services to cricket.'"),
    (118.71, 121.27, "But behind those 4 words is a 16-year story."),
    (121.93, 129.00, "2010: Test debut against India in Ahmedabad, 131 in the first innings. 2016: New Zealand's full-time captain."),
    (129.45, 135.74, "31 December 2020: world No. 1 Test batter, ahead of Smith, Root and Kohli."),
    (136.23, 140.88, "He finished with 110 Tests, 9,515 runs and 33 hundreds,"),
    (141.32, 145.96, "more than any New Zealand batter. The only New Zealander in the ICC Test Team of the Decade."),
    (146.46, 152.41, "But runs alone don't make you a Sir. Kane is remembered for his character. The 2019 World Cup final, Lord's."),
    (152.99, 159.16, "New Zealand 241, England 241. Super Over: 15 and 15. England still got the trophy,"),
    (159.69, 161.70, "on boundary count: 26 vs 17."),
    (162.17, 166.88, "Any other captain would have blown up at the rules."),
    (167.35, 172.23, "Kane? Calm. He said everyone knew the rules, and congratulated England."),
    (172.66, 178.26, "578 runs in that tournament, the most by a captain at one World Cup, and Player of the Tournament."),
    (178.70, 184.29, "2 years later, the 2021 World Test Championship final against India: Kane 52 not out,"),
    (184.70, 188.41, "and New Zealand's first ICC trophy since 2000."),
    (188.90, 195.14, "That's why Kane is only the 2nd New Zealand cricketer to be knighted. The first: Sir Richard Hadlee, in 1990."),
    (195.55, 201.48, "Kane's reaction: \u201cIt's an honour to be recognised, but it's not an achievement or something you set out to receive.\u201d"),
    (201.89, 202.55, "That's Kane."),
    (202.68, 206.90, "KANE: \u201cSir Richard is an absolute legend and great of our game.\u201d"),
    (206.90, 210.80, "\u201cI've met him on a number of occasions,\u201d"),
    (210.80, 216.12, "\u201cbut I don't really know what it means, whether you have a WhatsApp group or something.\u201d"),
    (217.38, 224.29, "Now the second question, and this one's personal. If Kane can be a Sir, if Bradman can be a Sir, why not Sachin Tendulkar?"),
    (224.89, 232.32, "Did England or Australia never think of it? Actually, the problem isn't on their side. The reason is in our own Constitution."),
    (233.10, 239.36, "Article 18 says the Indian State can't give any title, except military and academic distinctions."),
    (239.81, 244.77, "And no Indian citizen can accept a title from a foreign State. Think about why."),
    (245.21, 252.42, "After independence, India wanted everyone equal. No Sir, no Rai Bahadur, no titles handed out by kings."),
    (252.87, 259.57, "That's why Sachin got the Bharat Ratna, India's highest civilian honour, the first sportsperson to receive it."),
    (260.21, 268.28, "But in 1995 the Supreme Court made it clear: the Bharat Ratna and Padma awards are not titles, and can't go with your name."),
    (268.77, 272.85, "So forget 'Sir Sachin': even 'Bharat Ratna Sachin Tendulkar' can't be written officially."),
    (273.32, 278.10, "But wait. I told you there was a twist: an Indian cricketer really was a Sir."),
    (278.57, 285.83, "1936, India's tour of England. Captain: Vizzy, the Maharajkumar of Vizianagram, captain more for who he was than for his cricket."),
    (286.24, 291.46, "The team split in two, and Lala Amarnath was sent home without playing the first Test."),
    (291.88, 300.54, "And in the middle of that tour, in 1936, Vizzy was knighted: a cricketer knighted during an active Test career."),
    (301.00, 308.11, "After the tour a committee called his captaincy 'disastrous'. Then came 1947: India was free, and Vizzy gave up his title."),
    (308.36, 314.36, "He wrote to Lord Mountbatten that the title didn't fit the ideals of the Republic of India."),
    (314.86, 319.57, "So India's only cricketing Sir gave the title up himself."),
    (319.95, 325.88, "And today our legends don't need a Sir. The world calls Sachin God, and Dhoni Thala."),
    (326.39, 329.98, "And Kane, that email wasn't spam. You deserve it."),
    (330.42, 336.14, "Now you tell me: if there were no Article 18, who would be India's first Sir? Sachin, or Gavaskar?"),
    (336.63, 338.68, "Just one name, in the comments."),
]

# ----------------------------------------------------------------------------- boards

BOARDS = []


def board(a, mode="paper", trans="in"):
    def deco(f):
        BOARDS.append((a, mode, trans, f))
        return f
    return deco


# --- hook ---------------------------------------------------------------------

@board(0.0, "paper", "cut")
def b_inbox(a, b):
    # a mail client; the knighthood email gets dragged into Spam
    put(f'''<div id="mail" class="mail" style="left:310px;top:150px">
  <div class="mside"><div class="mlogo">Mail</div><div class="mf act">Inbox <span>1</span></div><div class="mf">Starred</div>
  <div class="mf">Sent</div><div class="mf" id="spamf">Spam <span style="position:relative"><span id="spamn">0</span><span id="spam1" style="position:absolute;left:0;top:0;opacity:0">1</span></span></div></div>
  <div class="mlist"><div class="mrow dim"><b>Weekly cricket digest</b><span>Your team's fixtures for January</span><i>Mon</i></div>
  <div class="mrow" id="krow"><b>Honours Unit, DPMC</b><span><strong>You are being awarded a Knighthood</strong> &middot; Dear Mr Williamson, on behalf of the Prime Minister&hellip;</span><i>9:41</i></div>
  <div class="mrow dim"><b>Airline</b><span>Your boarding pass for Auckland</span><i>Sun</i></div>
  <div class="mrow dim"><b>Bank</b><span>Your monthly statement is ready</span><i>Sat</i></div></div></div>''')
    enter("#mail", a + 0.05, "rise", 0.8)
    anim(f'tl.fromTo("#krow",{{backgroundColor:"rgba(254,222,92,0)"}},{{backgroundColor:"rgba(254,222,92,.55)",duration:.4}},{E.L(1.6)})')
    cam_set(1.0, 960, 540)
    cam(1.3, 1.45, 1040, 420, 1.6)
    cue(1.6, "click", 0.6)
    cam(5.5, 1.0, 960, 540, 1.0)
    anim(f'tl.to("#krow",{{x:-300,y:100,scale:.35,opacity:0,duration:.8,ease:"power3.in"}},{E.L(6.6)})')
    anim(f'tl.set("#spamn",{{opacity:0}},{E.L(7.4)})')
    anim(f'tl.set("#spam1",{{opacity:1}},{E.L(7.4)})')
    anim(f'tl.fromTo("#spamf",{{backgroundColor:"rgba(194,54,43,0)"}},{{backgroundColor:"rgba(194,54,43,.18)",duration:.3,yoyo:true,repeat:1}},{E.L(7.35)})')
    cue(7.4, "tick", 0.6)
    stamp(8.2, "Spam?", 1380, 300, rot=-10, size=54)


@board(10.0, "dark", "in")
def b_sir(a, b):
    card(a + 0.1, "sir_kane_poster", 1390, 560, 560, rot=2.5, kind="slideR", credit=C("sir_kane_poster"))
    txt(a + 0.2, "Kane Williamson", 150, 470, size=104, w=900)
    put('<div id="sirins" class="tx" style="left:150px;top:360px;font-size:104px;font-weight:800;color:#FEDE5C">Sir</div>')
    anim(f'tl.fromTo("#sirins",{{opacity:0,y:-60,rotation:-8}},{{opacity:1,y:0,rotation:0,duration:.5,ease:"back.out(2)"}},{E.L(13.2)})')
    cue(13.2, "impact", 0.5)
    small(12.3, "sorry,", 150, 330, size=26)


@board(14.9, "paper", "slideL")
def b_questions(a, b):
    txt(a + 0.1, "**01** How does a cricketer become a //Sir//?", 160, 120, size=60, w=1600)
    txt(20.1, "…and why **Kane**?", 260, 200, size=52, w=1200, italic=True)
    txt(22.4, "**02** The question every Indian fan has:", 160, 300, size=44, w=1600)
    cam_set(1.35, 760, 200)
    cam(22.3, 1.0, 960, 540, 1.2)
    row = [("bradman", "Sir Don Bradman", 23.0, "50% 18%"), ("viv_richards", "Sir Viv Richards", 24.0, "50% 30%"),
           ("kane_cap_smile", "Sir Kane Williamson", 25.2, "50% 40%")]
    for k, (img, lab, t, pos) in enumerate(row):
        card(t, img, 330 + k * 420, 640, 320, 380, rot=[-3, 2, -1.5][k], kind="drop", credit=C(img), pos=pos, cap=lab)
    i = card(26.9, "sachin_shades", 1590, 640, 320, 380, rot=3, kind="slideR", credit=C("sachin_shades"), pos="50% 22%", cap="Sir Sachin?")
    note(27.3, "why not?", 1250, 400, 1480, 450, size=40, w=170, color=RED)


@board(28.3, "dark", "in")
def b_twist_tease(a, b):
    txt(a + 0.1, "Both answers. **Today.**", 150, 250, size=72, w=900)
    put('<div id="vz" class="card" style="left:1140px;top:190px;width:560px;height:560px"><div class="rot" style="transform:rotate(-2deg)">'
        f'<div class="ci"><img src="{E.media("assets/ph/vizzy_1936.jpg")}" style="object-fit:cover;filter:blur(22px) grayscale(1) brightness(.8)"></div></div></div>')
    enter("#vz", 31.0, "zoom", 0.9)
    put('<div id="vzq" class="tx" style="left:1420px;top:470px;transform:translate(-50%,-50%);font-size:280px;font-weight:900;color:#FEDE5C;z-index:9">?</div>')
    enter("#vzq", 31.4, "pop", 0.5)
    txt(32.0, "…and a twist: India once had a //real// cricketing **Sir**.", 150, 420, size=52, w=880)
    cue(32.0, "boom", 0.5)


@board(36.3, "yel", "circle")
def b_cta(a, b):
    put(f'<div id="lg" class="lgw"><img src="{E.media("assets/logo.png")}"></div>')
    enter("#lg", a + 0.1, "pop", 0.6)
    txt(a + 0.5, "If you're a true cricket fan,", 960, 600, size=60, w=1500, align="center", anchor="tc", color=INK)
    txt(a + 1.6, "you **must** follow this page.", 960, 690, size=60, w=1500, align="center", anchor="tc", color=INK)


# --- chapter 1: how --------------------------------------------------------------

@board(40.7, "paper", "in")
def b_ch1(a, b):
    small(a + 0.1, "Chapter 01", 160, 300, size=24)
    txt(a + 0.2, "How do you become a //Sir//?", 160, 350, size=84, w=800)
    card(43.3, "knighting_sadiq", 1420, 520, 700, rot=1.5, kind="slideR", credit=C("knighting_sadiq"), pos="50% 30%")
    txt(43.6, "New Zealand **Royal Honours**", 160, 620, size=48, w=800)
    cam_set(1.15, 700, 470)
    cam(43.2, 1.0, 960, 540, 1.4)


def person(t, x, y, label, col=INK, i=None):
    i = i or nid("pp")
    put(f'<div id="{i}" class="pp" style="left:{x - 70}px;top:{y}px"><svg width="140" height="170" viewBox="0 0 140 170">'
        f'<circle cx="70" cy="48" r="34" fill="{col}"/><path d="M12,168 C12,110 128,110 128,168 Z" fill="{col}"/></svg>'
        f'<div class="ppl">{esc(label)}</div></div>')
    enter(f"#{i}", t, "pop", 0.45)
    cue(t, "click", 0.35)
    return i


@board(46.6, "paper", "slideL")
def b_nominate(a, b):
    txt(a + 0.1, "**Anyone** can nominate.", 160, 130, size=80, w=1400)
    for k, (lab, t) in enumerate([("You", 50.8), ("Me", 51.2), ("A fan", 51.6), ("A neighbour", 52.0)]):
        person(t, 330 + k * 290, 420, lab, [INK, INK, BLUE, INK][k])
    p = person(53.0, 1560, 420, "Yourself", "#9a958a")
    stamp(53.9, "Not allowed", 1560, 520, rot=-12, size=38)


@board(55.8, "paper", "up")
def b_form(a, b):
    put('''<div id="form" class="form" style="left:220px;top:150px"><div class="fh">Nomination form</div>
  <div class="fl"><span>Nominee</span><i></i></div><div class="fl"><span>Nominated by</span><i></i></div>
  <div class="fl"><span>Why they deserve it</span><i></i><i></i><i></i></div><div class="fsig">Signed</div></div>''')
    enter("#form", a + 0.1, "rise", 0.7)
    anim(f'tl.fromTo("#form .fl i",{{scaleX:0}},{{scaleX:1,duration:.4,stagger:.12,ease:"power2.out",transformOrigin:"0 50%"}},{E.L(a + 0.6)})')
    for k, t in enumerate((56.9, 57.6)):
        i = nid("lt")
        put(f'<div id="{i}" class="letter" style="left:{1000 + k * 330}px;top:{230 + k * 60}px;transform:rotate({[-4, 5][k]}deg)">'
            f'<div class="lth">Support letter {k + 1}</div><i></i><i></i><i></i><i></i><i></i><div class="lts">~ signature</div></div>')
        enter(f"#{i}", t, "slideR", 0.7)
        cue(t, "soft", 0.4)
    num(56.3, "2", 1500, 820, size=150, label="support letters, at least", count=False)
    note(59.2, "people who know your work", 880, 900, 1050, 700, size=38, w=420)


@board(61.6, "paper", "in")
def b_flow(a, b):
    # a wide board: the file travels right; the camera follows it
    def box(i, x, y, top, big, t):
        put(f'<div id="{i}" class="fbox" style="left:{x}px;top:{y}px"><div class="fbt">{rich(top)}</div><div class="fbb">{rich(big)}</div></div>')
        enter(f"#{i}", t, "pop", 0.5)
        cue(t, "click", 0.4)
    put('<div id="file" class="file" style="left:160px;top:420px"><div class="ftab"></div><div class="fbody">Nomination<br><b>file</b></div></div>')
    enter("#file", a + 0.05, "drop", 0.6)
    box("fb1", 760, 380, "Prime Minister's Department", "**Honours Unit**", 62.6)
    line(62.3, 460, 520, 750, 520, d=0.5)
    box("fb2", 1420, 380, "Twice a year", "**Committee** decides", 65.4)
    line(65.1, 1180, 520, 1410, 520, d=0.5)
    cam_set(1.0, 960, 540)
    cam(65.0, 1.0, 1500, 540, 1.6)
    for k, (d1, d2, t) in enumerate((("1 January", "New Year Honours", 69.5), ("June", "King's Birthday Honours", 70.4))):
        i = nid("cal")
        put(f'<div id="{i}" class="cal" style="left:{1960 + k * 380}px;top:320px"><div class="calh"></div><div class="cald">{d1}</div><div class="call">{d2}</div></div>')
        enter(f"#{i}", t, "flip", 0.6)
        cue(t, "soft", 0.4)
    line(69.2, 1840, 520, 1950, 520, d=0.3)
    cam(69.0, 1.0, 1830, 540, 1.2)


@board(72.0, "paper", "in")
def b_king(a, b):
    card(a + 0.05, "knighting_beckham", 1180, 520, 980, rot=-1, kind="zoom", credit=C("knighting_beckham"), pos="50% 40%")
    txt(a + 0.3, "Final approval:", 120, 300, size=44, w=460)
    txt(a + 0.6, "the **King**.", 120, 360, size=80, w=460)
    cam_set(1.0, 960, 540)
    cam(a + 0.2, 1.08, 1000, 520, 2.0, "sine.inOut")


@board(74.1, "dark", "wipe")
def b_titles(a, b):
    txt(a + 0.1, "A twist: New Zealand once **stopped** making Sirs.", 160, 160, size=58, w=1600)
    line(77.0, 220, 600, 1700, 600, d=1.0, color="#F3EFE6", w=3)
    dot(79.4, 640, 600, 14, RED)
    num(79.5, "2000", 640, 470, size=110, count=False, color="#F3EFE6")
    put('<div id="sir0" class="tx" style="left:640px;top:700px;transform:translateX(-50%);font-size:64px;font-weight:800;color:#F3EFE6">Sir</div>')
    enter("#sir0", 79.8, "up", 0.4)
    strike(80.6, "#sir0")
    small(80.9, "Knighthoods ended", 640, 800, anchor="tc", align="center", w=400)
    dot(82.5, 1320, 600, 14, Y)
    num(82.6, "2009", 1320, 470, size=110, count=False, color="#F3EFE6")
    put('<div id="sir1" class="tx" style="left:1320px;top:700px;transform:translateX(-50%);font-size:64px;font-weight:800;color:#FEDE5C">Sir</div>')
    enter("#sir1", 83.2, "pop", 0.5)
    small(83.4, "Brought back", 1320, 800, anchor="tc", align="center", w=400)


@board(84.6, "paper", "up")
def b_order(a, b):
    small(a + 0.1, "New Zealand Order of Merit", 160, 130, size=24)
    lv = [("GNZM", "Knight / Dame Grand Companion", 760), ("KNZM", "Knight / Dame Companion", 900), ("CNZM", "Companion", 1040),
          ("ONZM", "Officer", 1180), ("MNZM", "Member", 1320)]
    for k, (code, nm, wd) in enumerate(lv):
        i = f"lv{k}"
        put(f'<div id="{i}" class="lvl" style="left:{960 - wd / 2 + 260}px;top:{200 + k * 118}px;width:{wd}px"><b>{code}</b><span>{nm}</span></div>')
        enter(f"#{i}", a + 0.3 + k * 0.12, "left", 0.45)
    anim(f'tl.to("#lv1",{{backgroundColor:"{BLUE}",color:"#fff",scale:1.06,duration:.4}},{E.L(85.6)})')
    anim(f'tl.to("#lv0,#lv2,#lv3,#lv4",{{opacity:.35,duration:.4}},{E.L(85.6)})')
    cue(85.6, "impact", 0.4)
    note(88.0, "Knight Companion of the **NZ Order of Merit**", 90, 330, 480, 385, size=36, w=380)
    note(90.6, "2nd-highest level", 110, 560, 480, 405, size=36, w=330)
    put('<div id="nm" class="tx" style="left:960px;top:840px;transform:translateX(-50%);font-size:76px;white-space:nowrap">'
        '<span class="mk" style="font-weight:800">Sir</span> Kane Williamson</div>')
    enter("#nm", 92.5, "up", 0.6)
    cue(92.5, "soft", 0.4)


@board(95.5, "paper", "slideL")
def b_hotmail(a, b):
    headline(a + 0.1, "New Year Honours 2027: Kane Williamson made a Knight Companion of the NZ Order of Merit", "New Year Honours list", 160, 200, w=700, size=38)
    put('''<div id="hm" class="hm" style="left:1000px;top:330px"><div class="hmb"><b>Hotmail</b><span>Inbox</span></div>
  <div class="hmr"><i class="av"></i><div><b>Honours Unit</b><br>Confidential: New Year Honours 2027</div></div>
  <div class="hmr dim"><i class="av"></i><div><b>MSN Messenger</b><br>You have 3 new contacts</div></div></div>''')
    enter("#hm", 99.9, "slideR", 0.7)
    note(102.6, "yes, **Hotmail!**", 1380, 760, 1350, 560, size=46, w=320, color=RED)
    cam(99.6, 1.05, 1080, 500, 1.4)


@board(103.9, "dark", "in")
def b_quote1(a, b):
    card(a + 0.1, "kane_look_up", 1310, 520, 920, rot=1.2, kind="slideR", credit=C("kane_look_up"), pos="60% 40%")
    put('<div id="q1m" class="qm">\u201c</div>')
    enter("#q1m", a + 0.2, "pop", 0.5)
    txt(a + 0.4, "I actually thought it was like a **spam** sort of email, so I didn't really jump into it.", 150, 330, size=50, w=660, italic=True)
    small(a + 3.0, "Kane Williamson", 150, 720, size=22)


@board(110.6, "paper", "up")
def b_nudge(a, b):
    txt(a + 0.1, "2 days later…", 960, 360, size=110, w=1400, align="center", anchor="tc")
    put('<div id="ntf" class="ntf"><i></i><div><b>Message</b><br>Mate, did you open that email?</div></div>')
    enter("#ntf", a + 0.8, "down", 0.6)
    cue(a + 0.8, "click", 0.6)


# --- chapter 2: why Kane -----------------------------------------------------------

@board(113.3, "paper", "in")
def b_ch2(a, b):
    small(a + 0.1, "Chapter 02", 160, 180, size=24)
    txt(a + 0.2, "Why **Kane**?", 160, 230, size=110, w=900)
    put('<div id="cit" class="cit" style="left:1000px;top:330px"><div class="cith">Citation</div>'
        '<div class="citt"><span id="cw0">For</span> <span id="cw1">services</span> <span id="cw2">to</span> <span id="cw3">cricket.</span></div></div>')
    enter("#cit", 115.8, "flip", 0.6)
    for k in range(4):
        anim(f'tl.fromTo("#cw{k}",{{backgroundColor:"rgba(254,222,92,0)"}},{{backgroundColor:"rgba(254,222,92,1)",duration:.2}},{E.L(116.6 + k * 0.32)})')
        cue(116.6 + k * 0.32, "tick", 0.35)
    num(118.9, "4", 560, 730, size=170, label="words", count=False)
    num(119.8, "16", 900, 730, size=170, label="years of story")
    cam_set(1.0, 960, 540)
    cam(115.5, 1.04, 1000, 520, 2.5, "sine.inOut")


@board(121.8, "paper", "slideL")
def b_debut(a, b):
    card(a + 0.1, "kane_debut_2010", 470, 520, 440, rot=-2, kind="drop", credit=C("kane_debut_2010"), pos="50% 30%")
    small(a + 0.5, "4 November 2010 · vs India · Ahmedabad", 860, 260, w=900, size=24)
    num(124.6, "131", 860, 330, size=260, label="on Test debut", anchor="tl")
    i = headline(126.3, "2016: New Zealand's full-time Test captain", "Captaincy", 860, 760, w=660, size=34, kind="left")


@board(129.4, "paper", "in")
def b_no1(a, b):
    card(a + 0.1, "icc_no1", 1390, 520, 620, rot=2, kind="zoom", credit=C("icc_no1"))
    txt(a + 0.2, "31 December 2020", 150, 200, size=56, w=800)
    txt(a + 0.6, "World **No. 1** Test batter", 150, 280, size=56, w=800)
    for k, (img, nm, t) in enumerate((("cut_smith", "Smith", 132.5), ("cut_root", "Root", 133.1), ("cut_kohli", "Kohli", 133.7))):
        i = cutout(t, img, 250 + k * 270, 900, 340, kind="rise")
        small(t, nm, 250 + k * 270, 915, w=200, anchor="tc", align="center", size=20)
        anim(f'tl.to("#{i}",{{y:60,scale:.88,filter:"grayscale(1) brightness(.9)",duration:.6}},{E.L(134.8 + k * 0.1)})')
    note(134.9, "all 3 left behind", 830, 560, 760, 700, size=36, w=300)


@board(136.1, "paper", "out")
def b_career(a, b):
    small(a + 0.1, "Test career · 2010–2026", 960, 250, w=800, anchor="tc", align="center")
    num(137.0, "110", 420, 520, size=210, label="Tests")
    num(138.0, "9,515", 960, 520, size=210, label="runs", comma=True)
    num(139.4, "33", 1500, 520, size=210, label="hundreds")
    cam_set(2.1, 420, 540)
    cam(137.6, 1.55, 700, 540, 0.8)
    cam(139.0, 1.0, 960, 540, 1.0)
    note(141.0, "more than any New Zealand batter", 1190, 760, 960, 700, size=36, w=380)


@board(141.2, "paper", "slideL")
def b_decade(a, b):
    txt(a + 0.1, "ICC Test Team of the **Decade**", 160, 140, size=64, w=1600)
    names = ["Cook", "Warner", "Williamson", "Kohli", "Smith", "Sangakkara", "Stokes", "Ashwin", "Steyn", "Broad", "Anderson"]
    flags = ["ENG", "AUS", "NZ", "IND", "AUS", "SL", "ENG", "IND", "SA", "ENG", "ENG"]
    for k, (nm, fl) in enumerate(zip(names, flags)):
        i = f"dc{k}"
        put(f'<div id="{i}" class="dtile{" hi" if fl == "NZ" else ""}" style="left:{160 + (k % 6) * 270}px;top:{320 + (k // 6) * 250}px">'
            f'<span>{fl}</span><b>{nm}</b></div>')
        enter(f"#{i}", a + 0.5 + k * 0.08, "pop", 0.35)
    anim(f'tl.to("#dc0,#dc1,#dc3,#dc4,#dc5,#dc6,#dc7,#dc8,#dc9,#dc10",{{opacity:.3,duration:.4}},{E.L(143.6)})')
    anim(f'tl.to("#dc2",{{scale:1.15,duration:.4,ease:"back.out(2)"}},{E.L(143.6)})')
    note(143.9, "the **only** New Zealander", 1000, 700, 830, 545, size=38, w=380)
    cam(143.5, 1.1, 880, 480, 1.6)


# --- 2019 ---------------------------------------------------------------------------

@board(146.4, "dark", "in")
def b_rehook1(a, b):
    txt(a + 0.1, "But runs alone don't make you a //Sir//.", 960, 380, size=76, w=1600, align="center", anchor="tc")
    txt(149.0, "Kane is remembered for his **character**.", 960, 500, size=56, w=1500, align="center", anchor="tc")
    small(151.2, "14 July 2019 · Lord's · World Cup final", 960, 640, w=900, anchor="tc", align="center", size=26)


@board(152.9, "paper", "up")
def b_score(a, b):
    put('''<div id="sb" class="sb" style="left:360px;top:150px">
  <div class="sbr"><span>New Zealand</span><b id="s_nz">241</b></div>
  <div class="sbr"><span>England</span><b id="s_en">241</b></div>
  <div class="sbr sm2"><span>Super Over</span><b id="s_so">15 · 15</b></div>
  <div class="sbr sm2"><span>Boundaries</span><b id="s_bd">17 · 26</b></div></div>''')
    enter("#sb", a + 0.1, "rise", 0.6)
    anim(f'tl.from("#sb .sbr",{{opacity:0,x:-60,duration:.4,stagger:{{each:0,amount:0}}}},{E.L(a + 0.1)})')
    for k, t in enumerate((153.4, 155.0, 156.6, 159.8)):
        anim(f'tl.fromTo("#sb .sbr:nth-child({k + 1})",{{opacity:0,x:-80}},{{opacity:1,x:0,duration:.45,ease:"power3.out"}},{E.L(t)})')
        cue(t, "impact" if k < 2 else "click", 0.45)
    stamp(155.4, "Tie", 1400, 300, rot=-8, size=46, color=BLUE)
    stamp(157.2, "Tie again", 1480, 470, rot=6, size=40, color=BLUE)
    card(158.2, "eng_champions_2019", 1530, 800, 520, rot=3, kind="slideR", credit=C("eng_champions_2019"), pos="50% 40%", z=8)


@board(161.9, "paper", "slideL")
def b_calm(a, b):
    card(a + 0.1, "kane_2019_consoled", 1290, 500, 920, rot=-1.5, kind="zoom", credit=C("kane_2019_consoled"), pos="50% 50%")
    txt(162.3, "Any other captain would have **blown up** at the rules.", 120, 220, size=54, w=660)
    txt(167.4, "Kane? **Calm.**", 120, 480, size=80, w=660)
    txt(169.1, "Everyone knew the rules. He //congratulated// England.", 120, 640, size=44, w=660)


@board(172.5, "dark", "in")
def b_578(a, b):
    num(a + 0.2, "578", 700, 470, size=300, label="runs at the 2019 World Cup", color=Y)
    small(174.4, "most by a captain at one World Cup", 700, 700, w=900, anchor="tc", align="center")
    cutout(a + 0.4, "cut_k_full", 1450, 1000, 820, kind="rise")
    headline(177.0, "Player of the Tournament", "ICC Cricket World Cup 2019", 1120, 150, w=420, size=34, kind="drop", rot=-2)


@board(178.6, "paper", "wipe")
def b_wtc(a, b):
    card(a + 0.1, "wtc_mace_team", 1280, 470, 900, rot=1.5, kind="slideR", credit=C("wtc_mace_team"), pos="50% 40%")
    small(a + 0.3, "2 years later · WTC final · vs India", 120, 220, w=620, size=24)
    num(181.8, "52*", 120, 270, size=230, label="Kane, not out", anchor="tl", count=False)
    line(184.8, 180, 880, 700, 880, d=0.8)
    dot(184.8, 180, 880, 10)
    dot(185.6, 700, 880, 12, Y)
    small(184.9, "2000", 180, 905, w=200, anchor="tc", align="center")
    small(185.7, "2021", 700, 905, w=200, anchor="tc", align="center")
    note(186.2, "first ICC trophy in 21 years", 280, 760, 600, 870, size=34, w=380)


@board(188.8, "paper", "in")
def b_knights(a, b):
    small(a + 0.1, "New Zealand's cricketing knights", 960, 110, w=900, anchor="tc", align="center")
    card(a + 0.3, "sir_kane_poster", 1200, 470, 420, rot=2, kind="slideR", credit=C("sir_kane_poster"), cap="**Sir Kane Williamson** · 2027")
    card(191.8, "hadlee_wiki", 650, 470, 420, 520, rot=-2, kind="slideL", credit=C("hadlee_wiki"), pos="50% 30%", cap="**Sir Richard Hadlee** · 1990")
    num(189.5, "2nd", 1620, 330, size=120, count=False, lw=300)
    put('<div id="q2" class="qstrip"><span class="qmk">\u201c</span>It\'s an honour to be recognised, but it\'s not an achievement '
        'or something you set out to receive.<span class="qby">Kane Williamson</span></div>')
    enter("#q2", 195.6, "up", 0.6)
    cam(195.3, 0.92, 960, 560, 1.0)


@board(202.55, "dark", "in")
def b_clip(a, b):
    # Kane only: first his words over the two knights, then the interview cropped to Kane (no channel graphics)
    card(a + 0.1, "hadlee_wiki", 1100, 470, 360, 440, rot=-2, kind="slideL", credit=C("hadlee_wiki"), pos="50% 30%")
    card(a + 0.3, "sir_kane_poster", 1560, 470, 360, rot=2, kind="slideR", credit=C("sir_kane_poster"))
    i = vid(207.89, 216.5, "assets/in/kane_iv.mp4", 1290, 500, 960, 640, 0.0, credit="VIDEO: SPORT NATION", kind="zoom", rot=1.0)
    small(a + 0.2, "Kane on joining Sir Richard Hadlee", 150, 300, w=700, size=24)
    txt(202.9, "Sir Richard is an absolute **legend**…", 150, 360, size=54, w=640, italic=True)
    txt(210.9, "…whether you have a **WhatsApp group** or something.", 150, 560, size=44, w=640, italic=True)
    cue(202.6, "soft", 0.3)


# --- chapter 3: why not Sachin -------------------------------------------------------

@board(217.2, "paper", "slideL")
def b_q2(a, b):
    small(a + 0.1, "Chapter 03", 160, 140, size=24)
    txt(a + 0.2, "Why not **Sir Sachin**?", 160, 190, size=92, w=1100)
    card(219.2, "kane_cap_smile", 360, 650, 330, 380, rot=-3, kind="drop", credit=C("kane_cap_smile"), cap="Sir Kane")
    card(220.3, "bradman", 760, 650, 330, 380, rot=2, kind="drop", credit=C("bradman"), pos="50% 15%", cap="Sir Don")
    card(221.8, "sachin_shades", 1350, 620, 440, 500, rot=-1.5, kind="slideR", credit=C("sachin_shades"), pos="50% 20%", cap="Sachin Tendulkar")
    put('<div id="qq" class="tx" style="left:1660px;top:330px;font-size:220px;font-weight:900;color:#C2362B;z-index:9">?</div>')
    enter("#qq", 222.6, "pop", 0.4)


@board(224.8, "paper", "in")
def b_constitution(a, b):
    txt(a + 0.1, "Did England or Australia never think of it?", 160, 150, size=52, w=1500)
    txt(228.0, "The reason is in our //own// **Constitution**.", 160, 240, size=52, w=1500)
    put('<div id="book" class="book" style="left:760px;top:360px"><div class="bk1">THE</div><div class="bk2">CONSTITUTION</div>'
        '<div class="bk1">OF INDIA</div><div class="bkl"></div></div>')
    enter("#book", 229.6, "rise", 0.8)
    cue(229.6, "impact", 0.4)


@board(233.0, "paper", "out")
def b_art18(a, b):
    put('''<div id="pg" class="page" style="left:360px;top:110px"><div class="pgh">Article 18</div><div class="pgs">Abolition of titles</div>
  <p id="a1"><b>(1)</b> No title, not being a military or academic distinction, shall be conferred by the State.</p>
  <p id="a2"><b>(2)</b> No citizen of India shall accept any title from any foreign State.</p></div>''')
    enter("#pg", a + 0.05, "fade", 0.4)
    anim(f'tl.fromTo("#a1",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:2.2,ease:"none"}},{E.L(233.6)})')
    anim(f'tl.fromTo("#a2",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:2.0,ease:"none"}},{E.L(239.9)})')
    cam_set(2.2, 900, 350)
    cam(a + 0.1, 1.25, 960, 420, 1.2, "power3.out")
    cam(239.6, 1.25, 960, 600, 1.0)
    note(242.8, "think about why", 1500, 850, 1400, 760, size=40, w=300, color=RED)


@board(245.1, "dark", "slideL")
def b_equal(a, b):
    txt(a + 0.1, "After 1947: **everyone equal**.", 160, 180, size=70, w=1500)
    for k, (w_, t) in enumerate((("Sir", 248.5), ("Rai Bahadur", 249.6), ("Raja's titles", 251.1))):
        i = f"tg{k}"
        put(f'<div id="{i}" class="tag" style="left:{200 + k * 520}px;top:480px">{w_}</div>')
        enter(f"#{i}", t - 0.35, "drop", 0.4)
        strike(t + 0.15, f"#{i}", RED, 8)


@board(252.8, "paper", "in")
def b_bharat(a, b):
    card(a + 0.1, "sachin_bharat_ratna_pranab", 1290, 500, 820, rot=1.5, kind="slideR", credit=C("sachin_bharat_ratna_pranab"), pos="50% 35%")
    small(a + 0.3, "2014", 140, 250, size=26)
    txt(a + 0.4, "**Bharat Ratna**", 140, 290, size=90, w=700)
    txt(a + 1.2, "India's highest civilian honour", 140, 410, size=40, w=620, italic=True)
    headline(256.9, "The first sportsperson to receive it", "Sachin Tendulkar", 140, 560, w=560, size=34, kind="left")


@board(260.1, "paper", "wipe")
def b_sc(a, b):
    headline(a + 0.1, "Supreme Court, 1995: Bharat Ratna and Padma awards are not titles, and must not be used before or after a name",
             "Balaji Raghavan v. Union of India", 160, 150, w=860, size=40, kind="drop", rot=-1)
    card(a + 0.6, "sachin_bharat_ratna", 1480, 480, 480, rot=2, kind="slideR", credit=C("sachin_bharat_ratna"), pos="50% 25%")
    put('<div id="np" class="nplate" style="left:160px;top:560px"><span id="np1">Bharat Ratna</span> Sachin Tendulkar</div>')
    enter("#np", 266.2, "up", 0.5)
    strike(268.9, "#np1", RED, 8)
    put('<div id="np2" class="nplate" style="left:160px;top:720px;font-size:56px"><span id="np3">Sir</span> Sachin</div>')
    enter("#np2", 269.6, "up", 0.5)
    strike(270.3, "#np3", RED, 8)


# --- the twist: Vizzy ----------------------------------------------------------------

@board(273.2, "dark", "in")
def b_wait(a, b):
    txt(a + 0.1, "But **wait.**", 140, 300, size=110, w=900)
    txt(274.5, "An Indian cricketer really //was// a **Sir**.", 140, 470, size=54, w=820)
    put('<div id="vz2" class="card" style="left:1140px;top:190px;width:560px;height:560px"><div class="rot" style="transform:rotate(2deg)">'
        f'<div class="ci"><img id="vz2i" src="{E.media("assets/ph/vizzy_1936.jpg")}" style="object-fit:cover;filter:blur(22px) grayscale(1) brightness(.8)"></div>'
        '<div class="cr">PHOTO: ARCHIVE</div></div></div>')
    enter("#vz2", a + 0.3, "zoom", 0.7)
    anim(f'tl.to("#vz2i",{{filter:"blur(0px) grayscale(1) brightness(1)",duration:1.4,ease:"power2.out"}},{E.L(275.6)})')
    cue(275.6, "boom", 0.5)


@board(278.5, "paper", "slideL")
def b_vizzy(a, b):
    card(a + 0.1, "vizzy_1936", 1340, 500, 600, rot=-1.5, kind="drop", credit=C("vizzy_1936"), pos="50% 30%")
    small(a + 0.2, "1936 · India's tour of England", 140, 230, size=26, w=800)
    txt(a + 0.5, "Captain: **Vizzy**", 140, 290, size=86, w=800)
    txt(280.6, "the Maharajkumar of Vizianagram", 140, 410, size=40, w=760, italic=True)
    note(283.4, "captain more for **who he was** than for his cricket", 180, 620, 990, 520, size=38, w=520)


@board(286.1, "paper", "up")
def b_amarnath(a, b):
    # the squad splits in two, then Amarnath is sent home
    for k in range(16):
        i = f"sq{k}"
        side = -1 if k % 2 else 1
        put(f'<i id="{i}" class="dt" style="left:{900 + (k % 8) * 22 - 80}px;top:{240 + (k // 8) * 40}px;width:18px;height:18px;background:{INK}"></i>')
        enter(f"#{i}", a + 0.1 + k * 0.02, "pop", 0.3)
        anim(f'tl.to("#{i}",{{x:{side * (160 + (k % 4) * 20)},duration:.8,ease:"power3.inOut"}},{E.L(286.8)})')
    small(a + 0.2, "The team split in two", 960, 140, w=700, anchor="tc", align="center")
    card(288.2, "amarnath_1936", 960, 650, 440, 440, rot=-2, kind="rise", credit=C("amarnath_1936"), pos="50% 25%", cap="**Lala Amarnath**")
    stamp(289.8, "Sent home", 1360, 620, rot=-10, size=46)
    note(290.4, "before the 1st Test", 1420, 760, 1200, 700, size=36, w=300)


@board(291.8, "paper", "in")
def b_knighted(a, b):
    card(a + 0.1, "vizzy_smile", 520, 540, 430, rot=-2, kind="slideL", credit=C("vizzy_smile"), pos="50% 20%")
    small(a + 0.3, "Mid-tour · 1936", 900, 280, size=26, w=800)
    put('<div id="svz" class="tx" style="left:900px;top:330px;font-size:100px;white-space:nowrap"><span id="svs" class="mk" style="font-weight:800">Sir</span> Vizzy</div>')
    enter("#svz", 293.2, "up", 0.5)
    anim(f'tl.fromTo("#svs",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:.4,ease:"power4.in"}},{E.L(293.6)})')
    cue(293.9, "impact", 0.5)
    txt(296.2, "Knighted during an //active// Test career.", 900, 500, size=46, w=900)


@board(300.9, "dark", "slideL")
def b_disaster(a, b):
    put('<div id="rep" class="report" style="left:200px;top:200px"><div class="rph">Committee report · 1936</div>'
        '<div class="rpt">On the captaincy of the tour:</div><i></i><i></i><i></i><i></i></div>')
    enter("#rep", a + 0.1, "rise", 0.6)
    stamp(301.9, "Disastrous", 520, 470, rot=-9, size=64)
    num(304.6, "1947", 1350, 360, size=230, count=False, color="#F3EFE6")
    small(305.2, "India is free", 1350, 500, w=500, anchor="tc", align="center", size=26)
    txt(306.4, "Vizzy gives up his **title**.", 1350, 600, size=52, w=700, align="center", anchor="tc")


@board(308.3, "paper", "up")
def b_letter(a, b):
    put('<div id="env" class="letter2" style="left:560px;top:160px"><div class="l2h">To: Lord Mountbatten</div>'
        '<div class="l2t">The title does not fit the ideals of the <span id="rep1">Republic of India</span>.</div>'
        '<div class="l2s">Vizzy, 1947 · paraphrased</div></div>')
    enter("#env", a + 0.1, "rise", 0.7)
    anim(f'tl.fromTo("#rep1",{{backgroundColor:"rgba(254,222,92,0)"}},{{backgroundColor:"rgba(254,222,92,1)",duration:.4}},{E.L(312.6)})')
    cam(a + 0.5, 1.1, 960, 480, 4.0, "sine.inOut")


@board(314.7, "paper", "out")
def b_collage(a, b):
    # everything from the story on one table, then pull out to see it all together
    items = [("vizzy_1936", 960, 480, 380, -2, "50% 30%"), ("amarnath_1936", 480, 300, 300, 3, "50% 25%"),
             ("sachin_bharat_ratna_pranab", 1460, 300, 340, -3, "50% 30%"), ("bradman", 470, 760, 250, -4, "50% 15%"),
             ("viv_richards", 1470, 770, 260, 4, "50% 30%"), ("sir_kane_poster", 180, 530, 260, 2, "50% 30%"),
             ("kane_2019_consoled", 1760, 540, 320, -2, "50% 50%"), ("hadlee_wiki", 960, 880, 240, 2, "50% 30%")]
    for k, (img, x, y, w, r, pos) in enumerate(items):
        hh = w * 1.15 if img in ("hadlee_wiki", "bradman", "sachin_shades") else None
        card(a + 0.05 + k * 0.06, img, x, y, w, hh, rot=r, kind="fade", credit=C(img), pos=pos, d=0.3)
    cam_set(2.4, 960, 480)
    cam(a + 0.4, 1.0, 960, 540, 2.6, "power2.inOut")
    txt(318.0, "India's only cricketing Sir… gave it up **himself**.", 960, 60, size=48, w=1700, align="center", anchor="tc")


@board(319.9, "dark", "in")
def b_legends(a, b):
    txt(a + 0.1, "Our legends don't need a //Sir//.", 960, 120, size=64, w=1600, align="center", anchor="tc")
    card(322.0, "sachin_shades", 620, 580, 460, 560, rot=-2, kind="slideL", credit=C("sachin_shades"), pos="50% 20%")
    card(323.6, "dhoni", 1300, 580, 460, 560, rot=2, kind="slideR", credit=C("dhoni"), pos="50% 18%")
    stamp(323.0, "God", 620, 930, rot=-4, size=54, color=Y)
    stamp(324.9, "Thala", 1300, 930, rot=4, size=54, color=Y)


@board(326.3, "paper", "slideL")
def b_deserve(a, b):
    card(a + 0.1, "kane_cap_smile", 1250, 520, 640, rot=1.5, kind="zoom", credit=C("kane_cap_smile"), pos="50% 45%")
    txt(a + 0.2, "And Kane, that email wasn't **spam**.", 140, 360, size=56, w=720)
    txt(329.2, "You **deserve** it.", 140, 540, size=80, w=720)


@board(330.3, "paper", "in")
def b_final(a, b):
    txt(a + 0.1, "No Article 18… who'd be India's **first Sir**?", 960, 120, size=58, w=1700, align="center", anchor="tc")
    card(333.2, "sachin_shades", 600, 590, 440, 520, rot=-2, kind="slideL", credit=C("sachin_shades"), pos="50% 20%", cap="**Sachin**")
    card(334.4, "gavaskar", 1320, 590, 440, 520, rot=2, kind="slideR", credit=C("gavaskar"), pos="52% 30%", cap="**Gavaskar**")
    put('<div id="or" class="tx" style="left:960px;top:560px;transform:translate(-50%,-50%);font-size:90px;font-style:italic">or</div>')
    enter("#or", 334.0, "pop", 0.4)
    small(336.7, "One name · in the comments", 960, 960, w=900, anchor="tc", align="center", size=26)


def end_card(a, b):
    put(f'<div id="ec" class="lgw" style="top:380px"><img src="{E.media("assets/logo.png")}"></div>')
    enter("#ec", a + 0.1, "pop", 0.6)
    txt(a + 0.6, "Follow for more cricket stories.", 960, 640, size=50, w=1400, align="center", anchor="tc")


EXTRA = f"""
.yel{{background:{Y}}}
.lgw{{position:absolute;left:50%;top:300px;transform:translateX(-50%);padding:22px 34px;border-radius:18px;background:{INK};z-index:6}}
.lgw img{{width:520px;display:block}}
.mail{{position:absolute;width:1300px;height:720px;background:#fff;border-radius:18px;box-shadow:0 30px 80px rgba(0,0,0,.25);display:flex;overflow:hidden;z-index:5;font-family:"IDisp"}}
.mside{{width:260px;background:#f4f2ec;padding:30px 20px;box-sizing:border-box}}
.mlogo{{font-weight:800;font-size:34px;margin-bottom:30px;color:{BLUE}}}
.mf{{font-weight:600;font-size:22px;padding:12px 16px;border-radius:10px;color:#444;display:flex;justify-content:space-between}}
.mf.act{{background:#e5e1d6;color:{INK}}}
.mlist{{flex:1;padding:20px 0}}
.mrow{{display:flex;gap:22px;align-items:center;padding:26px 30px;border-bottom:1px solid #eee;font-size:22px;color:{INK};transform-origin:0 50%}}
.mrow b{{width:250px;flex:none}}.mrow span{{flex:1;color:#555;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}.mrow strong{{color:{INK}}}
.mrow i{{font-style:normal;color:#888;font-size:18px}}.mrow.dim{{opacity:.55}}
.pp{{position:absolute;width:140px;text-align:center;z-index:5}}
.ppl{{margin-top:10px;font-family:"IDisp";font-weight:800;font-size:24px;letter-spacing:.08em;text-transform:uppercase;white-space:nowrap;margin-left:-40px;margin-right:-40px}}
.form{{position:absolute;width:620px;padding:40px 44px;background:#fff;box-shadow:0 24px 60px rgba(0,0,0,.2);z-index:5;font-family:"IDisp"}}
.fh{{font-weight:800;font-size:34px;margin-bottom:26px}}
.fl{{margin:18px 0}}.fl span{{display:block;font-weight:600;font-size:18px;letter-spacing:.1em;text-transform:uppercase;color:#888}}
.fl i{{display:block;height:2px;background:#ccc;margin-top:26px}}
.fsig{{margin-top:34px;font-family:"HW";font-size:40px;color:{BLUE}}}
.letter{{position:absolute;width:300px;height:380px;padding:30px;box-sizing:border-box;background:#fffdf7;box-shadow:0 20px 50px rgba(0,0,0,.22);z-index:6;font-family:"IDisp"}}
.lth{{font-weight:800;font-size:22px;margin-bottom:24px}}.letter i{{display:block;height:2px;background:#ddd;margin:22px 0}}
.lts{{font-family:"HW";font-size:32px;color:{BLUE};margin-top:30px}}
.file{{position:absolute;width:280px;height:200px;z-index:6}}
.ftab{{width:110px;height:30px;background:#d9b65a;border-radius:8px 8px 0 0}}
.fbody{{height:170px;background:#e9c970;border-radius:0 10px 10px 10px;box-shadow:0 16px 36px rgba(0,0,0,.2);display:flex;align-items:center;justify-content:center;text-align:center;font-size:34px;line-height:1.1}}
.fbox{{position:absolute;width:410px;padding:30px 30px;background:#fff;box-shadow:0 18px 44px rgba(0,0,0,.18);z-index:5}}
.fbt{{font-family:"IDisp";font-weight:600;font-size:18px;letter-spacing:.14em;text-transform:uppercase;color:#888}}
.fbb{{margin-top:12px;font-size:48px}}.fbb b{{font-weight:800}}
.cal{{position:absolute;width:320px;height:300px;background:#fff;box-shadow:0 18px 44px rgba(0,0,0,.18);text-align:center;z-index:5}}
.calh{{height:60px;background:{RED}}}.cald{{margin-top:40px;font-weight:900;font-size:60px}}
.call{{margin-top:16px;font-family:"IDisp";font-weight:600;font-size:20px;letter-spacing:.1em;text-transform:uppercase;color:#666;padding:0 20px}}
.lvl{{position:absolute;height:92px;display:flex;align-items:center;gap:26px;padding:0 34px;box-sizing:border-box;background:#fff;box-shadow:0 10px 26px rgba(0,0,0,.12);z-index:5;font-family:"IDisp";color:{INK}}}
.lvl b{{font-weight:800;font-size:34px;letter-spacing:.06em}}.lvl span{{font-weight:600;font-size:24px;opacity:.75}}
.hm{{position:absolute;width:720px;background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 26px 60px rgba(0,0,0,.22);z-index:6;font-family:"IDisp"}}
.hmb{{display:flex;justify-content:space-between;align-items:center;padding:22px 28px;background:#0a5fb4;color:#fff}}
.hmb b{{font-size:34px;font-style:italic}}.hmb span{{font-weight:600;font-size:20px;opacity:.85}}
.hmr{{display:flex;gap:20px;align-items:center;padding:24px 28px;border-bottom:1px solid #eee;font-size:22px;line-height:1.35}}.hmr.dim{{opacity:.5}}
.av{{width:54px;height:54px;border-radius:50%;background:#c9d7ea;flex:none}}
.qm{{position:absolute;left:130px;top:150px;font-size:240px;line-height:1;color:{Y};font-weight:900;z-index:6}}
.ntf{{position:absolute;left:50%;top:560px;transform:translateX(-50%);display:flex;gap:20px;align-items:center;padding:22px 30px;width:620px;border-radius:22px;
  background:#fff;box-shadow:0 20px 50px rgba(0,0,0,.2);font-family:"IDisp";font-size:24px;line-height:1.35;z-index:6}}
.ntf i{{width:60px;height:60px;border-radius:14px;background:#2fbf5b;flex:none}}
.cit{{position:absolute;width:760px;padding:40px 46px;background:#fffdf7;box-shadow:0 24px 60px rgba(0,0,0,.2);z-index:6;border-top:10px solid {INK}}}
.cith{{font-family:"IDisp";font-weight:800;font-size:20px;letter-spacing:.2em;text-transform:uppercase;color:#888}}
.citt{{margin-top:20px;font-size:70px;font-style:italic}}.citt span{{padding:0 .06em}}
.dtile{{position:absolute;width:240px;height:210px;background:#fff;box-shadow:0 12px 30px rgba(0,0,0,.14);display:flex;flex-direction:column;
  justify-content:center;align-items:center;gap:12px;z-index:5}}
.dtile span{{font-family:"IDisp";font-weight:800;font-size:20px;letter-spacing:.2em;color:#888}}.dtile b{{font-size:36px;font-weight:800}}
.dtile.hi{{background:{BLUE};color:#fff}}.dtile.hi span{{color:#fff}}
.sb{{position:absolute;width:820px;background:{INK};color:#F3EFE6;padding:26px 44px;box-shadow:0 26px 60px rgba(0,0,0,.3);z-index:5;font-family:"IDisp"}}
.sbr{{display:flex;justify-content:space-between;align-items:center;padding:22px 0;border-bottom:1px solid rgba(255,255,255,.15)}}
.sbr span{{font-weight:600;font-size:34px;letter-spacing:.06em;text-transform:uppercase}}.sbr b{{font-family:"PF";font-weight:900;font-size:96px}}
.sbr.sm2 b{{font-size:64px;color:{Y}}}
.qstrip{{position:absolute;left:260px;right:260px;top:830px;padding:22px 34px 20px;background:{INK};color:#F3EFE6;font-size:32px;font-style:italic;line-height:1.3;z-index:8}}
.qmk{{color:{Y};font-size:60px;line-height:0;vertical-align:-18px;margin-right:8px}}
.qby{{display:block;margin-top:8px;font-family:"IDisp";font-style:normal;font-weight:600;font-size:16px;letter-spacing:.18em;text-transform:uppercase;opacity:.7}}
.book{{position:absolute;width:400px;height:540px;background:#2b3a67;color:#e8d9a8;text-align:center;box-shadow:16px 26px 60px rgba(0,0,0,.35);border-left:22px solid #1f2b4f;z-index:5}}
.bk1{{margin-top:60px;font-size:34px;letter-spacing:.3em}}.bk2{{margin-top:40px;font-size:44px;font-weight:800;letter-spacing:.08em}}
.bk1+.bk2+.bk1{{margin-top:30px}}.bkl{{margin:60px auto 0;width:120px;height:120px;border:3px solid #e8d9a8;border-radius:50%}}
.page{{position:absolute;width:1200px;padding:60px 80px;background:#fffdf7;box-shadow:0 30px 70px rgba(0,0,0,.2);z-index:5}}
.pgh{{font-size:80px;font-weight:900}}.pgs{{font-family:"IDisp";font-weight:600;font-size:22px;letter-spacing:.2em;text-transform:uppercase;color:#888;margin:10px 0 30px}}
.page p{{font-size:46px;line-height:1.35;margin:26px 0;background-image:linear-gradient({Y},{Y});background-repeat:no-repeat;background-size:0% 100%;padding:0 6px}}
.tag{{position:absolute;padding:20px 40px;border:3px solid #F3EFE6;color:#F3EFE6;font-size:64px;white-space:nowrap;z-index:5}}
.nplate{{position:absolute;padding:18px 34px;background:#fff;box-shadow:0 14px 34px rgba(0,0,0,.16);font-size:64px;white-space:nowrap;z-index:6}}
.nplate span{{position:relative;display:inline-block}}
.report{{position:absolute;width:640px;height:520px;padding:44px;box-sizing:border-box;background:#f3efe6;color:{INK};z-index:5;font-family:"IDisp"}}
.rph{{font-weight:800;font-size:28px}}.rpt{{margin-top:20px;font-family:"PF";font-size:34px;font-style:italic}}.report i{{display:block;height:2px;background:#ccc;margin:30px 0}}
.letter2{{position:absolute;width:800px;padding:60px 70px;background:#fffdf7;box-shadow:0 30px 70px rgba(0,0,0,.2);z-index:5}}
.l2h{{font-family:"IDisp";font-weight:800;font-size:26px;letter-spacing:.1em;text-transform:uppercase}}
.l2t{{margin-top:36px;font-size:54px;line-height:1.3;font-style:italic}}.l2t span{{padding:0 .05em}}
.l2s{{margin-top:40px;font-family:"IDisp";font-weight:600;font-size:18px;letter-spacing:.16em;text-transform:uppercase;color:#888}}
"""
E.EXTRA_CSS[0] = EXTRA


# ----------------------------------------------------------------------------- build

TRANS_IN = {
    "cut": None,
    "in": ("{scale:.82,opacity:0}", "{scale:1,opacity:1,duration:.7,ease:'power3.out'}"),
    "out": ("{scale:1.9,opacity:0}", "{scale:1,opacity:1,duration:.8,ease:'power3.out'}"),
    "slideL": ("{x:1920}", "{x:0,duration:.7,ease:'power3.inOut'}"),
    "up": ("{y:1080}", "{y:0,duration:.7,ease:'power3.inOut'}"),
    "wipe": ("{clipPath:'inset(0% 0% 0% 100%)'}", "{clipPath:'inset(0% 0% 0% 0%)',duration:.7,ease:'power3.inOut'}"),
    "circle": ("{clipPath:'circle(0% at 50% 50%)'}", "{clipPath:'circle(75% at 50% 50%)',duration:.7,ease:'power3.inOut'}"),
}
TRANS_PREV = {"in": "{scale:1.3,opacity:0,duration:.7,ease:'power3.in'}", "slideL": "{x:-700,duration:.7,ease:'power3.inOut'}",
              "up": "{y:-400,duration:.7,ease:'power3.inOut'}", "out": "{scale:.75,opacity:0,duration:.7,ease:'power3.inOut'}"}


def make_subs(c0, c1):
    out = []
    for k, (s, e, t) in enumerate(SUBS):
        s, e = MAP(s), MAP(e)
        if s >= c1 or e <= c0:
            continue
        s, e = max(s, c0), min(e + 0.15, c1)
        out.append(f'<div class="clip subt" data-start="{s - c0:.3f}" data-duration="{e - s:.3f}" id="sub{k}"><span>{esc(t)}</span></div>')
    return "\n".join(out)


def chunk_bounds(sc):
    b, last = [0.0], 0.0
    for t, *_ in sc:
        if t - last >= 55:
            b.append(t)
            last = t
    b.append(TOTAL)
    return b


def build():
    os.makedirs(E.MEDIA, exist_ok=True)
    fs = "/tmp/claude-0/s/484542452027/scratchpad/fs"
    fonts = {"pf-400": "playfair-display-latin-400-normal", "pf-700": "playfair-display-latin-700-normal",
             "pf-800": "playfair-display-latin-800-normal", "pf-900": "playfair-display-latin-900-normal",
             "pf-400i": "playfair-display-latin-400-italic", "pf-700i": "playfair-display-latin-700-italic"}
    fdir = os.path.join(HERE, "assets", "fonts")
    os.makedirs(fdir, exist_ok=True)
    for k, v in fonts.items():
        src = os.path.join(fs, "fontsource-playfair-display", "files", v + ".woff2")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(fdir, k + ".woff2"))
    src = os.path.join(fs, "fontsource-caveat", "files", "caveat-latin-600-normal.woff2")
    if os.path.exists(src):
        shutil.copy(src, os.path.join(fdir, "caveat-600.woff2"))
    for f in os.listdir(fdir):
        shutil.copy(os.path.join(fdir, f), os.path.join(E.MEDIA, f))
    for n in ("SemiBold", "ExtraBold"):
        shutil.copy(f"/usr/share/fonts/opentype/inter/InterDisplay-{n}.otf", os.path.join(E.MEDIA, f"InterDisplay-{n}.otf"))
    shutil.copy(os.path.join(HERE, "..", "..", "doc_video", "node_modules", "gsap", "dist", "gsap.min.js"), os.path.join(E.MEDIA, "gsap.min.js"))
    os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
    shutil.copy(os.path.join(HERE, "..", "..", "kohli_countdown", "assets", "logo.png"), os.path.join(HERE, "assets", "logo.png"))
    shutil.copy(os.path.join(HERE, "assets", "logo.png"), os.path.join(E.MEDIA, "logo.png"))
    grain = os.path.join(E.MEDIA, "grain.png")
    if not os.path.exists(grain):
        import numpy as np
        from PIL import Image
        n = (np.random.default_rng(3).normal(128, 40, (256, 256))).clip(0, 255).astype("uint8")
        Image.fromarray(n, "L").convert("RGBA").save(grain)

    sc = sorted([(MAP(a), m, tr, f) for a, m, tr, f in BOARDS], key=lambda x: x[0]) + [(round(VO_LEN + 0.4, 2), "dark", "in", end_card)]
    bounds = chunk_bounds(sc)
    E.events.clear()
    chunks = []
    for k in range(len(bounds) - 1):
        c0, c1 = bounds[k], bounds[k + 1]
        E.js.clear()
        E.OFF[0] = c0
        bodies, prev = [], None
        for j, (a, mode, trans, f) in enumerate(sc):
            if not (c0 <= a < c1):
                continue
            b = sc[j + 1][0] if j + 1 < len(sc) else TOTAL
            b = min(b, c1)
            bid, did, sid = nid("B"), nid("D"), nid("S")
            E.CUR.update(stage=[], sid=sid, dark=(mode == "dark"), a=INV(a), b=INV(b))
            f(INV(a), INV(b))
            end = min(b + 0.75, c1)
            bodies.append(f'<div id="{bid}" class="clip board {mode}" data-start="{a - c0:.3f}" data-duration="{end - a:.3f}" style="z-index:{10 + j}">'
                          f'<div class="grain"></div><div class="drift" id="{did}"><div class="stage" id="{sid}">{"".join(E.CUR["stage"])}</div></div></div>')
            anim(f'tl.fromTo("#{did}",{{scale:1}},{{scale:1.035,duration:{end - a:.2f},ease:"none"}},{a - c0:.3f})')
            tr = None if a <= c0 + 0.01 else TRANS_IN.get(trans)
            if tr:
                anim(f'tl.fromTo("#{bid}",{tr[0]},{tr[1]},{a - c0:.3f})')
                cue(a, "whoosh", 0.35)
                if prev and trans in TRANS_PREV:
                    anim(f'tl.to("#{prev}",{TRANS_PREV[trans]},{a - c0:.3f})')
            prev = bid
        body = "\n".join(bodies)
        d = os.path.join(E.HF, f"c{k}")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w") as fh:
            fh.write(E.page(c0, c1, body, make_subs(c0, c1)))
        chunks.append([round(c0, 3), round(c1, 3)])
        print(f"chunk {k}: {c0:7.2f}-{c1:7.2f}")
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump({"total": TOTAL, "events": sorted(E.events)}, open(os.path.join(HERE, "out", "events.json"), "w"))
    json.dump(chunks, open(os.path.join(HERE, "out", "chunks.json"), "w"))
    print(f"doc {TOTAL:.1f}s, {len(sc)} boards, {len(chunks)} chunks, {len(E.events)} sfx")


if __name__ == "__main__":
    build()
