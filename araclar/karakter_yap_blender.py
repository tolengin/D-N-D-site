# -*- coding: utf-8 -*-
"""Kendi low poly karakterlerimiz (R8, 2026-12-28): araclar/karakterler/<ad>.py'deki biçimi iskeletli, boyalı modele çevirir.
  python araclar/agir.py blender araclar/karakter_yap_blender.py -- fighter            önizleme: 3d/karakter-yeni/fighter-*.png + .glb + .blend
  python araclar/agir.py blender araclar/karakter_yap_blender.py -- fighter siteye     ayrıca masa/savas/fighter.glb + .js
Seçenekler: hizli (gölge pişmez, yalnızca biçim) · yuz (yüzün yakın çekimi) · poz (kollar inik, silahlar elde)
Sınıf dosyasında: yap() → (Beden, Ag) · isteğe bağlı SILAH = {'R Tut': 'kilic', 'L Tut': 'kalkan_yuvarlak'} · YUMUSAK = keskin kenar açısı (derece)"""
import base64, importlib, math, pathlib, random, sys, time
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
K = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(K / 'araclar'))
import beden as BD
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ad = ARG[0]; SEC = set(ARG[1:]); t0 = time.time()
CIK = K / '3d' / 'karakter-yeni'; CIK.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
S = importlib.import_module('karakterler.' + ad); B, ag = S.yap()

def dogrusal(h): return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in BD.rgb(h)]

# ───────── Ağ, malzemeler ─────────
me = bpy.data.meshes.new(ad); me.from_pydata([tuple(p) for p in ag.v], [], [f[0] for f in ag.f]); ob = bpy.data.objects.new(ad, me); sc.collection.objects.link(ob)
if len(me.polygons) != len(ag.f): sys.exit('yuz sayisi tutmuyor')
MALZ = ['mat', 'metal', 'isik']
for m in MALZ:
    x = bpy.data.materials.new(m); x.use_nodes = True; N = x.node_tree; p = next(n for n in N.nodes if n.type == 'BSDF_PRINCIPLED'); c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Renk'; N.links.new(c.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = {'mat': .85, 'metal': .42, 'isik': .4}[m]; p.inputs['Metallic'].default_value = {'mat': 0, 'metal': .7, 'isik': 0}[m]; x.use_backface_culling = True
    if m == 'isik': N.links.new(c.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.5
    me.materials.append(x)
for p, f in zip(me.polygons, ag.f): p.material_index = MALZ.index(f[2]); p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(getattr(S, 'YUMUSAK', 34)))

# ───────── Boya: renk × köşe gölgesi × kenar aydınlığı × aşağıya doğru koyulma ─────────
z = random.Random(7); kom = [[] for _ in me.vertices]
for e in me.edges: a, b = e.vertices; kom[a].append(b); kom[b].append(a)
vn = [Vector(n.vector) for n in me.vertex_normals]; vc = [v.co.copy() for v in me.vertices]
sivri = [BD.sik(sum(vn[i].dot((vc[i] - vc[j]).normalized()) for j in kom[i] if (vc[i] - vc[j]).length > 1e-7) / max(1, len(kom[i])), -.5, .5) for i in range(len(vc))]
yonler = []
while len(yonler) < 40:
    v = Vector((z.uniform(-1, 1), z.uniform(-1, 1), z.uniform(-1, 1)))
    if .1 < v.length < 1: yonler.append(v.normalized())
bvh = None if 'hizli' in SEC else BVHTree.FromPolygons(vc + [Vector(p) for p in ((-2, -2, -.004), (2, -2, -.004), (2, 2, -.004), (-2, 2, -.004))], [f[0] for f in ag.f] + [tuple(range(len(vc), len(vc) + 4))])
renk = me.color_attributes.new('Renk', 'BYTE_COLOR', 'CORNER'); me.color_attributes.active_color = renk; ara = {}; kn = [Vector(n.vector) for n in me.corner_normals]
for p, f in zip(me.polygons, ag.f):
    c = dogrusal(f[1])
    for li in p.loop_indices:
        vi = me.loops[li].vertex_index; n = kn[li]; k = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
        if k not in ara:
            g = 1.0
            if bvh:
                o = vc[vi].lerp(p.center, .10) + n * .0025; say = top = 0
                for y in yonler:
                    d = y.dot(n)
                    if d < 0: y, d = -y, -d
                    top += d; h = bvh.ray_cast(o, y, .22)
                    if h[0] is not None: say += d * (1 - .75 * h[3] / .22)
                g = 1 - say / top
            ara[k] = g
        g = ara[k]; q = (.34 + .66 * g ** 1.1) * (1 + .38 * sivri[vi]) * BD.kar(.80, 1.05, BD.sik(vc[vi].z / .9))
        if f[2] == 'isik': q = 1
        renk.data[li].color = [BD.sik(x * q) for x in c] + [1]

# ───────── İskelet ─────────
arm = bpy.data.armatures.new('Iskelet'); ao = bpy.data.objects.new('Iskelet', arm); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode='EDIT'); KEM = B.kemikler()
for k, (a, b, zz) in KEM.items(): e = arm.edit_bones.new(BD.KEMIK[k]); e.head, e.tail = a, b; e.align_roll(zz)
for k in KEM:
    if k in BD.ANNE: arm.edit_bones[BD.KEMIK[k]].parent = arm.edit_bones[BD.KEMIK[BD.ANNE[k]]]
