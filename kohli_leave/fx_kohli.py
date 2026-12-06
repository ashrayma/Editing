# Components made for "Why Did Virat Kohli REALLY Leave?" (inserted into gen.py by make_gen.py, after fx_new.py).
# Typewriter date, 1:30 clock, hard black cut, suspect case files, CLAIM / REPORTEDLY tags, a 2014-2026 timeline bar,
# a press-release sheet, four faces with "?", the NZ 2020 red X, colour grades, pattern interrupts and the end screen.

GREY = "#9a9aa0"


def black(start, dur, z=95):
    """Hard cut to black (covers everything, captions included)."""
    i = nid("bk")
    COVER.append((start, start + dur))
    EVENTS.append((start, "cut"))
    add(f'<div id="{i}" class="clip" data-start="{start}" data-duration="{dur}" style="position:absolute;inset:0;background:#000;z-index:{z}"></div>',
        start, dur, z)


def typer(text, start, dur, sub=None, z=50, size=190):
    """Typewriter date: one character at a time, each with a key click."""
    i = nid("ty")
    chars = "".join(f'<span id="{i}c{k}" style="opacity:0">{"&nbsp;" if c == " " else E(c)}</span>' for k, c in enumerate(text))
    s = f'<div class="tysub" id="{i}s">{E(sub)}</div>' if sub else ""
    add(f'<div id="{i}" class="typer clip" data-start="{start}" data-duration="{dur}" style="z-index:{z};font-size:{size}px">'
        f'<div class="tyt">{chars}<b class="tycur" id="{i}k">|</b></div>{s}</div>', start, dur, z)
    per = 0.11
    for k, c in enumerate(text):
        t = round(start + 0.15 + per * k, 2)
        anim(f'tl.set("#{i}c{k}",{{opacity:1}},{t})')
        if c != " ":
            EVENTS.append((t, "key"))
    anim(f'tl.to("#{i}k",{{opacity:0,duration:0.05,yoyo:true,repeat:{int(dur * 3)},repeatDelay:0.12}},{start})')
    if sub:
        anim(f'tl.fromTo("#{i}s",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.5}},{round(start + 0.3 + per * len(text), 2)})')
    out_(i, start, dur, 0.2)


def clock(start, dur, big="1:30", label="HOURS BEFORE THE SELECTION MEETING", z=50):
    """A ring that sweeps like a stopwatch around a big '1:30'."""
    i = nid("ck")
    COVER.append((start, start + dur))
    EVENTS.append((start, "tick"))
    r = 300
    add(f'<div id="{i}" class="clock clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<svg viewBox="0 0 {W} {H}" class="rmsvg"><circle cx="{W / 2}" cy="470" r="{r}" class="ckbg"/>'
        f'<circle id="{i}r" cx="{W / 2}" cy="470" r="{r}" class="ckring" transform="rotate(-90 {W / 2} 470)"/>'
        f'<line id="{i}h" x1="{W / 2}" y1="470" x2="{W / 2}" y2="{470 - r + 40}" class="ckhand"/></svg>'
        f'<div class="cknum" id="{i}n">{E(big)}</div><div class="cklab" id="{i}l">{E(label)}</div></div>', start, dur, z)
    c = round(2 * 3.14159 * r)
    anim(f'tl.fromTo("#{i}",{{opacity:0,scale:1.06}},{{opacity:1,scale:1,duration:0.35,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}r",{{strokeDasharray:{c},strokeDashoffset:{c}}},{{strokeDashoffset:{round(c * 0.25)},duration:{max(0.8, dur - 0.4)},ease:"none"}},{start})')
    anim(f'tl.fromTo("#{i}h",{{rotation:0,svgOrigin:"{W / 2} 470"}},{{rotation:270,svgOrigin:"{W / 2} 470",duration:{max(0.8, dur - 0.4)},ease:"none"}},{start})')
    anim(f'tl.fromTo("#{i}n",{{scale:1.3,opacity:0}},{{scale:1,opacity:1,duration:0.5,ease:"expo.out"}},{start + 0.1})')
    anim(f'tl.fromTo("#{i}l",{{opacity:0}},{{opacity:1,duration:0.4}},{start + 0.5})')
    for k in range(int(dur / 0.5)):
        EVENTS.append((round(start + 0.5 * (k + 1), 2), "tick"))


def tagpill(kind, start, dur, z=88):
    """CLAIM (yellow) / REPORTEDLY (grey) tag, top-right."""
    i = nid("tg")
    col, ink = (Y, INK) if kind == "CLAIM" else (GREY, "#0c0c0d")
    note = "UNVERIFIED · NOT AN OFFICIAL FINDING" if kind == "CLAIM" else "MEDIA REPORTS · NOT CONFIRMED"
    add(f'<div id="{i}" class="tagp clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<b style="background:{col};color:{ink}">{E(kind)}</b><em>{note}</em></div>', start, dur, z)
    EVENTS.append((start, "stamp"))
    anim(f'tl.fromTo("#{i}",{{x:60,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"expo.out"}},{start})')
    out_(i, start, dur, 0.25)


