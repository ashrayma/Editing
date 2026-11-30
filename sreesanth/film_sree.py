# ============================================================================ the film
# "2 World Cups… Then Banned for Life: The Untold Story of Sreesanth". Every beat of the creator's script, in order.
# b(beat, t) = t seconds into a beat; until(beat, t) = from there to the next beat's start.
# Each photo / clip / AI still / screenshot is used once (use() enforces it). AI stills are tagged on screen.
# Hook (first ~40 s) teases the courts without saying how any of it ended.

P, C, A, BR, CO = "assets/photos/", "footage/clips/", "assets/ai/", "assets/broll/", "assets/cutouts/"
R2 = "#ff5a5f"

# Career curve for this story: (year, label, height 0..1); revealed a little further at each chapter.
CURVE = [("2006", "NEL · THE SIX", 0.62), ("2007", "WINNING CATCH", 0.86), ("2011", "WORLD CUP", 0.97),
         ("MAY 2013", "ARRESTED", 0.20), ("SEP 2013", "LIFE BAN", 0.04), ("2015", "DISCHARGED", 0.34),
         ("AUG 2017", "BAN QUASHED", 0.56), ("OCT 2017", "BAN BACK", 0.08), ("2019", "SC: SET ASIDE", 0.52),
         ("AUG 2019", "7 YEARS", 0.42), ("2021", "COMEBACK", 0.64)]


def C_(beat, text, off=0.0, end=None):
    s = b(beat, off)
    e = b(end[0], end[1]) if end else BEAT[beat][1]
    cap(text, s, round(max(0.6, e - s), 2))


def to(beat):
    """From a beat's start to the next beat's start."""
    return until(beat)


def thru(b0, b1):
    """From b0's start to b1's next-beat start."""
    return round(until(b1) + BEAT[b1][0] - BEAT[b0][0], 2)


def gap_after(beat):
    """Start of the silence after a beat (chapter stings live there)."""
    return round(BEAT[beat][1] + 0.05, 2)


# ---------------------------------------------------------------- HOOK
full(C + "t20_lap.mp4", 0.0, 5.0, dim=0.35)
full(C + "t20_flags.mp4", 5.0, round(to("h_wc") - 5.0, 2), dim=0.4)
head(["2 WORLD CUPS"], b("h_wc", 0.2), 3.6, "left", 170, accent=(0,))
chips([("2007 · THE WINNING CATCH", "yellow"), ("2011 · WORLD CUP-WINNING TEAM", "")], b("h_wc", 4.2), until("h_wc", 4.2), "left", gap=2.4, y=380)
C_("h_wc", "*2 World Cups*: the 2007 winning catch, the 2011 winning team")
full(P + "sree_police.jpg", b("h_custody"), to("h_custody"), dim=0.35, focus="60% 30%")
head(["6 YEARS LATER:", "POLICE CUSTODY"], b("h_custody", 0.2), until("h_custody", 0.2), "left", 120, accent={1: R2})
C_("h_custody", "6 years later: the same cricketer, in *police custody*")
full(A + "ai_red_stamp.jpg", b("h_ban"), to("h_ban"), dim=0.4, ai=True)
stamp("BANNED", b("h_ban", 0.3), until("h_ban", 0.3), 960, 520, rot=-7, size=120)
C_("h_ban", "The *BCCI* banned him")
full(A + "ai_scales.jpg", b("h_court"), to("h_court"), dim=0.45, ai=True)
chips(["CRIMINAL COURT", "HIGH COURT", ("SUPREME COURT", "yellow")], b("h_court", 0.2), until("h_court", 0.2), "left", gap=1.0, y=360)
C_("h_court", "A fight that went all the way to the *Supreme Court*")
full(A + "ai_empty_dressing.jpg", b("h_never"), to("h_never"), dim=0.4, ai=True)
head(["NEVER PLAYED", "FOR INDIA AGAIN"], b("h_never", 0.1), until("h_never", 0.1), "left", 120, accent={1: R2})
C_("h_never", "He *never* got his international career back")
space(b("h_what"), round(to("h_what") + thru("h_sc", "h_why"), 2))
head(["2 WORLD CUPS…", "THEN BANNED", "FROM CRICKET?"], b("h_what", 0.1), until("h_what", 0.1), "center", 120, accent={2: R2})
C_("h_what", "How does a *2-time World Cup winner* get banned from cricket?")
head(["THE BAN WAS", "SET ASIDE…"], b("h_sc", 0.1), until("h_sc", 0.1), "center", 130, accent=(1,))
C_("h_sc", "And when the *Supreme Court* set aside his life ban…")
head(["SO WHY NO", "INDIA RETURN?"], b("h_why", 0.1), until("h_why", 0.1), "center", 140, accent=(1,))
C_("h_why", "…why could he *never* play for India again?")
yearcard("SREESANTH", b("h_title"), to("h_title"), sub="2 World Cups… then banned for life", kicker="UNTOLD STORIES")
C_("h_title", "This is the untold story of *S Sreesanth*")

