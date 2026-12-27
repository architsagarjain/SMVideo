"""Key frames: python kf.py NAME OUT scale spp [threads]"""
import sys,os; sys.path.insert(0,'tools')
from kit import *
import kit; name,out,sc,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); th=int(sys.argv[5]) if len(sys.argv)>5 else 1
reset(); random.seed(4); X=dict(exp=-.35); T='.work/tex/'
def cutface(m,x0,x1,zb,hole=None,amp=.35):
    """The sliced earth: a rough vertical face at y=0, optionally with a half-round bore (x, r, depth)."""
    from mathutils import noise as N
    def f(u,v):
        x=(x0+x1)/2+u; z=zb/2+v; y=N.fractal(Vector((x*.35,z*.35,3)),1.,2.,5)*amp
        if hole and abs(x-hole[0])<hole[1] and z>hole[2]: y=max(y,0)+math.sqrt(max(hole[1]**2-(x-hole[0])**2,0))*1.25
        if z>-.4: y+=max(0,(z+.4))*.6
        return (x,y,min(z,0))
    n=int((x1-x0)*7); return grid(x1-x0,-zb,min(n,520),min(int(-zb*7),420),f,m)
def ground(m,x0,x1,y1,amp=.25):
    from mathutils import noise as N
    return grid(x1-x0,y1,240,160,lambda u,v:((x0+x1)/2+u,y1/2+v,N.fractal(Vector((u*.22,v*.22,9)),1.,2.,5)*amp*min(1,(y1/2+v)/3)),m)
def auger(x,z0,z1,r=.75,L=4.6):
    s=steel((168,162,152),.3); kb=steel((150,120,84),.4); cyl(.30,z0+L-.3,z1,kb,x,0); cyl(.40,z0+L,z0+L+.7,s,x,0); cyl(.17,z0+.3,z0+L+.1,s,x,0); helix(.15,r,z0+.5,z0+L-.5,3.3,s,64,.09,x=x)
    cyl(.02,z0-.1,z0+.4,s,x,0,24,r2=.17)
    for i in range(6): a=2.2*i; cyl(.03,z0+.12,z0+.62,flat((190,160,90),.3,0,1),x+math.cos(a)*r*.8,math.sin(a)*r*.8,10,r2=.11)
def rebar(x,y,r,z0,z1,m,n=12):
    for i in range(n): cyl(.045,z0,z1,m,x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),8)
    helix(r-.03,r+.03,z0,z1,(z1-z0)/.45,m,28,.05,x=x,y=y)
DAWN=[(0,(120,70,50)),(.49,(255,214,170)),(.505,(255,232,196)),(.54,(255,206,160)),(.62,(206,206,220)),(.78,(120,166,214)),(1,(66,118,184))]
sky_=lambda e=1.6: sky(DAWN,e)
if name=='open':                                        # their rig on the surface, the bore below it
    FOG.update(d=230,col=(255,214,170),p=1.6,e=1.4); m=soil(30,.8); cutface(m,-24,24,-34,(-3.4,1.05,-17.5)); FOG.update(d=60); ground(soil(3,.8),-80,80,120); FOG.update(d=150)
    im=bpy.data.images.load(A(T+'rig.png')); H=19.; w=H*im.size[0]/im.size[1]; pic(T+'rig.png',w,H,(-3.4+w/2-.85,1.1,H/2-.3),em=.55); auger(-3.4,-17,.3,.95,5.2)
    text('2026',18.6,flat((206,16,14),.35),(1.3,9,.1),1.6,.12,sp=.95); sky_(); sun((.45,.75,-.5),5.5,(255,214,170),1.); area((-12,-20,-8),(-3,0,-11),5200,7,(255,226,196)); spot((3,-9,-20),(-3.4,0,-14),5000,50,(255,72,48)); camera((3.4,-34,1.0),(1.0,0,3.6),34)
