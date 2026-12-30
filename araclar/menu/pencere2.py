# Menü sahnesi, gerçekçi sürüm: hanın penceresi, dışarıda karlı köknar ormanı (yalnızca kamera a)
#   python araclar/agir.py blender araclar/menu/pencere2.py -- <genişlik> <örnek> a a-      ('-' = mumlar sönük; k=x0,x1,y0,y1 yalnızca o parçayı çizer; ust=1 resmin üstüne eklenecek şeridi çizer)
# Kamera, pencere ölçüleri, yuk() ve patika() pencere.py ile birebir aynıdır (geyik / kuş katmanları buna hizalı); değiştirme.
import bpy, bmesh, math, random, sys, pathlib, time
import numpy as np
from mathutils import Vector, Matrix, noise as MN
ek = sys.argv[sys.argv.index('--') + 1:]; W, ORNEK, KAM = int(ek[0]), int(ek[1]), [k for k in ek[2:] if '=' not in k]; KES = next((k[2:] for k in ek[2:] if k.startswith('k=')), '')
D = pathlib.Path(__file__).resolve().parents[2] / 'gorseller/acilis/menu-taslak' / 'sahne'; IN = D / 'indirilen'; R = random.Random(7); BAS = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def de(*a): print(f'[{time.time() - BAS:.0f} sn]', *a, flush=True)
def lin(h): return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1,)

# ── küçük düğüm yardımcısı ──
class Ag:
    def __init__(s, t): s.t, s.n, s.l = t, t.nodes, t.links
    def __call__(s, tip, cik=0, op=None, girdi=None, **ay):
        d = s.n.new(tip)
        if op: d.operation = op
        for k, v in ay.items(): setattr(d, k, v)
        for k, v in (girdi or {}).items(): s.bag(v, d.inputs[k])
        return d.outputs[cik] if cik is not None else d
    def bag(s, v, soket):
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, soket)
        else: soket.default_value = v
    def m(s, op, a, b=0., c=None):
        g = {0: a, 1: b}
        if c is not None: g[2] = c
        return s('ShaderNodeMath', op=op, girdi=g)
    def ar(s, v, a, b, c=0., d=1.): return s('ShaderNodeMapRange', girdi={0: v, 1: a, 2: b, 3: c, 4: d})
    def kar(s, f, a, b, tur='MIX'):
        d = s.n.new('ShaderNodeMix'); d.data_type = 'RGBA'; d.blend_type = tur; s.bag(f, d.inputs[0]); s.bag(a, d.inputs[6]); s.bag(b, d.inputs[7]); return d.outputs[2]
    def rampa(s, f, *du):
        d = s.n.new('ShaderNodeValToRGB'); e = d.color_ramp.elements; e[0].position, e[0].color = du[0][0], du[0][1]; e[1].position, e[1].color = du[-1][0], du[-1][1]
        for p, r in du[1:-1]: x = e.new(p); x.color = r
        s.bag(f, d.inputs[0]); return d.outputs[0]
    def gurultu(s, v, olc, det=4., puruz=.55, dist=0.): return s('ShaderNodeTexNoise', girdi={'Vector': v, 'Scale': olc, 'Detail': det, 'Roughness': puruz, 'Distortion': dist})
def malz(ad):
    m = bpy.data.materials.new(ad); m.use_nodes = True; a = Ag(m.node_tree); return m, a, a.n['Principled BSDF'], a.n['Material Output']
RES = {}
def resim(a, dosya, v, veri=True, kutu_=True):
    if dosya not in RES:
        RES[dosya] = bpy.data.images.load(str(IN / dosya))
        if veri: RES[dosya].colorspace_settings.name = 'Non-Color'
    g = {} if v is None else {0: v}
    d = a('ShaderNodeTexImage', None, girdi=g, image=RES[dosya])
    if kutu_: d.projection = 'BOX'; d.projection_blend = .25
    return d.outputs[0]

# gökyüzü: bakış yönünün yüksekliğine göre gümüş gri; sis de aynı rengi kullanır ki uzak ağaç göğe karışsın
def gok(a, yon):
    z = a('ShaderNodeSeparateXYZ', 2, girdi={0: yon})
    b = a.gurultu(a('ShaderNodeMapping', girdi={0: yon, 'Scale': (2.2, 2.2, 7)}), 1.6, 5., .55, .4)
    z = a.m('ADD', z, a.m('MULTIPLY', a.m('SUBTRACT', b, .5), .16))
    return a.rampa(z, (0, lin('#a7b0b3')), (.07, lin('#9da7ab')), (.2, lin('#7f8b91')), (.42, lin('#56636b')), (1, lin('#333f47')))
GOKG = .74
def sisle(a, bs, o, yogun=1.):
    ge = a('ShaderNodeNewGeometry', None); yon = a('ShaderNodeVectorMath', op='SCALE', girdi={0: ge.outputs['Incoming'], 'Scale': -1.})
    d = a('ShaderNodeCameraData', 'View Distance'); z = a('ShaderNodeSeparateXYZ', 2, girdi={0: ge.outputs['Position']})
    kalin = a.m('MULTIPLY', a.m('POWER', a.m('MAXIMUM', a.m('DIVIDE', a.m('SUBTRACT', d, 17.), 33.), 0.), 1.05), yogun)
    # yerde toplanan pus: alçakta ve uzakta daha yoğun, yer yer açılır
    n = a.gurultu(a('ShaderNodeMapping', girdi={0: ge.outputs['Position'], 'Scale': (.11, .07, .25)}), 1., 3.)
    pus = a.m('MULTIPLY', a.m('EXPONENT', a.m('MULTIPLY', a.m('MAXIMUM', z, -.5), -.5)), a.m('MULTIPLY', a.ar(d, 20., 46., 0., .75), a.ar(n, .3, .7, .35, 1.3)))
    f = a.m('SUBTRACT', 1., a.m('EXPONENT', a.m('MULTIPLY', a.m('ADD', kalin, pus), -1.)))
    em = a('ShaderNodeEmission', girdi={0: gok(a, yon), 1: GOKG}); a.bag(a('ShaderNodeMixShader', girdi={0: f, 1: bs, 2: em}), o.inputs[0])

M = {}
def duz(ad, renk, puruz=.8, metal=0., oyna=0., olc=6., bump=.3, sis=False):
    m, a, b, o = malz(ad); M[ad] = m; b.inputs['Roughness'].default_value = puruz; b.inputs['Metallic'].default_value = metal; b.inputs['Base Color'].default_value = lin(renk)
    if oyna:
        n = a.gurultu(a('ShaderNodeTexCoord', 'Object'), olc, 7., .62); c = lin(renk)
        a.bag(a.rampa(n, (.3, tuple(q * (1 - oyna) for q in c[:3]) + (1,)), (.7, tuple(min(1, q * (1 + oyna)) for q in c[:3]) + (1,))), b.inputs['Base Color'])
        a.bag(a('ShaderNodeBump', girdi={'Strength': bump, 'Distance': .004, 'Height': n}), b.inputs['Normal'])
        a.bag(a.ar(n, .3, .7, max(0, puruz - .12), min(1, puruz + .12)), b.inputs['Roughness'])
    if sis: sisle(a, b.outputs[0], o)
duz('kiris', '#24180d', .9); duz('kalay', '#7f868a', .42, .9, .25, 22, .25); duz('demir', '#17191b', .6, .6, .3, 40, .5); duz('kapak', '#3c1a17', .62, 0, .45, 30, .6)
duz('sayfa', '#a99a78', .95, 0, .3, 60); duz('fitil', '#0c0806', 1); duz('zar', '#8f8a7e', .5, 0, .25, 30, .2)

