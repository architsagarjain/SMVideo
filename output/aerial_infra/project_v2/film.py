import numpy as np, cv2, math, subprocess, sys
cv2.setNumThreads(1)
W,H,FPS,K=1080,1920,30,1080/941
rd=lambda f:cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB).astype(np.float32)
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
c01=lambda x:min(max(x,0.),1.)
ss=lambda x:(lambda u:u*u*(3-2*u))(c01(x))
eo=lambda x:1-(1-c01(x))**3
def back(x,c=1.4): x=c01(x); return 1+(c+1)*(x-1)**3+c*(x-1)**2
npss=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
HIT=3.125
N,D,Pn,Pd=rd('night.png'),rd('dawn.png'),rd('Pn.png'),rd('Pd.png')
r=np.zeros((H,W),np.float32); r[int(150*K):int(840*K),int(90*K):int(850*K)]=1; r=G(r,45)[...,None]; big=G(Pd,55)
r*=np.clip((900-yy)/90,0,1)[...,None]; Pd=Pd*(1-r)+big*r
Z=np.load('lift.npz'); jibA,boomA,turA=Z['jib'],Z['boom'],Z['turret']; T=np.load('t27.npz'); six=np.load('six.npy').astype(np.float32)
A=np.vstack([np.load('A.npy'),[0,0,1]]); Ai=np.linalg.inv(A)
# ---------- night layers
Dn=N-Pn; ya,yb=int(T['y0']),int(T['y1']); D27=np.maximum(Dn[ya:yb],0)
top27=np.clip((yy[ya:yb]-598*K)/6,0,1); D27*=(np.where(xx[ya:yb]<880*K,top27,1))[...,None]; D27*=np.clip((870*K-yy[ya:yb])/6,0,1)[...,None]
def reg(L,x0,y0,x1,y1):
    x0,y0,x1,y1=[int(v*K) for v in (x0,y0,x1,y1)]; return (slice(y0,y1),slice(x0,x1)),L[y0:y1,x0:x1]
rH=(slice(int(375*K),int(606*K)),slice(0,W)); DH=np.maximum(Dn[rH],0)
hx=[(262,343),(343,440),(440,523),(523,606),(606,710)]; nx=[(60,242),(242,330),(330,452),(452,592),(592,662),(662,757),(757,941)]
lt=np.full(DH.shape[:2],0,np.int32); Y=yy[rH]/K; X=xx[rH]/K
for i,(a,b) in enumerate(hx): lt[(Y<485)&(X>=a)&(X<b)]=i
for i,(a,b) in enumerate(nx): lt[((Y>=485)|(X<250)&(Y>470)|(X>740)&(Y>440))&(X>=a)&(X<b)]=5+i
lt[(Y<485)&(X<262)&(Y<=470)]=0; lt[(Y<485)&(X>710)&~((X>740)&(Y>440))]=4
LW=[np.clip(G((lt==i).astype(np.float32),2),0,1)[...,None] for i in range(12)]
rL,DL=reg(Dn,240,60,700,360); rT,DT=reg(Dn,60,872,900,908); DL=np.maximum(DL,0); DT=np.maximum(DT,0); rR,DR=reg(Dn,330,908,640,1003)
DR=np.maximum(DR,0)*(1-np.clip(G(cv2.dilate((jibA+boomA)[rR],np.ones((5,5))),1),0,1))[...,None]*np.clip((xx[rR]-396)/6,0,1)[...,None]
rB,DB=reg(Dn,100,1468,842,1556)
textdim=np.clip(G((np.abs(Dn).max(2)>40).astype(np.float32)*(yy<905*K),7)*2.6,0,1); 
rng=np.random.default_rng(11)
def sample(L,n,off=(0,0),th=70):
    v=L.max(2); y,x=np.where(v>th); i=rng.choice(len(y),n); return np.stack([x[i]+off[0],y[i]+off[1]],1).astype(np.float32)
