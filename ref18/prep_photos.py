#!/usr/bin/env python3
"""Creator's photos -> assets/u: blur BCCI helmet/cap crests and the corner watermarks on sl_trophy (MANUAL, output px at
1100 long side). Jersey crests and boundary boards stay (creator's rule)."""
import os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, "assets", "user"), os.path.join(HERE, "assets", "u")
os.makedirs(DST, exist_ok=True)
CROP = {}
MANUAL = {"dhoni_bat": [(420, 100, 32)], "dhoni_bat2": [(597, 14, 24)], "yuvi_run": [(459, 47, 42)], "yuvi_walk": [(378, 107, 26)], "yuvi_drop": [(478, 26, 34)], "kohli_ton": [(658, 180, 32)], "kd_walk": [(842, 335, 36), (601, 455, 40)], "kd_pat": [(110, 460, 60), (679, 440, 55)], "sl_trophy": [(80, 60, 78), (1002, 69, 52)]}
CUTS = []
for f in sorted(os.listdir(SRC)):
    name = os.path.splitext(f)[0]
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    k = 1100 / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if k > 1:
        im = im.filter(ImageFilter.UnsharpMask(2, 50, 2))
    for cx, cy, r in MANUAL.get(name, []):
        R = int(r * 1.3)
        box = (max(0, cx - R), max(0, cy - R), min(im.width, cx + R), min(im.height, cy + R))
        reg = im.crop(box); soft = reg.filter(ImageFilter.GaussianBlur(max(5, R // 3)))
        m = Image.new("L", reg.size, 0); ImageDraw.Draw(m).ellipse((cx - R - box[0], cy - R - box[1], cx + R - box[0], cy + R - box[1]), fill=255)
        im.paste(Image.composite(soft, reg, m.filter(ImageFilter.GaussianBlur(3))), box[:2])
    if name in CROP:
        a, b, c, d = CROP[name]; im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
    im.save(os.path.join(DST, name + ".jpg"), quality=93)
    print(name, im.size)


def sticker(name, edge=12):
    from rembg import new_session, remove
    global _SES
    try:
        _SES
    except NameError:
        _SES = new_session("u2net_human_seg")
    im = Image.open(os.path.join(DST, name + ".jpg")).convert("RGB")
    cut = remove(im, session=_SES)
    a = cut.split()[3].point(lambda v: 255 if v > 110 else 0)
    cut.putalpha(a)
    ring = a.filter(ImageFilter.MaxFilter(edge * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    out.putalpha(ring)
    out = Image.alpha_composite(out, cut)
    out = out.crop(out.getbbox())
    out.save(os.path.join(DST, "cut_" + name + ".png"))
    print("cut", name, out.size)


for n in CUTS:
    sticker(n)
