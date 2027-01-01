# -*- coding: utf-8 -*-
"""3D savaş alanının dokuları (R8 2. iş, 4. adım, 2026-12-28). Kaynak: Poly Haven (CC0). Ham JPG'ler 3d/savas-doku/ham/ içinde durur
(yoksa kendisi indirir; GitHub'a gitmez). Çıktı: masa/savas/doku/<ad>-renk|nor|puruz.webp ve bilgisayardan açılınca okunan
eşi masa/savas/doku.js (window.SAVAS_DOKU = { ad: veri }). Renkler kısılıp ortalaması eşitlenir: asıl rengi sahne.js (GORUNUM) verir.
Çalıştırma: python araclar/savas_doku.py      (yer gölgeleri <yer>-golge.webp yer_isle_blender.py'nin PNG'sinden burada küçülür)"""
import base64, io, json, pathlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
K = pathlib.Path(__file__).resolve().parent.parent
HAM, CIK = K / '3d' / 'savas-doku' / 'ham', K / 'masa' / 'savas' / 'doku'
HAM.mkdir(parents=True, exist_ok=True); CIK.mkdir(parents=True, exist_ok=True)
# ad: (Poly Haven adı, boy, renginin ne kadarı kalsın)
DOKU = {
    'zemin': ('monastery_stone_floor', 1024, .45), 'duvar': ('stone_brick_wall_001', 1024, .45), 'ust': ('stone_tiles_02', 512, .4),
    # Sokak, orman, mağara (2027-01-01). Dördüncü sayı: desenin ne kadarı kalsın (gürültülü doku karakteri boğar)
    'siva': ('white_plaster_rough_01', 512, .12, .8), 'kiremit': ('roof_09', 512, .3, .7), 'saz': ('thatch_roof_angled', 512, .3, .8),
    'toprak': ('dirt_floor', 512, .35), 'doseme': ('cobblestone_05', 1024, .35, .85),
    'cimen': ('forrest_ground_01', 512, .5, .7), 'yosun': ('mossy_rock', 512, .55, .65),
    'magara': ('ground_grey', 512, .3), 'kaya': ('rock_face_03', 1024, .3, .8),
    'tas': ('worn_rock_natural_01', 512, .35), 'ahsap': ('weathered_planks', 512, .6), 'moloz': ('rubble', 512, .5),
}
KAL = {'renk': 64, 'nor': 57, 'puruz': 60, 'golge': 66}      # sıkıştırma kalitesi: dört yerin dokuları 3 MB'ı aşmasın; site yalnızca açılan yerinkini indirir
ORT = .30                                    # dokunun ortalama parlaklığı (doğrusal); sahne.js bunun tersiyle çarpar
def al(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
def ham(ph, tur, kisa):
    y = HAM / f'{ph}_{kisa}.jpg'
    if not y.exists(): y.write_bytes(al(json.loads(al('https://api.polyhaven.com/files/' + ph))[tur]['1k']['jpg']['url']))
    return Image.open(y).convert('RGB')
def webp(im, ad, q): im.save(CIK / f'{ad}.webp', 'WEBP', quality=q, method=6)
def tahtalar(r, n):
    """Ahşap: ham dokunun tahtaları 8 eşit dilime dizilir; kenarları koyu ve yuvarlak, her biri ayrı tonda. Dilimleri
    zindan_blockout_blender.py dağıtır (_damar): 0-5 tahta, 6 kesit, 7 karanlık (fıçının içi). r: renk (doğrusal), n: normal (0-1)."""
    KEN = (62, 173, 288, 403, 517, 631, 746, 861, 974)          # ham resimde tahtaların araları (1024'lük)
    TON = (1.0, .74, 1.24, .88, 1.4, .64, 1.3, .16); SICAK = (.02, -.03, .05, -.05, .04, .0, .06, 0)
    B, D = 512, 64; R, N = np.zeros((B, B, 3), 'f'), np.zeros((B, B, 3), 'f'); x = (np.arange(D) + .5) / D; e = np.minimum(x, 1 - x) * D
    kena = np.clip(e / 5, 0, 1) ** .7; kena = .3 + .7 * kena + .1 * np.exp(-((e - 7) / 2.5) ** 2); yat = np.where(x < .5, -1, 1) * np.exp(-(e / 3.5) ** 2) * .3
    y = np.arange(1024); civi = np.exp(-((y - 303) / 20) ** 4) + np.exp(-((y - 715) / 20) ** 4)      # çivi başları komşu tahta parçasıyla kapanır
    for i in range(8):
        a, b = KEN[i] + 7, KEN[i + 1] - 7
        def kes(k):
            p = k[:, a:b]; p = p * (1 - civi[:, None, None]) + np.roll(p, 170, 0) * civi[:, None, None]
            return np.stack([np.asarray(Image.fromarray(p[..., c].astype('f')).resize((D, B), Image.LANCZOS)) for c in range(3)], -1)
        t, m = kes(r), kes(n)
        if i == 6: t, m = [np.asarray([q[:D].mean(1)] * D) * .5 + q[::8].repeat(8, 0)[:D] * .5 for q in (t, m)]; t, m = np.tile(t, (8, 1, 1)), np.tile(m, (8, 1, 1))
        duz = sum(np.roll(t, s, 0) for s in range(-24, 25, 3)) / 17; t = duz + (t - duz) * .75; t *= TON[i] / t.mean() * np.array([1 + SICAK[i], 1, 1 - 1.6 * SICAK[i]])
        m[..., 0] = np.clip(.5 + (m[..., 0] - .5) * .7 + yat / 2, 0, 1); R[:, i * D:(i + 1) * D], N[:, i * D:(i + 1) * D] = t * kena[None, :, None], m
    return R / R.mean() * r.mean(), N
def dizi(im): return np.asarray(im, 'f') / 255
def resim(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8'))
def isle(ad, ph, b, renk, desen=1):
    r = dizi(ham(ph, 'Diffuse', 'renk').resize((b, b), Image.LANCZOS)) ** 2.2; nor = ham(ph, 'nor_gl', 'nor').resize((b, b), Image.LANCZOS)
    if ad == 'ahsap': r, nor = tahtalar(dizi(ham(ph, 'Diffuse', 'renk')) ** 2.2, dizi(ham(ph, 'nor_gl', 'nor'))); nor = resim(nor)
    g = r @ np.array([.3, .59, .11], 'f'); r = g[..., None] + (r - g[..., None]) * renk
    o = r.reshape(-1, 3).mean(0); r = o + (r - o) * desen; r = np.clip(r * ORT / g.mean(), 0, 1) ** (1 / 2.2)
    webp(resim(r), ad + '-renk', KAL['renk'])
    webp(nor, ad + '-nor', KAL['nor'])
    webp(ham(ph, 'Rough', 'puruz').resize((b // 2, b // 2), Image.LANCZOS), ad + '-puruz', KAL['puruz'])
with ThreadPoolExecutor(4) as h: [i.result() for i in [h.submit(isle, ad, *d) for ad, d in DOKU.items()]]
for y in (K / '3d' / 'savas-doku').glob('*-golge.png'): webp(Image.open(y).convert('L').filter(ImageFilter.GaussianBlur(.8)), y.stem, KAL['golge'])      # pişirmenin kumlanması silinir, dosya yarıya iner
for y in (K / '3d' / 'savas-doku').glob('*-boya.npy'): Image.fromarray(np.load(y)).save(CIK / f'{y.stem}.webp', 'WEBP', quality=78, method=6, exact=True)      # zeminin rengi, alfa toprağın payı (orman_blockout_blender.py)
v = {y.stem: 'data:image/webp;base64,' + base64.b64encode(y.read_bytes()).decode() for y in sorted(CIK.glob('*.webp'))}
(CIK.parent / 'doku.js').write_bytes(('window.SAVAS_DOKU=%s;\n' % json.dumps(v)).encode())
for y in sorted(CIK.glob('*.webp')): print(y.name, y.stat().st_size // 1024, 'KB')
top = sum(y.stat().st_size for y in CIK.glob('*.webp')); print('toplam', top // 1024, 'KB'); assert top <= 3 * 1024 * 1024, 'dokular 3 MB sinirini asti'
