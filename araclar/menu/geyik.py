# Menü penceresinin dışındaki geyik: CC0 model (Quaternius Stag) inceltilir, tüylenir, pencere.py'nin a kamerasından saydam çizilir
#   python araclar/agir.py blender araclar/menu/geyik.py -- <model.glb> <çıktı klasörü> <iş> [örnek] [kare kare ...]
#   iş: yakin (nötr yakın bakış) | maske (geyiğin önünde kalanlar) | otla | kaldir | bak | kac    kare verilmezse klibin hepsi
import bpy, bmesh, math, random, sys, pathlib
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree
ek = sys.argv[sys.argv.index('--') + 1:]; GLB, CIK, IS = ek[:3]; ORN = int(ek[3]) if len(ek) > 3 else 48; KARE = [int(x) for x in ek[4:]]
D = pathlib.Path(__file__).resolve().parent; CIK = pathlib.Path(CIK); CIK.mkdir(parents=True, exist_ok=True)
# ── sahne: pencere.py'nin kendisi, çizim döngüsü hariç ──
kod = (D / 'pencere.py').read_text('utf-8'); kod = kod[:kod.index('for k0 in KAM:')]
sys.argv = ['x', '--', '1920', str(ORN), 'a']; P = {'__file__': str(D / 'pencere.py'), '__name__': 'pencere'}; exec(compile(kod, 'pencere', 'exec'), P)
S, mat, lin = bpy.context.scene, P['mat'], P['lin']; S.camera = P['K']['a']; S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'
S.render.use_border = S.render.use_crop_to_border = True; S.frame_set(0)
def sinir(x0, y0, x1, y1): S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0, x1, 1 - y1, 1 - y0
YERX, YERY, BOY = -.93, 12.3, .457                # durduğu yer, modelin ölçeği (omuz 1,35 m)
DIS = ('zemin', 'agac', 'direk', 'fener', 'fkap', 'ay')
if IS == 'maske':                                  # geyiğin önünde kalan her şey opak: duvar, doğrama, ön ağaçlar
    for o in S.objects:
        if o.type != 'MESH': continue
        ad = o.name.split('.')[0]; on = min((o.matrix_world @ v.co).y for v in o.data.vertices)
        if ad == 'zemin' or ad in DIS and on > YERY - 1.2: o.hide_render = True
    S.cycles.samples = ORN; S.cycles.use_denoising = False; S.cycles.max_bounces = 0; sinir(.44, 0, .88, 1); S.render.use_crop_to_border = False
    S.render.filepath = str(CIK / 'maske.png'); bpy.ops.render.render(write_still=True); sys.exit()
for o in list(S.objects):
    if o.type != 'CAMERA' and o.name.split('.')[0] not in DIS + ('fenerI',) or o.name.startswith('agac') and o.data.vertices[0].co.y > 30: bpy.data.objects.remove(o)
S.objects['fenerI'].data.energy = 11                                          # fenerin turuncusu postu boyamasın
Z = S.objects['zemin']; bpy.context.view_layer.update(); AGAC = BVHTree.FromObject(Z, bpy.context.evaluated_depsgraph_get())
def yer(x, y): return AGAC.ray_cast(Vector((x, y, 50)), Vector((0, 0, -1)))[0].z
for o in S.objects:
    if o.type == 'MESH': o.is_shadow_catcher = True; o.visible_camera = o is Z

# ── model ──
once = set(S.objects); bpy.ops.import_scene.gltf(filepath=GLB); yeni = set(S.objects) - once
for o in list(yeni):
    if o.name.startswith('Icosphere'): yeni.discard(o); bpy.data.objects.remove(o)
