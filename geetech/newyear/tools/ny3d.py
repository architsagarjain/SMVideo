"""Gee Tech New Year film, one continuous shot (450 frames): ny3d.py OUTDIR scale spp a:b:step|a,b [threads]
Night. The rig drills, the brand mark is lowered into the hole like a seed, concrete roots spread, a tree of reinforcement steel grows and blossoms into 2027 at sunrise."""
import sys,os,time; sys.path[:0]=['tools','newyear/tools']
import world,numpy as np; from world import *; from PIL import Image,ImageDraw,ImageFont
out,sc,spp=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); q=sys.argv[4]; th=int(sys.argv[5]) if len(sys.argv)>5 else 1; FR=list(range(*map(int,q.split(':')))) if ':' in q else [int(v) for v in q.split(",") if v]
world.T='.work/tex/'; reset(); random.seed(4); R=np.random.default_rng(11); ZB=-16.
LAND,BREAK,BLOOM=107,213,320                                                              # frames on the bars of the music
# ---------------------------------------------------------------- growing tubes
class Tubes:
    """Tubes sharing one mesh. P (T,n,3) paths, r (T,n) radii, birth and life in frames."""
    def __init__(s,P,r,birth,life,m,sides=8,taper=5.):
        s.P,s.r,s.b,s.l,s.k,s.tp=np.asarray(P,float),np.asarray(r,float),np.asarray(birth,float),np.asarray(life,float),sides,taper; T,n,_=s.P.shape; a=np.arange(sides)*2*np.pi/sides; s.ca,s.sa=np.cos(a),np.sin(a)
        F=[]; 
        for t in range(T):
            o=t*n*sides
            for i in range(n-1):
                for k in range(sides): k2=(k+1)%sides; F.append((o+i*sides+k,o+i*sides+k2,o+(i+1)*sides+k2,o+(i+1)*sides+k))
        s.o=mesh([(0,0,0)]*(T*n*sides),F,m,True); s.last=None
    def head(s,t): return np.clip((t-s.b)/s.l,0,1)
    def at(s,t):
        g=s.head(t); key_=(g.tobytes(),); 
        if s.last==key_: return
        s.last=key_; T,n,_=s.P.shape; h=(1-(1-g)**1.7)*(n-1); i=np.arange(n)[None]; u=np.minimum(i,h[:,None]); a=np.minimum(u.astype(int),n-2); f=(u-a)[...,None]; tt=np.arange(T)[:,None]; C=s.P[tt,a]*(1-f)+s.P[tt,a+1]*f; D=s.P[tt,a+1]-s.P[tt,a]; D/=np.linalg.norm(D,axis=2,keepdims=True)+1e-9
        fin=(g>=1)[:,None]; w=np.clip((h[:,None]-i)/s.tp,0,1)**.6; w=np.where(g[:,None]<=0,0,np.maximum(w,np.where(fin,.35,0)*1.)); rr=s.r*w*(.45+.55*np.clip((t-s.b)/(s.l*1.5),0,1))[:,None]
        A_=np.cross(D,np.array([.13,.97,.2])); A_/=np.linalg.norm(A_,axis=2,keepdims=True)+1e-9; B_=np.cross(D,A_); V=C[:,:,None]+rr[...,None,None]*(A_[:,:,None]*s.ca[None,None,:,None]+B_[:,:,None]*s.sa[None,None,:,None])
        me=s.o.data; me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update(); s.tip=C[np.arange(T),np.minimum(np.ceil(h).astype(int),n-1)]
def cr(K_,n):
    """Catmull-Rom through K_ (k,3), n samples."""
    K_=np.asarray(K_,float); q=np.vstack([2*K_[0]-K_[1],K_,2*K_[-1]-K_[-2]]); t=np.linspace(0,len(K_)-1,n); i=np.minimum(t.astype(int),len(K_)-2); f=(t-i)[:,None]; a,b,c,d=q[i],q[i+1],q[i+2],q[i+3]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
