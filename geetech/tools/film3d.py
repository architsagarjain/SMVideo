"""Animated scenes: film3d.py SCENE OUTDIR scale spp a:b:step|a,b [threads]. Frames are film frames; existing files are skipped."""
import sys,os; sys.path.insert(0,'tools')
from kit import *
import kit,timing as K; from timing import sm,eo,back,key; from mathutils import noise as N
name,out,sc,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); th=int(sys.argv[6]) if len(sys.argv)>6 else 1; q=sys.argv[5]; FR=list(range(*map(int,q.split(':')))) if ':' in q else [int(v) for v in q.split(',')]
F0=dict(open=0,bore=160,piles=320,proj=533,wall=853,road=1334,core=1494,end=1707)[name];     # frame numbers of the finished 3D frames (the 70.7 s cut); tools/timing.py places them in the film
T='.work/tex/'; reset(); random.seed(4); EXP=-.35; ups=[]; QD=[]
fr=lambda s,sd=3,o=5: N.fractal(Vector((*s,sd)),1.,2.,o)
def empty(l=(0,0,0),p=None): o=bpy.data.objects.new('e',None); o.location=l; return link(o,p)
def fogset(**k): FOG.update(k)
DAY=[(0,(120,70,50)),(.49,(255,214,170)),(.505,(255,232,196)),(.54,(255,206,160)),(.62,(206,206,220)),(.78,(120,166,214)),(1,(66,118,184))]
sky_=lambda e=1.6: sky(DAY,e); warm=(255,214,170)
def grass(z=0): 
    m,G,b=base(.9,.15); P=pos(G); n=noise(G,P,3,8); G.links.new(mul(G,ramp(G,noise(G,P,.10,6),[(.35,(92,112,54)),(.52,(132,140,70)),(.66,(186,142,92))]),ramp(G,n,[(.3,(150,150,150)),(.6,(255,255,255))])),b.inputs['Base Color']); bump(G,b,n,.8,.2); return fog(m)
def cutface(m,x0,x1,zb,amp=.35,hole=None,dy=0,dens=7):
    """Sliced earth at y=0. With a hole (x,r) returns set_depth(z) that digs it."""
    nx=min(int((x1-x0)*dens),460); nz=min(int(-zb*dens),380); base_=[]; dug=[]
    def f(u,v):
        x=(x0+x1)/2+u; z=zb/2+v; y=fr((x*.35,z*.35))*amp+(max(0,z+.4)*.6 if z>-.4 else 0); base_.append(y); h=y
        if hole and abs(x-hole[0])<hole[1]: h=max(y,0)+math.sqrt(hole[1]**2-(x-hole[0])**2)*1.25
        dug.append(h); return (x,y+dy,min(z,0))
    o=grid(x1-x0,-zb,nx,nz,f,m)
    if hole:
        import numpy as np; me=o.data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); A_,D_=np.array(base_),np.array(dug); jag=np.array([fr((x*2.,0),7)*.35 for x in co[:,0]])
        def dig(z):
            k=np.clip((co[:,2]-(z+jag))/.35,0,1); co[:,1]=A_*(1-k)+D_*k+dy; me.vertices.foreach_set('co',co.ravel()); me.update()
        return dig
    return o
def ground(m,x0,x1,y1,amp=.25,y0=0): return grid(x1-x0,y1,240,160,lambda u,v:((x0+x1)/2+u,y0+y1/2+v,fr((u*.22,v*.22),9)*amp*min(1,(y1/2+v)/3)),m)
def auger(r=.75,L=4.6,up=24):
    """Tip at the origin, axis up; returns the spinning parent."""
    e=empty(); s=steel((172,166,156),.3); kb=steel((156,128,92),.4); cyl(.36*r/.85,L-.3,up,kb,p=e)
    for z in range(1,int(up/3)): cyl(.43*r/.85,L+z*3-.2,L+z*3+.15,s,p=e)
    for k in range(3): a=2.09*k; box(-.05,.05,.30*r/.85,.45*r/.85,L,up,kb,p=e).rotation_euler=(0,0,a)
    cyl(.5*r/.85,L,L+.8,s,p=e); cyl(.2*r/.85,.3,L+.1,s,p=e); helix(.15,r,.5,L-.5,3.3,s,64,.10,p=e); cyl(.02,-.1,.4,s,n=24,r2=.17,p=e)
    for i in range(6): a=2.2*i; cyl(.03,.12,.62,flat((196,166,96),.3,0,.6),math.cos(a)*r*.8,math.sin(a)*r*.8,10,e,.11)
    return e
