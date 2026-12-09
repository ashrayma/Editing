"""'Untold Stories' house-style thumbnail: Why Virat left Test so early?
Gritty tricolour background, navy chakra, series tag, distressed condensed type,
red brush banner, colour hero (right) + faded B&W memory (left).
-> out/thumbnail_untold.png / .jpg  (1920x1080)"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps, ImageChops

random.seed(11)
W, H = 1920, 1080
ANTON = "fonts/Anton-Regular.ttf"

TAG = "UNTOLD STORIES #6"            # <- change the episode number here
HERO = "wave"                        # colour cut-out on the right (farewell)
MEMORY = "roar"                      # faded B&W cut-out top-left (peak)

WHITE = (244, 242, 236)
YELLOW = (240, 212, 58)
RED = (204, 30, 38)
NAVY = (30, 34, 130)


def F(size):
    return ImageFont.truetype(ANTON, size)


# ---------------- 1. gritty tricolour background ----------------
def band_bg():
    col = Image.new("RGB", (1, H))
    stops = [(0, (70, 38, 12)), (0.12, (160, 88, 30)), (0.27, (196, 112, 40)),     # saffron (burnt)
             (0.33, (120, 110, 100)), (0.40, (196, 196, 192)), (0.58, (205, 205, 200)),  # white / grey
             (0.66, (70, 90, 60)), (0.72, (30, 110, 34)), (0.88, (22, 80, 24)), (1, (8, 30, 10))]  # green
    for y in range(H):
        t = y / (H - 1)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0)
                col.putpixel((0, y), tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3)))
                break
    bg = col.resize((W, H))
    # soft horizontal light in the middle, dark on the far edges
    light = Image.new("L", (W, H), 0)
    ImageDraw.Draw(light).ellipse([-200, -300, W + 200, H + 300], fill=255)
    light = light.filter(ImageFilter.GaussianBlur(260))
    bg = Image.composite(bg, Image.new("RGB", (W, H), (10, 10, 10)), light.point(lambda v: 60 + int(v * 195 / 255)))
    return bg.convert("RGBA")


bg = band_bg()

# blotchy texture so it looks printed / weathered
blot = Image.effect_noise((W // 8, H // 8), 60).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
bg = Image.blend(bg, ImageChops.multiply(bg, Image.merge("RGBA", (blot, blot, blot, Image.new("L", (W, H), 255)))), 0.35)

# scratches
scr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(scr)
for _ in range(70):
    x, y = random.randint(0, W), random.randint(0, H)
    a = random.uniform(0, math.pi)
    L = random.randint(80, 420)
    sd.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=(20, 20, 20, random.randint(30, 80)), width=1)
bg.alpha_composite(scr)

# dust / bokeh specks
dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dd = ImageDraw.Draw(dust)
for _ in range(60):
    x, y, r = random.randint(0, W), random.randint(0, H), random.choice([2, 2, 3, 4, 6, 9])
    dd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 190, 110, random.randint(60, 150)))
bg.alpha_composite(dust.filter(ImageFilter.GaussianBlur(1.2)))


# ---------------- 2. navy Ashoka chakra ----------------
def chakra(d):
    s = d * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    c, r = s / 2, s / 2 - 6
    dr.ellipse([c - r, c - r, c + r, c + r], fill=NAVY)
    dr.ellipse([c - r * .86, c - r * .86, c + r * .86, c + r * .86], fill=(0, 0, 0, 0))
    for k in range(24):
        a = math.radians(k * 15)
        a1, a2 = a - math.radians(3.2), a + math.radians(3.2)
        dr.polygon([(c, c), (c + r * .86 * math.cos(a1), c + r * .86 * math.sin(a1)),
                    (c + r * .86 * math.cos(a2), c + r * .86 * math.sin(a2))], fill=NAVY)
    dr.ellipse([c - r * .2, c - r * .2, c + r * .2, c + r * .2], fill=NAVY)
    return im.resize((d, d), Image.LANCZOS)


CH = 170
bg.alpha_composite(chakra(CH), (1040 - CH // 2, 470 - CH // 2))


# ---------------- 3. cut-outs ----------------
def cut(name, height):
    im = Image.open(f"cutouts/{name}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    im = im.resize((int(im.width * height / im.height), height), Image.LANCZOS)
    im.putalpha(im.getchannel("A").point(lambda v: 0 if v < 50 else v))
    return im


def soft_shadow(img, pos, blur=30, alpha=170, off=(14, 18)):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(img.getchannel("A").point(lambda v: int(v * alpha / 255)))
    pad = blur * 3
    big = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(sh, (pad, pad))
    bg.alpha_composite(big.filter(ImageFilter.GaussianBlur(blur)), (pos[0] - pad + off[0], pos[1] - pad + off[1]))


# memory (B&W with a faint warm tint), fading out at the bottom
mem = cut(MEMORY, 500)
g = ImageOps.grayscale(mem.convert("RGB"))
g = ImageEnhance.Contrast(g).enhance(1.4)
g = ImageEnhance.Brightness(g).enhance(1.08)
mem_rgb = ImageOps.colorize(g, black=(8, 8, 10), white=(255, 250, 238))
fade = Image.new("L", (1, mem.height))
for y in range(mem.height):
    fade.putpixel((0, y), int(255 * min(1, max(0, (mem.height - y) / (mem.height * 0.18)))))
fade = fade.resize(mem.size)
mem_rgb = mem_rgb.convert("RGBA")
mem_rgb.putalpha(ImageChops.multiply(mem.getchannel("A"), fade))
soft_shadow(mem_rgb, (30, 25), blur=22, alpha=150, off=(10, 12))
bg.alpha_composite(mem_rgb, (30, 25))

# hero (colour, punchy)
hero = cut(HERO, 1010)
rgb = hero.convert("RGB")
rgb = ImageEnhance.Contrast(rgb).enhance(1.12)
rgb = ImageEnhance.Color(rgb).enhance(1.12)
rgb = rgb.filter(ImageFilter.UnsharpMask(radius=2.5, percent=80, threshold=3))
h2 = rgb.convert("RGBA"); h2.putalpha(hero.getchannel("A"))
hx, hy = W - hero.width - 20, H - hero.height
soft_shadow(h2, (hx, hy))
bg.alpha_composite(h2, (hx, hy))


# ---------------- 4. type ----------------
def distress(layer, amount=0.10):
    """punch tiny speckle holes into the text so it looks printed"""
    n = Image.effect_noise(layer.size, 100).point(lambda v: 0 if v > 255 * (1 - amount) + 40 else 255)
    a = ImageChops.multiply(layer.getchannel("A"), n)
    layer.putalpha(a)
    return layer


def text_layer(txt, size, fill, shadow=True, rough=0.10):
    f = F(size)
    l, t, r, b = f.getbbox(txt)
    pad = 30
    lay = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((pad - l, pad - t), txt, font=f, fill=fill)
    lay = distress(lay, rough)
    if shadow:
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.8)))
        sh = sh.filter(ImageFilter.GaussianBlur(12))
        out = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        out.alpha_composite(sh, (6, 10))
        out.alpha_composite(lay)
        lay = out
    return lay, pad


def brush_banner(w, h):
    """red brush-stroke block with jagged edges and speed lines"""
    sp = 90
    im = Image.new("RGBA", (w + sp * 2, h + 40), (0, 0, 0, 0))
    m = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(m)
    pts = []
    for x in range(sp, sp + w + 1, 14):
        pts.append((x, 20 + random.randint(-14, 14)))
    for y in range(20, 20 + h + 1, 16):
        pts.append((sp + w + random.randint(-16, 10), y))
    for x in range(sp + w, sp - 1, -14):
        pts.append((x, 20 + h + random.randint(-14, 14)))
    for y in range(20 + h, 19, -16):
        pts.append((sp + random.randint(-10, 16), y))
    md.polygon(pts, fill=255)
    for side in (0, 1):                                    # speed lines
        for y in range(30, h + 10, 22):
            if random.random() < 0.75:
                L = random.randint(20, sp - 5) if side == 0 else random.randint(8, 30)
                th = random.randint(4, 9)
                x0 = sp - L if side == 0 else sp + w
                md.rectangle([x0, y, x0 + L, y + th], fill=255)
    tex = Image.effect_noise(im.size, 70).point(lambda v: 255 if v > 70 else 150)
    rgb = Image.composite(Image.new("RGB", im.size, RED), Image.new("RGB", im.size, (140, 16, 22)), tex)
    im = rgb.convert("RGBA"); im.putalpha(m)
    return im, sp


# series tag (top centre)
tag_f = F(54)
l, t, r, b = tag_f.getbbox(TAG)
tw, th = r - l + 56, b - t + 30
tag = Image.new("RGBA", (tw + 10, th), (0, 0, 0, 0))
td = ImageDraw.Draw(tag)
td.rectangle([0, 0, 10, th], fill=YELLOW)
td.rectangle([10, 0, tw + 10, th], fill=(26, 26, 28, 240))
td.text((10 + 28 - l, 15 - t), TAG, font=tag_f, fill=WHITE)
# series tag removed on request
# bg.alpha_composite(tag, (W // 2 - tag.width // 2 - 60, 42))

# ---- aligned type grid: every line shares the same left edge (X0) and right edge (X1) ----
def ink(txt, size):
    return F(size).getbbox(txt)            # (l, t, r, b) of the actual letters


X0 = 70
L1 = "WHY VIRAT"
s1 = 228
l, t, r, b = ink(L1, s1)
X1 = X0 + (r - l)                          # right edge of the whole block
Y1 = 515                                   # top of line 1
GAP = 34                                   # vertical gap between line 1 and the banner text
BAN_PADX, BAN_PADY, COL_GAP, ROW_GAP = 30, 24, 46, 22

# solve sizes so: LEFT banner + side stack fill X0..X1 exactly,
# and the stack (TEST / SO EARLY?) is exactly as tall as the word LEFT
best = None
for sL in range(150, 320):
    lL, tL, rL, bL = ink("LEFT", sL)
    capL = bL - tL
    ban_w = (rL - lL) + BAN_PADX * 2
    stack_w = X1 - (X0 + ban_w + COL_GAP)
    if stack_w <= 0:
        break
    # size for the stack lines from their combined height
    for sS in range(60, 260):
        capS = ink("TEST", sS)[3] - ink("TEST", sS)[1]
        if capS * 2 + ROW_GAP >= capL:
            break
    w2 = ink("SO EARLY?", sS)[2] - ink("SO EARLY?", sS)[0]
    err = abs(w2 - stack_w)
    if best is None or err < best[0]:
        best = (err, sL, sS)
_, sL, sS = best

# line 1
lay, pad = text_layer(L1, s1, WHITE)
bg.alpha_composite(lay, (X0 - pad, Y1 - pad))

# banner + LEFT
lL, tL, rL, bL = ink("LEFT", sL)
capL = bL - tL
ban_w, ban_h = (rL - lL) + BAN_PADX * 2, capL + BAN_PADY * 2
ty = Y1 + (b - t) + GAP + BAN_PADY        # top of the LEFT letters
ban, sp = brush_banner(ban_w, ban_h)
bg.alpha_composite(ban, (X0 - sp, ty - BAN_PADY - 20))
lay, pad = text_layer("LEFT", sL, WHITE, rough=0.12)
bg.alpha_composite(lay, (X0 + BAN_PADX - pad, ty - pad))

# side stack, top aligned to LEFT's top, bottom aligned to LEFT's bottom
SX = X0 + ban_w + COL_GAP
capS = ink("TEST", sS)[3] - ink("TEST", sS)[1]
lay, pad = text_layer("TEST", sS, WHITE)
bg.alpha_composite(lay, (SX - pad, ty - pad))
lay, pad = text_layer("SO EARLY?", sS, YELLOW)
bg.alpha_composite(lay, (SX - pad, ty + capL - capS - pad))
print("sizes: LEFT", sL, "stack", sS, "block", X0, "->", X1)

# ---------------- 5. finish: grain + edge darkening ----------------
grain = Image.effect_noise((W, H), 40).convert("RGBA")
grain.putalpha(22)
bg.alpha_composite(grain)
edge = Image.new("L", (W, H), 0)
ImageDraw.Draw(edge).rectangle([120, 60, W - 120, H - 60], fill=255)
edge = edge.filter(ImageFilter.GaussianBlur(150))
bg = Image.composite(bg, Image.new("RGBA", (W, H), (0, 0, 0, 255)), edge.point(lambda v: 120 + int(v * 135 / 255)))

os.makedirs("out", exist_ok=True)
out = bg.convert("RGB")
out.save("out/thumbnail_untold.png", optimize=True)
out.save("out/thumbnail_untold.jpg", quality=95, subsampling=0)
print("saved", os.path.getsize("out/thumbnail_untold.jpg") // 1024, "KB")
