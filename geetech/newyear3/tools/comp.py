"""The Reflection, stills. comp.py OUTDIR 1|2|3|4"""
import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1350; D='.work/ny3/'; WL=2212; K=1.08                                 # plate: 2160 wide, waterline at its bottom edge
c=lambda r,g,b: np.array([b,g,r],np.float32); sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rng=np.random.default_rng(3)
load=lambda n: np.load(D+n+'.npy').astype(np.float32)
def view(P,s,cx,Y0,flip=False,dx=0,dy=0,k=1.):
    """plate sampled at scale s (screen px per plate px), plate column cx mid-frame, waterline on row Y0; flip = mirrored below it"""
    h=(yy-Y0 if flip else Y0-yy)*k+dy; return cv2.remap(P,cx+(xx-W/2+dx)/s,WL-1-np.maximum(h,0)/s,cv2.INTER_AREA if s>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def small(P,s):                                                                  # pre-filter so a reduced plate stays clean
    return cv2.GaussianBlur(P,(0,0),max(.01,.42/s-.25)) if s<.9 else P
def noise(sx,sy,seed):
    r=np.random.default_rng(seed).normal(size=(H,W)).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),sigmaX=sx,sigmaY=sy); return r/r.std()
def ripple(Y0,amp):                                                              # perspective: fine and flat far away, broad near the lens
    d=np.clip((yy-Y0)/(H-Y0),0,1); a=noise(30,3.2,1)*(1-d)+noise(70,9,2)*d; b=noise(110,18,4); return (a*.8+b*.5*d)*amp*(.25+1.3*d),d
def fire(name,cx,cy,s,mul,crop,disc=None):
    f=cv2.imread(D+f'hi/{name}.jpg')[crop[1]:crop[3],crop[0]:crop[2]].astype(np.float32)/255; f=np.clip(f**2.2-.004,0,None); l=f.max(2,keepdims=True); f=np.clip(l*1.25-.02,0,None)*(mul*(1-np.clip(l*.8-.35,0,.55))+np.clip(l*.8-.35,0,.55)*c(1.,.86,.62))
    h,w=f.shape[:2]; e=np.minimum(1,np.minimum(np.minimum(np.arange(w),w-np.arange(w))[None]/(w*.16),np.minimum(np.arange(h),h-np.arange(h))[:,None]/(h*.12))).astype(np.float32); f*=(e*e*(3-2*e))[...,None]
    if disc: Y,X=np.mgrid[0:h,0:w].astype(np.float32); f*=(1-sm(np.hypot(X+crop[0]-disc[0],Y+crop[1]-disc[1]),disc[2]*.72,disc[2]))[...,None]
    M=np.float32([[s,0,cx-w*s/2],[0,s,cy-h*s/2]]); f=cv2.GaussianBlur(f,(0,0),.4/s); return cv2.warpAffine(f,M,(2160,2212),flags=cv2.INTER_LINEAR)
def bloom(x,k=.18): return x+sum(cv2.GaussianBlur(np.clip(x-.55,0,6),(0,0),z)*q for z,q in((5,k),(24,k*.7),(70,k*.45)))
def finish(x,e=2.3,vig=.30,grain=.010):
    x=x*(1-vig*np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H)*1.35,0,1)[...,None]**2.4); x=np.clip(1-np.exp(-x*e),0,1)**(1/2.2); g=cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),.7)[...,None]
    x=x+.16*(x*x*(3-2*x)-x)*2-.012; l=x.mean(2,keepdims=True); x=l+(x-l)*1.14; return np.clip(x+g*grain,0,1)
F=lambda n,z: ImageFont.truetype(f'assets/Montserrat-{n}.ttf',z)
def text(img,items):                                                             # items: (string,font,y,rgb,tracking)
    lay=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay)
    for t,f,y,col,tr in items:
        w=sum(d.textlength(ch,font=f)+tr for ch in t)-tr; x=(W-w)/2
        for ch in t: d.text((x,y),ch,font=f,fill=col+(255,),anchor='ls'); x+=d.textlength(ch,font=f)+tr
    return over(img,np.array(lay))
