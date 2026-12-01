import numpy as np, subprocess
from faster_whisper import WhisperModel
pcm=subprocess.run(["ffmpeg","-v","error","-i","footage/presser.mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=2)
segs,_=m.transcribe(a,language="en",initial_prompt="Gautam Gambhir press conference, Christchurch, New Zealand. NRI, spokesperson, great captains, Siraj.",beam_size=2,word_timestamps=True)
with open("out/presser_tx.txt","w") as f:
    for s in segs:
        f.write(f"[{s.start:6.1f}-{s.end:6.1f}] {s.text.strip()} || "+" ".join(f"{w.word.strip()}@{w.start:.2f}" for w in s.words)+"\n"); f.flush()
