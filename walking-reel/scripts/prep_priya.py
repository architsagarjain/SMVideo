"""Priya case-study prep: join the 7 portrait iPhone clips into one 1080x1920 30 fps take with the pauses
tightened (gaps > 0.35 s cut down to ~0.2 s), a light brightening (her original look, a touch brighter),
and a word list re-timed to the joined take.  Writes public/priya/footage_1080.mp4, footage/batch6/source.wav,
analysis/priya/words.json."""
import json, os, subprocess, glob
R = 'footage/batch6/raw'
os.makedirs('public/priya', exist_ok=True); os.makedirs('analysis/priya', exist_ok=True)
TMP = 'footage/batch6/parts'; os.makedirs(TMP, exist_ok=True)
VF = 'fps=30,scale=1080:1920:flags=lanczos,eq=gamma=1.1:saturation=1.08,format=yuv420p'
clips = sorted(glob.glob(f'{R}/IMG_41*.MOV'))
parts, words, o = [], [], 0.0
for ci, f in enumerate(clips):
    w = [x for s in json.load(open(f[:-4] + '.json')) for x in s['words']]
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    tail = 0.7 if ci == len(clips) - 1 else 0.22
    # keep-intervals: split at pauses > 0.35 s, keep 0.1 s either side of the cut
    iv, a = [], max(0.0, w[0]['s'] - 0.08)
    for i in range(len(w) - 1):
        g = w[i + 1]['s'] - w[i]['e']
        if g > 0.35:
            iv.append((a, w[i]['e'] + 0.1)); a = w[i + 1]['s'] - 0.1
    iv.append((a, min(dur, w[-1]['e'] + tail)))
    for a, b in iv:
        p = f'{TMP}/p{len(parts):02d}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', f, '-vf', VF, '-af', 'aresample=48000',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                        '-c:a', 'pcm_s16le', '-ac', '2', p], check=True)
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
        for x in w:
            if a - 0.02 <= x['s'] < b:
                words.append({'w': x['w'].strip(), 's': round(x['s'] - a + o, 3), 'e': round(min(x['e'], b) - a + o, 3)})
        parts.append(p); o += d
open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-map', '0:v', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium',
                '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', 'public/priya/footage_1080.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-map', '0:a', '-c:a', 'pcm_s16le', 'footage/batch6/source.wav'], check=True)
json.dump(words, open('analysis/priya/words.json', 'w'), indent=0)
print('total', round(o, 2), 'parts', len(parts), 'words', len(words))