# ---------------------------------------------------------------- 01 THE HERO
full(C + "t20_crowd.mp4", b("c1_date"), to("c1_date"), dim=0.35)
datecard("24 SEP 2007", "JOHANNESBURG", b("c1_date", 0.3), until("c1_date", 0.3), sub="T20 World Cup final · India vs Pakistan")
C_("c1_date", "24 Sep 2007 · Johannesburg · *T20 World Cup final*")
space(b("c1_lastover"), round(b("c1_lastover", 3.2) - b("c1_lastover"), 2))
glow("6", b("c1_lastover", 0.3), 2.9, "center", 340, label="RUNS TO WIN · PAKISTAN · LAST OVER")
full(C + "t20_scoop.mp4", b("c1_lastover", 3.2), round(until("c1_lastover", 3.2) + 0.5, 2))
C_("c1_lastover", "Last over. Pakistan need *6*. Misbah goes for the *scoop*…")
CATCH0 = round(b("c1_takes", 0.7) - 3.1, 2)      # the ball lands in his hands ~3.1 s into the slowed clip
space(round(b("c1_lastover") + to("c1_lastover") + 0.5, 2), round(CATCH0 - (b("c1_lastover") + to("c1_lastover") + 0.5), 2))
head(["SHORT FINE LEG…"], b("c1_fielder", 0.1), round(CATCH0 - b("c1_fielder", 0.1), 2), "center", 140, accent=(0,))
full(C + "t20_catch.mp4", CATCH0, 7.0)
C_("c1_ball", "…the ball goes up in the air…")
C_("c1_fielder", "…and an Indian fielder gets under it. *Sreesanth!*")
C_("c1_takes", "AND HE TAKES THE *CATCH*!")
head(["INDIA ARE", "WORLD CHAMPIONS!"], b("c1_champs", 0.1), round(CATCH0 + 7.0 - b("c1_champs", 0.1), 2), "left", 130, accent=(1,), z=40)
C_("c1_champs", "*INDIA ARE WORLD CHAMPIONS!*")
full(C + "t20_hug.mp4", round(CATCH0 + 7.0, 2), round(b("c1_history") + to("c1_history") - CATCH0 - 7.0, 2), dim=0.35)
head(["THE CATCH THAT", "MADE HISTORY"], b("c1_history", 0.2), until("c1_history", 0.2), "left", 120, accent=(1,))
C_("c1_history", "One catch made him part of Indian cricket *history* forever")
full(C + "t20_run.mp4", b("c1_personality"), to("c1_personality"), dim=0.4)
head(["AS EXPLOSIVE", "AS HIS BOWLING"], b("c1_personality", 0.1), until("c1_personality", 0.1), "left", 120, accent=(0,))
C_("c1_personality", "His personality was as *explosive* as his bowling")
full(C + "t20_misbah.mp4", b("c1_hero"), 3.5, dim=0.6)
full(C + "t20_dhoni.mp4", b("c1_hero", 3.5), round(to("c1_hero") - 3.5, 2), dim=0.6)
vs("HERO", "CONTROVERSY", b("c1_hero"), until("c1_hero"), lcol=Y, rcol=R2, t2=b("c1_hero", 2.8))
C_("c1_hero", "Sometimes a *hero*. Sometimes the centre of *controversy*.")
head(["ONE INCIDENT", "MADE HIM FAMOUS", "WORLDWIDE"], b("c1_famous", 3.2), until("c1_famous", 3.2), "center", 110, accent=(2,))
head(["NOT HIS FIRST", "CONTROVERSY"], b("c1_famous", 0.1), 3.0, "center", 130, accent={1: R2})
C_("c1_famous", "Controversy wasn't new. *One incident* had made him famous worldwide.")

