"""All-format reel (24 Dec 2026): "is the all-format batter dying?", on the creator's voice.

(id, spoken text, on-screen caption in English, pause after in seconds). Facts and sources: SCRIPT.md.
"""
LINES = [
    ("h1", "Ek hot take: jis tarah cricket badal raha hai, mujhe lagta hai yeh generation retire hote hi all-format batters khatam ho jaayenge.",
     "Hot take: the way cricket is changing, all-format batters will disappear once this generation retires.", 0.3),
    ("c1", "Before we get into it, if you're a true cricket fan, you must follow this page.", None, 0.35),
    ("t1", "Aur trend bhi yahi keh raha hai. India ka T20 captain Test squad mein nahi hai, aur Test captain T20 squad mein nahi.",
     "And the trend agrees. India's T20 captain isn't in the Test squad, and the Test captain isn't in the T20 squad.", 0.3),
    ("s1", "T20 squad ke batters hain Shreyas, Tilak, Abhishek, Vaibhav, Ishan, Prabhsimran aur Naman Dhir.",
     "T20 squad batters: Shreyas, Tilak, Abhishek, Vaibhav, Ishan, Prabhsimran and Naman Dhir.", 0.15),
    ("s2", "Aur Test squad ke batters: Gill, Jaiswal, Rahul, Padikkal, Sai Sudharsan, Pant aur Jurel.",
     "Test squad batters: Gill, Jaiswal, Rahul, Padikkal, Sai Sudharsan, Pant and Jurel.", 0.25),
    ("z1", "Dono squads mein common batters kitne hain? Dono squads mein zero.", "Batters in both squads? 0.", 0.3),
    ("z2", "Dono squads mein sirf 2 players common hain, Mohammed Siraj aur Gurnoor Brar. Aur dono bowlers.",
     "Only 2 players are in both squads: Mohammed Siraj and Gurnoor Brar. Both bowlers.", 0.4),
    ("d1", "Ab zara peeche chaliye. 2007 se 2024 tak India ke T20 captains rahe Dhoni, Kohli aur Rohit.",
     "Now go back. From 2007 to 2024, India's T20 captains were Dhoni, Kohli and Rohit.", 0.1),
    ("d2", "Teeno all-format players.", "All 3, all-format players.", 0.1),
    ("d3", "Teeno ne Test cricket mein bhi India ko lead kiya. Lekin Kohli aur Rohit ke jaane ke baad, woh daur khatam hota dikh raha hai.",
     "All 3 led India in Tests too. But with Kohli and Rohit gone, that era seems to be ending.", 0.3),
    ("e1", "Kyunki T20 ab ek alag hi sport ban chuka hai. Wahan pehli ball se attack chahiye, aur Test mein ghanton tak tikne ka sabr.",
     "Because T20 has become a different sport. It needs attack from ball 1, and Tests need the patience to bat for hours.", 0.3),
    ("e2", "India ke paas duniya ka sabse bada talent pool hai. Phir bhi dono teams mein ek bhi batter common nahi.",
     "India has the biggest talent pool in the world. Yet not 1 batter is common to both teams.", 0.35),
    ("q1", "Toh kya all-format batter khatam ho raha hai?", "So is the all-format batter dying?", 0.1),
    ("q2", "Ya yeh sirf current management ki strategy hai?", "Or is it just the current management's strategy?", 0.2),
    ("q3", "Aapki kya opinion hai? Comment mein batao.", "What do you think? Tell us in the comments.", 0.4),
]

# The creator's recording (24 Dec 2026, 1:38): clean take of every line, in seconds. Left out: 3 false starts of
# "Aur trend bhi yahi..." (11.3-17.3); "T20 squad ke batters dekhiye: Shreyas, Tilak" cut off (24.3-27.0);
# "Kyunki T20" false start (61.4-62.3); "Toh kya all-format... toh kya all..." fumbled (77.4-81.1); the first
# read of the follow line (90.6-93.0). The follow line was recorded last; it now comes right after the hook.
TAKES = {"V": "vo_raw/voice_172851.m4a"}
RAW = set()
P = {
    "h1": (1.96, 8.40), "c1": (93.68, 96.95), "t1": (18.50, 23.96), "s1": (27.80, 33.30), "s2": (33.50, 37.90),
    "z1": (38.08, 41.55), "z2": (44.40, 48.32), "d1": (48.68, 54.22), "d2": (54.40, 55.70), "d3": (56.00, 61.30),
    "e1": (64.60, 70.66), "e2": (71.22, 77.04), "q1": (81.64, 84.34), "q2": (85.16, 87.06), "q3": (88.44, 90.26),
}
PIECES = {k: [("V", a, b)] for k, (a, b) in P.items()}
