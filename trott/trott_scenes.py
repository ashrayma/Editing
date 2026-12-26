# Trott reel: scene components + timeline. Spliced into reel.py by patch_reel.py (keeps the shared engine in one file).

PAV_BASE = 1250   # ground line of the pavilion scene


def pavilion_svg(i):
    """Lord's-style pavilion at dusk: brick block, two towers with pyramid roofs, lit arched windows, chimneys."""
    win = []
    for row, y in enumerate((1020, 1100, 1180)):
        for k in range(9):
            x = 330 + k * 48
            win.append(f'<path d="M{x} {y + 46}v-30a12 12 0 0 1 24 0v30z" fill="#FEDE5C" opacity="{0.55 + 0.1 * ((k + row) % 3)}"/>')
        for x in (170, 220, 800, 850):
            win.append(f'<path d="M{x} {y + 46}v-30a12 12 0 0 1 24 0v30z" fill="#FEDE5C" opacity=".7"/>')
    balc = "".join(f'<rect x="300" y="{y}" width="480" height="5" fill="#e9dcc4" opacity=".8"/>' for y in (1068, 1148, 1228))
    return (f'<svg id="{i}s" class="pavsvg" viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice">'
            f'<defs><linearGradient id="{i}sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1424"/>'
            f'<stop offset=".45" stop-color="#2a2740"/><stop offset=".62" stop-color="#8a4c3a"/><stop offset=".66" stop-color="#d98b45"/></linearGradient>'
            f'<linearGradient id="{i}gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f6b34"/><stop offset="1" stop-color="#0d2611"/></linearGradient></defs>'
            f'<rect width="1080" height="1920" fill="url(#{i}sky)"/>'
            f'<rect y="{PAV_BASE}" width="1080" height="670" fill="url(#{i}gr)"/>'
            + "".join(f'<rect y="{PAV_BASE + 40 + k * 120}" width="1080" height="60" fill="rgba(255,255,255,.035)"/>' for k in range(6)) +
            # main block + roof + chimneys
            f'<rect x="290" y="985" width="500" height="{PAV_BASE - 985}" fill="#5a2a22"/>'
            f'<polygon points="280,990 540,930 800,990" fill="#3b1c17"/>'
            f'<rect id="{i}ch1" x="470" y="900" width="26" height="70" fill="#3b1c17"/><rect x="466" y="894" width="34" height="10" fill="#2a1410"/>'
            f'<rect id="{i}ch2" x="584" y="900" width="26" height="70" fill="#3b1c17"/><rect x="580" y="894" width="34" height="10" fill="#2a1410"/>'
            # towers
            f'<rect x="140" y="880" width="160" height="{PAV_BASE - 880}" fill="#64302a"/><polygon points="130,884 220,770 310,884" fill="#3b1c17"/>'
            f'<rect x="780" y="880" width="160" height="{PAV_BASE - 880}" fill="#64302a"/><polygon points="770,884 860,770 950,884" fill="#3b1c17"/>'
            + "".join(win) + balc +
            f'<rect x="0" y="{PAV_BASE - 6}" width="1080" height="10" fill="#e9dcc4" opacity=".5"/>'
            f'<path id="{i}tr" d="" fill="none" stroke="#FEDE5C" stroke-width="10" stroke-linecap="round" opacity=".9"/>'
            f'</svg>')


