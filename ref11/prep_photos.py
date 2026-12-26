#!/usr/bin/env python3
"""Creator's photos -> assets/u: blur helmet crests (MANUAL circles read off gridded proofs), resize to 1100 px on the long side,
then cut out the players in CUTS (rembg u2net_human_seg) with a white sticker outline -> assets/u/cut_<name>.png."""
import os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, "assets", "user"), os.path.join(HERE, "assets", "u")
os.makedirs(DST, exist_ok=True)
CROP = {"s_1999": (0.1, 0, 0.9, 1)}
MANUAL = {  # helmet crest circles (x, y, r) in OUTPUT pixels (long side 1100), read off gridded proofs
    "k_test23": [(333, 118, 16)], "k2018_edg": [(560, 180, 22)], "s_1999": [(605, 185, 26)],
}
CUTS = ["s1998_sharjah", "k2018_sa", "ponting_ton", "s_1999"]
for f in sorted(os.listdir(SRC)):
    name = os.path.splitext(f)[0]
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    if name.startswith("h_"):   # crop headline screenshots before resizing, keep full resolution
        a, b, c, d = CROP[name]; im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
    k = 1100 / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if k > 1:
        im = im.filter(ImageFilter.UnsharpMask(2, 50, 2))
    for cx, cy, r in MANUAL.get(name, []):
        R = int(r * 1.15)
        box = (max(0, cx - R), max(0, cy - R), min(im.width, cx + R), min(im.height, cy + R))
        reg = im.crop(box); soft = reg.filter(ImageFilter.GaussianBlur(max(5, R // 3)))
        m = Image.new("L", reg.size, 0); ImageDraw.Draw(m).ellipse((cx - R - box[0], cy - R - box[1], cx + R - box[0], cy + R - box[1]), fill=255)
        im.paste(Image.composite(soft, reg, m.filter(ImageFilter.GaussianBlur(3))), box[:2])
    if name in CROP and not name.startswith("h_"):
        a, b, c, d = CROP[name]; im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
    im.save(os.path.join(DST, name + ".jpg"), quality=93)
    print(name, im.size)


def sticker(name, edge=12):
    """Player cut-out with a white sticker outline (edit idea from the reference reel)."""
    from rembg import new_session, remove
    from PIL import ImageChops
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
