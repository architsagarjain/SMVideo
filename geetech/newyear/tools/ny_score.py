"""15 s soundtrack: the last 15 s of "Dreaming Big" (Ahjay Stelino, Mixkit licence), one unbroken take, plus ground-works sounds cut to the picture. -> newyear/output/ny_music.wav"""
import os,sys,subprocess,wave,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve,lfilter,resample_poly
from scipy.ndimage import minimum_filter1d
SR=48000; N=450*SR//30; TAU=2*np.pi; rng=np.random.default_rng(7); T=lambda d:np.arange(int(d*SR))/SR; tt=np.arange(N)/SR; TARGET,PEAK=-14.,-1.8
def filt(x,k,f,o=2): return sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x)
nz=lambda n:rng.normal(0,.35,n)
mus,fx,verb=(np.zeros((N,2)) for _ in range(3))
subprocess.run('ffmpeg -nostdin -loglevel error -y -i assets/music/dreaming_big_mixkit31.mp3 -ar 48000 -ac 2 .work/track.wav',shell=True,check=True); tr=wavfile.read('.work/track.wav')[1].astype(np.float64)/32768
BAR=240/134.95; BLOOM=6*BAR; CL=72.905; J=BLOOM+BAR                                            # the climax bar of the track lands on the blossom; a bar later we join its last bars
def lay(t0,t1,src,head,tail):
    a,b=max(int((t0-head/2)*SR),0),min(int((t1+tail/2)*SR),N); i=int(round(a+(src-t0)*SR)); n=min(b-a,len(tr)-i); q=np.arange(n)/SR; w=np.sin(np.pi/2*np.clip(q/head,0,1))*(np.sin(np.pi/2*np.clip(((b-a)/SR-q)/tail,0,1)) if b<N else 1); mus[a:a+n]+=tr[i:i+n]*w[:,None]
