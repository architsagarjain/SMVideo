"""Soundtrack: one unbroken take of the ending of a Mixkit track, opened up slowly. Its swell meets the reveal of 2027 and its last chord meets HAPPY NEW YEAR -> newyear2/output/music.wav"""
import subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000; AT=78.5; T=15; OUT='newyear2/output/music.wav'
x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-ss',str(AT),'-t',str(T),'-i','.work/mus/33.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(np.float64); x=np.vstack([x,np.zeros((max(0,T*SR-len(x)),2))])[:T*SR]; t=np.arange(len(x))/SR
sm=lambda a,b:(lambda v:v*v*(3-2*v))(np.clip((t-a)/(b-a),0,1))
lo=sosfilt(butter(2,900,'low',fs=SR,output='sos'),x,axis=0); k=sm(0,4.6)[:,None]; x=lo*(1-k)*1.15+x*k                                        # opens from warm and muffled to full
x*=(10**((-6.5+6.5*np.clip(t/9.5,0,1))/20))[:,None]; x*=(sm(-.02,.35)*(1-sm(14.55,14.98)))[:,None]
open('.work/ny2/pre.f32','wb').write(x.astype(np.float32).tobytes())
def ff(af,*o): return subprocess.run(['ffmpeg','-nostdin','-hide_banner','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','.work/ny2/pre.f32','-af',af,*o],capture_output=True,text=True).stderr
I=lambda s: float(s[s.rindex('I:'):].split()[1]); g=0.
for _ in range(3): lim=f'volume={g}dB,alimiter=limit=0.80:attack=4:release=90:level=0'; g+=-14-I(ff(lim+',ebur128=peak=true','-f','null','-'))
print(ff(f'volume={g}dB,alimiter=limit=0.80:attack=4:release=90:level=0','-c:a','pcm_s24le',OUT)[-0:0]+f'gain {g:.1f} dB')
