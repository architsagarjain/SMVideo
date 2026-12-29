"""The Page Turns, 450 frames: film.py OUTDIR scale% samples a:b:step|a,b [threads]   (run from geetech/ with the bpy python; finished frames are kept)
0-1 s the last page | 1-3.4 s it turns over and the pop-up stands up | 4-9.5 s bridge, trucks, rig, sunrise, headline | 10-15 s the wish and the logo"""
import sys,os,time
sys.path.insert(0,'newyear4/tools'); from cal import *
import cal
from scipy.interpolate import PchipInterpolator as PC
FPS=30
def E(t,a,b): return float(sst((t-a)/(b-a)))
def back(t,a,d=.55,o=1.9):                                                         # ease out with a small overshoot
    q=min(max((t-a)/d,0),1)-1; return max(1e-3,1+(o+1)*q**3+o*q*q) if t>a else 1e-3
def K(*ks): T_=[k[0] for k in ks]; f=PC(T_,np.array([k[1] for k in ks],float)); return lambda t: f(np.clip(t,T_[0],T_[-1]))
CAM=K((0,(1.9,-12.0,9.4)),(.9,(1.8,-11.9,9.2)),(3.2,(3.9,-14.2,8.2)),(4.1,(3.1,-14.9,7.6)),(6.0,(-2.5,-14.9,5.9)),(9.3,(-3.6,-14.5,5.3)),(11.4,(-.25,-22.3,9.5)),(15,(0,-21.6,9.2)))
AT=K((0,(.05,-3.05,.25)),(.9,(.05,-3.0,.25)),(3.2,(.05,-1.15,2.35)),(4.1,(.0,-.7,2.8)),(6.0,(-.10,.25,3.7)),(9.3,(.05,.35,3.8)),(11.4,(0,0,3.74)),(15,(0,0,3.80)))
LENS=K((0,63),(.9,64),(3.2,47),(4.1,45),(6.0,44),(9.3,45),(11.4,55),(15,55)); FOC=K((0,(0,-3.6,.3)),(1.,(0,-3.6,.3)),(3.2,(0,-1,2.2)),(6,(0,.6,2.6)),(15,(0,.6,3)))
def opening(t): return math.pi*E(t,1.05,3.55)                                       # angle of the turning sheet at the hinge
def sheet(t):
    """the 31 December sheet: one roll whose axis starts across the corner and straightens as it runs back to the hinge"""
    q=E(t,.55,2.05); fl=.10*math.sin(t*5.2)*(1-E(t,.5,.8)); th=opening(t); s=E(t,.75,1.75); ax=.50*(1-s); ay=math.sqrt(1-ax*ax); L=PL-.22
    c0=(5.95-.2*E(t,0,.55)-.12*fl)*(1-q)+(.22*ay-3*ax*0)*q; r0=.62*(1-s)+1.75*s; r0=r0*(1-E(t,1.9,3.3))+.03*E(t,1.9,3.3); qm=min(2.5*(1-E(t,.9,2.1))+(th+.95*(1-E(t,2.2,3.55)))*E(t,.9,2.1),math.pi)
    return c0,r0,qm,ax,ay,th
KX,NY=36,90; X_=np.linspace(-PW/2,PW/2,KX+1); S_=np.linspace(0,PL-.22,NY+1); X,Sg=np.meshgrid(X_,S_)
def sheetv(t):
    c0,r0,qm,ax,ay,th=sheet(t); d=np.maximum(0,X*ax+(Sg+.22)*ay-c0); q=np.minimum(d/r0,qm); e=d-q*r0; al=r0*np.sin(q)+e*np.cos(q)-d; up=r0*(1-np.cos(q))+e*np.sin(q)
    y=-(Sg+.22*math.cos(th)+al*ay); z=TOP+.015+.22*math.sin(th)+up
    return np.stack([X+al*ax,y,z],-1).reshape(-1,3).astype(np.float32)
