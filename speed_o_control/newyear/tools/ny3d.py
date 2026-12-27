"""Happy New Year film, 600 frames, one continuous 3D shot. ny3d.py x OUTDIR scale spp frames [threads]
0-89 their LED display counts 3-2-1 | 90-389 five bursts of real products (60 frames each) | 390-450 every product flies into a 2027 rising from the wet floor | 450-599 hold, fireworks behind"""
import re, textwrap, numpy as np, cv2
SRC=open('video/tools/film3d.py').read(); exec(SRC[:SRC.index("if name in('remote'")])
G=SRC[SRC.index("elif name=='growth':"):]; G=G[G.index('\n')+1:G.index("    area((-9,-3,11)")]; exec(textwrap.dedent(G))          # display on its hook
PT=p; led=lambda i,j:((i-(gx-1)/2)*PT,-.485,4.6-(j-(gy-1)/2)*PT)
def glyph(t,k):
    im=Image.new('L',(gx,gy)); d=ImageDraw.Draw(im); d.text((gx/2,gy/2+.5),t,font=f_,fill=255,anchor='mm'); n=int(round(27*k))
    for q in range(n):
        if q%4<3: d.line((gx/2-12-q,8,gx/2-12-q,14),fill=255); d.line((gx/2+11+q,8,gx/2+11+q,14),fill=255)
    return [led(i,j) for j in range(gy) for i in range(gx) if im.getpixel((i,j))>105]
bpy.ops.mesh.primitive_plane_add(size=900); FL=mat((22,4,7),.10,spec=.6); bpy.context.object.data.materials.append(FL); world((.10,.012,.016),.30)
rgn=np.random.default_rng(27)
def quiet(m): m.cycles.emission_sampling='NONE'; return m
# ---- far away: a yard of gantry cranes, only outlines and beacon lamps
SIL=mat((30,6,9),.8,em=.10); BE=quiet(mat((255,40,20),.4,em=9)); WL=quiet(mat((255,190,90),.4,em=4))
for x,y,w,h in((-34,70,20,15),(20,85,26,19),(-6,120,24,22),(52,100,22,17),(-66,110,26,20)):
    box((x,y,h),(w*1.35,1.6,1.7),SIL); [box((x+sd*w/2,y,h/2),(1.1,1.6,h),SIL) for sd in(-1,1)]; box((x+w*.18,y,h-2.2),(2.6,2,2.2),SIL); box((x+w*.18,y,h-6),(.25,.25,7),SIL); [box((x+sd*w*.66,y-1,h+1.3),(.4,.4,.4),BE) for sd in(-1,1)]; [box((x-w*.6+q*w*.2,y-1,h-1.1),(.3,.3,.22),WL) for q in range(7)]
# ---- products as cards
def card(p,size,area=None):
    w,h=Image.open(p).size; k=size/max(w,h) if not area else min(math.sqrt(area/(w*h)),size/max(w,h)); o=decal(p,w*k,h*k,(0,0,-50),em=.92,rot=(math.pi/2,0,0)); N=o.active_material.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); quiet(o.active_material)
    for l in list(N.links):
        if l.to_socket.name=='Base Color': N.links.remove(l)
    o.hide_render=True; return o
C0=Vector((0,0,6.5)); FAM=[(57,[5,26,2,62,13,54,23,30,32,39,56,37]),(61,[4,48,9,7,27,31,53,20,6,72,73,79]),(51,[18,10,52,11,36,55,64,25,44,41,58,35]),(28,[0,3,8,29,40,15,24,49,3,0,70,8]),(21,[43,33,65,45,66,57,68,69,78,33,43,45])]; HS=[7.4,8.6,7.6,9.4,8.4]
FA=[]
for q,(h,ring) in enumerate(FAM):
    H_=card(f'.work/ny/p/{h}.png' if h!=21 else '.work/p80/21.png',HS[q]); R=[]
    for i,k in enumerate(ring):
        a=2*math.pi*(i+.5*(q%2))/12+rgn.uniform(-.12,.12); r=rgn.uniform(5.9,7.0)+(1.0 if i%2 else 0); d=Vector((math.cos(a)*r*.98,rgn.uniform(-2.5,4.5),math.sin(a)*r*.92)); R.append((card(f'.work/p80/{k:02d}.png',2.7),d,rgn.uniform(-.5,.5),rgn.uniform(0,6.28)))
    FA.append((H_,R))