# taş: kemer, söve
def tasmal(ad, parlak=1.):
    m, a, b, o = malz(ad); M[ad] = m; tc = a('ShaderNodeTexCoord', 'Object'); v = a('ShaderNodeMapping', girdi={0: tc, 'Scale': (.95, .95, .95)})
    c = a('ShaderNodeHueSaturation', girdi={'Saturation': .22, 'Value': .62 * parlak, 'Color': resim(a, 'rock_boulder_dry_diff_2k.jpg', v, False)})
    t = a('ShaderNodeAttribute', 'Fac', attribute_name='ton'); kir = a.gurultu(tc, 3.2, 6., .6)
    c = a.kar(1., c, a('ShaderNodeCombineColor', girdi={0: a.m('MULTIPLY', t, a.ar(kir, .3, .7, .55, 1.12)), 1: a.m('MULTIPLY', t, a.ar(kir, .3, .7, .56, 1.12)), 2: a.m('MULTIPLY', t, a.ar(kir, .3, .7, .58, 1.12))}), 'MULTIPLY')
    a.bag(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .93; b.inputs['Specular IOR Level'].default_value = .25
    h = a.m('ADD', resim(a, 'rock_boulder_dry_disp_2k.jpg', v), a.m('MULTIPLY', a.gurultu(tc, 130., 4., .7), .06))
    a.bag(a('ShaderNodeBump', girdi={'Strength': .9, 'Distance': .02, 'Height': h}), b.inputs['Normal'])
tasmal('tas')
m, a, b, o = malz('duvar'); M['duvar'] = m                                          # duvar: gerçek taş duvar taraması, kabartması ağa işlenir
c = a('ShaderNodeHueSaturation', girdi={'Saturation': .38, 'Value': 1.35, 'Color': resim(a, 'rock_wall_08_diff_2k.jpg', None, False, False)})
a.bag(a.kar(.35, c, lin('#8d959b'), 'MULTIPLY'), b.inputs['Base Color']); a.bag(resim(a, 'rock_wall_08_rough_2k.jpg', None, True, False), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .3
a.bag(a('ShaderNodeNormalMap', girdi={'Strength': .7, 'Color': resim(a, 'rock_wall_08_nor_gl_2k.jpg', None, True, False)}), b.inputs['Normal'])
m, a, b, o = malz('harc'); M['harc'] = m; b.inputs['Base Color'].default_value = lin('#2c2a27'); b.inputs['Roughness'].default_value = 1
a.bag(a('ShaderNodeBump', girdi={'Strength': 1., 'Distance': .02, 'Height': a.gurultu(a('ShaderNodeTexCoord', 'Object'), 28., 6., .7)}), b.inputs['Normal'])

# eski ahşap: damar boyuna; aşınan yerler hafif açık
def ahsap(ad, yatay, deger=.5, olc=1.5):
    m, a, b, o = malz(ad); M[ad] = m; tc = a('ShaderNodeTexCoord', 'Object'); s = a('ShaderNodeSeparateXYZ', None, girdi={0: tc}); x, y, z = s.outputs
    v = a('ShaderNodeCombineXYZ', girdi={0: a.m('ADD', y, z), 1: x, 2: x}) if yatay else tc
    v = a('ShaderNodeMapping', girdi={0: v, 'Location': (.37, .21, .21), 'Scale': (olc, olc * .55, olc * .55) if yatay else (olc, olc, olc * .55)})
    d = resim(a, 'rough_wood_diff_2k.jpg', v, False); h = resim(a, 'rough_wood_disp_2k.jpg', v)
    g = a('ShaderNodeRGBToBW', girdi={0: d}); c = a.rampa(a.m('MULTIPLY', g, 1.), (.02, lin('#0d0703')), (.12, lin('#1f1208')), (.24, lin('#3c2513')), (.5, lin('#6b4c30')))
    c = a('ShaderNodeHueSaturation', girdi={'Value': deger * 2, 'Saturation': .85, 'Color': c}); a.bag(c, b.inputs['Base Color'])
    a.bag(a.ar(a.gurultu(tc, 5., 5.), .3, .7, .5, .8), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .35
    a.bag(a('ShaderNodeBump', girdi={'Strength': .8, 'Distance': .012, 'Height': a.m('ADD', h, a.m('MULTIPLY', g, .8))}), b.inputs['Normal'])
ahsap('ahsap', False, .95, 2.2); ahsap('ahsapY', True, .95, 2.2); ahsap('denizlik', True, .85, 1.7)

# kar: kasanın üstünde (yakın) ve dışarıda (sisli)
def karmal(ad, sis, ince=1., renk='#dbe2e9'):
    m, a, b, o = malz(ad); M[ad] = m; p = a('ShaderNodeNewGeometry', 'Position'); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .3; b.inputs['Base Color'].default_value = lin(renk)
    h = a.m('ADD', a.m('MULTIPLY', a.gurultu(p, 9. * ince, 6., .62), 1.), a.m('MULTIPLY', a.gurultu(p, 70. * ince, 3., .7), .22))
    if ad == 'zemin':
        h = a.m('ADD', h, a.m('MULTIPLY', resim(a, 'snow_02_disp_1k.jpg', a('ShaderNodeMapping', girdi={0: p, 'Scale': (.37, .37, .37)})), .9))
        a.bag(a.kar(a.m('MULTIPLY', a('ShaderNodeAttribute', 'Fac', attribute_name='iz'), .95), a.rampa(a.gurultu(p, 1.1, 6., .6), (.3, lin('#c3ced9')), (.68, lin('#e2e7ec'))), lin('#4c6075')), b.inputs['Base Color'])
    a.bag(a('ShaderNodeBump', girdi={'Strength': .95 if ad == 'zemin' else .55, 'Distance': (.07 if ad == 'zemin' else .035) / ince, 'Height': h}), b.inputs['Normal'])
    if sis: sisle(a, b.outputs[0], o)
karmal('zemin', True); karmal('kar', True, 2.); karmal('karY', False, 5.)

# ── ağ yardımcıları ──
def ekle(ad, me, *m, kol=None):
    o = bpy.data.objects.new(ad, me); (kol or S.collection).objects.link(o)
    for x in m: me.materials.append(M[x])
    return o
def nesne(ad, bm, *m, duz=False):
    me = bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); o = ekle(ad, me, *m)
    if duz: me.shade_smooth()
    return o
def agdan(ad, v, f, *m, duz=True, kol=None):                    # numpy köşe ve yüzlerinden (hepsi aynı kenar sayısında)
    me = bpy.data.meshes.new(ad); v, f = np.asarray(v, 'f4'), np.asarray(f, 'i4'); k = f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype='i4')); me.polygons.foreach_set('loop_total', np.full(len(f), k, 'i4')); me.update(calc_edges=True); o = ekle(ad, me, *m, kol=kol)
    if duz: me.shade_smooth()
    return o
def pisir(o):                                                    # değiştiricileri ağa işler
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; me.shade_smooth(); return o
def kaynat(o, boy, yum=4):                                       # parçaları tek kütleye kaynatır, yumuşatır
    x = o.modifiers.new('k', 'REMESH'); x.mode = 'VOXEL'; x.voxel_size = boy
    if yum: x = o.modifiers.new('y', 'SMOOTH'); x.iterations = yum; x.factor = .5
    return pisir(o)
def oyna(o, fn):
    me = o.data; n = len(me.vertices); c = np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); nr = np.empty(n * 3, 'f4'); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
    k = np.array([fn(p) for p in c], 'f4')[:, None]; me.vertices.foreach_set('co', (c + nr * k).ravel()); me.update()
def kutu(bm, a, b, oyna=0, mi=0):
    v = [bm.verts.new([(a, b)[k >> i & 1][i] + R.uniform(-oyna, oyna) for i in range(3)]) for k in range(8)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)): bm.faces.new([v[i] for i in f]).material_index = mi
