#!/usr/bin/env python3
"""Phrase-by-phrase transcript of any audio/video (offline Whisper via sherpa-onnx).

    python3 asr.py <file> [en|hi|xx] [model ws|wsen] [min pause s]  ->  printout "[start-end] text"
Splits at pauses (each phrase < 28 s) so Whisper's 30 s window is never exceeded.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from transcribe import decode  # noqa: E402


def regions(a, sr=16000, hop=0.02, thr_db=-38, min_gap=0.35, max_len=26.0):
    n = int(sr * hop)
    e = np.array([np.sqrt((a[i:i + n] ** 2).mean() + 1e-12) for i in range(0, len(a) - n, n)])
    db = 20 * np.log10(e / (e.max() + 1e-9) + 1e-9)
    on = db > thr_db
    out, s, last = [], None, None
    for i, v in enumerate(on):
        t = i * hop
        if v:
            if s is None:
                s = t
            last = t
        elif s is not None and t - last > min_gap:
            out.append([s, last + hop]); s = None
    if s is not None:
        out.append([s, last + hop])
    res = []
    for s, e_ in out:  # split long phrases
        while e_ - s > max_len:
            res.append([s, s + max_len]); s += max_len
        if e_ - s > 0.15:
            res.append([s, e_])
    return res


def main():
    import sherpa_onnx
    path = sys.argv[1]
    lang = sys.argv[2] if len(sys.argv) > 2 else "en"
    m = sys.argv[3] if len(sys.argv) > 3 else "ws"
    gap = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
    M = os.path.join(HERE, "models", m)
    pre = "small.en" if m == "wsen" else "small"
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(
        encoder=f"{M}/{pre}-encoder.int8.onnx", decoder=f"{M}/{pre}-decoder.int8.onnx", tokens=f"{M}/{pre}-tokens.txt",
        language="" if m == "wsen" else lang, task="transcribe", num_threads=4)
    a = decode(path, 16000)
    for s, e in regions(a, min_gap=gap):
        st = rec.create_stream()
        st.accept_waveform(16000, a[int(max(0, s - 0.1) * 16000): int((e + 0.1) * 16000)])
        rec.decode_stream(st)
        print(f"[{s:7.2f}-{e:7.2f}] {st.result.text.strip()}", flush=True)


if __name__ == "__main__":
    main()
