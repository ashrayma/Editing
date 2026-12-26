#!/usr/bin/env python3
"""Creator's photos -> assets/u: blur BCCI crests on caps/helmets/mics (same gold-ring detector as the interview),
crop the ICC courtesy strip, cut headline screenshots to the headline, resize to 1100 px on the long side. The automatic detector (crests()) missed most
crests in stills, so photos use MANUAL circles; crests() is kept for reference."""
import os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, "assets", "user"), os.path.join(HERE, "assets", "u")
os.makedirs(DST, exist_ok=True)
CROP = {"tv_shot": (0.27, 0.14, 0.73, 0.885),   # drop BCCI bug, Willow bug and the scorebar
        "drive_her": (0.0, 0.08, 1.0, 1.0)}        # drop the HEROES watermark strip


def crests(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    gold = cv2.inRange(hsv, (19, 65, 95), (40, 255, 255))
    blue = cv2.inRange(hsv, (98, 35, 40), (130, 255, 255))
    g2 = cv2.morphologyEx(gold, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    k, lab, st, cen = cv2.connectedComponentsWithStats(g2)
    res = []
    H, W = img.shape[:2]
    for i in range(1, k):
        x, y, w, h, a = st[i]
        if w < 14 or h < 12 or w > W * 0.4 or not (0.5 < w / h < 2.0):
            continue
        cx, cy, r = x + w / 2, y + h / 2, max(w, h) / 2
        yy, xx = np.ogrid[y:y + h, x:x + w]
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        ann = (d > 0.3) & (d < 0.62)
        if ann.sum() < 8:
            continue
        bf = (blue[y:y + h, x:x + w][ann] > 0).mean()
        gf = (gold[y:y + h, x:x + w][(d > 0.72) & (d < 1.0)] > 0).mean()
        if bf > 0.25 and gf > 0.12:
            res.append((cx, cy, r))
    return res


MANUAL = {  # helmet/cap crest circles (x, y, r) in OUTPUT pixels (long side 1100), read off gridded proofs
    "flick_look": [(200, 237, 22)], "drive_her": [(389, 197, 24), (790, 50, 60)],
    "gill_smile": [(442, 220, 28), (345, 1082, 18)], "gill_punch": [(398, 132, 24)],
    "sachin": [(838, 162, 26)], "helmet_off": [(145, 755, 40)],   # helmet_off: CRICPIXS watermark on the helmet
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
