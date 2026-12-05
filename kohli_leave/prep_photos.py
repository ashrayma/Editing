#!/usr/bin/env python3
"""User photos -> assets/photos/<name>.jpg with every BCCI crest blurred out (brief: no BCCI/IPL logos).
Boxes are (cx, cy, r) in original pixels, found on gridded contact sheets. 'plate' = whole frame blurred (too many crests)."""
import os
from PIL import Image, ImageDraw, ImageFilter

UP = "/root/.claude/uploads/174d1e4d-e55f-5330-b047-9c75a3665764/"
HERE = os.path.dirname(os.path.abspath(__file__))
P = {
    "mcg_point": ("00e86fab-image.jpg", [(1013, 207, 34), (964, 73, 26)]),
    "pace_trio": ("0215d1c4-image.jpg", [(168, 180, 16), (142, 92, 7), (285, 192, 16), (393, 143, 16), (350, 52, 7)]),
    "nz2020_walk": ("568224b3-image.jpg", [(705, 172, 26), (607, 228, 26)]),
    "presser": ("125be5b0-image.jpg", [(375, 38, 24), (425, 250, 24)]),
    "shush": ("29c3e7d4-image.jpg", [(660, 442, 40)]),
    "ring_kiss": ("2ecc90d0-image.jpg", [(450, 404, 40)]),
    "helmet_raise": ("3ea3b523-image.jpg", [(345, 235, 16)]),
    "wtc_roar": ("3f0d5f88-image.jpg", [(664, 375, 34), (547, 82, 30)]),
    "mace_oppo": ("43731d8b-image.jpg", [(265, 216, 28)]),
    "scg_2019": ("5656da82-image.jpg", "plate"),
    "running_sa": ("80e84710-image.jpg", [(335, 125, 14), (330, 85, 14)]),
    "roar_2018": ("8ca83a68-image.jpg", [(383, 203, 22)]),
    "perth2024": ("959edcd4-image.jpg", [(430, 290, 30)]),
    "mace_gavaskar": ("a7e3bc89-image.jpg", [(228, 178, 22), (195, 24, 22)]),
    "perth2018": ("b078a3eb-image.jpg", [(435, 268, 30)]),
    "paine": ("c51fe38c-image.jpg", [(350, 48, 26), (30, 370, 30)]),
    "mace_dharamsala": ("c858943d-image.jpg", [(240, 178, 20), (255, 325, 20)]),
    "virat18": ("da56ad6d-image.jpg", [(233, 252, 20), (300, 80, 18)]),
    "bgt_trophy": ("fc7eaecd-image.jpg", [(483, 225, 30), (630, 535, 32)]),
    "gavaskar": ("02ce2945-image.jpg", [(971, 686, 80)]),
    "anderson": ("084f362e-image.jpg", []),
    "shastri": ("d5359fe6-image.jpg", []),
    "dhoni": ("e752f9cc-image.webp", [(318, 225, 24), (215, 30, 22)]),
    "ganguly": ("/home/user/Editing/gambhir/assets/ganguly.jpg", [(465, 262, 34)]),
}


def blur_spot(im, cx, cy, r):
    box = (max(0, cx - r * 2), max(0, cy - r * 2), min(im.width, cx + r * 2), min(im.height, cy + r * 2))
    region = im.crop(box).filter(ImageFilter.GaussianBlur(max(6, r // 2)))
    region = region.filter(ImageFilter.GaussianBlur(max(6, r // 2)))
    m = Image.new("L", region.size, 0)
    ImageDraw.Draw(m).ellipse((cx - r - box[0], cy - r - box[1], cx + r - box[0], cy + r - box[1]), fill=255)
    im.paste(region, box[:2], m.filter(ImageFilter.GaussianBlur(r / 4)))


for name, (src, spots) in P.items():
    im = Image.open(os.path.join(UP, src)).convert("RGB")
    if spots == "plate":
        im = im.filter(ImageFilter.GaussianBlur(7))
    else:
        for cx, cy, r in spots:
            blur_spot(im, cx, cy, r)
    im.save(os.path.join(HERE, "assets", "photos", name + ".jpg"), quality=94)
    print(name, im.size)
