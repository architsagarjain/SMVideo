"""Priya case study v2 (Moxie-style): louder SFX on every highlighted word, the hook page, the photo carousel,
stickers, hard-cut punch-ins and the end card. Output timeline: 11.2 s testimonial gap at 53.62, end card at 85.42.
Times passed to cue() are source seconds; `src()` maps output seconds back."""
import json, re
GFX, BEHIND, PANEL, BROLL = [], [], None, []
INSERTS = [(53.6, 'footage/batch6/raw/IMG_0579.MP4', 1.6, 12.8, 0.02)]
S0, G = 53.62, 11.2
def src(t): return t if t < S0 else t - G
def O(t): return t if t < S0 else t + G

# --- highlighted words, same rules as src/priya/V2.tsx CHUNKS ---------------------------------------------
KEYW = ['kitchen', 'routine', 'flights', 'waist', 'layovers', 'meal', 'hotel', 'country', 'airport', 'gym', 'sugar', 'full', 'abs', 'mirror', 'coach', 'craved', 'sweet', 'restricting', 'impossible']
UNITS = ['inches', 'days', 'years', 'kilos', 'weeks']
bare = lambda x: re.sub(r'[^\w]', '', x).lower()
isnum = lambda x: bool(re.match(r'^\d', bare(x))) or bare(x) in ('two', 'six', 'ten')
caps = json.load(open('src/priya/captions.json'))
words = json.load(open('src/priya/words.json'))
TEST = (S0, S0 + G)
HOOK_END, END = 2.95, 85.42
def chunks():
    for c in caps:
        toks = c['text'].split(' ')
        test = TEST[0] - 0.05 <= c['s'] < TEST[1]
        ws = [] if test else [w for w in words if c['s'] - 0.12 <= O(w['s']) < c['e'] - 0.02]
        times = [O(ws[i]['s']) if len(ws) == len(toks) else c['s'] + (c['e'] - c['s']) * i / len(toks) for i in range(len(toks))]
        keys = [bare(tk) in KEYW or isnum(tk) or (bare(tk) in UNITS and i > 0 and isnum(toks[i - 1])) for i, tk in enumerate(toks)]
        yield c, toks, times, keys, test
CH = list(chunks())
HOOK = [(tk, at) for c, toks, times, keys, test in CH[:2] for tk, at in zip(toks, times)]
KEYS = [(at, tk) for c, toks, times, keys, test in CH[2:] if not test for tk, at, k in zip(toks, times, keys) if k and at < END]
plan = json.load(open('src/priya/v2plan.json'))
CUTS = [z['a'] for z in plan['zoom'][1:]]

def cues(cue, rng):
    used = []
    LAST = O(74.16)  # last mapped output time; later cues (end card) ride on an output offset from it
    def at(t_out, name, g, off=0.0):
        if t_out > LAST: cue(src(LAST), name, g, off + t_out - LAST)
        else: cue(src(t_out), name, g, off)
        used.append(t_out)
    # hook: a hit as the page slams in, a key tap per word, camera shutter + whoosh as each photo pops
    at(0.57, "pack:x_boom", -17)                       # the video starts as she starts speaking (first 17 frames trimmed)
    at(0.57, "pack:x_clickhit", -14)
    for tk, t in HOOK[1:]:
        if bare(tk) not in ('cabin', 'kitchen'):  # those two get the photo sounds instead
            at(t, "pack:y_key", -17)
    for w in ('cabin', 'kitchen'):
        t = next(t for tk, t in HOOK if bare(tk) == w)
        at(t, "pack:whoosh_fast", -16); at(t + 0.02, "pack:y_shutter", -17)
    at(2.74, "pack:x_whip", -17)                      # the page slides up off her
    # photo carousel: a whoosh each time the strip moves on
    for t in (10.5, 12.74, 14.66, 16.11):
        at(t, "pack:whoosh_fast", -16)
    at(18.69, "pack:y_swoosh", -18)
    # stickers: paper slap + pen
    at(18.77, "pack:x_paper", -18); at(18.8, "pack:x_clickhit", -16)
    at(27.21, "pack:x_paper", -18); at(27.24, "pack:y_swoosh", -17)
    # gym clip, chats, before/after, wall (from v1, louder)
    at(O(37.87), "pack:whoosh_fast", -16); at(O(41.55), "pack:whoosh_soft", -19)
    at(O(41.77), "pack:y_notif", -16)
    at(O(53.84), "pack:y_notif", -16)
    at(S0 - 0.05, "pack:whoosh_deep", -17)            # into the testimonial
    at(S0 + G - 0.02, "pack:x_whip", -17)             # and out
    at(O(56.07), "pack:whoosh_fast", -16); at(O(56.5), "pack:x_clickhit", -15)
    at(O(58.27), "pack:whoosh_fast", -16); at(O(58.7), "pack:x_clickhit", -15)
    at(O(59.85), "pack:y_ding", -17)
    for i in range(5):
        at(O(61.2) + i * 1.36, "pack:y_notif", -18)
    # CTA: riser into "comment ... coach", a big hit when COACH rises behind her
    at(O(69.75), "pack:y_riser", -19)
    at(O(70.54), "pack:x_clickhit", -14)
    at(O(71.82), "pack:x_boom", -16); at(O(71.84), "pack:whoosh_deep", -16); at(O(71.82), "pack:hit", -17)
    # end card: slash whip, logo hit, button ding
    at(END - 0.05, "pack:x_whip", -11)
    at(END + 0.45, "pack:x_boom", -12)
    at(END + 0.5, "pack:y_success", -11)
    # every highlighted word: a punchy blip (numbers get a harder click), unless another sound is right there
    WALLW = (O(61.0) - 0.1, O(68.2) + 0.3)  # message wall: only the message sounds
    inwall = lambda t: WALLW[0] <= t <= WALLW[1]
    for t, tk in KEYS:
        if inwall(t) or any(abs(t - u) < 0.45 for u in used):
            continue
        at(t, "pack:x_clickhit" if isnum(tk) or bare(tk) in UNITS else "pack:x_blip", -14)
    # soft swoosh on each hard-cut punch-in, when nothing else is playing
    for t in CUTS:
        if not any(abs(t - u) < 0.6 for u in used) and not (TEST[0] <= t < TEST[1]) and not inwall(t):
            at(t, "pack:y_swoosh", -23)
