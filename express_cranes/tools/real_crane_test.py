import cv2, numpy as np
from scipy import ndimage as ni
S='/tmp/claude-0/-home-user-SMVideo/f65f48f7-15f8-573f-acdd-656cd7db24a8/scratchpad/express/'
R=lambda p:cv2.imread(p).astype(np.float32)
def poly(sh,pts):
    m=np.zeros(sh[:2],np.uint8); cv2.fillPoly(m,[np.int32(pts)],255); return m
def place(img,a,k,ox,oy,W=1122,H=1402):
    M=np.float32([[k,0,ox],[0,k,oy]]); s=0.5/k if k<.5 else 0
    if s>.4: img=cv2.GaussianBlur(img*a[...,None],(0,0),s*.7); a=cv2.GaussianBlur(a,(0,0),s*.7); img=img/np.maximum(a,1e-3)[...,None]
    return cv2.warpAffine(img,M,(W,H),flags=1,borderMode=1),cv2.warpAffine(a,M,(W,H))
def reflect(bg,fg,a,g,op):          # wet-ground mirror with ripples, growing softer with depth
    H,W=a.shape; yy,xx=np.mgrid[g:H,0:W].astype(np.float32); d=yy-g
    mx=xx+(1+d*.012)*np.sin(yy*.55+np.sin(xx*.01)*2)*1.6; my=2*g-yy
    f=cv2.remap(fg,mx,my,1,borderMode=1); m=cv2.remap(a,mx,my,1); f=cv2.GaussianBlur(f,(0,0),1.3); m=cv2.GaussianBlur(m,(0,0),1.3)*op
    bg[g:]=bg[g:]*(1-m[...,None])+f*m[...,None]*.86
# ---------------- red crane
A=R('assets/sites/drive_03.jpg'); B=R('assets/sites/drive_08.jpg'); H=np.load('assets/masks/red_nose_align.npy'); W=cv2.warpPerspective(B,H,(1200,1600)); W=np.clip(W*1.22,0,255)
P=lambda L:[((x-620)/1.8+500,y/1.8+960) for x,y in L]
body=poly(A.shape,P([(806,172),(975,178),(1015,215),(1232,213),(1232,112),(1262,105),(1275,60),(1300,48),(1390,52),(1430,98),(1440,74),(1580,42),(1690,62),(1692,100),(1762,108),(1785,200),(1730,208),(1835,218),(1840,262),(1880,290),(1880,350),(1735,346),(1715,362),(1615,365),(1600,395),(1555,412),(1500,395),(1470,365),(1440,398),(1395,408),(1345,390),(1322,355),(1300,380),(1255,398),(1218,385),(1186,382),(1176,312),(1141,312),(1130,378),(1085,398),(1042,378),(1024,330),(985,340),(972,375),(972,420),(992,432),(945,440),(955,415),(950,372),(935,350),(915,382),(876,392),(840,368),(826,335),(806,335)]))
nose=poly(A.shape,P([(783,188),(806,176),(806,335),(724,332),(712,314),(735,300),(735,280)]))
img=np.where(nose[...,None]>0,W,A)
band=poly(A.shape,[(395,85),(465,175),(665,585),(700,640),(785,770),(862,1000),(1035,1000),(1008,930),(850,650),(700,430),(462,80)])
out=(poly(A.shape,[(300,40),(560,40),(1000,560),(1060,900),(1035,1000),(862,1000),(560,640),(300,200)])>0)&(band==0)
yy,xx=np.mgrid[0:1600,0:1200].astype(np.float32); Q=lambda m:np.stack([np.ones(m.sum()),xx[m]/1e3,yy[m]/1e3,(xx[m]/1e3)**2,(yy[m]/1e3)**2,xx[m]*yy[m]/1e6],1)
bright=out&(A.min(2)>120); bb=band>0; sky=np.zeros_like(A)      # smooth sky model fitted to clear sky either side of the boom
for ch in range(3): co=np.linalg.lstsq(Q(bright),A[...,ch][bright],rcond=None)[0]; sky[...,ch][bb]=Q(bb)@co
dark=(sky-A).max(2); warm=(A[...,2]-A[...,0])-(sky[...,2]-sky[...,0]); key=np.clip((np.maximum(dark,warm*1.2)-30)/28,0,1)*(band>0)
core=cv2.morphologyEx((key>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7))); lab,n=ni.label(core); sz=ni.sum(core,lab,range(1,n+1)); core=np.isin(lab,1+np.where(sz>900)[0]).astype(np.float32)
solid=ni.binary_opening(core>0,iterations=4); key=np.maximum(key*cv2.dilate(core,np.ones((3,3))),solid*1.0); core=(core>0).astype(np.uint8)
a=np.maximum(key,cv2.GaussianBlur(np.maximum(body,nose).astype(np.float32)/255,(0,0),.7))
np.savez_compressed('.work/red_rgba.npz',img=img.astype(np.uint8),a=(a*255).astype(np.uint8))
ys,xs=np.where(core>0); top=ys.min(); tipx=xs[ys<top+12].mean(); print('tip',tipx,top)
k=.72; gy=982; gx=1186; oy=gy-gx*k; ox=513-tipx*k+3; print('tip y',top*k+oy)
for n,mult,o in(('01B',(.42,.55,1.0),'red'),('01A',(.55,.52,.62),'redA')):
    bg=R(f'assets/plates/{n}.png'); L=bg.copy(); w=513
    bg[:,w:2*w+1]=L[:,w::-1][:,:w+1]; n2=1122-2*w-1; bg[:,2*w+1:]=L[:,1:1+n2]         # AI crane removed by mirroring the empty half
    f,m=place(img,a,k,ox,oy); lum=f.mean(2,keepdims=True); f=(f*.8+lum*.2)*np.array(mult,np.float32)
    xx=np.arange(1122)[None,:,None]; 
    if o=='red':                                                    # sun rim light on the edges facing it
        e=np.clip(m-np.roll(m,3,1)*1.0,0,1)[...,None]; e=cv2.GaussianBlur(e[...,0],(0,0),1)[...,None]; f=f+e*np.array([30,120,235])*1.1
    reflect(bg,f,m,gy,.72); q=m[...,None].copy(); q[gy+6:]=0; bg=bg*(1-q)+np.clip(f,0,255)*q
    cv2.imwrite(S+o+'.png',np.clip(bg,0,255))
