"""The Reflection: two plates of one real photograph (Pexels 41457954, bridge under construction).
before.npy = the site as it is, graded to dusk. after.npy = the same bridge finished and lit at night. Linear light BGR, waterline = bottom edge."""
import cv2,numpy as np
from scipy import ndimage as ni
W=2160; S=W/2000; EXT=760; WL=1345; H=EXT+int(WL*S); D='.work/ny3/'; rng=np.random.default_rng(7)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); U,V=xx/S,(yy-EXT)/S                                   # photo coordinates (2000 wide)
pt=lambda *q: np.array([[int(round(x*S*16)),int(round((y*S+EXT)*16))] for x,y in q],np.int32)
def poly(*q,soft=.8): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[pt(*q)],255,cv2.LINE_AA,4); return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),soft)[...,None]
sm=lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); c=lambda r,g,b: np.array([b,g,r],np.float32)
ph=cv2.imread(D+'hi/41457954.jpg'); ph=cv2.resize(ph,(W,int(1500*S)),interpolation=cv2.INTER_AREA)[:H-EXT].astype(np.float32)/255; ph=ph**2.2
g=ph.mean(2)
# ---------------- masks from the photo
hsv=cv2.cvtColor((ph**(1/2.2)).astype(np.float32),cv2.COLOR_BGR2HSV); L=(ph**(1/2.2)).mean(2)
ed=np.abs(L-cv2.medianBlur((L*255).astype(np.uint8),41).astype(np.float32)/255); v,u=np.mgrid[0:H-EXT,0:W]/S
land=np.zeros_like(L,np.uint8); cv2.fillPoly(land,[np.array([[int(a*S),int(b*S)] for a,b in((0,1250),(335,1246),(390,1214),(480,1196),(560,1183),(640,1188),(760,1196),(900,1196),(905,1206),(960,1178),(1050,1144),(1100,1134),(1192,1121),(1300,1131),(1445,1126),(1500,1084),(1560,1072),(1660,1058),(1700,1068),(1790,1028),(1900,1036),(2000,1062),(2000,1500),(0,1500))],np.int32)],255,cv2.LINE_AA); land=cv2.GaussianBlur(land.astype(np.float32)/255,(0,0),1.2)
# ---------------- a clean sky out of the same photograph: structure inpainted away, then softened
st=(ed>.035)|(hsv[...,2]<.42); st|=(u<460)&(v>150)&((u>60)|(v>400)); st|=(u<330); st|=(u>390)&(u<670)&(v<330)&(v>190); st|=(v>800)&(v<985); st|=(u>1090)&(u<1160)&(v>880); st|=(u>1520)&(v>880); st|=land>.1; st=ni.binary_dilation(st,iterations=9)
q=4; a=cv2.resize(ph,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA); m=cv2.resize(st.astype(np.float32),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)<.02
o=np.zeros_like(a); w=np.zeros(a.shape[:2],np.float32)
for z in(2,5,12,30,80,200): b=cv2.GaussianBlur(a*m[...,None],(0,0),z); k=cv2.GaussianBlur(m.astype(np.float32),(0,0),z); r=np.clip(k*8,0,1)*(1-w); o+=(b/np.maximum(k,1e-5)[...,None])*r[...,None]; w+=r
sky=cv2.GaussianBlur(cv2.resize(o/np.maximum(w,1e-5)[...,None],(W,H-EXT),interpolation=cv2.INTER_CUBIC),(0,0),3); cloud=np.clip((sky[...,2]/np.maximum(sky[...,0],1e-3)-.12)/.8,0,1)
cl=np.zeros((H,W),np.float32); cl[EXT:]=cloud; cl[:EXT]=cloud[0].mean(); cl=cl*sm(V,-40,160)
# ================ BEFORE: dusk on site
t=np.clip(V/1345,0,1)[...,None]; bf=np.zeros((H,W,3),np.float32); bf[EXT:]=ph; bf[:EXT]=cv2.GaussianBlur(ph[:int(220*S)],(0,0),60)[0][None]*(1-.22*(1-np.arange(EXT)/EXT))[:,None,None]
l=bf.mean(2,keepdims=True); bf=l+(bf-l)*.62; bf*=c(1.10,.80,.72)*(1-t)+c(1.38,.98,.70)*t; bf*=.62+.25*t; bf=bf+c(.42,.17,.06)*.20*np.exp(-((V-1120)/210)**2)[...,None]*np.clip(l*1.6,0,1)
np.save(D+'before.npy',bf.astype(np.float16))
# ================ AFTER: the same bridge, finished, blue hour
cm=cv2.GaussianBlur((~st).astype(np.float32),(0,0),7)[...,None]; cm=np.clip(cm*2-1,0,1); sp=ph*cm+sky*(1-cm); Ls=sp@c(.45,.45,.10)
Lq=np.zeros((H,W),np.float32); Lq[EXT:]=Ls; Lq[:EXT]=Ls[:40].mean(); Lq=np.clip(Lq/.55,0,1.5)**1.35
s=np.clip((V+300)/1500,0,1)[...,None]; hz=np.exp(-np.clip(1215-V,0,None)/170)[...,None]*np.exp(-((U-640)/900)**2)[...,None]
n=(.10+Lq[...,None])*(c(.014,.032,.088)*(1-s)+c(.024,.032,.066)*s)+c(.120,.050,.018)*hz*(.6+.5*Lq[...,None])
stars=(rng.random((H,W))>.99985)*rng.random((H,W)); n+=cv2.GaussianBlur(stars.astype(np.float32),(0,0),.9)[...,None]*.8*(1-sm(V,100,560))[...,None]
lit=np.zeros((H,W,3),np.float32)                                                                    # everything that glows, bloomed at the end
# land: the photo's own hills and town at night
Lm=np.zeros((H,W,1),np.float32); Lm[EXT:]=land[...,None]; gd=np.zeros((H,W,3),np.float32); gd[EXT:]=ph; gd=gd*c(.030,.030,.052)+c(.0025,.003,.007); hzl=np.exp(-((V-1205)/60)**2)[...,None]; gd+=c(.10,.045,.020)*hzl*.30*(1-sm(U,700,1000))[...,None]; n=n*(1-Lm)+gd*Lm
tw=np.zeros((H,W),np.float32); T=L-cv2.GaussianBlur(L,(0,0),3); r=((T>.035)&(land>.5)&(u>345)&(u<905)&(v<1252)&(v>1180)); ys,xs_=np.nonzero(r&(rng.random(r.shape)>.955)); tw[ys+EXT,xs_]=rng.uniform(.15,1.,len(ys))**2*2.2; 
for _ in range(70): x=rng.uniform(1150,1990); y=min(1150+rng.uniform(0,185)+(x<1500)*20,1340); tw[int(y*S)+EXT,int(x*S)]=rng.uniform(.6,2)*(rng.random()>.35)
for _ in range(45): x=rng.uniform(330,1080); y=rng.uniform(1255,1335); tw[int(y*S)+EXT,int(x*S)]=rng.uniform(.5,1.7)
lit+=cv2.GaussianBlur(tw,(0,0),1.15)[...,None]*c(1.,.66,.32)*7
# clean concrete, taken from the finished lower leg
cp=ph[int(990*S):int(1310*S),int(188*S):int(252*S)].mean(2); cp=cp/cv2.GaussianBlur(cp,(0,0),25); cp=np.tile(np.vstack([cp,cp[::-1]]),(6,40))[:H,:W]; cp=np.clip(cp,.7,1.3)[...,None]
RED,WARM,GOLD=c(1.,.045,.028),c(1.,.70,.42),c(1.,.52,.18)
def leg(P,side,k=1.):
    m=poly(*P); lo=np.exp(-np.clip(850-V,0,None)/240)*(V<856); hi=np.exp(-np.clip(V-240,0,None)/210)*(V<856); dn=np.exp(-np.clip(V-935,0,None)/300)*(V>=856)
    e=(.008*c(.6,.7,1.3)+(lo[...,None]*.40+hi[...,None]*.17+.05*(V<856)[...,None])*RED+lo[...,None]**3*GOLD*.16+dn[...,None]*WARM*.085)*cp*side*k; return m,e
