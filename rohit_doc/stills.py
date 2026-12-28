#!/usr/bin/env python3
"""Stills from the normalised clips (clipsn/*.mp4) -> assets/st/<clip>_<t>.jpg (7-10 evenly spaced, dark frames skipped),
plus clipsn/<clip>_last.jpg (the TV-set poster frame). Run after prep_clips.sh."""
import glob, os, subprocess
import cv2
os.makedirs("assets/st", exist_ok=True)
for f in sorted(glob.glob("clipsn/*.mp4")):
    n = os.path.basename(f)[:-4]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.3", "-i", f, "-frames:v", "1", "-q:v", "3", f"clipsn/{n}_last.jpg"])
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    k = 10 if d > 60 else 7
    for j in range(k):
        t = d * (j + 0.5) / k
        out = f"assets/st/{n}_{t:.1f}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-q:v", "2", "/tmp/_st.jpg"])
        im = cv2.imread("/tmp/_st.jpg")
        if im is not None and cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).mean() >= 35:
            cv2.imwrite(out, im, [cv2.IMWRITE_JPEG_QUALITY, 93])
print(len(glob.glob("assets/st/*.jpg")), "stills")
