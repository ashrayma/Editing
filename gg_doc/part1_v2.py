# ================================================================= HOOK
cold(V("w11_walk"), 0.0, T(5.0), ["WAS GAUTAM", "GAMBHIR", "RIGHT?"])
seq(5.0, 8.3, [K("wc23_cele"), K("wc23_arms")])
seq(8.3, 14.1, [K("gb_lion")])
L("VIRAT KOHLI · ROHIT SHARMA", "THE SUPERSTARS", 5.3, 2.9)
L("GAUTAM GAMBHIR", "\"NO INDIVIDUAL IS BIGGER THAN THE TEAM\"", 9.6, 4.2)
seq(14.1, 17.7, [K("gb_extra")])
calendar([("MAY", "7", "ROHIT"), ("MAY", "12", "KOHLI")], "5 DAYS", T(17.7), round(T(24.9) - T(17.7), 2), bg=Pp("kohli_walk"),
         kicker="2025 · TWO TEST RETIREMENTS")
seq(24.9, 37.6, [(PR(191), {"bleed": True, "dim": 0.25}), K("gb_quote"), K("gb_card")])
datecard("DECEMBER 2026", "NZ vs INDIA · DRAWN 0-0", T(25.3), 4.6, sub="THE PRESS CONFERENCE AFTER THE SERIES")
L("GAMBHIR · DECEMBER 2026", "ON COMMENTATORS AND THEIR CREDIBILITY", 31.2, 5.0)
seq(37.6, 43.6, [V("ceat_broll_patil"), V("ceat_broll_hall")])
seq(43.6, 53.0, [Pp("bhogle"), Pp("gavaskar")])
head(["THE CEAT AWARDS"], T(38.0), 4.6, side="left", size=110, kicker="AND THEN…", kcolor=Y)
seq(53.0, 55.7, [(PR(205), {"bleed": True, "dim": 0.35})])
head(["WAS GAUTAM", "GAMBHIR RIGHT?"], T(53.2), round(T(55.5) - T(53.2), 2), side="center", size=150, accent=(1,))
board("THE DEBATE", "Three questions", [("01", "Is he ending India's superstar culture?", "?", "yellow"),
      ("02", "Is team-first what India really needs?", "?", "yellow"),
      ("03", "Or is he becoming the problem he wants to fix?", "?", "red")], T(55.6), round(T(71.95) - T(55.6), 2), bg=K("k_hcrowd"), per=4.0, cls="q")
seq(71.7, 83.27, [(K("gg23"), {"lb": True}), K("gg_23c"), (Pp("scg_2019"), {"dim": 0.3})])
vs("KOHLI", "GAMBHIR", T(72.0), 4.5, ltag="THE SUPERSTAR", rtag="THE COACH")
head(["SHOULD THE TEAM BE BIGGER", "THAN ITS SUPERSTARS?"], T(78.4), 4.7, side="center", size=104, accent=(1,))

# CTA 1: subscribe ask, then chapter 1
_t, _d = INSAT("cta1+ch1")
_cs, _cd = piece("cta1+ch1", "cta")[0]
bgm([V("w07_crowd"), V("w07_flags"), K("k_claps")], _t, round(_cs + _cd - _t + 0.3, 2), dim=0.55, blur=6)
subscribe_card(round(_cs + 0.3, 2), round(_cd - 0.4, 2))
chap_at(1, "THE MAN WHO NEVER BELIEVED IN HERO WORSHIP")

# ================================================================= CH 1 · THE PLAYER
seq(83.27, 90.8, [Pp("gg_suit"), Pp("gambhir_still")])
yearcard("2007", T(90.6), round(T(95.6) - T(90.6), 2), sub="T20 WORLD CUP FINAL · INDIA vs PAKISTAN", kicker="JOHANNESBURG")
seq(95.6, 103.5, [V("w07_drive"), V("w07_yuvi"), (V("w07_six"), {"lb": True})])
num("75", T(99.6), 3.8, side="right", size=260, label="GAMBHIR · 54 BALLS · TOP SCORE IN THE FINAL")
seq(103.5, 107.0, [V("w11_wide")])
board("WANKHEDE · 2 APRIL 2011", "Chasing 275", [
    ("SEHWAG", "lbw, second ball of the chase", "0", "red"),
    ("TENDULKAR", "caught behind off Malinga", "18", "red"),
    ("INDIA", "two down, early", "31/2", "grey")], T(107.0), round(T(113.0) - T(107.0), 2))
