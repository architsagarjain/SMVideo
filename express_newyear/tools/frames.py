"""Key frames: .work/bl/bin/python tools/frames.py NAME SCALE% SPP THREADS OUT"""
import sys; sys.path.insert(0, 'tools'); from lib import *
from PIL import Image, ImageFont
name, scale, spp, th, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; R = np.random.default_rng(11)
s = reset(1080, 1350, spp, scale, th); PAGE = lambda: paper('page', img=T + 'p31.png', back='#fbf6ea', thin=.22)
def box(n, x, y, w, d, h, mats, k, z=0):
    v = [(x + sx * w / 2, y + sy * d / 2, z + q * h) for q in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; uv = []
    nx, ny = [(5, 14), (4, 10), (7, 16), (3, 12), (6, 9)][k]
    for i in range(4): u = max(1, round((w if i % 2 == 0 else d) / .42)) / nx; t = max(1, round(h / .52)) / ny; uv += [(0, 0), (u, 0), (u, t), (0, t)]
    uv += [(0, 0)] * 4; me = mesh(n, v, f, mats[0], uv=uv); me.data.materials.append(mats[1]); me.data.polygons[4].material_index = 1; return me
def city(cols, roof, est, hole=0, half=26, front=-6, hmax=11, lowfront=0):
    M = [[paper(f'f{c}{k}', c, img=T + f'fa{k}.png', emit=T + f'fe{k}.png', est=est, thin=0, uvs='UVMap') for k in range(5)] for c in cols]; Rf = [paper('r' + c, c, thin=0) for c in roof]; n = 0
    for gx in np.arange(-half, half + 1, 3.3):
        for gy in np.arange(front, 46, 3.5):
            if hole and abs(gx) < hole and gy < hole * 1.0: continue
            w, d = R.uniform(1.8, 2.6, 2); far = np.hypot(gx, gy) / 30; h = R.uniform(2.2, hmax) * (.75 + .5 * far); x, y = gx + R.uniform(-.25, .25), gy + R.uniform(-.3, .3); c, k = R.integers(len(cols)), R.integers(5); n += 1
            if lowfront: h = min(h, 1.2 + lowfront * max(0, np.hypot(gx, gy) - hole))
            if R.random() < .14:                                                   # a tower still going up: bare floors and columns
                for q in range(int(h / .62)):
                    z = q * .62; box('sl', x, y, w, d, .07, (Rf[c % len(Rf)],) * 2, 0, z + .55)
                    for sx in (-1, 0, 1):
                        for sy in (-1, 1): box('co', x + sx * w * .42, y + sy * d * .42, .09, .09, .55, (Rf[c % len(Rf)],) * 2, 0, z)
                continue
            box('b', x, y, w, d, h, (M[c][k], Rf[c % len(Rf)]), k); box('p', x, y, w + .14, d + .14, .1, (Rf[c % len(Rf)],) * 2, k, h)
            if R.random() < .5: box('t', x + .2, y, w * .45, d * .4, .5, (Rf[c % len(Rf)],) * 2, k, h)
def disc(r, mat, loc, n=64, th=.08, rot=(0, 0, 0)): a = np.linspace(0, 2 * np.pi, n, endpoint=False); return mesh('d', [(r * np.cos(t), 0, r * np.sin(t)) for t in a], [tuple(range(n))], mat, uv=[(.5 + .5 * np.cos(t), .5 + .5 * np.sin(t)) for t in a], loc=loc, solid=th, rot=rot)
def cloud(x, y, z, k, mat):
    for i, (dx, dz, r) in enumerate(((-1.9, -.1, .8), (-.8, .35, 1.15), (.6, .55, 1.35), (1.9, .1, .95), (2.8, -.2, .6), (0, -.25, 1.0))): disc(r * k, mat, (x + dx * k, y + i * .10, z + dz * k), th=.05)
def thread(x, y, z0, z1, mat): box('th', x, y, .015, .015, z1 - z0, (mat, mat), 0, z0)
def star(x, y, z, r, mat):
    v = [(0, -.25 * r, 0), (0, .25 * r, 0)] + [((r if i % 2 == 0 else r * .42) * np.sin(i * np.pi / 5), 0, (r if i % 2 == 0 else r * .42) * np.cos(i * np.pi / 5)) for i in range(10)]; mesh('st', v, [(0, 2 + (i + 1) % 10, 2 + i) for i in range(10)] + [(1, 2 + i, 2 + (i + 1) % 10) for i in range(10)], mat, loc=(x, y, z))
def night():
    world('#2a3f9c', .55); city(['#26389a', '#2f45b0', '#1e2f86', '#3a50bd'], ['#3148b4', '#263a9e', '#3d55c6'], 3.2); mesh('g', [(-90, -40, 0), (90, -40, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)], paper('gr', '#1a2872', thin=0))
    plane('sky', 420, 190, glow('sky', '#ffffff', 1.0, T + 'night.png'), loc=(0, 85, 62))
    for gx in np.arange(-26, 27, 3.3): area((gx + 1.65, 6, .8), (gx + 1.65, 6, 9), 3, 150, '#ff8f30')
def dawn(hole=7, clouds=((-15, 48, 20, 1.6), (21, 55, 19, 1.9), (2, 62, 16, 1.3))):
    world('#ffd9b8', .75); city(['#5a6fd0', '#7f8fe0', '#f0a070', '#4a5cc0', '#f6c49a'], ['#7486dd', '#f3b184', '#96a4ea'], 1.6, hole=hole, half=30, front=-3, hmax=8, lowfront=.42); mesh('g', [(-90, -40, 0), (90, -40, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)], paper('gr', '#f2b98e', thin=0)); area((-5, -16, 9), (0, 0, 6), 8, 900, '#fff2e2')
    plane('sky', 260, 120, glow('sky', '#ffffff', 1.15, T + 'dawn.png'), loc=(0, 85, 44)); sun((52, 0, -34), 4.2, '#ffd8a8', 3); W = paper('cl', '#fff3e6', thin=.3)
    [cloud(*c, W) for c in clouds]
def realcrane(H, loc, fold=0., mat=None):
    """the client's 900-ton crane on card. fold 0 = open; >0 = the upper boom still pleated"""
    im = Image.open('assets/c900.png'); w = H * im.width / im.height; m = paper('real', '#ffffff', img=ROOT + '/assets/c900.png', back=None, thin=0, alpha=True); nt = m.node_tree; b = nt.nodes['Principled BSDF']; tx = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    nt.links.new(tx.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .85; b.inputs['Normal'].default_value = (0, 0, 0)
    for l in list(b.inputs['Normal'].links): nt.links.remove(l)
    z0 = .52; cuts = [0] + list(np.linspace(z0, 1, 15 if fold else 2)); y, z = 0., 0.; objs = []
    for i in range(len(cuts) - 1):
        a, c = cuts[i], cuts[i + 1]; L = (c - a) * H; t = 0 if i == 0 else fold * min(1, max(0, (i - 2) / 4)); q = t * (1 if i % 2 else -1); dy, dz = L * math.sin(q), L * math.cos(q); objs.append(mesh('rc', [(-w / 2, y, z), (w / 2, y, z), (w / 2, y + dy, z + dz), (-w / 2, y + dy, z + dz)], [(0, 1, 2, 3)], m, uv=[(0, a), (1, a), (1, c), (0, c)], loc=loc)); y, z = y + dy, z + dz
    return objs
def unfold(ang, w=6.4, rows=4):
    '''the page opening upwards, one row of panels at a time: ang = how far each row still leans forward (radians)'''
    h = w * 2720 / 1720 / rows; fr = paper('in', img=T + 'open.png', thin=0); nt = fr.node_tree; b = nt.nodes['Principled BSDF']; bk = paper('bk', img=T + 'p31.png', thin=0); y, z = 0., .02
    for i in range(rows):
        a = ang[i] + (.05 if i % 2 else -.04); y1, z1 = y - h * math.sin(a), z + h * math.cos(a)
        for c in (0, 1):
            x0, xm = (-w / 2, 0) if c == 0 else (0, w / 2); dy = .09                                    # the centre crease stands slightly proud
            Y = lambda x: -dy if x == 0 else 0
            v = [(x0, y + Y(x0), z), (xm, y + Y(xm), z), (xm, y1 + Y(xm), z1), (x0, y1 + Y(x0), z1)]; u0, u1 = (0, .5) if c == 0 else (.5, 1); mesh('f', v, [(0, 1, 2, 3)], fr, uv=[(u0, i / rows), (u1, i / rows), (u1, (i + 1) / rows), (u0, (i + 1) / rows)])
            n = Vector((0, math.cos(a), math.sin(a))) * .012; mesh('k', [Vector(p) + n for p in v], [(3, 2, 1, 0)], bk, uv=[(u0, 1), (u1, 1), (u1, 0), (u0, 0)])
        y, z = y1, z1
if name == 'A':       # the last page of the year lifts off the calendar
    world('#33479f', .35); plane('wall', 14, 14, paper('w', '#2b3f9e', thin=0, grain=.5), loc=(0, .16, 0)); plane('board', 2.5, 3.25, paper('bd', '#fbf7ee', thin=0), loc=(0, .06, .27), solid=.06)
    im = Image.open('assets/express-cranes-logo.png'); lw = 1.9; lg = paper('lg', '#ffffff', img=ROOT + '/assets/express-cranes-logo.png', thin=0, alpha=True); plane('logo', lw, lw * im.height / im.width, lg, loc=(0, .02, 1.52))
    for i in range(6): plane('st', 2.0, 2.0, paper(f's{i}', '#f3eee2', thin=0), loc=(.006 * (i % 3 - 1), .02 - i * .006, -.10 - .006 * i), solid=.003)
    plane('p1', 2.0, 2.0, paper('p1', img=T + 'p1.png', thin=0), loc=(0, -.02, -.12))
    n = 90; g = np.linspace(-1, 1, n + 1); V = []; UVs = []; ax = np.array([.62, -.78]); ax /= np.linalg.norm(ax); r0 = .46; c0 = -.10     # curl from the lower right corner
    for zz in g:
        for xx in g:
            d = max(0, xx * ax[0] + zz * ax[1] - c0); q = min(d / r0, 2.35); e = d - q * r0; al = r0 * math.sin(q) + e * math.cos(q); up = r0 * (1 - math.cos(q)) + e * math.sin(q); V.append((xx + (al - d) * ax[0], -up, zz + (al - d) * ax[1])); UVs.append(((xx + 1) / 2, (zz + 1) / 2))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; o = mesh('top', V, F, PAGE(), uv=UVs, loc=(0, -.035, -.12), solid=.004); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    k = paper('pin', '#2e3192', thin=0); disc(.035, k, (-.86, -.05, .80), th=.03); disc(.035, k, (.86, -.05, .80), th=.03)
    sun((58, 0, 38), 5.5, '#cfdcff', 1.2); G = paper('gobo', '#000000', thin=0); D = Euler([math.radians(a) for a in (58, 0, 38)]).to_matrix() @ Vector((0, 0, 1))       # window bars between moon and wall
    for a, w, h in ((-1.25, .16, 9), (1.35, .16, 9)): plane('g', w, h, G, loc=Vector((a, 0, 0)) + D * 7)
    plane('g', 9, .16, G, loc=Vector((0, 0, -.55)) + D * 7); area((-2.2, -2.6, -2.4), (0, 0, -.4), 1.2, 34, '#ff9a4a'); camera((.62, -4.6, -.55), (.0, 0, .16), lens=46, focus=(0, -.1, 0), f=1.6)
elif name == 'B':     # it folds itself above the city
    night(); sun((38, 0, 24), 2.6, '#c8d6ff', 2); bird('b', .52, PAGE(), loc=(-.1, 0, 15.6), rot=(math.radians(42), math.radians(-16), math.radians(-30)), sc=2.15); area((-3, -3, 12.5), (0, 0, 15), 2, 260, '#ffb06a'); area((3, -5, 19), (0, 0, 15), 2, 420, '#dfe8ff'); camera((1.0, -8.2, 20.6), (0, .9, 14.6), lens=40, focus=(0, -.6, 15.2), f=.9)
elif name == 'C':     # and flies
    night(); sun((55, 0, 20), 1.6, '#c8d6ff', 2); disc(15, glow('moon', '#fff0cc', 1.25), (3.4, 70, 19.5), th=.3); W = paper('cl', '#8ea0ea', thin=.4); cloud(-9, 44, 25, 1.5, W); cloud(13, 50, 22, 1.7, W); S = paper('stp', '#ffe6b0', thin=.4); TH = paper('thr', '#8c9be0', thin=0)
    for x, y, z, r in ((17, 44, 33, .8), (13.5, 50, 40, .6)): star(x, y, z, r, S); thread(x, y, z + r, 80, TH)
    bird('b', 2, PAGE(), flap=.30, loc=(-.25, 0, 15.75), rot=(math.radians(26), math.radians(-12), math.radians(-30)), sc=2.35); area((4, -5, 18), (0, 0, 15), 2.5, 560, '#eef2ff'); area((-2, -4, 10.5), (0, 0, 15), 2.5, 380, '#ff9f50'); camera((-.8, -9.2, 16.4), (.1, 0, 15.2), lens=38, focus=(0, -.6, 15.0), f=1.0)
elif name == 'D':     # it lands and opens into the real crane
    dawn(); unfold([.0, .07, .16, 2.12]); camera((-2.6, -14.6, 4.6), (.1, 0, 4.9), lens=47, focus=(0, 0, 4), f=2.2)
elif name == 'E':     # the wish
    dawn(clouds=((21, 55, 19, 1.9), (2, 62, 15.5, 1.3))); realcrane(11.6, (1.5, 0, .02)); P = PAGE()
    for i, (x, y, z, r, k, f) in enumerate(((-2.9, -4.5, 5.75, -26, 1.12, .34), (-6.0, 2, 8.0, -30, .66, .1), (-1.5, 4, 8.3, -22, .62, .42), (6.6, 3, 7.4, -34, .70, .3))): bird(f'b{i}', 2, P, flap=f, loc=(x, y, z), rot=(math.radians(26), math.radians(-12), math.radians(r)), sc=k)
    fn = bpy.data.fonts.load(ROOT + '/assets/outfit-800.ttf'); PF = ImageFont.truetype(ROOT + '/assets/outfit-800.ttf', 1000); LM = paper('let', '#ffffff', thin=0); q = LM.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = lin('#fff8ee'); q.inputs['Emission Strength'].default_value = .55; TH = paper('thr', '#ffffff', thin=0)
    for tx, x, z in (('Happy', -7.45, 13.15), ('New Year', -7.45, 10.35)):
        for q, ch in enumerate(tx):                                                                            # one card letter at a time, each on its own thread
            pre = bpy.data.curves.new('m', 'FONT'); pre.font = fn; pre.size = 3.05
            def wid(t): pre.body = t; o = bpy.data.objects.new('m', pre); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w
            if ch == ' ': continue
            xo = (PF.getlength(tx[:q + 1]) - PF.getlength(ch)) * wid('H') / (PF.getbbox('H')[2] - PF.getbbox('H')[0]) * 1.14; c = bpy.data.curves.new('L', 'FONT'); c.font = fn; c.size = 3.05; c.body = ch; c.extrude = .09; c.bevel_depth = .012; o = bpy.data.objects.new('L', c); o.location = (x + xo, 3.2 + .12 * (q % 2), z); o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(LM); bpy.context.collection.objects.link(o)
            if tx == 'Happy': thread(x + xo + wid(ch) / 2, 3.2 + .12 * (q % 2), z + 1.6, 24, TH)
    camera((-.3, -17.0, 3.6), (0, 0, 6.45), lens=43, focus=(1.3, 0, 4), f=3)
render(out)
