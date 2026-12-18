# ----------------------------------------------------------------------------- Gambhir roast scenes (spliced into reel.py by patch_reel.py)

def seg(sid):
    return SEG[sid]


def wt(sid, k, off=0.0):
    """Time of word k of VO segment sid (mapped onto the reel timeline)."""
    return round(WORDS[sid][k]["s"] + off, 2)


def cues(sid, rows, end=None):
    """English subtitles for a Hinglish VO piece: rows = [(word_index, TEXT), ...]; each holds until the next."""
    stop = end if end is not None else seg(sid)["end"]
    for k, (wi, txt) in enumerate(rows):
        s = wt(sid, wi, -0.05)
        e = wt(sid, rows[k + 1][0], -0.05) if k + 1 < len(rows) else stop
        i = nid("cap")
        add(f'<div id="{i}" class="subt clip" data-start="{s}" data-duration="{round(e - s, 2)}">{html.escape(txt)}</div>')
        anim(f'tl.fromTo("#{i}",{{scale:0.86,opacity:0}},{{scale:1,opacity:1,duration:0.18,ease:"back.out(2)"}},{s})')


def quote_caps(t0, rows, end, top=None):
    """Captions for original audio: what is actually said, in quote style. rows = [(offset, TEXT), ...]."""
    for k, (off, txt) in enumerate(rows):
        s = round(t0 + off, 2)
        e = round(t0 + rows[k + 1][0], 2) if k + 1 < len(rows) else end
        i = nid("qc")
        st = f' style="top:{top}px;background:rgba(10,10,12,.92);padding:22px 10px;border-radius:10px"' if top else ""
        add(f'<div id="{i}" class="subt quote clip" data-start="{s}" data-duration="{round(e - s, 2)}"{st}>{html.escape(txt)}</div>')
        anim(f'tl.fromTo("#{i}",{{y:24,opacity:0}},{{y:0,opacity:1,duration:0.22,ease:"expo.out"}},{s})')


