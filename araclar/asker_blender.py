# -*- coding: utf-8 -*-
"""3D savaş alanının askerleri (R8 2. iş, 3. adım, 2026-12-28): ham modeli hareketsiz, hafif heykelciğe çevirir.
Tek parça, en çok 14 bin üçgen, boyu 1, ayakları y = 0'da, dokusu en çok 512 piksel; yalnızca renk dokusu kalır.
Çıktı: masa/savas/<ad>.glb ve bilgisayardan açılınca okunan eşi masa/savas/<ad>.js (window.<AD>_ASKER_GLB).

Çalıştırma (proje klasöründen; adlar yazılmazsa hepsi):
  & "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Blender\\blender.exe" --background --factory-startup --python araclar\\asker_blender.py -- fighter ork
Ham modeller: "3D karakter referans modelleri/" (GitHub'a gitmez). Atıfları masa/LISANS.txt'te; yeni asker eklenince oraya ve siteye yazılır."""
import base64, math, pathlib, sys, time, traceback
import bpy, bmesh, numpy as np
from mathutils import Matrix

K = pathlib.Path(__file__).resolve().parent.parent
HAM, CIK, EN_COK, DOKU = K / '3D karakter referans modelleri', K / 'masa' / 'savas', 14000, 512
# ad: (ham dosya, atılacak parçaların adı (başı))
ASKER = {
    'fighter': ('fighter-v2.glb', ()),
    'wizard':  ('wizard-v2.glb', ()),
    'rogue':   ('rogue-v2.glb', ()),
    'monk':    ('monk.glb', ()),
    'ork':     ('barbarian kırmızı ork.glb', ()),
    # yere saplı oklar ve zemin parçası askerin ölçüsünü bozuyordu
    'haydut':  ('archer-v3.glb', ('pPlane1', 'CF_Q_Arrows1_', 'CF_Q_Arrows2_', 'CF_Q_Arrows3_', 'CF_Q_Arrows4_', 'CF_Q_Arrows5_')),
}
# Dokusu yeniden pişenler (2026-12-28): ad: (ham dosya, atılacak parçalar, ek). Milyonlarca üçgenli ya da çok parçalı modeller küçülünce
# dikişlerinden parçalanıyordu: noktalar dikilir, küçülür, renk büyük modelden tek dokuya pişer. ek: don = kendi çevresinde dönme (derece) · golge = köşe gölgesinin renge işlenme gücü (düz renkli modeller hacimli görünsün)
DUSMAN = K / '3d' / 'savas-doku' / 'dusman'          # CC0 düşman modelleri (kaynakları masa/LISANS.txt'te)
PISEN = {
    'barbarian': ('barbarian-erkek.glb', (), {'don': -90}),
    'paladin':   ('paladin-v2.glb', (), {'don': -90}),
    'cleric':    ('cleric-v1.glb', (), {'kes': .05}),
    'druid':     ('druid-v1.glb', (), {}),
    'ranger':    ('archer-v2.glb', (), {}),
    'sorcerer':  ('sorcerer-v3.glb', (), {'ort': (.30, .56, .19, (.012, .010, .022))}),   # bacaktaki açıklık kıyafet rengine boyanır
    'warlock':   ('warlock-v2.glb', (), {'don': -90}),
    'bard':      ('archer-v1.glb', (), {'lavta': True}),
    'iskelet':   (DUSMAN / 'iskelet.glb', (), {'golge': .75}),
    'kurt':      (DUSMAN / 'kurt.glb', (), {'golge': .7}),
    # dokusu dosyada yok: parçaların adına göre boyanır
    'goblin':    (DUSMAN / 'goblin.blend', ('Plane', 'Ear', 'Belt', 'Neck'), {'golge': .85, 'boya': {'Body': (.105, .15, .05), 'Cloth': (.13, .07, .035), 'Eyes': (.8, .55, .08), 'Tooth': (.6, .55, .4)}}),
}

