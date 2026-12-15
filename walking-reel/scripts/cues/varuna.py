"""Varuna case study (case study 2): sparse SFX on the main moments only. Output timeline: the client's
testimonial (11.53 s, three cuts of her call) plays in a gap at 33.8; the end card lands at 53.296.
Times given to at() are output seconds."""
import json
GFX, BEHIND, PANEL, BROLL = [], [], None, []
S0, G = 33.8, 346 / 30
END, LAST = 53.296, S0 + G + (1247 / 30 - S0)
def src(t): return t if t < S0 else t - G
# the call's audio, frame-exact with the three video cuts (prep_varuna.py TEST)
_T = [(9.40, 147), (17.90, 87), (25.40, 112)]
INSERTS, _lead = [], 0.0
for a, n in _T:
    INSERTS.append((S0, 'footage/cs2/raw/vid_124703.mp4', a, a + n / 30, _lead)); _lead += n / 30
ev = json.load(open('src/varuna/plan.json'))['ev']

def cues(cue, rng):
    def at(t, name, g):
        if t > LAST: cue(src(LAST), name, g, t - LAST)
        elif S0 <= t < S0 + G: cue(S0, name, g, t - S0)   # inside the testimonial gap
        else: cue(src(t), name, g)
    # hook page
    at(0.02, "pack:x_boom", -17)
    at(ev['hook']['after'], "pack:y_shutter", -17)
    at(2.95, "pack:x_clickhit", -14)                 # red strike through "Ozempic"
    at(ev['varuna']['a'] + 0.05, "pack:x_paper", -18)  # her name tag
    # full-screen scenes
    at(7.8, "pack:whoosh_fast", -16)                 # her 24 hours
    at(ev['day']['work'], "pack:y_swoosh", -18)
    at(10.56, "pack:whoosh_fast", -16)               # everything orbits her
    at(ev['todo']['last'], "pack:x_blip", -16)        # "her health" drifts off
    at(13.5, "pack:x_paper", -18)                    # Bhavika name tag
    at(16.727, "pack:whoosh_soft", -15)              # "around it" behind her head
    at(17.41, "pack:whoosh_fast", -16)               # home-cooked network
    at(20.79, "pack:whoosh_fast", -16)               # gym clip
    at(24.9, "pack:whoosh_fast", -16)                # day counter
    at(ev['d15']['kg'], "pack:x_clickhit", -14)      # -2.5 kg
    at(28.7, "pack:whoosh_deep", -16)                # before photo, full screen
    at(29.95, "pack:x_whip", -15)                    # after photo
    at(ev['ba']['kg'], "pack:y_ding", -17)           # 7 kilos
    at(32.04, "pack:whoosh_soft", -15)               # "injections" behind her head
    at(S0 - 0.05, "pack:whoosh_deep", -17)           # into the testimonial
    at(S0 + G - 0.02, "pack:x_whip", -17)            # and out
    at(47.693, "pack:whoosh_soft", -15)              # "natural" behind her head
    # CTA and end card
    at(ev['coach']['at'] - 0.8, "pack:y_riser", -19)
    at(ev['coach']['at'], "pack:x_boom", -16)
    at(END - 0.1, "pack:whoosh_cine", -13)
    at(END + 0.5, "pack:x_deep", -20)
