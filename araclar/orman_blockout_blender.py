# -*- coding: utf-8 -*-
"""ORMAN: 3D savaş alanı yer taslağı (R8 2. iş, 4. adım, 2027-01-01). Çam ormanından geçen kervan yolu, pusu yeri.
Çalıştırma: python araclar/agir.py blender araclar/orman_blockout_blender.py        (sonuna "-- fotosuz": önizleme çizilmez)
Ölçü: node araclar/test/yer_olc.js orman        Ortak parçalar ve HARITA'nın kuralı: araclar/yer_parca.py

Yerleşim (oyuncular batıda, düşmanlar doğuda; başlangıçta yalnızca yoldaki iri düşman görünür, öbürleri çalı ve kaya arkasında):
  • Orta: yol ve köprü. En kısa yol, ama siperi yalnızca devrik araba. Boydan boya uzun görüş: okçunun hattı.
  • Güney: kayalık. Kaya, kütük, devrik gövde; siperden sipere gidilir, dere köprüsüz geçilir.
  • Kuzey: çalılık. En uzun yol; çalılar görüşü keser, düşmanın yanına çıkar.
  • Yolun iki ucu da devrilmiş ağaçla kapalı (kervan kapana kısılmış). Kuzeybatı ve güneybatı köşeleri büyücünün çekileceği yer."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import yer_parca as P

# T kalın ağaç · t ince ağaç · K iri kaya · k küçük kaya · Y devrik gövde · W araba · C dökülen yük · u kesik kütük (geçilmez)
# c çalı (zor, görüşü keser) · ~ dere (zor) · B köprü (düz)        Derenin harfleri aşağıdaki dere() eğrisine uymalı
HARITA = '''
_ _ # # # # # # # # # # # # # # # # _ _
 _ # # . . c . . # . ~ ~ . . k . . # # _
_ # . . c c . T . . ~ ~ . c . c c . # _
 # # . k . . c . . . ~ . . T . . c D . #
# . . . . . . c . . ~ . t . c . . . . #
 # . . t . # # . T . ~ . . . c D . k . #
# . . P . # . . . . . ~ . k . c D . . #
 # . P . T . . . . . . B . . . . . . . #
# . . P . . . W W . . . B . . . c D . #
 # . . . P . C . . . . . ~ . K . . . D #
# . P . u . . . . # . . ~ . . # # . D #
 # . . P k . K . . . t ~ . . . # D . u #
# # . . . T . . Y Y . ~ . k . T c D # #
 _ # . . . k . . . . ~ . . . . . . # # _
_ _ # # # # # # # # # # # # # # # # _ _
'''
ESYA = {'T': ('agac', 5, True, False), 't': ('ince-agac', 2, True, False), 'K': ('kaya', 5, True, False), 'k': ('kucuk-kaya', 2, True, False),
        'Y': ('devrik-govde', 2, True, False), 'W': ('araba', 2, True, False), 'C': ('sandik', 2, True, False), 'u': ('kutuk', 2, True, False),
        'c': ('cali', 9, False, True), '~': ('dere', 0, False, True), 'B': ('kopru', 0, False, False)}
P.kur('orman', 'Orman', HARITA, ESYA, (9, 7))
zar = random.Random(5); KY = P.koy
def yerler(ad): return sorted(h for h, e in P.ESYALAR.items() if e['k'] == ad)
def yer(h): return P.sx(*h), P.sz(h[1])
def oz(h): e = P.ESYALAR[h]; return dict(k=e['k'], altigen=e['id'], siper=e['siper'])

# ───────── Zemin: dere ve yol yumuşak eğriler, altıgene uymaz ─────────
SU_Y = -0.08; KUZ, GUN = -10.1, 10.1
def dere(z): return 2.6 + 1.5 * math.sin((z + 1) * 0.42)             # ortası
def kiyi(z, yan, pay=0.0): return dere(z) + yan * (0.9 + 0.07 * math.sin(z * 2.3 + yan) + pay)
def dogu(z): u = max(0, abs(z) - 5.6); return 16.0 - 3.6 * (u / 4.6) ** 1.6 + 0.08 * math.sin(z * 2.1)
def bati(z): u = max(0, abs(z) - 5.0); return -15.4 + 3.0 * (u / 5.2) ** 1.6 + 0.08 * math.sin(z * 1.7)
YOL = [(-19, 4.0), (-15.8, 3.4), (-11, 2.7), (-7, 1.15), (-3, 0.2), (0.5, 0.5), (3.4, 0.6), (6.5, 0.5), (9.5, -0.2), (12, -0.9), (16.4, -1.3), (19.5, -1.5)]
def yol(x):                                                            # Catmull-Rom
    i = next(i for i in range(1, len(YOL) - 2) if x <= YOL[i + 1][0]); a, b, c, d = YOL[i - 1:i + 3]; h = c[0] - b[0]; t = (x - b[0]) / h
    m0, m1 = (c[1] - a[1]) / (c[0] - a[0]) * h, (d[1] - b[1]) / (d[0] - b[0]) * h
    return (2 * t ** 3 - 3 * t ** 2 + 1) * b[1] + (t ** 3 - 2 * t ** 2 + t) * m0 + (3 * t ** 2 - 2 * t ** 3) * c[1] + (t ** 3 - t ** 2) * m1
YUK = (0, 1, 0)
def zemin():
    cim, su, top = P.Kutle(), P.Kutle(), P.Kutle(); n = 44; Z = [KUZ + (GUN - KUZ) * i / n for i in range(n + 1)]
    def serit(k, f, g, m, y0=0.0, y1=0.0):
        for a, b in zip(Z, Z[1:]): k.yuz([(f(a), y0, a), (g(a), y1, a), (g(b), y1, b), (f(b), y0, b)], m, YUK)
    lip = lambda yan: (lambda z: kiyi(z, yan, 0.42 + 0.1 * math.sin(z * 1.9 + yan * 2)))
    serit(cim, bati, lip(-1), P.M_CIM); serit(cim, lip(1), dogu, P.M_CIM)
    for yan in (-1, 1):
        serit(top, lip(yan), lambda z: kiyi(z, yan, 0.2), P.M_TOPRAK); serit(top, lambda z: kiyi(z, yan, 0.2), lambda z: kiyi(z, yan), P.M_TOPRAK, 0, SU_Y)
    serit(su, lambda z: kiyi(z, -1), lambda z: kiyi(z, 1), P.M_SU, SU_Y, SU_Y)
    for f, d in ((bati, -1), (dogu, 1)):                               # toprağın yan kesiti
        for a, b in zip(Z, Z[1:]): top.yuz([(f(a), 0, a), (f(b), 0, b), (f(b), -0.7, b), (f(a), -0.7, a)], P.M_TOPRAK, (d, 0, 0))
    for z, d in ((KUZ, -1), (GUN, 1)):
        X = [bati(z), kiyi(z, -1, 0.2), kiyi(z, -1), kiyi(z, 1), kiyi(z, 1, 0.2), dogu(z)]; ust = [0, 0, SU_Y, SU_Y, 0, 0]
        top.yuz([(x, y, z) for x, y in zip(X, ust)] + [(X[-1], -0.7, z), (X[0], -0.7, z)], P.M_TOPRAK, (0, 0, d))
    cim.nesne('Zemin_Cim', P.K_ZEMIN); top.nesne('Zemin_Toprak', P.K_ZEMIN); su.nesne('Dere_Suyu', P.K_ZEMIN, k='dere')
    # Yol: iki parça, köprüde kesilir; ortasında yer yer ot kalmış
    k = P.Kutle()
    def kenar(x, yan): return yol(x) + yan * (1.22 + 0.13 * math.sin(x * 1.3 + yan) + 0.05 * math.sin(x * 3.7 + yan * 2))
    def parca(a, b, uc_a, uc_b):
        X = [a + (b - a) * i / 40 for i in range(41)]
        def nokta(i, yan):
            z = kenar(X[i], yan); x = X[i]
            if i == 0: x = uc_a(z)
            if i == 40: x = uc_b(z)
            return x, 0.005, z
        for i in range(40): k.yuz([nokta(i, -1), nokta(i + 1, -1), nokta(i + 1, 1), nokta(i, 1)], P.M_TOPRAK, YUK)
    parca(bati(3.3) + 0.15, 1.35, bati, lambda z: kiyi(z, -1, 0.2)); parca(5.45, dogu(-1.3) - 0.15, lambda z: kiyi(z, 1, 0.2), dogu)
    for a, b in ((-13, -10.2), (-9.4, -6.4), (-1.0, 0.6), (6.3, 8.6), (9.5, 11.9), (12.5, 13.4)):
        n = max(4, round((b - a) / 0.35)); X = [a + (b - a) * i / n for i in range(n + 1)]; g = lambda x: 0.16 * math.sin(math.pi * (x - a) / (b - a)) ** 0.5 + 0.03 * math.sin(x * 5) if a < x < b else 0
        p = [(x, 0.008, yol(x) - g(x)) for x in X] + [(x, 0.008, yol(x) + g(x)) for x in X[-2:0:-1]]; k.yuz(p, P.M_CIM, YUK)
    k.nesne('Yol', P.K_ZEMIN)

# ───────── Kaya, yaprak, gövde kurucuları ─────────
def kabuk(k, nokta, m, yosun=None):
    """Noktaları saran köşeli kabuk (kaya). yosun: bu yükseklikten yukarıdaki düz yüzler yeşil."""
    v = [k.bm.verts.new(k.M @ Vector((x, -z, y))) for x, y, z in nokta]; r = bmesh.ops.convex_hull(k.bm, input=v)
    atik = [g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert) and not g.link_faces]
    if atik: bmesh.ops.delete(k.bm, geom=list(set(atik)), context='VERTS')
    yuz = list({f for f in r['geom'] if isinstance(f, bmesh.types.BMFace)}); k._boya(yuz, m)
    if yosun is not None:
        for f in yuz: f.normal_update()
        k._boya([f for f in yuz if abs(f.normal.z) > 0.78 and f.calc_center_median().z > yosun], P.M_CIM)
def kaya(k, x, z, r, h, n=9, yosun=True, y=-0.05):
    d = zar.uniform(0, 6.28); p = []
    for q, t in ((0.94, 0), (1.0, 0.35), (0.9, 0.74), (0.58, 1.0)):
        m = n if t < 0.7 else n - 3
        for i in range(m): a = d + t + 2 * math.pi * (i + zar.uniform(-0.25, 0.25)) / m; s = r * q * zar.uniform(0.78, 1.0); p.append((x + s * math.cos(a), y + (h - y) * t * zar.uniform(0.86, 1.0), z + s * math.sin(a)))
    kabuk(k, p, P.M_KAYA, h * 0.55 if yosun else None)
def cam(k, x, z, r, y0, y1, kat=3, n=8):
    """Çamın yaprağı: üst üste binen, etekleri dişli koniler."""
    boy = (y1 - y0) / (kat * 0.62 + 0.38)
    for i in range(kat):
        a0 = y0 + boy * 0.62 * i; q = r * (1 - 0.24 * i); d = zar.uniform(0, 1); et = []
        for j in range(2 * n): a = d + math.pi * j / n; s = q * (zar.uniform(0.92, 1.0) if j % 2 else 0.7); et.append((x + s * math.cos(a), a0 + (0 if j % 2 else 0.12), z + s * math.sin(a)))
        for j in range(2 * n):
            a, b = et[j], et[(j + 1) % (2 * n)]; o = d + math.pi * (j + 0.5) / n; yon = (math.cos(o), 0.5, math.sin(o))
            k.yuz([a, b, (x, a0 + boy, z)], P.M_YAPRAK, yon); k.yuz([a, b, (x, a0 + 0.3, z)], P.M_YAPRAK, (0, -1, 0))
def govde(k, r, h, kok, n=9):
    """Ağaç gövdesi: köke doğru açılır; kökleri kok yarıçapını aşmaz."""
    k.silindir(0, 0, r * 1.45, -0.05, 0.28, P.M_KABUK, r * 1.05, n).silindir(0, 0, r * 1.05, 0.28, h, P.M_KABUK, r * 0.72, n); d = zar.uniform(0, 6)
    for i in range(5):
        a = d + i * 1.257 + zar.uniform(-0.2, 0.2); c, s = math.cos(a), math.sin(a); u = kok * zar.uniform(0.86, 1); t = lambda q, y, w: (q * c - w * s, y, q * s + w * c)
        kabuk(k, [t(r * 0.7, 0.42, 0), t(r * 0.8, -0.05, r * 0.42), t(r * 0.8, -0.05, -r * 0.42), t(u, 0.04, 0.05), t(u, 0.04, -0.05), t(u, -0.05, 0)], P.M_KABUK)
def dal(k, a, yon, boy, r=0.05): k.cubuk(a, tuple(p + q * boy for p, q in zip(a, yon)), r, P.M_KABUK, 5)

# ───────── İç ağaçlar: gövde ve yaprak ayrı nesne (site yaprağı gizleyebilsin) ─────────
def agaclar():
    def sablon(ad, r, kok, yr, y0, y1, kat):
        g, y = P.Kutle(), P.Kutle(); govde(g, r, y0 + 0.35, kok)
        for h, a in ((1.9, 0.4), (2.35, 2.6), (2.75, 4.4)): dal(g, (r * 0.6 * math.cos(a), h, r * 0.6 * math.sin(a)), (math.cos(a), 0.25, math.sin(a)), 0.2 + r * 0.6, 0.045)
        cam(y, 0, 0, yr, y0, y1, kat); return g.ag('Sablon_Govde_' + ad), y.ag('Sablon_Yaprak_' + ad)
    KAL = [sablon('Kalin_1', 0.40, 0.74, 1.05, 3.1, 6.3, 3), sablon('Kalin_2', 0.44, 0.74, 0.98, 3.2, 6.9, 4)]
    INCE = [sablon('Ince_1', 0.23, 0.50, 0.74, 3.05, 5.5, 3), sablon('Ince_2', 0.20, 0.46, 0.68, 3.0, 5.0, 3)]
    for ad, ek, S in (('agac', 'Kalin', KAL), ('ince-agac', 'Ince', INCE)):
        for i, h in enumerate(yerler(ad), 1):
            g, y = S[i % 2]; a = zar.uniform(0, 360); o = oz(h); KY('Agac_%s_%d' % (ek, i), g, P.K_ESYA, yer(h), a, **o); KY('Yaprak_%s_%d' % (ek, i), y, P.K_ESYA, yer(h), a, k='yaprak', altigen=o['altigen'])

# ───────── Kayalar, çalılar, kütükler, devrik gövde ─────────
def kayalar():
    S = []
    for i in range(2):                                                 # iri kaya: bir büyük, iki küçük
        k = P.Kutle(); kaya(k, -0.08, -0.06, 0.66, 1.5 - 0.12 * i, 10); kaya(k, 0.42, 0.3, 0.3, 0.6, 7); kaya(k, -0.3, 0.45, 0.24, 0.42, 7); S.append(k.ag('Sablon_Kaya_%d' % i))
    for i, h in enumerate(yerler('kaya'), 1): KY('Kaya_Iri_%d' % i, S[i % 2], P.K_ESYA, yer(h), zar.uniform(0, 360), **oz(h))
    S = []
    for i in range(2):
        k = P.Kutle(); kaya(k, -0.2, -0.1, 0.48, 0.95, 8); kaya(k, 0.36, 0.05, 0.34, 0.68, 7); kaya(k, 0.02, 0.44, 0.27, 0.46, 7); S.append(k.ag('Sablon_Kucuk_Kaya_%d' % i))
    for i, h in enumerate(yerler('kucuk-kaya'), 1): KY('Kaya_Kucuk_%d' % i, S[i % 2], P.K_ESYA, yer(h), zar.uniform(0, 360), **oz(h))
def yumak(k, x, y, z, r, m):
    v = bmesh.ops.create_icosphere(k.bm, subdivisions=2, radius=1.0)['verts']
    for q in v: q.co *= zar.uniform(0.84, 1.08)
    k._ekle(v, Matrix.Translation((x, -z, y)) @ Matrix.Diagonal((r, r, r * 1.15, 1)), m)
def calilar():
    S = []
    for i in range(3):                                                 # ortası boş halka: içindeki asker yukarıdan görünsün
        k = P.Kutle(); d = zar.uniform(0, 6)
        for j in range(6): a = d + j * 1.047; r = zar.uniform(0.27, 0.34); q = 0.47; yumak(k, q * math.cos(a), zar.uniform(0.3, 0.42), q * math.sin(a), r, P.M_YAPRAK); yumak(k, q * math.cos(a + 0.5), zar.uniform(0.82, 0.95), q * math.sin(a + 0.5), r * 0.92, P.M_YAPRAK); yumak(k, q * math.cos(a), zar.uniform(1.3, 1.52), q * math.sin(a), r * 0.8, P.M_YAPRAK)
        S.append(k.ag('Sablon_Cali_%d' % i))
    for i, h in enumerate(yerler('cali'), 1): KY('Cali_%d' % i, S[i % 3], P.K_ESYA, yer(h), zar.uniform(0, 360), **oz(h))
def kutukler():
    k = P.Kutle(); govde(k, 0.42, 0.62, 0.74, 11); k.silindir(0, 0, 0.27, 0.6, 0.635, P.M_AHSAP, n=11); kabuk(k, [(0.1, 0.6, -0.26), (0.25, 0.6, -0.1), (0.2, 0.86, -0.22), (0.27, 0.6, -0.24)], P.M_AHSAP); ag = k.ag('Sablon_Kutuk')
    for i, h in enumerate(yerler('kutuk'), 1): KY('Kutuk_%d' % i, ag, P.K_ESYA, yer(h), 70 * i, **oz(h))
def yatik(k, a, b, r0, r1, dallar, n=10):
    """a'dan b'ye (x, z) yatan gövde: kökleri a ucunda, b ucu kırık."""
    A, B = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1])); u = (B - A).normalized(); y = Vector((-u.z, 0, u.x)); L = (B - A).length; hal = []
    for i in range(7):
        t = i / 6; r = r0 + (r1 - r0) * t; o = A + u * (L * t); hal.append([o + y * (r * math.cos(2 * math.pi * j / n)) + Vector((0, r * 0.92 + r * math.sin(2 * math.pi * j / n), 0)) for j in range(n)])
    for i in range(6):
        for j in range(n):
            o = 2 * math.pi * (j + 0.5) / n; d = y * math.cos(o) + Vector((0, math.sin(o), 0)); k.yuz([tuple(hal[i][j]), tuple(hal[i + 1][j]), tuple(hal[i + 1][(j + 1) % n]), tuple(hal[i][(j + 1) % n])], P.M_KABUK, tuple(d))
    k.yuz([tuple(p) for p in hal[-1]], P.M_AHSAP, tuple(u)); k.yuz([tuple(p) for p in hal[0]], P.M_KABUK, tuple(-u))
    for j in range(7):                                                 # sökülmüş kök tabağı
        o = 2 * math.pi * j / 7 + 0.3; d = y * math.cos(o) + Vector((0, math.sin(o), 0)); c = A + Vector((0, r0 * 0.92, 0)); q = r0 * (1.55 if d.y > -0.3 else 1.0); w = u.cross(d) * r0 * 0.36
        uc = c + d * q - u * 0.05; uc.y = max(uc.y, 0.03); kabuk(k, [tuple(c + d * r0 * 0.5 + w + u * 0.2), tuple(c + d * r0 * 0.5 - w + u * 0.2), tuple(c + d * r0 * 0.5 + w - u * 0.1), tuple(c + d * r0 * 0.5 - w - u * 0.1), tuple(uc + w * 0.3), tuple(uc - w * 0.3)], P.M_KABUK)
    for t, o, boy in dallar: r = r0 + (r1 - r0) * t; d = y * math.cos(o) + Vector((0, math.sin(o), 0)); c = A + u * (L * t) + Vector((0, r * 0.92, 0)) + d * r * 0.8; dal(k, tuple(c), tuple((d + u * 0.5).normalized()), boy, 0.06)
def devrik():
    h = yerler('devrik-govde'); x0, z = yer(h[0]); x1, _ = yer(h[-1]); k = P.Kutle(); m = (x0 + x1) / 2
    yatik(k, (x0 - m - 0.57, 0.005), (x1 - m + 0.68, -0.03), 0.46, 0.38, [(0.35, 1.2, 0.4), (0.6, 2.2, 0.3), (0.8, 1.4, 0.5)], 11)
    for x, s in ((-0.75, 0.3), (-0.1, 0.2), (0.62, 0.26)): kabuk(k, [(x + s * zar.uniform(0.8, 1.5) * math.cos(o), 0.8 - 0.03 * x - 0.55 * (s * math.sin(o)) ** 2 - 0.03, s * math.sin(o)) for o in [j * 0.785 for j in range(8)]] + [(x + 0.05, 0.89 - 0.04 * x, 0.02), (x - 0.1, 0.88 - 0.04 * x, -0.03)], P.M_CIM)      # yosun
    k.nesne('Devrik_Govde', P.K_ESYA, (m, z), k='devrik-govde', altigen=' '.join(P.ESYALAR[i]['id'] for i in h), siper=2)

# ───────── Kırık tekerlekli kervan arabası ve dökülen yükü ─────────
def tekerlek(k, r=0.4):
    """Ortası k.M'nin başlangıcında, düz duran (x-y düzleminde) tekerlek."""
    n = 14; h = [[(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), s) for i in range(n)] for q, s in ((r, -0.04), (r, 0.04), (r - 0.08, 0.04), (r - 0.08, -0.04))]
    for i in range(n):
        j = (i + 1) % n; o = 2 * math.pi * (i + 0.5) / n; c, s = math.cos(o), math.sin(o)
        for a, b, yon in ((0, 1, (c, s, 0)), (1, 2, (0, 0, 1)), (2, 3, (-c, -s, 0)), (3, 0, (0, 0, -1))): k.yuz([h[a][i], h[a][j], h[b][j], h[b][i]], P.M_AHSAP, yon, 2, [(0, 0), (0, 0.2), (1, 0.2), (1, 0)])
    for i in range(6): o = math.pi * i / 3; k.cubuk((0, 0, 0), ((r - 0.06) * math.cos(o), (r - 0.06) * math.sin(o), 0), 0.025, P.M_AHSAP, 5)
    k.cubuk((0, 0, -0.08), (0, 0, 0.08), 0.075, P.M_DEMIR, 8)
