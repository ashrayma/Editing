"""What is on screen, line by line (Shreyas Iyer press-conference reel).

TITLES: per line, the words that land big, each on the spoken word (of the English caption) it belongs to:
    (word, style, text)   style: anton | script | sscript (small script) | label (small caps)
    a style ending in "!" starts a new title block (the previous one clears); a line's first style starting
    with "+" adds to the previous line's block instead of starting its own.
SCENES: the picture layer. A scene starts at its anchor and holds until the next scene; each element in it can
    have its own entrance anchor. Anchors: "line" or ("line", "word").
END: the closing question, shown after the last line.
"""

TITLES = {
    "b0": [("think", "sscript", "\u201cI don't think you've done"), ("studies", "anton", "YOUR STUDIES RIGHT.\u201d")],
    "h1": [("Shreyas", "sscript", "Shreyas Iyer's"), ("press", "anton", "PRESS CONFERENCE.")],
    "h2": [("uncomfortable", "anton", "UNCOMFORTABLE"), ("questions", "sscript", "questions.")],
    "h3": [("defensive", "script", "defensive."), ("impressive", "anton!", "IMPRESSIVE.")],
    "c1": [("follow", "script", "follow"), ("page", "anton", "THIS PAGE")],
    "q1": [("First", "label", "QUESTION 1"), ("ODI", "anton", "OUT OF THE ODI TEAM."), ("prove", "sscript", "a chance to prove himself?")],
    "b1": [("crucial", "sscript", "\u201cmust be crucial for you."), ("another", "anton", "JUST ANOTHER SERIES.\u201d")],
    "q2": [("compared", "anton", "T20 vs ODI.")],
    "b2": [("studies", "script", "studies right.")],
    "d1": [("important", "script", "more important.")],
    "b3": [("mind", "sscript", "\u201cin my mind,"), ("dropped", "anton", "NOT DROPPED.\u201d")],
    "d2": [("combination", "sscript", "the team's combination,"), ("respects", "anton", "RESPECTED.")],
    "s1": [("came", "label", "QUESTION 2"), ("Sanju", "anton", "SANJU SAMSON")],
    "s2": [("World", "sscript", "after such a World Cup,"), ("left", "anton", "WHY LEFT OUT?")],
    "s3": [("selectors", "anton", "ASK THE SELECTORS."), ("not", "sscript", "not me.")],
    "s4": [("praised", "script", "praised his year.")],
    "v1": [("came", "label", "QUESTION 3"), ("Vaibhav", "anton", "VAIBHAV SOORYAVANSHI")],
    "v2": [("country", "sscript", "the whole country wants"), ("home", "anton", "HOME GROUND.")],
    "v3": [("excitement", "anton", "ALL 11 PLAYERS."), ("not", "sscript", "not just Vaibhav.")],
    "v4": [("XI", "anton", "PLAYING XI?"), ("leak", "sscript", "no leaks.")],
    "k1": [("best", "script", "the best part.")],
    "k2": [("control", "anton", "NOT IN HIS CONTROL?")],
    "k3": [("waste", "+sscript", "not worth his time.")],
    "k4": [("practising", "sscript", "practise,"), ("improving", "sscript", "improve,"), ("performing", "anton", "PERFORM.")],
    "e1": [("Agree", "sscript", "agree or disagree,"), ("faced", "anton", "HE FACED THEM.")],
    "e2": [("explained", "sscript", "explained clearly,"), ("composure", "script", "kept his composure.")],
    "e3": [("something", "sscript", "something worth"), ("appreciating", "anton", "APPRECIATING.")],
}
END = [("anton", "RESPECT?"), ("sscript", "or arrogance? tell us below.")]

KHEL, JIO, BCCIV, BCCI, X = "VIDEO: THE KHEL MANTRA", "VIDEO: JIOSTAR", "VIDEO: BCCI", "PHOTO: BCCI", "IMAGE: X"

SCENES = [
    ("b0", [dict(k="bite", line="b0", credit=KHEL)]),
    ("h1", [dict(k="arch", cut="sh_31.5", h=900, credit=JIO)]),
    ("h2", [dict(k="wave"), dict(k="pola", src="clip:trem_a", w=740, rot=-3, credit=JIO),
            dict(k="pola", at=("h2", "criticism"), src="clip:hindi_b", w=640, rot=4, dx=90, dy=70, credit=KHEL)]),
    ("h3", [dict(k="circle", d=700), dict(k="cutc", cut="sh_36.4", h=860, credit=JIO)]),
    ("c1", [dict(k="wipe", mark="follow"), dict(k="logo")]),
    ("q1", [dict(k="versus", items=[("ODI", "left out"), ("T20I", "captain")])]),
    ("b1", [dict(k="bite", line="b1", credit=KHEL)]),
    ("q2", [dict(k="slant", cut="sh_38.5", h=900, credit=JIO)]),
    ("b2", [dict(k="bite", line="b2", credit=KHEL)]),
    ("d1", [dict(k="wipe", mark="important")]),
    ("b3", [dict(k="bite", line="b3", credit=KHEL)]),
    ("d2", [dict(k="arch", cut="sh_40.6", h=900, w=680, credit=JIO)]),
    ("s1", [dict(k="rsq", cut="sanju", h=1000, credit=BCCI)]),
    ("s2", [dict(k="wave"), dict(k="pola", src="sanju_hi", w=780, rot=-3, credit=BCCI)]),
    ("s3", [dict(k="circle", d=700), dict(k="pola", src="clip:trem_b", w=700, rot=3, credit=JIO)]),
    ("s4", [dict(k="pola", src="sanju_ph", w=800, rot=-4, credit=BCCI)]),
    ("v1", [dict(k="arch", cut="vai_34.25", h=900, credit=X)]),
    ("v2", [dict(k="wave"), dict(k="pola", src="vai_5.75", w=720, rot=-3, credit=X),
            dict(k="pola", at=("v2", "home"), src="vai_14.0", w=640, rot=4, dx=90, dy=60, credit=X)]),
    ("v3", [dict(k="dots", title="A PLAYING XI", rows=[("", 11, "v3")], size=100, cols=6)]),
    ("v4", [dict(k="pola", src="clip:vaip", ms=17.6, w=760, rot=-3, credit=BCCIV)]),
    ("k1", [dict(k="circle", d=700), dict(k="cutc", cut="sh_33.6", h=860, credit=JIO)]),
    ("k2", [dict(k="wave"), dict(k="pola", src="clip:trem_b", ms=9.0, w=720, rot=-3, credit=JIO)]),
    ("k4", [dict(k="pola", src="clip:trem_c", w=620, rot=3, dy=110, credit=JIO),
            dict(k="pola", at=("k4", "performing"), src="clip:vaip", ms=4.0, w=560, rot=-5, dx=-120, dy=150, credit=BCCIV)]),
    ("e1", [dict(k="circle", d=700), dict(k="pola", src="clip:hindi_b", ms=14.0, w=700, rot=-3, credit=KHEL)]),
    ("e2", [dict(k="wave"), dict(k="pola", src="clip:trem_c", ms=12.0, w=720, rot=4, credit=JIO)]),
    ("e3", [dict(k="circle", d=760), dict(k="cutc", cut="sh_35.0", h=780, credit=JIO)]),
]
