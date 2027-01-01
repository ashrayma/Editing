#!/usr/bin/env python3
"""Assemble the reel's voice track: creator VO pieces + original clip audio + the two re-recorded quotes.

    src/vo_clean.wav   creator VO (denoised, -16 LUFS)        src/vo2_raw.m4a  Patil / Memon quote takes
    clips/*.mp4        original event audio for clips 1-4
->  out/vo_track.wav + out/beats.json  (segment times and every VO word mapped onto the reel timeline)
"""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
LEAD = 0.15
CLEAN = ("adeclip,highpass=f=75,arnndn=m=src/sh.rnnn:mix=0.92,afftdn=nf=-28:nr=8:tn=1,"
         "equalizer=f=200:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.5:g=2,deesser,"
         "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5")

# (id, kind, source, [(a, b), ...])  -- VO pieces in vo_clean.wav seconds, quotes in vo2 seconds, clips whole
TIMELINE = [
    ("v1", "vo", "vo", [(1.54, 15.09)]),
    ("c1", "clip", "clip1_shreyas", None),
    ("v2", "vo", "vo", [(15.09, 23.16)]),
    ("c2", "clip", "clip2_harsha", None),
    ("v3", "vo", "vo", [(23.16, 29.86)]),
    ("c3", "clip", "clip3_goenka", None),
    ("v4", "vo", "vo", [(29.86, 35.55)]),
    ("c4", "clip", "clip4_gavaskar_hd", None),
    ("v5", "vo", "vo", [(35.55, 42.13), (46.0, 49.97)]),  # first Patil take dropped
    ("q5", "quote", "vo2", [(1.55, 5.95)]),
    ("v6", "vo", "vo", [(49.97, 55.82)]),
    ("q6", "quote", "vo2", [(6.15, 9.55)]),
    ("v7", "vo", "vo", [(55.82, 60.25), (65.6, 68.2)]),  # last of three "follow" takes
]


def load(path, filt=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR)]
    if filt:
        cmd += ["-af", filt]
    cmd += ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def fade(y, ms=12):
    n = min(len(y) // 2, int(SR * ms / 1000))
    y = y.copy()
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def tighten(y, a, max_gap=0.32, keep=0.2, edge=0.08):
    """Shorten pauses longer than max_gap to keep seconds; trim lead/tail silence to edge.
    Returns audio and a list of (src_t, out_t) anchor pairs for mapping word times."""
    hop = int(SR * 0.01)
    env = np.sqrt(np.convolve(y ** 2, np.ones(hop) / hop, "same"))[::hop]
    loud = env > 0.012
    idx = np.flatnonzero(loud)
    if not len(idx):
        return y, [(a, 0.0)]
    first, last = idx[0], idx[-1]
    runs, k = [], first
    while k <= last:
        if not loud[k]:
            j = k
            while j <= last and not loud[j]:
                j += 1
            if (j - k) * 0.01 > max_gap:
                runs.append((k, j))
            k = j
        else:
            k += 1
    keep_iv, cur = [], max(0, first * hop - int(edge * SR))
    for s, e in runs:
        mid_cut_a = s * hop + int(keep / 2 * SR)
        mid_cut_b = e * hop - int(keep / 2 * SR)
        keep_iv.append((cur, mid_cut_a))
        cur = mid_cut_b
    keep_iv.append((cur, min(len(y), last * hop + hop + int(edge * SR))))
    out, anchors, t = [], [], 0.0
    for s, e in keep_iv:
        anchors.append((a + s / SR, t))
        out.append(fade(y[s:e], 8))
        t += (e - s) / SR
    anchors.append((a + keep_iv[-1][1] / SR, t))
    return np.concatenate(out), anchors


def mapper(anchors):
    def f(ts):
        prev = anchors[0]
        for s, o in anchors:
            if s > ts:
                break
            prev = (s, o)
        return prev[1] + (ts - prev[0])
    return f


def main():
    vo = load(os.path.join(HERE, "src", "vo_clean.wav"))
    vo2 = load(os.path.join(HERE, "src", "vo2_raw.m4a"), CLEAN)
    words = json.load(open(os.path.join(HERE, "src", "vo_words.json")))
    track, t = [np.zeros(int(LEAD * SR), np.float32)], LEAD
    segs, mapped = [], []
    for sid, kind, src, parts in TIMELINE:
        if kind == "clip":
            y = load(os.path.join(HERE, "clips", src + ".mp4"), "loudnorm=I=-15:TP=-1.5")
            y = fade(y, 25)
            pad_a, pad_b = 0.12, 0.18
            track.append(np.zeros(int(pad_a * SR), np.float32))
            segs.append({"id": sid, "kind": kind, "src": src, "start": round(t, 3),
                         "a0": round(t + pad_a, 3), "end": round(t + pad_a + len(y) / SR + pad_b, 3)})
            track += [y, np.zeros(int(pad_b * SR), np.float32)]
            t += pad_a + len(y) / SR + pad_b
            continue
        base = vo if src == "vo" else vo2
        seg_start = t
        for a, b in parts:
            y, anchors = tighten(base[int(a * SR):int(b * SR)], a)
            if src == "vo":
                f = mapper(anchors)
                for w in words:
                    if a <= w["s"] < b:
                        mapped.append({"w": w["w"].strip(), "s": round(t + f(w["s"]), 3), "e": round(t + f(min(w["e"], b)), 3), "seg": sid})
            track.append(y)
            t += len(y) / SR
        segs.append({"id": sid, "kind": kind, "start": round(seg_start, 3), "end": round(t, 3)})
    out = np.concatenate(track)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    sf.write(os.path.join(HERE, "out", "vo_track.wav"), out, SR, subtype="PCM_16")
    json.dump({"segs": segs, "words": mapped, "vo_end": round(t, 3)}, open(os.path.join(HERE, "out", "beats.json"), "w"), indent=1)
    for s in segs:
        print(f'{s["id"]:3} {s["kind"]:5} {s["start"]:6.2f}-{s["end"]:6.2f} ({s["end"] - s["start"]:.2f})')
    print("total", round(t, 2))


if __name__ == "__main__":
    os.chdir(HERE)
    main()
