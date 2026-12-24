import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
K=1080/941; W,H=1080,1920
rd=lambda f:cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB).astype(np.float32)
N,D=rd('night.png'),rd('dawn.png'); G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def box(b,r=0):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle([v*K for v in b],r*K,fill=255); return np.asarray(m).astype(np.float32)/255
def fill(a,m,sc=(3,6,12,24,48,96,180),ex=None):
    w=(m<.01).astype(np.float32)
    if ex is not None: w=w*(ex<.01); out=a.copy(); acc=np.zeros((H,W),bool)
    base=None
    for s in sc[::-1]:
        n=G(a*w[...,None],s); d=G(w,s); f=n/np.maximum(d,1e-4)[...,None]
        k=np.clip((d-.02)/.3,0,1)[...,None]; base=f if base is None else base*(1-k)+f*k
    return a*(1-m[...,None])+base*m[...,None]
import onnxruntime as o
S=o.InferenceSession('../lama/lama.onnx')
def lama(a,m,x0,y0,s):   # square crop s
    c=cv2.resize(a[y0:y0+s,x0:x0+s],(512,512),interpolation=cv2.INTER_AREA)/255; mm=(cv2.resize(m[y0:y0+s,x0:x0+s],(512,512))>.02).astype(np.float32)
    r=S.run(None,{'image':c.transpose(2,0,1)[None],'mask':mm[None,None]})[0][0].transpose(1,2,0)
    r=cv2.resize(np.clip(r,0,255),(s,s),interpolation=cv2.INTER_CUBIC).astype(np.float32); k=G(m,2)[y0:y0+s,x0:x0+s,None]; k=np.clip(k*1.6,0,1)
    a=a.copy(); a[y0:y0+s,x0:x0+s]=a[y0:y0+s,x0:x0+s]*(1-k)+r*k; return a
# ---- lift parts (night)
al=cv2.imread('night_lift.png',0).astype(np.float32)/255
al[:1160,394:]*=(np.arange(394,W)<0)|(np.arange(1160)[:,None]>1152)&(np.arange(394,W)>420)
poly=np.array([(0,900),(760,900),(790,1330),(762,1366),(752,1369),(738,1383),(741,1397),(732,1412),(707,1418),(690,1416),(640,1370),(0,1330)],np.int32)
pm=np.zeros((H,W),np.uint8); cv2.fillPoly(pm,[poly],255,cv2.LINE_AA); pm=pm.astype(np.float32)/255
arm=al*pm
disc=np.zeros((H,W),np.float32); cv2.circle(disc,(737,1397),30,1,-1,cv2.LINE_AA)
yy,xx=np.mgrid[0:H,0:W]
jib=arm*(np.clip((470-xx)/3,0,1)); jd=np.zeros((H,W),np.float32); cv2.circle(jd,(466,1172),20,1,-1,cv2.LINE_AA)
boom=np.maximum(arm*np.clip((xx-458)/3,0,1),disc*al)
turret=al*(1-pm)
np.savez_compressed('lift.npz',jib=jib,boom=boom,turret=turret,al=al)
# ---- night plate
hole=box((0,60,941,1012)); 
sky=fill(N,np.clip(box((90,90,880,1010))+0,0,1))
P=N.copy(); m=G(box((85,85,875,920)),10); m=np.clip(m*1.05,0,1)
tr=G(box((330,905,640,1003)),4); armh=np.clip(G(cv2.dilate(arm,np.ones((13,13))),3)*1.4,0,1)*(1-turret)
mm=np.clip(m+tr+armh,0,1)
fl=np.zeros((H,W),np.float32)
for b in ((0,470,95,520),(850,470,941,520)): fl=np.maximum(fl,G(box(b),8))
mm=np.clip(mm+fl,0,1); P=fill(N,mm,ex=cv2.dilate(al,np.ones((9,9)))); rng=np.random.default_rng(2)
P+=rng.normal(0,1.2,(H,W,1))*mm[...,None]
ks=mm
for _ in range(900):
    x,y=rng.integers(8,W-8),rng.integers(90,1330)
    if mm[y,x]>.9 and armh[y,x]<.5:
        r=rng.uniform(.5,1.1); v=rng.uniform(40,190)
        cv2.circle(P,(int(x),int(y)),int(round(r)),tuple(float(min(255,q+v*c)) for q,c in zip(P[y,x],(1,.95,.85))),-1,cv2.LINE_AA)
