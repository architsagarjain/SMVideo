"""Shared Blender kit: the SYSCA-style remote, studio, lights, camera."""
import bpy, math, os
from mathutils import Vector
A=os.path.abspath
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def lin(c): return (*[(v/255)**2.2 for v in c],1)
def mat(c,r=.35,coat=0.,metal=0.,em=0.,spec=.25):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=lin(c); I['Roughness'].default_value=r; I['Metallic'].default_value=metal; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.08; I['Specular IOR Level'].default_value=spec
    I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=em
    return m
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o); o.parent=parent; return o
def rrect(w,h,r,top=1.,n=10):
    P=[]
    for cx,cy,a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); P.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return [(x*(1+(top-1)*(y/h+.5)),y) for x,y in P]
def disc(r,n=72): return [(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
def slab(pts,z0,z1,bev,m,loc=(0,0),parent=None,res=4):
    cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,(x,y) in zip(sp.points,pts): p.co=(x,y,0,1)
    sp.use_cyclic_u=True; cu.extrude=max((z1-z0)/2-bev,.001); cu.bevel_depth=bev; cu.bevel_resolution=res; cu.offset=-bev; cu.materials.append(m)
    o=bpy.data.objects.new('s',cu); o.location=(*loc,(z0+z1)/2); return link(o,parent)
def decal(img,w,h,loc,parent=None,em=0.,rough=.3,rot=None,coat=.1):
    me=bpy.data.meshes.new('d'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for l,c in zip(uv.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    m=bpy.data.materials.new('d'); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']; t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(A(img),check_existing=True)
    N.links.new(t.outputs['Color'],b.inputs['Base Color']); N.links.new(t.outputs['Alpha'],b.inputs['Alpha']); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Specular IOR Level'].default_value=.18
    N.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=em
    me.materials.append(m); o=bpy.data.objects.new('d',me); o.location=loc
    if rot: o.rotation_euler=rot
    return link(o,parent)
W,H,T=6.5,10.35,.94
KEYPOS=[((-1,1)[i%2]*1.5,2.82-(i//2)*2.17) for i in range(6)]; YB=-3.83
HD={}
def remote(lit=(),glow=0.,press={},stop_em=0.,start_em=.12,panel_em=0.,lod=0):
    """lit: key indexes that glow. press: {index|'stop'|'start': depth}. Returns the parent empty."""
    root=link(bpy.data.objects.new('remote',None)); res=1 if lod else 5; HD.clear()
    Y=mat((247,178,12),.34,.12); K=mat((20,20,22),.42,.05); KG=mat((14,14,16),.22,.18)
    slab(rrect(W+.34,H+.34,1.25,T),-1.25,.02,.3,K,parent=root,res=res); slab(rrect(W,H,1.15,T),-.9,.42,.34,Y,parent=root,res=res)
    if not lod:
        for i in range(30):
            y=-4.0+i*.27
            if -.9<y<.9: continue
            for sd in(-1,1): x=sd*(W+.34)/2*(1+(T-1)*(y/H+.5)); slab([(-.09,-.075),(.09,-.075),(.09,.075),(-.09,.075)],-.95,-.12,.03,K,(x-sd*.035,y),root,1)
    slab(rrect(4.9,.86,.42),.4,.47,.02,mat((128,4,12),.3,.1),(0,4.38),root,res); HD['panel']=decal('.work/tex/panel.png',4.88,.851,(0,4.38,.475),root,em=panel_em)
    for i,(x,y) in enumerate(KEYPOS):
        dz=-press.get(i,0); c=(128,4,12) if i%2==0 else (250,186,26); e=glow if i in lit else 0
        slab(rrect(2.74,2.02,.52),.36,.80,.13,KG,(x,y),root,res); HD[i]=[slab(rrect(2.40,1.70,.38),.70+dz,.88+dz,.05,mat(c,.3,.1,em=e or 1e-4),(x,y),root,res)]; HD[i].append(decal(f'.work/tex/k{i}.png',2.26,1.68,(x,y,.886+dz),root,em=e*1.3 or 1e-4))
    ds,dg=-press.get('stop',0),-press.get('start',0); R=mat((222,18,22),.25,.2,em=stop_em); G=mat((16,160,46),.25,.2,em=start_em)
    slab(disc(.80),.3,.86,.03,K,(-1.5,YB),root,res); slab([(r*math.cos(t),r*math.sin(t)) for i in range(240) for t in[2*math.pi*i/240] for r in[1.08+.018*math.cos(40*t)]],.8+ds,1.12+ds,.05,R,(-1.5,YB),root,res); HD['stop']=[bpy.context.scene.collection.objects[-1],slab(disc(1.0),1.05+ds,1.36+ds,.15,R,(-1.5,YB),root,res),decal('.work/tex/stop.png',1.72,1.72,(-1.5,YB,1.366+ds),root,em=stop_em or 1e-4)]
    slab(disc(1.06),.36,.70,.12,KG,(1.5,YB),root,res); HD['start']=[slab(disc(.86),.6+dg,.98+dg,.12,G,(1.5,YB),root,res)]; HD['start'].append(decal('.work/tex/start.png',1.66,1.66,(1.5,YB,.985+dg),root,em=start_em or 1e-4))
    return root
def join(root):
    """Bake a parented set into one mesh object (for instancing)."""
    bpy.context.view_layer.update(); kids=list(root.children); bpy.ops.object.select_all(action='DESELECT')
    for k in kids: k.select_set(True)
    bpy.context.view_layer.objects.active=kids[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return o
def text3d(t,size,depth,m,loc,rot=(math.pi/2,0,0),bev=.02,align='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=bpy.data.fonts.load(A('assets/fonts/Montserrat-900.ttf'),check_existing=True); c.size=size; c.extrude=depth/2; c.bevel_depth=bev; c.bevel_resolution=3; c.align_x=align; c.materials.append(m)
    o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; return link(o)
def box(loc,dim,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=dim; o.data.materials.append(m); return o
def area(loc,to,sx,sy,e,c=(1,1,1),vis=True):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_glossy=vis; return link(o)
def world(c,s):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
def camera(loc,to,lens,f=None,focus=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o); bpy.context.scene.camera=o; c.clip_end=4000
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length
    return o
def render(out,scale,spp,alpha=False):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.sample_clamp_indirect=4; s.view_settings.view_transform='Standard'; s.render.film_transparent=alpha
    s.render.resolution_x=1080; s.render.resolution_y=1350; s.render.resolution_percentage=int(scale*100); s.render.image_settings.color_mode='RGBA' if alpha else 'RGB'; s.render.filepath=A(out); bpy.ops.render.render(write_still=True)
