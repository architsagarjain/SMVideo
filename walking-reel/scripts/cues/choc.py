"""Dark-chocolate reel cues (output = source seconds). User's SFX pack, no music.
Ranking board at each rank start (drip curtain, pack lands), Pexels B-roll cutaways, sugar cubes, #1 reveal."""
GFX = []
BEHIND = []
PANEL = None
BROLL = []
# rank start, board fly time, pros (blips while her card is up)
RANKS = [(9.772, 0.42, [13.132]), (15.706, 0.42, [21.386]), (25.216, 0.42, [27.776, 29.216]), (34.882, 0.42, [39.502]),
         (41.289, 0.42, [45.249]), (48.123, 0.42, [50.903]), (56.456, 0.42, [59.316]), (63.938, 0.42, [67.598]),
         (72.971, 0.42, [76.371]), (82.177, 1.25, [85.677, 88.317])]
# B-roll cutaways: (start, transition sound, label time)
CUTS = [(5.75, "pack:whoosh_fast", 5.95), (14.25, "pack:x_whip", 14.45), (18.9, "pack:whoosh_soft", 19.1), (31.65, "pack:whoosh_fast2", 31.85),
        (36.75, "pack:whoosh_fast", 36.95), (43.1, "pack:x_whip", 43.3), (54.35, "pack:whoosh_soft", 54.9), (61.55, "pack:whoosh_fast2", 61.85),
        (70.75, "pack:whoosh_fast", 70.95), (77.05, "pack:x_whip", 77.25)]
# plain cut-backs to her (cutaways that don't run into a board)
BACK = [7.1, 20.8, 33.6, 38.75, 45.0, 94.05]


def cues(cue, rng):
    cue(0.05, "pack:x_boom", -27)
    cue(0.15, "pack:x_clickhit", -24)
    cue(2.4, "pack:whoosh_soft", -27)
    for at in (5.88, 7.18, 7.88, 9.0):
        cue(at, "pack:y_bubble", -27)
    for i, (start, fly, pros) in enumerate(RANKS):
        one = i == len(RANKS) - 1
        cue(start - 0.14, "pack:whoosh_deep", -22)          # drip curtain sweeps in
        land = start + fly + 0.5
        cue(start + fly - 0.3, "pack:y_swoosh", -27)        # pack grows in
        cue(land, "pack:x_clickhit", -22)                   # pack lands in its slot
        cue(land + 0.02, "pack:tick", -26)
        if one:
            cue(start + 0.1, "pack:y_riser", -26)
            cue(land, "pack:x_boom", -24)
            cue(land + 0.05, "pack:y_success", -24)
            cue(land + 0.1, "pack:y_crowd", -30)
        out = start + (2.7 if one else 1.5)
        cue(out, "pack:whoosh_fast2", -27)                  # board slides away
        for p in pros:
            cue(p, "pack:x_blip", -29)
    for start, snd, lab in CUTS:
        cue(start - 0.04, snd, -24)
        cue(lab, "pack:y_bubble", -28)
    for b in BACK:
        cue(b - 0.12, "pack:whoosh_soft", -29)
    # 21 g sugar: card irises in, five cubes clink down
    cue(79.2, "pack:x_reverse", -27)
    for j in range(5):
        cue(79.2 + 0.35 + j * 0.16 + 0.27, "pack:click", -24)
    cue(80.35, "pack:x_blip", -27)
    cue(80.95, "pack:whoosh_fast", -27)
    # myth over the chocolate pour
    cue(90.17, "pack:whoosh_fast", -24)
    cue(90.75, "pack:y_bubble", -27)
    cue(92.45, "pack:x_clickhit", -23)
    # CTA
    cue(98.331, "pack:x_whip", -25)
    for j in range(5):
        cue(98.811 + j * 0.05, "pack:x_fast", -28)
    cue(99.2, "pack:x_clickhit", -23)
    cue(99.8, "pack:y_notif", -24)
