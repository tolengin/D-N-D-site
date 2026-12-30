# Menü taslağı: hanın penceresi, dışarıda karlı orman (taslak; siteye girmez)
#   python araclar/agir.py blender araclar/menu/pencere.py -- <genişlik> <örnek> <a|b|c ...>
import bpy, bmesh, math, random, sys, pathlib
from mathutils import Vector, Matrix
ek = sys.argv[sys.argv.index('--') + 1:]; W, ORNEK, KAM = int(ek[0]), int(ek[1]), ek[2:]      # kamera adının sonunda '-' varsa mumlar sönük
D = pathlib.Path(__file__).resolve().parents[2] / 'gorseller/acilis/menu-taslak'; R = random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene

def lin(h): return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1,)
SIS = '#8a9c9d'
def mat(ad, renk, puruz=.85, sis=False, isik=0, oynama=0, tahta=False):
    m = bpy.data.materials.new(ad); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Base Color'].default_value = lin(renk); b.inputs['Roughness'].default_value = puruz
    if isik: b.inputs['Emission Color'].default_value = lin(renk); b.inputs['Emission Strength'].default_value = isik
    if oynama:                                   # yüzeyde hafif ton farkı ve pürüz: düz plastik durmasın
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 1.2, 14) if tahta == 'yatay' else (14, 14, 1.2) if tahta else (3, 3, 3)
        if tahta == 'yatay': mp.inputs['Scale'].default_value = (1.2, 14, 14)
        ns = n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3; ns.inputs['Detail'].default_value = 6
        hs = n.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value = lin(renk)
        mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = 1 - oynama; mr.inputs['To Max'].default_value = 1 + oynama
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .02
        l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], ns.inputs['Vector']); l.new(ns.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], hs.inputs['Value'])
        l.new(hs.outputs[0], b.inputs['Base Color']); l.new(ns.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    if sis:                                      # uzaklaştıkça havanın rengine karışır
        cd = n.new('ShaderNodeCameraData'); mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 11; mr.inputs['From Max'].default_value = 60; mr.inputs['To Max'].default_value = .97
        pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = .7
        em = n.new('ShaderNodeEmission'); em.inputs[0].default_value = lin(SIS); em.inputs[1].default_value = .62
        mx = n.new('ShaderNodeMixShader'); o = n['Material Output']
        l.new(cd.outputs['View Z Depth'], mr.inputs[0]); l.new(mr.outputs[0], pw.inputs[0]); l.new(pw.outputs[0], mx.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0])
    return m
M = dict(tas=mat('tas', '#74726a', .95, oynama=.3), harc=mat('harc', '#4a443c', 1, oynama=.2), kemer=mat('kemer', '#8f8c83', .9, oynama=.22),
    ahsap=mat('ahsap', '#4a3018', .7, oynama=.35, tahta=True), ahsapY=mat('ahsapY', '#4a3018', .7, oynama=.35, tahta='yatay'), kiris=mat('kiris', '#33200f', .8, oynama=.35, tahta='yatay'),
    mum=mat('mum', '#e3d6b8', .6), alev=mat('alev', '#ffa548', 1, isik=11), fitil=mat('fitil', '#120c08'), kalay=mat('kalay', '#8d9499', .38), kapak=mat('kapak', '#5e2626', .7, oynama=.2), sayfa=mat('sayfa', '#cfc3a4', .9),
    demir=mat('demir', '#1d1f21', .55), kar=mat('kar', '#dfe8ef', .9, sis=True), karY=mat('karY', '#e6edf2', .9), cam1=mat('cam1', '#17402a', .95, sis=True), cam2=mat('cam2', '#235038', .95, sis=True), govde=mat('govde', '#2a1c12', .95, sis=True), fener=mat('fener', '#ffb050', 1, isik=30))
M['kalay'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .85

def nesne(ad, bm, *m, duz=False):
    me = bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(ad, me); S.collection.objects.link(o)
    for x in m: me.materials.append(M[x])
    if duz: me.shade_smooth()
    return o
def kutu(bm, a, b, oyna=0, mi=0):
    v = [bm.verts.new([(a, b)[k >> i & 1][i] + R.uniform(-oyna, oyna) for i in range(3)]) for k in range(8)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)): bm.faces.new([v[i] for i in f]).material_index = mi
