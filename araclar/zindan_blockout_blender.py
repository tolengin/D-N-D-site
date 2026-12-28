# -*- coding: utf-8 -*-
"""
ZİNDAN (ESKİ SU SARNICI) — BLOCKOUT (gri taslak) Blender betiği  (R8, Aşama 1, 2026-12-28)
===========================================================================================
3D savaş alanının ilk yeri: kervansarayın altındaki eski su sarnıcı. Dokusuz, düz gri kütleler; amaç yerleşim, oran ve
oynanış. Kullanıcı onaylayınca ayrıntılı modele geçilir. Betik her çalıştığında her şeyi sıfırdan kurar: Blender'da elle
yapılan değişiklik kalıcı olsun isteniyorsa aşağıdaki HARITA'ya işlenmeli (ya da dosya başka adla kaydedilmeli).

Çalıştırma (proje klasöründe, PowerShell):
  & "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Blender\\blender.exe" --background --factory-startup --python araclar\\zindan_blockout_blender.py
  Sonuna "-- fotosuz" eklenirse önizlemeler çizilmez.

TEK KAYNAK: HARITA (aşağıda, harflerle çizili plan). Betik ondan zindan.json'u yazar, sonra 3D modeli zindan.json'dan okuyup
kurar. zindan.json elle değiştirilmez: betik üstüne yazar.

Çıktılar (3d/zindan/):
  zindan.json                yerin verisi (savas/hakem.js'in beklediği biçim)
  zindan-blockout.blend      kaynak dosya
  zindan-blockout.glb        site için (askerler, altıgen çizgileri, ışık ve kamera hariç)
  onizleme-ustten.png        tam tepeden, altıgen çizgileriyle
  onizleme-oyun.png          oyun kamerası, güneyden (sitenin yapacağı gibi yakındaki duvarlar alçaltılmış)
  onizleme-oyun-ters.png     oyun kamerası, kuzeyden
  onizleme-goz.png           oyuncuların arkasından, asker hizası

Yerleşim (kuzey yukarıda; oyuncular batıda, düşmanlar doğuda):
  • Başlangıçta iki taraf birbirini görmez (savas/hakem.js, gorunur). HARITA değişince yeniden ölçülmeli.
  • Batı: merdiven holü (oyuncuların ucu); kuyu ağzı, batı duvarında kemerli kapı. Sarnıca ortasında tek sütun olan
    geniş bir ağızla (iki yanda ikişer altıgen) açılır.
  • Orta: sarnıç salonu; altı sütun, ortada sığ su havuzu (zor zemin); ortasından doğuya taş geçit (hızlı ama siperi yok), güneyde devrilmiş bir sütun.
  • Kuzey: hücre geçidi (2 altıgen geniş), üç hücre; ortasından sarnıca 2 altıgenlik bir açıklık var.
  • Doğu: makara odası (düşmanların ucu); demir parmaklıklı büyük kapı ve zincir makarası, girişte alçak barikat.
  • Sarnıçtan doğuya iki geçiş: kemerli geçit (2 altıgen) ve güneydeki yıkık gedik (2 altıgen, molozlu: yavaş).

Ölçüler ve koordinat: 1 altıgen = 5 ft; komşu ortaları arası 1,5 birim; sivri uç kuzey-güney yönünde (savas/altigen.js).
  Site (x, y yukarı, z güneye)  →  Blender (x, -z, y). glTF dışa aktarımı geri çevirir.
Düz duvar ve altıgen: doğu-batı duvarı bir sıranın, kuzey-güney duvarı bir sütunun altıgenlerinin içinde kalır, komşu boş
altıgene taşmaz. Kuzey-güney duvarında altıgenin yarısı duvar, yarısı boş kalır ama o altıgen de engellidir.
"""
import bpy, bmesh, math, os, json, random, sys
from mathutils import Vector, Matrix

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, '3d', 'zindan')
os.makedirs(CIKTI, exist_ok=True)
FOTO = 'fotosuz' not in sys.argv

# ───────── HARITA: her harf bir altıgen. Tek sayılı satırlar yarım altıgen sağda durur (baştaki boşluk onun için) ─────────
#  _ yok    # duvar    . boş zemin    ~ sığ su (zor)    m moloz (zor)    P oyuncu başlangıcı    D düşman başlangıcı
#  S sütun (5)   K kırık sütun (2)   Y devrik sütun (2)   A alçak duvar (2)   F fıçılar (2)   C sandıklar (2)
#  U kuyu ağzı (2)   T taş sedir (2)   Z zincir makarası (2)   G havuzdaki taş geçit (düz zemin)          (parantezdeki: siper; siperi olan geçilmez)
HARITA = '''
_ _ _ _ # # # # # # # # # # _ _ _ _ _
 _ _ _ _ # T . # F m # . T # _ _ _ _ _
# # # # # . . # . . # . . # # # # # #
 # F . . . . . . . . . . . . . . C C #
# . P . . C . . . . . . . . . . . . #
 # . . P # # # # . . # # # # D . D Z #
# . P . . . . . . . . . F # D . D . #
 # . . P . . S . S . S . . . . A . . #
# . P . S . . ~ ~ ~ ~ . . . . A . . #
 # . U . . . G G G G G . . # . D . . #
# . . . . . . ~ ~ ~ ~ . . # D . . D #
 # # # # # . S . K . S . m m m . D . #
_ _ _ _ # . . . Y Y . . m m m . . . #
 _ _ _ _ # F . . . . . . . # . . F F #
_ _ _ _ # # # # # # # # # # # # # # #
'''
ORTA = (9, 7)                                   # haritanın (sütun, satır) olarak 0,0'a gelen altıgeni
ESYA = {                                        # harf: (k, siper, geçilmez, zor)
    'S': ('sutun', 5, True, False),        'K': ('kirik-sutun', 2, True, False), 'Y': ('devrik-sutun', 2, True, False),
    'A': ('alcak-duvar', 2, True, False),  'F': ('fici', 2, True, False),        'C': ('sandik', 2, True, False),
    'U': ('kuyu', 2, True, False),         'T': ('sedir', 2, True, False),       'Z': ('makara', 2, True, False),
    'G': ('gecit', 0, False, False),
    '~': ('su', 0, False, True),           'm': ('moloz', 0, False, True),
}
# Yalnızca görünüş (oynanışa etkisi yok); yerler (sütun, satır)
BATI_KAPI, DOGU_KAPI = 6, 7                     # kapının ortasının satırı
KEMERLER = [(13, 7, 8)]                         # kuzey-güney duvarındaki kemer: sütun, ilk ve son açık satır
MESALELER = [(2, 2), (8, 0), (15, 2), (5, 5), (11, 5), (2, 11), (6, 14), (10, 14), (16, 14)]
OGRE = 8                                        # kaçıncı düşman başlangıcında ogre dursun (yalnızca ölçek)
DUVAR_YUK = 1.5
TOHUM = 7

