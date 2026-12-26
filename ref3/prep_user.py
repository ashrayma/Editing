#!/usr/bin/env python3
"""User-supplied photos -> assets/u/*.jpg: crop to the picture, blur IPL/BCCI marks and broadcaster bugs, 2x upscale small ones."""
import os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(HERE, "assets", "user"); D = os.path.join(HERE, "assets", "u")
os.makedirs(D, exist_ok=True)
# name: (crop box or None, [blur ellipses (cx, cy, rx, ry) in source px])
P = {
    "mvp2024_trophy": ((0, 250, 495, 619), [(122, 480, 24, 32)]),          # IPL sleeve logo; "TATA IPL" header cropped off
    "wkts_shot": ((0, 318, 495, 619), [(14, 345, 24, 24), (468, 335, 40, 18)]),   # TATA IPL bug, JioHotstar bug
    "champs2012": ((0, 60, 960, 430), [(285, 150, 75, 60), (690, 175, 95, 24)]),  # DLF IPL logo, "IPL playoffs" sign; IPL banner cropped off
    "stadium": (None, [(660, 1195, 48, 42), (500, 700, 140, 30)]),           # IPL logo on a fan's jersey, hoarding text
    "champs2024": (None, []), "batter_srh": (None, []), "crowd": (None, []), "dhoni_slog": (None, []),
    "narine_serious": (None, []), "narine_wi": (None, []), "narine_kkr_bowl": (None, []), "narine_surrey": (None, []),
    "rashid": (None, []), "score287": (None, []),
}
for n, (box, blurs) in P.items():
    im = Image.open(os.path.join(S, n + ".jpg")).convert("RGB")
    for cx, cy, rx, ry in blurs:
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), 255)
        im.paste(im.filter(ImageFilter.GaussianBlur(max(rx, ry) * 0.8)), (0, 0), m.filter(ImageFilter.GaussianBlur(6)))
    if box:
        im = im.crop(box)
    if max(im.size) < 1100:
        k = 1100 / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 50, 2))
    im.save(os.path.join(D, n + ".jpg"), quality=93)
    print(n, im.size)
