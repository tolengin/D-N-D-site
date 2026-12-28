# -*- coding: utf-8 -*-
"""3D savaş alanının askerleri (R8 2. iş, 3. adım, 2026-12-28): ham modeli hareketsiz, hafif heykelciğe çevirir.
Tek parça, en çok 14 bin üçgen, boyu 1, ayakları y = 0'da, dokusu en çok 512 piksel; yalnızca renk dokusu kalır.
Çıktı: masa/savas/<ad>.glb ve bilgisayardan açılınca okunan eşi masa/savas/<ad>.js (window.<AD>_ASKER_GLB).

Çalıştırma (proje klasöründen; adlar yazılmazsa hepsi):
  & "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Blender\\blender.exe" --background --factory-startup --python araclar\\asker_blender.py -- fighter ork
Ham modeller: "3D karakter referans modelleri/" (GitHub'a gitmez). Atıfları masa/LISANS.txt'te; yeni asker eklenince oraya ve siteye yazılır."""
import base64, pathlib, sys, time
import bpy, numpy as np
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

def ucgen(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)

def yap(ad):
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
    for ad in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) or ASKER: yap(ad)
