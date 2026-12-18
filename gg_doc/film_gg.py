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

# ================================================================ v2 design system (creator notes, 14 Dec)
# 1. Voice recut: film times stay written in the v1 clean timeline; T() remaps them (v1 clean -> original -> v2 clean).
# 2. Every headline sits on a scrim (readable on any footage). One text layer at a time.
# 3. Low-res or portrait photos never go full-bleed: framed card over a blurred copy, placed away from the text.
# 4. Chapter cards: title wraps inside the frame, giant outline number, light sweep.
_M1 = json.load(open(os.path.join(HERE, "out", "vo_map_v1.json")))["map"]
_M2 = json.load(open(os.path.join(HERE, "out", "vo_map.json")))["map"]


def o2c(o):
    """Original vo1 seconds -> current clean seconds (inside a cut: the next kept audio)."""
    for a, b, n in _M2:
        if o < a:
            return n
        if o <= b:
            return n + (o - a)
    return _M2[-1][2] + (_M2[-1][1] - _M2[-1][0])


def c1o(c):
    """v1 clean seconds -> original vo1 seconds."""
    for a, b, n in _M1:
        if c <= n + (b - a) + 1e-6:
            return a + max(0.0, c - n)
    a, b, n = _M1[-1]
    return a + (c - n)


def remap(c):
    return round(o2c(c1o(c)), 3)


def Tc(c, after=True):
    """Current clean time -> final timeline."""
    sh = sum(x[1] for x in INS if x[0] < c - 1e-6 or (after and abs(x[0] - c) < 1e-6))
    return round(c + sh + LEAD, 2)


def T(c, after=True):  # noqa: F811  v1 clean time (as written in this file) -> final
    return Tc(remap(c), after)


def To(o, after=False):
    """Original vo1 time -> final (captions are timed off the original transcript)."""
    return Tc(o2c(o), after)


SIDES = []   # (start, end, side) of every text overlay, so photo cards can sit on the other side


def _reg(side, start, dur):
    import traceback
    SIDES.append((start, start + dur, side, traceback.extract_stack()[-3].lineno))


def scrim(start, dur, side="left", z=29, k=1.0):
    i = nid("sc")
    g = {"left": f"linear-gradient(90deg,rgba(5,5,7,{.82 * k}) 0%,rgba(5,5,7,{.6 * k}) 40%,rgba(5,5,7,0) 72%)",
         "right": f"linear-gradient(270deg,rgba(5,5,7,{.82 * k}) 0%,rgba(5,5,7,{.6 * k}) 40%,rgba(5,5,7,0) 72%)",
         "center": f"radial-gradient(ellipse 75% 60% at 50% 46%,rgba(5,5,7,{.74 * k}) 0%,rgba(5,5,7,{.42 * k}) 62%,rgba(5,5,7,{.15 * k}) 100%)"}[side]
    add(f'<div id="{i}" class="clip" data-start="{start}" data-duration="{dur}" style="position:absolute;inset:0;background:{g};z-index:{z}"></div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.35}},{start})')
    out_(i, start, dur, 0.35)


_head0, _glass0, _num0, _chips0, _quote0, _date0, _year0, _vs0 = head, glass, num, chips, quote, datecard, yearcard, vs


def head(lines, start, dur, side="left", size=120, **kw):  # noqa: F811
    _reg(side, start, dur)
    scrim(start, dur, side)
    return _head0(lines, start, dur, side=side, size=min(size, 150), **kw)


def glass(title, lines, start, dur, side="right", **kw):  # noqa: F811
    _reg(side, start, dur)
    return _glass0(title, lines, start, dur, side=side, **kw)


def num(text, start, dur, side="center", **kw):  # noqa: F811
    _reg(side, start, dur)
    scrim(start, dur, side, k=0.8)
    return _num0(text, start, dur, side=side, **kw)


def chips(items, start, dur, side="left", **kw):  # noqa: F811
    _reg(side, start, dur)
    if kw.get("y") is not None:   # keep the whole stack clear of the caption band
        kw["y"] = min(kw["y"], 905 - len(items) * 92)
    return _chips0(items, start, dur, side=side, **kw)


QUOTES = []


def quote(text, who, start, dur, side="center", **kw):  # noqa: F811
    _reg("center", start, dur)
    QUOTES.append((start, start + dur))
    scrim(start, dur, "center", k=1.15)
    return _quote0(text, who, start, dur, side=side, **kw)


def datecard(l1, l2, start, dur, **kw):  # noqa: F811
    _reg("left", start, dur)
    scrim(start, dur, "left")
    return _date0(l1, l2, start, dur, **kw)


def yearcard(year, start, dur, **kw):  # noqa: F811
    _reg("center", start, dur)
    return _year0(year, start, dur, **kw)


def vs(left, right, start, dur, **kw):  # noqa: F811
    _reg("center", start, dur)
    scrim(start, dur, "center", k=1.1)
    return _vs0(left, right, start, dur, **kw)


def lowres(src):
    if src.endswith(".mp4") or src.startswith(A) or os.path.basename(src) in AI_PHOTOS:
        return False
    w, h = size(src)
    return w < 1300 or h > w * 0.92


CARDS = []


def still_card(src, start, dur, dim=0.0):
    CARDS.append((src, start, dur, dim))


def _emit_card(src, start, dur, dim, z=8):
    i = nid("pc")
    COVER.append((start, start + dur))
    over = [s for a, b, s, *_ in SIDES if a < start + dur - 0.3 and b > start + 0.3]
    w, h = size(src)
    if "center" in over or ("left" in over and "right" in over):
        side, bw = "center", 1180
    elif "left" in over:
        side, bw = "right", 660
    elif "right" in over:
        side, bw = "left", 660
    else:
        side, bw = "center", 1280
    bh = 740
    k = min(bw / w, bh / h, 1.8)   # never blow a small photo up past 1.8x (stays sharp)
    cw, chh = round(w * k), round(h * k)
    cx = {"center": W / 2, "right": 1545, "left": 375}[side]
    left, top = round(cx - cw / 2), round(110 + (bh - chh) / 2)
    rel = use(src)
    if "center" in over or ("left" in over and "right" in over):   # a centred title sits on top: the card steps back so the words read cleanly
        dim = max(dim, 0.5)
    shade = f'<div class="full" style="background:rgba(6,6,7,{dim})"></div>' if dim else ""
    add(f'<div id="{i}" class="full clip" data-start="{start}" data-duration="{dur}" style="z-index:{z};background:#060607">'
        f'<img src="{rel}" class="cover" id="{i}b" style="filter:blur(38px) brightness(.34) saturate(.9);transform:scale(1.3)">'
        f'<div class="bgvig"></div><div class="pcard" id="{i}c" style="left:{left}px;top:{top}px;width:{cw}px;height:{chh}px">'
        f'<img src="{rel}" id="{i}m" style="width:100%;height:100%;object-fit:cover;display:block"></div>{shade}</div>', start, dur, z)
    rot = {"center": 0, "right": -7, "left": 7}[side]
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.25}},{start})')
    anim(f'tl.fromTo("#{i}c",{{y:46,scale:0.94,rotationY:{rot},opacity:0}},{{y:0,scale:1,rotationY:{rot / 2},opacity:1,duration:0.8,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}c",{{y:-14,scale:1.035,rotationY:0,duration:{round(max(0.5, dur - 0.8), 2)},ease:"none"}},{round(start + 0.8, 2)})')
    anim(f'tl.fromTo("#{i}b",{{scale:1.3}},{{scale:1.42,duration:{dur},ease:"none"}},{start})')
    out_(i, start, dur, 0.25)