def over(img,lay):
    a=lay[...,3:].astype(np.float32)/255; sh=cv2.GaussianBlur(a[...,0],(0,0),16)[...,None]; img=img*(1-.42*np.clip(sh,0,1)); return img*(1-a)+lay[...,2::-1].astype(np.float32)/255*a
def logo(img,w,y):
    l=Image.open('assets/gt_logo_wide.png'); a=np.array(l); m=int(a.shape[1]*.247); a[:,m:,:3]=255; a[:,:m,:3]=(236,32,28); l=Image.fromarray(a).resize((w,int(w*l.height/l.width)),Image.LANCZOS); lay=Image.new('RGBA',(W,H)); lay.paste(l,((W-w)//2,y)); return over(img,np.array(lay))
def sky_fire(A,end=False):                                                                 # the fireworks sit in the plate, so the water reflects them too
    G,R=c(1.,.46,.11),c(1.,.045,.03); f=fire('35259855',1430,900,.60,G,(1300,650,3550,3080))*1.25+fire('35259855',640,560,.40,R,(0,650,1950,2700),(840,1610,980))*1.5+fire('35230596',1810,360,.42,R,(1150,850,2900,2300))*.9
    if end: f=fire('35259855',1640,1300,.27,G,(1300,650,3550,3080))*1.15+fire('35259855',1190,1255,.21,R,(0,650,1950,2700),(840,1610,980))*1.6+fire('35259855',1985,1200,.16,R,(0,650,1950,2700),(840,1610,980))*1.4
    glow=cv2.resize(cv2.GaussianBlur(cv2.resize(f,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),32),(2160,2212)); return f,glow
def bridge_mask():                                                               # keeps fireworks behind tower, deck and hills
    s=1.08; E=760; m=np.zeros((2212,2160),np.uint8); q=lambda p: np.array([[int(a*s),int(b*s+E)] for a,b in p],np.int32)
    for p in(((310,230),(378,230),(404,262),(388,650),(385,850),(384,960),(336,1350),(175,1370),(178,930),(205,800),(248,600),(288,400)),((0,846),(2000,866),(2000,936),(0,922)),((860,1215),(1050,1144),(1192,1121),(1445,1126),(1560,1072),(1790,1028),(2000,1062),(2000,1400),(860,1400))): cv2.fillPoly(m,[q(p)],255)
    return 1-cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.2)[...,None]
def word_water(Y0,t,size,yb,persp=1.5):                                          # "2027" as light lying on the water, readable, stretched away from the lens
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); f=F(900,size); w=sum(d.textlength(ch,font=f)-6 for ch in t); x=(W-w)/2
    for ch in t: d.text((x,yb),ch,font=f,fill=255,anchor='ls'); x+=d.textlength(ch,font=f)-6
    return np.array(im).astype(np.float32)/255
def s1():
    s=.5; Y0=742; b=view(small(load('before'),s),s,1080,Y0)*c(.80,.66,.62)
    g=cv2.imread(D+'pud/13825534.jpg').astype(np.float32)/255; g=g**2.2; X0,sx,gy,sy=60,1.36,262,.90; mx,my=X0+(xx+0)*sx,gy+(yy-Y0)*sy; p=cv2.remap(g,mx,my,cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    l=cv2.GaussianBlur(g,(0,0),1.0).mean(2); lab=(l>.16).astype(np.uint8); n,L,st,_=cv2.connectedComponentsWithStats(lab); i=1+np.argmax(st[1:,4]); m=(L==i).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); m=cv2.remap(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1),mx,my,cv2.INTER_LINEAR)[...,None]
    A=load('after'); r,_=ripple(Y0,1.1); A=A*1.15
    ref=view(small(A,s),s,1080,Y0,True,dx=r*.8,dy=r*1.6)*1.42; film=p/ .55
    asp=p*c(1.12,.95,.88)*1.25*(1-.55*sm(yy,Y0+90,Y0))[...,None]+p.mean(2,keepdims=True)*c(.5,.28,.14)*sm(yy,Y0+260,Y0)[...,None]*.9
    lo=asp*(1-m)+(ref*(.90+.10*np.clip(film,0,1.2))+.004)*m; rim=np.clip(cv2.GaussianBlur(m,(0,0),2.2)[...,None]*2-1,-1,1); lo+=np.exp(-(rim/.55)**2)*(1-m)*c(1.,.75,.5)*.05
    e=sm(yy,Y0-16,Y0+8)[...,None]; x=b*(1-e)+lo*e; return finish(bloom(x,.10),2.15)
