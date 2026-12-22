#!/usr/bin/env python3
"""Phrase-by-phrase transcript of a Hinglish take (offline multilingual Whisper small via sherpa-onnx).

    python3 hinglish_asr.py vo_raw/x.m4a [hi|en]  ->  printout "[start-end] text" per phrase (split at pauses)
"hi" writes Hindi in Devanagari (reliable words); "en" tends to give romanised Hinglish / English.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kohli_countdown"))
sys.path.insert(0, HERE)
from transcribe import decode  # noqa: E402
from voiceover import SR, voiced_regions  # noqa: E402

M = os.path.join(HERE, "models", "whisper-small")


def main():
    import sherpa_onnx
    lang = sys.argv[2] if len(sys.argv) > 2 else "hi"
    enc = [f for f in os.listdir(M) if "encoder" in f and f.endswith("int8.onnx")][0]
    dec = [f for f in os.listdir(M) if "decoder" in f and f.endswith("int8.onnx")][0]
    tok = [f for f in os.listdir(M) if f.endswith("tokens.txt")][0]
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{M}/{enc}", decoder=f"{M}/{dec}", tokens=f"{M}/{tok}",
                                                     language=lang, task="transcribe", num_threads=4)
    a = decode(sys.argv[1], SR)
    a16 = decode(sys.argv[1], 16000)
    for s0, s1 in voiced_regions(a / max(1e-6, np.abs(a).max())):
        st = rec.create_stream()
        st.accept_waveform(16000, a16[int(max(0, s0 - 0.1) * 16000): int((s1 + 0.1) * 16000)])
        rec.decode_stream(st)
        print(f"[{s0:6.2f}-{s1:6.2f}] {st.result.text.strip()}", flush=True)


if __name__ == "__main__":
    main()
