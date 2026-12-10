# ----------------------------------------------------------------------------- Workload Watch scenes (spliced into reel.py by patch_reel.py)

CAR_SVG = ("<svg viewBox='0 0 120 50' xmlns='http://www.w3.org/2000/svg'><path fill='%23FEDE5C' d='M8 34c0-6 3-9 9-10l14-3 13-10c3-2 6-3 10-3h22c4 0 7 1 10 4l11 10 12 2c5 1 7 4 7 8v6c0 2-1 3-3 3h-9a11 11 0 0 0-21 0H40a11 11 0 0 0-21 0h-8c-2 0-3-1-3-3z'/>"
           "<path fill='%23121214' d='M48 14h14v9H37zM66 14h16l9 9H66z'/><circle cx='29' cy='42' r='7' fill='%23121214'/><circle cx='89' cy='42' r='7' fill='%23121214'/></svg>")
CAR_URL = f'url("data:image/svg+xml;utf8,{CAR_SVG}")'


def car(start, dur, y, w=520, label=None, sub=None):
    """One big Corolla icon with its weight."""
    i = nid("car")
    events.append((start, "whoosh"))
    lb = f'<div class="carlab anton">{html.escape(label)}</div>' if label else ""
    sb = f'<div class="carsub">{html.escape(sub)}</div>' if sub else ""
    add(f'<div id="{i}" class="carbig clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="caricon" id="{i}c" style="width:{w}px;height:{round(w * 50 / 120)}px"></div>{lb}{sb}</div>')
    anim(f'tl.fromTo("#{i}c",{{x:-900}},{{x:0,duration:0.8,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i} .carlab, #{i} .carsub",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.5,stagger:0.15}},{round(start + 0.5, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def stack(n, start, dur, y, cols=6, size=150, fill=0.9):
    """Corollas stacking up into a tower (hook)."""
    i = nid("stk")
    cells = "".join(f'<div class="scar" id="{i}c{k}"></div>' for k in range(n))
    add(f'<div id="{i}" class="stack clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;'
        f'grid-template-columns:repeat({cols},{size}px)">{cells}</div>')
    anim(f'tl.fromTo("#{i} .scar",{{y:-1400,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"bounce.out",stagger:{round(fill / n, 3)}}},{start})')
    events.append((round(start + 0.4, 2), "roll"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def park(n, start, dur, y, cols=15, size=62, fill=2.2):
    """Car park filling up with n Corollas, a counter running alongside."""
    i = nid("pk")
    cells = "".join(f'<div class="pcar"></div>' for _ in range(n))
    add(f'<div id="{i}" class="park clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;grid-template-columns:repeat({cols},{size}px)">{cells}</div>')
    anim(f'tl.fromTo("#{i} .pcar",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.18,stagger:{round(fill / n, 4)}}},{round(start + 0.2, 2)})')
    for k in range(10):
        events.append((round(start + 0.2 + k * fill / 10, 2), "tick"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def race(start, dur, rows, y=620):
    """Corolla bars: each row a strip of car icons growing to its value (1 icon = 10 Corollas)."""
    i = nid("rc")
    body = ""
    for k, (nm, v, color) in enumerate(rows):
        icons = "".join('<span class="rcar"></span>' for _ in range(round(v / 10)))
        body += (f'<div class="rrow"><div class="rname anton">{nm}</div><div class="ricons" id="{i}r{k}">{icons}</div>'
                 f'<div class="rval anton" id="{i}v{k}" style="color:{color}">{v}</div></div>')
    add(f'<div id="{i}" class="race clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{body}'
        f'<div class="rkey">1 icon = 10 Corollas</div></div>')
    for k in range(len(rows)):
        t = round(start + 0.2 + 0.5 * k, 2)
        events.append((t, "roll"))
        anim(f'tl.fromTo("#{i}r{k} .rcar",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.15,stagger:0.04}},{t})')
        anim(f'tl.fromTo("#{i}v{k}",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.4,ease:"expo.out"}},{round(t + 0.8, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def calc(start, dur, rows, y=480):
    """Stacked maths lines revealed one by one: rows = [(text, color, t), ...]."""
    i = nid("cl")
    body = "".join(f'<div class="cline anton" id="{i}l{k}" style="color:{c}">{html.escape(tx)}</div>' for k, (tx, c, _) in enumerate(rows))
    add(f'<div id="{i}" class="calc clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{body}</div>')
    for k, (_, _, t) in enumerate(rows):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}l{k}",{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def push_arrow(start, dur, y=760):
    """Front foot lands, the ground pushes back: arrow shoots up from the ground line."""
    i = nid("pa")
    add(f'<div id="{i}" class="parrow clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="pground"></div><div class="pshaft" id="{i}s"></div><div class="phead" id="{i}h"></div>'
        f'<div class="ptxt" id="{i}t">GROUND PUSHES BACK</div></div>')
    events.append((round(start + 0.3, 2), "impact"))
    anim(f'tl.fromTo("#{i}s",{{scaleY:0}},{{scaleY:1,duration:0.5,ease:"expo.out"}},{round(start + 0.3, 2)})')
    anim(f'tl.fromTo("#{i}h",{{y:420,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{round(start + 0.3, 2)})')
    anim(f'tl.fromTo("#{i}t",{{opacity:0}},{{opacity:1,duration:0.4}},{round(start + 0.7, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def duel(start, dur, left, right, y=470):
    """Two photo cards with a counting stat under each: left/right = (slot, name, value, suffix, decimals, t)."""
    for k, (slot, name, val, suf, dec, t) in enumerate((left, right)):
        x = BAND_X if k == 0 else W - BAND_X - 440
        photo(slot, round(start + 0.15 * k, 2), round(dur - 0.15 * k, 2), name, x, y, 440, 560, tag=name, tilt=-3 if k == 0 else 3)
        stat_card(val, "", t, round(start + dur - t, 2), y + 600, prefix="", suffix=suf, decimals=dec, width=440, size=130)
        # stat_card centres on left:50%; shift it under its photo
        anim(f'tl.set("#{els[-1].split(chr(34))[1]}",{{x:{(x + 220) - W // 2}}},{start})')


def vs_vote(start, dur, left, right, ln, rn):
    i = nid("vt")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="vote clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="vl" id="{i}l">{media_html(left, start, dur, "")}<div class="vname anton">{ln}</div></div>'
        f'<div class="vr" id="{i}r">{media_html(right, start, dur, "")}<div class="vname anton">{rn}</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div><div class="vq" id="{i}q">💬 Who\'s the bigger beast?</div></div>')
    anim(f'tl.fromTo("#{i}l",{{x:-600}},{{x:0,duration:0.6,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}r",{{x:600}},{{x:0,duration:0.6,ease:"expo.out"}},{round(start + 0.15, 2)})')
    events.append((round(start + 0.55, 2), "impact"))
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{round(start + 0.5, 2)})')
    anim(f'tl.fromTo("#{i}q",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{round(start + 1.0, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def build_scenes():
    GOLD, RED_G, BLUE, GREEN = "rgba(254,190,40,.45)", "rgba(230,50,60,.5)", "rgba(40,110,255,.45)", "rgba(60,200,120,.35)"
    NB = lambda lid: until_next(lid)  # noqa: E731

    # HOOK: Jamieson running in, 230 Corollas stack up
    s, d = at("hook"), NB("hook")
    fb("jam_run", 0.0, d + s)
    words(["230", "COROLLAS"], 0.05, round(d + s - 0.05, 2), 300, size=210, colors=[Y, "#fff"], align="band", z=45, sfx_kind="impact")
    stack(30, round(span("hook", 0.35), 2), round(s + d - span("hook", 0.35), 2), 1150, cols=6, size=150, fill=1.6)

    # PROOF: Perth Test, the actual broadcast graphic
    s = at("proof")
    t2 = span("proof", 0.42)
    fb("perth", s, round(t2 - s, 2), pos="50% 40%")
    headline(["PERTH TEST", "AUS v NZ · DAY 1"], s, round(t2 - s, 2), colors=["#fff", Y], size=110, y=300)
    glow(t2, round(NB("proof") - (t2 - s), 2), GREEN)
    photo("graphic", t2, round(at("why") - t2, 2), "", 40, 560, 1000, 580, tag="ON THE BROADCAST", tilt=-1.5)
    label("WORKLOAD WATCH", t2, round(at("why") - t2, 2), 1230, color=INK, bg=Y, size=40, band=True, z=50)

    # WHY COROLLAS?
    s, d = at("why"), NB("why")
    glow(s, d, GOLD)
    words(["WHY", "COROLLAS?"], s, d, 360, size=200, colors=["#fff", Y], align="band", z=45)
    car(round(s + 0.5, 2), round(d - 0.5, 2), 900, w=640)

    # FRONT FOOT -> ground pushes back
    s, d = at("foot"), NB("foot")
    fb("hen_release", s, round(d * 0.45, 2))
    fb("jam_nets_bowl", round(s + d * 0.45, 2), round(d * 0.55, 2))
    headline(["FRONT FOOT", "LANDS…"], s, d, colors=["#fff", Y], size=120, y=300)
    push_arrow(span("foot", 0.55), round(at("research") - span("foot", 0.55), 2), y=640)

    # RESEARCH: 4-9x body weight
    s, d = at("research"), NB("research")
    glow(s, d, BLUE)
    big_number("4–9×", "BODY WEIGHT", s, d, y=560, size=330, color=Y)
    label("PUBLISHED BIOMECHANICS STUDIES", round(s + 0.8, 2), round(d - 0.8, 2), 1060, color="#fff", bg="rgba(255,255,255,.12)", size=30)

    # G-FORCE: Henry 4.42 vs Jamieson 5.06
    s, d = at("gforce"), NB("gforce")
    glow(s, d, GOLD)
    headline(["G-FORCE", "PER BALL"], s, d, size=110, y=260)
    duel(s, d, ("henry_face", "HENRY", 4.42, " G", 2, span("gforce", 0.3)), ("jam_face_c", "JAMIESON", 5.06, " G", 2, span("gforce", 0.75)), y=500)

    # PER BALL: 376 kg vs 455 kg
    s, d = at("perball"), NB("perball")
    fb("hen_stumps", s, d, blur=True)
    headline(["FORCE ON THE BODY,", "EVERY BALL"], s, d, size=96, y=280)
    stat_card(376, "HENRY", span("perball", 0.3), round(at("follow") - span("perball", 0.3), 2), 560, suffix=" KG", width=780, size=200)
    stat_card(455, "JAMIESON", span("perball", 0.55), round(at("follow") - span("perball", 0.55), 2), 900, suffix=" KG", width=780, size=200)
    giant("EVERY. SINGLE. BALL.", span("perball", 0.84), round(at("follow") - span("perball", 0.84), 2), 1280, size=96, color=Y, z=47)

    # FOLLOW (before the big reveal)
    s, d = at("follow"), NB("follow")
    glow(s, d, GOLD)
    headline(["THE REAL MATHS", "IS STILL TO COME"], s, d, size=100, y=330)
    follow_tap(round(s + 0.4, 2), round(d - 0.4, 2), y=760)

    # BALLS: 607 vs 658
    s, d = at("balls"), NB("balls")
    fb("hen_bowl_wide", s, round(d * 0.5, 2), front=True)
    fb("jam_run", round(s + d * 0.5, 2), round(d * 0.5, 2))
    headline(["BALLS BOWLED", "INDIA + AUSTRALIA SERIES"], s, d, size=80, y=300)
    odo("607", span("balls", 0.35), round(d - span("balls", 0.35) + s, 2), 620, size=260, label="HENRY", color="#fff", band=False)
    odo("658", span("balls", 0.7), round(d - span("balls", 0.7) + s, 2), 980, size=260, label="JAMIESON", color=Y, band=False)

    # TOTAL: 658 x 455 kg = ~3 lakh kg
    s, d = at("total"), NB("total")
    glow(s, d, BLUE)
    headline(["JAMIESON'S", "TOTAL LOAD"], s, d, size=110, y=300)
    calc(s, d, [("658 BALLS", "#fff", round(s + 0.2, 2)), ("× 455 KG", "#fff", span("total", 0.35)),
                ("= 2,99,390 KG", Y, span("total", 0.6)), ("≈ 3 LAKH KG", Y, span("total", 0.8))], y=560)

    # ONE COROLLA = 1,300 KG
    s, d = at("corolla"), NB("corolla")
    glow(s, d, GOLD)
    headline(["TOO BIG TO PICTURE?", "DIVIDE BY A COROLLA"], s, d, size=90, y=300)
    car(span("corolla", 0.3), round(d - (span("corolla", 0.3) - s), 2), 620, w=760, label="1 COROLLA ≈ 1,300 KG", sub="total load ÷ 1,300 kg")

    # RESULT: 175 vs 230
    s = at("result")
    d = round(at("park") - s, 2)
    glow(s, d, GREEN)
    headline(["WORKLOAD", "IN COROLLAS"], s, round(at("maza") - s, 2), size=110, y=300)
    race(s, round(at("maza") - s, 2), [("HENRY", 175, "#fff"), ("JAMIESON", 230, Y)], y=640)
    # MAZA: +51 balls -> +55 Corollas (the shareable number)
    s2, d2 = at("maza"), NB("maza")
    calc(s2, d2, [("+51 BALLS", "#fff", round(s2 + 0.3, 2)), ("= +55", Y, span("maza", 0.62)), ("COROLLAS", Y, span("maza", 0.66))], y=520)
    label("JAMIESON vs HENRY", round(s2 + 0.3, 2), round(d2 - 0.3, 2), 330, color=INK, bg=Y, size=40, band=True)

    # PARK: 405 combined
    s, d = at("park"), NB("park")
    glow(s, d, GOLD)
    headline(["405 COROLLAS", "ONE FULL CAR PARK"], s, d, colors=[Y, "#fff"], size=110, y=260)
    park(405, s, d, 560, cols=15, size=62, fill=2.4)

    # INJURY: why teams count every ball
    s, d = at("injury"), NB("injury")
    fb("jam_nets_bowl", s, round(d * 0.5, 2))
    fb("jam_nets_run", round(s + d * 0.5, 2), round(d * 0.5, 2))
    headline(["2023:", "BACK STRESS FRACTURE"], s, round(d * 0.55, 2), colors=["#fff", RED], size=100, y=300)
    headline(["SO TEAMS NOW", "COUNT EVERY BALL"], round(s + d * 0.55, 2), round(d * 0.45, 2), colors=["#fff", Y], size=100, y=300)

    # ASK + OUTRO
    s = at("ask")
    d = round(at("outro") - s, 2)
    vs_vote(s, d, "jam_face_c", "henry_face", "JAMIESON", "HENRY")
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