def debris(n,m,cen,seed=3):
    """Soil thrown out by the cutters: returns update(t, z of the tip)."""
    R=random.Random(seed); P=[]; me=None
    for i in range(n):
        if me is None: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); me=o.data
        else: o=link(bpy.data.objects.new('d',me))
        P.append((o,R.uniform(0,6.28),R.uniform(1.4,4.6),R.uniform(1.,5.5),R.uniform(.04,.2),R.uniform(0,40),R.uniform(24,44),(R.uniform(.6,1),R.uniform(.5,1))))
    def up(t,z,k=1.):
        for o,a,vr,vz,s,ph,life,(sx,sz) in P:
            u=((t+ph)%life)/30; g=u*30/life; r=.5+vr*u; o.location=(cen+r*math.cos(a),-abs(r*math.sin(a))*.8-.5,z+.4+vz*u-5.2*u*u); q=s*k*min(1,g*6)*min(1,(1-g)*5); o.scale=(q*sx,q,q*sz); o.rotation_euler=(u*5+a,u*4,a)
    return up
def cam(Kf,lens=30,fst=0,foc=None):
    o=camera((0,-30,0),(0,0,0),lens); o.data.dof.use_dof=bool(fst); o.data.dof.aperture_fstop=fst or 5
    def up(t):
        v=key(t,Kf); L=Vector(v[:3]); Q=Vector(v[3:6]); d=.02; L+=Vector((fr((t*.02,1),2,3)*.05,0,fr((t*.02,7),4,3)*.05))*(-L.y/30); o.location=L; o.rotation_euler=(Q-L).to_track_quat('-Z','Y').to_euler(); o.data.lens=v[6] if len(v)>6 else lens
        if fst: o.data.dof.focus_distance=(Vector(foc(t))-L).length
    ups.append(up); return o
def img(n): im=bpy.data.images.load(A(T+n)); return im.size[0]/im.size[1]
def tower(p,x,w,h,c,g,fl=.42,y=0,d=None):
    d=d or w; box(x-w/2,x+w/2,y-d/2,y+d/2,0,h,g,p=p); n=int(h/fl)
    for i in range(n+1): box(x-w/2-.05,x+w/2+.05,y-d/2-.05,y+d/2+.05,i*h/n-.05,i*h/n+.05,c,p=p)
    for k in(-.5,-.17,.17,.5): box(x+k*w-.04,x+k*w+.04,y-d/2-.07,y+d/2+.07,0,h,c,p=p)
if name=='open':
    fogset(d=330,col=warm,p=1.6,e=1.4); m=soil(30,.8); dig=cutface(m,-24,24,-34,hole=(-3.4,1.05)); fogset(d=60); ground(soil(3,.8),-80,80,120); fogset(d=330)
    H=19.; w=H*img('rig.png'); rig=pic(T+'rig.png',w,H,(-3.4+w/2-.85,1.1,H/2-.3),em=.5); a=auger(.95,5.2,6.); kl=cyl(.40,0,1,steel((156,128,92),.4)); deb=debris(90,m,-3.4); red=flat((206,16,14),.35); D=[]
    for i,(ch,x) in enumerate(zip('2026',(-11.6,-3.4,4.7,12.9))): D.append((text(ch,18.6,red,(x,9,.1),1.6,.12),i))
    sky_(); sun((.45,.75,-.5),5.5,warm,1.); area((-12,-20,-8),(-3,0,-11),5200,7,(255,226,196)); spot((3,-9,-20),(-3.4,0,-14),5000,50,(255,72,48))
    def u(t):
        for o,i in D: o.location.z=.1-15.5*(1-back(t,4+i*5,32+i*5,.9))
        z=.4-17.5*sm(t,34,175)-.0; a.location=(-3.4,-.05,z); a.rotation_euler=(0,0,-t*.16*sm(t,20,60)); dig(z+.1 if t>34 else 5); kl.location=(-3.4,-.05,z+5.); kl.scale=(1,1,max(1.6-(z+5.),.01)); deb(t,z,sm(t,36,50)); rig.location.x=-3.4+w/2-.85+.02*math.sin(t*1.9)*sm(t,36,50)
    ups.append(u); cam([(0,(6.5,-25,5.2,.6,0,9.2,30)),(55,(4.4,-33,4.6,1.0,0,7.4,32)),(118,(3.4,-35.5,3.0,.9,0,6.0,32)),(162,(1.6,-32,-5.5,-.9,0,-5.8,32))])