# ---------------- 900-ton crane
T=R('assets/sites/900t_19.jpg'); mk=np.zeros(T.shape[:2],np.float32)
low=cv2.imread('assets/masks/900t_low.png',0).astype(np.float32)/255; low[2440:,880:]=0; low[2560:,:225]=0; mk[1300:4000,1900:3120]=low
rows=slice(0,1700); sk=cv2.medianBlur(cv2.resize(T[rows],None,fx=.1,fy=.1,interpolation=3).astype(np.uint8),31); sk=cv2.resize(sk,(T.shape[1],1700)).astype(np.float32)
d=np.abs(T[rows]-sk).max(2); up=np.clip((d-26)/22,0,1); hold=poly((1700,3120),[(1030,0),(1300,60),(2130,380),(2330,740),(2400,1100),(2420,1700),(1900,1700),(1840,900),(1000,130)])
up=up*(hold>0); c=cv2.morphologyEx((up>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); up=np.maximum(up,c*.98); y0=1500; mk[:y0]=np.where(np.arange(y0)[:,None]<1300,up[:y0],np.maximum(mk[:y0],up[:y0]))
k=.275; right=2760; gx=1300+2668; gy=1122; ox=1122-right*k; oy=gy-gx*k; tip=(1066*k+ox,40*k+oy); print('900 tip',tip)
bg=R('assets/plates/03A.png'); bg=cv2.warpAffine(bg,np.float32([[1.31,0,-174],[0,1.31,gy-843*1.31-14]]),(1122,1402),borderMode=1)
f,m=place(T,mk,k,ox,oy); f=np.clip((f-128)*1.12+134,0,255)*np.array([1.0,1.03,1.05])
M=R('assets/plates/10B.png'); ref=M[:,1108:1112].mean(1,keepdims=True); dm=np.abs(M-ref).max(2); mm=np.clip((dm-30)/25,0,1); hull=poly(M.shape,[(744,430),(560,560),(322,785),(330,800),(545,880),(790,890),(1000,840),(1102,790),(1000,660),(884,575)])
mm=mm*(hull>0); c=cv2.morphologyEx((mm>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15))); c=ni.binary_fill_holes(c).astype(np.float32); c[:505]=0; mm=np.maximum(mm,c)
km=.74; my=540; g2,m2=place(M,mm,km,tip[0]-745*km,my-430*km)
al=np.maximum(m,m2); F=np.where((m2>m)[...,None],g2,f)
for x in(-3,3):
    t=np.zeros_like(al); cv2.line(t,(int(tip[0]+x),int(tip[1]+14)),(int(tip[0]+x),my),1.0,1,cv2.LINE_AA); F=F*(1-t[...,None])+np.array([70,62,58])*t[...,None]; al=np.maximum(al,t)
reflect(bg,F,al,gy,.6); q=al[...,None].copy(); q[gy+8:]=0; bg=bg*(1-q)+F*q; cv2.imwrite(S+'big.png',np.clip(bg,0,255))
r=[cv2.imread('assets/plates/01B.png'),cv2.imread(S+'red.png'),cv2.imread('assets/plates/10B.png'),cv2.imread(S+'big.png')]; cv2.imwrite(S+'zoom.png',np.hstack([cv2.imread(S+'red.png')[150:1050,480:1122],cv2.imread(S+'big.png')[0:900,480:1122],cv2.imread(S+'big.png')[780:1180,822:1122].repeat(2,0).repeat(2,1)[:800].__array__() if 0 else cv2.resize(cv2.imread(S+'big.png')[760:1160,822:1122],(675,900),interpolation=3)])); cv2.imwrite(S+'swap.png',cv2.resize(np.hstack(r),None,fx=.5,fy=.5,interpolation=3))
