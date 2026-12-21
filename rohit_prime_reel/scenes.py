"""What is on screen, line by line ("Prime at 39?").

TITLES: per line, the words that land big, each on the spoken word it belongs to:
    (word, style, text)   style: anton | script | sscript (small script above/below) | label (small caps)
    a style ending in "!" starts a new title block (the previous one clears); a line's first style starting
    with "+" adds to the previous line's block instead of starting its own.
SCENES: the picture layer. A scene starts at its anchor and holds until the next scene; each element in it can
    have its own entrance anchor. Anchors: "line" or ("line", "word").
"""

TITLES = {
    "h1": [("prime", "script", "prime")],
    "h2": [("age", "+sscript", "at the age of"), ("39", "anton", "39?")],
    "h3": [("crazy", "script", "crazy.")],
    "c1": [("follow", "script", "follow"), ("page", "anton", "THIS PAGE")],
    "s1": [("had", "sscript", "he had"), ("retired", "anton", "RETIRED"), ("Tests", "sscript", "from Tests.")],
    "s2": [("ODI", "sscript", "the ODI"), ("captaincy", "anton", "CAPTAINCY"), ("gone", "sscript", "was gone.")],
    "s3": [("writing", "script", "writing him off.")],
    "s4": [("then", "sscript", "since then?"), ("4", "anton", "4 HUNDREDS"), ("2026", "sscript", "in 2026.")],
    "s5": [("row", "sscript", "2 in a row"), ("116", "anton", "116, THEN 179.")],
    "w1": [("prime", "script", "prime")],
    "w2": [("year", "sscript", "it already has a year"), ("2019", "anton", "2019.")],
    "w3": [("7", "anton", "7 HUNDREDS"), ("year", "sscript", "in 1 year."),
           ("5", "anton!", "5 OF THEM"), ("World", "sscript", "at 1 World Cup.")],
    "w4": [("survives", "script", "survives.")],
    "d1": [("Start", "sscript", "start with the"), ("hundreds", "anton", "HUNDREDS.")],
    "d3": [("best", "script", "best since 2019.")],
    "d4": [("now", "sscript", "now, the"), ("method", "anton", "METHOD.")],
    "d5": [("strike", "sscript", "strike rate in his 100s")],
    "d6": [("129", "anton", "129.")],
    "d7": [("long", "sscript", "not just long."), ("fast", "anton", "FAST.")],
    "d8": [("big", "sscript", "the big ones"), ("back", "anton", "ARE BACK.")],
    "d9": [("179", "anton!", "179"), ("balls", "label", "122 BALLS  ·  11 SIXES")],
    "d10": [("9th", "anton!", "9 SCORES OF 150+"), ("No", "sscript", "no one has more.")],
    "q1": [("decides", "script", "decides everything.")],
    "q2": [("Where", "anton", "WHERE?")],
    "q3": [("3", "sscript", "3 of 4 came"), ("home", "anton", "AT HOME.")],
    "q4": [("2027", "anton", "2027"), ("South", "sscript", "is in South Africa.")],
    "q5": [("averages", "sscript", "he averages"), ("under", "anton", "UNDER 20.")],
    "e1": [("yet", "script", "not yet.")],
    "e2": [("40", "anton", "40"), ("World", "sscript", "at that World Cup.")],
    "e3": [("crack", "sscript", "crack South Africa at 40"), ("prime", "script", "that's his prime.")],
    "e4": [("Prime", "anton", "PRIME?"), ("not", "sscript", "or not?")],
}

BCCI, MI, ICC, STAR = "PHOTO: BCCI", "PHOTO: MUMBAI INDIANS", "VIDEO: ICC", "VIDEO: STAR SPORTS"

