"""Assemble the 86.7 s film. film.py still OUT.jpg f,f | chunk K N OUT.mp4 | cover OUT.jpg f"""
import sys,os,json,cv2,math,functools,numpy as np,subprocess,glob; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
import timing as K; from timing import sm,eo
W,H,N=1080,1350,K.N; FR=os.environ.get('FR','.work/fr2'); cv2.setNumThreads(1); INK,RED,WH=(26,23,27),(206,22,18),(255,255,255)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=(1-.16*np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H)*1.35-.35,0,1)**1.5)[...,None]; R_=np.random.default_rng(2); GR=[R_.normal(0,1,(H,W,1)).astype(np.float32) for _ in range(4)]
BD=os.environ.get('BD','.work/bd2')
def src(f):
    """picture file, photo positions file, scene, frame in scene, scene length"""
    nm,a,b=next(q for q in K.SC if q[1]<=f<q[2]); t=f-a
    if nm not in K.BOARD: g=K.OLD[nm]+t; return f'{FR}/{g:04d}.png',f'.work/fr/q/{g:04d}.json',nm,t,b-a
    k=min(t,last(nm)); return f'{BD}/{nm}_{k:03d}.png',f'{BD}/q/{nm}_{k:03d}.json',nm,t,b-a
@functools.lru_cache(None)
def last(nm): L=glob.glob(f'{BD}/{nm}_*.png'); assert L or os.environ.get('DRAFT'),nm; return max([int(p[-7:-4]) for p in L] or [0])
@functools.lru_cache(2)
def _raw(f):
    p,qp,nm,t,L=src(f)
    if not os.path.exists(p):
        if not os.environ.get('DRAFT'): raise SystemExit(f'missing {p}')
        Q=glob.glob(f'{BD}/{nm}_*.png') if nm in K.BOARD else []
        if not Q: return np.full((H,W,3),.5,np.float32)
        p=min(Q,key=lambda q:abs(int(q[-7:-4])-t)); qp=f'{BD}/q/'+os.path.basename(p)[:-3]+'json'
    rd=lambda q:cv2.resize(cv2.imread(q),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255; a=rd(p)
    if nm in K.BOARD and (e:=last(nm))<=t<e+4 and os.path.exists(q:=f'{BD}/{nm}_{e-1:03d}.png'): w=(t-e+1)/5; a=a*w+rd(q)*(1-w)          # the held picture is rendered finer: melt into it
    a=a+(a-cv2.GaussianBlur(a,(0,0),1.4))*(.45 if nm not in K.BOARD else .30); a=np.clip(a,0,1); a=a+(a*a*(3-2*a)-a)*.16
    a=photos(grade(a,nm),qp,nm)
    if nm in K.BOARD: z=1.0+.035*t/L; a=cv2.warpAffine(a,np.float32([[z,0,540*(1-z)],[0,z,675*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); a=np.clip(a,0,1)      # a slow push-in over the board
    return a
@functools.lru_cache(12)
def tex(n): return cv2.imread(f'.work/tex/{n}.png',-1).astype(np.float32)/255 if n[:2]=='L_' else cv2.imread(f'.work/tex/{n}.jpg').astype(np.float32)/255
def photos(a,p,nm):
    """Set the client's photos into the frame again at full sharpness (the 3D render softens them), keeping the light of the scene."""
    if not os.path.exists(p):
        if os.environ.get('DRAFT') or nm not in('wall','team','fl','j1','j2','p1','p2','p3','vi'): return a
        raise SystemExit(f'missing {p}')
    y1,y0=(.9,-.1) if nm in('wall','fl') else (3.9,3.)
    for n,q,y in json.load(open(p)):
        al=sm(y,y1,y0) if False else 1-sm(y,y0,y1); q=np.float32(q)
        if al<=0 or q[:,1].max()<0 or q[:,1].min()>H: continue
        if n[:2]=='L_':                                                                    # flat label on a card: exactly as drawn
            t=tex(n); h,w=t.shape[:2]; k=np.linalg.norm(q[1]-q[0])/w; t=cv2.GaussianBlur(t,(0,0),.30/k); M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q-.5); b=cv2.warpPerspective(t,M,(W,H),flags=cv2.INTER_CUBIC); m=np.clip(b[...,3:],0,1)*(1-sm(y,.6,1.9)); a=a*(1-m)+np.clip(b[...,:3],0,1)*m; continue
        t=tex(n); h,w=t.shape[:2]; k=np.linalg.norm(q[1]-q[0])/w
        if k<.8: t=cv2.GaussianBlur(t,(0,0),.35/k)
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q-.5); b=cv2.warpPerspective(t,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=np.zeros((h+4,w+4),np.float32); m[2:-2,2:-2]=1; m=cv2.warpPerspective(m,M@np.float64([[1,0,-2],[0,1,-2],[0,0,1]]),(W,H),flags=cv2.INTER_LINEAR)
        s=(W//4,H//4); g=np.float32((.11,.59,.30)); m4=cv2.resize(m,s,interpolation=cv2.INTER_AREA); bl=lambda x:cv2.GaussianBlur(cv2.resize(x@g,s,interpolation=cv2.INTER_AREA)*m4,(0,0),22); r=np.clip((bl(a)+.004)/(bl(b)+.004),.5,1.3)**.45; r=cv2.resize(r,(W,H))[...,None]; m=(m*al)[...,None]; a=a*(1-m)+np.clip(b*r,0,1)*m
    return a
LEV={'open':(.09,.94),'bore':(.03,.92),'piles':(.10,.92),'p1':(.04,.95),'p2':(.04,.95),'p3':(.04,.95),'fl':(.04,.95),'wall':(.08,.94),'road':(.06,.91),'j1':(.03,.97),'j2':(.03,.97),'team':(.03,.97),'vi':(.10,.97),'end':(.10,.97)}   # black and white point of each scene
def grade(a,nm):
    """Client: 'a bit dull'. Clear the haze, deepen the contrast, richer earth and sky (reds are already strong, so they get less)."""
    lo,hi=LEV[nm]; a=np.clip((a-lo)/(hi-lo),0,1)**1.04; a=a+(a*a*(3-2*a)-a)*.30; g=(a*np.float32((.11,.59,.30))).sum(2,keepdims=True); sat=(a.max(2)-a.min(2))[...,None]; cool=np.clip((a[...,:1]-a[...,2:])*4+.5,0,1); a=g+(a-g)*(1+(.22+.46*cool)*(1-sat)**1.2); return np.clip(a,0,1)
def raw(f): return _raw(f).copy()
# ---- the earth rushing past between scenes
def _soil(h=1500):
    r=np.random.default_rng(5); n=lambda s,k: cv2.resize(r.normal(0,1,(max(h//s,2),max(W//s,2))).astype(np.float32),(W,h),interpolation=cv2.INTER_CUBIC)*k; y=np.arange(h,dtype=np.float32)[:,None]+n(160,26)+n(40,7); C=np.float32([(176,208,232),(238,246,252),(150,188,224),(200,224,242),(238,246,252),(182,196,212),(176,208,232)])/255; q=np.clip(y/h*6,0,5.99); i=q.astype(int); t=np.clip((q-i-.42)/.16,0,1)[...,None]; return np.clip((C[i]*(1-t)+C[i+1]*t)*(1+n(6,.05)+n(18,.06))[...,None],0,1)
SOIL=_soil(); UP={'piles','wall','road','vi'}                                                     # scenes on the surface: we travel up to them
def travel(f,c,nm):
    """Whip through the ground around cut c, 9 frames either side."""
    k=lambda x:(lambda t:t*t*t*(t*(6*t-15)+10))(min(max((x-c+9)/18,0),1)); A,B=raw(min(f,c-1)),raw(max(f,c)); S=np.vstack([B,SOIL,A] if nm in UP else [A,SOIL,B]); T=S.shape[0]-H; g=lambda x:(1-k(x) if nm in UP else k(x))*T; a,b=g(f-.35),g(f+.35); L=abs(b-a); m=max(int(L),1); o=int(min(a,b)); C=np.cumsum(np.vstack([np.zeros((1,W,3)),S.astype(np.float64)]),axis=0) if m>1 else None; i=np.arange(H)+min(o,T-m)
    return (S[o:o+H] if m<=1 else (C[i+m]-C[i])/m).astype(np.float32)
def base(f):
    for (_,_,c),(nm,_,_) in zip(K.SC[:-1],K.SC[1:]):
        if c-9<=f<c+9: return travel(f,c,nm)
    return raw(f)
# ---- type: words rise out of the ground line
@functools.lru_cache(None)
def font(s,w): q=ImageFont.truetype('assets/Montserrat.ttf',s); q.set_variation_by_axes([w]); return q
@functools.lru_cache(400)
def words(t,s,w,c,cx,y):
    fn=font(s,w); sp=fn.getlength(' '); ww=t.split(' '); L=[fn.getlength(q) for q in ww]; tot=sum(L)+sp*(len(L)-1); assert tot<=1000,(t,tot); x=cx-tot/2; o=[]
    for q,l in zip(ww,L):
        im=Image.new('RGBA',(int(l)+44,int(s*1.75)),(*c,0)); ImageDraw.Draw(im).text((22+x-math.floor(x),int(s*1.2)),q,font=fn,fill=(*c,255),anchor='ls'); a=np.asarray(im).astype(np.float32)/255; o.append((math.floor(x)-22,int(y)-int(s*1.2),a[...,[2,1,0,3]])); x+=l+sp
    return o
def put(im,t,x,y,a=1.):
    h,w=t.shape[:2]; x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0 or a<=.003: return
    t=t[y0-y:y1-y,x0-x:x1-x]; k=t[...,3:]*a; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-k)+t[...,:3]*k
def say(im,t,s,w,c,y,f,t0,t1=9e9,st=3,sh=0.,glow=0.,cx=540):
    if f<t0 or f>=t1: return
    o=sm(f,t1-8,t1)
    for i,(x,y0,a) in enumerate(words(t,s,w,c,cx,y)):
        k=eo(f,t0+i*st,t0+i*st+15); d=(1-k)*s*1.05+o*s*1.05; h,wd=a.shape[:2]; b=cv2.warpAffine(a,np.float32([[1,0,0],[0,1,d]]),(wd,h)); cut_=int(s*1.2)+int(s*.24); e=1-min(max(d/(s*1.05),0),1)
        if d>.3: b=b.copy(); b[cut_:]=0
        for m,col in((sh,0.),(glow,1.)):
            if m: r=int(s*.2)+8; q=cv2.copyMakeBorder(b[...,3],r,r,r,r,cv2.BORDER_CONSTANT); q=cv2.GaussianBlur(q,(0,0),s*.09+4); put(im,np.dstack([np.full_like(q,col)]*3+[np.clip(q*m,0,1)]),x-r,y0-r+(3 if col==0 else 0),e)
        put(im,b,x,y0)
PAPER=np.float32((.90,.955,.985))                                                     # warm white behind the dark headlines on the light earth
def veil(im,y0,y1,k): g=np.clip((yy[...,None]-y0)/(y1-y0),0,1)*k; im[:]=im*(1-g)+PAPER*g
@functools.lru_cache(1)
def assets():
    l=np.asarray(Image.open('assets/gt_logo_wide.png').convert('RGBA')).astype(np.float32)/255; y,x=np.nonzero(l[...,3]>.2); l=l[y.min():y.max()+1,x.min():x.max()+1][...,[2,1,0,3]]; k=780/l.shape[1]; l=cv2.resize(l,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); return l,cv2.imread('assets/footer.png').astype(np.float32)/255
def frame(f):
    im=base(f)*VIG; nm,a,b=next(q for q in K.SC if q[1]<=f<q[2]); t=f-a; L=b-a; g=.55
    if nm=='open': say(im,'THE YEAR',112,700,INK,146,t,34,148,glow=g); say(im,'BELOW THE SURFACE',78,700,RED,232,t,42,148,glow=g)
    if nm=='bore':
        veil(im,880,1130,.86*sm(t,12,26)*(1-sm(t,L-14,L-4))); n=max(2,round(21*sm(t,16,86))); say(im,f'{n} YEARS',178,700,INK,1150,t,14,L-9,glow=.7); say(im,'GOING DEEPER SINCE 2005',60,600,RED,1240,t,30,L-9,glow=.7)
    if nm=='piles': say(im,f'{K.pile_count(t):,}',190,700,INK,186,t,12,L-9,glow=g); say(im,'PILES AT NABINAGAR, BIHAR',62,700,RED,284,t,26,L-9,glow=g)
    if nm=='wall': say(im,'BUILT INTO INDIA',103,700,INK,150,t,-6,35,glow=g)
    if nm=='road': say(im,'OUR BIGGEST ACHIEVEMENT',64,700,INK,126,t,14,L-9,glow=g); say(im,'BHUBANESWAR TO PURI',72,700,RED,214,t,26,L-9,glow=g); say(im,'NHAI, NH-316, ODISHA',54,700,INK,284,t,38,L-9,glow=g)
    if nm in('j1','j2','team'):
        k=1. if nm=='j2' else sm(t,6,20); k*=1 if nm=='j1' else 1-sm(t,L-14,L-4); s_=np.clip((350-yy[...,None])/240,0,1)*.90*k; im=im*(1-s_)+PAPER*s_
        if nm=='team': say(im,'OUR STRONGEST LAYER',72,700,INK,132,t,8,L-9,glow=g); say(im,'OUR PEOPLE',112,700,INK,240,t,16,L-9,glow=g)
        else: q,e=(0,9e9) if nm=='j1' else (107,107+L-9); say(im,'WELCOME TO THE TEAM',72,700,INK,122,t+q,10,e,glow=g); say(im,'OUR 8 NEW JOINERS',86,700,INK,216,t+q,20,e,glow=g)
    if nm=='end':
        w=.42*sm(t,300,330)*np.clip((450-yy[...,None])/250,0,1); im=im*(1-w)+w*np.float32((.97,.97,.98))
        say(im,'WHAT WE BUILD BELOW',71,700,INK,140,t,122,214,glow=g); say(im,"HOLDS WHAT'S NEXT",82,700,RED,228,t,136,214,glow=g); say(im,'THANK YOU',150,700,INK,200,t,218,302,glow=g); say(im,'FOR BUILDING WITH US',62,700,RED,284,t,230,302,glow=g)
        lg,ft=assets(); e=eo(t,310,334)
        if t>=310: q=lg.copy(); put(im,q,540-lg.shape[1]//2,int(48+(1-e)*26),sm(t,310,324)); r=(t-336)/22; m=np.exp(-((np.arange(lg.shape[1])[None]+np.arange(lg.shape[0])[:,None]*.4)/lg.shape[1]-r*1.3+.1)**2/.004) if 0<r<1.2 else None
        if t>=310 and m is not None: put(im,np.dstack([np.ones(lg.shape[:2]+(3,),np.float32),(m*lg[...,3]*.55).astype(np.float32)]),540-lg.shape[1]//2,48)
        say(im,'HAPPY NEW YEAR',98,700,INK,346,t,322,glow=.8); y=int(round(ft.shape[0]*(1-eo(t,330,350))))
        if t>=330 and y<ft.shape[0]: im[H-ft.shape[0]+y:]=ft[:ft.shape[0]-y]
    if f<7: im=im*sm(f,-3,7)
    im=im+GR[f%4]*.006; return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='still': Z=float(os.environ.get('Z','.4')); r=[cv2.resize(frame(int(x)),None,fx=Z,fy=Z,interpolation=3) for x in sys.argv[3].split(',')]; n=int(os.environ.get('C','6')); r+=[r[0]*0]*(-len(r)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
    elif c=='cover': cv2.imwrite(sys.argv[2],frame(int(sys.argv[3])),[1,95])
    else:
        k,n,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 12 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv {o}'.split(),stdin=subprocess.PIPE)
        for f in range(N*k//n,N*(k+1)//n): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); assert p.wait()==0
