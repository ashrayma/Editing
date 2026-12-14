# ============================================================================ the film
# "Was Gautam Gambhir Right?" (16:9, ~25 min). Times below are CLEAN narration seconds (out/vo_clean.wav, read off
# out/tx_clean.txt); T() moves them onto the final track (CTAs, chapter breathers and soundbites inserted).
# Footage first: the user's clips (logo-free crops, slow motion on the hero moments), then repo clips and photos.
# Every asset is used once (use() enforces it). AI stills are tagged on screen. No fake tweets: the 2020 post is a
# quote card with date and attribution, never a mock-up of the app. Clips with a broadcaster bug or scorebar
# (asia_*, gg_stare) and the Kohli 2021 presser clips are left out. Presser b-roll (pr_*) is low-res, so it sits
# in a framed window over a blurred copy.

P, C, A, CO = "assets/photos/", "footage/clips/", "assets/ai/", "assets/photos/"
KL = "../kohli_leave/footage/clips/"
SC = "../sreesanth/footage/clips/"
TLX = json.load(open(os.path.join(HERE, "out", "timeline.json")))
INS = TLX["ins"]
BUG = (1.2, 1.13)   # zoom past the small corner bug on some older clips


def T(c, after=True):
    """Clean narration time -> final timeline (incl. LEAD). after=True: at an insert point, start after the insert."""
    sh = sum(x[1] for x in INS if x[0] < c - 1e-6 or (after and abs(x[0] - c) < 1e-6))
    return round(c + sh + LEAD, 2)


def INSAT(name):
    xs = [x for x in INS if x[3] == name]
    return round(xs[0][4] + LEAD, 2), round(sum(x[1] for x in xs), 2)


def piece(name, kind):
    return [(round(x[4] + LEAD, 2), x[1]) for x in INS if x[3] == name and x[2] == kind]


_size0 = size


def size(src):  # noqa: F811  real aspect for video too
    if src.endswith(".mp4"):
        import subprocess
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                            os.path.join(HERE, src)], capture_output=True, text=True).stdout.strip().split(",")
        return int(o[0]), int(o[1])
    return _size0(src)


def dur_of(src):
    import subprocess
    if src not in _DUR:
        _DUR[src] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                          os.path.join(HERE, src)], capture_output=True, text=True).stdout.strip())
    return _DUR[src]


def bgcopy(rel):
    """Second name for the same clip (hard link): the renderer extracts frames once per src, so the blurred background
    copy of a windowed clip needs its own file name."""
    b = rel[:-4] + "_bg.mp4"
    dst, src = os.path.join(OUT, b), os.path.join(OUT, rel)
    if not os.path.exists(dst):
        os.link(src, dst)
    return b



# ---------------------------------------------------------------- faces: centred, never cut
# out/faces.json (faces.py) gives the main face per asset. Every full-frame shot is positioned so that face sits as close
# to the middle as the crop allows, the slow zoom grows from the face, and a still taller than the frame scrolls so the
# face comes down into place (the creator's note: faces centred, not cut; big images scroll, face comes down).
FACES = json.load(open(os.path.join(HERE, "out", "faces.json")))
FACES = {k: v for k, v in FACES.items() if not k.startswith(A)}   # AI stills: no real faces (hits were chess pieces etc.)
FACES.pop(P + "gg_watson_bowden.jpg", None)                         # hit the players' legs; default framing is right
FACES[P + "kohli_kiss.jpg"] = [0.5, 0.16, 0.2]                      # detector took the jersey; the face is at the top
_full0 = full


def full(src, start, dur, media_start=0.0, dim=0.0, ai=False, push=(1.08, 1.0), z=8, focus="50% 40%", quiet=False):  # noqa: F811
    f = FACES.get(src)
    vid = src.endswith(".mp4")
    if f and f[2] < (0.1 if vid else 0.07):
        f = None                                   # small hits are crowd noise
    if not f:
        return _full0(src, start, dur, media_start, dim, ai, push, z, focus, quiet)
    w, h = size(src)
    k = max(W / w, H / h)
    ox, oy = w * k - W, h * k - H
    px = min(100, max(0, (f[0] * w * k - W / 2) / ox * 100)) if ox > 1 else 50
    py = min(100, max(0, (f[1] * h * k - H / 2) / oy * 100)) if oy > 1 else 50
    i = _full0(src, start, dur, media_start, dim, ai, push, z, f"{px:.1f}% {py:.1f}%", quiet)
    fx = (f[0] * w * k - px / 100 * ox) / W * 100      # face position on screen -> zoom origin
    fy = (f[1] * h * k - py / 100 * oy) / H * 100
    anim(f'tl.set("#{i}m",{{transformOrigin:"{fx:.1f}% {fy:.1f}%"}},{start})')
    if not vid and oy > 0.12 * H:
        p0 = min(100.0, py + 45)
        anim(f'tl.fromTo("#{i}m",{{objectPosition:"{px:.1f}% {p0:.1f}%"}},{{objectPosition:"{px:.1f}% {py:.1f}%",duration:{round(min(dur, 3.2), 2)},ease:"power2.out"}},{start})')
    return i


AI_PHOTOS = {"s_rain.jpg", "s_book.jpg", "s_comm.jpg"}   # AI stills that live in the photos folder
STATS = []


def window(src, start, dur, z=8, tag=None, media_start=0.0):
    """Low-res footage in a framed window over a blurred, darkened copy of itself."""
    i = nid("wn")
    COVER.append((start, start + dur))
    EVENTS.append((start, "cut"))
    check_len(src, media_start, dur)
    rel = use(src)
    vv = f'muted playsinline data-start="{start}" data-duration="{dur}" data-media-start="{media_start}" class="cover"'
    tg = f'<div class="btlive"><i></i>{E(tag)}</div>' if tag else ""
    add(f'<div id="{i}" class="full clip" data-start="{start}" data-duration="{dur}" style="z-index:{z};background:#050506">'
        f'<video src="{bgcopy(rel)}" {vv} style="filter:blur(30px) brightness(.35);transform:scale(1.25)"></video><div class="bgvig"></div>'
        f'<div class="btw" id="{i}w" style="left:400px;top:135px;width:1120px;height:630px"><video src="{rel}" {vv}></video>{tg}</div></div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.18}},{start})')
    anim(f'tl.fromTo("#{i}w",{{scale:0.97}},{{scale:1.03,duration:{dur},ease:"none"}},{start})')
    out_(i, start, dur, 0.2)


