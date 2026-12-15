"""Varuna case study: timeline plan -> src/varuna/plan.json (output seconds everywhere).

Her joined take (scripts/prep_varuna.py) runs to S0, then the client's call plays for G seconds, then she
finishes. Subtitle chunks are written out by hand below (one beat each); [brackets] mark the key words that land
big in green, a leading * puts that key word big behind her head instead.
"""
import json, re

FPS = 30
W = json.load(open('analysis/varuna/words.json'))
TJ = json.load(open('analysis/varuna/testimonial.json'))
# "2 .5" -> "2.5"
ws = []
for x in W:
    if x['w'].startswith('.') and ws and re.match(r'^\d+$', ws[-1]['w']):
        ws[-1] = {'w': ws[-1]['w'] + x['w'], 's': ws[-1]['s'], 'e': x['e']}
    else:
        ws.append(dict(x))
S0 = 1014 / FPS                          # IMG_4112 starts here ("So if you want results ...")
G = sum(s['n'] for s in TJ['segs']) / FPS  # the call
O = lambda t: t if t < S0 - 1e-6 else t + G
SRC_END = 1247 / FPS

CHUNKS = [
    "That's [Varuna]", "and no, she wasn't on [Ozempic].",
    "She's a mother of [three]", "running her own [business]", "in the [UAE].",
    "When she joined us,", "her days started with [kids]", "and ended with [work].",
    "Her own [health] was always", "the [last] thing on the list.",
    "So we didn't take her [life] away,", "we built the plan *[around it].",
    "[Home cooked] meals,", "the same food that she was preparing", "for her [family]",
    "and [gym] sessions", "that fit between the kids", "and her [meetings].",
    "Just [15 days] in,", "she had already dropped", "[2.5 kilos]", "and here we are,", "in [90 days],", "[7 kilos].",
    "No *[injections],", "no [shortcuts].",
    "So if you want results", "that people can't believe", "are *[natural],", "just comment or DM", "the word [coach]",
    "and let's start your transformation", "the right way.",
]
bare = lambda x: re.sub(r'[^\w.]', '', x).lower().strip('.')
chunks, i = [], 0
for c in CHUNKS:
    plain = c.replace('[', '').replace(']', '').replace('*', '')
    toks = plain.split(' ')
    keys, depth, k, inkey = [], False, 0, False
    for raw in c.split(' '):
        if '*[' in raw: depth = True
        if '[' in raw: inkey = True
        keys.append(inkey)
        if ']' in raw: inkey = False
    times = []
    for tk in toks:
        assert bare(ws[i]['w']) == bare(tk), (tk, ws[i]['w'], c)
        times.append(round(O(ws[i]['s']), 3)); i += 1
    chunks.append({'toks': toks, 'times': times, 'keys': keys, 'depth': depth, 'e': round(O(ws[i - 1]['e']), 3)})
assert i == len(ws), (i, len(ws))

# the client's words, on plain subtitles (times inside the call)
TW = [("You know, I keep telling my friends", 9.52), ("that the workout is very easy", 10.92), ("and I'm leaving the gym in 30 minutes.", 12.0),
      ("According to a lot of people,", 18.02), ("I'm actually using injections.", 19.5),
      ("There have been people coming to my fridge", 25.48), ("to check if I have injections.", 27.52)]
def call_t(src):  # time in the call -> output seconds
    o = S0
    for s in TJ['segs']:
        if s['a'] - 0.2 <= src <= s['b']:
            return round(o + src - s['a'], 3)
        o += s['n'] / FPS
    raise ValueError(src)
test = [{'text': tx, 's': call_t(max(t0, seg['a'] + 0.02 if (seg := next(s for s in TJ['segs'] if s['a'] - 0.2 <= t0 <= s['b'])) else t0))} for tx, t0 in TW]
for j, c in enumerate(test):
    c['e'] = test[j + 1]['s'] if j + 1 < len(test) else round(S0 + G - 0.05, 3)

wt = lambda n, k=0: chunks[n]['times'][k]
END = round(chunks[-1]['e'] + 0.35, 3)  # end card
EV = {
    'S0': round(S0, 4), 'G': round(G, 4), 'END': END, 'FRAMES': round((END + 1.9) * FPS),
    'hook': {'a': 0, 'b': round(wt(2) - 0.12, 3), 'before': wt(0), 'after': wt(0, 1), 'strike': round(chunks[1]['e'] - 0.1, 3)},
    'varuna': {'a': wt(2), 'b': round(chunks[4]['e'] + 0.2, 3), 'three': wt(2, 4), 'biz': wt(3, 3), 'uae': wt(4, 2)},
    'day': {'a': wt(6), 'b': round(chunks[7]['e'] + 0.15, 3), 'kids': wt(6, 4), 'work': wt(7, 3)},
    'todo': {'a': wt(8), 'b': round(chunks[9]['e'] + 0.25, 3), 'last': wt(9, 1)},
    'bhav': {'a': wt(10), 'b': round(chunks[10]['e'] + 0.1, 3)},
    'food': {'a': wt(12), 'b': round(chunks[14]['e'] + 0.1, 3), 'family': wt(14, 2)},
    'gym': {'a': round(wt(15) - 0.05, 3), 'b': round(chunks[17]['e'] + 0.1, 3)},
    'd15': {'a': wt(18), 'b': round(chunks[20]['e'] + 0.15, 3), 'kg': wt(20)},
    'ba': {'a': round(wt(21) - 0.05, 3), 'b': round(chunks[23]['e'] + 0.45, 3), 'p2': wt(21, 2), 'kg': wt(23), 'waist': round(wt(23) + 0.45, 3)},
    'test': {'a': round(S0, 4), 'b': round(S0 + G, 4)},
    'coach': {'at': wt(30, 2), 'sub': wt(29)},
}
# hard-cut punch-ins: alternate framings every couple of chunks, never inside a full-screen moment
zoom, s, last = [], 1.0, 0.0
cuts = [wt(n) for n in (2, 5, 8, 10, 12, 18, 21, 24, 26, 29)]
for c in cuts:
    zoom.append({'a': last, 'b': c, 's': s}); last = c; s = 1.12 if s == 1.0 else 1.0
zoom.append({'a': last, 'b': 999, 's': s})
json.dump({'chunks': chunks, 'test': test, 'ev': EV, 'zoom': zoom}, open('src/varuna/plan.json', 'w'), indent=1)
print('S0', round(S0, 3), 'G', round(G, 3), 'END', END, 'frames', EV['FRAMES'])
for c in chunks: print(c['times'][0], ' '.join(t if not k else f'[{t}]' for t, k in zip(c['toks'], c['keys'])), '(behind)' if c['depth'] else '')
for c in test: print(c['s'], c['e'], c['text'])
