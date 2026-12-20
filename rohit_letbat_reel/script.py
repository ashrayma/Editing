"""Rohit reel "Let the man bat": the user's script (20 Dec 2026), one entry per line.

(id, spoken text, caption text or None for "same as spoken", pause after in seconds)
"""
LINES = [
    ("h1", "You know what is strange about being a Rohit Sharma fan?", None, 0.35),
    ("h2", "For the longest time, we were not even asking him to break records or score centuries.", None, 0.2),
    ("h3", "We just wanted to see him bat freely again.", None, 0.4),
    ("p1", "Because things were not always this easy.", None, 0.3),
    ("p2", "The captaincy was gone.", None, 0.15),
    ("p3", "The runs were not coming consistently.", None, 0.15),
    ("p4", "Every failure brought another question.", None, 0.15),
    ("p5", "Every inning became a discussion about whether Rohit Sharma still belonged in the Indian team.", None, 0.35),
    ("p6", "And somewhere along the way, people almost forgot what this man was capable of.", None, 0.4),
    ("r1", "But Rohit did not need to remind his fans.", None, 0.2),
    ("r2", "He just needed a few innings.", None, 0.35),
    ("r3", "And suddenly, we're watching that familiar Hitman again.", None, 0.2),
    ("r4", "The timing, the pull shots, the massive sixes, the centuries...", None, 0.2),
    ("r5", "and now a breathtaking one seventy nine!", "and now a breathtaking 179!", 0.35),
    ("r6", "It's a reminder that class does not simply disappear.", None, 0.4),
    ("c1", "And if you're a true cricket fan, make sure you follow this page, because we are here to celebrate the stories that make this game special.", None, 0.4),
    ("m1", "But here's what I really want to say.", None, 0.35),
    ("m2", "We don't know how many more years we will get to watch Rohit Sharma in Indian colours.", None, 0.2),
    ("m3", "The twenty twenty seven World Cup could be his final appearance on that stage.", "The 2027 World Cup could be his final appearance on that stage.", 0.35),
    ("m4", "And honestly, that thought makes these moments even more special.", None, 0.4),
    ("d1", "So let's not turn every innings into a debate about his future.", None, 0.2),
    ("d2", "Let's not make every dismissal a discussion about his retirement.", None, 0.3),
    ("d3", "Let's just watch him play.", None, 0.45),
    ("e1", "Because there was a time when we were desperately waiting for this version of Rohit Sharma.", None, 0.2),
    ("e2", "Now that we are getting to see him again, the least we can do is appreciate it.", None, 0.45),
    ("e3", "One day, the Hitman will walk out to bat for India for the last time.", None, 0.4),
    ("e4", "Until then, let the man bat.", None, 0.5),
    ("e5", "We have waited long enough to see him smile again.", None, 0.6),
]

# the user's recording (one take, 20 Dec 2026), the clean read of every line in seconds; retakes dropped:
# "forgot that these men..." (30-34), "class does not simplify" (53-56), "we do-" (69), three false starts of the
# 2027 line (74-81.5), "Let's just what's" (96.3-97.7, spliced), "desperately wetting" (99-103.5), "walk out of" (112.6-115)
TAKES = {"V": "vo_raw/voice_172721.m4a"}
P = {
    "h1": (5.5, 8.15), "h2": (8.3, 13.2), "h3": (13.25, 16.0), "p1": (16.0, 18.45), "p2": (18.5, 19.62),
    "p3": (19.62, 21.55), "p4": (22.8, 25.3), "p5": (25.3, 29.8), "p6": (34.2, 39.45), "r1": (39.5, 42.3),
    "r2": (42.3, 43.68), "r3": (43.7, 46.85), "r4": (46.85, 50.3), "r5": (50.3, 52.85), "r6": (56.0, 59.5),
    "c1": (59.55, 66.9), "m1": (66.95, 68.95), "m2": (69.8, 74.45), "m3": (81.7, 85.92), "m4": (85.92, 89.25),
    "d1": (89.25, 92.33), "d2": (92.33, 95.6), "e1": (103.55, 108.1), "e2": (108.1, 112.55),
    "e3": (115.05, 118.72), "e4": (118.72, 120.55), "e5": (120.55, 123.8),
}
PIECES = {k: [("V", a, b)] for k, (a, b) in P.items()}
PIECES["d3"] = [("V", 95.75, 96.28), ("V", 97.8, 99.28)]