# ───────── Altıgen hesabı (savas/altigen.js ile aynı) ─────────
EN = 1.5; SATIR = EN * math.sqrt(3) / 2; R = EN / math.sqrt(3); YARI = EN / 2; DUZ = R / 2    # DUZ: 0,433
def konum(q, r): return EN * (q + r / 2), SATIR * r                                              # site (x, z)
def qr(s, t):  r = t - ORTA[1]; return s - ORTA[0] - (r + 1) // 2, r                             # haritadan q, r
def st(id_):   q, r = map(int, id_.split(',')); return q + (r + 1) // 2 + ORTA[0], r + ORTA[1]   # geri
def sx(s, t): return konum(*qr(s, t))[0]
def sz(t): return SATIR * (t - ORTA[1])
def bant(s): x = EN * (s - ORTA[0]); return x - YARI, x      # kuzey-güney duvarının x aralığı (ORTA satırı tek sayılı olmalı)

# ───────── 1) HARITA → zindan.json ─────────
def veri_yaz():
    v = {'k': 'zindan', 'ad': 'Zindan', 'zemin': [], 'duvarlar': [], 'esyalar': [], 'baslangic': {'oyuncu': [], 'dusman': []}}
    satirlar = [l.split() for l in HARITA.strip('\n').split('\n')]
    assert len({len(l) for l in satirlar}) == 1, 'HARITA satirlari esit uzunlukta degil: %s' % [len(l) for l in satirlar]
    for t, l in enumerate(satirlar):
        for s, h in enumerate(l):
            if h == '_': continue
            id_ = '%d,%d' % qr(s, t)
            v['zemin'].append(id_)
            if h == '#': v['duvarlar'].append(id_)
            elif h == 'P': v['baslangic']['oyuncu'].append(id_)
            elif h == 'D': v['baslangic']['dusman'].append(id_)
            elif h in ESYA:
                k, siper, gecilmez, zor = ESYA[h]
                v['esyalar'].append({'k': k, 'id': id_, 'siper': siper, 'gecilmez': gecilmez, 'zor': zor})
            else: assert h == '.', 'Bilinmeyen harf: ' + h
    with open(os.path.join(CIKTI, 'zindan.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(v, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
veri_yaz()

# ───────── 2) Buradan sonrası yalnızca zindan.json'u okur ─────────
with open(os.path.join(CIKTI, 'zindan.json'), encoding='utf-8') as f: V = json.load(f)
ZEMIN = [st(i) for i in V['zemin']]; ZS = set(ZEMIN)
DUVAR = {st(i) for i in V['duvarlar']}
ESYALAR = {st(e['id']): e for e in V['esyalar']}
zar = random.Random(TOHUM)

bpy.ops.wm.read_factory_settings(use_empty=True)
sahne = bpy.context.scene
def koleksiyon(ad):
    c = bpy.data.collections.new(ad); sahne.collection.children.link(c); return c
K_ZEMIN, K_DUVAR, K_ESYA, K_ISIK, K_KAMERA, K_ALTIGEN, K_ASKER = [koleksiyon(a) for a in
    ('Zemin', 'Duvarlar', 'Esyalar', 'Isik', 'Kamera', 'Altigenler', 'Olcek_Askerleri')]

def malzeme(ad, renk, isik=0.0, puruz=0.9):
    m = bpy.data.materials.new(ad)
    try: m.use_nodes = True
    except Exception: pass
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*renk, 1); p.inputs['Roughness'].default_value = puruz
    if isik:
        p.inputs['Emission Color'].default_value = (*renk, 1); p.inputs['Emission Strength'].default_value = isik
    m.diffuse_color = (*renk, 1)
    return m
M_ZEMIN = malzeme('ZB_Zemin', (0.27, 0.27, 0.27))
M_SU    = malzeme('ZB_Su',    (0.13, 0.20, 0.25), puruz=0.35)
M_MOLOZ = malzeme('ZB_Moloz', (0.36, 0.33, 0.29))
M_DUVAR = malzeme('ZB_Duvar', (0.42, 0.42, 0.42))
M_UST   = malzeme('ZB_Duvar_Ustu', (0.58, 0.58, 0.58))
M_TAS   = malzeme('ZB_Tas',   (0.62, 0.62, 0.61))
M_AHSAP = malzeme('ZB_Ahsap', (0.44, 0.39, 0.33))
M_KOYU  = malzeme('ZB_Koyu',  (0.05, 0.05, 0.05))
M_DEMIR = malzeme('ZB_Demir', (0.14, 0.14, 0.15), puruz=0.6)
M_ALEV  = malzeme('ZB_Alev',  (1.0, 0.55, 0.2), isik=4.0)
M_MAVI  = malzeme('ZB_Oyuncu', (0.08, 0.22, 0.65)); M_KIRMIZI = malzeme('ZB_Dusman', (0.60, 0.07, 0.05))
M_CIZGI = malzeme('ZB_Cizgi', (0.75, 0.75, 0.75), isik=0.3); M_CZOR = malzeme('ZB_Cizgi_Zor', (0.95, 0.60, 0.10), isik=0.6)
M_CP = malzeme('ZB_Cizgi_Oyuncu', (0.20, 0.45, 1.0), isik=0.9); M_CD = malzeme('ZB_Cizgi_Dusman', (1.0, 0.15, 0.1), isik=0.9)

# ───────── Şekil kurucular: ölçüler SİTE yönünde (x doğu, z güney, y yukarı) verilir ─────────
class Kutle:
    """Tek nesnede toplanan parçalar."""
    def __init__(self): self.bm = bmesh.new(); self.mat = []
    def _boya(self, yuzler, m):
        if m not in self.mat: self.mat.append(m)
        for f in yuzler: f.material_index = self.mat.index(m)
    def _ekle(self, verts, matris, m):
        bmesh.ops.transform(self.bm, matrix=matris, verts=verts)
        self._boya({f for v in verts for f in v.link_faces}, m)
    def kutu(self, x0, x1, z0, z1, y0, y1, m, aci=0.0, yat=0.0):
        """aci: tepeden bakınca derece; yat: devrilme (derece)."""
        v = bmesh.ops.create_cube(self.bm, size=1.0)['verts']
        self._ekle(v, Matrix.Translation(((x0 + x1) / 2, -(z0 + z1) / 2, (y0 + y1) / 2)) @ Matrix.Rotation(math.radians(aci), 4, 'Z')
                   @ Matrix.Rotation(math.radians(yat), 4, 'X') @ Matrix.Diagonal((x1 - x0, z1 - z0, y1 - y0, 1)), m)
        return self
    def silindir(self, x, z, r, y0, y1, m, r_ust=None, n=16):
        v = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=n, radius1=r, radius2=r if r_ust is None else r_ust, depth=y1 - y0)['verts']
        self._ekle(v, Matrix.Translation((x, -z, (y0 + y1) / 2)), m); return self
    def cubuk(self, a, b, r, m, n=8):
        """a'dan b'ye (site x, y, z) yuvarlak çubuk."""
        A, B = Vector((a[0], -a[2], a[1])), Vector((b[0], -b[2], b[1])); d = B - A
        v = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=d.length)['verts']
        self._ekle(v, Matrix.Translation((A + B) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), m); return self
    def yay(self, x0, x1, zo, r_ic, r_dis, y, m, basik=1.0, n=12, dolu=False):
        """Kuzey-güney yönünde açılan kemer (zo ortası, y ayağın yüksekliği). dolu: içi dolu yarım daire."""
        bm, yuz = self.bm, []
        def halka(x, r): return [bm.verts.new((x, -(zo + r * math.cos(math.pi * i / n)), y + r * basik * math.sin(math.pi * i / n))) for i in range(n + 1)]
        d0, d1 = halka(x0, r_dis), halka(x1, r_dis)
        if dolu:
            yuz += [bm.faces.new(d0), bm.faces.new(d1[::-1]), bm.faces.new((d0[0], d1[0], d1[-1], d0[-1]))]
            yuz += [bm.faces.new((d0[i], d0[i + 1], d1[i + 1], d1[i])) for i in range(n)]
        else:
            i0, i1 = halka(x0, r_ic), halka(x1, r_ic)
            for i in range(n):
                yuz += [bm.faces.new((d0[i], d0[i + 1], d1[i + 1], d1[i])), bm.faces.new((i0[i], i1[i], i1[i + 1], i0[i + 1])),
                        bm.faces.new((d0[i], i0[i], i0[i + 1], d0[i + 1])), bm.faces.new((d1[i], d1[i + 1], i1[i + 1], i1[i]))]
            yuz += [bm.faces.new((d0[0], d1[0], i1[0], i0[0])), bm.faces.new((d0[n], i0[n], i1[n], d1[n]))]
        self._boya(yuz, m); return self
    def cokgen(self, noktalar, y, m):
        self._boya([self.bm.faces.new([self.bm.verts.new((x, -z, y)) for x, z in noktalar])], m); return self
    def ag(self, ad):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(ad); self.bm.to_mesh(me); self.bm.free()
        for m in self.mat: me.materials.append(m)
        return me
    def nesne(self, ad, kol, yer=(0, 0), aci=0.0, **ozellik): return koy(ad, self.ag(ad), kol, yer, aci, **ozellik)
