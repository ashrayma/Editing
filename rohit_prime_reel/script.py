"""Rohit reel "Prime at 39?" (21 Dec 2026). Data story in the editorial style of the reference reel.

(id, spoken text, caption text or None for "same as spoken", pause after in seconds)
Every number is checked against the list of Rohit's ODI centuries (Wikipedia, 21 Dec 2026) and match reports;
see SCRIPT.md for the sources.
"""
LINES = [  # spoken text follows the creator's recording (21 Dec 2026); captions in digits
    ("h1", "Is Rohit Sharma hitting another ODI prime,", None, 0.05),
    ("h2", "at the age of thirty nine?", "at the age of 39?", 0.35),
    ("h3", "Just a year ago, that would have sounded crazy.", None, 0.35),
    ("c1", "But before we get into this story, if you're a true cricket fan, you must follow this page.", None, 0.4),
    ("s1", "He had retired from Tests.", None, 0.15),
    ("s2", "The ODI captaincy was gone.", None, 0.15),
    ("s3", "And people were writing him off.", None, 0.35),
    ("s4", "Since then? Four ODI hundreds in twenty twenty six.", "Since then? 4 ODI hundreds in 2026.", 0.2),
    ("s5", "Two in a row against Sri Lanka. One sixteen, and then one seventy nine.", "2 in a row against Sri Lanka. 116, and then 179.", 0.4),
    ("w1", "So now, everyone's using the word, prime.", None, 0.3),
    ("w2", "But Rohit's prime already has a year. Twenty nineteen.", "But Rohit's prime already has a year. 2019.", 0.2),
    ("w3", "Seven hundreds in one year. Five of them in a single World Cup.", "7 hundreds in 1 year. 5 of them in a single World Cup.", 0.3),
    ("w4", "So let's put this run next to twenty nineteen, and see if it survives.", "So let's put this run next to 2019, and see if it survives.", 0.4),
    ("d1", "Start with the hundreds.", None, 0.15),
    ("d2", "Twenty nineteen, seven hundreds. And twenty twenty four, zero.", "2019: 7 hundreds. And 2024: 0.", 0.15),
    ("d3", "Twenty twenty six, four. Not twenty nineteen, but his best year since then.", "2026: 4. Not 2019, but his best year since then.", 0.4),
    ("d4", "Now, the method.", None, 0.15),
    ("d5", "In his twenty nineteen hundreds, he scored at a strike rate of one hundred and six.", "In his 2019 hundreds, he scored at a strike rate of 106.", 0.15),
    ("d6", "And twenty twenty six hundreds? One twenty nine.", "And 2026 hundreds? 129.", 0.3),
    ("d7", "He's not just batting long anymore. He's batting fast.", None, 0.35),
    ("d8", "And the big ones are back.", None, 0.15),
    ("d9", "The one seventy nine came off just one twenty two balls, with eleven sixes.", "The 179 came off just 122 balls, with 11 sixes.", 0.15),
    ("d10", "His ninth score of one fifty or more. No one in ODI history has more.", "His 9th score of 150 or more. No one in ODI history has more.", 0.4),
    ("q1", "But then comes the question that decides everything.", None, 0.2),
    ("q2", "Where?", None, 0.4),
    ("q3", "Three of his four hundreds this year came at home.", "3 of his 4 hundreds this year came at home.", 0.3),
    ("q4", "And the twenty twenty seven World Cup is in South Africa,", "And the 2027 World Cup is in South Africa,", 0.1),
    ("q5", "where in thirteen ODI innings, he averages under twenty.", "where in 13 ODI innings, he averages under 20.", 0.45),
    ("e1", "So no, this is not the twenty nineteen prime. Not yet.", "So no, this is not the 2019 prime. Not yet.", 0.3),
    ("e2", "He will be forty when the World Cup starts.", "He will be 40 when the World Cup starts.", 0.2),
    ("e3", "If he will be able to crack South Africa at the age of forty, then that will be his prime.", "If he will be able to crack South Africa at the age of 40, then that will be his prime.", 0.35),
    ("e4", "Prime, or not? Follow, and we will track every inning till twenty twenty seven.", "Prime, or not? Follow, and we will track every inning till 2027.", 0.6),
]

# the creator's recording (one take, 21 Dec 2026): the clean read of every line, in seconds. Dropped: a second
# read of the hook (9.8-12.9), a cut-off first try of the follow line (15.6-19), "but Rohit's prime has already a"
# (37.9-41.7), "2026, 4, not" (58.4-61), "he's just not just" (80.6-82.3), the first read of the
# 150+ line (92.9-97.5), "and the 2017" (110.2-111.9), "he will be 40, then what" (122-124.3), the first version of
# the South Africa line and its false starts (127-143.6)
TAKES = {"V": "vo_raw/voice_191439.m4a"}
P = {
    "h1": (4.9, 7.88), "h2": (7.88, 9.7), "h3": (12.95, 15.25), "c1": (19.15, 24.2), "s1": (24.2, 25.85),
    "s2": (25.85, 27.0), "s3": (27.0, 28.48), "s4": (28.48, 31.05), "s5": (31.05, 35.3), "w1": (35.3, 37.85),
    "w2": (41.75, 45.2), "w3": (45.25, 48.82), "w4": (48.82, 53.5), "d1": (53.6, 54.95), "d2": (54.95, 58.4),
    "d3": (63.6, 69.1), "d4": (69.1, 70.33), "d5": (70.33, 74.62), "d6": (74.62, 79.8), "d7": (82.3, 85.6),
    "d8": (85.6, 87.56), "d9": (87.88, 92.85), "d10": (97.8, 103.4), "q1": (103.4, 106.6), "q2": (106.8, 107.5),
    "q3": (107.5, 110.2), "q4": (111.9, 114.78), "q5": (114.78, 118.42), "e1": (118.45, 121.9),
    "e2": (124.3, 126.95), "e3": (143.7, 150.35), "e4": (150.35, 155.15),
}
PIECES = {k: [("V", a, b)] for k, (a, b) in P.items()}

# how each on-screen number is spoken (align.py uses this to time the digits to the voice)
SAY = {
    "39": "thirty nine", "4": "four", "2026": "twenty twenty six", "2": "two", "116": "one sixteen",
    "179": "one seventy nine", "2019": "twenty nineteen", "7": "seven", "1": "one", "5": "five",
    "2024": "twenty twenty four", "0": "zero", "106": "one hundred and six", "129": "one twenty nine",
    "122": "one twenty two", "11": "eleven", "9th": "ninth", "150": "one fifty", "3": "three",
    "2027": "twenty twenty seven", "13": "thirteen", "20": "twenty", "40": "forty",
}