yearcard("2011", T(103.6), round(T(106.95) - T(103.6), 2), sub="WORLD CUP FINAL · WANKHEDE", kicker="MUMBAI")
seq(113.0, 117.5, [V("w11_close")])
num("97", T(113.4), 3.6, side="right", size=260, label="GAMBHIR · 122 BALLS")
seq(117.5, 125.2, [Pp("dhoni")])
L("MS DHONI · 91*", "THE SIX THAT WON THE WORLD CUP", 117.8, round(T(125.6) - T(117.8) - 0.4, 2))
seq(125.2, 143.0, [Pp("wc2011_trophy"), (V("w11_dhoni"), {"lb": True}), V("w11_walk2"), V("w11_dress")])
L("PLAYER OF THE MATCH", "MS DHONI", 125.6, 3.6)
datecard("2 APRIL 2020", "NINE YEARS LATER", T(138.4), 4.6, sub="THE ANNIVERSARY OF THE FINAL")
seq(143.0, 165.5, [(V("w11_ovation"), {"dim": 0.55, "ms": 1.4}), (Pp("gambhir_still2"), {"dim": 0.4}), (V("w11_back5"), {"dim": 0.55}), V("w11_bat"), V("w11_stance"), V("w11_sanga")])
quote("#WorldCup2011 was won by entire India, entire Indian team & all support staff. High time you hit your obsession for a 'six'.",
      "GAUTAM GAMBHIR · ON TWITTER (NOW X) · 2 APRIL 2020", T(143.2), round(T(155.25) - T(143.2), 2), size=56)
head(["NOT A TWEET.", "A STATEMENT."], T(155.4), round(T(165.35) - T(155.4), 2), side="left", size=120, accent=(1,))
board("2 APRIL 2011 · WANKHEDE", "The team behind the six", [
    ("GAMBHIR", "steadied the chase from 31/2", "97 (122)", "yellow"),
    ("KOHLI", "83-run stand with Gambhir", "35 (49)", "grey"),
    ("DHONI", "promoted himself · finished it", "91* (79)", "yellow"),
    ("ZAHEER · YUVRAJ", "two wickets each with the ball", "2/60 · 2/49", "grey")], T(165.5), round(T(174.9) - T(165.5), 2))
seq(174.9, 178.1, [K("gb_coach")])
seq(178.1, 194.7, [Pp("gg_icc2009"), (Pp("champions23"), {"dim": 0.5}), K("gg_fine")])
L("ICC TEST PLAYER OF THE YEAR", "2009", 178.2, 4.2)
num("2", T(182.4), 3.0, side="center", size=260, label="IPL TITLES AS KKR CAPTAIN · 2012 · 2014")
chips(["vs SHAHID AFRIDI", "vs SHANE WATSON", "vs KAMRAN AKMAL", ("vs VIRAT KOHLI", "yellow")], T(186.0), 8.6, side="left", y=760, gap=1.6)
seq(194.7, 197.4, [(K("gg13"), {"lb": True})])
seq(197.4, 203.6, [Pp("gg_watson_elbow"), Pp("gg_watson_bowden")])
seq(203.6, 215.6, [(Ai("cracked_pitch"), {"dim": 0.4}), (PR(233), {"bleed": True, "dim": 0.4})])
seq(215.6, 230.4, [Pp("sree_media"), (PR(247), {"bleed": True, "dim": 0.4, "ms": 0.6})])
datecard("DELHI · 2008", "BANNED FOR ONE TEST", T(197.4), round(T(203.45) - T(197.4), 2), sub="AFTER ELBOWING SHANE WATSON")
glass("2015 · RANJI TROPHY", ["Delhi vs Bengal", "Gambhir vs Manoj Tiwary", "Both players fined"], T(203.6), 10.0, side="right", badge="!")
glass("2023 · LEGENDS LEAGUE", ["Heated exchange with Sreesanth", "Sreesanth alleged he was called a 'fixer'", "Gambhir never confirmed it"],
      T(215.6), 10.2, side="left", badge="!")