def koy(ad, ag, kol, yer=(0, 0), aci=0.0, **ozellik):
    ob = bpy.data.objects.new(ad, ag); ob.location = (yer[0], -yer[1], 0); ob.rotation_euler = (0, 0, math.radians(aci))
    for k, d in ozellik.items(): ob[k] = d
    kol.objects.link(ob); return ob

KOSE = [(R * math.sin(math.radians(60 * i)), -R * math.cos(math.radians(60 * i))) for i in range(6)]   # kuzeydeki sivri uçtan
def altigen(s, t, oran=1.0): x, z = sx(s, t), sz(t); return [(x + a * oran, z + b * oran) for a, b in KOSE]
def kirp(p, f):
    """Çokgenin f(x, z) >= 0 olan parçası."""
    son = []
    for i, a in enumerate(p):
        b = p[(i + 1) % len(p)]; fa, fb = f(*a), f(*b)
        if fa >= -1e-7: son.append(a)
        if (fa > 1e-7 and fb < -1e-7) or (fa < -1e-7 and fb > 1e-7):
            u = fa / (fa - fb); son.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    return son

# ───────── Duvarlar: engelli altıgenlerden düz kuşaklar ─────────
def kusaklar(eksen):
    """eksen 0: doğu-batı (aynı satırda yan yana), 1: kuzey-güney (aynı sütunda alt alta). [(sabit, ilk, son)]"""
    l = []
    for h in sorted(DUVAR):
        s, t = h; once = (s - 1, t) if eksen == 0 else (s, t - 1)
        if once in DUVAR: continue
        n = 0
        while ((s + n, t) if eksen == 0 else (s, t + n)) in DUVAR: n += 1
        if n > 1: l.append((t, s, s + n - 1) if eksen == 0 else (s, t, t + n - 1))
    return l
