"""Shreyas Iyer press-conference reel (22 Dec 2026), on the creator's own Hinglish voiceover.

(id, spoken text, on-screen caption in English, pause after in seconds)
Lines starting with "b" are Shreyas's own words, taken from the press-conference video (take "S") and kept at
real speed so the picture stays lip-synced; everything else is the creator's recording (take "V").
"""
LINES = [
    ("b0", "I don't think you've done your studies right.", None, 0.25),
    ("h1", "Guys honestly, mujhe Shreyas Iyer ki press conference bahut achhi lagi.",
     "Honestly, I really liked Shreyas Iyer's press conference.", 0.15),
    ("h2", "Aajkal jab bhi players se unki performance, selection ya criticism ko lekar uncomfortable sawaal poochhe jaate hain,",
     "These days, when players face uncomfortable questions on performance, selection or criticism,", 0.05),
    ("h3", "toh kai baar woh defensive ho jaate hain, lekin Shreyas ne jis tarah har sawaal handle kiya, woh genuinely impressive tha.",
     "they often get defensive. But the way Shreyas handled every question was genuinely impressive.", 0.3),
    ("c1", "But if you're a true cricket fan, you must follow this page.", None, 0.35),
    ("q1", "Sabse pehle unse poochha gaya ki ODI team se bahar hone ke baad, kya Sri Lanka ke against yeh T20 series khud ko prove karne ka bada mauka hai?",
     "First: after being left out of the ODI team, is this T20 series against Sri Lanka a big chance to prove himself?", 0.15),
    ("q1b", "Toh Shreyas ka jawab tha,", "His answer:", 0.1),
    ("b1", "Must be crucial for you. For me, it's just another series.", None, 0.25),
    ("q2", "Aur jab reporter ne T20 aur ODI performances compare ki,",
     "And when the reporter compared his T20 and ODI numbers,", 0.1),
    ("b2", "I don't think you've done your studies right.", None, 0.3),
    ("d1", "Lekin iske baad unhone ek aur important baat kahi.", "But then he said something even more important.", 0.1),
    ("b3", "In my mind, I've not been dropped off the team.", None, 0.15),
    ("d2", "Team ek particular combination settle karna chahti thi, aur woh us decision ko respect karte hain.",
     "The team wanted to settle a particular combination, and he respects that decision.", 0.35),
    ("s1", "Phir sawaal aaya Sanju Samson ko lekar.", "Then came the question on Sanju Samson.", 0.1),
    ("s2", "World Cup mein itna achha perform karne ke baad Sanju ko team se bahar kyun kiya gaya?",
     "After such a good World Cup, why was Sanju left out?", 0.2),
    ("s3", "Shreyas ne clearly kaha ki yeh sawaal selectors se poochha jaana chahiye, unse nahi.",
     "Shreyas said clearly: ask the selectors, not him.", 0.1),
    ("s4", "Lekin saath hi unhone Sanju ki poore saal ki performances aur team ke liye unke contribution ki bhi tareef ki.",
     "But he also praised Sanju's whole year and his contribution to the team.", 0.35),
    ("v1", "Aur phir aaya sawaal Vaibhav Sooryavanshi ka.", "Then came the Vaibhav Sooryavanshi question.", 0.15),
    ("v2", "Reporter ne poochha ki kya unhe pata hai ki poora desh Vaibhav ko apne home ground par khelte hue dekhna chahta hai?",
     "Did he know the whole country wants to see Vaibhav play at his home ground?", 0.2),
    ("v3", "Toh Shreyas ne kaha, excitement sirf Vaibhav ke liye nahi, poore 11 players ke liye honi chahiye.",
     "Shreyas said the excitement should be for all 11 players, not just Vaibhav.", 0.1),
    ("v4", "Aur woh press conference mein playing XI reveal karke team ki information leak nahi kar sakte.",
     "And he can't reveal the playing XI in a press conference and leak team information.", 0.35),
    ("k1", "Honestly, mujhe sabse achhi baat yeh lagi ki jab unse baar-baar selection aur team mein changes ko lekar sawaal hue,",
     "Honestly, the best part: when he was asked again and again about selection and team changes,", 0.1),
    ("k2", "toh unhone kaha ki jo cheezein unke control mein nahi hain,", "he said, whatever isn't in his control,", 0.05),
    ("k3", "unke baare mein sochkar woh apna time waste nahi karna chahte.", "he doesn't want to waste his time thinking about it.", 0.2),
    ("k4", "Unka focus sirf practice karne, apne game ko improve karne aur jab bhi opportunity mile, team ke liye perform karne par hai.",
     "His focus is only on practising, improving his game, and performing for the team whenever he gets the chance.", 0.35),
    ("e1", "Toh aap unke kisi jawab se agree karo ya disagree, but Shreyas ne difficult questions ko face kiya,",
     "Agree or disagree with his answers, Shreyas faced the difficult questions,", 0.1),
    ("e2", "apni position clearly explain ki aur apna composure maintain kiya.",
     "explained his position clearly and kept his composure.", 0.2),
    ("e3", "And that's something worth appreciating!", "And that's something worth appreciating.", 0.4),
]

