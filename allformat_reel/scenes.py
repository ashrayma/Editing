"""What is on screen, line by line (all-format reel). See shreyas_presser_reel/scenes.py for the format."""

TITLES = {
    "h1": [("Hot", "label", "HOT TAKE"), ("all-format", "anton", "ALL-FORMAT BATTERS"), ("disappear", "sscript", "will disappear.")],
    "c1": [("follow", "script", "follow"), ("page", "anton", "THIS PAGE")],
    "t1": [("trend", "script", "the trend agrees.")],
    "s1": [("squad", "sscript", "who bats in both formats?")],
    "z1": [("both", "sscript", "batters in both squads?"), ("0", "anton", "0.")],
    "z2": [("bowlers", "anton", "BOTH BOWLERS.")],
    "d1": [("2007", "anton", "2007 \u2192 2024"), ("captains", "sscript", "India's T20 captains")],
    "d2": [("all-format", "anton", "ALL-FORMAT, ALL 3.")],
    "d3": [("Tests", "sscript", "all 3 led India in Tests."), ("ending", "script", "that era is ending.")],
    "e1": [("different", "script", "a different sport.")],
    "e2": [("talent", "sscript", "the biggest talent pool,"), ("1", "anton", "0 COMMON BATTERS.")],
    "q1": [("dying", "anton", "DYING?")],
    "q2": [("strategy", "script", "or just strategy?")],
    "q3": [("comments", "script", "tell us below.")],
}
END = [("anton", "DEAD?"), ("sscript", "or just a phase? comment below.")]

BCCI, JIO = "PHOTO: BCCI", "VIDEO: JIOSTAR"
T20 = ["SHREYAS", "TILAK", "ABHISHEK", "VAIBHAV", "ISHAN", "PRABHSIMRAN", "NAMAN DHIR"]
TEST = ["GILL", "JAISWAL", "RAHUL", "PADIKKAL", "SAI SUDHARSAN", "PANT", "JUREL"]
VENN = dict(k="venn",
            left=("T20 SQUAD", [(n, ("s1", w)) for n, w in zip(T20, ["Shreyas", "Tilak", "Abhishek", "Vaibhav", "Ishan", "Prabhsimran", "Naman"])]),
            right=("TEST SQUAD", [(n, ("s2", w)) for n, w in zip(TEST, ["Gill", "Jaiswal", "Rahul", "Padikkal", "Sai", "Pant", "Jurel"])]),
            zero=("z1", "0"), both=[("SIRAJ", ("z2", "Siraj")), ("G. BRAR", ("z2", "Brar"))], tag=("BOWLERS", ("z2", "bowlers")))

SCENES = [
    ("h1", [dict(k="arch", cut="kohli_rohit", h=820, w=760, credit=BCCI)]),
    ("c1", [dict(k="wipe", mark="follow"), dict(k="logo")]),
    ("t1", [dict(k="pola", src="clip:trem_a", w=520, rot=-5, dx=-235, dy=-10, tag="T20 CAPTAIN", credit=JIO),
            dict(k="pola", at=("t1", "Test"), src="gill_raise", w=520, rot=5, dx=235, dy=30, tag="TEST CAPTAIN", credit=BCCI)]),
    ("s1", [VENN,
            dict(k="pola", src="t20_young", w=400, rot=-4, dy=-585, until=("s2", "Test"), tag="T20 SQUAD", credit=BCCI),
            dict(k="pola", at=("s2", "Test"), src="jaiswal_pant_test", w=540, rot=3, dy=-585, until=("z1", "Batters"), tag="TEST SQUAD", credit=BCCI),
            dict(k="pola", at=("z2", "Siraj"), src="siraj_t20", w=360, rot=-5, dx=-190, dy=-560, tag="T20", credit=BCCI),
            dict(k="pola", at=("z2", "Siraj"), src="siraj_test", w=480, rot=4, dx=170, dy=-560, tag="TEST", credit=BCCI)]),
    ("d1", [dict(k="pola", src="t20wc2007_champagne", w=560, rot=-6, dx=-150, dy=-170, tag="DHONI  2007\u201316", credit=BCCI),
            dict(k="pola", at=("d1", "Kohli"), src="kohli_fists_wc", w=560, rot=4, dx=140, dy=20, tag="KOHLI  2017\u201321", credit=BCCI),
            dict(k="pola", at=("d1", "Rohit"), src="rohit_trophy_2025", w=560, rot=-3, dx=-60, dy=210, tag="ROHIT  2021\u201324", credit=BCCI)]),
    ("d3", [dict(k="wave"), dict(k="pola", src="test_mace", w=440, rot=-5, dx=-170, dy=-150, credit=BCCI),
            dict(k="pola", at=("d3", "Tests"), src="kohli_test", w=480, rot=4, dx=160, dy=-40, credit=BCCI),
            dict(k="pola", at=("d3", "Rohit"), src="rohit_test", w=440, rot=-3, dx=-60, dy=80, credit=BCCI)]),
    ("e1", [dict(k="versus", items=[("T20", "attack"), ("TEST", "patience")])]),
    ("e2", [dict(k="rsq", cut="gill_cap", h=820, credit=BCCI)]),
    ("q1", [dict(k="circle", d=700), dict(k="cutc", cut="gill_series", h=860, credit=BCCI)]),
    ("q2", [dict(k="slant", cut="sh_31.5", h=900, credit=JIO)]),
    ("q3", [dict(k="pola", src="k16_raise", w=600, rot=-3, credit=BCCI)]),
]
