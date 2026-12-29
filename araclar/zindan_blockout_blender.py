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
M_CUVAL = malzeme('ZB_Cuval', (0.55, 0.45, 0.30))
M_ALEV  = malzeme('ZB_Alev',  (1.0, 0.55, 0.2), isik=4.0)
M_MAVI  = malzeme('ZB_Oyuncu', (0.08, 0.22, 0.65)); M_KIRMIZI = malzeme('ZB_Dusman', (0.60, 0.07, 0.05))
M_CIZGI = malzeme('ZB_Cizgi', (0.75, 0.75, 0.75), isik=0.3); M_CZOR = malzeme('ZB_Cizgi_Zor', (0.95, 0.60, 0.10), isik=0.6)
M_CP = malzeme('ZB_Cizgi_Oyuncu', (0.20, 0.45, 1.0), isik=0.9); M_CD = malzeme('ZB_Cizgi_Dusman', (1.0, 0.15, 0.1), isik=0.9)

# ───────── Şekil kurucular: ölçüler SİTE yönünde (x doğu, z güney, y yukarı) verilir ─────────
TAHTA = 1.6; tahta = random.Random(11)          # TAHTA: ahşap dokusunun bir kopyası kaç birim (sahne.js DOKU ile aynı). Kendi zarı var: taşların yeri değişmesin
class Kutle:
    """Tek nesnede toplanan parçalar."""
    def __init__(self): self.bm = bmesh.new(); self.mat = []; self.uv = self.bm.loops.layers.uv.new('Doku'); self.M = Matrix(); self.sabit = set()
    def yerles(self, x=0, z=0, y=0, aci=0.0, ek=None):
        """Bundan sonra eklenen parçaların başlangıcı (ek: ayrıca döndüren matris)."""
        self.M = Matrix.Translation((x, -z, y)) @ Matrix.Rotation(math.radians(aci), 4, 'Z') @ (ek or Matrix()); return self
    def _boya(self, yuzler, m):
        if m not in self.mat: self.mat.append(m)
        for f in yuzler: f.material_index = self.mat.index(m)
    def _ekle(self, verts, matris, m, boy=2, hucre=None):
        """boy: tahtanın damarı parçanın hangi ekseninde (0, 1, 2) uzanır."""
        bmesh.ops.transform(self.bm, matrix=self.M @ matris, verts=verts); yuz = list(dict.fromkeys(f for v in verts for f in v.link_faces))
        self._boya(yuz, m)
        if m is M_AHSAP: self._damar(yuz, (self.M @ matris).col[boy].to_3d().normalized(), hucre)
    def _damar(self, yuzler, eksen, hucre=None):
        """Ahşap dokusu 8 dilimli (araclar/savas_doku.py): 0-5 ayrı tonda tahtalar, 6 kesit, 7 karanlık. Her yüz kendi dilimini alır, damar boyuna gider."""
        for f in yuzler:
            f.normal_update(); n = f.normal; kes = abs(n.dot(eksen)) > 0.75; yan = (n.orthogonal() if kes else n.cross(eksen)).normalized(); dik = yan.cross(n)
            u = [l.vert.co.dot(yan) for l in f.loops]; a, w = min(u), max(max(u) - min(u), 1e-6); say = 1 if kes else min(6, max(1, round(w / 0.24)))
            c = 6 if kes else hucre if hucre is not None and say == 1 else tahta.randint(0, 6 - say); ofs = tahta.random() * TAHTA
            for l, q in zip(f.loops, u):
                o = (q - a) / w; o = 0.42 + 0.16 * o if w < 0.025 else o
                l[self.uv].uv = ((c + o * say) / 8 * TAHTA + (0 if c else 1e-4), l.vert.co.dot(dik) + ofs)
    def yuz(self, noktalar, m, disari, hucre=None, uv=None):
        """Tek yüz (site x, y, z). disari: baktığı yön; uv: ahşapta her köşenin (dilim içi 0-1, boyuna) yeri."""
        f = self.bm.faces.new([self.bm.verts.new(self.M @ Vector((x, -z, y))) for x, y, z in noktalar]); f.normal_update()
        if f.normal.dot(self.M.to_3x3() @ Vector((disari[0], -disari[2], disari[1]))) < 0:
            f.normal_flip(); uv = uv and uv[:1] + uv[:0:-1]
        self._boya([f], m); self.sabit.add(f)
        if uv:
            for l, (a, b) in zip(f.loops, uv): l[self.uv].uv = ((hucre + a) / 8 * TAHTA + 1e-4, b)
        return f
    def kiris(self, a, b, en, kal, dis, m, pah=0.0, hucre=None, sirt=True, uc=True):
        """a'dan b'ye tahta: en (dis yönüne dik) x kalınlık; pah: uzun kenarları kırık. sirt / uc False: görünmeyen arka yüzü / uçları çizilmez."""
        A, B, D = [Vector((p[0], -p[2], p[1])) for p in (a, b, dis)]; z = (B - A).normalized(); y = (D - z * D.dot(z)).normalized(); x = y.cross(z); e, k, p = en / 2, kal / 2, pah
        kes = [(-e + p, -k), (e - p, -k), (e, -k + p), (e, k - p), (e - p, k), (-e + p, k), (-e, k - p), (-e, -k + p)] if p else [(-e, -k), (e, -k), (e, k), (-e, k)]
        h = [[self.bm.verts.new(self.M @ (q + x * i + y * j)) for i, j in kes] for q in (A, B)]; n = len(kes)
        yuz = [self.bm.faces.new((h[0][i], h[0][(i + 1) % n], h[1][(i + 1) % n], h[1][i])) for i in range(n) if sirt or i not in ((0, 1, 7) if p else (0,))] + ([self.bm.faces.new(h[0][::-1]), self.bm.faces.new(h[1])] if uc else [])
        self._boya(yuz, m); self.sabit |= set(yuz)
        if m is M_AHSAP: self._damar(yuz, (self.M.to_3x3() @ z).normalized(), tahta.randint(0, 5) if hucre is None else hucre)
        return self
    def kenar_tasi(self, noktalar, y, alt, m, pah=0.03):
        """Rıhtım taşı (site x, z; ilk iki köşesi su yanında): üst kenarları kırık, su yanındaki yüzü alt'a iner. Görünmeyen yüzleri yok."""
        ust = []
        for i in range(4):                                  # her kenar pah kadar içeri çekilir
            (ax, az), (bx, bz), (cx, cz) = noktalar[i - 1], noktalar[i], noktalar[(i + 1) % 4]; e = Vector((ax - bx, az - bz)).normalized(); f = Vector((cx - bx, cz - bz)).normalized(); w = (e + f) * pah / max(0.3, abs(e.x * f.y - e.y * f.x))
            ust.append((bx + w.x, bz + w.y))
        self.yuz([(x, y, z) for x, z in ust], m, (0, 1, 0))
        for i in range(4):
            a, b, c, e = noktalar[i], noktalar[(i + 1) % 4], ust[(i + 1) % 4], ust[i]; self.yuz([(a[0], y - pah, a[1]), (b[0], y - pah, b[1]), (c[0], y, c[1]), (e[0], y, e[1])], m, (0, 1, 0))
        a, b = noktalar[:2]; self.yuz([(a[0], y - pah, a[1]), (b[0], y - pah, b[1]), (b[0], alt, b[1]), (a[0], alt, a[1])], m, (a[0] - noktalar[3][0], 0, a[1] - noktalar[3][1]))
        return self
    def kutu(self, x0, x1, z0, z1, y0, y1, m, aci=0.0, yat=0.0):
        """aci: tepeden bakınca derece; yat: devrilme (derece)."""
        v = bmesh.ops.create_cube(self.bm, size=1.0)['verts']
        self._ekle(v, Matrix.Translation(((x0 + x1) / 2, -(z0 + z1) / 2, (y0 + y1) / 2)) @ Matrix.Rotation(math.radians(aci), 4, 'Z')
                   @ Matrix.Rotation(math.radians(yat), 4, 'X') @ Matrix.Diagonal((x1 - x0, z1 - z0, y1 - y0, 1)), m, max(range(3), key=(x1 - x0, z1 - z0, y1 - y0).__getitem__))
        return self
    def silindir(self, x, z, r, y0, y1, m, r_ust=None, n=16):
        v = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=n, radius1=r, radius2=r if r_ust is None else r_ust, depth=y1 - y0)['verts']
        self._ekle(v, Matrix.Translation((x, -z, (y0 + y1) / 2)), m); return self
    def cubuk(self, a, b, r, m, n=8, hucre=None):
        """a'dan b'ye (site x, y, z) yuvarlak çubuk."""
        A, B = Vector((a[0], -a[2], a[1])), Vector((b[0], -b[2], b[1])); d = B - A
        v = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=d.length)['verts']
        self._ekle(v, Matrix.Translation((A + B) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), m, hucre=hucre); return self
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
        bmesh.ops.recalc_face_normals(self.bm, faces=[f for f in self.bm.faces if f not in self.sabit])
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
    if parmak: k.kutu(d0, d1, z - 1.0, z + 1.0, 0, ay, M_KOYU).yay(d0, d1, z, 0, 1.0, ay, M_KOYU, dolu=True)
    else:
        for i in range(8):                              # düşey tahtalar, üstleri kemerin eğrisinde
            u = [-1 + 0.25 * (i + j / 2) for j in range(3)]; ust = [ay + math.sqrt(max(0, 1 - q * q)) for q in u]; c = (0, 3, 1, 4, 2, 5, 0, 3)[i]
            k.yuz([(yuz + 0.015 * ic, 0, z + u[0]), (yuz + 0.015 * ic, 0, z + u[2])] + [(yuz + 0.015 * ic, ust[j], z + u[j]) for j in (2, 1, 0)], M_AHSAP, (ic, 0, 0), c, [(0, 0), (1, 0), (1, ust[2]), (0.5, ust[1]), (0, ust[0])])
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
    k = Kutle(); k.kutu(x - 0.09, x + 0.09, z - 0.05, z + 0.05, 0.85, 1.2, M_DEMIR).cubuk((x, 1.0, z), (x, 1.32, z + d * 0.17), 0.04, M_AHSAP, hucre=5)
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