elif name=='bore':
    fogset(d=70,col=(120,52,32),p=1.5,e=1.); m=soil(34,1.); dig=cutface(m,-20,20,-48,.7,(0,2.1),dens=8); a=auger(1.85,8.4,60); deb=debris(230,soil(34,1.2),0); sky([(0,(60,34,26)),(.5,(120,84,66)),(1,(255,226,190))],1.); Z=lambda t:-15-19*(t/165)
    L=[(area((-9,-11,0),(0,0,-7),9000,5,(255,230,200)),12),(area((9,-9,0),(0,0,4),2600,4,(255,80,50)),-1),(area((0,-13,0),(0,0,-9),3600,6,(255,244,230)),14)]
    def u(t):
        z=Z(t); a.location=(0,0,z); a.rotation_euler=(0,0,-t*.17); dig(z+.2); deb(t,z)
        for o,h in L: o.location.z=z+h
    ups.append(u); c=camera((3.6,-13.4,0),(0,0,-3),28); c.data.dof.use_dof=True; c.data.dof.aperture_fstop=5.6
    def cu(t): z=Z(t); p=Vector((5.4-3.4*sm(t,0,165),-10.2-4.2*sm(t,0,80),z+6.4+3*(1-sm(t,0,70)))); g=Vector((.1,0,z+4.4-1.2*sm(t,20,110))); c.location=p; c.rotation_euler=(g-p).to_track_quat('-Z','Y').to_euler(); c.data.dof.focus_distance=(Vector((0,-1.9,z+4))-p).length
    ups.append(cu)
elif name=='piles':
    EXP=-.3; fogset(d=330,col=(255,214,172),p=1.5,e=1.5); c=concrete((236,230,222),.8); rs=steel((176,84,46),.5); grp=[cyl(.62,-2,1.15,c,0,0,28)]+[cyl(.05,1.1,2.9+.12*math.sin(k*2.1),rs,.44*math.cos(k*math.pi/4),.44*math.sin(k*math.pi/4),6) for k in range(8)]+[helix(.43,.49,1.1,2.6,3,rs,14,.05)]
    dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];M=[]
    for o in grp:
        me=o.evaluated_get(dg).to_mesh(); b0=len(V); V+=[tuple(o.matrix_basis@v.co) for v in me.vertices]; F+=[[a+b0 for a in f.vertices] for f in me.polygons]; M+=[0 if o is grp[0] else 1]*len(me.polygons)
    me=bpy.data.meshes.new('pile'); me.from_pydata(V,[],F); me.materials.append(c); me.materials.append(rs); me.polygons.foreach_set('material_index',M); me.shade_smooth()
    for o in grp: bpy.data.objects.remove(o)
    PO=[link(bpy.data.objects.new('p',me)) for _ in K.PG]
    for o,(x,y) in zip(PO,K.PG): o.location=(x,y,-3.4)
    grid(420,520,300,340,lambda u,v:(u,v+230,fr((u*.3,v*.3),2)*.34-.1),soil(4,1.)); w_=flat((240,234,228),.6); r_=flat((206,34,28),.5)
    for k,(x,y,h) in enumerate(((-70,205,66),(-47,235,72),(-24,215,64),(34,225,70),(58,205,62))):
        for z in range(7): cyl(3.6-z*.17,z*h/7,(z+1)*h/7,r_ if z%2 else w_,x,y,40,r2=3.6-(z+1)*.17)
    sky_(1.7); sun((.55,.62,-.42),6.5,(255,206,150),1.)
    def u(t):
        for o,q in zip(PO,K.PT): o.location.z=-3.4*(1-back(t,q,q+13,1.7))
    ups.append(u); cam([(0,(5.5,-10.5,2.1,-1.5,14,1.5)),(70,(4.2,-11,5.2,-2.4,24,2.6)),(180,(1.2,-14,13.5,-2.6,40,2.4))],25)
