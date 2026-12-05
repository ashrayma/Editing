"""Kohli backed Hardik against everyone — Trent Bridge 2018. As recorded (best takes), split into lines.

(id, spoken text, caption text or None for "same as spoken", pause after in seconds)
"""
LINES = [
    ("h1", "They call Virat Kohli an aggressive captain.", None, 0.15),
    ("h2", "But his greatest captaincy moment wasn't a shout or a send-off. It was backing 1 player when the whole world wanted him dropped.", None, 0.35),
    ("h3", "August 2018. India were 0-2 down in England. The experts wanted Hardik Pandya dropped, and Virat Kohli backed him anyway.", None, 0.2),
    ("h4", "What happened next shut everyone up.", None, 0.3),
    ("f1", "But before we get into it, if you're a true cricket fan, you must follow this page.", None, 0.35),
    ("c1", "Michael Holding said Hardik was not a Test all-rounder. Harbhajan Singh said remove the all-rounder tag.", None, 0.2),
    ("c2", "Fans wanted a specialist batter.", None, 0.2),
    ("c3", "But at Trent Bridge, Virat Kohli picked Hardik Pandya again, against all odds, and chose to bat first.", None, 0.35),
    ("k1", "Kohli led from the front. 97 off 152 balls. A 159-run stand with Rahane. India made 329.", None, 0.3),
    ("k2", "Then England's openers took off. 54 for no loss. The game was slipping away. So Kohli threw the ball to Hardik.", None, 0.35),
    ("k3", "And in the next hour, Hardik destroyed England. 5 wickets for 28 runs, in just 29 balls. From 54 for 0, England were bowled out for 161.", None, 0.35),
    ("k4", "In the second innings, Kohli smashed 103. Hardik hit 52 not out. And India won by 203 runs.", None, 0.4),
    ("e1", "The man they wanted to drop became the match-winner.", None, 0.25),
    ("e2", "That's what great captains do. They back their players when nobody else will.", None, 0.35),
    ("q1", "So tell me, was Kohli India's greatest Test captain? Drop it in the comments.", None, 0.3),
]

TAKES = {"A": "vo_raw/a.m4a"}
PIECES = {
    "h1": [("A", 1.1, 3.08)], "h2": [("A", 7.9, 14.83)], "h3": [("A", 22.26, 28.41)], "h4": [("A", 31.0, 33.24)],
    "f1": [("A", 34.6, 38.12)], "c1": [("A", 38.38, 44.19)], "c2": [("A", 44.55, 47.05)], "c3": [("A", 47.54, 53.17)],
    "k1": [("A", 54.0, 57.1), ("A", 57.95, 62.06)], "k2": [("A", 64.09, 70.79)], "k3": [("A", 73.26, 83.0)],
    "k4": [("A", 83.27, 89.24)], "e1": [("A", 91.4, 94.44)], "e2": [("A", 94.82, 98.84)],
    "q1": [("A", 103.94, 107.13), ("A", 107.51, 108.93)],
}