def pah(o, g=.012, n=2): x = o.modifiers.new('pah', 'BEVEL'); x.width = g; x.segments = n; x.limit_method = 'ANGLE'; return o
def don(bm, prof, n=24, yer=(0, 0, 0)):
    hal = [[bm.verts.new((r * math.cos(t) + yer[0], r * math.sin(t) + yer[1], z + yer[2])) for t in [2 * math.pi * i / n for i in range(n)]] for r, z in prof]
    for a, b in zip(hal, hal[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(hal[0][::-1]); bm.faces.new(hal[-1])
_ik = bmesh.new(); bmesh.ops.create_icosphere(_ik, subdivisions=2, radius=1); IKV = np.array([v.co for v in _ik.verts], 'f4'); IKF = np.array([[v.index for v in f.verts] for f in _ik.faces], 'i4'); _ik.free()
def toplar(ad, liste, *m, kol=None):                             # (merkez, (rx, ry, rz)) listesinden top yığını
    v = np.concatenate([IKV * np.array(r, 'f4') + np.array(c, 'f4') for c, r in liste]); f = np.concatenate([IKF + i * len(IKV) for i in range(len(liste))]); return agdan(ad, v, f, *m, kol=kol)

# ── pencere ölçüleri (SÖZLEŞME: pencere.py ile aynı) ──
G, Z0, ZK, ZT = .8, 1.0, 2.08, 3.0
C = .05; YD = .34
def kemer(g, tepe, n=10):
    h = tepe - ZK; r = (g * g + h * h) / (2 * g); c = r - g; a = math.atan2(h, c)
    sag = [(-c + r * math.cos(a * i / n), ZK + r * math.sin(a * i / n)) for i in range(n + 1)]
    return sag + [(-x, z) for x, z in sag[-2::-1]]
def prizma(bm, nok, y0, y1):
    a = [bm.verts.new((x, y0, z)) for x, z in nok]; b = [bm.verts.new((x, y1, z)) for x, z in nok]; n = len(nok)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
def icinde(x, z, g, tepe):                                       # nokta sivri kemerin içinde mi (dizi)
    h = tepe - ZK; r = (g * g + h * h) / (2 * g); c = r - g
    return (np.abs(x) < g) & (z > Z0) & ((z < ZK) | (np.hypot(np.abs(x) + c, z - ZK) < r))

# ── duvar: tarama dokusunun yüksekliği ağa işlenir ──
im = bpy.data.images.load(str(IN / 'rock_wall_08_disp_2k.jpg')); im.colorspace_settings.name = 'Non-Color'; pw = im.size[0]; H = np.empty(pw * pw * 4, 'f4'); im.pixels.foreach_get(H); H = H.reshape(pw, pw, 4)[:, :, 0]; k = 4; H = H.reshape(pw // k, k, pw // k, k).mean((1, 3)); bpy.data.images.remove(im)
BOY, KX, KZ, ad_ = 3.05, .62, .30, .0055                          # bir doku karosunun eni (m), kaydırma, ağ adımı
xs = np.arange(-3.0, 1.7, ad_); zs = np.arange(.5, 3.4, ad_); X, Z = np.meshgrid(xs, zs); U, V = (X + KX) / BOY, (Z + KZ) / BOY
def ornekle(H, U, V):
    n = H.shape[0]; u, v = (U % 1) * n - .5, (V % 1) * n - .5; i, j = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - i, v - j; g = lambda a, b: H[b % n, a % n]
    return (g(i, j) * (1 - fu) + g(i + 1, j) * fu) * (1 - fv) + (g(i, j + 1) * (1 - fu) + g(i + 1, j + 1) * fu) * fv
Y = -(ornekle(H, U, V) - .86) * .075; Y += .012 * np.sin(X * 1.7 + 1) * np.sin(Z * 2.3)                              # duvar da hafif dalgalı: elle örülmüş
nx, nz = len(xs), len(zs); idx = np.arange(nx * nz).reshape(nz, nx); F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
ort = np.stack([X, Z], -1).reshape(-1, 2)[F].mean(1); F = F[~icinde(ort[:, 0], ort[:, 1], G + .12, ZT + .14) & ~((np.abs(ort[:, 0]) < G + .1) & (ort[:, 1] < Z0 + .2) & (ort[:, 1] > Z0 - .05))]
o = agdan('duvar', np.stack([X, Y, Z], -1).reshape(-1, 3), F, 'duvar'); uv = o.data.uv_layers.new(name='uv'); li = F.ravel(); uv.data.foreach_set('uv', np.stack([U.ravel()[li], V.ravel()[li]], -1).astype('f4').ravel())
bm = bmesh.new(); prizma(bm, [(-G + .015, Z0 - .02), (G - .015, Z0 - .02)] + kemer(G - .015, ZT - .018, 20), -.6, 1.2); kes = nesne('kes', bm); kes.hide_render = True
bm = bmesh.new(); kutu(bm, (-6, .285, -.2), (5, .43, 4.6)); o = nesne('duvarArka', bm, 'harc'); x = o.modifiers.new('del', 'BOOLEAN'); x.operation = 'DIFFERENCE'; x.object = kes; x.solver = 'EXACT'
de('duvar', len(F))

# kemer taşları ve söveler: her taş ayrı yontulmuş, köşeleri yenmiş
def tas(parca, k):
    bm = bmesh.new(); parca(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = pah(nesne('tas', bm, 'tas'), R.uniform(.010, .02), 2); kaynat(o, .0065, 5); s = Vector((k * 3.7, k * 1.3, 0))
    oyna(o, lambda p: .011 * MN.fractal(Vector(p) * 6 + s, 1., 2., 3) + .004 * MN.fractal(Vector(p) * 24 + s, .8, 2., 3) - .03 * max(0, MN.noise(Vector(p) * 5.5 - s) - .38))
    t = R.uniform(.72, 1.1); at = o.data.attributes.new('ton', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.full(len(o.data.vertices), t, 'f4'))
ic, dis = kemer(G, ZT, 7), kemer(G + .2, ZT + .24, 7)
for i in range(len(ic) - 1):
    p = [ic[i], dis[i], dis[i + 1], ic[i + 1]]; m0 = (sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4); p = [(m0[0] + (q[0] - m0[0]) * .975, m0[1] + (q[1] - m0[1]) * .965) for q in p]; tas(lambda bm: prizma(bm, p, -.055 - R.uniform(0, .02), .3), i)
for s in (-1, 1):
    z = Z0
    for j, h in enumerate((.38, .3, .32, .24)):
        gen = R.uniform(-.02, .035); z1 = min(z + h, ZK); tas(lambda bm: kutu(bm, (min(s * G, s * (G + .2 + gen)) + .003, -.055 - R.uniform(0, .02), z + .004), (max(s * G, s * (G + .2 + gen)) - .003, .3, z1 - .004), .003), 40 + j + s * 9); z = z1
de('kemer')
# denizlik: kalın, kenarı yenmiş eski kalas
bm = bmesh.new(); kutu(bm, (-G - .38, -.24, Z0 - .13), (G + .38, .3, Z0)); o = pah(nesne('denizlik', bm, 'denizlik'), .012, 2); kaynat(o, .006, 3)
oyna(o, lambda p: (.0035 if p[2] > Z0 - .02 and p[1] > -.2 else .009) * MN.fractal(Vector((p[0] * 1.6, p[1] * 14, p[2] * 14)), 1., 2., 3) - (0 if p[1] > -.2 else .02 * max(0, MN.noise(Vector((p[0] * 7, p[1] * 9, 3))) - .3)) - .001)
# doğrama (yerleri aynı)
bm = bmesh.new(); o1, i1 = [(-G, Z0), (G, Z0)] + kemer(G, ZT, 40), [(-G + .06, Z0 + .06), (G - .06, Z0 + .06)] + kemer(G - .06, ZT - .075, 40)
for i in range(len(o1)): j = (i + 1) % len(o1); prizma(bm, [o1[i], o1[j], i1[j], i1[i]], YD - .04, YD + .05)
kutu(bm, (-.032, YD - .05, Z0), (.032, YD + .05, ZT - .02)); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0002); pah(nesne('dograma', bm, 'ahsap'), .005)
bm = bmesh.new()
for z, k in ((Z0 + (ZK - Z0) / 2, .02), (ZK, .034)): kutu(bm, (-G, YD - .042, z - k), (G, YD + .045, z + k))
pah(nesne('kayit', bm, 'ahsapY'), .005)
# demir köşebent ve çiviler: ağır, sade
bm = bmesh.new()
for z in (Z0 + (ZK - Z0) / 2, ZK):
    kutu(bm, (-.1, YD - .056, z - .013), (.1, YD - .048, z + .013), .0008); kutu(bm, (-.013, YD - .057, z - .085), (.013, YD - .049, z + .085), .0008)
    for dx, dz in ((-.085, 0), (.085, 0), (0, .07), (0, -.07)): bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=.006, matrix=Matrix.Translation((dx, YD - .057, z + dz)))
if 0: nesne('kosebent', bm, 'demir')
else: bm.free()                                                  # haça benzer durabiliyor: kullanılmıyor
# doğramada birikmiş kar (aynı yer ve yükseklik, daha doğal)
bm = bmesh.new()
for z in (Z0 + .06, Z0 + (ZK - Z0) / 2 + .02, ZK + .034):
    for s in (-1, 1):
        n = 60; xs = [s * (.030 + (G - .088) * i / n) for i in range(n + 1)]; yk = [.012 + .033 * (abs(i / n - .5) * 2) ** 2.4 + .010 * MN.noise(Vector((i * .13, z * 9, s * 3))) + .004 * MN.noise(Vector((i * .5, z * 5, s))) for i in range(n + 1)]
        prizma(bm, [(x, z - .008) for x in xs] + [(x, z + max(.005, y)) for x, y in list(zip(xs, yk))[::-1]], YD + .03, YD + .13)
o = nesne('dkar', bm, 'karY'); kaynat(o, .0045, 4)

# ── cam: eski, hafif dalgalı; köşelerde buz çiçeği; sağ alt gözde mumun soluk yansıması ──
FW, FH = 1024, 1280
def lekeli(tohum, us, W_=FW, H_=FH):
    g = np.random.default_rng(tohum); f = np.fft.fft2(g.standard_normal((H_, W_))); ky, kx = np.meshgrid(np.fft.fftfreq(H_), np.fft.fftfreq(W_), indexing='ij'); k = np.hypot(kx, ky); k[0, 0] = 1; r = np.fft.ifft2(f / k ** us).real; return (r - r.mean()) / r.std()
xx, zz = np.meshgrid((np.arange(FW) + .5) / FW * 1.6 - .8, (np.arange(FH) + .5) / FH * 2 + 1); ax = np.abs(xx); hh = ZT - .075 - ZK; gg = G - .06; rr = (gg * gg + hh * hh) / (2 * gg)
dx1 = np.minimum(ax - .032, G - .06 - ax); dz = np.full_like(xx, 9.)
for z0, z1 in ((1.06, 1.52), (1.56, 2.046), (2.114, 9)): s = (zz > z0 - .02) & (zz < z1 + .02); dz[s] = np.minimum(zz - z0, z1 - zz)[s]
alt = np.full_like(xx, 9.)
for z0, z1 in ((1.06, 1.53), (1.56, 2.05), (2.114, 9)): s = (zz > z0 - .02) & (zz < z1); alt[s] = (zz - z0)[s]
yay = np.where(zz > ZK, rr - np.hypot(ax + rr - gg, zz - ZK), 9.); dx = np.maximum(np.minimum(dx1, yay), 0); dz = np.maximum(dz, 0); alt = np.maximum(alt, 0)
kose = np.exp(-(dx + alt * .8) / .07) * 1.9 + .8 * np.exp(-(dx + dz) / .05) + .32 * np.exp(-np.minimum(dx, dz) / .013)
damar = 1 - np.clip(np.abs(lekeli(3, 1.35)) * 1.5, 0, 1); damar2 = 1 - np.clip(np.abs(lekeli(5, 1.0)) * 1.1, 0, 1)
buz = np.clip(kose * (1 + .35 * lekeli(4, 1.6)) - .2, 0, 1) * (.42 + .4 * damar + .25 * damar2) + .006 * np.clip(lekeli(9, 1.7), 0, 2); buz = np.clip(buz, 0, .82)
bi = bpy.data.images.new('buz', FW, FH, float_buffer=True); bi.colorspace_settings.name = 'Non-Color'; bi.pixels.foreach_set(np.repeat(buz.astype('f4')[:, :, None], 4, 2).ravel()); bi.pack()
m, a, b, o = malz('cam'); M['cam'] = m; p = a('ShaderNodeNewGeometry', 'Position'); s = a('ShaderNodeSeparateXYZ', None, girdi={0: p}).outputs
bz = a('ShaderNodeTexImage', girdi={0: a('ShaderNodeCombineXYZ', girdi={0: a.ar(s[0], -.8, .8), 1: a.ar(s[2], 1., 3.)})}, image=bi, extension='EXTEND')
sagalt = a.m('MULTIPLY', a.m('GREATER_THAN', s[0], 0.), a.m('LESS_THAN', s[2], 1.54)); nr = a('ShaderNodeMix', 1, girdi={0: sagalt, 4: (.02, -1., -.03), 5: (.0, -1., .0)}, data_type='VECTOR')
dal_ = a('ShaderNodeVectorMath', op='SCALE', girdi={0: a('ShaderNodeVectorMath', op='SUBTRACT', girdi={0: a('ShaderNodeTexNoise', 'Color', girdi={'Vector': p, 'Scale': 5., 'Detail': 2.}), 1: (.5, .5, .5)}), 'Scale': .05})
nr = a('ShaderNodeVectorMath', op='NORMALIZE', girdi={0: a('ShaderNodeVectorMath', op='ADD', girdi={0: nr, 1: dal_})})
yan = a('ShaderNodeBsdfAnisotropic', girdi={'Color': (1, .95, .9, 1), 'Roughness': .06, 'Normal': nr}); sef = a('ShaderNodeBsdfTransparent', girdi={0: (.93, .95, .945, 1)})
bk = a('ShaderNodeAddShader', girdi={0: a('ShaderNodeBsdfDiffuse', girdi={0: (.35, .38, .41, 1)}), 1: a('ShaderNodeBsdfTranslucent', girdi={0: (.62, .68, .73, 1)})})
a.bag(a('ShaderNodeMixShader', girdi={0: bz, 1: a('ShaderNodeMixShader', girdi={0: .024, 1: sef, 2: yan}), 2: bk}), o.inputs[0])
bm = bmesh.new(); bm.faces.new([bm.verts.new((x, YD + .004, z)) for x, z in [(-G + .02, Z0 + .02), (G - .02, Z0 + .02)] + kemer(G - .02, ZT - .03, 30)]); nesne('cam', bm, 'cam')
de('cam')

# ── oda ──
bm = bmesh.new(); kutu(bm, (-6, -.55, 3.42), (5, -.2, 3.75), .01); nesne('kiris', bm, 'kiris')
bm = bmesh.new(); kutu(bm, (-6, -4, 3.75), (5, .1, 3.85)); nesne('tavan', bm, 'kiris')
bm = bmesh.new(); kutu(bm, (-6.2, -7, -.2), (5.2, -6.9, 4)); kutu(bm, (-6.2, -7, -.2), (-6, .1, 4)); kutu(bm, (5, -7, -.2), (5.2, .1, 4)); kutu(bm, (-6.2, -7, -.3), (5.2, .1, -.2)); nesne('oda', bm, 'kiris')

# ── eşikteki eşyalar ──
m, a, b, o = malz('mum'); M['mum'] = m; tc = a('ShaderNodeNewGeometry', 'Position'); a.bag(a.rampa(a.gurultu(tc, 45., 4.), (.3, lin('#cbbd9e')), (.7, lin('#ded2b8'))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42
b.inputs['Subsurface Weight'].default_value = .7; b.inputs['Subsurface Radius'].default_value = (1., .82, .62); b.inputs['Subsurface Scale'].default_value = .010
a.bag(a('ShaderNodeBump', girdi={'Strength': .25, 'Distance': .002, 'Height': a.gurultu(tc, 160., 3.)}), b.inputs['Normal'])
m, a, b, o = malz('alev'); M['alev'] = m; t = a('ShaderNodeAttribute', 'Fac', attribute_name='t'); kn = a('ShaderNodeLayerWeight', 'Facing', girdi={0: .5})
rk = a.rampa(t, (0, lin('#3a5a9a')), (.16, lin('#c8742c')), (.34, lin('#ffd9a0')), (.62, lin('#ffc06a')), (1, lin('#ff7a22'))); gu = a.m('MULTIPLY', a.rampa(t, (0, (.05,) * 3 + (1,)), (.2, (.25,) * 3 + (1,)), (.42, (1,) * 3 + (1,)), (.75, (.8,) * 3 + (1,)), (1, (.3,) * 3 + (1,))), 15.)
op = a.m('MULTIPLY', a.ar(kn, .25, .98, 1., 0.), a.ar(t, 0., .22, .25, 1.)); a.bag(a('ShaderNodeMixShader', girdi={0: op, 1: a('ShaderNodeBsdfTransparent'), 2: a('ShaderNodeEmission', girdi={0: rk, 1: gu})}), o.inputs[0])
def mum(x, y, h, r, tohum, akinti):
    q = random.Random(tohum); bm = bmesh.new(); don(bm, [(r * 1.2, .002), (r * 2.2, .003), (r * 2.55, .014), (r * 2.62, .015), (r * 2.45, .010), (r * 1.3, .007), (r * .5, .007)], 40, (x, y, Z0)); nesne('tabak', bm, 'demir', duz=True)
    bm = bmesh.new(); don(bm, [(r * 1.04, .006), (r, .05), (r * .985, h * .6), (r * .97, h - .006), (r * .9, h + .002), (r * .78, h - .002), (r * .45, h - .010), (r * .1, h - .012)], 40)
    me = bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); g = ekle('mum', me, 'mum'); li = []
    for _ in range(akinti):                                      # damlayıp donmuş mum
        t = q.uniform(0, 6.28); boy = h * q.uniform(.18, .85); rr = q.uniform(.0028, .0052); z = h - .001; k = 0
        while z > h - boy: li.append(((math.cos(t) * r * .985, math.sin(t) * r * .985, z), (rr * (1 + .25 * math.sin(k * .7)), ) * 2 + (rr * 1.6,))); z -= rr * .8; t += q.uniform(-.02, .02); k += 1
        li.append(((math.cos(t) * r * 1.0, math.sin(t) * r * 1.0, z), (rr * 1.5, rr * 1.5, rr * 2.1)))
    for _ in range(26): t = q.uniform(0, 6.28); d = r * q.uniform(.85, 1.5); li.append(((math.cos(t) * d, math.sin(t) * d, .011), (r * q.uniform(.18, .42), r * q.uniform(.18, .42), .006 + .012 * max(0, 1.4 - d / r))))
    d = toplar('dm', li, 'mum'); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = g; d.select_set(True); g.select_set(True); bpy.ops.object.join(); kaynat(g, .0013, 5); oyna(g, lambda p: .0012 * MN.noise(Vector(p) * 38 + Vector((tohum, 0, 0)))); g.location = (x, y, Z0)
    toplar('fitil', [((x + .0012 * math.sin(i * .5), y, Z0 + h - .012 + i * .0022), (.0016, .0016, .002)) for i in range(14)], 'fitil')
    n, kt = 28, 26; pr = [(i / kt, .0128 * (math.sin(math.pi * min(1, (i / kt) ** .62)) ** .9) * (1 - .35 * (i / kt) ** 2) + .0002) for i in range(kt + 1)]; v, ts = [], []
    for t, rr in pr:
        for i in range(n): an = 2 * math.pi * i / n; v.append((x + rr * math.cos(an) + .003 * t * t * math.sin(tohum + t * 2), y + rr * math.sin(an), Z0 + h + .006 + t * .082)); ts.append(t)
    a = agdan('alev', v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(kt) for i in range(n)], 'alev'); a.visible_shadow = False; a.data.attributes.new('t', 'FLOAT', 'POINT').data.foreach_set('value', np.array(ts, 'f4'))
    l = bpy.data.lights.new('mum', 'POINT'); l.energy = MUMG; l.color = (1, .60, .29); l.shadow_soft_size = .02; o = bpy.data.objects.new('mumI', l); o.location = (x, y - .01, Z0 + h + .05); S.collection.objects.link(o)
MUMG = 4.2
mum(.93, -.12, .24, .032, 1, 9); mum(1.02, -.05, .12, .036, 5, 7)
# (mumun camdaki yansıması 2026-12-30'da kaldırıldı: mumun kendisinden kopuk, karda asılı iki alev gibi duruyordu)
de('mum')
bm = bmesh.new(); don(bm, [(.03, 0), (.05, 0), (.053, .006), (.05, .014), (.0455, .022), (.0435, .06), (.0425, .1), (.046, .121), (.0475, .126), (.0455, .128), (.043, .122), (.039, .1), (.039, .03), (.02, .022)], 56, (-.62, .04, Z0)); nesne('kupa', bm, 'kalay', duz=True)
toplar('kulp', [((-.62 - .040 - .034 * math.sin(math.pi * t) ** .8, .04, Z0 + .102 - .072 * t), (.0052, .0072, .0062)) for t in [i / 40 for i in range(41)]], 'kalay')
def kitap(x, y, z, w, d, h, aci):
    bm = bmesh.new(); kutu(bm, (-w / 2, -d / 2, 0), (w / 2, d / 2, .005)); kutu(bm, (-w / 2, -d / 2, h - .005), (w / 2, d / 2, h), .001); kutu(bm, (-w / 2, -d / 2, 0), (-w / 2 + .007, d / 2, h)); o = pah(nesne('kitap', bm, 'kapak'), .002)
    bm = bmesh.new()
    for i in range(18): q = R.uniform(0, .0022); kutu(bm, (-w / 2 + .007, -d / 2 + .005 + q, .005 + (h - .01) * i / 18), (w / 2 - .006 - q, d / 2 - .005 - q, .005 + (h - .01) * (i + .86) / 18))
    p = nesne('yaprak', bm, 'sayfa')
    for u in (o, p): u.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(aci, 4, 'Z')
kitap(.42, -.02, Z0, .2, .15, .035, .25)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.022, location=(.43, -.03, Z0 + .0525), rotation=(.35, .2, .5)); o = bpy.context.object; o.data.materials.append(M['zar']); pah(o, .0014)

# ── dışarı ──
def yuk(x, y): return -.35 + .28 * math.sin(x * .33 + 1) * math.sin(y * .21) + .12 * math.sin(x * .9 + y * .6) + max(0, y - 14) * .035 - .3 * math.exp(-((x - patika(y)) / .9) ** 2)
def patika(y): return .25 + 1.5 * math.sin(y * .16) + y * .03
IZ = []; y, s = 1.2, 1                                           # patikada eski ayak izleri (kar yarı doldurmuş)
while y < 24: eg = math.atan(.24 * math.cos(y * .16) + .03); IZ.append((patika(y) + s * .17 + R.uniform(-.05, .05), y, eg + s * -.12, R.uniform(.55, 1))); y += R.uniform(.44, .58); s = -s
def zem(x, y):
    p = Vector((x, y, 0)); d = .075 * MN.fractal(p * .55, 1., 2., 3) + .042 * MN.fractal(Vector((x * 1.5, y * 2.6, 7)), .9, 2., 4) + .012 * max(0, MN.noise(p * 6.5)); k = .05 * max(0, 1 - y / 30) * math.exp(-((x - patika(y)) / .42) ** 2) * (1 + MN.noise(p * 3.2)); z = yuk(x, y) + d - k; iz = 0
    if y < 24.5 and abs(x - patika(y)) < .6:
        for ix, iy, ia, g in IZ:
            if abs(y - iy) < .4:
                dx, dy = x - ix, y - iy; c, s = math.cos(ia), math.sin(ia); u, v = (dx * c - dy * s) / .125, (dx * s + dy * c) / .24; q = u * u + v * v
                if q < 6: iz = max(iz, g / (1 + math.exp((q - 1) * 4))); z += g * (-.17 / (1 + math.exp((q - 1) * 5)) + .026 * math.exp(-(q - 2.1) ** 2 * 2))
    return z, iz
xs = np.concatenate([-48 + 44 * np.linspace(0, 1, 46) ** .8, np.arange(-3.95, 5.6, .03), 5.65 + 44 * np.linspace(0, 1, 46) ** 1.25]); ys = [.7]
while ys[-1] < 80: ys.append(ys[-1] + (.05 if ys[-1] < 9 else .05 * (ys[-1] / 9) ** 1.6))
v, izz = [], []
for y in ys:
    for x in xs: z, i = zem(x, y); v.append((x, y, z)); izz.append(i)
nx = len(xs); idx = np.arange(len(v)).reshape(len(ys), nx); zo = agdan('zemin', v, np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4), 'zemin'); zo.data.attributes.new('iz', 'FLOAT', 'POINT').data.foreach_set('value', np.array(izz, 'f4')); de('zemin', len(v))

