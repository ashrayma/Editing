"""Four-panel story thumbnail: PEAK / CONSISTENCY / LAST CENTURY / FAREWELL
Title: "Why Virat left Test so early?"  -> out/thumbnail_series.png (1280x720)"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps

W, H = 1280, 720
N = 4
PW = W // N          # 320 px per panel
SK = 34              # slant of the dividers
GOLD = (232, 190, 92)
OFFWHITE = (246, 242, 234)


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        f.set_variation_by_axes([weight])
    return f


MONT = "fonts/Montserrat[wght].ttf"

# (file, focus x, focus y, zoom, label, grade)
PANELS = [
    ("roar",        0.58, 0.30, 1.00, "PEAK"),
    ("salute",      0.42, 0.30, 1.00, "CONSISTENCY"),
    ("arms_spread", 0.45, 0.30, 1.30, "LAST CENTURY"),
    ("wave",        0.53, 0.30, 1.00, "FAREWELL"),
]


# ---------- colour grades (split-toning: shadows tint / highlights tint) ----------
def split_tone(img, shadow, highlight, sat=1.0, contrast=1.1, bright=1.0, mono=False):
    img = img.convert("RGB")
    if mono:
        img = ImageOps.grayscale(img).convert("RGB")
    img = ImageEnhance.Color(img).enhance(sat)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Brightness(img).enhance(bright)
    lum = ImageOps.grayscale(img)
    sh = Image.new("RGB", img.size, shadow)
    hi = Image.new("RGB", img.size, highlight)
    tint = Image.composite(hi, sh, lum)                 # dark->shadow colour, bright->highlight colour
    out = ImageChopsSoftLight(ImageChopsSoftLight(img, tint), tint)   # double soft-light = stronger grade
    return Image.blend(out, tint, 0.10)


def ImageChopsSoftLight(a, b):
    from PIL import ImageChops
    return ImageChops.soft_light(a, b)


GRADES = {
    "PEAK":         dict(shadow=(70, 30, 0),   highlight=(255, 200, 90),  sat=1.15, contrast=1.15),   # golden hour
    "CONSISTENCY":  dict(shadow=(0, 45, 70),   highlight=(170, 235, 255), sat=0.95, contrast=1.12),   # steel teal
    "LAST CENTURY": dict(shadow=(90, 20, 0),   highlight=(255, 150, 60),  sat=1.20, contrast=1.15),   # saffron fire
    "FAREWELL":     dict(shadow=(10, 15, 45),  highlight=(205, 215, 240), sat=0.0,  contrast=1.18,
                         bright=0.92, mono=True),                                                     # cold mono
}
LABEL_COL = {"PEAK": (245, 196, 80), "CONSISTENCY": (120, 210, 235),
             "LAST CENTURY": (255, 140, 50), "FAREWELL": (200, 205, 220)}


def cover_crop(img, w, h, fx, fy, zoom):
    """crop img to w:h around focus (fx, fy), zoom>1 crops tighter, then resize to w x h"""
    iw, ih = img.size
    ratio = w / h
    ch = ih / zoom
    cw = ch * ratio
    if cw > iw / zoom:
        cw = iw / zoom
        ch = cw / ratio
    cx, cy = fx * iw, fy * ih + ch * 0.18      # keep the face in the upper third
    x0 = min(max(cx - cw / 2, 0), iw - cw)
    y0 = min(max(cy - ch / 2, 0), ih - ch)
    out = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
    return ImageEnhance.Sharpness(out).enhance(1.6)


# ---------- background ----------
canvas = Image.new("RGB", (W, H), (8, 10, 22))

for i, (name, fx, fy, zoom, label) in enumerate(PANELS):
    x_left = i * PW - SK
    box_w = PW + SK * 2
    src = Image.open(f"assets/{name}.jpg")
    tile = cover_crop(src, box_w, H, fx, fy, zoom)
    tile = split_tone(tile, **GRADES[label])
    # slanted mask: top edge shifted right by SK, bottom shifted left
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    tl = i * PW + SK if i else -10
    tr = (i + 1) * PW + SK if i < N - 1 else W + 10
    bl = i * PW - SK if i else -10
    br = (i + 1) * PW - SK if i < N - 1 else W + 10
    md.polygon([(tl, 0), (tr, 0), (br, H), (bl, H)], fill=255)
    layer = Image.new("RGB", (W, H))
    layer.paste(tile, (x_left, 0))
    canvas = Image.composite(layer, canvas, mask)

# thin gold dividers
d = ImageDraw.Draw(canvas)
for i in range(1, N):
    d.line([(i * PW + SK, 0), (i * PW - SK, H)], fill=(10, 10, 18), width=7)
    d.line([(i * PW + SK, 0), (i * PW - SK, H)], fill=GOLD, width=2)

canvas = canvas.convert("RGBA")

# ---------- bottom cinematic gradient for the title ----------
grad = Image.new("L", (1, H), 0)
for y in range(H):
    t = max(0.0, (y - 330) / (H - 330))
    grad.putpixel((0, y), int(255 * min(1, t ** 1.3 * 1.15)))
grad = grad.resize((W, H))
canvas = Image.composite(Image.new("RGBA", (W, H), (6, 8, 18, 255)), canvas, grad)

# top soft gradient so labels sit cleanly
tg = Image.new("L", (1, H), 0)
for y in range(110):
    tg.putpixel((0, y), int(170 * (1 - y / 110) ** 1.5))
canvas = Image.composite(Image.new("RGBA", (W, H), (6, 8, 18, 255)), canvas, tg.resize((W, H)))

d = ImageDraw.Draw(canvas)


def spaced(draw, xy, text, f, fill, spacing, anchor_center=True):
    widths = [draw.textlength(c, font=f) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=f, fill=fill)
        x += w + spacing
    return total


# ---------- panel labels (top) ----------
f_lab = font(MONT, 22, 700)
for i, (_, _, _, _, label) in enumerate(PANELS):
    cx = i * PW + PW / 2 + SK * 0.8
    w = spaced(d, (cx, 30), label, f_lab, OFFWHITE, 4)
    d.line([(cx - 18, 66), (cx + 18, 66)], fill=LABEL_COL[label], width=3)

# ---------- title ----------
f1 = font(MONT, 56, 800)
f2 = font(MONT, 92, 900)


def shadowed_text(img, xy, text, f, fill, spacing):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    spaced(ImageDraw.Draw(sh), (xy[0], xy[1] + 4), text, f, (0, 0, 0, 200), spacing)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    spaced(ImageDraw.Draw(img), xy, text, f, fill, spacing)


shadowed_text(canvas, (W / 2, 488), "WHY VIRAT LEFT TEST", f1, OFFWHITE, 3)
shadowed_text(canvas, (W / 2, 560), "SO EARLY?", f2, GOLD, 6)

# thin gold rules either side of line 1
d = ImageDraw.Draw(canvas)
lw = d.textlength("WHY VIRAT LEFT TEST", font=f1) + 3 * 18
for s in (-1, 1):
    x0 = W / 2 + s * (lw / 2 + 24)
    d.line([(x0, 522), (x0 + s * 90, 522)], fill=GOLD, width=2)

# ---------- finish: vignette + fine grain ----------
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-300, -250, W + 300, H + 250], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(140))
canvas = Image.composite(canvas, Image.new("RGBA", (W, H), (0, 0, 0, 255)), vig.point(lambda v: 110 + int(v * 145 / 255)))
noise = Image.effect_noise((W, H), 22).convert("RGBA"); noise.putalpha(12)
canvas.alpha_composite(noise)

os.makedirs("out", exist_ok=True)
out = canvas.convert("RGB")
out.save("out/thumbnail_series.png")
out.save("out/thumbnail_series.jpg", quality=94)
print("saved out/thumbnail_series.png")
