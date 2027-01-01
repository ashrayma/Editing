"""Word-level Hinglish (Roman) transcript of every phrase -> out/txm/words.txt"""
import json, sys
sys.path.insert(0, '.')
import transcribe as T
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
P = ("Ek cricketer jisne India ko do World Cups jitane mein important role play kiya. BCCI ne uske upar laga diya life ban. "
     "Phir criminal court se relief mili, Supreme Court tak ladai pahunchi. Sreesanth, Misbah-ul-Haq, Andre Nel, Harbhajan, Mohammad Amir.")
a = T.load('vo_raw/take_a.m4a')
ph = json.load(open('out/txm/take_a.json'))
out = open('out/txm/words.txt', 'w')
for i, p in enumerate(ph):
    s, e = p['start'], p['end']
    segs, _ = m.transcribe(a[int(s * T.SR): int(e * T.SR)], language="en", beam_size=3, word_timestamps=True,
                           initial_prompt=P, condition_on_previous_text=False, task="transcribe")
    w = " ".join(f"{x.word.strip()}@{s + x.start:.2f}" for sg in segs for x in sg.words)
    out.write(f"#{i:03d} [{s:.2f}-{e:.2f}] {w}\n"); out.flush()