def seq(c0, c1, items, dim=0.0):
    """Back-to-back shots from clean c0 to clean c1. Clips run at their own length (all trimmed evenly if the span is
    short); stills share what is left. An item may be (src, {"push", "focus", "ms", "dim", "lb"})."""
    t0, t1 = T(c0, True), T(c1, False)
    its = [(x, {}) if isinstance(x, str) else x for x in items]
    vids = [dur_of(s) - o.get("ms", 0.0) for s, o in its if s.endswith(".mp4")]
    nst = sum(1 for s, _ in its if not s.endswith(".mp4"))
    span, vsum = t1 - t0, sum(vids)
    k = 1.0
    if vsum + 2.6 * nst > span:
        k = (span - 2.6 * nst) / vsum
    st = (span - vsum * k) / nst if nst else 0.0
    STATS.append((c0, round(span, 1), round(vsum, 1), nst, round(st, 1), round(k, 2)))
    t = t0
    for n, (s, o) in enumerate(its):
        vid = s.endswith(".mp4")
        d = round(t1 - t, 2) if n == len(its) - 1 else round((dur_of(s) - o.get("ms", 0.0)) * k if vid else st, 2)
        if vid and "/pr_" in s:
            window(s, round(t, 2), d, media_start=o.get("ms", 0.0))
        else:
            pp = o.get("push") or ((1.0, 1.07) if vid else (1.12, 1.0))
            full(s, round(t, 2), d, media_start=o.get("ms", 0.0), dim=o.get("dim", dim), ai=s.startswith(A) or os.path.basename(s) in AI_PHOTOS, push=pp,
                 focus=o.get("focus", "50% 40%"))
        if o.get("lb"):
            lbox(round(t, 2), d)
        t += d


def lbox(start, dur, z=79):
    """Cinematic 2.39:1 bars for the slow-motion hero shots."""
    i = nid("lb")
    add(f'<div id="{i}" class="lbox clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}"><i class="lbt" id="{i}t"></i><i class="lbb" id="{i}b"></i></div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}t",{{yPercent:-100}},{{yPercent:0,duration:0.5,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}b",{{yPercent:100}},{{yPercent:0,duration:0.5,ease:"expo.out"}},{start})')
    out_(i, start, dur, 0.2)


def L(title, sub, c, d=4.0, z=83):
    """Lower third: yellow bar, name, small line under it."""
    start = T(c, True)
    i = nid("lt")
    em = f'<em id="{i}s">{E(sub)}</em>' if sub else ""
    add(f'<div id="{i}" class="lower clip" data-start="{start}" data-duration="{d}" style="z-index:{z}"><span class="ltb" id="{i}b"></span>'
        f'<div><b id="{i}t">{E(title)}</b>{em}</div></div>', start, d, z)
    anim(f'tl.fromTo("#{i}b",{{scaleY:0}},{{scaleY:1,duration:0.4,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}t",{{x:-30,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"expo.out"}},{start + 0.1})')
    if sub:
        anim(f'tl.fromTo("#{i}s",{{opacity:0}},{{opacity:1,duration:0.5}},{start + 0.35})')
    out_(i, start, d, 0.3)


def gbite(src, name, who, what, subs, vertical=False, k=0, z=60):
    """A real soundbite: the speaker's clip in a window over a blurred copy; name label; English subtitles.
    Presser bites were cut 0.25 s before their audio; the CEAT clips' audio is the whole clip from 0."""
    t_a, d0 = piece(name, "bite")[k]
    lead = 0.0 if vertical else 0.25
    t0, dur = round(t_a - lead, 2), round(d0 + lead + 0.25, 2)
    i = nid("gb")
    COVER.append((t0, t0 + dur))
    EVENTS.append((t0, "cut"))
    w, h = (380, 676) if vertical else (1120, 630)
    left, top = (W - w) // 2, (60 if vertical else 92)
    lx, ly = (left + w + 40, 520) if vertical else (left - 40, 676)
    rel = use(src)
    vv = f'muted playsinline data-start="{t0}" data-duration="{dur}" data-media-start="0" class="cover"'
    add(f'<div id="{i}" class="full clip" data-start="{t0}" data-duration="{dur}" style="z-index:{z};background:#050506">'
        f'<video src="{bgcopy(rel)}" {vv} style="filter:blur(30px) brightness(.35);transform:scale(1.25)"></video><div class="bgvig"></div>'
        f'<div class="btw" id="{i}w" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px"><video src="{rel}" {vv}></video>'
        f'<div class="btlive"><i></i>IN THEIR OWN WORDS</div></div>'
        f'<div class="btl" id="{i}l" style="left:{lx}px;top:{ly}px"><b>{E(who)}</b><em>{E(what)}</em></div></div>', t0, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.2}},{t0})')
    anim(f'tl.fromTo("#{i}w",{{scale:0.9,y:30,opacity:0}},{{scale:1,y:0,opacity:1,duration:0.6,ease:"expo.out"}},{t0})')
    anim(f'tl.fromTo("#{i}l",{{x:-50,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"power3.out"}},{t0 + 0.3})')
    out_(i, t0, dur, 0.2)
    for a, e, txt in subs:
        cap(txt, round(t_a + a, 2), round(e - a, 2))


def chap_at(n, title):
    t = round(TLX["chapters"][str(n)] + LEAD, 2)
    chapter(f"{n:02d}" if isinstance(n, int) else "13", title, t, 2.2)


def comment_card(start, dur, z=80):
    """One-word comment ask: SAHI / GALAT + a comment box."""
    i = nid("cm")
    COVER.append((start, start + dur))
    EVENTS.append((start, "swell"))
    add(f'<div id="{i}" class="stage clip cmc" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<div class="cmk">WAS GAUTAM GAMBHIR RIGHT?</div><div class="cmo"><span id="{i}a">SAHI</span><em>or</em><span id="{i}b" class="red">GALAT</span></div>'
        f'<div class="cmbox" id="{i}c"><span class="eav"></span><span class="etype">Comment ONE word…</span></div></div>', start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.4}},{start})')
    anim(f'tl.fromTo("#{i}a",{{y:50,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"back.out(2)"}},{start + 0.5})')
    anim(f'tl.fromTo("#{i}b",{{y:50,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"back.out(2)"}},{start + 0.9})')
    anim(f'tl.fromTo("#{i}c",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{start + 1.6})')
    EVENTS.append((start + 0.5, "pop"))
    EVENTS.append((start + 0.9, "pop"))
    out_(i, start, dur, 0.3)