# ───────── Zemin: altıgenlerden; dış duvarın dış yüzünde düz kesilir ─────────
# Havuz: yan yana su altıgenleri tek parça, düz kenarlı bir teknedir. Kenarı komşu altıgende duran askerin tabanına (0,6) değmez.
# Suyun dibi ve basamağı modelde yok: derinliği sahne.js'teki su malzemesi kıyıya uzaklıktan çizer
SU_Y, SU_EN, RIHTIM, KOSE_PAH = -0.06, 0.65, 0.15, 0.2
def tekne(s0, s1, t, pay=0.0):
    x0, x1, z, e, p = sx(s0, t) - YARI - pay, sx(s1, t) + YARI + pay, sz(t), SU_EN + pay, KOSE_PAH + pay * (2 - math.sqrt(2))
    return [(x0 + p, z - e), (x1 - p, z - e), (x1, z - e + p), (x1, z + e - p), (x1 - p, z + e), (x0 + p, z + e), (x0, z + e - p), (x0, z - e + p)]
HAVUZ = []
for s, t in sorted((h for h, e in ESYALAR.items() if e['k'] == 'su'), key=lambda h: h[::-1]):
    if HAVUZ and HAVUZ[-1][2] == t and HAVUZ[-1][1] == s - 1: HAVUZ[-1][1] = s
    else: HAVUZ.append([s, s, t])
