"""Take-B segments (Whisper Hindi pass + the English quotes it skipped), mapped onto vo/vo_full.wav (two cuts)."""
import re, os
HERE = os.path.dirname(os.path.abspath(__file__))
EXTRA = [(18.36, 22.26, "I was contacted one and a half hours before the selection meeting."),
         (226.22, 235.16, "लेकिन क्या कुंबले विलन थे? नहीं! क्या कोहली विलन थे? शायद नहीं! इस विवाद ने एक बात साफ कर दी!"),
         (266.08, 269.58, "2018, इंग्लैंड, एजबेस्टन"),
         (484.48, 496.76, "वही इंसान जिसने दिसंबर 2021 में कोहली को कप्तानी हटाए जाने की जानकारी दी थी। और कैमरे पर कई चौंकाने वाले दावे किए। पहला दावा"),
         (645.85, 662.17, "It's not easy, but it feels right. ना कोई फेयरवेल टेस्ट, ना आखिरी वॉक, ना स्टेडियम की तालियां। 9,230 टेस्ट रन, 30 सेंचुरी, 10,000 से सिर्फ 770 दूर"),
         (672.23, 676.05, "A man with lion's passion. Will miss you, Cheeks."),
         (683.85, 688.05, "so-called great captains have come here and lost series")]
CUTS = [(620.95, 623.85), (662.45, 669.40)]


def m(t):
    """take-B time -> vo_full time"""
    d = 0.0
    for a, b in CUTS:
        if t >= b:
            d += b - a
        elif t > a:
            return a - d
    return t - d


def load():
    segs = []
    for ln in open(os.path.join(HERE, "out", "tx_b.txt")):
        g = re.match(r"\[\s*([\d.]+)-\s*([\d.]+)\]\s*(.*)", ln)
        segs.append((float(g[1]), float(g[2]), g[3]))
    segs += EXTRA
    segs.sort()
    out = []
    for s, e, t in segs:
        a, b = m(s), m(e)
        if b - a < 0.3:      # fully inside a cut
            continue
        out.append([round(a, 2), round(b, 2), t])
    # the Srikkanth segment is gone; "लेकिन उसी दिन…" starts after the cut
    return out


if __name__ == "__main__":
    for k, (a, b, t) in enumerate(load()):
        print(f"{k:3d} {a:7.2f} {b:7.2f} {t}")
