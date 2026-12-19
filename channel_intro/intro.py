#!/usr/bin/env python3
"""The Cricket Lounge: 15 s YouTube-branded channel intro (1920x1080, 60 fps, 128 BPM), built with the motion-reel skill.

    python3 intro.py [preview]   ->  hf/index.html (+ out/preview.png) ; python3 intro.py render -> final/*.mp4

Beat sheet (32 beats = 15.0 s):
  0  PLAY            red dot bounces on a hairline, the line ignites into YouTube's red->pink progress bar
  4  KINETIC TYPE    THE CRICKET / STORIES (selected) / nobody / TELLS YOU   (the channel's own tagline)
  9  WORD WALL       UNTOLD STORIES wall inverts to dark, accent rows; collapses into 8 red dots
  12 SHAPE LANGUAGE  grid of play buttons ripples, sweeps, morphs into cricket balls, spins out
  15 PARTICLES       burst -> ring
  16 THE FEED        the real channel feed (real thumbnails + titles) in perspective, scroll, pick the new video
  20 THE PLAYER      watch-page player, chapters RESEARCHED / FACT-CHECKED / TOLD IN HINDI / EVERY WEEK
  24 SUBSCRIBE       op-art play target, glitch SUBSCRIBE, kaleidoscope, Like/Comment/Share chips, static
  28 FIN             THE CRICKET LOUNGE + play button, @handle, Subscribe -> Subscribed + bell
No live numbers (subscribers, views, video counts) anywhere: they change every day.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".claude", "skills", "motion-reel"))
from reel_kit import Reel, esc  # noqa: E402

F = os.path.join(HERE, "assets", "fonts")
RED, PINK = "#FEDE5C", "#FFF3B0"  # brand yellow + its light tint (names kept from the YouTube-red version)
C = "#141518"  # brand charcoal
TOK = {
    "bg": C, "paper": RED, "ink": C, "ink_dark": "#F1F1F1", "accent": RED, "accent2": PINK, "mute": "#AAAAAA",
    "select": C, "target_stripe": C, "light_accent": C,
    "lock_shadow": "0 0 50px rgba(255,255,255,.28),0 0 110px rgba(254,222,92,.22)",
    "display": "'RC'", "ui": "'Roboto'", "mono": "'RM'", "italic": "'Roboto'",
    "fontfiles": [("RC", f"{F}/roboto-condensed-latin-700-normal.woff2", 700, "normal"),
                  ("RC", f"{F}/roboto-condensed-latin-700-italic.woff2", 700, "italic"),
                  ("Roboto", f"{F}/roboto-latin-400-normal.woff2", 400, "normal"),
                  ("Roboto", f"{F}/roboto-latin-400-italic.woff2", 400, "italic"),
                  ("Roboto", f"{F}/roboto-latin-500-normal.woff2", 500, "normal"),
                  ("Roboto", f"{F}/roboto-latin-700-normal.woff2", 700, "normal"),
                  ("Roboto", f"{F}/roboto-latin-900-normal.woff2", 900, "normal"),
                  ("OS", f"{F}/open-sans-latin-600-normal.woff2", 600, "normal"),
                  ("RM", f"{F}/roboto-mono-latin-500-normal.woff2", 500, "normal"),
                  ("RM", f"{F}/roboto-mono-latin-700-normal.woff2", 700, "normal")],
}
VIDEOS = [  # real long-form uploads (titles from YouTube oEmbed), newest first
    ("rohit_doc", "How Rohit Sharma Became India's Greatest Captain\u2026 Against All Odds"),
    ("4BnsRcfEb2M", "Was Gautam Gambhir Right? Kohli, Rohit & Superstar Culture"),
    ("sS05bHtZRp4", "Why Virat Kohli REALLY Quit Test Cricket... Kumble, Ganguly, Gambhir"),
    ("vJMst_Fc4_Y", "Sreesanth: World Cup Hero to Tihar Jail in 6 Years?"),
    ("jVQUMrAmVfk", "Century at 18\u2026 UNSOLD at 25: What Went Wrong With Prithvi Shaw?"),
    ("_2HF6MEOqh0", "303 to Dropped \u2013 The Untold Story of Karun Nair"),
    ("VzMW_JzOLpA", "Why IPL is Dying? The Truth Behind Modern IPL's 220-Run Scores!"),
    ("lERt_A1_1H0", "Sachin's superstition and Murali's confession - 2011 WC"),
    ("VZiPW61mQmY", "Usman Khawaja's book \"Sabr\": Did Everyone Know About Sandpaper?"),
    ("9F4IzUlF-B4", "Why Kohli Cried After 82 (The Story Nobody Tells)"),
    ("71Bx1jc99hA", "The Day India Changed Forever: 2003 World Cup | IND vs PAK"),
]
PLAY = (f'<div style="position:absolute;width:66px;height:46px;margin:-23px 0 0 -33px;border-radius:13px;background:{RED}">'
        '<i style="position:absolute;left:26px;top:13px;border-left:19px solid #141518;border-top:10px solid transparent;border-bottom:10px solid transparent"></i></div>')
BALL = ('<div style="position:absolute;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;overflow:hidden;'
        'background:radial-gradient(circle at 34% 30%,#ffffff,#f1f1f1 45%,#bdbdbd 100%)">'
        '<i style="position:absolute;left:14px;top:-10px;width:44px;height:74px;border-radius:50%;border-left:3px dashed rgba(200,30,40,.85)"></i></div>')
TRI = '<div style="position:absolute;margin:-22px 0 0 -14px;border-left:38px solid #fff;border-top:22px solid transparent;border-bottom:22px solid transparent"></div>'


def avatar(size=44):
    return (f'<div class="av" style="width:{size}px;height:{size}px"><img src="media/logo_user.png" style="width:{size * 0.82}px"></div>')


def build():
    r = Reel(TOK, HERE, bpm=128, beats=32, fps=int(os.environ.get("FPS", 60)), name="THE CRICKET LOUNGE", tag="CHANNEL INTRO")
    logo = r.media(os.path.join(HERE, "assets", "logo_user.png"), "logo_user.png")
    th = {v: r.media(os.path.join(HERE, "assets", "thumbs", v + ".jpg")) for v, _ in VIDEOS}
    r.style(f"""
