#!/usr/bin/env python3
"""Split every clip in clipsn/ into shots (ffmpeg scene-cut score), grab the middle frame of each, find faces (OpenCV Haar),
-> out/shots.json {clip: [{"a", "b", "face": [cx, cy, h] (fractions) or null}]}, out/shots/<clip>_<k>.jpg"""
import glob, json, os, re, subprocess
import cv2
det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
out = {}
for f in sorted(glob.glob("clipsn/*.mp4")):
    n = os.path.basename(f)[:-4]
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    log = subprocess.run(["ffmpeg", "-i", f, "-vf", "select='gt(scene,0.32)',showinfo", "-f", "null", "-"], capture_output=True, text=True).stderr
    cuts = [0.0] + [float(x) for x in re.findall(r"pts_time:([0-9.]+)", log)] + [d]
    shots = []
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 0.6:
            continue
        k = len(shots)
        jp = f"out/shots/{n}_{k}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(a + b) / 2:.2f}", "-i", f, "-frames:v", "1", "-q:v", "3", jp])
        im = cv2.imread(jp)
        face = None
        if im is not None:
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            fs = det.detectMultiScale(g, 1.1, 6, minSize=(max(24, g.shape[0] // 14),) * 2)
            if len(fs):
                x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
                face = [round((x + w / 2) / g.shape[1], 3), round((y + h / 2) / g.shape[0], 3), round(h / g.shape[0], 3)]
        shots.append({"a": round(a, 2), "b": round(b, 2), "face": face})
    out[n] = shots
    print(n, len(shots), f"{d:.0f}s")
json.dump(out, open("out/shots.json", "w"), indent=0)
