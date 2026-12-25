"""3D remote modelled on the client's SYSCA transmitter. out.png [res_scale] [samples]"""
import bpy, sys, math
out=sys.argv[1]; sc=float(sys.argv[2]); spp=int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; s=C.scene
def mat(n,c,r=.35,coat=0.,metal=0.,em=0.):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*[(v/255)**2.2 for v in c],1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat*.35; b.inputs['Coat Roughness'].default_value=.08; b.inputs['Specular IOR Level'].default_value=.22
    if em: b.inputs['Emission Color'].default_value=b.inputs['Base Color'].default_value; b.inputs['Emission Strength'].default_value=em
    return m
root=bpy.data.objects.new('root',None); s.collection.objects.link(root)
def outline(w,h,r,top=1.,n=14):
    P=[]
    for cx,cy,a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); P.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return [(x*(1+(top-1)*(y/h+.5)),y) for x,y in P]
def slab(name,pts,z0,z1,bev,m,loc=(0,0)):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,(x,y) in zip(sp.points,pts): p.co=(x,y,0,1)
    sp.use_cyclic_u=True; cu.extrude=max((z1-z0)/2-bev,.001); cu.bevel_depth=bev; cu.bevel_resolution=6; cu.offset=-bev
    o=bpy.data.objects.new(name,cu); o.location=(*loc,(z0+z1)/2); o.data.materials.append(m); o.parent=root; s.collection.objects.link(o); return o
def decal(img,w,h,loc,z,r=.3,coat=.5,em=0.):
    me=bpy.data.meshes.new(img); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for l,c in zip(uv.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    m=bpy.data.materials.new(img); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']; t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(bpy.path.abspath(f'//{img}') if 0 else __import__('os').path.abspath(f'.work/tex/{img}.png'))
    N.links.new(t.outputs['Color'],b.inputs['Base Color']); N.links.new(t.outputs['Alpha'],b.inputs['Alpha']); b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=coat*.2; b.inputs['Specular IOR Level'].default_value=.18; b.inputs['Coat Roughness'].default_value=.1
    if em: N.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=em
    o=bpy.data.objects.new(img,me); o.location=(*loc,z); me.materials.append(m); o.parent=root; s.collection.objects.link(o)
Y=mat('yel',(247,178,12),.34,.35); K=mat('blk',(20,20,22),.42,.15); KG=mat('blkg',(14,14,16),.22,.5); R=mat('red',(222,18,22),.25,.6); G=mat('grn',(16,160,46),.25,.6,0,.12)
MR=mat('mar',(128,4,12),.3,.5); MY=mat('ky',(250,186,26),.3,.5)
W,H,T=6.5,10.35,.94
slab('rim',outline(W+.34,H+.34,1.25,T),-1.25,.02,.3,K); slab('body',outline(W,H,1.15,T),-.9,.42,.34,Y)
for i in range(30):                                     # ribbed rubber grip
    y=-4.0+i*.27
    if -.9<y<.9 : continue
    for sd in(-1,1):
        x=sd*(W+.34)/2*(1+(T-1)*(y/H+.5)); slab('rib',[(-.09,-.075),(.09,-.075),(.09,.075),(-.09,.075)],-.95,-.12,.03,K,(x-sd*.035,y))
slab('pan',outline(4.9,.86,.42),.4,.47,.02,MR,(0,4.38)); decal('panel',4.88,.851,(0,4.38),.475)
KW,KH=2.74,2.02
for i in range(6):
    x=(-1,1)[i%2]*1.5; y=2.82-(i//2)*2.17
    slab('key',outline(KW,KH,.52),.36,.80,.13,KG,(x,y)); slab('cap',outline(2.40,1.70,.38),.78,.88,.05,MR if i%2==0 else MY,(x,y)); decal(f'k{i}',2.26,1.68,(x,y),.886)
def disc(r,n=96): return [(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
yb=-3.83; slab('sb',disc(.80),.3,.86,.03,K,(-1.5,yb)); slab('stop',[(r*math.cos(t),r*math.sin(t)) for i in range(240) for t in[2*math.pi*i/240] for r in[1.08+.018*math.cos(40*t)]],.8,1.12,.05,R,(-1.5,yb)); slab('dome',disc(1.0),1.05,1.36,.15,R,(-1.5,yb)); decal('stop',1.72,1.72,(-1.5,yb),1.366)
slab('gr',disc(1.06),.36,.70,.12,KG,(1.5,yb)); slab('green',disc(.86),.6,.98,.12,G,(1.5,yb)); decal('start',1.66,1.66,(1.5,yb),.985)
root.rotation_euler=(math.radians(-7),math.radians(11),math.radians(-2.2))
cam=bpy.data.cameras.new('c'); cam.lens=95; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; co=bpy.data.objects.new('c',cam); co.location=(0,0,31.5); s.collection.objects.link(co); s.camera=co
def area(loc,sz,e,c=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sz; l.size_y=sy or sz; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(-__import__('mathutils').Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
area((-9,9,13),7,1500,(1,.98,.95)); area((11,2,9),3,520,(1,.95,.9),12); area((0,-12,10),10,350); area((-12,-2,4),2,350,(1,1,1),12)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.95,.96,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.render.film_transparent=True; s.view_settings.view_transform='Standard'
s.render.resolution_x=1600; s.render.resolution_y=2400; s.render.resolution_percentage=int(100*sc); s.render.image_settings.color_mode='RGBA'; s.render.filepath=__import__('os').path.abspath(out); bpy.ops.render.render(write_still=True)