elif name=='bore':                                      # riding down with the auger
    FOG.update(d=70,col=(120,52,32),p=1.5,e=1.); m=soil(34,1.); cutface(m,-22,22,-40,(0,2.1,-24.8),.7); auger(0,-24,5,1.85,8.4); s=soil(34,1.2)
    for i in range(260):
        a=random.uniform(0,6.28); r=random.uniform(1.6,5.4)*(1 if i%3 else .6); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=random.uniform(.03,.2),location=(r*math.cos(a),-abs(r*math.sin(a))*.8-.4,-22.8+random.uniform(-1.2,3.8))); o=bpy.context.object; o.scale=(1,random.uniform(.6,1),random.uniform(.5,1)); o.data.materials.append(s)
    sky([(0,(60,34,26)),(.5,(120,84,66)),(1,(255,226,190))],1.); area((-9,-11,-12),(0,0,-19),9000,5,(255,230,200)); area((9,-9,-25),(0,0,-21),2600,4,(255,80,50)); area((0,-13,-10),(0,0,-19),3600,6,(255,244,230)); camera((3.6,-13.4,-15.4),(.1,0,-18.9),28,5.6,(0,-1.9,-19))
elif name=='piles':                                     # exactly 2,000 pile heads, 40 x 50, with their starter bars
    FOG.update(d=330,col=(255,214,172),p=1.5,e=1.5); c=concrete((236,230,222),.8); rs=steel((176,84,46),.5); g=3.3; grp=[cyl(.62,-2,1.15,c,0,0,28)]+[cyl(.05,1.1,2.9+.12*math.sin(k*2.1),rs,.44*math.cos(k*math.pi/4),.44*math.sin(k*math.pi/4),6) for k in range(8)]+[helix(.43,.49,1.1,2.6,3,rs,14,.05)]
    dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];M=[]
    for o in grp:
        me=o.evaluated_get(dg).to_mesh(); b0=len(V); V+=[tuple(o.matrix_basis@v.co) for v in me.vertices]; F+=[[a+b0 for a in f.vertices] for f in me.polygons]; M+=[0 if o is grp[0] else 1]*len(me.polygons)
    me=bpy.data.meshes.new('pile'); me.from_pydata(V,[],F); me.materials.append(c); me.materials.append(rs); me.polygons.foreach_set('material_index',M); me.shade_smooth()
    for o in grp: bpy.data.objects.remove(o)
    for i in range(40):
        for j in range(50): link(bpy.data.objects.new('p',me)).location=((i-19.5)*g,j*g,0)
    s=soil(4,1.); from mathutils import noise as N; grid(420,520,300,340,lambda u,v:(u,v+230,N.fractal(Vector((u*.3,v*.3,2)),1.,2.,5)*.34-.1),s); w_=flat((240,234,228),.6); r_=flat((206,34,28),.5)
    for k,(x,y,h) in enumerate(((-70,205,66),(-47,235,72),(-24,215,64),(34,225,70),(58,205,62))):
        for z in range(7): cyl(3.6-z*.17,z*h/7,(z+1)*h/7,r_ if z%2 else w_,x,y,40,r2=3.6-(z+1)*.17)
    sky_(1.7); sun((.55,.62,-.42),6.5,(255,206,150),1.); X['exp']=-.3; camera((3.2,-11,8.2),(-2.6,34,3.0),25)
elif name=='wall':                                      # the grab above, their sites cast into the panels
    FOG.update(d=170,col=(255,214,170),p=1.6,e=1.4); m=soil(34,.8); cutface(m,-34,34,-42,None,.35); FOG.update(d=60); ground(soil(3,.8),-80,80,120); FOG.update(d=170); c=concrete((226,222,214),.6); ph=['p_nabi','p_cage','p_under','p_metro','p_road','p_night','p_grab','p_deep','p_team']; k=0
    for j in range(3):
        for i in range(3):
            x=-8.0+i*5.9; z=-1.6-j*6.5-(1.9,.0,.95)[i]*.0; box(x-2.85,x+2.85,-1.3,1.4,z-6.38,z,c,.10); pic(f'{T}{ph[k]}.jpg',4.7,5.3,(x,-1.33,z-3.19),em=.12,alpha=False); k+=1
    im=bpy.data.images.load(A(T+'grab.png')); H=13.6; w=H*im.size[0]/im.size[1]; pic(T+'grab.png',w,H,(1.6,1.3,H/2-.5),em=.35); sky_(); sun((.45,.75,-.5),4.5,(255,214,170),1.); area((-16,-24,-6),(0,0,-10),7000,12,(255,236,214)); camera((-6.5,-28,-4.6),(-1.6,0,-1.5),28)
