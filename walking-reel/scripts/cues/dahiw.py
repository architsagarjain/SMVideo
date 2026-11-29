"""Dahi 16:9 cues (output = source seconds). User's SFX pack, no music. Calm and subtle.
Kitchen foley from the B-roll clips is mixed in afterwards (scripts/dahiw_foley.py)."""
GFX = []
BEHIND = []
PANEL = None
BROLL = []
CUTS = [6.433, 10.533, 15.533, 20.901]   # full-screen B-roll cuts in
BACK = [8.59, 12.41, 18.6, 23.9]         # back to her
SCORES = [5.09, 8.59, 12.41, 19.49]


def cues(cue, rng):
    cue(1.6, "pack:whoosh_fast", -24)            # whip-pan from the cold open to her
    cue(3.02, "pack:hit", -29)                   # punch-in on "wrong"
    for c in CUTS:
        cue(c, "pack:whoosh_soft", -27)          # zoom-blur into the B-roll
    for s in SCORES:
        cue(s + 0.02, "pack:x_clickhit", -28)    # score lands
    cue(25.04, "pack:hit", -26)                  # punch-in
    for j, dt in enumerate((0.0, 0.42, 0.59)):
        cue(25.04 + 0.25 + dt, "pack:tick", -26)  # 10 -> 100 -> 1000
    cue(25.83, "pack:x_boom", -25)
    cue(31.84, "pack:hit", -29)                  # punch-in on "comment"
    cue(32.44, "pack:x_clickhit", -26)           # DAHI
    cue(33.3, "pack:y_notif", -28)
