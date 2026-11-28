"""Add the B-roll clips' own kitchen sound under the dahi 16:9 mix, peak-normalised and faded."""
import subprocess, numpy as np, sys
SR = 48000
base = 'out/mix_dahiw_base.wav'
out = 'out/mix_dahiw.wav'
def load(path, ss=0.0, t=None, rate=1.0):
    args = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', path, '-vn', '-ac', '2', '-ar', str(SR)]
    if rate != 1.0: args += ['-af', f'atempo={rate}']
    args += ['-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(args, capture_output=True, check=True).stdout, dtype=np.float32).reshape(-1, 2).astype(np.float64)
mix = load(base)
B = 'footage/batch3/dahi_broll/'
# (file, clip start offset, output start, output end, peak dBFS, rate)
J = [('d0', 1.0, 0.0, 1.75, -17, 1.0), ('d1', 0.0, 4.07, 6.43, -27, 1.0), ('d2', 0.0, 6.433, 10.53, -27, 1.0),
     ('d3', 0.0, 10.533, 15.53, -27, 1.0), ('d4', 0.0, 15.533, 20.9, -27, 1.0), ('d5', 0.0, 20.901, 29.2, -27, 0.97)]
for f, ss, a, b, pk, rate in J:
    c = load(B + f + '.mp4', ss, (b - a) * rate, rate)
    p = np.abs(c).max()
    if p < 1e-6:
        continue
    c *= 10 ** (pk / 20) / p
    fi, fo = int(0.05 * SR), int(0.3 * SR)
    c[:fi] *= np.linspace(0, 1, fi)[:, None]
    c[-fo:] *= np.linspace(1, 0, fo)[:, None]
    i0 = int(a * SR); n = min(len(c), len(mix) - i0)
    mix[i0:i0 + n] += c[:n]
mix = np.clip(mix, -0.999, 0.999)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', out], input=mix.astype(np.float32).tobytes(), check=True)
print('wrote', out)
