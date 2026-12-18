#!/usr/bin/env python3
"""Interview clip -> assets/v/interview.mp4: blur every BCCI crest (cap + mic: gold ring on blue) found per frame,
blur the JioHotstar/Star bug top-right, then crop off the top 300 px
(the cap crest moves too much to track reliably; the crop removes it with the bug). Audio kept."""
import os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, "src", "a.mp4"); os.makedirs(os.path.join(HERE, "assets", "v"), exist_ok=True)
tmp = os.path.join(HERE, "assets", "v", "_int_noaudio.mp4"); dst = os.path.join(HERE, "assets", "v", "interview.mp4")
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); W = int(cap.get(3)); H = int(cap.get(4))
out = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
prev = []; ttl = 0; n = 0
def crests(img):
    """BCCI crest = ring of gold leaves around a blue disc. Gold here is H 19-34 (skin sits at H 8-17)."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    gold = cv2.inRange(hsv, (19, 65, 95), (40, 255, 255))
    blue = cv2.inRange(hsv, (98, 35, 60), (130, 255, 255))
    g2 = cv2.morphologyEx(gold, cv2.MORPH_CLOSE, np.ones((17, 17), np.uint8))
    k, lab, st, cen = cv2.connectedComponentsWithStats(g2)
    res = []
    for i in range(1, k):
        x, y, w, h, a = st[i]
        if w < 40 or h < 34 or w > 340 or h > 340 or not (0.6 < w / h < 1.75):
            continue
        cx, cy, r = x + w / 2, y + h / 2, max(w, h) / 2
        yy, xx = np.ogrid[y:y + h, x:x + w]
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        ann = (d > 0.3) & (d < 0.62)
        if ann.sum() < 20:
            continue
        bf = (blue[y:y + h, x:x + w][ann] > 0).mean()
        gf = (gold[y:y + h, x:x + w][(d > 0.72) & (d < 1.0)] > 0).mean()
        if bf > 0.3 and gf > 0.15:
            res.append((cx, cy, r))
    return res
while True:
    ok, f = cap.read()
    if not ok:
        break
    c = crests(f)
    if c:
        prev, ttl = c, 6
    elif ttl > 0:
        c = prev; ttl -= 1
    for cx, cy, r in c:
        R = int(r * 1.18) + 6
        x0, y0, x1, y1 = int(max(0, cx - R)), int(max(0, cy - R)), int(min(W, cx + R)), int(min(H, cy + R))
        reg = f[y0:y1, x0:x1]
        bl = cv2.GaussianBlur(reg, (0, 0), max(6, R / 3))
        m = np.zeros(reg.shape[:2], np.float32); cv2.circle(m, (int(cx - x0), int(cy - y0)), R, 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
        f[y0:y1, x0:x1] = (bl * m + reg * (1 - m)).astype(np.uint8)
    bx0, by0, bx1, by1 = int(W * 0.68), int(H * 0.045), int(W * 0.97), int(H * 0.105)   # JioHotstar | Star bug
    f[by0:by1, bx0:bx1] = cv2.GaussianBlur(f[by0:by1, bx0:bx1], (0, 0), 9)
    out.write(f); n += 1
out.release()
for tag, top in (("a", 170), ("c", 300)):   # a = early camera angles (bites 1-2), c = later close-up (bites 3-4)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", src, "-map", "0:v", "-map", "1:a", "-vf", f"crop=720:{1280 - top}:0:{top}",
                    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", dst.replace(".mp4", f"_{tag}.mp4")], check=True)
os.remove(tmp); print("frames", n, dst)