# köknar: iğneleri tek tek çizilmiş birkaç dal; ağaç bu dalların kopyalarından kurulur (bellek az gider)
m, a, b, o = malz('igne'); M['igne'] = m; at = a('ShaderNodeAttribute', 'Fac', attribute_name='uc'); oi = a('ShaderNodeObjectInfo', 'Random')
c = a.rampa(at, (0, lin('#0c2013')), (.55, lin('#1a4226')), (1, lin('#3b6a47'))); c = a('ShaderNodeHueSaturation', girdi={'Hue': a.ar(oi, 0., 1., .485, .52), 'Value': a.ar(oi, 0., 1., .75, 1.3), 'Saturation': 1.1, 'Color': c})
a.bag(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6; b.inputs['Specular IOR Level'].default_value = .3; sisle(a, b.outputs[0], o)
duz('govde', '#241a13', .95, 0, .5, 9, .8, sis=True)
def dal(L, th, kol):
    g = np.random.default_rng(th); eg = g.uniform(-.06, .06); eksen = lambda s: np.array([L * s * .98, L * eg * math.sin(s * 3), L * (-.20 * s ** 1.2 + .17 * s ** 3)]); cizgi, karli = [], []
    n = 14; cizgi.append((np.array([eksen(i / n) for i in range(n + 1)]), .5)); s = .1; yan = 1
    while s < .985:
        l = L * .47 * (1 - s) ** .72 * min(1, .45 + s * 2.2) * g.uniform(.72, 1.12) + .045; p0 = eksen(s); aci = math.radians(g.uniform(48, 66) - 14 * s) * yan; sark = g.uniform(.18, .42)
        f = lambda t, l=l, p0=p0, aci=aci, sark=sark: p0 + np.array([math.cos(aci) * l * t + .12 * l * t * t, math.sin(aci) * l * t, -sark * l * t ** 1.5]); k = max(3, int(l / .07)); cizgi.append((np.array([f(i / k) for i in range(k + 1)]), 1.)); karli.append((f, l, s)); t = .16
        while t < .95 and l > .12:
            for yy in (1, -1):
                l2 = l * .42 * (1 - t) ** .7 * g.uniform(.65, 1.15) + .03; a2 = aci + yy * math.radians(g.uniform(38, 58)); q0 = f(t); s2 = g.uniform(.25, .65); cizgi.append((np.array([q0 + np.array([math.cos(a2) * l2 * u, math.sin(a2) * l2 * u, -s2 * l2 * u ** 1.4]) for u in (0, .5, 1)]), 1.))
            t += .055 / l * g.uniform(.8, 1.3)
        s += .036 / L * g.uniform(.75, 1.25) * 1.4; yan = -yan
    V, F, A = [], [], []; no = 0                                  # iğneler: ince üçgenler
    for P, agir in cizgi:
        sg = np.diff(P, axis=0); sl = np.linalg.norm(sg, axis=1); top = sl.sum(); kac = int(top * 330 * agir) + 4; u = np.sort(g.uniform(0, 1, kac)); cs = np.concatenate([[0], np.cumsum(sl)]) / top; j = np.clip(np.searchsorted(cs, u, 'right') - 1, 0, len(sl) - 1)
        w = ((u - cs[j]) * top / sl[j])[:, None]; q = P[j] + sg[j] * w; t = sg[j] / sl[j][:, None]; yn = np.cross(t, (0, 0, 1)); yn /= np.linalg.norm(yn, axis=1)[:, None] + 1e-6; up = np.cross(yn, t); fi = g.uniform(-.35, math.pi + .35, kac)[:, None]
        r = np.cos(fi) * yn + np.sin(fi) * up * .8; y_ = t * g.uniform(.45, .95, kac)[:, None] + r; y_ /= np.linalg.norm(y_, axis=1)[:, None]; boy = (g.uniform(.017, .029, kac) * (1 - .35 * u))[:, None]; e = np.cross(y_, g.normal(size=(kac, 3))); e /= np.linalg.norm(e, axis=1)[:, None]; e *= .0019
        V.append(np.stack([q - e, q + e, q + y_ * boy], 1).reshape(-1, 3)); A.append(np.stack([u * .55, u * .55, .3 + u * .7], 1).ravel())
    V = np.concatenate(V); o = agdan(f'dal{th}', V, np.arange(len(V)).reshape(-1, 3), 'igne', duz=False, kol=kol); o.data.attributes.new('uc', 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate(A).astype('f4'))
    P = np.array([eksen(i / 10) for i in range(11)]); hv, hf = [], []                                   # dalın odunu
    for i, q in enumerate(P): hv += [q + .013 * L * (1.05 - i / 10) * np.array([0, math.cos(b), math.sin(b)]) for b in (0, 1.57, 3.14, 4.71)]
    hf = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(10) for j in range(4)]; od = agdan(f'odun{th}', hv, hf, 'govde', kol=kol)
    li = []; fz = g.uniform(0, 50)                               # kar yükü: dalların üstünde yer yer birleşen yastıklar
    for s in np.arange(.06, .93, .028 / L):
        if MN.noise(Vector((s * L * 3.2, fz, 0))) > -.18: r = g.uniform(.024, .046) * (1.15 - .55 * s) * min(1.25, L ** .4); li.append((eksen(s) + (0, 0, .012), (r * 1.3, r * 1.1, r * .55)))
    for f, l, s in karli:
        for t in np.arange(.08, .86, .03 / l):
            p = f(t)
            if MN.noise(Vector((p[0] * 4.2, p[1] * 4.2, fz))) > .0 + .25 * t: r = g.uniform(.016, .036) * (1.1 - .5 * t) * min(1.2, L ** .3); li.append((p + (0, 0, .009), (r * 1.25, r * 1.25, r * .5)))
    kr = toplar(f'kar{th}', li, 'kar'); kaynat(kr, .0105 if L > .8 else .008, 2); oyna(kr, lambda p: .006 * MN.noise(Vector(p) * 24)); S.collection.objects.unlink(kr); kol.objects.link(kr)
    return o.data, od.data, kr.data