elif name=='road':                                      # a highway unrolls like a carpet to the horizon
    FOG.update(d=170,col=(255,206,160),p=1.4,e=1.6); gm,GT,gb=base(.9,.15); GP=pos(GT); GT.links.new(mul(GT,ramp(GT,noise(GT,GP,.10,6),[(.35,(92,112,54)),(.52,(132,140,70)),(.66,(186,142,92))]),ramp(GT,noise(GT,GP,3,8),[(.3,(150,150,150)),(.6,(255,255,255))])),gb.inputs['Base Color']); bump(GT,gb,noise(GT,GP,3,8),.8,.2); grass=fog(gm); from mathutils import noise as N; grid(260,300,320,360,lambda u,v:(u,v+135,N.fractal(Vector((u*.12,v*.12,2)),1.,2.,5)*.8-.55),grass)
    m,TT,b=base(.62,.35); PP=pos(TT); f=noise(TT,PP,14,3); TT.links.new(ramp(TT,f,[(.35,(26,26,30)),(.6,(52,52,58))]),b.inputs['Base Color']); bump(TT,b,f,.4,.03); fog(m); w=5.2
    def rd(u,v): y=v+60; return (u+9*math.sin(y*.028)*min(1,y/40) if y>0 else u,y,.12)
    L=[(x,y) for y in [i*.8-14 for i in range(260)] for x in(0,)]; cx=lambda y:9*math.sin(max(y,0)*.030)*min(1,max(y,0)/35)
    def strip(x0,x1,z,mm,seg=lambda i:True):
        V=[];F=[]
        for i,(q,y) in enumerate(L): V+=[(cx(y)+x0,y,z),(cx(y)+x1,y,z)]
        for i in range(len(L)-1):
            if seg(i): F.append((2*i,2*i+1,2*i+3,2*i+2))
        mesh(V,F,mm)
    strip(-w,w,.14,m); wh=flat((235,232,224),.5,.1); ye=flat((250,186,40),.5,.15); strip(-w+.35,-w+.6,.155,wh); strip(w-.6,w-.35,.155,wh); strip(-.14,.14,.155,ye,lambda i:i%8<4)
    st=base(.6,.3,0,(240,238,230))[0]; root=link(bpy.data.objects.new('ms',None)); pts=[(-1,0),(1,0),(1,2.1)]+[(math.cos(math.pi*i/24),2.1+math.sin(math.pi*i/24)) for i in range(25)]+[(-1,2.1)]
    def ms(pp,m,y0,y1): n=len(pp); mesh([(x,y0,z) for x,z in pp]+[(x,y1,z) for x,z in pp],[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,p=root)
    ms([(-1,0),(1,0),(1,2.1),(-1,2.1)],st,-.28,.28); ms([(1,2.1)]+[(math.cos(math.pi*i/24),2.1+math.sin(math.pi*i/24)) for i in range(25)]+[(-1,2.1)],base(.5,.3,0,(250,178,16))[0],-.285,.285); bk=base(.6,.2,0,(16,16,18))[0]
    text('NH 316',.46,bk,(0,-.29,2.26),.004,0,p=root); text('PURI',.62,bk,(0,-.30,1.24),.004,0,p=root); text('ODISHA',.34,bk,(0,-.30,.66),.004,0,p=root); root.location=(-3.6,-5.2,.05); root.rotation_euler=(0,.0,math.radians(-14)); root.scale=(1.25,)*3
    sky_(1.7); sun((.35,-.9,-.26),7.,(255,206,150),1.); area((-7,-16,7),(-3,-5,2),2600,6,(255,244,230)); camera((.6,-15.5,2.7),(-.4,20,3.2),27)
elif name=='end':                                       # 2027 cast in concrete, holding up the city
    FOG.update(d=190,col=(255,214,170),p=1.6,e=1.5); m=soil(32,.75); cutface(m,-34,34,-44,None,.45); FOG.update(d=90); ground(soil(3,.8),-90,90,150); FOG.update(d=190); c=concrete((240,236,228),.7)
    text('2027',13.6,c,(0,-1.9,-13.6),1.9,.16,sp=.95); box(-19,19,-3.9,2.6,-3.55,-1.1,c,.12)
    for x in [i*2.08-13.52 for i in range(14)]: cyl(.62,-46,-13.4,c,x*1.16,-1.7,36)
    random.seed(11); FOG.update(d=150,e=1.5)
    for i in range(34):
        x=random.uniform(-46,46); y=random.uniform(18,78); h=random.uniform(9,24)*(1.3 if abs(x)>9 else .8); w=random.uniform(3.4,6.4); mm,TT,b=base(.25,.6); PP=pos(TT); v=TT.nodes.new('ShaderNodeTexBrick'); I=v.inputs; I['Scale'].default_value=1.; I['Brick Width'].default_value=.9; I['Row Height'].default_value=1.05; I['Mortar Size'].default_value=.13; I['Color1'].default_value=lin((96,122,150)); I['Color2'].default_value=lin((150,170,190)); I['Mortar'].default_value=lin(random.choice([(232,226,218),(214,206,198),(196,88,66)])); v.offset=0; mp=TT.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); TT.links.new(PP,mp.inputs[0]); TT.links.new(mp.outputs[0],v.inputs[0]); TT.links.new(v.outputs[0],b.inputs['Base Color']); fog(mm); box(x-w/2,x+w/2,y,y+w,-.5,h,mm)
    FOG.update(d=190); box(-60,60,4,8.8,5.2,6.4,c,.1); box(-60,60,4,4.3,6.4,7.2,c); red=flat((214,30,26),.4)
    for x in range(-55,60,11): box(x-.85,x+.85,5,7.6,-1.5,5.2,c,.1); box(x-2.,x+2.,4.4,8.4,4.2,5.3,c,.25)
    for i in range(9): x=-30+i*7.3; box(x,x+random.choice([1.7,1.9,4.2]),5,6,6.5,7.9,random.choice([red,flat((240,240,240)),flat((40,44,52))]),.15)
    sky_(1.7); sun((.45,.72,-.5),5.6,(255,218,176),1.); area((-18,-30,-4),(0,0,-10),14000,12,(255,238,216)); area((20,-20,-22),(4,0,-16),5000,8,(255,90,56)); camera((-3.2,-37,-4.6),(.2,0,-4.6),31)
