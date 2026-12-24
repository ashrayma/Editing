#!/usr/bin/env python3
"""Original underscore for the Kohli 88 -> 100 documentary + SFX + the VO, mixed.

    python3 score.py  ->  out/soundtrack.wav (VO + music + sfx), out/music_sfx_only.wav

A quiet cinematic bed that follows the story: tense pulse under the cold open, warm piano for the childhood,
melancholy for 2011 / Ahmedabad / the fall, a soft rising groove for the opener years, the captaincy, Barbados
and the comeback, and a warm, open ending. Always ducked well under the voice: nothing shouts.
"""
import json
import os
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kohli_countdown"))
import sfx  # noqa: E402
from music import add, hat, hp, hz, kick, lp, pad_chord, pluck, reverb  # noqa: E402
from sfx import SR  # noqa: E402

BPM = 80
BEAT = 60 / BPM
BAR = 4 * BEAT
TL = json.load(open(os.path.join(HERE, "out", "timeline.json")))
LINE = {l["id"]: l for l in TL["lines"]}


def at(i):
    return LINE[i]["start"]


PROG = {  # (bass root, chord notes) x4
    "tense": [(38, [50, 53, 57]), (34, [50, 53, 58]), (38, [50, 53, 57]), (33, [49, 52, 57])],
    "warm": [(36, [55, 60, 64]), (33, [57, 60, 64]), (29, [57, 60, 65]), (31, [55, 59, 62])],
    "sad": [(33, [57, 60, 64]), (29, [57, 60, 65]), (36, [55, 60, 64]), (31, [55, 59, 62])],
    "rise": [(29, [57, 60, 65]), (36, [55, 60, 64]), (31, [55, 59, 62]), (33, [57, 60, 64])],
}
SECTIONS = [  # (start time, mood, drums?)
    (0.0, "tense", False), (at("a05"), "rise", False), (at("a10"), "tense", False), (at("b01"), "warm", False), (at("b05"), "rise", True),
    (at("c01"), "sad", False), (at("c08"), "rise", False), (at("c10"), "rise", True), (at("d01"), "sad", False), (at("d06"), "rise", True),
    (at("e01"), "rise", True), (at("e04"), "warm", False), (at("f01"), "tense", False), (at("g01"), "tense", False), (at("g03"), "rise", True),
    (at("g06"), "sad", False), (at("h01"), "tense", False), (at("h05"), "rise", True), (at("h06"), "warm", False), (at("i01"), "tense", False),
    (at("i05"), "rise", True), (at("j01"), "warm", False), (at("k01"), "tense", False), (at("k05"), "rise", True), (at("k07"), "warm", False),
]


def mood_at(t):
    m = SECTIONS[0]
    for s in SECTIONS:
        if s[0] <= t + 0.01:
            m = s
    return m


def soft_pad(notes, d):
    return lp(pad_chord(notes, d), 1500)


def music(total):
    n = int(SR * (total + 4))
    pads, keys, low, drums = (np.zeros(n) for _ in range(4))
    K, HC = kick(), hat()
    t0, b = 0.0, 0
    while t0 < total:
        start, mood, beat = mood_at(t0)
        root, notes = PROG[mood][b % 4]
        add(pads, soft_pad(notes, BAR + 0.6), t0, 0.5 if mood != "tense" else 0.42)
        add(low, np.sin(2 * np.pi * hz(root) * np.arange(int(SR * BAR)) / SR) * np.exp(-np.arange(int(SR * BAR)) / SR * 0.8), t0, 0.22)
        if mood in ("warm", "rise"):
            arp = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[1] + 12, notes[0] + 24, notes[2] + 12, notes[1] + 12, notes[2] + 12]
            for k, m in enumerate(arp):
                add(keys, pluck(m, 0.9), t0 + k * BEAT / 2, 0.16 if mood == "warm" else 0.13)
        elif mood == "sad":
            for k, m in enumerate([notes[0] + 12, notes[2] + 12, notes[1] + 24]):
                add(keys, pluck(m, 1.6), t0 + k * BEAT * 1.33, 0.15)
        else:  # tense: a heartbeat pulse and a high repeated note
            for k in (0, 1):
                add(drums, lp(K, 220), t0 + k * BEAT * 2, 0.4)
                add(drums, lp(K, 220), t0 + k * BEAT * 2 + 0.28, 0.25)
            for k in range(4):
                add(keys, pluck(notes[2] + 24, 0.5), t0 + k * BEAT, 0.06)
        if beat and t0 - start >= BAR:  # soft groove, after a bar of the new section
            for k in range(4):
                add(drums, lp(K, 900), t0 + k * BEAT, 0.42 if k % 2 == 0 else 0.0)
            for k in range(8):
                add(drums, HC, t0 + k * BEAT / 2, 0.05 if k % 2 else 0.03)
        t0 += BAR
        b += 1
    mix = reverb(pads + keys, 2.2, 0.4) * 0.6 + low * 0.5 + reverb(drums, 0.6, 0.12) * 0.7
    mix = hp(mix, 35)[: int(SR * total)]
    tt = np.arange(len(mix)) / SR
    mix *= np.clip(np.minimum(tt / 2.0, (total - tt) / 4.0), 0, 1)
    return mix / (np.abs(mix).max() + 1e-9) * 0.8


def build_sfx(total, events):
    n = int(SR * (total + 3))
    out = np.zeros(n)
    bank = {
        "whoosh": lp(sfx.whoosh(0.5), 4000) * 0.5,
        "impact": lp(sfx.impact(1.0), 2500) * 0.6,
        "soft": lp(sfx.whoosh(0.7), 2000) * 0.45,
        "boom": lp(sfx.impact(1.6), 1200) * 0.8,
        "tick": sfx.tick() * 0.5,
        "click": sfx.pop() * 0.8,
    }
    for t, kind, g in events:
        if kind in bank and t >= 0:
            add(out, bank[kind], t, g)
    return out[: int(SR * total)]


def read_wav(path):
    import soundfile as sf
    a, sr = sf.read(path, dtype="float32")
    if a.ndim > 1:
        a = a.mean(1)
    if sr != SR:
        import subprocess
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                         capture_output=True).stdout, np.float32)
    return a


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([x, x], 1) * 32767).clip(-32767, 32767).astype(np.int16).tobytes())


def main():
    ev = json.load(open(os.path.join(HERE, "out", "events.json")))
    total = ev["total"]
    n = int(SR * total)
    m = music(total)[:n]
    fx = build_sfx(total, ev["events"])[:n]
    vo = np.zeros(n, np.float32)
    v = read_wav(os.path.join(HERE, "out", "vo.wav"))
    vo[: min(n, len(v))] = v[:n]
    hop = 441
    env = np.abs(vo[: n // hop * hop]).reshape(-1, hop).max(1)
    on = np.convolve(env > 0.03, np.ones(30), "same") > 0
    duck = np.repeat(np.where(on, 0.45, 1.0), hop)
    duck = np.convolve(duck, np.ones(4410) / 4410, "same")
    m[: len(duck)] *= duck
    bed = m * 0.22 + fx * 0.3
    write_wav(os.path.join(HERE, "out", "music_sfx_only.wav"), bed / (np.abs(bed).max() + 1e-9) * 0.9)
    mix = vo / (np.abs(vo).max() + 1e-9) * 0.9 + bed
    write_wav(os.path.join(HERE, "out", "soundtrack.wav"), mix / (np.abs(mix).max() + 1e-9) * 0.92)
    print(f"soundtrack {total:.1f}s, {len(ev['events'])} sfx")


if __name__ == "__main__":
    main()
