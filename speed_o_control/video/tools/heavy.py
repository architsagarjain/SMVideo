"""Heavy-equipment view for the cabin window, from a CC0 photo ("Orange excavator", Luke Besley, Unsplash via Wikimedia Commons).
Other companies' names are painted out; the arm is lifted onto its own layer so it can dig. -> video/plates/heavy_bg.png, heavy_arm.png"""
import cv2, numpy as np, sys
im=cv2.imread(sys.argv[1]); H,W=im.shape[:2]; f=im.astype(np.float32)
def poly(p,s=0): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],255); return cv2.GaussianBlur(m,(0,0),s) if s else m
# ---- names off: smooth paint taken from the steel around each sign
def paint(p,grow=5,grain=2.2):
    global f
    m=cv2.dilate(poly(p),np.ones((grow*2+1,)*2,np.uint8)); q=cv2.inpaint(f.clip(0,255).astype(np.uint8),m,9,cv2.INPAINT_TELEA).astype(np.float32); q=cv2.GaussianBlur(q,(0,0),5)*.6+q*.4; q+=np.random.default_rng(2).normal(0,grain,(H,W,1)); a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.5)[...,None]; f=f*(1-a)+q*a
def steel(q,cl,cr,grain=2.5):
    """fill a sign (4 corners: tl,tr,br,bl) with the steel's own shading, blended between a column left of it and one right of it"""
    global f
    (x0,t0),(x1,t1),(x2,b1),(x3,b0)=q; X0,X1=min(x0,x3),max(x1,x2); col=lambda c,n: np.stack([cv2.GaussianBlur(f[int(c[1]):int(c[2]),c[0]-3:c[0]+4].mean(1),(1,0),2)[:,k] for k in range(3)],1)[np.linspace(0,int(c[2])-int(c[1])-1,n).astype(int)]
    L,R=col(cl,200),col(cr,200); out=f.copy()
    for x in range(X0-3,X1+4):
        u=np.clip((x-X0)/(X1-X0),0,1); t,b=t0+(t1-t0)*u-3,b0+(b1-b0)*u+3; ys=np.arange(int(t),int(b)+1); v=((ys-t)/(b-t)*199).clip(0,199).astype(int); out[ys,x]=L[v]*(1-u)+R[v]*u
    out+=np.random.default_rng(5).normal(0,grain,(H,W,1)); m=cv2.GaussianBlur(cv2.dilate(poly(q),np.ones((5,5),np.uint8)).astype(np.float32)/255,(0,0),1.2)[...,None]; f=f*(1-m)+out*m
steel([(846,626),(992,641),(989,700),(846,688)],(838,626,684),(999,644,700)); steel([(1562,853),(1612,858),(1618,909),(1567,908)],(1552,856,906),(1552,856,906))
paint([(602,556),(648,556),(648,578),(602,578)],3)
paint([(1364,970),(1446,968),(1446,987),(1364,988)],3); paint([(1131,993),(1179,993),(1179,1006),(1131,1006)],2); paint([(1246,876),(1268,876),(1268,888),(1246,888)],2); paint([(594,950),(618,952),(612,1000),(588,998)],3); paint([(612,884),(632,886),(622,950),(606,948)],3)
# ---- arm layer
A=[(622,508),(664,510),(676,548),(676,600),(684,640),(690,660),(676,720),(676,770),(664,800),(640,960),(622,1060),(612,1100),(602,1138),(496,1138),(504,1080),(500,1020),(526,930),(548,800),(552,660),(572,630),(584,570)]
arm=poly(A); hole=cv2.dilate(arm,np.ones((15,15),np.uint8))
s=.25; sm_=cv2.resize(f.clip(0,255).astype(np.uint8),None,fx=s,fy=s,interpolation=3); mh=cv2.resize(hole,(sm_.shape[1],sm_.shape[0]),interpolation=0); boom=cv2.resize(poly([(655,500),(1200,560),(1200,760),(650,690)]),(sm_.shape[1],sm_.shape[0]),interpolation=0); gr=np.zeros_like(mh); gr[int(1060*s):]=255; mb=cv2.dilate(((mh>0)|(boom>0)|(gr>0)).astype(np.uint8)*255,np.ones((3,3))); sky=cv2.inpaint(sm_,mb,12,cv2.INPAINT_TELEA); sky=cv2.resize(cv2.GaussianBlur(sky,(0,0),2),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); sky+=np.random.default_rng(3).normal(0,2.5,(H,W,1))
d=np.abs(f-sky).max(2); or_=f[...,2]-f[...,0]; al=np.clip((np.maximum(d,or_*1.2)-22)/40,0,1)*(cv2.GaussianBlur(arm,(0,0),1.2)/255.)
sky[1120:]=sky[1119:1120]; core=np.maximum(poly([(509,1124),(522,1092),(572,1068),(603,1082),(601,1132),(507,1132)],1.5),0)/255.; core0=core; core=poly([(590,560),(668,540),(676,650),(655,800),(612,1040),(580,1040),(578,800),(584,640)],1.5)/255.; core*=np.clip((or_-5)/20,0,1); al=np.maximum(np.maximum(al,core),core0); al=cv2.morphologyEx(al.astype(np.float32),cv2.MORPH_CLOSE,np.ones((5,5)))
keep=poly([(652,585),(700,585),(700,668),(660,690)],3)/255.                               # the boom end stays with the boom
hm=cv2.GaussianBlur(hole,(0,0),3)/255.; hm=hm*(1-keep); bg=f*(1-hm[...,None])+sky*hm[...,None]
gx0,gx1=470,640; src=f[1112:1160,gx0+150:gx1+150].copy(); gm=np.clip((np.arange(1112,1160)[:,None]+5-(1134-(np.arange(gx0,gx1)-gx0)[None]*.05))/5,0,1); e=np.clip(np.minimum(np.arange(gx0,gx1)-gx0,gx1-np.arange(gx0,gx1))/18,0,1)[None]*np.clip((1160-np.arange(1112,1160))/12,0,1)[:,None]; gm=gm*e; src=f[1107:1155,gx0+150:gx1+150]; bg[1112:1160,gx0:gx1]=bg[1112:1160,gx0:gx1]*(1-gm[...,None])+src*gm[...,None]
cv2.imwrite('video/plates/heavy_bg.png',bg.clip(0,255).astype(np.uint8)); cv2.imwrite('video/plates/heavy_arm.png',np.dstack([f.clip(0,255),al*255]).astype(np.uint8))
