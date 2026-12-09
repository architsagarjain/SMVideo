"""Landing page video prep: the 7 landscape iPhone (HLG) takes in script order, pauses tightened (gaps > 0.35 s cut
to ~0.2 s), the retake at the start of IMG_3489 dropped. Writes footage/landing/intervals.json (the keep list, also
used by the HDR compositor), public/landing/footage_1080.mp4 (SDR preview proxy), footage/landing/source.wav and
analysis/landing/words.json (word times on the joined take)."""
import json, os, subprocess
R = 'footage/landing/raw'
ORDER = [('IMG_3482', 0), ('IMG_3489', 7.6), ('IMG_3502', 0), ('IMG_3505', 0), ('IMG_3515', 0), ('IMG_3528', 0), ('IMG_3531', 0)]
TMP = 'footage/landing/parts'
for d in (TMP, 'public/landing', 'analysis/landing'): os.makedirs(d, exist_ok=True)
VF = 'fps=30,scale=1920:1080:flags=lanczos,eq=gamma=1.04,format=yuv420p'
dur_of = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
keep, parts, words, o = [], [], [], 0.0
for ci, (name, start) in enumerate(ORDER):
    f = f'{R}/{name}.MOV'
    w = [x for s in json.load(open(f'{R}/{name}.json')) for x in s['words'] if x['s'] >= start]
    dur = dur_of(f)
    tail = 0.8 if ci == len(ORDER) - 1 else 0.22
    iv, a = [], max(start, w[0]['s'] - 0.08)
    for i in range(len(w) - 1):
        if w[i + 1]['s'] - w[i]['e'] > 0.35:
            iv.append((a, w[i]['e'] + 0.1)); a = w[i + 1]['s'] - 0.1
    iv.append((a, min(dur, w[-1]['e'] + tail)))
    for a, b in iv:
        n = int(round((b - a) * 30))  # whole frames, so video and audio stay locked
        b = a + n / 30
        p = f'{TMP}/p{len(parts):03d}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-i', f, '-frames:v', str(n), '-t', f'{n / 30:.4f}', '-vf', VF, '-af', 'aresample=48000',
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-c:a', 'pcm_s16le', '-ac', '2', p], check=True)
        for x in w:
            if a - 0.02 <= x['s'] < b:
                words.append({'w': x['w'].strip(), 's': round(x['s'] - a + o, 3), 'e': round(min(x['e'], b) - a + o, 3), 'clip': name})
        keep.append({'clip': name, 'a': round(a, 4), 'n': n, 'o': round(o, 4)})
        parts.append(p); o += n / 30
open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-map', '0:v', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', 'public/landing/footage_1080.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-map', '0:a', '-c:a', 'pcm_s16le', 'footage/landing/source.wav'], check=True)
json.dump(keep, open('footage/landing/intervals.json', 'w'), indent=0)
json.dump(words, open('analysis/landing/words.json', 'w'), indent=0)
print('total', round(o, 2), 's,', sum(k['n'] for k in keep), 'frames,', len(parts), 'parts,', len(words), 'words')
