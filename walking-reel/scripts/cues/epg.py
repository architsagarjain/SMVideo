"""EPG reel cues (output = source seconds). User's SFX pack, no music."""
GFX = []
BEHIND = []
PANEL = None
BROLL = []
CARDS = [(9.75, 13.3), (20.8, 24.55), (25.6, 27.85), (36.9, 40.75), (48.45, 56.05)]
WHIPS = [17.7, 31.51, 46.58, 62.98, 75.01]
KEYS = [1.26, 2.44, 4.96, 6.2, 14.91, 18.58, 20.08, 24.9, 29.14, 30.98, 33.27, 34.53, 36.29, 41.64, 42.96, 44.6, 47.68, 56.88, 61.68, 64.46, 67.76, 69.24, 73.74, 76.09, 77.15, 79.65]


def cues(cue, rng):
    cue(0.0, "pack:x_cine", -28)
    for a, b in CARDS:
        cue(a - 0.04, "pack:x_reverse", -27)     # glitch into the card
        cue(a, "pack:whoosh_fast2", -25)
        cue(b - 0.06, "pack:x_camwhoosh", -28)   # out
    for w in WHIPS:
        cue(w - 0.1, "pack:x_whip", -26)
    for k in KEYS:
        cue(k - 0.03, "pack:x_blip", -31)        # keyword lands
    cue(8.57, "pack:x_boom", -27)               # EPG behind her
    cue(8.6, "pack:whoosh_deep", -29)
    for dt in (0.1, 0.35, 0.6, 0.85):
        cue(9.85 + dt, "pack:tick", -29)         # 92 % counts up
    cue(21.72, "pack:y_bubble", -29)
    cue(23.62, "pack:y_bubble", -29)
    cue(26.58, "pack:x_clickhit", -26)          # enzymes cut the chains
    cue(37.6, "pack:x_clickhit", -27)           # enzymes bounce off the shield
    cue(38.0, "pack:x_clickhit", -28)
    cue(50.48, "pack:x_clickhit", -26)          # 9 kcal
    cue(54.44, "pack:y_ding", -26)              # only 0.7
    cue(54.46, "pack:y_success", -29)
    cue(15.88, "pack:whoosh_soft", -28)         # B-roll in
    cue(57.58, "pack:whoosh_soft", -28)
    cue(73.74, "pack:x_boom", -29)              # blew my mind
    cue(79.29, "pack:y_notif", -27)