SRC=CL+10*BAR-BLOOM; a_=int(round(SRC*SR)); mus[:]=tr[a_:a_+N]                                  # unbroken: the band's own return after the breath lands on the blossom, its own last chord on the ending
sm_=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); lp=sosfilt(butter(2,520/(SR/2),output='sos'),mus,axis=0); w_=sm_(tt,.6,6.4)[:,None]; mus[:]=lp*np.sqrt(1-w_)*.95+mus*w_      # opens up slowly from a muffled night to the full band
def add(x,t,g,pan=0.,send=0.):
    a=int(t*SR); 
    if a<0: x=x[-a:]; a=0
    n=min(len(x),N-a); y=x[:n,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414*g; fx[a:a+n]+=y; verb[a:a+n]+=y*send
def thud(f=46,d=1.): t=T(d); return np.sin(TAU*(f*t+45*.04*(1-np.exp(-t/.04))))*np.exp(-t/(d*.26))*np.minimum(1,t/.003)+filt(nz(len(t)),'low',420)*np.exp(-t/.06)*.9+filt(nz(len(t)),'band',[900,3200])*np.exp(-t/.018)*.35
def rush(d=.75): t=T(d); e=np.sin(np.pi*(t/d))**2.2; return (filt(nz(len(t)),'band',[140,900])+.35*filt(nz(len(t)),'band',[900,2600]))*e
def drill(d): t=T(d); e=np.minimum(1,t/.8)*np.clip((d-t)/.4,0,1); wob=1+.35*np.sin(TAU*2.6*t); return (filt(nz(len(t)),'low',170,3)*1.6*wob+filt(nz(len(t)),'band',[260,1300])*.35*(wob**2)+.22*np.sin(TAU*58*t+1.5*np.sin(TAU*2.6*t)))*e
def grit(d,n): x=np.zeros(int(d*SR)); i=rng.integers(0,len(x)-600,n); x[i]=rng.uniform(.2,1,n); return filt(fftconvolve(x,nz(500)*np.exp(-np.arange(500)/90))[:len(x)],'band',[700,5200])
F=lambda f:f/30
add(drill(2.0)[int(.25*SR):],0,.13); add(grit(1.8,420),.05,.09); add(rush(1.0),F(50),.20,send=.3)
t=T(1.6); ring=sum(np.sin(TAU*f*t)*np.exp(-t/d)*g for f,d,g in((612,.5,1),(1490,.32,.6),(2310,.2,.4)))*np.minimum(1,t/.002)
for i in range(5): add(ring*rng.uniform(.6,1),F(72+7*i),.010,(-.3,.3)[i%2],.5)
add(thud(44,1.2),F(107),.32,0,.5); add(ring,F(107),.028,0,.8)
add(grit(3.1,700)*np.linspace(1,.4,int(3.1*SR)),F(112),.085); 
for i,f in enumerate((130,142,152,163,174,186)): add(rush(.6),F(f)-.2,.07,(-.6,.6)[i%2],.3); add(thud(70,.35),F(f),.08,(-.5,.5)[i%2],.3)
add(rush(.9),F(213)-.5,.26,send=.3); add(thud(40,1.3),F(213),.30,0,.5); add(grit(.9,300),F(211),.12)
for i in range(6): add(ring*rng.uniform(.5,1),F(228+11*i),.007,(-.5,.5)[i%2],.7)
x=T(1.9); up=filt(nz(len(x)),'band',[900,7000])*np.where(x<1.3,(x/1.3)**2.4,np.exp(-(x-1.3)/.16)); add(up,F(320)-1.3,.05,0,.5); add(thud(37,1.8),F(320),.26,0,.6); add(rush(1.4),F(318),.10,0,.4)
q=T(1.5); ir=np.stack([filt(nz(len(q)),'band',[140,3600])*np.exp(-q/.32) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(verb[:,c],ir[:,c])[:N] for c in(0,1)],1); FX=fx+wet*.5
ride=(.62+.38*sm_(tt,0,7.))*(1+.42*sm_(tt,7.1,8.6)*(1-.55*sm_(tt,10.0,14.0))); mus*=ride[:,None]; fade=np.where(tt<14.45,1,np.cos(np.pi/2*np.clip((tt-14.45)/.54,0,1))**2)*sm_(tt,-.1,1.)
def lufs(x):
    y=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0); y=lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0); p=np.array([(y[i:i+19200]**2).mean(0).sum() for i in range(0,N-19199,4800)]); L=lambda v:-.691+10*np.log10(v+1e-15); p=p[L(p)>-70]; return L(p[L(p)>L(p.mean())-10].mean())
g0=10**((TARGET-lufs(mus))/20); mix=(mus*g0+FX)*fade[:,None]
def limit(x): c=10**(PEAK/20); pk=np.abs(resample_poly(x,4,1,axis=0)).max(1).reshape(-1,4).max(1); g=np.minimum(1,c/np.maximum(pk,1e-9)); w=np.hanning(1923)[1:-1]; g=np.convolve(np.pad(minimum_filter1d(g,1921),960,mode='edge'),w/w.sum(),'valid'); return x*g[:,None],g
k=1.
for _ in range(4): out,gr=limit(mix*k); k*=10**((TARGET-lufs(out))/20)
out,gr=limit(mix*k); out[-1]=0; assert out.shape==(N,2) and np.isfinite(out).all() and np.abs(out).max()<.99; os.makedirs('newyear/output',exist_ok=True)
with wave.open('newyear/output/ny_music.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(out*32767).astype('<i2').tobytes())
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); s=lambda x,a,b:db(x[int(a*SR):int(b*SR)]); print(f'LUFS {lufs(out):.2f} limiter max {20*np.log10(gr.min()):.1f} dB, over 3 dB {100*(gr<.708).mean():.1f}%')
print(' '.join(f'{s(out,a/2,a/2+.5):.0f}' for a in range(30)))