elif name=='proj':
    fogset(d=150,col=(214,140,100),p=1.5,e=1.); m=soil(74,.8); GAP=9.5; cutface(m,-20,20,-80,.55,dy=.6); c=concrete((238,234,226),.7); ink=flat((22,20,24),.85); red=flat((186,10,8),.9); gl=flat((116,146,176),.15); wt=flat((246,243,238),.5); SL=[]
    for i,(a_,b_) in enumerate(K.PROJ):
        e=empty((0,6,-8-i*GAP)); box(-6.3,6.3,-2.2,1.6,-4.9,0,c,.12,e); box(-6.3,-5.98,-2.26,-2.1,-4.8,-.1,red,.03,e); z1=2.75 if len(a_)<9 else 1.62
        text(a_,z1,ink,(-5.6,-2.2,-2.45 if len(a_)<9 else -2.0),.06,.012,p=e,al='LEFT'); text(b_,1.85 if len(b_)<14 else 1.62,red,(-5.55,-2.2,-4.32),.06,.012,p=e,al='LEFT'); g=empty((3.6,-.5,0),e)
        if i==0:
            for x,w_,h in((-1.2,1.0,3.1),(.1,1.0,3.9),(1.4,1.0,2.7)): tower(g,x,w_,h,wt,gl)
        elif i==1:
            cyl(2.2,0,.12,flat((70,140,170),.1),p=g); cyl(1.85,.0,.22,flat((116,140,70),.8),p=g); tower(g,-.7,.8,3.0,wt,gl); tower(g,.45,.9,2.3,wt,red); tower(g,1.2,.5,1.6,wt,gl)
        elif i==2: tower(g,-.6,2.4,1.9,wt,gl,d=1.2); tower(g,1.2,.9,3.5,wt,gl); box(-2.0,.7,-.8,.8,1.9,2.1,red,p=g)
        elif i==3:
            st=steel((190,184,176),.35); cyl(.75,0,1.7,st,-.9,0,32,g,.95); cyl(.95,1.7,2.7,st,-.9,0,32,g,.45); cyl(.3,2.7,3.3,red,-.9,0,24,g); box(-.2,2.2,-.6,.6,0,1.15,wt,.03,g)
            for x in(.4,1.15,1.9):
                for z in range(5): cyl(.17,1.1+z*.5,1.6+z*.5,red if z%2 else wt,x,0,20,g)
            o=box(-.9,1.2,-.12,.12,0,.16,red,p=g); o.location=(-.4,0,1.15); o.rotation_euler=(0,-.75,0)
        elif i==4:
            asp=flat((44,44,50),.6); box(-2.4,2.4,-.8,.8,1.45,1.75,wt,.03,g); box(-2.4,2.4,-.66,.66,1.75,1.79,asp,p=g)
            for x in(-1.7,0,1.7): box(x-.18,x+.18,-.45,.45,0,1.45,wt,.02,g); box(x-.4,x+.4,-.7,.7,1.2,1.45,wt,.03,g)
            for x in range(-4,5): box(x*.52-.13,x*.52+.13,-.04,.04,1.79,1.81,flat((250,190,40)),p=g)
            for x,cc in((-1.3,red),(.8,wt)): box(x-.32,x+.32,-.45,-.15,1.85,2.1,cc,.04,g); box(x-.18,x+.16,-.42,-.18,2.1,2.26,gl,.03,g)
        else:
            al=base(.22,.6,.85,(226,228,232))[0]
            for x,y,z in((-1.25,0,.82),(.45,0,.82),(-.4,0,2.24)):
                for r,l in((.82,.62),(.30,.64)): o=cyl(r,-l,l,al if r>.5 else flat((40,40,46)),n=48,p=g); o.location=(x,y,z); o.rotation_euler=(math.pi/2,0,0)
            for k in range(4): box(1.5,2.3,-.5,.5,.05+k*.34,.33+k*.34,al,.04,g)
        SL.append(e)
    sky([(0,(110,70,54)),(.5,(220,180,150)),(1,(255,240,220))],1.1); LG=[area((-9,-20,6),(0,0,-2),8200,8,(255,240,224)),area((13,-14,-6),(2,0,-1),2200,5,(255,96,62))]; Y=lambda t: -8-1.0-GAP*key(t,[(0,(-.8,))]+[(K.PF[i]+14,(i,)) for i in range(6)]+[(K.PF[5]+30,(5,))])[0]
    def u(t):
        for i,e in enumerate(SL): e.location.y=6*(1-back(t,K.PF[i],K.PF[i]+20,1.3))
        z=Y(t); LG[0].location.z=z+8; LG[1].location.z=z-4
    c=camera((0,-20,0),(0,0,0),30)
    def cu(t):
        z=Y(t)-7*sm(t,292,324); p=Vector((2.4*math.cos(t*.019),-17.6,z+1.4)); g=Vector((.05,-1,z+.2)); c.location=p; c.rotation_euler=(g-p).to_track_quat('-Z','Y').to_euler()
    ups+= [u,cu]