YATAY, DIKEY = kusaklar(0), kusaklar(1)
yatayda = {(s, t): (t, a, b) for t, a, b in YATAY for s in range(a, b + 1)}
dikeyde = {(s, t): (s, a, b) for s, a, b in DIKEY for t in range(a, b + 1)}
assert DUVAR <= set(yatayda) | set(dikeyde), 'Tek basina duran duvar altigeni var: %s' % (DUVAR - set(yatayda) - set(dikeyde))
def yon_yatay(t, a, b):
    n = b - a + 1
    if sum((s, t - 1) not in ZS for s in range(a, b + 1)) > n / 2: return 'kuzey'
    return 'guney' if sum((s, t + 1) not in ZS for s in range(a, b + 1)) > n / 2 else 'ic'
def yon_dikey(s, a, b):
    n = b - a + 1
    if sum((s - 1, t) not in ZS for t in range(a, b + 1)) > n / 2: return 'bati'
    return 'dogu' if sum((s + 1, t) not in ZS for t in range(a, b + 1)) > n / 2 else 'ic'

duvar_kutle, ic_sayi = {}, 0
def duvar_kutlesi(yon):
    """Dış duvarlar yön başına tek nesne; iç duvarlar parça parça (site her birini ayrı alçaltabilsin)."""
    global ic_sayi
    if yon == 'ic': ic_sayi += 1; return duvar_kutle.setdefault('Duvar_Ic_%d' % ic_sayi, (Kutle(), 'ic'))[0]
    return duvar_kutle.setdefault('Duvar_' + yon.capitalize(), (Kutle(), yon))[0]
def duvar_parca(k, x0, x1, z0, z1, uzun_x, h=DUVAR_YUK):
    p = 0.05                                    # gövde üst taştan bu kadar içeride
    k.kutu(x0 + (0 if uzun_x else p), x1 - (0 if uzun_x else p), z0 + (p if uzun_x else 0), z1 - (p if uzun_x else 0), 0, h - 0.14, M_DUVAR)
    k.kutu(x0, x1, z0, z1, h - 0.14, h, M_UST)
for t, a, b in YATAY:
    def uc(s, sag):
        if (s, t) in dikeyde:
            _, v0, v1 = dikeyde[(s, t)]; bx = bant(s)
            return bx[1 if sag else 0] if t in (v0, v1) else bx[0 if sag else 1]
        return sx(s, t) + (YARI if sag else -YARI)
    duvar_parca(duvar_kutlesi(yon_yatay(t, a, b)), uc(a, False), uc(b, True), sz(t) - DUZ, sz(t) + DUZ, True)
for s, a, b in DIKEY:
    k = duvar_kutlesi(yon_dikey(s, a, b)); x0, x1 = bant(s)
    z0 = sz(a) + (DUZ if (s, a) in yatayda else -DUZ); z1 = sz(b) + (-DUZ if (s, b) in yatayda else DUZ)
    for uc_t, isaret in ((a - 1, 1), (b + 1, -1)):          # molozlu gediğe bakan uç basamak basamak yıkık
        if ESYALAR.get((s, uc_t), {}).get('k') == 'moloz':
            for h, boy in ((0.55, 0.32), (1.0, 0.34)):
                if isaret == 1: duvar_parca(k, x0, x1, z0, z0 + boy, False, h); z0 += boy
                else: duvar_parca(k, x0, x1, z1 - boy, z1, False, h); z1 -= boy
    duvar_parca(k, x0, x1, z0, z1, False)
duvar_nesne = {ad: k.nesne(ad, K_DUVAR, yon=yon) for ad, (k, yon) in duvar_kutle.items()}
def bagla(cocuk, ana): cocuk.parent = ana; return cocuk      # iki nesnenin de başlangıcı aynı yönde; duvar 0,0'da durur

# Dış kapılar: duvarla birlikte alçalsın diye duvara bağlı
def kapi(ad, s, t, ic, parmak):
    x0, x1 = bant(s); z = sz(t); k = Kutle(); g = 1.35; ay = 1.35
    k.kutu(x0, x1, z - g, z + g, 0, ay, M_TAS).yay(x0, x1, z, 0, g, ay, M_TAS, dolu=True)
    yuz = x1 if ic > 0 else x0                              # odaya bakan yüz
    d0, d1 = sorted((yuz, yuz + 0.015 * ic))
    k.kutu(d0, d1, z - 1.0, z + 1.0, 0, ay, M_KOYU if parmak else M_AHSAP).yay(d0, d1, z, 0, 1.0, ay, M_KOYU if parmak else M_AHSAP, dolu=True)
    f = yuz + 0.03 * ic
    if parmak:
        for i in range(-3, 4):
            u = i * 0.28; k.cubuk((f, 0, z + u), (f, ay + math.sqrt(1 - u * u) - 0.03, z + u), 0.035, M_DEMIR, 6)
        for y in (0.45, 1.05, 1.65): k.cubuk((f, y, z - 0.95), (f, y, z + 0.95), 0.03, M_DEMIR, 6)
    else:
        for y in (0.4, 1.2): k.kutu(min(yuz, f), max(yuz, f), z - 0.95, z + 0.95, y, y + 0.1, M_DEMIR)
        k.kutu(min(yuz, f), max(yuz, f), z - 0.02, z + 0.02, 0, ay + 0.98, M_KOYU)
    return k.nesne(ad, K_DUVAR)
