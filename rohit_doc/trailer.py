#!/usr/bin/env python3
"""Cold-open trailer that runs before the documentary's hook (the 15 s channel intro from channel_intro/ follows it).

    python3 trailer.py  ->  hf/intro/index.html, out/intro_audio.wav

0 - 2 s    hook: Rohit himself at a post-match presentation, "I lost my captaincy."
2 - 19 s   letterboxed black-and-white "coming up next" trailer: fast cuts, white flashes, lines lifted from the VO itself, a silence drop
           before "Rohit khatam".
19 - 22 s  title slam (in colour) (How ROHIT SHARMA Became India's Greatest Captain… / Against All Odds); the letterbox bars open, cut to the channel intro.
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
HOOK = 2.0         # Rohit's own words open the video; everything after shifts by this
HOOK_SRC = (12.70, 14.00)   # "I lost my captaincy" in clips/lost_captaincy.mp4
HOOK_AT = 0.04              # his words start on the first frame (video starts at 12.66, so lips stay in sync)
TITLE = 17.1 + HOOK  # title slam
TOTAL = 19.9 + HOOK  # then the 15 s channel intro (channel_intro/) follows, then the hook
STING = TOTAL      # the old 3 s logo sting is replaced by the channel intro

# VO lines, cut out of out/vo.wav at the pauses (checked against the whisper transcript)
LINES = [(HOOK + a, s0, s1, txt) for a, s0, s1, txt in [  # (place at, src start, src end, subtitle)
    (0.80, 505.93, 509.45, "Aur phir aaya 19 November 2023."),
    (4.70, 585.43, 586.05, "Rohit..."),
    (5.55, 589.97, 591.21, "...ab captain nahi rahe."),
    (7.20, 712.17, 716.67, "\"I have stood down from this Test, but I am not going anywhere.\""),
    (15.60, 45.17, 46.47, "Har baar duniya ne kaha, \"Rohit khatam.\""),
]]
FLASHES = [HOOK + t for t in (0.5, 4.5, 7.0, 11.9, 15.5)] + [TITLE]
SILENCE = (14.85 + HOOK, 15.5 + HOOK)
CLIP_AUDIO = [  # (place at, clip, src start, dur, gain): real stadium sound under the cuts
    (HOOK + 0.5, "ahmedabad_dejected", 0.0, 4.0, 0.35),
]

EXTRA_CSS = f"""
.lbx{{position:absolute;left:0;right:0;height:{BAR}px;background:#000;z-index:900}}
.flash{{position:absolute;inset:0;background:#fff;opacity:0;z-index:890;pointer-events:none}}
.tsub{{position:absolute;left:0;right:0;bottom:{(BAR - 46) // 2}px;text-align:center;z-index:960}}
.tsub span{{display:inline-block;max-width:1500px;color:#fff;font-size:30px;font-weight:600;line-height:1.3;letter-spacing:.01em}}
.ttl{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.ttl45{{position:absolute;left:0;right:0;top:50%;transform:translateY(-54%);text-align:center;font-size:620px;font-weight:900;letter-spacing:-0.05em;line-height:1;color:transparent;-webkit-text-stroke:2px rgba(254,222,92,.16)}}
.ttlhow{{position:relative;font-size:56px;font-weight:800;color:#fff;margin-bottom:4px}}
.ttlmid{{position:relative;font-size:64px;font-weight:800;color:#fff;margin-top:6px}}
.ttlmid b{{color:{Y};font-weight:800}}
.ttlname{{position:relative;overflow:hidden;font-size:168px;font-weight:900;letter-spacing:-0.035em;line-height:1.02;padding:0 .04em .06em;color:#fff}}
.ttlname span{{display:inline-block}}
.ttlbar{{position:relative;width:180px;height:6px;background:{Y};margin:24px 0 24px;transform-origin:center}}
.ttlsub{{position:relative;font-size:62px;font-weight:800;letter-spacing:.02em;color:{Y}}}
.shine{{position:absolute;inset:0;background:linear-gradient(105deg,transparent 40%,rgba(255,255,255,.18) 50%,transparent 60%);mix-blend-mode:screen}}
.sting{{position:absolute;inset:0;overflow:hidden;z-index:970}}
.swy{{position:absolute;inset:0;background:{Y}}}
.swd{{position:absolute;inset:0;background:#141518;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.swd img{{width:720px}}
.swl{{width:260px;height:5px;background:{Y};margin-top:34px;transform-origin:center}}
.blk{{position:absolute;inset:0;background:#000;opacity:0;z-index:999}}
#world{{filter:none}}
.cun{{position:absolute;left:0;right:0;justify-content:center;top:{(BAR - 44) // 2}px;height:44px;display:flex;align-items:center;gap:14px;z-index:965;color:#fff;font-size:26px;font-weight:800;letter-spacing:.16em}}
.cun svg{{height:30px;width:auto}}
.cun i{{width:10px;height:10px;border-radius:50%;background:#E5303B;margin-left:6px}}
"""


def build_html():
    D.OFF[0] = 0.0
    D.els.clear(); D.js.clear(); D.events.clear()
    E = D.add; A = D.anim

    # the hook: Rohit himself, then the black-and-white "coming up next" cuts
    D.vcard("lost_captaincy", 0.0, HOOK, HOOK_SRC[0] - HOOK_AT, "center", box=(800, 800), cap=1.12)
    D.vfull("ahmedabad_dejected", HOOK + 0.5, HOOK + 4.5, 0.0)
    D.photo("hardik_mi_unveil", HOOK + 4.5, HOOK + 7.0, side="center", box=(1300, 690))
    D.photo("rohit_sydney_bench", HOOK + 7.0, HOOK + 11.9, side="center", box=(1300, 690))
    D.vcard("barbados_interview", HOOK + 11.9, SILENCE[0], 4.0, "center", box=(480, 700))
    # silence drop: pure black (nothing drawn between SILENCE[0] and SILENCE[1])
    D.words(SILENCE[1], TITLE, ["Har baar duniya ne kaha:", "ROHIT KHATAM."], hi=("ROHIT KHATAM.",), img="rohit_sydney_balcony", size=118)

    # title slam
    D.backdrop(TITLE, STING - TITLE)
    E(f'<div class="clip ttl" {D.clip_attrs(TITLE, STING - TITLE)} style="z-index:{D.z()}"><div class="ttl45" id="t45">45</div>'
      f'<div class="ttlhow" id="th">How</div><div class="ttlname" id="tn"><span>ROHIT SHARMA</span><div class="shine" id="tsh"></div></div><div class="ttlmid" id="tm">Became India&#39;s <b>Greatest Captain…</b></div>'
      f'<div class="ttlbar" id="tb"></div><div class="ttlsub" id="ts">Against All Odds</div></div>')
    A(f'tl.fromTo("#th",{{opacity:0,y:-16}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{TITLE})')
    A(f'tl.fromTo("#tm",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{TITLE + 0.35})')
    A(f'tl.fromTo("#t45",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:2.6,ease:"power2.out"}},{TITLE})')
    A(f'tl.fromTo("#tn span",{{yPercent:110,letterSpacing:"0.12em"}},{{yPercent:0,letterSpacing:"-0.035em",duration:0.9,ease:"expo.out"}},{TITLE + 0.05})')
    A(f'tl.fromTo("#tsh",{{xPercent:-120}},{{xPercent:120,duration:1.1,ease:"power2.inOut"}},{TITLE + 0.8})')
    A(f'tl.fromTo("#tb",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"expo.out"}},{TITLE + 0.45})')
    A(f'tl.fromTo("#ts",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.6,ease:"power3.out"}},{TITLE + 0.8})')
    A(f'tl.fromTo("#tn",{{scale:1.0}},{{scale:1.04,duration:{STING - TITLE},ease:"none"}},{TITLE})')

    # colour comes back for the title
    A(f'tl.set("#world",{{filter:"grayscale(1) contrast(1.08)"}},{HOOK})')  # the recap goes black and white
    A(f'tl.set("#world",{{filter:"grayscale(0) contrast(1)"}},{TITLE})')
    # "coming up next" label in the top bar, over the trailer cuts
    E('<div class="cun" id="cun"><svg viewBox="0 0 40 24"><path d="M0 0 L18 12 L0 24Z M20 0 L38 12 L20 24Z" fill="#FEDE5C"/></svg>COMING UP NEXT<i id="cund"></i></div>')
    A(f'tl.fromTo("#cun",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.4,ease:"power3.out"}},{HOOK + 0.1})')
    A(f'tl.to("#cund",{{opacity:0.15,duration:0.5,ease:"none",repeat:{int((TITLE - HOOK) / 0.5)},yoyo:true}},{HOOK + 0.2})')
    A(f'tl.to("#cun",{{opacity:0,duration:0.25}},{TITLE - 0.25})')
    E(f'<div class="clip tsub" {D.clip_attrs(0, HOOK)}><span style="font-size:44px;font-weight:800;color:#FEDE5C">"I lost my captaincy."</span></div>')

    E('<div class="blk" id="blk"></div>')
    A(f'tl.to("#blk",{{opacity:1,duration:0.35,ease:"power1.in"}},{TOTAL - 0.35})')

    # letterbox bars: on for the trailer, open up under the sting
    E('<div class="lbx" id="lbt" style="top:0"></div><div class="lbx" id="lbb" style="bottom:0"></div>')
    A(f'tl.to("#lbt",{{yPercent:-100,duration:0.4,ease:"power2.in"}},{TOTAL - 0.4})')
    A(f'tl.to("#lbb",{{yPercent:100,duration:0.4,ease:"power2.in"}},{TOTAL - 0.4})')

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
    # the hook card is on screen from the very first frame (no fade-in)
    html = re.sub(r'(tl\.fromTo\("#vc\d+",)\{opacity:0,x:0,scale:0\.94\}(,\{opacity:1,x:0,scale:1,duration:0\.7,ease:"expo\.out"\},0\.0\))',
                  r'\1{opacity:1,x:0,scale:0.97}\2', html)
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
    hk = read(os.path.join(HERE, "clips", "lost_captaincy.mp4"), HOOK_SRC[0], HOOK_SRC[1] - HOOK_SRC[0])
    rms = lambda x: np.sqrt(np.mean(x ** 2)) + 1e-9
    ref = vo_full[int(505.93 * SR): int(509.45 * SR)] / vpk * 0.9
    madd(vo, fade(hk / rms(hk) * rms(ref), 0.01, 0.08), HOOK_AT)

    # music: dark D-minor drone + accelerating heartbeat + riser into the silence, then the title boom
    for t0 in np.arange(HOOK, SILENCE[0], 3.0):
        madd(mus, lp(pad_chord([50, 53, 57] if int(t0 / 3) % 2 == 0 else [49, 52, 57], 3.2), 1300), t0, 0.32)
        madd(mus, np.sin(2 * np.pi * hz(26) * np.arange(int(SR * 3.2)) / SR) * np.exp(-np.arange(int(SR * 3.2)) / SR * 0.5), t0, 0.3)
    hb = sfx.heartbeat()
    t, gap = HOOK + 0.2, 1.0
    while t < SILENCE[0] - 0.3:
        madd(mus, hb, t, 0.55 + 0.35 * t / SILENCE[0])
        t += gap
        gap = max(0.42, gap * 0.93)
    for k, t in enumerate([]):  # (stat flashes removed)
        madd(mus, pluck(81 if k % 2 else 74, 0.25), t, 0.07)
    madd(mus, sfx.riser(SILENCE[0] - HOOK - 11.9), HOOK + 11.9, 0.5)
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
    madd(fx, lp(sfx.whoosh(0.5), 5000), TOTAL - 0.45, 0.5)

    for at, clip, s0, dur, g in CLIP_AUDIO:
        a = read(os.path.join(HERE, "clips", clip + ".mp4"), s0, dur)
        madd(amb, fade(a / (np.abs(a).max() + 1e-9), 0.05, 0.2), at, g)

    # duck music + ambience under the voice
    on = np.zeros(n)
    on[int(HOOK_AT * SR): int((HOOK_AT + HOOK_SRC[1] - HOOK_SRC[0]) * SR)] = 1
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
