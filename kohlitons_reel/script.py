"""Kohli: "The next generation will only read about this" — as recorded (best takes), split into lines.

(id, spoken text, caption text or None for "same as spoken", pause after in seconds)
"""
LINES = [
    ("h1", "Virat Kohli just broke Sachin Tendulkar's record, and the next generation will only ever read about it.", None, 0.3),
    ("f1", "But before we get into the story, if you're a true cricket fan, you must follow this page.", None, 0.35),
    ("v1", "Yesterday in Vizag: his 56th ODI hundred. 136 off just 96 balls. His 61st List A hundred, the most ever.", None, 0.15),
    ("v2", "1 more than Sachin.", None, 0.35),
    ("v3", "But numbers can't tell you what it feels like to watch him chase.", None, 0.3),
    ("c1", "Hobart 2012: 133 not out off 86 balls.", None, 0.2),
    ("c2", "Mohali 2016: 82 not out against Australia.", None, 0.2),
    ("c3", "Melbourne 2022: 82 not out against Pakistan. The greatest T20I innings ever.", None, 0.2),
    ("c4", "Wankhede 2023: his 50th ODI century, in front of Sachin himself.", None, 0.2),
    ("c5", "Dubai 2025: 100 not out against Pakistan, finished with a boundary.", None, 0.35),
    ("q1", "Everyone says form is temporary, class is permanent. Almost nobody proves it.", None, 0.2),
    ("q2", "Kohli has proved it for 15 years.", None, 0.35),
    ("q3", "His last World Cup for India is less than a year away. So don't miss a single innings.", None, 0.35),
    ("q4", "Kohli or Sachin? Tell me in the comments.", None, 0.3),
]

TAKES = {"A": "vo_raw/a.m4a", "P": "vo_raw/p.m4a"}
PIECES = {
    "h1": [("A", 7.5, 12.95)], "f1": [("A", 16.85, 20.84)], "v1": [("A", 22.04, 27.8), ("P", 7.2, 10.28)], "v2": [("A", 30.95, 32.34)],
    "v3": [("A", 35.85, 39.47)], "c1": [("A", 40.1, 43.37)], "c2": [("A", 43.5, 46.2)], "c3": [("A", 48.0, 53.53)],
    "c4": [("A", 53.9, 57.92)], "c5": [("P", 2.4, 6.47)], "q1": [("A", 62.2, 66.72)], "q2": [("A", 67.0, 69.37)],
    "q3": [("P", 11.3, 16.07)], "q4": [("P", 16.85, 19.75)],
}