P6=sample(six,1500,th=60); a_=rng.uniform(0,6.283,1500); s_=rng.gamma(2.2,170,1500); V6=np.stack([np.cos(a_)*s_,np.sin(a_)*s_-90],1)+(P6-np.array([809,820]))*2.2; S6=rng.uniform(.6,1.7,1500)
PH=[sample(DH*LW[i],110,(0,rH[0].start)) for i in range(12)]; P27=[sample(D27,110,(0,ya)) for i in range(12)]; CU=rng.uniform(-1,1,(12,110)); DLY=rng.uniform(0,.35,(12,110))
wm=np.stack([T[f'w{i}'] for i in range(5)],2); pmx=[T[f'p{i}'] for i in range(5)]; cp=[T[f'c{i}'] for i in range(5)]
sh=int(round(280*K)); C2=np.zeros_like(D27); C2[:,sh:]=(D27*wm[...,0:1])[:,:-sh]
def spline(p,n=400):
    p=np.array(p,float)*K; q=np.r_[p[:1],p,p[-1:]]; o=[]
    for i in range(len(p)-1):
        a,b,c,d=q[i:i+4]; u=np.linspace(0,1,60)[:,None]; o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    o=np.concatenate(o); d=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))]; s=np.linspace(0,d[-1],n); return np.stack([np.interp(s,d,o[:,0]),np.interp(s,d,o[:,1])],1)
FL=spline([(345,992),(420,963),(520,935),(620,914),(740,900),(845,868),(885,800),(835,738),(705,715)])
GL=[(rng.uniform(20,W-20),rng.uniform(40,1350),rng.uniform(.5,1),rng.uniform(1,4),rng.uniform(0,6.28)) for _ in range(46)]
def glow(im,x,y,rad,col,a):
    R=int(rad*3); x0,x1,y0,y1=max(int(x)-R,0),min(int(x)+R,W),max(int(y)-R,0),min(int(y)+R,H)
    if x1<=x0 or y1<=y0 or a<=0: return
    im[y0:y1,x0:x1]+=(np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(rad*rad))*a)[...,None]*np.array(col,np.float32)
def flare(im,x,y,s,a,col=(255,215,150)):
    if a<=0: return
    glow(im,x,y,7*s,(255,250,235),a*1.3); glow(im,x,y,34*s,col,a*.55)
    for lx,ly in ((150*s,2.2),(2.2,95*s)):
        x0,x1,y0,y1=max(int(x-lx*2.4),0),min(int(x+lx*2.4)+1,W),max(int(y-ly*2.4)-1,0),min(int(y+ly*2.4)+2,H)
        if x1>x0 and y1>y0: im[y0:y1,x0:x1]+=(np.exp(-np.abs(xx[y0:y1,x0:x1]-x)/lx*2.6-np.abs(yy[y0:y1,x0:x1]-y)/ly*2.6)*a)[...,None]*np.array(col,np.float32)
class Pts:
    def __init__(s): s.c=np.zeros((H,W,3),np.uint8); s.any=False
    def dots(s,p,a,col,size=1.):
        s.any=True; size=np.broadcast_to(size,len(p)); a=np.broadcast_to(a,len(p))
        for (x,y),v,z in zip(p,a,size):
            if v>.03 and -5<x<W+5 and -5<y<H+5: cv2.circle(s.c,(int(x*16),int(y*16)),int(z*16),tuple(int(min(255,c*min(v,1))) for c in col),-1,cv2.LINE_AA,4)
    def lines(s,p,q,a,col,w=2):
        s.any=True
        for (x,y),(u,v),z in zip(p,q,a):
            if z>.03: cv2.line(s.c,(int(x*16),int(y*16)),(int(u*16),int(v*16)),tuple(int(min(255,c*z)) for c in col),w,cv2.LINE_AA,4)
    def out(s,k=1.,b=5,g=1.5):
        f=s.c.astype(np.float32); sm=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA); return (f+cv2.resize(G(sm,b/2),(W,H))*g)*k
FW=[(5.625,140,330,205,0),(6.5,950,300,205,1),(7.3,130,1080,180,0),(7.95,935,250,215,0),(8.6,130,270,205,1),(9.05,1000,1070,180,0)]
CO=[(255,190,95),(255,240,215),(95,150,255)]
FD=[]
for i,_ in enumerate(FW):
    g=np.random.default_rng(100+i); m=105; z=g.uniform(-1,1,m); a=g.uniform(0,6.283,m); q=np.sqrt(1-z*z); FD.append((np.stack([np.cos(a)*q,np.sin(a)*q],1)*g.uniform(.82,1.05,(m,1)),g.uniform(0,6.28,m)))
