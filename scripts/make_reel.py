#!/usr/bin/env python3
"""
v2 "professional" cut of the monkey / 'Jal Sanrakshan' reel.

Usage:
  # 1) pre-grade + 2x upscale the source, extract audio (once)
  ffmpeg -i SRC.mp4 -vf "fps=30,scale=956:1700:flags=lanczos,eq=contrast=1.12:saturation=1.3:gamma=0.97,\
colorbalance=rm=0.04:bm=-0.05:rh=0.03:bh=-0.03,curves=all='0/0 0.5/0.47 1/1'" -pix_fmt rgb24 -f rawvideo BUILD/graded.rgb
  ffmpeg -i SRC.mp4 -vn -ac 2 -ar 48000 -f f32le BUILD/orig.f32
  # 2) render
  python3 make_reel.py BUILD out.mp4 cover.jpg
"""
import re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, OUT, COVER = sys.argv[1], sys.argv[2], sys.argv[3]
SW, SH, SC = 956, 1700, 2.0
OW, OH, FPS, SR = 1080, 1920, 30, 48000
NSRC = 528
frames = np.memmap(f"{W}/graded.rgb", dtype=np.uint8, mode="r", shape=(NSRC, SH, SW, 3))

def src_frame(t): return frames[min(NSRC - 1, max(0, int(round(t * FPS))))]
def clamp01(x): return min(1.0, max(0.0, x))
def ease(x): x = clamp01(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp01(x); return 1 - (1 - x) ** 3
def lerp(a, b, x): return a + (b - a) * x

# =============================== TIMELINE ===================================
# crop = (cx, cy, cw) in ORIGINAL 478x850 source px; ch = cw*16/9
OPEN_CROP = (230, 470, 380)          # wide: sign below, monkey above
MONKEY_WIDE = (205, 298)             # monkey position in src frame 0.3
SIGN_BOX = (115, 600, 305, 682)      # sign position in src frame 0.3
segs = [
  dict(name="open",   dur=1.7,  src=lambda u: 0.3, ring=True, label=True,
       crop=lambda u: (lerp(230, 224, u), lerp(470, 455, u), lerp(380, 350, u))),
  dict(name="close",  dur=2.0,  src=lambda u: lerp(4.5, 6.5, u), flash=True,
       crop=lambda u: (lerp(266, 262, u), 250, lerp(250, 212, ease(u)))),
  dict(name="drink",  dur=2.6,  src=lambda u: lerp(6.7, 9.3, u),
       crop=lambda u: (lerp(258, 245, u), 267, lerp(300, 285, u))),
  dict(name="family", dur=2.7,  src=lambda u: lerp(13.6, 16.3, u),
       crop=lambda u: (lerp(268, 215, ease((u - .42) / .58)), 374, 420)),
  dict(name="final",  dur=2.2,  src=lambda u: lerp(16.5, 17.0, eout(u * 1.6)), flash=True, punch=True,
       crop=lambda u: (lerp(165, 160, u), 245, lerp(235, 205, eout(u)))),
  dict(name="loop",   dur=0.35, src=lambda u: 0.3, ring=False,
       crop=lambda u: tuple(lerp(a, b, eout(u)) for a, b in zip((205, 330, 200), OPEN_CROP))),
]
t = 0
for s in segs: s["start"] = t; t += s["dur"]
TOTAL = t
S = {s["name"]: s["start"] for s in segs}

# (start, end, text, y_top)   *word* -> yellow highlight
captions = [
  (0.00,              0.85,              "Board: *'Paani bachao'* 🙏", 760),
  (0.85,              S["close"],        "Bandar: *'Ruk, main dikhata hoon'* 😎", 760),
  (S["close"] + .05,  S["drink"],        "'Jal sanrakshan? *Wo insaano ke liye hai'* 😌", 260),
  (S["drink"],        S["family"],       "Nal band karna? *Syllabus mein nahi tha* 🤡", 1130),
  (S["family"] + .6,  S["final"],        "Fir *poora khandaan* bula liya 😭", 1130),
  (S["final"] + .1,   S["loop"],         "Society group mein: *'Tank kisne khaali kiya??'* 💀", 1130),
]

# ============================== TYPOGRAPHY ==================================
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
EMO_RE = re.compile("([\U0001F300-\U0001FAFF☀-➿⭐️‍]+)")
_ecache = {}

def emoji_img(ch, size):
    k = (ch, size)
    if k not in _ecache:
        e = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(e).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
        e = e.crop(e.getbbox())
        _ecache[k] = e.resize((size, int(size * e.height / e.width)), Image.LANCZOS)
    return _ecache[k]

def render_caption(text, size=68, maxw=940, stroke=9):
    font = ImageFont.truetype(FONT, size)
    # words -> units (emoji-only words glue to previous word so they never orphan)
    units, yellow = [], False
    for w in text.split(" "):
        y0, y1 = w.startswith("*"), w.endswith("*")
        if y0: yellow = True
        item = (w.strip("*"), yellow)
        if y1: yellow = False
        if EMO_RE.fullmatch(item[0]) and units: units[-1].append(item)
        else: units.append([item])
    def pw(part):
        if EMO_RE.fullmatch(part): return int(size * 1.12) * len(part.replace("️", ""))
        return font.getlength(part)
    def ww(w): return sum(pw(p) for p in EMO_RE.split(w) if p)
    space = font.getlength(" ")
    def uw(u): return sum(ww(w) for w, _ in u) + space * (len(u) - 1)
    def wrap(limit):
        lines, cur, cw = [], [], 0
        for u in units:
            x = uw(u)
            if cur and cw + space + x > limit: lines.append((cur, cw)); cur, cw = [], 0
            cw = cw + (space if cur else 0) + x; cur.append(u)
        if cur: lines.append((cur, cw))
        return lines
    lines = wrap(maxw); n = len(lines)
    lo, hi = 200, maxw                       # balance: narrowest width with same line count
    while hi - lo > 4:
        mid = (lo + hi) / 2
        if len(wrap(mid)) <= n: hi = mid
        else: lo = mid
    lines = wrap(hi)
    lh = int(size * 1.2)
    pad = stroke + 24
    img = Image.new("RGBA", (int(maxw + 2 * pad), lh * len(lines) + 2 * pad), (0, 0, 0, 0))
    txt = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    emo = []
    for li, (us, lw) in enumerate(lines):
        x = (img.width - lw) / 2; y = pad + li * lh
        for u in us:
            for w, yl in u:
                for part in EMO_RE.split(w):
                    if not part: continue
                    if EMO_RE.fullmatch(part):
                        for ch in part.replace("️", ""):
                            emo.append((emoji_img(ch, int(size * 1.0)), int(x + size * .06), int(y + size * .1)))
                            x += int(size * 1.12)
                    else:
                        d.text((x, y), part, font=font, fill=(255, 214, 0) if yl else (255, 255, 255),
                               stroke_width=stroke, stroke_fill=(10, 10, 10))
                        x += font.getlength(part)
                x += space
    # soft drop shadow for depth
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(txt.getchannel("A").point(lambda a: int(a * .55)).filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(sh, (0, 8)); img.alpha_composite(txt)
    for e, ex, ey in emo: img.alpha_composite(e, (ex, ey))
    return img.crop(img.getbbox())

def render_label(text):
    f = ImageFont.truetype(FONT_B, 38)
    tw = int(f.getlength(text)); h = 64
    im = Image.new("RGBA", (tw + 48, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, h - 1), radius=16, fill=(255, 255, 255, 235))
    d.text((24, 11), text, font=f, fill=(20, 20, 20))
    return im

def ring_patch(r, width=11):
    ss = 3; R = int(r * 1.3) + width * 2
    p = Image.new("RGBA", (2 * R * ss, 2 * R * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.ellipse((R * ss - r * 1.25 * ss, R * ss - r * ss, R * ss + r * 1.25 * ss, R * ss + r * ss),
              outline=(255, 40, 40, 255), width=width * ss)
    return p.resize((2 * R, 2 * R), Image.LANCZOS), R

cap_imgs = [render_caption(c[2]) for c in captions]
label = render_label("“Water conservation: a need AND a duty”")

def pop_scale(dt):
    if dt < 0.08: return lerp(0.6, 1.07, eout(dt / 0.08))
    if dt < 0.16: return lerp(1.07, 1.0, (dt - 0.08) / 0.08)
    return 1.0

def to_screen(px, py, cx, cy, cw):
    ch = cw * 16 / 9
    return (px - (cx - cw / 2)) / cw * OW, (py - (cy - ch / 2)) / ch * OH

def compose(tt, rng, cover=False):
    s = next(x for x in reversed(segs) if tt >= x["start"] - 1e-9)
    u = (tt - s["start"]) / s["dur"]; ls = tt - s["start"]
    cx, cy, cw = s["crop"](u)
    if s.get("punch") and ls < 0.25:                  # impact shake on the punchline
        k = (1 - ls / 0.25) * 5; cx += rng.uniform(-k, k); cy += rng.uniform(-k, k)
    ch = cw * 16 / 9
    cx = min(478 - cw / 2, max(cw / 2, cx)); cy = min(850 - ch / 2, max(ch / 2, cy))
    box = tuple(v * SC for v in (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    im = Image.fromarray(np.asarray(src_frame(s["src"](u)))).transform((OW, OH), Image.EXTENT, box, Image.BICUBIC).convert("RGBA")
    if s.get("label"):
        sx0, sy0 = to_screen(SIGN_BOX[0], SIGN_BOX[1], cx, cy, cw); sx1, _ = to_screen(SIGN_BOX[2], 0, cx, cy, cw)
        a = clamp01((ls - .15) / .15)
        if a > 0:
            l = label.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * a)))
            im.alpha_composite(l, (int(max(20, min(OW - l.width - 20, (sx0 + sx1) / 2 - l.width / 2))), int(sy0 - l.height - 18)))
    if s.get("ring"):
        mx, my = to_screen(*MONKEY_WIDE, cx, cy, cw)
        r = 90 * (pop_scale(ls) if not cover else 1)
        p, R = ring_patch(r); im.alpha_composite(p, (int(mx - R), int(my - R)))
    if s.get("flash") and ls < 0.1:
        im.alpha_composite(Image.new("RGBA", (OW, OH), (255, 255, 255, int(170 * (1 - ls / 0.1)))))
    for (a, b, _, y), ci in zip(captions, cap_imgs):
        if a <= tt < b:
            k = 1.0 if cover else pop_scale(tt - a)
            c = ci if k == 1.0 else ci.resize((int(ci.width * k), int(ci.height * k)), Image.BICUBIC)
            im.alpha_composite(c, (int((OW - c.width) / 2), int(y + (ci.height - c.height) / 2)))
    return im

# ================================= AUDIO ====================================
orig = np.fromfile(f"{W}/orig.f32", dtype=np.float32).reshape(-1, 2).mean(1)
bed_src = {"open": 0.0, "close": 4.5, "drink": 6.7, "family": 13.6, "final": 9.3, "loop": 11.3}
N = int(TOTAL * SR); bed = np.zeros(N, np.float32)
for s in segs:
    n = int(s["dur"] * SR); a = int(s["start"] * SR); ss = int(bed_src[s["name"]] * SR)
    ch = orig[ss:ss + n].copy(); f = min(len(ch) // 2, int(.015 * SR)); r = np.linspace(0, 1, f)
    ch[:f] *= r; ch[-f:] *= r[::-1]; bed[a:a + len(ch)] += ch * (1.0 if s["name"] != "final" else .5)
bed *= 2.0

rng = np.random.default_rng(1)
def tt_(d): return np.arange(int(d * SR)) / SR
def env(n, a=.005, r=.1):
    e = np.ones(n); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def lp(x, k): return np.convolve(x, np.ones(k) / k, mode="same")
def sine_sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def gulp():
    t = tt_(.13); return .45 * sine_sweep(np.linspace(260, 90, len(t))) * np.exp(-t * 22)
def scratch():
    t = tt_(.32); mod = np.sin(2 * np.pi * 9 * t) ** 2
    x = lp(rng.standard_normal(len(t)), 6) * (.3 + mod) + .4 * sine_sweep(300 + 900 * mod) * mod
    return .4 * x * env(len(t), .003, .06)
def whoosh(d=.4):
    t = tt_(d); return .5 * lp(rng.standard_normal(len(t)), 14) * np.sin(np.pi * t / d) ** 2
def boom():
    t = tt_(1.0); x = sine_sweep(70 * np.exp(-t * 1.5) + 40) * np.exp(-t * 3.2)
    return .7 * (np.tanh(3 * x) + .25 * lp(rng.standard_normal(len(t)), 30) * np.exp(-t * 25))
def boing():
    t = tt_(.45); return .38 * sine_sweep(220 + 180 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5) + 200 * t) * np.exp(-t * 6)
def pop():
    t = tt_(.08); return .3 * sine_sweep(np.linspace(900, 300, len(t))) * np.exp(-t * 50)
def ding():
    t = tt_(.6); return .18 * (np.sin(2 * np.pi * 1318 * t) + .5 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 7)
def sad_trombone():
    out = []
    for i, (f0, d) in enumerate([(293.7, .3), (277.2, .3), (261.6, .3), (246.9, .9)]):
        t = tt_(d); vib = 1 + (.03 * np.sin(2 * np.pi * 6 * t) * np.clip(t * 3, 0, 1) if i == 3 else 0 * t)
        ph = 2 * np.pi * np.cumsum(f0 * vib) / SR
        out.append(lp(sum(np.sin(k * ph) / k for k in range(1, 9)), 5) * env(len(t), .03, .08 if i < 3 else .4))
    return .2 * np.concatenate(out)

sfx = [(0.0, pop()), (0.02, ding()), (0.85, pop()),
       (S["close"] - .25, whoosh(.3)), (S["close"], scratch()),
       (S["close"] + .35, gulp()), (S["close"] + .75, gulp()), (S["close"] + 1.15, gulp()), (S["close"] + 1.55, gulp()),
       (S["drink"] - .2, whoosh(.3)), (S["drink"], pop()), (S["drink"] + 1.3, boing()),
       (S["family"] - .2, whoosh(.3)), (S["family"] + .6, boing()), (S["family"] + .75, pop()),
       (S["final"], boom()), (S["final"] + .35, sad_trombone()),
       (S["loop"] - .05, whoosh(.4))]
fx = np.zeros(N, np.float32)
for at, x in sfx:
    a = int(at * SR); x = x[:max(0, N - a)]; fx[a:a + len(x)] += x
mix = bed + fx; mix = mix / np.abs(mix).max() * .89
with wave.open(f"{W}/mix_v2.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([mix, mix], 1) * 32767).astype("<i2").tobytes())

# ================================ VIDEO =====================================
enc = subprocess.Popen([
  "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS),
  "-i", "-", "-i", f"{W}/mix_v2.wav",
  "-vf", "unsharp=5:5:0.75:5:5:0.0,vignette=angle=PI/6,noise=alls=3:allf=t",
  "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
  "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
  "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT],
  stdin=subprocess.PIPE)
rng = np.random.default_rng(7)
nf = int(round(TOTAL * FPS))
for i in range(nf):
    enc.stdin.write(compose(i / FPS, rng).convert("RGB").tobytes())
enc.stdin.close(); enc.wait()

# ================================ COVER =====================================
cov = Image.fromarray(np.asarray(src_frame(0.3))).transform(
    (OW, OH), Image.EXTENT, tuple(v * SC for v in (230 - 190, 470 - 337.8, 230 + 190, 470 + 337.8)), Image.BICUBIC).convert("RGBA")
mx, my = to_screen(*MONKEY_WIDE, 230, 470, 380); p, R = ring_patch(95, 13); cov.alpha_composite(p, (int(mx - R), int(my - R)))
sx0, sy0 = to_screen(SIGN_BOX[0], SIGN_BOX[1], 230, 470, 380); sx1, _ = to_screen(SIGN_BOX[2], 0, 230, 470, 380)
cov.alpha_composite(label, (int((sx0 + sx1) / 2 - label.width / 2), int(sy0 - label.height - 18)))
y = 700
for line in ("BOARD:", "*'PAANI BACHAO'* 🙏", "BANDAR: 😎🚰"):
    ti = render_caption(line, size=84, maxw=1040); cov.alpha_composite(ti, ((OW - ti.width) // 2, y)); y += ti.height - 4
cov.convert("RGB").save(COVER, quality=93)
print(f"TOTAL {TOTAL:.2f}s frames {nf} rc {enc.returncode}")