elif name=='wall':
    # their grab rig on the surface, then down past five stops of big site photos (client: 'so small they are not visible')
    fogset(d=170,col=warm,p=1.6,e=1.4); m=soil(34,.9,rep=True); cutface(m,-30,30,-196,.7,dy=1.5,dens=4); fogset(d=60); ground(soil(3,.8),-80,80,120); fogset(d=170); c=concrete((232,228,220),.6); red=flat((206,28,24),.4); PN=[]
    STOP=[(-22.5,[('w_cage',0,0,21.6,27.6)]),(-59.5,[('w_nabi',0,8.0,23.4,14.75),('w_grab',0,-8.0,23.4,14.75)]),(-96.5,[('w_three',-6.6,.8,12.2,23.2),('w_green',6.6,-.8,12.2,23.2)]),(-133.5,[('w_road',0,8.0,23.4,14.75),('w_pit',0,-8.0,23.4,14.75)]),(-170.5,[('w_metro',-6.55,8.0,12.2,13.6),('w_night',6.55,8.0,12.2,13.6),('w_meet',0,-7.5,24.9,14.2)])]
    A0=[46+87*k for k in range(5)]                                                         # frame each stop is reached
    for k,(zc,L_) in enumerate(STOP):
        for q,(n_,x,dz,w_,h_) in enumerate(L_): z=zc+dz; e=empty((0,0,0)); box(x-w_/2-.62,x+w_/2+.62,.3,6.5,z-h_/2-.62,z+h_/2+.62,c,.16,e); box(x-w_/2-.26,x+w_/2+.26,-.02,.5,z-h_/2-.26,z+h_/2+.26,red,.05,e); QD.append((n_,pic(f'{T}{n_}.jpg',w_,h_,(x,-.08,z),em=.2,alpha=False,p=e),w_,h_)); PN.append((e,A0[k]-20+q*6))
    H=13.6; pic(T+'grab.png',H*img('grab.png'),H,(1.6,1.3,H/2-.5),em=.35); sky_(); sun((.45,.75,-.5),4.2,warm,1.); KY=area((-14,-22,-6),(0,0,-12),9500,13,(255,238,218)); KR=area((17,-12,-30),(4,0,-16),2200,7,(255,96,60))
    def zcam(t):
        z=3.2-.012*t
        for k,(zc,_) in enumerate(STOP): a=(lambda v:v*v*v*(v*(6*v-15)+10))(min(max((t-A0[k]+27)/30,0),1)); z=z*(1-a)+(zc+.9-.022*(t-A0[k]))*a
        return z
    def u(t):
        for e,q in PN: e.location.y=9.5*(1-back(t,q,q+24,.7))
        z=zcam(t); KY.location.z=z+8; KR.location.z=z-12
    ups.append(u); xc=lambda t:1.9*math.cos(math.pi*(t-A0[0])/87)*sm(t,16,44)-4.0*(1-sm(t,10,40)); zt=lambda t:-1.0*(1-sm(t,14,44))
    cam([(t,(xc(t),-21.6-3.4*(1-sm(t,12,42)),zcam(t)+zt(t)+.5,xc(t)*.12-1.0*(1-sm(t,10,40)),0,zcam(t)+zt(t)+1.2*(1-sm(t,12,42)),28)) for t in range(0,486,2)])
