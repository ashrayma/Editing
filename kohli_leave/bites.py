"""Interview / statement bites that play in the speaker's own voice (v3).

Each bite sits in a gap opened in the voiceover right after beat `after`. Picture: the speaker inside a video-call
window over a blurred copy of the same shot, a name/date label, English subtitles. Audio: the original voice, music
ducked under it. Match clips stay muted; only these voices are heard.

Quotes were checked against the source audio (word timings from faster-whisper, Hindi answer translated and matched to
the widely reported English wording of the 15 Dec 2021 press conference).
"""

PRE = 6.0      # cold open (slow-motion) before k000
PAD = 0.35     # silence either side of a bite

# blur boxes (x, y, w, h) in source pixels: wall crest, chest crest
PRESSER_BLUR = [(40, 4, 34, 30), (134, 84, 34, 28)]

BITES = [
    dict(id="bt1", after="k003", replaces="k004", src="footage/src/presser21.mp4", ss=159.15, dur=17.35, blur=PRESSER_BLUR,
         who="VIRAT KOHLI", what="PRESS CONFERENCE · 15 DEC 2021",
         subs=[(0.0, 6.6, "Whatever was said about the communication that happened during the decision was inaccurate."),
               (8.2, 14.2, "I was contacted *one and a half hours* before the selection meeting on the 8th…"),
               (14.2, 17.3, "There was *no prior communication* with me at all.")]),
    dict(id="bt2", after="k110", src="footage/src/presser21.mp4", ss=193.75, dur=7.35, blur=PRESSER_BLUR,
         who="VIRAT KOHLI", what="PRESS CONFERENCE · 15 DEC 2021",
         subs=[(0.0, 5.3, "Before ending the call, I was told the five selectors decided I will *not be the ODI captain*…"),
               (5.3, 7.3, "…to which I replied: *okay, fine*.")]),
    dict(id="bt3", after="k115", src="footage/src/presser21.mp4", ss=628.6, dur=19.2, blur=PRESSER_BLUR,
         who="VIRAT KOHLI", what="PRESS CONFERENCE · 15 DEC 2021 · IN HINDI",
         subs=[(0.0, 8.2, "It was received very well. There was *no offence*, no hesitation."),
               (8.2, 15.2, "I was *never told* that I should not leave the T20 captaincy."),
               (15.2, 19.2, "It was called a *progressive step*, in the right direction.")]),
    dict(id="bt4", after="k135", src="footage/src/sting.mp4", ss=36.0, dur=32.0, crop=(48, 14, 252, 264), win=(600, 628),
         who="CHETAN SHARMA", what="THEN CHIEF SELECTOR · HIDDEN CAMERA, FEB 2023 · SOURCE: WION", tag="HIDDEN CAMERA",
         subs=[(0.0, 2.6, "Reporter: But what is the *truth*?"),
               (2.6, 14.2, "He had said… Sourav Ganguly had told him (Kohli) to *reconsider*, which might be in the video conference as well,"),
               (14.2, 22.0, "but it seems *Virat did not hear it*. Nine people were sitting there. It's not as if it was only one person."),
               (22.0, 32.0, "I was also there, all the selectors were there, the president was there. So either Virat *did not listen*, or I don't know.")]),
]


def gaps(seg_len=lambda k: 0.0):
    """{beat index: gap seconds} for build_vo. A bite that `replaces` the next beat plays over that beat's (muted) slot."""
    out = {}
    for b in BITES:
        g = b["dur"] + 2 * PAD
        if b.get("replaces"):
            g -= seg_len(int(b["replaces"][1:]))
        out[int(b["after"][1:])] = round(max(0.3, g), 2)
    return out


def muted():
    return {int(b["replaces"][1:]) for b in BITES if b.get("replaces")}