def end_screen(start, dur, next_src, z=81):
    """YouTube end screen: subscribe slot (left), watch-next tile (right), logo."""
    i = nid("es")
    COVER.append((start, start + dur))
    EVENTS.append((start, "whoosh"))
    add(f'<div id="{i}" class="stage clip endk" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<div class="egk">WATCH NEXT</div>'
        f'<div class="eknext" id="{i}n"><div class="eknimg"><img src="{use(next_src)}" class="cover"></div>'
        f'<div class="ekntx"><em>KUMBLE → GANGULY</em><b>Why Kohli<br>Really Left</b></div></div>'
        f'<div class="ekslot" id="{i}s">SUBSCRIBE</div>'
        f'<div class="elogo" id="{i}l"><img src="media/logo.png" width="520" height="122" style="width:520px;height:122px;display:block"></div></div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.4}},{start})')
    anim(f'tl.fromTo("#{i}n",{{x:600,opacity:0}},{{x:0,opacity:1,duration:0.8,ease:"expo.out"}},{start + 0.2})')
    anim(f'tl.fromTo("#{i}s",{{x:-600,opacity:0}},{{x:0,opacity:1,duration:0.8,ease:"expo.out"}},{start + 0.35})')
    anim(f'tl.fromTo("#{i}l",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:1.0,ease:"expo.inOut"}},{start + 0.8})')


V = lambda n: C + n + ".mp4"            # noqa: E731
K = lambda n: KL + n + ".mp4"           # noqa: E731
S = lambda n: SC + n + ".mp4"           # noqa: E731
PR = lambda n: C + f"pr_{n}.mp4"        # noqa: E731
Pp = lambda n: P + n + ".jpg"           # noqa: E731
Ai = lambda n: A + "ai_" + n + ".jpg"   # noqa: E731
CSS_EXTRA = """
.full video,.full img{filter:contrast(1.08) saturate(.88) brightness(.97)}
.look{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(0,50,70,.22),rgba(0,0,0,0) 45%,rgba(255,140,40,.12));mix-blend-mode:soft-light}
.lbox{position:absolute;inset:0;pointer-events:none}.lbox i{position:absolute;left:0;right:0;height:132px;background:#000;display:block}.lbt{top:0}.lbb{bottom:0}
.lower{position:absolute;left:110px;bottom:170px;display:flex;align-items:stretch;gap:20px;font-family:Inter;color:#fff}
.lower .ltb{width:8px;background:#FEDE5C;transform-origin:50% 100%}
.lower b{display:block;font-family:Anton;font-weight:400;font-size:58px;letter-spacing:1px;line-height:1.05;text-shadow:0 4px 30px rgba(0,0,0,.7)}
.lower em{display:block;font-style:normal;font-weight:800;font-size:26px;letter-spacing:4px;color:#e2e2e6;margin-top:8px;text-shadow:0 2px 16px rgba(0,0,0,.9)}
.cmc{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:50px}
.cmk{font-family:Inter;font-weight:800;letter-spacing:8px;color:#FEDE5C;font-size:34px}
.cmo{display:flex;align-items:center;gap:40px;font-family:Anton;font-size:170px;line-height:1.1}
.cmo span{padding:10px 60px;border-radius:30px;background:#FEDE5C;color:#121214}.cmo span.red{background:#E5484D;color:#fff}
.cmo em{font-family:Inter;font-style:normal;font-size:44px;color:#aaa}
.cmbox{width:600px;height:76px;border-radius:999px;background:#1e1e21;display:flex;align-items:center;gap:20px;padding:0 24px;box-sizing:border-box}
.egk{position:absolute;left:1000px;top:250px;font-family:Inter;font-weight:800;letter-spacing:8px;color:#FEDE5C;font-size:30px}
"""
# ---------------------------------------------------------------- one grade layer over the whole film
add(f'<div class="look clip" data-start="0" data-duration="{TOTAL}" style="z-index:84"></div>', 0, TOTAL, 84)

# ================================================================= HOOK
cold(V("w11_walk"), 0.0, T(5.0), ["WAS GAUTAM", "GAMBHIR", "RIGHT?"])
seq(5.0, 14.1, [K("wc23_cele"), K("wc23_arms"), K("gb_lion")])
L("VIRAT KOHLI · ROHIT SHARMA", "THE SUPERSTARS", 5.3, 3.8)
L("GAUTAM GAMBHIR", "\"NO INDIVIDUAL IS BIGGER THAN THE TEAM\"", 9.6, 4.2)
seq(14.1, 24.9, [K("gb_extra"), K("rohit_note"), Pp("kohli_walk")])
datecard("MAY 2025", "TWO TEST RETIREMENTS", T(18.0), 6.4, sub="ROHIT · 7 MAY   ·   KOHLI · 12 MAY")
seq(24.9, 37.6, [Pp("s_rain"), K("gb_quote"), K("gb_card")])
chips([("DEC 2026 · NZ vs INDIA", "yellow"), "TEST SERIES DRAWN 0-0"], T(25.3), 4.6, side="left", y=780)
L("GAMBHIR · DECEMBER 2026", "PRESS CONFERENCE AFTER THE DRAWN SERIES", 30.5, 5.5)
seq(37.6, 53.0, [V("ceat_broll_hall"), Pp("bhogle"), Pp("gavaskar"), V("ceat_broll_patil")])
head(["THE CEAT AWARDS"], T(38.6), 4.6, side="left", size=110, kicker="AND THEN…", kcolor=Y)
seq(53.0, 71.7, [(Pp("gambhir_still"), {"dim": 0.45}), (PR(191), {"dim": 0.3}), (K("k_crowd"), {"dim": 0.5}), (K("k_hcrowd"), {"dim": 0.5}), (K("wc23_crowd"), {"dim": 0.5})])
head(["WAS GAUTAM", "GAMBHIR RIGHT?"], T(53.2), 6.2, side="center", size=170, accent=(1,))
glass("THREE QUESTIONS", ["Is he ending India's superstar culture?", "Is team-first what India really needs?",
                          "Or is he becoming the problem he wants to fix?"], T(59.6), 11.8, side="center", badge="?")
seq(71.7, 83.27, [(K("gg23"), {"lb": True}), K("gg_23c"), (Pp("scg_2019"), {"dim": 0.4})])
vs("KOHLI", "GAMBHIR", T(72.0), 4.5, ltag="THE SUPERSTAR", rtag="THE COACH")
head(["SHOULD THE TEAM BE BIGGER", "THAN ITS SUPERSTARS?"], T(78.4), 4.7, side="center", size=104, accent=(1,))