kz, ks, kr = Kutle(), Kutle(), Kutle()
for h in ZEMIN:
    s, t = h; p = altigen(s, t)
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
def yari(p, i):                                             # çokgenin i. kenarının iç yanı (saat yönünde çizili)
    (ax, az), (bx, bz) = p[i], p[(i + 1) % len(p)]; b = math.hypot(bx - ax, bz - az); return lambda x, z: ((bx - ax) * (z - az) - (bz - az) * (x - ax)) / b
def alani(p): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2 if len(p) > 2 else 0
for s0, s1, t in HAVUZ:                                     # zemin rıhtımın dışında kesilir
    dis = tekne(s0, s1, t, RIHTIM); ic = tekne(s0, s1, t)
    def icinde(f, l=range(8)):
        p = [(v.co.x, -v.co.y) for v in f.verts]
        for i in l: p = kirp(p, yari(dis, i))
        return alani(p)
    for i in range(8):
        f = [f for f in kz.bm.faces if icinde(f) > 1e-5]; a, b = dis[i], dis[(i + 1) % 8]
        bmesh.ops.bisect_plane(kz.bm, geom=f + list({e for q in f for e in q.edges}) + list({v for q in f for v in q.verts}), dist=1e-5, plane_co=(a[0], -a[1], 0), plane_no=(b[1] - a[1], b[0] - a[0], 0))
    bmesh.ops.delete(kz.bm, geom=[f for f in kz.bm.faces if icinde(f) > 1e-5], context='FACES')
    ks.cokgen(tekne(s0, s1, t, 0.02), SU_Y, M_SU)
    for i in range(8):                                      # rıhtım taşları: her kenar birkaç boy taş
        (ax, az), (bx, bz), (cx, cz), (dx, dz) = ic[i], ic[(i + 1) % 8], dis[(i + 1) % 8], dis[i]; n = max(1, round(math.hypot(bx - ax, bz - az) / 0.62))
        u = [0] + [(j + tahta.uniform(-0.16, 0.16)) / n for j in range(1, n)] + [1]
        for j in range(n):
            q = lambda p0, p1, w: (p0[0] + (p1[0] - p0[0]) * w, p0[1] + (p1[1] - p0[1]) * w)
            kr.kenar_tasi([q((ax, az), (bx, bz), u[j]), q((ax, az), (bx, bz), u[j + 1]), q((dx, dz), (cx, cz), u[j + 1]), q((dx, dz), (cx, cz), u[j])], 0.008 + tahta.uniform(-0.004, 0.002), -0.16, M_TAS)