far=leg(((372,262),(404,268),(388,650),(385,850),(384,960),(336,1350),(262,1350),(312,975),(328,850),(334,650)),.72,.8); near=leg(((314,240),(372,240),(352,430),(318,640),(272,850),(262,935),(262,1370),(175,1370),(178,930),(205,800),(248,600),(288,400)),1.)
x0,x1=np.interp(V,(240,430,640,850,935,1370),(314,284,240,197,178,175)),np.interp(V,(240,430,640,850,935,1370),(372,352,318,272,262,262)); rl=np.clip((U-x0)/(x1-x0),0,1)[...,None]
near=(near[0],near[1]*(1.18-.62*sm(rl,.52,.70)))
for m_,e in(far,): n=n*(1-m_)+e*m_
# deck: underside, fascia (photo texture, carried across the gap)
top=lambda x: np.interp(x,(0,270,1560,1660,2000),(846,852,861,864,871)); bot=lambda x: np.interp(x,(0,270,1560,1660,2000),(882,888,893,895,884))
ux=np.linspace(0,2000,60); und=poly(*[(x,bot(x)-2) for x in ux],*[(x,y) for x,y in((2000,936),(1670,934),(1500,933),(1110,929),(390,925),(262,920),(0,920))]); ut=np.zeros((H,W,1),np.float32); ut[EXT:]=(g/ g[int(900*S):int(925*S),int(500*S):int(1050*S)].mean())[...,None]
sh=(np.arange(W)%int(560*S)+int(480*S)); ut=ut[:,sh]; ue=(.003+.006*np.clip(ut,0,3.2))*(WARM*.9+c(.2,.25,.5)*.3)*(1+1.8*np.exp(-((U-1125)/150)**2)+1.9*np.exp(-((U-300)/170)**2)+1.2*np.exp(-((U-1640)/160)**2))[...,None]; n=n*(1-und)+ue*und
# piers keep their photographed concrete, uplit
for b in((1108,892,1146,1252),(1555,935,1592,1174),(1580,935,1624,1172),(1610,930,1657,1170),(1799,905,1842,1150),(1838,905,1884,1146),(1874,890,1925,1140)):
    sk=(0 if b[0]<1200 else 9); m=poly((b[0],b[1]),(b[2]-sk*1.6,b[1]),(b[2],b[3]),(b[0]+sk,b[3])); pt_=np.zeros((H,W,3),np.float32); pt_[EXT:]=ph; lm=pt_.mean(2,keepdims=True); e=lm*(np.exp(-np.clip(V-925,0,None)/120)[...,None]*.42+.03)*WARM; n=n*(1-m)+e*m