TB0, TB1, TBX0, TBX1 = 2014, 2026, 520, 1400


def tbar(year, start, dur, frm=None, z=87):
    """Thin 2014-2026 timeline at the top; the fill runs from the last chapter's year to this one."""
    i = nid("tb")
    px = lambda y: round(TBX0 + (TBX1 - TBX0) * (y - TB0) / (TB1 - TB0), 1)  # noqa: E731
    frm = year if frm is None else frm
    ticks = "".join(f'<i style="left:{px(y) - TBX0}px" class="{"on" if y == year else ""}"><span>{"" if (y - TB0) % 2 and y != year else y}</span></i>'
                    for y in range(TB0, TB1 + 1))
    add(f'<div id="{i}" class="tbar clip" data-start="{start}" data-duration="{dur}" style="left:{TBX0}px;width:{TBX1 - TBX0}px;z-index:{z}">'
        f'<div class="tbline"></div><div class="tbfill" id="{i}f"></div>{ticks}<div class="tbdot" id="{i}d"></div></div>', start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}f",{{width:{px(frm) - TBX0}}},{{width:{px(year) - TBX0},duration:1.0,ease:"power2.inOut"}},{start + 0.3})')
    anim(f'tl.fromTo("#{i}d",{{x:{px(frm) - TBX0}}},{{x:{px(year) - TBX0},duration:1.0,ease:"power2.inOut"}},{start + 0.3})')
    EVENTS.append((start + 0.3, "whoosh"))
    out_(i, start, dur, 0.3)


def suspect(numtxt, name, lines, src, start, dur, label="SUSPECT", z=40, media_start=0.0, stampc=None):
    """Case file: photo (or clip) clipped to a manila folder, a red SUSPECT #n stamp, name and two short lines."""
    i = nid("sf")
    COVER.append((start, start + dur))
    EVENTS.append((start, "paper"))
    EVENTS.append((start + 0.9, "stamp"))
    rel = use(src)
    if src.endswith(".mp4"):
        check_len(src, media_start, dur)
        m = (f'<video src="{rel}" muted playsinline data-start="{start}" data-duration="{dur}" data-media-start="{media_start}" '
             f'class="cover"></video>')
    else:
        m = f'<img src="{rel}" class="cover" style="object-position:50% 30%">'
    rows = "".join(f'<div class="sfr" id="{i}r{k}"><span></span>{E(t)}</div>' for k, t in enumerate(lines))
    add(f'<div id="{i}" class="sfile clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<div class="sfold" id="{i}p"><div class="sftab">CASE FILE · WHY KOHLI LEFT</div>'
        f'<div class="sfph" id="{i}m">{m}<div class="sfclip"></div></div>'
        f'<div class="sfbody"><div class="sfst" id="{i}s" style="color:{stampc or RED};border-color:{stampc or RED}">{E(label)} {E(numtxt)}</div>'
        f'<div class="sfname" id="{i}n">{E(name)}</div>{rows}</div></div></div>', start, dur, z)
    anim(f'tl.fromTo("#{i}p",{{y:900,rotation:-8}},{{y:0,rotation:-1.5,duration:0.8,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}m",{{x:-40,opacity:0,rotation:-6}},{{x:0,opacity:1,rotation:-3,duration:0.6,ease:"expo.out"}},{start + 0.35})')
    anim(f'tl.fromTo("#{i}s",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"power4.in"}},{start + 0.75})')
    anim(f'tl.fromTo("#{i}n",{{yPercent:100,opacity:0}},{{yPercent:0,opacity:1,duration:0.6,ease:"expo.out"}},{start + 1.05})')
    for k in range(len(lines)):
        anim(f'tl.fromTo("#{i}r{k}",{{x:-20,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"expo.out"}},{round(start + 1.5 + 0.5 * k, 2)})')
    anim(f'tl.to("#{i}p",{{y:-900,rotation:4,duration:0.45,ease:"power2.in"}},{round(start + dur - 0.45, 2)})')


