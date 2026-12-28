"""Gee Tech New Year film 2, "The road to 2027", one continuous shot (450 frames): road3d.py OUTDIR scale spp a:b:step|a,b [threads]
First light over water. A cable-stayed bridge builds itself ahead of the camera; we fly through its towers and climb, and the highways rising out of the water turn out to spell 2027."""
import sys,os,time; sys.path[:0]=['tools','newyear/tools']
import world,numpy as np; from world import *
out,sc,spp=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); q=sys.argv[4]; th=int(sys.argv[5]) if len(sys.argv)>5 else 1; FR=list(range(*map(int,q.split(':')))) if ':' in q else [int(v) for v in q.split(",") if v]
reset(); random.seed(4); R=np.random.default_rng(5); ZD=6.; HERO=320; bs=lambda m_: m_.node_tree.nodes['Principled BSDF'].inputs; mix=lambda a,b,k: tuple(a[i]*(1-k)+b[i]*k for i in range(len(a)))
# ---------------------------------------------------------------- the closing view: strokes are drawn in the picture and thrown back onto the road level
CAM1,PIT,FPX=np.array([0,-98.,94.]),math.radians(42),1200.
def onroad(px,py,z=ZD):
    a=PIT+math.atan((py-675)/FPX); d=(CAM1[2]-z)/math.tan(a); dist=(CAM1[2]-z)/math.sin(a)*math.cos(a-PIT); return (px-540)/FPX*dist,CAM1[1]+d
YB=onroad(540,966)[1]
def cr(K_,n):
    K_=np.asarray(K_,float); q=np.vstack([2*K_[0]-K_[1],K_,2*K_[-1]-K_[-2]]); t=np.linspace(0,len(K_)-1,n); i=np.minimum(t.astype(int),len(K_)-2); f=(t-i)[:,None]; a,b,c,d=q[i],q[i+1],q[i+2],q[i+3]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def even(P,step=.7):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=int(d[-1]/step); u=np.linspace(0,d[-1],n); return np.stack([np.interp(u,d,P[:,k]) for k in(0,1)],1)
def smooth(P,k):
    for _ in range(k): P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]
    return P
Y0,Y1=592,966; DX=[(76,226),(334,484),(592,742),(850,1000)]                               # stroke centres, px
def two(a,b):
    c,r=(a+b)/2,(b-a)/2; arc=[(c+r*math.cos(math.radians(g)),Y0+88-88*math.sin(math.radians(g))) for g in range(172,-41,-12)]; return arc+[(a+70,Y1-104),(a+4,Y1-14),(a-6,Y1),(a+20,Y1),(c,Y1),(b+8,Y1)]
def zero(a,b): c,r=(a+b)/2,(b-a)/2; m=(Y0+Y1)/2; h=(Y1-Y0)/2; se=lambda v:math.copysign(abs(v)**.78,v); return [(c+r*se(math.sin(g)),m+h*se(math.cos(g))) for g in np.linspace(0,2*math.pi,49)]
def seven(a,b): return [(a-4,Y0),(a+50,Y0),(b-22,Y0),(b,Y0+6),(b-8,Y0+50),(a+92,Y0+190),(a+66,Y0+290),(a+52,Y1+30)]
def back_(L,k): P=even(np.array(L,float),4.); P=smooth(P,k); return even(np.array([onroad(*p) for p in P]))
PATHS=[]                                                                                   # (xy, width, level, first frame, frames to draw, digit?)
for k,(fn,(a,b)) in enumerate(zip((two,zero,two,seven),DX)): PATHS.append((back_(fn(a,b),(42,2,42,16)[k]),None,ZD,176+k*17,92,True))
PATHS+=[(even(np.array([[0,YB-4.4],[s*30,YB-4.4],[s*150,YB-4.4]])),4.2,ZD-1.5,150,85,False) for s in(-1,1)]
wid=lambda y: 6.0+2.6*np.clip((y-YB)/62,0,1)
# ---------------------------------------------------------------- materials
FOG.update(d=560,col=(255,206,164),p=2.1,e=1.); con=concrete((226,222,214),.5); asp=flat((44,44,52),.75); wh=flat((250,250,250),.4,1.2); lampm=base(.4,0,0,(255,214,150),6.)[0]; redc=flat((214,24,20),.35,.8); stl=flat((236,238,242),.35)
WAVE=[]
def digit_top():
    m,T,b=base(.6,.35); x=T.nodes.new('ShaderNodeSeparateXYZ'); T.links.new(pos(T),x.inputs[0]); v=T.nodes.new('ShaderNodeValue'); WAVE.append(v); d=T.nodes.new('ShaderNodeMath'); d.operation='SUBTRACT'; T.links.new(v.outputs[0],d.inputs[0]); T.links.new(x.outputs[0],d.inputs[1]); r=mathn(T,'DIVIDE',d.outputs[0],k=14.)
    c=ramp(T,r,[(0,(46,46,54)),(.35,(255,120,60)),(1,(196,0,10))]); e=ramp(T,r,[(0,(0,0,0)),(.35,(255,255,255)),(1,(120,120,120))]); T.links.new(c,b.inputs['Base Color']); T.links.new(c,b.inputs['Emission Color']); T.links.new(e,b.inputs['Emission Strength']); return fog(m)