tagpill("CLAIM", T(219.8), 6.0)
seq(230.4, 246.18, [K("gambhir_bite"), (Pp("s_book"), {"dim": 0.35}), (PR(219), {"bleed": True, "dim": 0.4})])
head(["NOT AFRAID TO SPEAK.", "NEVER WITH THE CROWD."], T(230.6), 6.8, side="left", size=96, accent=(1,), kicker="A PATTERN", kcolor=Y)
head(["NO INDIVIDUAL BIGGER", "THAN INDIAN CRICKET"], T(242.9), 3.2, side="center", size=118, accent=(1,))
chap_at(2, "THE SUPERSTAR CULTURE QUESTION")

# ================================================================= CH 2 · SUPERSTAR CULTURE
seq(246.18, 276.5, [(Ai("press_room"), {"dim": 0.35}), PR(48), (Ai("locker"), {"dim": 0.5}), Pp("kohli_kiss"), (K("k_dressing_nb"), {"push": (1.30, 1.24), "focus": "55% 60%"})])
L("INDIAN EXPRESS · IDEA EXCHANGE", "SEPTEMBER 2022", 251.0, 3.4)
quote("Don't create monsters in the dressing room. Indian cricket should be the only monster.",
      "GAUTAM GAMBHIR · 2022 · PARAPHRASED", T(258.8), round(T(264.9) - T(258.8), 2), size=62)
seq(276.5, 294.4, [Pp("wc_arms"), K("wc23_arms2"), K("wc23_bow")])
L("VIRAT KOHLI · 122* (61)", "ASIA CUP 2022 · HIS FIRST T20I HUNDRED", 277.0, 5.0)
board("ASIA CUP 2022 · INDIA vs AFGHANISTAN", "Same match. Two stories.", [
    ("KOHLI", "first T20I hundred · 71st international hundred", "122* (61)", "yellow"),
    ("BHUVNESHWAR", "five wickets in his four overs", "5/4", "yellow"),
    ("RESULT", "India won", "BY 101 RUNS", "grey")], T(294.4), round(T(305.4) - T(294.4), 2), bg=Ai("spotlight_trophy"))
seq(305.4, 314.6, [Pp("helmet_raise"), K("u95_wide")])
head(["DO WE IGNORE THE REST", "OF THE TEAM?"], T(305.6), 3.4, side="center", size=100, accent=(1,))
seq(314.6, 338.7, [Pp("s_trio"), Pp("dhoni_test"), K("wc23_walk"), K("wc23_wave")])
seq(338.7, 341.3, [K("wc23_crowd")])
seq(341.3, 344.9, [K("wc19_ro")])
chips(["BOWLERS", "FIELDERS", ("THE OTHER BATTERS", "yellow")], T(318.6), 4.4, side="left", y=780, gap=0.8)
head(["THE OTHER ANGLE"], T(323.2), 3.4, side="left", size=110, kicker="BUT", kcolor=Y)
chips(["PERFORMANCES", "RECORDS", "CONSISTENCY", ("FAN FOLLOWING", "yellow")], T(326.8), 5.8, side="left", y=780, gap=0.9)
seq(344.9, 387.32, [(Ai("boardroom"), {"dim": 0.4}), (K("pace_a"), {"push": BUG}), (Ai("clipboard"), {"dim": 0.4}), (PR(76), {"bleed": True, "dim": 0.3}),
                    (PR(258), {"bleed": True, "dim": 0.35}), PR(90)])
