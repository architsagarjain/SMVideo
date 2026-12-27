"""Cut-outs (with edge clean-up) and photo textures. Reads downloaded photos: run with -I."""
import cv2,numpy as np,os
from PIL import Image
C='.work/cut/'; T='.work/tex/'
def cut(n,o,box=None,wipe=()):
    im=cv2.imread(C+n+'.jpg'); a=cv2.imread(C+f'assets/masks/{n}.png',0).astype(np.float32)/255
    for x0,y0,x1,y1 in wipe: a[y0:y1,x0:x1]=0
    a=np.clip((a-.25)/.6,0,1); k=(a>.92).astype(np.float32); f=im.astype(np.float32); num=cv2.GaussianBlur(f*k[...,None],(0,0),3); den=cv2.GaussianBlur(k,(0,0),3)[...,None]; f=np.where(k[...,None]>0,f,np.where(den>.01,num/np.maximum(den,1e-4),f))
    if box: f=f[box[1]:box[3],box[0]:box[2]]; a=a[box[1]:box[3],box[0]:box[2]]
    y,x=np.nonzero(a>.3); q=slice(y.min(),y.max()+1),slice(x.min(),x.max()+1); r=np.dstack([f[q],a[q]*255]).clip(0,255).astype(np.uint8); cv2.imwrite(T+o+'.png',r); print(o,r.shape,'box',x.min(),y.min(),x.max(),y.max())
if __name__=='__main__':
    for n,o,k in(('grab','grab',{}),('whitec','rig',{'wipe':[(60,0,107,66),(160,0,443,66)]}),('yellow','rig2',{}),('three','three',{})):
        if os.path.exists(C+f'assets/masks/{n}.png'): cut(n,o,**k)
    r=cv2.imread(T+'rig.png',-1); t=r[:36].astype(int); red=(t[...,2]-t[...,1]>45); g=t[...,:3].min(2); t[red]=np.dstack([g+70,g+74,g+76,t[...,3]])[red].clip(0,255); r[:36]=t; r[606:,:50,3]=0      # watermark tint off the mast head; the 3D auger replaces the one in the photo
    cv2.imwrite(T+'rig.png',r)