depo = bpy.data.collections.new('depo'); DAL = {L: [dal(L, int(L * 100) + i, depo) for i in range(k)] for L, k in ((1.75, 4), (1.05, 4), (.5, 3))}; de('dallar', [len(d[0].polygons) for d in DAL[1.75]], [len(d[2].polygons) for d in DAL[1.75]])
def koknar(ad, H, RR, th, seyrek=.06):                            # yere kadar sarkan, sıkı köknar
    q = random.Random(th); kol = bpy.data.collections.new(ad); bm = bmesh.new(); ex = lambda z: (.12 * math.sin(z * .5 + th), .12 * math.cos(z * .4 + th)); hal = []
    for i in range(13):
        z = H * i / 12; r = H * .0125 * (1 - i / 12) ** .8 + .006; hal.append([bm.verts.new((ex(z)[0] + r * math.cos(t), ex(z)[1] + r * math.sin(t), z - .1)) for t in [6.283 * j / 9 for j in range(9)]])
    for a, b in zip(hal, hal[1:]):
        for i in range(9): bm.faces.new((a[i], a[(i + 1) % 9], b[(i + 1) % 9], b[i]))
    me = bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.shade_smooth(); ekle(ad, me, 'govde', kol=kol); z, fa = H * .055, 0
    while z < H * .985:
        t = z / H; r = RR * (1 - t) ** .82 * (1 + .1 * math.sin(z * 2.1 + th)) + .07; n = 8 if t < .6 else 6 if t < .85 else 5; fa += 2.4
        for i in range(n):
            if q.random() < seyrek: continue
            L = r * q.uniform(.72, 1.14); sn = min(DAL, key=lambda k: abs(math.log(k / L))); d = q.choice(DAL[sn]); ol = L / sn; e = -.30 + .95 * t ** 1.5 + q.uniform(-.12, .12); zz = z + q.uniform(-.07, .07)
            mt = Matrix.Translation((*ex(zz), zz)) @ Matrix.Rotation(fa + 6.283 * i / n + q.uniform(-.25, .25), 4, 'Z') @ Matrix.Rotation(-e, 4, 'Y') @ Matrix.Rotation(q.uniform(-.2, .2), 4, 'X') @ Matrix.Diagonal((ol, ol * q.choice((1, -1)), ol, 1))
            for p in d: o = bpy.data.objects.new('d', p); o.matrix_world = mt; kol.objects.link(o)
        z += (.20 if t < .75 else .15) * q.uniform(.85, 1.15)
    for i in range(2): o = bpy.data.objects.new('uc', DAL[.5][i][0]); o.matrix_world = Matrix.Translation((*ex(H), H - .32)) @ Matrix.Rotation(i * 1.7, 4, 'Z') @ Matrix.Rotation(-1.5, 4, 'Y') @ Matrix.Diagonal((.95, .45, .45, 1)); kol.objects.link(o)
    return kol, H
