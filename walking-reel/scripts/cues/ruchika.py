"""Ruchika case study (case study 3): sparse SFX on the main moments only, never two back to back.
No inserted call; output seconds = her joined take, then the end card."""
import json
GFX, BEHIND, PANEL, BROLL = [], [], None, []
ev = json.load(open('src/ruchika/plan.json'))['ev']
END = ev['END']

def cues(cue, rng):
    def at(t, name, g):
        cue(t, name, g)
    at(0.02, "pack:x_boom", -17)                       # hook page
    at(ev['hook']['after'], "pack:y_shutter", -17)     # after photo
    at(ev['ruch']['a'] + 0.05, "pack:x_paper", -18)    # her name tag
    at(8.613, "pack:whoosh_soft", -15)                 # "gym" behind Bhavika's head
    at(ev['life']['a'], "pack:whoosh_fast", -16)       # her photos, full screen
    at(11.44, "pack:y_shutter", -18)                   # eating out
    at(12.56, "pack:y_shutter", -18)                   # a drink
    at(ev['bhav']['a'] + 0.05, "pack:x_paper", -18)    # Bhavika name tag
    at(ev['work']['a'], "pack:whoosh_fast", -16)       # her workday
    at(20.447, "pack:whoosh_soft", -15)                # "zero belief" behind her head
    at(ev['home']['a'], "pack:whoosh_fast", -16)       # dumbbell
    at(24.26, "pack:x_clickhit", -14)                  # DUMBBELL struck out
    at(ev['home']['band'] - 0.1, "pack:y_swoosh", -18) # gym and home cards swing in
    at(26.14, "pack:y_ding", -19)                      # home card lights up
    at(ev['ba']['a'], "pack:whoosh_deep", -16)         # before photo, full screen
    at(ev['ba']['s1'], "pack:x_whip", -15)             # after
    at(ev['ba']['s1'] + 0.75, "pack:y_ding", -18)      # 59.7 kilos
    at(ev['ba']['s2'], "pack:x_whip", -16)             # side before
    at(ev['ba']['s3'], "pack:x_whip", -15)             # side after
    at(ev['ba']['s3'] + 0.6, "pack:y_ding", -18)       # 32
    at(ev['u60']['a'], "pack:whoosh_fast", -16)        # her message
    at(ev['u60']['u'], "pack:y_ding", -17)             # "went under 60 kg" lights up
    at(ev['life2']['a'], "pack:whoosh_fast", -16)      # her photos fly in
    at(ev['life2']['trav'], "pack:whoosh_soft", -17)
    at(56.327, "pack:whoosh_soft", -15)                # "last time" behind her head
    at(ev['coach']['at'] - 0.8, "pack:y_riser", -19)
    at(ev['coach']['at'], "pack:x_boom", -16)
    at(END - 0.1, "pack:whoosh_cine", -13)
    at(END + 0.5, "pack:x_deep", -20)
