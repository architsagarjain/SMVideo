"""New-joiner boards (j1, j2) and the Vision 2027 slide (vi). Static camera; frames are LOCAL to the board.
boards_b.py NAME OUTDIR scale spp a:b:step|a,b [threads]  -> OUTDIR/NAME_%03d.png + OUTDIR/q/NAME_%03d.json"""
import sys,os,json,time; sys.path.insert(0,'tools')
from kit import *
from timing import sm,eo,back; from mathutils import noise as N
from bpy_extras.object_utils import world_to_camera_view as wcv
name,out,sc,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); q=sys.argv[5]; th=int(sys.argv[6]) if len(sys.argv)>6 else 1; FR=list(range(*map(int,q.split(':')))) if ':' in q else [int(v) for v in q.split(',')]
T='.work/tex/'; reset(); random.seed(4); EXP=-.35; ups=[]; QD=[]; D=26.; U=D/1080; PX=lambda x:(x-540)*U; PZ=lambda y:(675-y)*U        # px on the board plane y=0 <-> scene units (36 mm lens, 26 units away)
fr=lambda s,sd=3,o=5: N.fractal(Vector((*s,sd)),1.,2.,o); fogset=lambda **k: FOG.update(k)
def empty(p=None): o=bpy.data.objects.new('e',None); return link(o,p)
def cutface(m,x0,x1,zt,zb,amp=.35,dy=0,dens=7,lip=0):
    w,h=x1-x0,zt-zb
    def f(u,v): x=(x0+x1)/2+u; z=(zt+zb)/2+v; return (x,fr((x*.35,z*.35))*amp+dy+(max(0,z-zt+.4)*.6*lip),z)
    return grid(w,h,min(int(w*dens),460),min(int(h*dens),380),f,m)
def ground(m,x0,x1,y1,z,amp=.25): return grid(x1-x0,y1,240,160,lambda u,v:((x0+x1)/2+u,y1/2+v,z+fr((u*.22,v*.22),9)*amp*min(1,(y1/2+v)/3)),m)
FC={}
def label(s,size,m,x,y,z,al='LEFT',fit=None,wt=900,ext=.02,p=None):
    """Lettering with cap height `size` px at the board plane; shrunk to `fit` px if too wide."""
    o=text('H',1.,m,(x,y,z),ext,0,p=p,al=al); o.data.font=bpy.data.fonts.load(A(f'assets/Montserrat-{wt}.ttf'),check_existing=True); bpy.context.view_layer.update(); o.data.size=size*U/o.dimensions.y; o.data.body=s
    if fit: bpy.context.view_layer.update(); w=o.dimensions.x; o.data.size*=min(1,fit*U/w)
    return o
