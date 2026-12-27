"""Scene 5: the client's armchair controller in the crane cabin, sectors passing outside the glass. frame(f) -> float BGR 1350x1080, f = 0..339"""
import cv2, numpy as np, functools, os
W,H=1080,1350; VW,VH,VY=1160,1740,190; NM=['steel','heavy','bullet','sealink','metro','dam','power']; CUT=[60,105,150,195,240,285]
LAB=['STEEL MELTING SHOPS','HEAVY EQUIPMENT','BULLET TRAIN','SEA LINK','METRO PROJECTS','HYDRO PROJECTS','THERMAL & NUCLEAR']
TINT=np.array([(.30,.42,.66),(.60,.60,.64),(.50,.62,.74),(.62,.58,.70),(.66,.50,.44),(.76,.74,.68),(.62,.54,.62)],np.float32)
cl=lambda x,a=0.,b=1.: max(a,min(b,x)); sm=lambda f,a,b: (lambda x: x*x*(3-2*x))(cl((f-a)/(b-a)))
Y,X=np.mgrid[0:VH,0:VW].astype(np.float32)
@functools.lru_cache(None)
def plate(n): return cv2.resize(cv2.imread(f'video/plates/{n}.png'),(VW,VH),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
def soft(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
@functools.lru_cache(None)
def noise(seed,sx,sy): 
    n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(VH+600,VW)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy); return n/n.std()
def flow(im,m,vx,vy,f,per):
    """steady motion inside mask m: two overlapping phases, so it never jumps"""
    o=0
    for q in(0,.5):
        p=(f/per+q)%1; w=1-abs(2*p-1); o=o+w*cv2.remap(im,X-vx*(p-.5)*per,Y-vy*(p-.5)*per,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return im*(1-m[...,None])+o*m[...,None]
def ripple(im,y0,f,amp=5):
    d=np.clip((Y-y0)/(VH-y0),0,1); n=cv2.warpAffine(noise(3,40,3),np.float32([[1,0,f*1.2],[0,1,-f*.8]]),(VW,VH),borderMode=cv2.BORDER_REFLECT); n2=cv2.warpAffine(noise(4,24,2),np.float32([[1,0,-f*1.5],[0,1,-f*.5]]),(VW,VH),borderMode=cv2.BORDER_REFLECT)
    q=(n+n2)*d*amp*(d>0); r=cv2.remap(im,X+q,Y+q*.35*(d>0),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); return r*(1+.05*(n2*(d>0)))[...,None]
@functools.lru_cache(None)
def masks():
    k=VW/541.; d=plate('dam'); v=d.min(2); g=soft((v>150)&(Y>268*k)&(Y<520*k)&(X>75*k)&(X<490*k),5)           # falling water
    p=plate('power'); b=soft((Y<245*k)&(p[...,2]>150)&(((X-330*k)/(130*k))**2+((Y-130*k)/(140*k))**2<1),14); sky=soft((p.min(2)>120)&(Y<250*k),6)
    return dict(dam=np.clip(g,0,1),steam=np.clip(b*1.2,0,1)*np.clip(sky*1.2,0,1))
@functools.lru_cache(None)
def train():
    """moving train, the line without it, and the masts that stay in front"""
    k=VW/541.; im=plate('bullet'); y0,y1=int(357*k),int(406*k); nose=int(496*k); m=np.zeros((VH,VW),np.float32); m[y0:y1,:nose]=1
    # body outline: white coach against the hills, nose curve taken from the picture
    xs=np.arange(nose); top=np.where(xs<415*k,362*k,362*k+((xs-415*k)/(81*k)).clip(0,1)**2.1*30*k); mm=(Y[:,:nose]>top)&(Y[:,:nose]<404*k); m[:,:nose]=mm; m=soft(m,1.2)
    bg=im.copy(); src=im[y0-4:y1+2,int(500*k):int(540*k)]; w=src.shape[1]; row=np.hstack([src if i%2==0 else src[:,::-1] for i in range(VW//w+2)])[:,:VW]; mb=np.zeros((VH,VW),np.float32); mb[y0-2:y1,:nose+14]=1; mb=soft(mb,2)[y0-4:y1+2,:,None]; bg[y0-4:y1+2]=bg[y0-4:y1+2]*(1-mb)+row*mb
    for x in(68,102,370): a_,b_=int((x-4)*k),int((x+5)*k); st=im[y0-14:y0-6,a_:b_].mean(0); dk=np.clip((im[y0-10,a_-6:a_].mean()-st.mean(1))/40,0,1)[:,None]; bg[y0-6:y1,a_:b_]=bg[y0-6:y1,a_:b_]*(1-dk)+st*dk
    c0,c1=int(232*k),int(5*k); ext=np.zeros((VH,VW*2,3),np.float32); em=np.zeros((VH,VW*2),np.float32); ext[:,VW:]=im; em[:,VW:]=m; L=c0-c1
    for i in range(1,8):
        a=VW+c1-i*L; b=a+L
        if b<=0: break
        s=max(0,-a); ext[:,a+s:b]=im[:,c1+s:c0]; em[:,a+s:b]=m[:,c1+s:c0]
    return bg,ext,em
K=.665; OX,OY=-122*1.0,204                                       # photo -> window plate
@functools.lru_cache(None)
def heavy_layers():
    b=cv2.imread('video/plates/heavy_bg.png').astype(np.float32); a=cv2.imread('video/plates/heavy_arm.png',-1).astype(np.float32); warm=lambda q: q*np.array([.90,.98,1.06],np.float32)
    M=np.float32([[K,0,OX],[0,K,OY]]); bg=cv2.warpAffine(warm(b),M,(VW,VH),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT); y0=int(1172*K+OY)
    g=warm(b)[1172:1274]; rg=np.random.default_rng(4); y=y0; z=K; k=0                          # soil towards the viewer: bands of the photo's own ground, larger the closer they are
    while y<VH:
        q=g[:,::-1] if k%2 else g; q=np.roll(q,int(rg.integers(200,1700)),1) if k else np.roll(q,0,1); h=int(102*z); q=cv2.resize(q,(int(1920*z),h),interpolation=cv2.INTER_CUBIC); q=np.hstack([q,q[:,::-1]]); x=int(-OX) if k==0 else int(rg.integers(0,500)); q=q[:,x:x+VW]; ov=0 if k==0 else int(h*.45); t0=y-ov; n=min(h,VH-t0); w=np.ones((n,1,1),np.float32)
        if k: w[:ov]=np.linspace(0,1,ov)[:min(ov,n),None,None]
        bg[t0:t0+n]=bg[t0:t0+n]*(1-w)+q[:n]*w; y=t0+h; z*=1.33; k+=1
    bg[y0:]*=np.linspace(1,.62,VH-y0)[:,None,None]
    sk=np.clip((bg[...,0]-bg[...,2]*.86)/20,0,1)*np.clip((bg.max(2)-70)/40,0,1); s=(cv2.erode((sk>.5).astype(np.uint8),np.ones((3,3)))).astype(np.float32); s=cv2.erode(cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((9,9))),np.ones((31,31))); s[int(1090*K+OY):]=0; return bg,np.dstack([warm(a[...,:3])*a[...,3:]/255,a[...,3:]/255]),soft(s,9)
def heavy(f):
    """the arm swings about its pin on the boom, the ram on top follows; clouds drift"""
    bg,arm,s=heavy_layers(); th=np.radians(-1.0+8.5*sm(f,-2,44)); im=flow(bg,s,.9,-.05,f,60); px,py=663.,627.; h,w=arm.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    c,n=np.cos(th),np.sin(th); mx=px+(xx-px)*c+(yy-py)*n; my=py-(xx-px)*n+(yy-py)*c; r=cv2.remap(arm,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR); r=cv2.warpAffine(r,np.float32([[K,0,OX],[0,K,OY]]),(VW,VH),flags=cv2.INTER_AREA); return r[...,:3]+im*(1-r[...,3:])
def view(n,f):
    if n=='heavy': return heavy(f)
    im=plate(n)
    if n=='bullet':
        bg,ext,em=train(); d=-820+f*17.; M=np.float32([[1,0,-VW+d],[0,1,0]]); t=cv2.warpAffine(ext,M,(VW,VH)); a=cv2.warpAffine(em,M,(VW,VH))[...,None]
        t=cv2.blur(t,(9,1)); return bg*(1-a)+t*a
    if n=='dam': return ripple(flow(im,masks()['dam'],0,5.5,f,16),int(545*VW/541),f,4)
    if n=='power': return ripple(flow(im,masks()['steam'],.35,-.9,f,46),int(500*VW/541),f,5)
    if n=='sealink': return ripple(im,int(472*VW/541),f,6)
    if n=='steel':
        k=VW/541.; g=np.exp(-(((X-275*k)/(120*k))**2+((Y-385*k)/(110*k))**2)); fl=.10*np.sin(f*.55)+.07*np.sin(f*1.31+1); return im*(1+g*(.22+fl))[...,None]+np.array([6,42,105],np.float32)*(g**2*(.35+fl))[...,None]
    if n=='metro':
        k=VW/541.; g=sum(np.exp(-(((X-x*k)/(13*k))**2+((Y-y*k)/(11*k))**2)) for x,y in((92,427),(152,435))); return im+np.array([150,205,255],np.float32)*(g*(.35+.15*sm(f,0,40)))[...,None]
    return im
def pos(f):
    p=0.
    for c in CUT: p+=sm(f,c-7,c+7)
    return p
def outside(f):
    def at(q): return pos(q)*(VW+0)+q*1.15-30                                       # travelling: a steady drift, then a fast move to the next site
    v=at(f+.5)-at(f-.5); n=1 if v<8 else int(min(31,v/6+3)); i=int(cl(pos(f),0,6)); st=[0]+CUT; strip=[view(NM[j],f-st[j]+7) for j in(i,min(i+1,6))] if n>1 or pos(f)%1>0 else [view(NM[i],f-st[i]+7)]
    drift=np.interp(f,[0,300],[0,0]); base=np.hstack(strip+strip[-1:]) ; o=0
    for q in range(n):
        u=f+(q/(n-1)-.5 if n>1 else 0)*1.0; x=(pos(u)-i)*VW+40+((u-st[i])*.8 if u<(CUT+[360])[i]-7 or i==6 else 0); x=cl(x,0,VW+80); o=o+cv2.warpAffine(base,np.float32([[1,0,-x],[0,1,-VY]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return o/n,v
@functools.lru_cache(None)
def cab():
    a=cv2.imread('.work/cabin_rgba.png',-1).astype(np.float32); a[...,:3]*=a[...,3:]/255; a=cv2.resize(a,(1118,1677),interpolation=cv2.INTER_LANCZOS4); return a[60:60+H+30,:]
@functools.lru_cache(8)
def chair_raw(i):
    c=cv2.imread(f'.work/chair/{i:03d}.png').astype(np.float32); c=c[:,3:-3]; g=c.min(2); m=(g>228).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=4)
    keep=np.isin(l,[j for j in range(1,n) if st[j,4]>60]); a=1-np.clip(cv2.GaussianBlur(keep.astype(np.float32),(0,0),.9)*1.25-.05,0,1); n,l,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8)); big=1+np.argmax(st[1:,4]); ok=cv2.dilate((l==big).astype(np.uint8),np.ones((3,3))); a*=ok
    rgb=np.where(a[...,None]>.05,(c-255*(1-a[...,None]))/np.maximum(a[...,None],.05),0).clip(0,255); return np.dstack([rgb*a[...,None],a*255])
DIS=None
def between(a,b,t):
    """frame at fraction t between two pictures, moved along optical flow"""
    global DIS
    if t<.02: return a
    if t>.98: return b
    DIS=DIS or cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); u=lambda q: cv2.cvtColor((q[...,:3]+(255-q[...,3:] if q.shape[2]==4 else 0)).clip(0,255).astype(np.uint8),6); ga,gb=u(a),u(b)
    F=DIS.calc(ga,gb,None); G=DIS.calc(gb,ga,None); h,w=ga.shape; y,x=np.mgrid[0:h,0:w].astype(np.float32)
    A=cv2.remap(a,x-t*F[...,0],y-t*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Bb=cv2.remap(b,x-(1-t)*G[...,0],y-(1-t)*G[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return A*(1-t)+Bb*t
def chair(f):
    p=94+62*sm(f,4,66)+f/360*9; i=int(p); return between(chair_raw(i),chair_raw(i+1),p-i)
def frame(f):
    o,v=outside(f); j=(np.sin(f*1.9)*3+np.sin(f*3.1)*2)*min(v/90,1.); sw=np.sin(f*.05)*2; dx,dy=-19+sw,-12+j
    P=pos(f); i=int(min(P,6)); t=TINT[i]*(1-P%1)+TINT[min(i+1,6)]*(P%1); c=cv2.warpAffine(cab(),np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); a=c[...,3:]/255
    spill=cv2.resize(cv2.GaussianBlur(cv2.resize(o*(1-a),(W//10,H//10),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); y=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    body=c[...,:3]*t*(.62-.18*np.clip((y-.8)/.2,0,1)); im=o*(1-a)+body+spill*a*.16
    # chair, its shadow on the floor and light from the window
    q=chair(f); k=.985; ch=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).clip(0,255); h,w=ch.shape[:2]; x0,y0=int(560-w/2+sw*1.5),H-h-14+int(round(j*1.4))
    sh=np.zeros((H,W),np.float32); cv2.ellipse(sh,(570,1262),(250,62),0,0,360,1.,-1); sh=cv2.GaussianBlur(sh,(0,0),24)*.75; im*=1-sh[...,None]
    s=im[y0:y0+h,x0:x0+w]; ca=ch[...,3:]/255; lum=np.array([.95,.95,.95],np.float32)*(.55+.55*t); s[:]=s*(1-ca)+(ch[...,:3]*lum*1.05+spill[y0:y0+h,x0:x0+w]*ca*.10)
    return im/255
def label(f):
    """index of the sector on show and its opacity"""
    b=[0]+CUT+[340]; i=max(j for j in range(7) if f>=b[j]); return i,sm(f,b[i]+(12 if i==0 else 3),b[i]+(22 if i==0 else 13))*(1-sm(f,b[i+1]-6,b[i+1]-1)),b[i]
if __name__=='__main__':
    import sys
    r=[]
    for f in [int(x) for x in sys.argv[2].split(',')]: im=(frame(f).clip(0,1)*255).astype(np.uint8); r.append(cv2.resize(im,None,fx=.42,fy=.42,interpolation=3))
    n=6; r+= [r[0]*0]*(-len(r)%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