# ---------------------------------------------------------------- 02 THE FIRE INSIDE HIM
chapter("02", "THE FIRE INSIDE HIM", gap_after("c1_famous"), round(BEAT["c2_2006"][0] - gap_after("c1_famous"), 2))
full(C + "nel_stare.mp4", b("c2_2006"), to("c2_2006"), dim=0.3)
datecard("DEC 2006", "JOHANNESBURG", b("c2_2006", 0.2), until("c2_2006", 0.2), sub="Test match · vs South Africa")
C_("c2_2006", "2006 · Johannesburg · a *Test* against South Africa")
full(C + "nel_sledge.mp4", b("c2_nel"), to("c2_nel"), dim=0.25)
chips([("ANDRE NEL SLEDGES HIM", ""), ("SREESANTH DOESN'T BACK DOWN", "yellow")], b("c2_nel", 0.2), until("c2_nel", 0.2), "left", gap=1.8, y=740)
C_("c2_nel", "*Andre Nel* sledges him. Sreesanth doesn't back down.")
SIX0 = round(b("c2_six", 0.7) - 1.6, 2)          # bat meets ball ~1.6 s into the clip
full(C + "nel_six.mp4", SIX0, round(b("c2_dance") - SIX0, 2))
stamp("SIX!", b("c2_six", 0.8), round(b("c2_dance") - b("c2_six", 0.8), 2), 1380, 300, rot=-8, size=130, color=Y)
C_("c2_six", "Next ball: *SIX!*")
full(C + "nel_dance.mp4", b("c2_dance"), to("c2_dance"))
chips([("THE BAT DANCE", "yellow")], b("c2_dance", 0.6), until("c2_dance", 0.6), "left", y=860)
C_("c2_dance", "And the *bat dance* fans still remember")
full(C + "slap_angle.mp4", b("c2_2008"), to("c2_2008"), dim=0.3)
datecard("APRIL 2008", "IPL · MOHALI", b("c2_2008", 0.3), until("c2_2008", 0.3), sub="Kings XI Punjab vs Mumbai Indians")
C_("c2_2008", "2008 IPL: *slapgate* with Harbhajan Singh")
full(C + "slap_moment.mp4", b("c2_after"), round(b("c2_slap", 1.4) - b("c2_after"), 2))
full(C + "slap_cry.mp4", b("c2_slap", 1.4), until("c2_slap", 1.4))
C_("c2_after", "After the match, Harbhajan…")
C_("c2_slap", "…*slaps* Sreesanth — and he's seen in *tears* on camera")
full(C + "slap_melee.mp4", b("c2_emotion"), to("c2_emotion"), dim=0.65)
vs("AGGRESSION", "EMOTION", b("c2_emotion"), until("c2_emotion"), lcol=R2, rcol=Y, t2=b("c2_emotion", 0.9))
C_("c2_emotion", "Aggression on one side, *emotion* on the other. Never far from headlines.")
head(["THE CAREER KEPT", "MOVING FORWARD"], b("c2_forward", 0.1), until("c2_forward", 0.1), "center", 120, accent=(1,))
C_("c2_forward", "But despite it all, his career was still *moving forward*")
head(["2011:", "ANOTHER HISTORIC", "MOMENT"], b("c2_tease", 0.1), 3.6, "center", 120, accent=(0,))
head(["NOBODY KNEW…"], b("c2_tease", 3.9), 2.4, "center", 150)
space(b("c2_tease", 6.3), until("c2_tease", 6.3), tone="red")
head(["2 YEARS LATER:", "A SCANDAL"], b("c2_tease", 6.4), until("c2_tease", 6.4) - 0.2, "center", 140, accent={1: "#ff8a8d"})
C_("c2_tease", "2011 had another historic moment… and 2 years later, a *scandal*")

# ---------------------------------------------------------------- 03 TWO WORLD CUPS, ONE DREAM
roadmap(2, gap_after("c2_tease"), round(BEAT["c3_date"][0] - gap_after("c2_tease"), 2), title="03 · TWO WORLD CUPS")
datecard("2 APR 2011", "MUMBAI", b("c3_date", 0.2), until("c3_date", 0.2), sub="ODI World Cup final · India vs Sri Lanka")
C_("c3_date", "2 April 2011 · Mumbai · the *World Cup final*")
card(P + "wc2011_group_small.jpg", b("c3_xi"), to("c3_xi"), "right", maxw=820, maxh=620, label="WANKHEDE", sub="2 April 2011")
head(["IN THE", "PLAYING XI:", "SREESANTH"], b("c3_xi", 0.1), until("c3_xi", 0.1), "left", 110, accent=(2,))
C_("c3_xi", "In India's playing XI: *Sreesanth*")
glow("28", b("c3_28"), to("c3_28"), "center", 340, label="YEARS · INDIA ARE WORLD CHAMPIONS AGAIN")
C_("c3_28", "India win the World Cup after *28 years*")
cutword(CO + "wc2011_trophy.png", "2 CUPS", b("c3_two"), thru("c3_two", "c3_think"), "right", tone="gold", sub="2007 · 2011")
C_("c3_two", "Now part of *two* World Cup-winning teams")
C_("c3_think", "2007: the winning *catch*. 2011: the World Cup-winning *team*.")
depthlist(["TALENT", "EXPERIENCE", "YEARS OF CRICKET LEFT"], b("c3_talent"), to("c3_talent"),
          [b("c3_talent", 0.6), b("c3_talent", 1.4), b("c3_talent", 2.6)])
