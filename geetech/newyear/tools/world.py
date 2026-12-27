"""Shared earth, rig and camera helpers (from the year in review)."""
import sys,os; sys.path.insert(0,'tools')
from kit import *
from timing import sm,eo,back,key; from mathutils import noise as N
ups=[]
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
