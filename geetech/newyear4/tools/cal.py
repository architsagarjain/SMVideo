"""The Page Turns. cal.py OUT.png still scale% samples [threads]   (run from geetech/ with the bpy python)"""
import sys,os,math
sys.path.insert(0,'/home/user/SMVideo/express_newyear/tools'); _a=sys.argv; import lib; from lib import *
T=os.getcwd()+'/.work/ny4/tex/'; FN=os.getcwd()+'/assets/Montserrat-900.ttf'; R=np.random.default_rng(11)
RED,DEEP,CREAM,INK,GOLD,ROSE='#d01512','#8e0a12','#f8efe0','#2a2a31','#ffb02a','#ec6248'
PW,PL,TOP=6.0,6.6,.34                                                            # page width, length, height of the near block
def parent(o,p): o.parent=p; return o
def empty(): o=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(o); return o
def cut(polys,mat,p,z=0,th=.05,bev=.008,at=(0,0),rot=0,sc=1):
    """a piece of cut card: outlines (and holes) in the layer's own x / up plane"""
    c=bpy.data.curves.new('k','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=th/2; c.bevel_depth=bev; c.bevel_resolution=1
    for q in polys: s=c.splines.new('POLY'); s.points.add(len(q)-1); [setattr(s.points[i],'co',(x,y,0,1)) for i,(x,y) in enumerate(q)]; s.use_cyclic_u=True
    o=bpy.data.objects.new('k',c); c.materials.append(mat); o.location=(at[0],at[1],z); o.rotation_euler=(0,0,rot); o.scale=(sc,sc,1); bpy.context.collection.objects.link(o); return parent(o,p)
def wire(pts,mat,p,r=.018,z=0):
    c=bpy.data.curves.new('w','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2; s=c.splines.new('POLY'); s.points.add(len(pts)-1); [setattr(s.points[i],'co',(q[0],q[1],z if len(q)<3 else q[2],1)) for i,q in enumerate(pts)]; o=bpy.data.objects.new('w',c); c.materials.append(mat); bpy.context.collection.objects.link(o); return parent(o,p) if p else o
rect=lambda x0,y0,x1,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
disc=lambda x,y,r,n=72,a0=0,a1=2*math.pi: [(x+r*math.cos(a0+(a1-a0)*i/n),y+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+(a1-a0<6.2))]
def text(body,size,mat,loc,p=None,th=.12,align='CENTER',sp=1.):
    c=bpy.data.curves.new('t','FONT'); c.font=bpy.data.fonts.load(FN,check_existing=True); c.body=body; c.size=size; c.extrude=th/2; c.bevel_depth=.012; c.align_x=align; c.space_character=sp; o=bpy.data.objects.new('t',c); c.materials.append(mat); o.location=loc; bpy.context.collection.objects.link(o)
    if p: parent(o,p)
    else: o.rotation_euler=(math.pi/2,0,0)
    return o
class Pop:
    """layers glued to the turning sheet at distance d from the hinge; each stands at half the opening angle, as in a real pop-up book"""
    def __init__(s,th): s.th=th
    def layer(s,d,lag=1.): e=empty(); th=s.th; e.location=(0,-d*math.cos(th),TOP+.02+d*math.sin(th)); e.rotation_euler=(math.pi-th/2*lag,0,0); return e
def building(p,M,x,w,h,col,z=0,seed=0):
    r=np.random.default_rng(seed); nx=max(2,int(w/.26)); ny=int((h-.25)/.32); gx,gy=w/nx,.32; H=[]; roof=r.integers(0,3)
    out=rect(-w/2,0,w/2,h) if roof==0 else ([(-w/2,0),(w/2,0),(w/2,h-.18),(w*.22,h-.18),(w*.22,h),(-w/2,h)] if roof==1 else [(-w/2,0),(w/2,0),(w/2,h),(0,h+.22),(-w/2,h)])
    for i in range(nx):
        for j in range(ny-1):
            X,Y=-w/2+gx*(i+.5),.22+gy*(j+.5); H.append(rect(X-gx*.27,Y-gy*.30,X+gx*.27,Y+gy*.30)[::-1])
    cut([out]+H,M[col],p,z,.06,at=(x,0)); cut([rect(-w/2+.04,.03,w/2-.04,h-.24)],M['win' if col=='ink' else 'win2' if r.random()<.6 else 'rose'],p,z-.07,.03,at=(x,0))
def truck(p,M,x,y,col,s=1.,d=1,z=.12):
    e=empty(); parent(e,p); e.location=(x,y,z); e.scale=(s*d,s,1); cut([rect(-.62,.12,.24,.62)],M[col],e,0,.06); cut([[(.29,.12),(.66,.12),(.66,.34),(.54,.54),(.29,.54)],rect(.38,.32,.52,.47)[::-1]],M['ink' if col!='ink' else 'red'],e,0,.06)
    for q in(-.42,-.16,.46): cut([disc(q,.10,.10,20)],M['ink'],e,.05,.05); cut([disc(q,.10,.04,14)],M['cream'],e,.09,.02)
def rig(p,M,x,s):
    e=empty(); parent(e,p); e.location=(x,0,0); e.scale=(s,s,1)
    tr=[(x_*.98+a*.28*math.cos(t),.30+.27*math.sin(t)) for x_,a,ts in((.72,1,np.linspace(-math.pi/2,math.pi/2,12)),(-.72,1,np.linspace(math.pi/2,1.5*math.pi,12))) for t in ts]; cut([tr],M['ink'],e,.10,.10)
    for q in(-.70,-.35,0,.35,.70): cut([disc(q,.30,.13,22)],M['cream'],e,.17,.03)
    cut([[(-1.25,.62),(.62,.62),(.62,1.05),(.40,1.62),(-.25,1.62),(-.25,1.38),(-1.25,1.38)],[(.02,1.10),(.02,1.48),(.34,1.48),(.48,1.10)]],M['red'],e,.06,.12); cut([rect(-1.32,.70,-1.02,1.30)],M['ink'],e,.13,.05)
    cut([[(.45,.95),(1.02,1.75),(1.02,2.05),(.38,1.22)]],M['ink'],e,-.02,.06)                       # link arm
    cut([rect(1.0,.55,1.26,5.0),*[[(1.06,y),(1.20,y),(1.13,y+.20)] [::-1] for y in np.arange(.75,4.7,.34)]],M['cream'],e,.05,.10); cut([[(.90,5.0),(1.62,5.0),(1.54,5.24),(.98,5.24)]],M['red'],e,.05,.12)
    cut([rect(1.36,.25,1.48,5.0)],M['ink'],e,.05,.05); cut([rect(1.24,2.35,1.62,2.80)],M['red'],e,.10,.10)
    au=[]; ys=np.linspace(-.02,1.25,9)
    for i in range(8): cut([[(1.26,ys[i]),(1.60,ys[i]+.10),(1.60,ys[i]+.15),(1.26,ys[i]+.05)]],M['red'],e,.12,.05)
    wire([(-.9,1.38),(1.05,5.05)],M['ink'],e,.014,.02)
def build(M,o):
    th=o['open']; P=Pop(th); g=o['grow']
    if g<=0: return
    # back to front: sun, clouds, towns, bridge, works
    L=P.layer(3.75); cut([disc(0,2.95,2.75,120)],M['gold'],L,0,.07); cut([disc(0,2.95,2.20,110)],M['gold2'],L,.09,.05) if o.get('rays') else None
    for a,(d,B) in enumerate(((3.05,((-2.55,.80,3.2,'cream'),(-1.62,.72,2.45,'rose'),(-.62,.86,3.0,'ink'),(.45,.80,2.5,'cream'),(1.45,.78,3.5,'rose'),(2.45,.86,2.8,'ink'))),(2.35,((-2.1,.9,2.0,'ink'),(-1.02,.74,1.5,'cream'),(.10,.95,1.95,'rose'),(1.15,.72,1.55,'ink'),(2.15,.94,2.05,'cream'))))):
        L=P.layer(d)
        for i,(x,w,h,c) in enumerate(B): building(L,M,x,w,h*(1 if g>=1 else g),c,.02*(i%2)*3,seed=a*20+i)
        if o['wings']>0:
            for i,(x,w,h,c) in enumerate(((-4.1,.9,2.5-a*.8,'ink'),(-3.2+a*-.1,.7,2.0-a*.5,'cream'),(3.3,.8,2.2-a*.6,'cream'),(4.25,.9,2.7-a*.9,'rose'),(5.2,.8,1.9-a*.5,'ink'),(-5.1,.9,1.8-a*.4,'rose'))): building(L,M,x,w,h,c,.03*(i%3),seed=60+a*20+i)
    L=P.layer(1.45); dk=lambda x: 1.62+.30*(1-(x/5.8)**2); w=2.95+3.1*o['wings']; xs=np.linspace(-w,w,60)
    cut([[(x,dk(x)) for x in xs]+[(x,dk(x)-.24) for x in xs[::-1]]],M['red'],L,.10,.42); cut([[(x,dk(x)+.09) for x in xs]+[(x,dk(x)+.0) for x in xs[::-1]]],M['cream'],L,.34,.05)
    for X in(-1.75,1.75):
        b=dk(X); cut([[(X-.50,0),(X-.24,0),(X-.10,b-.1),(X-.075,b+2.2),(X+.075,b+2.2),(X+.10,b-.1),(X+.24,0),(X+.50,0),(X+.17,b+2.75),(X+.13,b+3.35),(X-.13,b+3.35),(X-.17,b+2.75)]],M['cream'],L,.02,.16); cut([rect(X-.26,b-.52,X+.26,b-.30)],M['cream'],L,.02,.15); cut([[(X-.19,b+3.35),(X+.19,b+3.35),(X+.12,b+3.52),(X-.12,b+3.52)]],M['red'],L,.02,.2)
        for i in range(8):
            for sg in(-1,1):
                xx=X+sg*(.36+.205*i if sg*X<0 else .40+.36*i)
                if abs(xx)<w-.05: wire([(X,b+1.55+.21*i),(xx,dk(xx)+.05)],M['cable'],L,.017,.13)
    for x in(-4.6,-3.5,3.5,4.6):
        if abs(x)<w: cut([rect(x-.13,0,x+.13,dk(x)-.2)],M['cream'],L,.05,.14)
    truck(L,M,-.62,dk(-.62)+.08,'gold',.62,1,.42); truck(L,M,.75,dk(.75)+.08,'cream',.62,1,.42)
    if o['wings']>0: truck(L,M,-3.3,dk(-3.3)+.08,'ink',.62,1,.42); truck(L,M,3.6,dk(3.6)+.07,'gold',.62,1,.42)
    L=P.layer(.55); rig(L,M,-2.0,.66)
    for i,(x,h) in enumerate(((.95,.95),(1.55,.95),(2.15,.95))):
        cut([rect(x-.17,0,x+.17,h)],M['cream'],L,.05,.16); [wire([(x+q,h-.05),(x+q,h+.34)],M['ink'],L,.013,.05) for q in(-.11,-.04,.04,.11)]
    for x,h,z in((.28,.62,0),(-.45,.42,.1),(2.72,.75,.05)): cut([[(x-h*.34,.12),(x+h*.34,.12),(x,h*1.5)]],M['ink'],L,z,.05); cut([rect(x-.03,0,x+.03,.14)],M['cream'],L,z,.05)
def scene(o,spp,scale,th):
    s=reset(spp=spp,scale=scale,threads=th); s.view_settings.look='AgX - High Contrast'; s.view_settings.exposure=o.get('exp',.58); world(o.get('wcol','#ffe9dc'),o.get('wst',.45))
    M=dict(red=paper('red',RED,thin=.08),cream=paper('cream',CREAM,thin=.10),ink=paper('ink',INK,thin=0),gold=paper('gold',GOLD,thin=.05),gold2=paper('gold2','#ffc24a',thin=.12),rose=paper('rose',ROSE,thin=.08),win=glow('win','#ffb43c',1.15),win2=paper('win2','#33333b',thin=0),cable=paper('cable',RED,thin=0),bg=paper('bg',o.get('bg',DEEP),thin=0,grain=.4),p31=paper('p31','#ffffff',T+'p31.png',back='#f4e9d8',thin=.16),p1=paper('p1','#ffffff',T+'p1.png',thin=.05),plate=paper('plate','#ffffff',T+'plate.png',thin=.05),page=paper('page','#efe5d4',thin=0))
    ring=bpy.data.materials.new('ring'); ring.use_nodes=True; b=ring.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.28; b.inputs['Base Color'].default_value=lin('#3a3a40')
    # sweep: table running up into a wall
    n=40; Y=[-40,*[14+0*i for i in range(1)]]; pr=[(-40,0),(12,0)]+[(12+9*math.sin(a),9-9*math.cos(a)) for a in np.linspace(.05,math.pi/2,n)]+[(21,60)]; v=[(x,y,z) for y,z in pr for x in(-60,60)]; so=mesh('bg',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)],M['bg']); [setattr(p,'use_smooth',True) for p in so.data.polygons]
    def slab(y0,y1,z0,z1,mat,w=PW): x=w/2; return mesh('s',[(-x,y0,z0),(x,y0,z0),(x,y1,z0),(-x,y1,z0),(-x,y0,z1),(x,y0,z1),(x,y1,z1),(-x,y1,z1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    slab(-PL-.12,-.18,.0,.07,M['red'],PW+.24); slab(.18,PL+.12,.0,.07,M['red'],PW+.24)                         # covers
    for i in range(9): slab(-PL+R.uniform(-.02,.02),-.22,.07+i*.029,.07+i*.029+.024,M['page'],PW-R.uniform(0,.03))
    for i in range(9): slab(.22,PL+R.uniform(-.02,.02),.07+i*.029,.07+i*.029+.024,M['page'],PW-R.uniform(0,.03))
    mesh('jan',[(-PW/2,-PL,TOP),(PW/2,-PL,TOP),(PW/2,-.22,TOP),(-PW/2,-.22,TOP)],[(0,1,2,3)],M['p1'],uv=[(0,0),(1,0),(1,1),(0,1)])
    # the sheet for 31 December: bent along its length, the free edge leading
    N,K=90,2; ph=o['sheet']; t=np.linspace(0,1,N+1); an=ph(t); ds=(PL-.22)/N; y=-.22*math.cos(an[0])-np.cumsum(np.r_[0,np.cos((an[1:]+an[:-1])/2)])*ds; z=TOP+.012+.22*max(0,math.sin(an[0]))+np.cumsum(np.r_[0,np.sin((an[1:]+an[:-1])/2)])*ds
    v=[(x,y[i],z[i]) for i in range(N+1) for x in(-PW/2,PW/2)]; uv=[(u,1-t[i]) for i in range(N+1) for u in(0,1)]; f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)]; sh=mesh('dec',v,f,M['p31'],uv=uv); [setattr(p,'use_smooth',True) for p in sh.data.polygons]
    if o.get('peel'):                                                             # a corner lifting: the sheet rolled about a slanted axis
        c0,r0,qm=o['peel']; ax,ay=.50,.866; KX,NY=70,80; V=[]; X_=np.linspace(-PW/2,PW/2,KX+1); S_=np.linspace(.22,PL,NY+1); X,Sg=np.meshgrid(X_,S_); d=np.maximum(0,X*ax+Sg*ay-c0); q=np.minimum(d/r0,qm); e_=d-q*r0; al=r0*np.sin(q)+e_*np.cos(q)-d; up=r0*(1-np.cos(q))+e_*np.sin(q)
        sh.data.materials.clear(); bpy.data.objects.remove(sh); v=np.stack([X+al*ax,-(Sg+al*ay),TOP+.012+up],-1).reshape(-1,3); uv=np.stack([X/PW+.5,1-(Sg-.22)/(PL-.22)],-1).reshape(-1,2); w_=KX+1; sh=mesh('dec',v,[(j*w_+i,(j+1)*w_+i,(j+1)*w_+i+1,j*w_+i+1) for j in range(NY) for i in range(KX)],M['p31'],uv=uv); [setattr(p,'use_smooth',True) for p in sh.data.polygons]
    for i in range(17):
        x=-PW/2+.35+i*(PW-.7)/16
        for q in(-.045,.045): wire([(x+q,-.30*math.cos(a),TOP-.13+.34*math.sin(a)) for a in np.linspace(-.25,math.pi+.25,22)],ring,None,.022)
    build(M,o)
    if o.get('plate'): e=empty(); e.location=(0,-PL-o.get('py',2.1),.0); e.rotation_euler=(math.radians(78),0,0); q=mesh('pl',[(-2.7,0,0),(2.7,0,0),(2.7,1.404,0),(-2.7,1.404,0)],[(0,1,2,3)],M['plate'],uv=[(0,0),(1,0),(1,1),(0,1)],solid=.05); parent(q,e)
    if o.get('wish'):
        Yt=5.2; Zt=o['wish']
        for i,(w_,sz) in enumerate((('HAPPY',3.15),('NEW YEAR',3.15))): text(w_,sz,M['cream'],(0,Yt,Zt-i*sz*.93),th=.2).visible_shadow=False
    for x,y,z,s_ in o.get('clouds',()): e=empty(); e.location=(x,y,z); e.rotation_euler=(math.pi/2,0,0); e.scale=(s_,)*3; cut([disc(0,0,.5,40)],M['cream'],e,0,.08); cut([disc(.6,-.08,.42,40)],M['cream'],e,.1,.08); cut([disc(-.6,-.12,.36,40)],M['cream'],e,.1,.08); cut([rect(-.75,-.48,.8,-.2)],M['cream'],e,.05,.08)
    for i in range(o.get('confetti',0)):
        x,y,z=R.uniform(-8.5,8.5),R.uniform(-5,5),R.uniform(1.,13.5); a=R.uniform(.09,.17)
        if abs(x)<6 and z<6 and y<1: continue
        e=empty(); e.location=(x,y,z); e.rotation_euler=tuple(R.uniform(0,6.28,3)); cut([rect(-a,-a*.55,a,a*.55)] if i%3 else [disc(0,0,a*.8,16)],M[('gold','cream','gold','rose')[i%4]],e,0,.012,.002)
    for a in o['lights']: area(*a)
    sun(*o['sun']); camera(*o['cam'][:3],focus=o['cam'][3],f=o['cam'][4])
sst=lambda x: (lambda q:q*q*(3-2*q))(np.clip(x,0,1))
KEY=[((-9,-10,13),(0,0,1),5,1500,'#fff1df'),((11,-6,9),(0,1,2),7,420,'#ffd9c8')]
S={'1':dict(open=0,grow=0,wings=0,peel=(5.75,.62,2.5),sheet=lambda t: 0*t,cam=((1.9,-12.0,9.4),(.05,-3.05,.25),64,(0,-3.6,.3),8),lights=KEY,sun=((48,-18,-38),3.2,'#fff0dc',3)),
   '2':dict(open=1.62,grow=1,wings=0,sheet=lambda t: 1.62+.80*sst(t*1.05),cam=((3.9,-14.2,8.2),(.05,-1.15,2.35),47,(0,-1,2.2),8),lights=KEY,sun=((50,-14,-36),3.2,'#fff0dc',3)),
   '3':dict(open=math.pi,grow=1,wings=1,sheet=lambda t: math.pi+0*t,cam=((-3.0,-14.6,5.6),(-.10,.3,3.75),45,(0,.6,2.6),8),lights=KEY,sun=((52,-10,-34),3.4,'#ffeeda',3),clouds=((-4.9,4.6,6.3,1.),(4.8,3.9,5.7,.85))),
   '4':dict(open=math.pi,grow=1,wings=1,sheet=lambda t: math.pi+0*t,cam=((0,-22.5,9.6),(0,0,3.72),55,(0,.6,3),11),lights=KEY,sun=((52,-10,-34),3.4,'#ffeeda',3),wish=9.95,plate=1,confetti=150,clouds=((-5.3,4.2,5.0,.9),(5.3,3.7,4.6,.8)))}
if __name__=='__main__': scene(S[_a[2]],int(_a[4]),int(_a[3]),int(_a[5]) if len(_a)>5 else 1); render(_a[1])
