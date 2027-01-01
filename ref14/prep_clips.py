#!/usr/bin/env python3
"""Fan-mob clips (creator-supplied) -> assets/v/mob.mp4: four cuts, every detected face blurred (YuNet, with a short hold so
blurs don't flicker), number plate blurred on tracked keyframes, the rear-view mirror blurred, audio dropped, 1080x1920.
Frames showing anyone inside the car are not used."""
import os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src", "clips")
MODEL = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/334353655090/scratchpad/models/yunet.onnx"
FPS, W, H = 30, 1080, 1920
# (clip, start, end, fixed boxes [(x0,y0,x1,y1)], plate keyframes [(t, cx, cy)]) in source pixels (720x1280)
CUTS = [
    ("c1", 8.7, 11.0, [(150, 280, 720, 450)], []),
    ("c2", 1.7, 3.3, [], [(1.7, 300, 790), (2.1, 244, 794), (2.5, 296, 810), (2.9, 276, 820), (3.3, 200, 844)]),
    ("c2", 5.6, 6.45, [(0, 1060, 120, 1200)], []),
    ("c1", 3.0, 3.75, [], []),
]
det = cv2.FaceDetectorYN.create(MODEL, "", (720, 1280), 0.5, 0.3, 5000)


def blur(img, x0, y0, x1, y1, k=0):
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(img.shape[1], int(x1)), min(img.shape[0], int(y1))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    roi = img[y0:y1, x0:x1]
    s = max(4, (x1 - x0) // 10)
    small = cv2.resize(roi, (max(1, (x1 - x0) // s), max(1, (y1 - y0) // s)), interpolation=cv2.INTER_LINEAR)
    img[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST), (0, 0), s)


out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(HERE, "assets", "v", "mob.mp4")], stdin=subprocess.PIPE)
total, nfaces = 0, 0
for clip, a, b, fixed, plate in CUTS:
    cap = cv2.VideoCapture(os.path.join(SRC, clip + ".mp4"))
    cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000)
    hold = []
    for k in range(int(round((b - a) * FPS))):
        ok, fr = cap.read()
        if not ok:
            break
        fr = cv2.resize(fr, (720, 1280))
        t = a + k / FPS
        _, faces = det.detect(fr)
        boxes = [] if faces is None else [tuple(f[:4]) for f in faces]
        nfaces += len(boxes)
        hold = [(bx, 4) for bx in boxes] + [(bx, n - 1) for bx, n in hold if n > 1]
        for (x, y, w, h), _n in hold:
            blur(fr, x - w * 0.35, y - h * 0.45, x + w * 1.35, y + h * 1.3)
        for bx in fixed:
            blur(fr, *bx)
        if plate:
            ts = [p[0] for p in plate]
            cx, cy = np.interp(t, ts, [p[1] for p in plate]), np.interp(t, ts, [p[2] for p in plate])
            blur(fr, cx - 85, cy - 40, cx + 85, cy + 40)
        out.stdin.write(cv2.resize(fr, (W, H), interpolation=cv2.INTER_CUBIC).tobytes())
        total += 1
out.stdin.close(); out.wait()
print(f"mob.mp4: {total} frames ({total / FPS:.2f}s), {nfaces} face detections blurred")