kenar = [e for e in kz.bm.edges if len(e.link_faces) == 1]
yeni = bmesh.ops.extrude_edge_only(kz.bm, edges=kenar)['geom']
bmesh.ops.translate(kz.bm, vec=(0, 0, -0.4), verts=[g for g in yeni if isinstance(g, bmesh.types.BMVert)])
kz.nesne('Zemin_Tas', K_ZEMIN)
ks.nesne('Zemin_Su', K_ZEMIN, zor=True); kr.nesne('Havuz_Rihtimi', K_ZEMIN)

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
def dilim(*yasak):                                          # yanındakinden farklı tonda tahta
    return tahta.choice([c for c in range(6) if c not in yasak])
def varil(k, h=0.92, R_=0.32, n=14, kapak=True, dip=False):
    """Karnı şişkin fıçı: çıtalar, dört demir çember, içeri çökük kapak. Tabanı k.M'nin başlangıcında, boyu yukarı."""
    r = lambda t: R_ * (0.79 + 0.21 * (1 - (2 * t - 1) ** 2)); A = [2 * math.pi * i / n for i in range(n + 1)]; T = (0, 0.22, 0.5, 0.78, 1); kal = 0.032
    P = lambda q, y, a: (q * math.cos(a), y, q * math.sin(a)); once = ilk = None
    for i in range(n):
        a0, a1 = A[i], A[i + 1]; o = (a0 + a1) / 2; dis = (math.cos(o), 0, math.sin(o)); c = dilim(once, ilk if i == n - 1 else None); once = c; ilk = c if i == 0 else ilk; v = tahta.random() * TAHTA
        for t0, t1 in zip(T, T[1:]): k.yuz([P(r(t0), h * t0, a0), P(r(t1), h * t1, a0), P(r(t1), h * t1, a1), P(r(t0), h * t0, a1)], M_AHSAP, dis, c, [(0, v + h * t0), (0, v + h * t1), (1, v + h * t1), (1, v + h * t0)])
        for t0, t1, kk in ((0.04, 0.105, 0.013), (0.26, 0.32, 0.013), (0.68, 0.74, 0.013), (0.895, 0.96, 0.013)):
            pr = [(r(t0), t0), (r(t0) + kk, t0 + 0.012), (r(t1) + kk, t1 - 0.012), (r(t1), t1)]
            for (q0, s0), (q1, s1), y in list(zip(pr, pr[1:], (-1.2, 0, 1.2)))[0 if dip else 1:]: k.yuz([P(q0, h * s0, a0), P(q1, h * s1, a0), P(q1, h * s1, a1), P(q0, h * s0, a1)], M_DEMIR, (dis[0], y, dis[2]))
        for ust in ((True, False) if dip else (True,)):
            y0, yon, ic_ = (h, 1, h - (0.055 if kapak else 0.3)) if ust else (0, -1, 0.055); q, qi = r(1), r(1) - kal
            k.yuz([P(q, y0, a0), P(q, y0, a1), P(qi, y0, a1), P(qi, y0, a0)], M_AHSAP, (0, yon, 0), 2, [(0.3, 0), (0.7, 0), (0.7, 0.05), (0.3, 0.05)])
            k.yuz([P(qi, y0, a0), P(qi, y0, a1), P(qi, ic_, a1), P(qi, ic_, a0)], M_AHSAP, (-dis[0], 0, -dis[2]), 7, [(0.2, 0), (0.8, 0), (0.8, 0.1), (0.2, 0.1)])
    halka = [(P(r(1) - kal, 0, a)[0], P(r(1) - kal, 0, a)[2]) for a in A[:n]]
    if kapak: kapak_tahtasi(k, halka, h - 0.055, 1)
    else: k.yuz([(x, h - 0.3, z) for x, z in halka], M_KOYU, (0, 1, 0))
    if dip: kapak_tahtasi(k, halka, 0.055, -1)
