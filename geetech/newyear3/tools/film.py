"""The Reflection, 450 frames in one shot. film.py still OUT.jpg f,f,.. | film.py frames DIR start stop step
World: waterline; side A above it, side B its mirror below. Frames 0-200 A = site at dusk, B = finished bridge. The world rolls 180 deg, B becomes the real one and A its reflection."""
import cv2,numpy as np,sys
sys.path.insert(0,__file__.rsplit('/',1)[0]); import comp as C
from comp import W,H,c,sm,D
cv2.setNumThreads(1); q=.6; PW,PH=int(2160*q),int(2212*q); N=450
red=lambda n: cv2.resize(cv2.GaussianBlur(C.load(n),(0,0),.55),(PW,PH),interpolation=cv2.INTER_AREA)
BEF=red('before')*c(.80,.66,.62); AFT=red('after')*1.15; MK=cv2.resize(C.bridge_mask(),(PW,PH),interpolation=cv2.INTER_AREA)[...,None]
RM=lambda a,x,y,*k,**w: cv2.remap(a,np.asarray(x,np.float32),np.asarray(y,np.float32),*k,**w)
io=lambda f,a,b: float(sm(np.float32(f),a,b)); eo=lambda t: 1-(1-min(max(t,0),1))**3; mix=lambda a,b,t:a+(b-a)*t
# ---------------- water: stationary boiling noise in (x, distance from the waterline)
TW,TH=1500,1500; dd=np.linspace(0,TH/600,TH,dtype=np.float32)[:,None]
def nz(sx,sy,seed): r=np.random.default_rng(seed).normal(size=(TH,TW)).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),sigmaX=sx,sigmaY=sy); return r/r.std()
NZ=[(nz(30,3.2,i),nz(30,3.2,i+50),nz(70,9,i+100),nz(70,9,i+150),nz(110,18,i+200),nz(110,18,i+250)) for i in(1,)][0]
def boil(f):
    t=f/30; w=lambda a,b,s,p: a*np.cos(s*t+p)+b*np.sin(s*t+p); d=np.clip(dd,0,1); return (w(NZ[0],NZ[1],2.6,0)*(1-d)*.8+w(NZ[2],NZ[3],1.9,1)*d*.8+w(NZ[4],NZ[5],1.2,2)*.5*d)*(.25+1.3*d)
# ---------------- fireworks: photographed bursts, opened from their own centres
def burst(name,crop,ctr,disc,s,mul):
    f=C.fire.__globals__['cv2'].imread(D+f'hi/{name}.jpg')[crop[1]:crop[3],crop[0]:crop[2]].astype(np.float32)/255; f=np.clip(f**2.2-.004,0,None); l=f.max(2,keepdims=True); f=np.clip(l*1.25-.02,0,None)*(mul*(1-np.clip(l*.8-.35,0,.55))+np.clip(l*.8-.35,0,.55)*c(1.,.86,.62))
    h,w=f.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); e=np.minimum(1,np.minimum(np.minimum(X/(w*(.10 if disc else .26)),(w-X)/(w*.10)),np.minimum(Y,h-Y)/(h*.08))); f*=(e*e*(3-2*e))[...,None]
    if disc: f*=(1-sm(np.hypot(X+crop[0]-ctr[0],Y+crop[1]-ctr[1]),disc*.80,disc))[...,None]
    k=s*q*1.08; f=cv2.GaussianBlur(f,(0,0),.4/k); f=cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); return f,((ctr[0]-crop[0])*k,(ctr[1]-crop[1])*k)