# The creator's recording (22 Dec 2026, 3:16) and the press conference (Shreyas Iyer, IND v SL T20I series).
# Clean take of every line, in seconds. Left out of the recording: noise at the start (0-1.4); the first try of
# "Sabse pehle..." (26.4-31.9); "toh Shreyas ne..." cut off (49.3-52.8); the creator's own reading of the two quotes
# (42.1-45.4 and 52.8-56.4, replaced by Shreyas saying them); "Lekin iske baad..." fumbled twice (56.5-64.7);
# "unke according, woh khud ko team se dropped nahi maante" (67.7-71.2, replaced by Shreyas saying it); the
# "Team abhi... number 4... Ishan... retired" ad-lib (76.7-89.2); "Sanju Sam-" (89.6-91.3); "Reporter ne poochha"
# cut off (111.2-113.9); "excitement sirf..." false start (122-125.2); the playing-XI line tried 3 times
# (130.2-141.6); "And honestly..." cut off (147.1-150.5); "Unka focus... improve your game" fumbled (166.6-173.4).
# Also cut: a false start "Aajkal jab bhi player-" (5.95-8.5), said again in full right after.
# The follow line was read last (192.7-195); it now comes straight after the hook.
TAKES = {"V": "vo_raw/voice_182247.m4a", "S": "src/presser_hindi.mp4"}
RAW = {"S"}  # takes kept at real speed and real pauses (the video is lip-synced to them)
P = {
    "b0": ("S", 9.30, 11.62), "h1": ("V", 2.10, 5.95), "h2": ("V", 8.52, 13.82), "h3": ("V", 14.06, 20.64),
    "c1": ("V", 192.66, 194.98), "q1": ("V", 32.66, 40.80), "q1b": ("V", 40.95, 42.06), "b1": ("S", 0.0, 3.56),
    "q2": ("V", 45.70, 49.0), "b2": ("S", 9.30, 11.62), "d1": ("V", 64.76, 67.71), "b3": ("S", 12.88, 15.40),
    "d2": ("V", 71.19, 75.66), "s1": ("V", 91.54, 93.55), "s2": ("V", 93.62, 97.54), "s3": ("V", 98.48, 101.95),
    "s4": ("V", 102.0, 107.56), "v1": ("V", 108.42, 110.86), "v2": ("V", 115.06, 119.78), "v3": ("V", 125.94, 130.0),
    "v4": ("V", 142.62, 146.78), "k1": ("V", 151.36, 157.72), "k2": ("V", 160.04, 163.40), "k3": ("V", 163.50, 166.28),
    "k4": ("V", 173.62, 179.10), "e1": ("V", 179.58, 185.62), "e2": ("V", 186.46, 189.62), "e3": ("V", 189.80, 191.38),
}
PIECES = {k: [(t, a, b)] for k, (t, a, b) in P.items()}