elif name=='road':
    fogset(d=170,col=(255,206,160),p=1.4,e=1.6); grid(260,320,320,380,lambda u,v:(u,v+118,fr((u*.12,v*.12),2)*.8-.55),grass()); m,TT,b=base(.62,.35); f=noise(TT,pos(TT),14,3); TT.links.new(ramp(TT,f,[(.35,(26,26,30)),(.6,(52,52,58))]),b.inputs['Base Color']); bump(TT,b,f,.4,.03); fog(m); w=5.2
    ys=[i*.8-36 for i in range(326)]; cx=lambda y:9*math.sin(max(y,0)*.030)*min(1,max(y,0)/35); wh=flat((235,232,224),.5,.1); ye=flat((250,186,40),.5,.15); ST=[]
    def strip(x0,x1,z,mm,seg=lambda i:True):
        V=[]
        for y in ys: V+=[(cx(y)+x0,y,z),(cx(y)+x1,y,z)]
        ST.append((mesh([(0,0,-9)]*3,[(0,1,2)],mm),V,[i for i in range(len(ys)-1) if seg(i)],mm))
    strip(-w,w,.14,m); strip(-w+.35,-w+.6,.155,wh); strip(w-.6,w-.35,.155,wh); strip(-.14,.14,.155,ye,lambda i:i%8<4); roll=cyl(1,-w,w,m,n=64)
    root=empty((-3.6,-5.2,.05)); root.rotation_euler=(0,0,math.radians(-14)); root.scale=(1.25,)*3; st=base(.6,.3,0,(240,238,230))[0]; cap=[(1,2.1)]+[(math.cos(math.pi*i/24),2.1+math.sin(math.pi*i/24)) for i in range(25)]+[(-1,2.1)]
    def ms(pp,m,y0,y1): n=len(pp); mesh([(x,y0,z) for x,z in pp]+[(x,y1,z) for x,z in pp],[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,p=root)
    ms([(-1,-.6),(1,-.6),(1,2.1),(-1,2.1)],st,-.28,.28); ms(cap,base(.5,.3,0,(250,178,16))[0],-.285,.285); bk=base(.6,.2,0,(16,16,18))[0]; text('NH 316',.46,bk,(0,-.29,2.26),.004,0,p=root); text('PURI',.62,bk,(0,-.30,1.24),.004,0,p=root); text('ODISHA',.34,bk,(0,-.30,.66),.004,0,p=root)
    tk=flat((120,96,74),.9); lf=flat((66,104,46),.6); PM=empty(); V=[];F=[]                                             # coconut palms
    for i in range(13): q=i/12; V+=[(q*q*1.1+math.cos(a)*(.26-.12*q),math.sin(a)*(.26-.12*q),q*8.6) for a in [k*math.pi/4 for k in range(8)]]
    F=[(i*8+k,i*8+(k+1)%8,i*8+8+(k+1)%8,i*8+8+k) for i in range(12) for k in range(8)]; tr=mesh(V,F,tk,True); V=[];F=[]
    for l in range(13):
        a=l*2.4; Ln=3.3+.7*math.sin(l*3); up_=.9+.6*math.sin(l*1.7); b0=len(V)
        for i in range(10): q=i/9; r=q*Ln; z=8.6+up_*r*.62-r*r*.30; wd=.42*math.sin(math.pi*min(q*.9+.1,1))+.03; dx,dy=math.cos(a),math.sin(a); V+=[(1.1+dx*r-dy*wd,dy*r+dx*wd,z-.22),(1.1+dx*r,dy*r,z),(1.1+dx*r+dy*wd,dy*r-dx*wd,z-.22)]
        F+=[(b0+i*3+k,b0+i*3+k+1,b0+i*3+4+k,b0+i*3+3+k) for i in range(9) for k in(0,1)]
    lv=mesh(V,F,lf); R=random.Random(5)
    for k in range(46):
        y=R.uniform(8,190); sd=R.choice((-1,1)); x=cx(y)+sd*R.uniform(8.5,30); s=R.uniform(.75,1.15); r=R.uniform(0,6.28)
        for o in(tr,lv): d=link(bpy.data.objects.new('t',o.data)); d.location=(x,y,-.5); d.scale=(s,)*3; d.rotation_euler=(0,0,r)
    for o in(tr,lv): bpy.data.objects.remove(o)
    def u(t):
        y1=key(t,[(0,(4,)),(60,(40,)),(140,(170,)),(165,(222,))])[0]
        for o,V,I,mm in ST:
            J=[i for i in I if ys[i+1]<=y1+.8]; me=bpy.data.meshes.new('r'); me.from_pydata(V,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in J]); me.materials.append(mm); old=o.data; o.data=me; bpy.data.meshes.remove(old)
        r=.35+2.3*math.sqrt(max(0,1-(y1+14)/236)); dx=(cx(y1+.5)-cx(y1-.5)); roll.location=(cx(y1),y1,r+.1); roll.scale=(r,r,1); roll.rotation_euler=Matrix.Rotation(-math.atan(dx),4,'Z').to_quaternion().to_matrix().to_4x4().__matmul__(Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(-(y1/r)*.5,4,'Z')).to_euler()
    ups.append(u); sky_(1.7); sun((.35,-.9,-.26),7.,(255,206,150),1.); area((-7,-16,7),(-3,-5,2),2600,6,(255,244,230)); cam([(0,(2.2,-19.5,1.7,-1.2,16,3.0)),(90,(1.0,-16.2,2.7,-.6,20,3.6)),(165,(.4,-12.6,4.4,.4,24,4.4))],27)
