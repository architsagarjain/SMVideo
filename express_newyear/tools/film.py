"""Moving shots: .work/bl/bin/python tools/film.py SHOT FIRST LAST OUTDIR SCALE% SPP THREADS [STEP]
calendar 0..75, night 0..180 (page folds, flies), dawn 0..195 foreground only on transparent; plate = the dawn city behind it."""
import sys; sys.path.insert(0, 'tools'); from lib import *; import frames as fr; from shots import *
from mathutils import Quaternion
shot, a, b, out, scale, spp, th = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]); step = int(sys.argv[8]) if len(sys.argv) > 8 else 1; s = reset(1080, 1350, spp, scale, th); os.makedirs(out, exist_ok=True)
cl = lambda x: max(0., min(1., x)); io = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(cl(x)); eo = lambda x: 1 - (1 - cl(x)) ** 3; ei = lambda x: cl(x) ** 2.4; mix = lambda p, q, t: p + (q - p) * t
seg = lambda f, x, y: cl((f - x) / (y - x))
def keys(f, ks):
    """smooth path through (frame, values...)"""
    ks = [(k[0], np.array(k[1], float)) for k in ks]
    if f <= ks[0][0]: return ks[0][1]
    for (x, p), (y, q) in zip(ks, ks[1:]):
        if f <= y: return p + (q - p) * io((f - x) / (y - x))
    return ks[-1][1]