def araba():
    h = yerler('araba'); x0, z = yer(h[0]); x1, _ = yer(h[-1]); m = (x0 + x1) / 2; k = P.Kutle(); ty = 0.56
    for x, zz in ((-0.72, -0.56), (-0.72, 0.56), (0.72, -0.56)): k.yerles(x, zz, 0.4); tekerlek(k)
    k.yerles(-0.72, 0, 0.4).cubuk((0, 0, -0.52), (0, 0, 0.52), 0.045, P.M_AHSAP, 6)
    egik = Matrix.Rotation(math.radians(9), 4, 'X') @ Matrix.Rotation(math.radians(7), 4, 'Y')      # güneydoğu köşesi çökük: tekerlek orada kırık
    k.yerles(0, 0, ty, ek=egik); X, Z = 1.12, 0.46
    k.kutu(-X, X, -Z, Z, -0.05, 0.03, P.M_AHSAP)
    for s in (-1, 1): k.kutu(-X, X, s * Z - 0.03, s * Z + 0.03, 0.03, 0.4, P.M_AHSAP); k.kutu(s * X - 0.03, s * X + 0.03, -Z, Z, 0.03, 0.4 if s < 0 else 0.22, P.M_AHSAP); k.kutu(-X, X, s * 0.3 - 0.04, s * 0.3 + 0.04, -0.14, -0.05, P.M_AHSAP)
    k.cubuk((0.72, -0.1, -0.52), (0.72, -0.1, 0.56), 0.045, P.M_AHSAP, 6)
    for s in (-1, 1): k.cubuk((X, -0.06, s * 0.26), (X + 0.42, -0.16, s * 0.2), 0.035, P.M_AHSAP, 6)       # kopmuş oklar
    n = 9; xs = [-X + 0.04, -0.62, -0.1, 0.36]; hal = [[(x, 0.38 + (0.72 + (0.03 if i % 2 == 0 else -0.03)) * math.sin(math.pi * j / n), -(Z + 0.05) * math.cos(math.pi * j / n)) for j in range(n + 1)] for i, x in enumerate(xs)]
    for i in range(3):                                                 # yırtık branda: arabanın gerisini örter
        for j in range(n):
            o = math.pi * (j + 0.5) / n; k.yuz([hal[i][j], hal[i + 1][j], hal[i + 1][j + 1], hal[i][j + 1]], P.M_BEZ, (0, math.sin(o), -math.cos(o)))
    for q, d in ((0, -1), (3, 1)): k.yuz([(p[0] - d * 0.03, p[1], p[2]) for p in hal[q]], P.M_KOYU, (d, 0, 0))
    k.kutu(0.5, 0.92, -0.3, 0.12, 0.03, 0.4, P.M_AHSAP, 8)
    k.nesne('Kervan_Arabasi', P.K_ESYA, (m, z), k='araba', altigen=' '.join(P.ESYALAR[i]['id'] for i in h), siper=2)
    k = P.Kutle(); k.yerles(0, 0, 0.05, ek=Matrix.Rotation(math.radians(-90), 4, 'X')); tekerlek(k); k.nesne('Kirik_Tekerlek', P.K_ESYA, (m + 1.95, z + 0.62), 20)      # yerde yatar, üzerinden geçilir
    for i, s in enumerate(yerler('sandik'), 1): KY('Dokulen_Yuk_%d' % i, P.m_sandik(1), P.K_ESYA, yer(s), -12, **oz(s))

