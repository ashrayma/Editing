"""What is on screen, line by line (left-right reel). See shreyas_presser_reel/scenes.py for the format."""

TITLES = {
    "g1": [("questions", "anton", "QUESTIONS"), ("stop", "sscript", "just won't stop.")],
    "g2": [("logic", "sscript", "the logic that dropped"), ("Shreyas", "anton", "SHREYAS IYER")],
    "g3": [("missing", "anton!", "MISSING IN HIS T20 TEAM.")],
    "c1": [("follow", "script", "follow"), ("page", "anton", "THIS PAGE")],
    "o1": [("December", "label", "12 DEC  \u00b7  VIZAG  \u00b7  1st ODI"), ("Ishan", "anton", "ISHAN AT No. 4.")],
    "o2": [("top", "sscript", "in the top 5,"), ("left-hander", "anton", "0 LEFT-HANDERS.")],
    "o3": [("combination", "script", "left-right combination.")],
    "o4": [("Fair", "script", "fair enough.")],
    "r1": [("10", "label", "10 DAYS LATER  \u00b7  RAJKOT"), ("captaining", "anton", "CAPTAIN SHREYAS.")],
    "r2": [("playing", "anton", "HIS PLAYING XI.")],
    "l1": [("left-handers", "sscript", "top 3: all left.")],
    "l2": [("right-hander", "+sscript", "then 1 right-hander,")],
    "l3": [("Tilak", "+sscript", "and then\u2026")],
    "l4": [("7", "anton!", "7 OF 9"), ("left-handers", "sscript", "left-handers in the top 9.")],
    "s1": [("Sanju", "anton", "SANJU SAMSON"), ("match-winners", "sscript", "a World Cup match-winner,")],
    "s2": [("dropped", "anton", "DROPPED.")],
    "w1": [("Remember", "label", "T20 WORLD CUP 2026"), ("off-spinners", "anton", "OFF-SPIN vs LEFTIES.")],
    "w2": [("right-handed", "anton!", "THE RIGHT-HANDER."), ("Sanju", "sscript", "Sanju Samson.")],
    "w3": [("Result", "sscript", "result?"), ("Player", "anton", "PLAYER OF THE TOURNAMENT.")],
    "q1": [("ODIs", "sscript", "if it matters in ODIs,")],
    "q2": [("T20s", "+anton", "WHY NOT IN T20s?"), ("Sanju", "anton!", "WHY IS SANJU OUT?")],
    "q3": [("format", "sscript", "logic by format?"), ("double", "anton", "DOUBLE STANDARDS?")],
    "q4": [("comments", "script", "tell us below.")],
}
END = [("anton", "FAIR?"), ("sscript", "or double standards? comment below.")]

BCCI, JIO = "PHOTO: BCCI", "VIDEO: JIOSTAR"
L, R = "L", "R"
TOP9 = [("VAIBHAV", L, ("l1", "Vaibhav")), ("ABHISHEK", L, ("l1", "Abhishek")), ("ISHAN", L, ("l1", "Ishan")),
        ("SHREYAS", R, ("l2", "Shreyas")), ("TILAK", L, ("l3", "Tilak")), ("NAMAN", R, ("l3", "Naman")),
        ("DUBE", L, ("l3", "Dube")), ("AXAR", L, ("l3", "Axar")), ("ARSHDEEP", L, ("l3", "Arshdeep"))]

SCENES = [
    ("g1", [dict(k="arch", cut="gambhir", h=960, w=660, credit=BCCI)]),
    ("g2", [dict(k="wave"), dict(k="pola", src="clip:trem_a", w=740, rot=-3, credit=JIO)]),
    ("g3", [dict(k="versus", items=[("ODI", "dropped"), ("T20I", "captain")])]),
    ("c1", [dict(k="wipe", mark="follow"), dict(k="logo")]),
    ("o1", [dict(k="arch", cut="ishan", h=980, w=660, credit=BCCI)]),
    ("o2", [dict(k="bats", title="ODI  \u00b7  VIZAG  \u00b7  TOP 5", items=[("", R, ("o2", "top"))] * 5)]),
    ("o3", [dict(k="slant", cut="sh_31.5", h=900, credit=JIO)]),
    ("o4", [dict(k="stats", title="SHREYAS  \u00b7  2026 ODIs", items=[("13", "INNINGS"), ("286", "RUNS")])]),
    ("r1", [dict(k="circle", d=700), dict(k="cutc", cut="sh_36.4", h=860, credit=JIO)]),
    ("r2", [dict(k="bats", title="RAJKOT  \u00b7  1st T20I  \u00b7  TOP 9", items=TOP9, hi=("l4", "7"))]),
    ("s1", [dict(k="rsq", cut="sanju", h=1000, credit=BCCI)]),
    ("s2", [dict(k="pola", src="sanju_ph", w=800, rot=-4, bw=1, credit=BCCI)]),
    ("w1", [dict(k="wave"), dict(k="pola", src="ishan2", w=740, rot=-3, credit=BCCI),
            dict(k="pola", at=("w1", "left-handed"), src="tilak_fist", w=520, rot=5, dx=120, dy=40, credit=BCCI)]),
    ("w2", [dict(k="pola", src="sanju_hi", w=820, rot=3, credit=BCCI)]),
    ("w3", [dict(k="stats", title="SANJU  \u00b7  T20 WORLD CUP 2026", items=[("321", "RUNS"), ("89", "IN THE FINAL")])]),
    ("q1", [dict(k="versus", items=[("ODI", "it matters"), ("T20I", "7 of 9 left")])]),
    ("q2", [dict(k="wave"), dict(k="pola", src="clip:trem_b", w=720, rot=-3, credit=JIO)]),
    ("q3", [dict(k="circle", d=700), dict(k="cutc", cut="sh_38.5", h=860, credit=JIO)]),
    ("q4", [dict(k="pola", src="clip:trem_a", ms=8.0, w=680, rot=-3, credit=JIO)]),
]
