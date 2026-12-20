"""Media for the reel: clip segments (cropped, silent, 30 fps), photo copies, blurred background fills."""
import os
import subprocess
from PIL import Image, ImageEnhance, ImageFilter
from shots import SHOTS, CLIPS

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(HERE, "..", "rohit_doc")


def fill(im, out):
    im = im.convert("RGB")
    w, h = im.size
    s = max(1080 / w, 1920 / h)
    im = im.resize((max(1, int(w * s / 6)), max(1, int(h * s / 6))))
    im = im.filter(ImageFilter.GaussianBlur(5)).resize((int(w * s), int(h * s)), Image.BILINEAR)
    l, t = (im.width - 1080) // 2, (im.height - 1920) // 2
    im = ImageEnhance.Brightness(im.crop((l, t, l + 1080, t + 1920))).enhance(0.5)
    im.save(out, quality=85)


for at, kind, src, o in SHOTS:
    if kind == "ph":
        dst = f"{HERE}/assets/hi/{src}.png"
        if not os.path.exists(dst):
            if src == "rohit_crown":
                Image.open(f"{DOC}/thumb/v6/king_sr.png").crop((0, 0, 992, 1110)).save(dst)
            else:
                Image.open(f"{DOC}/assets/hi/{src}.png").save(dst)
        fill(Image.open(dst), f"{HERE}/assets/fill/{src}.jpg")
    else:
        name, t0, crop, _ = CLIPS[src]
        out = f"{HERE}/clips/{src}.mp4"
        vf = ([f"crop={crop}"] if crop else []) + ["fps=30", "format=yuv420p"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-i", f"{DOC}/clipsn/{name}.mp4", "-t", "6",
                        "-vf", ",".join(vf), "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", out], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.5", "-i", out, "-frames:v", "1", f"{HERE}/clips/{src}_f.png"], check=True)
        fill(Image.open(f"{HERE}/clips/{src}_f.png"), f"{HERE}/assets/fill/{src}.jpg")
    print("ok", src)