def kapak_tahtasi(k, halka, y, yon, n=5):                   # yuvarlak kapak: yan yana tahtalar
    e = max(x for x, z in halka); once = None
    for i in range(n):
        a, b = -e + 2 * e * i / n, -e + 2 * e * (i + 1) / n; p = kirp(kirp(halka, lambda x, z: x - a), lambda x, z: b - x); once = c = dilim(once); v = tahta.random()
        k.yuz([(x, y, z) for x, z in p], M_AHSAP, (0, yon, 0), c, [((x - a) / (b - a), z + v) for x, z in p])
def cuval(k, r=0.21, h=0.5, n=12):
    """Ağzı bağlı çuval: dibe yayılmış gövde, boğaza doğru büzgüler, koyu ip, açılan ağız."""
    pr = [(0, 0.95, 0), (0.06, 1.1, 0), (0.22, 1.14, 0.02), (0.42, 1.0, 0.05), (0.58, 0.76, 0.1), (0.71, 0.42, 0.2), (0.77, 0.24, 0), (0.82, 0.24, 0), (0.9, 0.42, 0.16), (1.0, 0.5, 0.22), (0.88, 0.1, 0)]; eg, dg = tahta.uniform(-0.06, 0.06), tahta.uniform(0, 6.28)
    q = [[0.08 * math.sin(a * 2 + dg) + 0.05 * math.sin(a * 3 + dg * 2) + bz * (1 if i % 2 else -1) for i, a in ((i, 2 * math.pi * i / n) for i in range(n))] for _, _, bz in pr]
    N = lambda j, i: (r * pr[j][1] * (1 + q[j][i % n]) * math.cos(2 * math.pi * i / n) + eg * pr[j][0], h * (pr[j][0] + (0.02 * math.sin(i % n * 2.1 + dg) if j in (3, 4, 9) else 0)), r * 0.92 * pr[j][1] * (1 + q[j][i % n]) * math.sin(2 * math.pi * i / n))
    for j in range(len(pr) - 1):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; dy = (pr[j][1] - pr[j + 1][1]) * r; dr = h * (pr[j + 1][0] - pr[j][0]); k.yuz([N(j, i), N(j, i + 1), N(j + 1, i + 1), N(j + 1, i)], M_KOYU if j in (6, 9) else M_CUVAL, (math.cos(a) * dr, dy, math.sin(a) * dr))
