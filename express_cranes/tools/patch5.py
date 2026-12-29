"""Two transition glitches in their cut: the fiery sun turned plain while leaving (170-183), and the map flashed in after white (360-371). -> .work/sp5/p1.mp4, p2.mp4   patch5.py THEIR.mp4"""
import cv2,sys,subprocess,numpy as np
def rd(p,a,b): c=cv2.VideoCapture(p); c.set(1,a); return [c.read()[1] for _ in range(a,b)]
def us(a): a=cv2.resize(a,(1080,1350),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); return np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.1))*.55,0,255)
def save(F,o):
    p=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s 1080x1350 -r 30 -i - -c:v libx264 -crf 6 -pix_fmt yuv420p {o}'.split(),stdin=subprocess.PIPE)
    for f in F: p.stdin.write(np.clip(f+.5,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
U=sys.argv[1]; M='output/express_cranes_2026.mp4'; u=[us(a) for a in rd(U,164,180)]; m=[a.astype(np.float32) for a in rd(M,180,184)]; yy,xx=np.mgrid[:1350,:1080].astype(np.float32)
# plain sun in the master gives the exact place of the sun in every frame
def sun(a): h=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2HSV); k=((h[...,0]<27)&(h[...,1]>150)&(h[...,2]>238)).astype(np.uint8); k[:, :240]=0; k[:,760:]=0; n,l,s,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((9,9)))); s=[(q[4],tuple(d),q) for q,d in zip(s[1:],c[1:]) if q[3]>60]; return max(s,key=lambda q:q[0]) if s else None
ref=u[0]; r0=sun(rd(M,164,165)[0]); cx,cy=r0[1]; R=r0[2][2]/2; print('sun',cx,cy,R); T=13; _t=np.linspace(0,1,2001); IO=lambda t:float(np.interp(t,3*(1-_t)**2*_t*.72+3*(1-_t)*_t**2*.18+_t**3,3*(1-_t)*_t**2+_t**3))   # the film's own easing curve
def out(f): return IO(min(max((f-180+T)/(2*T),0),1))
P=[]
for n in range(170,184):
    a=(u[n-164] if n<180 else m[n-180]).copy(); q=rd(M,n,n+1)[0]; s=sun(q); y=cy+out(n)*1350*1.02; 
    print(n,round(y),None if s is None else (round(s[1][0]),round(s[1][1]),s[2][2],s[2][3]),end=' | ')
    v=(out(n+.5)-out(n-.5))*1350*.26; dy=y-cy; t=cv2.warpAffine(ref,np.float32([[1,0,0],[0,1,dy]]),(1080,1350),borderMode=cv2.BORDER_REFLECT); k=np.clip((R*1.07-np.hypot(xx-cx,yy-y))/5,0,1)
    crane=np.clip((95-cv2.warpAffine(ref,np.float32([[1,0,0],[0,1,dy]]),(1080,1350),borderMode=cv2.BORDER_REFLECT).max(2))/30,0,1); k=k*(1-crane)
    if v>.6: t=cv2.GaussianBlur(t,(0,0),sigmaX=.01+.1,sigmaY=v); k=cv2.GaussianBlur(k,(0,0),sigmaX=.2,sigmaY=v)
    w=np.clip((n-170)/2,0,1); P.append(a*(1-(k*w)[...,None])+t*(k*w)[...,None])
save(P,'.work/sp5/p1.mp4'); W=np.float32([255,250,244])
Q=[]
for i,a in enumerate(rd(U,360,372)): e=.90*(1-(i+0)/11.)**1.8; Q.append(us(a)*(1-e)+W*e)
save(Q,'.work/sp5/p2.mp4'); s=lambda F:np.hstack([cv2.resize(f,(216,270),interpolation=3) for f in F[:12]]); cv2.imwrite(sys.argv[2]+'/p.jpg',np.vstack([s(P[2:]),s(Q)]),[1,90])