def s2():
    s=.5; Y0=592; b=view(small(load('before'),s),s,1080,Y0)*c(.80,.66,.62); A=load('after')*1.15; r,d=ripple(Y0,1.5)
    ref=view(small(A,s),s,1080,Y0,True,dx=r*.9,dy=r*2.2)*1.5; e=sm(yy,Y0-2,Y0+2)[...,None]; x=b*(1-e)+ref*e*(1-.35*np.exp(-((yy-Y0)/9)**2))[...,None]; x+=(np.exp(-np.abs(yy-Y0)/1.8)*.05)[...,None]*c(1,.75,.5)
    return text(finish(bloom(x,.12),2.2),[('We see it',F(900,84),1196,(255,255,255),-1),('before it’s built.',F(900,84),1290,(255,255,255),-1)])
def s34(end):
    s=.5; Y0=1010 if not end else 930; A=load('after'); f,gl=sky_fire(A,end); k=1.; mk=bridge_mask(); A=A+(f*k)*mk+gl*(.22 if not end else .10)
    P=small(A,s); Q=cv2.GaussianBlur(P,(0,0),2.2); r,d=ripple(Y0,3.0); up=view(P,s,1080,Y0); v=0
    for j,q in enumerate((-9,-4,0,4,9)): v=v+view(Q,s,1080,Y0,True,dx=r*1.1,dy=r*3.+q*(.4+d*1.6)+(yy-Y0)*d*1.5)*.2
    ref=v*(.86-.22*d[...,None]); 
    if end:
        T=word_water(Y0,'2027',330,Y0+318); T=cv2.GaussianBlur(T,(0,0),1.6); w1=noise(260,15,21)*(1.5+3.*d); w2=noise(160,5,22)*(.5+1.2*d); T=cv2.GaussianBlur(cv2.remap(T,xx+w1+w2,yy+w2*.4,cv2.INTER_LINEAR),(0,0),sigmaX=1.6,sigmaY=.8); T=T*np.clip(1-.20*np.clip(noise(120,2.2,9)-.5,0,2)-.10*np.clip(noise(170,6,12),-1,2),.35,1.2); T=(T*(.70+.50*d))[...,None]; g=cv2.GaussianBlur(T,(0,0),34)[...,None]; ref=ref*(1-.35*sm(yy,Y0+90,Y0+170))[...,None]*(1-.9*np.clip(T,0,1))+T*c(1.,.42,.10)*1.0+g*c(1.,.20,.05)*.22
    x=np.where((yy<Y0)[...,None],up,ref); x+=(np.exp(-np.abs(yy-Y0)/2.)*.012)[...,None]*c(1,.8,.6); o=finish(bloom(x,.12),2.3)
    if end: o=logo(o,600,66); o=text(o,[('HAPPY NEW YEAR',F(900,88),292,(255,255,255),1)])
    return o
if __name__=='__main__':
    for n in sys.argv[2:]: cv2.imwrite(f'{sys.argv[1]}/reflection_{n}.png',({'1':s1,'2':s2,'3':lambda:s34(0),'4':lambda:s34(1)}[n]()*255).astype(np.uint8))
