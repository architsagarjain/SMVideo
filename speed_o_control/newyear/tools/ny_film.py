"""Assemble the 20.0 s Happy New Year film. ny_film.py still OUT.jpg f,f | chunk K N OUT.mp4"""
import sys,os,cv2,numpy as np,subprocess,glob; sys.path.insert(0,'video/tools')
import film as F
from film import say,shade,sm,eo,yy,xx,W,H,WHITE,GOLD,VIG,GR,cut,zoomblur
N=600; FR=os.environ.get('FR','.work/ny/fr'); WISH=[('LONGER REACH','RADIO REMOTES'),('SAFER STOPS','CRANE BRAKES'),('HIGHER LIMITS','LIMIT SWITCHES'),('ENDLESS POWER','BUSBARS & CABLE REELS'),('TOTAL CONTROL','CONTROLLERS & JOYSTICKS')]
def raw(f):
    p=f'{FR}/{f:04d}.png'
    if not os.path.exists(p):
        if not os.environ.get('DRAFT'): raise SystemExit(f'missing {f}')
        p=min(glob.glob(FR+'/0*.png'),key=lambda q:abs(int(q[-8:-4])-f))
    a=cv2.imread(p,-1).astype(np.float32)/255; a[...,:3]*=a[...,3:]; return a
def sky(f):
    g=np.exp(-(np.hypot((xx/W-.5)*W/H,yy/H-.42)/.42)**2)[...,None]; j=(f-90)%60 if 90<=f<390 else f-390 if 390<=f<450 else f-450 if f>=450 else 99; p=.55+.85*np.exp(-max(j,0)/9)
    return (np.array([.012,.007,.045])+g*np.array([.040,.030,.30])*p).astype(np.float32)
_lg=None
def logo():
    global _lg
    if _lg is None:
        a=cut('.work/logo_a.png',(70,430,1010,700)); y,x=np.nonzero(a[...,3]>.3); a=a[max(y.min()-6,0):y.max()+6,max(x.min()-6,0):x.max()+6].copy(); a[...,:3]=1; _lg=(a,cv2.imread('.work/logo_a.png')[1258:].astype(np.float32)/255)
    return _lg
def frame(f):
    a=cv2.resize(raw(f),(W,H),interpolation=cv2.INTER_LANCZOS4); a=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.3,0,1); im=a[...,:3]+sky(f)*(1-a[...,3:])
    q=cv2.resize(np.clip(im-.60,0,1)*1.6,(W//4,H//4),interpolation=cv2.INTER_AREA); b=sum(cv2.GaussianBlur(q,(0,0),z/4)*k for z,k in((6,.36),(24,.36),(80,.46))); im=(1-(1-np.clip(im,0,1))*(1-np.clip(cv2.resize(b,(W,H)),0,1)))*VIG
    for c,k in((90,.75),(150,.32),(210,.32),(270,.32),(330,.32),(390,.6),(450,.55)):                                        # burst flash
        if c-1<=f<c+9: v=k*np.exp(-max(f-c,0)/2.4)*(.5 if f<c else 1); g=np.exp(-(np.hypot(xx-540,yy-(570 if c<450 else 640))/760)**2)[...,None]; im=1-(1-np.clip(im,0,1))*(1-v*g*np.array([.62,.84,1.]))
    if 86<=f<104: k=np.sin(np.pi*(f-85)/19)**2; im=zoomblur(im.astype(np.float32),.10*k,1.)
    if 90<=f<390:
        i=(f-90)//60; t=(f-90)%60; shade(im,930,1180,.80); im*=1-.82*np.clip(1-(yy[...,None]-70)/130,0,1)*sm(f,92,104)*(1-sm(f,376,388)); say(im,'WISHING YOU',60,800,GOLD,112,f,98,386,sh=.8)
        A,B=WISH[i]; say(im,A,108 if len(A)<13 else 104,900,WHITE,1172,t,6,59,st=4,sh=.8); say(im,B,54,800,GOLD,1258,t,14,59,st=3,sh=.8)
    if f>=440: shade(im,850,1010,.86*sm(f,470,505))
    if f>=450:
        say(im,'HAPPY NEW YEAR',98,900,WHITE,440,f,456,st=6,sh=.85)
        lg,ft=logo(); e=eo(f,510,530); al0=sm(f,510,522)
        if al0>0:
            k=(.95+.05*e)*800/lg.shape[1]; L=cv2.warpAffine(lg,np.float32([[k,0,540-lg.shape[1]*k/2],[0,k,975+(1-e)*24]]),(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); al=L[...,3:].clip(0,1)*al0; im=im*(1-al)+al*np.array([.97,.99,1.])
            x=-200+1500*sm(f,528,560); im=im+np.exp(-((xx-yy*.35-x+300)/46)**2)[...,None]*al*np.array([-.5,-.2,0])*.8
        fy=int(round(92*(1-eo(f,518,538))))
        if fy<92: im[1258+fy:]=ft[:92-fy]
    if f<6: im=im*sm(f,-4,6)
    im=im+GR[f%4]*.007; return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        Z=float(os.environ.get('Z','.4')); r=[cv2.resize(frame(int(x)),None,fx=Z,fy=Z,interpolation=3) for x in sys.argv[3].split(',')]; n=int(os.environ.get('C','6')); r+=[r[0]*0]*(-len(r)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
    else:
        k,n,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 12 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv {o}'.split(),stdin=subprocess.PIPE)
        for f in range(N*k//n,N*(k+1)//n): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); assert p.wait()==0
