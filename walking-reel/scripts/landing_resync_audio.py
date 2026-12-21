"""Rebuild footage/landing/source.wav so every part's sound is exactly as long as its picture (n frames = n*1600
samples at 48 kHz), cut straight from the original takes. The old concat lost a few ms per part, so her voice ran
up to ~0.3 s ahead of her lips by the end."""
import json, subprocess, wave, numpy as np
SR, SPF = 48000, 1600
parts = []
for k in json.load(open('footage/landing/intervals.json')):
    n = k['n'] * SPF
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{k['a']:.4f}", '-i', f"footage/landing/raw/{k['clip']}.MOV", '-t', f"{k['n'] / 30 + 0.1:.4f}",
                          '-vn', '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, '<i2').reshape(-1, 2)[:n]
    if len(a) < n: a = np.pad(a, ((0, n - len(a)), (0, 0)))
    parts.append(a)
out = np.concatenate(parts)
with wave.open('footage/landing/source.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('parts', len(parts), 'seconds', len(out) / SR)