def kasa(k, w, d, h, kapak=0.0, capraz=True):
    """Tahta sandık: çerçeve, içeri çökük aralıklı tahtalar, çapraz destek, demir köşe. kapak: aralık kapağın dönüklüğü (derece); None: açık."""
    b, p = 0.075, 0.012; X, Z = w / 2, d / 2; ust = h - 0.04; yer = k.M.copy()
    for sx_ in (-1, 1):
        for sz_ in (-1, 1): k.kiris((sx_ * (X - b / 2), 0, sz_ * (Z - b / 2)), (sx_ * (X - b / 2), ust, sz_ * (Z - b / 2)), b, b, (0, 0, 1), M_AHSAP, p, 4, uc=False)
    for L, D_, yon in ((X, Z, (0, 0, 1)), (X, Z, (0, 0, -1)), (Z, X, (1, 0, 0)), (Z, X, (-1, 0, 0))):
        nx, _, nz = yon; N = lambda u, y, q: (u * abs(nz) + nx * q, y, u * abs(nx) + nz * q); g = L - b
        for y in (b / 2, ust - b / 2): k.kiris(N(-g, y, D_ - b / 2 - 0.004), N(g, y, D_ - b / 2 - 0.004), b, b, yon, M_AHSAP, p, 2, sirt=False, uc=False)
        y0, y1 = b, ust - b; n = max(2, round((y1 - y0) / 0.15)); en = (y1 - y0) / n; once = None
        k.yuz([N(-g, y0, D_ - 0.05), N(g, y0, D_ - 0.05), N(g, y1, D_ - 0.05), N(-g, y1, D_ - 0.05)], M_KOYU, yon)
        for i in range(n):                                  # aralıklı tahtalar
            once = c = dilim(once, 4); v = tahta.random(); a0, a1 = y0 + en * i + 0.008, y0 + en * (i + 1) - 0.008
            k.yuz([N(-g, a0, D_ - 0.022), N(g, a0, D_ - 0.022), N(g, a1, D_ - 0.022), N(-g, a1, D_ - 0.022)], M_AHSAP, yon, c, [(0, v), (0, v + 2 * g), (1, v + 2 * g), (1, v)])
        if capraz: k.kiris(N(-g + 0.01, y0 + 0.015, D_ - 0.02), N(g - 0.01, y1 - 0.015, D_ - 0.02), 0.07, 0.024, yon, M_AHSAP, 0, 4, sirt=False, uc=False)
        for u in (-1, 1):                                   # demir köşebentler ve çivileri
            for y, i in ((0, 1), (ust, -1)):
                q = D_ + 0.004; e = 0.105; a, c = u * (L + 0.004), u * (L - e); k.yuz([N(a, y, q), N(c, y, q), N(c, y + i * e * 0.45, q), N(u * (L - e * 0.45), y + i * e, q), N(a, y + i * e, q)], M_DEMIR, yon)
    k.M = yer @ Matrix.Translation((0, 0, ust)); once = None
    if kapak is None: k.yuz([(-X + 0.05, -0.1, -Z + 0.05), (X - 0.05, -0.1, -Z + 0.05), (X - 0.05, -0.1, Z - 0.05), (-X + 0.05, -0.1, Z - 0.05)], M_KOYU, (0, 1, 0)); k.M = yer; return
    if kapak: k.yuz([(-X, -0.002, -Z), (X, -0.002, -Z), (X, -0.002, Z), (-X, -0.002, Z)], M_KOYU, (0, 1, 0)); k.M = k.M @ Matrix.Translation((0.05 * w, 0.04, 0)) @ Matrix.Rotation(math.radians(kapak), 4, 'Z')
    n = max(3, round(d / 0.16)); en = (d + 0.03) / n
    for i in range(n): once = c = dilim(once); z = -Z - 0.015 + en * (i + 0.5); k.kiris((-X - 0.015, 0.02, z), (X + 0.015, 0.02, z), en - 0.01, 0.04, (0, 1, 0), M_AHSAP, 0.008, c, sirt=False)
    for u in (-1, 1): k.kiris((u * X * 0.62, 0.048, -Z + 0.02), (u * X * 0.62, 0.048, Z - 0.02), 0.08, 0.024, (0, 1, 0), M_AHSAP, 0.006, 1, sirt=False)
    k.M = yer
