"""Gee Tech "below the surface" world: soil, concrete, steel, fog, camera, render."""
import bpy, math, os, random
from mathutils import Vector, Matrix
A=os.path.abspath; FONT=A('assets/Montserrat-900.ttf')
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def lin(c): return (*[(v/255)**2.2 for v in c],1)
FOG=dict(col=(40,24,16),d=0,p=1.)
def base(rough=.6,spec=.3,metal=0.,col=(120,120,120),em=0.):
    m=bpy.data.materials.new('m'); m.use_nodes=True; T=m.node_tree; b=T.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=lin(col); I['Roughness'].default_value=rough; I['Specular IOR Level'].default_value=spec; I['Metallic'].default_value=metal; I['Emission Color'].default_value=lin(col); I['Emission Strength'].default_value=em
    return m,T,b
def fog(m):
    """Depth haze inside the material: free compared with a real volume."""
    if not FOG['d']: return m
    T=m.node_tree; N=T.nodes; o=N['Material Output']; s=o.inputs['Surface'].links[0].from_socket
    c=N.new('ShaderNodeCameraData'); d=N.new('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[1].default_value=FOG['d']; T.links.new(c.outputs['View Distance'],d.inputs[0])
    pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=FOG['p']; T.links.new(d.outputs[0],pw.inputs[0])
    e=N.new('ShaderNodeMath'); e.operation='MULTIPLY'; e.inputs[1].default_value=-1; T.links.new(pw.outputs[0],e.inputs[0]); x=N.new('ShaderNodeMath'); x.operation='EXPONENT'; T.links.new(e.outputs[0],x.inputs[0]); k=N.new('ShaderNodeMath'); k.operation='SUBTRACT'; k.inputs[0].default_value=1; T.links.new(x.outputs[0],k.inputs[1])
    lp=N.new('ShaderNodeLightPath'); g=N.new('ShaderNodeMath'); g.operation='MULTIPLY'; T.links.new(k.outputs[0],g.inputs[0]); T.links.new(lp.outputs['Is Camera Ray'],g.inputs[1])
    em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=lin(FOG['col']); em.inputs[1].default_value=FOG.get('e',1.); mx=N.new('ShaderNodeMixShader'); T.links.new(g.outputs[0],mx.inputs[0]); T.links.new(s,mx.inputs[1]); T.links.new(em.outputs[0],mx.inputs[2]); T.links.new(mx.outputs[0],o.inputs['Surface'])
    al=T.nodes['Principled BSDF'].inputs['Alpha']
    if al.is_linked:
        a=al.links[0].from_socket; T.links.remove(al.links[0]); tr=N.new('ShaderNodeBsdfTransparent'); m2=N.new('ShaderNodeMixShader'); T.links.new(a,m2.inputs[0]); T.links.new(tr.outputs[0],m2.inputs[1]); T.links.new(mx.outputs[0],m2.inputs[2]); T.links.new(m2.outputs[0],o.inputs['Surface'])
    return m
def pos(T):
    g=T.nodes.new('ShaderNodeNewGeometry'); return g.outputs['Position']
def opos(T): return T.nodes.new('ShaderNodeTexCoord').outputs['Object']
def noise(T,v,s,det=6,r=.6):
    n=T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=r; T.links.new(v,n.inputs['Vector']); return n.outputs['Fac']
def ramp(T,f,stops,interp='LINEAR'):
    r=T.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; r.color_ramp.interpolation=interp
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=lin(c)
    T.links.new(f,r.inputs[0]); return r.outputs['Color']
def bump(T,b,h,s=.5,d=.1):
    n=T.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value=s; n.inputs['Distance'].default_value=d; T.links.new(h,n.inputs['Height']); T.links.new(n.outputs[0],b.inputs['Normal'])
def mathn(T,op,a,b=None,k=None):
    n=T.nodes.new('ShaderNodeMath'); n.operation=op; T.links.new(a,n.inputs[0])
    if b is not None: T.links.new(b,n.inputs[1])
    elif k is not None: n.inputs[1].default_value=k
    return n.outputs[0]
def mul(T,a,b,f=1.):
    n=T.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type='MULTIPLY'; n.inputs[0].default_value=f; T.links.new(a,n.inputs[6]); T.links.new(b,n.inputs[7]); return n.outputs[2]
STRATA=[(0,(150,112,76)),(.05,(206,150,92)),(.16,(222,164,98)),(.17,(176,82,48)),(.33,(196,96,56)),(.34,(240,196,136)),(.46,(228,178,116)),(.47,(150,122,106)),(.63,(132,108,98)),(.64,(196,138,92)),(.78,(172,116,78)),(.79,(108,98,98)),(1,(80,74,80))]
# Lighter earth (client, 30 Dec): sand, cream and soft clay with white lines between the layers
WL=(252,248,240)
PALE=[(0,(206,182,152)),(.05,(232,210,176)),(.135,(236,216,184)),(.145,WL),(.172,WL),(.182,(216,172,134)),(.30,(226,186,150)),(.31,WL),(.334,WL),(.344,(244,228,202)),(.455,(238,218,188)),(.465,WL),(.488,WL),(.498,(212,196,178)),(.615,(204,188,170)),(.625,WL),(.648,WL),(.658,(232,204,168)),(.77,(224,190,156)),(.78,WL),(.80,WL),(.81,(212,200,188)),(1,(200,190,180))]
SOILS=[]; REDS={}
def soil(depth=40.,s=1.,wet=.75,rep=False):
    """Layered earth. Layers follow world z from 0 down to -depth."""
    m,T,b=base(wet,.25); P=pos(T); x=T.nodes.new('ShaderNodeSeparateXYZ'); T.links.new(P,x.inputs[0]); w=noise(T,P,.10*s,4,.55); w=mathn(T,'SUBTRACT',w,k=.5); w=mathn(T,'MULTIPLY',w,k=5.5/s)
    z=mathn(T,'ADD',x.outputs[2],w); z=mathn(T,'DIVIDE',z,k=-depth); z=mathn(T,'PINGPONG',z,k=1.) if rep else z; c=ramp(T,z,PALE if os.environ.get('PALE') else STRATA); SOILS.append((m,z,dict(FOG)))
    g=noise(T,P,2.2*s,10,.72); c=mul(T,c,ramp(T,g,[(.25,(150,144,138) if os.environ.get('PALE') else (120,112,105)),(.55,(225,222,218)),(.8,(255,255,255))]),.9)
    v=T.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1.5*s; T.links.new(P,v.inputs['Vector']); st=ramp(T,v.outputs['Distance'],[(0,(255,255,255)),(.16,(200,195,190)),(.22,(0,0,0))]); h=mathn(T,'ADD',g,st); T.links.new(c,b.inputs['Base Color']); bump(T,b,h,.9,.22/s); return fog(m)
def concrete(c=(150,148,144),s=1.):
    m,T,b=base(.7,.3); P=opos(T); a=noise(T,P,.7*s,8,.65); f=noise(T,P,9*s,4); d=[int(v*.62) for v in c]; T.links.new(mul(T,ramp(T,a,[(.3,d),(.62,c)]),ramp(T,f,[(.3,(205,205,205)),(.6,(255,255,255))])),b.inputs['Base Color']); bump(T,b,f,.35,.03/s); return fog(m)
def steel(c=(150,146,140),r=.32):
    m,T,b=base(r,.5,.55,c); P=opos(T); a=noise(T,P,1.6,8,.7); T.links.new(ramp(T,a,[(.32,(92,52,30)),(.5,c),(1,c)]),b.inputs['Base Color']); T.links.new(ramp(T,a,[(.3,(230,230,230)),(.55,(120,120,120))]),b.inputs['Roughness']); return fog(m)
def flat(c,r=.5,em=0.,metal=0.): return fog(base(r,.3,metal,c,em)[0])
def link(o,p=None): bpy.context.scene.collection.objects.link(o); o.parent=p; return o
def mesh(V,F,m,smooth=False,p=None,loc=(0,0,0)):
    me=bpy.data.meshes.new('x'); me.from_pydata(V,[],F); me.materials.append(m); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new('x',me); o.location=loc; return link(o,p)
def grid(w,h,nx,ny,fn,m): V=[fn(w*(i/nx-.5),h*(j/ny-.5)) for j in range(ny+1) for i in range(nx+1)]; F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; return mesh(V,F,m,True)
def box(x0,x1,y0,y1,z0,z1,m,bev=0,p=None):
    o=mesh([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,p=p)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    return o
def cyl(r,z0,z1,m,x=0,y=0,n=48,p=None,r2=None):
    r2=r if r2 is None else r2; V=[(R*math.cos(2*math.pi*i/n),R*math.sin(2*math.pi*i/n),z) for z,R in((z0,r),(z1,r2)) for i in range(n)]; F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))]
    o=mesh(V,F,m,p=p,loc=(x,y,0)); o.data.shade_smooth(); q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=.8; return o
