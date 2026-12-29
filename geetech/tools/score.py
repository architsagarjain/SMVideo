"""86.7 s soundtrack: "Dreaming Big" (Ahjay Stelino, Mixkit licence, 134.95 bpm) joined once on its own bar line, plus quiet ground-works sounds cut to the picture. -> output/film_music.wav"""
import os,sys,subprocess,wave,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve,lfilter,resample_poly
from scipy.ndimage import minimum_filter1d
sys.path.insert(0,'tools'); import timing as K
SR=48000; N=K.N*SR//30; TAU=2*np.pi; rng=np.random.default_rng(7); T=lambda d:np.arange(int(d*SR))/SR; tt=np.arange(N)/SR; TARGET,PEAK=-14.,-1.8
def filt(x,k,f,o=2): return sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x)
nz=lambda n:rng.normal(0,.35,n)
mus,fx,verb=(np.zeros((N,2)) for _ in range(3))
subprocess.run('ffmpeg -nostdin -loglevel error -y -i assets/music/dreaming_big_mixkit31.mp3 -ar 48000 -ac 2 .work/track.wav',shell=True,check=True); tr=wavfile.read('.work/track.wav')[1].astype(np.float64)/32768
BAR=240/134.95; END=K.START['end']/30; CL=72.905; J=END+3*BAR                                  # climax bar of the track falls on the dive to the piles; three bars later we join its ending
def lay(t0,t1,src,head,tail):
    a,b=max(int((t0-head/2)*SR),0),min(int((t1+tail/2)*SR),N); i=int(round(a+(src-t0)*SR)); n=min(b-a,len(tr)-i); q=np.arange(n)/SR; w=np.sin(np.pi/2*np.clip(q/head,0,1))*(np.sin(np.pi/2*np.clip(((b-a)/SR-q)/tail,0,1)) if b<N else 1); mus[a:a+n]+=tr[i:i+n]*w[:,None]
