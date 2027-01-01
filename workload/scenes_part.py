# ----------------------------------------------------------------------------- Workload Watch scenes (spliced into reel.py by patch_reel.py)
# v2: visuals follow the words. Word times come from out/beats.json ("words", mapped onto the reel timeline).

CAR_SVG = ("<svg viewBox='0 0 120 50' xmlns='http://www.w3.org/2000/svg'><path fill='%23FEDE5C' d='M8 34c0-6 3-9 9-10l14-3 13-10c3-2 6-3 10-3h22c4 0 7 1 10 4l11 10 12 2c5 1 7 4 7 8v6c0 2-1 3-3 3h-9a11 11 0 0 0-21 0H40a11 11 0 0 0-21 0h-8c-2 0-3-1-3-3z'/>"
           "<path fill='%23121214' d='M48 14h14v9H37zM66 14h16l9 9H66z'/><circle cx='29' cy='42' r='7' fill='%23121214'/><circle cx='89' cy='42' r='7' fill='%23121214'/></svg>")
CAR_URL = f'url("data:image/svg+xml;utf8,{CAR_SVG}")'

_B = json.load(open(os.path.join(HERE, "out", "beats.json")))
WORDS = {}
for _w in _B.get("words", []):
    WORDS.setdefault(_w["line"], []).append(_w)


def wd(lid, token, nth=0, off=0.0):
    """Reel time of the nth word in line lid containing token."""
    hits = [w["t"] for w in WORDS.get(lid, []) if token in w["w"]]
    return round(hits[nth] + off, 2)


# --- the broadcast graphic (3688x2136 screenshot); cell boxes measured on a 1999-wide copy, scaled by K
GK = 3688 / 1999
GW, GH = 3688, 2136
COL = {"balls": (290, 395), "gs": (415, 535), "force": (545, 705), "cor": (735, 865), "name": (50, 260)}
ROW = {"h": (785, 832), "j": (835, 882), "c": (885, 937), "head": (728, 782)}
TABLE = (40, 645, 885, 945)
SERIES = (125, 697, 480, 724)


def cell(c, r):
    return (COL[c][0], ROW[r][0], COL[c][1], ROW[r][1])


def focus_tf(rect, cy=820, tw=1000, smax=1.0):
    x0, y0, x1, y1 = [v * GK for v in rect]
    s = min(smax, tw / (x1 - x0))
    return round(540 - s * (x0 + x1) / 2, 1), round(cy - s * (y0 + y1) / 2, 1), round(s, 4)


