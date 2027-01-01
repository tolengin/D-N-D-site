# -*- coding: utf-8 -*-
"""Savaş yerinde duvar, çatı ve ağaç askerleri ne kadar gizliyor? (2027-01-01) Dört sabit kamera açısında her açık altıgene ışın atılır.
Alçalma ve çatının kalkması sitedeki gibidir (savas/sahne.js duvarlar). "gizli": askerin gövdesi (0,9) ve başı (1,5) birlikte görünmüyor.
Çalıştırma: python araclar/agir.py blender araclar/gizli_olc_blender.py -- sokak zindan      (ölçer, hiçbir dosya yazmaz)"""
import bpy, json, math, pathlib, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
K = pathlib.Path(__file__).resolve().parent.parent
YN = {'kuzey': (0, -1), 'guney': (0, 1), 'bati': (-1, 0), 'dogu': (1, 0)}; EG = 0.8
for yer in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.open_mainfile(filepath=str(K / '3d' / yer / f'{yer}-blockout.blend')); y = json.loads((K / '3d' / yer / f'{yer}.json').read_text(encoding='utf-8'))
    kapali = set(y['duvarlar']) | {e['id'] for e in y['esyalar'] if e['gecilmez']}; acik = [(1.5 * (q + r / 2), 1.5 * math.sqrt(3) / 2 * r, i) for i in y['zemin'] if i not in kapali for q, r in [map(int, i.split(','))]]
    L = [o for k in ('Duvarlar', 'Esyalar', 'Bitkiler') if k in bpy.data.collections for o in bpy.data.collections[k].objects if o.type == 'MESH']
    for haller, ek in (('sitedeki hali', ''), ('catisiz', 'Cati'), ('yapraksiz', 'Yaprak')):
        if ek and not any(o.name.startswith(ek) for o in L): continue
        yaz = []
        for n in (-3, -1, 1, 3):
            a = n * math.pi / 4; x, z = math.sin(a), math.cos(a); v, f = [], []
            for o in L:
                yon = str(o.get('yon', '')).split(); yakin = any(t in YN and YN[t][0] * x + YN[t][1] * z > 0.3 for t in yon)
                if (ek and o.name.startswith(ek)) or o.name.startswith('Kemer_') or (yakin and (o.name.startswith('Cati') or o.get('uzak'))): continue
                s = 0.62 if 'ic' in yon else 0.23 if yakin else 1; b = len(v); M = o.matrix_world
                for q in o.data.vertices: p = M @ q.co; v.append((p.x, p.y, p.z * s))
                f += [[b + i for i in p.vertices] for p in o.data.polygons]
            T = BVHTree.FromPolygons(v, f); d = Vector((x * math.cos(EG), -z * math.cos(EG), math.sin(EG))); g = lambda X, Z, h: T.ray_cast(Vector((X, -Z, h)), d)[0] is None
            s = [(i, g(X, Z, 0.9), g(X, Z, 1.5)) for X, Z, i in acik]; yaz.append(('%d/%d' % (sum(not (b or c) for _, b, c in s), sum(b != c for _, b, c in s)), [i for i, b, c in s if not (b or c)]))
        print('GIZLI %s (%s): dort acida gizli/yarim %s · acik altigen %d' % (yer, haller, '  '.join(a for a, _ in yaz), len(acik)))
        if not ek: print('   her zaman gizli:', sorted(set.intersection(*(set(b) for _, b in yaz))) or 'yok')
