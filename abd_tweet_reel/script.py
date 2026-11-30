"""AB de Villiers: "The tweet that predicted cricket's craziest Test series" — as recorded (best takes), split into lines.

(id, spoken text, caption text or None for "same as spoken", pause after in seconds)
"""
LINES = [
    ("h1", "One of cricket's greatest batsmen was so furious with Australia that he sent out a warning.", None, 0.3),
    ("h2", "This series will be one to remember.", None, 0.35),
    ("h3", "And trust me, what followed was far bigger than anyone could have imagined.", None, 0.3),
    ("f1", "But before we get into it, if you're a true cricket fan, you must follow this page.", None, 0.4),
    ("b1", "March 2018. South Africa vs Australia. The first Test in Durban. The series was already getting ugly.", None, 0.25),
    ("b2", "David Warner and Quinton de Kock had a heated exchange after Warner made personal remarks about de Kock. The confrontation was caught on CCTV in the players' staircase.", None, 0.25),
    ("b3", "Both players were reported to the ICC. But then came an incident involving AB de Villiers that made things even more heated.", None, 0.3),
    ("b4", "AB was run out for a duck. And as he was dismissed, Nathan Lyon dropped the ball right in front of him, almost rubbing salt into the wound.", None, 0.3),
    ("b5", "Lyon was subsequently sanctioned by the ICC. The atmosphere was explosive. And AB had a message for everyone:", None, 0.3),
    ("b6", "This series will be one to remember.", None, 0.45),
    ("r1", "But AB was not finished.", None, 0.2),
    ("r2", "In the second Test at Port Elizabeth, Australia had been bowled out for just 243 runs.", None, 0.2),
    ("r3", "South Africa were building their first innings total, but the Australians were still fighting hard.", None, 0.25),
    ("r4", "Then came AB de Villiers. Walking in at 117 for 2, he produced an absolutely breathtaking innings.", None, 0.25),
    ("r5", "126 not out. Just 146 balls. 20 boundaries.", None, 0.25),
    ("r6", "He took South Africa to 382 runs, giving them a crucial 139-run first innings lead. South Africa eventually won by 6 wickets, with Kagiso Rabada taking 11 wickets in the match.", None, 0.25),
    ("r7", "AB had answered Australia in the most beautiful way possible.", None, 0.45),
    ("t1", "But the craziest chapter was still waiting.", None, 0.25),
    ("t2", "3rd Test. Cape Town.", None, 0.2),
    ("t3", "Cameron Bancroft was caught on camera using sandpaper to tamper with the ball. And the scandal shook world cricket.", None, 0.3),
    ("t4", "Steve Smith and David Warner were removed from their leadership positions and handed lengthy suspensions by Cricket Australia. South Africa went on to win the series 3-1.", None, 0.45),
    ("e1", "And then came the final shock.", None, 0.25),
    ("e2", "On 23rd May 2018, AB de Villiers announced his retirement from international cricket.", None, 0.3),
    ("e3", "The man who had promised a series to remember had just played his final Test series. And he was absolutely right. This was one series cricket would never forget.", None, 0.3),
]

TAKES = {"A": "vo_raw/a.m4a", "B": "vo_raw/b.m4a", "C": "vo_raw/c.m4a"}
PIECES = {
    "h1": [("A", 1.85, 7.05)], "h2": [("A", 67.5, 69.75)], "h3": [("A", 13.55, 18.11)], "f1": [("C", 0.65, 5.63)],
    "b1": [("A", 18.5, 25.11)], "b2": [("A", 31.2, 41.9)], "b3": [("A", 42.0, 49.71)], "b4": [("A", 50.0, 58.41)],
    "b5": [("A", 59.0, 67.46)], "b6": [("A", 67.5, 69.75)], "r1": [("A", 69.9, 72.1)], "r2": [("A", 72.1, 77.2)],
    "r3": [("B", 12.1, 17.66)], "r4": [("B", 17.66, 24.77)], "r5": [("B", 25.0, 28.66)],
    "r6": [("B", 28.6, 34.05), ("B", 40.55, 41.32), ("B", 41.5, 46.65)],
    "r7": [("B", 46.9, 50.64)], "t1": [("B", 50.95, 53.4)], "t2": [("B", 64.2, 66.73)], "t3": [("B", 69.56, 76.4)],
    "t4": [("B", 82.9, 93.17)], "e1": [("B", 96.1, 98.0)], "e2": [("B", 98.0, 103.2)], "e3": [("B", 105.7, 115.0)],
}