elif name=='core':
    # first the two new joiners rise in soil cores, then we sink to two big team photos (client notes)
    fogset(d=110,col=(200,130,90),p=1.4,e=1.); m=soil(26,1.1,rep=True); cutface(m,-24,24,-80,.9,dy=5,dens=5).location=(0,0,13); st=steel((206,202,196),.28); red=flat((206,28,24),.4); wt=flat((250,248,244),.5); CO=[]; SL=[]; c=concrete((236,232,224),.7)
    for i,(n_,nm_) in enumerate((('n_gagan','GAGAN'),('n_seema','SEEMA'))):
        x=(-5.1,5.1)[i]; z0,z1=-19.5-i*.9,5.; n=64; R=4.5; e=empty(); ss=soil(22,1.4)
        for nd in list(ss.node_tree.nodes):
            if nd.type=='NEW_GEOMETRY':                                                    # soil that travels with the core
                L_=[l.to_socket for l in ss.node_tree.links if l.from_node==nd]; tc=ss.node_tree.nodes.new('ShaderNodeTexCoord')
                for q_ in L_: ss.node_tree.links.new(tc.outputs['Object'],q_)
        V=[(x+R*math.cos(math.pi*k/n),R*.8*math.sin(math.pi*k/n),z) for z in(z0,z1) for k in range(n+1)]; mesh(V,[(k,k+1,n+2+k,n+1+k) for k in range(n)],ss,True,e); grid(2*R,z1-z0,60,150,lambda u,v,x=x,c_=(z0+z1)/2:(x+u,0,c_+v),ss).parent=e
        for z in(z0,z1): o=cyl(R+.2,z-.25,z+.25,st,0,0,p=e); o.scale=(1,.8,1); o.location=(x,0,0)
        zz=-9.7-i*.5; box(x-4.12,x+4.12,-.2,.1,zz-5.1,zz+5.1,red,.06,e); QD.append((n_,pic(f'{T}{n_}.jpg',7.84,9.8,(x,-.23,zz),em=.32,alpha=False,p=e),7.84,9.8)); box(x-4.12,x+4.12,-.5,.1,zz-7.0,zz-4.75,red,.06,e); text(nm_,1.75,wt,(x,-.52,zz-6.48),.03,0,p=e); CO.append((e,i))
    for i,(n_,x,z) in enumerate((('n_team',-.12,-41.1),('n_tbt',.12,-51.5))): e=empty(); box(x-8.62,x+8.62,.2,7.5,z-5.05,z+5.05,c,.14,e); box(x-8.38,x+8.38,-.05,.3,z-4.83,z+4.83,red,.05,e); QD.append((n_,pic(f'{T}{n_}.jpg',16.4,9.3,(x,-.1,z),em=.14,alpha=False,p=e),16.4,9.3)); SL.append((e,i))
    sky([(0,(90,56,44)),(.5,(190,150,124)),(1,(255,236,214))],.9); area((-9,-19,2),(0,0,-9),9500,8,(255,240,224)); area((12,-10,-20),(2,0,-13),1800,6,(255,90,56)); area((-9,-20,-36),(0,0,-46),9500,8,(255,240,224)); area((13,-10,-58),(2,0,-48),1500,6,(255,90,56))
    def u(t):
        for e,i in CO: e.location.z=-25*(1-eo(t,2+i*8,40+i*8)); e.rotation_euler=(0,0,0)
        for e,i in SL: e.location.y=9.*(1-back(t,104+i*9,134+i*9,.8))
    ups.append(u); PA=[(0,(2.6,-24,-10.5,.2,0,-9.6,30)),(52,(-.9,-22.6,-8.2,0,0,-7.7,30)),(130,(-1.8,-22.0,-8.1,0,0,-7.8,30))]; PB=lambda t:(-.9+1.6*(t-120)/93,-18.1+.4*(t-120)/93,-44.4,0,0,-44.4,30)
    cam([(t,tuple(p*(1-k)+q*k for p,q in zip(key(t,PA),PB(t)))) for t in range(0,216,3) for k in[sm(t,88,128)]])
