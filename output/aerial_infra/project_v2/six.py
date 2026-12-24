import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,H,K=1080,1920,1080/941; Q=4; x0,y0,w,h=690,660,260,300
f=ImageFont.truetype('../fonts/pf/package/files/playfair-display-latin-500-normal.woff',900); d=ImageDraw.Draw(Image.new('L',(9,9))); bb=d.textbbox((0,0),'6',font=f)
t=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]),0); ImageDraw.Draw(t).text((-bb[0],-bb[1]),'6',font=f,fill=255)
g=np.zeros((h*Q,w*Q),np.uint8); t=np.asarray(t.resize((int(130*K*Q),int(170*K*Q)),Image.LANCZOS)); ox,oy=int((640*K-x0)*Q),int((625*K-y0)*Q); g[oy:oy+t.shape[0],ox:ox+t.shape[1]]=t
L=np.zeros((h*Q,w*Q),np.float32); nodes=[]; rng=np.random.default_rng(3)
def cont(er):
    q=cv2.erode(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*er+1,)*2)) if er else g
    return [c[:,0].astype(np.float32) for c in cv2.findContours((q>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0] if len(c)>200]
def smooth(c,n=25): return np.stack([np.convolve(np.r_[c[-n:,i],c[:,i],c[:n,i]],np.ones(n)/n,'same')[n:-n] for i in (0,1)],1)
for c in cont(0):
    c=smooth(c); cv2.polylines(L,[np.int32(c*16)],True,1.,8,cv2.LINE_AA if 0 else 8,4); nodes+=[c[i] for i in range(0,len(c),len(c)//7+1)]
allc=np.concatenate([smooth(c) for c in cont(0)]); m=(g>127)
for _ in range(400):   # lattice struts across the stroke
    a,b=allc[rng.integers(len(allc))],allc[rng.integers(len(allc))]; ln=np.hypot(*(a-b))
    if 60<ln<170 and all(m[int(a[1]*(1-k)+b[1]*k),int(a[0]*(1-k)+b[0]*k)] for k in np.linspace(.12,.88,12)): cv2.line(L,tuple(int(v) for v in a),tuple(int(v) for v in b),.42,3)
    if _>150: break
L=cv2.resize(cv2.GaussianBlur(L,(0,0),2),(w,h),interpolation=cv2.INTER_AREA)
yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
D=np.zeros((h,w),np.float32); ys,xs=np.where(cv2.dilate(cv2.resize(g,(w,h)),np.ones((3,3)))>60)
for _ in range(520):
    i=rng.integers(len(ys)); x,y=xs[i]+rng.normal(0,17),ys[i]+rng.normal(0,17); D+=0 if not(2<x<w-2 and 2<y<h-2) else 0
    if 2<x<w-3 and 2<y<h-3: cv2.circle(D,(int(x*16),int(y*16)),8,float(rng.uniform(.15,.8)),-1,cv2.LINE_AA if 0 else 8,4)
D=cv2.GaussianBlur(D,(0,0),.7)
S=np.zeros((h,w),np.float32)
for i,p in enumerate(nodes):
    X,Y=xx-p[0]/Q,yy-p[1]/Q; s=1. if i%2 else 1.7
    S+=np.exp(-(X*X+Y*Y)/(9*s))*1.3+.6*np.exp(-np.abs(X)/(6*s)-np.abs(Y)/.8)+.6*np.exp(-np.abs(Y)/(6*s)-np.abs(X)/.8)+.25*np.exp(-np.abs(X+Y)/(4*s)-np.abs(X-Y)/.9)+.25*np.exp(-np.abs(X-Y)/(4*s)-np.abs(X+Y)/.9)
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s); I=L*1.0+D*.8
gl=G(I,5)*1.1+G(I,14)*.9
o=I[...,None]*np.array([255,190,95])+gl[...,None]*np.array([255,150,50])+S[...,None]*np.array([255,225,165])
F=np.zeros((H,W,3),np.float16); F[y0:y0+h,x0:x0+w]=np.clip(o,0,255); np.save('six.npy',F)
