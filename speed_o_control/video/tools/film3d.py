"""Animated 3D scenes. film3d.py SCENE OUTDIR scale spp frames(a:b:step or list) [threads]   (finished frames are kept)
SCENES: remote (0-179 open, 200-219 / 220-239 / 240-259 key inserts, 300-419 stop/start), light (372-419), products, units, world, growth, people, hero"""
import sys, os, math, json, random; sys.path.insert(0,'video/tools')
from lib import *
from mathutils import Matrix, Euler
from PIL import Image, ImageDraw, ImageFont
name,OUT,SC,SPP,FR=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; TH=int(sys.argv[6]) if len(sys.argv)>6 else 1
FR=[int(v) for v in FR.split(',')] if ':' not in FR else list(range(*[int(v) for v in FR.split(':')])); random.seed(7); s=reset(); GOLD=(1,.72,.36); RED=(1,.10,.08)
cl=lambda x,a=0.,b=1.: max(a,min(b,x))
def sm(f,a,b): x=cl((f-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
def eo(f,a,b,p=3): return 1-(1-cl((f-a)/(b-a)))**p
def lp(a,b,k): return a+(b-a)*k
def path(f,ks):
    """smooth camera path through (frame, pos, target, lens, fstop, focus) keys, eased between stops with Catmull-Rom values"""
    n=len(ks); i=next((i for i in range(n-1) if f<=ks[i+1][0]),n-2); a,b=ks[i],ks[i+1]; t=cl((f-a[0])/(b[0]-a[0])); out=[]
    flat=lambda k: [*k[1],*k[2],k[3],math.log(k[4]),*(k[5] if len(k)>5 else k[2])]
    P=[flat(ks[max(i-1,0)]),flat(a),flat(b),flat(ks[min(i+2,n-1)])]; T=[ks[max(i-1,0)][0],a[0],b[0],ks[min(i+2,n-1)][0]]; h=b[0]-a[0]
    for q in range(len(P[0])):
        m0=0 if i==0 else (P[2][q]-P[0][q])/(T[2]-T[0])*h; m1=0 if i==n-2 else (P[3][q]-P[1][q])/(T[3]-T[1])*h
        out.append((2*t**3-3*t*t+1)*P[1][q]+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*P[2][q]+(t**3-t*t)*m1)
    return out
CAM=camera((0,-10,5),(0,0,0),40,2,(0,0,0))
def shoot(v,roll=0):
    loc,to,foc=Vector(v[:3]),Vector(v[3:6]),Vector(v[8:11]); CAM.location=loc; CAM.rotation_euler=((to-loc).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); CAM.data.lens=v[6]; CAM.data.dof.aperture_fstop=math.exp(v[7]); CAM.data.dof.focus_distance=max(.05,(foc-loc).dot((to-loc).normalized()))
def em(o,v): 
    for m in (o.data.materials if hasattr(o,'data') else [o]): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
def bg(v): s.world.node_tree.nodes['Background'].inputs[1].default_value=v
def dark(rough=.18):
    bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.object.data.materials.append(mat((34,5,8),rough,spec=.5)); world((.10,.012,.016),.35)
def dots(pts,r,m,parent=None,seg=8):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=seg,ring_count=5); b=bpy.context.object; b.data.materials.append(m); me=bpy.data.meshes.new('v'); me.from_pydata(pts,[],[]); q=link(bpy.data.objects.new('v',me),parent); q.instance_type='VERTS'; b.parent=q; return b

if name in('remote','light','hero'):
    LT=name!='remote'
    if name=='hero': world((1,.97,.93),.75)
    elif LT: bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.object.data.materials.append(mat((236,236,240),.22)); world((1,.97,.93),.75)
    else: dark(.12)
    r=remote(press={}); r.location=(0,0,1.3); RZ=math.radians(6); r.rotation_euler=(0,0,RZ)
    Z0={k:[o.location.z+(.13 if isinstance(k,int) else 0) for o in v] for k,v in HD.items() if k!='panel'}
    L=lambda x,y,z=.9: tuple(Matrix.Rotation(RZ,3,'Z')@Vector((x,y,z))+Vector((0,0,1.3)))
    if LT: LI=[area((-9,8,12),(0,0,0),8,8,1500,(1,.96,.9)),area((9,-6,10),(0,0,0),6,6,500)]
    else: LI=[area((-9,7,7),(0,0,1),3,12,900,GOLD),area((10,5,6),(0,0,1),2,12,700,RED),area((0,14,9),(0,0,1),14,2,900,(1,.9,.8)),area((0,-8,14),(0,0,1),8,8,200)]
    E0=[l.data.energy for l in LI]
    def press(k,d):
        for o,z in zip(HD[k],Z0[k]): o.location.z=z-d
    def keyem(k,v): em(HD[k][0],max(v,1e-4)); em(HD[k][-1],max(v*1.3,1e-4))
    def push(f,at,hold=5,back=8): return eo(f,at-4,at,2)*(1-sm(f,at+hold,at+hold+back))
    HERO=(L(3.1,-14.0,9.0),L(-.28,1.35,.2),50,1.8,L(0,-2.6,.9))
    OPEN=[(0,L(-.9,1.1,6.2),L(-.15,4.05,.5),40,1.4,L(0,4.38,.5)),(44,L(.5,-.9,6.6),L(.05,2.9,.7),40,1.4,L(0,3.6,.7)),(98,*HERO),(146,L(2.4,-13.5,8.9),L(-.28,1.35,.2),50,1.8,L(0,-2.6,.9)),(179,L(-1.45,1.1,3.6),L(-1.5,2.84,.88),42,2.4,L(-1.5,2.8,.9))]
    def ins(k): x,y=KEYPOS[k]; sd=1 if x>0 else -1; return [(0,L(x+sd*2.6,y-4.6,3.9),L(x-.1*sd,y,.8),44,1.4,L(x,y,.9)),(19,L(x,y-1.5,3.3),L(x,y+.03,.88),42,2.4,L(x,y,.9))]
    SS=[(300,L(-3.6,-9.4,4.6),L(-.9,-3.6,.9),46,1.2,L(-1.5,-3.9,1.2)),(330,L(-2.0,-9.2,4.9),L(-.7,-3.6,.8),46,1.2,L(-1.3,-3.9,1.2)),(365,L(1.9,-8.4,4.7),L(1.2,-3.6,.8),46,1.2,L(1.5,-3.9,1.0)),(419,L(3.0,-13.4,9.2),L(.35,-1.3,.2),42,1.6,L(1.4,-3.9,.9))]
    def draw(f):
        if name=='hero': shoot(path(419,SS)); [keyem(i,.08) for i in range(6)]; [press(i,0) for i in range(6)]; press('stop',.26*push(419,322,400)); press('start',.20*push(419,372,400)); em(HD['panel'],.3); keyem('stop',.05); keyem('start',1.5); return
        if f<200:
            shoot(path(f,OPEN)); a=eo(f,4,40); em(HD['panel'],lp(.02,1.0,sm(f,8,26))); P=lp(.05,1,sm(f,20,96))
            for i in range(6): t=45+i*7.5; keyem(i,(.62+.5*math.exp(-max(f-t,0)/7))*(f>=t)*(1 if i or f<150 else lp(1,1.35,sm(f,150,170))))
            for l,e in zip(LI,E0): l.data.energy=e*P
            bg(.35*P); keyem('stop',.4*sm(f,88,98)); keyem('start',.6*sm(f,94,104)); [press(i,.19*push(f,172,20) if i==0 else 0) for i in range(6)]
        elif f<300:
            k={0:2,1:3,2:5}[(f-200)//20]; g=(f-200)%20; shoot(path(g,ins(k)))
            for i in range(6): keyem(i,.55 if i!=k else lp(.6,1.1,sm(g,4,14)))
            keyem('stop',.35); keyem('start',.5); em(HD['panel'],.8); [press(i,0) for i in range(6)]; press(k,.19*push(g,11,20)); bg(.35)
            for l,e in zip(LI,E0): l.data.energy=e
        else:
            shoot(path(f,SS)); off=1-sm(f,322,328); P=lp(.035,1,off) if not LT else 1; [press(i,0) for i in range(6)]
            for i in range(6): keyem(i,.55*(1-(f>=322+i*.7)) if not LT else .08)
            press('stop',.26*push(f,322,400)); press('start',.20*push(f,372,400)); em(HD['panel'],.8*off if not LT else .3); keyem('stop',.45*off if not LT else .05)
            pu=.5+.5*math.sin((f-343)/30*2*math.pi*1.0-math.pi/2); keyem('start',(.5*off+sm(f,342,350)*(.25+.75*pu)*(f<372)+(f>=372)*1.9) if not LT else 1.5)
            for l,e in zip(LI,E0): l.data.energy=e*P
            bg(.35*P if not LT else .75)
elif name=='products':
    dark(.10); ST=mat((104,14,22),.24,.3,spec=.5); cols,rows,dx,dy,dz=8,10,1.32,1.15,1.02; IT=[]; LTS=[]
    for r in range(rows):
        y=r*dy; h=.35+r*dz; box((0,y+.5+(rows-r)*dy/2,h-.5*dz),(cols*dx+1.2,dy+(rows-r)*dy,dz),ST); m=mat((255,168,60),.4,em=2.6); LTS.append(m); box((0,y-.09,h-.05),(cols*dx+1.2,.03,.045),m)
        for c in range(cols):
            p=f'.work/p80/{r*cols+c:02d}.png'; w,H_=Image.open(p).size; k=min(1.27/w,.97/H_); w,H_=w*k,H_*k; o=decal(p,w,H_,((c-(cols-1)/2)*dx,y+.42,h+H_/2+.005),em=.78,rot=(math.pi/2,0,0)); o.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); IT.append((o,r,c,h,H_/2))
    M80=mat((250,176,12),.3,.2,em=.25); t80=text3d('80',3.5,.7,M80,(0,-2.2,.02),bev=.05)
    area((-11,-4,17),(0,4,4),6,10,2600,GOLD); area((12,-2,12),(0,4,4),4,12,1000,RED); area((0,-13,9),(0,2,3),9,5,1100)
    CP=[(0,(-3.4,-5.6,2.5),(-1.4,1.2,1.15),40,2.0),(45,(1.0,-6.8,4.6),(.5,2.2,2.9),40,2.4),(110,(.3,-14.2,9.7),(0,2.4,3.62),41,4.0),(179,(-.5,-15.1,10.2),(0,2.4,3.6),41,4.0)]
    def draw(f):
        shoot(path(f,CP))
        for r,m in enumerate(LTS): em(m,2.6*sm(f,r*6-9,r*6-1)+.03)
        for o,r,c,h,hh in IT:
            t=r*6-5+c*1.3; k=eo(f,t,t+13,3); k=max(k,.001); o.scale=(k,k,k); o.location.z=h+hh*k+.005+.5*(1-k)
        k=eo(f,84,104,4); t80.location.z=lp(-3.6,.02,k); em(M80,.25)
elif name=='units':
    dark(.25); nx,ny=125,200; PK=[20,57,18,3,54,28,4,21,43,22,16,48,0,59,38,30,29,45,61,74,11,13,25,60,6,40,33,24,68,41,69,52,62,47,8,65]; T=math.radians(16); assert len(set(PK))==36
    PM=[]; POS={k:[] for k in PK}; rg=random.Random(11); first={(62,0):20,(61,0):57,(63,0):18,(62,1):28,(61,1):3,(63,1):54,(60,0):22,(64,0):4,(62,2):21,(61,2):43,(63,2):16,(60,1):48,(64,1):60}
    for bj in range(0,ny+6,6):
        for bi in range(0,nx+6,6):
            q=PK[:]; rg.shuffle(q)
            for z in range(36):
                i,j=bi+z%6,bj+z//6
                if i<nx and j<ny: POS[first.get((i,j),q[z])].append(((i-(nx-1)/2)*.98,j*1.36,.012))
    assert sum(map(len,POS.values()))==25000
    for k,V in POS.items():
        p=f'.work/p80/{k:02d}.png'; w,h=Image.open(p).size; m=min(.88/w,.80/h); w,h=w*m,h*m; o=decal(p,w,h,(0,0,0),em=.80,rot=(math.pi/2-T,0,0)); o.data.transform(Matrix.Translation((0,h/2,0))); o.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
        PM.append(o.active_material)
        for l in list(o.active_material.node_tree.links):
            if l.to_socket.name=='Base Color': o.active_material.node_tree.links.remove(l)
        me=bpy.data.meshes.new('g'); me.from_pydata(V,[],[]); g=link(bpy.data.objects.new('g',me)); g.instance_type='VERTS'; o.parent=g
    ln=mat((255,168,60),.4,em=1.5); [box((0,j*1.36-.10,.012),(124,.022,.02),ln) for j in range(60)]
    MT=mat((250,176,12),.3,.2,em=.22); t=text3d('25,000+',3.75,.7,MT,(0,11.5,.25),bev=.04)
    area((-16,20,16),(0,14,0),14,14,5200,GOLD); area((18,6,10),(0,8,0),6,16,500,RED); area((0,-6,10),(0,5,0),10,6,700); area((0,120,26),(0,40,0),160,20,60000,(1,.5,.3))
    CP=[(0,(.75,-1.75,1.05),(.02,.25,.36),40,2.0,(0,.1,.35)),(40,(.3,-2.8,1.9),(0,3.4,.6),40,2.4,(0,2.2,.3)),(95,(0,-5.2,4.4),(0,9.2,1.45),40,2.8,(0,10,1)),(149,(-.2,-5.9,5.0),(0,9.2,1.35),40,3.2,(0,10,1))]
    def draw(f):
        shoot(path(f,CP)); q=sm(f,44,74); [em(m,lp(.80,.30,q)) for m in PM]; em(ln,lp(1.5,.45,q)); em(MT,lp(.22,.62,q)); t.location.z=lp(-4.4,.78,eo(f,42,72,4))
elif name=='world':
    world((.06,.008,.012),.5); R=5.0; C=Vector((0,0,5.2)); gj=json.load(open(A('.work/land.json'))); G=link(bpy.data.objects.new('globe',None)); G.location=C
    def sph(lon,lat,r=R): lo,la=math.radians(lon),math.radians(lat); return Vector((r*math.cos(la)*math.sin(lo),-r*math.cos(la)*math.cos(lo),r*math.sin(la)))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R*.985,location=C,segments=128,ring_count=64); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat((44,5,9),.32,spec=.5))
    ML={}
    for k,v in gj.items(): m=mat((170,44,24),.4,em=.25); ML[k]=m; dots([sph(*q) for q in v],.047 if k=='land' else .052,m,G)
    n=sph(79,22).normalized(); WV=[]
    for i in range(5):
        m=mat((255,206,90),.3,em=1); bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.013,major_segments=180,minor_segments=8); t=bpy.context.object; t.parent=G; t.rotation_euler=n.to_track_quat('Z','Y').to_euler(); t.data.materials.append(m); WV.append((t,m))
    r=remote(lit=range(6),glow=.35,start_em=.9,panel_em=.7); r.parent=G; r.scale=(.135,)*3; r.location=n*(R+.42); r.rotation_euler=(math.radians(74),0,math.radians(79)); SM=HD['start']
    area((-9,-6,14),(0,0,5),6,6,1500,GOLD); area((10,5,7),(0,0,5),2,12,2200,RED); area((-10,5,3),(0,0,5),2,12,900,(1,.5,.2)); area((2,-14,6),(0,0,5),7,7,420)
    ON=dict(india=12,sea=57,me=102,africa=147,weur=192,brazil=237,usa=282); a0,b0=lin((170,44,24)),lin((255,150,30))
    LO=[(0,80),(80,74),(145,38),(208,8),(262,-54),(329,-82)]
    CP=[(0,(1.0,-9.2,8.6),(0,0,6.3),40,2.4,(.2,-4.4,7)),(75,(.6,-14.2,8.0),(0,0,4.6),40,6),(329,(-.6,-15.6,7.0),(0,0,4.5),40,8)]
    def draw(f):
        shoot(path(f,CP)); lo=path(f,[(k,(v,0,0),(0,0,0),1,1) for k,v in LO])[0]; G.rotation_euler=(Matrix.Rotation(math.radians(13),3,'X')@Matrix.Rotation(-math.radians(lo),3,'Z')).to_euler()
        for k,t in ON.items():
            q=sm(f,t,t+8); I=ML[k].node_tree.nodes['Principled BSDF'].inputs; c=[lp(x,y,q) for x,y in zip(a0,b0)]; I['Base Color'].default_value=c; I['Emission Color'].default_value=c; I['Emission Strength'].default_value=.25+q*.9+1.6*q*math.exp(-max(f-t-4,0)/14)
        for i,(t,m) in enumerate(WV):
            ph=(f/150+i/5)%1.0; a=ph*2.6; t.scale=(max(R*1.02*math.sin(a),.001),)*2+(R*1.02,); t.location=n*R*1.02*math.cos(a); em(m,3.4*(1-ph)**1.3*sm(f,4,14)); t.hide_render=ph<.05 or ph>.97
