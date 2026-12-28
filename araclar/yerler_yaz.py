# -*- coding: utf-8 -*-
"""3D savaş alanının yerlerini siteye yazar: 3d/<yer>/<yer>.json  ->  savas/yerler.js (window.YERLER).
Yer değişince (ör. zindan_blockout_blender.py'den sonra) çalıştırılır: python araclar/yerler_yaz.py"""
import json, pathlib
K = pathlib.Path(__file__).resolve().parent.parent
YERLER = ['zindan']                       # sokak, mağara ve orman hazır olunca buraya eklenir
v = {k: json.loads((K / '3d' / k / f'{k}.json').read_text(encoding='utf-8')) for k in YERLER}
for k, y in v.items():
    z = set(y['zemin'])
    assert y['k'] == k and set(y['duvarlar']) <= z and all(e['id'] in z for e in y['esyalar']) and all(i in z for u in y['baslangic'].values() for i in u), k
s = '/* Üretilen dosya: araclar/yerler_yaz.py. Elle değiştirilmez. 3D savaş alanının yerleri (biçimi: savas/hakem.js). */\n'
s += "(typeof window !== 'undefined' ? window : globalThis).YERLER = {\n" + ',\n'.join('  %s: %s' % (k, json.dumps(y, ensure_ascii=False, separators=(',', ':'))) for k, y in v.items()) + '\n};\n'
(K / 'savas' / 'yerler.js').write_bytes(s.encode('utf-8'))
print('savas/yerler.js', len(s), 'harf')
