"""Assemble the 63.0 s film. film.py still OUT.jpg f,f,... | film.py chunk K N OUT.mp4 | film.py part A B OUT.mp4 | needs .work/fr (tools/render3d.sh) and .work/fr2, .work/patch (tools/render3d_v2.sh)"""
import sys, os, cv2, numpy as np, functools, subprocess, glob, math; sys.path.insert(0,'video/tools'); cv2.setNumThreads(1)
from PIL import Image, ImageDraw, ImageFont
import cabin
W,H,N=1080,1350,1890; DRAFT=os.environ.get('DRAFT'); FR='.work/fr'
WHITE,GOLD,MAR=(255,255,255),(255,196,60),(94,0,0)
cl=lambda x,a=0.,b=1.: max(a,min(b,x)); sm=lambda f,a,b: (lambda x: x*x*(3-2*x))(cl((f-a)/(b-a))); eo=lambda f,a,b,p=3: 1-(1-cl((f-a)/(b-a)))**p
GR=np.random.default_rng(1).normal(0,1,(4,H,W,1)).astype(np.float32); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=1-.42*np.clip(np.hypot((xx/W-.5)*1.15,yy/H-.5)-.32,0,1)[...,None]**1.1*1.6
def rd(p): a=cv2.imread(p,-1).astype(np.float32)/255; a[...,:3]*=a[...,3:]; return a
def keyed(s,f,im):
    """the first cut's frame with the re-rendered keys set in (feathered inside the patch): 44 YEARS, then 300+ TEAM"""
    for d in(('patch','patch6') if s!='people' else ('patch6',)): im=keyed1(d,s,f,im)
    return im
def keyed1(d,s,f,im):
    q=f'.work/{d}/{s}/{f:04d}'
    if os.path.exists(q+'.skip'): return im
    if not os.path.exists(q+'.png'):
        if DRAFT: return im
        raise SystemExit(f'missing patch {s} {f}')
    n=rd(q+'.png'); h,w=im.shape[:2]; x0,x1,y0,y1=[float(v) for v in open(q+'.box').read().split()]; X=np.arange(w)+.5; Y=np.arange(h)+.5; g=.022*w
    e=lambda t,a,b,lo,hi: np.minimum(1. if lo else np.clip((t-a-2)/g,0,1),1. if hi else np.clip((b-2-t)/g,0,1)); m=(e(X,x0*w,x1*w,x0<=0,x1>=1)*np.ones(w))[None]*(e(Y,(1-y1)*h,(1-y0)*h,y1>=1,y0<=0)*np.ones(h))[:,None]; m=(m*m*(3-2*m))[...,None].astype(np.float32); return im*(1-m)+n*m
@functools.lru_cache(6)
def raw(s,f):
    D=FR if s in('remote','light') else FR+'2'
    if s in('products','people'): D=FR
    if s=='world' and f<240: D=FR+'3'
    p=f'{D}/{s}/{f:04d}.png'
    if os.path.exists(p): return keyed(s,f,rd(p)) if s in('remote','light','people') else rd(p)
    a,b=f'{D}/{s}/{f-1:04d}.png',f'{D}/{s}/{f+1:04d}.png'
    if os.path.exists(a) and os.path.exists(b) and s in('remote','light'): return cabin.between(raw(s,f-1)*255,raw(s,f+1)*255,.5)/255
    if os.path.exists(a) and os.path.exists(b): q=cabin.between(rd(a)*255,rd(b)*255,.5)/255; return q
    if not DRAFT: raise SystemExit(f'missing {s} {f}')
    L=sorted(glob.glob(f'.work/am/{s}/0*.png'),key=lambda q: abs(int(q[-8:-4])-f)); return rd(L[0])
BG={'remote':(.5,.22),'products':(.5,.3),'units':(.5,.30),'world':(.5,.45),'growth':(.5,.5),'people':(.5,.5)}
@functools.lru_cache(8)
def back(s):
    gx,gy=BG[s]; g=np.exp(-(np.hypot((xx/W-gx)*W/H,yy/H-gy)/.36)**2)[...,None]; return (np.array([.010,.006,.050])+g*np.array([.045,.035,.36])).astype(np.float32)