# ---------------------------------------------------------------- earth, night to morning
FOG.update(d=260,col=(255,214,186),p=1.5,e=1.2); m=soil(36,.9); dig=cutface(m,-24,24,-36,.40,(0,1.42),dens=7); FOG.update(d=75); ground(grass(),-90,90,140,.35); FOG.update(d=260)
colm,T_,b_=base(.7,.3); a_=noise(T_,pos(T_),.8,8,.65); f_=noise(T_,pos(T_),7,4); T_.links.new(mul(T_,ramp(T_,a_,[(.3,(128,124,118)),(.62,(206,202,194))]),ramp(T_,f_,[(.3,(205,205,205)),(.6,(255,255,255))])),b_.inputs['Base Color']); bump(T_,b_,f_,.45,.05); fog(colm)
rootm,T_,b_=base(.62,.35); a_=noise(T_,pos(T_),1.1,8,.65); f_=noise(T_,pos(T_),8,4); T_.links.new(mul(T_,ramp(T_,a_,[(.3,(150,144,136)),(.6,(236,230,220))]),ramp(T_,f_,[(.3,(205,205,205)),(.6,(255,255,255))])),b_.inputs['Base Color']); bump(T_,b_,f_,.5,.05); fog(rootm)
tipm=flat((255,150,70),.4,7.); bar=steel((150,152,160),.30); hoop=steel((196,198,204),.28)
H=19.; w=H*341/700; rig=pic('.work/tex/rig.png',w,H,(w/2-.62,1.0,H/2-.35),em=.22); au=auger(1.2,6.,9.5); kl=cyl(.42,0,1,steel((156,128,92),.4)); deb=debris(110,soil(36,1.2),0)
# the cage and the seed
cage=empty()
for i in range(14): a=2*math.pi*i/14; cyl(.075,0,15.,bar,1.0*math.cos(a),1.0*math.sin(a),8,cage)
def ring(r,z,m,th=.06,p=None,k=40): V=[(( r+th*math.cos(2*math.pi*j/8))*math.cos(2*math.pi*i/k),(r+th*math.cos(2*math.pi*j/8))*math.sin(2*math.pi*i/k),z+th*math.sin(2*math.pi*j/8)) for i in range(k) for j in range(8)]; return mesh(V,[(i*8+j,((i+1)%k)*8+j,((i+1)%k)*8+(j+1)%8,i*8+(j+1)%8) for i in range(k) for j in range(8)],m,True,p)
for i in range(22): ring(1.06,.15+i*.7,hoop,.05,cage)
seed=pic('assets/gt_mark.png',2.3,2.18,(0,-1.32,0),em=1.0,rough=.4,shadow=False); b_=seed.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color']; seed.active_material.node_tree.links.remove(b_.links[0]); b_.default_value=(.02,0,0,1); seedl=area((0,-2.6,ZB+1.5),(0,0,ZB+1),0,1.6,(255,146,56)); col=cyl(1.27,0,1,colm); col.location=(0,0,ZB-.2)
# ---------------------------------------------------------------- roots
RT=[]
def root(p,d,L,r,b,lv,n=30):
    """d: heading in the cut plane (0 = right, -90 = down)."""
    K_=[np.array(p,float)]; a=math.radians(d); s=L/6; bend=R.uniform(-.10,.10)
    for i in range(6): a+=bend+R.normal(0,.20); a=a*.94+math.radians(-62 if math.cos(a)>0 else -118)*.06; q=K_[-1]+np.array([math.cos(a)*s,0,math.sin(a)*s]); q[1]=-.30-.22*R.random()-(.1 if lv==0 else 0); K_.append(q)
    P=cr(K_,n); u=np.linspace(0,1,n); life=16+L*2.6; RT.append((P,r*(1-u)**.75*.86+r*.10,b,life,lv))
    if lv<2:
        for j in range((4,2)[lv]): 
            i=int(n*(.22+.62*(j+R.random()*.8)/(4,2)[lv])); v=P[min(i+1,n-1)]-P[i]; h=math.degrees(math.atan2(v[2],v[0])); g=1-(1-i/(n-1))**(1/1.7); root(P[i],h+(-1)**j*R.uniform(26,58),L*R.uniform(.34,.56),r*(1-i/n)**.75*.72,b+life*g*.95,lv+1)