def speaker(name, sub, start, dur):
    """Who is talking in an original clip: small yellow bar under the logo."""
    i = nid("sp")
    events.append((start, "pop"))
    add(f'<div id="{i}" class="spk clip" data-start="{start}" data-duration="{dur}"><span class="spdot"></span>'
        f'<b>{html.escape(name)}</b><span class="spsub">{html.escape(sub)}</span></div>')
    anim(f'tl.fromTo("#{i}",{{x:-500}},{{x:0,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def orig_badge(start, dur):
    i = nid("ob")
    add(f'<div id="{i}" class="obadge clip" data-start="{start}" data-duration="{dur}"><span class="rec"></span>ORIGINAL AUDIO</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')


def wide_clip(slot, start, dur, y=470, h=714):
    """Landscape clip: large in front of a blurred, darkened copy of itself."""
    i = nid("wc")
    events.append((start, "whoosh"))
    rel, _ = asset(slot)
    v = lambda cls: f'<video class="clip {cls}" src="{rel}" muted playsinline data-start="{start}" data-duration="{dur}" data-media-start="0"></video>'  # noqa: E731
    add(f'<div id="{i}" class="wclip clip" data-start="{start}" data-duration="{dur}">{v("wback")}'
        f'<div class="wfront" id="{i}f" style="top:{y}px;height:{h}px">{v("")}</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.25}},{start})')
    anim(f'tl.fromTo("#{i}f",{{scale:1.08}},{{scale:1,duration:{dur},ease:"none"}},{start})')


def clip_scene(sid, slot, name, sub, rows, wide=False, cap_top=None):
    s = seg(sid)
    a0, end = s["a0"], s["end"]
    d = round(end - a0 + 0.05, 2)
    if wide:
        wide_clip(slot, a0, d)
    else:
        fb(slot, a0, d)
    events.append((a0, "impact"))
    orig_badge(a0, d)
    speaker(name, sub, round(a0 + 0.1, 2), round(d - 0.1, 2))
    quote_caps(a0, rows, round(end, 2), top=cap_top)


def counter(start, dur, items, y=560):
    """1 NIGHT / 6 TAUNTS / 0 NAMES: three rows slam in one by one; the shareable number."""
    i = nid("ct")
    rows = "".join(f'<div class="crow" id="{i}r{k}"><span class="cnum anton">{n}</span><span class="clab anton">{l}</span></div>'
                   for k, (n, l, _) in enumerate(items))
    add(f'<div id="{i}" class="counter clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{rows}</div>')
    for k, (_, _, t) in enumerate(items):
        events.append((t, "impact"))
        anim(f'tl.fromTo("#{i}r{k}",{{x:-700,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"expo.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def guest_list(start, dur, names, y=430):
    """Names light up as the VO reads them (the guest list of the night)."""
    i = nid("gl")
    rows = "".join(f'<div class="gname anton" id="{i}n{k}">{html.escape(n)}</div>' for k, (n, _) in enumerate(names))
    add(f'<div id="{i}" class="guests clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="gtitle">IN THE HALL</div>{rows}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    for k, (_, t) in enumerate(names):
        events.append((t, "soft"))
        anim(f'tl.fromTo("#{i}n{k}",{{x:-80,opacity:0}},{{x:0,opacity:1,duration:0.35,ease:"expo.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def big_quote(lines, start, dur, credit, y=520, size=104):
    i = words(lines, start, dur, y, size=size, colors=["#fff"] * (len(lines) - 1) + [Y], align="band", z=46, stagger=0.25)
    label(credit, round(start + 0.6, 2), round(dur - 0.6, 2), y + len(lines) * int(size * 1.05) + 40, color=INK, bg=Y, size=30, band=True, z=47)
    return i


def vs_vote(start, dur, left, right, ln, rn):
    i = nid("vt")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="vote clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="vl" id="{i}l">{media_html(left, start, dur, "")}<div class="vname anton">{ln}</div></div>'
        f'<div class="vr" id="{i}r">{media_html(right, start, dur, "")}<div class="vname anton">{rn}</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div><div class="vq" id="{i}q">💬 Comment one name</div></div>')
    anim(f'tl.fromTo("#{i}l",{{x:-600}},{{x:0,duration:0.6,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}r",{{x:600}},{{x:0,duration:0.6,ease:"expo.out"}},{round(start + 0.15, 2)})')
    events.append((round(start + 0.55, 2), "impact"))
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(2.5)"}},{round(start + 0.5, 2)})')
    anim(f'tl.fromTo("#{i}q",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},{round(start + 1.0, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def build_scenes():
    GOLD, RED_G, BLUE = "rgba(254,190,40,.45)", "rgba(230,50,60,.5)", "rgba(40,110,255,.45)"
    nxt = lambda sid: SEG[ORDER[ORDER.index(sid) + 1]]["start"]  # noqa: E731

    # ---- V1: the event -> Gambhir -> 1 night / 6 taunts / 0 names -> guest list -> Harsha called
    t_g = wt("v1", 4)          # "became the roast session"
    t_c = wt("v1", 11)         # "One night"
    t_list = wt("v1", 21)      # "Event me the"
    t_h = wt("v1", 34)         # "When Harsha was called"
    fb("hall", 0.0, round(t_g, 2))
    headline(["CEAT CRICKET", "AWARDS 2026"], 0.0, round(t_g, 2), colors=["#fff", Y], size=110, y=300)
    fb("gambhir", t_g, round(t_c - t_g, 2))
    headline(["…became the", "GAMBHIR ROAST"], t_g, round(t_c - t_g, 2), colors=["#fff", RED], size=110, y=300)
    glow(t_c, round(t_list - t_c, 2), RED_G)
    counter(t_c, round(t_list - t_c, 2), [("1", "NIGHT", t_c), ("6", "TAUNTS", wt("v1", 13)), ("0", "NAMES TAKEN", wt("v1", 16))], y=520)
    glow(t_list, round(t_h - t_list, 2), GOLD)
    guest_list(t_list, round(t_h - t_list, 2), [("HARSHA BHOGLE", wt("v1", 24)), ("SUNIL GAVASKAR", wt("v1", 26)), ("ROHIT SHARMA", wt("v1", 28)),
                                                 ("YASHASVI JAISWAL", wt("v1", 30)), ("SHREYAS IYER", wt("v1", 32))], y=380)
    fb("bhogle", t_h, round(nxt("v1") - t_h + 0.15, 2), pos="50% 20%", front=True)
    headline(["HARSHA, CALLED", "TO COMMENTATE…"], t_h, round(nxt("v1") - t_h, 2), colors=["#fff", Y], size=96, y=300)
    cues("v1", [(0, "CEAT CRICKET AWARDS"), (4, "BECAME A ROAST SESSION"), (8, "OF GAUTAM GAMBHIR"), (11, "ONE NIGHT, 6 TAUNTS"),
                (16, "NOT ONE NAMED HIM"), (21, "IN THE HALL:"), (24, "HARSHA BHOGLE,"), (26, "SUNIL GAVASKAR,"), (28, "ROHIT SHARMA,"),
                (30, "JAISWAL AND SHREYAS IYER"), (34, "HARSHA WAS CALLED"), (38, "FOR COMMENTARY…"), (41, "HE REPLIED")])

    # ---- C1: Shreyas knows how to hold the bat (Harsha, off camera)
    clip_scene("c1", "c1", "HARSHA BHOGLE", "off camera", [(0.1, "“NO, NO, BUT SHREYAS KNOWS HOW TO HOLD THE BAT.”"),
                                                          (2.35, "“HE KNOWS HOW TO HOLD THE BAT.”"), (3.75, "“HE KNOWS HOW TO HOLD THE MIC.”")])

    # ---- V2: the hall laughs -> Rohit asked to host -> Harsha caught it
    s = seg("v2")["start"]
    t_r = wt("v2", 7)
    t_hc = wt("v2", 17)
    fb("hall", s, round(t_r - s, 2), blur=True)
    giant("HALL", round(s + 0.1, 2), round(t_r - s - 0.1, 2), 560, size=300, color="#fff")
    giant("IN SPLITS", round(s + 0.5, 2), round(t_r - s - 0.5, 2), 900, size=200, color=Y)
    wide_clip("rohit", t_r, round(t_hc - t_r, 2), y=560, h=770)
    headline(["ROHIT ASKED", "TO HOST"], t_r, round(t_hc - t_r, 2), colors=["#fff", Y], size=110, y=300)
    fb("bhogle", t_hc, round(nxt("v2") - t_hc + 0.15, 2), pos="50% 20%", front=True)
    headline(["HARSHA", "WASN'T DONE"], t_hc, round(nxt("v2") - t_hc, 2), colors=["#fff", Y], size=110, y=300)
    cues("v2", [(0, "AND THE WHOLE HALL"), (3, "BURST OUT LAUGHING"), (7, "THEN ROHIT WAS ASKED"), (12, "TO HOST THE SHOW"),
                (17, "HARSHA CAUGHT IT"), (21, "AND REPLIED")])

    # ---- C2: host like me
    clip_scene("c2", "c2", "HARSHA BHOGLE", "on Rohit hosting", [(0.05, "“I CAN'T BAT LIKE HIM,"), (1.0, "SO WHY SHOULD HE HOST LIKE ME?”")], wide=True, cap_top=814)

    # ---- V3: not done -> Goenka introduces Gavaskar
    s = seg("v3")["start"]
    t_go = wt("v3", 5)
    glow(s, round(t_go - s, 2), RED_G)
    giant("NOT DONE", round(s + 0.05, 2), round(t_go - s, 2), 640, size=230, color="#fff")
    giant("YET.", round(s + 0.35, 2), round(t_go - s - 0.3, 2), 900, size=230, color=RED)
    fb("gavaskar", t_go, round(nxt("v3") - t_go + 0.15, 2), pos="60% 30%")
    headline(["HARSH GOENKA", "INTRODUCES HIM AS…"], t_go, round(nxt("v3") - t_go, 2), colors=["#fff", Y], size=90, y=300)
    cues("v3", [(0, "AND IT DIDN'T STOP THERE"), (5, "HARSH GOENKA INTRODUCED"), (8, "GAVASKAR ON STAGE"), (15, "AS THE RESIDENT INDIAN")])

    # ---- C3: the resident Indian
    clip_scene("c3", "c3", "HARSH GOENKA", "introducing Gavaskar", [(0.1, "“AND SO THAT ALL OF YOU KNOW,"), (2.1, "HE'S ALSO KNOWN AS"),
                                                                    (3.95, "THE RESIDENT INDIAN.”")])

    # ---- V4: Gavaskar's sign-off
    s = seg("v4")["start"]
    fb("gavaskar", s, round(nxt("v4") - s + 0.15, 2), pos="60% 30%", front=True)
    headline(["GAVASKAR'S", "SIGN-OFF"], s, round(nxt("v4") - s, 2), colors=["#fff", Y], size=120, y=300)
    cues("v4", [(0, "THEN GAVASKAR"), (3, "CAME ON STAGE"), (8, "AND ENDED HIS SPEECH WITH")])

    # ---- C4: be happy, don't be serious
    clip_scene("c4", "c4", "SUNIL GAVASKAR", "closing his speech", [(0.05, "“BE HAPPY."), (2.15, "DON'T BE SERIOUS.”")])

    # ---- V5: biggest bomb -> follow -> Patil
    s = seg("v5")["start"]
    t_f = wt("v5", 11)
    t_p = wt("v5", 23)
    glow(s, round(t_f - s, 2), RED_G)
    words(["THE BIGGEST", "BOMB WAS", "STILL TO COME"], s, round(t_f - s, 2), 520, size=150, colors=["#fff", "#fff", RED], align="band", z=45)
    glow(t_f, round(t_p - t_f, 2), GOLD)
    headline(["TRUE CRICKET FAN?", "FOLLOW."], t_f, round(t_p - t_f, 2), size=100, y=380)
    follow_tap(round(t_f + 0.2, 2), round(t_p - t_f - 0.2, 2), y=760)
    wide_clip("patil", t_p, round(SEG["q5"]["start"] - t_p + 0.1, 2), y=330, h=1060)
    name_tag("SANDEEP PATIL", "Lifetime Achievement Award", round(t_p + 0.2, 2), round(SEG["q5"]["start"] - t_p, 2), y=1180)
    cues("v5", [(0, "THE MOST IMPORTANT,"), (4, "THE BIGGEST BOMB"), (7, "WAS STILL TO COME"), (11, "IF YOU'RE A TRUE CRICKET FAN"),
                (18, "FOLLOW THIS PAGE"), (23, "SANDEEP PATIL"), (26, "CAME FOR HIS LIFETIME"), (29, "ACHIEVEMENT AWARD"), (32, "AND SAID")])

    # ---- Q5: Patil's line (creator reads it; reported wording on screen)
    q = SEG["q5"]
    fb("patil", q["start"], round(q["end"] - q["start"] + 0.15, 2), blur=True)
    big_quote(["“THESE DAYS,", "EVEN DRAWING", "A SERIES IS", "CELEBRATED AS", "WINNING ONE!”"], q["start"], round(q["end"] - q["start"] + 0.1, 2),
              "SANDEEP PATIL · AS REPORTED", y=330, size=120)

    # ---- V6 + Q6: Memon and the replica bat
    s = seg("v6")["start"]
    m_end = SEG["q6"]["end"]
    fb("memon", s, round(m_end - s + 0.1, 2), pos="40% 40%", front=True)
    headline(["THE FINAL TOUCH:", "A REPLICA BAT"], s, round(SEG["q6"]["start"] - s, 2), colors=["#fff", Y], size=96, y=300)
    cues("v6", [(0, "AND AT THE END,"), (4, "AYAZ MEMON HANDED HARSHA"), (8, "A REPLICA BAT"), (15, "AND JOKED")])
    q = SEG["q6"]
    quote_caps(q["start"], [(0.0, "“DID SOMEONE SAY HARSHA"), (1.25, "HAS NEVER HELD A BAT IN HIS LIFE?”")], round(q["end"], 2))
    label("AYAZ MEMON · ON INSTAGRAM", round(q["start"] + 0.1, 2), round(q["end"] - q["start"], 2), 1180, color=INK, bg=Y, size=30, band=True, z=50)

    # ---- V7: vote + follow
    s = seg("v7")["start"]
    t_fl = round(wt("v7", 9) + 0.75, 2)
    vs_vote(s, round(t_fl - s, 2), "gambhir_face", "gavaskar", "GAMBHIR", "GAVASKAR")
    cues("v7", [(1, "SO TELL ME,"), (3, "WHO ARE YOU WITH?"), (7, "GAMBHIR OR GAVASKAR?")], end=t_fl)
    glow(t_fl, round(TOTAL - t_fl, 2), GOLD)
    headline(["MORE CLIPS", "LIKE THIS?"], t_fl, round(TOTAL - t_fl - END_HOLD + 0.4, 2), size=120, y=380)
    follow_tap(round(t_fl + 0.15, 2), round(TOTAL - t_fl - END_HOLD + 0.3, 2), y=800)
    end_card(round(TOTAL - END_HOLD + 0.2, 2), round(END_HOLD - 0.2, 2))


build_scenes()
