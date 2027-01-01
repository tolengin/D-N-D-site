# -*- coding: utf-8 -*-
"""3D savaş alanının yerini siteye hazırlar (R8 2. iş, 4. adım, 2026-12-28): 3d/<yer>/<yer>-blockout.glb ->
  köşeler hafifçe kırılır, doku yerleri (1 birim = 1 doku birimi) yazılır, köşe gölgesi (AO) resme pişirilir.
Çıktı: masa/savas/<yer>.glb + .js (window.<YER>_YER_GLB) ve 3d/savas-doku/<yer>-golge.png. Ardından: python araclar/savas_doku.py
Çalıştırma: blender --background --factory-startup -t 3 --python araclar/yer_isle_blender.py -- zindan      (sonuna "hizli": gölge 8 örnekle, denerken; siteye konacak hâli hızlı OLMADAN işlenir)"""
import base64, math, pathlib, sys
import bpy, bmesh
K = pathlib.Path(__file__).resolve().parent.parent
yer = (sys.argv[sys.argv.index('--') + 1:] or ['zindan'])[0]
S = K / 'masa' / 'savas'; (S / 'doku').mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(K / '3d' / yer / f'{yer}-blockout.glb'))
sc = bpy.context.scene; BITKI = K / '3d' / yer / f'{yer}-bitki.glb'; L = [o for o in sc.objects if o.type == 'MESH']; KIR = .035
# Kenarı kırılmayanlar: yere serilenler, ince parçalılar, evler (köşesini ahşap örter), doğal biçimler
DUZ = ('Zemin', 'Mesale', 'Zincir', 'Ficilar', 'Sandiklar', 'Havuz') + (() if yer == 'zindan' else ('Ev_', 'Cati', 'Fici', 'Sandik', 'Cuval', 'Tezgah', 'Yuk', 'Odun', 'Moloz', 'Camur', 'Kaya', 'Agac', 'Yaprak', 'Cali', 'Kenar', 'Dere', 'Ot', 'Yol', 'Dokulen', 'Dikit', 'Yarik', 'Yatak', 'Giris', 'Ates', 'Uzak'))
for o in L:
    if o.data.users > 1: o.data = o.data.copy()
    me = o.data; duz = o.name.startswith(DUZ)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    ahsap = [m and m.name.startswith('ZB_Ahsap') for m in me.materials]
    if not duz:                                  # keskin köşeler ışığı yakalasın
        e = [x for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > math.radians(50) and x.calc_length() > KIR * 4 and not any(ahsap[f.material_index] for f in x.link_faces)]      # ahşabın pahı taslakta
        bmesh.ops.bevel(bm, geom=e, offset=KIR, offset_type='OFFSET', segments=1, profile=.5, affect='EDGES', clamp_overlap=True)
    uv = bm.loops.layers.uv.new('Doku'); hazir = bm.loops.layers.uv[0]; M = o.matrix_world; R = M.to_3x3()
    for f in bm.faces:                           # en çok baktığı eksene göre düz yansıtma, dünya ölçüsünde
        if any(l[hazir].uv.length > 0 for l in f.loops):      # ahşabın damarı taslakta verildi: olduğu gibi kalır
            for l in f.loops: l[uv].uv = l[hazir].uv
            continue
        n = R @ f.normal; a = [abs(c) for c in n]; i = a.index(max(a))
        for l in f.loops:
            p = M @ l.vert.co
            l[uv].uv = (p.x, p.y) if i == 2 else (p.y, p.z) if i == 0 else (p.x, p.z)
    bm.to_mesh(me); bm.free()
    while len(me.uv_layers) > 1: me.uv_layers.remove(next(u for u in me.uv_layers if u.name != 'Doku'))
    me.uv_layers.new(name='Golge'); me.uv_layers.active = me.uv_layers['Golge']; o.select_set(True)
UZAK = [o for o in L if o.name.startswith('Uzak')]; L = [o for o in L if o not in UZAK]      # çevredeki zemin: köşe gölgesi pişmez, yeri resimde boşa gitmesin
for o in UZAK: o.data.uv_layers.remove(o.data.uv_layers['Golge']); o.select_set(False)
if yer != 'zindan':                              # aynı yana bakan parçalar birleşir: çizim sayısı üçte bire iner. Meşale ve yaprak ayrı kalır (sitede ayrı davranırlar)
    G = {}
    for o in L: a = o.name.split('_')[0]; G.setdefault(o.name if a in ('Mesale', 'Yaprak') else ('Cati' if a == 'Cati' else 'Sabit', o.get('yon', '')), []).append(o)
    L = []
    for g, l in G.items():
        yon = l[0].get('yon', ''); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]
        if not isinstance(g, str): bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); l[0].name = '_'.join(x for x in (g[0], yon.replace(' ', '_')) if x)
        for k in list(l[0].keys()):
            if k not in ('yon', 'dis', 'altigen', 'k'): del l[0][k]
        L.append(l[0])
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]
bpy.context.view_layer.objects.active = L[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
im = bpy.data.images.new('golge', 2048, 2048); im.colorspace_settings.name = 'Non-Color'
for m in {m for o in L for m in o.data.materials if m}:
    m.use_nodes = True; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8 if 'hizli' in sys.argv else 32; sc.render.bake.margin = 6
w = bpy.data.worlds.new('d'); sc.world = w; w.light_settings.distance = 2.2
# Hepsi tek kopyada birleşip pişer: nesne nesne pişirmek dakikalar sürüyordu
bpy.ops.object.duplicate(); bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
bpy.ops.object.join(); bir = bpy.context.object; var = set(bpy.data.objects)
if BITKI.exists(): bpy.ops.import_scene.gltf(filepath=str(BITKI)); bpy.ops.object.select_all(action='DESELECT'); bir.select_set(True); bpy.context.view_layer.objects.active = bir      # bitkiler zemine gölge verir, kendileri pişmez
for o in L: o.hide_render = True
bpy.ops.object.bake(type='AO')
for o in set(bpy.data.objects) - var: bpy.data.objects.remove(o)
bpy.data.objects.remove(bir)
for o in L: o.hide_render = False
for m in {m for o in L for m in o.data.materials if m}: m.node_tree.nodes.remove(m.node_tree.nodes.active)
im.filepath_raw = str(K / '3d' / 'savas-doku' / f'{yer}-golge.png'); im.file_format = 'PNG'; im.save()
for o in L: o.data.uv_layers.active = o.data.uv_layers['Doku']; o.data.uv_layers['Doku'].active_render = True
g = S / f'{yer}.glb'
bpy.ops.export_scene.gltf(filepath=str(g), export_format='GLB', export_yup=True, export_extras=True, export_normals=False, export_animations=False, export_image_format='NONE')
if BITKI.exists(): sys.path.insert(0, str(K / 'araclar')); import bitki_parca; bitki_parca.glb_kat(g, BITKI)
(S / f'{yer}.js').write_bytes(b'window.%s_YER_GLB="%s";\n' % (yer.upper().encode(), base64.b64encode(g.read_bytes())))
print('YER', yer, 'nesne', len(L), 'ucgen', sum(len(p.vertices) - 2 for o in L for p in o.data.polygons), 'KB', g.stat().st_size // 1024)
