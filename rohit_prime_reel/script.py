"""Rohit reel "Prime at 39?" (21 Dec 2026). Data story in the editorial style of the reference reel.

(id, spoken text, caption text or None for "same as spoken", pause after in seconds)
Every number is checked against the list of Rohit's ODI centuries (Wikipedia, 21 Dec 2026) and match reports;
see SCRIPT.md for the sources.
"""
LINES = [
    ("h1", "Is Rohit Sharma hitting another ODI prime,", None, 0.05),
    ("h2", "at the age of thirty nine?", "at the age of 39?", 0.35),
    ("h3", "Just a year ago, that would have sounded crazy.", None, 0.35),
    ("c1", "If you're a true cricket fan, follow this page. This one is worth the full watch.", None, 0.4),
    ("s1", "He had retired from Tests.", None, 0.15),
    ("s2", "The ODI captaincy was gone.", None, 0.15),
    ("s3", "And people were writing him off.", None, 0.35),
    ("s4", "Since then? Four ODI hundreds in twenty twenty six.", "Since then? 4 ODI hundreds in 2026.", 0.2),
    ("s5", "Two in a row against Sri Lanka. One sixteen, then one seventy nine.", "2 in a row against Sri Lanka. 116, then 179.", 0.4),
    ("w1", "So now, everyone is using the word, prime.", None, 0.3),
    ("w2", "But Rohit's prime already has a year. Twenty nineteen.", "But Rohit's prime already has a year. 2019.", 0.2),
    ("w3", "Seven hundreds in one year. Five of them at a single World Cup.", "7 hundreds in 1 year. 5 of them at a single World Cup.", 0.3),
    ("w4", "So let's put this run next to twenty nineteen, and see if it survives.", "So let's put this run next to 2019, and see if it survives.", 0.4),
    ("d1", "Start with the hundreds.", None, 0.15),
    ("d2", "Twenty nineteen, seven. Twenty twenty four, zero.", "2019: 7. 2024: 0.", 0.15),
    ("d3", "Twenty twenty six, four. Not twenty nineteen, but his best year since.", "2026: 4. Not 2019, but his best year since.", 0.4),
    ("d4", "Now, the method.", None, 0.15),
    ("d5", "In his twenty nineteen hundreds, he scored at a strike rate of one hundred and six.", "In his 2019 hundreds, he scored at a strike rate of 106.", 0.15),
    ("d6", "In his twenty twenty six hundreds? One twenty nine.", "In his 2026 hundreds? 129.", 0.3),
    ("d7", "He is not just batting long anymore. He is batting fast.", None, 0.35),
    ("d8", "And the big ones are back.", None, 0.15),
    ("d9", "The one seventy nine came off one twenty two balls, with eleven sixes.", "The 179 came off 122 balls, with 11 sixes.", 0.15),
    ("d10", "His ninth score of one fifty or more. No one in ODI history has more.", "His 9th score of 150 or more. No one in ODI history has more.", 0.4),
    ("q1", "But then comes the question that decides everything.", None, 0.2),
    ("q2", "Where?", None, 0.4),
    ("q3", "Three of his four hundreds this year came at home.", "3 of his 4 hundreds this year came at home.", 0.3),
    ("q4", "And the twenty twenty seven World Cup is in South Africa,", "And the 2027 World Cup is in South Africa,", 0.1),
    ("q5", "where in thirteen ODI innings, he averages under twenty.", "where in 13 ODI innings, he averages under 20.", 0.45),
    ("e1", "So no, this is not the twenty nineteen prime. Not yet.", "So no, this is not the 2019 prime. Not yet.", 0.3),
    ("e2", "He will be forty when that World Cup starts.", "He will be 40 when that World Cup starts.", 0.2),
    ("e3", "Crack South Africa, and this becomes his prime.", None, 0.35),
    ("e4", "Prime, or not? Follow, and we will track every innings till twenty twenty seven.", "Prime, or not? Follow, and we will track every innings till 2027.", 0.6),
]

# filled in when the creator's recording arrives (see build_vo.py)
TAKES = {}
PIECES = {}

# how each on-screen number is spoken (align.py uses this to time the digits to the voice)
SAY = {
    "39": "thirty nine", "4": "four", "2026": "twenty twenty six", "2": "two", "116": "one sixteen",
    "179": "one seventy nine", "2019": "twenty nineteen", "7": "seven", "1": "one", "5": "five",
    "2024": "twenty twenty four", "0": "zero", "106": "one hundred and six", "129": "one twenty nine",
    "122": "one twenty two", "11": "eleven", "9th": "ninth", "150": "one fifty", "3": "three",
    "2027": "twenty twenty seven", "13": "thirteen", "20": "twenty", "40": "forty",
}