def release(header, last, start, dur, t_last, z=36, note=None):
    """Press-release sheet: grey body lines, then the last line slides in and gets a yellow marker."""
    i = nid("pr")
    COVER.append((start, start + dur))
    EVENTS.append((start, "paper"))
    EVENTS.append((t_last + 0.4, "scratch"))
    body = "".join(f'<i style="width:{w}%"></i>' for w in (96, 88, 93, 72, 90, 60))
    n = f'<div class="prnote">{E(note)}</div>' if note else ""
    add(f'<div id="{i}" class="prel clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<div class="prsheet" id="{i}p"><div class="prh">{E(header)}</div><div class="prb">{body}</div>'
        f'<div class="prlast" id="{i}l"><span class="prmark" id="{i}m"></span><span class="prt">{E(last)}</span></div></div>{n}</div>', start, dur, z)
    anim(f'tl.fromTo("#{i}p",{{y:700,rotation:5}},{{y:0,rotation:-1,duration:0.8,ease:"expo.out"}},{start})')
    anim(f'tl.fromTo("#{i}p",{{scale:1}},{{scale:1.1,transformOrigin:"50% 85%",duration:1.2,ease:"power2.inOut"}},{t_last})')
    anim(f'tl.fromTo("#{i}l",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.5,ease:"expo.out"}},{t_last})')
    anim(f'tl.fromTo("#{i}m",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"power2.out"}},{t_last + 0.4})')
    out_(i, start, dur, 0.3)


def faces4(items, start, dur, times=None, z=40):
    """Four people in a row, each with a yellow '?' under the face (never over it)."""
    i = nid("f4")
    COVER.append((start, start + dur))
    tiles = []
    for k, (src, name) in enumerate(items):
        tiles.append(f'<div class="f4t" id="{i}t{k}"><div class="f4p"><img src="{use(src)}" class="cover" style="object-position:50% 25%"></div>'
                     f'<div class="f4n">{E(name)}</div><div class="f4q" id="{i}q{k}">?</div></div>')
    add(f'<div id="{i}" class="faces4 clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">{"".join(tiles)}</div>', start, dur, z)
    times = times or [round(start + 0.15 + 0.5 * k, 2) for k in range(len(items))]
    for k, t in enumerate(times):
        EVENTS.append((t, "pop"))
        anim(f'tl.fromTo("#{i}t{k}",{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.55,ease:"expo.out"}},{t})')
        anim(f'tl.fromTo("#{i}q{k}",{{scale:0,rotation:-30}},{{scale:1,rotation:0,duration:0.5,ease:"back.out(3)"}},{round(t + 0.3, 2)})')
    out_(i, start, dur, 0.3)


def redx(top, mid, sub, start, dur, t_x, z=38, callback=False):
    """NZ 2020 scoreline that gets a red X drawn over it (the 'remember this' marker, reused as the callback)."""
    i = nid("rx")
    COVER.append((start, start + dur))
    k = '<div class="rxk">REMEMBER THIS</div>' if not callback else '<div class="rxk" style="color:#FEDE5C">THE CALLBACK</div>'
    add(f'<div id="{i}" class="redx clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">{k}'
        f'<div class="rxt" id="{i}a">{E(top)}</div><div class="rxm" id="{i}b">{E(mid)}</div><div class="rxs" id="{i}c">{E(sub)}</div>'
        f'<svg viewBox="0 0 {W} {H}" class="rmsvg"><path id="{i}x1" d="M640,300 L1280,760" class="rxl"/><path id="{i}x2" d="M1280,300 L640,760" class="rxl"/></svg></div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}a",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5}},{start + 0.05})')
    anim(f'tl.fromTo("#{i}b",{{scale:1.3,opacity:0}},{{scale:1,opacity:1,duration:0.55,ease:"expo.out"}},{start + 0.2})')
    anim(f'tl.fromTo("#{i}c",{{opacity:0}},{{opacity:1,duration:0.4}},{start + 0.6})')
    for p, t in (("x1", t_x), ("x2", t_x + 0.25)):
        anim(f'tl.set("#{i}{p}",{{strokeDasharray:800,strokeDashoffset:800}},{start})')
        anim(f'tl.to("#{i}{p}",{{strokeDashoffset:0,duration:0.25,ease:"power3.out"}},{round(t, 2)})')
        EVENTS.append((round(t, 2), "slam"))
    out_(i, start, dur, 0.3)


def grade(start, dur, tone, z=12):
    """Colour grade over full-frame media: golden era warm, the fall cold, the sting night-vision."""
    i = nid("gr")
    add(f'<div id="{i}" class="grade g{tone} clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}"></div>', start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.8}},{start})')
    out_(i, start, dur, 0.8)


def interrupt(text, start, dur=0.9, z=92, sub=None):
    """Pattern interrupt: yellow flash card with one black word, record-scratch."""
    i = nid("pi")
    COVER.append((start, start + dur))
    EVENTS.append((start, "scratch"))
    s = f'<div class="pis">{E(sub)}</div>' if sub else ""
    add(f'<div id="{i}" class="pint clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}"><div class="pit" id="{i}t">{E(text)}</div>{s}</div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}t",{{scale:1.6}},{{scale:1,duration:0.3,ease:"power4.out"}},{start})')
    anim(f'tl.fromTo("#{i}",{{x:-12}},{{x:0,duration:0.06,repeat:3,yoyo:true}},{start})')


