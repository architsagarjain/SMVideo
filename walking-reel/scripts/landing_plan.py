"""Landing-page video (16:9): timeline in the style of the reference reel, in PeakX green.

Writes src/landing/plan.json (captions, graphics events, camera cuts, all in OUTPUT seconds) and
src/landing/timemap.json (for scripts/series_audio.py). Her joined takes run in script order
(scripts/prep_landing.py); a client testimonial is inserted after the transformations, and an end card
follows her last line.

Usage: python3 scripts/landing_plan.py
"""
import json, re

FPS = 30
SRC_DUR = 8913 / FPS                     # joined footage (prep_landing.py)
S0 = 66.70                               # testimonial goes in here (pause after "everyday responsibilities.")
TEST_SEGS = [(9.62, 15.50), (17.35, 20.75)]   # client call: "I keep telling my friends ..." / "... using injections."
LEAD, JOIN, TAIL = 0.30, 0.15, 0.47
G = round(LEAD + sum(b - a for a, b in TEST_SEGS) + JOIN * (len(TEST_SEGS) - 1) + TAIL, 2)
END_CARD = 3.2
OUT_DUR = SRC_DUR + G + END_CARD
FRAMES = round(OUT_DUR * FPS)


def O(t):
    return t if t < S0 else t + G


words = json.load(open('analysis/landing/words.json'))

# --- transcript fixes (index -> text; None drops the word, '+' merges into the previous word) ---------------
FIX = {3: 'Agarwal,', 9: 'PeakX.', 29: '500+', 30: None, 236: 'one-on-one', 237: None, 238: None,
       244: '₹99.', 245: None, 255: 'PeakX', 280: 'one-on-one', 281: None, 282: None, 303: 'national-level', 304: None,
       411: 'PeakX.', 531: 'check-ins', 532: None, 561: '24/7', 562: None, 563: None, 629: 'latest', 630: None,
       754: 'just', 766: 'dieted', 767: None, 828: 'PeakX.', 848: 'one-on-one', 849: None, 850: None,
       856: '₹99.', 857: None, 906: 'meet', 907: None, 53: 'favourite', 452: 'personalised'}
toks = []
for i, w in enumerate(words):
    txt = FIX.get(i, w['w'])
    if txt is None:
        toks[-1]['e'] = w['e']
        continue
    toks.append({'i': i, 'w': txt, 's': w['s'], 'e': w['e']})

KEYS = ['bhavika agarwal', 'head coach', 'peakx', 'certified fitness coach', 'nutrition and fitness', 'nasm', '500+', 'clients',
        '1 lakh', 'favourite foods', 'life on hold', 'demanding jobs', 'sounds like you', 'around your life', 'struggle with',
        'very different', 'cabin crew', 'kitchen', 'three months', '72', '66', 'mother of three', 'own business', '85', '79',
        'lifestyle', 'individual results', 'guarantee', 'circumstances', 'super simple', 'one-on-one call', '₹99', '30 days',
        'planner', 'shredding guide', 'your goals', 'challenges', 'right fit', 'badminton', 'third time', 'step away',
        'bed rest', '15 kilos', 'mental health', '2022', 'instagram', 'accountable', 'reaching out', 'study', 'certified',
        'navigate', 'what happens', 'understand you', 'goals', 'movement patterns', 'consistency', 'personalised training',
        'home workout', 'gym workout', 'preference', 'cardio guidance', 'meal plan', 'flexibility', 'rice', 'roti',
        'friends and family', 'practical choices', 'alone', 'weekly progress', 'action plan', 'coming weeks', '24/7',
        'any questions', 'point of time', 'workout videos', 'correct manner', 'fancy supplements', 'complicated',
        'blood work', 'recommending the supplements', 'easy as possible', 'burden', 'long run', 'stick', 'sustainable plan',
        'month or two', 'scale', 'busy working women', 'lose fat', 'build strength', 'confident', 'their lives', 'dieted',
        'consistent', 'schedule', 'extreme plan', 'realistic', 'right guidance', 'move forward', 'explore', 'right for you',
        'current routine', 'coaching program', 'everything', 'button below', 'book the call', 'best suited', 'super excited',
        'on the call', 'fitness journeys', 'getting started', 'work for you', 'little about me',
        'national-level']
bare = lambda x: re.sub(r"[^\w₹+/'-]", '', x).lower()