for i,(d,L) in enumerate([(-90,8.5),(-62,10),(-118,10),(-36,10.5),(-146,10.5),(-14,9.5),(-168,9.5)]): x=.95*math.cos(math.radians(d)); root((x,-.55,ZB+.3+max(0,.8+math.sin(math.radians(d)))*1.6),d,L,.50,LAND+4+i*1.6,0)
SIDE=[(-12.2,-10,9.),(-11.4,-170,9.),(-8.8,-24,8.6),(-8.,-158,9.),(-5.4,-12,9.4),(-4.7,-166,9.4),(-1.6,-16,10.6),(-1.3,-163,10.6)]
colz=lambda t: 16.45*sm(t,LAND+4,LAND+92)
for z,d,L in SIDE: x=1.0*(1 if abs(d)<90 else -1); b=next(t for t in range(60,300) if ZB+colz(t)>z)+2; root((x,-.5,z),d,L,.40,b,0)
P=np.stack([r[0] for r in RT]); roots=Tubes(P,np.stack([r[1] for r in RT]),[r[2] for r in RT],[r[3] for r in RT],rootm,9,4.); print('ROOTS',len(RT),'last',max(r[2]+r[3] for r in RT))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o0=bpy.context.object; o0.data.materials.append(tipm); o0.data.shade_smooth(); tips=[o0]+[link(bpy.data.objects.new('t',o0.data)) for _ in RT[1:]]
for o in tips: o.visible_shadow=False
# ---------------------------------------------------------------- the tree: strands of steel that part into boughs, branches and twigs
CC,CR=np.array([0,0,12.9]),np.array([11.8,4.9,6.3]); NS=96
def km(X,k,it=30):
    c=X[R.choice(len(X),k,replace=False)]
    for _ in range(it): l=((X[:,None]-c[None])**2).sum(2).argmin(1); c=np.stack([X[l==j].mean(0) if (l==j).any() else c[j] for j in range(k)])
    return l,c
