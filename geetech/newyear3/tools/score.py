"""One unbroken take of a Mixkit track's ending: soft while we look into the water, opening up smoothly as the world turns over; its swell meets 2027 and its last chord meets HAPPY NEW YEAR -> newyear3/output/music.wav"""
import subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000; AT=78.95; T=15; OUT='newyear3/output/music.wav'; PRE='.work/ny3/pre.f32'
x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-ss',str(AT),'-t',str(T),'-i','.work/mus/33.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(np.float64); x=np.vstack([x,np.zeros((max(0,T*SR-len(x)),2))])[:T*SR]; t=np.arange(len(x))/SR
sm=lambda a,b:(lambda v:v*v*(3-2*v))(np.clip((t-a)/(b-a),0,1))
lo=sosfilt(butter(2,700,'low',fs=SR,output='sos'),x,axis=0); k=(.18+.82*sm(2.2,7.7))[:,None]; x=lo*(1-k)*1.1+x*k
x*=(10**((-6+6*sm(1.,8.2))/20))[:,None]; x*=(sm(-.02,.5)*(1-sm(14.2,14.98)))[:,None]; open(PRE,'wb').write(x.astype(np.float32).tobytes())
def ff(af,*o): return subprocess.run(['ffmpeg','-nostdin','-hide_banner','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',PRE,'-af',af,*o],capture_output=True,text=True).stderr
I=lambda s: float(s[s.rindex('I:'):].split()[1]); g=0.
for _ in range(3): g+=-14-I(ff(f'volume={g}dB,alimiter=limit=0.80:attack=4:release=90:level=0,ebur128=peak=true','-f','null','-'))
ff(f'volume={g}dB,alimiter=limit=0.80:attack=4:release=90:level=0','-c:a','pcm_s24le',OUT); e=[20*np.log10(np.sqrt((x[i:i+SR//2]**2).mean())+1e-6)+g for i in range(0,len(x),SR//2)]; print('gain %.1f'%g,' '.join('%.0f'%v for v in e))