# --- captions: short chunks (break at punctuation, long pauses, 5 words, 2.4 s) ---------------------------
chunks, cur = [], []
def spans_key(a, b):
    """True when words a and b sit inside one highlighted phrase (don't split them)."""
    for k in KEYS:
        kw = k.split(' ')
        for j in range(len(kw) - 1):
            if bare(a['w']) == kw[j] and bare(b['w']) == kw[j + 1]: return True
    return False
for k, t in enumerate(toks):
    if cur:
        gap = t['s'] - cur[-1]['e'] > 0.5
        long = len(cur) >= 6 or t['e'] - cur[0]['s'] > 2.8
        if gap or (long and not (spans_key(cur[-1], t) and len(cur) < 8)):
            chunks.append(cur); cur = []
    cur.append(t)
    if t['w'][-1] in '.?!' or (t['w'][-1] == ',' and len(cur) >= 3):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
# no one-word chunk on its own: fold it into the previous chunk when close
merged = []
for c in chunks:
    if merged and len(c) == 1 and c[0]['s'] - merged[-1][-1]['e'] < 0.45 and len(merged[-1]) < 7:
        merged[-1] = merged[-1] + c
    else:
        merged.append(c)
chunks = merged


def mark(c):
    b = [bare(t['w']) for t in c]
    best = None
    for k in KEYS:
        kw = k.split(' ')
        for j in range(len(b) - len(kw) + 1):
            if b[j:j + len(kw)] == kw:
                sc = (bool(re.match(r'^[₹\d]', kw[0])), len(kw), -j)
                if best is None or sc > best[2]: best = (j, j + len(kw), sc)
    if best is None:
        nums = [j for j, x in enumerate(b) if re.match(r'^[₹\d]', x)]
        if nums: best = (nums[0], nums[0] + 1)
    return best[:2] if best else None


caps = []
for n, c in enumerate(chunks):
    key = mark(c)
    nxt = O(chunks[n + 1][0]['s']) - 0.04 if n + 1 < len(chunks) else O(c[-1]['e']) + 0.8
    caps.append({'s': round(O(c[0]['s']) - 0.04, 3), 'e': round(min(nxt, O(c[-1]['e']) + 0.9), 3),
                 'w': [{'t': t['w'].rstrip(',.') if t['w'][-1] in ',.' else t['w'], 'at': round(O(t['s']), 3)} for t in c],
                 'key': list(key) if key else None})

# the client's words during the testimonial
tw = [x for s in json.load(open('footage/landing/raw/6.json')) for x in s['words']]
t_out, tcaps = S0 + LEAD, []
for a, b in TEST_SEGS:
    ws = [x for x in tw if a - 0.05 <= x['s'] < b]
    for j in range(0, len(ws), 4):
        grp = ws[j:j + 4]
        tcaps.append({'s': round(t_out + grp[0]['s'] - a - 0.04, 3), 'e': round(t_out + grp[-1]['e'] - a + 0.25, 3),
                      'w': [{'t': x['w'].strip().rstrip(',.'), 'at': round(t_out + x['s'] - a, 3)} for x in grp], 'key': None})
    t_out += b - a + JOIN
for c in tcaps:
    b = [bare(x['t']) for x in c['w']]
    for k in (['30', 'minutes'], ['very', 'easy'], ['injections'], ['stare']):
        for j in range(len(b) - len(k) + 1):
            if b[j:j + len(k)] == k: c['key'] = [j, j + len(k)]
for i in range(len(tcaps) - 1):
    tcaps[i]['e'] = min(tcaps[i]['e'], tcaps[i + 1]['s'] - 0.02)
caps += tcaps
caps.sort(key=lambda c: c['s'])

W = lambda i: round(O(next(t['s'] for t in toks if t['i'] >= i)), 3)   # output time of word i
B = lambda i: round(O(next(t['s'] for t in toks if t['i'] >= i)) - 0.06, 3)  # just before word i

# --- graphics events (output seconds). kind decides the component; hide=True hides the subtitles --------------
EV = []
def ev(kind, a, b, hide=False, **kw):
    EV.append(dict(kind=kind, a=round(a, 3), b=round(b, 3), hide=hide, **kw))