TUR = [koknar('k1', 7.6, 1.75, 1), koknar('k2', 8.8, 1.7, 2, .1), koknar('k3', 6.4, 1.6, 3), koknar('k4', 9.6, 2.0, 4, .12)]; FIDAN = [koknar('f1', 1.5, .5, 7), koknar('f2', 1.05, .42, 8)]; de('ağaç türleri', [len(t[0].objects) for t in TUR])
def agac(x, y, b, tur=None, gom=.12):
    kol, H = tur or R.choice(TUR); e = bpy.data.objects.new('agac', None); e.instance_type = 'COLLECTION'; e.instance_collection = kol; k = b / H; e.location = (x, y, yuk(x, y) - gom); e.rotation_euler = (R.uniform(-.03, .03), R.uniform(-.03, .03), R.uniform(0, 6.28)); e.scale = (k * R.uniform(.92, 1.08),) * 2 + (k,); S.collection.objects.link(e)
# ön çerçeve: iki yanda büyük ağaçlar (geyik alanı x -2.2..3, y 6..16 boş kalır)
for x, y, b, t in ((-3.55, 7.6, 8.2, 3), (5.0, 9.4, 8.6, 1), (-4.3, 12.4, 9.0, 0), (6.1, 14.6, 9.5, 3), (-2.75, 17.2, 9.2, 1), (-1.5, 21.5, 7.6, 0), (4.35, 17.4, 9.6, 3), (3.1, 21.8, 7.8, 2), (-4.4, 20.5, 9.8, 0), (5.6, 21., 9.8, 0)): agac(x, y, b, TUR[t])
agac(-3.0, 10.2, 1.5, FIDAN[0]); agac(3.75, 11.6, 1.7, FIDAN[1]); agac(4.3, 13.2, 1.1, FIDAN[0]); yer = []
for i in range(4000):
    y = 23 + 42 * R.random() ** .75; x = R.uniform(-1, 1) * (5 + y * .62)
    if abs(x - patika(min(y, 30))) > 1.9 - max(0, y - 34) * .12 and all((x - p) ** 2 + (y - q) ** 2 > (1.5 + y * .012) ** 2 for p, q in yer): yer.append((x, y)); agac(x, y, R.uniform(6, 11) * (.8 if R.random() < .25 else 1))
    if len(yer) > 300: break
