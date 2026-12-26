import wave, numpy as np, sys
w = wave.open("out/vo_clean.wav"); SR = w.getframerate()
y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
F = int(0.02 * SR); r = np.sqrt(np.convolve(y ** 2, np.ones(F) / F, "same"))[::F]
def gap(lo, hi):
    seg = r[int(lo / 0.02): int(hi / 0.02)] < 0.02
    best, cur, bs = (0, 0), 0, 0
    for k, q in enumerate(seg):
        if q:
            if cur == 0: bs = k
            cur += 1
            if cur > best[0]: best = (cur, bs)
        else: cur = 0
    n, s = best
    return round(lo + (s + n / 2) * 0.02, 2), round(n * 0.02, 2)
if __name__ == "__main__":
    for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
        print(a, b, gap(float(a), float(b)))