dtop=digit_top()
wm,WT,wb=base(.07,.5,0,(8,30,48)); P_=pos(WT); h=mathn(WT,'ADD',noise(WT,P_,.16,5,.55),mathn(WT,'MULTIPLY',noise(WT,P_,.9,4,.6),k=.28)); bump(WT,wb,h,.55,.9); fog(wm); grid(1500,1500,2,2,lambda u,v:(u,v+250,0),wm)
# ---------------------------------------------------------------- highways that rise out of the water
def unloop(Q,win=70):
    """An edge drawn inside a tight bend crosses itself: pull the loop together to the crossing point."""
    Q=Q.copy(); i=0; n=len(Q)
    while i<n-3:
        for j in range(min(i+win,n-2),i+1,-1):
            a,b,c,d=Q[i],Q[i+1],Q[j],Q[j+1]; u,v=b-a,d-c; k=u[0]*v[1]-u[1]*v[0]
            if abs(k)<1e-9: continue
            w=c-a; t_=(w[0]*v[1]-w[1]*v[0])/k; q_=(w[0]*u[1]-w[1]*u[0])/k
            if 0<=t_<=1 and 0<=q_<=1: Q[i+1:j+1]=a+u*t_; i=j; break
        i+=1
    return Q
class Road:
    def __init__(s,P,w,z,b,l,dig):
        s.P,s.z,s.b,s.l=P,z,b,l; n=len(P); T=np.gradient(P,axis=0); closed=np.hypot(*(P[0]-P[-1]))<1.5
        if closed: T[0]=T[-1]=P[1]-P[-2]; P[-1]=P[0]
        T/=np.linalg.norm(T,axis=1,keepdims=True); N_=np.stack([T[:,1],-T[:,0]],1); W=(wid(P[:,1]) if w is None else np.full(n,w))/2; s.N,s.W=N_,W; s.S=np.arange(n)/max(n-1,1); s.len=n*.7
        sec=[(-1,.0,-.9),(-1,.0,.55),(-1,.45,.55),(-1,.45,0),(1,-.45,0),(1,-.45,.55),(1,0,.55),(1,0,-.9)]; V=[];M_=[]                                        # side, inset, height
        for sd,ins,hh in sec: V.append(np.c_[P+N_*(sd*W+ins)[:,None] if closed else unloop(P+N_*(sd*W+ins)[:,None]),np.full(n,hh)])
        led=[(-1,.10,.62),(-1,.36,.62),(1,-.36,.62),(1,-.10,.62)]; V+=[np.c_[P+N_*(sd*W+ins)[:,None] if closed else unloop(P+N_*(sd*W+ins)[:,None]),np.full(n,hh)] for sd,ins,hh in led]; ns=12; dsh=[-.13,.13]; V+=[np.c_[P+N_*q,np.full(n,.04)] for q in dsh]
        V=np.stack(V,1).reshape(-1,3); F=[]
        k_=14
        for i in range(n-1):
            for a in range(7): F.append((i*k_+a,i*k_+a+1,(i+1)*k_+a+1,(i+1)*k_+a)); M_.append(1 if a==3 else 0)
            F.append((i*k_+7,i*k_,(i+1)*k_,(i+1)*k_+7)); M_.append(0)
            for a in(8,10): F.append((i*k_+a,i*k_+a+1,(i+1)*k_+a+1,(i+1)*k_+a)); M_.append(2)
            if i%7<3: F.append((i*k_+12,i*k_+13,(i+1)*k_+13,(i+1)*k_+12)); M_.append(3)
        s.u=np.repeat(s.S,k_); V=[V]; step=int(9/.7)
        for i in range(step//2,n-2,step):                                                  # piers travel up with the deck they carry
            o=sum(map(len,V)); r=.62; C=P[i]; ring=[(C[0]+r*math.cos(g)*1.6*0+r*math.cos(g),C[1]+r*math.sin(g)) for g in np.arange(8)*math.pi/4]; cap=[C+N_[i]*a*W[i]*.8+T[i]*b_*.6 for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]
            V.append(np.array([(x,y,-15.) for x,y in ring]+[(x,y,-1.7) for x,y in ring]+[(*c,-1.8) for c in cap]+[(*c,-.88) for c in cap])); s.u=np.r_[s.u,np.full(24,s.S[i])]
            for k in range(8): F.append((o+k,o+(k+1)%8,o+8+(k+1)%8,o+8+k)); M_.append(0)
            for k in range(4): F.append((o+16+k,o+16+(k+1)%4,o+20+(k+1)%4,o+20+k)); M_.append(0)
            F.append((o+16,o+19,o+18,o+17)); M_.append(0)
        s.V=np.concatenate(V).astype(np.float32); s.o=mesh([(0,0,0)]*len(s.V),F,con); me=s.o.data
        for m in((dtop if dig else asp),lampm,wh): me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(M_,np.int32)); s.at(0)
    def lift(s,u,t):                                                                       # level of the deck: under water until the head has passed
        g=np.clip((t-s.b-u*s.l)/26.,0,1); g=1+2.1*(g-1)**3+1.1*(g-1)**2; return s.z-11.5*(1-g)
    def at(s,t):
        V=s.V.copy(); V[:,2]+=s.lift(s.u,t); s.o.data.vertices.foreach_set('co',V.ravel()); s.o.data.update(); s.o.hide_render=t<s.b-1
