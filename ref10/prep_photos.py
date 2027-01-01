#!/usr/bin/env python3
"""Creator's photos -> assets/u: blur helmet crests (MANUAL circles read off gridded proofs), resize to 1100 px on the long side."""
import os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, "assets", "user"), os.path.join(HERE, "assets", "u")
os.makedirs(DST, exist_ok=True)
CROP = {"surya": (0.22, 0.2, 0.78, 0.62)}  # head + shoulders for the small round face
MANUAL = {  # helmet crest circles (x, y, r) in OUTPUT pixels (long side 1100), read off gridded proofs
    "ishan_2023": [(528, 65, 22)], "ishan_2023b": [(626, 153, 30)], "asia23": [(578, 66, 16)], "india_recall": [(292, 62, 20), (312, 80, 22), (324, 98, 14)],
    "wc_bat": [(522, 86, 18), (527, 104, 20)], "cuttack_bat": [(789, 207, 36)], "cuttack_celeb": [(751, 300, 22)],
}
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
