"""Shot list: one picture per beat, nothing repeated. (line id or time, kind, source, options)

kind "ph": photo card (assets/hi/<src>.png), "cl": clip card (clips/<id>.mp4), "vf": vertical clip full screen.
Times are filled from out/timeline.json by reel.py: each shot runs from `at` to the next shot's `at`.
`at` is a line id, or (line id, fraction of that line) to cut inside a long line.
"""
# (at, kind, src, opts)
SHOTS = [
    ("h1", "cl", "k264_fifty", {}),
    ("h2", "ph", "rohit_wc19_ton_flags", {}),
    (("h2", .5), "ph", "rohit_mi_bat_raise", {}),
    ("h3", "cl", "young_drive", {}),
    ("p1", "ph", "rohit_sydney_bench", {"bw": 1}),
    ("p2", "ph", "gill_odi_captain_rohit_inset", {"bw": 1}),
    ("p3", "cl", "ahm_close", {"bw": 1}),
    ("p4", "cl", "wc23_out", {"bw": 1}),
    ("p5", "cl", "ahmedabad", {"bw": 1}),
    (("p5", .5), "ph", "rohit_sydney_balcony", {"bw": 1}),
    ("p6", "ph", "rohit_mi_45_back", {"bw": 1}),
    (("p6", .5), "ph", "rohit_92_grid", {"bw": 1, "tocolor": 1}),
    ("r1", "ph", "rohit_captain_point", {"leak": 1}),
    ("r2", "cl", "k264_ton", {}),
    ("r3", "cl", "k264_pull", {}),
    ("r4", "ph", "rohit_wc19_six_pak", {}),
    (("r4", .5), "ph", "rohit_wc19_ton_raise", {}),
    ("r5", "ph", "rohit_wc19_shot", {"big": "179", "sub": "BREATHTAKING"}),
    ("r6", "ph", "rohit_trophy_2025", {}),
    ("c1", "ph", "rohit_asiacup22_trophy", {}),
    (("c1", .5), "ph", "asiacup18_trophy_b", {}),
    ("m1", "cl", "lost_capt", {}),
    ("m2", "ph", "kohli_rohit_asiacup22", {}),
    (("m2", .5), "ph", "asiacup23_trophy", {}),
    ("m3", "ph", "rohit_wc19_ton_sa", {"big": "2027", "sub": "WORLD CUP"}),
    ("m4", "ph", "dhoni_rohit_hug", {}),
    ("d1", "cl", "mi_trophy", {}),
    ("d2", "cl", "mi_team", {}),
    ("d3", "cl", "young_ton", {}),
    ("e1", "ph", "dhoni_rohit_caps", {}),
    (("e1", .5), "ph", "rohit_crown", {"leak": 1}),
    ("e2", "ph", "asiacup18_trophy", {}),
    (("e2", .5), "ph", "rohit_ct25_potm", {}),
    ("e3", "cl", "barb_walk", {}),
    ("e4", "cl", "wc23_fast", {"big": "LET THE MAN BAT."}),
    ("e5", "cl", "barb_smile", {}),
]

# clip id: (source in ../rohit_doc/clipsn, start s, crop w:h:x:y or None, credit)
CLIPS = {
    "k264_fifty": ("knock_264", 19.6, "720:360:0:0", "VIDEO: STAR SPORTS"),
    "k264_ton": ("knock_264", 29.6, "720:360:0:0", "VIDEO: STAR SPORTS"),
    "k264_pull": ("knock_264", 32.2, "720:360:0:0", "VIDEO: STAR SPORTS"),
    "young_drive": ("young_rohit_edit", 2.1, "1100:620:60:60", "VIDEO: FOX SPORTS"),
    "young_ton": ("young_rohit_edit", 27.9, "1100:620:60:60", "VIDEO: FOX SPORTS"),
    "ahm_close": ("ahmedabad_dejected", 23.5, None, "VIDEO: ICC"),
    "wc23_out": ("wc23_final_out", 25.5, "720:620:0:0", "VIDEO: ICC"),
    "wc23_fast": ("wc23_final_out", 11.5, "720:620:0:0", "VIDEO: ICC"),
    "ahmedabad": ("ahmedabad_dejected", 11.0, None, "VIDEO: ICC"),
    "lost_capt": ("lost_captaincy", 12.6, None, "VIDEO: JIOHOTSTAR / STAR SPORTS"),
    "mi_trophy": ("mi_throne_king", 7.5, None, "VIDEO: IPL"),
    "mi_team": ("mi_5_trophies", 3.6, None, "VIDEO: IPL"),
    "barb_walk": ("barbados_interview", 35.4, "1080:1080:0:120", "VIDEO: JIOHOTSTAR"),
    "barb_smile": ("barbados_interview", 29.6, "1080:1080:0:120", "VIDEO: JIOHOTSTAR"),
}

PHOTO_CREDIT = "PHOTO: BCCI"
CREDITS = {"rohit_crown": "PHOTO: MUMBAI INDIANS", "rohit_mi_bat_raise": "PHOTO: BCCI / IPL", "rohit_mi_45_back": "PHOTO: BCCI / IPL",
           "dhoni_rohit_hug": "PHOTO: BCCI"}
