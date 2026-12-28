# -*- coding: utf-8 -*-
"""3D savaş alanının dokuları (R8 2. iş, 4. adım, 2026-12-28). Kaynak: Poly Haven (CC0). Ham JPG'ler 3d/savas-doku/ham/ içinde durur
(yoksa kendisi indirir; GitHub'a gitmez). Çıktı: masa/savas/doku/<ad>-renk|nor|puruz.webp ve bilgisayardan açılınca okunan
eşi masa/savas/doku.js (window.SAVAS_DOKU = { ad: veri }). Renkler kısılıp ortalaması eşitlenir: asıl rengi sahne.js (GORUNUM) verir.
Çalıştırma: python araclar/savas_doku.py      (yer gölgeleri <yer>-golge.webp yer_isle_blender.py'nin PNG'sinden burada küçülür)"""
import base64, io, json, pathlib, urllib.request
import numpy as np
from PIL import Image
K = pathlib.Path(__file__).resolve().parent.parent
HAM, CIK = K / '3d' / 'savas-doku' / 'ham', K / 'masa' / 'savas' / 'doku'
HAM.mkdir(parents=True, exist_ok=True); CIK.mkdir(parents=True, exist_ok=True)
# ad: (Poly Haven adı, boy, renginin ne kadarı kalsın)
DOKU = {
    'zemin': ('monastery_stone_floor', 1024, .45), 'duvar': ('stone_brick_wall_001', 1024, .45), 'ust': ('stone_tiles_02', 512, .4),
    'tas': ('worn_rock_natural_01', 512, .35), 'ahsap': ('weathered_planks', 512, .7), 'moloz': ('rubble', 512, .5),
}
ORT = .30                                    # dokunun ortalama parlaklığı (doğrusal); sahne.js bunun tersiyle çarpar
def al(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
def ham(ph, tur, kisa):
    y = HAM / f'{ph}_{kisa}.jpg'
    if not y.exists(): y.write_bytes(al(json.loads(al('https://api.polyhaven.com/files/' + ph))[tur]['1k']['jpg']['url']))
    return Image.open(y).convert('RGB')
def webp(im, ad, q): im.save(CIK / f'{ad}.webp', 'WEBP', quality=q, method=6)
for ad, (ph, b, renk) in DOKU.items():
    r = (np.asarray(ham(ph, 'Diffuse', 'renk').resize((b, b), Image.LANCZOS), 'f') / 255) ** 2.2
    g = r @ np.array([.3, .59, .11], 'f'); r = g[..., None] + (r - g[..., None]) * renk
    r = np.clip(r * ORT / g.mean(), 0, 1) ** (1 / 2.2)
    webp(Image.fromarray((r * 255 + .5).astype('uint8')), ad + '-renk', 80)
    webp(ham(ph, 'nor_gl', 'nor').resize((b, b), Image.LANCZOS), ad + '-nor', 82)
    webp(ham(ph, 'Rough', 'puruz').resize((b // 2, b // 2), Image.LANCZOS), ad + '-puruz', 70)
for y in (K / '3d' / 'savas-doku').glob('*-golge.png'): webp(Image.open(y).convert('L'), y.stem, 78)
v = {y.stem: 'data:image/webp;base64,' + base64.b64encode(y.read_bytes()).decode() for y in sorted(CIK.glob('*.webp'))}
(CIK.parent / 'doku.js').write_bytes(('window.SAVAS_DOKU=%s;\n' % json.dumps(v)).encode())
for y in sorted(CIK.glob('*.webp')): print(y.name, y.stat().st_size // 1024, 'KB')
print('toplam', sum(y.stat().st_size for y in CIK.glob('*.webp')) // 1024, 'KB')
