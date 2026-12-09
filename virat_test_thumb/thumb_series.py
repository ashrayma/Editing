"""Four-panel story thumbnail: PEAK / CONSISTENCY / LAST CENTURY / FAREWELL
Title: "Why Virat left Test so early?"
Rendered at 1920x1080 (YouTube HD) -> out/thumbnail_series.png / .jpg"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps, ImageChops

S = 1.5                       # render scale: 1280x720 layout drawn at 1920x1080
W, H = int(1280 * S), int(720 * S)
N = 4
PW = W // N
SK = int(34 * S)              # slant of the dividers
GOLD = (247, 200, 76)
SAFFRON = (255, 140, 30)
GREEN = (30, 160, 60)
NAVY = (20, 40, 140)
OFFWHITE = (255, 252, 245)
MONT = "fonts/Montserrat[wght].ttf"


def font(size, weight):
    f = ImageFont.truetype(MONT, int(size * S))
    f.set_variation_by_axes([weight])
    return f


# (file, focus x, focus y, zoom, label)
PANELS = [
    ("roar",        0.58, 0.30, 1.00, "PEAK"),
    ("salute",      0.42, 0.30, 1.00, "CONSISTENCY"),
    ("arms_spread", 0.45, 0.30, 1.30, "LAST CENTURY"),
    ("wave",        0.53, 0.30, 1.00, "FAREWELL"),
]

# Light-touch grades: each keeps the photo natural and only shifts its mood.
#   shadow / highlight tint, tint strength, saturation, contrast, brightness
GRADES = {
    "PEAK":         dict(shadow=(60, 35, 10),  highlight=(255, 215, 150), k=0.45, sat=1.10, con=1.06, bri=1.03),  # warm gold
    "CONSISTENCY":  dict(shadow=(10, 40, 60),  highlight=(215, 240, 255), k=0.45, sat=1.00, con=1.06, bri=1.04),  # cool steel blue
    "LAST CENTURY": dict(shadow=(70, 30, 5),   highlight=(255, 190, 120), k=0.40, sat=1.12, con=1.05, bri=1.03),  # saffron
    "FAREWELL":     dict(shadow=(25, 40, 70),  highlight=(235, 240, 255), k=0.45, sat=0.85, con=1.05, bri=1.12),  # soft twilight blue
}
LABEL_COL = {"PEAK": (247, 200, 76), "CONSISTENCY": (110, 200, 240),
             "LAST CENTURY": (255, 145, 60), "FAREWELL": (170, 190, 240)}


def grade(img, shadow, highlight, k, sat, con, bri):
    img = img.convert("RGB")
    img = ImageEnhance.Brightness(img).enhance(bri)
    img = ImageEnhance.Contrast(img).enhance(con)
    img = ImageEnhance.Color(img).enhance(sat)
    lum = ImageOps.grayscale(img)
    tint = Image.composite(Image.new("RGB", img.size, highlight), Image.new("RGB", img.size, shadow), lum)
    toned = ImageChops.soft_light(img, tint)
    return Image.blend(img, toned, k)        # partial blend keeps skin tones & detail


def cover_crop(img, w, h, fx, fy, zoom):
    """crop to w:h around focus point, then upscale cleanly"""
    iw, ih = img.size
    ratio = w / h
    ch = ih / zoom
    cw = ch * ratio
    if cw > iw / zoom:
        cw = iw / zoom
        ch = cw / ratio
    cx, cy = fx * iw, fy * ih + ch * 0.18
    x0 = min(max(cx - cw / 2, 0), iw - cw)
    y0 = min(max(cy - ch / 2, 0), ih - ch)
    crop = img.convert("RGB").crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    crop = crop.filter(ImageFilter.GaussianBlur(0.4))           # soften JPEG blocks before upscaling
    out = crop.resize((w, h), Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=2.0 * S, percent=85, threshold=3))


# ---------- panels ----------
canvas = Image.new("RGB", (W, H), (8, 10, 22))
for i, (name, fx, fy, zoom, label) in enumerate(PANELS):
    box_w = PW + SK * 2
    tile = grade(cover_crop(Image.open(f"assets/{name}.jpg"), box_w, H, fx, fy, zoom), **GRADES[label])
    tl = i * PW + SK if i else -10
    tr = (i + 1) * PW + SK if i < N - 1 else W + 10
    bl = i * PW - SK if i else -10
    br = (i + 1) * PW - SK if i < N - 1 else W + 10
    mask = Image.new("L", (W * 2, H * 2), 0)                     # 2x mask -> anti-aliased edges
    ImageDraw.Draw(mask).polygon([(tl * 2, 0), (tr * 2, 0), (br * 2, H * 2), (bl * 2, H * 2)], fill=255)
    mask = mask.resize((W, H), Image.LANCZOS)
    layer = Image.new("RGB", (W, H))
    layer.paste(tile, (i * PW - SK, 0))
    canvas = Image.composite(layer, canvas, mask)

d = ImageDraw.Draw(canvas)
for i in range(1, N):
    # tricolour divider: saffron | white | green
    d.line([(i * PW + SK, 0), (i * PW - SK, H)], fill=(8, 8, 16), width=int(14 * S))
    for off, col in ((-4, SAFFRON), (0, (255, 255, 255)), (4, GREEN)):
        o = off * S
        d.line([(i * PW + SK + o, 0), (i * PW - SK + o, H)], fill=col, width=int(3 * S))
canvas = canvas.convert("RGBA")


def vgrad(y0, y1, a0, a1, power=1.0):
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        t = min(max((y - y0) / (y1 - y0), 0), 1) ** power
        g.putpixel((0, y), int(a0 + (a1 - a0) * t))
    return g.resize((W, H))


NAVY_BLACK = Image.new("RGBA", (W, H), (5, 7, 16, 255))
canvas = Image.composite(NAVY_BLACK, canvas, vgrad(int(380 * S), int(640 * S), 0, 245, 1.2))   # title area
canvas = Image.composite(NAVY_BLACK, canvas, vgrad(0, int(115 * S), 150, 0, 1.0))               # label area

# ---------- text helpers ----------
def spaced_width(draw, text, f, sp):
    return sum(draw.textlength(c, font=f) for c in text) + sp * (len(text) - 1)


def draw_spaced(img, cx, y, text, f, fill, sp, stroke=0, shadow=True):
    sp = sp * S
    dr = ImageDraw.Draw(img)
    x = cx - spaced_width(dr, text, f, sp) / 2
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        xx = x
        for c in text:
            sd.text((xx, y + 5 * S), c, font=f, fill=(0, 0, 0, 230), stroke_width=int(3 * S), stroke_fill=(0, 0, 0, 230))
            xx += sd.textlength(c, font=f) + sp
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)))
    for c in text:
        dr.text((x, y), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=(10, 10, 20))
        x += dr.textlength(c, font=f) + sp


# ---------- panel labels in small dark pills ----------
f_lab = font(23, 800)
d = ImageDraw.Draw(canvas)
for i, (*_, label) in enumerate(PANELS):
    cx = i * PW + PW / 2 + SK * 0.75
    tw = spaced_width(d, label, f_lab, 4 * S)
    pill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle([cx - tw / 2 - 18 * S, 22 * S, cx + tw / 2 + 18 * S, 64 * S],
                                           radius=int(21 * S), fill=(6, 8, 18, 175),
                                           outline=LABEL_COL[label] + (255,), width=int(2 * S))
    canvas.alpha_composite(pill)
    draw_spaced(canvas, cx, 30 * S, label, f_lab, OFFWHITE, 4, shadow=False)

# ---------- tricolour glow + faint Ashoka Chakra behind the title ----------
import math
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W * 0.18, 430 * S, W * 0.50, 760 * S], fill=SAFFRON + (90,))
gd.ellipse([W * 0.50, 430 * S, W * 0.82, 760 * S], fill=GREEN + (90,))
canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90 * S)))

R = 175 * S
cx0, cy0 = W / 2, 575 * S
ch = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
cd = ImageDraw.Draw(ch)
c2 = (cx0 * 2, cy0 * 2); r2 = R * 2
col = (255, 255, 255, 34)
cd.ellipse([c2[0] - r2, c2[1] - r2, c2[0] + r2, c2[1] + r2], outline=col, width=int(10 * S))
cd.ellipse([c2[0] - r2 * .13, c2[1] - r2 * .13, c2[0] + r2 * .13, c2[1] + r2 * .13], fill=col)
for k in range(24):
    a = math.radians(k * 15)
    cd.line([c2, (c2[0] + r2 * math.cos(a), c2[1] + r2 * math.sin(a))], fill=col, width=int(4 * S))
canvas.alpha_composite(ch.resize((W, H), Image.LANCZOS))

# ---------- title ----------
f1 = font(66, 800)
f2 = font(118, 900)
draw_spaced(canvas, W / 2, 448 * S, "WHY VIRAT LEFT TEST", f1, OFFWHITE, 3, stroke=int(1 * S))
draw_spaced(canvas, W / 2, 532 * S, "SO EARLY?", f2, GOLD, 6, stroke=int(1 * S))

d = ImageDraw.Draw(canvas)
lw = spaced_width(d, "WHY VIRAT LEFT TEST", f1, 3 * S)
ly = 492 * S
for s in (-1, 1):
    x0 = W / 2 + s * (lw / 2 + 26 * S)
    d.line([(x0, ly), (x0 + s * 80 * S, ly)], fill=SAFFRON if s < 0 else GREEN, width=int(4 * S))



# ---------- gentle vignette (no grain, keeps it clean) ----------
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-0.25 * W, -0.35 * H, 1.25 * W, 1.35 * H], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(160 * S))
canvas = Image.composite(canvas, Image.new("RGBA", (W, H), (0, 0, 0, 255)), vig.point(lambda v: 150 + int(v * 105 / 255)))

# tricolour ribbon along the bottom edge
bh = int(7 * S)
for j, col in enumerate((SAFFRON, (255, 255, 255), GREEN)):
    ImageDraw.Draw(canvas).rectangle([0, H - bh * (3 - j), W, H - bh * (2 - j)], fill=col)

os.makedirs("out", exist_ok=True)
out = canvas.convert("RGB")
out.save("out/thumbnail_series.png", optimize=True)
out.save("out/thumbnail_series.jpg", quality=95, subsampling=0)
print("saved", out.size, os.path.getsize("out/thumbnail_series.jpg") // 1024, "KB jpg")
