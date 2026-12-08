"""Cheese ranking reel cues (output = source seconds). User's SFX pack, no music. Clean and light."""
GFX = []
BEHIND = []
PANEL = None
BROLL = []
RANKS = [(2.47, 3.77, 3), (9.03, 9.91, 5), (16.23, 17.51, 6), (23.5, 24.3, 6.5), (31.0, 32.02, 7), (39.53, 40.29, 7.5), (46.23, 47.35, 8)]


def cues(cue, rng):
    for i in range(7):
        cue(0.12 + i * 0.14, "pack:y_bubble", -31)     # packs fan out
    cue(1.62, "pack:x_boom", -27)                       # "wrong" - pack shake + punch-in
    cue(1.62, "pack:hit", -28)
    for start, at, sc in RANKS:
        cue(start - 0.04, "pack:whoosh_fast2", -26)     # card slides in
        cue(at, "pack:x_clickhit", -25)                 # score lands
        if sc >= 7:
            cue(at + 0.03, "pack:y_ding", -29)
        else:
            cue(at + 0.03, "pack:x_blip", -30)
    cue(50.6, "pack:y_riser", -30, -0.4)                # build into the winner
    cue(51.23, "pack:whoosh_fast2", -25)
    cue(51.91, "pack:x_boom", -27)                      # 10 / 10
    cue(51.93, "pack:y_success", -27)
    cue(58.61, "pack:y_ding", -26)                      # clear winner
    cue(58.63, "pack:y_crowd", -32)
    cue(61.33, "pack:hit", -30)                         # punch-in on "send this reel"
    cue(62.37, "pack:y_notif", -27)                     # DMs