def ucgen(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)

def lavta(boy):
    """Ozanın sırtındaki lavta: armut gövde, sap, burgu. Ölçüler askerin boyuna göre"""
    L = []
    def ekle(renk, f, yer, olcek):
        f(); o = bpy.context.object; o.scale = [v * boy for v in olcek]; o.location = [v * boy for v in yer]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        m = bpy.data.materials.new('lavta'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*renk, 1); o.data.materials.append(m); L.append(o)
    kure = lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1); silindir = lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1, depth=2); kutu = lambda: bpy.ops.mesh.primitive_cube_add(size=2)
    ekle((.30, .13, .04), kure, (0, 0, 0), (.088, .045, .115)); ekle((.62, .40, .17), silindir, (0, .012, 0), (.001, .001, .001))
    ekle((.62, .40, .17), kure, (0, .012, 0), (.084, .037, .110)); ekle((.04, .02, .01), kure, (0, .046, .02), (.022, .006, .022))
    ekle((.10, .05, .025), kutu, (0, .022, .19), (.014, .010, .10)); ekle((.10, .05, .025), kutu, (0, .008, .305), (.024, .012, .032)); ekle((.10, .05, .025), kutu, (0, .046, -.06), (.03, .005, .006))
    for i in range(4): ekle((.75, .68, .5), kutu, ((i - 1.5) * .006, .052, .11), (.0011, .0011, .17))
    from mathutils import Euler
    for o in L: o.data.transform(Matrix.Translation((0, .125 * boy, .66 * boy)) @ Euler((math.radians(-6), math.radians(32), 0)).to_matrix().to_4x4())
    return L