C_("c3_talent", "Talent. Experience. And *years* of cricket left.")
head(["THE BEST", "WAS STILL TO COME"], b("c3_felt", 0.1), until("c3_felt", 0.1), "center", 130, accent=(1,))
C_("c3_felt", "His *best phase* still seemed to lie ahead")
head(["NOBODY KNEW", "WHAT WAS COMING"], b("c3_nobody"), to("c3_nobody"), "center", 130, accent={1: R2})
C_("c3_nobody", "But nobody knew what was *coming next*")
full(A + "ai_tv_studio.jpg", b("c3_because"), to("c3_because"), dim=0.35, ai=True)
chips([("2 YEARS LATER", ""), ("IPL SEASON", ""), ("BREAKING NEWS", "red")], b("c3_because", 0.2), until("c3_because", 0.2), "left", gap=1.6, y=380)
C_("c3_because", "Two years later: *breaking news* — with his name in it")

# ---------------------------------------------------------------- 04 THE NIGHT EVERYTHING CHANGED
roadmap(3, gap_after("c3_because"), round(BEAT["c4_ipl"][0] - gap_after("c3_because"), 2), title="04 · THE NIGHT EVERYTHING CHANGED")
full(A + "ai_ipl_night.jpg", b("c4_ipl"), to("c4_ipl"), dim=0.35, ai=True)
datecard("16 MAY 2013", "MUMBAI", b("c4_ipl", 0.3), until("c4_ipl", 0.3), sub="the middle of IPL 2013")
C_("c4_ipl", "16 May 2013 · the *IPL* was on · then, breaking news")
card(BR + "timesnow_breaking.jpg", b("c4_police"), to("c4_police"), "right", maxw=900, maxh=680, label="BREAKING", sub="May 2013")
head(["DELHI POLICE", "SPOT-FIXING", "PROBE"], b("c4_police", 0.1), until("c4_police", 0.1), "left", 110, accent={1: R2})
C_("c4_police", "Delhi Police arrest *three* Rajasthan Royals players in a spot-fixing probe")
card(BR + "pti_arrests.jpg", b("c4_names"), to("c4_names"), "center", maxw=1100, maxh=760)
C_("c4_names", "Ajit Chandila… Ankeet Chavan… and *S Sreesanth*")
full(A + "ai_handcuffs.jpg", b("c4_imagine"), to("c4_imagine"), dim=0.6, ai=True)
vs("WORLD CUP<br>HERO", "POLICE<br>CUSTODY", b("c4_imagine", 0.2), until("c4_imagine", 0.2), ltag="YESTERDAY", rtag="TODAY",
   lcol=Y, rcol=R2, t2=b("c4_imagine", 5.2))
C_("c4_imagine", "Yesterday, a World Cup final hero. Today, on the news in *police custody*.")
head(["IT GOT", "WORSE"], b("c4_worse"), to("c4_worse"), "center", 160, accent={1: R2})
C_("c4_worse", "And things were about to get *even worse*")
phoneimg(BR + "cricinfo_lifeban_clean.jpg", b("c4_ban"), to("c4_ban"), "right")
head(["BANNED", "FOR LIFE"], b("c4_ban", 0.2), until("c4_ban", 0.2), "left", 160, accent={1: R2}, kicker="13 SEP 2013 · BCCI", kcolor=Y)
C_("c4_ban", "13 Sep 2013: the BCCI bans him *for life*")
full(A + "ai_bcci_files.jpg", b("c4_hold"), to("c4_hold"), dim=0.45, ai=True)
chips([("INDIA CAREER: ON HOLD", ""), ("DOMESTIC CRICKET: CLOSED", "red"), ("ALL COMPETITIVE CRICKET: CLOSED", "red")],
      b("c4_hold", 0.2), until("c4_hold", 0.2), "left", gap=1.6, y=340)
C_("c4_hold", "Every door to *competitive cricket* — closed")
head(["AN INTERESTING", "COMPARISON"], b("c4_comparison"), to("c4_comparison"), "center", 130, accent=(1,))
C_("c4_comparison", "But there was an interesting *comparison*")
card(P + "amir_2010.jpg", b("c4_amir"), to("c4_amir"), "right", maxw=900, maxh=600, label="MOHAMMAD AMIR", sub="Pakistan · 2010", focus="50% 30%")
head(["ANOTHER PLAYER.", "ANOTHER SCANDAL.", "A DIFFERENT PUNISHMENT."], b("c4_amir", 0.2), until("c4_amir", 0.2), "left", 80, accent={2: Y})
C_("c4_amir", "Another international cricketer caught in spot-fixing: *Mohammad Amir*")
head(["AMIR CAME BACK.", "WHY NOT HIM?"], b("c4_back", 0.1), until("c4_back", 0.1), "center", 130, accent=(1,))
C_("c4_back", "Amir returned to international cricket. So what was *different*?")