ROADS=[Road(*p) for p in PATHS]
# ---------------------------------------------------------------- the bridge
BY0,TW=YB-6.4-4.*round((YB-6.4+345.)/4.),(-256.,-158.); SL=4.; NSEG=int(round((YB-6.4-BY0)/SL)); BW=5.2; seg=[]
def segmesh():
    V=[];F=[];M_=[]
    def bx(x0,x1,y0,y1,z0,z1,m): o=len(V); V.extend([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]); F.extend([tuple(o+i for i in f) for f in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]); M_.extend([m]*6)
    g=.03; a,b=g,SL-g; bx(-BW,BW,a,b,-.75,0,0); bx(-BW*.55,BW*.55,a,b,-1.9,-.75,0); bx(-BW+.75,BW-.75,a,b,0,.05,1)
    for sd in(-1,1): x=sd*(BW-.35); bx(min(x-.2,x+.2),max(x-.2,x+.2),a,b,0,.8,0); bx(x-.12,x+.12,a,b,.82,.94,2); bx(sd*(BW-1.05)-.08,sd*(BW-1.05)+.08,a,b,.05,.07,3)
    bx(-.09,.09,SL*.2,SL*.75,.05,.07,3); bx(-.3-.0,-.3,0,0,0,0,3); me=bpy.data.meshes.new('seg'); me.from_pydata(V,[],F)
    for m in(con,asp,lampm,wh): me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(M_,np.int32)); return me
SM=segmesh()
KC=[(0,(2.3,-318,25.5,0,-262,16.5,25)),(40,(1.7,-287,15.4,0,-235,14.0,25)),(74,(.4,-252,12.4,0,-190,12.5,25)),(108,(-.6,-212,13.4,0,-150,12.0,25)),(142,(0,-168,17.5,0,-104,10.5,26)),(178,(2.6,-134,33,0,-66,6,29)),(226,(4.2,-112,63,0,-26,6,34)),(286,(1.0,-99.5,89,0,-2.5,6,39)),(HERO,(0,-98,94,0,-.27,6,40)),(450,(0,-98.6,96.4,0,-.35,6,40))]
cy=np.array([key(t,KC)[1] for t in range(0,240)])
for i in range(NSEG):
    y=BY0+i*SL; o=link(bpy.data.objects.new('s',SM)); r=int(np.argmax(cy>y-56)) if y>BY0+74 and (cy>y-56).any() else -60; seg.append((o,y,min(r,150)-14+(i%2)*2))
