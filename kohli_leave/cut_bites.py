"""Cut each bite into hf/media: <id>.mp4 (window, crests blurred, 1280x720) and <id>_bg.mp4 (heavily blurred backdrop)."""
import os, subprocess
from bites import BITES
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "footage", "clips")

def blur_chain(boxes):
    f, last = [], "[0:v]"
    for n, (x, y, w, h) in enumerate(boxes):
        f.append(f"{last}split[a{n}][b{n}];[b{n}]crop={w}:{h}:{x}:{y},boxblur=luma_radius=8:luma_power=3:chroma_radius=6[c{n}];[a{n}][c{n}]overlay={x}:{y}[v{n}]")
        last = f"[v{n}]"
    return ";".join(f), last

for b in BITES:
    chain, last = blur_chain(b.get("blur", []))
    base = (chain + ";" if chain else "") + f"{last if chain else '[0:v]'}"
    if b.get("crop"):
        x, y, w, h = b["crop"]
        base += f"crop={w}:{h}:{x}:{y},"
    ww, wh = b.get("win", (1280, 720))
    common = ["ffmpeg", "-v", "error", "-y", "-ss", str(b["ss"]), "-i", os.path.join(HERE, b["src"]), "-t", str(b["dur"] + 1.6), "-an"]
    subprocess.run(common + ["-filter_complex", base + f"scale={ww}:{wh}:flags=lanczos,unsharp=5:5:0.6,setsar=1[o]", "-map", "[o]",
                             "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-r", "30", os.path.join(OUT, b["id"] + ".mp4")], check=True)
    subprocess.run(common + ["-filter_complex", base + "scale=640:360,setsar=1,boxblur=20:4,scale=1920:1080,setsar=1[o]", "-map", "[o]",
                             "-c:v", "libx264", "-crf", "26", "-preset", "fast", "-r", "30", os.path.join(OUT, b["id"] + "_bg.mp4")], check=True)
    print("cut", b["id"])
