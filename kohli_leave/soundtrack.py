#!/usr/bin/env python3
"""Score + sound design for "Why Did Virat Kohli REALLY Leave?" (all synthesised here, royalty-free) -> out/soundtrack.wav

    python3 soundtrack.py

Music follows the chapters: a tense open that drops dead on the hard cut to black, a warm groove for the rise, a
restless pad for the Kumble saga, a triumphant groove for the Shastri golden era, a dark drone for the losses, ticking
tension for the power shift, a cold drone for the sting, a pulse for Gambhir, and a slow warm close. In the four
voiceless stat interludes the music comes up and carries the screen. The match clips stay muted (no nat sound).
"""

import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kohli_countdown"))
sys.path.insert(0, os.path.join(HERE, "..", "doc_video"))
import music  # noqa: E402
import sfx  # noqa: E402
from music import add  # noqa: E402
from soundtrack import A_MINOR, D_MINOR, WARM, arps, norm, pad, pulse, reverb, section, ticker  # noqa: E402

SR = sfx.SR


def load_wav(path):
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if ch == 2:
        x = x.reshape(-1, 2).mean(1)
    if sr != SR:
        n = int(len(x) * SR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


def clip_audio(src, start, dur):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", os.path.join(HERE, src), "-t", str(dur),
                          "-vn", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768



def main():
    ev = json.load(open(os.path.join(HERE, "out", "events.json")))
    total, B = ev["total"], ev["beats"]
    s = lambda beat, off=0.0: B[beat][0] + off  # noqa: E731
    E_ = lambda beat: B[beat][1]  # noqa: E731
    N = int(SR * total)
    m = np.zeros(N)

    def bed(x, t0, t1, fi=1.5, fo=1.5, g=1.0):
        m[:] += section(norm(x[: int((t1 - t0 + 2) * SR)]) * g, t0, total, fi, fo)

    def groove(t0, t1, g=0.58, fi=0.8, fo=1.5):
        bed(norm(music.track(t1 - t0 + 2)) * 0.85 + norm(reverb(arps(WARM, t1 - t0 + 2), 1.5, 0.3)) * 0.25, t0, t1, fi, fo, g)

    def drone(t0, t1, key=D_MINOR, bpm=70, g=0.55, fi=1.0, fo=1.2):
        bed(reverb(pad(key, t1 - t0 + 2, 6.0, 650), 3.0, 0.5) * 0.7 + norm(pulse(t1 - t0 + 2, bpm, lambda t: min(1, t / 20))) * 0.45,
            t0, t1, fi, fo, g)

    def tension(t0, t1, bpm=96, tk=120, g=0.5, fi=1.0, fo=1.0):
        bed(pulse(t1 - t0 + 2, bpm, lambda t: 0.55) * 0.6 + norm(ticker(t1 - t0 + 2, tk)) * 0.35 +
            norm(reverb(pad(A_MINOR, t1 - t0 + 2, 4.0, 900), 2.0, 0.3)) * 0.4, t0, t1, fi, fo, g)

    def warm(t0, t1, g=0.5, fi=1.5, fo=1.5):
        bed(reverb(pad(WARM, t1 - t0 + 2, 4.0, 1600), 2.5, 0.4) * 0.6 + norm(reverb(arps(WARM, t1 - t0 + 2), 1.5, 0.3)) * 0.5,
            t0, t1, fi, fo, g)

    cut = s("k006") - 0.55
    # hook: tense build that stops dead on the hard cut to black, then the stat slam
    k0 = s("k000") - 0.4
    # v3 cold open: slow-motion, a warm swell that dies into the hard cut (the riser/impact come from the "boom" event)
    warm(0.0, k0, 0.7, 0.4, 0.15)
    bed(reverb(pad(A_MINOR, cut + 2, 4.0, 1000), 2.0, 0.35) * 0.6 + norm(pulse(cut + 2, 92, lambda t: min(1, t / 14))) * 0.6, k0, cut, 0.4, 0.05, 0.62)
    tension(s("k006"), s("k023") - 3.0, 100, 132, 0.55, 0.05, 1.0)
    # 01 the rise
    groove(s("k023") - 3.0, s("k045") - 3.4)
    # 02 Kumble: restless
    bed(reverb(pad(A_MINOR, 200, 5.0, 700), 2.5, 0.45) * 0.7 + norm(pulse(200, 84, lambda t: 0.45)) * 0.4, s("k045") - 3.4, s("k071") - 3.0, 1.5, 1.5, 0.5)
    # 03 Shastri golden era (+ interlude 1)
    groove(s("k071") - 3.0, s("k092"), 0.6)
    # the cracks: losses, NZ, the drought
    drone(s("k092"), s("k099") - 3.0)
    # 04 the power shift: ticking tension; interlude 2 keeps it; interlude 3 (Asia Cup 122*) lifts
    I3a, I3b = E_("k126") + 0.05, s("k127")
    tension(s("k099") - 3.0, I3a, 96, 120, 0.5)
    warm(I3a, I3b, 0.62, 0.6, 0.8)
    drone(I3b, s("k129") - 3.0, A_MINOR, 80)
    # 05 the sting: cold drone with a fast ticker
    bed(reverb(pad(D_MINOR, 200, 7.0, 600), 3.5, 0.55) * 0.8 + norm(ticker(200, 150)) * 0.3, s("k129") - 3.0, s("k143") - 3.0, 1.5, 1.5, 0.52)
    # 06 Gambhir: pulse; interlude 4 = the bat's answer (groove), then the hard phase
    I4a, I4b = E_("k146") + 0.05, s("k147")
    tension(s("k143") - 3.0, I4a, 88, 110, 0.5)
    groove(I4a, I4b, 0.62, 0.5, 0.8)
    drone(I4b, s("k173") - 3.0, D_MINOR, 66)
    # 07 the verdict: slow, warm close
    warm(s("k173") - 3.0, total, 0.5, 2.0, 3.5)
    a = int(cut * SR)
    m[a:int(s("k006") * SR)] = 0.0

    # ------------------------------------------------------------------ voice
    vo = np.zeros(N)
    v = load_wav(os.path.join(HERE, "out", "vo_clean.wav"))
    i = int(ev["lead"] * SR)
    vo[i:i + len(v)] = v[: N - i]
    # v3: interview / statement bites in the speaker's own voice, levelled to the VO
    sys.path.insert(0, HERE)
    from bites import BITES, PAD
    vrms = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2))
    for bt in BITES:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(bt["ss"]), "-i", os.path.join(HERE, bt["src"]), "-t", str(bt["dur"]),
                              "-vn", "-af", "highpass=f=90,lowpass=f=9500,acompressor=threshold=-22dB:ratio=3:attack=10:release=120",
                              "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        x = x * (vrms / max(1e-6, np.sqrt(np.mean(x[np.abs(x) > 0.02] ** 2))))
        f = int(0.08 * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        t = int((B[bt["after"]][1] + PAD) * SR)
        vo[t:t + len(x)] += x[: N - t]

    # ------------------------------------------------------------------ duck music under the voice (interludes stay up)
    hop = SR // 100
    env = np.abs(vo[: N // hop * hop]).reshape(-1, hop).max(1)
    env = np.convolve(env > 0.03, np.ones(25), "same") > 0
    duck = np.repeat(np.where(env, 0.38, 1.0), hop)
    duck = np.convolve(duck, np.ones(SR // 8) / (SR // 8), "same")
    m[: len(duck)] *= duck
    # the voiceless interludes and the end screen: music carries the picture
    up = np.ones(N)
    for t0, t1 in [(E_("k088"), s("k089")), (E_("k104"), s("k105")), (I3a, I3b), (I4a, I4b), (E_("k202"), total)]:
        a, e = int((t0 + 0.3) * SR), int((t1 - 0.2) * SR)
        up[a:e] = 1.6
    up = np.convolve(up, np.ones(SR // 2) / (SR // 2), "same")
    m *= up

    # ------------------------------------------------------------------ SFX on events
    fx = np.zeros(N)
    cache = {}

    def put(name, t, g):
        if name not in cache:
            cache[name] = getattr(sfx, name)()
        add(fx, cache[name], max(0, t), g)

    last = {}
    for e in ev["events"]:
        t, kind = e[0], e[1]
        if t - last.get(kind, -9) < (0.05 if kind == "key" else 0.12):
            continue
        last[kind] = t
        if kind == "whoosh":
            put("whoosh", t - 0.12, 0.16)
        elif kind == "cut":
            put("whoosh", t - 0.10, 0.10)
        elif kind == "paper":
            put("camera_shutter", t, 0.10)
            put("whoosh", t - 0.08, 0.07)
        elif kind == "tick":
            put("tick", t, 0.12)
        elif kind == "key":
            put("tick", t, 0.3)
            put("camera_shutter", t + 0.01, 0.05)
        elif kind == "slam":
            put("impact", t, 0.22)
        elif kind == "roll":
            for k in range(8):
                put("tick", t + 0.05 * k, 0.08)
        elif kind == "pop":
            put("pop", t, 0.14)
        elif kind == "stamp":
            put("impact", t, 0.26)
        elif kind == "soft":
            put("pop", t, 0.08)
        elif kind == "boom":
            put("riser", t - 1.8, 0.16)
            put("impact", t, 0.36)
        elif kind == "flip":
            put("camera_shutter", t + 0.1, 0.12)
            put("camera_shutter", t + 0.28, 0.10)
        elif kind == "swell":
            put("riser", t - 1.5, 0.14)
            put("impact", t + 0.05, 0.2)
        elif kind == "msg":
            put("pop", t, 0.18)
        elif kind == "click":
            put("tick", t, 0.3)
        elif kind == "ding":
            put("ding", t, 0.22)
        elif kind == "scratch":
            put("impact", t, 0.3)
            put("whoosh", t, 0.14)
    for k in range(3):                                    # heartbeat into the 1:30 reveal
        put("heartbeat", s("k005", -0.2) + 0.95 * k, 0.28)
    put("impact", s("k011", 0.0), 0.45)                   # 68
    put("impact", s("k011", 1.9), 0.4)                    # 40
    put("impact", s("k011", 3.7), 0.45)                   # 42
    put("impact", s("k108", 0.0), 0.35)                   # "Rohit Sharma, ODI captain"
    put("riser", s("k125", -1.4), 0.22)                   # into 15 Jan 2022
    put("impact", s("k125", 0.0), 0.4)
    put("impact", s("k169", 0.0), 0.35)                   # the Gambhir bite

    mix = vo * 0.95 + m * 0.24 + fx * 0.55
    mix = np.tanh(mix * 1.05) / np.tanh(1.05)
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
    st = np.stack([mix, mix], 1)
    with wave.open(os.path.join(HERE, "out", "soundtrack.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print(f"soundtrack {total:.1f}s written")


if __name__ == "__main__":
    main()
