"""The client's own photos, cropped and cleaned for the big photo wall -> .work/tex/w_*.jpg. Reads downloaded photos: run with -I."""
import cv2,numpy as np,os
R='.work/'; T=R+'tex/'
# name: (source, crop box as fractions x0,y0,x1,y1, width:height on the wall in scene units)
SPEC={'w_cage':('content/12.jpg',(0,.02,1,.98),(21.6,27.6)),'w_nabi':('content/07.jpg',(0,.05,1,.89),(23.4,14.75)),'w_grab':('content/11.jpg',(0,0,1,.89),(23.4,14.75)),
 'w_three':('content/06.jpg',(0,0,1,.86),(12.2,23.2)),'w_green':('content/08.jpg',(0,0,1,.86),(12.2,23.2)),'w_road':('content/10.jpg',(.08,0,.92,.86),(23.4,14.75)),'w_pit':('content/13.jpg',(.03,0,.92,1),(23.4,14.75)),
 'w_metro':('gal/035.img',(0,.09,1,1),(12.2,13.6)),'w_night':('gal/101.img',(0,.05,1,1),(12.2,13.6)),'w_meet':('content/01.jpg',(.24,0,.985,1),(24.9,14.2)),
 'n_team':('gal/065.img',(0,.0,1,.76),(16.4,9.3)),'n_tbt':('content/04.jpg',(0,0,1,1),(16.4,9.3))}
def clean(a):
    a=a.astype(np.float32)/255; a=cv2.bilateralFilter(a,5,.045,2.); l=a@np.float32([.11,.59,.30]); lo,hi=np.percentile(l,(.7,99.3)); a=np.clip((a-lo*.8)/(hi-lo*.8+.01),0,1)
    L=cv2.cvtColor((a*255).astype(np.uint8),cv2.COLOR_BGR2LAB); q=cv2.createCLAHE(1.5,(4,4)).apply(L[...,0]); L[...,0]=cv2.addWeighted(L[...,0],.5,q,.5,0); a=cv2.cvtColor(L,cv2.COLOR_LAB2BGR).astype(np.float32)/255
    g=(a@np.float32([.11,.59,.30]))[...,None]; s=(a.max(2)-a.min(2))[...,None]; a=g+(a-g)*(1+.30*(1-s)); return np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.6))*.55,0,1)
if __name__=='__main__':
    for n,(f,(x0,y0,x1,y1),(w,h)) in SPEC.items():
        a=cv2.imread(R+f); H,W=a.shape[:2]; a=a[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]; H,W=a.shape[:2]; k=w/h
        if W/H>k: c=int((W-H*k)/2); a=a[:,c:c+int(H*k)]
        else: a=a[:int(W/k)]                                                               # keep the top: machines are tall
        ow=int(w*(46 if n[0]=='w' else 64)); b=cv2.resize(a,(ow,int(ow/k)),interpolation=cv2.INTER_LANCZOS4 if ow>a.shape[1] else cv2.INTER_AREA); cv2.imwrite(T+n+'.jpg',(clean(b)*255+.5).astype(np.uint8),[1,94]); print(n,a.shape,b.shape)
