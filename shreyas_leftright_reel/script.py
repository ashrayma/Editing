"""Shreyas left-right reel (23 Dec 2026): "the left-right logic only applies to Shreyas?", on the creator's voice.

(id, spoken text, on-screen caption in English, pause after in seconds). Facts and sources: SCRIPT.md.
"""
LINES = [
    ("g1", "Gautam Gambhir ke liye sawaal khatam hone ka naam hi nahi le rahe.", "The questions just won't stop for Gautam Gambhir.", 0.2),
    ("g2", "Kyunki jis logic se Shreyas Iyer ko ODI team se bahar kiya gaya, wahi logic",
     "Because the logic used to drop Shreyas Iyer from the ODI team", 0.0),
    ("g3", "ab unki T20 team mein missing nazar aa raha hai.", "is missing from his own T20 team.", 0.3),
    ("c1", "Lekin kya hua, woh jaanne se pehle, agar aap true cricket fan ho, toh is page ko follow karo.",
     "But before that, if you're a true cricket fan, you must follow this page.", 0.35),
    ("o1", "12 December, Vizag. Pehle ODI mein Shreyas Iyer playing XI se bahar, aur number 4 par Ishan Kishan ko mauka mila.",
     "12 December, Vizag. 1st ODI: Shreyas Iyer left out, and Ishan Kishan got No. 4.", 0.15),
    ("o2", "Reason diya gaya ki team ke top 5 mein ek bhi left-hander nahi tha,", "The reason: the top 5 had no left-hander,", 0.05),
    ("o3", "aur batting order mein left-right combination zaroori tha.", "and the batting order needed a left-right combination.", 0.2),
    ("o4", "Fair enough! Waise 2026 mein Shreyas ka ODI record bhi kuch khaas nahi tha. 13 innings mein sirf 286 runs.",
     "Fair enough. Shreyas's 2026 ODI record wasn't great either: just 286 runs in 13 innings.", 0.35),
    ("r1", "Lekin ab zara 10 din aage chalte hain. Rajkot. Wahi Shreyas Iyer ab T20 team ki captaincy kar rahe hain.",
     "Now go 10 days ahead. Rajkot. The same Shreyas Iyer is captaining the T20 team.", 0.1),
    ("r2", "Aur unki playing XI dekhiye.", "And look at his playing XI.", 0.15),
    ("l1", "Top 3 mein Vaibhav, Abhishek aur Ishan, teeno left-handers.", "Top 3: Vaibhav, Abhishek and Ishan. All left-handers.", 0.05),
    ("l2", "Uske baad Shreyas right-hander,", "Then Shreyas, a right-hander,", 0.05),
    ("l3", "Tilak left-hander, Naman Dhir right-hander, aur Dube, Axar aur Arshdeep bhi left-handers.",
     "Tilak, left. Naman Dhir, right. And Dube, Axar and Arshdeep, all left-handers.", 0.15),
    ("l4", "Yaani top 9 mein 7 left-handers!", "That's 7 left-handers in the top 9!", 0.35),
    ("s1", "Aur sabse interesting baat? Sanju Samson, jo World Cup mein India ke liye sabse bade match-winners mein se ek rahe,",
     "And the most interesting part? Sanju Samson, one of India's biggest match-winners at the World Cup,", 0.0),
    ("s2", "woh current T20 playing XI se hi drop ho chuke hain.", "has been dropped from the current T20 playing XI.", 0.35),
    ("w1", "Yaad hai 2026 T20 World Cup? Jab opposition ke off-spinners Indian left-handed top order ko",
     "Remember the 2026 T20 World Cup? When opposition off-spinners had India's left-handed top order", 0.0),
    ("w2", "trouble kar rahe the, tab Sanju Samson ko right-handed option ke taur par team mein laaya gaya.",
     "in trouble, Sanju Samson was brought in as the right-handed option.", 0.15),
    ("w3", "Result? 321 runs, final mein 89 runs aur Player of the Tournament ka award!",
     "Result? 321 runs, 89 in the final, and Player of the Tournament!", 0.35),
    ("q1", "Toh sawaal simple hai. Agar ODI mein left-right combination itna important hai,",
     "So the question is simple. If the left-right combination matters so much in ODIs,", 0.05),
    ("q2", "toh T20 mein kyun nahi? Aur agar T20 mein bhi yeh combination important hai, toh World Cup mein India ke liye perform karne wale Sanju Samson ko bahar kyun bithaya ja raha hai?",
     "why not in T20s? And if it matters in T20s too, why is Sanju Samson, who delivered for India at the World Cup, sitting out?", 0.3),
    ("q3", "Kya selection ka logic format aur situation ke hisaab se badal raha hai, ya phir yahan double standards hain?",
     "Is the selection logic changing with the format, or are these double standards?", 0.2),
    ("q4", "Aapki kya opinion hai? Comment mein batao.", "What do you think? Tell us in the comments.", 0.4),
]

# The creator's recording (23 Dec 2026, 2:38): clean take of every line, in seconds. Left out: the first read of the
# hook's second sentence, broken at "T20 team | mein missing" (5.9-12.6); a false start of the follow line
# (20.5-21.9); "12 December" said and restarted (27.3-28.4); the World Cup line, tried 5 times (85.5-107.9, the
# 6th kept); "Toh sawaal simple hai, agar ODI mein left right..." fumbled (127.8-131.5); a click (136.1-136.3).
TAKES = {"V": "vo_raw/voice_182412.m4a"}
RAW = set()
P = {
    "g1": (2.44, 5.72), "g2": (13.40, 17.58), "g3": (17.62, 19.92), "c1": (22.80, 26.75), "o1": (29.90, 35.96),
    "o2": (36.50, 40.80), "o3": (41.16, 44.25), "o4": (44.48, 50.40), "r1": (50.66, 56.28), "r2": (56.58, 58.36),
    "l1": (58.66, 61.74), "l2": (62.02, 63.66), "l3": (64.24, 71.80), "l4": (72.10, 74.40), "s1": (74.46, 81.25),
    "s2": (82.66, 85.15), "w1": (108.22, 115.55), "w2": (117.00, 122.55), "w3": (122.85, 127.80),
    "q1": (131.54, 135.85), "q2": (136.48, 145.08), "q3": (148.62, 154.10), "q4": (154.66, 156.55),
}
PIECES = {k: [("V", a, b)] for k, (a, b) in P.items()}