SCENES = [
    ("h1", [dict(k="arch", cut="wc19_ton_raise", h=900, credit=BCCI)]),
    ("h3", [dict(k="circle"), dict(k="pola", src="sydney_balcony", w=720, rot=-4, bw=1, credit=BCCI)]),
    ("c1", [dict(k="wipe", mark="follow"), dict(k="logo")]),
    ("s1", [dict(k="wave"), dict(k="pola", src="sydney_bench", w=740, rot=-3, bw=1, credit=BCCI),
            dict(k="pola", at=("s2", "ODI"), src="gill_odi_captain_rohit_inset", w=560, rot=4, dx=110, dy=40, credit="GRAPHIC: CRICKET GYAN")]),
    ("s3", [dict(k="circle", d=700), dict(k="cutc", cut="mi_45_back", h=860, bw=1, credit="PHOTO: BCCI / IPL")]),
    ("s4", [dict(k="scores", at=("s4", "4"), hi=("s5", "row"))]),
    ("w1", [dict(k="wipe", mark="prime")]),
    ("w2", [dict(k="arch", cut="wc19_ton_sa", h=640, w=700, credit=BCCI)]),
    ("w3", [dict(k="wave"), dict(k="pola", src="wc19_ton_flags", w=760, rot=-4, credit=BCCI),
            dict(k="pola", at=("w3", "5"), src="wc19_shot", w=700, rot=5, dx=60, dy=60, credit=BCCI)]),
    ("w4", [dict(k="versus")]),
    ("d1", [dict(k="bars", title="ODI HUNDREDS  ·  BY YEAR", vmax=7, rows=[
        ("2019", 7, "7", ("d2", "7")), ("2023", 2, "2", ("d2", "0")), ("2024", 0, "0", ("d2", "0")),
        ("2025", 2, "2", ("d2", "0")), ("2026", 4, "4", ("d3", "4"))], hi="2026")]),
    ("d4", [dict(k="slant", cut="captain_point", h=900, credit=BCCI)]),
    ("d5", [dict(k="bars", title="STRIKE RATE  ·  IN HIS 100s", vmax=135, rows=[
        ("2019", 106, "106", ("d5", "strike")), ("2026", 129, "129", ("d6", "129"))], hi="2026")]),
    ("d7", [dict(k="rsq", cut="wc19_six_pak", h=1000, credit=BCCI)]),
    ("d8", [dict(k="wave"), dict(k="pola", src="clip:k264_ton", w=820, rot=-3, credit=STAR)]),
    ("d10", [dict(k="dots", title="ODI SCORES OF 150+  ·  MOST EVER", rows=[("", 9, ("d10", "9th"))], size=92, cols=5)]),
    ("q1", [dict(k="circle", d=660), dict(k="pola", src="clip:wc23_out", w=700, rot=-3, bw=1, credit=ICC)]),
    ("q2", [dict(k="wipe", mark="where?")]),
    ("q3", [dict(k="dots", title="2026 ODI HUNDREDS", rows=[("home", 3, ("q3", "3")), ("away", 1, ("q3", "home"))], size=110, cols=4)]),
    ("q4", [dict(k="wave"), dict(k="pola", src="trophy_2025", w=700, rot=4, credit=BCCI)]),
    ("q5", [dict(k="stats", title="ODIs IN SOUTH AFRICA", items=[("13", "INNINGS"), ("256", "RUNS"), ("19.69", "AVERAGE")])]),
    ("e1", [dict(k="wipe", mark="yet.")]),
    ("e2", [dict(k="arch", cut="ct25_potm", h=960, w=660, credit=BCCI)]),
    ("e4", [dict(k="circle", d=760), dict(k="cutc", cut="king", h=760, credit=MI)]),
]

# 2026 hundreds (Wikipedia list of Rohit's international centuries, checked 21 Dec 2026)
SCORES = [("138", "LORD'S", "JUL 2026"), ("101", "GUWAHATI", "SEP 2026"), ("116", "VIZAG", "DEC 2026"), ("179", "BENGALURU", "DEC 2026")]
