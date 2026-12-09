"""Writes src/priya/v2plan.json: hard-cut punch-in plan (alternating 1.0 / 1.12 every two subtitle chunks, a
new framing on each cut) and forced subtitle sides where a sticker sits on the other side."""
import json
S0, G = 53.62, 11.2
caps = json.load(open('src/priya/captions.json'))
HOOK_END, CALM_FROM = 2.95, 79.4
zoom, k, cur, a = [], 0, 1.0, 0.0
for c in caps:
    s = c['s']
    if s < HOOK_END or (S0 - 0.05 <= s < S0 + G) or s >= CALM_FROM:
        continue
    k += 1
    if k % 2 == 1:  # cut every two chunks
        zoom.append({'a': round(a, 3), 'b': round(s - 0.03, 3), 's': cur})
        a, cur = s - 0.03, (1.12 if cur == 1.0 else 1.0)
zoom.append({'a': round(a, 3), 'b': CALM_FROM, 's': cur})
zoom = [z for z in zoom if z['b'] > z['a']]
side = {}
for c in caps:
    if 18.6 <= c['s'] < 21.4 or 27.1 <= c['s'] < 29.7:
        side[f"{c['s']:.2f}"] = 'L'
json.dump({'zoom': zoom, 'side': side}, open('src/priya/v2plan.json', 'w'), indent=1)
print(len(zoom), 'zoom segments;', sum(1 for z in zoom if z['s'] > 1), 'punched in')