GO,RE=c(1.,.46,.11),c(1.,.045,.03); G=('35259855',(980,650,3550,3080),(1754,2169),None); P=('35259855',(0,650,1950,2700),(840,1610),840); K=('35230596',(1150,850,2900,2300),(2150,1660),860)
#        shape, size, colour, plate x, y (2160 wide), start frame, gain
SH=[(P,.44,RE,625,615,224,1.6),(G,.60,GO,1235,960,240,1.35),(K,.42,RE,1830,430,258,1.0),(P,.38,GO,1700,640,274,1.3),(P,.30,RE,480,640,286,1.4),(G,.40,GO,1120,900,300,1.1),
    (P,.25,RE,1190,1255,332,1.6),(G,.27,GO,1580,1345,346,1.2),(P,.18,RE,1990,1190,358,1.5),(P,.24,GO,1290,1215,380,1.4),(G,.27,RE,1660,1335,396,1.4),(P,.20,GO,1980,1210,412,1.4),(P,.25,RE,1200,1250,424,1.6),(G,.27,GO,1590,1345,430,1.25)]
_b={}
def fires(f):
    F=np.zeros((PH,PW,3),np.float32); any_=False
    for i,(sh,s,col,x,y,t0,g) in enumerate(SH):
        a=(f-t0)/30
        if not 0<=a<2.3: continue
        if i not in _b: _b[i]=burst(sh[0],sh[1],sh[2],sh[3],s,col)
        im,(u,v)=_b[i]; z=.10+.93*(1-np.exp(-a*3.6))+.02*a; R=max(im.shape)*.62; br=min(1,a/.05)*np.exp(-max(a-.70,0)*2.1)*(1+1.1*np.exp(-a*9))
        Y,X=np.mgrid[0:im.shape[0],0:im.shape[1]].astype(np.float32); r=np.hypot(X-u,Y-v)/R; inn=sm(r,(a-1.0)*.42-.16,(a-1.0)*.42+.10) if a>.75 else 1.
        m=im*(inn if np.isscalar(inn) else .45+.55*inn[...,None])*br*g*(1+.10*np.sin(f*2.1+i)); M=np.float32([[z,0,x*q-u*z],[0,z,y*q-v*z+7*q*a*a]]); F+=cv2.warpAffine(m,M,(PW,PH),flags=cv2.INTER_LINEAR); any_=True
        if a<.35: cv2.circle(F,(int(x*q),int(y*q)),2,(0,0,0),-1) if 0 else None
    return F if any_ else None
def night(f):
    A=AFT.copy(); t=f/30; y=np.arange(0,1)                                       # traffic on the finished deck
    L=np.zeros((PH,PW,3),np.float32)
    for j in range(26):
        d=1 if j%2 else -1; x=((j*173.3+d*t*(105+9*(j%5)))%2260)-50; yy=(760+np.interp(x/1.08,(0,270,1560,1660,2000),(846,852,861,864,871))*1.08-(6 if d>0 else 9)); X,Y=int(x*q*8),int(yy*q*8); cv2.ellipse(L,(X,Y),(int(26*q),int(9*q)) if 0 else (30,10),0,0,360,(.5,.75,1.) if d>0 else (.03,.05,1.),-1,cv2.LINE_AA,3)
    L=cv2.GaussianBlur(L,(0,0),1.0); A+=(L*5+cv2.GaussianBlur(L,(0,0),6)*3)*1.
    F=fires(f)
    if F is not None: g=cv2.resize(cv2.GaussianBlur(cv2.resize(F,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),19),(PW,PH)); A+=F*MK+g*(.22 if f<322 else .12)
    return A