# ---------------------------------------------------------------- 05 THE COMPARISON
roadmap(4, gap_after("c4_back"), round(BEAT["c5_2010"][0] - gap_after("c4_back"), 2), title="05 · THE COMPARISON")
space(b("c5_2010"), 6.2)
glow("5", b("c5_2010", 0.2), 6.0, "center", 340, label="YEAR BAN · AMIR · 2010")
cutword(CO + "amir_2016.png", "2016", b("c5_2010", 6.2), until("c5_2010", 6.2), "right", tone="navy", sub="BACK PLAYING FOR PAKISTAN")
C_("c5_2010", "2010: Amir gets a *5-year* ban. 2016: he's *back* for Pakistan.")
space(b("c5_life"), to("c5_life"))
vs("AMIR<br>5 YEARS", "SREESANTH<br>LIFE", b("c5_life", 0.1), until("c5_life", 0.1), ltag="ICC TRIBUNAL", rtag="BCCI", lcol="#fff", rcol=R2, t2=b("c5_life", 0.9))
C_("c5_life", "Sreesanth: a *life ban* from the BCCI")
space(b("c5_icc"), thru("c5_icc", "c5_question"))
glass("NOT THE SAME CASE", ["Amir: banned by an <b>ICC</b> tribunal", "Sreesanth: banned by the <b>BCCI</b>", "Different proceedings, <b>different rules</b>"],
      b("c5_icc", 0.2), until("c5_icc", 0.2), "center", w=960)
C_("c5_icc", "The cases weren't identical — ICC and BCCI proceedings were *different*")
head(["WOULD HE EVER", "GET A COMEBACK?"], b("c5_question", 0.1), until("c5_question", 0.1), "center", 130, accent=(1,))
C_("c5_question", "But fans asked: would Sreesanth ever get a *comeback* chance?")
subscribe_card(b("mid_cta", 0.2), round(thru("mid_cta", "mid_stories") - 0.4, 2))
C_("mid_cta", "True cricket fan? *Follow* TheCricketLounge")
C_("mid_stories", "Not just records — the *real stories* behind them")
full(A + "ai_calendar.jpg", b("c5_back"), to("c5_back"), dim=0.4, ai=True)
head(["2 YEARS AFTER", "THE BAN…"], b("c5_back", 0.2), until("c5_back", 0.2), "left", 130, accent=(1,))
C_("c5_back", "Two years after the ban, something could have *changed everything*")
space(b("c5_2015"), thru("c5_2015", "c5_simple"))
head(["2015:", "A COURT DECISION"], b("c5_2015", 0.1), until("c5_2015", 0.1), "center", 130, accent=(0,))
C_("c5_2015", "2015: a *court decision*. Maybe his way back was open…")
head(["BUT IT WASN'T", "THAT SIMPLE"], b("c5_simple"), to("c5_simple") - 0.2, "center", 130, accent={1: R2})
C_("c5_simple", "But things *weren't that simple*")

# ---------------------------------------------------------------- 06 THE FIRST BIG TWIST
roadmap(5, gap_after("c5_simple"), round(BEAT["c6_date"][0] - gap_after("c5_simple"), 2), title="06 · THE FIRST BIG TWIST")
full(A + "ai_patiala_corridor.jpg", b("c6_date"), to("c6_date"), dim=0.35, ai=True)
datecard("25 JULY 2015", "DELHI", b("c6_date", 0.3), until("c6_date", 0.3), sub="Patiala House court")
C_("c6_date", "25 July 2015, Delhi · a big *legal relief*")
phoneimg(BR + "hindu_discharge_clean.jpg", b("c6_court"), to("c6_court"), "right")
head(["CHARGES:", "DISCHARGED"], b("c6_court", 0.2), until("c6_court", 0.2), "left", 150, accent={1: "#3ddc84"}, kicker="CRIMINAL COURT", kcolor=Y)
C_("c6_court", "The criminal court *discharges* Sreesanth, Chandila and Chavan")
card(P + "sree_media.jpg", b("c6_huge"), thru("c6_huge", "c6_relief"), "right", maxw=900, maxh=560, label="SREESANTH", focus="40% 30%")
head(["A HUGE", "MOMENT"], b("c6_huge", 0.1), until("c6_huge", 0.1), "left", 140, accent=(1,))
head(["RELIEF, AFTER", "2 YEARS"], b("c6_relief", 0.1), until("c6_relief", 0.1), "left", 120, accent=(1,))
C_("c6_huge", "For Sreesanth, a *huge* moment")
C_("c6_relief", "Relief after *two years* of legal trouble")
space(b("c6_problem"), thru("c6_problem", "c6_discharge"))
vs("CRIMINAL<br>COURT", "BCCI<br>DISCIPLINE", b("c6_problem", 0.1), until("c6_problem", 0.1), ltag="THE CASE", rtag="THE BAN", lcol="#fff", rcol=R2,
   t2=b("c6_problem", 1.6))
