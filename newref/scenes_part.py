# ----------------------------------------------------------------------------- Kohli x Gambhir gag-order scenes (spliced into reel.py by patch_reel.py)
# Visuals follow the words: out/words.json holds each VO word's time on the reel timeline (whisper on the final VO).

_WORDS = json.load(open(os.path.join(HERE, "out", "words.json")))


def wd(lid, token, nth=0, off=0.0, frac=None):
    """Reel time of the nth word in line lid containing token (falls back to a fraction of the line)."""
    hits = [w["t"] for w in _WORDS if w["line"] == lid and token in w["w"]]
    if len(hits) > nth:
        return round(hits[nth] + off, 2)
    return span(lid, frac if frac is not None else 0.5)


def vs_vote(start, dur, left, right, ln, rn, q):
    i = nid("vt")
    events.append((start, "whoosh"))
    add(f'<div id="{i}" class="vote clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="vl" id="{i}l">{media_html(left, start, dur, "")}<div class="vname anton">{ln}</div></div>'
        f'<div class="vr" id="{i}r">{media_html(right, start, dur, "")}<div class="vname anton">{rn}</div></div>'
        f'<div class="vor anton" id="{i}o">OR</div><div class="vq" id="{i}q">{html.escape(q)}</div></div>')
    anim(f'tl.fromTo("#{i}l",{{x:-600}},{{x:0,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}r",{{x:600}},{{x:0,duration:0.5,ease:"expo.out"}},{round(start + 0.12, 2)})')
    events.append((round(start + 0.45, 2), "impact"))
    anim(f'tl.fromTo("#{i}o",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.45,ease:"back.out(2.5)"}},{round(start + 0.4, 2)})')
    anim(f'tl.fromTo("#{i}q",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"expo.out"}},{round(start + 0.8, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def trio(start, dur, slots, names, y=430, times=None):
    """Three portraits popping in a row (coach / captain / star)."""
    i = nid("tr")
    cells = "".join(f'<div class="tcell" id="{i}c{k}">{media_html(s, start, dur, "")}<div class="tname anton">{html.escape(n)}</div></div>'
                    for k, (s, n) in enumerate(zip(slots, names)))
    add(f'<div id="{i}" class="trio clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{cells}</div>')
    for k, t in enumerate(times or [start + 0.2 * k for k in range(len(slots))]):
        events.append((t, "pop"))
        anim(f'tl.fromTo("#{i}c{k}",{{y:160,opacity:0,scale:0.9}},{{y:0,opacity:1,scale:1,duration:0.5,ease:"expo.out"}},{round(t, 2)})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def typer(txt, start, dur, y, size=150, color=Y):
    """Typewriter quote, one letter at a time."""
    i = nid("ty")
    spans = "".join(f'<span id="{i}s{k}" style="opacity:0">{html.escape(ch)}</span>' for k, ch in enumerate(txt))
    add(f'<div id="{i}" class="typer anton clip" data-start="{start}" data-duration="{dur}" style="top:{y}px;font-size:{size}px;color:{color}">{spans}</div>')
    for k in range(len(txt)):
        t = round(start + 0.045 * k, 3)
        anim(f'tl.set("#{i}s{k}",{{opacity:1}},{t})')
        if k % 3 == 0:
            events.append((t, "tick"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{round(start + dur - 0.25, 2)})')


def build_scenes():
    GOLD, BLUE, REDG = "rgba(254,190,40,.45)", "rgba(40,110,255,.45)", "rgba(229,72,77,.45)"
    HB = 1110  # lower text band, clear of faces and above the captions

    # HOOK 0:00 — Gambhir at the NZ presser saying it; on "Virat" cut to Kohli, the quote lands on him
    t_v = wd("hook", "विरा", off=-0.15, frac=0.55)
    fb("p_captains", 0.0, t_v)
    label("GAMBHIR · POST-SERIES PRESSER, NZ", 0.15, round(t_v - 0.15, 2), HB - 70, color=INK, bg=Y, size=34, band=True)
    words(["NO NAME.", "JUST A HINT."], wd("hook", "इशा", off=-0.1, frac=0.4), round(t_v - wd("hook", "इशा", off=-0.1, frac=0.4), 2), HB, size=110, colors=["#fff", Y], align="band", z=45)
    fb("kohli_portrait", t_v, round(at("board") - t_v, 2), pos="50% 25%")
    words(["“SO-CALLED", "GREAT CAPTAIN”"], round(t_v + 0.1, 2), round(at("board") - t_v - 0.1, 2), HB, size=130, colors=["#fff", Y], align="band", z=45, sfx_kind="impact")

    # BOARD — "that same captain" -> the board folds hands -> "don't say anything in a press conference"
    s = at("board")
    t_b = wd("board", "बीसी", off=-0.1, frac=0.3)
    t_p = wd("board", "प्रेस", off=-0.1, frac=0.6)
    fb("kohli_walk", s, round(t_b - s, 2), pos="55% 30%")
    words(["SAME “SO-CALLED”", "CAPTAIN TODAY…"], s, round(t_b - s, 2), HB, size=100, colors=["#fff", Y], align="band", z=45)
    fb("ai_boardroom", t_b, round(t_p - t_b, 2), blur=True)
    giant("🙏", t_b, round(t_p - t_b, 2), 420, size=420, z=44)
    words(["THE BOARD", "IS PLEADING"], round(t_b + 0.1, 2), round(t_p - t_b - 0.1, 2), HB, size=120, colors=["#fff", Y], align="band", z=45)
    fb("ai_press_room", t_p, round(at("problem") - t_p, 2))
    label("REPORTED ASK TO KOHLI", round(t_p + 0.05, 2), round(at("problem") - t_p - 0.05, 2), HB - 70, color=INK, bg=Y, size=34, band=True)
    words(["NO PUBLIC COMMENT", "ON GAMBHIR"], round(t_p + 0.1, 2), round(at("problem") - t_p - 0.1, 2), HB, size=100, colors=["#fff", Y], align="band", z=45)
    stamp("NO COMMENT", round(t_p + 0.9, 2), round(at("problem") - t_p - 0.9, 2), 520, rot=-8, size=120)

    # PROBLEM — not an attack; the mic; the question; "I disagree"; two words > a whole presser
    s = at("problem")
    t_real = wd("problem", "प्र", nth=1, off=-0.1, frac=0.2)
    t_q = wd("problem", "सवाल", off=-0.1, frac=0.4)
    t_two = wd("problem", "दो", off=-0.15, frac=0.6)
    t_dis = wd("problem", "I", off=-0.1, frac=0.7)
    t_big = wd("problem", "ये", nth=1, off=-0.1, frac=0.84)
    fb("kohli_mic_aus", s, round(t_real - s, 2), pos="60% 40%")
    words(["NOT THE PROBLEM:", "KOHLI ATTACKING GG"], round(s + 0.05, 2), round(t_real - s - 0.05, 2), HB, size=96, colors=[RED, "#fff"], align="band", z=45)
    fb("ai_mic", t_real, round(t_q - t_real, 2))
    words(["THE REAL PROBLEM:", "KOHLI + A MIC"], round(t_real + 0.05, 2), round(t_q - t_real - 0.05, 2), HB, size=110, colors=["#fff", Y], align="band", z=45)
    fb("kohli_mic19", t_q, round(t_two - t_q, 2), pos="50% 35%")
    words(["THE QUESTION", "WILL COME"], round(t_q + 0.05, 2), round(t_two - t_q - 0.05, 2), HB, size=120, colors=["#fff", Y], align="band", z=45)
    glow(t_two, round(t_big - t_two, 2), REDG)
    big_number("2", "WORDS. THAT'S ALL.", t_two, round(t_dis - t_two, 2), y=470, size=600, color=Y)
    typer("“I DISAGREE”", t_dis, round(t_big - t_dis, 2), 640, size=150, color="#fff")
    label("EVEN JUST THIS…", round(t_dis, 2), round(t_big - t_dis, 2), 520, color=Y, size=44)
    fb("p_mic", t_big, round(at("history") - t_big, 2))
    words(["2 WORDS > GAMBHIR'S", "WHOLE PRESSER"], round(t_big + 0.05, 2), round(at("history") - t_big - 0.05, 2), HB, size=96, colors=[Y, "#fff"], align="band", z=45, sfx_kind="impact")

    # HISTORY — Dec 2021, Kohli contradicted Ganguly
    s = at("history")
    t_gang = wd("history", "सौरव", off=-0.25, frac=0.65)
    t_cut = wd("history", "काट", off=-0.1, frac=0.9)
    glow(s, round(t_gang - s, 2), BLUE)
    label("KOHLI'S HISTORY", round(s + 0.05, 2), round(t_gang - s - 0.05, 2), 360, color=INK, bg=Y, size=40, band=True)
    odo("2021", wd("history", "2021", off=-0.15, frac=0.15), round(t_gang - wd("history", "2021", off=-0.15, frac=0.15), 2), 470, size=330)
    words(["ONE PRESS CONFERENCE", "BEFORE THE SA TOUR"], wd("history", "प्रै", off=-0.1, frac=0.25), round(t_gang - wd("history", "प्रै", off=-0.1, frac=0.25), 2), HB, size=84, colors=["#fff", Y], align="band", z=45)
    fb("ganguly", t_gang, round(at("follow") - t_gang, 2), pos="50% 30%")
    name_tag("SOURAV GANGULY", "THEN BCCI PRESIDENT", round(t_gang + 0.1, 2), round(at("follow") - t_gang - 0.1, 2), y=HB)
    stamp("CONTRADICTED", t_cut, round(at("follow") - t_cut, 2), 470, rot=-7, size=110)

    # FOLLOW — "why did the board do this?" then the follow tap, right before the reveal
    s, d = at("follow"), until_next("follow")
    t_f = wd("follow", "ये", off=-0.1, frac=0.3)
    glow(s, d, GOLD)
    words(["WHY IS THE BOARD", "SO CAREFUL?"], s, round(t_f - s, 2), 520, size=120, colors=["#fff", Y], align="band", z=45)
    words(["THE ANSWER IS NEXT"], t_f, round(s + d - t_f, 2), 330, size=90, colors=[Y], align="band", z=45)
    follow_tap(round(t_f + 0.1, 2), round(s + d - t_f - 0.1, 2), y=700)

    # APOLOGY — when did the board ever say sorry? reports: this time it did; coach only warned
    s = at("apology")
    t_rep = wd("apology", "रिपू", off=-0.15, frac=0.35)
    t_line = wd("apology", "जिन", off=-0.3, frac=0.55)
    t_sorry = wd("apology", "BCCI", nth=1, off=-0.1, frac=0.7)
    t_warn = wd("apology", "गंबीर", nth=1, off=-0.1, frac=0.88)
    fb("ai_boardroom", s, round(t_rep - s, 2))
    words(["WHEN DID THE BOARD", "EVER SAY SORRY?"], round(s + 0.05, 2), round(t_rep - s - 0.05, 2), HB, size=100, colors=["#fff", Y], align="band", z=45)
    fb("p_nri", t_rep, round(t_line + 0.9 - t_rep, 2))
    label("REPORTS · 11 DEC 2026", round(t_rep + 0.05, 2), round(t_line + 0.85 - t_rep, 2), HB - 70, color=INK, bg=Y, size=34, band=True)
    words(["EVERYONE GAMBHIR", "TOOK A DIG AT…"], round(t_line, 2), round(0.9, 2), HB, size=100, colors=["#fff", Y], align="band", z=45)
    fb("ai_comm_box", round(t_line + 0.9, 2), round(t_warn - t_line - 0.9, 2))
    words(["…GOT A SORRY", "FROM THE BOARD"], round(t_line + 0.95, 2), round(t_warn - t_line - 0.95, 2), HB, size=110, colors=["#fff", Y], align="band", z=45)
    stamp("SORRY", round(t_sorry + 0.6, 2), round(t_warn - t_sorry - 0.6, 2), 460, color=Y, rot=-6, size=150)
    fb("p_silent", t_warn, round(at("why") - t_warn, 2))
    stamp("WARNING ONLY", round(t_warn + 0.4, 2), round(at("why") - t_warn - 0.4, 2), 360, rot=-7, size=110)

    # WHY — "Kyun?" -> the bigger goal -> 2027 World Cup
    s = at("why")
    t_goal = wd("why", "गोल", off=-0.5, frac=0.4)
    t_27 = wd("why", "T27", off=-0.1, frac=0.75)
    glow(s, round(t_goal - s, 2), REDG)
    giant("WHY?", s, round(t_goal - s, 2), 560, size=380, color=Y, z=44)
    fb("ai_trophy", t_goal, round(at("wc") - t_goal, 2))
    words(["A BIGGER GOAL", "THAN THIS FIGHT"], round(t_goal + 0.05, 2), round(t_27 - t_goal - 0.05, 2), HB, size=110, colors=["#fff", Y], align="band", z=45)
    odo("2027", t_27, round(at("wc") - t_27, 2), 330, size=330, label="WORLD CUP")

    # WC — ODIs only; 765 (shareable); final lost; contract to 2027; dressing room; handshake; cost a WC
    s = at("wc")
    t_test = wd("wc", "तेस्ट", off=-0.2, frac=0.06)
    t_765 = wd("wc", "2023", off=-0.1, frac=0.13)
    t_rec = wd("wc", "एक", off=-0.1, frac=0.2)
    t_ahm = wd("wc", "फिर", off=-0.1, frac=0.3)
    t_con = wd("wc", "गम्भीर", off=-0.1, frac=0.38)
    t_room = wd("wc", "ग्रेसिंग", off=-0.4, frac=0.48)
    t_coach = wd("wc", "कोच", off=-0.3, frac=0.55)
    t_star = wd("wc", "एस्तार", off=-0.5, frac=0.6)
    t_gill = wd("wc", "शुबमन", off=-0.4, frac=0.66)
    t_hand = wd("wc", "अगर", off=-0.1, frac=0.72)
    t_jun = wd("wc", "जुनियस", off=-0.3, frac=0.84)
    t_ten = wd("wc", "टेंशन", off=-0.4, frac=0.9)
    fb("kohli_kiss", s, round(t_test - s, 2), pos="50% 20%")
    words(["VIRAT TODAY:", "ODIs ONLY"], round(s + 0.05, 2), round(t_test - s - 0.05, 2), HB, size=120, colors=["#fff", Y], align="band", z=45)
    fb("kohli_walk", t_test, round(t_765 - t_test, 2), blur=True)
    checklist([("TESTS", False), ("T20Is", False), ("ODIs", True)], t_test, round(t_765 - t_test, 2), 520,
              [round(t_test + 0.1, 2), round(t_test + 0.5, 2), round(t_test + 0.9, 2)])
    fb("wc_arms", t_765, round(t_rec - t_765, 2), pos="50% 30%")
    odo("765", round(t_765 + 0.2, 2), round(t_ahm - t_765 - 0.2, 2), HB - 290, size=300, label="RUNS · 2023 WORLD CUP")
    fb("wc_roar", t_rec, round(t_ahm - t_rec, 2), pos="50% 30%")
    label("MOST EVER IN ONE WORLD CUP", round(t_rec + 0.05, 2), round(t_ahm - t_rec - 0.05, 2), HB + 160, color=INK, bg=Y, size=40, band=True)
    fb("ai_empty_stands", t_ahm, round(t_con - t_ahm, 2), extra_mono=True)
    words(["AND STILL", "LOST THE FINAL"], round(t_ahm + 0.05, 2), round(t_con - t_ahm - 0.05, 2), HB, size=120, colors=["#fff", RED], align="band", z=45)
    label("AHMEDABAD · 19 NOV 2023", round(t_ahm + 0.3, 2), round(t_con - t_ahm - 0.3, 2), HB - 70, color=INK, bg=Y, size=34, band=True)
    fb("p_young", t_con, round(t_room - t_con, 2))
    words(["GAMBHIR'S CONTRACT", "RUNS TO WC 2027"], round(t_con + 0.05, 2), round(t_room - t_con - 0.05, 2), HB, size=100, colors=["#fff", Y], align="band", z=45)
    glow(t_room, round(t_hand - t_room, 2), BLUE)
    words(["NOW PICTURE THE", "DRESSING ROOM"], t_room, round(t_coach - t_room, 2), 300, size=96, colors=["#fff", Y], align="band", z=45)
    trio(t_coach, round(t_hand - t_coach, 2), ["gambhir_still", "kohli_portrait", "gg_gill_nets"], ["COACH", "STAR", "CAPTAIN"],
         y=560, times=[t_coach, t_star, t_gill])
    fb("handshake", t_hand, round(t_jun - t_hand, 2))
    label("VIZAG PRACTICE · 10 DEC", round(t_hand + 0.05, 2), round(t_jun - t_hand - 0.05, 2), HB - 70, color=INK, bg=Y, size=34, band=True)
    words(["A COLD", "HANDSHAKE"], round(t_hand + 0.3, 2), round(t_jun - t_hand - 0.3, 2), HB, size=120, colors=["#fff", Y], align="band", z=45)
    fb("gg_gill_test", t_jun, round(t_ten - t_jun, 2), pos="50% 30%")
    words(["THE JUNIORS:", "WHOSE SIDE?"], round(t_jun + 0.05, 2), round(t_ten - t_jun - 0.05, 2), HB, size=120, colors=["#fff", Y], align="band", z=45)
    fb("ai_trophy", t_ten, round(at("end") - t_ten, 2), extra_mono=True)
    words(["THIS TENSION CAN", "COST A WORLD CUP"], round(t_ten + 0.05, 2), round(at("end") - t_ten - 0.05, 2), HB, size=100, colors=["#fff", RED], align="band", z=45, sfx_kind="impact")

    # END — the board's plan, then the vote (one-word question) + end card
    s = at("end")
    t_goal2 = wd("end", "गोल", off=-0.6, frac=0.7)
    fb("handshake", s, round(t_goal2 - s, 2), blur=True)
    words(["THE BOARD'S PLAN:", "STOP THE TENSION HERE"], round(s + 0.05, 2), round(t_goal2 - s - 0.05, 2), 600, size=96, colors=["#fff", Y], align="band", z=45)
    glow(t_goal2, round(T["end"][1] + 0.15 - t_goal2, 2), GOLD)
    odo("2027", t_goal2, round(T["end"][1] + 0.15 - t_goal2, 2), 520, size=300, label="EYES ON THE BIG GOAL")
    v0 = round(T["end"][1] + 0.15, 2)
    vs_vote(v0, round(TOTAL - 1.6 - v0, 2), "wc_arms", "gambhir_still", "KOHLI", "GAMBHIR", "💬 Who's right? Comment: KOHLI or GAMBHIR")
    end_card(round(TOTAL - 1.6, 2), 1.6)

    for lid, _ in LINES:
        captions(lid)


build_scenes()
