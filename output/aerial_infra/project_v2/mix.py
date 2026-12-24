import numpy as np, wave, subprocess
sr=48000; n=15*sr; rng=np.random.default_rng(4)
def ld(f):
    w=wave.open(f); x=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2).astype(np.float64)/32768; o=np.zeros((n,2)); m=min(n,len(x)); o[:m]=x[:m]; return o
g=dict(mel=1.05,str=.8,low=.85,perc=1.15,bell=2.1,pno=1.5,drum=1.35); mu=sum(ld(f'm_{k}.wav')*v for k,v in g.items())
fx=np.zeros((n,2))
def put(x,t,pan=0,v=1.):
    i=int(t*sr); j=min(n,i+len(x)); 
    if i>=n: return
    p=np.broadcast_to(pan,len(x))[:j-i]; fx[i:j,0]+=x[:j-i]*np.cos((p+1)*np.pi/4)*v; fx[i:j,1]+=x[:j-i]*np.sin((p+1)*np.pi/4)*v
def band(m,lo,hi):
    X=np.fft.rfft(rng.standard_normal(m)); f=np.fft.rfftfreq(m,1/sr); X*=np.exp(-(np.log(np.maximum(f,1)/np.sqrt(lo*hi))/np.log(hi/lo)*1.7)**2); x=np.fft.irfft(X,m); return x/np.abs(x).max()
T=lambda d:np.arange(int(d*sr))/sr
def sweep(d,f0,f1,k=8):   # noise whoosh whose band moves
    m=int(d*sr); o=np.zeros(m); u=np.linspace(0,1,m)
    for i in range(k): c=f0*(f1/f0)**(i/(k-1)); o+=band(m,c/1.6,c*1.6)*np.exp(-((u*(k-1)-i)/.9)**2)
    return o/np.abs(o).max()
# lift hydraulics: servo hum gliding with the boom, then a soft stop
t=T(1.75); u=t/1.75; e=np.sin(np.pi*u)**.6; ph=2*np.pi*np.cumsum(70+38*np.sin(np.pi*u))/sr
put((np.sin(ph)*.5+np.sin(2*ph)*.35+np.sin(5*ph)*.12+band(len(t),300,1200)*.22)*e,.45,.25,.085); put(np.sin(2*np.pi*70*T(.25))*np.exp(-T(.25)*22)+band(int(.25*sr),500,2500)*np.exp(-T(.25)*45)*.4,2.2,.2,.16)
def crackle(t0,d,rate,v):
    for q in rng.uniform(0,d,int(rate*d)): m=int(rng.uniform(.002,.008)*sr); put(band(max(m,64),2500,9000)*np.exp(-np.linspace(0,5,max(m,64))),t0+q,rng.uniform(-.6,.6),v*rng.uniform(.3,1))
crackle(0,2.5,14,.03); crackle(1.6,.9,70,.05)
m=int(.7*sr); put(sweep(.7,500,6000)*np.linspace(0,1,m)**1.6,2.47,np.linspace(-.5,.6,m),.34)
H=3.125; t=T(2.2); put(np.sin(2*np.pi*(38*t+30*(1-np.exp(-t*9))/9*2))*np.exp(-t*2.4),H,0,.55); t=T(1.3); put(band(len(t),900,9000)*np.exp(-t*6),H,.3,.34)
for q in rng.gamma(1.4,.22,46):
    f=rng.uniform(2200,7800); t=T(.5); put((np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*rng.uniform(9,20)),H+q,rng.uniform(-.2,.9),.035)
m=int(1.7*sr); put(sweep(1.7,1800,5200)*np.sin(np.linspace(0,np.pi,m))**.8,3.3,np.concatenate([np.linspace(.3,.7,m//2),np.linspace(.7,-.7,m-m//2)]),.11); crackle(3.3,1.7,110,.045)
crackle(4.3,1.6,90,.03)
import re; FW=eval(re.search(r'FW=(\[.*?\])\n',open('film.py').read()).group(1))
for (a,x,y,R,c) in FW:
    p=x/540-1; p*=.75; d=.05; t=T(.5); put(np.sin(2*np.pi*(900*t+1300*t*t))*np.sin(np.pi*t/.5)**2,a-.55,p,.018); t=T(1.1); put(np.sin(2*np.pi*(75*t-14*t*t))*np.exp(-t*7)+band(len(t),200,2600)*np.exp(-t*11)*.7,a,p,.27); 
    for q in rng.uniform(.3,1.2,36): put(band(200,2500,8000)*np.exp(-np.linspace(0,5,200)),a+q,p+rng.uniform(-.2,.2),.035)
m=int(1.25*sr); put(sweep(1.25,250,4500)*np.linspace(0,1,m)**2,9.4,0,.26); t=T(1.8); put(np.sin(2*np.pi*(42*t+3*(1-np.exp(-t*8))))*np.exp(-t*2.6),10.62,0,.4)
for a in (10.62,10.78,11.12): m=int(.28*sr); put(sweep(.28,700,3000)*np.sin(np.linspace(0,np.pi,m))**2,a,0,.10)
for k in range(9):  # birds
    a=11.6+rng.uniform(0,2.6); 
    for j in range(3): t=T(.07); put(np.sin(2*np.pi*(3600+500*np.sin(2*np.pi*14*t+k))*t)*np.sin(np.pi*t/.07)**2,a+j*.1,rng.uniform(.2,.8),.012)
x=mu/np.abs(mu).max()*.8+fx
L=int(2.0*sr); ir=rng.standard_normal((L,2))*np.exp(-np.linspace(0,7,L))[:,None]; ir[:int(.012*sr)]=0; N_=2**21
wet=np.stack([np.fft.irfft(np.fft.rfft(x[:,c],N_)*np.fft.rfft(ir[:,c],N_),N_)[:n] for c in (0,1)],1); wet/=np.abs(wet).max(); x=x+.14*wet
x*=np.clip((15-np.arange(n)/sr)/.9,0,1)[:,None]**.7; x*=np.clip(np.arange(n)/sr/.03,0,1)[:,None]
x=np.tanh(x*1.15); w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x/np.abs(x).max()*30000).astype(np.int16).tobytes()); w.close()
r=[np.sqrt((x[int(i*sr/2):int((i+1)*sr/2)]**2).mean()) for i in range(30)]; print(np.round(r,2)); print('fx/music rms',np.sqrt((fx**2).mean()),np.sqrt((mu**2).mean()))
