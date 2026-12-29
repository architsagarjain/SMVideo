"""The last 15 s of one Mixkit track, unbroken, ending on its own last beat; a soft page sound and low touches under the picture -> newyear4/output/music.wav"""
import subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000; AT=82.02; T=15; OUT='newyear4/output/music.wav'; PRE='.work/ny4/pre.f32'
x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-ss',str(AT),'-t',str(T),'-i','.work/ny4/mus/158.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(np.float64); x=np.vstack([x,np.zeros((max(0,T*SR-len(x)),2))])[:T*SR]; t=np.arange(len(x))/SR; R=np.random.default_rng(2)
sm=lambda a,b:(lambda v:v*v*(3-2*v))(np.clip((t-a)/(b-a),0,1))
x*=(10**((-2.5+2.5*sm(.6,3.4))/20))[:,None]
def page(a,b,g,lo,hi):                                                              # paper moving through air
    n=R.normal(0,1,(len(t),2)); n=sosfilt(butter(2,(lo,hi),'band',fs=SR,output='sos'),n,axis=0); e=np.clip((t-a)/(b-a),0,1); env=np.sin(np.pi*e**.8)**2*(1+.35*np.sin(t*61+3*np.sin(t*17))); return n*env[:,None]*g
def thud(a,g,f=82): u=np.maximum(t-a,0); y=np.sin(2*np.pi*(f*u+18*(1-np.exp(-u*30))/30))*np.exp(-u*17)*(t>=a)*np.clip(u/.002,0,1); return np.stack([y,y],1)*g
x+=page(.45,2.0,.16,900,5200)+page(2.4,3.6,.07,500,3000)+thud(3.47,.16)+thud(11.45,.16,74); x*=(sm(-.01,.06)*(1-sm(14.55,14.99)))[:,None]; open(PRE,'wb').write(x.astype(np.float32).tobytes())
def ff(af,*o): return subprocess.run(['ffmpeg','-nostdin','-hide_banner','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',PRE,'-af',af,*o],capture_output=True,text=True).stderr
I=lambda s: float(s[s.rindex('I:'):].split()[1]); g=0.
for _ in range(3): g+=-14-I(ff(f'volume={g}dB,alimiter=limit=0.80:attack=4:release=90:level=0,ebur128=peak=true','-f','null','-'))
ff(f'volume={g}dB,alimiter=limit=0.80:attack=4:release=90:level=0','-c:a','pcm_s24le',OUT); e=[20*np.log10(np.sqrt((x[i:i+SR//4]**2).mean())+1e-6)+g for i in range(0,len(x),SR//4)]; print('gain %.1f'%g,' '.join('%.0f'%v for v in e))