# CTA 1: subscribe ask, then chapter 1
_t, _d = INSAT("cta1+ch1")
_cs, _cd = piece("cta1+ch1", "cta")[0]
bgm([V("w07_crowd"), PR(51), V("w07_flags"), PR(65), K("k_claps")], _t, round(_cs + _cd - _t + 0.3, 2), dim=0.55, blur=6)
subscribe_card(round(_cs + 0.3, 2), round(_cd - 0.4, 2))
chap_at(1, "THE MAN WHO NEVER BELIEVED IN HERO WORSHIP")

# ================================================================= CH 1 · THE PLAYER
seq(83.27, 103.5, [Pp("gg_suit"), V("w07_open"), V("w07_drive"), V("w07_yuvi"), (V("w07_six"), {"lb": True})])
yearcard("2007", T(90.6), 4.4, sub="T20 WORLD CUP FINAL · INDIA vs PAKISTAN", kicker="JOHANNESBURG")
num("75", T(99.6), 3.8, side="right", size=260, label="GAMBHIR · 54 BALLS · TOP SCORE IN THE FINAL")
seq(103.5, 125.2, [V("w11_wide"), V("w11_fan"), V("w11_close"), (V("w11_dhoni"), {"lb": True}), Pp("wc2011_trophy")])
yearcard("2011", T(103.6), 3.0, sub="WORLD CUP FINAL · WANKHEDE", kicker="MUMBAI")
num("275", T(106.8), 3.4, side="right", size=220, label="TARGET · SRI LANKA 274/6")
num("97", T(114.2), 3.6, side="right", size=260, label="GAMBHIR · 122 BALLS")
L("MS DHONI · 91*", "THE SIX THAT WON THE WORLD CUP", 117.8, 4.0)
seq(125.2, 143.0, [Pp("dhoni"), V("w11_bowled"), V("w11_walk2"), V("w11_dress")])
L("PLAYER OF THE MATCH", "MS DHONI", 125.6, 3.6)
datecard("2 APRIL 2020", "NINE YEARS LATER", T(138.4), 4.6, sub="THE ANNIVERSARY OF THE FINAL")
seq(143.0, 174.9, [(V("w11_ovation"), {"dim": 0.55}), (Pp("gambhir_still2"), {"dim": 0.5}), PR(205), PR(219), V("w11_back5"), V("w11_bat"), V("w11_stance"), V("w11_sanga")])
quote("#WorldCup2011 was won by entire India, entire Indian team & all support staff. High time you hit your obsession for a 'six'.",
      "GAUTAM GAMBHIR · ON TWITTER (NOW X) · 2 APRIL 2020", T(143.2), 11.6, size=56)
head(["NOT A TWEET.", "A STATEMENT."], T(157.0), 4.5, side="left", size=120, accent=(1,))
seq(174.9, 194.7, [K("gb_coach"), Pp("gg_icc2009"), (Pp("champions23"), {"dim": 0.5}), K("gg_fine")])
L("ICC TEST PLAYER OF THE YEAR", "2009", 178.2, 4.2)
num("2", T(182.4), 3.6, side="center", size=260, label="IPL TITLES AS KKR CAPTAIN · 2012 · 2014")
chips(["vs SHAHID AFRIDI", "vs SHANE WATSON", "vs KAMRAN AKMAL", ("vs VIRAT KOHLI", "yellow")], T(186.0), 8.6, side="left", y=760, gap=1.6)
seq(194.7, 230.4, [(K("gg13"), {"lb": True}), Pp("gg_watson_elbow"), Pp("gg_watson_bowden"), (Ai("cracked_pitch"), {"dim": 0.4}),
                   V("w11_replay"), Pp("sree_media"), V("w11_slcele")])
datecard("DELHI · 2008", "BANNED FOR ONE TEST", T(197.4), 5.6, sub="AFTER ELBOWING SHANE WATSON")
glass("2015 · RANJI TROPHY", ["Delhi vs Bengal", "Gambhir vs Manoj Tiwary", "Both players fined"], T(203.6), 10.0, side="right", badge="!")
glass("2023 · LEGENDS LEAGUE", ["Heated exchange with Sreesanth", "Sreesanth alleged he was called a 'fixer'", "Gambhir never confirmed it"],
      T(215.6), 10.2, side="left", badge="!")
tagpill("CLAIM", T(219.8), 6.0)
seq(230.4, 246.18, [K("gambhir_bite"), (Pp("s_book"), {"dim": 0.35}), V("w07_walk")])
head(["NOT AFRAID TO SPEAK.", "NEVER WITH THE CROWD."], T(230.6), 6.8, side="left", size=96, accent=(1,), kicker="A PATTERN", kcolor=Y)
head(["NO INDIVIDUAL BIGGER", "THAN INDIAN CRICKET"], T(242.9), 3.2, side="center", size=118, accent=(1,))
chap_at(2, "THE SUPERSTAR CULTURE QUESTION")

# ================================================================= CH 2 · SUPERSTAR CULTURE
seq(246.18, 276.5, [(Ai("press_room"), {"dim": 0.35}), PR(48), (Ai("locker"), {"dim": 0.5}), PR(62), Pp("kohli_kiss"), K("k_dressing")])
L("INDIAN EXPRESS · IDEA EXCHANGE", "SEPTEMBER 2022", 251.0, 5.0)
quote("Don't create monsters in the dressing room. Indian cricket should be the only monster.",
      "GAUTAM GAMBHIR · 2022 · PARAPHRASED", T(258.8), 6.6, size=62)
seq(276.5, 308.6, [Pp("helmet_raise"), K("k_shot_c"), K("k_shot_d"), (Ai("spotlight_trophy"), {"dim": 0.35}), K("k_shot_e"), Pp("wc_arms")])
vs("KOHLI 122*", "BHUVI 5/4", T(277.0), 9.0, ltag="ASIA CUP 2022 · vs AFGHANISTAN", rtag="SAME MATCH · 4 OVERS")
head(["DO WE IGNORE THE REST", "OF THE TEAM?"], T(305.4), 3.2, side="center", size=100, accent=(1,))
seq(308.6, 344.9, [Pp("s_trio"), PR(569), Pp("dhoni_test"), PR(583), K("wc23_arms2"), K("wc23_bow"), (Ai("tv_wall"), {"dim": 0.25})])
head(["THE OTHER ANGLE"], T(323.0), 3.6, side="left", size=110, kicker="BUT", kcolor=Y)
chips(["PERFORMANCES", "RECORDS", "CONSISTENCY", ("FAN FOLLOWING", "yellow")], T(326.8), 5.8, side="left", y=780, gap=0.9)
seq(344.9, 387.32, [(Ai("boardroom"), {"dim": 0.4}), (K("pace_a"), {"push": BUG}), PR(76), (Ai("clipboard"), {"dim": 0.4}), K("wc23_walk"),
                    PR(90), K("wc23_wave"), Pp("kohli_portrait"), PR(104)])