bar=G(box((106,1474,836,1550),30),2); P=lama(P,np.clip(cv2.dilate(bar,np.ones((9,9)))*1.3,0,1),0,1000,920) if 0 else P
b2=np.clip(cv2.dilate(bar,np.ones((9,9)))*1.3,0,1)
for x0 in (0,): P=lama(P,b2,0,840,1080)
cv2.imwrite('Pn.png',cv2.cvtColor(np.clip(P,0,255),cv2.COLOR_RGB2BGR).astype(np.uint8))
# ---- dawn plate
rg=np.zeros((H,W),np.float32)
for b in ((275,170,665,425),(145,455,805,672),(105,668,835,770),(178,775,765,828)): rg=np.maximum(rg,box(b))
cl=cv2.GaussianBlur(cv2.morphologyEx(D,cv2.MORPH_CLOSE,np.ones((91,91))),(0,0),20)
md=((np.abs(cl-D).max(2)>20)*rg).astype(np.float32); md=cv2.dilate(md,np.ones((13,13))); md=np.clip(G(md,1.5)*1.15,0,1)
Q=fill(D,md)
b3=np.clip(cv2.dilate(box((116,1418,826,1487),32),np.ones((11,11)))*1.,0,1); Q=lama(Q,b3,0,840,1080)
cv2.imwrite('Pd.png',cv2.cvtColor(np.clip(Q,0,255),cv2.COLOR_RGB2BGR).astype(np.uint8))
# ---- time map for 2027 + swoosh (941 space)
two=[(240,680),(232,655),(252,635),(285,628),(318,638),(338,668),(325,702),(290,740),(250,770),(230,788),(290,782),(335,786),(348,752)]
zero=[(432+58*np.sin(a),710-80*np.cos(a)) for a in np.linspace(0,2*np.pi,40)]
tb=[(x+280,y) for x,y in two]
sev=[(645,685),(648,645),(700,637),(762,634),(735,680),(705,730),(690,765),(682,797)]
sw=[(740,622),(765,612),(810,612),(845,640),(838,675),(790,705),(740,730),(680,755),(610,775),(585,782),(520,787),(440,808),(380,832),(310,852),(240,858),(180,845),(148,815),(155,785),(190,762),(225,752)]
def dense(p,n=300):
    p=np.array(p,float)*K; d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; s=np.linspace(0,d[-1],n); return np.stack([np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])],1).astype(np.float32)
y0,y1=int(590*K),int(880*K); gy,gx=np.mgrid[y0:y1,0:W].astype(np.float32); small=(gx[::3,::3],gy[::3,::3])
own=[];par=[]
paths=[dense(p) for p in (two,zero,tb,sev,sw)]
for p in paths:
    d=np.hypot(small[0][...,None]-p[:,0],small[1][...,None]-p[:,1]); own.append(d.min(2)); par.append(d.argmin(2)/299)
own=np.stack(own,2); par=np.stack(par,2).astype(np.float32); sc=own.copy(); sc[...,4]*=1.15
idx=sc.argmin(2)
np.savez_compressed('t27.npz',y0=y0,y1=y1,**{f'w{i}':np.clip(G(cv2.resize((idx==i).astype(np.float32),(W,y1-y0)),2),0,1) for i in range(5)},**{f'p{i}':G(cv2.resize(par[...,i],(W,y1-y0)),1.5) for i in range(5)},**{f'c{i}':p for i,p in enumerate(paths)})
# ---- a "6" of lights
f=ImageFont.truetype('../fonts/pf/package/files/playfair-display-latin-500-normal.woff',300)
g=Image.new('L',(W,H),0); d=ImageDraw.Draw(g); bb=d.textbbox((0,0),'6',font=f,features=['lnum']) if 0 else d.textbbox((0,0),'6',font=f)
t=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]),0); ImageDraw.Draw(t).text((-bb[0],-bb[1]),'6',font=f,fill=255)
hh=int(183*K); t=t.resize((int(118*K),hh),Image.LANCZOS); g.paste(t,(int(645*K),int(620*K))); g=np.asarray(g)
L=np.zeros((H,W,3),np.float32); gold=(235,150,62); pts=[]
for er,v in ((0,1.),(9,.75)):
    q=cv2.erode(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(er*2+1,er*2+1))) if er else g
    cs,_=cv2.findContours((q>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    for c in cs:
        if len(c)<40: continue
        cs_=c[:,0].astype(np.float32); kx=np.concatenate([cs_[-6:],cs_,cs_[:6]]); k_=np.ones(9)/9; cs_=np.stack([np.convolve(kx[:,i],k_,'same')[6:-6] for i in (0,1)],1)
        cv2.polylines(L,[np.round(cs_*16).astype(np.int32)],True,tuple(x*v for x in gold),2,cv2.LINE_AA,4); pts+=[cs_[i] for i in range(0,len(cs_),70)]
for i,p in enumerate(pts):
    cv2.circle(L,(int(p[0]),int(p[1])),3,(255,240,200),-1,cv2.LINE_AA)
    r=9 if i%2 else 16; cv2.line(L,(int(p[0]-r),int(p[1])),(int(p[0]+r),int(p[1])),(255,225,160),1,cv2.LINE_AA); cv2.line(L,(int(p[0]),int(p[1]-r)),(int(p[0]),int(p[1]+r)),(255,225,160),1,cv2.LINE_AA)
L=np.clip(L+G(L,4)*.6+G(L,14)*.5,0,255); np.save('six.npy',L.astype(np.float16))
# ---- better lift alignment night->dawn
a=np.float32([(465,1160),(576,1653),(276,1615),(950,1617),(343,1133)]); b=np.float32([(380,1048),(510,1577),(216,1538),(917,1540),(233,1030)])
A,_=cv2.estimateAffinePartial2D(a,b,ransacReprojThreshold=60); print(A); np.save('A.npy',A)
prev=np.hstack([np.clip(P,0,255),np.clip(Q,0,255),np.clip(P*.0+np.where((np.arange(H)[:,None,None]<1100),P+0,P)+L,0,255)]); cv2.imwrite('p2.png',cv2.resize(cv2.cvtColor(prev.astype(np.uint8),cv2.COLOR_RGB2BGR),(1620,960),interpolation=cv2.INTER_AREA))
cv2.imwrite('p3.png',np.hstack([(x[1000:1450,200:900]*255).astype(np.uint8) for x in (jib,boom,turret)]))