# ───────── Köprü: derenin eğimine göre hafif çarpık ─────────
def kopru():
    k = P.Kutle(); Z0, Z1 = -0.80, 2.02; W0, W1 = 1.32, 4.62; kay = 0.76; n = 13; en = (W1 - W0) / n; L = math.hypot(kay, Z1 - Z0); a = math.atan2(kay, Z1 - Z0); orta = (Z0 + Z1) / 2
    for i in range(n): x = W0 + en * (i + 0.5) + kay / 2; e = en * math.cos(a) / 2 - 0.012; b = L / 2 - 0.05 - (0.05 if i % 3 == 1 else 0); k.kutu(x - e, x + e, orta - b, orta + b, -0.055, 0.007, P.M_AHSAP, math.degrees(a))
    for z, d in ((Z0, 0), (Z1, kay)):
        k.kutu(W0 + d - 0.05, W1 + d + 0.05, z - 0.06, z + 0.06, -0.12, 0.13, P.M_AHSAP)
        for x in (1.5, 4.5) if not d else (2.25, 5.25): k.kutu(x - 0.07, x + 0.07, z - 0.07, z + 0.07, -0.12, 0.72, P.M_AHSAP)
    k.nesne('Kopru', P.K_ESYA, k='kopru', altigen=' '.join(P.ESYALAR[i]['id'] for i in yerler('kopru')))