sol, sag = min(s for s, t in DUVAR), max(s for s, t in DUVAR)
bagla(kapi('Kapi_Bati_Merdiven', sol, BATI_KAPI, 1, False), duvar_nesne['Duvar_Bati'])
bagla(kapi('Kapi_Dogu_Parmaklik', sag, DOGU_KAPI, -1, True), duvar_nesne['Duvar_Dogu'])

# İç kemerler: ayrı nesne (site gerekince gizler)
for i, (s, a, b) in enumerate(KEMERLER, 1):
    x0, x1 = bant(s); xo = (x0 + x1) / 2; z0, z1 = sz(a) - SATIR + DUZ, sz(b) + SATIR - DUZ; r = (z1 - z0) / 2; k = Kutle()
    k.yay(xo - 0.2, xo + 0.2, (z0 + z1) / 2, r, r + 0.3, DUVAR_YUK, M_TAS, basik=0.78)
    k.nesne('Kemer_%d' % i, K_DUVAR, yon='ic')

# Meşale yerleri: duvarın kendi altıgeninin içinde kalır; ışığın yeri 'Isik' koleksiyonunda
mesale_yer = []
for i, (s, t) in enumerate(MESALELER, 1):
    run = yatayda[(s, t)]; yon = yon_yatay(*run); d = -1 if yon == 'guney' else 1; x, z = sx(s, t), sz(t) + d * DUZ
    k = Kutle(); k.kutu(x - 0.09, x + 0.09, z - 0.05, z + 0.05, 0.85, 1.2, M_DEMIR).cubuk((x, 1.0, z), (x, 1.32, z + d * 0.17), 0.04, M_AHSAP)
    k.silindir(x, z + d * 0.18, 0.075, 1.3, 1.56, M_ALEV, r_ust=0.015, n=8)
    o = k.nesne('Mesale_%d' % i, K_DUVAR); mesale_yer.append((x, 1.5, z + d * 0.3))
    ana = min((n for n in duvar_nesne.values() if n['yon'] == yon), key=lambda n: min((Vector(v.co).xy - Vector((x, -sz(t)))).length for v in n.data.vertices))
    bagla(o, ana)

# Hücrelerin açık duran parmaklık kapıları: bölme duvarının (ya da doğu duvarının) altıgeninde, geçidin yanında
hucre = 0
for s, a, b in DIKEY:
    if a == 0 and (s - 1, b) in ZS and (s - 1, b) not in DUVAR:
        hucre += 1; x = bant(s)[0] - 0.12; z0, z1 = sz(b) - DUZ - 0.05, sz(b) + DUZ; k = Kutle()
        for j in range(5): z = z0 + (z1 - z0) * j / 4; k.cubuk((x, 0.03, z), (x, 1.42, z), 0.028, M_DEMIR, 6)
        for y in (0.12, 0.75, 1.36): k.cubuk((x, y, z0), (x, y, z1), 0.028, M_DEMIR, 6)
        k.nesne('Hucre_Parmakligi_%d' % hucre, K_DUVAR)

# ───────── Zemin: altıgenlerden; dış duvarın dış yüzünde düz kesilir. Su altıgenleri biraz çukur ─────────
kz, ks = Kutle(), Kutle()
for h in ZEMIN:
    s, t = h; p = altigen(s, t)
    if ESYALAR.get(h, {}).get('k') == 'su': ks.cokgen(p, -0.06, M_SU); continue
    fy = fd = None
    if h in yatayda:
        y = yon_yatay(*yatayda[h])
        if y != 'ic': i = 1 if y == 'kuzey' else -1; fy = lambda x, z, i=i, t=t: i * (z - sz(t)) + DUZ
    if h in dikeyde:
        d = yon_dikey(*dikeyde[h]); bx = bant(s)
        if d != 'ic': fd = (lambda x, z, bx=bx: x - bx[0]) if d == 'bati' else (lambda x, z, bx=bx: bx[1] - x)
    if fy and fd:
        _, v0, v1 = dikeyde[h]; iceri = v1 > t if y == 'kuzey' else v0 < t
        parcalar = [kirp(kirp(p, fy), fd)] if iceri else [kirp(p, fy), kirp(kirp(p, fd), lambda x, z: -fy(x, z))]
    else: parcalar = [kirp(p, fy or fd)] if fy or fd else [p]
    for q in parcalar:
        if len(q) > 2: kz.cokgen(q, 0, M_ZEMIN)
bmesh.ops.remove_doubles(kz.bm, verts=kz.bm.verts, dist=1e-4)
for f in kz.bm.faces:
    if f.normal.z < 0: f.normal_flip()
kenar = [e for e in kz.bm.edges if len(e.link_faces) == 1]
yeni = bmesh.ops.extrude_edge_only(kz.bm, edges=kenar)['geom']
bmesh.ops.translate(kz.bm, vec=(0, 0, -0.4), verts=[g for g in yeni if isinstance(g, bmesh.types.BMVert)])
kz.nesne('Zemin_Tas', K_ZEMIN)
bmesh.ops.remove_doubles(ks.bm, verts=ks.bm.verts, dist=1e-4); ks.nesne('Zemin_Su', K_ZEMIN, zor=True)

# ───────── Eşyalar: hepsi kendi altıgeninin içinde (iç yarıçap 0,75) ─────────
def m_sutun():
    k = Kutle(); k.silindir(0, 0, 0.62, 0, 0.16, M_TAS, n=8).silindir(0, 0, 0.5, 0.16, 0.3, M_TAS)
    return k.silindir(0, 0, 0.4, 0.3, 1.75, M_TAS, r_ust=0.36).silindir(0, 0, 0.37, 1.75, 1.95, M_TAS, r_ust=0.54).kutu(-0.5, 0.5, -0.5, 0.5, 1.95, 2.1, M_UST).ag('Sablon_Sutun')
