#!/usr/bin/env python3
"""Build the monkey / 'Jal Sanrakshan' comedy reel (1080x1920, 30fps)."""
import math, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W = sys.argv[1]                       # build dir with graded.rgb, orig.f32
OUT = sys.argv[2]
SW, SH, SC = 956, 1700, 2.0           # pre-scaled source (2x of 478x850)
OW, OH, FPS = 1080, 1920, 30
SR = 48000
NSRC = 528

frames = np.memmap(f"{W}/graded.rgb", dtype=np.uint8, mode="r", shape=(NSRC, SH, SW, 3))

def src_frame(t):
    return frames[min(NSRC - 1, max(0, int(round(t * FPS))))]

def ease(x):
    x = min(1, max(0, x));  return x * x * (3 - 2 * x)

def lerp(a, b, x): return a + (b - a) * x

# ---------------- captions ----------------
FONT = "/usr/share/fonts/truetype/inter/Inter-Black.ttf"
import glob
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
EMOJI = glob.glob("/usr/share/fonts/**/NotoColorEmoji*.ttf", recursive=True)[0]
EMO_RE = re.compile("([\U0001F300-\U0001FAFF☀-➿⭐️‍]+)")

def render_caption(text, size=76, maxw=960, stroke=10):
    """'*word*' -> yellow. Returns RGBA image."""
    font = ImageFont.truetype(FONT, size)
    efont = ImageFont.truetype(EMOJI, 109)
    # tokens: (word, yellow)
    words, yellow = [], False
    for w in text.split(" "):
        y0 = w.startswith("*"); y1 = w.endswith("*")
        if y0: yellow = True
        words.append((w.strip("*"), yellow))
        if y1: yellow = False
    def wwidth(w):
        tot = 0
        for part in EMO_RE.split(w):
            if not part: continue
            if EMO_RE.fullmatch(part): tot += int(size * 1.15) * len(part.replace("️", ""))
            else: tot += font.getlength(part)
        return tot
    space = font.getlength(" ")
    lines, cur, cw = [], [], 0
    for w, yl in words:
        ww = wwidth(w)
        if cur and cw + space + ww > maxw:
            lines.append((cur, cw)); cur, cw = [], 0
        cw = cw + (space if cur else 0) + ww; cur.append((w, yl, ww))
    if cur: lines.append((cur, cw))
    lh = int(size * 1.22)
    img = Image.new("RGBA", (maxw + 2 * stroke + 40, lh * len(lines) + 2 * stroke + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for li, (ws, lw) in enumerate(lines):
        x = (img.width - lw) / 2; y = stroke + 10 + li * lh
        for w, yl, ww in ws:
            for part in EMO_RE.split(w):
                if not part: continue
                if EMO_RE.fullmatch(part):
                    for ch in part.replace("️", ""):
                        e = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
                        ImageDraw.Draw(e).text((0, 0), ch, font=efont, embedded_color=True)
                        bb = e.getbbox()
                        if bb: e = e.crop(bb)
                        es = int(size * 1.05)
                        e = e.resize((es, int(es * e.height / max(1, e.width))), Image.LANCZOS)
                        img.alpha_composite(e, (int(x + size * 0.05), int(y + size * 0.08)))
                        x += int(size * 1.15)
                else:
                    fill = (255, 221, 0) if yl else (255, 255, 255)
                    d.text((x, y), part, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
                    x += font.getlength(part)
            x += space
    return img

# ---------------- timeline ----------------
# crop given as (cx, cy, cw) in ORIGINAL 478x850 source units
segs = [
  dict(name="hook",   dur=2.2, src=lambda u: lerp(4.5, 6.7, u),
       crop=lambda u: (lerp(266, 262, u), 250, lerp(250, 215, ease(u)))),
  dict(name="freeze", dur=0.3, src=lambda u: 6.7, shake=True,
       crop=lambda u: (262, 250, lerp(215, 185, ease(u * 2)))),
  dict(name="reveal", dur=2.6, src=lambda u: 0.3, flash=True,
       crop=lambda u: (lerp(210, 232, ease((u - .28) / .37)), lerp(640, 470, ease((u - .28) / .37)),
                       lerp(240, 380, ease((u - .28) / .37)))),
  dict(name="drink",  dur=4.0, src=lambda u: lerp(6.7, 10.7, u), flash=True,
       crop=lambda u: (lerp(258, 238, u), 267, lerp(300, 280, u))),
  dict(name="family", dur=3.0, src=lambda u: lerp(13.4, 16.4, u),
       crop=lambda u: (lerp(268, 215, ease((u - .45) / .55)), 374, 420)),
  dict(name="payoff", dur=2.4, src=lambda u: lerp(16.0, 17.55, u),
       crop=lambda u: (lerp(290, 298, u), 340, lerp(380, 360, u))),
]
t = 0
for s in segs: s["start"] = t; t += s["dur"]
TOTAL = t

S = {s["name"]: s["start"] for s in segs}
captions = [  # (start, end, text, y_top)
  (0.0,           S["freeze"] + .3, "Garmi mein bandar ka *asli jugaad* 😭🔥", 300),
  (S["reveal"]+.15, S["reveal"]+1.6, "Neeche board pe likha hai: *'JAL SANRAKSHAN'* 🙏", 300),
  (S["reveal"]+1.6, S["drink"],    "Aur theek uske *upar…* 👆💀", 1000),
  (S["drink"],    S["drink"] + 2.0, "Bandar: 'Jal sanrakshan? *Wo insaano ke liye hai'* 😎", 1120),
  (S["drink"]+2.0, S["family"],     "Nal band karna? *Syllabus mein nahi tha* 🤡", 1120),
  (S["family"]+.8, S["payoff"],    "Fir *poora khandaan* bula liya 😭😭", 1150),
  (S["payoff"],   TOTAL,            "Society group mein: *'Tank kisne khaali kiya??'* 🤡", 1150),
]
cap_imgs = [render_caption(c[2]) for c in captions]

def pop_scale(dt):
    if dt < 0.09: return lerp(0.55, 1.08, dt / 0.09)
    if dt < 0.18: return lerp(1.08, 1.0, (dt - 0.09) / 0.09)
    return 1.0

# ---------------- render video ----------------
enc = subprocess.Popen([
  "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS),
  "-i", "-", "-i", f"{W}/mix.wav",
  "-vf", "unsharp=5:5:0.7:5:5:0.0,vignette=angle=PI/6",
  "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
  "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

nf = int(round(TOTAL * FPS))
rng = np.random.default_rng(7)
for i in range(nf):
    tt = i / FPS
    s = next(x for x in reversed(segs) if tt >= x["start"] - 1e-9)
    u = (tt - s["start"]) / s["dur"]
    cx, cy, cw = s["crop"](u)
    ch = cw * 16 / 9
    if s.get("shake"):
        cx += rng.uniform(-6, 6); cy += rng.uniform(-6, 6)
    cx = min(478 - cw / 2, max(cw / 2, cx)); cy = min(850 - ch / 2, max(ch / 2, cy))
    box = tuple(v * SC for v in (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    im = Image.fromarray(np.asarray(src_frame(s["src"](u)))).transform((OW, OH), Image.EXTENT, box, Image.BICUBIC)
    im = im.convert("RGBA")
    if s.get("flash") and tt - s["start"] < 0.12:
        a = int(200 * (1 - (tt - s["start"]) / 0.12))
        im.alpha_composite(Image.new("RGBA", (OW, OH), (255, 255, 255, a)))
    if s["name"] == "reveal" and u > 0.66:
        k = pop_scale((u - 0.66) * s["dur"])
        mx = (205 - (cx - cw / 2)) / cw * OW; my = (298 - (cy - ch / 2)) / ch * OH
        r = 95 * k
        dr = ImageDraw.Draw(im)
        dr.ellipse((mx - r * 1.25, my - r, mx + r * 1.25, my + r), outline=(255, 30, 30, 255), width=12)
    for (a, b, _, y), ci in zip(captions, cap_imgs):
        if a <= tt < b:
            k = pop_scale(tt - a)
            c = ci if k == 1.0 else ci.resize((int(ci.width * k), int(ci.height * k)), Image.BICUBIC)
            im.alpha_composite(c, (int((OW - c.width) / 2), int(y + (ci.height - c.height) / 2)))
    enc.stdin.write(im.convert("RGB").tobytes())
enc.stdin.close(); enc.wait()
print("TOTAL", TOTAL, "frames", nf, "rc", enc.returncode)
