"""Ending with two real SAC1600C7 cranes holding the sun. Run tools/real_crane_test.py first (writes .work/red_rgba.npz)."""
import cv2, numpy as np, sys
W,H=1122,1402; z=np.load('.work/red_rgba.npz'); I=z['img']; A=z['a'].astype(np.float32)/255
R=lambda p:cv2.imread(p).astype(np.float32)
def place(img,a,k,ox,oy):
    M=np.float32([[k,0,ox],[0,k,oy]]); return cv2.warpAffine(img*a[...,None],M,(W,H),flags=cv2.INTER_AREA),cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA)
def reflect(bg,f,a,g,op):
    yy,xx=np.mgrid[g:H,0:W].astype(np.float32); d=yy-g; mx=xx+(1+d*.004)*np.sin(yy*.4+np.sin(xx*.03)*2)*1.5; my=2*g-yy
    f=cv2.GaussianBlur(cv2.remap(f,mx,my,1),(0,0),1.3); m=cv2.GaussianBlur(cv2.remap(a,mx,my,1),(0,0),1.3); bg[g:]=bg[g:]*(1-m[...,None]*op)+f*op*.86
# second crane is mirrored, so its lettering is painted out first
hsv=cv2.cvtColor(I,cv2.COLOR_BGR2HSV); wh=((hsv[...,1]<125)&(hsv[...,2]>130)).astype(np.uint8); reg=np.zeros(A.shape,np.uint8)
for q in([(700,590),(790,590),(820,650),(745,650)],[(845,760),(890,750),(1000,960),(960,985)],[(632,1068),(705,1070),(705,1082),(632,1082)]): cv2.fillPoly(reg,[np.int32(q)],1)
J=cv2.inpaint(I,cv2.dilate(wh*reg,np.ones((5,5))),5,cv2.INPAINT_TELEA)
bg=R('assets/plates/01B.png'); L=bg.copy(); w=513; bg[:,w:2*w+1]=L[:,w::-1][:,:w+1]; n=W-2*w-1; bg[:,2*w+1:]=L[:,1:1+n]
sky=R('assets/plates/01A.png'); L=sky.copy(); sky[:,w:2*w+1]=L[:,w::-1][:,:w+1]; sky[:,2*w+1:]=L[:,1:1+n]
HZ,GY=980,1012; sky[:,500:530]=np.linspace(0,1,30)[None,:,None]*sky[:,531:532]+(1-np.linspace(0,1,30)[None,:,None])*sky[:,499:500]; s=1.0; cx,cy,r=561,590,146
# sun-free warm sky: the lit plate with its sun column replaced by the plate's own left edge, then a new glow and disc
base=np.repeat(cv2.GaussianBlur(bg[:,:60].mean(1,keepdims=True),(1,31),0),W,1); base[980:]=bg[980:]*0+np.repeat(bg[980:,:60].mean(1,keepdims=True),W,1); tex=sky[985:]-cv2.GaussianBlur(sky[985:],(0,0),9); base[985:]+=tex*1.6
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot(xx-cx,yy-cy); glow=np.exp(-np.maximum(d-r,0)/120)[...,None]*(yy<HZ)[...,None]; out=base+(np.float32([40,120,255])-base)*glow*.8
t=np.clip((yy-(cy-r))/(2*r),0,1)[...,None]; disc=np.float32([25,215,255])*(1-t)+np.float32([5,100,255])*t; m=np.clip(r-d+.5,0,1)[...,None]
fy=2*HZ-yy; fd=np.hypot(xx+np.sin(yy*.33+np.sin(xx*.03)*1.5)*(1+(yy-HZ)*.009)-cx,fy-cy); rm=(np.clip((r-fd)/22+.5,0,1)*(yy>HZ))[...,None]; t2=np.clip((fy-(cy-r))/(2*r),0,1)[...,None]; out=out*(1-rm*.85)+(np.float32([25,205,255])*(1-t2)+np.float32([5,100,255])*t2)*rm*.85
col=np.exp(-np.abs(xx-cx)/150)[...,None]*(yy>HZ)[...,None]*np.exp(-(yy-HZ)/260)[...,None]; out=out+(np.float32([30,150,255])-out)*col*.45
k=.665; al=np.zeros((H,W),np.float32); F=np.zeros((H,W,3),np.float32); tone=np.float32([.42,.55,1.0])
for img,flip in((I,0),(J,1)):
    a=A; im=img.astype(np.float32); lum=im.mean(2,keepdims=True); im=(im*.85+lum*.15)*tone*1.12
    if flip: im=im[:,::-1].copy(); a=a[:,::-1].copy()
    tip=428 if not flip else A.shape[1]-1-428; f,m2=place(im,a,k,(cx+26 if not flip else cx-26)-tip*k,GY-1186*k); F=F*(1-m2[...,None])+f; al=np.maximum(al,m2)
reflect(out,F,al,GY,.7); q=al.copy(); q[GY+6:]=0; out=out*(1-m)+disc*m
ty=int(GY-(1186-83)*k)+16
for sx in(-26,26): cv2.line(out,(cx+sx,ty),(cx+int(sx*1.0),cy-r+4),(20,26,40),2,cv2.LINE_AA)
F2=np.where((q>0)[...,None],F,0); out=out*(1-q[...,None])+F2
cv2.imwrite(sys.argv[1],np.clip(out,0,255).astype(np.uint8))