WINS = []


def emit_cards():
    for c in CARDS:
        _emit_card(*c)
    for src, t, d, ms in WINS:
        if any(a < t + d - 0.3 and b > t + 0.3 for a, b, *_ in SIDES):
            full(src, t, d, media_start=ms, dim=0.35, push=(1.0, 1.07))
        else:
            window(src, t, d, media_start=ms)


def chapter(numtxt, title, start, dur=2.4, z=70):  # noqa: F811
    """v2 chapter sting: kicker, rule, title in wrapped lines (never off-frame), giant outline number, light sweep."""
    COVER.append((start, start + dur))
    i = nid("cv")
    EVENTS.append((start, "swell"))
    words, lines, cur = title.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > 22 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    fs = 112 if len(lines) <= 2 else 96
    rows = "".join(f'<div class="mask"><div class="c2l" id="{i}l{k}" style="font-size:{fs}px">{E(ln)}</div></div>' for k, ln in enumerate(lines))
    add(f'<div id="{i}" class="chap2 clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<div class="c2num" id="{i}n">{E(numtxt)}</div><div class="c2sweep" id="{i}s"></div>'
        f'<div class="c2box"><div class="c2k" id="{i}k">CHAPTER {E(numtxt)}</div><div class="c2rule" id="{i}r"></div>{rows}</div></div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.25}},{start})')
    anim(f'tl.fromTo("#{i}n",{{x:160,opacity:0}},{{x:0,opacity:1,duration:1.4,ease:"expo.out"}},{start})')
    anim(f'tl.to("#{i}n",{{x:-50,duration:{round(dur - 1.4, 2)},ease:"none"}},{round(start + 1.4, 2)})')
    anim(f'tl.fromTo("#{i}s",{{xPercent:-120}},{{xPercent:420,duration:1.8,ease:"power2.inOut"}},{start + 0.1})')
    anim(f'tl.fromTo("#{i}k",{{opacity:0,letterSpacing:"20px"}},{{opacity:1,letterSpacing:"10px",duration:0.7,ease:"expo.out"}},{start + 0.1})')
    anim(f'tl.fromTo("#{i}r",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},{start + 0.2})')
    for k in range(len(lines)):
        anim(f'tl.fromTo("#{i}l{k}",{{yPercent:110}},{{yPercent:0,duration:0.8,ease:"expo.out"}},{round(start + 0.3 + 0.1 * k, 2)})')
    out_(i, start, dur, 0.35)


