#!/usr/bin/env python3
"""vo/vo_full.wav (take B, 2 lines cut) -> out/vo_clean.wav with room opened up for the pictures, + out/vo_timeline.json.

Gaps are opened at the quietest point between two segments: reveal pauses, chapter stings, and four voiceless
stat interludes (music + on-screen text) that carry the fact-checked extras. Beat ids: k000..k202 (segs.py order).
"""
import json, os, subprocess
import numpy as np
from segs import load
from bites import PRE, gaps as bite_gaps, muted

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
# gap AFTER segment k: seconds
GAPS = {4: 0.6, 5: 1.2, 13: 0.5, 18: 1.0, 22: 3.0, 32: 0.6, 44: 3.0, 66: 0.6, 70: 3.0, 88: 16.0, 96: 1.0, 98: 3.0,
        104: 17.0, 110: 0.6, 121: 0.6, 126: 15.0, 128: 3.0, 140: 0.6, 142: 3.0, 146: 20.0, 158: 0.6, 163: 0.8,
        172: 3.0, 182: 0.6, 192: 0.8, 197: 0.6}


def main():
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "vo", "vo_full.wav"), "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs = load()
    for _k, _g in bite_gaps(lambda k: segs[k + 1][0] - segs[k][0]).items():
        GAPS[_k] = round(GAPS.get(_k, 0) + _g, 2)
    a = a.copy()
    for k in muted():                     # the speaker's own voice replaces this line
        a[int(segs[k][0] * SR) - int(0.05 * SR):int(segs[k + 1][0] * SR) - int(0.05 * SR)] = 0
    hop = SR // 100
    env = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, "same"))

    def quietest(t0, t1):
        i0, i1 = int(t0 * SR), max(int(t0 * SR) + 1, int(t1 * SR))
        return (i0 + int(np.argmin(env[i0:i1]))) / SR

    splits = []   # (src_time, gap)
    for k, g in sorted(GAPS.items()):
        e, nxt = segs[k][1], segs[k + 1][0]
        splits.append((quietest(min(e, nxt) - 0.12, max(e, nxt) + 0.12), g))
    out, pos, shift = [], 0.0, []
    for t, g in splits:
        out.append(a[int(pos * SR):int(t * SR)])
        out.append(np.zeros(int(g * SR), np.float32))
        shift.append((t, g))
        pos = t
    out.append(a[int(pos * SR):])
    y = np.concatenate([np.zeros(int(PRE * SR), np.float32)] + out)

    def mp(t):
        return PRE + t + sum(g for s, g in shift if t >= s - 1e-6)

    beats = []
    for k, (s, e, txt) in enumerate(segs):
        beats.append({"id": f"k{k:03d}", "start": round(mp(s), 3), "end": round(mp(e) if e <= next((s2 for s2, _ in shift if s2 >= s), 1e9) else mp(e), 3), "text": txt})
    # the silence after segment k sits at [z0, z0 + g]: beat k ends before it, beat k+1 starts after it
    for (t, g), k in zip(splits, sorted(GAPS)):
        z0 = PRE + t + sum(g2 for s2, g2 in shift if s2 < t - 1e-6)
        beats[k]["end"] = round(min(beats[k]["end"], z0), 3)
        beats[k + 1]["start"] = round(max(beats[k + 1]["start"], z0 + g), 3)
    # a segment's end never runs into the gap after it
    for k, bt in enumerate(beats):
        if k in GAPS:
            bt["end"] = round(min(bt["end"], beats[k]["start"] + (segs[k][1] - segs[k][0])), 3)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    import wave
    with wave.open(os.path.join(HERE, "out", "vo_clean.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    dur = len(y) / SR
    json.dump({"duration": round(dur, 3), "beats": beats}, open(os.path.join(HERE, "out", "vo_timeline.json"), "w"), ensure_ascii=False, indent=0)
    print(f"vo_clean {dur:.1f}s ({dur/60:.2f} min), {len(beats)} beats, gaps {sum(GAPS.values()):.1f}s")


if __name__ == "__main__":
    main()
