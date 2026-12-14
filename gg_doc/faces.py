#!/usr/bin/env python3
"""Find the main face in every still and clip the film uses -> out/faces.json {src: [cx, cy, size]} (0..1 of the image).
The film frames each shot on that face (object-position + zoom origin), and pans tall images so the face comes down
into frame. Clips: three frames are checked and the biggest face wins.   python3 faces.py"""
import glob
import json
import os
import subprocess

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
PROF = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")


def best(img):
    g = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    h, w = g.shape
    m = int(min(h, w) * 0.06)
    found = []
    for c, flip in ((FRONT, False), (PROF, False), (PROF, True)):
        gg = cv2.flip(g, 1) if flip else g
        for x, y, fw, fh in c.detectMultiScale(gg, 1.1, 7, minSize=(m, m)):
            if flip:
                x = w - x - fw
            found.append((fw * fh, (x + fw / 2) / w, (y + fh / 2) / h, fh / h))
        if found:
            break
    return max(found) if found else None


def frames(path):
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True).stdout.strip() or 0)
    for f in (0.25, 0.5, 0.75):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(d * f), "-i", path, "-frames:v", "1", "-f", "image2pipe",
                              "-vcodec", "png", "-"], capture_output=True).stdout
        if raw:
            yield cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)


out = {}
srcs = sorted(glob.glob("assets/photos/*.jpg") + glob.glob("assets/ai/*.jpg") + glob.glob("footage/clips/*.mp4") +
              glob.glob("../kohli_leave/footage/clips/*.mp4") + glob.glob("../sreesanth/footage/clips/t20_*.mp4"))
for s in srcs:
    if s.endswith("_bg.mp4"):
        continue
    imgs = list(frames(s)) if s.endswith(".mp4") else [cv2.imread(s)]
    hits = [b for b in (best(i) for i in imgs if i is not None) if b]
    if hits:
        a, cx, cy, sz = max(hits)
        out[s] = [round(cx, 3), round(cy, 3), round(sz, 3)]
json.dump(out, open(os.path.join(HERE, "out", "faces.json"), "w"), indent=0)
print(f"{len(out)} of {len(srcs)} assets have a face")
