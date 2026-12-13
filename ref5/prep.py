#!/usr/bin/env python3
"""Creator's photos -> assets/u/*.jpg: blur BCCI crests, broadcaster bug, watermark, state-association logo; upscale."""
import os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, "assets", "user"), os.path.join(HERE, "assets", "u")
BLUR = {
    "hundred_photo": [(712, 572, 110, 128)],                       # BCCI crest + stars
    "hundred_tv": [(598, 22, 58, 36)],                              # JioHotstar bug
    "fifty_tv": [(400, 12, 95, 62), (290, 176, 28, 28), (252, 340, 38, 34)],  # watermark, chest crest, helmet crest
    "fifty_crowd": [(530, 20, 110, 115), (372, 532, 28, 28), (376, 630, 26, 26)],  # ACA logo, helmet, chest
    "shot_drive": [(167, 46, 17, 15), (188, 86, 20, 18)],
    "shot_pull": [(157, 115, 17, 15), (199, 178, 24, 24)],
}
os.makedirs(DST, exist_ok=True)
# library still from newref with a visible crest
_k = Image.open(os.path.join(HERE, "..", "newref", "src", "in", "k_kneel.jpg")).convert("RGB")
_k.save(os.path.join(SRC, "k_kneel.jpg"), quality=95)
BLUR["k_kneel"] = [(588, 792, 90, 90)]
for name, boxes in BLUR.items():
    im = Image.open(os.path.join(SRC, name + ".jpg")).convert("RGB")
    for x, y, w, h in boxes:
        pad = max(w, h) // 2
        bx = (max(0, x - pad), max(0, y - pad), min(im.width, x + w + pad), min(im.height, y + h + pad))
        reg = im.crop(bx)
        soft = reg.filter(ImageFilter.GaussianBlur(max(4, max(w, h) // 2)))
        m = Image.new("L", reg.size, 0)
        e = max(3, max(w, h) // 6)
        ImageDraw.Draw(m).ellipse((x - bx[0] - e, y - bx[1] - e, x - bx[0] + w + e, y - bx[1] + h + e), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(max(2, min(w, h) // 6)))
        im.paste(Image.composite(soft, reg, m), bx[:2])
    k = max(1, round(1100 / max(im.size)))
    if k > 1:
        im = im.resize((im.width * k, im.height * k), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    if name == "fifty_tv":   # split the two broadcast frames
        h2 = im.height // 2
        im.crop((0, 0, im.width, int(im.height * 0.523))).save(os.path.join(DST, "fifty_tv_a.jpg"), quality=93)
        im.crop((0, int(im.height * 0.535), im.width, im.height)).save(os.path.join(DST, "fifty_tv_b.jpg"), quality=93)
    im.save(os.path.join(DST, name + ".jpg"), quality=93)
    print(name, im.size)