def m_kirik():
    k = Kutle(); k.silindir(0, 0, 0.62, 0, 0.16, M_TAS, n=8).silindir(0, 0, 0.5, 0.16, 0.3, M_TAS)
    k.silindir(0, 0, 0.4, 0.3, 0.95, M_TAS, r_ust=0.38)
    for v in k.bm.verts:
        if v.co.z > 0.9: v.co.z += v.co.x * 0.45                # kırık, eğik üst yüz
    return k.ag('Sablon_Kirik_Sutun')
def m_fici():
    k = Kutle()
    for i in range(3):
        a = math.radians(120 * i + 20); x, z = 0.38 * math.cos(a), 0.38 * math.sin(a); h = (0.95, 0.9, 0.95)[i]
        k.silindir(x, z, 0.26, 0, h / 2, M_AHSAP, r_ust=0.32, n=12).silindir(x, z, 0.32, h / 2, h, M_AHSAP, r_ust=0.26, n=12)
        k.silindir(x, z, 0.325, h / 2 - 0.05, h / 2 + 0.05, M_DEMIR, n=12)
    return k.ag('Sablon_Fici')
def m_sandik():
    k = Kutle(); k.kutu(-0.6, 0.28, -0.42, 0.42, 0, 0.78, M_AHSAP, aci=8).kutu(0.24, 0.68, -0.28, 0.24, 0, 0.45, M_AHSAP, aci=-10)
    return k.kutu(-0.46, 0.1, -0.26, 0.26, 0.78, 1.14, M_AHSAP, aci=-14).ag('Sablon_Sandik')
def m_kuyu():
    k = Kutle(); n = 12
    for i in range(n):                                              # bilezik: taş dilimleri
        a = 2 * math.pi * i / n; x, z = 0.58 * math.cos(a), 0.58 * math.sin(a)
        k.kutu(x - 0.13, x + 0.13, z - 0.16, z + 0.16, 0, 0.7, M_TAS, aci=-math.degrees(a))
    k.silindir(0, 0, 0.5, 0, 0.3, M_KOYU, n=12)
    for z in (-0.58, 0.58): k.kutu(-0.06, 0.06, z - 0.06, z + 0.06, 0.7, 1.75, M_AHSAP)
    return k.kutu(-0.07, 0.07, -0.7, 0.7, 1.7, 1.84, M_AHSAP).cubuk((0, 1.7, 0), (0, 0.95, 0), 0.02, M_DEMIR, 6).silindir(0, 0, 0.13, 0.7, 0.95, M_AHSAP, r_ust=0.16, n=10).ag('Sablon_Kuyu')
def m_sedir():
    k = Kutle(); k.kutu(-0.68, 0.68, -0.42, 0.3, 0.42, 0.56, M_TAS)
    for x in (-0.5, 0.5): k.kutu(x - 0.14, x + 0.14, -0.38, 0.24, 0, 0.42, M_DUVAR)
    return k.kutu(-0.64, -0.34, -0.34, 0.22, 0.56, 0.68, M_AHSAP).ag('Sablon_Sedir')
def m_makara():
    k = Kutle()
    for z in (-0.45, 0.45):                                           # iki yanda A biçimli ayak
        k.cubuk((-0.42, 0, z), (0, 1.3, z), 0.06, M_AHSAP).cubuk((0.42, 0, z), (0, 1.3, z), 0.06, M_AHSAP)
        k.kutu(-0.44, 0.44, z - 0.07, z + 0.07, 0, 0.1, M_AHSAP)
    k.cubuk((0, 0.95, -0.68), (0, 0.95, 0.68), 0.06, M_DEMIR).cubuk((0, 0.95, -0.4), (0, 0.95, 0.4), 0.27, M_AHSAP, 14)
    for z in (-0.22, -0.11, 0, 0.11, 0.22): k.cubuk((0, 0.95, z - 0.04), (0, 0.95, z + 0.04), 0.31, M_DEMIR, 14)
    for a in range(0, 180, 45):                                     # çevirme kolları
        c, s_ = 0.42 * math.cos(math.radians(a)), 0.42 * math.sin(math.radians(a)); k.cubuk((-c, 0.95 - s_, 0.64), (c, 0.95 + s_, 0.64), 0.03, M_AHSAP, 6)
    return k.ag('Sablon_Makara')
SABLON = {'sutun': m_sutun(), 'kirik-sutun': m_kirik(), 'fici': m_fici(), 'sandik': m_sandik(), 'kuyu': m_kuyu(), 'sedir': m_sedir(), 'makara': m_makara()}
AD = {'sutun': 'Sutun', 'kirik-sutun': 'Kirik_Sutun', 'devrik-sutun': 'Devrik_Sutun', 'alcak-duvar': 'Alcak_Duvar', 'fici': 'Ficilar',
      'sandik': 'Sandiklar', 'kuyu': 'Kuyu_Agzi', 'sedir': 'Tas_Sedir', 'makara': 'Zincir_Makarasi', 'moloz': 'Moloz', 'gecit': 'Tas_Gecit'}
sayac = {}
def yeni_ad(k): sayac[k] = sayac.get(k, 0) + 1; return '%s_%d' % (AD[k], sayac[k])

