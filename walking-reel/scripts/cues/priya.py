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
    cue(0.96, "pack:whoosh_soft", -27)          # Qatar photo, full screen
    cue(1.04, "pack:y_shutter", -29)
    cue(27.15, "pack:x_cine", -24)             # light flare transition
    cue(37.87, "pack:whoosh_soft", -26)        # gym clip, full screen
    cue(41.55, "pack:whoosh_soft", -29)
    cue(41.77, "pack:y_notif", -28)            # chat: 2 kg down
    cue(53.45, "pack:x_cine", -24)              # flare into the testimonial
    cue(53.85, "pack:x_cine", -25, 11.2)        # flare out (output offset)
    cue(56.07, "pack:whoosh_fast", -27)        # before/after cards fly in
    cue(56.5, "pack:x_clickhit", -28)
    cue(58.27, "pack:whoosh_fast", -28)
    cue(58.7, "pack:x_clickhit", -28)
    cue(59.85, "pack:y_ding", -28)
    for i in range(5):
        cue(61.2 + i * 1.36, "pack:y_notif", -30)   # appreciation messages slide into the feed
    cue(68.25, "pack:x_cine", -24)             # flare into CTA
    cue(71.82, "pack:x_boom", -28)             # COACH rises behind her
    cue(71.84, "pack:whoosh_deep", -30)