# ───────── Kenar: sık ağaç ve kaya duvarı; iç çıkıntılar yalnızca kaya ─────────
def kenar():
    K = {y: P.Kutle() for y in ('kuzey', 'guney', 'dogu', 'bati')}; ic = P.Kutle(); disari = {'kuzey': (0, -1), 'guney': (0, 1), 'dogu': (1, 0), 'bati': (-1, 0)}
    def agac(k, x, z, h, r):
        k.yerles(x, z); k.silindir(0, 0, 0.17, -0.05, 0.9, P.M_KABUK, 0.13, 6); cam(k, 0, 0, r, 0.5, h, 3, 6); k.yerles()
    acik = [yer(h) for h in P.ZEMIN if h not in P.DUVAR]
    def bos(x, z): return min(math.hypot(x - a, z - b) for a, b in acik)        # en yakın açık altıgenin ortasına uzaklık
    for h in sorted(P.DUVAR):
        s, t = h; x, z = yer(h)
        if t in (0, 14) or h in ((1, 1), (17, 1), (18, 1), (18, 2), (1, 2)) and t < 3 or h in ((1, 12), (18, 12), (1, 13), (17, 13), (18, 13)): y = 'kuzey' if t < 7 else 'guney'
        elif s <= 1: y = 'bati'
        elif s >= 18: y = 'dogu'
        else:                                                          # iç çıkıntı: askerden yüksek kaya, yanındakine bitişir
            kaya(ic, x, z, 0.74, zar.uniform(2.1, 2.5), 10); kaya(ic, x + 0.3, z + 0.42, 0.3, 0.7, 7)
            for a, b in ((1, 0), (0, 1), (-1, 1), (1, 1)):
                if (s + a, t + b) in P.DUVAR and 0 < t + b < 14: q, w = yer((s + a, t + b)); (abs(q - x) < 1.6 and math.hypot(q - x, w - z) < 1.6) and kaya(ic, (x + q) / 2, (z + w) / 2, 0.42, 1.95, 8)
            continue
        k = K[y]; dx, dz = disari[y]; u = abs(x - dere(z)) < 1.75 and t in (0, 14); yolda = h in ((0, 9), (0, 8), (19, 6), (19, 7))
        if u:                                                          # derenin girip çıktığı yer: suda kayalar
            kaya(k, x, z, 0.72, zar.uniform(1.1, 1.5), 9); kaya(k, x + 0.62, z + dz * 0.5, 0.42, 0.8, 7); continue
        if yolda: continue
        if zar.random() < 0.3: kaya(k, x, z, 0.74, zar.uniform(1.3, 2.0), 9); agac(k, x + dx * 0.55 + dz * 0.25, z + dz * 0.55 + dx * 0.25, zar.uniform(3.0, 3.7), 0.7)
        else:
            agac(k, x + dx * 0.12, z + dz * 0.12, zar.uniform(3.2, 4.0), 0.9)
            for yan in (-1, 1):
                a, b = x + dx * 0.5 + dz * yan * 0.62, z + dz * 0.5 + dx * yan * 0.62
                if bos(a, b) > 1.45: agac(k, a, b, zar.uniform(2.4, 3.4), 0.66)
            if zar.random() < 0.5: q = zar.choice((-0.5, 0.5)); kaya(k, x - dx * 0.35 + dz * q, z - dz * 0.35 + dx * q, 0.26, zar.uniform(0.35, 0.6), 7)
    # Yolun iki ucu: devrilmiş ağaç
    yatik(K['bati'], (-14.35, 4.3), (-13.7, 1.15), 0.42, 0.3, [(0.3, 1.3, 0.7), (0.5, 2.2, 0.8), (0.65, 0.9, 0.7), (0.85, 1.7, 0.9)]); yatik(K['dogu'], (14.85, -2.75), (14.8, 0.6), 0.42, 0.3, [(0.3, 1.3, 0.7), (0.5, 1.9, 0.6), (0.7, 0.9, 0.8), (0.88, 1.6, 0.5)])
    kaya(K['bati'], -14.6, 1.35, 0.6, 1.4, 9); kaya(K['dogu'], 15.2, 0.35, 0.6, 1.3, 9)
    for y, k in K.items(): k.nesne('Kenar_' + y.capitalize(), P.K_DUVAR, k='duvar', yon=y)
    ic.nesne('Kaya_Cikintilari', P.K_DUVAR, k='duvar')

