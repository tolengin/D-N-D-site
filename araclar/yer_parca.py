# -*- coding: utf-8 -*-
"""3D savaş alanının yer taslakları için ortak parçalar (R8 2. iş, 4. adım, 2027-01-01): sokak, mağara, orman.
Zindan taslağından (zindan_blockout_blender.py) çıkarıldı; o betik onaylı olduğu için kendi kopyasıyla duruyor.

Kullanım (araclar/<yer>_blockout_blender.py):
  import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
  import yer_parca as P
  P.kur('orman', 'Orman', HARITA, ESYA, ORTA)      # <yer>.json yazar, sahneyi boşaltır, P.ZEMIN / P.DUVAR / P.ESYALAR hazır
  k = P.Kutle(); k.kutu(...); k.nesne('Ad', P.K_ESYA, (x, z), k='kaya', altigen='1,2', siper=5)
  P.bitir()                                          # altıgen çizgileri, askerler, ışık, kamera, .blend, .glb, dört önizleme

HARITA: her harf bir altıgen; tek sayılı satırlar yarım altıgen sağda durur. _ yok · # duvar (görüşü ve yolu keser) · . boş ·
P oyuncu, D düşman başlangıcı · öbür harfler ESYA'da: harf: (k, siper 0/2/5/9, geçilmez, zor). ORTA: 0,0'a gelen (sütun, satır).
Site (x doğu, y yukarı, z güney) -> Blender (x, -z, y). 1 altıgen = 5 ft = 1,5 birim."""
import bpy, bmesh, math, os, json, random, sys
from mathutils import Vector, Matrix

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOTO = 'fotosuz' not in sys.argv
ORTA = (9, 7); CIKTI = YER = ''; V = {}; ZEMIN = []; ZS = set(); DUVAR = set(); ESYALAR = {}

# ───────── Altıgen hesabı (savas/altigen.js ile aynı) ─────────
EN = 1.5; SATIR = EN * math.sqrt(3) / 2; R = EN / math.sqrt(3); YARI = EN / 2; DUZ = R / 2    # DUZ: 0,433
def konum(q, r): return EN * (q + r / 2), SATIR * r                                              # site (x, z)
def qr(s, t):  r = t - ORTA[1]; return s - ORTA[0] - (r + 1) // 2, r                             # haritadan q, r
def st(id_):   q, r = map(int, id_.split(',')); return q + (r + 1) // 2 + ORTA[0], r + ORTA[1]   # geri
def sx(s, t): return konum(*qr(s, t))[0]
def sz(t): return SATIR * (t - ORTA[1])
def bant(s): x = EN * (s - ORTA[0]); return x - YARI, x      # kuzey-güney duvarının x aralığı (ORTA satırı tek sayılı olmalı)

