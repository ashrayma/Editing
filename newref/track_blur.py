#!/usr/bin/env python3
"""Handshake clip: track the BCCI crest on each practice shirt with template matching, blur it every frame."""
import sys, json
import cv2, numpy as np

SRC, DST = "src/in/clip1.mp4", "reel_assets/handshake.mp4"
cap = cv2.VideoCapture(SRC)
fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f)
fps = cap.get(cv2.CAP_PROP_FPS)
n = len(fr)


def track(start, pos, step, stop, half=22, search=60):
    """Follow a crest from frame `start` at `pos` in direction step until stop (exclusive)."""
    out = {}
    x, y = pos
    tpl = None
    k = start
    while k != stop:
        g = cv2.cvtColor(fr[k], cv2.COLOR_BGR2GRAY)
        if tpl is not None:
            x0, y0 = max(x - search, half), max(y - search, half)
            x1, y1 = min(x + search, g.shape[1] - half), min(y + search, g.shape[0] - half)
            win = g[y0 - half:y1 + half, x0 - half:x1 + half]
            if win.shape[0] > tpl.shape[0] and win.shape[1] > tpl.shape[1]:
                r = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
                _, mx, _, ml = cv2.minMaxLoc(r)
                if mx > 0.35:
                    x, y = x0 - half + ml[0] + half, y0 - half + ml[1] + half
        out[k] = (int(x), int(y))
        xa, ya = max(x - half, 0), max(y - half, 0)
        t = g[ya:ya + 2 * half, xa:xa + 2 * half]
        if t.shape == (2 * half, 2 * half):
            tpl = t
        k += step
    return out


KEY = json.loads(sys.argv[1]) if len(sys.argv) > 1 else None
tracks = [
    track(0, (694, 358), 1, min(n, 72)),          # Gambhir, until he leaves frame
    {**track(90, (402, 311), -1, 72), **track(90, (402, 311), 1, n)},  # Kohli when he turns to camera
]
json.dump([{str(k): v for k, v in t.items()} for t in tracks], open("out/handshake_track.json", "w"))
h, w = fr[0].shape[:2]
vw = cv2.VideoWriter("out/handshake_raw.mp4", cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
for k, f in enumerate(fr):
    f = f.copy()
    for t in tracks:
        if k in t:
            x, y = t[k]
            R = 36
            x0, y0, x1, y1 = max(x - R, 0), max(y - R, 0), min(x + R, w), min(y + R, h)
            reg = cv2.GaussianBlur(f[y0:y1, x0:x1], (0, 0), 11)
            m = np.zeros((y1 - y0, x1 - x0), np.float32)
            cv2.circle(m, (x - x0, y - y0), 28, 1.0, -1)
            m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
            f[y0:y1, x0:x1] = (reg * m + f[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)
    vw.write(f)
vw.release()
print(n, "frames")
