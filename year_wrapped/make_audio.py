"""Cuts 'This Indian House' (Jack Jack) to the edit. usage: python3 make_audio.py SONG.mp3 OUT.wav"""
import sys, subprocess, wave, numpy as np
sr=48000; BAR=240/110; O=.151
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
# (song bar in, song bar out): drop at reel bar 3, breakdown at 26, second drop at 33, last hit at 40
seg=[(0,18),(20,40),(58,61)]; X=int(.02*sr); T=41*BAR; out=np.zeros((int(T*sr)+X,2),np.float32); t=0
for i,(b0,b1) in enumerate(seg):
    s0=int((O+b0*BAR)*sr)-(X if i else 0); s1=int((O+b1*BAR)*sr); x=a[s0:s1].copy(); p=int(t*BAR*sr)-(X if i else 0)
    if i: x[:X]*=np.linspace(0,1,X)[:,None]
    if i<len(seg)-1: x[-X:]*=np.linspace(1,0,X)[:,None]
    n=min(len(x),len(out)-p); out[p:p+n]+=x[:n]; t+=b1-b0
f=int(1.2*sr); e=int(T*sr); out=out[:e]; out[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(out,-1,1)*32767).astype("<i2").tobytes()); w.close()
r=[np.sqrt((out[int(b*BAR*sr):int((b+1)*BAR*sr)]**2).mean()) for b in range(41)]; print(round(T,2)," ".join(f"{b}:{int(v*100)}" for b,v in enumerate(r)))