# ───────── HARITA → <yer>.json, boş sahne ─────────
def kur(yer, ad, harita, esya, orta):
    global ORTA, CIKTI, YER, V, ZEMIN, ZS, DUVAR, ESYALAR
    ORTA, YER, CIKTI = orta, yer, os.path.join(KOK, '3d', yer); os.makedirs(CIKTI, exist_ok=True)
    V = {'k': yer, 'ad': ad, 'zemin': [], 'duvarlar': [], 'esyalar': [], 'baslangic': {'oyuncu': [], 'dusman': []}}
    satirlar = [l.split() for l in harita.strip('\n').split('\n')]
    assert len({len(l) for l in satirlar}) == 1, 'HARITA satirlari esit uzunlukta degil: %s' % [len(l) for l in satirlar]
    for t, l in enumerate(satirlar):
        for s, h in enumerate(l):
            if h == '_': continue
            id_ = '%d,%d' % qr(s, t); V['zemin'].append(id_)
            if h == '#': V['duvarlar'].append(id_)
            elif h == 'P': V['baslangic']['oyuncu'].append(id_)
            elif h == 'D': V['baslangic']['dusman'].append(id_)
            elif h in esya:
                k, siper, gecilmez, zor = esya[h]; V['esyalar'].append({'k': k, 'id': id_, 'siper': siper, 'gecilmez': gecilmez, 'zor': zor})
            else: assert h == '.', 'Bilinmeyen harf: ' + h
    with open(os.path.join(CIKTI, yer + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(V, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    ZEMIN = [st(i) for i in V['zemin']]; ZS = set(ZEMIN); DUVAR = {st(i) for i in V['duvarlar']}; ESYALAR = {st(e['id']): e for e in V['esyalar']}
    return V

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
M_AHSAP_K = malzeme('ZB_Ahsap_Koyu', (0.20, 0.13, 0.085)); AHSAPLAR = {M_AHSAP, M_AHSAP_K}      # damarı olan malzemeler
M_KOYU  = malzeme('ZB_Koyu',  (0.05, 0.05, 0.05))
M_DEMIR = malzeme('ZB_Demir', (0.14, 0.14, 0.15), puruz=0.6)
M_CUVAL = malzeme('ZB_Cuval', (0.55, 0.45, 0.30))
M_ALEV  = malzeme('ZB_Alev',  (1.0, 0.55, 0.2), isik=4.0)
M_MAVI  = malzeme('ZB_Oyuncu', (0.08, 0.22, 0.65)); M_KIRMIZI = malzeme('ZB_Dusman', (0.60, 0.07, 0.05))
M_CIM = malzeme('ZB_Cim', (0.24, 0.30, 0.17)); M_TOPRAK = malzeme('ZB_Toprak', (0.33, 0.26, 0.19)); M_KAYA = malzeme('ZB_Kaya', (0.40, 0.40, 0.42)); M_YAPRAK = malzeme('ZB_Yaprak', (0.16, 0.26, 0.14)); M_KABUK = malzeme('ZB_Kabuk', (0.24, 0.19, 0.15)); M_SIVA = malzeme('ZB_Siva', (0.62, 0.55, 0.45)); M_BEZ = malzeme('ZB_Bez', (0.50, 0.24, 0.18)); M_KIREMIT = malzeme('ZB_Kiremit', (0.48, 0.26, 0.17))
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
        if m in AHSAPLAR: self._damar(yuz, (self.M @ matris).col[boy].to_3d().normalized(), hucre)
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
        if m in AHSAPLAR: self._damar(yuz, (self.M.to_3x3() @ z).normalized(), tahta.randint(0, 5) if hucre is None else hucre)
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
def cizgiler(ad, liste, m, d0, d1, y):
    if not liste: return
    k = Kutle()
    for h in liste:
        a, b = altigen(*h, d0), altigen(*h, d1)
        for i in range(6): j = (i + 1) % 6; k.cokgen([a[i], a[j], b[j], b[i]], y, m)
    o = k.nesne(ad, K_ALTIGEN)
    for f in o.data.polygons:
        if f.normal.z < 0: f.flip()
def asker(ad, h, boy, taban, m):
    x, z = sx(*h), sz(h[1]); k = Kutle(); g = taban * 0.45; k.silindir(0, 0, taban, 0, 0.12, m, n=24).silindir(0, 0, g, 0.12 + g * 0.6, boy - g, m, n=16)
    for y, i in ((0.12 + g * 0.6, -1), (boy - g, 1)):
        v = bmesh.ops.create_uvsphere(k.bm, u_segments=16, v_segments=8, radius=g)['verts']
        k._ekle(v, Matrix.Translation((0, 0, y)) @ Matrix.Diagonal((1, 1, 0.6 if i < 0 else 1, 1)), m)
    k.nesne(ad, K_ASKER, (x, z))
def isik(ad, tur, yer, guc, renk=(1, 1, 1), **ek):
    d = bpy.data.lights.new(ad, tur); d.energy = guc; d.color = renk
    for k, v in ek.items(): setattr(d, k, v)
    o = bpy.data.objects.new(ad, d); o.location = (yer[0], -yer[2], yer[1]); K_ISIK.objects.link(o); return o
def bakar(o, hedef): o.rotation_euler = (Vector((hedef[0], -hedef[2], hedef[1])) - o.location).to_track_quat('-Z', 'Y').to_euler()
def kamera(ad, yer, hedef, mm=None, orto=None):
    d = bpy.data.cameras.new(ad); o = bpy.data.objects.new(ad, d); o.location = (yer[0], -yer[2], yer[1]); K_KAMERA.objects.link(o)
    d.clip_end = 200
    if orto: d.type = 'ORTHO'; d.ortho_scale = orto; o.rotation_euler = (0, 0, 0)
    else: d.lens = mm; bakar(o, hedef)
    return o

# ───────── Bitiş ─────────
def bitir(goz=None, ogre=0, mesale=(), kare=36):
    """goz: ((x, y, z), (bakılan x, y, z)) asker hizası kamerası · ogre: kaçıncı düşman ogre boyunda · mesale: ateşlerin (x, y, z) yerleri.
    Nesnede yon='kuzey' / 'guney' / 'dogu' / 'bati' varsa (köşede ikisi: 'kuzey bati') kamera o yandan bakınca alçalır, adı Cati ile başlayan ise kalkar (sitede de öyle)."""
    kapali = DUVAR | {h for h, e in ESYALAR.items() if e['gecilmez']}; acik = [h for h in ZEMIN if h not in kapali]
    bas_p, bas_d = [st(i) for i in V['baslangic']['oyuncu']], [st(i) for i in V['baslangic']['dusman']]
    cizgiler('Altigen_Acik', acik, M_CIZGI, 0.985, 0.955, 0.012); cizgiler('Altigen_Zor_Zemin', [h for h in acik if ESYALAR.get(h, {}).get('zor')], M_CZOR, 0.94, 0.88, 0.014)
    cizgiler('Altigen_Baslangic_Oyuncu', bas_p, M_CP, 0.94, 0.86, 0.014); cizgiler('Altigen_Baslangic_Dusman', bas_d, M_CD, 0.94, 0.86, 0.014)
    for i, h in enumerate(bas_p, 1): asker('Asker_Oyuncu_%d' % i, h, (1.75, 1.9, 1.7, 1.95, 1.8)[(i - 1) % 5], 0.6, M_MAVI)
    for i, h in enumerate(bas_d, 1): asker('Asker_Dusman_%d' % i, h, 2.6 if i == ogre else 1.8, 0.8 if i == ogre else 0.6, M_KIRMIZI)
    bakar(isik('Gunes_Ana', 'SUN', (-10, 20, 8), 2.0, (1, 0.97, 0.92), angle=0.15), (0, 0, 0)); bakar(isik('Gunes_Dolgu', 'SUN', (12, 14, -12), 0.7, (0.85, 0.92, 1), use_shadow=False), (0, 0, 0))
    for i, y in enumerate(mesale, 1): isik('Isik_Mesale_%d' % i, 'POINT', y, 35, (1, 0.62, 0.3), shadow_soft_size=0.15)
    dunya = bpy.data.worlds.new('Dunya'); sahne.world = dunya
    try: dunya.use_nodes = True
    except Exception: pass
    ar = dunya.node_tree.nodes.get('Background')
    if ar: ar.inputs[0].default_value = (0.30, 0.32, 0.35, 1); ar.inputs[1].default_value = 0.55
    gy, gh = goz or ((-13.2, 2.35, -0.2), (2, 0.5, -0.6))
    KAM = {'ustten': kamera('Kamera_Ustten', (0, 40, 0), None, orto=kare), 'oyun': kamera('Kamera_Oyun', (0, 24, 23), (0, 0, 1.2), 36),
           'oyun-ters': kamera('Kamera_Oyun_Ters', (0, 24, -23), (0, 0, -0.6), 36), 'goz': kamera('Kamera_Goz', gy, gh, 22)}
    sahne.camera = KAM['oyun']
    for motor in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sahne.render.engine = motor; break
        except TypeError: pass
    sahne.render.resolution_x, sahne.render.resolution_y = 1600, 900; sahne.render.image_settings.file_format = 'PNG'; sahne.view_settings.view_transform = 'Standard'
    try: sahne.eevee.taa_render_samples = 32
    except AttributeError: pass
    bpy.context.view_layer.update(); bpy.context.preferences.filepaths.save_version = 0
    for ekran in bpy.data.screens:
        for alan in ekran.areas:
            for u in alan.spaces:
                if u.type == 'VIEW_3D': u.shading.type = 'SOLID'; u.shading.color_type = 'MATERIAL'; u.shading.show_cavity = True
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CIKTI, YER + '-blockout.blend'))
    glb = os.path.join(CIKTI, YER + '-blockout.glb')
    for o in bpy.data.objects: o.select_set(any(o.name in k.objects for k in (K_ZEMIN, K_DUVAR, K_ESYA)))
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_yup=True, export_extras=True, export_apply=True,
                              export_animations=False, export_texcoords=True, export_cameras=False, export_lights=False)
    ucgen = 0
    for o in bpy.data.objects:
        if o.select_get() and o.type == 'MESH': o.data.calc_loop_triangles(); ucgen += len(o.data.loop_triangles)
    print('YER %s: nesne %d, ucgen %d, glb %d KB, acik altigen %d, duvar %d' % (YER, sum(o.select_get() for o in bpy.data.objects), ucgen, os.path.getsize(glb) // 1024, len(acik), len(DUVAR)))
    if not FOTO: return
    for ad, alcak in (('ustten', ''), ('oyun', 'guney'), ('oyun-ters', 'kuzey'), ('goz', '')):
        for o in list(K_DUVAR.objects) + list(K_ESYA.objects): yakin = bool(alcak) and alcak in str(o.get('yon', '')).split(); o.scale.z = 0.23 if yakin else 1; o.hide_render = yakin and o.name.startswith('Cati')
        K_ALTIGEN.hide_render = ad == 'goz'; sahne.camera = KAM[ad]; sahne.render.filepath = os.path.join(CIKTI, 'onizleme-%s.png' % ad); bpy.ops.render.render(write_still=True)