head(["IS SUPERSTAR CULTURE", "COMPLETELY WRONG?"], T(353.4), 4.2, side="center", size=104, accent=(1,), sub="NOT NECESSARILY")
vs("POPULARITY", "PERFORMANCE", T(357.8), 12.4, ltag="WHEN THIS DECIDES…", rtag="…INSTEAD OF THIS")
head(["CAN HE FOLLOW IT", "HIMSELF?"], T(382.6), 4.2, side="left", size=120, accent=(1,))
chap_at(3, "THE CONTRADICTION IN GAMBHIR'S OWN CAREER")

# ================================================================= CH 3 · ROTATION 2012
seq(387.32, 461.99, [K("u95_cap"), K("u95_wide"), (Ai("chess_king"), {"dim": 0.35}), K("u95_pitch"), K("u95_run"), PR(118),
                     (Ai("empty_test"), {"dim": 0.4}), (Pp("s_pataudi"), {"dim": 0.5}), PR(132), (Ai("two_chairs"), {"dim": 0.4}),
                     K("k_shot_f"), Pp("kumble_presser"), PR(146), Pp("gg_gill_nets"), Pp("kohli_mic_aus"), PR(160)])
yearcard("2012", T(388.6), 5.4, sub="CB SERIES · AUSTRALIA · THE ROTATION POLICY", kicker="ODIs")
num("92", T(400.6), 4.4, side="right", size=240, label="GAMBHIR · ADELAIDE · vs SRI LANKA")
glass("ROTATION, IN HIS WORDS", ["Busy international schedule", "Players have to be rotated", "Depth + chances for others"], T(408.6), 9.0, side="right", badge="✓")
chips([("ROTATION ≠ DISRESPECT", "yellow"), "DROPPING ≠ TEAM-FIRST"], T(422.0), 9.6, side="left", y=760, gap=4.2)
vs("AS A PLAYER", "AS A COACH", T(436.6), 5.2, ltag="DEMAND ACCOUNTABILITY", rtag="DELIVER IT")
chap_at(4, "THE COACH WHO WANTED TO CHANGE INDIAN CRICKET")

# ================================================================= CH 4 · APPOINTMENT
seq(461.99, 537.33, [Pp("gg_gill_test"), K("wc19_ro"), K("wc19_dhoni"), PR(174), (Ai("empty_stands"), {"dim": 0.4}), Pp("virat18"),
                     Pp("roar_2018"), K("edg_raise"), PR(188), K("edg_roar"), (Ai("phone"), {"dim": 0.35}), Pp("wtc_roar"), K("bgt_team"), PR(202)])
datecard("JULY 2024", "HEAD COACH, INDIA", T(462.2), 5.4, sub="AFTER RAHUL DRAVID")
glass("THE DRAVID ERA", ["2023 ODI World Cup final", "World Test Championship final", "2024 T20 World Cup · champions"], T(469.4), 8.4, side="right", badge="✓")
glass("COACHING CV", ["Mentor, LSG · 2022-23", "Mentor, KKR · IPL champions 2024"], T(480.2), 9.0, side="left", badge="★")
chips(["SENIORS", "YOUNGSTERS", "SELECTORS", "BCCI", ("FANS", "yellow")], T(496.8), 6.0, side="left", y=790, gap=0.6)
chips(["ROHIT", "KOHLI", "JADEJA", "ASHWIN", ("THE NEXT GEN", "yellow")], T(515.2), 6.2, side="left", y=790, gap=0.7)
head(["TAKE THE TEAM FORWARD.", "NOT ONE MAN."], T(527.0), 5.6, side="left", size=100, accent=(1,))
chap_at(5, "THE 0-3 SHOCK")

# ================================================================= CH 5 · NZ 0-3
seq(537.33, 622.73, [K("nz24_bowler"), (K("nz24_cele"), {"lb": True}), K("nz24_young"), Pp("nz24_out"), K("nz24_team"),
                     (Pp("s_nz2020"), {"dim": 0.3}), K("nz24_walk"), PR(216), (Pp("shastri"), {"dim": 0.4}), K("nz20_bat"), PR(230),
                     K("nz20_bat2"), Pp("s_mcg_point"), PR(244), (Pp("ganguly_a"), {"dim": 0.3}), PR(258), PR(233), PR(247)])
datecard("OCTOBER 2024", "NEW ZEALAND IN INDIA", T(537.6), 5.0, sub="BENGALURU · PUNE · MUMBAI")
num("0-3", T(545.2), 5.0, side="center", size=300, label="INDIA'S FIRST HOME WHITEWASH IN A 3-TEST SERIES", color=RED)
chips(["PITCHES?", "TEAM COMBINATION?", "SENIORS' FORM?", ("COACHING APPROACH?", "yellow")], T(556.2), 8.0, side="left", y=780, gap=0.9)
glass("THE REVIEW MEETING", ["Rohit Sharma · Gautam Gambhir · Ajit Agarkar", "Selection, preparation, performance"], T(565.0), 20.0, side="right", badge="i")
tagpill("REPORTEDLY", T(565.0), 20.0)
head(["THE HEAD COACH", "OWNS THE RESULT"], T(607.6), 6.0, side="left", size=110, accent=(1,))
chap_at(6, "AUSTRALIA: WHEN THE OLD GUARD STARTED CRACKING")

# ================================================================= CH 6 · BGT 2024-25
seq(622.73, 700.06, [Pp("bgt_trophy"), K("perth_sky"), (K("perth_arms"), {"lb": True}), K("perth_back"), K("edge_ade"), K("edge_mel"),
                     K("edge_syd"), K("edge_walk"), Pp("perth2024"), PR(272), Pp("s_shush"), K("edge_close"), (Pp("kohli_mic19"), {"dim": 0.3}),
                     K("bgt_tro2"), PR(286), PR(261), PR(275)])