def tvcard(src, start, dur, side="right", label=None, sub=None, media_start=0.0, z=22):
    """Low-res press-conference footage shown small, inside a TV-style frame with scanlines (never blown up)."""
    i = nid("tv")
    COVER.append((start, start + dur))
    EVENTS.append((start, "whoosh"))
    check_len(src, media_start, dur)
    cw, ch = 760, 428
    cx = {"right": W * 0.68, "left": W * 0.32, "center": W / 2}[side]
    t = (f'<div class="tvl" id="{i}t"><b>{E(label)}</b>' + (f'<em>{E(sub)}</em>' if sub else "") + "</div>") if label else ""
    add(f'<div id="{i}" class="tvc clip" data-start="{start}" data-duration="{dur}" style="left:{cx - cw / 2:.0f}px;top:{H * 0.42 - ch / 2:.0f}px;'
        f'width:{cw}px;height:{ch}px;z-index:{z}"><div class="tvin"><video src="{use(src)}" muted playsinline data-start="{start}" data-duration="{dur}" '
        f'data-media-start="{media_start}" class="cover"></video><div class="tvscan"></div><div class="tvrec">● REC</div></div>{t}</div>', start, dur, z)
    d = -1 if side == "left" else 1
    anim(f'tl.fromTo("#{i}",{{x:{d * 700},rotationY:{-d * 14},opacity:0}},{{x:0,rotationY:0,opacity:1,duration:0.8,ease:"expo.out"}},{start})')
    if label:
        anim(f'tl.fromTo("#{i}t",{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.5}},{start + 0.4})')
    anim(f'tl.to("#{i}",{{x:{d * 500},opacity:0,duration:0.4,ease:"power2.in"}},{round(start + dur - 0.4, 2)})')


def endk(start, dur, t_next, next_src, z=80):
    """End screen: WHO? + the four options, a one-word comment prompt, then the 'Why Kohli Cried After 82' tile."""
    i = nid("en")
    COVER.append((start, start + dur))
    EVENTS.append((start, "swell"))
    opts = ["KUMBLE", "GANGULY", "GAMBHIR", "THE SYSTEM"]
    o = "".join(f'<span id="{i}o{k}">{E(t)}</span>' for k, t in enumerate(opts))
    add(f'<div id="{i}" class="stage clip endk" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<div class="ekq" id="{i}q">WHO?</div><div class="eko">{o}</div>'
        f'<div class="ecom" id="{i}c"><span class="eav"></span><span class="etype">Comment ONE word…</span></div>'
        f'<div class="eknext" id="{i}n"><div class="eknimg"><img src="{use(next_src)}" class="cover"><div class="aitag">AI-GENERATED</div></div>'
        f'<div class="ekntx"><em>WATCH NEXT</em><b>Why Kohli Cried<br>After 82</b></div></div>'
        f'<div class="ekslot" id="{i}s">SUBSCRIBE</div>'
        f'<div class="elogo" id="{i}l"><img src="media/logo.png" width="520" height="122" style="width:520px;height:122px;display:block"></div></div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.4}},{start})')
    anim(f'tl.fromTo("#{i}q",{{scale:1.5,opacity:0}},{{scale:1,opacity:1,duration:0.6,ease:"expo.out"}},{start + 0.1})')
    for k in range(4):
        anim(f'tl.fromTo("#{i}o{k}",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.45,ease:"back.out(2)"}},{round(start + 0.6 + 0.45 * k, 2)})')
        EVENTS.append((round(start + 0.6 + 0.45 * k, 2), "pop"))
    anim(f'tl.fromTo("#{i}c",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{start + 2.6})')
    # the end-screen layout: the question shrinks up, the next-video tile and a subscribe slot take the frame
    anim(f'tl.to("#{i}q",{{y:-140,scale:0.45,duration:0.8,ease:"expo.inOut"}},{t_next})')
    anim(f'tl.to(".eko,#{i}c",{{y:-330,scale:0.75,opacity:0.0,duration:0.6,ease:"expo.inOut"}},{t_next})')
    anim(f'tl.fromTo("#{i}n",{{x:600,opacity:0}},{{x:0,opacity:1,duration:0.8,ease:"expo.out"}},{t_next + 0.3})')
    anim(f'tl.fromTo("#{i}s",{{x:-600,opacity:0}},{{x:0,opacity:1,duration:0.8,ease:"expo.out"}},{t_next + 0.4})')
    anim(f'tl.fromTo("#{i}l",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:1.0,ease:"expo.inOut"}},{t_next + 0.8})')
    EVENTS.append((t_next, "whoosh"))