for h, e in ESYALAR.items():
    s, t = h; x, z = sx(s, t), sz(t); k = e['k']; oz = {'k': k, 'altigen': e['id'], 'siper': e['siper']}
    if k in SABLON:
        # Üçlü fıçı 60 derecede, sandık 180 derecede döner: iç yarıçap içinde kaldığı için her açı sığar
        koy(yeni_ad(k), SABLON[k], K_ESYA, (x, z), {'fici': zar.choice((0, 60, 120, 180)), 'sandik': zar.choice((0, 180))}.get(k, 0), **oz)
    elif k == 'alcak-duvar':
        if ESYALAR.get((s, t - 1), {}).get('k') == k: continue        # öncekiyle birlikte kuruldu
        n = 1
        while ESYALAR.get((s, t + n), {}).get('k') == k: n += 1
        x0, x1 = bant(s); m = Kutle(); z0, z1 = z - DUZ, sz(t + n - 1) + DUZ
        m.kutu(x0 + 0.1, x1 - 0.1, z0, z1, 0, 0.85, M_DUVAR).kutu(x0 + 0.04, x1 - 0.04, z0, z1 - 0.7, 0.85, 1.0, M_UST)
        m.kutu(x0 + 0.04, x1 - 0.04, z1 - 0.62, z1, 0.85, 0.97, M_UST, yat=2)
        m.nesne(yeni_ad(k), K_ESYA, **{**oz, 'altigen': ' '.join(ESYALAR[(s, t + i)]['id'] for i in range(n))})
    elif k == 'devrik-sutun':
        if ESYALAR.get((s - 1, t), {}).get('k') == k: continue
        n = 1
        while ESYALAR.get((s + n, t), {}).get('k') == k: n += 1
        x1 = sx(s + n - 1, t); m = Kutle(); r = 0.4; o = (x + x1) / 2
        m.cubuk((x - 0.62, r, z + 0.05), (o + 0.05, r, z), r, M_TAS, 16).cubuk((o + 0.2, r - 0.02, z + 0.02), (x1 + 0.28, r - 0.02, z - 0.08), r - 0.02, M_TAS, 16)
        m.kutu(x1 + 0.33, x1 + 0.5, z - 0.5, z + 0.36, 0, 0.86, M_UST, aci=6)
        m.nesne(yeni_ad(k), K_ESYA, **{**oz, 'altigen': ' '.join(ESYALAR[(s + i, t)]['id'] for i in range(n))})
    elif k == 'gecit':
        # Yassı kapak taşları; asker hizası değişmesin diye zeminle aynı düzlükte
        m = Kutle(); u = zar.uniform(-0.12, 0.12)
        for a, b in ((-0.73, u - 0.02), (u + 0.02, 0.73)): m.kutu(x + a, x + b, z - 0.5, z + 0.5, -0.05, zar.uniform(0.006, 0.02), M_TAS, aci=zar.uniform(-1.2, 1.2))
        m.nesne(yeni_ad(k), K_ESYA, **oz)
    elif k == 'moloz':
        # Taşlar altıgenin köşelerinde (askerin tabanı 0,6 yarıçap: üstlerine binmez), ortada yalnızca yassı kırıklar
        m = Kutle(); m.cokgen(altigen(s, t, 0.97), 0.006, M_MOLOZ)
        for a, b in KOSE:
            if zar.random() < 0.2: continue
            c = zar.uniform(0.07, 0.095); u = 0.8; hh = zar.uniform(0.1, 0.24)
            m.kutu(x + a * u - c, x + a * u + c, z + b * u - c * 0.8, z + b * u + c * 0.8, 0, hh, M_MOLOZ, aci=zar.uniform(0, 90))
        for _ in range(5):
            a, u, c = zar.uniform(0, 6.28), zar.uniform(0.05, 0.5), zar.uniform(0.09, 0.17)
            m.kutu(x + u * math.cos(a) - c, x + u * math.cos(a) + c, z + u * math.sin(a) - c, z + u * math.sin(a) + c, 0, 0.03, M_DUVAR, aci=zar.uniform(0, 90))
        m.nesne(yeni_ad(k), K_ESYA, **oz)
# Makaradan kapıya giden zincir (makaranın altıgeni ve duvarın üstü)
for h, e in ESYALAR.items():
    if e['k'] == 'makara':
        x, z = sx(*h), sz(h[1]); xd = sum(bant(sag)) / 2; zk = sz(DOGU_KAPI) - 0.9; k = Kutle()
        xi = bant(sag)[0]; y = DUVAR_YUK + 0.05
        k.cubuk((x + 0.15, 1.2, z), (xi, y, z), 0.035, M_DEMIR, 6).cubuk((xi, y, z), (xd, y, z), 0.035, M_DEMIR, 6).cubuk((xd, y, z), (xd, y + 0.5, zk), 0.035, M_DEMIR, 6)
        bagla(k.nesne('Makara_Zinciri', K_ESYA), duvar_nesne['Duvar_Dogu'])

# ───────── Altıgen çizgileri (gizlenebilir katman) ─────────
kapali = DUVAR | {h for h, e in ESYALAR.items() if e['gecilmez']}
bas_p, bas_d = [st(i) for i in V['baslangic']['oyuncu']], [st(i) for i in V['baslangic']['dusman']]
def cizgiler(ad, liste, m, d0, d1, y):
    if not liste: return
    k = Kutle()
    for h in liste:
        a, b = altigen(*h, d0), altigen(*h, d1)
        for i in range(6): j = (i + 1) % 6; k.cokgen([a[i], a[j], b[j], b[i]], y, m)
    o = k.nesne(ad, K_ALTIGEN)
    for f in o.data.polygons:
        if f.normal.z < 0: f.flip()
acik = [h for h in ZEMIN if h not in kapali]
cizgiler('Altigen_Acik', acik, M_CIZGI, 0.985, 0.955, 0.012)
cizgiler('Altigen_Zor_Zemin', [h for h in acik if ESYALAR.get(h, {}).get('zor')], M_CZOR, 0.94, 0.88, 0.014)
cizgiler('Altigen_Baslangic_Oyuncu', bas_p, M_CP, 0.94, 0.86, 0.014)
cizgiler('Altigen_Baslangic_Dusman', bas_d, M_CD, 0.94, 0.86, 0.014)