# ---- 2027: solid letters with a glowing rim; the face is covered with products
K=100; fn=ImageFont.truetype(A('assets/fonts/Montserrat-900.ttf'),int(4.0/.7*K)); x0,y0,x1,y1=fn.getbbox('2027',anchor='ls'); IW,IH=x1-x0+80,y1-y0+80; im=Image.new('L',(IW,IH)); ImageDraw.Draw(im).text((40-x0,40-y0),'2027',font=fn,fill=255,anchor='ls'); M=np.array(im); WX=lambda px:(px-IW/2)/K; WZ=lambda py:(IH-40-py)/K+.12
cs,_=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
def outline(kind,m,**kw):
    cu=bpy.data.curves.new('n','CURVE'); cu.materials.append(m)
    if kind=='body': cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.45
    else: cu.dimensions='3D'; cu.bevel_depth=kw['r']; cu.bevel_resolution=3
    for c in cs:
        p=c[:,0].astype(np.float64); n=len(p); q=np.stack([np.convolve(np.r_[p[-6:,i],p[:,i],p[:6,i]],np.ones(9)/9,'same')[6:-6] for i in(0,1)],1)[::5]; sp=cu.splines.new('POLY'); sp.points.add(len(q)-1); sp.use_cyclic_u=True
        for z,(x,y) in zip(sp.points,q): z.co=(WX(x),WZ(y),0,1)
    o=bpy.data.objects.new('n',cu); o.rotation_euler=(math.pi/2,0,0); return link(o)
FM=mat((74,4,10),.35,.1); NB=outline('body',FM); FI=FM.node_tree.nodes['Principled BSDF'].inputs; RM=mat((255,168,46),.3,em=.2); NR=outline('rim',RM,r=.075); NR.location.y=-.46; NUM=link(bpy.data.objects.new('num',None)); NB.parent=NR.parent=NUM
er=cv2.erode(cv2.copyMakeBorder(M,1,1,1,1,cv2.BORDER_CONSTANT,value=0)[1:-1,1:-1],cv2.getStructuringElement(2,(46,46))); P=np.argwhere(er>128)[:,::-1].astype(np.float64); P=P[rgn.permutation(len(P))[:9000]]; pick=[]
for md in(47.,):
    for p in P:
        if all((p[0]-q[0])**2+(p[1]-q[1])**2>md*md for q in pick): pick.append(p)
seq=[]
while len(seq)<len(pick): seq+=list(rgn.permutation(80))
TI=[]
for i,p in enumerate(pick):
    o=card(f'.work/p80/{seq[i]:02d}.png',1.10,.52); e=Vector((rgn.normal(),rgn.normal()*.9,rgn.normal())).normalized(); TI.append((o,Vector((WX(p[0]),-.60-.013*(i%26),WZ(p[1]))),Vector((e.x*rgn.uniform(5,10),-1+e.y*7,e.z*rgn.uniform(4,7))),rgn.uniform(-2.4,2.4),410+rgn.uniform(0,15)-abs(p[0]/IW-.5)*6,rgn.uniform(-.10,.10)))
