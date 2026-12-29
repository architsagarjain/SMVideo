"""Project boards (completed / ongoing / new) and the fleet, static camera: boards_a.py p1|p2|p3|fl OUTDIR scale spp a:b:step|a,b [threads]
Frames are local to the board; everything has settled by A-1 and the last frame is held. `tex` instead of a name prepares the fleet photos."""
import sys,os,json,time; sys.path.insert(0,'tools')
T='.work/tex/'; A_={'p1':38,'p2':41,'p3':45,'fl':40}
if sys.argv[1]=='tex':                                                                  # client photos: run with python -I
    import cv2; sys.path.insert(0,os.path.abspath('tools')); import photos
    for n,f,(x0,y0,x1,y1),k,ow in(('f_zoomlion','ZOOMLION ZR185H ROTARY DRILLING RIG.jpeg',(.0,.0,1,1),.75,960),('f_shakti','SHAKTI 190 CRAWLER DRILL UNIT .jpeg',(.0,.0,1,1),4/3,1280)):
        a=cv2.imread('.work/dl2/z/Fleet/'+f); H,W=a.shape[:2]; a=a[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]; cv2.imwrite(T+n+'.jpg',(photos.clean(cv2.resize(a,(ow,int(ow/k)),interpolation=cv2.INTER_AREA))*255+.5).astype('uint8'),[1,94]); print(n,a.shape)
    raise SystemExit
from kit import *
import kit; from timing import back,eo,sm; from mathutils import noise as N
from bpy_extras.object_utils import world_to_camera_view as wcv
name,out,sc,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); q=sys.argv[5]; th=int(sys.argv[6]) if len(sys.argv)>6 else 1; FR=list(range(*map(int,q.split(':')))) if ':' in q else [int(v) for v in q.split(',')]
reset(); random.seed(4); Z0=-46.; ups=[]; QD=[]; F7=A('assets/Montserrat-700.ttf')
fr=lambda s,sd=3,o=5: N.fractal(Vector((*s,sd)),1.,2.,o)
def empty(l=(0,0,0),p=None): o=bpy.data.objects.new('e',None); o.location=l; return link(o,p)
FOG.update(d=150,col=(214,140,100),p=1.5,e=1.)
m=soil(62,.8); nx,nz=230,280; grid(34,40,nx,nz,lambda u,v:(u,fr((u*.35,(Z0+v)*.35))*.55+.75,Z0+v),m)
W0=empty((0,0,Z0)); c=concrete((240,237,230),.7); ink=flat((20,18,22),.85); wt=flat((255,255,252),.5); red=flat((190,12,10),.5)
def fit(s,sz,mt,x,z,w,y=-2.2,p=None,al='LEFT',bold=True,ext=.06):
    """3D lettering, baseline at z, made smaller only if it would be wider than w."""
    o=text(s,sz,mt,(x,y,z),ext,.012,p=p,al=al)
    if not bold: o.data.font=bpy.data.fonts.load(F7,check_existing=True)
    bpy.context.view_layer.update(); k=min(1,w/max(o.dimensions.x,.01)); o.data.size=sz*k; return sz*k
def tower(p,x,w,h,cc,g,fl=.42,d=None):
    d=d or w; box(x-w/2,x+w/2,-d/2,d/2,0,h,g,p=p); n=max(int(h/fl),2)
    for i in range(n+1): box(x-w/2-.05,x+w/2+.05,-d/2-.05,d/2+.05,i*h/n-.05,i*h/n+.05,cc,p=p)
    for k in(-.5,-.17,.17,.5): box(x+k*w-.04,x+k*w+.04,-d/2-.07,d/2+.07,0,h,cc,p=p)