de('orman', len(yer))
# eşiğin hemen dışında karın içinden çıkan kuru otlar
bm = bmesh.new()
for _ in range(70):
    x, y = R.choice((R.uniform(-1.9, -1.0), R.uniform(1.4, 2.4))), R.uniform(3.6, 5.8); z = yuk(x, y); eg = R.uniform(-.12, .12), R.uniform(-.08, .08); h = R.uniform(.12, .34); a = [bm.verts.new((x + s * .0025, y, z - .02)) for s in (-1, 1)]; b = [bm.verts.new((x + eg[0] * .5 + s * .002, y + eg[1] * .5, z + h * .6)) for s in (-1, 1)]; t = bm.verts.new((x + eg[0] * 1.6, y + eg[1], z + h)); bm.faces.new((a[0], a[1], b[1], b[0])); bm.faces.new((b[0], b[1], t))
duz('ot', '#4a4032', .95, sis=True); nesne('ot', bm, 'ot')

# ── fener: patikanın kenarında, başı sağ orta gözün içinde ──
FX, FY = 2.62, 11.5; fz = yuk(FX, FY); LX, LZ = 2.12, 1.66; bm = bmesh.new(); kutu(bm, (FX - .055, FY - .055, fz - .2), (FX + .055, FY + .055, 2.42), .012); kutu(bm, (LX - .12, FY - .035, 2.13), (FX + .16, FY + .035, 2.21), .008)
prizma(bm, [(FX - .05, 1.78), (FX - .05, 1.86), (FX - .33, 2.14), (FX - .39, 2.14)], FY - .025, FY + .025); pah(nesne('direk', bm, 'govde'), .01)
o = toplar('dkar2', [((FX + R.uniform(-.03, .03), FY + R.uniform(-.03, .03), 2.44), (.075, .075, .05)) for _ in range(5)] + [((LX - .1 + i * .03, FY, 2.215 + R.uniform(0, .012)), (.035, .042, R.uniform(.02, .036))) for i in range(24)] + [((FX + math.cos(i) * .16, FY + math.sin(i) * .16, fz - .02), (R.uniform(.12, .3), R.uniform(.12, .3), R.uniform(.05, .09))) for i in range(9)], 'kar'); kaynat(o, .012, 2)
RD = random.Random(41); zd = zem(FX, FY)[0]; de('direk dibi', round(fz, 3), round(zd, 3))      # direğin dibine rüzgârın yığdığı kar (R'ye dokunmaz: orman aynı kalır)
bm = bmesh.new(); kutu(bm, (FX - .055, FY - .055, zd - .5), (FX + .055, FY + .055, fz), .0); nesne('direkDip', bm, 'govde')
o = toplar('dkar3', [((FX + .02, FY - .02, zd - .02), (.30, .26, .13)), ((FX - .13, FY - .06, zd - .03), (.30, .24, .10)), ((FX + .20, FY + .02, zd - .03), (.34, .26, .10)), ((FX + .02, FY - .07, zd + .05), (.13, .10, .09))] + [((FX + RD.uniform(-.34, .36), FY + RD.uniform(-.2, .12), zd - .03), (RD.uniform(.10, .22), RD.uniform(.10, .2), RD.uniform(.05, .08))) for _ in range(10)], 'kar'); kaynat(o, .012, 6); oyna(o, lambda p: .010 * MN.noise(Vector(p) * 7))
once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(IN / 'wooden_lantern_01' / 'wooden_lantern_01.gltf')); yeni = [o for o in bpy.data.objects if o not in once]; de('fener', [(o.name, o.type, [m.name for m in o.data.materials] if o.type == 'MESH' else '') for o in yeni])
kok = bpy.data.objects.new('fkok', None); S.collection.objects.link(kok)
for o in yeni:
    if o.parent is None: o.parent = kok
    if o.type == 'MESH':
        o.visible_shadow = False
        for m in o.data.materials:
            a = Ag(m.node_tree)
            if 'glass' in m.name.lower(): a.bag(a('ShaderNodeAddShader', girdi={0: a('ShaderNodeBsdfTransparent', girdi={0: (.8, .75, .7, 1)}), 1: a('ShaderNodeEmission', girdi={0: lin('#ffa646'), 1: .5})}), a.n['Material Output'].inputs[0])
