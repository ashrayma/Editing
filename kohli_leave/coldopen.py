"""Cold open: the 2023 WC close-up (wc23_50th 25.65-27.38 s) in 0.25x slow motion, chest crest tracked and blurred."""
import subprocess, numpy as np, cv2, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, SS, D = os.path.join(HERE, "footage/src/wc23_50th.mp4"), 25.65, 1.73
W, H = 720, 404
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SS), "-i", SRC, "-t", str(D), "-vf", "crop=720:404:0:440",
                      "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).copy()
cx, cy, r = 563, 268, 30
tpl0 = cv2.cvtColor(fr[0][cy - r:cy + r, cx - r:cx + r], cv2.COLOR_BGR2GRAY)
track, prev = [], (cx, cy, 1.0)
for f in fr:
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    best = (-1, None, None)
    for sc in (0.8, 0.9, 1.0, 1.12, 1.25, 1.4, 1.55):
        t = cv2.resize(tpl0, None, fx=sc, fy=sc)
        res = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(res)
        if mv > best[0]:
            best = (mv, (ml[0] + t.shape[1] // 2, ml[1] + t.shape[0] // 2), sc)
    mv, (x, y), sc = best
    if mv > 0.42 and abs(x - prev[0]) + abs(y - prev[1]) < 90:
        prev = (x, y, sc)
    track.append((prev[0], prev[1], prev[2], mv))
xs = np.array([t[0] for t in track], float); ys = np.array([t[1] for t in track], float); ss_ = np.array([t[2] for t in track])
k = np.ones(3) / 3
xs[1:-1] = np.convolve(xs, k, "valid"); ys[1:-1] = np.convolve(ys, k, "valid")
for n, t in enumerate(track):
    print(n, int(xs[n]), int(ys[n]), round(t[2], 2), round(t[3], 2))
out = []
for f, x, y, sc in zip(fr, xs, ys, ss_):
    x, y = int(x), int(y)
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, (x, y), (int(44 * sc), int(44 * sc)), 0, 0, 360, 255, -1)
    m = cv2.GaussianBlur(m, (31, 31), 0)[..., None] / 255.0
    bl = cv2.GaussianBlur(f, (0, 0), 14)
    out.append((f * (1 - m) + bl * m).astype(np.uint8))
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-vf", "setpts=4*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1920:1080:flags=lanczos,"
                      "eq=contrast=1.08:saturation=0.85,unsharp=5:5:0.5",
                      "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", os.path.join(HERE, "footage/clips/cold_slow.mp4")],
                     stdin=subprocess.PIPE)
p.stdin.write(np.stack(out).tobytes()); p.stdin.close(); p.wait()
