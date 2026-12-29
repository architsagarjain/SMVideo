"""Sharper sunrise for the closing scene: the film's plate with a glowing sun, thin cloud and light on the water -> g3/dawn5.jpg, g3/glitter.png"""
import cv2,numpy as np
O='video/public/g3/'; R=np.random.default_rng(3); p=cv2.imread('assets/plates/09C.png').astype(np.float32)[:871]; h,w=p.shape[:2]; side=np.repeat(cv2.GaussianBlur((p[:,:40].mean(1,keepdims=True)+p[:,-40:].mean(1,keepdims=True))/2,(1,41),0),w,1)
K=2; side=cv2.resize(side,(w*K,h*K),interpolation=cv2.INTER_CUBIC); H,W=side.shape[:2]; yy,xx=np.mgrid[:H,:W].astype(np.float32)/K; cx,cy=w*.455,h*.905; r=np.hypot(xx-cx,yy-cy); g=side*1.1+np.float32([26,14,4]); lo=np.clip((yy/h-.45)/.55,0,1)[...,None]**1.6; g=g*(1-lo*.5)+np.float32([52,142,255])*lo*.5
n=sum(cv2.resize(R.normal(0,1,(int(H/(9*2**k))+2,int(W/(120*2**k))+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a for k,a in((0,.5),(1,.7),(2,.9))); band=np.exp(-((yy/h-.80)/.13)**2); c=np.clip((n-.35)/1.3,0,1)*band; lit=np.exp(-r/230)
g=g*(1-(c*.42)[...,None])+(np.float32([120,96,190])*(1-lit[...,None])+np.float32([120,205,255])*lit[...,None])*(c*.42)[...,None]
g+=(np.exp(-np.maximum(r-56,0)/14)*.22+np.exp(-np.maximum(r-56,0)/52)*.36+np.exp(-r/190)*.34)[...,None]*np.float32([26,120,235]); d=np.clip((58-r)/5.,0,1)[...,None]; q=np.clip(r/57,0,1)[...,None]**2.6; g=np.clip(g,0,255)*(1-d)+(np.float32([214,252,255])*(1-q)+np.float32([150,238,255])*q)*d
cv2.imwrite(O+'dawn5.jpg',np.clip(g+R.normal(0,1.2,g.shape),0,255),[1,96])
h,w=2048,512; a=np.zeros((h,w),np.float32); y=np.linspace(0,1,h)[:,None]; x=np.linspace(-1,1,w)[None]      # rows: far (top) -> near
for sx,sy,k in((26,2,1.),(60,4,.9),(120,9,.8)): t=R.normal(0,1,(h//sy+2,max(w//sx,2)+2)).astype(np.float32); a+=np.clip(cv2.resize(t,(w,h),interpolation=cv2.INTER_CUBIC)-.35,0,2)*k*.6
wd=.10+.42*(y)**.8; m=np.exp(-(x/wd)**2)*np.clip((1-y)/.10,0,1)*np.clip(y/.01,0,1); a=np.clip(a*.55+.10,0,1)*m; cv2.imwrite(O+'glitter.png',np.dstack([np.full((h,w),v,np.float32)for v in(120,196,255)]+[a*255]).astype(np.uint8))