hd=poly((1535,928),(1640,872),(1672,868),(1672,905),(1540,960)); pt_=np.zeros((H,W,3),np.float32); pt_[EXT:]=ph; n=n*(1-hd)+pt_.mean(2,keepdims=True)*.16*WARM*hd
fas=poly(*[(x,top(x)) for x in ux],*[(x,bot(x)) for x in ux[::-1]]); fe=(c(.10,.105,.14)*.16+WARM*.022)*(1+.05*np.sin(U/9.3)**20)[...,None]; n=n*(1-fas)+fe*fas
m_,e=near; n=n*(1-m_)+e*m_
cap=poly((310,232),(376,232),(378,248),(308,248)); n=n*(1-cap)+RED*.30*cap
def line(a,b,col,wd,k,sf=.7):
    q=np.zeros((H,W),np.uint8); cv2.line(q,tuple(pt(a)[0]),tuple(pt(b)[0]),255,max(1,int(round(wd*S))),cv2.LINE_AA,4); return cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),sf)[...,None]*col*k
back_=np.zeros_like(lit); X=[1432,1350,1268,1188,1116,1042,966,900,832,748,662,588,512]
for i,x in enumerate(X): back_+=line((400+3*(i%2),318+i*22),(x,853),WARM*.55+RED*.45,1.2,.50)
for i in range(13):
    y=318+i*22; s_=.43+.055*i; back_+=line((300-i*2.5,y),(0,y+300*s_) if y+300*s_<848 else (300-(848-y)/s_,848),WARM*.55+RED*.45,1.2,.50)
fall=(.55+.75*np.exp(-np.hypot(U-350,(V-420)*.8)/420))[...,None]; occ=1-np.maximum(near[0],0); lit+=back_*fall*occ
# LED edge, lamps, traffic
ed_=np.zeros((H,W),np.float32); ed_=np.exp(-((V-top(U)-20)/1.5)**2); lit+=ed_[...,None]*RED*2.2*(1-near[0]); ed2=np.exp(-((V-top(U)+1.5)/1.6)**2); tr=.5+.5*np.interp(U[0],np.linspace(0,2000,90),rng.uniform(.25,1.,90)); lit+=(ed2*tr[None])[...,None]*c(1.,.74,.45)*1.5*(1-near[0])
lp=np.zeros((H,W),np.float32); po=np.zeros((H,W),np.float32)
for x in np.arange(30,2000,66):
    if 190<x<290: continue
    po+=line((x,top(x)),(x,top(x)-40),np.ones(3,np.float32),1.4,1.)[...,0]; cv2.circle(lp,tuple(int(k) for k in(x*S,(top(x)-41)*S+EXT)),3,1.,-1,cv2.LINE_AA)
n=n*(1-np.clip(po,0,1)[...,None]*.8)+po[...,None]*WARM*.05; lit+=cv2.GaussianBlur(lp,(0,0),1.)[...,None]*c(1.,.70,.38)*13
lit+=(np.exp(-((U-343)/5)**2-((V-226)/5)**2))[...,None]*RED*14
n=n+lit*.55+sum(cv2.GaussianBlur(cv2.resize(lit,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),z)[...,None][...,0]*0 if 0 else cv2.resize(cv2.GaussianBlur(cv2.resize(lit,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),z),(W,H))*k for z,k in((1.6,.30),(6,.16),(22,.10),(60,.05)))
np.save(D+'after.npy',np.clip(n,0,40).astype(np.float16)); print('ok',n.shape,H-EXT)
if __name__=='__main__':
    tm=lambda x,e: (np.clip(1-np.exp(-x*e),0,1)**(1/2.2)*255).astype(np.uint8); import sys; cv2.imwrite(sys.argv[1],np.hstack([cv2.resize(tm(bf,2.1)[EXT-200:],(1080,int((H-EXT+200)/2))),cv2.resize(tm(n,2.4)[EXT-200:],(1080,int((H-EXT+200)/2)))]),[1,92])