def gfx(start, dur, steps, tag="ON THE BROADCAST"):
    """The real Workload Watch frame: camera moves between views, rings pop on the numbers as they're said.
    steps = [(t, view_rect or None, [ring_rect, ...]), ...]; view None keeps the previous framing."""
    i = nid("gx")
    events.append((start, "whoosh"))
    rings = ""
    ring_anims = []
    for k, (t, _, rs) in enumerate(steps):
        for m, r in enumerate(rs):
            rid = f"{i}r{k}_{m}"
            x0, y0, x1, y1 = [v * GK for v in r]
            pad = 14
            rings += (f'<div class="gring" id="{rid}" style="left:{x0 - pad:.0f}px;top:{y0 - pad:.0f}px;'
                      f'width:{x1 - x0 + 2 * pad:.0f}px;height:{y1 - y0 + 2 * pad:.0f}px"></div>')
            ring_anims.append((round(t + 0.15 * m, 2), rid))
    add(f'<div id="{i}" class="gfx clip" data-start="{start}" data-duration="{dur}"><img class="gback" src="media/graphic.jpg">'
        f'<div class="gimg" id="{i}g" style="width:{GW}px;height:{GH}px"><img src="media/graphic.jpg">{rings}</div>'
        f'<div class="gtag">{html.escape(tag)}</div></div>')
    asset("graphic")
    x, y, s = focus_tf((0, 0, 1999, 1158), cy=760, tw=1080)
    anim(f'tl.set("#{i}g",{{x:{x},y:{y},scale:{s}}},{start})')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.25}},{start})')
    for t, view, _ in steps:
        if view:
            x, y, s = focus_tf(view)
            anim(f'tl.to("#{i}g",{{x:{x},y:{y},scale:{s},duration:0.7,ease:"power3.inOut"}},{t})')
    for t, rid in ring_anims:
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{rid}",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2)"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def foot_zoom(start, dur, zoom_at, arrow_at):
    """Jamieson's run-up -> slow-mo landing -> hold; push in on the planted front foot, ring it, arrow shoots up."""
    i = nid("fz")
    events.append((start, "whoosh"))
    rel, _ = asset("jam_foot")
    v = f'<video class="clip" src="{rel}" muted playsinline data-start="{start}" data-duration="{dur}" data-media-start="0"></video>'
    add(f'<div id="{i}" class="fzoom clip" data-start="{start}" data-duration="{dur}">'
        f'{v.replace('class="clip"', 'class="clip fback"')}<div class="fzin" id="{i}z">{v}</div>'
        f'<div class="fring" id="{i}r"></div><div class="ftag" id="{i}t">FRONT FOOT</div>'
        f'<div class="farrow" id="{i}a"><div class="fshaft"></div><div class="fhead"></div></div>'
        f'<div class="fatxt" id="{i}x">GROUND PUSHES BACK</div></div>')
    # foot sits at (375, 1725) in the 1080x1920 frame; bring it to (540, 1180) at 2.2x
    s = 2.2
    anim(f'tl.to("#{i}z",{{x:{540 - s * 375},y:{1180 - s * 1725},scale:{s},duration:0.9,ease:"power3.inOut"}},{zoom_at})')
    events.append((round(zoom_at + 0.6, 2), "impact"))
    anim(f'tl.fromTo("#{i}r",{{scale:2,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"}},{round(zoom_at + 0.7, 2)})')
    anim(f'tl.fromTo("#{i}t",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.4}},{round(zoom_at + 0.8, 2)})')
    events.append((arrow_at, "boom"))
    anim(f'tl.fromTo("#{i}a",{{scaleY:0}},{{scaleY:1,duration:0.45,ease:"expo.out"}},{arrow_at})')
    anim(f'tl.fromTo("#{i}x",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.4}},{round(arrow_at + 0.2, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def car(start, dur, y, w=520, label=None, sub=None):
    i = nid("car")
    events.append((start, "whoosh"))
    lb = f'<div class="carlab anton">{html.escape(label)}</div>' if label else ""
    sb = f'<div class="carsub">{html.escape(sub)}</div>' if sub else ""
    add(f'<div id="{i}" class="carbig clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="caricon" id="{i}c" style="width:{w}px;height:{round(w * 50 / 120)}px"></div>{lb}{sb}</div>')
    anim(f'tl.fromTo("#{i}c",{{x:-900}},{{x:0,duration:0.7,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i} .carlab, #{i} .carsub",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,stagger:0.12}},{round(start + 0.4, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def stack(n, start, dur, y, cols=6, size=150, fill=0.9):
    i = nid("stk")
    cells = "".join(f'<div class="scar"></div>' for _ in range(n))
    add(f'<div id="{i}" class="stack clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;'
        f'grid-template-columns:repeat({cols},{size}px)">{cells}</div>')
    anim(f'tl.fromTo("#{i} .scar",{{y:-1400,opacity:0}},{{y:0,opacity:1,duration:0.45,ease:"bounce.out",stagger:{round(fill / n, 3)}}},{start})')
    events.append((round(start + 0.4, 2), "roll"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def park(n, start, dur, y, cols=15, size=62, fill=1.4):
    i = nid("pk")
    cells = "".join('<div class="pcar"></div>' for _ in range(n))
    add(f'<div id="{i}" class="park clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;grid-template-columns:repeat({cols},{size}px)">{cells}</div>')
    anim(f'tl.fromTo("#{i} .pcar",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.15,stagger:{round(fill / n, 4)}}},{round(start + 0.1, 2)})')
    for k in range(8):
        events.append((round(start + 0.1 + k * fill / 8, 2), "tick"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def calc(start, dur, rows, y=480, size=150):
    i = nid("cl")
    body = "".join(f'<div class="cline anton" id="{i}l{k}" style="color:{c};font-size:{size}px">{html.escape(tx)}</div>' for k, (tx, c, _) in enumerate(rows))
    add(f'<div id="{i}" class="calc clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{body}</div>')
    for k, (_, _, t) in enumerate(rows):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}l{k}",{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.4,ease:"expo.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def vs_vote(start, dur, left, right, ln, rn):
    i = nid("vt")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="vote clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="vl" id="{i}l">{media_html(left, start, dur, "")}<div class="vname anton">{ln}</div></div>'
        f'<div class="vr" id="{i}r">{media_html(right, start, dur, "")}<div class="vname anton">{rn}</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div><div class="vq" id="{i}q">💬 Who\'s the bigger beast?</div></div>')
    anim(f'tl.fromTo("#{i}l",{{x:-600}},{{x:0,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}r",{{x:600}},{{x:0,duration:0.5,ease:"expo.out"}},{round(start + 0.12, 2)})')
    events.append((round(start + 0.45, 2), "impact"))
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.45,ease:"back.out(2.5)"}},{round(start + 0.4, 2)})')
    anim(f'tl.fromTo("#{i}q",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"expo.out"}},{round(start + 0.8, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def build_scenes():
    GOLD, BLUE = "rgba(254,190,40,.45)", "rgba(40,110,255,.45)"
    NB = lambda lid: until_next(lid)  # noqa: E731
    TBL = TABLE

    # HOOK (0:00): Jamieson running in, 230 Corollas stack up
    s, d = at("hook"), NB("hook")
    fb("jam_run", 0.0, d + s)
    words(["230", "COROLLAS"], 0.0, round(d + s, 2), 300, size=210, colors=[Y, "#fff"], align="band", z=45, sfx_kind="impact")
    stack(30, wd("hook", "230", off=-0.1), round(s + d - wd("hook", "230", off=-0.1), 2), 1120, cols=6, size=150, fill=1.4)

    # PROOF: "Perth Test ke broadcast pe" -> captains photo; "screen pe aaya" -> the real frame; rings on 175 / 230
    s = at("proof")
    t_scr = wd("proof", "स्टैर्ट", off=-0.2)
    fb("perth", s, round(t_scr - s, 2), pos="50% 40%")
    headline(["PERTH TEST", "AUS v NZ · DAY 1"], s, round(t_scr - s, 2), colors=["#fff", Y], size=110, y=300)
    gfx(t_scr, round(at("why") - t_scr, 2), [
        (wd("proof", "वर्क्लोर्ड", off=-0.1), TBL, [(48, 655, 660, 724)]),
        (wd("proof", "हैंरी", off=0.1), None, [cell("cor", "h")]),
        (wd("proof", "230", off=-0.1), None, [cell("cor", "j")]),
    ])

    # WHY COROLLAS?
    s, d = at("why"), NB("why")
    glow(s, d, GOLD)
    words(["WHY", "COROLLAS?"], s, d, 360, size=200, colors=["#fff", Y], align="band", z=45)
    car(round(s + 0.4, 2), round(d - 0.4, 2), 900, w=640)

    # FRONT FOOT: run-up -> landing (slow) on "patakta hai" -> zoom + ring -> arrow on "wapas dhakka"
    s, d = at("foot"), NB("foot")
    foot_zoom(s, d, zoom_at=wd("foot", "पटकता", off=-0.3), arrow_at=round(at("foot") + d * 0.7, 2))

    # RESEARCH: 4-9x body weight, over the held landing frame
    s, d = at("research"), NB("research")
    fb("jam_foot_still", s, d, blur=True)
    big_number("4–9×", "BODY WEIGHT", wd("research", "धक्का", off=-0.2), round(s + d - wd("research", "धक्का", off=-0.2), 2), y=560, size=330, color=Y)
    label("RESEARCH ON FAST BOWLERS", round(s + 0.1, 2), round(d - 0.1, 2), 330, color=INK, bg=Y, size=36, band=True)

    # G-FORCE: back to the screen. "G-force" -> column; Henry 4.42 ring; "front foot explosive" -> Jamieson clip; 5.06 ring
    s = at("gforce")
    t_jam = wd("gforce", "front", off=-0.1)
    t_506 = wd("gforce", "5", off=-0.35)
    gfx(s, round(t_jam - s, 2), [
        (round(s + 0.05, 2), (40, 645, 540, 945), [cell("gs", "head")]),
        (wd("gforce", "4", off=-0.1), None, [cell("gs", "h")]),
    ])
    fb("jam_nets_bowl", t_jam, round(t_506 - t_jam, 2))
    headline(["MORE EXPLOSIVE", "FRONT FOOT"], t_jam, round(t_506 - t_jam, 2), colors=["#fff", Y], size=100, y=300)
    gfx(t_506, round(at("perball") - t_506, 2), [
        (round(t_506, 2), (40, 645, 540, 945), [cell("gs", "h")]),
        (round(t_506 + 0.3, 2), None, [cell("gs", "j")]),
    ])

    # PER BALL: G x body weight -> force column rings -> "har ek ball pe" stumps slow-mo
    s = at("perball")
    t_h = wd("perball", "Henry", off=-0.1)
    t_every = wd("perball", "हर", nth=1, off=-0.1)
    glow(s, round(t_h - s, 2), BLUE)
    calc(s, round(t_h - s, 2), [("G-FORCE", "#fff", round(s + 0.1, 2)), ("× BODY WEIGHT", Y, wd("perball", "weight", off=-0.2))], y=640, size=140)
    gfx(t_h, round(t_every - t_h, 2), [
        (round(t_h, 2), (40, 645, 710, 945), [cell("force", "head")]),
        (wd("perball", "376", off=-0.1), None, [cell("force", "h")]),
        (wd("perball", "455", off=-0.1), None, [cell("force", "j")]),
    ])
    fb("hen_stumps", t_every, round(at("follow") - t_every, 2))
    giant("EVERY. SINGLE.", round(t_every, 2), round(at("follow") - t_every, 2), 640, size=150, color="#fff", z=47)
    giant("BALL.", round(t_every + 0.3, 2), round(at("follow") - t_every - 0.3, 2), 800, size=200, color=Y, z=47)

    # FOLLOW (before the big reveal)
    s, d = at("follow"), NB("follow")
    glow(s, d, GOLD)
    headline(["THE REAL MATHS", "IS STILL TO COME"], s, d, size=100, y=330)
    follow_tap(round(s + 0.3, 2), round(d - 0.3, 2), y=760)

    # BALLS: "India aur Australia series" -> series line ring; 607 / 658 rings
    s = at("balls")
    gfx(s, round(at("total") - s, 2), [
        (round(s + 0.05, 2), TBL, [SERIES]),
        (wd("balls", "607", off=-0.4), (40, 645, 400, 945), [cell("balls", "h")]),
        (wd("balls", "658", off=-0.1), None, [cell("balls", "j")]),
    ])

    # TOTAL: 658 x 455 kg = ~3 lakh kg
    s, d = at("total"), NB("total")
    glow(s, d, BLUE)
    headline(["JAMIESON'S", "TOTAL LOAD"], s, d, size=110, y=300)
    calc(s, d, [("658 BALLS", "#fff", round(s + 0.1, 2)), ("× 455 KG", "#fff", span("total", 0.3)),
                ("= 2,99,390 KG", Y, span("total", 0.55)), ("≈ 3 LAKH KG", Y, span("total", 0.75))], y=560)

    # ONE COROLLA = 1,300 KG
    s, d = at("corolla"), NB("corolla")
    glow(s, d, GOLD)
    headline(["TOO BIG TO PICTURE?", "DIVIDE BY A COROLLA"], s, d, size=90, y=300)
    car(span("corolla", 0.3), round(d - (span("corolla", 0.3) - s), 2), 620, w=760, label="1 COROLLA ≈ 1,300 KG", sub="total load ÷ 1,300 kg")

    # RESULT: back to the screen, rings on 175 / 230
    s = at("result")
    gfx(s, round(at("maza") - s, 2), [
        (round(s + 0.05, 2), (40, 645, 885, 945), [cell("cor", "h")]),
        (wd("result", "230", off=-0.1), None, [cell("cor", "j")]),
    ])

    # MAZA: +51 balls -> +55 Corollas (the shareable number)
    s, d = at("maza"), NB("maza")
    glow(s, d, GOLD)
    label("JAMIESON vs HENRY", round(s + 0.1, 2), round(d - 0.1, 2), 330, color=INK, bg=Y, size=40, band=True)
    calc(s, d, [("+51 BALLS", "#fff", wd("maza", "इंकावन", off=-0.1)), ("= +55", Y, wd("maza", "लेकिन", off=0.1)),
                ("COROLLAS", Y, wd("maza", "लेकिन", off=0.4))], y=520, size=190)

    # PARK: 405 ring on the screen, then the car park fills
    s = at("park")
    t_pk = wd("park", "एक", off=-0.3)
    gfx(s, round(t_pk - s, 2), [(round(s + 0.05, 2), (40, 645, 885, 945), [cell("cor", "c")])])
    glow(t_pk, round(at("injury") - t_pk, 2), GOLD)
    headline(["405 COROLLAS", "ONE FULL CAR PARK"], t_pk, round(at("injury") - t_pk, 2), colors=[Y, "#fff"], size=100, y=260)
    park(405, t_pk, round(at("injury") - t_pk, 2), 560, cols=15, size=62, fill=1.2)

    # INJURY: why teams count every ball
    s, d = at("injury"), NB("injury")
    fb("jam_nets_bowl", s, round(d * 0.5, 2))
    fb("jam_nets_run", round(s + d * 0.5, 2), round(d * 0.5, 2))
    headline(["2023:", "BACK STRESS FRACTURE"], s, round(d * 0.55, 2), colors=["#fff", RED], size=100, y=300)
    headline(["SO TEAMS NOW", "COUNT EVERY BALL"], round(s + d * 0.55, 2), round(d * 0.45, 2), colors=["#fff", Y], size=100, y=300)

    # ASK + OUTRO
    s = at("ask")
    vs_vote(s, round(at("outro") - s, 2), "jam_face_c", "henry_face", "JAMIESON", "HENRY")
    s = at("outro")
    d = round(TOTAL - s, 2)
    glow(s, d, GOLD)
    headline(["LEARNT SOMETHING?", "FOLLOW."], s, round(d - END_HOLD + 0.3, 2), size=110, y=380)
    follow_tap(round(s + 0.2, 2), round(d - END_HOLD + 0.1, 2), y=780)
    end_card(round(TOTAL - END_HOLD + 0.2, 2), round(END_HOLD - 0.2, 2))

    for lid, _ in LINES:
        if lid != "ask":
            captions(lid)


build_scenes()