# ───────── Küçük süsler: ot kümeleri, dere taşları (hepsi alçak, üzerinden geçilir) ─────────
def susler():
    k = P.Kutle(); dolu = set(P.ESYALAR) | P.DUVAR; acik = [h for h in P.ZEMIN if h not in dolu]
    for h in zar.sample(acik, 60):
        x, z = yer(h); x += zar.uniform(-0.6, 0.6); z += zar.uniform(-0.6, 0.6)
        if abs(z - yol(x)) < 1.6 or abs(x - dere(z)) < 1.7: continue
        for _ in range(5): a, b = x + zar.uniform(-0.16, 0.16), z + zar.uniform(-0.16, 0.16); k.silindir(a, b, 0.05, -0.01, zar.uniform(0.1, 0.2), P.M_YAPRAK, 0.005, 4)
    k.nesne('Otlar', P.K_ESYA); k = P.Kutle(); z = -8.6
    while z < 8.8:
        for yan in (-1, 1):
            if not -1.1 < z < 2.4 and zar.random() < 0.7: kaya(k, kiyi(z, yan, zar.uniform(-0.25, 0.12)), z, zar.uniform(0.1, 0.2), zar.uniform(0.05, 0.14), 6, False, -0.1)
        z += 0.55
    k.nesne('Dere_Taslari', P.K_ESYA)

zemin(); agaclar(); kayalar(); calilar(); kutukler(); devrik(); araba(); kopru(); kenar(); susler()
P.bitir(goz=((-12.7, 2.5, 3.3), (2, 0.6, 0.2)), ogre=5)
