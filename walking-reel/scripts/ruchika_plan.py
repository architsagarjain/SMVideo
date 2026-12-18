"""Ruchika case study (case study 3): timeline plan -> src/ruchika/plan.json (output seconds).

No inserted call this time: the reel is her joined take (scripts/prep_ruchika.py) and then the end card.
Subtitle chunks are written by hand (one beat each); [brackets] mark the green key words, a leading * puts
that key word big behind her head.
"""
import json, re

FPS = 30
W = json.load(open('analysis/ruchika/words.json'))
ws = []
for x in W:  # "59 .7" -> "59.7", "9 -9" -> "9-9", "full -time" -> "full-time"
    if ws and ((x['w'].startswith('.') and re.match(r'^\d+$', ws[-1]['w'])) or x['w'].startswith('-')):
        ws[-1] = {'w': ws[-1]['w'] + x['w'], 's': ws[-1]['s'], 'e': x['e']}
    else:
        ws.append(dict(x))
SRC_END = json.load(open('analysis/ruchika/intervals.json'))['frames'] / FPS
S0, G = SRC_END, 0.0
O = lambda t: t
DISP = {'7kgs': '7 kg', '9-9': '9–9'}

CHUNKS = [
    "How did we help [Ruchika],", "a super busy [HR professional],",
    "lose [7kgs]", "and [5 inches] of her waist", "in just [90 days]",
    "without ever hitting the *[gym],",
    "despite [travelling],", "despite [eating out],", "even while enjoying a [drink]", "every now and then?",
    "When [Ruchika] joined us,", "she honestly wasn't [hopeful].",
    "A [9-9 job],", "[back to back] meetings",
    "and *[zero belief]", "that this would work for her.",
    "She didn't even own a [dumbbell].", "We started with [resistance band]", "in her own [room].",
    "And here we are", "in just [90 days],", "[67 kilos]", "down to [59.7 kilos]", "and her waist", "[37 inches]", "down to [32].",
    "The best part,", "the girl who wasn't sure", "she could do it", "went [under 60]", "for the first time in years",
    "and all of this was done", "while working a [full-time HR job],", "[traveling, eating out]", "and enjoying her [favorite foods]", "and [drinks].",
    "So, if you want", "to [transform permanently]", "like Ruchika", "and want this to be", "the *[last time]", "you start a [diet],",
    "just comment or DM", "the word [coach]", "and let's start transforming you", "the right way.",
]
bare = lambda x: re.sub(r'[^\w.]', '', x).lower().strip('.')
chunks, i = [], 0
for c in CHUNKS:
    plain = c.replace('[', '').replace(']', '').replace('*', '')
    toks = plain.split(' ')
    keys, depth, inkey = [], False, False
    for raw in c.split(' '):
        if '*[' in raw: depth = True
        if '[' in raw: inkey = True
        keys.append(inkey)
        if ']' in raw: inkey = False
    times = []
    for tk in toks:
        assert bare(ws[i]['w']) == bare(tk), (tk, ws[i]['w'], c)
        times.append(round(O(ws[i]['s']), 3)); i += 1
    toks = [DISP.get(re.sub(r'[,.?]$', '', tk), tk) for tk in toks]
    chunks.append({'toks': toks, 'times': times, 'keys': keys, 'depth': depth, 'e': round(O(ws[i - 1]['e']), 3)})
assert i == len(ws), (i, len(ws))

wt = lambda n, k=0: chunks[n]['times'][k]
ce = lambda n: chunks[n]['e']
END = round(min(SRC_END, ce(45) + 0.35), 3)
EV = {
    'S0': round(S0, 4), 'G': G, 'END': END, 'FRAMES': round((END + 1.9) * FPS),
    'hook': {'a': 0, 'b': round(wt(2) - 0.12, 3), 'before': wt(0, 3), 'after': wt(1, 2)},
    'ruch': {'a': wt(2), 'b': round(wt(5) - 0.32, 3)},
    'life': {'a': round(wt(6) - 0.05, 3), 'b': round(wt(10) - 0.1, 3), 'p': [wt(6), wt(6, 1), wt(7), wt(8)]},
    'bhav': {'a': wt(10), 'b': round(ce(11) + 0.1, 3)},
    'work': {'a': round(wt(12) - 0.05, 3), 'b': round(wt(14) - 0.05, 3), 'job': wt(12, 1), 'meet': wt(13)},
    'home': {'a': round(wt(16) - 0.05, 3), 'b': round(wt(19) - 0.04, 3), 'db': wt(16, 5), 'band': wt(17, 3), 'room': wt(18, 3)},
    'ba': {'a': round(wt(19) - 0.05, 3), 'b': round(wt(26) - 0.05, 3), 's1': wt(22), 's2': wt(23), 's3': wt(25)},
    'u60': {'a': round(wt(27) - 0.05, 3), 'b': round(wt(31) - 0.12, 3), 'u': wt(29, 1)},
    'life2': {'a': round(wt(31) - 0.05, 3), 'b': round(wt(36) - 0.12, 3), 'job': wt(32, 3), 'trav': wt(33), 'eat': wt(33, 1), 'food': wt(34, 3), 'drinks': wt(35, 1)},
    'coach': {'at': wt(43, 2), 'sub': wt(42)},
}
zoom, s, last = [], 1.0, 0.0
for c in [wt(n) for n in (2, 5, 10, 14, 26, 36, 39, 42)]:
    zoom.append({'a': last, 'b': c, 's': s}); last = c; s = 1.12 if s == 1.0 else 1.0
zoom.append({'a': last, 'b': 999, 's': s})
json.dump({'chunks': chunks, 'test': [], 'ev': EV, 'zoom': zoom}, open('src/ruchika/plan.json', 'w'), indent=1)
print('END', END, 'frames', EV['FRAMES'], 'src', round(SRC_END, 3))
for k, v in EV.items(): print(k, v)
for n, c in enumerate(chunks): print(n, c['times'][0], c['e'], ' '.join(t if not k else f'[{t}]' for t, k in zip(c['toks'], c['keys'])), '(behind)' if c['depth'] else '')