datecard("2024-25", "BORDER-GAVASKAR TROPHY", T(623.2), 5.0, sub="AUSTRALIA")
num("1-3", T(630.6), 5.0, side="center", size=300, label="SERIES LOST · AUSTRALIA REGAIN THE TROPHY", color=RED)
L("VIRAT KOHLI · 100*", "PERTH · FIRST TEST", 638.4, 4.0)
chips(["OUTSIDE OFF STUMP", "AGAIN", ("AND AGAIN", "yellow")], T(642.6), 7.0, side="left", y=790, gap=1.4)
glass("THE SENIOR CORE", ["Rohit sits out the Sydney Test", "Ashwin retires mid-series", "Kohli's future in question"], T(653.8), 9.6, side="right", badge="!")
head(["WHAT NEXT FOR", "VIRAT KOHLI?"], T(691.4), 8.0, side="center", size=150, accent=(1,))

# CTA 2: follow, then chapter 7
_t, _d = INSAT("cta2+ch7")
_cs, _cd = piece("cta2+ch7", "cta")[0]
bgm([V("w07_crowd6"), V("ct_smoke")], _t, round(_cs + _cd - _t + 0.3, 2), dim=0.55, blur=6)
subscribe_card(round(_cs + 0.2, 2), round(_cd - 0.3, 2))
chap_at(7, "THE KOHLI RETIREMENT MYSTERY")

# ================================================================= CH 7 · KOHLI
seq(700.06, 829.16, [Pp("ring_kiss"), K("edg_cele"), K("edg_bat"), K("edg_bat2"), K("edg_drive"), K("bgt_trophy_v"), Pp("wc_kneel"), PR(289),
                     K("edg_look"), PR(300), PR(303), Pp("sarandeep_kohli"), K("edg_walk"), K("edg_field"), PR(314), K("edg_alone"), PR(317), Pp("wc_roar"), PR(331),
                     K("bgt_cele"), K("bgt_paine"), PR(328), Pp("paine"), K("perth_bat"), K("ade20_starc"), PR(342), PR(345), PR(359)])
chips(["NO FAREWELL SERIES", "NO FAREWELL TEST", ("NO STADIUM GOODBYE", "yellow")], T(700.6), 8.8, side="left", y=790, gap=1.6)
datecard("12 MAY 2025", "KOHLI QUITS TEST CRICKET", T(709.6), 5.4)
num("123", T(715.8), 4.0, side="left", size=220, label="TESTS")
num("9,230", T(717.4), 2.6, side="center", size=200, label="RUNS")
num("30", T(718.8), 3.0, side="right", size=220, label="HUNDREDS")
vs("68", "40", T(720.0), 7.0, ltag="TESTS AS CAPTAIN", rtag="WINS")
head(["THE ENGLAND TOUR", "WAS NEXT"], T(727.0), 6.0, side="left", size=110, accent=(1,), kicker="THE TIMING", kcolor=Y)
glass("THE INDIAN EXPRESS REPORTED", ["Kohli told the BCCI in early April 2025", "The board asked him to reconsider", "He stayed firm"], T(735.2), 12.0, side="right", badge="i")
tagpill("REPORTEDLY", T(735.2), 12.0)
head(["FAMILY"], T(750.6), 10.0, side="left", size=180, kicker="ANOTHER FACTOR", kcolor=Y)
L("SARANDEEP SINGH", "FORMER INDIA SELECTOR", 765.0, 5.0)
glass("THE PLAN, AS SARANDEEP TOLD IT", ["India A games before England", "Aiming for a big series there"], T(771.4), 9.0, side="right", badge="i")
chips(["FORM?", "FAMILY?", "TALKS WITH THE BCCI?", ("THE NEXT PHASE?", "yellow")], T(787.4), 13.6, side="left", y=780, gap=2.4)
head(["WE DON'T KNOW", "THE EXACT REASON"], T(801.6), 4.0, side="center", size=130, accent=(1,))
head(["NO EVIDENCE GAMBHIR", "FORCED KOHLI OUT"], T(805.8), 8.0, side="center", size=110, accent=(1,), kicker="THE MOST IMPORTANT POINT", kcolor=Y)
head(["A FEW DAYS EARLIER…"], T(822.4), 6.0, side="left", size=110)
chap_at(8, "ROHIT SHARMA: THE OTHER BIG EXIT")

# ================================================================= CH 8 · ROHIT
seq(829.16, 893.98, [V("ct_hand"), V("ct_trophy"), K("ade20_bowled"), K("u95_ump"), K("u95_head"), PR(356), K("u95_back"), K("u95_bat"),
                     K("u95_bat2"), PR(370), K("u95_drive"), K("u95_close"), K("u95_crease"), PR(384), K("bgt_ishant"), PR(398), PR(79)])
datecard("7 MAY 2025", "ROHIT SHARMA RETIRES FROM TESTS", T(829.4), 5.6, sub="FIVE DAYS BEFORE KOHLI")
head(["TWO GIANTS.", "ONE WEEK."], T(835.4), 4.4, side="left", size=130, accent=(1,))
glass("IMAGINE THE SITUATION", ["A new coach", "0-3 at home", "1-3 in Australia", "England next, without both seniors"], T(850.4), 13.4, side="right", badge="!")
head(["DID TEAM-FIRST MEAN", "NO ROOM FOR SENIORS?"], T(866.6), 5.0, side="center", size=104, accent=(1,))
vs("TIMING", "PROOF", T(876.6), 8.0, ltag="IN GAMBHIR'S TENURE", rtag="NOT THE SAME THING")
chap_at(9, "THE BCCI AND THE BUSINESS OF SUPERSTARS")

# ================================================================= CH 9 · BUSINESS
seq(893.98, 981.35, [(K("pace_b"), {"push": BUG}), (K("pace_c"), {"push": BUG}), (Ai("two_kings"), {"dim": 0.35}), PR(373), (K("pace_d"), {"push": BUG}),
                     (K("pace_e"), {"push": BUG}), (K("pace_f"), {"push": BUG}), PR(412), PR(387), (K("pace_g"), {"push": BUG}), (K("pace_h"), {"push": BUG}),
                     (Ai("newspapers"), {"dim": 0.35}), PR(401), (K("pace_i"), {"push": BUG}), (K("pace_j"), {"push": BUG}), (K("pace_k"), {"push": BUG}),
                     PR(426), K("u95_cut"), K("u95_hit"), K("u95_keep"), K("u95_lean"), PR(440), PR(415), PR(429)])