ev('nametag', W(2), B(10), name='Bhavika Agarwal', role='Founder & Head Coach, PeakX')
ev('chips', W(12), B(27), side='right', items=[
    {'at': W(12), 'icon': 'gradcap', 'text': 'Certified coach'}, {'at': W(19), 'icon': 'salad', 'text': 'Nutrition'},
    {'at': W(21), 'icon': 'lifting', 'text': 'Fitness'}, {'at': W(23), 'icon': 'medal', 'text': 'NASM'},
    {'at': W(24), 'icon': 'medal', 'text': 'ISSA'}, {'at': W(26), 'icon': 'medal', 'text': 'INFS'}])
ev('stats', B(27), B(40), hide=True, items=[
    {'at': W(29), 'icon': 'woman', 'from': 0, 'to': 500, 'suffix': '+', 'label': 'clients coached'},
    {'at': W(37), 'icon': 'hug', 'from': 0, 'to': 1, 'suffix': ' lakh+', 'label': 'women in the community'}])
ev('chips', W(46), B(61), side='right', items=[
    {'at': W(46), 'icon': 'target', 'text': 'Your fitness goals'}, {'at': W(53), 'icon': 'pizza', 'text': 'Favourite foods stay'},
    {'at': W(58), 'icon': 'pause', 'text': 'Life never on hold'}])
ev('bullets', B(61), B(81), hide=True, title='Most of the women I work with have', items=[
    {'at': W(69), 'icon': 'briefcase', 'text': 'Demanding jobs'}, {'at': W(71), 'icon': 'house', 'text': 'Family responsibilities'},
    {'at': W(73), 'icon': 'plane', 'text': 'Frequent travel'}, {'at': W(76), 'icon': 'clock', 'text': 'Almost no time for themselves'}])
ev('photo', W(120), B(139), side='right', img='priya_crew', tag='Client 1', role='Cabin crew', pills=[
    {'at': W(129), 'icon': 'plane', 'text': 'Flying out frequently'}, {'at': W(134), 'icon': 'cross', 'text': 'No access to a kitchen'}])
ev('ba', B(139), B(152), hide=True, before='priya_before', after='priya_after', w0=72, w1=66, at0=W(146), at1=W(150),
   note='in about 3 months', noteAt=W(141), who='Client 1 · Cabin crew')
ev('client2', B(152), B(175), hide=True, w0=85, w1=79, at0=W(167), at1=W(170), note='in 3 months', noteAt=W(173), items=[
    {'at': W(157), 'icon': 'woman', 'text': 'Mother of three'}, {'at': W(161), 'icon': 'briefcase', 'text': 'Runs her own business'}])
ev('testimonial', S0, S0 + G, hide=False, segs=[{'at': S0 + LEAD, 'from': TEST_SEGS[0][0], 'dur': round(TEST_SEGS[0][1] - TEST_SEGS[0][0], 3)},
    {'at': round(S0 + LEAD + TEST_SEGS[0][1] - TEST_SEGS[0][0] + JOIN, 3), 'from': TEST_SEGS[1][0], 'dur': round(TEST_SEGS[1][1] - TEST_SEGS[1][0], 3)}])
ev('price', B(232), B(246), hide=True, small='One-on-one call with me', at=W(239), priceAt=W(244))
ev('chips', W(249), B(262), side='left', stack=True, items=[
    {'at': W(249), 'icon': 'calendar', 'text': '30 days free access'}, {'at': W(255), 'icon': 'chart', 'text': 'PeakX Planner'},
    {'at': W(259), 'icon': 'book', 'text': "Women's Shredding Guide"}])
ev('bullets', B(262), B(292), hide=True, title='The call is a chance to', items=[
    {'at': W(268), 'icon': 'target', 'text': 'Talk through your goals'}, {'at': W(272), 'icon': 'bulb', 'text': 'Understand your challenges'},
    {'at': W(275), 'icon': 'speech', 'text': 'Ask questions'}, {'at': W(278), 'icon': 'check', 'text': 'See if one-on-one coaching fits'}])
ev('clip', B(300), B(312), src='badminton.mp4', credit='Footage: Badminton klub Ljubljana, CC BY 3.0')
ev('chips', W(308), B(325), side='right', stack=True, items=[
    {'at': W(308), 'icon': 'leg', 'text': 'Dislocated knee, 3 times'}, {'at': W(316), 'icon': 'hospital', 'text': 'Told to step away'}])