if name in('j1','j2'):
    P={'j1':[('push',['PUSHPENDRA','CHAUDHARY'],['Deputy Project Manager']),('abhi',['ABHISHEK','KUMAR SAH'],['Safety Supervisor']),('nish',['NISHANT','CHAUDHARY'],['Engineer']),('gagan',['GAGAN'],['Assistant','Billing Engineer'])],
       'j2':[('seema',['SEEMA'],['HR Executive']),('harp',['HARPREET KAUR'],['Assistant Executive']),('ankush',['ANKUSH DHIMAN'],['Store Incharge']),('vinod',['VINOD PASWAN'],['Store Incharge'])]}[name]
    PH=322 if name=='j1' else 372; CH=508
    fogset(d=110,col=(244,226,200),p=1.4,e=1.); m=soil(26,1.1,rep=True); b_=m.node_tree.nodes['Principled BSDF'].inputs; m.node_tree.links.new(b_['Base Color'].links[0].from_socket,b_['Emission Color']); b_['Emission Strength'].default_value=.12; cutface(m,-24,24,20,-20,.9,dy=4.6,dens=8).location.z=0 if name=='j1' else 0; red=flat((192,14,12),.5); c=concrete((242,238,230),.7); C=[]
    for i,(n,nm,ro) in enumerate(P):
        x0=48+(i%2)*502; x1=x0+482; y0=262+(i//2)*(CH+16); y1=y0+CH; e=empty(); X0,X1,Z1,Z0=PX(x0),PX(x1),PZ(y0),PZ(y1)
        box(X0-.12,X1+.12,.35,7.,Z0-.12,Z1+.12,c,.14,e); box(X0,X1,-.05,.5,Z0,Z1,red,.06,e)                       # concrete block behind, red tray in front
        w,h=476*U*.985,PH*U*.985; o=pic(f'{T}j_{n}.jpg',w,h,(PX(x0+241),-.09,PZ(y0+5+PH/2)),em=.3,alpha=False,p=e); QD.append((f'j_{n}',o,w,h))
        L=[(s,700) for s in nm]+[(s,600) for s in ro]; top=y0+PH+6; room=y1-top
        t_=empty(e); t_.location=(PX(x0+241),-.09,PZ((top+y1)/2)); t_.rotation_euler=(math.pi/2,0,0); QD.append((f'L_{name}_{i}',t_,482*U,(y1-top)*U))
        C.append((e,i))
    sky([(0,(190,174,156)),(.5,(228,214,198)),(1,(255,246,234))],1.); area((-9,-22,13),(0,0,0),9000,8,(255,240,224)); area((13,-14,-8),(2,0,0),900,6,(255,226,196)); area((0,-24,-12),(0,0,-6),2600,9,(255,240,228))
    def u(t):
        for e,i in C: e.location.y=9.5*(1-back(t,4+i*4,24+i*4,.8))
    ups.append(u); camera((0,-D,0),(0,0,0),36); AN=37
else:
    EXP=-.3; G=PZ(566); fogset(d=190,col=(255,214,170),p=1.6,e=1.5); m=soil(26,.8,rep=True); f_=cutface(m,-22,22,0,-24,.4,dy=.5,dens=9,lip=1); f_.location.z=G; fogset(d=90); ground(soil(3,.8),-90,90,150,G); fogset(d=190); con=concrete((242,238,230),.8); ink=flat((24,21,26),.45); red=flat((212,24,20),.4); wt=flat((252,250,246),.5,.12); AN=39
    fogset(d=1500); ink=flat((30,28,34),.7); red=flat((196,8,8),.45); wt=flat((252,250,246),.5,.12)
    # the slab with the copy, held on piles
    S=empty(); X0,X1,Z1,Z0=PX(50),PX(1030),PZ(612),PZ(1262); box(X0,X1,-1.2,3.,Z0,Z1,con,.14,S); kx=1-1.2/D                                    # front face stands 1.2 nearer: shrink offsets so px stay true
    def F(x,y): return PX(x)*kx,-1.2,PZ(y)*kx
    def tag(n,x0,y0,x1,y1,dy): x,y,z=F((x0+x1)/2,(y0+y1)/2); t_=empty(S); t_.location=(x,y+dy,z); t_.rotation_euler=(math.pi/2,0,0); QD.append((n,t_,(x1-x0)*U*kx,(y1-y0)*U*kx))      # flat copy, set in by film.py
    tag('L_vi_0',74,628,1006,984,-.01)
    a=F(74,1238); b_=F(1006,1000); box(a[0],b_[0],-1.36,-1.,a[2],b_[2],flat((178,6,8),.5),.05,S)
    tag('L_vi_1',74,1000,1006,1238,-.17)
    PL=[cyl(.5,-14,PZ(1240),con,(i-3.5)*3.05,.8,36) for i in range(8)]
    # VISION / 2027, standing on the ground behind the edge
    W=590*U; LT=[]
    def row(s,mt,wpx,xc,zb,i0,yy):
        o=text(s,10,mt,(0,yy,0),.38,.04,p=None); o.data.font=bpy.data.fonts.load(A('assets/Montserrat-700.ttf'),check_existing=True); bpy.context.view_layer.update(); k=wpx*U/o.dimensions.x; o.data.size*=k; bpy.context.view_layer.update(); h=o.dimensions.y; o.location=(PX(xc),yy,zb); return o,h
    ks=1+2.2/D; o1,h1=row('2027',red,648*ks,384,G+.05,0,2.2); o2,h2=row('VISION',ink,648*ks,384,G+.05+h1+.42,1,2.2)
    fogset(d=190); H=14.; w=H*341/700; rig=pic(T+'rig.png',w,H,(PX(902)*1.115,3.0,G+H/2-.2),em=.5)
    BD=[]; R=random.Random(11); gl=flat((120,146,170),.2)
    for i in range(26):
        x=R.uniform(-46,46); y=R.uniform(34,86); h=R.uniform(7,17); w_=R.uniform(3.,5.6); mm=flat(R.choice([(236,230,222),(214,208,202),(206,120,96)]),.6); e=empty(); box(x-w_/2,x+w_/2,y,y+w_,0,h,gl,p=e); n=int(h/1.1)
        for k in range(n+1): box(x-w_/2-.08,x+w_/2+.08,y-.08,y+w_+.08,k*h/n-.16,k*h/n+.16,mm,p=e)
        for k in(-.5,-.17,.17,.5): box(x+k*w_-.12,x+k*w_+.12,y-.1,y+w_+.1,0,h,mm,p=e)
        e.location.z=G-.4; BD.append(e)
    sky([(0,(120,70,50)),(.49,(255,214,170)),(.505,(255,232,196)),(.54,(255,206,160)),(.62,(206,206,220)),(.78,(120,166,214)),(1,(66,118,184))],1.7); sun((.45,.72,-.5),5.4,(255,218,176),1.); area((-14,-24,6),(0,0,-6),9500,11,(255,240,222)); area((15,-16,-12),(3,0,-7),1200,7,(255,226,196))
    def u(t):
        S.location.y=9.5*(1-back(t,3,29,.7)); o1.location.z=G+.05-9.5*(1-back(t,9,30,.7)); o2.location.z=G+.05+h1+.42+16.*(1-eo(t,17,37))
        for i,o in enumerate(PL): o.location.z=-8*(1-eo(t,0+abs(i-3.5)*1.5,26+abs(i-3.5)*1.5))
        for i,e in enumerate(BD): e.location.z=G-.4-19*(1-eo(t,-6+(i%7)*2,26+(i%7)*2))
    ups.append(u); camera((0,-D,0),(0,0,0),36)
def quads(f):
    if not QD: return
    S_=bpy.context.scene; S_.render.resolution_x=1080; S_.render.resolution_y=1350; bpy.context.view_layer.update(); r=[]
    for n_,o,w_,h_ in QD: v=[wcv(S_,S_.camera,o.matrix_world@Vector((a*w_/2,b*h_/2,0))) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))]; r.append([n_,[[q.x*1080,(1-q.y)*1350] for q in v],o.matrix_world.translation.y])
    os.makedirs(f'{out}/q',exist_ok=True); json.dump(r,open(f'{out}/q/{name}_{f:03d}.json','w'))
PASS=os.environ.get('PASS')
if PASS: soil_pass()
os.makedirs(out,exist_ok=True)
for f in FR:
    p=f'{out}/{name}_{f:03d}.png'
    for u in ups: u(f)
    quads(f)
    if os.path.exists(p): continue
    if name[0]=='j' and 0<f<=4 and os.path.exists(f'{out}/{name}_000.png'): import shutil; shutil.copy(f'{out}/{name}_000.png',p); print('FRAME',name,f,0); continue        # nothing has moved yet
    if PASS: tmp=f'{out}/.t{os.getpid()}.png'; render_pass(tmp,sc,spp,th); os.replace(tmp,p); print('FRAME',name,f,flush=True); continue
    t0=time.time(); tmp=f'{out}/.t{os.getpid()}.png'; render(tmp,sc,spp,th,exp=EXP); os.replace(tmp,p); print('FRAME',name,f,round(time.time()-t0,1),flush=True)
