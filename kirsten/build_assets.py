#!/usr/bin/env python3
"""Photos for the Kirsten reel, cut out of the topic-idea reference (incoming/ref.mp4, 720x1280).

The reference is a face-cam reel with photos in the lower half or full frame. Each crop below keeps only the
photo: no face-cam, no red title banner, no "GARY KIRSTEN" caption, no rounded inset corners.
"""
import os
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "incoming", "ref.mp4")
OUT = os.path.join(HERE, "assets")

# name, time (s), crop box (left, top, right, bottom) in the 720x1280 frame
CROPS = [
    ("sl_laugh", 3.0, (0, 790, 720, 1280)),       # Kirsten (Sri Lanka kit) laughing with Kohli
    ("sl_heads", 1.0, (0, 790, 720, 1280)),       # Kirsten and Kohli, heads together
    ("dhoni_kirsten", 9.7, (0, 0, 720, 1280)),    # Kirsten with Dhoni, 2008-era India training
    ("kirsten_gambhir_old", 11.5, (0, 0, 720, 652)),   # Kirsten pointing, Gambhir beside him
    ("kirsten_gambhir_new", 11.5, (0, 664, 720, 1280)),  # Kirsten and Gambhir (India coach) today
    ("wc_trophy", 14.0, (0, 0, 720, 1280)),       # 2011 team with the trophy
    ("kirsten_sa", 18.0, (92, 850, 628, 1262)),   # young Kirsten, South Africa jacket
    ("lap_crowd", 21.0, (0, 830, 720, 1274)),     # team lifting Kirsten, lap of honour
    ("kohli_gambhir", 28.0, (0, 818, 720, 1274)), # Kohli and Gambhir side by side
    ("dhoni_yuvi", 30.5, (0, 800, 720, 1280)),    # Dhoni and Yuvraj
    ("sehwag_sachin", 33.0, (0, 818, 720, 1280)), # Sehwag and Sachin
    ("lap_kohli", 38.0, (0, 0, 720, 1280)),       # Kirsten on Kohli's shoulders, Wankhede 2011
    ("kirsten_point", 40.5, (0, 0, 720, 950)),    # Kirsten pointing (caption cropped off)
    ("gambhir_now", 11.5, (300, 664, 720, 1280)),  # Gambhir alone (right of the frame)
    ("kirsten_sl", 42.5, (0, 0, 720, 1280)),      # Kirsten in Sri Lanka training kit
]


def frame(t, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", SRC, "-frames:v", "1", "-q:v", "1", path], check=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(HERE, "incoming", "_f.png")
    for name, t, box in CROPS:
        frame(t, tmp)
        Image.open(tmp).convert("RGB").crop(box).save(os.path.join(OUT, name + ".jpg"), quality=95)
        print(name)
    os.remove(tmp)
