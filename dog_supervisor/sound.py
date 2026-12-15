"""Synthesise the sound design for 'The Workshop Supervisor' and mix it with
the original workshop audio. Writes out/soundtrack.wav (15 s, 48 kHz stereo)."""
import subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
DUR = 15.0
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env_ad(n, a, d):
    a, d = int(a * SR), int(d * SR)
    e = np.ones(n)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if d:
        e[-d:] *= np.linspace(1, 0, d)
    return e


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'low', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'high', fs=SR, output='sos'), x)


def place(bus, x, at, gain=1.0):
    i = int(at * SR)
    x = x[: max(0, len(bus) - i)]
    bus[i:i + len(x)] += x * gain


# ---------------------------------------------------------------- SFX
def record_scratch():
    d = 0.42
    t = t_(d)
    # hand moving the record: fast back-and-forth playback speed
    speed = np.sin(2 * np.pi * 5.5 * t) * np.linspace(1.0, 0.25, len(t))
    phase = np.cumsum(220 + 900 * np.abs(speed)) / SR
    saw = 2 * (phase % 1) - 1
    noise = bp(rng.standard_normal(len(t)), 600, 5000)
    x = 0.55 * saw * np.abs(speed) + 0.6 * noise * (0.3 + np.abs(speed))
    x = bp(x, 250, 6000)
    return x * env_ad(len(t), 0.005, 0.12) * 0.9


def cartoon_pop():
    d = 0.16
    t = t_(d)
    f = 180 + 1400 * np.exp(-t * 45)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
    click = np.zeros(len(t))
    click[:120] = rng.standard_normal(120) * np.linspace(1, 0, 120)
    return (x + 0.5 * hp(click, 2000)) * 0.9


def whoosh(d=0.35, up=True):
    t = t_(d)
    n = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    # sweep the band through a few chunks
    chunks = 24
    L = len(t) // chunks
    for k in range(chunks):
        frac = k / (chunks - 1)
        fc = 400 + (3500 if up else -0) * (frac if up else 1 - frac)
        seg = slice(k * L, (k + 1) * L if k < chunks - 1 else len(t))
        out[seg] = bp(n, fc * 0.7, min(fc * 1.4, 20000))[seg]
    e = np.sin(np.pi * np.linspace(0, 1, len(t))) ** 2
    return out * e * 0.5


def shutter():
    x = np.zeros(int(0.12 * SR))
    for at in (0.0, 0.055):
        i = int(at * SR)
        n = 900
        x[i:i + n] += hp(rng.standard_normal(n), 1500) * np.exp(-np.arange(n) / 160)
    return x * 0.8


def ding():
    t = t_(1.4)
    x = 0
    for f, a in ((1318.5, 1.0), (1975.5, 0.5), (2637, 0.3), (3951, 0.12)):
        x = x + a * np.sin(2 * np.pi * f * t)
    return x * np.exp(-t * 3.2) * 0.32


def drumroll(d=2.0):
    t = t_(d)
    x = np.zeros(len(t))
    rate = np.linspace(14, 26, len(t))
    ph = np.cumsum(rate) / SR
    hits = np.where(np.diff(np.floor(ph)) > 0)[0]
    for h in hits:
        n = min(2200, len(t) - h)
        tt = np.arange(n) / SR
        hit = bp(rng.standard_normal(n), 150, 3000) * np.exp(-tt * 40)
        hit += 0.6 * np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 30)
        x[h:h + n] += hit
    cres = np.linspace(0.15, 1.0, len(t)) ** 1.6
    # rising tension tone underneath
    f = 110 * 2 ** (np.linspace(0, 1, len(t)) * 1.0)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)
    return x * cres * 0.55 + lp(tone, 1200) * trem * cres * 0.12


def impact():
    t = t_(0.9)
    boom = np.sin(2 * np.pi * np.cumsum(60 + 80 * np.exp(-t * 18)) / SR) * np.exp(-t * 5)
    crash = hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 6) * 0.25
    return (boom + crash) * 0.7


def sad_trombone():
    """Wah wah wah waaah: four descending muted-brass notes."""
    notes = [(0.00, 0.30, 293.7), (0.34, 0.30, 277.2), (0.68, 0.30, 261.6), (1.02, 1.05, 246.9)]
    total = 2.2
    x = np.zeros(int(total * SR))
    for at, d, f0 in notes:
        t = t_(d)
        f = np.full(len(t), f0)
        if d > 0.5:  # last note wobbles down
            f = f0 * (1 - 0.06 * np.clip((t - 0.25) / 0.8, 0, 1)) * (1 + 0.025 * np.sin(2 * np.pi * 6 * t) * (t > 0.3))
        ph = 2 * np.pi * np.cumsum(f) / SR
        tone = sum((1 / k ** 1.1) * np.sin(k * ph) for k in range(1, 12))
        # 'wah' mute: sweep lowpass open then close
        wah = 0.5 - 0.5 * np.cos(2 * np.pi * np.clip(t / d, 0, 1))
        bright = lp(tone, 2200) * (0.35 + 0.65 * wah)
        dark = lp(tone, 500) * (1 - wah) * 0.6
        place(x, (bright + dark) * env_ad(len(t), 0.03, 0.08), at)
    return x / np.max(np.abs(x)) * 0.55


