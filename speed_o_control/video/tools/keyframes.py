"""Key scenes. keyframes.py NAME out.png scale samples"""
import sys, math, random; sys.path.insert(0,'video/tools')
from lib import *
name,out,sc,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); random.seed(7); s=reset()
GOLD=(1,.72,.36); RED=(1,.10,.08)
def dark(rough=.18): 
    bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.object.data.materials.append(mat((34,5,8),rough,spec=.5)); world((.10,.012,.016),.35)
if name=='open':        # low, close, powering up
    dark(.12); r=remote(lit=range(6),glow=.55,stop_em=.35,start_em=.5,panel_em=.8); r.location=(0,0,1.3); r.rotation_euler=(0,0,math.radians(10))
    camera((3.4,-14.2,8.2),(-.1,-.7,1.2),40,.9,(0,-3.0,2.2)); area((-9,7,7),(0,0,1),3,12,900,GOLD); area((10,5,6),(0,0,1),2,12,700,RED); area((0,14,9),(0,0,1),14,2,900,(1,.9,.8)); area((0,-8,14),(0,0,1),8,8,120)
elif name=='units':     # 25,000 remotes, one real instance each
    dark(.25); o=join(remote(lod=1,start_em=.8,stop_em=.5,panel_em=.4)); o.location=(0,0,0); o.data.transform(__import__('mathutils').Matrix.Scale(.1,4)); 
    nx,ny=125,200; V=[((i-(nx-1)/2)*.98,j*1.36,.12) for j in range(ny) for i in range(nx)]; me=bpy.data.meshes.new('g'); me.from_pydata(V,[],[]); g=link(bpy.data.objects.new('g',me)); g.instance_type='VERTS'; o.parent=g; print('INSTANCES',len(V))
    text3d('25,000+',3.75,.7,mat((250,176,12),.3,.2,em=.22),(0,11.5,.25),bev=.04)
    camera((0,-5.2,4.1),(0,9.2,1.35),40,2.2,(0,9,1)); area((-16,20,16),(0,14,0),14,14,5200,GOLD); area((18,6,10),(0,8,0),6,16,500,RED); area((0,-6,10),(0,5,0),10,6,700); area((0,120,26),(0,40,0),160,20,60000,(1,.5,.3))
elif name=='press':     # START pressed, light floods out
    bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.object.data.materials.append(mat((236,236,240),.22)); world((1,.97,.93),.75)
    r=remote(press={'start':.16},start_em=1.6); r.location=(0,0,1.3); r.rotation_euler=(0,0,math.radians(-7))
    camera((3.0,-13.6,9.4),(.35,-1.7,1.3),42,.8,(1.4,-3.9,2.1)); area((-9,8,12),(0,0,0),8,8,1500,(1,.96,.9)); area((9,-6,10),(0,0,0),6,6,500)
elif name=='growth':    # their LED load display, hoisted by the hook
    world((.10,.012,.016),.35); BL=mat((16,14,15),.45); box((0,0,4.6),(8.6,.9,3.0),BL); box((0,-.47,4.6),(8.2,.04,2.6),mat((9,4,5),.2))
    from PIL import Image, ImageDraw, ImageFont
    gx,gy=74,22; im=Image.new('L',(gx,gy)); d=ImageDraw.Draw(im); f=ImageFont.truetype(A('assets/fonts/Montserrat-700.ttf'),21); d.text((gx/2,gy/2),'10-20%',font=f,fill=255,anchor='mm')
    on,off=[],[]; p=8.0/gx
    for j in range(gy):
        for i in range(gx): (on if im.getpixel((i,j))>105 else off).append(((i-(gx-1)/2)*p,-.5,4.6-(j-(gy-1)/2)*p))
    for V,m in((on,mat((255,26,14),.3,em=7)),(off,mat((60,10,10),.4))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=p*.40,segments=10,ring_count=6); b=bpy.context.object; b.data.materials.append(m); me=bpy.data.meshes.new('v'); me.from_pydata(V,[],[]); q=link(bpy.data.objects.new('v',me)); q.instance_type='VERTS'; b.parent=q
    ST=mat((150,152,158),.3,metal=1); YL=mat((250,184,14),.35,.2)
    for sd in(-1,1):
        a=Vector((sd*3.4,0,6.1)); b=Vector((0,0,8.3)); bpy.ops.mesh.primitive_cylinder_add(radius=.05,depth=(b-a).length,location=(a+b)/2); bpy.context.object.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); bpy.context.object.data.materials.append(ST)
        box((sd*3.4,0,6.12),(.35,.35,.2),ST)
    bpy.ops.mesh.primitive_torus_add(location=(0,0,8.55),rotation=(math.pi/2,0,0),major_radius=.36,minor_radius=.12,major_segments=64); bpy.context.object.data.materials.append(ST)
    box((0,0,9.75),(1.5,.8,1.5),YL); box((0,0,8.98),(.35,.35,.3),ST)
    for x in(-.45,-.15,.15,.45): bpy.ops.mesh.primitive_cylinder_add(radius=.045,depth=14,location=(x,0,17)); bpy.context.object.data.materials.append(ST)
    camera((3.0,-16.5,3.0),(0,0,5.0),40,2.0,(0,-.5,4.6)); area((-9,-3,11),(0,0,5),4,10,900,GOLD); area((9,4,8),(0,0,5),2,12,900,RED); area((0,-10,2),(0,0,5),8,3,120)
