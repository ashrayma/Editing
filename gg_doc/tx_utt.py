#!/usr/bin/env python3
"""Utterance-by-utterance transcript of src/vo1 (original seconds), for the fumble audit.
Splits at pauses >= 0.3 s (energy), caps utterances at 14 s, transcribes each on its own (no context, no skipping).
-> src/vo1_utt.jsonl: {"s","e","text","w":[[start,end,word]]}"""
import json, sys, wave, numpy as np
from faster_whisper import WhisperModel
path, t_from = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
w = wave.open(path); sr = w.getframerate()
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
f = int(0.02 * sr)
r = np.sqrt(np.convolve(a ** 2, np.ones(f) / f, "same"))[::f]
sp = r > 0.012
utts, i, n = [], 0, len(sp)
while i < n:
    if not sp[i]:
        i += 1; continue
    j, last = i, i
    while j < n and (j - i) * 0.02 < 14:
        if sp[j]:
            last = j
        elif (j - last) * 0.02 >= 0.3:
            break
        j += 1
    utts.append((max(0, i * 0.02 - 0.12), (last + 1) * 0.02 + 0.12)); i = j
utts = [u for u in utts if u[1] - u[0] > 0.5 and u[0] >= t_from]
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
with open("src/vo1_utt.jsonl", "a") as out:
    for s, e in utts:
        ss, _ = m.transcribe(a[int(s * sr):int(e * sr)], language="hi", word_timestamps=True, condition_on_previous_text=False,
                             temperature=[0, 0.4], beam_size=1, vad_filter=False,
                             max_new_tokens=min(440, int((e - s) * 16) + 12))
        ws = [[round(s + x.start, 2), round(s + x.end, 2), x.word.strip()] for seg in ss for x in seg.words]
        out.write(json.dumps({"s": round(s, 2), "e": round(e, 2), "text": " ".join(x[2] for x in ws), "w": ws}, ensure_ascii=False) + "\n")
        out.flush()
print("UTT_DONE", len(utts))