lay(0,J-.012,CL-END,.25,.05); lay(J-.012,99,CL+10*BAR-.012,.05,.05)
def add(x,t,g,pan=0.,send=0.):
    a=int(t*SR); 
    if a<0: x=x[-a:]; a=0
    n=min(len(x),N-a); y=x[:n,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414*g; fx[a:a+n]+=y; verb[a:a+n]+=y*send
def thud(f=46,d=1.): t=T(d); return np.sin(TAU*(f*t+45*.04*(1-np.exp(-t/.04))))*np.exp(-t/(d*.26))*np.minimum(1,t/.003)+filt(nz(len(t)),'low',420)*np.exp(-t/.06)*.9+filt(nz(len(t)),'band',[900,3200])*np.exp(-t/.018)*.35
def rush(d=.75): t=T(d); e=np.sin(np.pi*(t/d))**2.2; return (filt(nz(len(t)),'band',[140,900])+.35*filt(nz(len(t)),'band',[900,2600]))*e
def drill(d): t=T(d); e=np.minimum(1,t/.8)*np.clip((d-t)/.4,0,1); wob=1+.35*np.sin(TAU*2.6*t); return (filt(nz(len(t)),'low',170,3)*1.6*wob+filt(nz(len(t)),'band',[260,1300])*.35*(wob**2)+.22*np.sin(TAU*58*t+1.5*np.sin(TAU*2.6*t)))*e
def grit(d,n): x=np.zeros(int(d*SR)); i=rng.integers(0,len(x)-600,n); x[i]=rng.uniform(.2,1,n); return filt(fftconvolve(x,nz(500)*np.exp(-np.arange(500)/90))[:len(x)],'band',[700,5200])
def roll(d): t=T(d); return filt(nz(len(t)),'low',130,3)*2.2*(1+.3*np.sin(TAU*3.3*t))*np.minimum(1,t/.4)*np.clip((d-t)/1.6,0,1)
S=lambda n,f:(K.START[n]+f)/30
for i in range(4): add(thud(52-3*i,.8),S('open',22+5*i),.20,(-.5,-.15,.15,.5)[i],.3)
add(drill(K.START['piles']/30-1.2),1.1,.075); add(grit(5.0,900),5.5,.05)
for _,a,b in K.SC[1:]: add(rush(.8),a/30-.42,.26,send=.3)
f=np.array(sorted(K.PT))[:900:9]
for q in f: add(thud(rng.uniform(70,110),.18),S('piles',q+9),.055*(1-.6*min(q/90,1)),rng.uniform(-.7,.7),.25)
ROWS=dict(p1=4,p2=5,p3=6,fl=2,j1=4,j2=4,vi=1)                                              # boards: the header and every row land on a soft thud
for nm,n in ROWS.items():
    for i in range(n+1): add(thud(50-2*(i==0)*4,.8 if i==0 else .5),S(nm,12+5*i),(.30 if i==0 else .13)*(1. if nm[0]!='j' else .7),(-.25,.25)[i%2]*(i>0),.4)
for i,(q,n) in enumerate(zip([46+87*k for k in range(5)],(1,2,2,2,3))):                                 # every stop of the photo wall: a move down, then the slabs land
    if i: add(rush(1.),S('wall',q-26),.10,0,.3)
    for j in range(n): add(thud(58,.6),S('wall',q-4+6*j),.17,(j-(n-1)/2)*.5,.35)
add(roll(4.6),S('road',4),.10); 
add(rush(1.2),S('end',0),.10); add(thud(36,1.8),S('end',62),.60,0,.6); add(thud(48,1.),S('end',311),.16,0,.6)
q=T(1.5); ir=np.stack([filt(nz(len(q)),'band',[140,3600])*np.exp(-q/.32) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(verb[:,c],ir[:,c])[:N] for c in(0,1)],1); FX=fx+wet*.5
ride=np.interp(tt,[0,1,S('piles',0),S('wall',0),S('j1',0),END-.05,END+.05,J+4.5,J+5.5,K.N/30],[1.0,1.05,1.12,1.16,1.12,1.12,.92,.92,1.35,1.35]); mus*=ride[:,None]; fade=np.where(tt<K.N/30-1.8,1,np.cos(np.pi/2*np.clip((tt-K.N/30+1.8)/1.75,0,1))**2)
def lufs(x):
    y=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0); y=lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0); p=np.array([(y[i:i+19200]**2).mean(0).sum() for i in range(0,N-19199,4800)]); L=lambda v:-.691+10*np.log10(v+1e-15); p=p[L(p)>-70]; return L(p[L(p)>L(p.mean())-10].mean())
g0=10**((TARGET-lufs(mus))/20); mix=(mus*g0+FX)*fade[:,None]
def limit(x): c=10**(PEAK/20); pk=np.abs(resample_poly(x,4,1,axis=0)).max(1).reshape(-1,4).max(1); g=np.minimum(1,c/np.maximum(pk,1e-9)); w=np.hanning(1923)[1:-1]; g=np.convolve(np.pad(minimum_filter1d(g,1921),960,mode='edge'),w/w.sum(),'valid'); return x*g[:,None],g
k=1.
for _ in range(4): out,gr=limit(mix*k); k*=10**((TARGET-lufs(out))/20)
out,gr=limit(mix*k); out[-1]=0; assert out.shape==(N,2) and np.isfinite(out).all() and np.abs(out).max()<.99; os.makedirs('output',exist_ok=True)
with wave.open('output/film_music.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(out*32767).astype('<i2').tobytes())
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); s=lambda x,a,b:db(x[int(a*SR):int(b*SR)]); print(f'LUFS {lufs(out):.2f} limiter max {20*np.log10(gr.min()):.1f} dB, over 3 dB {100*(gr<.708).mean():.1f}%')
for n,a,b in K.SC: print(f'{n:6s}{a/30:6.2f}-{b/30:5.2f} total {s(out,a/30,b/30):6.1f} music {s(mus*g0*k,a/30,b/30):6.1f} fx {s(FX*k,a/30,b/30):6.1f}')
for a in range(0,K.N//30): print(f'{a}:{s(out,a,a+1):.0f}',end=' ')
d=np.abs(np.diff(mus.mean(1))); print('\njoin step',round(float(d[int((J-.05)*SR):int((J+.03)*SR)].max()/np.percentile(d[int((J-1)*SR):int((J+1)*SR)],99.9)),2))