bpy.ops.object.mode_set(mode='OBJECT'); VG = {k: ob.vertex_groups.new(name=BD.KEMIK[k]) for k in KEM}
for i, w in enumerate(ag.w):
    w = sorted(((v, k) for k, v in w.items() if v > .01), reverse=True)[:4]; t = sum(v for v, _ in w) or 1
    for v, k in w: VG[k].add([i], v / t, 'REPLACE')
ob.parent = ao; ob.modifiers.new('Iskelet', 'ARMATURE').object = ao
ucgen = sum(len(p.vertices) - 2 for p in me.polygons)

# ───────── Dışa aktar ─────────
def aktar(yol):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=str(yol), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_skins=True, export_all_influences=False, export_def_bones=False, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, export_texcoords=False, export_image_format='NONE')
    return yol.stat().st_size // 1024
kb = aktar(CIK / f'{ad}.glb')
if 'siteye' in SEC:
    g = K / 'masa' / 'savas' / f'{ad}.glb'; kb = aktar(g); (g.with_suffix('.js')).write_bytes(b'window.%s_ASKER_GLB="%s";\n' % (ad.upper().encode(), base64.b64encode(g.read_bytes())))

# ───────── Önizleme: ön, 3/4, yan, arka ve oyunun açısı ─────────
if 'poz' in SEC:
    bpy.context.view_layer.update()
    for y, i in (('L', 1), ('R', -1)):
        pb = ao.pose.bones
        for k, a in (('UpperArm', 20), ('Forearm', 4)): q = pb[BD.KEMIK[f'{y} {k}']]; m = q.matrix.copy(); o = m.translation.copy(); q.matrix = Matrix.Translation(o) @ Matrix.Rotation(math.radians(a * i), 4, 'Y') @ Matrix.Translation(-o) @ m; bpy.context.view_layer.update()
        for k, a in (('Finger1', 62), ('Finger11', 78)): q = pb[BD.KEMIK[f'{y} {k}']]; m = q.matrix.copy(); o = m.translation.copy(); f = B.elF.copy(); f.x *= i; q.matrix = Matrix.Translation(o) @ Matrix.Rotation(math.radians(-a * i), 4, f) @ Matrix.Translation(-o) @ m; bpy.context.view_layer.update()
    sl = K / 'masa' / 'savas' / 'silahlar.glb'
    if sl.exists() and getattr(S, 'SILAH', None):
        once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(sl)); yeni = {o.name: o for o in set(bpy.data.objects) - once}
        for kem, si in S.SILAH.items():
            if si not in yeni: continue
            o = yeni[si]; o.parent = None; dz = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))      # glTF ekseni → kemik ekseni
            o.matrix_world = ao.pose.bones[BD.KEMIK[kem]].matrix @ dz; o['kalsin'] = 1
        for o in yeni.values():
            if not o.get('kalsin'): bpy.data.objects.remove(o)
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
w = bpy.data.worlds.new('d'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .32, .38, 1); bg.inputs[1].default_value = .9
for (x, y, zz), guc, r in (((-50, 0, -35), 3.4, (1, .93, .82)), ((60, 0, 140), 1.6, (.7, .8, 1))):
    l = bpy.data.lights.new('g', 'SUN'); l.energy = guc; l.color = r; l.angle = .15; o = bpy.data.objects.new('g', l); o.rotation_euler = [math.radians(a) for a in (abs(x), y, zz)]; sc.collection.objects.link(o)
cam = bpy.data.cameras.new('k'); co = bpy.data.objects.new('k', cam); sc.collection.objects.link(co); sc.camera = co
def cek(dosya, yaw, eg, uz, hedef, en, boy, mm=None):
    a, e = math.radians(yaw), math.radians(eg); h = Vector(hedef); p = h + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 6; co.location = p; co.rotation_euler = (h - p).to_track_quat('-Z', 'Y').to_euler()
    cam.type = 'ORTHO'; cam.ortho_scale = uz; sc.render.resolution_x, sc.render.resolution_y = en, boy; sc.render.filepath = str(CIK / f'.{ad}-{dosya}.png'); bpy.ops.render.render(write_still=True); return CIK / f'.{ad}-{dosya}.png'
def yan_yana(L, cik):
    import numpy as np
    R = []
    for y in L: im = bpy.data.images.load(str(y)); a = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(a); R.append(a.reshape(im.size[1], im.size[0], 4)); bpy.data.images.remove(im); y.unlink()
    a = np.concatenate(R, 1); im = bpy.data.images.new('s', a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); im.filepath_raw = str(cik); im.file_format = 'PNG'; im.save()
boy_ = max(p.z for p in ag.v)
yan_yana([cek(f'{i}', y, e, boy_ * 1.1, (0, 0, boy_ / 2), 460, 900) for i, (y, e) in enumerate(((0, 3), (38, 5), (90, 3), (180, 3)))], CIK / f'{ad}-levha.png')
if 'yuz' in SEC: yan_yana([cek(f'y{i}', y, e, .30, (0, 0, .92), 620, 620) for i, (y, e) in enumerate(((0, 2), (35, 6), (90, 2)))], CIK / f'{ad}-yuz.png')
if 'oyun' in SEC: yan_yana([cek(f'o{i}', y, 49, boy_ * 1.25, (0, 0, boy_ * .47), 520, 620) for i, y in enumerate((-20, 60, 200))], CIK / f'{ad}-oyun.png')
bpy.ops.wm.save_as_mainfile(filepath=str(CIK / f'{ad}.blend'), compress=True)
print('KARAKTER', ad, 'ucgen', ucgen, 'nokta', len(ag.v), 'KB', kb, 'sn', round(time.time() - t0, 1), flush=True)