kok.location = (LX, FY, LZ - .33); kok.rotation_euler = (0, 0, .35); kok.scale = (1.15,) * 3
m, a, b, o = malz('fisik'); M['fisik'] = m; a.bag(a('ShaderNodeEmission', girdi={0: lin('#ffbe70'), 1: 26.}), o.inputs[0]); o = toplar('falev', [((LX, FY, LZ - .16), (.03, .03, .055))], 'fisik'); o.visible_shadow = False
bm = bmesh.new(); kutu(bm, (LX - .003, FY - .003, LZ + .2), (LX + .003, FY + .003, 2.14)); nesne('zincir', bm, 'demir')
toplar('fkar', [((LX + R.uniform(-.07, .07), FY + R.uniform(-.07, .07), LZ + .1), (.05, .05, .018)) for _ in range(9)], 'kar')
l = bpy.data.lights.new('fener', 'POINT'); l.energy = 210; l.color = (1, .58, .25); l.shadow_soft_size = .07; o = bpy.data.objects.new('fenerI', l); o.location = (LX, FY - .02, LZ - .13); S.collection.objects.link(o)
m, a, b, o = malz('hale'); M['hale'] = m; r = a('ShaderNodeVectorMath', 'Value', op='LENGTH', girdi={0: a('ShaderNodeTexCoord', 'Object')}); g_ = a.m('MULTIPLY', a.m('POWER', a.ar(r, 0., 1.5, 1., 0.), 3.2), .2)      # pus içinde ışık halesi
a.bag(a('ShaderNodeAddShader', girdi={0: a('ShaderNodeBsdfTransparent'), 1: a('ShaderNodeEmission', girdi={0: lin('#ffab5e'), 1: g_})}), o.inputs[0])
o = agdan('hale', [(-1.5, 0, -1.5), (1.5, 0, -1.5), (1.5, 0, 1.5), (-1.5, 0, 1.5)], [(0, 1, 2, 3)], 'hale'); o.location = (LX, FY - .4, LZ - .14); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False

# ── ışık: kapalı havada alacakaranlık ──
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; a = Ag(w.node_tree); yon = a('ShaderNodeTexCoord', 'Generated'); kr = a('ShaderNodeLightPath', 'Is Camera Ray')
isik = a.rampa(a('ShaderNodeSeparateXYZ', 2, girdi={0: yon}), (0, lin('#8d9ba6')), (.3, lin('#8797a6')), (1, lin('#74879b')))
a.bag(a.kar(kr, isik, gok(a, yon)), a.n['Background'].inputs[0]); a.bag(a('ShaderNodeMix', girdi={0: kr, 2: .72, 3: GOKG}), a.n['Background'].inputs[1])
g = bpy.data.lights.new('ay', 'SUN'); g.energy = .85; g.color = (.8, .9, 1); g.angle = .22; o = bpy.data.objects.new('ay', g); o.rotation_euler = (math.radians(-68), math.radians(20), 0); S.collection.objects.link(o)
l = bpy.data.lights.new('dolgu', 'AREA'); l.energy = 30; l.size = 1.6; l.color = (.80, .87, 1); o = bpy.data.objects.new('dolgu', l); o.location = (-3.2, -3.2, 3.6); o.rotation_euler = (math.radians(48), 0, math.radians(-32)); o.visible_glossy = False; S.collection.objects.link(o)

l = bpy.data.lights.new('ocak', 'AREA'); l.energy = 5; l.size = 1.8; l.color = (1, .84, .68); o = bpy.data.objects.new('ocak', l); o.location = (-.2, -3.9, .9); o.rotation_euler = (math.radians(96), 0, 0); o.visible_glossy = False; S.collection.objects.link(o)      # odanın içinden belli belirsiz ocak ışığı: doğrama seçilsin

# ── kamera (SÖZLEŞME: pencere.py ile aynı) ──
def kam(ad, yer, mm, kx=0, kz=0):
    c = bpy.data.cameras.new(ad); c.lens = mm; c.shift_x, c.shift_y = kx, kz; o = bpy.data.objects.new(ad, c); o.location = yer; o.rotation_euler = (math.pi / 2, 0, 0); S.collection.objects.link(o); return o
S.camera = kam('a', (-.25, -3.6, 1.72), 34, -.115, .055)
c = S.cycles; S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = ORNEK; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.transparent_max_bounces = 10; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 30; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; S.render.use_persistent_data = True
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .55
S.render.resolution_x, S.render.resolution_y = W, W * 9 // 16; S.render.image_settings.file_format = 'PNG'
UST = any(k.startswith('ust=') for k in ek)                       # kemerin tepesi 16:9 kadrajın dışında kalıyordu (2026-12-30): aynı kamera, yalnızca yukarıdaki 162 piksel (+20 piksel bindirme). sahne_hazirla.py ekler
if UST: S.render.resolution_y = round(W * 182 / 1920); S.camera.data.shift_y += 611 / 1920
if KES: S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = map(float, KES.split(','))
if KAM == ['on']:                                                # camın önünde kalanlar (doğrama, camdaki kar ve buz) saydam zeminde: hayvanlar bunun arkasında çizilir
    for o in S.objects:
        if o.type != 'CAMERA' and (o.location.y > .7 or o.type == 'MESH' and min((o.matrix_world @ Vector(b)).y for b in o.bound_box) > .7): o.hide_render = True
    S.objects['zemin'].hide_render = True; S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; c.use_denoising = False; c.max_bounces = 0; S.render.filepath = str(D / f'ham-on-{W}.png'); bpy.ops.render.render(write_still=True); sys.exit()
for k0 in KAM:
    son = k0.endswith('-')
    for o in S.objects:
        if o.name.startswith('alev'): o.hide_render = son
        if o.name.startswith('mumI'): o.data.energy = 0 if son else MUMG
    S.render.filepath = str(D / f'ham-{k0[0]}{"-sonuk" if son else ""}-{W}{"-kes" if KES else ""}{"-ust" if UST else ""}.png'); bpy.ops.render.render(write_still=True); de('cizildi', k0)