def pavilion(start, dur, fly_at, fly_dur=1.5, chimney=False, z=10):
    """The pavilion scene with a ball launched from the foreground over the roof (or onto the chimney)."""
    i = nid("pv")
    add(f'<div id="{i}" class="pav clip" data-start="{start}" data-duration="{dur}" style="z-index:{z}">{pavilion_svg(i)}'
        f'<div class="ball" id="{i}b"></div><div class="burst" id="{i}x"></div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    anim(f'tl.fromTo("#{i}s",{{scale:1.08}},{{scale:1,duration:{dur},ease:"none"}},{start})')
    # quadratic bezier P0 -> P1 (control) -> P2
    p0, p1, p2 = ((240, 1800), (430, 120), (590, 905)) if chimney else ((240, 1800), (470, 40), (900, 760))
    d = f"M{p0[0]} {p0[1]} Q{p1[0]} {p1[1]} {p2[0]} {p2[1]}"
    events.append((fly_at, "whoosh"))
    events.append((fly_at - 0.02, "crack"))
    anim(f';(()=>{{const tr=document.getElementById("{i}tr");tr.setAttribute("d","{d}");const L=tr.getTotalLength();'
         f'tr.style.strokeDasharray=L;tr.style.strokeDashoffset=L;const b=document.getElementById("{i}b");const o={{t:0}};'
         f'const put=()=>{{const t=o.t,u=1-t;const x={p0[0]}*u*u+2*{p1[0]}*u*t+{p2[0]}*t*t,y={p0[1]}*u*u+2*{p1[1]}*u*t+{p2[1]}*t*t;'
         f'b.style.transform=`translate(${{x-26}}px,${{y-26}}px) scale(${{1.5-0.9*t}})`;tr.style.strokeDashoffset=L*(1-t);}};put();'
         f'tl.to(o,{{t:1,duration:{fly_dur},ease:"power1.out",onUpdate:put}},{fly_at});}})()')
    anim(f'tl.fromTo("#{i}b",{{opacity:0}},{{opacity:1,duration:0.05}},{fly_at})')
    end = round(fly_at + fly_dur, 2)
    if chimney:
        events.append((end, "impact"))
        anim(f'tl.fromTo("#{i}x",{{scale:0,opacity:1}},{{scale:2.4,opacity:0,duration:0.5,ease:"expo.out"}},{end})')
        anim(f'tl.to("#{i}b",{{y:"+=140",x:"+=40",scale:0.3,opacity:0,duration:0.6,ease:"power2.in"}},{end})')
        anim(f'tl.to("#{i}s",{{x:8,duration:0.05,yoyo:true,repeat:3}},{end})')
    else:
        anim(f'tl.to("#{i}b",{{opacity:0,duration:0.25}},{end})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')
    return i


def ship(start, dur):
    """A steamship crossing from AUSTRALIA to ENGLAND along a dotted route."""
    i = nid("sh")
    events.append((start, "whoosh"))
    waves = "".join(f'<path d="M-200 {y} ' + " ".join(f"q 60 -24 120 0 t 120 0" for _ in range(14)) + f'" stroke="rgba(254,222,92,{a})" stroke-width="6" fill="none"/>'
                    for y, a in ((1240, .35), (1320, .22), (1400, .14)))
    add(f'<div id="{i}" class="shipsc clip" data-start="{start}" data-duration="{dur}">'
        f'<div class="route"><span class="rp anton">AUSTRALIA</span><span class="rl" id="{i}l"></span><span class="rp anton">ENGLAND</span></div>'
        f'<svg class="sea" viewBox="0 0 1080 1920"><g id="{i}w">{waves}</g>'
        f'<g id="{i}s"><polygon points="0,1180 420,1180 380,1250 40,1250" fill="#0b0b0e" stroke="{Y}" stroke-width="5"/>'
        f'<rect x="90" y="1120" width="260" height="60" fill="#1d1d22" stroke="{Y}" stroke-width="4"/>'
        f'<rect x="150" y="1030" width="40" height="90" fill="{Y}"/><rect x="240" y="1030" width="40" height="90" fill="{Y}"/>'
        f'<circle cx="170" cy="1000" r="26" fill="rgba(255,255,255,.25)" id="{i}p1"/><circle cx="260" cy="990" r="30" fill="rgba(255,255,255,.2)" id="{i}p2"/></g></svg></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.3}},{start})')
    anim(f'tl.fromTo("#{i}s",{{x:-480}},{{x:1180,duration:{dur},ease:"none"}},{start})')
    anim(f'tl.fromTo("#{i}w",{{x:0}},{{x:-240,duration:{dur},ease:"none"}},{start})')
    anim(f'tl.fromTo("#{i}l",{{scaleX:0}},{{scaleX:1,duration:{dur - 0.6},ease:"none"}},{start + 0.3})')
    anim(f'tl.fromTo("#{i}p1,#{i}p2",{{y:0,opacity:.6}},{{y:-160,opacity:0,duration:1.4,repeat:{int(dur / 1.4)},ease:"none"}},{start})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def stumps(start, dur, n, times, y=760, labels=True, hat=None):
    """n sets of stumps in a row; set k falls at times[k] (bails fly). hat: indices drawn in red (hat-trick)."""
    i = nid("st")
    gap = 1080 / (n + 1)
    sets = []
    for k in range(n):
        col = RED if hat and k in hat else "#f2ead8"
        lab = f'<div class="slab anton">{k + 1}</div>' if labels else ""
        sets.append(f'<div class="wk" style="left:{round(gap * (k + 1) - 60)}px"><div class="bail b1" id="{i}b{k}a"></div><div class="bail b2" id="{i}b{k}b"></div>'
                    + "".join(f'<div class="stp" id="{i}s{k}{m}" style="left:{m * 46}px;background:{col}"></div>' for m in range(3)) + f'{lab}</div>')
    add(f'<div id="{i}" class="stumps clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">{"".join(sets)}</div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},{start})')
    rot = [(-28, 6, 31), (-12, 22, 35), (-34, -8, 18), (-20, 14, 40), (-30, 10, 26), (-16, 20, 32), (-26, -4, 30)]
    for k, t in enumerate(times):
        events.append((t, "stump"))
        for m in range(3):
            anim(f'tl.to("#{i}s{k}{m}",{{rotation:{rot[k % 7][m]},y:{abs(rot[k % 7][m]) // 3},duration:0.35,ease:"power3.out"}},{t})')
        anim(f'tl.to("#{i}b{k}a",{{x:-90,y:-260,rotation:-260,opacity:0,duration:0.8,ease:"power2.out"}},{t})')
        anim(f'tl.to("#{i}b{k}b",{{x:110,y:-300,rotation:300,opacity:0,duration:0.8,ease:"power2.out"}},{t})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def coins(start, dur, mode="in", n=26, t0=None):
    """Gold coins pour in (pile) or drain out (fall off the bottom)."""
    i = nid("co")
    import random
    r = random.Random(7)
    cs = []
    for k in range(n):
        x, rot = r.randint(80, 920), r.randint(-40, 40)
        yy = 1180 - (k % 6) * 46 - r.randint(0, 30)
        cs.append((x, yy, rot))
    body = "".join(f'<div class="coin" id="{i}c{k}" style="left:{x}px;top:{yy}px;transform:rotate({rot}deg)">£</div>' for k, (x, yy, rot) in enumerate(cs))
    add(f'<div id="{i}" class="coins clip" data-start="{start}" data-duration="{dur}">{body}</div>')
    t0 = t0 or start
    for k in range(n):
        tk = round(t0 + 0.04 * k, 2)
        if mode == "in":
            if k % 4 == 0:
                events.append((tk, "coin"))
            anim(f'tl.fromTo("#{i}c{k}",{{y:-1300,opacity:1}},{{y:0,duration:0.7,ease:"bounce.out"}},{tk})')
        else:
            anim(f'tl.fromTo("#{i}c{k}",{{y:0,opacity:1}},{{y:1100,rotation:"+=200",opacity:0.2,duration:0.9,ease:"power2.in"}},{tk})')
    if mode == "out":
        events.append((t0, "drain"))
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def ground_rule(start, dur, ball_at, verdict_at):
    """Top view of the ground: rope, fence, pavilion. The ball arcs over the pavilion and lands inside the fence."""
    i = nid("gr")
    add(f'<div id="{i}" class="grule clip" data-start="{start}" data-duration="{dur}">'
        f'<svg viewBox="0 0 1080 1920" class="grsvg">'
        f'<ellipse cx="540" cy="1000" rx="470" ry="560" fill="#0f2e16" stroke="#e9dcc4" stroke-width="10"/>'
        f'<ellipse cx="540" cy="1040" rx="380" ry="440" fill="#1f5a2a" stroke="#fff" stroke-width="6" stroke-dasharray="18 14"/>'
        f'<rect x="500" y="930" width="80" height="230" fill="#c9b27a"/>'
        f'<rect x="400" y="520" width="280" height="90" rx="8" fill="#5a2a22" stroke="{Y}" stroke-width="5"/>'
        f'<text x="540" y="578" text-anchor="middle" font-family="Anton" font-size="44" fill="{Y}">PAVILION</text>'
        f'<path id="{i}arc" d="M540 960 Q 520 300 600 470" fill="none" stroke="{Y}" stroke-width="9" stroke-dasharray="20 14"/>'
        f'<g id="{i}x"><line x1="580" y1="450" x2="620" y2="490" stroke="{RED}" stroke-width="10"/><line x1="620" y1="450" x2="580" y2="490" stroke="{RED}" stroke-width="10"/></g>'
        f'</svg>'
        f'<div class="grl anton" style="top:1270px">ROPE = 4</div>'
        f'<div class="grl anton" style="top:1585px;color:{Y}">OUT OF THE GROUND = 6</div>'
        f'<div class="grtag" id="{i}t">LANDED HERE: STILL INSIDE</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0,scale:0.92}},{{opacity:1,scale:1,duration:0.5,ease:"expo.out"}},{start})')
    anim(f';(()=>{{const p=document.getElementById("{i}arc");const L=p.getTotalLength();p.style.strokeDasharray="20 14";'
         f'tl.fromTo(p,{{strokeDashoffset:L,opacity:0}},{{strokeDashoffset:0,opacity:1,duration:1.0,ease:"power1.out"}},{ball_at});}})()')
    events.append((ball_at, "whoosh"))
    events.append((verdict_at, "pop"))
    anim(f'tl.fromTo("#{i}x",{{scale:0,transformOrigin:"600px 470px"}},{{scale:1,duration:0.35,ease:"back.out(3)"}},{verdict_at})')
    anim(f'tl.fromTo("#{i}t",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.4,ease:"expo.out"}},{verdict_at})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def quote(txt, who, start, dur, y=620):
    i = nid("qt")
    events.append((start, "soft"))
    add(f'<div id="{i}" class="quote clip" data-start="{start}" data-duration="{dur}" style="top:{y}px">'
        f'<div class="qm">“</div><div class="qtx" id="{i}t">{txt}</div><div class="qwho" id="{i}w">{html.escape(who)}</div></div>')
    anim(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:0.4}},{start})')
    anim(f'tl.fromTo("#{i}t",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.8,ease:"expo.out"}},{start + 0.15})')
    anim(f'tl.fromTo("#{i}w",{{opacity:0}},{{opacity:1,duration:0.5}},{start + 0.9})')
    anim(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{round(start + dur - 0.3, 2)})')


def archive(slot, start, dur, pos="50% 30%"):
    """Old photo, full frame: sepia-toned, film grain, slow push-in."""
    fb(slot, start, dur, pos=pos, front=True, extra_mono=True)


EXTRA_CSS = f"""
.pav{{position:absolute;inset:0;overflow:hidden}}
.pavsvg{{position:absolute;inset:0;width:100%;height:100%}}
.ball{{position:absolute;left:0;top:0;width:52px;height:52px;border-radius:50%;z-index:3;opacity:0;
  background:radial-gradient(circle at 35% 35%,#ff6a5e,#b3121c 60%,#5c0a0f);box-shadow:0 0 30px rgba(254,222,92,.8)}}
.burst{{position:absolute;left:557px;top:855px;width:90px;height:90px;border-radius:50%;border:8px solid {Y};opacity:0}}
.shipsc{{position:absolute;inset:0;z-index:12;background:radial-gradient(90% 60% at 50% 40%,#1b2433,#07090d)}}
.sea{{position:absolute;inset:0;width:100%;height:100%}}
.route{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;top:560px;display:flex;align-items:center;gap:20px}}
.rp{{font-size:58px;color:#fff}}
.rl{{flex:1;height:8px;background:repeating-linear-gradient(90deg,{Y} 0 22px,transparent 22px 38px);transform-origin:left}}
.stumps{{position:absolute;left:0;right:0;height:420px;z-index:40}}
.wk{{position:absolute;top:60px;width:120px;height:320px}}
.stp{{position:absolute;bottom:40px;width:18px;height:260px;border-radius:9px;transform-origin:50% 100%;box-shadow:0 8px 20px rgba(0,0,0,.5)}}
.bail{{position:absolute;top:0;width:56px;height:14px;border-radius:7px;background:#f2ead8}}
.bail.b1{{left:2px}}.bail.b2{{left:58px}}
.slab{{position:absolute;bottom:-30px;left:0;right:0;text-align:center;font-size:52px;color:rgba(255,255,255,.6)}}
.coins{{position:absolute;inset:0;z-index:35;pointer-events:none}}
.coin{{position:absolute;width:84px;height:84px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff3b0,#f0c33c 45%,#a8751a);
  border:4px solid #8a5d10;color:#7a4f0c;font:900 46px "Inter Display";display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(0,0,0,.5)}}
.grule{{position:absolute;inset:0;z-index:20;background:#07090d}}
.grsvg{{position:absolute;inset:0;width:100%;height:100%}}
.grl{{position:absolute;left:0;right:0;text-align:center;font-size:56px;color:#fff;letter-spacing:2px}}
.grtag{{position:absolute;left:640px;top:430px;background:{RED};color:#fff;font:900 30px "Inter Display";padding:10px 16px;border-radius:8px;letter-spacing:1px}}
.quote{{position:absolute;left:{BAND_X}px;right:{BAND_X}px;z-index:46}}
.qm{{font:400 260px/0.7 Playfair;color:{Y};height:150px}}
.qtx{{font-family:Playfair;font-style:italic;font-size:92px;line-height:1.1;color:#fff}}
.qtx b{{color:{Y};font-style:italic;font-weight:400}}
.qwho{{margin-top:40px;font:900 34px "Inter Display";letter-spacing:4px;color:rgba(255,255,255,.7)}}
.fb.mono .fbfront img,.fb.mono .fbcover img{{filter:sepia(.35) contrast(1.08) brightness(.95)}}
.fb.mono .fbback{{filter:blur(38px) brightness(.35) sepia(.6)}}
"""


def build_scenes():
    GOLD, RED_G, BLUE, SEPIA = "rgba(254,190,40,.42)", "rgba(230,50,60,.45)", "rgba(40,120,230,.42)", "rgba(190,140,80,.4)"

    # 0:00 HOOK: ball over the pavilion + the payoff "4" inside 3 s
    pavilion(0.0, 2.5, fly_at=0.15, fly_dur=1.6)
    headline(["ONLY 1 MAN EVER", "CLEARED LORD'S PAVILION"], 0.0, 2.5, colors=["#fff", Y], size=92, y=330)
    glow(2.5, 2.1, RED_G)
    giant("4", 2.5, 2.1, 430, size=720, color=RED)
    label("RUNS. THAT'S ALL HE GOT.", 2.75, 1.85, 1180, color="#fff", size=50)

    # who
    archive("albert", 4.6, 2.8, pos="50% 25%")
    headline(["ALBERT TROTT", "CRICKET'S UNLUCKIEST GENIUS"], 4.6, 2.8, colors=["#fff", Y], size=96, y=1060)

    # debut
    glow(7.4, 5.2, GOLD)
    pill_top("TEST DEBUT · ADELAIDE 1895", 7.4, 5.2, y=330)
    stat_card(38, "RUNS · NOT OUT", 7.5, 2.4, 470, width=440, size=150, suffix="*")
    stat_card(72, "RUNS · NOT OUT", 8.1, 1.8, 760, width=440, size=150, suffix="*")
    label("BATTING AT No. 10", 8.8, 1.1, 1080, color=INK, bg=Y, size=40)
    giant("8/43", 9.95, 2.65, 520, size=360, color=Y)
    label("THEN WITH THE BALL", 10.2, 2.4, 960, color="#fff", size=48)

    # snub
    glow(12.6, 3.0, RED_G)
    squad_card(12.65, 2.95, "AUSTRALIA", "1896 TOUR OF ENGLAND", "SQUAD", [("H. TROTT (CAPT)", "cap"), ("…", "name"), ("A. TROTT", "name")],
               y=420, stamp="NOT PICKED", stamp_at=13.9)
    archive("harry", 15.6, 2.6, pos="50% 25%")
    headline(["THE CAPTAIN?", "HIS OWN BROTHER"], 15.6, 2.6, colors=["#fff", RED], size=110, y=1060)
    label("HARRY TROTT", 16.1, 2.1, 1310, color=INK, bg=Y, size=40)

    # went anyway
    ship(18.2, 4.4)
    headline(["SO HE WENT", "ANYWAY."], 18.25, 2.2, colors=["#fff", Y], size=130, y=330)
    headline(["JOINED THE", "LORD'S GROUND STAFF"], 20.45, 2.15, colors=["#fff", Y], size=100, y=330)

    # the double, twice
    glow(22.6, 5.6, BLUE)
    headline(["1,000 RUNS +", "200 WICKETS"], 22.6, 5.6, colors=["#fff", Y], size=110, y=300)
    stat_card(1175, "RUNS · 1899", 23.0, 5.2, 600, width=440, size=110)
    stat_card(239, "WICKETS · 1899", 23.3, 4.9, 820, width=440, size=110)
    stat_card(1337, "RUNS · 1900", 24.6, 3.6, 1040, width=440, size=110)
    stat_card(211, "WICKETS · 1900", 24.9, 3.3, 1260, width=440, size=110)
    label("FIRST TO DO IT TWO SEASONS IN A ROW", 26.0, 2.2, 1480, color=INK, bg=Y, size=34)

    # follow, right before the biggest reveal
    glow(28.2, 2.8, GOLD)
    headline(["True cricket fan?", "FOLLOW"], 28.2, 2.8, size=110, y=380)
    follow_tap(28.4, 2.6, y=760)

    # 31 July 1899
    glow(31.0, 2.6, SEPIA)
    date_flip("MCC v AUSTRALIANS · LORD'S", "31 JULY 1899", 31.05, 2.55, y=640)
    archive("noble", 33.6, 2.6, pos="50% 30%")
    headline(["THE BOWLER:", "MONTY NOBLE"], 33.6, 2.6, colors=["#fff", Y], size=110, y=1060)
    pavilion(36.2, 3.8, fly_at=36.35, fly_dur=1.45, chimney=True)
    headline(["OVER THE PAVILION.", "OFF A CHIMNEY."], 36.2, 1.9, colors=["#fff", Y], size=96, y=330)
    headline(["NEVER", "DONE AGAIN."], 38.1, 1.9, colors=["#fff", Y], size=130, y=330)

    # the rule
    ground_rule(40.0, 3.4, ball_at=40.5, verdict_at=41.6)
    pill_top("1899 RULE", 40.0, 3.4, y=300)
    glow(43.4, 2.0, RED_G)
    giant("4", 43.4, 2.0, 420, size=700, color="#fff")
    stamp("NOT A SIX", 43.9, 1.5, 1180, size=120)

    # the real twist
    glow(45.4, 2.2, RED_G)
    words(["THE REAL", "TWIST"], 45.45, 2.15, 520, size=230, colors=["#fff", RED], z=45)
    glow(47.6, 2.4, GOLD)
    headline(["1907: HIS", "BENEFIT MATCH"], 47.6, 2.4, colors=["#fff", Y], size=110, y=300)
    label("= HIS PAYDAY FROM THE GATE MONEY", 47.9, 2.1, 560, color=INK, bg=Y, size=36)
    coins(47.6, 2.4, "in", t0=48.0)
    glow(50.0, 3.0, RED_G)
    headline(["4 WICKETS", "IN 4 BALLS"], 50.0, 3.0, colors=["#fff", Y], size=130, y=300)
    stumps(50.0, 3.0, 4, [50.5, 51.0, 51.5, 52.0])
    glow(53.0, 2.4, RED_G)
    headline(["+ A HAT-TRICK.", "SAME INNINGS."], 53.0, 2.4, colors=[Y, "#fff"], size=120, y=300)
    stumps(53.0, 2.4, 3, [53.4, 53.8, 54.2], hat=[0, 1, 2])
    glow(55.4, 2.6, BLUE)
    headline(["MATCH OVER EARLY.", "GATE MONEY: GONE."], 55.4, 2.6, colors=["#fff", RED], size=104, y=300)
    coins(55.4, 2.6, "out", t0=55.7)
    glow(58.0, 3.0, SEPIA)
    quote("He joked he had <b>“bowled himself into the workhouse.”</b>", "— AS REPORTED, 1907", 58.05, 2.95, y=560)

    # end
    glow(61.0, 3.0, "rgba(120,120,140,.3)")
    player("albert_cut", 61.0, 3.0, h=1100, bottom=1920)
    words(["DIED 1914.", "AGED JUST 41."], 61.1, 2.9, 380, size=140, colors=["#fff", Y], z=45)
    glow(64.0, round(TOTAL - 64.0, 2), GOLD)
    words(["SHOULD LORD'S", "GIVE HIM", "THE SIX?"], 64.05, round(TOTAL - 64.05, 2), 420, size=140, colors=["#fff", "#fff", Y], z=45)
    label("YES or NO? COMMENT 👇", 64.6, round(TOTAL - 64.6, 2), 1000, color=INK, bg=Y, size=48)
    label("NEXT: CRICKET'S STRANGEST RULES", 65.2, round(TOTAL - 65.2, 2), 1130, color="#fff", bg="rgba(255,255,255,.12)", size=34)