gl=flat((116,146,176),.15); mw=flat((246,243,238),.5)
def model(kind,g,st):
    if kind=='tw': tower(g,-1.0,.85,2.1,mw,gl); tower(g,.05,.9,3.0,mw,st); tower(g,1.1,.85,2.5,mw,gl)
    elif kind=='tw2': tower(g,-.7,1.5,1.5,mw,gl,d=1.); tower(g,.75,.95,2.9,mw,st)
    elif kind=='one': tower(g,0,1.5,3.0,mw,st,d=1.); tower(g,1.25,.7,1.6,mw,gl)
    elif kind=='road':
        box(-1.9,1.9,-.7,.7,1.3,1.6,mw,.03,g); box(-1.9,1.9,-.55,.55,1.6,1.64,flat((44,44,50),.6),p=g)
        for x in(-1.3,0,1.3): box(x-.17,x+.17,-.4,.4,0,1.3,mw,.02,g); box(x-.38,x+.38,-.6,.6,1.08,1.3,mw,.03,g)
        for x,cc in((-.9,st),(.7,red)): box(x-.34,x+.34,-.45,-.1,1.68,1.98,cc,.04,g); box(x-.18,x+.16,-.42,-.13,1.98,2.18,gl,.03,g)
    elif kind=='chim':
        for x,h in((-.5,3.1),(.35,3.1)):
            for z in range(6): cyl(.27-z*.012,z*h/6,(z+1)*h/6,st if z%2 else mw,x,0,24,g,.27-(z+1)*.012)
        cyl(.62,0,1.1,mw,1.35,0,28,g,.42); cyl(.42,1.1,1.35,mw,1.35,0,28,g,.5)
    elif kind=='mill':
        s2=steel((190,184,176),.35); cyl(.62,0,1.4,s2,-.9,0,28,g,.78); cyl(.78,1.4,2.2,s2,-.9,0,28,g,.36); cyl(.24,2.2,2.7,st,-.9,0,20,g); box(-.15,1.6,-.5,.5,0,.95,mw,.03,g)
        for x in(.3,1.1):
            for z in range(4): cyl(.16,.9+z*.45,1.35+z*.45,st if z%2 else mw,x,0,18,g)
    elif kind=='leaf':
        for x,h in((-.8,2.0),(.8,2.7)): cyl(.07,0,h,mw,x,0,12,g); [box(-.07,.07,-.05,.05,0,1.05,mw,.02,g).__setattr__('matrix_local',Matrix.Translation((x,-.12,h))@Matrix.Rotation(k*2.094+x,4,'Y')) for k in range(3)]
        box(-1.7,1.7,-.5,.5,0,.22,st,.04,g)
    elif kind=='pharma':
        box(-1.5,.3,-.6,.6,0,1.3,mw,.04,g); box(-1.52,.32,-.62,.62,.5,.8,gl,p=g); cyl(.42,0,2.1,mw,1.0,0,28,g); cyl(.43,1.0,1.4,st,1.0,0,28,g); cyl(.42,2.1,2.35,mw,1.0,0,28,g,.12); box(-.75,-.45,-.66,-.5,1.5,2.3,st,.02,g); box(-1.0,-.2,-.66,-.5,1.75,2.05,st,.02,g)
P={'p1':('COMPLETED',(20,140,70),(2,82,36),[('NHAI','NH-49, Khandhal, Odisha','road'),('L&T','RSP Coke Oven, Rourkela','mill'),('SIMPLEX','NTPC chimney, Nabinagar','chim'),('HERO HOMES','Dwarka Expressway, Gurugram','tw')]),
   'p2':('ONGOING',(238,122,0),(132,48,0),[('BPTP AMSTORIA','Sector 102, Gurugram','tw'),('BPTP DOWNTOWN 66','Group housing, Gurugram',None),('L&T ENERGY','CarbonLite Solutions','leaf'),('INDIABULLS','Pharmacare Limited','pharma'),('L&T','M&M','mill')]),
   'p3':('NEW PROJECTS',(18,86,200),(6,48,140),[('EMBASSY','Sector 109, Gurugram','one'),('L&T','SAIL ISP, Burnpur','mill'),('PURI CONSTRUCTION','Aerosphere, Sector 111',None),('AMBIENCE','Commercial Tower 3, Gurugram','tw2'),('BPTP SKYNEST','Diaphragm wall','tw'),('SHAPOORJI PALLONJI','SPRE, Sector 46, Gurugram',None)])}
XL,XR=-10.6,10.6; TOP,BOT=13.3,-13.7; MV=[]                                              # MV: (object, first frame, length, how far inside the earth)
def head(t,n,st):
    e=empty((0,0,TOP),W0); box(XL,XR,-2.5,1.6,-3.9,0,st,.14,e); x=XL+.75
    if n: k=fit(str(n),4.3,wt,x,-1.95-1.5,4,y=-2.56,p=e,ext=.05); x+=3.5 if n!=4 else 3.85
    o=text(t,3.05,wt,(x,-2.56,0),.05,.012,p=e,al='LEFT'); bpy.context.view_layer.update(); k=min(1,(XR-x-.8)/o.dimensions.x); o.data.size=3.05*k; o.location.z=-1.95-.35*3.05*k; MV.append((e,1,17,7))
