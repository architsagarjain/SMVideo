"""Fits a 110 BPM song to the reel's 33 bars. usage: python3 make_audio.py inst1|1|2|3 OUT.wav
Scene starts (bars): cover 0, profiles 3, who 7, verified 11, cities 14, sunday 18, kundli 20, wall 23, "34 marriages" 25, 2027 28, logo 30."""
import sys, subprocess, wave, numpy as np
from scipy import signal
sr=48000; BAR=240/110; O=-.011; N=33; X=int(.025*sr)
SONGS={ # file, song bars used in order, bar to thin out before the big moment (or None)
 "1":("music/song1_punjabi.mp3",[(1,12),(10,30),(31,33)],None),
 "inst1":("music/inst1_melodic_house.mp3",[(1,24),(2,9),(26,29)],None),
 "2":("music/song2_bollywood.mp3",[(5,30),(24,30),(31,33)],24),
 "3":("music/song3_haan_kar_di.mp3",[(0,2),(4,25),(18,20),(25,33)],None)}
f,SEG,THIN=SONGS[sys.argv[1]]
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
a=np.vstack([np.zeros((sr,2),np.float32),a,np.zeros((sr*4,2),np.float32)]); T=int(N*BAR*sr); out=np.zeros((T+X,2)); t=0
for i,(b0,b1) in enumerate(SEG):
    lead=X if i else 0; x=a[int((1+O+b0*BAR)*sr)-lead:int((1+O+b1*BAR)*sr)].astype(float); p=int(t*BAR*sr)-lead
    if i: x[:X]*=np.sin(np.linspace(0,np.pi/2,X))[:,None]
    if i<len(SEG)-1: x[-X:]*=np.cos(np.linspace(0,np.pi/2,X))[:,None]
    n=min(len(x),len(out)-p); out[p:p+n]+=x[:n]; t+=b1-b0
if sys.argv[1]=='inst1': i0=int(3*BAR*sr); out[:i0]*=np.linspace(3.2,2.0,i0)[:,None]; i0,i1=int(23*BAR*sr),int(25*BAR*sr); out[i0:i1]*=np.linspace(2.2,2.8,i1-i0)[:,None]  # lift the quiet intro and build
out=out[:T]; assert abs(t-N)<1e-6
if THIN is not None:
    i0,i1=int(THIN*BAR*sr),int((THIN+1)*BAR*sr); y=signal.sosfilt(signal.butter(4,480,"hp",fs=sr,output="sos"),out[i0-sr:i1],axis=0)[sr:]*.85
    k=np.ones(i1-i0); q=int(.06*sr); k[:q]=np.linspace(0,1,q); k[-q//5:]=np.linspace(1,0,len(k[-q//5:])); out[i0:i1]=out[i0:i1]*(1-k[:,None])+y*k[:,None]
# let the last hit ring under the logo
i0=int(30.5*BAR*sr); rng=np.random.default_rng(1); n=int(3.2*sr); ir=rng.normal(size=(n,2))*np.exp(-np.arange(n)/sr*1.5)[:,None]; ir=signal.sosfilt(signal.butter(2,[180,5200],"bp",fs=sr,output="sos"),ir,axis=0)
wet=signal.fftconvolve(out[i0:],ir,axes=0)[:T-i0]; dry=np.sqrt((out[i0:i0+sr]**2).mean()); wet*=.7*dry/np.sqrt((wet[:sr*2]**2).mean()); r=np.clip((np.arange(T-i0)/sr)/(1.2*BAR),0,1)[:,None]; out[i0:]+=wet*r
q=int(.02*sr); out[:q]*=np.linspace(0,1,q)[:,None]; q=int(.7*sr); out[-q:]*=np.linspace(1,0,q)[:,None]; out/=max(1,np.abs(out).max())
w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype("<i2").tobytes()); w.close()
print(sys.argv[1]," ".join(f"{b}:{int(100*np.sqrt((out[int(b*BAR*sr):int((b+1)*BAR*sr)]**2).mean()))}" for b in range(N)),"| last 4 half-seconds",[int(100*np.sqrt((out[T-int((4-j)*.5*sr):T-int((3-j)*.5*sr) or None]**2).mean())) for j in range(4)])
d=np.abs(np.diff(out.mean(1))); print("  joins",[round(float(d[int(b*BAR*sr)-2400:int(b*BAR*sr)+2400].max()/np.quantile(d,.999)),2) for b in np.cumsum([y-x for x,y in SEG])[:-1]],"(1 = a normal drum hit)")