E3 = lambda r: Euler([math.radians(x) for x in r]).to_quaternion()
def setv(o, v): o.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); o.data.update()
def pose(o, loc, q, k): o.rotation_mode = 'QUATERNION'; o.location = loc; o.rotation_quaternion = q; o.scale = (k,) * 3
def aim(c, loc, at, roll=0): c.location = loc; c.rotation_euler = ((Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler()
r2 = 2 ** .5; UP = Matrix(((1 / r2, -1 / r2, 0), (0, 0, -1), (1 / r2, 1 / r2, 0))).to_quaternion()                    # page upright, print towards us
PAGE = lambda: paper('page', img=T + 'p31.png', back='#fbf6ea', thin=.22)
if shot == 'calendar':
    fr.R = np.random.default_rng(11); world('#33479f', .35); plane('wall', 14, 14, paper('w', '#2b3f9e', thin=0, grain=.5), loc=(0, .16, 0)); plane('board', 2.5, 3.25, paper('bd', '#fbf7ee', thin=0), loc=(0, .06, .27), solid=.06)
    im = fr.Image.open('assets/express-cranes-logo.png'); plane('logo', 1.9, 1.9 * im.height / im.width, paper('lg', '#ffffff', img=ROOT + '/assets/express-cranes-logo.png', thin=0, alpha=True), loc=(0, .02, 1.52))
    for i in range(6): plane('st', 2.0, 2.0, paper(f's{i}', '#f3eee2', thin=0), loc=(.006 * (i % 3 - 1), .02 - i * .006, -.10 - .006 * i), solid=.003)
    plane('p1', 2.0, 2.0, paper('p1', img=T + 'p1.png', thin=0), loc=(0, -.02, -.12)); n = 70; g = np.linspace(-1, 1, n + 1); X, Z = [q.ravel() for q in np.meshgrid(g, g)]; ax = np.array([.62, -.78]); ax /= np.linalg.norm(ax)
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    def sheet(c0, r0, qm=2.35): d = np.maximum(0, X * ax[0] + Z * ax[1] - c0); q = np.minimum(d / r0, qm); e = d - q * r0; al = r0 * np.sin(q) + e * np.cos(q); up = r0 * (1 - np.cos(q)) + e * np.sin(q); return np.stack([X + (al - d) * ax[0], -up, Z + (al - d) * ax[1]], 1)
    top = mesh('top', sheet(2, .5), F, PAGE(), uv=np.stack([(X + 1) / 2, (Z + 1) / 2], 1), solid=.004); [setattr(p, 'use_smooth', True) for p in top.data.polygons]; k = paper('pin', '#2e3192', thin=0); pins = [fr.disc(.035, k, (x, -.05, .80), th=.03) for x in (-.86, .86)]
    sun((58, 0, 38), 5.5, '#cfdcff', 1.2); G = paper('gobo', '#000000', thin=0); D = Euler([math.radians(q) for q in (58, 0, 38)]).to_matrix() @ Vector((0, 0, 1))
    for q, w, h in ((-1.25, .16, 9), (1.35, .16, 9)): plane('g', w, h, G, loc=Vector((q, 0, 0)) + D * 7)
    plane('g', 9, .16, G, loc=Vector((0, 0, -.55)) + D * 7); area((-2.2, -2.6, -2.4), (0, 0, -.4), 1.2, 34, '#ff9a4a'); cam = camera((.62, -4.6, -.55), (0, 0, .16), lens=46, focus=(0, -.1, 0), f=1.8)
    def draw(f):
        t = io(seg(f, 6, 44)); go = ei(seg(f, 41, 63)); setv(top, sheet(mix(1.44, -1.15, t) + .02 * math.sin(f * .5) * (t > 0), mix(.42, .62, t) + go * .8, mix(2.2, 2.5, t) * (1 - .55 * go)))
        pose(top, (mix(0, -.9, go), -.035 - 3.6 * go, -.12 + 3.4 * go), E3((-50 * go, 18 * go, 14 * go)), 1); top.hide_render = f > 63
        for i, p in enumerate(pins): q = seg(f, 40 + i, 54 + i); p.location = (p.location.x, -.05 - .5 * q, .80 - 3.2 * q * q + .5 * q); p.hide_render = q >= 1
        z = io(f / 75); aim(cam, (mix(.80, .40, z), mix(-5.0, -4.35, z), mix(-.75, -.35, z)), (0, 0, mix(.12, .10, z)))
elif shot == 'night':
    fr.R = np.random.default_rng(11); world('#2a3f9c', .55); fr.city(['#26389a', '#2f45b0', '#1e2f86', '#3a50bd'], ['#3148b4', '#263a9e', '#3d55c6'], 3.2, half=33, front=-13); mesh('g', [(-90, -40, 0), (90, -40, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)], paper('gr', '#1a2872', thin=0)); mesh('g2', [(-35, -14, .03), (35, -14, .03), (35, 42, .03), (-35, 42, .03)], [(0, 1, 2, 3)], glow('street', '#e8691c', .20))
    sky = plane('sky', 460, 200, glow('sky', '#ffffff', 1.0, T + 'night.png'), loc=(0, 85, 62)); W = paper('cl', '#8ea0ea', thin=.4); S = paper('stp', '#ffe6b0', thin=.4); TH = paper('thr', '#8c9be0', thin=0); far = [sky, fr.disc(15, glow('moon', '#fff0cc', 1.25), (3.4, 70, 19.5), th=.3)]; n0 = len(bpy.data.objects); known = set(bpy.data.objects)
    fr.cloud(-9, 44, 25, 1.5, W); fr.cloud(13, 50, 22, 1.7, W); fr.cloud(-20, 52, 31, 1.8, W); fr.cloud(27, 50, 30, 1.6, W); mid = [o for o in bpy.data.objects if o not in known]; known = set(bpy.data.objects)
    for x, y, z, r in ((17, 44, 33, .8), (13.5, 50, 40, .6), (-11, 46, 41, .7), (-15, 44, 35, .5), (5, 48, 46, .5)): fr.star(x, y, z, r, S); fr.thread(x, y, z + r, 80, TH)
    far += [o for o in bpy.data.objects if o not in known]; base = {o: o.location.copy() for o in far + mid}; sun((50, 0, 22), 2.2, '#c8d6ff', 2); L1 = area((4, -5, 18), (0, 0, 15), 2.5, 520, '#eef2ff'); L2 = area((-2, -4, 10.5), (0, 0, 15), 2.5, 360, '#ff9f50'); o = bird('b', 0, PAGE()); cam = camera((0, -9, 16), (0, 0, 15), lens=40, focus=(0, 0, 15), f=1.0); l0 = [L.location.copy() for L in (L1, L2)]
    def draw(f):
        st = .56 * io(seg(f, 14, 34)) + .44 * io(seg(f, 37, 54)) + io(seg(f, 58, 84)); fly = seg(f, 78, 108); u = max(0, f - 82); tr = Vector((.052, .022, 0)) * (u * u / (u + 22.)) * 1.35
        flap = fly * (.16 + .34 * math.sin((f - 84) * 2 * math.pi / 26)); setv(o, og.state(st, flap)); q = Quaternion(keys(f, [(-20, E3((96, 34, -78))), (32, E3((42, -16, -30))), (50, E3((14, -12, -24))), (64, E3((30, -12, -26))), (96, E3((26, -12, -30)))])).normalized()
        p = Vector(keys(f, [(0, (.9, -1.6, 19.9)), (34, (0, 0, 16.0)), (62, (-.1, 0, 15.45)), (100, (-.25, 0, 15.75))])) + Vector((0, 0, .16 * math.sin(f * .11) - fly * .14 * math.sin((f - 84) * 2 * math.pi / 26 + 1.2))); wob = E3((4 * math.sin(f * .13), 5 * math.sin(f * .10 + 1), 0)); pose(o, p + tr, q @ wob, mix(2.15, 2.35, fly))
        c = Vector(keys(f, [(0, (1.6, -7.6, 23.6)), (58, (1.0, -8.2, 20.5)), (112, (-.8, -9.2, 16.4)), (180, (-1.7, -9.0, 15.7))])); t = Vector(keys(f, [(0, (.2, 1.2, 18.6)), (58, (0, .9, 14.6)), (112, (.1, 0, 15.3)), (180, (.35, 0, 15.75))])); aim(cam, c + tr, t + tr); cam.data.dof.focus_distance = (p - c).length - .5
        for x in far: x.location = base[x] + tr
        for x in mid: x.location = base[x] + tr * .8
        for L, l in zip((L1, L2), l0): L.location = l + tr
elif shot == 'plate': fr.R = np.random.default_rng(11); fr.dawn(hole=9, clouds=((-17, 58, 17, 1.5), (25, 56, 15, 1.7))); camera(*E_CAM[:2], lens=E_CAM[2], focus=(1.3, 0, 4), f=3); draw = lambda f: None
elif shot == 'dawn':
    s.render.film_transparent = True; world('#ffd9b8', .75); sun((52, 0, -34), 4.2, '#ffd8a8', 3); area((-5, -16, 9), (0, 0, 6), 8, 900, '#fff2e2'); cam = camera(*E_CAM[:2], lens=E_CAM[2]); g = mesh('g', [(-60, -40, 0), (60, -40, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], paper('gr', '#f2b98e', thin=0)); g.is_shadow_catcher = True
    P = PANEL; cx, cy = CRANE['x'], CRANE['y'] - .02; inn = paper('in', img=T + 'open.png', back='#fbf6ea', thin=0); fade = blend(inn, T + 'blank.png'); pg = PAGE(); hero = bird('hero', 2, pg); bk = paper('bk', img=T + 'p31.png', thin=0); bl = paper('bl', '#fbf6ea', thin=0); q4 = [(0, 0), (1, 0), (1, 1), (0, 1)]; pan = []
    for c in (-1, 0, 1):
        for rr in (0, 1): uv = [((c + 1 + u) / 3, (rr + v) / 2) for u, v in q4]; F = mesh('f', [(0, 0, 0)] * 4, [(0, 1, 2, 3)], inn, uv=uv); K = mesh('k', [(0, 0, 0)] * 4, [(3, 2, 1, 0)], bk if (c == 0 and rr) else bl, uv=[(0, 1), (1, 1), (1, 0), (0, 0)]); pan.append((c, rr, F, K))
    # the six squares then fold themselves into six birds; four stay in the sky, two leave
    goal = {(1, 1): ((3.9, -2, 8.0), -30, 1.15, .32), (0, 1): ((6.6, 5, 11.7), -26, .56, .05), (-1, 1): ((-5.6, 1, 7.9), -32, .74, .38), (0, 0): ((-1.2, 3, 7.6), -28, .62, .1), (1, 0): ((13, 2, 13), -30, .8, .2), (-1, 0): ((9.5, 9, 17), -30, .7, .2)}; order = [(1, 1), (-1, 1), (0, 1), (1, 0), (-1, 0), (0, 0)]; flock = []
    for i, k in enumerate(order): c, rr = k; m = paper(f'kite{i}', img=T + 'blank.png', back='#fbf6ea', thin=0); flock.append((i, k, bird(f'k{i}', 0, m), blend(m, T + 'kite.png')))
    fn = bpy.data.fonts.load(ROOT + '/assets/outfit-800.ttf'); PF = fr.ImageFont.truetype(ROOT + '/assets/outfit-800.ttf', 1000); LM = paper('let', '#ffffff', thin=0); pb = LM.node_tree.nodes['Principled BSDF']; pb.inputs['Emission Color'].default_value = lin('#fff8ee'); pb.inputs['Emission Strength'].default_value = .55; TH = paper('thr', '#ffffff', thin=0); LS = 3.5; let = []
    def cur(ch): c = bpy.data.curves.new('L', 'FONT'); c.font = fn; c.size = LS; c.body = ch; c.extrude = .09; c.bevel_depth = .012; o = bpy.data.objects.new('L', c); o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(LM); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); return o
    h = cur('H'); K1 = h.dimensions.x / (PF.getbbox('H')[2] - PF.getbbox('H')[0]) * 1.14; bpy.data.objects.remove(h); n = 0
    for tx, x, z, y0 in (('Happy', -7.6, 13.5, 3.2), ('New Year', -7.6, 10.35, 3.55)):
        for i, ch in enumerate(tx):
            if ch == ' ': continue
            o = cur(ch); xo = (PF.getlength(tx[:i + 1]) - PF.getlength(ch)) * K1; y = y0 + .12 * (i % 2); w = o.dimensions.x; t = fr.box('th', 0, 0, .022, .022, 22, (TH, TH), 0, 0); o.visible_shadow = t.visible_shadow = False; up = LS * (.70 if ch in 'HNY' else .50); let.append((o, t, x + xo, y, z, w, up, (108 if y0 < 3.4 else 118) + 3 * i)); n += 1
    def panel(c, rr, side, top):
        sa = (1 - side) * math.pi * .985
        def at(u, v):
            Y, Z = (0, P * v) if rr == 0 else (-P * v * math.sin(top), P * (1 + v * math.cos(top))); X = (u - .5) * P
            if c: d = (u if c > 0 else 1 - u) * P; X = c * (P / 2 + d * math.cos(sa)); Y += d * math.sin(sa)
            return Vector((cx + X, cy + Y, Z + .02))
        return [at(*q) for q in q4]
    def draw(f):
        land = seg(f, 0, 34); sf = 2 - io(seg(f, 20, 34)) - io(seg(f, 33, 45)); H = Vector((cx, cy - .03, P / 2 + .02)); fl = 1 - seg(f, 14, 24); w = 2 * math.pi / 22
        p = Vector(keys(f, [(-1, (-6.4, 4.0, 11.6)), (22, (-.6, -1.7, 5.4)), (42, tuple(H))])); q = E3((26, -12, -30 + 8 * fl)).slerp(UP, io(seg(f, 18, 42))); setv(hero, og.state(sf, fl * (.14 + .36 * math.sin(f * w)))); pose(hero, p, q, mix(1.7, P / 2, io(seg(f, 8, 40)))); hero.hide_render = f >= 47
        side = io(seg(f, 47, 63)); top = math.pi * .992 * (1 - io(seg(f, 60, 82))); flat = f >= 82
        for c, rr, F, K in pan:
            i = order.index((c, rr)); on = 47 <= f < 90 + 3 * i; F.hide_render = K.hide_render = not on
            if on: v = panel(c, rr, side, 0 if flat else top); n = (v[1] - v[0]).cross(v[3] - v[0]).normalized() * -.012; setv(F, v); setv(K, [x + n for x in v])
        fade.default_value = seg(f, 82, 90)
        for i, (c, rr), o, kf in flock:
            t0 = 90 + 3 * i; o.hide_render = f < t0
            if f < t0: continue
            kf.default_value = seg(f, t0, t0 + 10); g, rz, k, fa = goal[(c, rr)]; e = io(seg(f, t0 + 6, t0 + 52)); st = io(seg(f, t0, t0 + 16)) + io(seg(f, t0 + 14, t0 + 30)); A = Vector((cx + c * P, cy - .02, P * (rr + .5) + .02)); m = seg(f, t0 + 24, t0 + 34); ph = (f + 7 * i) * 2 * math.pi / (24 + 2 * i)
            loc = A.lerp(Vector(g), e) + Vector((0, 1.6 * math.sin(math.pi * seg(f, t0, t0 + 46)), 1.0 * math.sin(math.pi * e))) + Vector((.012 * max(0, f - t0 - 50), 0, .10 * math.sin(ph + 1.4) * m)); setv(o, og.state(st, m * (.14 + .30 * math.sin(ph)))); pose(o, loc, UP.slerp(E3((26, -12, rz)), io(seg(f, t0 + 2, t0 + 34))), mix(P / 2, k, io(seg(f, t0 + 4, t0 + 46))))
        for o, t, x, y, z, w, up, t0 in let:
            u = seg(f, t0, t0 + 22); d = 11 * (1 - eo(u)) + .30 * math.exp(-max(0, f - t0 - 14) * .13) * math.sin(max(0, f - t0 - 14) * .42) * (f > t0 + 14); an = .05 * math.exp(-max(0, f - t0 - 8) * .05) * math.sin((f - t0) * .22 + x); o.hide_render = t.hide_render = f < t0
            px, pz = x + w / 2, z + 20 + d; o.rotation_euler = (math.pi / 2, an, 0); R = Matrix.Rotation(an, 4, 'Y'); o.location = Vector((px, y, pz)) + R @ Vector((-w / 2, 0, -20)); t.rotation_euler = (0, an, 0); t.location = Vector((px, y + .02, pz)) + R @ Vector((0, 0, -20 + up))
if spp <= 16: s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.7
if spp <= 16:                                       # motion settings: quick denoiser, one light bounce, no procedural grain except on what is close to the lens
    s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = 'BALANCED'; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 1; s.render.image_settings.compression = 5
    for m in bpy.data.materials:
        if m.use_nodes and not m.name.startswith(('page', 'w', 'bd')): [m.node_tree.links.remove(l) for l in list(m.node_tree.links) if l.to_socket.name == 'Normal']
for f in range(a, b + 1, step):
    if not os.path.exists(f'{out}/{f:04d}.png'): draw(f); render(f'{out}/.t{a}.png'); os.replace(f'{out}/.t{a}.png', f'{out}/{f:04d}.png')
