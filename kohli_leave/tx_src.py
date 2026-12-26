import subprocess, numpy as np, sys
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=4)
for src,lang in [("footage/src/presser21.mp4","en"),("footage/src/sting.mp4","hi")]:
    pcm=subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    a=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language=lang,beam_size=3,initial_prompt="Virat Kohli, BCCI, selectors, Chetan Sharma, Sourav Ganguly, T20 captaincy, ODI captaincy, Rohit Sharma.")
    with open("out/tx_"+src.split('/')[-1][:-4]+".txt","w") as f:
        for s in segs: f.write(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}\n"); f.flush()
