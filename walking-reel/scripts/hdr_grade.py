"""Apply a scene-light grade to a finished HLG video and re-encode it (10-bit HEVC, HLG), with a new audio track.
Usage: python3 scripts/hdr_grade.py <in.mp4> <audio.wav> <audio_offset_s> <out.mp4> <stops> <saturation>"""
import subprocess, sys, numpy as np
src, audio, aoff, out, stops, satk = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], float(sys.argv[5]), float(sys.argv[6])
W, H = [int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')]
A_, B_, C_ = 0.17883277, 0.28466892, 0.55991073
def inv(e): return np.where(e <= 0.5, e * e / 3, (np.exp((e - C_) / A_) + B_) / 12)
def oetf(l):
    l = np.clip(l, 0, 1); return np.where(l <= 1 / 12, np.sqrt(3 * l), A_ * np.log(np.maximum(12 * l - B_, 1e-6)) + C_)
LUM = np.float32([0.2627, 0.678, 0.0593])
# 1D LUT for the HLG -> linear -> HLG round trip is not enough (saturation mixes channels), so grade per pixel
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'scale=in_color_matrix=bt2020:in_range=tv,format=rgb48le', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-ss', f'{aoff:.4f}', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k', '-shortest',
                        '-vf', 'scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '16', '-tag:v', 'hvc1',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-movflags', '+faststart', out], stdin=subprocess.PIPE)
g = np.float32(2 ** stops); n = W * H * 6; f = 0
while True:
    b = dec.stdout.read(n)
    if len(b) < n: break
    e = np.frombuffer(b, np.uint16).reshape(H, W, 3).astype(np.float32) / 65535
    L = inv(e) * g
    Y = (L * LUM).sum(-1, keepdims=True)
    L = np.maximum(Y + (L - Y) * satk, 0)
    enc.stdin.write((oetf(L) * 65535).astype('<u2').tobytes())
    f += 1
    if f % 300 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait(); print('done', f)