elif name=='growth':
    world((.10,.012,.016),.35); root=link(bpy.data.objects.new('root',None)); n0=len(s.collection.objects); BL=mat((16,14,15),.45); ob=lambda o:o
    slab(rrect(8.8,3.2,.22),-.45,.45,.07,BL); o=s.collection.objects[-1]; o.rotation_euler=(math.pi/2,0,0); o.location=(0,0,4.6); box((0,-.45,4.6),(8.35,.04,2.75),mat((9,4,5),.2))
    gx,gy=78,23; f_=ImageFont.truetype(A('assets/fonts/Montserrat-700.ttf'),25); p=8.1/gx; led=lambda i,j:((i-(gx-1)/2)*p,-.485,4.6-(j-(gy-1)/2)*p)
    def lit(t):
        im=Image.new('L',(gx,gy)); d=ImageDraw.Draw(im)
        for q,c in enumerate(t): d.text((gx/2+(q-1.5)*17.5,gy/2+.5),c,font=f_,fill=255,anchor='mm')
        return [led(i,j) for j in range(gy) for i in range(gx) if im.getpixel((i,j))>105]
    dots([led(i,j) for j in range(gy) for i in range(gx)],p*.38,mat((60,10,10),.4),seg=8); ML=mat((255,26,14),.3,em=7); LB=dots(lit('1982'),p*.42,ML,seg=10).parent
    year=lambda f: 1982+int(round(44*(lambda x: x*x*(3-2*x))(cl((f-8)/42))))
    SV=mat((150,152,158),.3,metal=1); YL=mat((250,184,14),.35,.2); DK=mat((26,26,28),.4,.1)
    def cyl(a,b,r,m): a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=(b-a).length,location=(a+b)/2,vertices=32); q=bpy.context.object; q.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); q.data.materials.append(m); bpy.ops.object.shade_smooth(); return q
    for sd in(-1,1): cyl((sd*3.4,0,6.25),(sd*.12,0,8.28),.05,SV); box((sd*3.4,0,6.2),(.35,.35,.2),SV); bpy.ops.mesh.primitive_torus_add(location=(sd*3.4,0,6.36),rotation=(math.pi/2,0,0),major_radius=.14,minor_radius=.04); bpy.context.object.data.materials.append(SV)
    # hook and two-plate block with sheaves
    cu=bpy.data.curves.new('h','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.15; cu.bevel_resolution=6; cu.materials.append(SV); sp=cu.splines.new('NURBS'); P=[(0,9.35),(0,9.1),(.02,8.95),(.36,8.78),(.42,8.40),(.10,8.10),(-.32,8.18),(-.44,8.50)]; sp.points.add(len(P)-1); sp.use_endpoint_u=True
    for q,(x,z) in zip(sp.points,P): q.co=(x,0,z,1); q.radius=1 if z<9.0 else .8
    sp.points[-1].radius=.35; link(bpy.data.objects.new('h',cu)); cyl((0,0,9.15),(0,0,9.45),.26,DK)
    for y in(-.36,.36): slab(rrect(1.75,1.9,.5,1.12),-.06,.06,.03,YL); q=s.collection.objects[-1]; q.rotation_euler=(math.pi/2,0,0); q.location=(0,y,10.25)
    for x in(-.36,.36): cyl((x,-.28,10.55),(x,-.08,10.55),.62,DK); cyl((x,.08,10.55),(x,.28,10.55),.62,DK)
    cyl((0,-.46,10.55),(0,.46,10.55),.16,SV); cyl((-.55,-.46,9.75),(-.55,.46,9.75),.07,SV); cyl((.55,-.46,9.75),(.55,.46,9.75),.07,SV)
    for x in(-.96,-.28,.28,.96): cyl((x*.98,0,10.6),(x*.98,0,40),.045,SV)
    for q in list(s.collection.objects)[n0:]:
        if q.parent is None and q!=CAM: q.parent=root
    area((-9,-3,11),(0,0,5),4,10,900,GOLD); area((9,4,8),(0,0,5),2,12,900,RED); area((0,-10,3),(0,0,6),8,3,220); area((-3,-9,12),(0,0,10),3,3,260)
    CP=[(0,(4.6,-14.8,2.6),(0,0,5.0),40,2.4,(0,-.5,4.6)),(119,(2.2,-16.6,3.2),(0,0,5.0),40,2.4,(0,-.5,4.6))]
    def draw(f):
        shoot(path(f,CP)); root.location.z=lp(-11.5,0,eo(f,0,44,3)); w=math.exp(-max(f-14,0)/34)*math.sin(f/9)*.02; root.rotation_euler=(0,w,w*2.5)
        LB.data.clear_geometry(); LB.data.from_pydata(lit(str(year(f))),[],[]); LB.data.update(); em(ML,5.5+9*(math.exp(-(f-50)/7) if f>=50 else 0))
elif name=='people':
    dark(.2); KG=mat((14,14,16),.22,.18); P=2.75; pics=iter('abecdfgkhlijbeafch'); slab(rrect(60,60,1),-.6,.1,.1,mat((244,172,10),.36,.12)); KS=[]
    lay={(1,0):('k5',(250,186,26)),(0,2):('k4',(128,4,12)),(1,4):('k6',(250,186,26))}; skip={(i+1,j) for i,j in lay}
    for j in range(-3,8):
        for i in range(-3,7):
            if (i,j) in skip: continue
            x,y=(i-1.5)*P,(2.5-j)*P
            if (i,j) in lay:
                n,c=lay[(i,j)]; x+=P/2; slab(rrect(2*P-.22,P-.2,.6),0,.62,.13,KG,(x,y)); m=mat(c,.3,.1,em=.3); a=slab(rrect(2*P-.6,P-.56,.45),.5,.74,.05,m,(x,y)); b=decal(f'.work/tex/{n}w.png',2*P-.7,(2*P-.7)*400/1000,(x,y,.747),em=.5); KS.append((a,b,x,y,m,b.active_material,.3,.5))
            else:
                k=next(pics,None) if -1<=i<5 and -1<=j<6 and (i+j)%2==0 else None; slab(rrect(P-.2,P-.2,.6),0,.62,.13,KG,(x,y))
                if k: a=slab(rrect(P-.56,P-.56,.42),.5,.70,.05,mat((20,20,22),.3),(x,y)); b=decal(f'.work/ev/{k}r.png',P-.62,P-.62,(x,y,.708),em=.62,rough=.2); KS.append((a,b,x,y,None,b.active_material,0,.62))
                else: a=slab(rrect(P-.56,P-.56,.42),.5,.74,.05,mat((128,4,12) if i%2 else (250,186,26),.3,.1),(x,y)); KS.append((a,None,x,y,None,None,0,0))
    ZS=[(a.location.z+.13,b.location.z+.13 if b else 0) for a,b,*_ in KS]
    area((-9,9,10),(0,0,0),5,10,1300,GOLD); area((10,-3,8),(0,0,0),3,10,420,RED); area((0,-4,16),(0,0,0),10,10,620)
    ky=lambda j:(2.5-j)*P; kx=lambda i:(i-1)*P
    CP=[(0,(kx(1)+2.4,ky(0)-5.0,7.0),(kx(1),ky(0)-.2,.6),40,1.6),(42,(kx(1)+1.2,ky(0)-5.8,7.2),(kx(1)-.2,ky(0)-.5,.6),40,1.6),(86,(kx(0)+1.4,ky(2)-5.8,7.2),(kx(0)+.2,ky(2)-.4,.6),40,1.6),(130,(kx(1)+.8,ky(4)-5.8,7.6),(kx(1)-.2,ky(4)-.2,.6),40,1.6),(179,(1.4,-7.4,18.2),(.1,.6,0),40,2.4)]
    def draw(f):
        shoot(path(f,CP))
        for (a,b,x,y,m,dm,e1,e2),(za,zb) in zip(KS,ZS):
            u=0
            for t,cx,cy in((10,kx(1),ky(0)),(74,kx(0),ky(2)),(118,kx(1),ky(4))):
                q=f-t-math.hypot(x-cx,y-cy)*1.7; u+=math.sin(math.pi*cl(q/11))*.15*math.exp(-math.hypot(x-cx,y-cy)/7) if 0<q<11 else 0
            a.location.z=za-u
            if b: b.location.z=zb-u; em(dm,e2*(1+u*2))
s.render.engine='CYCLES'; c=s.cycles; c.samples=SPP; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=8; c.sample_clamp_indirect=3; c.sample_clamp_direct=12; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.5
if SPP<=32: c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
s.render.threads_mode='FIXED'; s.render.threads=TH; s.render.use_persistent_data=True; s.view_settings.view_transform='Standard'; s.render.film_transparent=True; s.render.resolution_x=1080; s.render.resolution_y=1350; s.render.resolution_percentage=int(SC*100); s.render.image_settings.color_mode='RGBA'; s.render.image_settings.compression=10
if name=='hero':
    bpy.ops.mesh.primitive_plane_add(size=60); q=bpy.context.object; q.is_shadow_catcher=True
PATCH=os.environ.get('PATCH')
def patchbox():
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); x,y=KEYPOS[int(PATCH)]; root=HD[int(PATCH)][0].parent; Q=[wc(s,CAM,root.matrix_world@Vector((x+a*1.42,y+b*1.06,z))) for a in(-1,1) for b in(-1,1) for z in(.3,1.05)]
    if min(q.z for q in Q)<.3: return (0,1,0,1)
    x0,x1,y0,y1=min(q.x for q in Q),max(q.x for q in Q),min(q.y for q in Q),max(q.y for q in Q); mx,my=.03+.08*(x1-x0),.03+.08*(y1-y0); return max(x0-mx,0),min(x1+mx,1),max(y0-my,0),min(y1+my,1)
os.makedirs(OUT,exist_ok=True); tmp=f'{OUT}/.t{os.getpid()}.png'
for f in FR:
    o_=f'{OUT}/{f:04d}.png'
    if os.path.exists(o_): continue
    draw(f)
    if PATCH:
        x0,x1,y0,y1=patchbox()
        if x1-x0<.01 or y1-y0<.01: open(o_[:-4]+'.skip','w').write('off screen'); continue
        s.render.use_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,y0,y1; open(o_[:-4]+'.box','w').write(f'{x0} {x1} {y0} {y1}')
    s.render.filepath=A(tmp); bpy.ops.render.render(write_still=True); os.replace(tmp,o_)
print('DONE',name)