def pic(img,w,h,loc,rot=(math.pi/2,0,0),em=0.,rough=.55,p=None,alpha=True,shadow=True,gain=None):
    m,T,b=base(rough,.15,0.,(255,255,255)); t=T.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(A(img),check_existing=True); t.extension='CLIP'; T.links.new(t.outputs[0],b.inputs['Base Color']); T.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=em
    if alpha: T.links.new(t.outputs[1],b.inputs['Alpha'])
    fog(m); me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for l,c in zip(u.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    me.materials.append(m); o=bpy.data.objects.new('p',me); o.location=loc; o.rotation_euler=rot; o.visible_shadow=shadow; return link(o,p)
def text(s,size,m,loc,ext=.2,bev=.02,rot=(math.pi/2,0,0),p=None,al='CENTER',sp=1.):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.font=bpy.data.fonts.load(FONT,check_existing=True); cu.size=size; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=2; cu.align_x=al; cu.space_character=sp; cu.materials.append(m); o=bpy.data.objects.new('t',cu); o.location=loc; o.rotation_euler=rot; return link(o,p)
def helix(r0,r1,z0,z1,turn,m,n=40,th=.06,p=None,x=0,y=0):
    V=[];F=[]; N=max(int(turn*n),4)
    for i in range(N+1):
        a=2*math.pi*i/n; z=z0+(z1-z0)*i/N
        for r,dz in((r0,0),(r1,.02),(r1,.02+th),(r0,th)): V.append((r*math.cos(a),r*math.sin(a),z+dz))
    for i in range(N):
        for k in range(4): a=i*4+k; b=i*4+(k+1)%4; F.append((a,b,b+4,a+4))
    o=mesh(V,F,m,True,p,(x,y,0)); q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=.8; return o
def area(loc,tgt,e,sz,c=(255,255,255),sy=None):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; l.color=lin(c)[:3]
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o); return o
def sun(d,e,c,ang=2.):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=lin(c)[:3]; l.angle=math.radians(ang); o=bpy.data.objects.new('s',l); o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler() if False else Vector(d).to_track_quat('-Z','Y').to_euler(); link(o); return o
def spot(loc,tgt,e,deg,c=(255,255,255),bl=.4,r=.3):
    l=bpy.data.lights.new('sp','SPOT'); l.energy=e; l.spot_size=math.radians(deg); l.spot_blend=bl; l.color=lin(c)[:3]; l.shadow_soft_size=r; o=bpy.data.objects.new('sp',l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o); return o
