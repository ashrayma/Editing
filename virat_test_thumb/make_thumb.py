"""YouTube thumbnail: "Why Virat left Test cricket so early??"  -> out/thumbnail.png (1280x720)"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageEnhance

W, H = 1280, 720
SAFFRON, WHITE, GREEN, NAVY = (255, 128, 0), (255, 255, 255), (19, 136, 8), (0, 0, 128)
F_ANTON = "fonts/Anton-Regular.ttf"
F_BEBAS = "fonts/BebasNeue-Regular.ttf"
random.seed(7)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------- 1. tricolour background: diagonal saffron / white / green ----------
bg = Image.new("RGB", (W, H))
px = bg.load()
for y in range(H):
    for x in range(W):
        d = (y + 28 * math.sin(x / 170.0)) / H  # horizontal flag with a gentle wave
        if d < 0.27:
            c = lerp((235, 90, 0), SAFFRON, d / 0.27)
        elif d < 0.36:
            c = lerp(SAFFRON, (255, 245, 230), (d - 0.27) / 0.09)
        elif d < 0.64:
            c = (255, 250, 240)
        elif d < 0.73:
            c = lerp((255, 250, 240), GREEN, (d - 0.64) / 0.09)
        else:
            c = lerp(GREEN, (6, 70, 4), (d - 0.73) / 0.27)
        px[x, y] = c
bg = bg.convert("RGBA")

# ---------- 2. light rays bursting from behind the hero ----------
cx, cy = 1010, 330
rays = Image.new("L", (W, H), 0)
rd = ImageDraw.Draw(rays)
for i in range(36):
    a0 = i * 10 * math.pi / 180
    a1 = a0 + 4.2 * math.pi / 180
    R = 1800
    rd.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)),
                (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=45)
rays = rays.filter(ImageFilter.GaussianBlur(6))
bg = Image.composite(Image.new("RGBA", (W, H), (255, 255, 255, 255)), bg, rays)

# ---------- 3. Ashoka Chakra behind the hero ----------
def chakra(size, color, width):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = s / 2, s / 2 - width * 4
    d.ellipse([c - r, c - r, c + r, c + r], outline=color, width=width * 4)
    d.ellipse([c - r * 0.14, c - r * 0.14, c + r * 0.14, c + r * 0.14], fill=color)
    for k in range(24):
        a = k * 15 * math.pi / 180
        d.line([(c, c), (c + r * math.cos(a), c + r * math.sin(a))], fill=color, width=int(width * 1.6))
        b = a + 7.5 * math.pi / 180
        d.ellipse([c + r * 0.93 * math.cos(b) - width * 2, c + r * 0.93 * math.sin(b) - width * 2,
                   c + r * 0.93 * math.cos(b) + width * 2, c + r * 0.93 * math.sin(b) + width * 2], fill=color)
    return im.resize((size, size), Image.LANCZOS)

ch = chakra(560, NAVY + (110,), 9)
bg.alpha_composite(ch, (cx - 280, cy - 280))

# radial glow behind hero
glow = Image.new("L", (W, H), 0)
ImageDraw.Draw(glow).ellipse([cx - 330, cy - 300, cx + 330, cy + 360], fill=170)
glow = glow.filter(ImageFilter.GaussianBlur(90))
bg = Image.composite(Image.new("RGBA", (W, H), (255, 245, 210, 255)), bg, glow)


# ---------- helpers for cutouts ----------
def load_cut(name, height):
    im = Image.open(f"cutouts/{name}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    w = int(im.width * height / im.height)
    im = im.resize((w, height), Image.LANCZOS)
    a = im.getchannel("A").point(lambda v: 0 if v < 40 else v)  # kill faint halo
    im.putalpha(a)
    return im


def pop(im, contrast=1.12, sat=1.15, sharp=1.4):
    a = im.getchannel("A")
    rgb = im.convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    rgb = ImageEnhance.Color(rgb).enhance(sat)
    rgb = ImageEnhance.Sharpness(rgb).enhance(sharp)
    out = rgb.convert("RGBA"); out.putalpha(a)
    return out


def with_stroke_and_glow(im, stroke=8, stroke_col=(255, 255, 255), glow_col=(255, 150, 20), glow_r=26):
    pad = glow_r * 2 + stroke
    base = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", base.size, 0); a.paste(im.getchannel("A"), (pad, pad))
    g = a.filter(ImageFilter.MaxFilter(stroke * 2 + 1)).filter(ImageFilter.GaussianBlur(glow_r))
    base.alpha_composite(Image.merge("RGBA", (*[Image.new("L", base.size, v) for v in glow_col], g.point(lambda v: min(255, v * 2)))))
    s = a.point(lambda v: 255 if v > 100 else 0).filter(ImageFilter.MaxFilter(stroke * 2 + 1)).filter(ImageFilter.GaussianBlur(1))
    base.alpha_composite(Image.merge("RGBA", (*[Image.new("L", base.size, v) for v in stroke_col], s)))
    base.alpha_composite(im, (pad, pad))
    return base, pad


# ---------- 4. ghost "farewell" image behind the text ----------
ghost = load_cut("wave", 560)
gr = ImageEnhance.Color(ghost.convert("RGB")).enhance(0.0).convert("RGBA")
gr.putalpha(ghost.getchannel("A").point(lambda v: int(v * 0.32)))
bg.alpha_composite(gr, (40, H - 560))

# ---------- 6. hero: the roar (right) ----------
hero = pop(load_cut("roar", 700))
hero, p = with_stroke_and_glow(hero, stroke=9, glow_col=(255, 140, 0), glow_r=30)
hx = W - hero.width + p + 170
bg.alpha_composite(hero, (hx, H - 700 - p + 40))

# ---------- 7. headline text ----------
d = ImageDraw.Draw(bg)


def text_block(img, xy, txt, font, fill, stroke=8, stroke_fill=(10, 10, 30), shadow=10, angle=0):
    x, y = xy
    l, t, r, b = font.getbbox(txt, stroke_width=stroke)
    layer = Image.new("RGBA", (r - l + shadow * 4, b - t + shadow * 4), (0, 0, 0, 0))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((-l + shadow, -t + shadow), txt, font=font, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    layer.alpha_composite(sh, (shadow // 2, shadow // 2))
    ImageDraw.Draw(layer).text((-l + shadow, -t + shadow), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    if angle:
        layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (x, y))
    return layer.size


ANG = 3
# "WHY VIRAT" – white with navy stroke
text_block(bg, (30, 85), "WHY VIRAT", ImageFont.truetype(F_ANTON, 132), WHITE, stroke=9, stroke_fill=NAVY, angle=ANG)
# "LEFT TEST" – gold, the key word
text_block(bg, (22, 240), "LEFT TEST", ImageFont.truetype(F_ANTON, 160), (255, 214, 0), stroke=10, stroke_fill=(20, 10, 0), angle=ANG)

# red banner "CRICKET SO EARLY??"
f_ban = ImageFont.truetype(F_ANTON, 78)
txt = "CRICKET SO EARLY??"
l, t, r, b = f_ban.getbbox(txt)
bw, bh = r - l + 60, b - t + 34
ban = Image.new("RGBA", (bw + 20, bh + 20), (0, 0, 0, 0))
bd = ImageDraw.Draw(ban)
bd.rounded_rectangle([10, 10, bw + 10, bh + 10], 14, fill=(215, 20, 30), outline=WHITE, width=5)
bd.text((10 + 30 - l, 10 + 17 - t), txt, font=f_ban, fill=WHITE)
ban = ban.rotate(ANG, resample=Image.BICUBIC, expand=True)
shadow = Image.new("RGBA", ban.size, (0, 0, 0, 0))
shadow.putalpha(ban.getchannel("A").point(lambda v: int(v * 0.6)))
shadow = shadow.filter(ImageFilter.GaussianBlur(8))
bg.alpha_composite(shadow, (40, 445))
bg.alpha_composite(ban, (30, 435))

# stat chip
f_chip = ImageFont.truetype(F_BEBAS, 44)
chip_txt = "123 TESTS  •  9230 RUNS  •  30 HUNDREDS"
l, t, r, b = f_chip.getbbox(chip_txt)
chip = Image.new("RGBA", (r - l + 40, b - t + 22), (0, 0, 0, 0))
ImageDraw.Draw(chip).rounded_rectangle([0, 0, chip.width - 1, chip.height - 1], 10, fill=(0, 0, 90, 235), outline=(255, 214, 0), width=3)
ImageDraw.Draw(chip).text((20 - l, 11 - t), chip_txt, font=f_chip, fill=WHITE)
chip = chip.rotate(ANG, resample=Image.BICUBIC, expand=True)
bg.alpha_composite(chip, (60, 590))

# "END OF AN ERA" tag (top-left)
f_tag = ImageFont.truetype(F_BEBAS, 46)
tag = "END OF AN ERA"
l, t, r, b = f_tag.getbbox(tag)
tg = Image.new("RGBA", (r - l + 36, b - t + 20), (0, 0, 0, 0))
ImageDraw.Draw(tg).rectangle([0, 0, tg.width, tg.height], fill=(10, 10, 30, 230))
ImageDraw.Draw(tg).text((18 - l, 10 - t), tag, font=f_tag, fill=(255, 214, 0))
bg.alpha_composite(tg, (28, 30))

# ---------- 8. finishing: vignette + subtle grain ----------
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-260, -200, W + 260, H + 200], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(120))
dark = Image.new("RGBA", (W, H), (0, 0, 0, 255))
bg = Image.composite(bg, dark, vig.point(lambda v: 90 + int(v * 165 / 255)))

noise = Image.effect_noise((W, H), 18).convert("RGBA")
noise.putalpha(14)
bg.alpha_composite(noise)

bg = ImageEnhance.Contrast(bg.convert("RGB")).enhance(1.05)
import os; os.makedirs("out", exist_ok=True)
bg.save("out/thumbnail.png")
bg.save("out/thumbnail.jpg", quality=94)
print("saved out/thumbnail.png")
