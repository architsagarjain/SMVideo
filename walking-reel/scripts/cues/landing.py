"""Landing-page video SFX, generated from src/landing/plan.json (output seconds).
Every graphic gets its sound (whoosh + hit into a full-screen graphic, a soft whip back to her, a bubble per
pill, a blip per bullet, a shutter per photo, ding / cash on the numbers, boom on big statements), every
highlighted subtitle word gets a blip, and hard cuts get a quiet swoosh - but no two sounds land on top of
each other (low-priority sounds are dropped within 0.6 s of another)."""
import json
GFX, BEHIND, PANEL, BROLL = [], [], None, []
P = json.load(open('src/landing/plan.json'))
S0, G, SRC = P['S0'], P['G'], P['srcDur']
TS = [e for e in P['events'] if e['kind'] == 'testimonial'][0]
# the client's call audio, at the voice level, in the testimonial gap
INSERTS = [(S0, 'footage/landing/raw/6.mp4', s['from'], s['from'] + s['dur'], s['at'] - S0) for s in TS['segs']]
# light background music under her voice: "Wholesome" by Kevin MacLeod (incompetech.com), CC BY 4.0
MUSIC = ('music/wholesome_kevin_macleod.mp3', 0.0, -4)
FULL = ('stats', 'bullets', 'ba', 'client2', 'testimonial', 'price', 'hero', 'certs', 'foods', 'endcard', 'clip')


def cues(cue, rng):
    used = []

    def at(t, name, g, low=False, gap=0.6):
        if low and any(abs(t - u) < gap for u in used): return
        if t < S0: cue(t, name, g)
        elif t < S0 + G: cue(S0, name, g, t - S0)
        elif t < SRC + G: cue(t - G, name, g)
        else: cue(SRC, name, g, t - SRC - G)
        used.append(t)

    alt = [0]
    def pick(a, b):
        alt[0] += 1
        return a if alt[0] % 2 else b

    ev = P['events']
    at(0.0, 'pack:x_boom', -18)
    for n, e in enumerate(ev):
        k, a, b = e['kind'], e['a'], e['b']
        nxt = ev[n + 1]['a'] if n + 1 < len(ev) else 1e9
        if k in FULL and k != 'endcard':
            at(a, 'pack:whoosh_fast', -15)
            at(a + 0.02, 'pack:x_clickhit', -17)
            if nxt - b > 0.3: at(b, 'pack:x_whip', -21)
        if k == 'nametag': at(a, 'pack:whoosh_soft', -15)
        if k in ('chips', 'photo'):
            for it in e.get('items', []) + e.get('pills', []):
                at(it['at'], pick('pack:y_bubble', 'pack:x_blip'), -15)
        if k in ('photo', 'feature'): at(a, 'pack:y_shutter', -15)
        if k == 'photo' and e.get('full'):
            at(a - 0.02, 'pack:whoosh_fast', -15)
            if nxt - b > 0.3: at(b, 'pack:x_whip', -21)
        if k == 'bullets':
            for it in e['items']: at(it['at'], 'pack:x_blip', -14)
        if k == 'steps':
            for it in e['items']: at(it['at'], pick('pack:y_bubble', 'pack:x_blip'), -15)
        if k == 'stats':
            for it in e['items']: at(it['at'] + 0.9, 'pack:y_ding', -14)
            at(e['items'][1]['at'] - 0.2, 'pack:whoosh_soft', -15)   # the globe flies past into the network
        if k == 'ba':
            at(a + 0.3, 'pack:y_shutter', -16)
            at(e['at1'] + 0.5, 'pack:y_ding', -13)
        if k == 'client2':
            at(a + 0.6, 'pack:whoosh_soft', -16)   # the graph starts to draw
            at(e['at1'] + 0.5, 'pack:y_ding', -13)
        if k == 'testimonial': at(a + 0.4, 'pack:y_notif', -16)
        if k == 'wa': at(a + 0.05, 'pack:y_bubble', -14)   # WhatsApp logo pops in
        if k == 'price':
            at(e['priceAt'], 'pack:x_boom', -17)
            at(e['priceAt'] + 0.05, 'pack:y_cash', -14)
        if k == 'hero': at(e['bigAt'], 'pack:x_boom', -18)
        if k == 'certs':
            for it in e['items']: at(it['at'], 'pack:whoosh_soft', -16)   # each certificate slides to the front
        if k == 'foods':
            for it in e['items']: at(it['at'], 'pack:y_bubble', -14)
        if k == 'chats':
            at(a, 'pack:y_bubble', -15)
            for it in e['items']: at(it['at'], 'pack:y_notif', -16)
        if k == 'offer':
            at(e['at'], 'pack:whoosh_soft', -15)
            at(e['priceAt'], 'pack:y_cash', -14)
        if k == 'cta':
            at(e['steps'][0]['at'] - 0.02, 'pack:x_clickhit', -14)
        if k == 'endcard':
            at(a, 'pack:x_whip', -14)
            at(a + 0.5, 'pack:x_boom', -16)
            at(a + 1.0, 'pack:y_success', -13)

    # the big words behind her head land with a deep hit
    for c in P['caps']:
        if c.get('pos') == 'depth': at(c['w'][c['key'][0]]['at'], 'pack:whoosh_soft', -14)
    # highlighted subtitle words (not while the subtitles are hidden)
    hidden = [(e['a'], e['b']) for e in ev if e['hide']]
    # no green key word on screen: the opening lines (name tag instead) and the client 1 photo (plain subtitles)
    hidden += [(e['a'] - 1.0, e['b']) for e in ev if e['kind'] == 'nametag' or (e['kind'] == 'photo' and e.get('full'))]
    # plain subtitles on the testimonial and the ₹99 screen
    hidden += [(e['a'], e['b']) for e in ev if e['kind'] in ('testimonial', 'price')]
    for c in P['caps']:
        if not c['key']: continue
        t = c['w'][c['key'][0]]['at']
        if any(x - 0.05 <= t <= y for x, y in hidden): continue
        at(t, pick('pack:x_blip', 'pack:y_key'), -16, low=True)
    # hard cuts between framings
    for z in P['zoom'][1:]:
        at(z['a'], 'pack:y_swoosh', -23, low=True)