def pisir(ad):
    """Büyük modelin rengi küçük modelin tek dokusuna. Tek çizim, tek malzeme."""
    t, (kay, at, ek) = time.time(), PISEN[ad]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    y = pathlib.Path(kay) if isinstance(kay, pathlib.Path) else HAM / kay
    if y.suffix == '.blend':
        with bpy.data.libraries.load(str(y)) as (a, b): b.objects = a.objects
        for o in b.objects:
            if o and o.type in ('MESH', 'ARMATURE'): sc.collection.objects.link(o)
    else: bpy.ops.import_scene.gltf(filepath=str(y))
    bpy.context.view_layer.update(); dg, yeni = bpy.context.evaluated_depsgraph_get(), []
    for o in [o for o in sc.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith(('Icosphere',) + at)]:
        m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m.transform(o.matrix_world)
        for r in [c for k, c in ek.get('boya', {}).items() if o.name.startswith(k)]:
            q = bpy.data.materials.new(o.name); q.use_nodes = True; next(n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*r, 1); m.materials.clear(); m.materials.append(q)
        yeni.append(bpy.data.objects.new('buyuk', m))
    for o in list(sc.objects): bpy.data.objects.remove(o)
    for o in yeni: sc.collection.objects.link(o); o.select_set(True)
    bpy.context.view_layer.objects.active = yeni[0]
    if ek.get('lavta'):
        z = [v.co.z for o in yeni for v in o.data.vertices]; b = max(z) - min(z); l = lavta(b)
        for o in l: o.data.transform(Matrix.Translation((0, 0, min(z))))
        for o in yeni + l: o.select_set(True)
        yeni += l; bpy.context.view_layer.objects.active = yeni[0]
    if len(yeni) > 1: bpy.ops.object.join()
    B = bpy.context.object; n = ucgen(B.data)
    if ek.get('don'): B.data.transform(Matrix.Rotation(math.radians(ek['don']), 4, 'Z'))
    c = np.empty(len(B.data.vertices) * 3); B.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); lo, hi = c.min(0), c.max(0); boy = hi[2] - lo[2]
    ayak = c[c[:, 2] < lo[2] + boy * .1]; orta = (ayak.min(0) + ayak.max(0)) / 2
    B.data.transform(Matrix.Scale(1 / boy, 4) @ Matrix.Translation((-orta[0], -orta[1], -lo[2])))
    if ek.get('kes'):                                                  # yanda, havada duran asa ve kitap atılır
        bm = bmesh.new(); bm.from_mesh(B.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > ek['kes']], context='VERTS')
        z = [v.co for v in bm.verts if v.co.z < .1]; bmesh.ops.translate(bm, vec=[-(min(c[i] for c in z) + max(c[i] for c in z)) / 2 for i in (0, 1)] + [0], verts=bm.verts); bm.to_mesh(B.data); bm.free()
    for m in B.data.materials:                                         # ışık hesabı yok: yalnızca rengi yayan malzeme
        if not m: continue
        N = m.node_tree; p = next((x for x in N.nodes if x.type == 'BSDF_PRINCIPLED'), None); c = N.nodes.new('ShaderNodeOutputMaterial'); e = N.nodes.new('ShaderNodeEmission'); c.is_active_output = True
        if p and p.inputs['Base Color'].is_linked: N.links.new(p.inputs['Base Color'].links[0].from_socket, e.inputs[0])
        elif p: e.inputs[0].default_value = p.inputs['Base Color'].default_value
        N.links.new(e.outputs[0], c.inputs[0])
        if ek.get('ort') and e.inputs[0].is_linked:                    # verilen yükseklikteki açık renk (ten) kıyafet rengine döner
            a, u, g, r = ek['ort']; ren = e.inputs[0].links[0].from_socket; yer = N.nodes.new('ShaderNodeSeparateXYZ'); N.links.new(N.nodes.new('ShaderNodeNewGeometry').outputs['Position'], yer.inputs[0]); bw = N.nodes.new('ShaderNodeRGBToBW'); N.links.new(ren, bw.inputs[0])
            def he(op, x, y):
                q = N.nodes.new('ShaderNodeMath'); q.operation = op
                for i, v in enumerate((x, y)):
                    if isinstance(v, (int, float)): q.inputs[i].default_value = v
                    else: N.links.new(v, q.inputs[i])
                return q.outputs[0]
            k = he('MULTIPLY', he('MULTIPLY', he('GREATER_THAN', yer.outputs[2], a), he('LESS_THAN', yer.outputs[2], u)), he('MULTIPLY', he('LESS_THAN', he('ABSOLUTE', yer.outputs[0], 0), g), he('GREATER_THAN', bw.outputs[0], .07)))
            mx = N.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; N.links.new(k, mx.inputs[0]); N.links.new(ren, mx.inputs[6]); mx.inputs[7].default_value = (*r, 1); N.links.new(mx.outputs[2], e.inputs[0])
    A = B.copy(); A.data = B.data.copy(); A.name = 'asker'; sc.collection.objects.link(A); me = A.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    bpy.ops.object.select_all(action='DESELECT'); A.select_set(True); bpy.context.view_layer.objects.active = A
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bm.to_mesh(me); bm.free()
    if ucgen(me) > EN_COK:
        d = A.modifiers.new('d', 'DECIMATE'); d.ratio = EN_COK / ucgen(me); bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
    im = bpy.data.images.new(ad, 1024, 1024); mz = bpy.data.materials.new(ad); mz.use_nodes = True; N = mz.node_tree; x = N.nodes.new('ShaderNodeTexImage'); x.image = im; N.nodes.active = x
    N.links.new(x.outputs[0], next(q for q in N.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
    me.materials.clear(); me.materials.append(mz)
    for p in me.polygons: p.material_index = 0
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
    B.select_set(True); bpy.ops.object.bake(type='EMIT', use_selected_to_active=True, cage_extrusion=.03, max_ray_distance=.08, margin=6)
    bpy.data.objects.remove(B)
    if ek.get('golge'):
        r = np.empty(1024 * 1024 * 4, 'f'); im.pixels.foreach_get(r); a = np.empty_like(r); sc.cycles.samples = 48; w = bpy.data.worlds.new('d'); sc.world = w; w.light_settings.distance = .35
        bpy.ops.object.bake(type='AO', margin=6); im.pixels.foreach_get(a); r = r.reshape(-1, 4); r[:, :3] *= 1 - ek['golge'] * (1 - a.reshape(-1, 4)[:, :3]); im.pixels.foreach_set(r.ravel()); im.update()
    bpy.ops.object.shade_smooth(); im.scale(768, 768)
    CIK.mkdir(parents=True, exist_ok=True); g = CIK / f'{ad}.glb'
    bpy.ops.export_scene.gltf(filepath=str(g), export_format='GLB', export_animations=False, export_skins=False, export_image_format='JPEG', export_image_quality=84, export_yup=True)
    v = g.read_bytes(); (CIK / f'{ad}.js').write_bytes(b'window.%s_ASKER_GLB="%s";\n' % (ad.upper().encode(), base64.b64encode(v)))
    print('TAMAM', ad, 'ucgen', n, '->', ucgen(me), 'KB', len(v) // 1024, 'sn', round(time.time() - t, 1), flush=True)
    assert len(v) <= 1024 * 1024, ad + ' 1 MB sinirini asti'

def yap(ad):
    if ad in PISEN: return pisir(ad)
    t, (kay, at) = time.time(), ASKER[ad]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(HAM / kay))
    dg, yeni = bpy.context.evaluated_depsgraph_get(), []
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith(at or ('\0',))]:
        m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m.transform(o.matrix_world); yeni.append(bpy.data.objects.new('asker', m))
    for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
    for o in yeni: bpy.context.collection.objects.link(o); o.select_set(True)
    bpy.context.view_layer.objects.active = yeni[0]
    if len(yeni) > 1: bpy.ops.object.join()
    ob = bpy.context.object; me = ob.data; n = ucgen(me)
    if n > EN_COK:
        d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = EN_COK / n; bpy.ops.object.modifier_apply(modifier='d')
    c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
    lo, hi = c.min(0), c.max(0); boy = hi[2] - lo[2]
    orta = (lo + hi) / 2
    if at:                                                             # elindeki yay öne uzuyor: ayakların ortası taban ortasına gelsin
        ayak = c[c[:, 2] < lo[2] + boy * .1]; orta = (ayak.min(0) + ayak.max(0)) / 2
    me.transform(Matrix.Scale(1 / boy, 4) @ Matrix.Translation((-orta[0], -orta[1], -lo[2])))
    for m in me.materials:
        if not m or not m.node_tree: continue
        for l in list(m.node_tree.links):
            if l.to_node.type == 'BSDF_PRINCIPLED' and l.to_socket.name != 'Base Color': m.node_tree.links.remove(l)
    for i in bpy.data.images:
        if i.size[0] > DOKU: i.scale(DOKU, max(1, int(DOKU * i.size[1] / i.size[0])))
    bpy.ops.object.shade_smooth()
    CIK.mkdir(parents=True, exist_ok=True); y = CIK / f'{ad}.glb'
    bpy.ops.export_scene.gltf(filepath=str(y), export_format='GLB', export_animations=False, export_skins=False, export_image_format='JPEG', export_yup=True)
    v = y.read_bytes()
    (CIK / f'{ad}.js').write_bytes(b'window.%s_ASKER_GLB="%s";\n' % (ad.upper().encode(), base64.b64encode(v)))
    print('TAMAM', ad, 'ucgen', n, '->', ucgen(me), 'KB', len(v) // 1024, 'sn', round(time.time() - t, 1))
    assert len(v) <= 1024 * 1024, ad + ' 1 MB sinirini asti'

if __name__ == '__main__':
    for ad in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) or [*ASKER, *PISEN]:
        try: yap(ad)
        except Exception: print('HATA', ad); traceback.print_exc()