def setv(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
class Film:
    def __init__(s,spp,scale,th):
        o=dict(S['4'],plate=1,wish=0,confetti=0,clouds=(),peel=None); o['cam']=S['1']['cam']; g=cal.build; cal.build=lambda M,o: setattr(s,'M',M)
        old=set(); scene(o,spp,scale,th); cal.build=g; D=bpy.data.objects; M=s.M; c=bpy.context.scene.cycles; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'; c.max_bounces=3; c.diffuse_bounces=1; c.pixel_filter_type='BLACKMAN_HARRIS'; c.filter_width=1.7; c.adaptive_threshold=.05; c.adaptive_min_samples=4; bpy.context.scene.render.image_settings.compression=5
        for m in M.values():                                                       # no light through card: only the sheet that turns keeps it
            if m is not M['p31']:
                for n in list(m.node_tree.nodes):
                    if n.type=='MIX_SHADER': n.inputs[0].default_value=0; sh=n.inputs[1].links[0].from_socket; m.node_tree.links.new(sh,[q for q in m.node_tree.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
        s.plate=D['pl'].parent; s.cam=D['c']; D.remove(D['dec'])
        w=KX+1; uv=np.stack([X/PW+.5,1-Sg/(PL-.22)],-1).reshape(-1,2); s.sh=mesh('dec',sheetv(0),[(j*w+i,(j+1)*w+i,(j+1)*w+i+1,j*w+i+1) for j in range(NY) for i in range(KX)],M['p31'],uv=uv); [setattr(p,'use_smooth',True) for p in s.sh.data.polygons]
        s.L=[]; s.B=[]; s.pop(M); s.words(M); s.conf(M); s.sky(M)
    def lay(s,d,a): e=empty(); s.L.append((e,d,a)); return e
    def pop(s,M):
        I=lambda p,x=0,y=0,z=0: (lambda e:(parent(e,p),setattr(e,'location',(x,y,z)),e)[2])(empty()); s.grow=[]                  # (object, start, kind)
        L=s.lay(3.75,1.95); s.sun=I(L); cut([disc(0,2.95,2.75,120)],M['gold'],s.sun,0,.07)
        T1=(((-2.55,.80,3.2,'cream'),(-1.62,.72,2.45,'rose'),(-.62,.86,3.0,'ink'),(.45,.80,2.5,'cream'),(1.45,.78,3.5,'rose'),(2.45,.86,2.8,'ink')),((-2.1,.9,2.0,'ink'),(-1.02,.74,1.5,'cream'),(.10,.95,1.95,'rose'),(1.15,.72,1.55,'ink'),(2.15,.94,2.05,'cream')))
        for a,(d,B) in enumerate(zip((3.05,2.35),T1)):
            L=s.lay(d,1.75-.12*a)
            for i,(x,w,h,c) in enumerate(B): e=I(L,x); building(e,M,0,w,h,c,.06*(i%2),seed=a*20+i); s.grow.append((e,1.42+.06*i+.10*a,'y'))
            for i,(x,w,h,c) in enumerate(((-4.1,.9,2.5-a*.8,'ink'),(-3.2-a*.1,.7,2.0-a*.5,'cream'),(3.3,.8,2.2-a*.6,'cream'),(4.25,.9,2.7-a*.9,'rose'),(5.2,.8,1.9-a*.5,'ink'),(-5.1,.9,1.8-a*.4,'rose'))): e=I(L,x); building(e,M,0,w,h,c,.03*(i%3),seed=60+a*20+i); s.grow.append((e,3.75+.28*(abs(x)-3.2)+.08*a,'y'))
        L=s.br=s.lay(1.45,1.5); s.dk=lambda x: 1.62+.30*(1-(x/5.8)**2); dk=s.dk
        def strip(mat,hi,lo,z,th):                                                 # deck as a mesh whose ends travel
            N=60; f=[]; 
            for i in range(N): a,b=4*i,4*i+4; f+=[(a,b,b+1,a+1),(a+1,b+1,b+2,a+2),(a+2,b+2,b+3,a+3),(a+3,b+3,b,a)]
            f+=[(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)]
            def v(w): xs=np.linspace(-w,w,N+1); return [p for x in xs for p in((x,dk(x)+hi,z+th/2),(x,dk(x)+lo,z+th/2),(x,dk(x)+lo,z-th/2),(x,dk(x)+hi,z-th/2))]
            o=mesh('deck',v(2.95),f,mat); parent(o,L); return o,v
        s.deck=[strip(M['red'],0,-.24,.10,.46),strip(M['cream'],.09,0,.34,.07)]
        for X_0 in(-1.75,1.75):
            b=dk(X_0); X=X_0; cut([[(X-.50,0),(X-.24,0),(X-.10,b-.1),(X-.075,b+2.2),(X+.075,b+2.2),(X+.10,b-.1),(X+.24,0),(X+.50,0),(X+.17,b+2.75),(X+.13,b+3.35),(X-.13,b+3.35),(X-.17,b+2.75)]],M['cream'],L,.02,.16); cut([rect(X-.26,b-.52,X+.26,b-.30)],M['cream'],L,.02,.15); cut([[(X-.19,b+3.35),(X+.19,b+3.35),(X+.12,b+3.52),(X-.12,b+3.52)]],M['red'],L,.02,.2)
            for i in range(8):
                for sg in(-1,1):
                    outer=sg*X>0; xx=X+sg*(.40+.36*i if outer else .36+.205*i); e=I(L,X,b+1.55+.21*i,.13); wire([(0,0),(xx-X,dk(xx)+.05-(b+1.55+.21*i))],M['cable'],e,.017); s.grow.append((e,2.5+.06*i if abs(xx)<2.9 else 4.0+.13*(i-3),'all'))
        for x in(-4.6,-3.5,3.5,4.6): e=I(L,x); cut([rect(-.13,0,.13,dk(x)-.2)],M['cream'],e,.05,.14); s.grow.append((e,3.85+.22*(abs(x)-3.5),'y'))
        s.tr=[]
        for i,c in enumerate(('gold','cream','ink','gold','cream','ink')): e=I(L); truck(e,M,0,0,c,.62,1,0); s.tr.append((e,i))
        L=s.lay(.55,1.62); R_=I(L,-2.0); R_.scale=(.66,.66,1); s.grow.append((R_,2.0,'rig')); s.rig(R_,M)
        for i,x in enumerate((.95,1.55,2.15)): e=I(L,x); cut([rect(-.17,0,.17,.95)],M['cream'],e,.05,.16); [wire([(q,.90),(q,1.29)],M['ink'],e,.013,.05) for q in(-.11,-.04,.04,.11)]; s.grow.append((e,2.2+.16*i,'y'))
        for i,(x,h,z) in enumerate(((.28,.62,0),(-.45,.42,.1),(2.72,.75,.05))): e=I(L,x); cut([[(-h*.34,.12),(h*.34,.12),(0,h*1.5)]],M['ink'],e,z,.05); cut([rect(-.03,0,.03,.14)],M['cream'],e,z,.05); s.grow.append((e,2.3+.12*i,'all'))
    def rig(s,e,M):
        I=lambda: parent(empty(),e)
        tr=[(x_*.98+a*.28*math.cos(t),.30+.27*math.sin(t)) for x_,a,ts in((.72,1,np.linspace(-math.pi/2,math.pi/2,12)),(-.72,1,np.linspace(math.pi/2,1.5*math.pi,12))) for t in ts]; cut([tr],M['ink'],e,.10,.10)
        for q in(-.70,-.35,0,.35,.70): cut([disc(q,.30,.13,22)],M['cream'],e,.17,.03)
        cut([[(-1.25,.62),(.62,.62),(.62,1.05),(.40,1.62),(-.25,1.62),(-.25,1.38),(-1.25,1.38)],[(.02,1.10),(.02,1.48),(.34,1.48),(.48,1.10)]],M['red'],e,.06,.12); cut([rect(-1.32,.70,-1.02,1.30)],M['ink'],e,.13,.05); cut([[(.45,.95),(1.02,1.75),(1.02,2.05),(.38,1.22)]],M['ink'],e,-.02,.06)
        cut([rect(1.0,.55,1.26,5.0),*[[(1.06,y),(1.20,y),(1.13,y+.20)][::-1] for y in np.arange(.75,4.7,.34)]],M['cream'],e,.05,.10); cut([[(.90,5.0),(1.62,5.0),(1.54,5.24),(.98,5.24)]],M['red'],e,.05,.12)
        s.dr=I(); cut([rect(1.36,.05,1.48,4.0)],M['ink'],s.dr,.05,.05); cut([rect(1.24,2.35,1.62,2.80)],M['red'],s.dr,.10,.10); s.au=parent(empty(),s.dr)
        for i in range(9): y=-.02+.16*i; cut([[(1.26,y),(1.60,y+.10),(1.60,y+.15),(1.26,y+.05)]],M['red'],s.au,.12,.05)
        wire([(-.9,1.38),(1.05,5.05)],M['ink'],e,.014,.02)
    def words(s,M):
        s.lt=[]; sz=3.15; fnt=bpy.data.fonts.load(FN,check_existing=True)
        for r,w in enumerate(('HAPPY','NEW YEAR')):
            O=text(w,sz,M['cream'],(0,0,0),th=.2); bpy.context.view_layer.update(); W=O.dimensions.x; bpy.data.objects.remove(O); x=-W/2; pos=[]
            for i in range(1,len(w)+1): q=text(w[:i],sz,M['cream'],(0,0,0),th=.2,align='LEFT'); bpy.context.view_layer.update(); pos.append(max(p[0] for p in q.bound_box)); bpy.data.objects.remove(q)
            for i,ch in enumerate(w):
                if ch==' ': continue
                q=text(ch,sz,M['cream'],(0,0,0),th=.2,align='LEFT'); bpy.context.view_layer.update(); hi=max(p[0] for p in q.bound_box); q.visible_shadow=False; s.lt.append((q,-W/2+pos[i]-hi,9.80-r*sz*.82,len(s.lt)))
    def conf(s,M):
        s.cf=[]; r=np.random.default_rng(4)
        for i in range(190):
            x=r.uniform(-9,9); y=r.uniform(5.7,8.5) if abs(x)<5.9 else r.uniform(-3,7); a=r.uniform(.10,.18); e=empty(); cut([rect(-a,-a*.55,a,a*.55)] if i%3 else [disc(0,0,a*.8,16)],M[('gold','cream','gold','rose')[i%4]],e,0,.012,.002); s.cf.append((e,x,y,r.uniform(0,11),r.uniform(1.5,2.6),r.uniform(0,6.28,3),r.uniform(-3.4,3.4,3),r.uniform(0,6.28)))
    def sky(s,M):
        s.cl=[]
        for i,(x,y,z,k,a) in enumerate(((-4.9,4.6,6.1,1.,4.3),(4.8,3.9,5.5,.85,4.6))): e=empty(); e.rotation_euler=(math.pi/2,0,0); cut([disc(0,0,.5,40)],M['cream'],e,0,.08); cut([disc(.6,-.08,.42,40)],M['cream'],e,.1,.08); cut([disc(-.6,-.12,.36,40)],M['cream'],e,.1,.08); cut([rect(-.75,-.48,.8,-.2)],M['cream'],e,.05,.08); s.cl.append((e,x,y,z,k,a))
    def act(s,f):
        t=f/FPS; th=opening(t); V=sheetv(t); setv(s.sh,V); pr=V.reshape(NY+1,KX+1,3)[:,KX//2,1:].astype(float); ds=(PL-.22)/NY
        def at(d):                                                                 # where the sheet is, and which way it runs, d from the hinge
            i=min(max((d-.22)/ds,1),NY-2); j=int(i); w=i-j; q=pr[j]*(1-w)+pr[j+1]*w; g=pr[min(j+4,NY)]-pr[max(j-4,0)]; return q,(math.atan2(g[1],-g[0])%(2*math.pi))
        hid=lambda o,h: (setattr(o,'hide_render',h),[hid(c,h) for c in o.children])
        for e,d,a in s.L:
            k=max(1e-3,E(t,1.25,2.25)); (y,z),a=at(d); a=.55*a+.45*max(a,min(th,math.pi)); e.location=(0,y-.03*math.sin(a),z-.02*math.cos(a)); e.rotation_euler=(math.pi-a/2-.10*math.sin((t-3.5)*9)*math.exp(-(t-3.5)*3.2)*(t>3.5),0,0); e.scale=(1,k,1); hid(e,t<1.25)
        for e,a,kd in s.grow:
            q=back(t,a,.6 if kd!='all' else .45,1.5); e.scale=(1,q,1) if kd=='y' else ((.66,.66*q,1) if kd=='rig' else (q,q,1)); hid(e,t<=a)
        q=.62*back(t,1.55,.9,1.)+.38*E(t,4.0,6.4); s.sun.scale=(max(q,1e-3),)*2+(1,)
        w=2.95+3.1*E(t,3.6,4.9); [setv(o,v(w)) for o,v in s.deck]; dk=s.dk
        for e,i in s.tr:
            x=((i*2.02+(t-3)*1.02)%12.1)-6.05; k=min(1,max(0,(w-.35-abs(x))/.35))*(E(t,3.0+.08*i,3.4+.08*i)); e.location=(x,dk(x)+.08+.012*abs(math.sin(t*11+i)),.42); e.rotation_euler=(0,0,math.atan(-2*.30*x/5.8**2)); e.scale=(max(k,1e-3),)*2+(1,)
        p=.5-.5*math.cos((t-3.4)*2*math.pi/3.1) if t>3.4 else 0; s.dr.location=(0,.95*p,0); s.au.location=(0,-((t*.55)%.16),0)
        for e,x,y,z,k,a in s.cl: g=back(t,a,.6,1.6); wd=E(t,9.4,11.4); e.location=(x*(1+.09*wd)+.12*math.sin(t*.7+x),y,z-1.05*wd+.05*math.sin(t*1.1+x)); e.scale=(k*g,)*3; hid(e,t<a)
        for o,x,z,i in s.lt:
            a=9.95+.07*i+(.12 if i>4 else 0); u=back(t,a,.75,1.35); hid(o,t<=a); k=min(1,.25+.75*E(t,a,a+.4)); c0=(1-k)*1.1; o.location=(x*(.72+.28*min(u,1))+c0,5.2,1.2+(z-1.2)*u); o.scale=(k,)*3; o.rotation_euler=(math.pi/2,0,0)      # they jump up from behind the skyline
        for e,x,y,z,v,r,w_,ph in s.cf:
            h=z+13.2-v*(t-10.4)*1.0; h=((h-.2)%13.2)+.2 if h<.2 and t>12 else h; ok=t>10.4 and .1<h<14; hid(e,not ok); e.location=(x+.35*math.sin(t*1.7+ph),y,h); e.rotation_euler=tuple(r+w_*t)
        q=E(t,10.6,11.5); u=back(t,10.9,.8,1.2); s.plate.location=(0,-PL-2.1-7*(1-q),.01); s.plate.rotation_euler=(math.radians(78)*min(u,1.05),0,0); hid(s.plate,t<10.55)
        loc,at=CAM(t),AT(t); s.cam.location=loc; s.cam.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.cam.data.lens=float(LENS(t)); s.cam.data.dof.focus_distance=(Vector(FOC(t))-Vector(loc)).length; s.cam.data.dof.aperture_fstop=8 if t<9.5 else 11
if __name__=='__main__':
    out,sc,spp,q=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; th=int(sys.argv[5]) if len(sys.argv)>5 else 1; FR=list(range(*map(int,q.split(':')))) if ':' in q else [int(v) for v in q.split(',')]; os.makedirs(out,exist_ok=True); F=Film(spp,sc,th)
    for f in FR:
        p=f'{out}/{f:04d}.png'
        if os.path.exists(p): continue
        a=time.time(); F.act(f); b=time.time(); tmp=f'{out}/.t{os.getpid()}.png'; render(tmp); os.replace(tmp,p); print('FRAME',f,round(time.time()-a,1),'setup',round(b-a,2),flush=True)
