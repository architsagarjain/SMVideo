"""Varuna case-study prep (case study 2).

Bhavika's 5 portrait iPhone takes (HLG) are joined in script order with the pauses tightened (gaps > 0.35 s
cut, 0.1 s kept either side). Every cut is snapped to whole frames and the audio of each kept piece is taken
with exactly as many samples as its frames, so her voice can never drift from her lips.
Writes:
  analysis/varuna/intervals.json  - the kept pieces (clip, first frame, frame count) for the HDR compositor
  analysis/varuna/words.json      - word timings on the joined timeline (source seconds)
  public/varuna/footage_1080.mp4  - SDR preview of the joined take (tone-mapped from HLG), for stills + matte
  footage/cs2/source.wav          - her joined voice, 48 kHz, frame-exact
plus the client's testimonial cut (public/varuna/testimonial.mp4), the gym clip and the cropped photos.
"""
import json, os, subprocess, glob
import numpy as np
from PIL import Image, ImageOps

R = 'footage/cs2/raw'
FPS, SR = 30, 48000
os.makedirs('public/varuna', exist_ok=True); os.makedirs('analysis/varuna', exist_ok=True)
TMP = 'footage/cs2/parts'; os.makedirs(TMP, exist_ok=True)
TONEMAP = 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p'

def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)

FIX = {'he': 'she'}  # whisper heard "no, he wasn't on Ozempic"
clips = sorted(glob.glob(f'{R}/IMG_*.MOV'))
pieces, words, o = [], [], 0
for ci, f in enumerate(clips):
    w = [x for s in json.load(open(f[:-4] + '.json')) for x in s['words']]
    if ci == 0:
        for x in w:
            if x['w'].strip().lower() in FIX: x['w'] = ' ' + FIX[x['w'].strip().lower()]
    d = dur(f)
    tail = 0.7 if ci == len(clips) - 1 else 0.22
    iv, a = [], max(0.0, w[0]['s'] - 0.08)
    for i in range(len(w) - 1):
        if w[i + 1]['s'] - w[i]['e'] > 0.35:
            iv.append((a, w[i]['e'] + 0.1)); a = w[i + 1]['s'] - 0.1
    iv.append((a, min(d - 0.05, w[-1]['e'] + tail)))
    for a, b in iv:
        f0, n = int(round(a * FPS)), int(round((b - a) * FPS))
        for x in w:
            if a - 0.02 <= x['s'] < b:
                words.append({'w': x['w'].strip(), 's': round(x['s'] - f0 / FPS + o / FPS, 3), 'e': round(min(x['e'], b) - f0 / FPS + o / FPS, 3)})
        pieces.append({'clip': f, 'f0': f0, 'n': n, 'o': o})
        o += n
json.dump({'pieces': pieces, 'frames': o}, open('analysis/varuna/intervals.json', 'w'), indent=1)
json.dump(words, open('analysis/varuna/words.json', 'w'), indent=0)

# SDR preview video + frame-exact audio
vparts, aud = [], []
for i, p in enumerate(pieces):
    out = f'{TMP}/p{i:02d}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{p['f0'] / FPS:.4f}", '-i', p['clip'], '-frames:v', str(p['n']), '-an',
                    '-vf', f'fps={FPS},scale=1080:1920:flags=lanczos,{TONEMAP}', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], check=True)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{p['f0'] / FPS:.4f}", '-i', p['clip'], '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2)
    ns = p['n'] * SR // FPS
    a = np.pad(a[:ns], ((0, max(0, ns - len(a))), (0, 0)))
    fade = int(0.006 * SR)
    a = a.copy(); a[:fade] *= np.linspace(0, 1, fade)[:, None]; a[-fade:] *= np.linspace(1, 0, fade)[:, None]
    vparts.append(out); aud.append(a)
open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in vparts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-c', 'copy', 'public/varuna/footage_1080.mp4'], check=True)
pcm = np.concatenate(aud)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', 'footage/cs2/source.wav'], input=pcm.tobytes(), check=True)
print('joined', o, 'frames =', round(o / FPS, 3), 's |', len(pieces), 'pieces |', len(words), 'words | audio', round(len(pcm) / SR, 3), 's')

# client testimonial: three moments from her call, joined (each cut frame-snapped as above)
TEST = [(9.40, 14.30), (17.90, 20.80), (25.40, 29.12)]
tparts = []
for i, (a, b) in enumerate(TEST):
    out = f'{TMP}/t{i}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-i', f'{R}/vid_124703.mp4', '-frames:v', str(int(round((b - a) * FPS))), '-an',
                    '-vf', f'fps={FPS},scale=960:960:flags=lanczos,eq=brightness=0.03:saturation=1.05', '-c:v', 'libx264', '-crf', '14', out], check=True)
    tparts.append(out)
open(f'{TMP}/tlist.txt', 'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in tparts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/tlist.txt', '-c', 'copy', 'public/varuna/testimonial.mp4'], check=True)
json.dump({'segs': [{'a': a, 'b': b, 'n': int(round((b - a) * FPS))} for a, b in TEST]}, open('analysis/varuna/testimonial.json', 'w'))
# gym clip (portrait after rotation), the dumbbell rows only
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.5', '-i', f'{R}/vid_125253.mp4', '-t', '6', '-an', '-vf', 'fps=30,scale=720:-2:flags=lanczos,eq=brightness=0.04:saturation=1.08',
                '-c:v', 'libx264', '-crf', '14', 'public/varuna/gym.mp4'], check=True)

# photos
def crop(src, box, out, w=None):
    im = ImageOps.exif_transpose(Image.open(f'{R}/{src}')).convert('RGB').crop(box)
    if w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(f'public/varuna/{out}', quality=94)
crop('j1246a.jpeg', (14, 14, 520, 912), 'hook_before.jpg')
crop('j1246a.jpeg', (556, 14, 1078, 900), 'hook_after.jpg')
crop('i02.jpeg', (810, 18, 1583, 1590), 'ba_before.jpg')   # Nov 1
crop('i02.jpeg', (18, 18, 790, 1590), 'ba_after.jpg')      # Jan 14
crop('i02.jpeg', (810, 18, 1583, 1298), 'ba_before_fs.jpg')  # full-screen B-roll: date label cut off
crop('i02.jpeg', (18, 18, 790, 1298), 'ba_after_fs.jpg')
crop('j1246b.jpeg', (22, 34, 448, 459), 'day15.jpg', 852)   # Day 1 | Day 15 (labels kept, caption box cut)
crop('i03.jpeg', (0, 120, 1200, 1500), 'food.jpg')
crop('i07.jpeg', (0, 228, 590, 1090), 'waist.jpg')
print('assets written')