def samp(P,x,h,s): return RM(P,(1080+x/s)*q,(2211-np.maximum(h,0)/s)*q,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def drops(f,x,y,Y0,R):
    o=np.zeros_like(x)
    for t0,cx,cy,A in((5,150,1130-742,6.),(24,-150,1090-742,4.5)):
        a=(f-t0)/30
        if 0<a<2.4: r=np.hypot(x-cx,(y-Y0-cy)*2.9); w=26+30*a; p=r-190*a; o+=A*np.exp(-a*1.3)*np.sin(p/15)*np.exp(-(p/w)**2)*(r<190*a+w*2)
    return o
def path(f):
    roll=io(f,196,234); Y0=mix(742,592,io(f,34,102))-6*f/60*(f<196); s=.5+.018*io(f,0,196)                # waterline and scale before the roll
    Yb=1010-80*io(f,300,344); sb=.515-.015*io(f,234,330); return roll,mix(Y0-0,Yb,io(f,206,234)),mix(s,sb,io(f,206,234))
def puddle(f,x,y,Y0,B):                                                          # asphalt plane, camera sinking to the water at its near edge
    u=io(f,22,98)**1.35; h=1-.97*u; dD=.0024*u
    if u>=.999: return B
    g,mk=PUD; Zp=h/np.maximum(y-Y0,.5); Z=Zp+dD; yo=742+1/np.maximum(Z,1e-5); xo=W/2+x*Zp/Z; mx,my=60+xo*1.36,262+(yo-742)*.90
    p=RM(g,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); m=RM(mk,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)[...,None]
    far=sm(yo,832,742)[...,None]; a=p*c(1.12,.95,.88)*1.25*(1-.55*far)+p.mean(2,keepdims=True)*c(.5,.28,.14)*sm(yo,1002,742)[...,None]*.9
    k=sm(np.float32(u),.93,.99); m=m+(1-m)*k; return a*(1-m)+B*m*(1-.08*(1-k))
def scene(f,cw,ch):
    """linear canvas centred on the frame, unrolled"""
    roll,Ys,s=path(f); past=f>=215; y,x=np.mgrid[0:ch,0:cw].astype(np.float32); x-=cw/2; y+=H/2-ch/2                       # frame coordinates; x centred
    Y0=Ys if f<196 else mix(path(195)[1],H-Ys if past or f>=196 else Ys,io(f,196,234)) if f<234 else H-Ys
    e=io(f,196,232); nt=night(f); A_=BEF*(1-e)+nt*e if e<1 else nt
    d=np.clip(np.abs(y-Y0)/600,0,1); bo=boil(f); R=RM(bo,(x+cw/2+(TW-cw)/2),np.abs(y-Y0),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    ab=(1.1+.5*io(f,40,110)+2.4*np.exp(-((f-206)/12)**2))*(1-e); aa=3.0*e
    dr=drops(f,x,y,Y0,R) if f<120 else 0
    hb=y-Y0; stre=0; B=samp(nt,x+(R*.9*ab+dr*.5)*1.,hb+R*2.0*ab+dr,s)*mix(mix(1.42,1.5,io(f,60,104)),1.,e)
    ha=Y0-y
    if aa<.05: A=samp(A_,x,ha,s)
    else:
        P=cv2.GaussianBlur(A_,(0,0),1.3); A=0
        for w in(-9,-4,0,4,9): A=A+samp(P,x+R*1.1*aa/3,ha+R*aa+e*(w*(.4+d*1.6)+np.maximum(ha,0)*d*1.5),s)*.2
        A=A*(1-e*(.14+.22*d[...,None]))
        T=word(f,x,ha,d,R)
        if T is not None: Tm,gl=T; A=A*(1-.35*sm(ha,90,170)*io(f,326,352))[...,None]*(1-.9*np.clip(Tm,0,1))+Tm*c(1.,.42,.10)+gl*c(1.,.20,.05)*.22
    if f<101: B=puddle(f,x,y,Y0,B)
    soft=mix(9.,1.6,io(f,60,100)); w=sm(y,Y0-soft*1.6,Y0+soft*.9)[...,None]; o=A*(1-w)+B*w
    k=io(f,80,110); o*=1-.35*k*np.exp(-((y-Y0)/9)**2)[...,None]*(1-e); o+=(np.exp(-np.abs(y-Y0)/1.9)*mix(.05*k,.012,e))[...,None]*c(1,.76,.52); return o
_t={}
def word(f,x,h,d,R):                                                             # 2027 gathers out of scattered light on the water
    if f<322: return None
    if 'w' not in _t: _t['w']=C.word_water(0,'2027',330,318+300); _t['n']=[nz(260,15,21),nz(260,15,22),nz(160,5,23),nz(160,5,24),nz(120,2.2,9),nz(120,2.2,10)]
    n=_t['n']; t=f/30; k=lambda a,b,s: a*np.cos(s*t)+b*np.sin(s*t); go=1-(1-np.clip((f-324-(-x+540)/1080*16)/34,0,1))**3; am=1+16*(1-go)**1.5
    iy=np.clip(h,0,TH-1); ix=x+TW/2; L=lambda a: RM(a,ix,iy,cv2.INTER_LINEAR); w1=L(k(n[0],n[1],1.3))*(1.5+3.*d)*am; w2=L(k(n[2],n[3],2.1))*(.5+1.2*d)*am
    # screen is rolled 180 deg: letters are laid upside down here so they stand upright there
    T=RM(_t['w'],(W/2-x)+w1+w2,h+300+w2*.4,cv2.INTER_LINEAR); T=cv2.GaussianBlur(T,(0,0),sigmaX=1.6,sigmaY=.8); sl=L(k(n[4],n[5],1.6)); T=T*np.clip(1-.20*np.clip(sl-.5,0,2)-.8*(1-go)*np.clip(sl+.3,0,1),.05,1.2)*(.70+.50*d)*sm(go,0,.8)*(h>0)
    fl=1+.5*np.exp(-((f-356)/7)**2); T=T*fl; return T[...,None],cv2.GaussianBlur(T,(0,0),34)[...,None]
def linear(f):
    roll=io(f,196,234)
    if roll<=0: return scene(f,W,H)
    if roll>=1: return scene(f,W,H)[::-1,::-1]
    S=1500; o=scene(f,S,S); acc=0; n=9
    for j in range(n):
        r=io(f+(j/(n-1)-.5)*.62,196,234); z=1+.36*np.sin(np.pi*r)**1.3; M=cv2.getRotationMatrix2D((S/2,S/2),-180*r,z); M[0,2]-=(S-W)/2; M[1,2]-=(S-H)/2; acc=acc+cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)/n
    return acc
def line(img,items,a,dy):
    if a<=0: return img
    t=C.text(img,[(s,fo,y+dy,co,tr) for s,fo,y,co,tr in items]); return img+(t-img)*a
def frame(f):
    global PUD
    if f<101 and 'PUD' not in globals():
        g=cv2.imread(D+'pud/13825534.jpg').astype(np.float32)/255; g=g**2.2; l=cv2.GaussianBlur(g,(0,0),1.0).mean(2); n,Lb,st,_=cv2.connectedComponentsWithStats((l>.16).astype(np.uint8)); i=1+np.argmax(st[1:,4]); m=(Lb==i).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); PUD=(g,cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1))
    C.rng=np.random.default_rng(1000+f); x=linear(f); x=x*(1+.10*np.exp(-((f-243)/5)**2)*(f>=240)); o=C.finish(C.bloom(x,.12),mix(2.15,2.3,io(f,196,234)))
    Fn=C.F; wh=(255,255,255); out=1-io(f,184,196)
    for s,y,t0 in(('We see it',1196,112),('before it’s built.',1290,122)): o=line(o,[(s,Fn(900,84),y,wh,-1)],io(f,t0,t0+16)*out,26*(1-eo((f-t0)/20)))
    a=io(f,352,370)
    if a>0: o=o+(C.logo(o,600,66)-o)*a
    o=line(o,[('HAPPY NEW YEAR',Fn(900,88),292,wh,1)],io(f,362,380),22*(1-eo((f-362)/22))); return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        r=[cv2.resize(frame(int(i)),(432,540),interpolation=3) for i in sys.argv[3].split(',')]; [cv2.putText(a,i,(6,532),0,.6,(0,255,255),1) for a,i in zip(r,sys.argv[3].split(','))]; cv2.imwrite(sys.argv[2],np.hstack(r),[1,90])
    else:
        import os,time
        for f in range(*map(int,sys.argv[3:6])):
            p=f'{sys.argv[2]}/{f:04d}.png'
            if os.path.exists(p): continue
            t=time.time(); cv2.imwrite(p[:-4]+'.t.png',frame(f),[16,1]); os.replace(p[:-4]+'.t.png',p); print('FRAME',f,round(time.time()-t,2),flush=True)
