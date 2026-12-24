"""Blender helpers for the paper world (run with .work/bl/bin/python from the project root)"""
import bpy, math, sys, os, numpy as np
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, 'tools'); import origami as og
ROOT = os.getcwd(); T = ROOT + '/.work/tex/'
def lin(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c) + (1,)
def reset(W=1080, H=1350, spp=64, scale=100, threads=2):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03
    s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.transparent_max_bounces = 24; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 4
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, scale; s.render.threads_mode = 'FIXED'; s.render.threads = threads; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .35; s.render.image_settings.file_format = 'PNG'; s.render.use_persistent_data = True
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; return s
def world(col, st): n = bpy.context.scene.world.node_tree.nodes['Background']; n.inputs[0].default_value = lin(col); n.inputs[1].default_value = st
def paper(name, col='#ffffff', img=None, back=None, thin=.25, emit=None, est=0, alpha=False, uvs=None, grain=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; out = N['Material Output']; b.inputs['Roughness'].default_value = .82; b.inputs['Specular IOR Level'].default_value = .25
    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = lin(col); c = base.outputs[0]
    if img:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); t.extension = 'EXTEND' if not uvs else 'REPEAT'; x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(c, x.inputs[6]); L.new(t.outputs[0], x.inputs[7]); c = x.outputs[2]
        if uvs: u = N.new('ShaderNodeUVMap'); u.uv_map = uvs; L.new(u.outputs[0], t.inputs[0])
        if alpha: L.new(t.outputs[1], b.inputs['Alpha'])
    if back:
        g = N.new('ShaderNodeNewGeometry'); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(g.outputs['Backfacing'], x.inputs[0]); L.new(c, x.inputs[6]); x.inputs[7].default_value = lin(back); c = x.outputs[2]
    L.new(c, b.inputs['Base Color'])
    tc = N.new('ShaderNodeTexCoord'); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 42 * grain; no.inputs['Detail'].default_value = 5; bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .10; bu.inputs['Distance'].default_value = .02; L.new(tc.outputs['Object'], no.inputs['Vector']); L.new(no.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    if emit:
        e = N.new('ShaderNodeTexImage'); e.image = bpy.data.images.load(emit, check_existing=True); e.extension = 'REPEAT'; L.new(e.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = est
    if thin:
        tr = N.new('ShaderNodeBsdfTranslucent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = thin; L.new(c, tr.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def blend(m, img2, uv=None):
    """adds a second picture to a paper material; returns the node whose factor crosses from the first to the second"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; t1 = [n for n in N if n.type == 'TEX_IMAGE'][0]; t2 = N.new('ShaderNodeTexImage'); t2.image = bpy.data.images.load(img2, check_existing=True); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; to = [l.to_socket for l in t1.outputs[0].links]
    for q in to: L.new(x.outputs[2], q)
    L.new(t1.outputs[0], x.inputs[6]); L.new(t2.outputs[0], x.inputs[7]); x.inputs[0].default_value = 0; return x.inputs[0]
def glow(name, col, st, img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = lin(col); e.inputs[1].default_value = st; nt.links.new(e.outputs[0], o.inputs[0])
    if img: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); t.extension = 'EXTEND'; nt.links.new(t.outputs[0], e.inputs[0])
    return m
def mesh(name, v, f, mat, uv=None, loc=(0, 0, 0), rot=(0, 0, 0), sc=1, solid=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(int(i) for i in q) for q in f]); me.update()
    if uv is not None:
        l = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = tuple(uv[vi]) if len(uv) == len(v) else tuple(uv[li])
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3 if not hasattr(sc, '__len__') else sc
    if mat: me.materials.append(mat)
    if solid: q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = solid; q.offset = 0
    return o
def plane(name, w, h, mat, **k): return mesh(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], mat, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], **k)
_wind = None
def bird(name, s, mat, flap=0., **k):
    """origami page at fold state s (0 page, 1 bird base, 2 crane); page side in length 2"""
    global _wind
    x = og.state(s, flap); idx = {n: i for i, n in enumerate(og.KEYS)}; fl = og.arr(og.FLAT); F = []
    for f in og.FACES:
        q = [idx[n] for n in f]; p = fl[q]; a = sum(p[i][0] * p[(i + 1) % len(q)][1] - p[(i + 1) % len(q)][0] * p[i][1] for i in range(len(q))); F.append(q if a > 0 else q[::-1])
    F2 = []
    for q in F: F2 += [tuple(q)] if len(q) == 3 else [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    return mesh(name, x, F2, mat, uv=og.UV, solid=.007, **k)
def sun(rot, st, col='#ffffff', ang=2): l = bpy.data.lights.new('sun', 'SUN'); l.energy = st; l.color = lin(col)[:3]; l.angle = math.radians(ang); o = bpy.data.objects.new('sun', l); o.rotation_euler = [math.radians(a) for a in rot]; bpy.context.collection.objects.link(o); return o
def area(loc, at, size, st, col='#ffffff'): l = bpy.data.lights.new('a', 'AREA'); l.energy = st; l.color = lin(col)[:3]; l.size = size; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o
def camera(loc, at, lens=50, focus=None, f=2.8, roll=0):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_fit = 'HORIZONTAL'; o = bpy.data.objects.new('c', c); o.location = loc; q = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y'); o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.clip_end = 500
    if focus is not None: c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus) - Vector(loc)).length; c.dof.aperture_fstop = f
    return o
def render(path): bpy.context.scene.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