elif name=='world':     # radio waves from India across a dotted globe
    import json; world((.06,.008,.012),.5); R=5.0; C=Vector((0,0,5.2)); gj=json.load(open(A('.work/land.json')))
    def sph(lon,lat,r=R): lo,la=math.radians(lon-62),math.radians(lat); v=Vector((r*math.cos(la)*math.sin(lo),-r*math.cos(la)*math.cos(lo),r*math.sin(la))); v.rotate(__import__('mathutils').Euler((math.radians(12),0,0))); return C+v
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R*.985,location=C,segments=128,ring_count=64); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat((44,5,9),.32,spec=.5))
    for k,m in(('land',mat((170,44,24),.4,em=.25)),('mk',mat((255,150,30),.35,em=1.15))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.047 if k=='land' else .052,segments=8,ring_count=5); b=bpy.context.object; b.data.materials.append(m); me=bpy.data.meshes.new('v'); me.from_pydata([sph(*q) for q in gj[k]],[],[]); q=link(bpy.data.objects.new('v',me)); q.instance_type='VERTS'; b.parent=q
    ind=sph(79,22); n=(ind-C).normalized(); WV=[mat((255,206,90),.3,em=e) for e in(3.5,2.2,1.3,.8)]
    for i,m in enumerate(WV):
        a=.24+.26*i; bpy.ops.mesh.primitive_torus_add(major_radius=R*1.02*math.sin(a),minor_radius=.026,major_segments=160,location=C+n*R*1.02*math.cos(a)); t=bpy.context.object; t.rotation_euler=n.to_track_quat('Z','Y').to_euler(); t.data.materials.append(m)
    r=remote(start_em=.8,panel_em=.6); r.scale=(.17,)*3; r.location=C+n*(R+.9); r.rotation_euler=(math.radians(70),math.radians(6),math.radians(8))
    camera((.8,-15.4,7.4),(0,0,4.55),40); area((-9,-6,14),(0,0,5),6,6,1500,GOLD); area((10,5,7),(0,0,5),2,12,2200,RED); area((-10,5,3),(0,0,5),2,12,900,(1,.5,.2))
elif name=='products':  # 80 real products on a staircase
    dark(.10); ST=mat((104,14,22),.24,.3,spec=.5); LT=mat((255,168,60),.4,em=2.6); cols,rows,dx,dy,dz=8,10,1.32,1.15,1.02
    from PIL import Image
    for r in range(rows):
        y=r*dy; h=.35+r*dz; box((0,y+3,h/2),(cols*dx+1.4,6,h),ST) if 0 else box((0,y+.5+(rows-r)*dy/2,h-.5*dz),(cols*dx+1.2,dy+(rows-r)*dy,dz),ST); box((0,y-.09,h-.05),(cols*dx+1.2,.03,.045),LT)
        for c in range(cols):
            p=f'.work/p80/{r*cols+c:02d}.png'; w,H_=Image.open(p).size; k=min(1.27/w,.97/H_); w,H_=w*k,H_*k; o=decal(p,w,H_,((c-(cols-1)/2)*dx,y+.42,h+H_/2+.005),em=.78,rot=(math.pi/2,0,0)); o.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
    text3d('80',3.5,.7,mat((250,176,12),.3,.2,em=.25),(0,-2.2,.02),bev=.05)
    camera((0,-15.6,10.4),(0,2.4,3.75),41); area((-11,-4,17),(0,4,4),6,10,2600,GOLD); area((12,-2,12),(0,4,4),4,12,1000,RED); area((0,-13,9),(0,2,3),9,5,1100)
elif name=='people':    # their 2026, on the keys
    dark(.2); KG=mat((14,14,16),.22,.18); root=link(bpy.data.objects.new('r',None)); P=2.75; pics=iter('abecdfgkhlij'); slab(rrect(40,40,1),-.6,.1,.1,mat((244,172,10),.36,.12),parent=root)
    lay={(1,1):('k5',2,(250,186,26)),(1,3):('k4',2,(128,4,12))}; skip={(2,1),(2,3)}
    for j in range(-1,7):
        for i in range(-2,6):
            if (i,j) in skip: continue
            x,y=(i-1.5)*P,(2.5-j)*P
            if (i,j) in lay:
                n,_,c=lay[(i,j)]; x+=P/2; slab(rrect(2*P-.22,P-.2,.6),0,.62,.13,KG,(x,y),root); slab(rrect(2*P-.6,P-.56,.45),.5,.74,.05,mat(c,.3,.1,em=.35),(x,y),root); decal(f'.work/tex/{n}w.png',2*P-.7,(2*P-.7)*400/1000,(x,y,.747),root,em=.5)
            else:
                k=next(pics,None) if 0<=i<4 and 0<=j<6 else None; slab(rrect(P-.2,P-.2,.6),0,.62,.13,KG,(x,y),root)
                if k: slab(rrect(P-.56,P-.56,.42),.5,.70,.05,mat((20,20,22),.3),(x,y),root); decal(f'.work/ev/{k}r.png',P-.62,P-.62,(x,y,.708),root,em=.62,rough=.2)
                else: slab(rrect(P-.56,P-.56,.42),.5,.74,.05,mat((128,4,12) if (i+j)%2 else (250,186,26),.3,.1),(x,y),root)
    camera((2.6,-8.4,15.6),(-.1,.55,0),40,1.6,(0,1,.7)); area((-9,9,10),(0,0,0),5,10,1300,GOLD); area((10,-3,8),(0,0,0),3,10,420,RED); area((0,-4,16),(0,0,0),10,10,520)
render(out,sc,spp,alpha=True)