elif name=='core':                                      # people inside split soil cores
    FOG.update(d=90,col=(200,130,90),p=1.4,e=1.); m=soil(26,1.1); s=soil(22,1.4); cutface(m,-24,24,-46,None,.9).location=(0,5,13); st=steel((206,202,196),.28); ph=['p_gagan','c_team','p_tbt','p_seema']; dz=[0,1.6,-1.2,.5]
    for i in range(4):
        x=-6.45+i*4.3; z0,z1=-24+dz[i],5.5+dz[i]; n=48; R=1.85; V=[(R*math.cos(math.pi*k/n),R*math.sin(math.pi*k/n)*1.0,z) for z in(z0,z1) for k in range(n+1)]; F=[(k,k+1,n+2+k,n+1+k) for k in range(n)]; mesh(V,F,s,True,loc=(x,0,0)); grid(2*R,z1-z0,40,220,lambda u,v,x=x,c=(z0+z1)/2:(x+u,0,c+v),s)
        for z in(z0,z1): cyl(2.02,z-.22,z+.22,st,x,0); 
        zz=-9.9+dz[i]; box(x-1.78,x+1.78,-.16,.1,zz-3.35,zz+3.35,flat((206,28,24),.4),.05); pic(f'{T}{ph[i]}.jpg',3.36,6.3,(x,-.18,zz),em=.3,alpha=False)
    sky([(0,(90,56,44)),(.5,(190,150,124)),(1,(255,236,214))],.9); area((-9,-19,2),(0,0,-9),9500,8,(255,240,224)); area((12,-10,-20),(2,0,-13),4200,6,(255,80,50)); camera((-3.0,-19.0,-9.2),(-.1,0,-9.6),27)
render(out,sc,spp,th,exp=X['exp'])