head(["IS SUPERSTAR CULTURE", "COMPLETELY WRONG?"], T(353.4), 4.2, side="center", size=104, accent=(1,), sub="NOT NECESSARILY")
vs("POPULARITY", "PERFORMANCE", T(357.8), round(T(366.6) - T(357.8), 2), ltag="WHEN THIS DECIDES…", rtag="…INSTEAD OF THIS")
head(["CAN HE FOLLOW IT", "HIMSELF?"], T(382.6), 4.2, side="left", size=120, accent=(1,))
chap_at(3, "THE CONTRADICTION IN GAMBHIR'S OWN CAREER")

# ================================================================= CH 3 · ROTATION 2012
seq(387.32, 419.2, [(Ai("chess_king"), {"dim": 0.35}), K("u95_cap"), PR(104), (Ai("empty_test"), {"dim": 0.4})])
yearcard("2012", T(388.6), 5.4, sub="CB SERIES · AUSTRALIA · THE ROTATION POLICY", kicker="ODIs")
board("2012 · CB SERIES", "Two of three openers per game", [
    ("SACHIN TENDULKAR", "rested in turn", "ROTATED", "grey"),
    ("VIRENDER SEHWAG", "rested in turn", "ROTATED", "grey"),
    ("GAUTAM GAMBHIR", "92 at Adelaide · backed the policy", "92", "yellow")], T(395.0), 9.2, bg=Ai("two_chairs"))
glass("HIS ARGUMENT IN 2012", ["Busy international schedule", "Players have to be rotated", "Depth + chances for others"], T(408.6), 9.0, side="right", badge="✓")
seq(419.2, 461.99, [(Pp("s_pataudi"), {"dim": 0.5}), (K("k_shot_f"), {"push": (1.42, 1.38)}), Pp("kumble_presser"), PR(118), Pp("gg_gill_nets"), Pp("kohli_mic_aus"), PR(132)])
chips([("ROTATION ≠ DISRESPECT", "yellow"), "DROPPING ≠ TEAM-FIRST"], T(422.0), 9.6, side="left", y=760, gap=4.2)
vs("AS A PLAYER", "AS A COACH", T(436.6), 5.2, ltag="DEMAND ACCOUNTABILITY", rtag="DELIVER IT")
chap_at(4, "THE COACH WHO WANTED TO CHANGE INDIAN CRICKET")

# ================================================================= CH 4 · APPOINTMENT
seq(461.99, 469.2, [Pp("gg_gill_test")])
datecard("JULY 2024", "HEAD COACH, INDIA", T(462.2), 5.4, sub="AFTER RAHUL DRAVID")
board("THE DRAVID ERA", "A hard act to follow", [
    ("2023", "ODI World Cup", "FINAL", "grey"),
    ("2023", "World Test Championship", "FINAL", "grey"),
    ("2024", "T20 World Cup", "CHAMPIONS", "yellow")], T(469.2), round(T(478.1) - T(469.2), 2))
seq(478.1, 537.33, [(PR(569), {"bleed": True, "dim": 0.3}), PR(146), (Ai("empty_stands"), {"dim": 0.4}), Pp("virat18"), Pp("roar_2018"), K("edg_raise"),
                    K("edg_roar"), (Ai("phone"), {"dim": 0.35}), Pp("wtc_roar"), K("bgt_team"), PR(160)])
glass("COACHING CV", ["Mentor, LSG · 2022-23", "Mentor, KKR · IPL champions 2024"], T(480.2), 9.0, side="right", badge="★")
chips(["SENIORS", "YOUNGSTERS", "SELECTORS", "BCCI", ("FANS", "yellow")], T(496.8), 6.0, side="left", y=790, gap=0.6)
chips(["ROHIT", "KOHLI", "JADEJA", "ASHWIN", ("THE NEXT GEN", "yellow")], T(515.2), 6.2, side="left", y=790, gap=0.7)
head(["TAKE THE TEAM FORWARD.", "NOT ONE MAN."], T(527.0), 5.6, side="left", size=100, accent=(1,))
chap_at(5, "THE 0-3 SHOCK")