C_("c6_problem", "But one problem: the court case and the BCCI action were *separate*")
glass("TWO SEPARATE PROCEEDINGS", ["Criminal court: <b>discharged</b>", "BCCI ban: <b>not automatically cancelled</b>"],
      b("c6_discharge", 0.1), round(until("c6_discharge", 0.1) - 2.4, 2), "center", w=980)
stamp("BCCI: BAN CONTINUES", b("c6_discharge", -2.3 + to("c6_discharge")), 2.3, 960, 540, rot=-6, size=84)
C_("c6_discharge", "A discharge didn't *automatically* cancel the BCCI's ban")
full(A + "ai_crossroads.jpg", b("c6_far"), to("c6_far"), dim=0.4, ai=True)
chips([("COURT RELIEF ✓", ""), ("CRICKET ✕", "red")], b("c6_far", 0.1), until("c6_far", 0.1), "center", gap=1.4)
C_("c6_far", "Relief from the court — but cricket was still *far away*")
head(["ONE MORE", "FIGHT"], b("c6_fight"), to("c6_fight"), "center", 150, accent=(1,))
C_("c6_fight", "And he had *another* fight to fight")
space(b("c6_bcci"), to("c6_bcci"))
vs("SREESANTH", "BCCI", b("c6_bcci", 0.1), until("c6_bcci", 0.1), lcol=Y, rcol="#fff", t2=b("c6_bcci", 1.6))
C_("c6_bcci", "Not against a player or an opponent — *directly against the BCCI*")
head(["HE CHALLENGED", "THE BAN"], b("c6_challenge", 0.1), until("c6_challenge", 0.1), "center", 140, accent=(1,))
C_("c6_challenge", "He challenged the ban — and for the first time, a court *ruled for him*")
head(["BUT IT", "DIDN'T LAST"], b("c6_last"), to("c6_last") - 0.2, "center", 150, accent={1: R2})
C_("c6_last", "But that victory *didn't last long*")

# ---------------------------------------------------------------- 07 THE SEVEN-YEAR BATTLE  (slower: longer holds, fewer cuts)
roadmap(6, gap_after("c6_last"), round(BEAT["c7_aug"][0] - gap_after("c6_last"), 2), title="07 · THE SEVEN-YEAR BATTLE")
full(A + "ai_kerala_court.jpg", b("c7_aug"), thru("c7_aug", "c7_quash"), dim=0.35, ai=True, push=(1.0, 1.12))
datecard("7 AUG 2017", "KERALA HIGH COURT", b("c7_aug", 0.4), until("c7_aug", 0.4), sub="Sreesanth doesn't give up")
C_("c7_aug", "7 Aug 2017 · he doesn't give up · *Kerala High Court*")
glass("KERALA HIGH COURT · SINGLE JUDGE", ["BCCI life ban: <b>quashed</b>"], b("c7_quash", 0.2), until("c7_quash", 0.2), "center", badge="AUG 2017", w=900)
C_("c7_quash", "A single-judge bench *quashes* the BCCI's life ban")
space(b("c7_hope"), to("c7_hope"))
head(["HOPE."], b("c7_hope", 0.3), until("c7_hope", 0.3), "center", 230, accent=(0,), sub="For the first time in years, a comeback looked possible.")
C_("c7_hope", "For the first time in years: *hope* of a comeback")
head(["BUT…"], b("c7_unfort", 0.2), until("c7_unfort", 0.2), "center", 220)
C_("c7_unfort", "But that happiness *didn't last*")
datecard("17 OCT 2017", "DIVISION BENCH", b("c7_oct", 0.3), until("c7_oct", 0.3), sub="Kerala High Court")
C_("c7_oct", "17 Oct 2017 · Kerala HC *division bench*")
roadmap(7, b("c7_reverse"), to("c7_reverse"), title="REVERSED. THE LIFE BAN IS BACK.")
C_("c7_reverse", "Reverses the order. Just like that, the *life ban* was back.")
head(["STILL NOT", "GIVING UP"], b("c7_still", 0.1), until("c7_still", 0.1), "center", 140, accent=(1,))
C_("c7_still", "Sreesanth still wasn't ready to *give up*")
full(A + "ai_dome_court.jpg", b("c7_sc"), to("c7_sc"), dim=0.35, ai=True, push=(1.0, 1.1))
datecard("15 MAR 2019", "SUPREME COURT", b("c7_sc", 0.4), until("c7_sc", 0.4), sub="a major breakthrough")
C_("c7_sc", "15 March 2019 · the *Supreme Court*")
phoneimg(BR + "hindu_sc_clean.jpg", b("c7_setaside"), to("c7_setaside"), "right")
head(["LIFE BAN:", "SET ASIDE"], b("c7_setaside", 0.2), 3.6, "left", 140, accent=(1,), kicker="SUPREME COURT", kcolor=Y)
chips([("BCCI TO RECONSIDER THE PUNISHMENT", "yellow"), ("NOT A VERDICT OF INNOCENCE", "red")], b("c7_setaside", 3.9),
      until("c7_setaside", 3.9), "left", gap=1.2, y=400)