def tower(y):
    H_=43.; 
    for sd in(-1,1):
        x0,x1=sd*(BW+3.0),sd*(BW-1.2); n=2; V=[]; 
        for z,x,w in((-14,x0+sd*1.2,1.5),(ZD+2,x0,1.3),(H_,x1,.85)): V+=[(x-w,y-1.3,z),(x+w,y-1.3,z),(x+w,y+1.3,z),(x-w,y+1.3,z)]
        o=mesh(V,[(k*4+a,k*4+(a+1)%4,k*4+4+(a+1)%4,k*4+4+a) for k in range(n) for a in range(4)]+[(8,9,10,11)],con); q=o.modifiers.new('b','BEVEL'); q.width=.18; q.segments=2
        box(x1-.9-.12,x1+.9+.12,y-1.42,y+1.42,H_,H_+.5,lampm)
    box(-BW-1.2,BW+1.2,y-1.,y+1.,ZD-3.4,ZD-1.95,con,.1); box(-BW-.2,BW+.2,y-1.,y+1.,30.2,37.6,con,.14); box(-3.75,3.75,y-1.16,y-1.,30.9,36.9,flat((250,250,250),.5,.55),.05); pic('assets/gt_mark.png',5.6,5.3,(0,y-1.2,33.9),em=.5,shadow=False)
CB=[]; cu=cyl(.085,0,1,redc,n=8); cu.hide_render=True
for y in TW:
    tower(y)
    for sd in(-1,1):
        for dr in(-1,1):
            for k in range(11):
                a=Vector((sd*(BW-1.1),y,41.5-k*1.35)); b=Vector((sd*(BW-.35),y+dr*(8+k*4.0),ZD+.8)); o=link(bpy.data.objects.new('c',cu.data)); o.location=a; o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); i=min(max(int((b.y-BY0)/SL),0),NSEG-1); CB.append((o,(b-a).length,seg[i][2]+18))
# ---------------------------------------------------------------- traffic: white and red comets
hw=base(.4,0,0,(255,236,206),9.)[0]; tl=base(.4,0,0,(255,26,14),8.)[0]; TR=[mesh([(0,0,-9)]*3,[(0,1,2)],m) for m in(hw,tl)]
class Lane:
    def __init__(s,P,N_,W,off,sp,dr,road,z=None): s.P=P+N_*(off*W)[:,None]; s.N=N_; s.off,s.sp,s.dr,s.road,s.z=off,sp,dr,road,z; s.n=len(P); s.ph=np.sort(R.uniform(0,1,max(int(s.n*.7/17),2)))
LN=[]
for r in ROADS[:4]: LN+=[Lane(r.P,r.N,r.W,.42,34,1,r),Lane(r.P,r.N,r.W,-.42,30,-1,r)]
for r in ROADS[4:]: LN+=[Lane(r.P,r.N,r.W,.45,42,1,r),Lane(r.P,r.N,r.W,-.45,38,-1,r)]
BP=even(np.array([[0,BY0],[0,YB-7]])); BN=np.tile([[1.,0.]],(len(BP),1)); LN+=[Lane(BP,BN,np.full(len(BP),BW),.40,58,1,None),Lane(BP,BN,np.full(len(BP),BW),-.40,46,-1,None)]
def traffic(t):
    G=[([],[]),([],[])]
    for l in LN:
        L_=l.n*.7
        for p in l.ph:
            x=(p*L_+l.dr*l.sp*t/30)%L_; ln=l.sp*.17; m=9; a=np.clip((x-l.dr*ln*np.arange(m)/(m-1))/.7,0,l.n-1.01); i=a.astype(int); f=(a-i)[:,None]; C=l.P[i]*(1-f)+l.P[i+1]*f; N_=l.N[i]
            if l.road is not None: z=l.road.lift(a/(l.n-1),t); ok=bool((z>l.road.z-.6).all())
            else: z=np.full(m,ZD); ok=t>=0 and all(t>=seg[min(max(int((y-BY0)/SL),0),NSEG-1)][2]+17 for y in(C[0,1],C[-1,1]))
            if not ok or a.max()-a.min()>40: continue
            k=0 if l.dr<0 else 1; V,F=G[k]; o=len(V); w=(.30*(1-np.arange(m)/m)**.6)[:,None]; A_=C+N_*w; B_=C-N_*w; V+=[(*q,h_+.42) for q,h_ in zip(A_,z)]+[(*q,h_+.42) for q,h_ in zip(B_,z)]; F+=[(o+j,o+j+1,o+m+j+1,o+m+j) for j in range(m-1)]
    for o,(V,F),m in zip(TR,G,(hw,tl)):
        me=bpy.data.meshes.new('t'); me.from_pydata(V or [(0,0,-9)]*3,[],F or [(0,1,2)]); me.materials.append(m); old=o.data; o.data=me; bpy.data.meshes.remove(old); o.visible_shadow=False
