"""Dahi 16:9 cues (output = source seconds). User's SFX pack, no music. Tasteful, not busy.
Kitchen foley from the B-roll clips is mixed in afterwards (scripts/dahiw_foley.py)."""
GFX = []
BEHIND = []
PANEL = None
BROLL = []
CUTS = [6.433, 10.533, 15.533, 20.901]   # full-screen B-roll cuts in
SCORES = [(5.09, False), (8.59, True), (12.41, True), (19.49, True)]


def cues(cue, rng):
    cue(0.0, "pack:whoosh_cine", -27)            # open
    cue(1.6, "pack:whoosh_fast", -24)            # whip-pan from the cold open to her
    cue(3.02, "pack:hit", -27)                   # punch-in on "wrong"
    cue(4.25, "pack:x_blip", -29)                # 01 / 05 title
    for c in CUTS:
        cue(c, "pack:whoosh_soft", -26)          # zoom-blur into the B-roll
        cue(c + 0.2, "pack:x_blip", -29)         # title appears
    for at, good in SCORES:
        cue(at + 0.02, "pack:x_clickhit", -27)   # score lands
        if good:
            cue(at + 0.06, "pack:y_ding", -30)
    cue(24.35, "pack:y_riser", -31, -0.7)        # build into the methi score
    cue(25.04, "pack:hit", -25)                  # punch-in
    for dt in (0.25, 0.67, 0.84):
        cue(25.04 + dt, "pack:tick", -25)        # 10 -> 100 -> 1000
    cue(25.8, "pack:x_boom", -24)
    cue(25.82, "pack:y_success", -27)
    cue(29.0, "pack:whoosh_soft", -29)
    cue(30.14, "pack:x_blip", -28)              # "best way"
    cue(31.2, "pack:hit", -27)                  # "DAHI?"
    cue(31.84, "pack:hit", -28)                  # punch-in on "comment"
    cue(31.98, "pack:x_blip", -29)
    cue(32.44, "pack:x_clickhit", -25)           # DAHI
    cue(32.46, "pack:y_bubble", -28)
    cue(33.3, "pack:y_notif", -28)