ARM = next(o for o in yeni if o.type == 'ARMATURE'); G = next(o for o in yeni if o.name == 'Stag'); BOY_ = next(o for o in yeni if o.name == 'Stag_Horns'); KOK = next(o for o in yeni if o.parent is None)
ARM.data.pose_position = 'REST'; bpy.context.view_layer.update(); A0 = ARM.matrix_world.copy(); RA = random.Random(3)
def sec(o, kip='OBJECT'):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    if bpy.context.mode != kip: bpy.ops.object.mode_set(mode=kip.split('_')[0])
def yumusak(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def kar(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
# kulak kemikleri
sec(ARM); bpy.ops.object.mode_set(mode='EDIT'); T = A0.inverted()
for s, ad in ((1, 'Kulak.L'), (-1, 'Kulak.R')):
    b = ARM.data.edit_bones.new(ad); b.head = T @ Vector((s * .3, -2.12, 3.97)); b.tail = T @ Vector((s * .75, -2.05, 4.2)); b.parent = ARM.data.edit_bones['Head']
bpy.ops.object.mode_set(mode='OBJECT')
# gövde: birleştir, biçimi düzelt, yumuşat
AD = [m.name.split('.0')[0] + '.' + m.name.split('.')[1] if '.' in m.name else m.name for m in G.data.materials]; sec(G)
W = G.matrix_world.copy(); Wi = W.inverted(); me = G.data; gi = {g.name: g.index for g in G.vertex_groups}; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.transform(bm, matrix=W, verts=bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.9, angle_shape_threshold=.9)
dl = bm.verts.layers.deform.active; baslar = {gi['Head']}
for v in bm.verts:
    x, y, z = v.co; bas = sum(w for g, w in v[dl].items() if g in baslar) > .5
    if bas and abs(x) > .33 and z > 3.8 and y > -2.4: s = 1 if x > 0 else -1; k = Vector((s * .31, -2.12, 3.98)); v.co = k + (v.co - k) * 1.22; continue       # kulaklar biraz büyür
    if bas and y < -2.5: v.co.y -= .1 * yumusak(-2.5, -3.05, y); v.co.x *= 1 - .1 * yumusak(-2.5, -2.9, y)   # burun uzar, incelir
    if bas and y > -2.65: v.co.x *= .9
    g = yumusak(2.6, 1.9, z) * yumusak(-1.75, -1.0, y) * yumusak(.9, -.2, y) * (z > 1.65)
    v.co.z -= .13 * g                               # göğüs derinleşir
    if bas and y < -2.85: v.co.x *= .72; v.co.z = 3.62 + (v.co.z - 3.62) * .74   # burun ucu küçülür
    if z > 2.55 and -1 < y < 1: v.co.z += .09 * math.cos(y * math.pi / 2)      # sırt çukuru dolar
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.transform(bm, matrix=Wi, verts=bm.verts); bm.to_mesh(me); bm.free(); me.shade_smooth()
if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
for m in [m for m in G.modifiers]: G.modifiers.remove(m)
ss = G.modifiers.new('s', 'SUBSURF'); ss.levels = 2; bpy.ops.object.modifier_apply(modifier='s')
# renk: kış postu, boz kahverengi; yele ve bacaklar koyu, kıç açık
GOV, SIRT, YELE, BACAK, KARIN, KIC, BASR, CENE = (lin(h)[:3] for h in ('#8a7560', '#6b5a4a', '#5b4a3b', '#594839', '#796655', '#d8c6aa', '#75614f', '#a89884'))
def renk(p, n, mal):
    x, y, z = p; a = abs(x)
    if mal == 'goz': return (.004, .004, .004)
    if mal == 'burun': return (.03, .026, .024)
    c = kar(GOV, SIRT, yumusak(2.55, 3.0, z)); c = kar(c, KARIN, yumusak(-.2, -.8, n[2]) * (z > 1.4)); c = kar(c, BACAK, yumusak(1.9, 1.25, z))
    bo = yumusak(-.75, -1.75, y + .35 * noise.noise(Vector(p) * 2.5)); c = kar(c, YELE, bo * .9); c = kar(c, BASR, yumusak(-2.1, -2.35, y) * yumusak(3.3, 3.6, z))
    c = kar(c, KIC, yumusak(1.22, 1.42, y) * yumusak(.42, .28, a) * yumusak(1.95, 2.2, z) * yumusak(3.05, 2.85, z) * yumusak(-.1, .35, n[1]))
    if y < -2.9 and n[2] < -.1: c = kar(c, CENE, .7)
    if a > .36 and z > 3.85 and n[1] < 0 and y < -1.8: c = kar(c, CENE, .5)
    return kar(c, tuple(q * .3 for q in c), yumusak(.22, .1, z))
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.transform(bm, matrix=W, verts=bm.verts); bm.normal_update(); dl = bm.verts.layers.deform.active
mal = {}                                           # özgün malzemeden göz ve burun
for i, m in enumerate(G.data.materials):
    k = m.name; mal[i] = 'goz' if k.startswith('Material.011') else 'burun' if k.startswith('Material.001') else ''
kL, kR = G.vertex_groups.new(name='Kulak.L').index, G.vertex_groups.new(name='Kulak.R').index
for v in bm.verts:
    x, y, z = v.co; q = 1.0
    if v[dl].get(gi['Head'], 0) > .5 and z > 3.8 and y > -2.45:
        t = yumusak(.3, .38, abs(x))
        if t > 0: w = v[dl]; w[gi['Head']] = 1 - t; w[kL if x > 0 else kR] = t
    alt = yumusak(-1.0, -1.4, y) * yumusak(-1.75, -1.9, y - (z - 3.3) * .55 - .55) if 0 else yumusak(.2, -.7, v.normal.y) * yumusak(-1.2, -1.5, y) * yumusak(3.75, 3.4, z) * (z > 1.9)
    v.co += v.normal * (.05 * noise.noise(v.co * 2.2) * yumusak(1.6, 2.0, z) * (y > -2.2) + alt * (.05 + .07 * noise.noise(v.co * 5)))
kume = {}                                          # bacaklar incelir: her yükseklikte kendi ortasına doğru
for v in bm.verts:
    if v.co.z < 2: kume.setdefault((v.co.x > 0, v.co.y > 0, round(v.co.z / .12)), []).append(v)
orta = {k: sum((v.co for v in q), Vector()) / len(q) for k, q in kume.items()}
for k, q in kume.items():
    for v in q:
        z = v.co.z / .12; a, b = math.floor(z), math.floor(z) + 1; m = orta.get((k[0], k[1], a), orta[k]).lerp(orta.get((k[0], k[1], b), orta[k]), z - a); o = 1 - .34 * yumusak(1.95, 1.35, v.co.z) * yumusak(.0, .4, v.co.z)
        v.co.x, v.co.y = m.x + (v.co.x - m.x) * o, m.y + (v.co.y - m.y) * o
bm.normal_update(); uclu = bm.calc_loop_triangles(); al = [(l[1].link_loops[0].calc_angle() if 0 else (l[1].vert.co - l[0].vert.co).cross(l[2].vert.co - l[0].vert.co).length / 2) for l in uclu]
# tüy: yüzeye yatık ince üçgenler; ağırlığı kökündeki noktadan alır
tuy = []
for l in RA.choices(uclu, al, k=52000):
    f = l[0].face; mm = mal[f.material_index]
    if mm: continue
    a, b = RA.random(), RA.random()
    if a + b > 1: a, b = 1 - a, 1 - b
    p = l[0].vert.co * (1 - a - b) + l[1].vert.co * a + l[2].vert.co * b; n = (l[0].vert.normal * (1 - a - b) + l[1].vert.normal * a + l[2].vert.normal * b).normalized(); x, y, z = p; a_ = abs(x)
    if z < .3: continue
    boyun = yumusak(-.8, -1.7, y) * yumusak(3.9, 3.6, z) * (z > 1.7) * yumusak(-2.6, -2.35, y); bas = y < -2.1 and z > 3.5 or y < -2.35
    if a_ > .34 and z > 3.8 and y > -2.4: ak, uz = Vector((x, .1, .3 * a_)), .03
    elif bas: ak, uz = Vector((0, .9, .25)), .04
    elif z < 1.75: ak, uz = Vector((0, .15, -1)), .05
    else: ak, uz = Vector((0, 1, -.35)).lerp(Vector((0, .35, -1)), boyun), .10 + .17 * boyun * yumusak(.5, -.6, n.y) + .05 * boyun
    if y > 1.25 and z > 1.95: uz = .1; ak = Vector((0, .2, -1))
    ak = ak + Vector([RA.gauss(0, .22) for _ in range(3)]); t = ak - n * ak.dot(n)
    if t.length < .05: continue
    t.normalize(); e = n.cross(t) * RA.uniform(.008, .017); uz *= RA.uniform(.6, 1.3); lift = RA.uniform(.1, .38)
    tuy.append((p - e - n * .01, p + e - n * .01, p + t * uz + n * uz * lift, max(((1 - a - b), l[0]), (a, l[1]), (b, l[2]), key=lambda q: q[0])[1].vert, renk(p, n, ''), RA.uniform(.72, 1.3) * (1 + .25 * noise.noise(p * 3))))
cl = bm.loops.layers.float_color.new('renk'); nv = []
for f in bm.faces:
    for l in f.loops: l[cl] = (*[q * (1 + .22 * noise.noise(l.vert.co * 3)) for q in renk(l.vert.co, l.vert.normal, mal[f.material_index])], 1)
for a, b, c, kok, r, k in tuy:
    w = dict(kok[dl].items()); vs = [bm.verts.new(q) for q in (a, b, c)]
    for v in vs:
        for g, q in w.items(): v[dl][g] = q
    f = bm.faces.new(vs)
    for l, ton in zip(f.loops, (.8, .8, 1.12)): l[cl] = (*[min(1, q * k * ton) for q in r], 1)
bmesh.ops.transform(bm, matrix=Wi, verts=bm.verts); bm.to_mesh(me); bm.free()
KESIT = []                                         # karın altında kalan toynak görünmez: zemine oturan düzlemin altı saydam
def postmat(ad, puruz):
    m = mat(ad, '#ffffff', puruz, sis=True); n = m.node_tree.nodes; a = n.new('ShaderNodeVertexColor'); a.layer_name = 'renk'; m.node_tree.links.new(a.outputs[0], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Specular IOR Level'].default_value = .25
    g = n.new('ShaderNodeNewGeometry'); dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; gt = n.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); L = m.node_tree.links; o = n['Material Output']; e = o.inputs[0].links[0].from_socket
    L.new(g.outputs['Position'], dt.inputs[0]); L.new(dt.outputs['Value'], gt.inputs[0]); L.new(gt.outputs[0], mx.inputs[0]); L.new(e, mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); KESIT.append((dt, gt)); return m
post = postmat('post', .8); goz = postmat('goz', .15); goz.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .6
for i in range(len(me.materials)): me.materials[i] = goz if mal[i] == 'goz' else post
me.shade_smooth(); sk = G.shape_key_add(name='Basis'); nf = G.shape_key_add(name='nefes')      # soluk: göğüs kafesi hafif açılır
for i, v in enumerate(me.vertices):
    p = W @ v.co; k = yumusak(-1.5, -.7, p.y) * yumusak(.95, .2, p.y) * yumusak(1.5, 2.0, p.z)
    if k: nf.data[i].co = Wi @ (p + Vector((p.x * .07, 0, (p.z - 2.5) * .035)) * k)
nf.slider_max = 2; G.modifiers.new('a', 'ARMATURE').object = ARM
# boynuz: başa oturur, küçülür
me = BOY_.data; W = BOY_.matrix_world.copy(); Wi = W.inverted(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.transform(bm, matrix=W, verts=bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.9, angle_shape_threshold=.9)
for v in bm.verts:
    s = 1 if v.co.x > 0 else -1; k = Vector((s * .24, -2.28, 4.27)); q = v.co - k; v.co = k + Vector((q.x * .74, q.y * .74, q.z * .82)) + Vector((-s * .07, -.05, -.2))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); cl = bm.loops.layers.float_color.new('renk'); a, b = lin('#54453a')[:3], lin('#b3a284')[:3]
bmesh.ops.transform(bm, matrix=Wi, verts=bm.verts); bm.to_mesh(me); bm.free(); sec(BOY_); me.shade_smooth()
if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
ss = BOY_.modifiers.new('s', 'SUBSURF'); ss.levels = ss.render_levels = 1; bpy.ops.object.modifier_apply(modifier='s'); at = me.color_attributes['renk']
for l in me.loops: p = W @ me.vertices[l.vertex_index].co; at.data[l.index].color = (*[q * (1 + .3 * noise.noise(p * 9)) for q in kar(a, b, yumusak(4.4, 5.2, p.z) * .8)], 1)
me.materials.clear(); me.materials.append(postmat('boynuz', .6))
ARM.data.pose_position = 'POSE'; KONUM = bpy.data.objects.new('KONUM', None); S.collection.objects.link(KONUM); KOK.parent = KONUM

# ── poz: hazır hareketten örnekle, karıştır, üstüne elle dön ──
PB = ARM.pose.bones; ESKI = {}
def ornek(ad, k):
    k = float(k)
    if (ad, k) not in ESKI:
        ARM.animation_data_create(); ac = bpy.data.actions[ad]; ARM.animation_data.action = ac; ARM.animation_data.action_slot = ac.slots[0]
        for p in PB: p.matrix_basis.identity()
        S.frame_set(int(k), subframe=k - int(k)); ESKI[ad, k] = {p.name: (p.location.copy(), p.rotation_quaternion.copy(), p.scale.copy()) for p in PB}; ARM.animation_data.action = None
    return ESKI[ad, k]
def karis(a, b, t):
    d = {}
    for n in a:
        (l, q, s), (l2, q2, s2) = a[n], b[n]; q2 = q2.copy()
        if q.dot(q2) < 0: q2.negate()
        d[n] = (l.lerp(l2, t), q.slerp(q2, t), s.lerp(s2, t))
    return d
def uygula(d):
    for n, (l, q, s) in d.items(): PB[n].rotation_mode = 'QUATERNION'; PB[n].location, PB[n].rotation_quaternion, PB[n].scale = l, q, s
    bpy.context.view_layer.update()
A3 = A0.to_3x3().normalized().inverted()
def don(ad, eks, der):                             # geyiğin kendi eksenlerinde döndür (ileri -Y, yukarı Z)
    p = PB[ad]; M = p.matrix.copy(); h = M.translation.copy(); p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(der), 4, A3 @ Vector(eks)) @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
BOYUN = (('Neck1', .16), ('Neck2', .24), ('Neck3', .27), ('Head', .33)); ZE, XE, YE = (0, 0, 1), (1, 0, 0), (0, 1, 0)
def cevir(yan, dik=0, yat=0):
    for ad, p in BOYUN: don(ad, ZE, yan * p); (dik and don(ad, XE, dik * p)); (yat and don(ad, YE, yat * p))
def kulak(l=0, r=0, ay=0): don('Kulak.L', ZE, l - ay); don('Kulak.R', ZE, -r + ay)
def kesit(x, y):
    e_ = .4; ax, ay = (yer(x + e_, y) - yer(x - e_, y)) / (2 * e_), (yer(x, y + e_) - yer(x, y - e_)) / (2 * e_); c0 = (yer(x + e_, y) + yer(x - e_, y) + yer(x, y + e_) + yer(x, y - e_)) / 4 - ax * x - ay * y
    for dt, gt in KESIT: dt.inputs[1].default_value = (ax, ay, -1); gt.inputs[1].default_value = -c0 + .004
def yerles(x, y, yon, dz=0, egim=.55):             # yon: baktığı yön, derece (180 = sola)
    h = Vector((math.cos(math.radians(yon)), math.sin(math.radians(yon)), 0)); d = .5; o, a = yer(*(Vector((x, y, 0)) + h * d).xy), yer(*(Vector((x, y, 0)) - h * d).xy)
    e = math.atan2(o - a, 2 * d) * egim; KONUM.scale = (BOY,) * 3; KONUM.rotation_mode = 'QUATERNION'; KONUM.location = (x, y, (o + a) / 2 - .11 + dz)
    kesit(x, y)
    KONUM.rotation_quaternion = Matrix.Rotation(e, 3, h.cross(Vector((0, 0, 1)))).to_quaternion() @ Matrix.Rotation(math.radians(yon + 90), 3, 'Z').to_quaternion()
def tepe(t, m, g): return math.exp(-((t - m) / g) ** 2)
YON, BAK_YAN, KSN = -32, -62, 72                    # duruş yönü, pencereye dönüş, döngü uzunluğu (24'lük kare)
def otla(i):                                       # i: 24'lük kare; 0..72 döngü
    E0 = 92; d = karis(ornek('AnimalArmature|Eating', E0 + i), ornek('AnimalArmature|Eating', E0 + i - KSN), yumusak(KSN - 26, KSN, i)); uygula(d); f = 2 * math.pi * i / KSN
    cevir(5 * math.sin(f), 13 + 1.6 * math.sin(2 * f + .6)); don('Head', XE, 2.2 * math.sin(6 * f)); kulak(16 * tepe(i, 22, 3) + 10 * tepe(i, 28, 2.5), 20 * tepe(i, 50, 3)); don('Tail1', ZE, 14 * tepe(i, 36, 2.5) - 14 * tepe(i, 41, 2.5) + 10 * tepe(i, 46, 2.5)); nf.value = .5 + .5 * math.sin(2 * f)
def bak(i):
    f = 2 * math.pi * i / KSN; d = karis(ornek('AnimalArmature|Idle', 0), ornek('AnimalArmature|Eating', 0), 0); uygula(d)
    cevir(BAK_YAN + 1.6 * math.sin(f) , 1.0 * math.sin(f + 1) - 1, 2.0 * math.sin(f)); kulak(8 + 34 * tepe(i, 30, 2.2) + 22 * tepe(i, 36, 2.2), 8 + 24 * tepe(i, 58, 2.6)); don('Tail1', ZE, 12 * tepe(i, 12, 2.5) - 12 * tepe(i, 17, 2.5)); nf.value = .5 + .5 * math.sin(2 * f)
def al(): return {p.name: (p.location.copy(), p.rotation_quaternion.copy(), p.scale.copy()) for p in PB}
BAS, SON = {}, {}
def kaldir(i, n=24):
    if not BAS: otla(0); BAS.update(al()); bak(0); SON.update(al())
    t = i / n; y = yumusak(0, .8, t); d = karis(BAS, SON, y); g = karis(BAS, SON, yumusak(.22, 1, t))        # önce boyun kalkar, sonra baş döner
    d['Head'], d['Neck3'] = g['Head'], g['Neck3']; uygula(d); don('Head', XE, -7 * tepe(t, .72, .14)); nf.value = .5
def kac(i):                                        # 24'lük kare; ürker, çöker, arkasını döner, açıklığa doğru koşup uzaklaşır (2026-12-30: önce sola, cama paralel atılıyordu)
    if not SON: bak(0); SON.update(al())
    J = lambda k: ornek('AnimalArmature|Gallop_Jump', k); DN = lambda k: ornek('AnimalArmature|Gallop', k % 12)
    if i <= 4: d = karis(SON, J(8.5), .7 * yumusak(1, 4.5, i))
    elif i <= 8: d = karis(karis(SON, J(8.5), .7), J(8.5 + (i - 4) * .7), yumusak(4, 8, i))
    else: d = karis(J(min(33, 11.3 + (i - 8) * .84)), DN((i - 15) * .92), yumusak(14, 20, i))      # sıçrayıştan dörtnala
    if i > 4: d = karis(d, J(8.5), .3 * tepe(i, 9.5, 3))          # at gibi şaha kalkmasın
    uygula(d)
    if i < 5: don('Neck1', XE, -7 * tepe(i, 3, 1.6)); don('Head', XE, 5 * tepe(i, 3, 1.6))
    ta = tepe(i, 9, 3.6); cevir(24 * ta)             # baş dönüşe öncülük eder
    kulak(-20 * yumusak(6, 12, i), -20 * yumusak(6, 12, i)); don('Tail1', XE, 40 * yumusak(4, 10, i)); nf.value = .5
    yon = lambda k: YON + (76 - YON) * yumusak(3.5, 17, k) + 16 * yumusak(26, 40, k); hiz = lambda k: 9.5 * yumusak(9, 21, k)
    a = math.radians(YON); x, y = YERX - math.cos(a) * .66, YERY - math.sin(a) * .66                         # arka ayakların üstünde döner
    for k in range(int(i * 4)): a = math.radians(yon(k / 4)); x += math.cos(a) * hiz(k / 4) / 96; y += math.sin(a) * hiz(k / 4) / 96
    a = math.radians(yon(i)); yerles(x + math.cos(a) * .66, y + math.sin(a) * .66, yon(i), .03 * yumusak(5, 9, i))
    KONUM.rotation_quaternion = Quaternion((math.cos(a), math.sin(a), 0), math.radians(-7 * tepe(i, 10, 4))) @ KONUM.rotation_quaternion
KLIP = dict(otla=(otla, KSN, 2, (.48, .51, .70, .88)), kaldir=(kaldir, 24, 2, (.48, .51, .70, .88)), bak=(bak, KSN, 2, (.48, .51, .70, .88)), kac=(kac, 44, 1, (.46, .46, .70, .88)))
S.cycles.samples = ORN; S.cycles.use_denoising = True; S.cycles.adaptive_threshold = .04; S.render.fps = 24; S.render.use_persistent_data = True
if IS == 'yakin':                                  # nötr yakın bakış: yalnızca modeli yargılamak için
    for o in S.objects:
        if o.is_shadow_catcher: o.hide_render = True
    S.render.film_transparent = False; S.render.use_border = False; S.render.resolution_x, S.render.resolution_y = 760, 760
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == 'MAP_RANGE' and abs(n.inputs['To Max'].default_value - .97) < 1e-4: n.inputs['To Max'].default_value = 0
    bak(0); KONUM.location = (0, 0, 0); c = bpy.data.cameras.new('y'); c.type = 'ORTHO'; co = bpy.data.objects.new('y', c); S.collection.objects.link(co); S.camera = co
    def cek(ad, yon, mer, ol): co.location = Vector(mer) + Vector(yon) * 20; co.rotation_euler = (-Vector(yon)).to_track_quat('-Z', 'Y').to_euler(); c.ortho_scale = ol; S.render.filepath = str(CIK / f'y-{ad}.png'); bpy.ops.render.render(write_still=True)
    cek('1bak', (1, -.27, .08), (0, -.4, 2.7), 6.3); cek('3bas', (1, -.2, .05), (0, -1.9, 4.2), 2.6); uygula(ornek('AnimalArmature|Idle', 0)); cek('2on', (.75, -.75, .1), (0, -.4, 2.7), 6.3); otla(0); cek('4otla', (1, -.27, .08), (0, -.4, 2.7), 6.3); sys.exit()
fn, son, adim, sn = KLIP[IS]; sinir(*sn); yerles(YERX, YERY, YON)
kareler = KARE or list(range(0, son + (IS == 'kaldir' or IS == 'kac'), adim))
if IS == 'kac':                                    # hareket bulanıklığı için bütün pozlar anahtarlanır; toynaklardan kar sıçrar
    onceki = {}; ayak = {}; pozlar = []             # önce bütün pozlar toplanır, sonra tek harekete yazılır (örnekleme hareketi değiştiriyor)
    for i in range(-1, son + 2):
        fn(max(0, i)); pozlar.append((i + 1, al(), KONUM.location.copy(), KONUM.rotation_quaternion.copy()))
        for b in ('FF.L', 'FF.R', 'FFB.L', 'FFB.R'): ayak[i, b] = ARM.matrix_world @ PB[b].matrix.translation
    ARM.animation_data.action = None
    for kare, d, yer_, q_ in pozlar:
        for ad, (l, q, s) in d.items():
            if ad in onceki and q.dot(onceki[ad]) < 0: q.negate()
            onceki[ad] = q; p = PB[ad]; p.location, p.rotation_quaternion, p.scale = l, q, s
            for y_ in ('location', 'rotation_quaternion', 'scale'): p.keyframe_insert(y_, frame=kare)
        KONUM.location, KONUM.rotation_quaternion = yer_, q_; KONUM.keyframe_insert('location', frame=kare); KONUM.keyframe_insert('rotation_quaternion', frame=kare)
    kmat = mat('sicrama', '#dfe8ef', .9, sis=True); toz = []
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); tm = bpy.data.meshes.new('toz'); bm.to_mesh(tm); bm.free(); tm.shade_smooth(); tm.materials.append(kmat)
    for i in range(5, son):
        for b in ('FF.L', 'FF.R', 'FFB.L', 'FFB.R'):
            p, q = ayak[i, b], ayak[i - 1, b]; alcak = p.z - yer(p.x, p.y)
            if alcak < .1 and (q.z <= p.z + .004) and (p - q).length > .02:      # yerden kalkan ayak karı geriye savurur
                for _ in range(RA.randint(26, 40)):
                    o = bpy.data.objects.new('toz', tm); S.collection.objects.link(o); r = .004 + .012 * RA.random() ** 3; v = Vector((RA.uniform(-.2, 1.5), RA.uniform(-.9, .5), RA.uniform(.5, 2.3))); p0 = Vector((p.x + RA.gauss(0, .06), p.y + RA.gauss(0, .06), yer(p.x, p.y)))
                    o.scale = (0,) * 3; o.keyframe_insert('scale', frame=i); o.scale = (r,) * 3; o.keyframe_insert('scale', frame=i + 1)
                    for k in range(0, 13):
                        t = k / 24; o.location = p0 + v * t * (1 - .5 * t) + Vector((0, 0, -4.9 * t * t)); o.keyframe_insert('location', frame=i + 1 + k)
                    o.is_shadow_catcher = False; o.visible_shadow = False
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = .32
    for i in kareler: S.frame_set(i + 1); k = KONUM.location.xy; kesit(*k); S.render.filepath = str(CIK / f'{IS}-{i:03d}.png'); bpy.ops.render.render(write_still=True)
else:
    for i in kareler: fn(i); S.render.filepath = str(CIK / f'{IS}-{i:03d}.png'); bpy.ops.render.render(write_still=True)