.av{{border-radius:50%;background:#1d1d1d;display:flex;align-items:center;justify-content:center;overflow:hidden;flex:none;box-shadow:inset 0 0 0 2px #303030}}
.feedwrap{{position:absolute;inset:0;perspective:1700px}}
.plane{{position:absolute;left:50%;top:50%;width:2360px;margin-left:-1180px;display:grid;grid-template-columns:repeat(3,760px);gap:46px 40px;transform-style:preserve-3d}}
.vcard .thumb{{width:760px;height:427px;border-radius:16px;background-size:cover;background-position:center;position:relative}}
.vcard .meta{{display:flex;gap:16px;margin-top:16px}}
.vcard .ttl{{font-family:"Roboto";font-weight:500;font-size:27px;line-height:1.3;color:#F1F1F1;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.vcard .ch{{font-family:"Roboto";font-size:22px;color:#AAAAAA;margin-top:6px}}
.newchip{{position:absolute;left:14px;top:14px;background:{RED};color:#141518;font-family:"Roboto";font-weight:700;font-size:20px;padding:5px 12px;border-radius:6px;letter-spacing:.04em}}
.player{{position:absolute;left:760px;top:180px;width:1040px}}
.pscreen{{position:relative;width:1040px;height:585px;border-radius:18px;overflow:hidden;background-size:cover;background-position:center;box-shadow:0 40px 120px rgba(0,0,0,.6)}}
.pshade{{position:absolute;left:0;right:0;bottom:0;height:160px;background:linear-gradient(transparent,rgba(0,0,0,.75))}}
.pbar{{position:absolute;left:26px;right:26px;bottom:30px;height:6px}}
.pseg{{position:absolute;top:0;height:6px;background:rgba(255,255,255,.3)}}
.pfill{{position:absolute;left:0;top:0;height:6px;width:100%;background:linear-gradient(90deg,{RED},{PINK});transform-origin:left;transform:scaleX(0)}}
.pknob{{position:absolute;top:3px;width:20px;height:20px;margin:-10px 0 0 -10px;border-radius:50%;background:{RED};box-shadow:0 0 12px rgba(254,222,92,.6)}}
.ptip{{position:absolute;bottom:56px;transform:translateX(-50%);background:rgba(0,0,0,.82);color:#fff;font-family:"Roboto";font-weight:500;font-size:22px;padding:8px 14px;border-radius:8px;white-space:nowrap;opacity:0}}
.ptitle{{font-family:"Roboto";font-weight:700;font-size:34px;line-height:1.25;color:#F1F1F1;margin-top:26px}}
.prow{{display:flex;align-items:center;gap:16px;margin-top:18px;font-family:"Roboto";font-weight:500;font-size:24px;color:#F1F1F1}}
.sub{{display:inline-flex;align-items:center;gap:12px;height:56px;padding:0 30px;border-radius:999px;background:{RED};color:#141518;font-family:"Roboto";font-weight:500;font-size:26px;position:relative}}
.sub.on{{background:#272727;color:#F1F1F1}}
.pwords{{position:absolute;left:120px;top:230px;width:600px}}
.pw{{font-family:"RC";font-weight:700;font-size:92px;line-height:1.02;letter-spacing:-0.02em;color:#F1F1F1;text-transform:uppercase;overflow:hidden}}
.pw span{{display:inline-block}}
.ptag{{font-size:18px;color:{RED};margin-bottom:26px}}
.chips{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:28px}}
.chip{{height:96px;padding:0 50px;border-radius:999px;background:#272727;color:#F1F1F1;font-family:"Roboto";font-weight:500;font-size:46px;display:flex;align-items:center}}
.chip.w{{background:{RED};color:#141518}}
.lkword{{font-size:156px}}
.tcl{{display:flex;align-items:stretch;gap:30px;text-shadow:none}}
.tclbar{{width:30px;background:{RED};transform-origin:50% 100%;box-shadow:0 0 30px rgba(254,222,92,.45)}}
.tcltx{{font-family:'OS';font-weight:600;font-size:150px;line-height:1.12;letter-spacing:-0.005em;color:#fff;-webkit-text-stroke:1.5px #fff;
  padding:0 6px 10px 0;text-shadow:0 0 50px rgba(255,255,255,.28),0 0 110px rgba(254,222,92,.2)}}
.lkrow{{display:flex;align-items:center;gap:22px;margin-top:40px}}
.lkrow .hn{{font-family:"Roboto";font-weight:500;font-size:28px;color:#F1F1F1}}
""")

    # 01 PLAY: dot -> laser -> progress bar
    r.section(0, "PLAY")
    r.bounce_dot(0, 4, ignite_b=3.25)
    r.flash(4)
    r.cue(4, "hit", 1.0)

    # 02 KINETIC TYPE (light): the channel's own line, one beat per idea
    r.section(4, "KINETIC TYPE", light=True)
    P = TOK["paper"]
    r.kinetic_word(4, 5, "THE CRICKET", size=230, bg=P)
    r.kinetic_word(5, 6.5, "STORIES", size=300, bg=P, select="W 1046  H 262  \u00b7  STORY.MP4")
    r.kinetic_word(6.5, 7.5, "nobody", size=200, italic=True, color=RED, bg=C, font="'Roboto'")
    r.kinetic_word(7.5, 8, "TELLS YOU", size=260, bg=P, assemble=True)
    for b in (5, 6.5, 7.5):
        r.cue(b, "hit", 0.6)

    # 03 WORD WALL -> invert -> dots
    r.word_wall(8, 11, "UNTOLD STORIES", invert_b=9, fill_rows=(3, 7, 10), center="TELLS YOU")
    r.section(9, "WORD WALL")
    r.dots(11, 12)
    r.cue(11, "whoosh", 0.7)

    # 04 SHAPE LANGUAGE: play buttons -> cricket balls
    r.section(12, "SHAPE LANGUAGE")
    r.shape_grid(12, 15, PLAY, BALL, sweep_b=13, morph_b=14, spin_b=14.4)
    r.cue(12, "hit", 0.9)
    r.particles(15, 16, ring=230)

    # 05 THE FEED: the real channel feed in perspective
    r.section(16, "THE FEED")
    order = [1, 2, 3, 4, 0, 5, 6, 7, 8, 9, 10, 1]
    cards = []
    for k in order:
        v, t = VIDEOS[k]
        chip = '<span class="newchip">NEW</span>' if k == 0 else ""
        cards.append(f'<div class="vcard"><div class="thumb" style="background-image:url({th[v]})">{chip}</div>'
                     f'<div class="meta">{avatar()}<div><div class="ttl">{esc(t)}</div><div class="ch">The Cricket Lounge</div></div></div></div>')
    fl = r.layer(16, 18.6, f'<div class="feedwrap"><div class="plane" id="plane">{"".join(cards)}</div></div>', style="background:#141518")
    r.js(f'tl.fromTo("#plane",{{rotationX:26,rotationZ:-9,y:-150,z:-300}},{{rotationX:18,rotationZ:-5,y:-1380,z:-80,duration:{r.s(2.6)},ease:"power2.inOut"}},{r.s(16)})')
    r.cue(16, "whoosh", 0.9)
    r.cue(17, "tick", 0.8); r.cue(17.5, "tick", 0.8); r.cue(18, "tick", 0.8)
    r.flash(18.6, peak=0.7)

    # 06 THE PLAYER: the new video, chapters = what the channel promises
    pl = ('<div class="player" id="pl"><div class="pscreen" style="background-image:url(' + th["rohit_doc"] + ')"><div class="pshade"></div>'
          '<span class="newchip">NEW</span><div class="pbar"><i class="pseg" style="left:0;width:32.6%"></i><i class="pseg" style="left:33.6%;width:32.6%"></i>'
          '<i class="pseg" style="left:67.2%;width:32.8%"></i><div class="pfill" id="pf"></div><i class="pknob" id="pk" style="left:0"></i>'
          '<div class="ptip" id="tp0" style="left:16%">Researched</div><div class="ptip" id="tp1" style="left:50%">Fact-checked</div>'
          '<div class="ptip" id="tp2" style="left:84%">Told in Hindi</div></div></div>'
          f'<div class="ptitle">{esc(VIDEOS[0][1])}</div><div class="prow">{avatar(52)}The Cricket Lounge<span style="flex:1"></span>'
          '<span class="sub">Subscribe</span></div></div>')
    words = ('<div class="pwords"><div class="ptag mono" id="ptg">New long-form story</div>'
             + "".join(f'<div class="pw"><span id="pw{k}" style="{"color:" + RED if k == 3 else ""}">{w}</span></div>'
                       for k, w in enumerate(["Researched.", "Fact-checked.", "Told in Hindi.", "Every week."])) + '</div>')
    r.layer(18.6, 24, pl + words, cls="dotgrid", style="background:#141518")
    r.js(f'tl.fromTo("#pl",{{scale:0.62,x:-380,y:60,rotation:-4}},{{scale:1,x:0,y:0,rotation:0,duration:{r.s(1.3)},ease:"expo.out"}},{r.s(18.6)})')
    r.js(f'tl.fromTo("#pl",{{y:0}},{{y:-14,duration:{r.s(4)},ease:"none",immediateRender:false}},{r.s(20)})')
    r.js(f'tl.fromTo("#ptg",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:{r.s(0.6)},ease:"power3.out"}},{r.s(19.4)})')
    r.section(20, "THE PLAYER")
    pos = [0.16, 0.5, 0.84, 1.0]
    for k in range(4):
        b = 20 + k
        r.js(f'tl.fromTo("#pw{k}",{{yPercent:110}},{{yPercent:0,duration:{r.s(0.7)},ease:"expo.out"}},{r.s(b)})')
        r.js(f'tl.to("#pf",{{scaleX:{pos[k]},duration:{r.s(0.35)},ease:"expo.out"}},{r.s(b)})')
        r.js(f'tl.to("#pk",{{left:"{pos[k] * 100}%",duration:{r.s(0.35)},ease:"expo.out"}},{r.s(b)})')
        if k < 3:
            r.js(f'tl.set("#tp{k}",{{opacity:1}},{r.s(b)})')
            r.js(f'tl.set("#tp{k}",{{opacity:0}},{r.s(b + 0.95)})')
        r.cue(b, "hit" if k == 3 else "tick", 0.8 if k == 3 else 1.0)

    # 07 SUBSCRIBE: the climax, half-beat cuts
    r.section(24, "SUBSCRIBE")
    r.stripes_target(24, 24.5, inner_html='<div style="width:250px;height:250px;border-radius:50%;background:#141518;display:flex;align-items:center;justify-content:center"><div style="border-left:110px solid #fff;border-top:64px solid transparent;border-bottom:64px solid transparent;margin-left:30px"></div></div>')
    r.glitch_word(24.5, 25.5, "SUBSCRIBE", size=300, ink=C)
    r.kaleido(25.5, 26.5, [PLAY, BALL, TRI, PLAY])
    chips = ('<div class="chips">' + "".join(f'<div class="chip{" w" if k == 3 else ""}" id="cp{k}">{w}</div>'
                                            for k, w in enumerate(["Like", "Comment", "Share", "Subscribe"])) + '</div>')
    r.layer(26.5, 27.5, chips, cls="dotgrid", style="background:#141518")
    for k in range(4):
        r.js(f'tl.fromTo("#cp{k}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{r.s(0.35)},ease:"back.out(2.5)"}},{r.s(26.5 + 0.25 * k)})')
        r.cue(26.5 + 0.25 * k, "click", 0.9)
    r.noise(27.5, 28)

    # 08 FIN: the lockup, Subscribe -> Subscribed + bell
    r.section(28, "FIN")
    playdot = (f'<span id="lkp" style="position:relative;display:inline-block;width:96px;height:68px;border-radius:20px;background:{RED};margin:0 0 18px 26px;'
               f'box-shadow:0 0 40px rgba(254,222,92,.55)"><i style="position:absolute;left:38px;top:19px;border-left:28px solid #141518;border-top:15px solid transparent;border-bottom:15px solid transparent"></i></span>')
    extra = (f'<div class="lkrow" id="lkrow">{avatar(64)}<span class="hn">@The_CricketLounge</span>'
             '<span style="position:relative;display:inline-block"><span class="sub" id="sb0">Subscribe</span><span class="sub on" id="sb1" style="position:absolute;left:0;top:0;opacity:0">'
             '<svg width="26" height="26" viewBox="0 0 24 24" id="bell"><path fill="#F1F1F1" d="M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22zm7-6V11a7 7 0 0 0-5.5-6.84V3.5a1.5 1.5 0 0 0-3 0v.66A7 7 0 0 0 5 11v5l-2 2v1h18v-1z"/></svg>'
             'Subscribed</span></span></div>')
    mark = '<div class="tcl"><i class="tclbar" id="tbar"></i><span class="tcltx" id="ttx">TheCricketLounge</span></div>'
    r.lockup(28, 32, "", "CRICKET STORIES IN HINDI", "NEW STORY EVERY WEEK",
             tagline="THE CRICKET STORIES NOBODY TELLS YOU", extra=extra, mark=mark)
    # your logo builds itself: the yellow bar grows, then the wordmark wipes out from behind it
    r.js(f'tl.fromTo("#tbar",{{scaleY:0}},{{scaleY:1,duration:{r.s(0.5)},ease:"expo.out"}},{r.s(28)})')
    r.js(f'tl.fromTo("#ttx",{{clipPath:"inset(-80px 1500px -80px -80px)",x:-60,filter:"blur(10px)"}},{{clipPath:"inset(-80px -120px -80px -80px)",x:0,filter:"blur(0px)",duration:{r.s(1.1)},ease:"expo.out"}},{r.s(28.35)})')
    r.cue(28.35, "whoosh", 0.6)
    r.js(f'tl.fromTo("#lkrow",{{opacity:0,y:20}},{{opacity:1,y:0,duration:{r.s(0.7)},ease:"power3.out"}},{r.s(29.4)})')
    r.js(f'tl.to("#sb0",{{scale:0.9,duration:0.08,yoyo:true,repeat:1}},{r.s(30.5)})')
    r.js(f'tl.set("#sb0",{{opacity:0}},{r.s(30.5) + 0.16})')
    r.js(f'tl.set("#sb1",{{opacity:1}},{r.s(30.5) + 0.16})')
    r.js(f'tl.fromTo("#bell",{{rotation:0}},{{rotation:18,duration:0.09,yoyo:true,repeat:5,ease:"sine.inOut",transformOrigin:"50% 10%"}},{r.s(30.5) + 0.3})')
    r.cue(30.5, "click", 1.0)
    r.cue(30.5 + 0.35, "bell", 0.7)
    r.js(f'tl.to("#cam",{{opacity:0,duration:0.25}},{r.dur - 0.25})')
    r.write()
    return r


CHORDS = [(38, [62, 65, 69]), (34, [62, 65, 70]), (41, [60, 65, 69]), (36, [60, 64, 67])]

if __name__ == "__main__":
    r = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    if cmd == "preview":
        r.preview([0.6, 2.2, 3.5, 4.5, 5.6, 6.9, 7.8, 8.6, 9.6, 11.5, 12.6, 13.5, 14.8, 15.6, 16.8, 18.0, 19.2, 20.5, 22.5, 23.6,
                   24.2, 24.9, 26.0, 26.9, 27.7, 28.6, 29.8, 31.2], os.path.join(HERE, "out", "preview.png"))
    if cmd == "silent":  # video only, to a given path (the documentary uses a 30 fps copy)
        r.render(sys.argv[2])
        r.audio(sys.argv[2].replace(".mp4", ".wav"), CHORDS, intro_beats=4, drop_beat=28)
    if cmd == "render":
        os.makedirs(os.path.join(HERE, "final"), exist_ok=True)
        v = r.render(os.path.join(HERE, "out", "intro_silent.mp4"))
        a = r.audio(os.path.join(HERE, "out", "intro.wav"), CHORDS, intro_beats=4, drop_beat=28)
        r.mux(v, a, os.path.join(HERE, "final", "TheCricketLounge_Channel_Intro.mp4"))
    print("ok", r.dur)