@functools.lru_cache(6)
def scene(s,f):
    a=cv2.resize(raw(s,f),(W,H),interpolation=cv2.INTER_LANCZOS4); a=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.35,0,1)
    if s=='light':
        d=np.hypot((xx/W-.4)*W/H,yy/H-.4)[...,None]; return a[...,:3]+np.array([.975,.98,.985])*(1-.10*d)*(1-a[...,3:])
    im=a[...,:3]+back(s)*(1-a[...,3:]) if s!='remote' or f<300 or f<322 else a[...,:3]+back(s)*(1-a[...,3:])*(1-.93*sm(f,322,328))
    q=cv2.resize(np.clip(im-.62,0,1)*1.5,(W//4,H//4),interpolation=cv2.INTER_AREA); b=sum(cv2.GaussianBlur(q,(0,0),z/4)*k for z,k in((6,.34),(22,.34),(70,.42))); b=cv2.resize(b,(W,H))
    return (1-(1-np.clip(im,0,1))*(1-np.clip(b,0,1)))*VIG
# ---------------------------------------------------------------- type
@functools.lru_cache(None)
def font(s,w): q=ImageFont.truetype('assets/fonts/Montserrat.ttf',s); q.set_variation_by_axes([w]); return q
@functools.lru_cache(None)
def words(t,s,w,c,cx,y,al,tr=0):
    """[(x0,y0,rgba)] one tile per word, baseline-true, optional tracking"""
    fn=font(s,w); sp=fn.getlength(' ')+tr; ww=[[*x] for x in t.split(' ')]; wd=lambda q: sum(fn.getlength(k)+tr for k in q)-tr if tr else fn.getlength(''.join(q)); L=[wd(q) for q in ww]; tot=sum(L)+sp*(len(L)-1); assert tot<1010,(t,tot); x=cx-tot/2 if al=='m' else cx; o=[]
    for q,l in zip(ww,L):
        im=Image.new('RGBA',(int(l)+40,int(s*1.7)),(*c,0)); d=ImageDraw.Draw(im); u=20+(x-math.floor(x))
        if tr:
            for k in q: d.text((u,s*1.2),k,font=fn,fill=(*c,255),anchor='ls'); u+=fn.getlength(k)+tr
        else: d.text((u,s*1.2),''.join(q),font=fn,fill=(*c,255),anchor='ls')
        a=np.asarray(im).astype(np.float32)/255; o.append((math.floor(x)-20,int(y-s*1.2),a[...,[2,1,0,3]])); x+=l+sp
    return o
def put(im,t,x,y,a,dy=0.):
    if a<=.003: return
    h,w=t.shape[:2]
    if dy: t=cv2.warpAffine(t,np.float32([[1,0,0],[0,1,dy%1]]),(w,h)); y+=math.floor(dy)
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    t=t[y0-y:y1-y,x0-x:x1-x]; k=t[...,3:]*a; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-k)+t[...,:3]*k
def say(im,t,s,w,c,y,f,t0,t1=9e9,cx=540,al='m',st=4,tr=0,sh=.55):
    """words rise in one after another, leave together. y = baseline"""
    W_=words(t,s,w,c,cx,y,al,tr); out=1-sm(f,t1-7,t1)
    if f<t0 or out<=0: return
    for i,(x,y0,a) in enumerate(W_):
        k=eo(f,t0+i*st,t0+i*st+14,3); dy=(1-k)*s*.45
        if sh: b=np.dstack([np.zeros_like(a[...,:3]),cv2.GaussianBlur(a[...,3],(0,0),s*.10+3)*sh]); put(im,b,x,y0+3,k*out,dy)
        put(im,a,x,y0,k*out,dy)
# ---------------------------------------------------------------- shots with their type
def shade(im,y0,y1,k): g=np.clip((yy[...,None]-y0)/(y1-y0),0,1); im*=1-k*g
def opening(f):
    im=scene('remote',f).copy(); say(im,'2026',190,900,WHITE,232,f,98,158); say(im,'A YEAR UNDER CONTROL',56,800,GOLD,318,f,108,158,st=5); return im
def products(f):
    im=scene('products',f).copy(); shade(im,1080,1260,.75*sm(f,90,110)); say(im,'PRODUCTS',74,900,WHITE,1262,f,100); say(im,'4 LAUNCHED IN 2026',42,800,GOLD,1318,f,116,st=3); return im
def units(f):
    im=scene('units',f).copy(); say(im,'UNITS SUPPLIED',90,900,WHITE,186,f,64); say(im,'IN ONE YEAR',50,800,GOLD,256,f,78); return im
MK=[('INDIA',12),('SOUTH EAST ASIA',57),('MIDDLE EAST',102),('AFRICA',147),('WESTERN EUROPE',192),('BRAZIL',237),('USA',282)]
def globe(f):
    im=scene('world',f).copy(); shade(im,1050,1300,.8)
    for i,(t,a) in enumerate(MK): say(im,t,88,900,WHITE,1240,f,a,MK[i+1][1]+1 if i<6 else 9e9,st=2)
    say(im,'7 REGIONS, ONE CONTROL',44,800,GOLD,1312,f,22,st=3); return im
def cab(f):
    im=cabin.frame(f).astype(np.float32); hi=cv2.resize(np.clip(im-.72,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA); im=1-(1-np.clip(im,0,1))*(1-np.clip(cv2.resize(cv2.GaussianBlur(hi,(0,0),9),(W,H))*.8,0,1)); i,a,t0=cabin.label(f)
    t=cabin.LAB[i]; s=68 if len(t)<19 else 64; e=(CUTS:=[0]+cabin.CUT+[340])[i+1]; say(im,t,s,900,WHITE,124,f,t0+(12 if i==0 else 2),e+1 if i<6 else 9e9,st=3,sh=.8); return im
def growth(f):
    im=scene('growth',f).copy(); say(im,'44 YEARS',138,900,WHITE,1070,f,42); say(im,'IN BUSINESS',58,800,GOLD,1158,f,54); return im
def people(f): return scene('people',f).copy()
@functools.lru_cache(4)
def button(f):
    a=raw('light',f); g=(a[...,1]>.55)&(a[...,2]<.35)&(a[...,0]<.5); y,x=np.nonzero(g); return x.mean()/a.shape[1]*W,y.mean()/a.shape[0]*H
def stop(f):
    if f<372: return scene('remote',f).copy()
    l=scene('light',f)
    if f>=390: return l.copy()
    d=scene('remote',f); bx,by=button(f); r=eo(f,371.5,390,1.35)*1900; q=np.hypot(xx-bx,yy-by)[...,None]; m=1/(1+np.exp(np.clip((q-r)/(30+r*.07),-30,30))); ring=np.exp(-((q-r)/(40+r*.10))**2)*(1-sm(f,382,390))
    return np.clip(d*(1-m)+l*m+ring*np.array([.80,.95,1.])*.9,0,1.2)
# ---------------------------------------------------------------- ending: the hall at sunrise
def cut(p,box):                                            # the client's own artwork, lifted off its pale background
    a=cv2.imread(p)[box[1]:box[3],box[0]:box[2]].astype(np.float32)/255; k=np.clip((.86-a[...,1])/(.86-.05),0,1); c=np.zeros_like(a); c[:]=(.0,.0,.345); return np.dstack([c,k])
@functools.lru_cache(None)
def endset():
    h=cv2.resize(cv2.imread('video/plates/hall.png'),(1200,1800),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255; hero=rd(f'{FR}4/hero/0000.png') if os.path.exists(f'{FR}4/hero/0000.png') else rd(sorted(glob.glob('.work/am/light/*.png'))[-1]); lg=cut('.work/logo_a.png',(70,430,1010,700)); ys,xs=np.nonzero(lg[...,3]>.3); lg=lg[max(ys.min()-6,0):ys.max()+6,max(xs.min()-6,0):xs.max()+6]
    ft=cv2.imread('.work/logo_a.png')[1258:].astype(np.float32)/255; return h,hero,lg,ft
def ending(f):
    h,hero,lg,ft=endset(); z=.98-.05*f/270; hb=cv2.GaussianBlur(h,(0,0),2+4*sm(f,112,146)); M=np.float32([[z,0,540-600*z],[0,z,560-760*z]]); im=cv2.warpAffine(hb,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    sun=np.exp(-(((xx-560)/520)**2+((yy-600)/420)**2))[...,None]; im=1-(1-im)*(1-sun*np.array([.30,.42,.55])*.55); q=np.clip(1-(yy-520)/420,0,1)[...,None]; w=(.80+.12*sm(f,112,146))*q+.12; im=im*(1-w)+np.array([.985,.99,1.])*w
    rise=(lambda x:x*x*x*(x*(6*x-15)+10))(cl(f/40)); wb=1-sm(f,2,34); d=np.hypot((xx/W-.4)*W/H,yy/H-.4)[...,None]; im=im*(1-wb)+np.array([.965,.97,.975])*(1-.10*d)*wb; hh,hw=hero.shape[:2]; s=1+(.80+.02*f/270-1)*rise; k=s*W/hw; HM=np.float32([[k,0,540-hw*k*.5],[0,k,675+215*rise-hh*k*.5]]); gx=np.arange(hw)/hw; gy=np.arange(hh)/hh; e=lambda g,m:np.clip(np.minimum(g,1-g)/m,0,1); q=(lambda v:v*v*(3-2*v))(e(gx,.20)[None,:]*e(gy,.16)[:,None])[...,None]; op=np.clip((hero[...,3:]-.90)/.08,0,1); q=1-(1-np.maximum(q,op))*sm(f,0,9); r=cv2.warpAffine(hero*q.astype(np.float32),HM,(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR); im=r[...,:3]+im*(1-r[...,3:])
    say(im,'THANK YOU',134,900,MAR,232,f,14,128,st=5,sh=0); say(im,'to all our customers and suppliers.',48,700,(40,14,16),312,f,28,128,st=2,sh=0); say(im,'We are where we are because of you.',48,700,(40,14,16),380,f,44,128,st=2,sh=0)
    a=eo(f,132,154,3)
    if a>0:
        k=(.96+.04*a)*930/lg.shape[1]; L=cv2.warpAffine(lg,np.float32([[k,0,540-lg.shape[1]*k/2],[0,k,64+(1-a)*26]]),(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderValue=(0,0,.345,0)); al=L[...,3:].clip(0,1)*sm(f,132,146)
        im=im*(1-al)+np.array([0,0,.345])*al
        x=-300+1700*sm(f,158,192); gl=np.exp(-((xx-yy*.35-x)/46)**2)[...,None]*al; im=im+gl*np.array([.45,.55,.75])
    say(im,'HAPPY NEW YEAR 2027',68,900,MAR,418,f,150,st=4,sh=0); say(im,'We will always stand by our products.',44,700,(40,14,16),482,f,164,st=2,sh=0)
    fy=int(round(92*(1-eo(f,144,166,3)))); 
    if fy<92: im[1258+fy:]=ft[:92-fy]
    return im
# ---------------------------------------------------------------- edit
def key(k): return lambda f: scene('remote',200+20*k+f).copy()
SH=[(0,180,opening),(180,340,products),(340,360,key(0)),(360,510,units),(510,840,globe),(840,1180,cab),(1180,1200,key(1)),(1200,1300,growth),(1300,1320,key(2)),(1320,1500,people),(1500,1620,lambda f: stop(300+f)),(1620,1890,ending)]
def zoomblur(im,k,s0):
    o=0
    for i in range(7): z=s0*(1+k*i/6); o=o+cv2.warpAffine(im,np.float32([[z,0,540*(1-z)],[0,z,675*(1-z)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return o/7
def shot(i,F): a,b,fn=SH[i]; return fn(min(max(F-a,0),b-a-1))
def rmask(k):                                              # the key opens up: a rounded key-shaped window grows to full frame
    w,h=(300+(W+260-300)*k)/2,(220+(H+260-220)*k)/2; r=70+60*k; d=np.hypot(np.maximum(np.abs(xx-540)-w+r,0),np.maximum(np.abs(yy-675)-h+r,0))-r; return np.clip(.5-d,0,1)[...,None],d[...,None]
def frame(F):
    i=next(i for i,(a,b,_) in enumerate(SH) if a<=F<b); a,b,_=SH[i]; im=shot(i,F)
    if a in(180,360,1200,1320) and F<a+9:                   # key opens into the scene
        k=sm(F-a+1,0,9); p=zoomblur(SH[i-1][2](SH[i-1][1]-SH[i-1][0]-1),.03,1+.10*k); m,d=rmask(k**1.25); c=np.array([.25,.80,1.]); im=p*(1-m)+zoomblur(im,.02*(1-k),1.10-.10*k)*m; im=im+np.exp(-(d/9)**2)*c*.8*(1-k**3)
    elif a in(340,1180,1300) and F<a+4: im=shot(i-1,a-1)*(1-(F-a+1)/5)+im*((F-a+1)/5)
    for c in(510,840,1500):                                 # push through
        if c-6<=F<c: k=((F-c+7)/7)**2; im=zoomblur(im,.16*k,1+.30*k)
        if c<=F<c+7: k=(1-(F-c)/7)**2; im=zoomblur(im,.12*k,1+.12*k); k2=(F-c+1)/4; im=im if k2>=1 else im*k2+zoomblur(shot(i-1,c-1),.16,1.3+.05*(F-c))*(1-k2)
    if 1620<=F<1626: k=(F-1619)/7; im=SH[10][2](119)*(1-k)+im*k
    if F<8: im=im*sm(F,-3,8)
    im=im+GR[F%4]*(.0075 if not 1620<=F else .004); return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        r=[cv2.resize(frame(int(x)),None,fx=float(os.environ.get('Z','.3')),fy=float(os.environ.get('Z','.3')),interpolation=3) for x in sys.argv[3].split(',')]; n=int(os.environ.get('C','8')); r+=[r[0]*0]*(-len(r)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
    else:
        k,n,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; a,b=(k,n) if sys.argv[1]=='part' else (N*k//n,N*(k+1)//n)
        p=subprocess.Popen(f'ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 12 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv {o}'.replace('-nostdin ','').split(),stdin=subprocess.PIPE)
        for F in range(a,b): p.stdin.write(frame(F).tobytes())
        p.stdin.close(); assert p.wait()==0; print('ok',a,b)
