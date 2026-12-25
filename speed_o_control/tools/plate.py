"""Draft backdrop: bright out-of-focus crane hall with a round podium. out.png scale samples. A photo plate can replace it."""
import bpy, sys, math, os, random
out=sys.argv[1]; sc=float(sys.argv[2]); spp=int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; random.seed(4)
def mat(c,r=.5,em=0,metal=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; col=(*[(v/255)**2.2 for v in c],1); b.inputs['Base Color'].default_value=col; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    if em: b.inputs['Emission Color'].default_value=col; b.inputs['Emission Strength'].default_value=em
    return m
def box(x,y,z,a,b,c,m): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(a,b,c); o.data.materials.append(m); return o
def cyl(x,y,z,r,h,m,bev=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,z),vertices=160); o=bpy.context.object; o.data.materials.append(m)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=5; q.limit_method='ANGLE'
    bpy.ops.object.shade_smooth_by_angle(); return o
W=mat((236,238,242),.6); FL=mat((226,228,233),.16); ST=mat((186,190,198),.5); YL=mat((248,180,20),.4); WN=mat((255,255,255),.5,1.15); GL=mat((255,140,40),.5,1.25); PW=mat((246,246,248),.28); MR=mat((110,4,10),.35); DK=mat((40,42,46),.5)
box(0,20,-.05,60,60,.1,FL); box(0,38,7,60,.2,16,W)
for sd in(-1,1):
    for i in range(7):
        y=6+i*5; box(sd*8.6,y,4.4,.45,.55,8.8,ST); box(sd*9.6,y+2.5,5.4,.1,4.0,3.6,WN); box(sd*9.8,y+2.5,1.4,.1,5,3,W)
    box(sd*8.1,20,7.0,.5,36,.55,YL)
for i in range(7): box(0,6+i*5,9.6,18,.3,.35,ST); box(-3.6,8+i*5,9.9,2.6,1.0,.05,WN); box(3.6,8+i*5,9.9,2.6,1.0,.05,WN)
for i in range(6): box(-6.5+i*2.6,37.8,5.6,2.0,.1,4.2,WN)
box(0,17,6.7,16,.7,.95,YL); box(0,19,6.7,16,.7,.95,YL); box(5.2,18,7.35,1.8,2.2,.7,mat((30,110,190))); cyl(5.2,17.2,5.2,.05,2.6,DK); cyl(5.2,17.2,3.9,.32,.6,YL)
cyl(-1.70,.35,.06,1.16,.12,PW,.03); cyl(-1.70,.35,.135,1.09,.03,GL); cyl(-1.70,.35,.215,1.05,.15,PW,.03)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; co.location=(0,-6.2,2.45); co.rotation_euler=(math.radians(87.2),0,0); cam.lens=40; cam.dof.use_dof=True; cam.dof.focus_distance=6.6; cam.dof.aperture_fstop=.22
def area(loc,sz,e,rot):
    l=bpy.data.lights.new('a','AREA'); l.size=sz; l.energy=e; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=rot; s.collection.objects.link(o)
area((0,2,9),9,170,(0,0,0)); area((-5,-4,6),4,95,(math.radians(50),0,math.radians(-40)))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.95,.97,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.62
s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.view_settings.view_transform='Standard'
s.render.resolution_x=1200; s.render.resolution_y=1200; s.render.resolution_percentage=int(100*sc); s.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
