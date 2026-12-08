"""Priya case-study reel cues (output timeline has an 11.2 s gap at 53.62 for the testimonial). SFX pack, no music."""
GFX = []
BEHIND = []
PANEL = None
BROLL = []
# Priya's own words from the call, played in the gap, at the voice's level
INSERTS = [(53.6, 'footage/batch6/raw/IMG_0579.MP4', 1.6, 12.8, 0.02)]
S0, G = 53.62, 11.2
def o(t):  # source -> output seconds (cue() takes source times)
    return t


def cues(cue, rng):
    cue(1.04, "pack:y_shutter", -27)          # Qatar photo pops
    for at in (2.2, 3.07, 4.43):
        cue(at, "pack:y_bubble", -31)          # icons draw in
    cue(7.29, "pack:y_bubble", -31)
    cue(11.74, "pack:y_bubble", -31)
    cue(14.04, "pack:y_bubble", -31)
    cue(17.77, "pack:y_bubble", -31)
    cue(21.43, "pack:y_bubble", -31)
    cue(27.21, "pack:x_cine", -27)             # light flare transition
    cue(35.77, "pack:y_bubble", -31)
    cue(36.33, "pack:y_bubble", -31)
    cue(37.09, "pack:y_bubble", -31)
    cue(37.91, "pack:whoosh_soft", -27)        # gym clip in
    cue(41.77, "pack:y_notif", -28)            # chat: 2 kg down
    cue(49.51, "pack:y_bubble", -30)
    cue(53.5, "pack:x_cine", -26)              # flare into the testimonial
    cue(53.9, "pack:x_cine", -27, 11.2)        # flare out (output offset)
    cue(56.07, "pack:whoosh_fast", -27)        # before/after cards fly in
    cue(56.5, "pack:x_clickhit", -28)
    cue(58.27, "pack:whoosh_fast", -28)
    cue(58.7, "pack:x_clickhit", -28)
    cue(59.85, "pack:y_ding", -28)
    cue(66.45, "pack:y_notif", -28)            # chat: abs line
    cue(68.31, "pack:x_cine", -27)             # flare into CTA
    cue(70.54, "pack:y_bubble", -29)