DUST=rng.normal(0,1,(420,2)); DU=rng.uniform(0,1,420)
RP=np.clip((yy[1670:]-1670)/60,0,1)*(1-np.clip(G(cv2.dilate((np.abs(Dn).max(2)>22).astype(np.float32),np.ones((9,9))),4)[1670:]*1.3,0,1))
def night(t):
    amb=.62+.38*ss((t-HIT)/.5)
    im=Pn*amb
    tw=im; 
    for x,y,a,f,ph in GL: 
        v=a*max(0,math.sin(t*f+ph))**3*.5
        if v>.04: flare(im,x,y,.16,v)
    out=1-ss((t-9.35)/.5)          # everything written fades as dawn arrives
    # fireworks + reflection
    if 5.4<t<11:
        p=Pts()
        for (t0,x,y,R,c),(d,ph) in zip(FW,FD):
            u=t-t0
            if -.55<u<0:
                v=(u+.55)/.55; hy=1560+(y-1560)*eo(v); p.lines([(x,hy+70*(1-v)+10)],[(x,hy)],[.4],(255,215,150),1)
            if 0<=u<2.1:
                f=lambda q:np.array([x,y])+d*R*1.15*(1-math.exp(-2.6*max(q,0)))+np.array([0,42*max(q,0)**2])
                a=(max(0,1-u/1.65)**1.25)*(1-.6*ss((u-.6)/.4)*(np.sin(t*38+ph)>0))*np.ones(len(d)); p.lines(f(u-.10),f(u-.03),a*.55,CO[c],1); p.lines(f(u-.045),f(u),a,CO[c],2); p.dots(f(u),a*.8,(255,240,215),.8)
                if u<.16: glow(im,x,y,60,CO[c],(1-u/.16)*.28)
        if p.any:
            F=p.out(1.,7,1.7); dim=(1-.96*textdim*ss((t-5.2)/.8)*out)[...,None]; im+=F*dim*(1-turA)[...,None]*.55
            h=1594; ref=F[h-(H-h)*3:h][::-1]; ref=cv2.resize(ref,(W,H-h)); ref=cv2.blur(ref,(9,61)); fl=(1-np.clip(turA[h:]*1.5,0,1))[...,None]; im[h:]+=ref*.8*fl
    # jointed boom
    th=17*(1-ss((t-.45)/1.75)); th+=.5*math.exp(-max(t-2.2,0)*5)*math.sin(max(t-2.2,0)*22)*(t>2.2)
    lit=.30+.70*npss((t-.25)*1.1-(1-xx/W)*.35) if t<2 else 1.
    lit=np.asarray(lit,np.float32); lit=lit[...,None] if lit.ndim==2 else lit
    im=im*(1-turA[...,None])+(N*lit)*turA[...,None]
    dx=dy=0.
    R=cv2.getRotationMatrix2D((737.,1397.),th,1.); ap=R@np.array([466,1172,1]); dx,dy=ap[0]-466,ap[1]-1172
    y0,y1=950,1560
    def put(al,Mx):
        nonlocal im
        if th<.01 and abs(dx)<.05: a,s=al,N
        else: a=cv2.warpAffine(al,Mx,(W,H)); s=cv2.warpAffine(N,Mx,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        a=a[y0:y1,:,None]; im[y0:y1]=im[y0:y1]*(1-a)+s[y0:y1]*(lit[y0:y1] if lit.ndim==3 else lit)*a
    put(boomA,R); ta=turA[y0:y1,:,None]; im[y0:y1]=im[y0:y1]*(1-ta)+(N[y0:y1]*(lit[y0:y1] if lit.ndim==3 else lit))*ta
    put(jibA,np.float64([[1,0,dx],[0,1,dy]]))
    # 202_ : old lights -> gold
    B=im[ya:yb]
    for i in range(5):
        if i<3:
            k=ss((t-HIT-.10*(2-i))/.22); fk=.74+.13*math.sin(t*31+i*2)*(math.sin(t*7+i*4)>.45); q=fk*(1-k)+k*(1+1.8*math.exp(-max(t-HIT-.10*(2-i),0)*4.5)); lay=D27
            if k<1: lay=D27*np.array([1,.93+.07*k,.86+.14*k],np.float32)
            if i==2:
                sw=ss((t-4.35)/.35)
                if sw<1: B+=C2*np.array([1,.93+.07*k,.86+.14*k],np.float32)*(q*(1-sw)); q=q*sw
        else:
            s0,d0=((3.32,.62),(3.95,1.05))[i-3]; pr=(t-s0)/d0
            if pr<=0: continue
            pr=pr if i==3 else 1-(1-pr)**1.5 if pr<1 else pr
            rv=np.clip((pr*1.08-pmx[i])/.05,0,1); hot=1+1.7*np.exp(-np.clip(pr*1.08-pmx[i],0,9)*(d0*5)); q=(rv*hot)[...,None]; lay=D27
        B+=lay*(wm[...,i:i+1]*q*out)
    if t>HIT: B+=D27*(.10*math.sin(t*5)+.02)*out*ss((t-5)/1)
    # HAPPY NEW YEAR, letter by letter from sparks
    pt=Pts()
    if t>4.2:
        B=im[rH]
        for i in range(12):
            ti=5.0+.082*i; u=t-ti
            if u>0: B+=DH*LW[i]*(ss(u/.16)*(1+2.6*math.exp(-u*5.5))*out)
            v=np.clip((u+.75-DLY[i]*.4)/(.75-DLY[i]*.4+.04),0,1)
            if -.75<u<.1:
                e=v**2.2; p=P27[i]*(1-e)[:,None]+PH[i]*e[:,None]; n=PH[i]-P27[i]; n=np.stack([-n[:,1],n[:,0]],1); p=p+n*(np.sin(np.pi*e)*CU[i]*.35)[:,None]; pt.dots(p,np.where((v>0)&(v<1),.95,0),(255,215,140),1.7)
        for (x,y,t0) in ((283,433,5.42),(133,495,5.6),(817,495,5.98)): flare(im,x*K,y*K,1.5,(1.5*math.exp(-abs(t-t0)*4)+(.10+.08*math.sin(t*3+x))*(t>t0))*out)
    if t>6.2: q=ss((t-6.25)/.55)*out; im[rL]+=DL*(q*(1+1.4*math.exp(-max(t-6.45,0)*4))); 
    if 6.3<t<7.3:
        u=(t-6.3)/.95
        for k in range(16):
            w=ss(u)-k*.012; a=-1.57+6.283*w
            if 0<w<1: glow(im,472*K+103*np.cos(a),193*K+103*np.sin(a),6,(255,230,170),(1-k/16)*.9)
    if t>6.8: hw=eo((t-6.85)/.75)*480*K; im[rT]+=DT*(np.clip((hw-np.abs(xx[rT]-W/2))/70,0,1)*out)[...,None]
    if t>7.2: hw=back((t-7.25)/.6,.9)*430*K; im[rB]+=DB*(np.clip((hw-np.abs(xx[rB]-471*K))/24,0,1)*out)[...,None]
    # spark
    sx,sy=396+dx,1134+dy
    if 1.45<t<HIT+.02:
        if t<2.5:
            a=ss((t-1.5)/.9); flare(im,sx,sy,.35+1.1*a,(.5+.12*math.sin(t*40))*a+.25*a*a)
            n=int(60*a); g=np.random.default_rng(int(t*30)); an=g.uniform(0,6.28,n); rr=g.uniform(10,90,n)*a; pt.dots(np.stack([sx+np.cos(an)*rr,sy+np.sin(an)*rr],1),g.uniform(.3,1,n),(255,210,130),1.2)
    if 2.5<=t:
        u=c01((t-2.5)/(HIT-2.5)); e=u**1.35; h=e*399
        im[rR]+=DR*(np.clip((FL[int(h)][0]-xx[rR]+30)/40,0,1)*(1+1.2*math.exp(-(t-2.5)*2.5)) if e<.4 else np.full(DR.shape[:2],1+1.2*math.exp(-(t-2.5)*2.5)))[...,None]*out
        if t<HIT+.6:
            fa=1-ss((t-HIT)/.6); i=np.arange(0,int(h)+1,2); age=(h-i)/399; tl=np.exp(-age*3.2)*fa
            for j in range(3): pt.lines(FL[i[:-1]]+j-1,FL[i[1:]]+j-1,tl[:-1]*(1,.8,.5)[j],(255,205,120),3 if j==0 else 1)
            m=DU*399<h; ii=(DU[m]*399).astype(int); ag=(h-ii)/399; pt.dots(FL[ii]+DUST[m]*(4+34*ag[:,None])+np.stack([0*ag,50*ag**2],1),np.exp(-ag*2.6)*fa*.9,(255,205,125),1.25)
        if u<1: flare(im,*FL[int(h)],1.5,1.25)
    if HIT<=t<HIT+1.9:
        u=t-HIT; k=(1-math.exp(-2.4*u))/2.4; p=P6+V6*k+np.array([0,170*u*u]); p0=P6+V6*((1-math.exp(-2.4*max(u-.03,0)))/2.4)+np.array([0,170*max(u-.03,0)**2]); a=np.clip(1-u/1.7,0,1)**1.2*S6; pt.lines(p0,p,a,(255,205,125),2)
        glow(im,809,820,90+500*u,(255,215,150),1.7*math.exp(-u*7))
        rr=1500*(1-math.exp(-1.6*u)); d=np.hypot(xx-809,yy-820); im+=(np.exp(-((d-rr)/(8+40*u))**2)*.75*math.exp(-u*3.6))[...,None]*np.array((255,215,150),np.float32)
    if t<HIT: q=.80+.16*math.sin(t*27)*(math.sin(t*9)>.4)+.5*ss((t-2.7)/.4); im+=six*q*np.array([1,.9,.8],np.float32)
    for s0,d0,pp in ((3.32,.62,cp[3]),(3.95,1.05,cp[4])):
        pr=(t-s0)/d0
        if 0<pr<1:
            if s0>3.5: pr=1-(1-pr)**1.5
            x,y=pp[int(pr*299)]; flare(im,x,y,1.05,1.1); n=90; g=np.random.default_rng(int(t*30)+7); k=np.clip(pr-g.uniform(0,.35,n),0,1); q=pp[(k*299).astype(int)]; pt.dots(q+g.normal(0,1,(n,2))*(6+60*(pr-k))[:,None]+np.stack([0*k,110*(pr-k)],1),1-(pr-k)/.36,(255,210,130),1.4)
    if pt.any: im+=pt.out(1.,5,1.6)
    # living floor
    mx=xx[1670:]+RP*(2.2*np.sin(yy[1670:]*.11+t*2.4)+1.4*np.sin(yy[1670:]*.23-t*3.1))
    im[1670:]=cv2.remap(im[1670:].astype(np.float32),mx.astype(np.float32),yy[1670:]-1670,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if t>8.9: a=ss((t-8.9)/1.1); im+=(np.exp(-((yy-1592)/(60+260*a))**2)*np.exp(-((xx-560)/620)**2)*a*.38)[...,None]*np.array((255,165,80),np.float32)
    return im
# ---------- dawn
Dd=D-Pd; Dd*=(np.abs(Dd).max(2,keepdims=True)>3)
def dl(x0,y0,x1,y1): return reg(Dd,x0,y0,x1,y1)
dL=dl(270,168,670,425); dH=dl(230,460,720,566); dN=dl(140,567,810,667); dY=dl(312,668,632,768); dln=dl(100,708,311,727); drn=dl(633,708,840,727); dT=dl(175,778,770,826); dB=dl(100,1408,842,1498)
Yl=np.abs(dY[1]).max(2)>30
# end-cut headline, set to match the artwork's own lettering
from PIL import Image, ImageDraw, ImageFont
import os
def headline(txt,cap_top,cap_bot,width=None):
    q=4; ft=lambda z:ImageFont.truetype(os.environ.get('HF','../fonts/y_figtree/package/files/figtree-latin-900-normal.woff'),z)
    capt=(cap_bot-cap_top)*K*q; b=ft(1000).getbbox('H'); f=ft(int(1000*capt/(b[3]-b[1]))); b=f.getbbox('H'); m=Image.new('L',(W*q,int(capt*1.5)),0); d=ImageDraw.Draw(m)
    tr=-.012*capt; w=sum(f.getlength(c) for c in txt)+tr*(len(txt)-1); x=470.5*K*q-w/2; print(txt,'width',round(w/q/K))
    for i,c in enumerate(txt): d.text((x,int(capt*.2)-b[1]),c,font=f,fill=255); x+=f.getlength(txt[i:i+2])-f.getlength(txt[i+1:i+2])+tr if i+1<len(txt) else 0
    a=cv2.resize(np.asarray(m),(W,m.size[1]//q),interpolation=cv2.INTER_AREA).astype(np.float32)/255; y0=int(round(cap_top*K-capt*.2/q)); F=np.zeros((H,W),np.float32); F[y0:y0+a.shape[0]]=a; return F
NAVY=np.median(D[int(470*K):int(660*K),int(160*K):int(790*K)].reshape(-1,3)[(D[int(470*K):int(660*K),int(160*K):int(790*K)].max(2)<125).ravel()],0)
HL=headline('THE ONLY',470,558)+headline('WAY IS UP',575,662); DHL=(NAVY-Pd)*np.clip(HL,0,1)[...,None]
dH=reg(DHL,60,460,881,566); dN=reg(DHL,60,567,881,667)
SUN=(440.5*K,1125*K); dS=np.hypot(xx-SUN[0],yy-SUN[1]); aS=np.arctan2(yy-SUN[1],xx-SUN[0]); lift_d=cv2.imread('dawn_lift.png',0).astype(np.float32)[...,None]/255
def slide(im,L,p,frac=1.):
    if p<=0: return
    r,d=L; h=d.shape[0]; dy=int(round((1-eo(p))*h*frac)); 
    if dy<h: im[r[0].start+dy:r[0].stop,r[1]]+=d[:h-dy]*ss(p*2.5)
def dawn(t):
    im=Pd.copy(); T0=10.625
    ry=(.5+.5*np.cos(aS*13+t*.22+1.3*np.sin(aS*3-t*.1)))**3*np.exp(-dS/620)*(yy<1470); im+=((ry*11+np.exp(-(dS/210)**2)*(7+5*math.sin(t*1.7)))[...,None]*(1-lift_d*.8))*np.array((1,.8,.45),np.float32)
    for i in range(6):   # birds
        q=t-9.9; x=1130-(q*62)-i*30+14*math.sin(i*2.4); y=985+(i%3)*24+i*7-q*9; f=math.sin(t*(8+i*.5)+i*1.7); s=8-(i%3)*1.4
        pts=np.array([(x-2*s,y-s*f),(x-s,y-s*.55*f-1.5),(x,y),(x+s,y-s*.55*f-1.5),(x+2*s,y-s*f)])*16
        if 2*s<x<W-2*s: cv2.polylines(im,[pts.astype(np.int32)],False,(95,72,66),2,cv2.LINE_8,4)
    u=(t-T0-.35)/.6
    if u>0:
        r,d=dL; m=cv2.getRotationMatrix2D((d.shape[1]/2,d.shape[0]/2),0,.9+.1*back(u)); im[r]+=cv2.warpAffine(d,m,(d.shape[1],d.shape[0]),flags=cv2.INTER_CUBIC)*ss(u*1.4)
    slide(im,dH,(t-T0)/.5); slide(im,dN,(t-T0-.16)/.5)
    u=(t-T0-.5)/.5
    if u>0: r,d=dY; m=cv2.getRotationMatrix2D((d.shape[1]/2,d.shape[0]/2),0,.72+.28*back(u,2.)); im[r]+=cv2.warpAffine(d,m,(d.shape[1],d.shape[0]),flags=cv2.INTER_CUBIC)*ss(u*2)
    u=eo((t-T0-.75)/.55); 
    if t>T0+.75:
        r,d=dln; im[r]+=d*(np.clip((xx[r]-(308*K-u*192*K))/6,0,1))[...,None]; r,d=drn; im[r]+=d*(np.clip(((637*K+u*192*K)-xx[r])/6,0,1))[...,None]
    slide(im,dT,(t-T0-.95)/.5,.6)
    u=(t-T0-1.05)/.6
    if u>0: r,d=dB; im[r]+=d*np.clip((back(u,.9)*362*K-np.abs(xx[r]-470.5*K))/14,0,1)[...,None]
    for s0 in (12.7,14.0):
        u=(t-s0)/.8
        if 0<u<1:
            r,d=dY; b=np.exp(-((xx[r]-(300*K+u*380*K)+(yy[r]-820)*.4)/26)**2)*Yl*.75; im[r]+=(np.array((255,246,215),np.float32)-im[r])*b[...,None]
    g=np.random.default_rng(5)
    for i in range(24):
        x=(g.uniform(0,W)+t*g.uniform(-14,14))%W; y=900+(g.uniform(0,900)-t*g.uniform(12,34))%900; glow(im,x,y,g.uniform(2,5),(255,225,150),.30*(.5+.5*math.sin(t*g.uniform(1,3)+i)))
    return im
def cam(t):
    z=1.34-.05*ss(t/2.5); cx,cy=590,1190
    u=ss((t-3.25)/2.1); z=z*(1-u)+1.0*u; cx+=(540-cx)*u; cy+=(960-cy)*u
    if HIT<t<HIT+1: z+=.05*math.exp(-(t-HIT)*6)
    z+=.035*ss((t-5)/4.5)+.045*ss((t-9.4)/.7)-.08*ss((t-10.1)/1.4)+.022*c01((t-11.5)/3.5)
    k=9*math.exp(-(t-HIT)*7) if t>HIT else 0; cx+=k*math.sin(t*95); cy+=k*math.cos(t*81)
    h=960/z; w=540/z; cy=min(max(cy,h),H-h); cx=min(max(cx,w),W-w); return np.array([[z,0,540-z*cx],[0,z,960-z*cy],[0,0,1]])
def frame(t):
    C=cam(t); u=ss((t-9.5)/1.45); M=np.eye(3)*(1-u)+A*u; wv=(t-9.55)/1.15
    wa=lambda im,m:cv2.warpAffine(im,m[:2],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101) if np.abs(m-np.eye(3)).max()>1e-4 else im
    if wv<=0: im=wa(night(t),C); da=0; nm=1.
    elif u>=1 and wv>=1.1: im=wa(dawn(t),C); da=1; nm=.12
    else:
        md=C@M@Ai; im=wa(dawn(t),md); s=md@np.array([*SUN,1]); d=np.hypot(xx-s[0],yy-s[1]); da=ss(wv); nm=.12
        if wv<1.25:
            R=2300*wv**1.35; a=npss((R-d)/(260+420*wv))[...,None]; nm=.12+.88*cv2.resize(1-a[...,0],(W,H))[...,None]*.6; im=wa(night(t),C@M)*(1-a)+im*a if a.min()<1 else im
            im+=(np.exp(-((d-R+150)/(120+160*wv))**2)*.20*(1-c01(wv-.1)))[...,None]*np.array((255,190,105),np.float32); glow(im,s[0],s[1],130,(255,205,130),.38*math.sin(math.pi*c01(wv)))
    im=np.clip(im,0,400); sm=cv2.resize(np.clip(im-165,0,235),(W//4,H//4),interpolation=cv2.INTER_AREA); im+=cv2.resize(G(sm,5)*.45+G(sm,20)*.5,(W,H))*nm
    if da<1: im*=1-(.30*(1-da))*np.clip(((xx-540)/760)**2+((yy-960)/1250)**2-.25,0,1)[...,None]
    im=255*(1-np.exp(-np.maximum(im,0)/255*1.0))/(1-math.exp(-1)) if 0 else np.where(im>225,225+30*(1-np.exp(-(im-225)/45)),im)
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='pv':
        ts=[float(x) for x in sys.argv[3:]]; ims=[]
        for t in ts: f=frame(t); cv2.imwrite(f'f_{t}.png',cv2.cvtColor(f,cv2.COLOR_RGB2BGR))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','2','-crf','15','-preset','medium','-pix_fmt','yuv420p',f'seg_{a:03d}.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