elif name=='end':
    fogset(d=190,col=warm,p=1.6,e=1.5); m=soil(32,.75); cutface(m,-34,34,-52,.45); fogset(d=90); ground(soil(3,.8),-90,90,150); fogset(d=190); c=concrete((240,236,228),.7); PL=[]
    c7=concrete((240,236,228),.7); REDS[c7.name]=(206,22,18)                                  # client: 2027 in red (painted in by tools/repaint.py)
    dig=text('2027',13.6,c7,(0,-1.9,-13.6),1.9,.16,sp=.95); box(-19,19,-3.9,2.6,-3.55,-1.1,c,.12)
    for i in range(14): PL.append((cyl(.62,-54,-13.4,c,(i*2.08-13.52)*1.16,-1.7,36),i))
    random.seed(11); fogset(d=230); BD=[]
    for i in range(34):
        x=random.uniform(-46,46); y=random.uniform(18,78); h=random.uniform(9,24)*(1.3 if abs(x)>9 else .8); w=random.uniform(3.4,6.4); mm,TT,b=base(.25,.6); v=TT.nodes.new('ShaderNodeTexBrick'); I=v.inputs; I['Scale'].default_value=1.; I['Brick Width'].default_value=.9; I['Row Height'].default_value=1.05; I['Mortar Size'].default_value=.13; I['Color1'].default_value=lin((96,122,150)); I['Color2'].default_value=lin((150,170,190)); I['Mortar'].default_value=lin(random.choice([(232,226,218),(214,206,198),(196,88,66)])); v.offset=0; mp=TT.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); TT.links.new(opos(TT),mp.inputs[0]); TT.links.new(mp.outputs[0],v.inputs[0]); TT.links.new(v.outputs[0],b.inputs['Base Color']); fog(mm); BD.append((box(x-w/2,x+w/2,y,y+w,-.5,h,mm),h,y,i))
    fogset(d=190); box(-60,60,4,8.8,5.2,6.4,c,.1); box(-60,60,4,4.3,6.4,7.2,c); red=flat((214,30,26),.4); CA=[]
    for x in range(-55,60,11): box(x-.85,x+.85,5,7.6,-1.5,5.2,c,.1); box(x-2.,x+2.,4.4,8.4,4.2,5.3,c,.25)
    for i in range(12): L_=random.choice([1.7,1.9,4.4]); e=empty(); box(0,L_,0,1,6.5,7.5 if L_<3 else 8.6,[red,flat((244,244,244)),flat((44,48,56))][i%3],.15,e); box(L_*.2,L_*.75,.1,.9,7.4,8.05 if L_<3 else 8.6,flat((60,72,88),.2),.12,e); CA.append((e,-34+i*6.1+random.uniform(-1.4,1.4),(4.9,7.2)[i%2],(.16,-.13)[i%2]))
    sky_(1.7); sun((.45,.72,-.5),5.6,(255,218,176),1.); area((-18,-30,-4),(0,0,-10),14000,12,(255,238,216)); area((20,-20,-22),(4,0,-16),5000,8,(255,90,56)); LB=area((-6,-22,-34),(0,0,-34),6000,8,(255,232,210))
    def u(t):
        for o,i in PL: o.location.z=-46*(1-eo(t,-14+abs(i-6.5)*2.2,34+abs(i-6.5)*2.2))
        dig.location.y=-1.9+6.4*(1-back(t,36,64,1.1))
        for o,h,y,i in BD: q=92+(i%9)*4+y*.25; o.location.z=-(h+2)*(1-back(t,q,q+30,.7))
        for e,x,y,v in CA: e.location=((x+v*t+44)%88-44,y,0)
    ups.append(u); cam([(0,(3.5,-24,-31,1.0,0,-31.5,31)),(48,(1.4,-28,-17,.4,0,-13.6,31)),(104,(-1.6,-34,-9.5,.2,0,-7.6,31)),(168,(-3.2,-38,-3.4,.2,0,-2.4,31)),(262,(-2.0,-41,-2.2,.1,0,2.8,31)),(375,(-1.0,-42.5,-1.8,0,0,3.4,31))])
os.makedirs(out,exist_ok=True); import time,json; QO=os.environ.get('QUADS')                       # QUADS=1: only write where each photo sits in the frame, no picture
from bpy_extras.object_utils import world_to_camera_view as wcv
def quads(f):
    if not QD: return
    S_=bpy.context.scene; S_.render.resolution_x=1080; S_.render.resolution_y=1350; bpy.context.view_layer.update(); r=[]
    for n_,o,w_,h_ in QD:
        v=[wcv(S_,S_.camera,o.matrix_world@Vector((a*w_/2,b*h_/2,0))) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))]
        if min(q.z for q in v)>.5 and o.matrix_world.translation.y<4: r.append([n_,[[q.x*1080,(1-q.y)*1350] for q in v],o.matrix_world.translation.y])
    os.makedirs(f'{out}/q',exist_ok=True); json.dump(r,open(f'{out}/q/{f:04d}.json','w'))
PASS=os.environ.get('PASS')                                                                # PASS=1: only the earth repaint pass (tools/repaint.py)
if PASS: soil_pass()
for f in FR:
    p=f'{out}/{f:04d}.png'
    if QO:
        for u in ups: u(f-F0)
        quads(f); continue
    if os.path.exists(p): continue
    _t0=time.time()
    for u in ups: u(f-F0)
    if PASS: tmp=f'{out}/.t{os.getpid()}.png'; render_pass(tmp,sc,spp,th); os.replace(tmp,p); print('FRAME',f,round(time.time()-_t0,1),flush=True); continue
    quads(f)
    tmp=f'{out}/.t{os.getpid()}.png'; render(tmp,sc,spp,th,exp=EXP); os.replace(tmp,p); print('FRAME',f,round(time.time()-_t0,1),flush=True)