def bg(src, start, dur, media_start=0.0, dim=0.5, blur=0, gray=0.0, tint=None, z=6, focus="50% 40%", push=(1.1, 1.0), quiet=True):
    """Footage behind text (the 82-video look): full frame, darkened, optionally desaturated / blurred, with a vignette.
    Close-ups with a crest or a channel bug always go in blurred."""
    i = nid("bg")
    COVER.append((start, start + dur))
    rel = use(src)
    video = src.endswith(".mp4")
    if video:
        check_len(src, media_start, dur)
    if not quiet:
        EVENTS.append((start, "cut"))
    f = f"brightness({round(1 - dim, 2)}) contrast(1.08)" + (f" grayscale({gray})" if gray else "") + (f" blur({blur}px)" if blur else "")
    st = f'style="object-position:{focus};filter:{f}"'
    inner = (f'<video id="{i}m" src="{rel}" muted playsinline data-start="{start}" data-duration="{dur}" data-media-start="{media_start}" class="cover" {st}></video>'
             if video else f'<img id="{i}m" src="{rel}" class="cover" {st}>')
    t = f'<div class="full" style="background:{tint};mix-blend-mode:multiply"></div>' if tint else ""
    add(f'<div id="{i}" class="full clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">{inner}{t}<div class="bgvig"></div></div>',
        start, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.2}},{start})')
    anim(f'tl.fromTo("#{i}m",{{scale:{push[0]}}},{{scale:{push[1]},duration:{dur},ease:"none"}},{start})')
    out_(i, start, dur, 0.2)
    return i


def bgm(items, t0, dur, **kw):
    """Back-to-back bg() shots filling [t0, t0+dur]; each clip gets time in proportion to its own length."""
    import subprocess
    items = [(x, 0.0) if isinstance(x, str) else x for x in items]
    lens = []
    for src, ms in items:
        if src not in _DUR:
            _DUR[src] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                              os.path.join(HERE, src)], capture_output=True, text=True).stdout.strip())
        lens.append(_DUR[src] - ms)
    k = dur / sum(lens)
    t = t0
    for n, ((src, ms), L) in enumerate(zip(items, lens)):
        d = round(dur - (t - t0), 2) if n == len(items) - 1 else round(L * k, 2)
        bg(src, round(t, 2), d, media_start=ms, quiet=n == 0 and kw.get("quiet", True), **{a: v for a, v in kw.items() if a != "quiet"})
        t += d


def cold(src, start, dur, lines, z=70):
    """Cold open: slow-motion footage, graded, the title slams in at 1 s, hard cut to black at the end."""
    i = nid("co")
    COVER.append((start, start + dur))
    check_len(src, 0.0, dur)
    t = "".join(f'<div class="coln" id="{i}l{k}"{" style=color:" + Y if k == len(lines) - 1 else ""}>{E(x)}</div>' for k, x in enumerate(lines))
    add(f'<div id="{i}" class="full clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">'
        f'<video id="{i}m" src="{use(src)}" muted playsinline data-start="{start}" data-duration="{dur}" data-media-start="0" class="cover" '
        f'style="object-position:50% 0%;filter:brightness(.8) contrast(1.12) saturate(.75)"></video><div class="bgvig"></div>'
        f'<div class="coldt">{t}</div></div>', start, dur, z)
    anim(f'tl.fromTo("#{i}m",{{scale:1.06,transformOrigin:"50% 0%"}},{{scale:1.0,duration:{dur},ease:"none"}},{start})')
    for k in range(len(lines)):
        tk = round(start + 1.0 + 0.35 * k, 2)
        anim(f'tl.fromTo("#{i}l{k}",{{scale:1.6,opacity:0,filter:"blur(12px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:0.45,ease:"expo.out"}},{tk})')
        EVENTS.append((tk, "slam" if k == len(lines) - 1 else "tick"))
    EVENTS.append((round(start + dur, 2), "boom"))
    return i


def _btwin(bt):
    w, h = bt.get("win", (1120, 630))
    if w > 1120:
        w, h = 1120, 630
    return f"left:{(1920 - w) // 2}px;top:{92 + (630 - h) // 2}px;width:{w}px;height:{h}px"