def _stage(i, start, dur, z, bg=None, inner=""):
    """Full-frame designed scene: blurred photo (or dark gradient) behind, content on top."""
    COVER.append((start, start + dur))
    sty = 'style="filter:blur(26px) brightness(.28) saturate(.8);transform:scale(1.2)"'
    if bg and bg.endswith(".mp4"):
        check_len(bg, 0.0, dur)
        b = (f'<video src="{use(bg)}" muted playsinline data-start="{start}" data-duration="{dur}" data-media-start="0" '
             f'class="cover" id="{i}g" {sty}></video>')
    else:
        b = f'<img src="{use(bg)}" class="cover" id="{i}g" {sty}>' if bg else ""
    add(f'<div id="{i}" class="full clip v2st" data-start="{start}" data-duration="{dur}" style="z-index:{z}">{b}<div class="bgvig"></div>{inner}</div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    if bg:
        anim(f'tl.fromTo("#{i}g",{{scale:1.2}},{{scale:1.32,duration:{dur},ease:"none"}},{start})')
    out_(i, start, dur, 0.3)


def board(kicker, title, rows, start, dur, bg=None, foot=None, z=40, per=None, cls=""):
    """Results board: kicker + title, then one row per match sliding in (label · detail · coloured result pill)."""
    i = nid("bd")
    _reg("center", start, dur)
    per = per or min(1.2, max(0.45, (dur - 2.0) / max(1, len(rows))))
    rr = "".join(f'<div class="bdr" id="{i}r{k}"><b>{E(a)}</b><span>{E(b)}</span><em class="{c}">{E(r)}</em></div>'
                 for k, (a, b, r, c) in enumerate(rows))
    ft = f'<div class="bdf" id="{i}f">{foot}</div>' if foot else ""
    _stage(i, start, dur, z, bg, f'<div class="bdbox {cls}"><div class="bdk" id="{i}k">{E(kicker)}</div><div class="bdt" id="{i}t">{E(title)}</div>'
                                 f'<div class="bdrows">{rr}</div>{ft}</div>')
    EVENTS.append((start, "whoosh"))
    anim(f'tl.fromTo("#{i}k",{{opacity:0,letterSpacing:"18px"}},{{opacity:1,letterSpacing:"8px",duration:0.6,ease:"expo.out"}},{start + 0.1})')
    anim(f'tl.fromTo("#{i}t",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.7,ease:"expo.out"}},{start + 0.2})')
    for k in range(len(rows)):
        t = round(start + 0.9 + per * k, 2)
        EVENTS.append((t, "pop"))
        anim(f'tl.fromTo("#{i}r{k}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.55,ease:"expo.out"}},{t})')
        anim(f'tl.fromTo("#{i}r{k} em",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.45,ease:"back.out(2.2)"}},{round(t + 0.2, 2)})')
    if foot:
        anim(f'tl.fromTo("#{i}f",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.6,ease:"expo.out"}},{round(start + 1.1 + per * len(rows), 2)})')


def calendar(tiles, gap_label, start, dur, bg=None, kicker=None, z=40):
    """Two (or more) date tiles joined by a line that draws, with the gap counted in the middle."""
    i = nid("cl")
    _reg("center", start, dur)
    tl_ = "".join(f'<div class="clt" id="{i}t{k}"><small>{E(m)}</small><b>{E(d)}</b><em>{E(w)}</em></div>' + (
        f'<div class="clline" id="{i}l{k}"><span id="{i}g{k}">{E(gap_label)}</span></div>' if k < len(tiles) - 1 else "")
        for k, (m, d, w) in enumerate(tiles))
    kk = f'<div class="bdk" id="{i}k" style="text-align:center">{E(kicker)}</div>' if kicker else ""
    _stage(i, start, dur, z, bg, f'<div class="clbox">{kk}<div class="clrow">{tl_}</div></div>')
    EVENTS.append((start, "whoosh"))
    if kicker:
        anim(f'tl.fromTo("#{i}k",{{opacity:0}},{{opacity:1,duration:0.5}},{start})')
    for k in range(len(tiles)):
        t = round(start + 0.2 + 1.1 * k, 2)
        EVENTS.append((t, "pop"))
        anim(f'tl.fromTo("#{i}t{k}",{{y:60,rotationX:40,opacity:0}},{{y:0,rotationX:0,opacity:1,duration:0.7,ease:"expo.out"}},{t})')
        if k < len(tiles) - 1:
            anim(f'tl.fromTo("#{i}l{k}",{{scaleX:0}},{{scaleX:1,duration:0.8,ease:"power2.inOut"}},{round(t + 0.5, 2)})')
            anim(f'tl.fromTo("#{i}g{k}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{round(t + 1.1, 2)})')


CSS_V2 = """
.capw{bottom:58px !important}.capb{font-size:36px !important;padding:12px 28px !important;background:rgba(10,10,12,.82) !important}
.v2st{background:radial-gradient(ellipse 90% 80% at 50% 40%,#17171a 0%,#09090b 70%)}
.bdbox{position:absolute;left:50%;top:50%;transform:translate(-50%,-56%);width:1420px}
.bdk{font-family:Inter;font-weight:800;font-size:27px;letter-spacing:8px;color:#FEDE5C}
.bdt{font-family:Anton;font-size:112px;color:#fff;line-height:1.05;margin:14px 0 38px;text-transform:uppercase}
.bdr{display:flex;align-items:center;gap:28px;padding:27px 36px;margin-top:16px;border-radius:20px;background:linear-gradient(90deg,rgba(255,255,255,.09),rgba(255,255,255,.03));
 box-shadow:0 0 0 1px rgba(255,255,255,.08) inset;font-family:Inter;color:#fff}
.bdr b{font-size:46px;font-weight:800;min-width:360px}.bdr span{flex:1;font-size:33px;font-weight:500;color:#c9c9cf}
.bdr em{font-style:normal;font-size:31px;font-weight:900;letter-spacing:2px;padding:10px 22px;border-radius:999px;background:#2a2a2e;color:#fff}
.bdr em.red{background:#E5484D}.bdr em.yellow{background:#FEDE5C;color:#121214}.bdr em.grey{background:#3a3a40;color:#ddd}
.bdbox.five{transform:translate(-50%,-50%)}.bdbox.five .bdt{font-size:92px;margin:8px 0 20px}.bdbox.five .bdr{padding:19px 36px;margin-top:12px}
.bdbox.q{transform:translate(-50%,-52%)}.bdbox.q .bdr{padding:36px 40px;margin-top:24px}.bdbox.q .bdt{font-size:128px;margin:14px 0 44px}
.bdbox.q .bdr b{min-width:96px;color:#FEDE5C;font-family:Anton;font-weight:400;font-size:54px}.bdbox.q .bdr span{font-size:48px;color:#fff;font-weight:700}
.glass{background:linear-gradient(160deg,rgba(24,24,28,.86),rgba(10,10,12,.80))!important;border:1px solid rgba(255,255,255,.10)}
.bdf{margin-top:34px;font-family:Inter;font-size:34px;font-weight:600;color:#e6e6ea}.bdf b{color:#FEDE5C}
.clbox{position:absolute;left:0;right:0;top:50%;transform:translateY(-56%)}
.clrow{display:flex;align-items:center;justify-content:center;gap:0;margin-top:40px;perspective:900px}
.clt{width:330px;border-radius:26px;overflow:hidden;background:#f2f0ea;text-align:center;box-shadow:0 30px 80px rgba(0,0,0,.6);font-family:Inter}
.clt small{display:block;background:#E5484D;color:#fff;font-size:30px;font-weight:900;letter-spacing:6px;padding:14px 0}
.clt b{display:block;font-family:Anton;font-weight:400;font-size:190px;line-height:1.1;color:#121214}
.clt em{display:block;font-style:normal;font-size:34px;font-weight:900;letter-spacing:4px;color:#121214;padding:0 0 22px}
.clline{position:relative;width:300px;height:6px;background:#FEDE5C;transform-origin:0 50%;margin:0 10px}
.clline span{position:absolute;left:50%;top:-74px;transform:translateX(-50%);white-space:nowrap;font-family:Anton;font-size:56px;color:#FEDE5C}"""
CSS_V2 += """
.pcard{position:absolute;border-radius:18px;overflow:hidden;box-shadow:0 40px 100px rgba(0,0,0,.65),0 0 0 1px rgba(255,255,255,.14);transform-style:preserve-3d}
.bgvig{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 40%,rgba(0,0,0,.55) 100%)}
.chap2{position:absolute;inset:0;overflow:hidden;background:radial-gradient(ellipse 80% 70% at 72% 42%,#1d1b13 0%,#0b0b0d 62%,#070708 100%)}
.c2num{position:absolute;right:70px;top:calc(50% - 330px);font-family:Anton;font-size:660px;line-height:1;color:transparent;-webkit-text-stroke:3px rgba(254,222,92,.2)}
.c2box{position:absolute;left:170px;top:50%;transform:translateY(-50%);max-width:1300px}
.c2k{font-family:Inter;font-weight:800;font-size:26px;letter-spacing:10px;color:#FEDE5C}
.c2rule{width:110px;height:4px;background:#FEDE5C;margin:24px 0 30px;transform-origin:0 50%}
.c2box .mask{overflow:hidden;padding-bottom:.04em}
.c2l{font-family:Anton;line-height:1.04;color:#fff;text-transform:uppercase;letter-spacing:1px}
.c2sweep{position:absolute;top:-20%;bottom:-20%;left:0;width:26%;background:linear-gradient(90deg,rgba(254,222,92,0),rgba(254,222,92,.09),rgba(254,222,92,0));transform:skewX(-18deg)}
"""


def window(src, start, dur, z=8, tag=None, media_start=0.0, left=400):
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
        f'<div class="btw" id="{i}w" style="left:{left}px;top:135px;width:1120px;height:630px"><video src="{rel}" {vv}></video>{tg}</div></div>',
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
    if vsum and vsum + 2.6 * nst > span:
        k = (span - 2.6 * nst) / vsum
    st = (span - vsum * k) / nst if nst else 0.0
    STATS.append((c0, round(span, 1), round(vsum, 1), nst, round(st, 1), round(k, 2)))
    t = t0
    for n, (s, o) in enumerate(its):
        vid = s.endswith(".mp4")
        d = round(t1 - t, 2) if n == len(its) - 1 else round((dur_of(s) - o.get("ms", 0.0)) * k if vid else st, 2)
        if vid and "/pr_" in s and not o.get("bleed"):
            WINS.append((s, round(t, 2), d, o.get("ms", 0.0)))   # decided at the end: framed, or full-frame if text sits on it
        elif not vid and lowres(s) and not o.get("bleed"):
            still_card(s, round(t, 2), d, dim=o.get("dim", dim) * 0.5)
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
CSS_EXTRA = CSS_V2 + """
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
seq(5.0, 8.3, [K("wc23_cele"), K("wc23_arms")])
seq(8.3, 14.1, [K("gb_lion")])
L("VIRAT KOHLI · ROHIT SHARMA", "THE SUPERSTARS", 5.3, 2.9)
L("GAUTAM GAMBHIR", "\"NO INDIVIDUAL IS BIGGER THAN THE TEAM\"", 9.6, 4.2)
seq(14.1, 17.7, [K("gb_extra")])
calendar([("MAY", "7", "ROHIT"), ("MAY", "12", "KOHLI")], "5 DAYS", T(17.7), round(T(24.9) - T(17.7), 2), bg=Pp("kohli_walk"),
         kicker="2025 · TWO TEST RETIREMENTS")
seq(24.9, 37.6, [(PR(191), {"bleed": True, "dim": 0.25}), K("gb_quote"), K("gb_card")])
datecard("DECEMBER 2026", "NZ vs INDIA · DRAWN 0-0", T(25.3), 4.6, sub="THE PRESS CONFERENCE AFTER THE SERIES")
L("GAMBHIR · DECEMBER 2026", "ON COMMENTATORS AND THEIR CREDIBILITY", 31.2, 5.0)
seq(37.6, 43.6, [V("ceat_broll_patil"), V("ceat_broll_hall")])
seq(43.6, 53.0, [Pp("bhogle"), Pp("gavaskar")])
head(["THE CEAT AWARDS"], T(38.0), 4.6, side="left", size=110, kicker="AND THEN…", kcolor=Y)
seq(53.0, 55.7, [(PR(205), {"bleed": True, "dim": 0.35})])
head(["WAS GAUTAM", "GAMBHIR RIGHT?"], T(53.2), round(T(55.5) - T(53.2), 2), side="center", size=150, accent=(1,))
board("THE DEBATE", "Three questions", [("01", "Is he ending India's superstar culture?", "?", "yellow"),
      ("02", "Is team-first what India really needs?", "?", "yellow"),
      ("03", "Or is he becoming the problem he wants to fix?", "?", "red")], T(55.6), round(T(71.95) - T(55.6), 2), bg=K("k_hcrowd"), per=4.0, cls="q")
seq(71.7, 83.27, [(K("gg23"), {"lb": True}), K("gg_23c"), (Pp("scg_2019"), {"dim": 0.3})])
vs("KOHLI", "GAMBHIR", T(72.0), 4.5, ltag="THE SUPERSTAR", rtag="THE COACH")
head(["SHOULD THE TEAM BE BIGGER", "THAN ITS SUPERSTARS?"], T(78.4), 4.7, side="center", size=104, accent=(1,))

# CTA 1: subscribe ask, then chapter 1
_t, _d = INSAT("cta1+ch1")
_cs, _cd = piece("cta1+ch1", "cta")[0]
bgm([V("w07_crowd"), V("w07_flags"), K("k_claps")], _t, round(_cs + _cd - _t + 0.3, 2), dim=0.55, blur=6)
subscribe_card(round(_cs + 0.3, 2), round(_cd - 0.4, 2))
chap_at(1, "THE MAN WHO NEVER BELIEVED IN HERO WORSHIP")

# ================================================================= CH 1 · THE PLAYER
seq(83.27, 90.8, [Pp("gg_suit"), Pp("gambhir_still")])
yearcard("2007", T(90.6), round(T(95.6) - T(90.6), 2), sub="T20 WORLD CUP FINAL · INDIA vs PAKISTAN", kicker="JOHANNESBURG")
seq(95.6, 103.5, [V("w07_drive"), V("w07_yuvi"), (V("w07_six"), {"lb": True})])
num("75", T(99.6), 3.8, side="right", size=260, label="GAMBHIR · 54 BALLS · TOP SCORE IN THE FINAL")
seq(103.5, 107.0, [V("w11_wide")])
board("WANKHEDE · 2 APRIL 2011", "Chasing 275", [
    ("SEHWAG", "lbw, second ball of the chase", "0", "red"),
    ("TENDULKAR", "caught behind off Malinga", "18", "red"),
    ("INDIA", "two down, early", "31/2", "grey")], T(107.0), round(T(113.0) - T(107.0), 2))
yearcard("2011", T(103.6), round(T(106.95) - T(103.6), 2), sub="WORLD CUP FINAL · WANKHEDE", kicker="MUMBAI")
seq(113.0, 117.5, [V("w11_close")])
num("97", T(113.4), 3.6, side="right", size=260, label="GAMBHIR · 122 BALLS")
seq(117.5, 125.2, [Pp("dhoni")])
L("MS DHONI · 91*", "THE SIX THAT WON THE WORLD CUP", 117.8, round(T(125.6) - T(117.8) - 0.4, 2))
seq(125.2, 143.0, [Pp("wc2011_trophy"), (V("w11_dhoni"), {"lb": True}), V("w11_walk2"), V("w11_dress")])
L("PLAYER OF THE MATCH", "MS DHONI", 125.6, 3.6)
datecard("2 APRIL 2020", "NINE YEARS LATER", T(138.4), 4.6, sub="THE ANNIVERSARY OF THE FINAL")
seq(143.0, 165.5, [(V("w11_ovation"), {"dim": 0.55, "ms": 1.4}), (Pp("gambhir_still2"), {"dim": 0.4}), (V("w11_back5"), {"dim": 0.55}), V("w11_bat"), V("w11_stance"), V("w11_sanga")])
quote("#WorldCup2011 was won by entire India, entire Indian team & all support staff. High time you hit your obsession for a 'six'.",
      "GAUTAM GAMBHIR · ON TWITTER (NOW X) · 2 APRIL 2020", T(143.2), round(T(155.25) - T(143.2), 2), size=56)
head(["NOT A TWEET.", "A STATEMENT."], T(155.4), round(T(165.35) - T(155.4), 2), side="left", size=120, accent=(1,))
board("2 APRIL 2011 · WANKHEDE", "The team behind the six", [
    ("GAMBHIR", "steadied the chase from 31/2", "97 (122)", "yellow"),
    ("KOHLI", "83-run stand with Gambhir", "35 (49)", "grey"),
    ("DHONI", "promoted himself · finished it", "91* (79)", "yellow"),
    ("ZAHEER · YUVRAJ", "two wickets each with the ball", "2/60 · 2/49", "grey")], T(165.5), round(T(174.9) - T(165.5), 2))
seq(174.9, 178.1, [K("gb_coach")])
seq(178.1, 194.7, [Pp("gg_icc2009"), (Pp("champions23"), {"dim": 0.5}), K("gg_fine")])
L("ICC TEST PLAYER OF THE YEAR", "2009", 178.2, 4.2)
num("2", T(182.4), 3.0, side="center", size=260, label="IPL TITLES AS KKR CAPTAIN · 2012 · 2014")
chips(["vs SHAHID AFRIDI", "vs SHANE WATSON", "vs KAMRAN AKMAL", ("vs VIRAT KOHLI", "yellow")], T(186.0), 8.6, side="left", y=760, gap=1.6)
seq(194.7, 197.4, [(K("gg13"), {"lb": True})])
seq(197.4, 203.6, [Pp("gg_watson_elbow"), Pp("gg_watson_bowden")])
seq(203.6, 215.6, [(Ai("cracked_pitch"), {"dim": 0.4}), (PR(233), {"bleed": True, "dim": 0.4})])
seq(215.6, 230.4, [Pp("sree_media"), (PR(247), {"bleed": True, "dim": 0.4, "ms": 0.6})])
datecard("DELHI · 2008", "BANNED FOR ONE TEST", T(197.4), round(T(203.45) - T(197.4), 2), sub="AFTER ELBOWING SHANE WATSON")
glass("2015 · RANJI TROPHY", ["Delhi vs Bengal", "Gambhir vs Manoj Tiwary", "Both players fined"], T(203.6), 10.0, side="right", badge="!")
glass("2023 · LEGENDS LEAGUE", ["Heated exchange with Sreesanth", "Sreesanth alleged he was called a 'fixer'", "Gambhir never confirmed it"],
      T(215.6), 10.2, side="left", badge="!")
tagpill("CLAIM", T(219.8), 6.0)
seq(230.4, 246.18, [K("gambhir_bite"), (Pp("s_book"), {"dim": 0.35}), (PR(219), {"bleed": True, "dim": 0.4})])
head(["NOT AFRAID TO SPEAK.", "NEVER WITH THE CROWD."], T(230.6), 6.8, side="left", size=96, accent=(1,), kicker="A PATTERN", kcolor=Y)
head(["NO INDIVIDUAL BIGGER", "THAN INDIAN CRICKET"], T(242.9), 3.2, side="center", size=118, accent=(1,))
chap_at(2, "THE SUPERSTAR CULTURE QUESTION")

# ================================================================= CH 2 · SUPERSTAR CULTURE
seq(246.18, 276.5, [(Ai("press_room"), {"dim": 0.35}), PR(48), (Ai("locker"), {"dim": 0.5}), Pp("kohli_kiss"), (K("k_dressing_nb"), {"push": (1.30, 1.24), "focus": "55% 60%"})])
L("INDIAN EXPRESS · IDEA EXCHANGE", "SEPTEMBER 2022", 251.0, 3.4)
quote("Don't create monsters in the dressing room. Indian cricket should be the only monster.",
      "GAUTAM GAMBHIR · 2022 · PARAPHRASED", T(258.8), round(T(264.9) - T(258.8), 2), size=62)
seq(276.5, 294.4, [Pp("wc_arms"), K("wc23_arms2"), K("wc23_bow")])
L("VIRAT KOHLI · 122* (61)", "ASIA CUP 2022 · HIS FIRST T20I HUNDRED", 277.0, 5.0)
board("ASIA CUP 2022 · INDIA vs AFGHANISTAN", "Same match. Two stories.", [
    ("KOHLI", "first T20I hundred · 71st international hundred", "122* (61)", "yellow"),
    ("BHUVNESHWAR", "five wickets in his four overs", "5/4", "yellow"),
    ("RESULT", "India won", "BY 101 RUNS", "grey")], T(294.4), round(T(305.4) - T(294.4), 2), bg=Ai("spotlight_trophy"))
seq(305.4, 314.6, [Pp("helmet_raise"), K("u95_wide")])
head(["DO WE IGNORE THE REST", "OF THE TEAM?"], T(305.6), 3.4, side="center", size=100, accent=(1,))
seq(314.6, 338.7, [Pp("s_trio"), Pp("dhoni_test"), K("wc23_walk"), K("wc23_wave")])
seq(338.7, 341.3, [K("wc23_crowd")])
seq(341.3, 344.9, [K("wc19_ro")])
chips(["BOWLERS", "FIELDERS", ("THE OTHER BATTERS", "yellow")], T(318.6), 4.4, side="left", y=780, gap=0.8)
head(["THE OTHER ANGLE"], T(323.2), 3.4, side="left", size=110, kicker="BUT", kcolor=Y)
chips(["PERFORMANCES", "RECORDS", "CONSISTENCY", ("FAN FOLLOWING", "yellow")], T(326.8), 5.8, side="left", y=780, gap=0.9)
seq(344.9, 387.32, [(Ai("boardroom"), {"dim": 0.4}), (K("pace_a"), {"push": BUG}), (Ai("clipboard"), {"dim": 0.4}), (PR(76), {"bleed": True, "dim": 0.3}),
                    (PR(258), {"bleed": True, "dim": 0.35}), PR(90)])
head(["IS SUPERSTAR CULTURE", "COMPLETELY WRONG?"], T(353.4), 4.2, side="center", size=104, accent=(1,), sub="NOT NECESSARILY")
vs("POPULARITY", "PERFORMANCE", T(357.8), round(T(366.6) - T(357.8), 2), ltag="WHEN THIS DECIDES…", rtag="…INSTEAD OF THIS")
head(["CAN HE FOLLOW IT", "HIMSELF?"], T(382.6), 4.2, side="left", size=120, accent=(1,))
chap_at(3, "THE CONTRADICTION IN GAMBHIR'S OWN CAREER")

# ================================================================= CH 3 · ROTATION 2012
seq(387.32, 419.2, [(Ai("chess_king"), {"dim": 0.35}), K("u95_cap"), PR(104), (Ai("empty_test"), {"dim": 0.4})])
yearcard("2012", T(388.6), 5.4, sub="CB SERIES · AUSTRALIA · THE ROTATION POLICY", kicker="ODIs")
board("2012 · CB SERIES", "Two of three openers per game", [
    ("SACHIN TENDULKAR", "rested in turn", "ROTATED", "grey"),
    ("VIRENDER SEHWAG", "rested in turn", "ROTATED", "grey"),
    ("GAUTAM GAMBHIR", "92 at Adelaide · backed the policy", "92", "yellow")], T(395.0), 9.2, bg=Ai("two_chairs"))
glass("HIS ARGUMENT IN 2012", ["Busy international schedule", "Players have to be rotated", "Depth + chances for others"], T(408.6), 9.0, side="right", badge="✓")
seq(419.2, 461.99, [(Pp("s_pataudi"), {"dim": 0.5}), (K("k_shot_f"), {"push": (1.42, 1.38)}), Pp("kumble_presser"), PR(118), Pp("gg_gill_nets"), Pp("kohli_mic_aus"), PR(132)])
chips([("ROTATION ≠ DISRESPECT", "yellow"), "DROPPING ≠ TEAM-FIRST"], T(422.0), 9.6, side="left", y=760, gap=4.2)
vs("AS A PLAYER", "AS A COACH", T(436.6), 5.2, ltag="DEMAND ACCOUNTABILITY", rtag="DELIVER IT")
chap_at(4, "THE COACH WHO WANTED TO CHANGE INDIAN CRICKET")

# ================================================================= CH 4 · APPOINTMENT
seq(461.99, 469.2, [Pp("gg_gill_test")])
datecard("JULY 2024", "HEAD COACH, INDIA", T(462.2), 5.4, sub="AFTER RAHUL DRAVID")
board("THE DRAVID ERA", "A hard act to follow", [
    ("2023", "ODI World Cup", "FINAL", "grey"),
    ("2023", "World Test Championship", "FINAL", "grey"),
    ("2024", "T20 World Cup", "CHAMPIONS", "yellow")], T(469.2), round(T(478.1) - T(469.2), 2))
seq(478.1, 537.33, [(PR(569), {"bleed": True, "dim": 0.3}), PR(146), (Ai("empty_stands"), {"dim": 0.4}), Pp("virat18"), Pp("roar_2018"), K("edg_raise"),
                    K("edg_roar"), (Ai("phone"), {"dim": 0.35}), Pp("wtc_roar"), K("bgt_team"), PR(160)])
glass("COACHING CV", ["Mentor, LSG · 2022-23", "Mentor, KKR · IPL champions 2024"], T(480.2), 9.0, side="right", badge="★")
chips(["SENIORS", "YOUNGSTERS", "SELECTORS", "BCCI", ("FANS", "yellow")], T(496.8), 6.0, side="left", y=790, gap=0.6)
chips(["ROHIT", "KOHLI", "JADEJA", "ASHWIN", ("THE NEXT GEN", "yellow")], T(515.2), 6.2, side="left", y=790, gap=0.7)
head(["TAKE THE TEAM FORWARD.", "NOT ONE MAN."], T(527.0), 5.6, side="left", size=100, accent=(1,))
chap_at(5, "THE 0-3 SHOCK")

# ================================================================= CH 5 · NZ 0-3
seq(537.33, 545.1, [K("nz24_bowler"), (K("nz24_cele"), {"lb": True})])
datecard("OCTOBER 2024", "NEW ZEALAND IN INDIA", T(537.6), 5.0, sub="BENGALURU · PUNE · MUMBAI")
board("NEW ZEALAND IN INDIA · 2024", "0-3", [
    ("1ST TEST · BENGALURU", "India bowled out for 46 in the first innings", "LOST · 8 WKTS", "red"),
    ("2ND TEST · PUNE", "series gone inside two Tests", "LOST · 113 RUNS", "red"),
    ("3RD TEST · MUMBAI", "chasing 147, all out for 121", "LOST · 25 RUNS", "red")], T(545.1), round(T(556.2) - T(545.1), 2),
    bg=Pp("nz24_out"), foot="India's <b>first home Test series defeat since 2012</b>")
seq(556.2, 622.73, [PR(174), (Pp("s_nz2020"), {"dim": 0.45, "bleed": True}), (K("nz20_bat"), {"push": BUG}), PR(188),
                    (Pp("s_rain"), {"dim": 0.4}), (K("nz20_bat2"), {"push": BUG}), PR(202), Pp("s_mcg_point"), (Pp("bgt_trophy"), {"dim": 0.3}), PR(216)])
chips(["PITCHES?", "TEAM COMBINATION?", "SENIORS' FORM?", ("COACHING APPROACH?", "yellow")], T(556.2), 8.0, side="left", y=780, gap=0.9)
glass("THE REVIEW MEETING", ["Rohit Sharma · Gautam Gambhir · Ajit Agarkar", "Selection, preparation, performance"], T(565.0), 20.0, side="right", badge="i")
tagpill("REPORTEDLY", T(565.0), 20.0)
head(["THE HEAD COACH", "OWNS THE RESULT"], T(607.6), 6.0, side="left", size=110, accent=(1,))
chap_at(6, "AUSTRALIA: WHEN THE OLD GUARD STARTED CRACKING")

# ================================================================= CH 6 · BGT 2024-25
board("BORDER-GAVASKAR TROPHY · 2024-25", "1-3", [
    ("PERTH", "Bumrah leads, Kohli 100*", "WON · 295 RUNS", "yellow"),
    ("ADELAIDE", "pink-ball Test", "LOST · 10 WKTS", "red"),
    ("BRISBANE", "rain", "DRAWN", "grey"),
    ("MELBOURNE", "Boxing Day Test", "LOST · 184 RUNS", "red"),
    ("SYDNEY", "Australia regain the trophy", "LOST · 6 WKTS", "red")], T(622.73), round(T(638.1) - T(622.73), 2), per=1.5, cls="five")
seq(638.1, 653.9, [K("perth_sky"), (K("perth_arms"), {"lb": True}), K("edge_ade"), K("edge_mel"), K("edge_syd")])
L("VIRAT KOHLI · 100*", "PERTH · FIRST TEST", 638.4, 4.0)
num("190", T(645.0), 5.4, side="right", size=240, label="KOHLI'S RUNS IN THE SERIES · AVERAGE 23.75")
seq(653.9, 700.06, [K("edge_walk"), Pp("perth2024"), Pp("s_shush"), K("edge_close"), (Pp("kohli_mic19"), {"dim": 0.3}), PR(230), K("perth_back"), PR(244)])
glass("THE SENIOR CORE", ["Rohit sits out the Sydney Test", "Ashwin retires mid-series", "Kohli's future in question"], T(653.8), 9.6, side="right", badge="!")
tagpill("MEDIA REPORTS", T(676.4), 12.0)
head(["WHAT NEXT FOR", "VIRAT KOHLI?"], T(691.4), 8.0, side="center", size=150, accent=(1,))

# CTA 2: follow, then chapter 7
_t, _d = INSAT("cta2+ch7")
_cs, _cd = piece("cta2+ch7", "cta")[0]
bgm([V("w07_crowd6")], _t, round(_cs + _cd - _t + 0.3, 2), dim=0.55, blur=6)
subscribe_card(round(_cs + 0.2, 2), round(_cd - 0.3, 2))
chap_at(7, "THE KOHLI RETIREMENT MYSTERY")

# ================================================================= CH 7 · KOHLI
seq(700.06, 829.16, [Pp("ring_kiss"), K("adl_bat1"), K("edg_cele"), K("edg_bat"), K("edg_bat2"), K("edg_drive"), K("bgt_trophy_v"), Pp("wc_kneel"), PR(289),
                     K("edg_look"), PR(300), PR(303), Pp("sarandeep_kohli"), K("edg_walk"), K("edg_field"), (PR(314), {"ms": 0.6}), K("edg_alone"), PR(317), Pp("wc_roar"), PR(331),
                     K("bgt_cele"), K("bgt_paine"), PR(328), Pp("paine"), K("perth_bat"), K("ade20_starc"), PR(342), PR(345), PR(359)])
chips(["NO FAREWELL SERIES", "NO FAREWELL TEST", ("NO STADIUM GOODBYE", "yellow")], T(700.6), 8.8, side="left", y=790, gap=1.6)
datecard("12 MAY 2025", "KOHLI QUITS TEST CRICKET", T(709.6), round(T(715.8) - T(709.6) - 0.1, 2))
num("123", T(715.8), round(T(720.0) - T(715.8), 2), side="left", size=220, label="TESTS")
num("9,230", T(717.4), round(T(720.0) - T(717.4), 2), side="center", size=200, label="RUNS")
num("30", T(718.8), round(T(720.0) - T(718.8), 2), side="right", size=220, label="HUNDREDS")
vs("68", "40", T(720.0), round(min(7.0, T(727.0) - T(720.0) - 0.1), 2), ltag="TESTS AS CAPTAIN", rtag="WINS")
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
seq(829.16, 893.98, [V("ct_hand"), V("ct_trophy"), K("ade20_bowled_c"), K("u95_ump"), K("u95_head"), PR(356), K("u95_back"), K("u95_bat"),
                     K("u95_bat2"), PR(370), K("u95_drive"), K("u95_close"), K("u95_crease"), PR(384), PR(398), PR(79)])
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
head(["IT'S NOT JUST A SPORT.", "IT'S A BUSINESS."], T(894.4), round(T(904.4) - T(894.4) - 0.1, 2), side="center", size=110, accent=(1,))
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
gbite(V("pb_utna"), "g_utna", "GAUTAM GAMBHIR", "PRESS CONFERENCE · DEC 2026 · TRANSLATED", [(0.0, 1.5, "\"Only say *as much as you can take*.\"")])
seq(1062.66, 1088.19, [PR(608), PR(93), PR(622), PR(107), PR(636), PR(121), V("ct_jump")])
head(["THEN CAME", "THE CEAT AWARDS"], T(1072.4), 5.4, side="left", size=120, accent=(1,))
glass("NO NAMES TAKEN", ["Widely read as a reply", "to former players and commentators"], T(1063.2), 8.6, side="right", badge="i")
gbite(V("ceat_clip1_shreyas"), "c_harsha", "HARSHA BHOGLE", "CEAT CRICKET RATING AWARDS", [(0.0, 5.1, "\"Shreyas knows how to hold the bat. *He knows how to hold the mic.*\"")], vertical=True)
seq(1088.19, 1095.73, [PR(55), PR(69), PR(135)])
gbite(V("ceat_clip3_goenka"), "c_goenka", "HARSH GOENKA", "INTRODUCING SUNIL GAVASKAR", [(0.0, 5.4, "\"…he's also known as the *resident Indian*.\"")], vertical=True)
seq(1095.73, 1101.17, [PR(83), PR(97)])
gbite(V("ceat_clip4_gavaskar_hd"), "c_gavaskar", "SUNIL GAVASKAR", "CEAT CRICKET RATING AWARDS", [(0.0, 3.4, "\"*Be happy.* Don't be serious.\"")], vertical=True)
seq(1101.17, 1145.71, [PR(111), PR(125), PR(139), V("w11_msd_in"), PR(153), PR(167), (Ai("tv_wall"), {"dim": 0.4}), PR(195), PR(209), V("w11_fan"), PR(237), PR(251), PR(265)])
glass("SANDEEP PATIL · FORMER CHIEF SELECTOR", ["A pointed remark on the drawn series"], T(1099.7), round(T(1104.8) - T(1099.7) - 0.1, 2), side="right", badge="i")
head(["NOBODY NAMED HIM.", "EVERYBODY KNEW."], T(1104.8), 5.6, side="center", size=120, accent=(1,))
vs("COACH'S RIGHT", "CRITICS' RIGHT", T(1120.4), 9.6, ltag="TO DEFEND HIS CALLS", rtag="TO ASK QUESTIONS")
head(["CRITICISM IS NOT ALWAYS AN ATTACK.", "DISAGREEMENT IS NOT DISRESPECT."], T(1131.0), round(T(1139.4) - T(1131.0) - 0.1, 2), side="center", size=84, accent=(1,))
head(["IF THE COACH CAN'T", "HANDLE CRITICISM…"], T(1139.4), 5.8, side="left", size=110, accent=(1,))
chap_at(11, "THE OTHER SIDE: GAMBHIR CAN WIN TOO")

# ================================================================= CH 11 · TROPHIES
seq(1145.71, 1227.38, [V("ct_a"), V("ct_gill"), V("ct_fire"), (V("ct_lift"), {"lb": True}), V("ct_d"), V("t26_team"), (V("t26_lift"), {"lb": True}),
                       V("t26_photo"), V("t26_fire"), PR(279), V("w07_fifty"), V("w07_75"),
                       (V("w07_helmet"), {"lb": True}), S("t20_catch"), S("t20_hug"), S("t20_lap"), V("t26_hardik"), (V("t26_final"), {"lb": True}), PR(293), PR(149)])
datecard("MARCH 2025", "CHAMPIONS TROPHY", T(1153.2), 5.6, sub="BEAT NEW ZEALAND IN THE FINAL")
datecard("SEPTEMBER 2025", "ASIA CUP", T(1159.0), round(T(1164.6) - T(1159.0) - 0.1, 2), sub="BEAT PAKISTAN IN THE FINAL")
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
head(["HIS BASIC POINT", "IS NOT WRONG"], T(1239.0), round(min(7.6, T(1246.6) - T(1239.0) - 0.1), 2), side="left", size=120, accent=(1,), kicker="MY VIEW", kcolor=Y)
chips(["KOHLI", "ROHIT", "DHONI", "A YOUNGSTER", ("PERFORMANCE FIRST", "yellow")], T(1246.6), round(min(9.4, T(1256.2) - T(1246.6) - 0.1), 2), side="left", y=790, gap=1.0)
head(["BUT IT GETS", "COMPLICATED"], T(1256.2), round(min(3.6, T(1260.0) - T(1256.2) - 0.1), 2), side="center", size=130, accent=(1,))
glass("TEAM-FIRST NEEDS", ["An accountable coach", "Clarity for players", "Consistent selection", "Criticism weighed, not taken personally",
                           "Trust in the dressing room"], T(1260.0), round(min(27.4, T(1294.8) - T(1260.0) - 0.1), 2), side="right", badge="✓")
chips([("SELECTION?", "red"), ("COMMUNICATION?", "red"), ("DRESSING ROOM?", "red"), ("ACCOUNTABILITY?", "red")], T(1294.8), round(min(16.0, T(1311.4) - T(1294.8) - 0.1), 2), side="left", y=790, gap=2.2)
head(["RIGHT ABOUT THE PROBLEM.", "THE SOLUTION?"], T(1311.4), 5.4, side="center", size=110, accent=(1,))
chap_at("end", "RIGHT ABOUT THE PROBLEM, BUT CAN HE BECOME THE SOLUTION?")

# ================================================================= ENDING
seq(1316.93, 1422.73, [PR(461), (V("w07_h"), {"lb": True}), V("w07_a"), PR(475), V("w07_b"), V("w07_c"), PR(489), V("w07_d"), V("w07_e"),
                       PR(503), V("w07_f"), V("w07_g"), PR(517), V("w07_j"), V("w11_a"), PR(531), (V("w11_d"), {"lb": True}), V("w11_e"),
                       PR(545), V("w11_f"), S("t20_misbah"), PR(559), S("t20_scoop"), K("edge_bri"), PR(573), PR(587), PR(601), PR(615), PR(629), PR(527), PR(541)])
vs("KOHLI", "GAMBHIR", T(1317.0), round(T(1321.2) - T(1317.0) - 0.1, 2), ltag="TOO EASY TO MAKE IT…", rtag="…JUST THIS")
chips(["PLAYERS", "COACH", "CAPTAIN", "SELECTORS", ("BCCI · MEDIA · BROADCASTERS · FANS", "yellow")], T(1321.2), 12.0, side="left", y=790, gap=1.6)
head(["SHOULD ANY INDIVIDUAL BE", "BIGGER THAN THE TEAM?"], T(1339.0), 6.0, side="center", size=100, accent=(1,))
head(["NO."], T(1345.2), 3.4, side="center", size=300)
head(["SUPERSTARS MAKE INDIAN CRICKET BIGGER.", "INDIAN CRICKET IS BIGGER THAN THEM."], T(1355.4), 12.4, side="center", size=78, accent=(1,))
glass("THE REAL TEST", ["Superstars held accountable", "Young players valued", "A coach answerable for his calls"], T(1372.2), round(T(1387.6) - T(1372.2) - 0.1, 2), side="right", badge="★")
head(["RIGHT ABOUT THE PROBLEM.", "CAN HE BE THE SOLUTION?"], T(1387.6), 7.0, side="center", size=110, accent=(1,))
glass("IN THE END", ["No player is bigger than Indian cricket", "No coach is bigger than Indian cricket", "No controversy is bigger than the game"],
      T(1410.4), 12.0, side="center", badge="★")

# CTA 3 (one-word comment) + CTA 4 (next video) + end screen
_t, _d = INSAT("cta3+cta4")
_c4 = piece("cta3+cta4", "cta")[1][0]
comment_card(_t, round(_c4 - _t, 2))
end_screen(_c4, round(TOTAL - _c4, 2), Pp("next_kohli"))

# ---------------------------------------------------------------- captions (every VO line; skipped under quote cards)
exec(open(os.path.join(HERE, "captions_p1.py")).read())
_CAPS = [(T(c), t) for c, t in CAPS_P1]
for _k, (_s, _tx) in enumerate(_CAPS):
    _e = _CAPS[_k + 1][0] if _k + 1 < len(_CAPS) else _s + 4.0
    _e = min(_e - 0.08, _s + 6.0)
    if _e - _s < 0.5 or any(a < _s + 0.3 and b > _s + 0.3 for a, b in QUOTES):
        continue
    cap(_tx, round(_s, 2), round(_e - _s, 2))
emit_cards()
_S = sorted(SIDES)   # text overlays that collide after a recut: report them so they get trimmed
for _a, _b in zip(_S, _S[1:]):
    if _a[1] > _b[0] + 0.15:
        print("TEXT OVERLAP", round(_a[0], 2), round(_a[1], 2), _a[2], "|", round(_b[0], 2), round(_b[1], 2), _b[2], "| film lines", _a[3:], _b[3:])
print("SEQ c0 / span / clips / stills / still_len / clip_k")
for _s in STATS:
    flag = "  <-- LONG STILLS" if _s[4] > 7.5 else ("  <-- CLIPS SQUEEZED" if _s[5] < 0.75 else ("  <-- SHORT (freeze)" if _s[3] == 0 and _s[2] < _s[1] - 0.3 else ""))
    print(" ", _s, flag)