ev('chips', W(328), B(347), side='left', stack=True, items=[
    {'at': W(328), 'icon': 'bed', 'text': 'Months of bed rest'}, {'at': W(336), 'icon': 'scale', 'text': '+15 kg of fat'},
    {'at': W(345), 'icon': 'brain', 'text': 'Mental health struggles'}])
ev('hero', B(347), B(360), hide=True, icon='mobile', small='In', big='2022', sub='I started documenting my journey', photo='gym',
   smallAt=W(347), bigAt=W(348), subAt=W(351))
ev('steps', W(363), B(387), side='right', items=[
    {'at': W(363), 'icon': 'speech', 'text': 'Women reached out'}, {'at': W(378), 'icon': 'books', 'text': 'Studied'},
    {'at': W(381), 'icon': 'gradcap', 'text': 'Got certified'}, {'at': W(384), 'icon': 'lifting', 'text': 'Started coaching'}])
ev('certs', B(387), B(396), hide=True, title='My certifications', items=[
    {'at': W(388) + 0.1, 'img': 'cert1'}, {'at': W(390), 'img': 'cert3'}, {'at': W(391), 'img': 'cert5'},
    {'at': W(392), 'img': 'cert2'}, {'at': W(393), 'img': 'cert4'}])
ev('feature', W(396), B(412), side='left', img='timessquare', line1='Featured in', line2='Times Square, New York')
ev('bullets', B(421), B(444), hide=True, title='We first understand you', items=[
    {'at': W(426), 'icon': 'target', 'text': 'Your goals'}, {'at': W(428), 'icon': 'plate', 'text': 'Your eating patterns'},
    {'at': W(431), 'icon': 'running', 'text': 'Your movement patterns'}, {'at': W(434), 'icon': 'anxious', 'text': 'Your challenges'},
    {'at': W(437), 'icon': 'hourglass', 'text': 'What made consistency hard'}])
ev('chips', W(452), B(480), side='right', grid=True, title='Your personalised programme', items=[
    {'at': W(459), 'icon': 'house', 'text': 'Home workout'}, {'at': W(463), 'icon': 'lifting', 'text': 'Gym workout'},
    {'at': W(469), 'icon': 'running', 'text': 'Cardio guidance'}, {'at': W(471), 'icon': 'plate', 'text': 'Meal plan'},
    {'at': W(473), 'icon': 'swap', 'text': 'Food alternatives'}])
ev('foods', B(480), B(500), hide=True, title='Still on the menu', items=[
    {'at': W(490), 'icon': 'rice', 'text': 'Rice'}, {'at': W(491), 'icon': 'flatbread', 'text': 'Roti'},
    {'at': W(493), 'icon': 'pizza', 'text': 'Meals out with friends and family'}])
ev('chips', W(529), B(557), side='right', stack=True, items=[
    {'at': W(529), 'icon': 'calendar', 'text': 'Weekly progress check-ins'}, {'at': W(545), 'icon': 'clipboard', 'text': 'Action plan for the coming weeks'}])
ev('chats', W(557), B(582), side='left', pill={'icon': 'speech', 'text': '24/7 WhatsApp support'}, items=[
    {'at': W(564), 'img': 'chat1'}, {'at': W(571), 'img': 'chat3'}, {'at': W(578), 'img': 'chat2'}])
ev('photo', W(584), B(606), side='right', img='gym', tag='Form check', role='on your workout videos', pills=[
    {'at': W(587), 'icon': 'videocam', 'text': 'Send your workout videos'}, {'at': W(592), 'icon': 'check', 'text': 'Reviewed for correct form'}])
ev('hero', B(606), B(624), hide=True, icon='pill', cross=True, small='No unnecessary or', big='fancy supplements', sub='just to look complicated',
   smallAt=W(611), bigAt=W(615), subAt=W(617))
ev('chips', W(631), B(646), side='left', stack=True, items=[
    {'at': W(631), 'icon': 'blood', 'text': 'Latest blood work'}, {'at': W(643), 'icon': 'pill', 'text': 'Supplements only if needed'}])
ev('chips', W(726), B(733), side='right', stack=True, items=[{'at': W(728), 'icon': 'scale', 'text': 'Not just a number on the scale', 'cross': True}])
ev('chips', W(739), B(764), side='right', stack=True, title='Made for busy working women', items=[
    {'at': W(745), 'icon': 'fire', 'text': 'Lose fat'}, {'at': W(747), 'icon': 'biceps', 'text': 'Build strength'},
    {'at': W(750), 'icon': 'sparkles', 'text': 'Feel more confident'}])
