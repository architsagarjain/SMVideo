"""Cuts a 110 BPM track to the reel's 41 bars. usage: python3 make_audio.py A|B|C SONG.mp3 OUT.wav
Drop at reel bar 3, biggest moment at bar 33, last hit at bar 40."""
import sys, subprocess, wave, numpy as np
from scipy import signal
sr=48000; BAR=240/110; O=-.011; which=sys.argv[1]
SEG={"A":[(1,31),(29,39.9)],"B":[(5,26),(20,35),(36,40.9)],"C":[(1,27),(33,36),(28,32),(20,25),(36,39)]}[which]
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[2],"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
X=int(.02*sr); T=41*BAR; out=np.zeros((int(T*sr)+X,2),np.float32); t=0
for i,(b0,b1) in enumerate(SEG):
    s0=int((O+b0*BAR)*sr)-(X if i else 0); x=a[s0:int((O+b1*BAR)*sr)].copy(); p=int(t*BAR*sr)-(X if i else 0)
    if i: x[:X]*=np.linspace(0,1,X)[:,None]
    if i<len(SEG)-1: x[-X:]*=np.linspace(1,0,X)[:,None]
    n=min(len(x),len(out)-p); out[p:p+n]+=x[:n]; t+=b1-b0
if which=="A":  # this track never drops out, so thin it for one bar before the big number
    i0,i1=int(32*BAR*sr),int(33*BAR*sr); y=signal.sosfilt(signal.butter(4,420,"hp",fs=sr,output="sos"),out[i0-sr:i1],axis=0)[sr:]*.8
    k=np.ones(i1-i0); f=int(.05*sr); k[:f]=np.linspace(0,1,f); k[-f//4:]=np.linspace(1,0,len(k[-f//4:])); out[i0:i1]=out[i0:i1]*(1-k[:,None])+y*k[:,None]
out=out[:int(T*sr)]; f=int(.05*sr); out[:f]*=np.linspace(0,1,f)[:,None]; f=int(1*sr); out[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open(sys.argv[3],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(out,-1,1)*32767).astype("<i2").tobytes()); w.close()
print(which,round(t,2)," ".join(f"{b}:{int(100*np.sqrt((out[int(b*BAR*sr):int((b+1)*BAR*sr)]**2).mean()))}" for b in range(41)))
for i in np.cumsum([b1-b0 for b0,b1 in SEG])[:-1]: q=int(i*BAR*sr); d=np.abs(np.diff(out[q-2400:q+2400,0])); print("  join %.1fs max step %.3f, song p99.9 %.3f"%(i*BAR,d.max(),np.quantile(np.abs(np.diff(out[:,0])),.999)))
