"""Assemble the 15 s New Year film. ny_film.py still OUT.jpg f,f | chunk K N OUT.mp4 | cover OUT.jpg f"""
import sys,os; os.environ.setdefault('FR','.work/ny/fr'); sys.path.insert(0,'tools')
import film as M,cv2,functools,subprocess,glob,numpy as np; from timing import sm,eo
W,H,N=1080,1350,450; FR=os.environ['FR']; INK,RED,WH=M.INK,M.RED,M.WH; yy,xx=M.yy,M.xx
def raw(f):
    p=f'{FR}/{f:04d}.png'
    if not os.path.exists(p):
        if not os.environ.get('DRAFT'): raise SystemExit(f'missing {f}')
        p=min(glob.glob(FR+'/[0-9]*.png'),key=lambda q:abs(int(q[-8:-4])-f))
    a=cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255; a=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.4))*.42,0,1); a=a+(a*a*(3-2*a)-a)*(.10+.16*sm(f,250,320))
    k=sm(f,255,335)                                                                       # clear the morning haze: deeper contrast, bluer sky, richer earth
    if k>0: q=np.clip((a-.10)/.82,0,1)**1.12; q=q+(q*q*(3-2*q)-q)*.30; g=(q*np.float32((.11,.59,.30))).sum(2,keepdims=True); c=(q.max(2)-q.min(2))[...,None]; w=np.clip((q[...,:1]-q[...,2:])*4+.5,0,1); a=a*(1-k)+np.clip(g+(q-g)*(1+(.08+.24*w)*(1-c)**1.2),0,1)*k
    g=a.mean(2,keepdims=True); a=np.clip(g+(a-g)*(1.04+.12*sm(f,250,330)),0,1); s=cv2.resize(a,(270,338),interpolation=cv2.INTER_AREA); h=np.clip(s-.80,0,1)*2.2; b=sum(cv2.GaussianBlur(h,(0,0),q)*w for q,w in((3,.5),(10,.6),(30,.7))); k=.75*(1-.72*sm(f,322,350)); return 1-(1-a)*(1-np.clip(cv2.resize(b,(W,H))*k*np.float32((.62,.84,1.)),0,.8))   # soft bloom, warm
@functools.lru_cache(1)
def logo(): l=M.assets()[0]; k=640/l.shape[1]; return cv2.resize(l,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
def frame(f):
    im=raw(f)*M.VIG; k=sm(f,122,138)*(1-sm(f,186,204)); 
    if k>0: s=np.clip((400-yy[...,None])/330,0,1)*.78*k; im=im*(1-s)+np.float32((.03,.03,.06))*s
    M.say(im,'STRONG ROOTS.',108,900,WH,214,f,126,200,sh=.6); M.say(im,'A TALLER YEAR.',108,900,WH,214,f,226,300,sh=.45)
    if f>=322:
        w=.34*sm(f,322,346)*np.clip((470-yy[...,None])/260,0,1); im=im*(1-w)+w*np.float32((.97,.97,.98)); l=logo(); x=540-l.shape[1]//2; e=eo(f,328,352); M.put(im,l.copy(),x,int(46+(1-e)*24),sm(f,328,342)); r=(f-356)/24
        if 0<r<1.2: m=np.exp(-((np.arange(l.shape[1])[None]+np.arange(l.shape[0])[:,None]*.4)/l.shape[1]-r*1.3+.1)**2/.004); M.put(im,np.dstack([np.ones(l.shape[:2]+(3,),np.float32),(m*l[...,3]*.55).astype(np.float32)]),x,46)
        M.say(im,'HAPPY NEW YEAR',100,900,INK,296,f,340,glow=.8)
    if f<8: im=im*sm(f,-2,8)
    im=im+M.GR[f%4]*.006; return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='still': Z=float(os.environ.get('Z','.4')); r=[cv2.resize(frame(int(x)),None,fx=Z,fy=Z,interpolation=3) for x in sys.argv[3].split(',')]; n=int(os.environ.get('C','6')); r+=[r[0]*0]*(-len(r)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
    elif c=='cover': cv2.imwrite(sys.argv[2],frame(int(sys.argv[3])),[1,95])
    else:
        k,n,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 12 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv {o}'.split(),stdin=subprocess.PIPE)
        for f in range(N*k//n,N*(k+1)//n): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); assert p.wait()==0