# ================================================================= CH 5 · NZ 0-3
seq(537.33, 545.1, [K("nz24_bowler"), (K("nz24_cele"), {"lb": True})])
datecard("OCTOBER 2024", "NEW ZEALAND IN INDIA", T(537.6), 5.0, sub="BENGALURU · PUNE · MUMBAI")
board("NEW ZEALAND IN INDIA · 2024", "0-3", [
    ("1ST TEST · BENGALURU", "India bowled out for 46 in the first innings", "LOST · 8 WKTS", "red"),
    ("2ND TEST · PUNE", "series gone inside two Tests", "LOST · 113 RUNS", "red"),
    ("3RD TEST · MUMBAI", "chasing 147, all out for 121", "LOST · 25 RUNS", "red")], T(545.1), round(T(556.2) - T(545.1), 2),
    bg=Pp("nz24_out"), foot="India's <b>first home Test series defeat since 2012</b>")
seq(556.2, 622.73, [PR(174), (Pp("s_nz2020"), {"dim": 0.45, "bleed": True}), (K("nz20_bat"), {"push": BUG}), PR(188),
                    (Pp("s_rain"), {"dim": 0.4}), (K("nz20_bat2"), {"push": BUG}), PR(202), Pp("s_mcg_point"), (Pp("bgt_trophy"), {"dim": 0.3}), PR(216)])
chips(["PITCHES?", "TEAM COMBINATION?", "SENIORS' FORM?", ("COACHING APPROACH?", "yellow")], T(556.2), 8.0, side="left", y=780, gap=0.9)
glass("THE REVIEW MEETING", ["Rohit Sharma · Gautam Gambhir · Ajit Agarkar", "Selection, preparation, performance"], T(565.0), 20.0, side="right", badge="i")
tagpill("REPORTEDLY", T(565.0), 20.0)
head(["THE HEAD COACH", "OWNS THE RESULT"], T(607.6), 6.0, side="left", size=110, accent=(1,))
chap_at(6, "AUSTRALIA: WHEN THE OLD GUARD STARTED CRACKING")

# ================================================================= CH 6 · BGT 2024-25
board("BORDER-GAVASKAR TROPHY · 2024-25", "1-3", [
    ("PERTH", "Bumrah leads, Kohli 100*", "WON · 295 RUNS", "yellow"),
    ("ADELAIDE", "pink-ball Test", "LOST · 10 WKTS", "red"),
    ("BRISBANE", "rain", "DRAWN", "grey"),
    ("MELBOURNE", "Boxing Day Test", "LOST · 184 RUNS", "red"),
    ("SYDNEY", "Australia regain the trophy", "LOST · 6 WKTS", "red")], T(622.73), round(T(638.1) - T(622.73), 2), per=1.5, cls="five")
seq(638.1, 653.9, [K("perth_sky"), (K("perth_arms"), {"lb": True}), K("edge_ade"), K("edge_mel"), K("edge_syd")])
L("VIRAT KOHLI · 100*", "PERTH · FIRST TEST", 638.4, 4.0)
num("190", T(645.0), 5.4, side="right", size=240, label="KOHLI'S RUNS IN THE SERIES · AVERAGE 23.75")
seq(653.9, 700.06, [K("edge_walk"), Pp("perth2024"), Pp("s_shush"), K("edge_close"), (Pp("kohli_mic19"), {"dim": 0.3}), PR(230), K("perth_back"), PR(244)])
glass("THE SENIOR CORE", ["Rohit sits out the Sydney Test", "Ashwin retires mid-series", "Kohli's future in question"], T(653.8), 9.6, side="right", badge="!")
tagpill("MEDIA REPORTS", T(676.4), 12.0)
head(["WHAT NEXT FOR", "VIRAT KOHLI?"], T(691.4), 8.0, side="center", size=150, accent=(1,))