C_("c7_setaside", "Life ban *set aside* — the BCCI told to decide the punishment again")
full(A + "ai_gavel_light.jpg", b("c7_notyet"), to("c7_notyet"), dim=0.4, ai=True)
head(["NOT A RETURN.", "NOT YET."], b("c7_notyet", 0.2), until("c7_notyet", 0.2), "left", 130, accent={1: R2}, sub="The final decision was the BCCI's.")
C_("c7_notyet", "It didn't mean he could *return* right away — the BCCI had to decide")
full(A + "ai_ombudsman_desk.jpg", b("c7_ombud"), to("c7_ombud"), dim=0.45, ai=True, push=(1.0, 1.1))
glass("BCCI OMBUDSMAN · 20 AUG 2019", ["Life ban → <b>7 years</b>", "Counted from <b>13 Sep 2013</b>"], b("c7_ombud", 0.4), until("c7_ombud", 0.4),
      "center", badge="DECISION", w=960)
C_("c7_ombud", "20 Aug 2019: the BCCI Ombudsman cuts the life ban to *7 years*")
yearcard("SEP 2020", b("c7_2020"), to("c7_2020"), sub="the ban officially ends")
C_("c7_2020", "So in *September 2020*, the ban officially ended")
space(b("c7_seven"), thru("c7_seven", "c7_37"))
glow("7", b("c7_seven"), to("c7_seven"), "center", 360, label="YEARS. NOT LIFE.")
num("37", b("c7_37", 0.2), until("c7_37", 0.2), "center", 320, label="HIS AGE WHEN THE DOOR REOPENED", color=R2)
C_("c7_seven", "*Seven years!*")
C_("c7_37", "But when the chance finally came, he was already *37*")
full(A + "ai_hourglass.jpg", b("c7_question"), to("c7_question"), dim=0.45, ai=True)
head(["37 YEARS OLD.", "7 YEARS AWAY.", "START AGAIN?"], b("c7_question", 0.3), until("c7_question", 0.3) - 0.2, "left", 110, accent=(2,))
C_("c7_question", "Could a 37-year-old fast bowler, 7 years away, *start again*?")

# ---------------------------------------------------------------- 08 THE COMEBACK THAT CAME TOO LATE
roadmap(10, gap_after("c7_question"), round(BEAT["c8_2021"][0] - gap_after("c7_question"), 2), title="08 · THE COMEBACK")
full(A + "ai_kerala_ground.jpg", b("c8_2021"), to("c8_2021"), dim=0.35, ai=True)
datecard("JAN 2021", "KERALA", b("c8_2021", 0.3), until("c8_2021", 0.3), sub="back in competitive cricket after 7 years")
C_("c8_2021", "2021: after a long *7-year* wait, he's back")
cutword(CO + "kerala_catch.png", "37", b("c8_smat"), thru("c8_smat", "c8_restart"), "right", tone="navy", sub="SYED MUSHTAQ ALI TROPHY · KERALA")
C_("c8_smat", "Syed Mushtaq Ali Trophy, for Kerala. And at that point he was *37*.")
C_("c8_restart", "Restarting his career at an age most fast bowlers are *done*")
full(A + "ai_spikes.jpg", b("c8_ranji"), to("c8_ranji"), dim=0.45, ai=True)
chips([("2022: RANJI TROPHY FOR KERALA", ""), ("INDIA JERSEY: NEVER AGAIN", "red")], b("c8_ranji", 0.3), until("c8_ranji", 0.3), "left", gap=3.0, y=380)
C_("c8_ranji", "2022: Ranji Trophy for Kerala — but never another *India* cap")
card(BR + "retire_tweet.jpg", b("c8_retire"), to("c8_retire"), "right", maxw=640, maxh=640, label="9 MARCH 2022")
head(["RETIRED"], b("c8_retire", 0.2), until("c8_retire", 0.2), "left", 170, accent=(0,), kicker="9 MARCH 2022", kcolor=Y, sub="from first-class cricket")
C_("c8_retire", "9 March 2022: Sreesanth *retires*")
space(b("c8_heart"), to("c8_heart"))
head(["NOT JUST THE", "INDIA COMEBACK…"], b("c8_heart", 0.2), 5.6, "center", 120, accent=(1,))
head(["THE 7 YEARS HE", "NEVER GOT BACK"], b("c8_heart", 6.0), until("c8_heart", 6.0) - 0.2, "center", 130, accent={1: R2})
C_("c8_heart", "The most heartbreaking part: the *seven years* he could never get back")

