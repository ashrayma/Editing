"""Graeme Smith: "England's captain forgot his name" — as recorded (best takes), split into lines.

(id, spoken text, caption text or None for "same as spoken", pause after in seconds)
q1: no Hussain clip exists, so the line is narrated (ends on 'Greg' to keep the name hidden).
"""
LINES = [
    ("h0", "This nonchalant behaviour of Nasser Hussain made him lose his captaincy.", None, 0.3),
    ("h1", "England's captain couldn't even remember the name of South Africa's new captain. A few weeks later, he would never forget it again.", None, 0.3),
    ("f1", "Before we get into it, if you're a true cricket fan, you must follow this page. And stay till the end, because I'll reveal who this is.", None, 0.4),
    ("s1", "Summer of 2003. South Africa arrive in England. Their captain is just 22, only a few months into the job. Before the first Test, reporters asked England's captain, Nasser Hussain, about him. His answer?", None, 0.3),
    ("q1", "Hussain intentionally tried to forget his name, and introduced him as Greg.", None, 0.4),
    ("s2", "Then the first Test begins at Edgbaston. The young captain walks out to open the batting, and does not leave. More than 9 hours at the crease. 277 runs.", None, 0.3),
    ("s3", "When that Test ends, Nasser Hussain stepped down as England's captain.", None, 0.4),
    ("l1", "Then they go to Lord's, the home of cricket, and he does it again. 259 runs. The highest score ever by a visiting batsman at Lord's.", None, 0.2),
    ("l2", "Higher than Don Bradman's 254, a record that had stood for 73 years. Lord's stood up and applauded. South Africa won by an innings. One more clue.", None, 0.3),
    ("y1", "Years later, in Sydney, he walked out to bat at number 11 with a broken hand, just to try and save a Test.", None, 0.4),
    ("r1", "Have you guessed him yet? Graeme Smith.", None, 0.3),
    ("r2", "117 Tests. 9,265 runs. And the only man in history to captain his country in more than 100 Tests.", None, 0.3),
    ("r3", "They forgot his name once. Cricket never will.", None, 0.3),
    ("r4", "Share this with someone who has ever been underestimated.", None, 0.3),
]

TAKES = {"A": "vo_raw/a.m4a", "Q": "vo_raw/q.m4a", "H": "vo_raw/h.m4a"}
PIECES = {
    "h0": [("H", 1.25, 5.12)],
    "h1": [("A", 4.95, 11.5)], "f1": [("A", 15.45, 22.56)], "s1": [("A", 24.7, 36.16)], "q1": [("Q", 2.3, 7.3)], "s2": [("A", 37.45, 46.19)],
    "s3": [("A", 46.5, 50.06)], "l1": [("A", 54.85, 62.41)], "l2": [("A", 63.3, 72.88)],
    "y1": [("A", 81.6, 86.4), ("A", 87.8, 89.74)], "r1": [("A", 90.0, 92.47)], "r2": [("A", 92.6, 99.68)],
    "r3": [("A", 99.9, 102.2)], "r4": [("A", 106.2, 109.28)],
}
