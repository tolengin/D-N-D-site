# -*- coding: utf-8 -*-
"""3D savaş alanının yerlerini siteye yazar: 3d/<yer>/<yer>.json  ->  savas/yerler.js (window.YERLER),
yerin 3D'si buradan değil araclar/yer_isle_blender.py'den gelir. Hazır düşman resimleri de masa/savas/piyon.js'e
(window.PIYON_RESIM): site bilgisayardan açılınca tarayıcı resim dosyasını 3D'ye koymaz, veri olarak okunur.
Yer değişince (ör. zindan_blockout_blender.py'den sonra) çalıştırılır: python araclar/yerler_yaz.py"""
import base64, json, pathlib
K = pathlib.Path(__file__).resolve().parent.parent
YERLER = ['zindan', 'sokak', 'magara', 'orman']
KARANLIK = {'zindan', 'magara'}                  # hep karanlık: ışığın ve karanlık görüşün dışındaki düşman tanınmaz (hakem.js taninir)
GECE = {'orman'}                                 # yalnızca gece karanlık (oyunun saati)
# Yanan ışıklar: modeldeki meşalenin adı ya da 'ates' -> ışığın çıktığı altıgen (meşalenin önündeki yer). Listede olmayan meşale sönüktür: ışığı düşmanlar yakar.
ISIK = {'zindan': {'Mesale_3': '7,-4', 'Mesale_5': '3,-1', 'Mesale_9': '3,6'}, 'magara': {'Mesale_4': '5,-1', 'Mesale_6': '8,2', 'ates': '7,1'}, 'orman': {'ates': '7,0'}}
EK = {'orman': [{'k': 'ates', 'id': '7,0', 'siper': 0, 'gecilmez': True, 'zor': False}]}   # modelde olmayan, kodla çizilen eşya (sahne.js atesKur)
KOVUK = {'orman': '6,-5'}                         # ulu çınarın kovuğu: içine girilir, girenin görülmesi zordur (saklanma)
YUK = json.loads((K / '3d' / 'yukseklik.json').read_text(encoding='utf-8'))   # çıkılabilen yerler: node araclar/yer_yukseklik.mjs
v = {k: json.loads((K / '3d' / k / f'{k}.json').read_text(encoding='utf-8')) for k in YERLER}
for k, y in v.items():
    if k in KARANLIK: y['karanlik'] = True
    if k in GECE: y['gece'] = True
    if k in ISIK: y['isik'] = ISIK[k]
    for e in EK.get(k, []): assert e['id'] in y['zemin'] and all(e['id'] != o['id'] for o in y['esyalar']) and not any(e['id'] in u for u in y['baslangic'].values()), e; y['esyalar'].append(e)
    for e in y['esyalar']:
        if e['id'] == KOVUK.get(k): e.update(k='kovuk', gecilmez=False)
    y['kat'] = YUK[k]
    z = set(y['zemin'])
    assert set(y['kat']) <= z and not any(i in y['kat'] for u in y['baslangic'].values() for i in u), k
    assert all(i in z and i not in y['duvarlar'] for i in y.get('isik', {}).values()), k
    assert y['k'] == k and set(y['duvarlar']) <= z and all(e['id'] in z for e in y['esyalar']) and all(i in z for u in y['baslangic'].values() for i in u), k
s = '/* Üretilen dosya: araclar/yerler_yaz.py. Elle değiştirilmez. 3D savaş alanının yerleri (biçimi: savas/hakem.js). */\n'
s += "(typeof window !== 'undefined' ? window : globalThis).YERLER = {\n" + ',\n'.join('  %s: %s' % (k, json.dumps(y, ensure_ascii=False, separators=(',', ':'))) for k, y in v.items()) + '\n};\n'
(K / 'savas' / 'yerler.js').write_bytes(s.encode('utf-8'))
print('savas/yerler.js', len(s), 'harf')
b64 = lambda y: base64.b64encode(y.read_bytes()).decode('ascii')
S = K / 'masa' / 'savas'; S.mkdir(parents=True, exist_ok=True)
(S / 'piyon.js').write_bytes(('window.PIYON_RESIM=%s;\n' % json.dumps({y.stem: 'data:image/webp;base64,' + b64(y) for y in sorted((K / 'masa' / 'npc').glob('*.webp'))})).encode())