# ---------------------------------------------------------------- 09 THE FINAL VERDICT
roadmap(10, gap_after("c8_heart"), round(BEAT["f_story"][0] - gap_after("c8_heart"), 2), title="09 · THE FINAL VERDICT")
space(b("f_story"), thru("f_story", "f_relief"))
depthlist(["2007 · THE WINNING CATCH", "2011 · WORLD CUP WINNER", "2013 · ARRESTED · LIFE BAN", "2015 · DISCHARGED",
           "2019 · LIFE BAN SET ASIDE", "2021 · THE COMEBACK"], b("f_story"), thru("f_story", "f_relief"),
          [b("f_story", 1.6), b("f_story", 5.0), b("f_arrest", 0.2), b("f_relief", 0.3), b("f_relief", 2.2), b("f_relief", 5.0)])
C_("f_story", "Look at the whole story. 2007: the *catch*. 2011: the *World Cup*.")
C_("f_arrest", "2013: *arrested* in the spot-fixing case")
C_("f_relief", "Court relief. Ban set aside. And a *comeback* after 7 years.")
space(b("f_loss"), thru("f_loss", "f_seven"))
head(["HIS PRIME", "YEARS"], b("f_loss", 0.2), 3.8, "center", 160, accent=(1,), kicker="THE BIGGEST LOSS", kcolor=R2)
glow("30 → 37", b("f_loss", 4.1), until("f_loss", 4.1), "center", 260, label="AGE, THROUGH THE BAN")
glow("7", b("f_seven"), to("f_seven"), "center", 340, label="YEARS · NEVER GIVEN BACK")
C_("f_loss", "The biggest loss: his *prime years*")
C_("f_seven", "Seven years is a very long time — and he *never* got them back")
vs("2007<br>THE CATCH", "2022<br>RETIREMENT", b("f_catch", 0.1), until("f_catch", 0.1), ltag="MADE HIM A HERO", rtag="NO INDIA COMEBACK",
   lcol=Y, rcol=R2, t2=b("f_catch", 3.6))
C_("f_catch", "The 2007 catch made him a *hero*. 2022: retirement, no India comeback.")
space(b("f_question"), thru("f_question", "f_honest"))
head(["INJUSTICE?"], b("f_question", 0.1), 2.6, "center", 200, accent=(0,))
head(["OR JUSTIFIED?"], b("f_question", 2.8), round(until("f_question", 2.8) + to("f_honest"), 2), "center", 200, accent={0: R2})
C_("f_question", "Was it *injustice*… or was the punishment *justified*?")
C_("f_honest", "I want your *honest* opinion")
endcard(b("f_comment"), round(TOTAL - b("f_comment"), 2))
card(P + "shaw_thumb.png", b("f_comment", 3.6), round(to("f_comment") - 3.6, 2), "center", maxw=1000, maxh=560,
     label="WATCH NEXT", sub="Prithvi Shaw · Untold Stories", z=90)
C_("f_comment", "Comment *YES* or *NO* — and watch *Prithvi Shaw's* story next")
C_("f_follow", "Follow *TheCricketLounge* — every cricketer has a story beyond the scorecard")

# everything still bare gets the dark stage (never flat black)
for g0, g1 in [(a, e) for a, e in [(0.0, TOTAL)]]:
    pass


def gaps_in(t0, t1):
    pieces = [(t0, t1)]
    for c0, c1 in COVER:
        nxt = []
        for p0, p1 in pieces:
            if c1 <= p0 or c0 >= p1:
                nxt.append((p0, p1))
                continue
            if c0 > p0:
                nxt.append((p0, c0))
            if c1 < p1:
                nxt.append((c1, p1))
        pieces = nxt
    return [(round(a, 2), round(e, 2)) for a, e in pieces if e - a >= 0.05]


for g0, g1 in gaps_in(0.0, TOTAL):
    space(g0, round(g1 - g0, 2), z=2)