def bite(bt, z=60):
    """The speaker in their own voice: video-call window over a blurred copy of the shot, name label, subtitles.
    Times come from bites.BITES; the window covers the whole gap (and the muted line it replaces)."""
    from bites import PAD
    order = sorted(BEAT, key=lambda k: BEAT[k][0])
    nxt = order[order.index(bt.get("replaces") or bt["after"]) + 1]
    t0 = round(BEAT[bt["after"]][1] + 0.05, 2)
    t1 = round(BEAT[nxt][0] - 0.05, 2)
    v0 = round(BEAT[bt["after"]][1] + PAD, 2)
    i = nid("bt")
    COVER.append((t0, t1))
    EVENTS.append((t0, "cut"))
    dur = round(t1 - t0, 2)
    src, bsrc = C + bt["id"] + ".mp4", C + bt["id"] + "_bg.mp4"
    ms = round(max(0.0, t0 - v0), 2)
    check_len(src, 0.0, round(t1 - v0, 2))
    add(f'<div id="{i}" class="full clip" data-start="{t0}" data-duration="{dur}" style="z-index:{z}">'
        f'<video src="{use(bsrc)}" muted playsinline data-start="{v0}" data-duration="{round(t1 - v0, 2)}" data-media-start="0" class="cover" style="filter:brightness(.42)"></video>'
        f'<div class="bgvig"></div>'
        f'<div class="btw" id="{i}w" style="{_btwin(bt)}"><video src="{use(src)}" muted playsinline data-start="{v0}" data-duration="{round(t1 - v0, 2)}" data-media-start="0" class="cover"></video>'
        f'<div class="btlive"><i></i>{E(bt.get("tag", "IN HIS OWN WORDS"))}</div></div>'
        f'<div class="btl" id="{i}l" style="left:{(1920 - min(bt.get("win", (1120, 630))[0], 1120)) // 2 - 40}px"><b>{E(bt["who"])}</b><em>{E(bt["what"])}</em></div></div>', t0, dur, z)
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.25}},{t0})')
    anim(f'tl.fromTo("#{i}w",{{scale:0.86,y:40,opacity:0}},{{scale:1,y:0,opacity:1,duration:0.7,ease:"expo.out"}},{t0})')
    anim(f'tl.to("#{i}w",{{scale:1.04,duration:{max(0.5, dur - 0.7)},ease:"none"}},{t0 + 0.7})')
    anim(f'tl.fromTo("#{i}l",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"power3.out"}},{t0 + 0.45})')
    out_(i, t0, dur, 0.25)
    for a, e, txt in bt["subs"]:
        cap(txt, round(v0 + a, 2), round(min(e, bt["dur"]) - a, 2))
    return i