# ---------------------------------------------------------------- music
def note_hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def corporate_music(d):
    """Serious, corporate 'inspection' bed: 96 bpm, minor, pad + pluck + ticking hats."""
    bpm = 96
    beat = 60 / bpm
    n = int(d * SR)
    out = np.zeros((n,))
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]  # Am F C G
    bar = beat * 4
    t_all = np.arange(n) / SR
    # pad
    for b in range(int(d / bar) + 1):
        root, chord = prog[b % 4]
        start = b * bar
        L = int(min(bar, d - start) * SR)
        if L <= 0:
            break
        t = np.arange(L) / SR
        pad = np.zeros(L)
        for m in chord:
            for det in (-0.08, 0.08):
                f = note_hz(m + det)
                pad += 2 * ((f * t) % 1) - 1
        pad = lp(pad, 900) * env_ad(L, 0.15, 0.2) * 0.05
        bass = np.sin(2 * np.pi * note_hz(root - 12) * t) * env_ad(L, 0.02, 0.2) * 0.22
        place(out, pad + bass, start)
        # pluck arpeggio on 8ths
        arp = chord + [chord[1] + 12]
        for k in range(8):
            at = start + k * beat / 2
            if at >= d:
                break
            m = arp[[0, 1, 2, 3, 2, 1, 2, 3][k]] + 12
            tt = t_(0.5)
            f = note_hz(m)
            pl = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9)
            place(out, pl * 0.12, at)
    # kick on 1 & 3, ticking hats on every 8th (clock-like 'inspection' tick)
    k_t = t_(0.25)
    kick = np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-k_t * 30)) / SR) * np.exp(-k_t * 14) * 0.45
    hat_n = 1800
    hat = hp(rng.standard_normal(hat_n), 7000) * np.exp(-np.arange(hat_n) / 250) * 0.10
    tick_t = t_(0.03)
    tick = np.sin(2 * np.pi * 2400 * tick_t) * np.exp(-tick_t * 200) * 0.08
    i = 0
    while i * beat / 2 < d:
        at = i * beat / 2
        if i % 4 == 0:
            place(out, kick, at)
        if i % 4 == 2:
            place(out, kick, at, 0.7)
        place(out, hat if i % 2 else tick, at)
        i += 1
    fade = np.ones(n)
    fi, fo = int(0.25 * SR), int(0.6 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    return out * fade


def original_audio(src, segments):
    """Rebuild the original audio along the edit's timeline (freezes keep
    rolling room tone so the workshop never goes silent)."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).astype(np.float64)
    out = np.zeros(int(DUR * SR))
    for o0, o1, s0 in segments:
        i0, i1 = int(o0 * SR), int(o1 * SR)
        j0 = int(s0 * SR)
        seg = a[j0:j0 + (i1 - i0)]
        L = len(seg)
        x = seg * env_ad(L, 0.01, 0.01)
        out[i0:i0 + L] += x
    return out


def main(src, dst):
    sfx = np.zeros(int(DUR * SR))
    music = np.zeros(int(DUR * SR))

    place(sfx, whoosh(0.28), 0.0, 0.8)           # punch-in
    place(sfx, record_scratch(), 0.55, 1.0)      # opening: record scratch on freeze
    place(sfx, cartoon_pop(), 1.80, 0.8)         # dog reveal: arrow + text pop
    place(sfx, cartoon_pop(), 2.05, 0.6)
    place(music, corporate_music(8.2), 3.95, 1.0)  # middle: serious corporate bed
    place(sfx, cartoon_pop(), 7.0, 0.55)         # 'inspection' text pop
    place(sfx, whoosh(0.3), 9.85, 0.9)           # quick zoom
    place(sfx, drumroll(2.0), 10.0, 1.5)         # comedic suspense
    place(sfx, impact(), 12.0, 1.1)              # freeze hit
    place(sfx, shutter(), 12.0, 0.8)
    place(sfx, ding(), 12.05, 2.2)               # 'supervisor of the month'
    place(sfx, sad_trombone(), 13.15, 0.6)       # salary punchline

    from edit_map import AUDIO_SEGMENTS
    orig = original_audio(src, AUDIO_SEGMENTS)
    orig *= 10 ** (8 / 20)                       # raw clip is quiet (-28 dB mean)
    # duck original a little under music/sfx but keep it audible underneath
    duck = np.ones(len(orig)) * 0.55
    mix = orig * duck + music * 0.9 + sfx
    mix = hp(mix, 30)
    mix /= max(1e-9, np.max(np.abs(mix))) / 0.95
    st = np.stack([mix, mix], 1).astype(np.float32)
    wavfile.write(dst, SR, st)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
