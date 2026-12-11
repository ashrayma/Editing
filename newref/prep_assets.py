#!/usr/bin/env python3
"""Stills for the reel: copy + blur every BCCI crest / ICC mark (oval soft blur, feathered)."""
import os, shutil
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(HERE)
OUT = os.path.join(HERE, "reel_assets")
# slot: (source, [(cx, cy, rx, ry), ...])
STILLS = {
    "kohli_walk": ("src/in/kohli_walk.jpg", [(336, 46, 22, 22), (414, 195, 22, 22)]),
    "kohli_kiss": ("src/in/kohli_kiss.jpg", [(309, 175, 20, 20)]),
    "gg_gill_test": ("src/in/gg_gill_test.jpg", [(444, 292, 22, 26)]),
    "gg_gill_nets": ("src/in/gg_gill_nets.jpg", [(443, 176, 22, 22), (238, 211, 18, 18)]),
    "kohli_mic19": ("src/in/kohli_presser_2019.jpg", [(59, 46, 50, 46), (357, 226, 22, 22)]),
    "kohli_mic_aus": ("src/in/kohli_presser_aus.jpg", [(324, 311, 28, 28)]),
    # 2023 WC frames (from sachin_vs_kohli clips, t=1.0 s): crest, ICC marks, helmet crest
    "wc_kneel": ("src/in/k_kneel.jpg", [(645, 840, 62, 62), (390, 885, 75, 68), (845, 935, 50, 60)]),
    "wc_roar": ("src/in/k_roar.jpg", [(849, 975, 62, 62), (675, 534, 55, 55), (630, 990, 75, 68)]),
    "wc_arms": ("src/in/k_arms.jpg", [(690, 1155, 62, 62), (450, 1195, 75, 75)]),
    "ganguly": (f"{R}/kohli_leave/assets/photos/ganguly_a.jpg", []),
    "kohli_portrait": (f"{R}/thumbs/kohli_test_exit/photos/portrait.jpg", []),
    "gavaskar": (f"{R}/gambhir/reel_assets/s_gavaskar.jpg", []),
    "shastri": (f"{R}/gambhir/reel_assets/s_shastri.jpg", []),
    "bhogle": (f"{R}/gambhir/reel_assets/s_bhogle.jpg", []),
    "ai_mic": (f"{R}/kohli_leave/assets/ai/ai_mic.jpg", []),
    "ai_press_room": (f"{R}/kohli_leave/assets/ai/ai_press_room.jpg", []),
    "ai_comm_box": (f"{R}/gambhir/assets/ai/ai_comm_box.jpg", []),
    "ai_empty_stands": (f"{R}/kohli_leave/assets/ai/ai_empty_stands.jpg", []),
    "ai_trophy": (f"{R}/kohli_leave/assets/ai/ai_spotlight_trophy.jpg", []),
    "ai_boardroom": (f"{R}/kohli_leave/assets/ai/ai_boardroom.jpg", []),
    "gambhir_still": (f"{R}/kohli_leave/assets/photos/gambhir_still.jpg", []),
}


def blur_spots(im, spots):
    for cx, cy, rx, ry in spots:
        box = (max(cx - 2 * rx, 0), max(cy - 2 * ry, 0), min(cx + 2 * rx, im.width), min(cy + 2 * ry, im.height))
        reg = im.crop(box).filter(ImageFilter.GaussianBlur(max(rx, ry) * 1.1))
        m = Image.new("L", reg.size, 0)
        ImageDraw.Draw(m).ellipse((cx - rx - box[0], cy - ry - box[1], cx + rx - box[0], cy + ry - box[1]), fill=255)
        im.paste(reg, box[:2], m.filter(ImageFilter.GaussianBlur(max(rx, ry) * 0.25)))
    return im


import subprocess
for c in ("k_kneel", "k_roar", "k_arms"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", f"{R}/sachin_vs_kohli/reel_assets/{c}.mp4", "-frames:v", "1", "-q:v", "2",
                    os.path.join(HERE, "src", "in", c + ".jpg")], check=True)
os.makedirs(OUT, exist_ok=True)
for slot, (src, spots) in STILLS.items():
    p = src if os.path.isabs(src) else os.path.join(HERE, src)
    im = blur_spots(Image.open(p).convert("RGB"), spots)
    im.save(os.path.join(OUT, slot + ".jpg"), quality=93)
print("stills ok")