head(["IT'S NOT JUST A SPORT.", "IT'S A BUSINESS."], T(894.4), 9.0, side="center", size=110, accent=(1,))
chips(["BROADCAST RIGHTS", "SPONSORSHIPS", "ADVERTISING", "TICKETS", ("IPL FRANCHISES", "yellow")], T(904.4), 13.0, side="left", y=780, gap=1.1)
head(["STARDOM HAS", "A PRICE TAG"], T(918.0), 8.0, side="left", size=120, accent=(1,), kicker="KOHLI · ROHIT", kcolor=Y)
glass("THE INDIAN EXPRESS REPORTED", ["BCCI officials asked Kohli to reconsider", "Hard to call that pushing him out"], T(936.8), 12.0, side="right", badge="i")
tagpill("REPORTEDLY", T(936.8), 12.0)
vs("SUPERSTARS", "WINNING TEAMS", T(959.4), 10.6, ltag="THE BCCI NEEDS…", rtag="…AND IT NEEDS")
head(["CAN THE SYSTEM TREAT", "EVERY PLAYER FAIRLY?"], T(974.6), 6.2, side="center", size=104, accent=(1,))
chap_at(10, "WHEN THE COACH HIMSELF BECOMES THE CONTROVERSY")

# ================================================================= CH 10 · CONTROVERSY
seq(981.35, 1053.92, [(V("ov_point"), {"lb": True}), PR(454), PR(468), (Ai("mic"), {"dim": 0.35}), PR(443), PR(482), PR(457), V("ov_point2"), V("ov_arms"),
                      PR(496), PR(471), PR(510), (Pp("s_comm"), {"dim": 0.4}), PR(524), PR(485), PR(499), PR(513), PR(538), PR(552)])
chips(["DEFENDS EVERY CALL", "ANSWERS EVERY CRITIC", ("BECOMES THE HEADLINE", "yellow")], T(981.6), 8.0, side="left", y=780, gap=1.6)
glass("NOVEMBER 2024 · PONTING", ["Ponting questions Kohli's form", "Gambhir: Indian cricket is not his concern"], T(996.0), 10.6, side="right", badge="!")
L("THE OVAL · JULY 2025", "GAMBHIR AND THE SURREY HEAD GROUNDSMAN", 1007.6, 5.0)
quote("You're just a groundsman, nothing beyond that.", "GAUTAM GAMBHIR · THE OVAL · AS REPORTED", T(1026.8), 5.0, size=70)
vs("PROTECTING", "OVERSTEPPING", T(1032.0), 8.4, ltag="HIS TEAM'S PREP?", rtag="LANGUAGE & CONDUCT?")
datecard("DECEMBER 2026", "NZ vs INDIA · DRAWN 0-0", T(1040.4), 5.0, sub="THE PRESS CONFERENCE")
gbite(V("pb_nri"), "g_nri", "GAUTAM GAMBHIR", "PRESS CONFERENCE · DEC 2026 · TRANSLATED", [(0.0, 2.45, "\"…the ones keeping their *NRI status* here…\"")])
seq(1053.92, 1059.41, [PR(566), PR(580)])
gbite(V("pb_bat"), "g_bat", "GAUTAM GAMBHIR", "PRESS CONFERENCE · DEC 2026 · TRANSLATED", [(0.0, 2.65, "\"…or the commentator who never touched a *cricket bat*…\"")], k=0)
gbite(V("pb_value"), "g_bat", "GAUTAM GAMBHIR", "PRESS CONFERENCE · DEC 2026 · TRANSLATED", [(0.0, 2.75, "\"…their opinion has *no value* in that dressing room.\"")], k=1)
seq(1059.41, 1062.66, [PR(594)])
gbite(V("pb_utna"), "g_utna", "GAUTAM GAMBHIR", "PRESS CONFERENCE · DEC 2026 · TRANSLATED", [(0.0, 1.5, "\"Say *as much as you want* to say.\"")])
seq(1062.66, 1088.19, [PR(608), PR(93), PR(622), PR(107), PR(636), PR(121), V("ct_jump")])
head(["THEN CAME", "THE CEAT AWARDS"], T(1072.4), 5.4, side="left", size=120, accent=(1,))
glass("NO NAMES TAKEN", ["Widely read as a reply", "to former players and commentators"], T(1063.2), 8.6, side="right", badge="i")
gbite(V("ceat_clip1_shreyas"), "c_harsha", "HARSHA BHOGLE", "CEAT CRICKET RATING AWARDS", [(0.0, 5.1, "\"Shreyas knows how to hold the bat. *You know how to hold the mic.*\"")], vertical=True)
seq(1088.19, 1095.73, [PR(55), PR(69), PR(135)])
gbite(V("ceat_clip3_goenka"), "c_goenka", "HARSH GOENKA", "INTRODUCING SUNIL GAVASKAR", [(0.0, 5.4, "\"…he's also known as the *resident Indian*.\"")], vertical=True)
seq(1095.73, 1101.17, [PR(83), PR(97)])
gbite(V("ceat_clip4_gavaskar_hd"), "c_gavaskar", "SUNIL GAVASKAR", "CEAT CRICKET RATING AWARDS", [(0.0, 3.4, "\"*Be happy.* Don't be serious.\"")], vertical=True)
seq(1101.17, 1145.71, [PR(111), PR(125), PR(139), V("w11_msd_in"), PR(153), PR(167), PR(181), PR(195), PR(209), PR(223), PR(237), PR(251), PR(265)])
L("SANDEEP PATIL", "FORMER INDIA CHIEF SELECTOR", 1099.4, 4.6)
head(["NOBODY NAMED HIM.", "EVERYBODY KNEW."], T(1104.8), 5.6, side="center", size=120, accent=(1,))
vs("COACH'S RIGHT", "CRITICS' RIGHT", T(1120.4), 9.6, ltag="TO DEFEND HIS CALLS", rtag="TO ASK QUESTIONS")
head(["CRITICISM IS NOT ALWAYS AN ATTACK.", "DISAGREEMENT IS NOT DISRESPECT."], T(1131.0), 7.4, side="center", size=84, accent=(1,))
head(["IF THE COACH CAN'T", "HANDLE CRITICISM…"], T(1139.4), 5.8, side="left", size=110, accent=(1,))
chap_at(11, "THE OTHER SIDE: GAMBHIR CAN WIN TOO")

