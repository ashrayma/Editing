"""Kohli vs Anderson: "The 1% fix" — the script as recorded (best takes), split into lines.

(id, spoken text, caption text or None for "same as spoken", pause after in seconds)
"""
LINES = [
    ("h1", "In 2014, England. Virat Kohli walked out as India's next superstar, and James Anderson destroyed him.", None, 0.2),
    ("h2", "10 innings. 134 runs. An average of just 13.4.", None, 0.15),
    ("h3", "And Anderson took his wicket 4 times.", None, 0.35),
    ("h4", "4 years later, Kohli came back to England. 593 runs. 2 hundreds. And Anderson? Not even a single wicket.", None, 0.3),
    ("h5", "So what changed? Not his talent. Just 1%.", None, 0.3),
    ("f1", "But if you're a true cricket fan who loves the cricket beyond the scorecard, you must follow this page.", None, 0.3),
    ("t1", "In 2014, Kohli's backlift pointed towards 2nd and 3rd slip. So every time Anderson swung the ball away, his bat came down across the line with hard hands,", None, 0.1),
    ("t2", "and the edge flew straight to the slips.", None, 0.4),
    ("k1", "After that tour, Kohli went back to work, with advice from Sachin Tendulkar himself. He started batting outside his crease, meeting the swing before it could move.", None, 0.25),
    ("k2", "And he brought his backlift straight, between 1st slip and the keeper. A shorter arc. Softer hands. Playing the ball under his eyes.", None, 0.35),
    ("r1", "The result? Edgbaston 2018. 149 out of India's 274. Anderson beat the bat again and again, but never found the edge.", None, 0.35),
    ("r2", "1% change in technique. 100% change in the result.", None, 0.4),
    ("q1", "The greatest players don't just have the talent, they fix their flaws.", None, 0.25),
    ("q2", "So tell me, which innings in England is your favourite? Drop it in the comments.", None, 0.3),
]

TAKES = {"A": "vo_raw/a.m4a", "B": "vo_raw/b.m4a"}
PIECES = {
    "h1": [("A", 7.75, 12.7)], "h2": [("A", 12.75, 16.59)], "h3": [("A", 16.8, 18.74)], "h4": [("A", 18.74, 24.56)],
    "h5": [("A", 24.7, 28.3)], "f1": [("A", 28.35, 33.65)], "t1": [("A", 33.85, 42.9)], "t2": [("A", 42.9, 45.54)],
    "k1": [("B", 2.6, 10.68)], "k2": [("B", 11.0, 18.36)], "r1": [("B", 22.95, 31.75)], "r2": [("B", 32.9, 35.76)],
    "q1": [("B", 42.45, 45.45)], "q2": [("B", 45.45, 49.68)],
}