ev('bullets', B(764), B(800), hide=True, title='Maybe you', items=[
    {'at': W(765), 'icon': 'salad', 'text': "Have dieted before"}, {'at': W(770), 'icon': 'lifting', 'text': "Worked out, but couldn't stay consistent"},
    {'at': W(779), 'icon': 'clock', 'text': "Know what to do, but can't fit it in"}])
ev('hero', B(800), B(806), hide=True, icon='cross', small="You don't need another", big='extreme plan', smallAt=W(800), bigAt=W(803))
ev('chips', W(806), B(821), side='right', stack=True, items=[
    {'at': W(811), 'icon': 'check', 'text': 'Something realistic'}, {'at': W(814), 'icon': 'target', 'text': 'The right guidance'}])
ev('offer', W(844), B(858), side='right', at=W(846), priceAt=W(856))
ev('bullets', B(858), B(882), hide=True, title='On our call', items=[
    {'at': W(864), 'icon': 'calendar', 'text': 'Your current routine'}, {'at': W(866), 'icon': 'target', 'text': 'Your goals'},
    {'at': W(868), 'icon': 'anxious', 'text': 'Your challenges'}, {'at': W(875), 'icon': 'clipboard', 'text': 'How the coaching programme works'}])
ev('cta', W(882), B(902), hide=True, steps=[
    {'at': W(885), 'text': 'Click the button below'}, {'at': W(889), 'text': 'Book the call'}, {'at': W(893), 'text': 'Choose a time that suits you'}])
ev('endcard', SRC_DUR + G - 0.1, OUT_DUR, hide=True)

# --- camera: hard cuts between a normal and a tighter framing (never under a full-screen graphic) ----------
FULL = [(e['a'], e['b']) for e in EV if e['kind'] in ('stats', 'bullets', 'ba', 'client2', 'testimonial', 'price', 'hero', 'certs', 'foods', 'endcard', 'clip')]
inful = lambda t: any(a - 0.05 <= t <= b + 0.05 for a, b in FULL)
cuts, last, s = [0.0], 0.0, 1.0
zoom = []
sent_starts = [O(chunks[n][0]['s']) for n in range(1, len(chunks)) if chunks[n - 1][-1]['w'][-1] in '.?!']
after_full = [b for a, b in FULL]
for t in sorted(set(sent_starts + after_full)):
    if inful(t) or t - last < 5.5: continue
    zoom.append({'a': round(last, 3), 'b': round(t, 3), 's': s}); last = t; s = 1.14 if s == 1.0 else 1.0
zoom.append({'a': round(last, 3), 'b': round(OUT_DUR, 3), 's': s})

busy = [(e['a'] - 0.3, e['b'] + 0.4) for e in EV if e['kind'] not in ('chips', 'nametag')]
last_depth = -99
for c in caps:
    c['pos'] = 'chest'
    k = c['key']
    if not k or c['s'] < 3: continue
    ktxt = ' '.join(w['t'] for w in c['w'][k[0]:k[1]])
    if not 6 <= len(ktxt) <= 15 or k[1] - k[0] > 2 or k[0] > 4 or len(c['w']) - k[1] > 2: continue
    if any(a < c['e'] and c['s'] < b for a, b in busy): continue
    if c['s'] - last_depth < 7: continue
    c['pos'] = 'depth'; last_depth = c['s']

plan = {'fps': FPS, 'frames': FRAMES, 'dur': round(OUT_DUR, 3), 'srcDur': round(SRC_DUR, 3), 'S0': S0, 'G': G,
        'caps': caps, 'events': EV, 'zoom': zoom, 'origin': [960, 420]}
json.dump(plan, open('src/landing/plan.json', 'w'), indent=1, ensure_ascii=False)
json.dump({'fps': FPS, 'speed': 1.0, 'segs': [{'s0': 0.0, 's1': S0, 'o0': 0.0}, {'s0': S0, 's1': SRC_DUR, 'o0': S0 + G}],
           'dur': OUT_DUR, 'frames': FRAMES}, open('src/landing/timemap.json', 'w'))
print('frames', FRAMES, 'dur', round(OUT_DUR, 2), 'gap', G, 'caps', len(caps), 'events', len(EV), 'cuts', len(zoom))