KCSS = """
.coldt{{position:absolute;right:110px;top:300px;text-align:right;font-family:Anton;font-size:150px;line-height:1.02;color:#fff;text-shadow:0 8px 40px rgba(0,0,0,.6)}}
.coln{{transform-origin:right center}}
.btw{{position:absolute;background:#000;border-radius:26px;overflow:hidden;border:3px solid rgba(254,222,92,.85);box-shadow:0 30px 90px rgba(0,0,0,.7)}}
.btw .cover{{width:100%;height:100%;object-fit:cover}}
.btlive{{position:absolute;left:24px;top:20px;display:flex;align-items:center;gap:10px;padding:8px 16px;border-radius:8px;background:rgba(0,0,0,.6);font-size:20px;font-weight:900;letter-spacing:3px;color:#fff}}
.btlive i{{width:12px;height:12px;border-radius:50%;background:#ff4d4f;display:block}}
.btl{{position:absolute;left:360px;top:676px;display:flex;flex-direction:column;gap:2px;padding:14px 26px;background:{Y};border-radius:6px}}
.btl b{{font-family:Anton;font-size:44px;line-height:1;color:#0b0b0c;letter-spacing:2px}}
.btl em{{font-style:normal;font-size:19px;font-weight:800;letter-spacing:3px;color:#0b0b0c}}
.typer{{position:absolute;left:0;right:0;top:330px;text-align:center;font-family:Anton;color:#fff;letter-spacing:8px}}
.tycur{{color:{Y};font-weight:400;margin-left:6px}}
.tysub{{margin-top:18px;font-family:Inter;font-size:34px;font-weight:800;letter-spacing:12px;color:{Y}}}
.clock{{position:absolute;inset:0;background:radial-gradient(90% 80% at 50% 45%,#1a1a1d 0%,#070708 70%)}}
.ckbg{{fill:none;stroke:rgba(255,255,255,.08);stroke-width:26}}
.ckring{{fill:none;stroke:{Y};stroke-width:26;stroke-linecap:round;filter:drop-shadow(0 0 18px rgba(254,222,92,.7))}}
.ckhand{{stroke:#fff;stroke-width:8;stroke-linecap:round}}
.cknum{{position:absolute;left:0;right:0;top:360px;text-align:center;font-family:Anton;font-size:230px;line-height:1;color:#fff}}
.cklab{{position:absolute;left:0;right:0;top:96px;text-align:center;font-size:30px;font-weight:800;letter-spacing:7px;color:{Y}}}
.tagp{{position:absolute;right:56px;top:46px;display:flex;flex-direction:column;align-items:flex-end;gap:8px}}
.tagp b{{padding:8px 20px;border-radius:6px;font-size:26px;font-weight:900;letter-spacing:5px}}
.tagp em{{font-style:normal;font-size:15px;font-weight:800;letter-spacing:2.5px;color:rgba(255,255,255,.8);text-shadow:0 2px 8px rgba(0,0,0,.9)}}
.tbar{{position:absolute;top:58px;height:60px}}
.tbline{{position:absolute;left:0;right:0;top:10px;height:4px;background:rgba(255,255,255,.22);border-radius:2px}}
.tbfill{{position:absolute;left:0;top:10px;height:4px;background:{Y};border-radius:2px;box-shadow:0 0 12px rgba(254,222,92,.8)}}
.tbar i{{position:absolute;top:4px;width:2px;height:16px;background:rgba(255,255,255,.4)}}
.tbar i span{{position:absolute;top:22px;left:-40px;width:80px;text-align:center;font-style:normal;font-size:17px;font-weight:800;color:rgba(255,255,255,.6);letter-spacing:1px}}
.tbar i.on span{{color:{Y};font-size:24px;top:20px}}
.tbdot{{position:absolute;left:-11px;top:1px;width:22px;height:22px;border-radius:50%;background:{Y};box-shadow:0 0 0 7px rgba(254,222,92,.25),0 0 24px rgba(254,222,92,.9)}}
.sfile{{position:absolute;inset:0;perspective:1600px}}
.sfold{{position:absolute;left:260px;top:170px;width:1400px;height:700px;background:linear-gradient(180deg,#d8c398,#c9b283);border-radius:8px 18px 18px 18px;
  box-shadow:0 50px 120px rgba(0,0,0,.6),inset 0 0 0 2px rgba(0,0,0,.08)}}
.sftab{{position:absolute;left:0;top:-46px;height:46px;padding:0 30px;line-height:46px;background:#d8c398;border-radius:12px 12px 0 0;
  font-size:18px;font-weight:900;letter-spacing:4px;color:rgba(18,18,20,.7)}}
.sfph{{position:absolute;left:70px;top:70px;width:470px;height:560px;background:#fff;padding:14px 14px 50px;box-shadow:0 20px 40px rgba(0,0,0,.35)}}
.sfph .cover{{width:100%;height:100%;object-fit:cover}}
.sfclip{{position:absolute;left:200px;top:-22px;width:70px;height:56px;border:8px solid #8d8d93;border-bottom:none;border-radius:30px 30px 0 0}}
.sfbody{{position:absolute;left:620px;top:80px;right:60px}}
.sfst{{display:inline-block;padding:8px 22px;border:6px solid;border-radius:8px;font-family:Anton;font-size:64px;letter-spacing:4px;transform:rotate(-4deg);opacity:.92}}
.sfname{{margin-top:30px;font-family:Anton;font-size:128px;line-height:1;color:{INK};text-transform:uppercase}}
.sfr{{display:flex;align-items:center;gap:16px;margin-top:22px;font-size:34px;font-weight:700;color:#2a2620}}
.sfr span{{flex:none;width:12px;height:12px;background:{RED};border-radius:2px}}
.prel{{position:absolute;inset:0}}
.prsheet{{position:absolute;left:520px;top:90px;width:880px;height:660px;background:#f3f1ec;border-radius:6px;padding:56px 72px;box-sizing:border-box;
  box-shadow:0 50px 120px rgba(0,0,0,.6)}}
.prh{{font-size:24px;font-weight:900;letter-spacing:6px;color:#55534e;border-bottom:3px solid #c9c5bc;padding-bottom:22px;margin-bottom:34px}}
.prb i{{display:block;height:16px;margin:0 0 22px;background:#d4d0c7;border-radius:3px}}
.prlast{{position:relative;margin-top:36px;font-size:40px;line-height:1.3;font-weight:800;color:#121214}}
.prmark{{position:absolute;left:-14px;right:-14px;top:4px;bottom:-4px;background:{Y};transform-origin:left center;z-index:0;border-radius:4px}}
.prt{{position:relative;z-index:1}}
.prnote{{position:absolute;left:0;right:0;top:1000px;text-align:center;font-size:17px;font-weight:800;letter-spacing:3px;color:rgba(255,255,255,.55)}}
.faces4{{position:absolute;left:0;right:0;top:170px;display:flex;justify-content:center;gap:44px}}
.f4t{{position:relative;width:360px}}
.f4p{{width:360px;height:470px;border-radius:16px;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,.6)}}
.f4p .cover{{width:100%;height:100%;object-fit:cover;filter:grayscale(.35) contrast(1.05)}}
.f4n{{margin-top:22px;text-align:center;font-family:Anton;font-size:52px;color:#fff;letter-spacing:2px}}
.f4q{{position:absolute;left:50%;top:420px;margin-left:-50px;width:100px;height:100px;border-radius:50%;background:{Y};color:{INK};
  font-family:Anton;font-size:76px;line-height:100px;text-align:center;box-shadow:0 10px 30px rgba(0,0,0,.6)}}
.redx{{position:absolute;inset:0;background:radial-gradient(90% 80% at 50% 45%,#141a24 0%,#06070a 75%)}}
.rxk{{position:absolute;left:0;right:0;top:170px;text-align:center;font-size:28px;font-weight:900;letter-spacing:10px;color:{RED}}}
.rxt{{position:absolute;left:0;right:0;top:250px;text-align:center;font-size:44px;font-weight:800;letter-spacing:6px;color:#fff}}
.rxm{{position:absolute;left:0;right:0;top:330px;text-align:center;font-family:Anton;font-size:330px;line-height:1;color:#fff}}
.rxs{{position:absolute;left:0;right:0;top:720px;text-align:center;font-size:34px;font-weight:700;color:rgba(255,255,255,.75)}}
.rxl{{fill:none;stroke:{RED};stroke-width:34;stroke-linecap:round;filter:drop-shadow(0 0 20px rgba(229,72,77,.7))}}
.grade{{position:absolute;inset:0;pointer-events:none}}
.gwarm{{background:radial-gradient(120% 100% at 50% 40%,rgba(255,170,60,.20),rgba(255,120,30,.10));mix-blend-mode:soft-light}}
.gcold{{background:linear-gradient(180deg,rgba(40,90,170,.40),rgba(20,40,90,.45));mix-blend-mode:soft-light}}
.gnight{{background:repeating-linear-gradient(0deg,rgba(0,0,0,.22) 0 2px,transparent 2px 5px),rgba(40,255,110,.30);mix-blend-mode:hard-light}}
.pint{{position:absolute;inset:0;background:{Y};display:flex;flex-direction:column;align-items:center;justify-content:center}}
.pit{{font-family:Anton;font-size:300px;line-height:1;color:{INK};letter-spacing:6px}}
.pis{{margin-top:20px;font-size:38px;font-weight:900;letter-spacing:8px;color:{INK}}}
.tvc{{position:absolute;perspective:1200px}}
.tvin{{position:absolute;inset:0;border-radius:22px;overflow:hidden;border:10px solid #18181b;box-shadow:0 0 0 2px #333,0 40px 90px rgba(0,0,0,.6)}}
.tvin .cover{{width:100%;height:100%;object-fit:cover;filter:contrast(1.1) saturate(.8)}}
.tvscan{{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.25) 0 2px,transparent 2px 4px)}}
.tvrec{{position:absolute;right:22px;top:16px;color:#ff4d4f;font-size:20px;font-weight:900;letter-spacing:3px}}
.tvl{{position:absolute;left:0;top:446px;display:flex;flex-direction:column;gap:4px}}
.tvl b{{font-size:30px;font-weight:900;letter-spacing:4px;color:{Y}}}
.tvl em{{font-style:normal;font-size:24px;font-weight:700;color:rgba(255,255,255,.8)}}
.endk .ekq{{position:absolute;left:0;right:0;top:170px;text-align:center;font-family:Anton;font-size:300px;line-height:1;color:{Y};letter-spacing:10px}}
.eko{{position:absolute;left:0;right:0;top:530px;display:flex;justify-content:center;gap:28px}}
.eko span{{padding:18px 34px;border-radius:14px;background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 2px rgba(255,255,255,.2);
  font-family:Anton;font-size:58px;color:#fff;letter-spacing:3px}}
.eknext{{position:absolute;left:1000px;top:330px;width:760px}}
.eknimg{{position:relative;width:760px;height:428px;border-radius:18px;overflow:hidden;box-shadow:0 0 0 4px {Y},0 40px 100px rgba(0,0,0,.6)}}
.eknimg .cover{{width:100%;height:100%;object-fit:cover;filter:brightness(.7)}}
.ekntx{{position:absolute;left:36px;bottom:30px}}
.ekntx em{{display:block;font-style:normal;font-size:22px;font-weight:900;letter-spacing:6px;color:{Y}}}
.ekntx b{{display:block;font-family:Anton;font-size:76px;line-height:1.02;color:#fff;font-weight:400}}
.ekslot{{position:absolute;left:300px;top:390px;width:300px;height:300px;border-radius:50%;box-shadow:inset 0 0 0 4px rgba(255,255,255,.35);
  display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:900;letter-spacing:5px;color:rgba(255,255,255,.7)}}
.bgvig{{position:absolute;inset:0;background:radial-gradient(120% 95% at 50% 45%,transparent 45%,rgba(0,0,0,.6) 100%)}}
.endk .elogo{{top:930px}}
.dlist .dlin{{left:150px}}
.dlist .dli{{font-size:78px}}
"""