print('TILES',len(pick))
# ---- fireworks: tapered streaks rebuilt every frame
class Burst:
    def __init__(S,c,t0,n,v,life,col,pw=9,g=.0022,w=.05):
        S.c=np.array(c,float); S.t0=t0; S.life=life; S.g=g; S.pw=pw; S.w=w; u=rgn.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; S.v=u*v*rgn.uniform(.72,1.08,(n,1)); S.m=[quiet(mat(k,.4,em=1)) for k in col]; S.me=bpy.data.meshes.new('b'); S.o=link(bpy.data.objects.new('b',S.me)); [S.me.materials.append(m) for m in S.m]; S.k=rgn.integers(0,len(col),n); S.lf=rgn.uniform(.7,1.,n)
    def pos(S,t): t=np.maximum(t,0); return S.c+S.v*((1-np.exp(-t*.085))/.085)-np.array([0,0,1])*S.g*t*t
    def draw(S,f):
        t=f-S.t0; S.me.clear_geometry(); S.o.hide_render=not 0<=t<S.life
        if S.o.hide_render: return
        ln=min(3+t*.35,9); V=[]; F=[]; KI=[]; Q=[S.pos(t+.5-ln*j/4) for j in range(5)]; al=np.clip((S.lf*S.life-t)/(S.life*.35),0,1); al*=np.where((t>S.life*.45),(.55+.45*np.sin(t*2.1+np.arange(len(al))*1.7)),1)
        for i in np.nonzero(al>.03)[0]:
            d=Q[0][i]-Q[4][i]; d/=np.linalg.norm(d)+1e-9; a=np.cross(d,[.1,1,.2]); a/=np.linalg.norm(a)+1e-9; b=np.cross(d,a); n0=len(V)
            for j in range(5): r=S.w*al[i]*(1-j/4.3); V+=[Q[j][i]+a*r,Q[j][i]-a*r*.5+b*r*.87,Q[j][i]-a*r*.5-b*r*.87]
            for j in range(4):
                for h in range(3): F.append((n0+3*j+h,n0+3*j+(h+1)%3,n0+3*j+3+(h+1)%3,n0+3*j+3+h)); KI.append(int(S.k[i]))
            F.append((n0,n0+1,n0+2)); KI.append(int(S.k[i]))
        S.me.from_pydata([[float(q) for q in v] for v in V],[],F); S.me.polygons.foreach_set('material_index',KI); S.me.update()
        for m in S.m: em(m,S.pw*(1.0+1.6*math.exp(-t/4)))