g=R.normal(0,1,(NS*6,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); g=g[g[:,2]>-.55][:NS]; Q=CC+g*CR*(R.uniform(.35,.93,(len(g),1))); l1,c1=km(Q*[1,.6,1.2],8); TP=[]; TR=[]; TB=[]; TL=[]
rk=np.empty(len(Q)); rk[np.argsort(np.arctan2(Q[:,2]-4,Q[:,0]))]=np.arange(len(Q))
for j in range(8):
    I=np.where(l1==j)[0]; 
    if not len(I): continue
    cj=Q[I].mean(0); l2,_=km(Q[I],min(4,len(I)))
    for u_ in set(l2):
        J=I[l2==u_]; ck=Q[J].mean(0)
        for i in J:
            th_=rk[i]/len(Q)*2*np.pi*3; ro=.98*math.sqrt((i*.618)%1*.75+.25); off=lambda tw,k: np.array([math.cos(th_+tw),math.sin(th_+tw),0])*ro*k; base_=np.array([0,0,0.]); K_=[off(0,1.)+[0,0,-.6],off(.5,1.0)+[0,0,1.2],off(1.1,.82)+[0,0,3.6],np.array([cj[0]*.16,cj[1]*.2,5.7])+off(1.9,.72),np.array([cj[0]*.52,cj[1]*.6,5.7+(cj[2]-5.7)*.50])+off(2.6,.40),ck*.86+np.array([0,0,6.4])*.14+off(3.4,.20),Q[i]]
            TP.append(cr(K_,44)); TR.append(np.interp(np.linspace(0,1,44),[0,.5,.75,1],[.135,.125,.095,.045])); TB.append(BREAK-9+R.uniform(0,7)); TL.append(80+R.uniform(0,16))
tree=Tubes(np.stack(TP),np.stack(TR),TB,TL,bar,7,6.); hoops=[(ring(1.13-.035*i,.45+.8*i,hoop,.10),BREAK+6+5*i) for i in range(5)]
# ---------------------------------------------------------------- blossom
pet=[]; F_=[]
for k in range(5):
    a=2*np.pi*k/5; c,s=math.cos(a),math.sin(a); o=len(pet)
    for x,y,z in((.05,0,0),(.52,-.34,.10),(.98,-.20,.30),(1.02,.20,.30),(.52,.34,.10),(.55,0,.02)): pet.append((x*c-y*s,x*s+y*c,z))
    F_+=[(o,o+1,o+5),(o+1,o+2,o+5),(o+2,o+3,o+5),(o+3,o+4,o+5),(o+4,o,o+5)]
nP=len(F_); o=len(pet); pet+=[(.17*math.cos(2*np.pi*i/6),.17*math.sin(2*np.pi*i/6),.12) for i in range(6)]+[(0,0,.2)]; F_+=[(o+i,o+(i+1)%6,o+6) for i in range(6)]; pet=np.array(pet); F_=np.array(F_)
class Bloom:
    def __init__(s,C,Nn,r,birth,mats,mi,dur=13):
        s.C,s.r,s.b,s.d=C,r,birth,dur; n=len(C); z=Nn/np.linalg.norm(Nn,axis=1,keepdims=True); x=np.cross(z,R.normal(0,1,(n,3))); x/=np.linalg.norm(x,axis=1,keepdims=True); s.B=np.stack([x,np.cross(z,x),z],1); V=len(pet); fa=(F_[None]+np.arange(n)[:,None,None]*V).reshape(-1,3); me=bpy.data.meshes.new('b'); me.from_pydata(np.zeros((n*V,3)).tolist(),[],fa.tolist()); [me.materials.append(q) for q in mats]
        ix=np.repeat(np.asarray(mi)[:,None],len(F_),1); ix[:,nP:]=len(mats)-1; me.polygons.foreach_set('material_index',ix.ravel().astype(np.int32)); me.shade_smooth(); s.o=link(bpy.data.objects.new('b',me)); s.off=pet@s.B*r[:,None,None]; s.last=None
    def at(s,t):
        u=np.clip((t-s.b)/s.d,0,1); s.o.hide_render=not u.any(); 
        if s.o.hide_render or s.last==(u>=1).all()==True: return
        s.last=(u>=1).all(); k=u-1; k=np.where(u>0,k*k*((1.9+1)*k+1.9)+1,0); s.o.data.vertices.foreach_set('co',(s.C[:,None]+s.off*k[:,None,None]).astype(np.float32).ravel()); s.o.data.update()
def petal(c,em=.10,ro=.55):
    m,T,b=base(ro,.25,0,c,em); b.inputs['Subsurface Weight'].default_value=0; return fog(m)
reds=[petal((226,30,24)),petal((196,16,18)),petal((240,62,46)),flat((255,206,96),.5,.3)]; wh=[petal((255,250,242),.42),flat((255,186,60),.5,.6)]
n=6400; g=R.normal(0,1,(n*2,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); g=g[(g[:,2]>-.62)&(g[:,1]<.55)][:n]; lump=np.array([N.fractal(Vector(tuple(v*2.1)),1.,2.,3) for v in g]); keep=~((g[:,2]<-.36)&(lump<.02)); g,lump=g[keep],lump[keep]; rad=(1+.09*lump-.30*R.random(len(g))**2.2); C=CC+g*CR*rad[:,None]
red=Bloom(C,g/CR*5+R.normal(0,.42,g.shape)+[0,-.35,0],R.uniform(.24,.40,len(C)),BLOOM-34+np.linalg.norm((C-[0,0,6.5])/[1,1,1.1],axis=1)*2.9+R.uniform(0,7,len(C)),reds,R.choice(3,len(C),p=[.5,.3,.2]))
f=ImageFont.truetype(FONT,400); im=Image.new('L',(1500,420),0); D_=ImageDraw.Draw(im); [D_.text((320+i*285,210),ch,font=f,fill=255,anchor='mm') for i,ch in enumerate('2027')]; M=np.asarray(im)>127; yy,xx=np.nonzero(M); x0,x1,y0,y1=xx.min(),xx.max(),yy.min(),yy.max(); DW=16.2; k=DW/(x1-x0); pts=[]; cell={}; rm=.168
for i in R.permutation(len(xx)):                                                          # even scatter inside the numerals
    x,z=(xx[i]-(x0+x1)/2)*k,-(yy[i]-(y0+y1)/2)*k; c=(int(x//rm),int(z//rm))
    if any((x-a)**2+(z-b)**2<rm*rm for u in(-1,0,1) for v in(-1,0,1) for a,b in cell.get((c[0]+u,c[1]+v),())): continue
    cell.setdefault(c,[]).append((x,z)); pts.append((x,z))
pts=np.array(pts); DC=np.stack([pts[:,0],-5.75+.012*pts[:,0]**2+R.uniform(-.12,.12,len(pts)),pts[:,1]+CC[2]-.1],1); print('BLOSSOM',len(C),len(pts),'digit height',round((y1-y0)*k,2))
num=Bloom(DC,np.stack([pts[:,0]*.03,-np.ones(len(pts)),.25*np.ones(len(pts))],1)+R.normal(0,.22,DC.shape),R.uniform(.165,.205,len(pts)),BLOOM-3+(pts[:,0]+DW/2)*1.35+R.uniform(0,5,len(pts)),wh,np.zeros(len(pts),int),12)
fall=[]; pm=bpy.data.meshes.new('f'); pm.from_pydata([(-.5,0,.08),(0,-.3,0),(.5,-.1,.1),(.5,.1,.1),(0,.3,0)],[],[(0,1,4),(1,2,3,4)]); pm.materials.append(reds[0]); pm.shade_smooth()
for i in range(150): fall.append((link(bpy.data.objects.new('f',pm)),R.uniform(-12,12),R.uniform(-9,-3.5),R.uniform(6.5,17),R.uniform(BLOOM-6,BLOOM+95),R.uniform(1.5,2.7),R.uniform(0,6.28),R.uniform(.24,.42)))
brk=[]; 
for i in range(80):
    o=link(bpy.data.objects.new('c',bpy.data.objects['x'].data)) if False else None; me=brk[0][0].data if brk else None
    if me is None: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; o.data.materials.append(soil(36,1.2)); 
    else: o=link(bpy.data.objects.new('c',me))
    a=R.uniform(0,6.28); brk.append((o,a,R.uniform(1.,6.),R.uniform(4,12),R.uniform(.06,.24),R.uniform(0,9)))
# ---------------------------------------------------------------- sky, stars, city
S_N=[(0,(20,18,30)),(.47,(26,34,62)),(.505,(44,62,108)),(.56,(30,46,92)),(.66,(18,30,66)),(.8,(10,18,44)),(1,(6,10,28))]; S_D=[(0,(110,60,50)),(.47,(255,170,110)),(.505,(255,184,124)),(.55,(248,158,132)),(.64,(170,132,164)),(.8,(84,104,160)),(1,(44,70,130))]; S_M=[(0,(120,70,50)),(.47,(255,222,184)),(.505,(255,226,176)),(.55,(255,206,160)),(.64,(214,206,220)),(.8,(120,168,220)),(1,(70,122,190))]
sky(S_N,1.); WN=bpy.context.scene.world.node_tree.nodes; WR=next(n for n in WN if n.type=='VALTORGB').color_ramp.elements
starm=flat((220,230,255),.5,3.); FOG.update(d=0); starm=base(.5,0,0,(225,234,255),4.)[0]; V=[];F=[]
for i in range(260): x,z,s=R.uniform(-150,150),6+150*R.random()**1.0,R.choice([.16,.22,.34],p=[.6,.3,.1]); o=len(V); V+=[(x-s,190,z),(x,190,z-s),(x+s,190,z),(x,190,z+s)]; F.append((o,o+1,o+2,o+3))
stars=mesh(V,F,starm); stars.visible_shadow=False
FOG.update(d=105); cm=[flat((120,124,140),.7),flat((150,146,150),.7),flat((168,72,62),.7)]; winm=base(.5,0,0,(255,196,120),2.)[0]; V=[];F=[]
for i in range(46):
    x=-92+i*4.1+R.uniform(-1,1); y=R.uniform(88,118); ww=R.uniform(2.6,5.); h=R.uniform(5,20)*(1.25-.55*math.exp(-(x/26)**2)); box(x-ww/2,x+ww/2,y,y+4,-1,h,cm[int(R.choice(3,p=[.5,.36,.14]))])
    for a in np.arange(x-ww/2+.5,x+ww/2-.3,.75):
        for z in np.arange(1,h-.5,1.05):
            if R.random()<.30: o=len(V); V+=[(a-.17,y-.1,z),(a+.17,y-.1,z),(a+.17,y-.1,z+.45),(a-.17,y-.1,z+.45)]; F.append((o,o+1,o+2,o+3))
mesh(V,F,winm)
disc=base(1,0,0,(255,176,92),3.2)[0]; bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=15); su=bpy.context.object; su.data.materials.append(disc); su.visible_shadow=False; su.visible_diffuse=False
SUN=sun((.62,.62,-.42),0,(255,206,158),2.); MOON=sun((-.5,.75,-.62),.55,(150,180,255),3.); RIM=sun((-.45,-.8,-.30),0,(255,170,110),4.)
fl=[spot((-9,-14,9),(1,1,7),5200,60,(255,226,190),.6,.5),spot((10,-16,2),(2,0,-1),2600,70,(255,214,170),.7,.5)]; U1=area((-9,-13,-6),(0,0,-14),3600,7,(255,226,196)); U2=area((9,-10,-24),(0,0,-15),1500,6,(255,86,50)); U3=area((0,-17,-2),(0,0,-7),0,10,(255,232,208)); FILL=area((0,-34,14),(0,0,11),0,16,(255,236,220))
EMN=[(n_,n_.inputs[1].default_value) for m_ in bpy.data.materials if m_.node_tree for n_ in m_.node_tree.nodes if n_.type=='EMISSION']; bs=lambda m_: m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
mix=lambda a,b,k: tuple(a[i]*(1-k)+b[i]*k for i in range(len(a)))
def env(t):
    d=sm(t,206,300); m_=sm(t,300,365)                                                     # night -> first light -> morning
    for e,(p,a),(p2,b),(p3,c) in zip(WR,S_N,S_D,S_M): e.position=p; e.color=mix(mix(lin(a),lin(b),d),lin(c),m_*.62)
    WN['Background'].inputs[1].default_value=.75+.35*d+.35*m_; fc=mix(mix(lin((40,58,104)),lin((255,176,128)),d),lin((255,212,168)),m_)
    for n_,s in EMN: n_.inputs[0].default_value=fc; n_.inputs[1].default_value=s*(.30+.62*d+.18*m_)
    SUN.data.energy=3.6*sm(t,262,345); RIM.data.energy=2.2*sm(t,240,320); MOON.data.energy=2.6*(1-d); FILL.data.energy=5200*sm(t,215,330); bs(starm).default_value=4*(1-sm(t,205,270)); bs(winm).default_value=2.4*(1-sm(t,250,330)); stars.hide_render=t>270
    for l,e in zip(fl,(15000,9000)): l.data.energy=e*(1-sm(t,60,120))*(t<200)
    k=.35+.65*sm(t,14,58); U1.data.energy=2900*k*(1-.35*sm(t,190,240)); U2.data.energy=1700*k; U3.data.energy=2600*k; su.location=(-9+7*sm(t,232,318),170,-6+42*sm(t,226,322)); su.hide_render=not 226<t<356; k=sm(t,232,288); bs(disc).default_value=.22+2.98*k**1.5; disc.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=mix(lin((255,92,58)),lin((255,176,92)),k)
def act(t):
    env(t); z=1.-17.*sm(t,-14,50) if t<50 else -16.+26.*sm(t,50,86); au.location=(0,-.05,z); au.rotation_euler=(0,0,-t*.30); dig(max(ZB,min(1.-17.*sm(t,-14,50),0))+.1); kl.location=(0,-.05,z+5.6); kl.scale=(1,1,max(15.5-(z+5.6),.01)); deb(t,min(z,0),1-sm(t,44,54)); rig.location.x=w/2-.62+.02*math.sin(t*1.9)*(t<52)
    for o in [rig,kl,au,*au.children_recursive]: o.hide_render=t>=170
    q=ZB+.15+22*(1-eo(t,62,LAND)); cage.location=(0,0,q)
    for o in cage.children_recursive: o.hide_render=not 60<t<BREAK
    p=math.exp(-((t-LAND-4)/9)**2); up=colz(t); seed.location=(0,-1.34,q+1.7); seed.hide_render=not 60<t<BREAK; seed.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(1.05+.9*p); seedl.location=(0,-3.,q+1.7); seedl.data.energy=(130+520*p)*sm(t,60,80)*(1-sm(t,LAND+40,LAND+90))
    col.hide_render=t<LAND+4; col.scale=(1,1,max(up,.01)); roots.at(t); tree.at(t); tree.o.hide_render=t<BREAK-12; red.at(t); num.at(t); h=roots.head(t)
    for i,o in enumerate(tips): k=sm(h[i],0,.06)*(1-sm(h[i],.86,1)); o.hide_render=bool(k<=.01); o.location=roots.tip[i]; s=(.20,.13,.09)[RT[i][4]]*k; o.scale=(s,s,s)
    for o,b in hoops: k=back(t,b,b+14,1.4); o.hide_render=t<b; o.scale=(k,k,1)
    for o,x,y,z,b,v,a,s in fall:
        u=(t-b)/30; o.hide_render=bool(u<0); 
        if u>=0: o.location=(x+.5*math.sin(u*2.1+a)+u*.5,y+.3*math.cos(u*1.7+a),max(z-v*u,.12 if y>0 else -30)); o.rotation_euler=(u*2.3+a,u*1.7,a+u); s*=min(u*4,1); o.scale=(s,s,s)
    for o,a,vr,vz,s,b in brk:
        u=(t-BREAK+4-b)/30; o.hide_render=not bool(0<u<1.6)
        if 0<u<1.6: o.location=(vr*u*math.cos(a)+.9*math.cos(a),-abs(vr*u*math.sin(a))-.9*abs(math.sin(a)),.2+vz*u-7*u*u); q_=s*min(1,(1.6-u)*4); o.scale=(q_,q_*.8,q_); o.rotation_euler=(u*5,u*4+a,a)
cam([(0,(5.0,-26.5,6.8,1.7,0,6.8,40)),(34,(3.6,-24,-1.4,.9,0,-3.4,40)),(72,(1.8,-18.5,-11.5,.3,0,-12.4,40)),(LAND,(.9,-15.5,-14.2,0,0,-14.2,40)),(158,(-1.0,-23.5,-14.6,0,0,-14.4,40)),(192,(-1.8,-24,-5.4,0,0,-3.6,40)),(BREAK,(-1.9,-23.5,1.0,0,0,3.4,40)),(262,(-1.4,-27.5,5.2,0,0,8.0,40)),(BLOOM,(-.6,-31.5,8.4,0,0,10.3,40)),(380,(.2,-33.2,9.0,0,0,10.9,40)),(450,(.8,-33.8,9.2,0,0,10.9,40))]); camup=world.ups[-1]
os.makedirs(out,exist_ok=True)
for f in FR:
    p=f'{out}/{f:04d}.png'
    if os.path.exists(p): continue
    t0=time.time(); act(f); camup(f); t1=time.time(); tmp=f'{out}/.t{os.getpid()}.png'; render(tmp,sc,spp,th,exp=-.2); os.replace(tmp,p); print('FRAME',f,round(time.time()-t0,1),'setup',round(t1-t0,1),flush=True)