# ================================================================= CH 11 · TROPHIES
seq(1145.71, 1227.38, [V("ct_a"), V("ct_gill"), V("ct_fire"), (V("ct_lift"), {"lb": True}), V("ct_d"), V("t26_team"), (V("t26_lift"), {"lb": True}),
                       V("t26_photo"), V("t26_fire"), V("t26_hardik"), (V("t26_final"), {"lb": True}), PR(279), V("w07_fifty"), V("w07_75"),
                       (V("w07_helmet"), {"lb": True}), S("t20_catch"), S("t20_hug"), S("t20_lap"), PR(293), PR(149)])
datecard("MARCH 2025", "CHAMPIONS TROPHY", T(1153.2), 5.6, sub="BEAT NEW ZEALAND IN THE FINAL")
datecard("SEPTEMBER 2025", "ASIA CUP", T(1159.0), 5.4, sub="BEAT PAKISTAN IN THE FINAL")
num("96", T(1164.6), 8.0, side="right", size=260, label="RUNS · WINNING MARGIN · T20 WORLD CUP 2026 FINAL")
head(["BACK-TO-BACK", "T20 WORLD CUPS"], T(1175.2), 6.0, side="left", size=130, accent=(1,), sub="2024 · 2026")
vs("2007", "2026", T(1182.4), 10.0, ltag="WON IT AS A PLAYER", rtag="WON IT AS HEAD COACH")
chips(["PLAYERS PERFORM", "CAPTAIN DECIDES", "STAFF PREPARE", "SELECTORS PICK", ("COACH MATTERS TOO", "yellow")], T(1196.4), 12.0, side="left", y=780, gap=1.6)
head(["THREE TROPHIES", "IN HIS TENURE"], T(1213.0), 8.4, side="center", size=120, accent=(1,), sub="CT 2025 · ASIA CUP 2025 · T20 WC 2026")
head(["TROPHIES ≠ EVERY CALL", "WAS RIGHT"], T(1221.6), 5.6, side="left", size=100, accent=(1,))
chap_at(12, "SO, WAS GAUTAM GAMBHIR RIGHT?")

# ================================================================= CH 12 · VERDICT
seq(1227.38, 1316.93, [K("edg_bat3"), PR(307), K("edg_bat4"), S("t20_dhoni"), K("edg_def"), PR(321), S("t20_flags"), PR(335), S("t20_crowd"),
                       PR(349), S("t20_run"), PR(363), V("ct_b"), PR(377), V("ct_c"), PR(391), PR(405), V("w07_i"), PR(419), PR(433), PR(447), PR(163), PR(177), PR(555)])
head(["WAS GAUTAM", "GAMBHIR RIGHT?"], T(1227.6), 5.4, side="center", size=170, accent=(1,))
head(["HIS BASIC POINT", "IS NOT WRONG"], T(1239.0), 7.6, side="left", size=120, accent=(1,), kicker="MY VIEW", kcolor=Y)
chips(["KOHLI", "ROHIT", "DHONI", "A YOUNGSTER", ("PERFORMANCE FIRST", "yellow")], T(1246.6), 9.4, side="left", y=790, gap=1.0)
head(["BUT IT GETS", "COMPLICATED"], T(1256.2), 3.6, side="center", size=130, accent=(1,))
glass("TEAM-FIRST NEEDS", ["An accountable coach", "Clarity for players", "Consistent selection", "Criticism weighed, not taken personally",
                           "Trust in the dressing room"], T(1260.0), 27.4, side="right", badge="✓")
chips([("SELECTION?", "red"), ("COMMUNICATION?", "red"), ("DRESSING ROOM?", "red"), ("ACCOUNTABILITY?", "red")], T(1294.8), 16.0, side="left", y=790, gap=2.2)
head(["RIGHT ABOUT THE PROBLEM.", "THE SOLUTION?"], T(1311.4), 5.4, side="center", size=110, accent=(1,))
chap_at("end", "RIGHT ABOUT THE PROBLEM, BUT CAN HE BECOME THE SOLUTION?")

# ================================================================= ENDING
seq(1316.93, 1422.73, [PR(461), (V("w07_h"), {"lb": True}), V("w07_a"), PR(475), V("w07_b"), V("w07_c"), PR(489), V("w07_d"), V("w07_e"),
                       PR(503), V("w07_f"), V("w07_g"), PR(517), V("w07_j"), V("w11_a"), PR(531), (V("w11_d"), {"lb": True}), V("w11_e"),
                       PR(545), V("w11_f"), S("t20_misbah"), PR(559), S("t20_scoop"), K("edge_bri"), PR(573), PR(587), PR(601), PR(615), PR(629), PR(527), PR(541)])
vs("KOHLI", "GAMBHIR", T(1317.0), 4.4, ltag="TOO EASY TO MAKE IT…", rtag="…JUST THIS")
chips(["PLAYERS", "COACH", "CAPTAIN", "SELECTORS", ("BCCI · MEDIA · BROADCASTERS · FANS", "yellow")], T(1321.2), 12.0, side="left", y=790, gap=1.6)
head(["SHOULD ANY INDIVIDUAL BE", "BIGGER THAN THE TEAM?"], T(1339.0), 6.0, side="center", size=100, accent=(1,))
head(["NO."], T(1345.2), 3.4, side="center", size=300)
head(["SUPERSTARS MAKE INDIAN CRICKET BIGGER.", "INDIAN CRICKET IS BIGGER THAN THEM."], T(1355.4), 12.4, side="center", size=78, accent=(1,))
glass("THE REAL TEST", ["Superstars held accountable", "Young players valued", "A coach answerable for his calls"], T(1372.2), 15.0, side="right", badge="★")
head(["RIGHT ABOUT THE PROBLEM.", "CAN HE BE THE SOLUTION?"], T(1387.6), 7.0, side="center", size=110, accent=(1,))
glass("IN THE END", ["No player is bigger than Indian cricket", "No coach is bigger than Indian cricket", "No controversy is bigger than the game"],
      T(1410.4), 12.0, side="center", badge="★")

# CTA 3 (one-word comment) + CTA 4 (next video) + end screen
_t, _d = INSAT("cta3+cta4")
_c4 = piece("cta3+cta4", "cta")[1][0]
comment_card(_t, round(_c4 - _t, 2))
end_screen(_c4, round(TOTAL - _c4, 2), Pp("next_kohli"))

print("SEQ c0 / span / clips / stills / still_len / clip_k")
for _s in STATS:
    flag = "  <-- LONG STILLS" if _s[4] > 7.5 else ("  <-- CLIPS SQUEEZED" if _s[5] < 0.75 else ("  <-- SHORT (freeze)" if _s[3] == 0 and _s[2] < _s[1] - 0.3 else ""))
    print(" ", _s, flag)