GO,RD,WH=(255,176,60),(255,48,34),(255,232,190); MIX=[(GO,WH),(RD,GO),(GO,RD),(GO,WH),(RD,GO)]
BU=[Burst(C0,90+60*i,230,.92,46,MIX[i]) for i in range(5)]+[Burst(C0,390,420,1.15,54,(GO,WH,RD),w=.06)]
for t,x,z,y,c in((450,-7.5,12.5,16,(GO,WH)),(454,7.5,13.5,18,(RD,GO)),(480,0,15.5,20,(GO,WH)),(495,-10,14,22,(RD,GO)),(510,9,12,16,(GO,WH)),(512,-4,16,24,(GO,RD)),(534,4,14.5,18,(RD,GO)),(546,-8,12.5,16,(GO,WH)),(564,9,15,20,(GO,RD)),(576,-1,15.5,20,(GO,WH))): BU.append(Burst((x,y,z),t,240,.62,60,c,pw=8,g=.0014,w=.055))
RK=[(74,90,0,C0)]
KEYL=area((-9,-6,14),(0,0,4),6,6,900,GOLD); SIDE=area((11,2,9),(0,0,4),3,10,700,RED); FRONT=area((0,-16,5),(0,0,4),10,4,260,vis=False); fl=bpy.data.lights.new('fl','POINT'); fl.shadow_soft_size=2; fl.color=(1,.7,.35); FO=link(bpy.data.objects.new('fl',fl)); FO.location=C0; FO.visible_glossy=False
CP=[(0,(3.2,-13.6,3.4),(0,0,5.3),40,2.8,(0,-.5,4.6)),(84,(.3,-12.6,3.9),(0,0,5.3),40,2.8,(0,-.5,4.6)),(104,(0,-22.4,4.6),(0,0,5.1),40,5,(0,0,6)),(240,(-1.6,-22.0,4.6),(0,0,5.1),40,5,(0,0,6)),(385,(1.6,-22.0,4.6),(0,0,5.1),40,5,(0,0,6)),(450,(.0,-23.2,4.2),(0,0,1.75),40,6,(0,-.6,3)),(599,(0,-21.8,3.9),(0,0,1.7),40,6,(0,-.6,3))]
def place(o,p,rz=0,ry=0,k=1.,e=None): o.hide_render=bool(k<.02); o.location=p; o.rotation_euler=(math.pi/2,ry,rz); o.scale=(k,k,k)
def draw(f):
    shoot(path(f,CP)); on=f<112; root.location.z=.6*(1-sm(f,0,40))*-1+(26*cl((f-84)/24)**2.2 if f>84 else 0)
    for q in root.children: q.hide_render=not on
    LB.hide_render=not on
    for q in (o for r_ in root.children for o in r_.children): q.hide_render=not on
    if on:
        t=min(f//30,2); k=1-(f%30)/30; LB.data.clear_geometry(); LB.data.from_pydata(glyph('321'[t],k if f<90 else 0),[],[]); LB.data.update(); em(ML,(6+7*math.exp(-(f%30)/4))*sm(f,-3,4))
    for i,(H_,R) in enumerate(FA):
        t=f-90-60*i; ok=0<=t<60; g=eo(t,0,16,4)*(1-cl((t-52)/8)**2) if ok else 0
        place(H_,C0+Vector((0,-1.2,.12*math.sin(t*.07))),rz=math.radians(lp(-22,7,eo(t,0,58,2))),k=g*(1+.0016*max(t,0)))
        for o,d,ro,ph in R: place(o,C0+d*(eo(t,1,24,3) if ok else 0)*(1-cl((t-50)/10)**2)+Vector((0,0,.15*math.sin(t*.08+ph)))*(1 if ok else 0),rz=.35*math.sin(ph+t*.03),ry=ro*(1-.6*eo(t,0,50,2)),k=eo(t,1,16,3)*(1-cl((t-52)/8)**2) if ok else 0)
    r=sm(f,404,440); NUM.location.z=-6.2*(1-r); NB.hide_render=NR.hide_render=f<404; h=450; em(RM,(.25+.5*r)+(4.2+9*math.exp(-max(f-h,0)/6))*(f>=h))
    v=cl((f-h)/4) if f>=h else 0; FI['Emission Color'].default_value=lin((255,236,206)); FI['Emission Strength'].default_value=v*(.80+1.4*math.exp(-max(f-h,0)/7)); FI['Base Color'].default_value=[a_*(1-v) for a_ in lin((74,4,10))[:3]]+[1]
    for o,T_,e,sp,s0,tw in TI:
        if f<390: o.hide_render=True; continue
        a=eo(f,390,416,3); w=.018*(f-390); E=Vector((e.x*math.cos(w)-e.z*math.sin(w),e.y,e.x*math.sin(w)+e.z*math.cos(w))); p=C0+E*a; u=sm(f,s0,s0+25); p=p*(1-u)+(T_+Vector((0,-2.2*(1-u),0)))*u; p.z=max(p.z,.6)
        place(o,p,rz=sp*(1-u)*.35,ry=sp*(1-u)+tw,k=eo(f,390,402)*lp(1.25,1,u)*(1+.10*math.exp(-max(f-h,0)/5)*(f>=h)))
    [b.draw(f) for b in BU]
    if 74<=f<90: BU[0].o.hide_render=True
    j=(f-90)%60 if 90<=f<390 else (f-390 if 390<=f<450 else (f-450 if f>=450 else 99)); fl.energy=9000*math.exp(-j/5) if f>=90 else 0; FO.location=C0+Vector((0,-3,0)) if f<450 else Vector((0,-5,6)); KEYL.data.energy=lp(900,520,sm(f,86,100)); bg(.30)
exec(SRC[SRC.index("s.render.engine='CYCLES'"):].replace("c.transparent_max_bounces=8","c.transparent_max_bounces=24"))