def sky(stops,e=1.,cam=True):
    """Vertical gradient: stops on elevation (0 = -90 deg, .5 = horizon, 1 = zenith)."""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; T=w.node_tree; g=T.nodes.new('ShaderNodeNewGeometry'); x=T.nodes.new('ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],x.inputs[0]); z=mathn(T,'MULTIPLY',x.outputs[2],k=-.5); z=mathn(T,'ADD',z,k=.5); T.links.new(ramp(T,z,stops),T.nodes['Background'].inputs[0]); T.nodes['Background'].inputs[1].default_value=e
def camera(loc,tgt,lens=40,dof=0,foc=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_width=36; c.sensor_fit='HORIZONTAL'; c.clip_end=2000; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o); bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True; c.dof.aperture_fstop=dof; c.dof.focus_distance=(Vector(foc or tgt)-Vector(loc)).length
    return o
def render(path,scale=1.,spp=24,threads=1,film=False,look='AgX - High Contrast',exp=0.):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=16; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
    r.threads_mode='FIXED'; r.threads=threads; r.resolution_x=1080; r.resolution_y=1350; r.resolution_percentage=int(scale*100); r.film_transparent=film; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA' if film else 'RGB'; s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exp; r.filepath=A(path); bpy.ops.render.render(write_still=True)

def vec(T,op,a,b):
    n=T.nodes.new('ShaderNodeVectorMath'); n.operation=op
    for i,v in enumerate((a,b)):
        if isinstance(v,tuple): n.inputs[i].default_value=v
        else: T.links.new(v,n.inputs[i])
    return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
LIGHT=(.86,.80,.70); LUM=(.2126,.7152,.0722); PK=16.
def soil_pass():
    """Turn the scene into a repaint pass: where the earth is (alpha), new earth colour / brightness of the old earth colour. Everything else becomes a cut-out."""
    sm_={m.name:(z,F) for m,z,F in SOILS}
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        T=m.node_tree; N=T.nodes; o=N.get('Material Output')
        if not o or not o.inputs['Surface'].links: continue
        if m.name in REDS:
            e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*[v/.78/PK for v in lin(REDS[m.name])[:3]],1); T.links.new(e.outputs[0],o.inputs['Surface'])
        elif m.name in sm_:
            z,F=sm_[m.name]; A_=vec(T,'MULTIPLY',ramp(T,z,STRATA),LIGHT); B_=vec(T,'MULTIPLY',ramp(T,z,PALE),LIGHT)
            if F['d']:
                c=N.new('ShaderNodeCameraData'); k=mathn(T,'POWER',mathn(T,'DIVIDE',c.outputs['View Distance'],k=F['d']),k=F['p']); k=mathn(T,'EXPONENT',mathn(T,'MULTIPLY',k,k=-1)); col=tuple(v*F.get('e',1.) for v in lin(F['col'])[:3]); cb=N.new('ShaderNodeCombineXYZ'); [T.links.new(k,i) for i in cb.inputs]; w=cb.outputs[0]; f=vec(T,'MULTIPLY',vec(T,'SUBTRACT',(1,1,1),w),col); A_,B_=(vec(T,'ADD',vec(T,'MULTIPLY',q,w),f) for q in(A_,B_))
            d=mathn(T,'MAXIMUM',vec(T,'DOT_PRODUCT',A_,LUM),k=.004); d=mathn(T,'MULTIPLY',d,k=PK); cb=N.new('ShaderNodeCombineXYZ'); [T.links.new(d,i) for i in cb.inputs]; e=N.new('ShaderNodeEmission'); T.links.new(vec(T,'DIVIDE',B_,cb.outputs[0]),e.inputs[0]); T.links.new(e.outputs[0],o.inputs['Surface'])
        else:
            h=N.new('ShaderNodeHoldout'); q=o.inputs['Surface'].links[0].from_node
            if q.type=='MIX_SHADER' and q.inputs[1].links and q.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT': T.links.new(h.outputs[0],q.inputs[2])
            else: T.links.new(h.outputs[0],o.inputs['Surface'])
def render_pass(path,scale,spp=6,threads=1):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=False; c.max_bounces=0; c.transparent_max_bounces=12; r.threads_mode='FIXED'; r.threads=threads; r.resolution_x=1080; r.resolution_y=1350; r.resolution_percentage=int(scale*100+.5); r.film_transparent=True; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='16'; r.image_settings.compression=5; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; r.filepath=A(path); bpy.ops.render.render(write_still=True)