def pah(o, g=.012, n=2): x = o.modifiers.new('pah', 'BEVEL'); x.width = g; x.segments = n; x.limit_method = 'ANGLE'; return o
def don(bm, prof, n=24, yer=(0, 0, 0)):            # tornada çevrilmiş parça (mum, kupa)
    hal = [[bm.verts.new((r * math.cos(t) + yer[0], r * math.sin(t) + yer[1], z + yer[2])) for t in [2 * math.pi * i / n for i in range(n)]] for r, z in prof]
    for a, b in zip(hal, hal[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(hal[0][::-1]); bm.faces.new(hal[-1])

# ── pencere ölçüleri: iki kanat, iki sıra cam, üstte sivri kemer ──
G, Z0, ZK, ZT = .8, 1.0, 2.08, 3.0             # yarı genişlik, eşik, kemer başı, kemer tepesi
def kemer(g, tepe, n=10):                         # sivri kemer: iki yay; sağdan sola noktalar
    h = tepe - ZK; r = (g * g + h * h) / (2 * g); c = r - g; a = math.atan2(h, c)
    sag = [(-c + r * math.cos(a * i / n), ZK + r * math.sin(a * i / n)) for i in range(n + 1)]
    return sag + [(-x, z) for x, z in sag[-2::-1]]
def prizma(bm, nok, y0, y1):
    a = [bm.verts.new((x, y0, z)) for x, z in nok]; b = [bm.verts.new((x, y1, z)) for x, z in nok]; n = len(nok)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm = bmesh.new(); prizma(bm, [(-G, Z0), (G, Z0)] + kemer(G, ZT), -.6, 1.2); kes = nesne('kes', bm); kes.hide_render = True
bm = bmesh.new(); prizma(bm, [(-G - .2, Z0 - .02), (G + .2, Z0 - .02)] + kemer(G + .2, ZT + .24), -.6, .3); kes2 = nesne('kes2', bm); kes2.hide_render = True
def del_(o, k): x = o.modifiers.new('del', 'BOOLEAN'); x.operation = 'DIFFERENCE'; x.object = k; x.solver = 'EXACT'; return o
bm = bmesh.new(); kutu(bm, (-6, .02, -.2), (5, .55, 4.6)); del_(nesne('duvar', bm, 'harc'), kes)
z = 0
while z < 4.4:                                    # taş sıraları
    h = R.uniform(.2, .34); x = -6 + R.uniform(0, .4); bm = bmesh.new()
    while x < 5:
        g = R.uniform(.28, .72); c = R.uniform(0, .035); kutu(bm, (x + .012, -c, z + .012), (x + g - .012, .1, z + h - .012), .009); x += g
    pah(del_(nesne('sira', bm, 'tas'), kes2), .016); z += h
# kemer taşları ve söveler
ic, dis = kemer(G, ZT, 7), kemer(G + .2, ZT + .24, 7); bm = bmesh.new()
for i in range(len(ic) - 1):
    p = [ic[i], dis[i], dis[i + 1], ic[i + 1]]; m0 = (sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4); p = [(m0[0] + (q[0] - m0[0]) * .96, m0[1] + (q[1] - m0[1]) * .96) for q in p]; prizma(bm, p, -.05 - R.uniform(0, .015), .3)
for s in (-1, 1):
    z = Z0
    for h in (.38, .3, .32, .24): kutu(bm, (min(s * G, s * (G + .2)) + .004, -.05 - R.uniform(0, .015), z + .006), (max(s * G, s * (G + .2)) - .004, .3, z + h - .006), .004); z += h
pah(nesne('sove', bm, 'kemer'), .014)
bm = bmesh.new(); kutu(bm, (-G - .38, -.24, Z0 - .13), (G + .38, .3, Z0), .006); pah(nesne('denizlik', bm, 'ahsapY'), .018)
# doğrama
C = .05; YD = .34; bm = bmesh.new()
o1, i1 = [(-G, Z0), (G, Z0)] + kemer(G, ZT), [(-G + .06, Z0 + .06), (G - .06, Z0 + .06)] + kemer(G - .06, ZT - .075)
for i in range(len(o1)):
    j = (i + 1) % len(o1); prizma(bm, [o1[i], o1[j], i1[j], i1[i]], YD - .04, YD + .05)
kutu(bm, (-.032, YD - .05, Z0), (.032, YD + .05, ZT - .02))
nesne('dograma', bm, 'ahsap')
bm = bmesh.new()
for z, k in ((Z0 + (ZK - Z0) / 2, .02), (ZK, .034)): kutu(bm, (-G, YD - .042, z - k), (G, YD + .045, z + k))
nesne('kayit', bm, 'ahsapY')
bm = bmesh.new()                                  # doğramada birikmiş kar (dışarıda)
for z in (Z0 + .06, Z0 + (ZK - Z0) / 2 + .02, ZK + .034):
    for s in (-1, 1):
        n = 14; xs = [s * (.032 + (G - .092) * i / n) for i in range(n + 1)]; yk = [.012 + .035 * (abs(i / n - .5) * 2) ** 2 + R.uniform(0, .008) for i in range(n + 1)]
        prizma(bm, [(x, z) for x in xs] + [(x, z + y) for x, y in list(zip(xs, yk))[::-1]], YD + .03, YD + .13)
nesne('dkar', bm, 'karY')
# tavan kirişi
bm = bmesh.new(); kutu(bm, (-6, -.55, 3.42), (5, -.2, 3.75), .01); pah(nesne('kiris', bm, 'kiris'), .02)
bm = bmesh.new(); kutu(bm, (-6, -4, 3.75), (5, .1, 3.85)); nesne('tavan', bm, 'kiris')

# eşikteki eşyalar
def mum(x, y, h, r=.032):
    bm = bmesh.new(); don(bm, [(r * 2.3, 0), (r * 2.5, .012), (r * 1.5, .016)], yer=(x, y, Z0)); nesne('tabak', bm, 'demir', duz=True)
    bm = bmesh.new(); don(bm, [(r * 1.25, .012), (r * 1.05, .03), (r, .06), (r * .98, h - .01), (r * .8, h), (r * .35, h - .008)], yer=(x, y, Z0)); nesne('mum', bm, 'mum', duz=True)
    bm = bmesh.new(); don(bm, [(.0025, h - .01), (.002, h + .018)], 6, (x, y, Z0)); nesne('fitil', bm, 'fitil')
    bm = bmesh.new(); don(bm, [(.002, h + .008), (.010, h + .02), (.0125, h + .034), (.008, h + .058), (.001, h + .085)], 16, (x, y, Z0)); a = nesne('alev', bm, 'alev', duz=True); a.visible_shadow = False
    l = bpy.data.lights.new('mum', 'POINT'); l.energy = 5.5; l.color = (1, .56, .22); l.shadow_soft_size = .03; o = bpy.data.objects.new('mumI', l); o.location = (x, y - .02, Z0 + h + .05); S.collection.objects.link(o)
mum(.93, -.12, .24); mum(1.02, -.05, .12, .036)
bm = bmesh.new(); don(bm, [(.05, 0), (.052, .01), (.046, .02), (.043, .1), (.047, .125), (.044, .127), (.04, .11), (.038, .02)], yer=(-.62, .04, Z0)); nesne('kupa', bm, 'kalay', duz=True)
bpy.ops.mesh.primitive_torus_add(major_radius=.032, minor_radius=.006, location=(-.675, .04, Z0 + .068), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(M['kalay']); bpy.context.object.data.shade_smooth()
def kitap(x, y, z, w, d, h, aci):
    bm = bmesh.new(); kutu(bm, (-w / 2, -d / 2, 0), (w / 2, d / 2, .006)); kutu(bm, (-w / 2, -d / 2, h - .006), (w / 2, d / 2, h)); kutu(bm, (-w / 2, -d / 2, 0), (-w / 2 + .008, d / 2, h)); kutu(bm, (-w / 2 + .008, -d / 2 + .006, .006), (w / 2 - .008, d / 2 - .006, h - .006), mi=1)
    o = nesne('kitap', bm, 'kapak', 'sayfa'); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(aci, 4, 'Z')
kitap(.42, -.02, Z0, .2, .15, .035, .25)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.026, location=(.43, -.03, Z0 + .057), rotation=(.35, .2, .5)); bpy.context.object.data.materials.append(M['kemer'])

# ── dışarı ──
def yuk(x, y): return -.35 + .28 * math.sin(x * .33 + 1) * math.sin(y * .21) + .12 * math.sin(x * .9 + y * .6) + max(0, y - 14) * .035 - .3 * math.exp(-((x - patika(y)) / .9) ** 2)
def patika(y): return .25 + 1.5 * math.sin(y * .16) + y * .03
bm = bmesh.new(); nx, ny = 150, 120; v = [[bm.verts.new((x, y, yuk(x, y))) for x in [-48 + 96 * i / nx for i in range(nx + 1)]] for y in [.7 + 78 * (j / ny) ** 1.7 for j in range(ny + 1)]]
for j in range(ny):
    for i in range(nx): bm.faces.new((v[j][i], v[j][i + 1], v[j + 1][i + 1], v[j + 1][i]))
nesne('zemin', bm, 'kar', duz=True)
def agac(x, y, b, mi):
    bm = bmesh.new(); z0 = yuk(x, y) - .1; r0 = b * R.uniform(.2, .26); kutu(bm, (x - b * .02, y - b * .02, z0), (x + b * .02, y + b * .02, z0 + b * .4), mi=2)
    kat = R.randint(6, 8); n = 18; eg = (R.uniform(-.03, .03), R.uniform(-.03, .03))
    for k in range(kat):
        t = k / kat; zb = z0 + b * (.13 + .78 * t ** .92); rr = r0 * (1 - t) ** .85 + b * .012; h = b * .24 * (1 - t * .45); fa = R.uniform(0, 6)
        for kar in (0, 1):                        # yeşil dal katı, üstünde biraz küçük kar katı
            ta = [bm.verts.new((x + eg[0] * (zb - z0) + math.cos(a) * q, y + eg[1] * (zb - z0) + math.sin(a) * q, zb - (.2 if i % 2 == 0 else 0) * rr * .9 + kar * b * .012 + (rr - q) * .9 * kar)) for i in range(n) for a in [fa + 2 * math.pi * i / n] for q in [rr * ((1 if i % 2 == 0 else .7) * R.uniform(.88, 1.08)) * (1 if not kar else R.choice((.62, .8, .9)))]]
            tp = bm.verts.new((x + eg[0] * (zb - z0), y + eg[1] * (zb - z0), zb + h + kar * b * .012))
            for i in range(n): bm.faces.new((ta[i], ta[(i + 1) % n], tp)).material_index = 1 if kar else 0
    nesne('agac', bm, mi, 'kar', 'govde')
for x, y, b in ((-3.6, 9, 6.6), (3.7, 8, 5.4), (-2.3, 15, 7.6), (4.2, 14.5, 8.6), (-6.5, 12, 8.2), (7, 11.5, 7.4), (2.1, 21, 7.2)): agac(x, y, b, R.choice(('cam1', 'cam2')))
for i in range(190):
    y = 17 + 46 * R.random() ** .8; x = R.uniform(-1, 1) * (6 + y * .72)
    if abs(x - patika(y)) > 1.5 + y * .012: agac(x, y, R.uniform(5.5, 11), R.choice(('cam1', 'cam2')))
for i in range(9): agac(R.choice((-1, 1)) * R.uniform(1.6, 5), R.uniform(5, 11), R.uniform(.5, 1.3), 'cam2')
# patikanın dönüşünde bir fener: dışarıda biri var
fx, fy = patika(11.5) - .1, 11.5; fz = yuk(fx, fy); bm = bmesh.new(); kutu(bm, (fx - .04, fy - .04, fz - .2), (fx + .04, fy + .04, fz + 1.75), .01); kutu(bm, (fx - .42, fy - .03, fz + 1.62), (fx + .06, fy + .03, fz + 1.69)); nesne('direk', bm, 'govde')
bm = bmesh.new(); kutu(bm, (fx - .42, fy - .06, fz + 1.28), (fx - .3, fy + .06, fz + 1.46)); nesne('fener', bm, 'fener'); bm = bmesh.new(); don(bm, [(.11, 1.46), (.02, 1.56)], 4, (fx - .36, fy, fz)); nesne('fkap', bm, 'demir')
l = bpy.data.lights.new('fener', 'POINT'); l.energy = 60; l.color = (1, .55, .2); l.shadow_soft_size = .1; o = bpy.data.objects.new('fenerI', l); o.location = (fx - .36, fy - .25, fz + 1.35); S.collection.objects.link(o)

# ── ışık: mavi saat ──
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n, lk = w.node_tree.nodes, w.node_tree.links
tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); cr = n.new('ShaderNodeValToRGB'); lk.new(tc.outputs['Generated'], sp.inputs[0]); lk.new(sp.outputs['Z'], cr.inputs[0]); lk.new(cr.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = .62
e = cr.color_ramp.elements; e[0].position = 0; e[0].color = lin('#9fafae'); e[1].position = .75; e[1].color = lin('#26343a'); x = e.new(.12); x.color = lin('#8a9c9d'); x = e.new(.35); x.color = lin('#566b70')
g = bpy.data.lights.new('ay', 'SUN'); g.energy = .9; g.color = (.8, .9, 1); g.angle = .05; o = bpy.data.objects.new('ay', g); o.rotation_euler = (math.radians(-52), math.radians(20), 0); S.collection.objects.link(o)
bm = bmesh.new(); kutu(bm, (-6.2, -7, -.2), (5.2, -6.9, 4)); kutu(bm, (-6.2, -7, -.2), (-6, .1, 4)); kutu(bm, (5, -7, -.2), (5.2, .1, 4)); kutu(bm, (-6.2, -7, -.3), (5.2, .1, -.2)); nesne('oda', bm, 'kiris')
a = bpy.data.lights.new('dolgu', 'AREA'); a.energy = 26; a.size = 3; a.color = (.92, .9, .82); o = bpy.data.objects.new('dolgu', a); o.location = (-3, -4.5, 3.2); o.rotation_euler = (math.radians(50), 0, math.radians(-20)); S.collection.objects.link(o)

# ── kameralar (hep dik bakar; kaydırma objektifle, çizgiler eğilmesin) ──
def kam(ad, yer, mm, kx=0, kz=0):
    c = bpy.data.cameras.new(ad); c.lens = mm; c.shift_x, c.shift_y = kx, kz; o = bpy.data.objects.new(ad, c); o.location = yer; o.rotation_euler = (math.pi / 2, 0, 0); S.collection.objects.link(o); return o
K = dict(a=kam('a', (-.25, -3.6, 1.72), 34, -.115, .055), b=kam('b', (0, -4.3, 1.75), 33.8, 0, -.017), c=kam('c', (0, -3.4, 1.8), 43.5, 0, .006))
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = ORNEK; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.sample_clamp_indirect = 3
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .55
S.render.resolution_x, S.render.resolution_y = W, W * 9 // 16; S.render.image_settings.file_format = 'PNG'
from bpy_extras.object_utils import world_to_camera_view as wcv
for k0 in KAM:
    k, son = k0[0], k0.endswith('-')
    for o in S.objects:
        if o.name.startswith('alev'): o.hide_render = son
        if o.name.startswith('mumI'): o.data.energy = 0 if son else 5.5
    S.camera = K[k]; bpy.context.view_layer.update()
    print('YER', k, {ad: tuple(round(q, 4) for q in (lambda p: (p.x, 1 - p.y))(wcv(S, K[k], Vector(p)))) for ad, p in dict(solalt=(-G, YD, Z0), sagalt=(G, YD, Z0), kayit=(0, YD, Z0 + (ZK - Z0) / 2), bas=(G, YD, ZK), tepe=(0, YD, ZT), mum=(.93, -.12, Z0 + .29), denizlik=(0, -.24, Z0 - .13)).items()}, flush=True)
    S.render.filepath = str(D / f'ham-{k}{"-sonuk" if son else ""}-{W}.png'); bpy.ops.render.render(write_still=True)
