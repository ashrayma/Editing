import json, sys
sys.path.insert(0, '.')
import transcribe as T
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=3)
P = ("Bhai, Gautam Gambhir ne toh press conference mein seedha bomb phod diya! Chaar taane maare, aur naam? Ek bhi nahi liya. "
     "Commentary box mein baith ke NRI status bachane wale. Ab ye sunte hi sabne ek hi naam bola, Sunil Gavaskar! "
     "Toh Gambhir ki baat mein dum toh hai! Isi New Zealand ne India ko apne hi ghar mein 3-0 se dho diya tha.")
a = T.load('vo_raw/take_a.m4a')
ph = json.load(open('out/txm/take_a.json'))
out = open('out/txm/words.txt', 'w')
for i, p in enumerate(ph):
    s, e = p['start'], p['end']
    segs, _ = m.transcribe(a[int(s * T.SR): int(e * T.SR)], language="hi", beam_size=3, word_timestamps=True,
                           initial_prompt=P, condition_on_previous_text=False)
    w = " ".join(f"{x.word.strip()}@{s + x.start:.2f}" for sg in segs for x in sg.words)
    out.write(f"#{i:03d} [{s:.2f}-{e:.2f}] {w}\n"); out.flush()
