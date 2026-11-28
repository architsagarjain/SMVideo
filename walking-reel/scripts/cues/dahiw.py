"""Dahi 16:9 cues (output = source seconds). User's SFX pack, no music. Subtle: this edit is calm.
Kitchen foley from the B-roll clips is mixed in afterwards (scratchpad dahiw_foley step)."""
GFX = []
BEHIND = []
PANEL = None
BROLL = []
SCORES = [5.09, 8.59, 12.41, 19.49]
TAGS = [9.81, 13.53, 14.53, 20.27, 25.94, 26.88, 28.3]
SWAPS = [6.433, 10.533, 15.533, 20.901]


def cues(cue, rng):
    cue(1.62, "pack:whoosh_fast", -24)            # whip-pan from the cold open to her
    cue(3.02, "pack:hit", -27)                    # punch-in on "wrong"
    cue(4.07, "pack:whoosh_soft", -25)            # card slides in
    for s in SWAPS:
        cue(s, "pack:whoosh_soft", -31)           # next clip pushes in inside the card
    for s in SCORES:
        cue(s + 0.08, "pack:x_paper", -22)        # marker circle
    cue(25.04, "pack:hit", -24)                   # punch-in
    cue(25.18, "pack:x_paper", -22)               # strike through
    cue(25.3, "pack:x_boom", -25)                 # 1000
    cue(25.3, "pack:x_clickhit", -24)
    for g in TAGS:
        cue(g, "pack:tick", -30)
    cue(29.0, "pack:whoosh_soft", -26)            # card out
    cue(31.84, "pack:hit", -28)                   # punch-in on "comment"
    cue(31.98, "pack:y_bubble", -28)
    for j in range(4):
        cue(32.44 + j * 0.05, "pack:x_fast", -30)  # DAHI letters rise
    cue(32.6, "pack:x_clickhit", -25)
    cue(33.3, "pack:y_notif", -26)