def m_fici(tur):
    """tur 0: üç dik fıçı · 1: iki dik, biri yan yatmış · 2: biri açık, kapağı yanına dayalı"""
    k = Kutle(); yatik = Matrix.Rotation(math.radians(90), 4, 'Y')
    if tur == 1:
        varil(k.yerles(-0.36, -0.28, aci=17), 0.94, 0.31); varil(k.yerles(0.33, -0.31, aci=50), 0.86, 0.30); k.yerles(-0.42, 0.36, 0.295, ek=yatik); varil(k, 0.84, 0.29, dip=True)
        for u in (-0.2, 0.2): k.yerles(u, 0.36).kiris((0, 0.03, 0.13), (0, 0.03, 0.27), 0.07, 0.06, (0, 1, 0), M_AHSAP).kiris((0, 0.03, -0.27), (0, 0.03, -0.13), 0.07, 0.06, (0, 1, 0), M_AHSAP)
    else:
        for i, (h, r) in enumerate(((0.95, 0.325), (0.86, 0.30), (0.92, 0.32))):
            a = math.radians(120 * i + 20); varil(k.yerles(0.375 * math.cos(a), 0.375 * math.sin(a), aci=tahta.uniform(0, 360)), h, r, kapak=not (tur == 2 and i == 0))
        if tur == 2:                                        # yere bırakılmış kapak, açık fıçıya dayalı
            a = math.radians(-42); k.yerles(0.53 * math.cos(a), 0.53 * math.sin(a), 0.19, aci=42 + 90, ek=Matrix.Rotation(math.radians(66), 4, 'X')); q = [(0.2 * math.cos(2 * math.pi * j / 14), 0.2 * math.sin(2 * math.pi * j / 14)) for j in range(14)]
            kapak_tahtasi(k, q, 0.015, 1); kapak_tahtasi(k, q, -0.015, -1)
            for (x0, z0), (x1, z1) in zip(q, q[1:] + q[:1]): k.yuz([(x0, -0.015, z0), (x1, -0.015, z1), (x1, 0.015, z1), (x0, 0.015, z0)], M_AHSAP, (x0 + x1, 0, z0 + z1), 6, [(0, 0), (1, 0), (1, 0.03), (0, 0.03)])
    return k.ag('Sablon_Fici_%d' % tur)
def m_sandik(tur):
    """tur 0: yığın, üstteki aralık kapaklı · 1: iki sandık ve çuval · 2: açık sandık, çuval, küçük sandık"""
    k = Kutle()
    if tur == 0: kasa(k.yerles(-0.17, -0.04, aci=8), 0.84, 0.76, 0.7); kasa(k.yerles(0.5, 0.1, aci=-10), 0.38, 0.4, 0.4, capraz=False); kasa(k.yerles(-0.2, -0.02, 0.73, aci=-14), 0.52, 0.48, 0.36, 9)
    elif tur == 1: kasa(k.yerles(-0.29, -0.09, aci=4), 0.66, 0.66, 0.62); kasa(k.yerles(0.37, -0.2, aci=-5), 0.48, 0.48, 0.84); cuval(k.yerles(0.27, 0.36, aci=30), 0.22, 0.54); cuval(k.yerles(-0.3, -0.1, 0.645, aci=80), 0.2, 0.42)
    else: kasa(k.yerles(0, -0.21, aci=2), 0.94, 0.56, 0.56, -7); cuval(k.yerles(-0.3, 0.36, aci=10), 0.23, 0.56); kasa(k.yerles(0.3, 0.36, aci=12), 0.36, 0.34, 0.34, capraz=False)
    return k.ag('Sablon_Sandik_%d' % tur)