if name!='fl':
    t,cs,cd,R=P[name]; st=flat(cs,.45); dk=flat(cd,.8); head(t,len(R),st); n=len(R); y0=TOP-3.9-.62; pitch=(y0-BOT+.5)/n; h=pitch-.5
    for i,(a,b,k) in enumerate(R):
        e=empty((0,0,y0-i*pitch),W0); box(XL,XR,-2.05,1.6,-h,0,c,.12,e); box(XL-.02,XL+.75,-2.22,1.5,-h-.02,.02,st,.06,e); x=XL+1.45; w=XR-x-.6; s1=min(2.75,h*.60); s2=min(1.5,max(h*.36,1.34)); mw_=4.6 if k else 0
        gap=(h-.7*s1-.74*s2)/2.75; z1=-gap*.98-.7*s1+.17; z2=-h+gap*1.12+.2; fit(a,s1,ink,x,z1,w-mw_,p=e); fit(b,s2,dk,x,z2,w-(4.9 if k else 0),p=e,bold=False,ext=.015)
        if k: g=empty((XR-2.75,-2.9,z2+.95*s2+.12),e); f=min(1.,(h*.62+.25)/3.05)*(.86 if i==0 and n>4 else 1); box(-2.3,2.3,-.75,1.2,-.16,0,st,.04,g); g.scale=(f*1.0,)*3 if f>.62 else (f*1.12,f,f); model(k,g,st)
        MV.append((e,7+i*3.5,19,7))
else:
    head('OUR FLEET',0,flat((200,16,12),.45)); z=TOP-3.9-.62
    for i,(tx,ar,ph,l) in enumerate((('f_zoomlion',.75,11.7,('ZOOMLION','ZR185H','Rotary','drilling rig')),('f_shakti',4/3,8.7,('SHAKTI','190','Crawler','drill unit')))):
        H=ph+1.; e=empty((0,0,z),W0); box(XL,XR,-2.05,1.6,-H,0,c,.12,e); pw=ph*ar; xp=XL+.5 if i==0 else XR-.5-pw; box(xp-.2,xp+pw+.2,-2.2,-1.9,-.3-ph-.4,-.3,red,.05,e); pc=pic(T+tx+'.jpg',pw,ph,(xp+pw/2,-2.24,-.5-ph/2),em=.12,alpha=False,p=e); QD.append((tx,pc,pw,ph))
        x=xp+pw+.95 if i==0 else XL+.75; w=(XR-.55-x) if i==0 else xp-.75-x; S1=(2.6,2.5)[i]; o=[]
        for t_,sz,mt,b7 in((l[0],S1,ink,1),(l[1],S1*(1.12,1.3)[i],flat((186,10,8),.8),1),(l[2],1.62,ink,0),(l[3],1.62,ink,0)): o.append((t_,fit(t_,sz,mt,x,-99,w,p=e,bold=bool(b7),ext=.06 if b7 else .015),mt,b7,bpy.context.scene.collection.objects[-1]))
        k7=min(o[2][1],o[3][1]); hs=[.7*o[0][1],.7*o[1][1],.72*k7,.72*k7]; gp=[(.95,.8)[i],(1.35,1.05)[i],.62]; zz=-H/2+(sum(hs)+sum(gp))/2+.15
        for n_,(q_,hh) in enumerate(zip(o,hs)): zz-=hh; q_[4].location.z=zz; q_[4].data.size=q_[1] if n_<2 else k7; zz-=gp[n_] if n_<3 else 0
        MV.append((e,8+i*8,22,7)); z-=H+.5
sky([(0,(110,70,54)),(.5,(220,180,150)),(1,(255,240,220))],1.1); area((-10,-21,Z0+13),(0,0,Z0+2),7600,9,(255,243,230)); area((8,-22,Z0-9),(0,0,Z0-6),4200,10,(255,236,220)); area((15,-9,Z0-4),(4,0,Z0-1),900,5,(255,110,70))
cam=camera((0,-22.2,Z0+.4),(0,-2,Z0-.2),30)
def quads(f):
    S_=bpy.context.scene; S_.render.resolution_x=1080; S_.render.resolution_y=1350; bpy.context.view_layer.update(); r=[]
    for n_,o,w_,h_ in QD:
        v=[wcv(S_,S_.camera,o.matrix_world@Vector((a*w_/2,b*h_/2,0))) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))]
        if o.matrix_world.translation.y<4: r.append([n_,[[p.x*1080,(1-p.y)*1350] for p in v],o.matrix_world.translation.y+2.24])
    if QD: os.makedirs(f'{out}/q',exist_ok=True); json.dump(r,open(f'{out}/q/{name}_{f:03d}.json','w'))
os.makedirs(out,exist_ok=True); assert max(a+l for _,a,l,_ in MV)<A_[name]+1,(name,max(a+l for _,a,l,_ in MV))
for f in FR:
    p=f'{out}/{name}_{f:03d}.png'
    if os.path.exists(p): continue
    t0=time.time()
    for o,a,l,d in MV: o.location.y=d*(1-back(f,a,a+l,1.1))
    quads(f); tmp=f'{out}/.t{os.getpid()}.png'; render(tmp,sc,spp,th,exp=-.35); os.replace(tmp,p); print('FRAME',name,f,round(time.time()-t0,1),flush=True)