# ───────── Ölçek askerleri ─────────
def asker(ad, h, boy, taban, m):
    x, z = sx(*h), sz(h[1]); k = Kutle(); g = taban * 0.45; k.silindir(0, 0, taban, 0, 0.12, m, n=24).silindir(0, 0, g, 0.12 + g * 0.6, boy - g, m, n=16)
    for y, i in ((0.12 + g * 0.6, -1), (boy - g, 1)):
        v = bmesh.ops.create_uvsphere(k.bm, u_segments=16, v_segments=8, radius=g)['verts']
        k._ekle(v, Matrix.Translation((0, 0, y)) @ Matrix.Diagonal((1, 1, 0.6 if i < 0 else 1, 1)), m)
    k.nesne(ad, K_ASKER, (x, z))
for i, h in enumerate(bas_p, 1): asker('Asker_Oyuncu_%d' % i, h, (1.75, 1.9, 1.7, 1.95, 1.8)[(i - 1) % 5], 0.6, M_MAVI)
for i, h in enumerate(bas_d, 1):
    if i == OGRE: asker('Asker_Dusman_%d_Ogre' % i, h, 2.6, 0.8, M_KIRMIZI)
    else: asker('Asker_Dusman_%d' % i, h, 1.8, 0.6, M_KIRMIZI)

# ───────── Işık ─────────
def isik(ad, tur, yer, guc, renk=(1, 1, 1), **ek):
    d = bpy.data.lights.new(ad, tur); d.energy = guc; d.color = renk
    for k, v in ek.items(): setattr(d, k, v)
    o = bpy.data.objects.new(ad, d); o.location = (yer[0], -yer[2], yer[1]); K_ISIK.objects.link(o); return o
def bakar(o, hedef): o.rotation_euler = (Vector((hedef[0], -hedef[2], hedef[1])) - o.location).to_track_quat('-Z', 'Y').to_euler()
bakar(isik('Gunes_Ana', 'SUN', (-10, 20, 8), 2.0, (1, 0.97, 0.92), angle=0.15), (0, 0, 0))
bakar(isik('Gunes_Dolgu', 'SUN', (12, 14, -12), 0.7, (0.85, 0.92, 1), use_shadow=False), (0, 0, 0))
for i, y in enumerate(mesale_yer, 1): isik('Isik_Mesale_%d' % i, 'POINT', y, 35, (1, 0.62, 0.3), shadow_soft_size=0.15)
dunya = bpy.data.worlds.new('Dunya'); sahne.world = dunya
try: dunya.use_nodes = True
except Exception: pass
ar = dunya.node_tree.nodes.get('Background')
if ar: ar.inputs[0].default_value = (0.30, 0.32, 0.35, 1); ar.inputs[1].default_value = 0.55

# ───────── Kameralar ─────────
def kamera(ad, yer, hedef, mm=None, orto=None):
    d = bpy.data.cameras.new(ad); o = bpy.data.objects.new(ad, d); o.location = (yer[0], -yer[2], yer[1]); K_KAMERA.objects.link(o)
    d.clip_end = 200
    if orto: d.type = 'ORTHO'; d.ortho_scale = orto; o.rotation_euler = (0, 0, 0)
    else: d.lens = mm; bakar(o, hedef)
    return o
KAM = {
    'ustten': kamera('Kamera_Ustten', (0, 40, 0), None, orto=36),
    'oyun': kamera('Kamera_Oyun', (0, 24, 23), (0, 0, 1.2), 36),
    'oyun-ters': kamera('Kamera_Oyun_Ters', (0, 24, -23), (0, 0, -0.6), 36),
    'goz': kamera('Kamera_Goz', (-13.2, 2.35, -0.2), (2, 0.5, -0.6), 22),
}
sahne.camera = KAM['oyun']

# ───────── Kaydet, dışa aktar, çiz ─────────
for motor in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sahne.render.engine = motor; break
    except TypeError: pass
sahne.render.resolution_x, sahne.render.resolution_y = 1600, 900
sahne.render.image_settings.file_format = 'PNG'
sahne.view_settings.view_transform = 'Standard'
try: sahne.eevee.taa_render_samples = 32
except AttributeError: pass
bpy.context.view_layer.update()

# .blend açılınca oyun kamerasından, malzeme renkleriyle görünsün
for ekran in bpy.data.screens:
    for alan in ekran.areas:
        for u in alan.spaces:
            if u.type == 'VIEW_3D': u.shading.type = 'SOLID'; u.shading.color_type = 'MATERIAL'; u.shading.show_cavity = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CIKTI, 'zindan-blockout.blend'))

glb = os.path.join(CIKTI, 'zindan-blockout.glb')
for o in bpy.data.objects: o.select_set(any(o.name in k.objects for k in (K_ZEMIN, K_DUVAR, K_ESYA)))
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_yup=True, export_extras=True, export_apply=True,
                          export_animations=False, export_texcoords=False, export_cameras=False, export_lights=False)
ucgen = 0
for o in bpy.data.objects:
    if o.select_get() and o.type == 'MESH': o.data.calc_loop_triangles(); ucgen += len(o.data.loop_triangles)
print('ZINDAN: nesne %d, ucgen %d, glb %d bayt, acik altigen %d, zemin %d, duvar %d' % (sum(o.select_get() for o in bpy.data.objects), ucgen, os.path.getsize(glb), len(acik), len(ZEMIN), len(DUVAR)))

if FOTO:
    # Oyun kameralarında sitenin yapacağı gibi yakındaki dış duvar alçalır; kayıtlı .blend değişmez
    def ciz(ad, alcak=(), cizgi=True):
        for o in duvar_nesne.values(): o.scale.z = 0.23 if o['yon'] in alcak else 1
        K_ALTIGEN.hide_render = not cizgi
        sahne.camera = KAM[ad]; sahne.render.filepath = os.path.join(CIKTI, 'onizleme-%s.png' % ad); bpy.ops.render.render(write_still=True)
    ciz('ustten'); ciz('oyun', ('guney',)); ciz('oyun-ters', ('kuzey',)); ciz('goz', cizgi=False)
