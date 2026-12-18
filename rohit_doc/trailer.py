#!/usr/bin/env python3
"""Cold-open trailer + channel sting that runs before the documentary's hook.

    python3 trailer.py  ->  hf/intro/index.html, out/intro_audio.wav

0 - 20 s   letterboxed trailer: fast cuts, white flashes, lines lifted from the VO itself, a silence drop
           before "Rohit khatam", then the title slam (ROHIT SHARMA / The Most Talented Man).
20 - 25 s  theCricketLounge sting: yellow wipe, logo, the letterbox bars open up, cut to the hook.
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "kohli_countdown"))
import doc as D  # noqa: E402
import sfx  # noqa: E402
from music import add as madd, hz, kick, lp, hp, pad_chord, pluck, reverb  # noqa: E402
from sfx import SR  # noqa: E402

W, H, Y = D.W, D.H, D.Y
BAR = 138          # 2.39:1 letterbox inside 1920x1080
TITLE = 20.0       # title slam
STING = 22.8       # channel sting starts
TOTAL = 25.8

# VO lines, cut out of out/vo.wav at the pauses (checked against the whisper transcript)
LINES = [  # (place at, src start, src end, subtitle)
    (0.80, 505.93, 509.45, "Aur phir aaya 19 November 2023."),
    (4.70, 585.43, 586.05, "Rohit..."),
    (5.55, 589.97, 591.21, "...ab captain nahi rahe."),
    (7.20, 712.17, 716.67, "\"I have stood down from this Test, but I am not going anywhere.\""),
    (15.00, 778.01, 780.77, "Unhone kaha, \"I lost my captaincy.\""),
    (18.50, 45.17, 46.47, "Har baar duniya ne kaha, \"Rohit khatam.\""),
]
FLASHES = [0.5, 4.5, 7.0, 11.9, 12.6, 13.3, 14.0, 14.8, 18.4, TITLE]
SILENCE = (17.75, 18.4)
CLIP_AUDIO = [  # (place at, clip, src start, dur, gain): real stadium sound under the cuts
    (0.5, "ahmedabad_dejected", 0.0, 4.0, 0.35),
    (11.9, "knock_264", 25.0, 0.7, 0.6),
    (13.3, "mi_5_trophies", 0.0, 0.7, 0.5),
]

EXTRA_CSS = f"""
.lbx{{position:absolute;left:0;right:0;height:{BAR}px;background:#000;z-index:900}}
.flash{{position:absolute;inset:0;background:#fff;opacity:0;z-index:890;pointer-events:none}}
.tsub{{position:absolute;left:0;right:0;bottom:{(BAR - 46) // 2}px;text-align:center;z-index:960}}
.tsub span{{display:inline-block;max-width:1500px;color:#fff;font-size:30px;font-weight:600;line-height:1.3;letter-spacing:.01em}}
.ttl{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.ttl45{{position:absolute;left:0;right:0;top:50%;transform:translateY(-54%);text-align:center;font-size:620px;font-weight:900;letter-spacing:-0.05em;line-height:1;color:transparent;-webkit-text-stroke:2px rgba(254,222,92,.16)}}
.ttlname{{position:relative;overflow:hidden;font-size:184px;font-weight:900;letter-spacing:-0.035em;line-height:1.02;padding:0 .04em .06em;color:#fff}}
.ttlname span{{display:inline-block}}
.ttlbar{{position:relative;width:180px;height:6px;background:{Y};margin:26px 0 30px;transform-origin:center}}
.ttlsub{{position:relative;font-size:50px;font-weight:700;letter-spacing:.02em;color:{Y}}}
.shine{{position:absolute;inset:0;background:linear-gradient(105deg,transparent 40%,rgba(255,255,255,.18) 50%,transparent 60%);mix-blend-mode:screen}}
.sting{{position:absolute;inset:0;overflow:hidden;z-index:970}}
.swy{{position:absolute;inset:0;background:{Y}}}
.swd{{position:absolute;inset:0;background:#141518;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.swd img{{width:720px}}
.swl{{width:260px;height:5px;background:{Y};margin-top:34px;transform-origin:center}}
.blk{{position:absolute;inset:0;background:#000;opacity:0;z-index:999}}
"""


def build_html():
    D.OFF[0] = 0.0
    D.els.clear(); D.js.clear(); D.events.clear()
    E = D.add; A = D.anim

    # black open, then the shots
    D.vfull("ahmedabad_dejected", 0.5, 4.5, 0.0)
    D.photo("hardik_mi_unveil", 4.5, 7.0, side="center", box=(1300, 690))
    D.photo("rohit_sydney_bench", 7.0, 11.9, side="center", box=(1300, 690))
    D.stat(11.9, 12.6, "264", "in one ODI innings", vid="knock_264", vin=25, size=260, quick=True)
    D.stat(12.6, 13.3, "5", "tons in one World Cup", img="rohit_wc19_ton_raise", size=300, quick=True)
    D.stat(13.3, 14.0, "5", "IPL titles as captain", vid="mi_5_trophies", vin=0, size=300, quick=True)
    D.stat(14.0, 14.8, "2", "ICC trophies as captain", img="rohit_trophy_2025", size=300, quick=True)
    D.vcard("barbados_interview", 14.8, SILENCE[0], 4.0, "center", box=(480, 700))
    # silence drop: pure black (nothing drawn between SILENCE[0] and SILENCE[1])
    D.words(SILENCE[1], TITLE, ["Har baar duniya ne kaha:", "ROHIT KHATAM."], hi=("ROHIT KHATAM.",), img="rohit_sydney_balcony", size=118)

    # title slam
    D.backdrop(TITLE, STING - TITLE)
    E(f'<div class="clip ttl" {D.clip_attrs(TITLE, STING - TITLE)} style="z-index:{D.z()}"><div class="ttl45" id="t45">45</div>'
      f'<div class="ttlname" id="tn"><span>ROHIT SHARMA</span><div class="shine" id="tsh"></div></div><div class="ttlbar" id="tb"></div>'
      f'<div class="ttlsub" id="ts">The Most Talented Man</div></div>')
    A(f'tl.fromTo("#t45",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:2.6,ease:"power2.out"}},{TITLE})')
    A(f'tl.fromTo("#tn span",{{yPercent:110,letterSpacing:"0.12em"}},{{yPercent:0,letterSpacing:"-0.035em",duration:0.9,ease:"expo.out"}},{TITLE + 0.05})')
    A(f'tl.fromTo("#tsh",{{xPercent:-120}},{{xPercent:120,duration:1.1,ease:"power2.inOut"}},{TITLE + 0.8})')
    A(f'tl.fromTo("#tb",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},{TITLE + 0.45})')
    A(f'tl.fromTo("#ts",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.6,ease:"power3.out"}},{TITLE + 0.7})')
    A(f'tl.fromTo("#tn",{{scale:1.0}},{{scale:1.04,duration:{STING - TITLE},ease:"none"}},{TITLE})')

    # channel sting
    sd = TOTAL - STING
    E(f'<div class="clip sting" {D.clip_attrs(STING, sd)}><div class="swy" id="sy"></div><div class="swd" id="sd">'
      f'<img id="sl" src="../media/logo.png"><div class="swl" id="sw"></div></div></div>')
    A(f'tl.fromTo("#sy",{{xPercent:-100}},{{xPercent:0,duration:0.38,ease:"power3.in"}},{STING})')
    A(f'tl.fromTo("#sd",{{xPercent:-100}},{{xPercent:0,duration:0.42,ease:"expo.out"}},{STING + 0.38})')
    A(f'tl.fromTo("#sl",{{opacity:0,scale:0.82,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.7,ease:"expo.out"}},{STING + 0.6})')
    A(f'tl.fromTo("#sl",{{scale:1}},{{scale:1.05,duration:{sd - 1.3:.2f},ease:"none"}},{STING + 1.3})')
    A(f'tl.fromTo("#sw",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.out"}},{STING + 0.9})')
    E('<div class="blk" id="blk"></div>')
    A(f'tl.to("#blk",{{opacity:1,duration:0.35,ease:"power1.in"}},{TOTAL - 0.35})')

    # letterbox bars: on for the trailer, open up under the sting
    E('<div class="lbx" id="lbt" style="top:0"></div><div class="lbx" id="lbb" style="bottom:0"></div>')
    A(f'tl.to("#lbt",{{yPercent:-100,duration:0.4,ease:"power2.in"}},{STING})')
    A(f'tl.to("#lbb",{{yPercent:100,duration:0.4,ease:"power2.in"}},{STING})')

    # white flash on every cut
    E('<div class="flash" id="fl"></div>')
    for t in FLASHES:
        A(f'tl.fromTo("#fl",{{opacity:0.9}},{{opacity:0,duration:0.16,ease:"power2.out",immediateRender:false}},{t})')

    # subtitles sit inside the bottom bar
    for at, s0, s1, txt in LINES:
        E(f'<div class="clip tsub" {D.clip_attrs(at, s1 - s0 + 0.15)}><span>{D.esc(txt)}</span></div>')

    body = "\n".join(D.els)
    body = re.sub(r'class="clip credit"([^>]*?)z-index:\d+', r'class="clip credit"\1z-index:960', body)  # credits above the bars
    D.anim(f'tl.fromTo("#cam",{{scale:1.0,x:-4}},{{scale:1.012,x:4,duration:4.0,ease:"sine.inOut",repeat:7,yoyo:true}},0)')
    D.anim(f'tl.fromTo("#grainTop",{{x:0,y:0}},{{x:-48,y:-36,duration:{TOTAL},ease:"steps({int(TOTAL * 12)})"}},0)')
    D.anim(f'tl.to(".brand",{{opacity:0,duration:0.3}},{STING})')
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{D.CSS}{EXTRA_CSS}</style></head><body>
<div id="root" data-composition-id="root" data-width="{W}" data-height="{H}" data-fps="{D.FPS}" data-duration="{TOTAL}">
<div id="cam"><div id="world">
{body}
</div></div>
<div class="grain" id="grainTop"></div>
<div class="follow"><i></i>True cricket fan? Subscribe to theCricketLounge</div>
<div class="brand"><img src="../media/logo.png"></div>
</div>
<script src="../media/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{paused:true}});
{(";" + chr(10)).join(D.js)};
tl.set({{}},{{}},{TOTAL});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
</script></body></html>"""
    d = os.path.join(D.HF, "intro")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(html)


# ----------------------------------------------------------------------------- audio

def read(path, t0=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t0), "-i", path] + (["-t", str(dur)] if dur else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)


def fade(x, a=0.02, r=0.04):
    n = len(x)
    e = np.ones(n)
    na, nr = int(SR * a), int(SR * r)
    e[:na] = np.linspace(0, 1, na)
    e[n - nr:] = np.linspace(1, 0, nr)
    return x * e


def build_audio():
    n = int(SR * TOTAL)
    vo_full = read(os.path.join(HERE, "out", "vo.wav"))
    vpk = np.abs(vo_full).max()
    vo = np.zeros(n); mus = np.zeros(n); fx = np.zeros(n); amb = np.zeros(n)
    for at, s0, s1, _ in LINES:
        seg = vo_full[int(s0 * SR): int(s1 * SR)]
        madd(vo, fade(seg / vpk * 0.9), at)

    # music: dark D-minor drone + accelerating heartbeat + riser into the silence, then the title boom
    for t0 in np.arange(0.0, SILENCE[0], 3.0):
        madd(mus, lp(pad_chord([50, 53, 57] if int(t0 / 3) % 2 == 0 else [49, 52, 57], 3.2), 1300), t0, 0.32)
        madd(mus, np.sin(2 * np.pi * hz(26) * np.arange(int(SR * 3.2)) / SR) * np.exp(-np.arange(int(SR * 3.2)) / SR * 0.5), t0, 0.3)
    hb = sfx.heartbeat()
    t, gap = 0.2, 1.0
    while t < SILENCE[0] - 0.3:
        madd(mus, hb, t, 0.55 + 0.35 * t / SILENCE[0])
        t += gap
        gap = max(0.42, gap * 0.93)
    for k, t in enumerate(np.arange(11.9, 14.8, 0.35)):  # ticking hats over the stat flashes
        madd(mus, pluck(81 if k % 2 else 74, 0.25), t, 0.07)
    madd(mus, sfx.riser(SILENCE[0] - 14.8), 14.8, 0.5)
    madd(mus, lp(pad_chord([45, 52, 57], TITLE - SILENCE[1] + 0.3), 900), SILENCE[1], 0.3)
    madd(mus, lp(pad_chord([50, 57, 62, 65], STING - TITLE + 0.6), 1800), TITLE, 0.45)
    for k, m in enumerate([62, 65, 69, 74]):
        madd(mus, pluck(m, 1.4), TITLE + 0.5 + k * 0.32, 0.12)

    # sfx: hit + whoosh on every flash, big boom on the title, sting whooshes, logo hit, a soft chime
    for t in FLASHES:
        if t != TITLE:
            madd(fx, lp(sfx.impact(0.6), 3000), t, 0.45)
            madd(fx, lp(sfx.whoosh(0.35), 5000), max(0, t - 0.25), 0.35)
    madd(fx, lp(sfx.impact(2.2), 900), TITLE, 1.0)
    madd(fx, sfx.impact(1.0), TITLE, 0.4)
    madd(fx, lp(sfx.whoosh(0.5), 6000), STING - 0.1, 0.6)
    madd(fx, lp(sfx.whoosh(0.5), 4000), STING + 0.3, 0.5)
    madd(fx, lp(sfx.impact(0.9), 2500), STING + 0.62, 0.6)
    madd(fx, sfx.ding(1.2, 1568), STING + 0.66, 0.18)
    madd(fx, sfx.ding(1.2, 2093), STING + 0.78, 0.12)

    for at, clip, s0, dur, g in CLIP_AUDIO:
        a = read(os.path.join(HERE, "clips", clip + ".mp4"), s0, dur)
        madd(amb, fade(a / (np.abs(a).max() + 1e-9), 0.05, 0.2), at, g)

    # duck music + ambience under the voice
    on = np.zeros(n)
    for at, s0, s1, _ in LINES:
        on[int(at * SR): int((at + s1 - s0) * SR)] = 1
    duck = np.convolve(np.where(on > 0, 0.5, 1.0), np.ones(2205) / 2205, "same")
    bed = (reverb(mus, 1.6, 0.3) * 0.5 + amb * 0.5) * duck + fx * 0.45
    mix = vo + bed
    # the silence drop: everything out
    a0, a1 = int(SILENCE[0] * SR), int(SILENCE[1] * SR)
    g = np.ones(n)
    g[a0 - 2205:a0] = np.linspace(1, 0, 2205)
    g[a0:a1] = 0
    mix[:n] *= g
    mix = hp(mix, 30)
    tt = np.arange(n) / SR
    mix *= np.clip((TOTAL - tt) / 0.4, 0, 1)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.92
    with wave.open(os.path.join(HERE, "out", "intro_audio.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).clip(-32767, 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    build_html()
    build_audio()
    print("intro", TOTAL, "s")