# ---------------------------------------------------------------- city on the far shore, sky, sun
FOG.update(d=560,p=1.5); cm=[flat((120,124,140),.7),flat((160,156,160),.7),flat((176,70,60),.7)]; winm=base(.5,0,0,(255,200,126),2.6)[0]; V=[];F=[]; shore=flat((60,72,66),.9); box(-600,600,372,470,-2,1.2,shore)
for i in range(120):
    x=-330+i*5.6+R.uniform(-2,2); y=R.uniform(385,455); ww=R.uniform(6,13.); h_=R.uniform(16,46)*(1.25-.5*math.exp(-(x/70)**2)); box(x-ww/2,x+ww/2,y,y+9,0,h_,cm[int(R.choice(3,p=[.5,.36,.14]))])
    for a in np.arange(x-ww/2+1,x+ww/2-1,2.2):
        for z in np.arange(3,h_-1.5,3.):
            if R.random()<.36: o=len(V); V+=[(a-.5,y-.2,z),(a+.5,y-.2,z),(a+.5,y-.2,z+1.3),(a-.5,y-.2,z+1.3)]; F.append((o,o+1,o+2,o+3))
mesh(V,F,winm)
S_D=[(0,(60,50,66)),(.47,(255,150,92)),(.503,(255,170,104)),(.54,(250,140,116)),(.60,(178,112,150)),(.72,(74,86,150)),(1,(24,44,104))]; S_M=[(0,(120,100,90)),(.47,(255,226,190)),(.503,(255,228,186)),(.54,(255,214,170)),(.60,(226,210,216)),(.72,(134,186,236)),(1,(64,130,214))]
sky(S_D,1.); WN=bpy.context.scene.world.node_tree.nodes; WR=next(n for n in WN if n.type=='VALTORGB').color_ramp.elements
disc=base(1,0,0,(255,196,120),5.)[0]; bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=34); su=bpy.context.object; su.data.materials.append(disc); su.visible_shadow=False; su.visible_diffuse=False
SUN=sun((-.30,-.72,-.42),0,(255,206,150),2.); KEY=sun((.45,.72,-.55),0,(255,232,212),4.); FILL=sun((.1,.6,-.8),.4,(150,176,255),20.)
SUN.visible_glossy=False; KEY.visible_glossy=False
EMN=[(n_,n_.inputs[1].default_value) for m_ in bpy.data.materials if m_.node_tree for n_ in m_.node_tree.nodes if n_.type=='EMISSION']
def env(t):
    m_=sm(t,40,300); 
    for e,(p,a),(p2,b) in zip(WR,S_D,S_M): e.position=p; e.color=mix(lin(a),lin(b),m_*.85)
    WN['Background'].inputs[1].default_value=.85+.45*m_; fc=mix(lin((250,146,104)),lin((255,222,188)),m_)
    for n_,s in EMN: n_.inputs[0].default_value=fc; n_.inputs[1].default_value=.72+.38*m_
    SUN.data.energy=1.6+2.2*m_; KEY.data.energy=1.7+2.1*m_; FILL.data.energy=1.5-.8*m_; bs(wm)['Base Color'].default_value=mix(lin((8,28,46)),lin((4,84,140)),m_); su.location=(-62,900,-14+96*sm(t,0,230)); bs(winm)['Emission Strength'].default_value=2.8*(1-.8*m_); bs(lampm)['Emission Strength'].default_value=6-3.0*m_
    pk=math.exp(-max(t-HERO,0)/16)*(t>=HERO-8); bs(hw)['Emission Strength'].default_value=9-3*m_+5*pk; bs(tl)['Emission Strength'].default_value=8-3*m_
def act(t):
    env(t)
    for o,y,b in seg: k=back(t,b,b+20,.9); o.location=(0,y,ZD+26*(1-k)); o.rotation_euler=(.16*(1-k),.10*(1-k)*(1 if int(y)%8<4 else -1),0); o.hide_render=t<b
    for o,L_,b in CB: k=eo(t,b,b+16); o.scale=(1,1,max(L_*k,.01)); o.hide_render=t<b
    for r in ROADS: r.at(t)
    WAVE[0].outputs[0].default_value=-75+190*sm(t,HERO-26,HERO+22); traffic(t)
cam(KC); camup=world.ups[-1]; os.makedirs(out,exist_ok=True)
for f in FR:
    p=f'{out}/{f:04d}.png'
    if os.path.exists(p): continue
    t0=time.time(); act(f); camup(f); t1=time.time(); tmp=f'{out}/.t{os.getpid()}.png'; render(tmp,sc,spp,th,exp=-.1); os.replace(tmp,p); print('FRAME',f,round(time.time()-t0,1),'setup',round(t1-t0,1),flush=True)
