#!/usr/bin/env python3
"""Edit-ready assets for the Joon reel.

- incoming/joon_clip.mp4 (DPL 2026 highlights, 720x1280): cut into shots, upscaled to 1080x1920. The DPL bug
  (top right) stays as the source credit. Shots that carry the clip's own "MOST SIXES" caption are avoided.
- incoming/joon_sold.jpg (IPL auction poster, ₹19.75 CR): used whole for the hook, plus a cut-out of Joon.
- assets/dl/*: Commons photos (GODL-India / CC BY 2.0): Rohit, Bumrah (PMO 2024), Pant (Trent Bridge 2018).
  Cut-outs made with rembg (isnet-general-use).
"""
import os, subprocess
from PIL import Image
from rembg import remove, new_session

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
SRC = os.path.join(HERE, "incoming", "joon_clip.mp4")
ENC = ["-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30"]
SHOTS = [  # name, start, end, speed
    ("j_face",   0.25, 2.20, 1.0),   # helmet close-up (clip's own SIDDHARTH JOON title)
    ("j_six1",   3.70, 4.60, 0.7),   # first big hit
    ("j_six1b",  4.95, 5.95, 0.7),   # (the clip's white flash at 4.75 s cut out)
    ("j_face2",  6.20, 7.00, 0.7),
    ("j_shot2",  7.00, 7.50, 0.6),
    ("j_shot4", 11.70, 12.70, 0.7),
    ("j_face3", 14.70, 15.45, 0.6),
    ("j_shot5", 15.45, 16.40, 0.7),
    ("j_shot6", 16.90, 17.75, 0.6),
    ("j_fist",  18.40, 19.95, 1.0),  # fist bump with partner
    ("j_shot8", 21.90, 22.75, 0.6),
]
HOLD = 4  # held last frame so a scene never outruns its shot

for name, s, e, sp in SHOTS:
    out = os.path.join(A, name + ".mp4")
    vf = f"setpts={1/sp:.4f}*(PTS-STARTPTS),scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration={HOLD}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(e - s), "-i", SRC, "-vf", vf] + ENC + [out], check=True)

sess = new_session("isnet-general-use")
def cut(src, dst, crop=None, scale=1.0):
    im = Image.open(src).convert("RGB")
    if crop: im = im.crop(crop)
    if scale != 1.0: im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    o = remove(im, session=sess)
    o = o.crop(o.getbbox())
    o.save(dst)
    print(dst, o.size)

dl = os.path.join(A, "dl")
Image.open(os.path.join(HERE, "incoming", "joon_sold.jpg")).convert("RGB").save(os.path.join(A, "poster.jpg"), quality=95)
cut(os.path.join(HERE, "incoming", "joon_sold.jpg"), os.path.join(A, "cut_joon.png"), crop=(0, 60, 300, 470), scale=2.0)
cut(os.path.join(dl, "Rohit_Sharma_in_PMO_New_Delhi.jpg"), os.path.join(A, "cut_rohit.png"))
cut(os.path.join(dl, "Jasprit_Bumrah_in_PMO_New_Delhi.jpg"), os.path.join(A, "cut_bumrah.png"))
cut(os.path.join(dl, "Rishabh_Pant_29693622367_cropped.jpg"), os.path.join(A, "cut_pant.png"))