def m_kuyu():
    k = Kutle(); n = 12
    for i in range(n):                                              # bilezik: taş dilimleri
        a = 2 * math.pi * i / n; x, z = 0.58 * math.cos(a), 0.58 * math.sin(a)
        k.kutu(x - 0.13, x + 0.13, z - 0.16, z + 0.16, 0, 0.7, M_TAS, aci=-math.degrees(a))
    k.silindir(0, 0, 0.5, 0, 0.3, M_KOYU, n=12)
    for z in (-0.58, 0.58): k.kiris((0, 0.68, z), (0, 1.72, z), 0.12, 0.12, (1, 0, 0), M_AHSAP, 0.014, uc=False)
    return k.kiris((0, 1.77, -0.7), (0, 1.77, 0.7), 0.14, 0.14, (0, 1, 0), M_AHSAP, 0.016).cubuk((0, 1.7, 0), (0, 0.95, 0), 0.02, M_DEMIR, 6).silindir(0, 0, 0.13, 0.7, 0.95, M_AHSAP, r_ust=0.16, n=10).silindir(0, 0, 0.146, 0.76, 0.8, M_DEMIR, r_ust=0.151, n=10).silindir(0, 0, 0.162, 0.88, 0.92, M_DEMIR, r_ust=0.166, n=10).silindir(0, 0, 0.135, 0.9, 0.953, M_KOYU, n=10).ag('Sablon_Kuyu')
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
SABLON = {'sutun': m_sutun(), 'kirik-sutun': m_kirik(), 'fici': [m_fici(i) for i in range(3)], 'sandik': [m_sandik(i) for i in range(3)], 'kuyu': m_kuyu(), 'sedir': m_sedir(), 'makara': m_makara()}
AD = {'sutun': 'Sutun', 'kirik-sutun': 'Kirik_Sutun', 'devrik-sutun': 'Devrik_Sutun', 'alcak-duvar': 'Alcak_Duvar', 'fici': 'Ficilar',
      'sandik': 'Sandiklar', 'kuyu': 'Kuyu_Agzi', 'sedir': 'Tas_Sedir', 'makara': 'Zincir_Makarasi', 'moloz': 'Moloz', 'gecit': 'Tas_Gecit'}
# Haritadaki sırayla (hangisinden, dönüklüğü; None: zardan). Yatık fıçı, açık kapak ve çuval duvarın arkasına düşmesin diye elle döndürüldü
TUR = {'fici': [(0, None), (2, 240), (1, 0), (0, None), (2, 120), (1, 0)], 'sandik': [(1, 0), (2, 0), (0, None)]}
sayac = {}
def yeni_ad(k): sayac[k] = sayac.get(k, 0) + 1; return '%s_%d' % (AD[k], sayac[k])

for h, e in ESYALAR.items():
    s, t = h; x, z = sx(s, t), sz(t); k = e['k']; oz = {'k': k, 'altigen': e['id'], 'siper': e['siper']}
    if k in SABLON:
        # Üçlü fıçı 60 derecede, sandık 180 derecede döner: iç yarıçap içinde kaldığı için her açı sığar
        aci = {'fici': zar.choice((0, 60, 120, 180)), 'sandik': zar.choice((0, 180))}.get(k, 0); tur, don = TUR[k].pop(0) if k in TUR else (None, None)
        koy(yeni_ad(k), SABLON[k] if tur is None else SABLON[k][tur], K_ESYA, (x, z), aci if don is None else don, **oz)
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
                          export_animations=False, export_texcoords=True, export_cameras=False, export_lights=False)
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
