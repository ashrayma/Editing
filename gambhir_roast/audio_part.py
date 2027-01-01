# ----------------------------------------------------------------------------- audio

def build_audio():
    """Voice track (VO + original clip audio) over a tense bed that drops out under the clips."""
    import soundfile as sf
    n = int(SR * TOTAL)
    v, sr = sf.read(os.path.join(HERE, "out", "vo_track.wav"), dtype="float32")
    if sr != SR:
        v = np.interp(np.arange(int(len(v) * SR / sr)) * sr / SR, np.arange(len(v)), v).astype(np.float32)
    vo = np.zeros(n, np.float32)
    vo[: min(n, len(v))] = v[:n]
    from soundtrack import A_MINOR  # noqa: E402
    m = norm(reverb(pad(A_MINOR, TOTAL + 2, bar=4.0, cutoff=1100), 2.5, 0.4)) * 0.55
    m = m[:n] + section(norm(pulse(TOTAL - 2, 104, lambda t: min(1, 0.35 + t / 40))) * 0.5, 1.0, TOTAL, 0.6, 1.5)[:n]
    m = section(m, 0.0, TOTAL, 0.1, 1.8)
    # duck under speech, and pull the bed way down while original clip audio plays
    hop = 441
    env = np.abs(vo[: len(vo) // hop * hop]).reshape(-1, hop).max(1)
    env = np.convolve(env > 0.03, np.ones(30), "same") > 0
    g = np.where(env, 0.5, 1.0)
    for s in BEATS["segs"]:
        if s["kind"] in ("clip", "quote"):
            g[int(s["start"] * SR / hop):int(s["end"] * SR / hop)] = 0.22
    duck = np.convolve(np.repeat(g, hop), np.ones(4410) / 4410, "same")
    m[: len(duck)] *= duck[: len(m)]
    fx = np.zeros(n)
    cache = {}

    def put(name, t, gain):
        if name not in cache:
            cache[name] = getattr(sfx, name)()
        music.add(fx, cache[name], max(0, t), gain)

    gains = {"boom": ("impact", 0.0, 0.2), "whoosh": ("whoosh", -0.12, 0.08), "impact": ("impact", 0.0, 0.13), "soft": ("pop", 0.0, 0.05),
             "pop": ("pop", 0.0, 0.08), "stamp": ("impact", 0.0, 0.16), "tick": ("tick", 0.0, 0.12), "ding": ("ding", 0.0, 0.10)}
    for t, kind in events:
        name, off, gain = gains[kind]
        put(name, t + off, gain)
    mix = vo * 0.95 + m * 0.2 + fx * 0.55
    mix = np.tanh(mix * 1.05) / np.tanh(1.05)
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
    with wave.open(os.path.join(HERE, "out", "reel_soundtrack.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
