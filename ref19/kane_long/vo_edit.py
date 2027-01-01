"""Cut the retakes out of the user's raw take (vo_raw/vo.m4a) -> out/vo.wav + out/pieces.json (raw->new times)."""
import json, subprocess, numpy as np
KEEP = [(2.40,11.85),(12.30,14.34),(15.29,16.80),(17.0,21.9),(22.05,24.15),(24.45,28.63),(33.45,34.65),(36.75,42.85),(44.3,48.45),(48.55,50.85),
(51.05,54.0),(54.15,63.05),(63.55,66.6),(68.9,71.05),(71.2,78.75),(78.9,81.25),(81.75,83.55),(85.9,87.0),(87.1,90.7),(91.0,98.33),
(107.9,112.95),(113.1,120.35),(128.45,130.95),(125.4,126.5),(131.25,137.6),(137.7,140.15),(147.7,152.7),(152.9,155.65),(155.9,160.74),(166.8,170.15),
(178.6,185.05),(185.25,190.05),(190.3,195.1),(200.6,206.8),(207.05,213.6),(213.8,214.9),(215.4,216.2),(216.6,221.5),(221.95,223.35),
(223.7,227.05),(230.9,235.0),(235.25,236.65),(241.25,251.1),(254.45,260.85),(265.0,270.02),(271.9,272.95),(279.2,283.2),(283.4,286.2),
(286.4,294.1),(294.5,301.3),(302.0,307.1),(307.6,310.6),(310.8,313.1),(316.5,318.05),(318.3,322.05),(330.85,333.85),(334.0,339.35),
(339.5,342.15),(342.3,346.6),(347.15,347.9),(348.05,351.95),(374.5,379.1),(380.15,382.7),(394.45,399.8),(400.1,404.0),(409.45,414.1),
(426.7,436.5),(436.8,440.25),(458.5,466.85),(467.0,469.6),(471.3,472.05),(472.3,473.9),(474.2,475.1),(475.25,484.0)]
GAP = 0.28
SR = 48000
raw = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","vo_raw/vo.m4a","-af","highpass=f=70,afftdn=nf=-25","-ac","1","-ar",str(SR),"-f","f32le","-"],
                                   capture_output=True, check=True).stdout, np.float32)
clip = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","assets/in/clip1.mp4","-af","highpass=f=70","-ac","1","-ar",str(SR),"-f","f32le","-"],
                                    capture_output=True, check=True).stdout, np.float32)
INSERT = {(271.9, 272.95): ("clip1", 17.49, 30.93)}   # Kane on joining Sir Richard Hadlee (Sport Nation interview)
vr = np.sqrt(np.mean(raw[int(50*SR):int(150*SR)] ** 2))
out, pieces, t = [], [], 0.0
fade = int(0.012 * SR)
for a, b in KEEP:
    x = raw[int(a*SR):int(b*SR)].copy()
    x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
    pieces.append({"raw": [a, b], "new": [round(t, 3), round(t + b - a, 3)]})
    out += [x, np.zeros(int(GAP*SR), np.float32)]
    t += b - a + GAP
    if (a, b) in INSERT:
        nm, c0, c1 = INSERT[(a, b)]
        x = clip[int(c0*SR):int(c1*SR)].copy()
        x *= vr / max(1e-6, np.sqrt(np.mean(x ** 2)))
        x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
        out[-1] = np.zeros(int(0.5*SR), np.float32); t += 0.5 - GAP
        pieces.append({"raw": [c0, c1], "clip": nm, "new": [round(t, 3), round(t + c1 - c0, 3)]})
        out += [x, np.zeros(int(0.5*SR), np.float32)]
        t += c1 - c0 + 0.5
y = np.concatenate([np.zeros(int(0.3*SR), np.float32)] + out)
for p in pieces: p["new"] = [round(p["new"][0] + 0.3, 3), round(p["new"][1] + 0.3, 3)]
y = y / max(1e-6, np.abs(y).max()) * 0.89
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af","acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2",
                "-ar",str(SR),"out/vo.wav"], input=y.tobytes(), check=True)
json.dump(pieces, open("out/pieces.json","w"), indent=0)
print(f"{len(y)/SR:.2f}s from {len(KEEP)} pieces")
