# -*- coding: utf-8 -*-
"""ORMAN: 3D savaş alanı yeri (R8 2. iş, 4. adım; 2027-01-01'de bitkileri baştan). Ormandan geçen kervan yolu, pusu yeri.
Çalıştırma: python araclar/agir.py blender araclar/orman_blockout_blender.py        sonra yer_isle_blender.py -- orman, savas_doku.py, yerler_yaz.py
Ölçü: node araclar/test/yer_olc.js orman        Ortak parçalar ve HARITA'nın kuralı: araclar/yer_parca.py · bitkiler: araclar/bitki_parca.py
Üç çıktı: orman-blockout.glb (zemin, kaya, araba, köprü) · orman-bitki.glb (bütün bitkiler; kalıp bir kez, yerleri ayrı) · savas-doku/orman-boya.npy (zeminin rengi)

Yerleşim (oyuncular batıda, düşmanlar doğuda; başlangıçta yalnızca yoldaki iri düşman görünür, öbürleri çalı ve kaya arkasında):
  • Orta: yol ve köprü. En kısa yol, ama siperi yalnızca devrik araba. Boydan boya uzun görüş: okçunun hattı.
  • Güney: kayalık. Kaya, kütük, devrik gövde; siperden sipere gidilir, dere köprüsüz geçilir.
  • Kuzey: çalılık. En uzun yol; çalılar görüşü keser, düşmanın yanına çıkar. Dere başında kovuklu ulu çınar: uzaktan görünen tek dev, yön bulduran yer.
  • Yolun iki ucu da devrilmiş ağaçla kapalı (kervan kapana kısılmış). Kuzeybatı ve güneybatı köşeleri büyücünün çekileceği yer.
  • Çevre: haritanın dışında orman sürer ve sise karışır (oynanmaz; kameraya bakan yanı site siler)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
import yer_parca as P, bitki_parca as B

# A ulu çınar (üç altıgen) · T kalın ağaç · t ince ağaç · K iri kaya · k küçük kaya · Y devrik gövde · W araba · C dökülen yük · u kesik kütük (geçilmez)
# c çalı (zor, görüşü keser) · ~ dere (zor) · B köprü (düz)        Derenin harfleri aşağıdaki dere() eğrisine uymalı
HARITA = '''
_ _ # # # # # # # # # # # # # # # # _ _
 _ # # . . c . . # . ~ ~ A A k . . # # _
_ # . . c c . T . . ~ ~ . A . c c . # _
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
ESYA = {'A': ('ulu-cinar', 9, True, False), 'T': ('agac', 5, True, False), 't': ('ince-agac', 2, True, False), 'K': ('kaya', 5, True, False), 'k': ('kucuk-kaya', 2, True, False),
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
YOL = [(-40, 7.5), (-29.5, 5.6), (-19, 4.0), (-15.8, 3.4), (-11, 2.7), (-7, 1.15), (-3, 0.2), (0.5, 0.5), (3.4, 0.6), (6.5, 0.5), (9.5, -0.2), (12, -0.9), (16.4, -1.3), (19.5, -1.5), (29.5, -2.6), (40, -3.5)]
def yol(x):                                                            # Catmull-Rom
    i = next(i for i in range(1, len(YOL) - 2) if x <= YOL[i + 1][0]); a, b, c, d = YOL[i - 1:i + 3]; h = c[0] - b[0]; t = (x - b[0]) / h
    m0, m1 = (c[1] - a[1]) / (c[0] - a[0]) * h, (d[1] - b[1]) / (d[0] - b[0]) * h
    return (2 * t ** 3 - 3 * t ** 2 + 1) * b[1] + (t ** 3 - 2 * t ** 2 + t) * m0 + (3 * t ** 2 - 2 * t ** 3) * c[1] + (t ** 3 - t ** 2) * m1
YUK = (0, 1, 0); BX0, BX1 = -15.6, 16.2; UX, UZ = 29, 21                # oynanan düzlük; çevredeki ormanın sonu
def dis(x, z): return np.hypot(np.maximum(0, np.maximum(BX0 - x, x - BX1)), np.maximum(0, abs(z) - GUN))      # düzlüğün ne kadar dışında
def tepe(x, z):
    """Çevredeki orman zemininin yüksekliği: dere ve yol alçakta kalır"""
    d = float(dis(x, z)); xs = x; a = min(1, max(0, (abs(x - dere(z)) - 1.5) / 3)); b = min(1, max(0, (abs(z - yol(xs)) - 1.5) / 3))
    return float(B.yum(d / 7)) * (0.35 + 1.5 * float(B.gurultu(np.array([x * 0.16, 0, z * 0.16]), 3))) * a * b
def zemin():
    cim, su, top, uzak = P.Kutle(), P.Kutle(), P.Kutle(), P.Kutle(); n = 44; Z = [KUZ + (GUN - KUZ) * i / n for i in range(n + 1)]; D0, D1 = [-19 + (KUZ + 19) * i / 10 for i in range(10)], [GUN + (19 - GUN) * i / 10 for i in range(1, 11)]
    def serit(k, f, g, m, y0=0.0, y1=0.0, Z=Z):
        for a, b in zip(Z, Z[1:]): k.yuz([(f(a), y0, a), (g(a), y1, a), (g(b), y1, b), (f(b), y0, b)], m, YUK)
    lip = lambda yan: (lambda z: kiyi(z, yan, 0.42 + 0.1 * math.sin(z * 1.9 + yan * 2)))
    serit(cim, lambda z: BX0, lip(-1), P.M_CIM); serit(cim, lip(1), lambda z: BX1, P.M_CIM); H = D0 + Z + D1
    for yan in (-1, 1):
        serit(top, lip(yan), lambda z: kiyi(z, yan, 0.2), P.M_TOPRAK, Z=H); serit(top, lambda z: kiyi(z, yan, 0.2), lambda z: kiyi(z, yan), P.M_TOPRAK, 0, SU_Y, H)
    serit(su, lambda z: kiyi(z, -1), lambda z: kiyi(z, 1), P.M_SU, SU_Y, SU_Y, H)
    cim.nesne('Zemin_Cim', P.K_ZEMIN); top.nesne('Zemin_Toprak', P.K_ZEMIN); su.nesne('Dere_Suyu', P.K_ZEMIN, k='dere')
    def izgara(x0, x1, Z, n):                                          # x0, x1: z'nin işlevi
        N = [[(x0(z) + (x1(z) - x0(z)) * i / n, z) for i in range(n + 1)] for z in Z]; N = [[(x, tepe(x, z), z) for x, z in s_] for s_ in N]
        for a, b in zip(N, N[1:]):
            for i in range(n): uzak.yuz([a[i], a[i + 1], b[i + 1]], M_UZAK, YUK); uzak.yuz([a[i], b[i + 1], b[i]], M_UZAK, YUK)
    ara = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]; sb = lambda v: (lambda z: v)
    for Zk in ([-UZ] + D0 + [KUZ], [GUN] + D1 + [UZ]):      # dere kıyısıyla aynı dilimler: arada çatlak kalmasın
        izgara(sb(-UX), lip(-1), Zk, 28); izgara(lip(1), sb(UX), Zk, 24)
    izgara(sb(-UX), sb(BX0), ara(KUZ, GUN, 18), 12); izgara(sb(BX1), sb(UX), ara(KUZ, GUN, 18), 11); uzak.nesne('Uzak_Zemin', P.K_ZEMIN)
M_UZAK = P.malzeme('ZB_Cim_Uzak', (0.24, 0.30, 0.17)); M_YOSUN = P.malzeme('ZB_Yosun', (0.24, 0.30, 0.17))

# ───────── Zeminin boyası: çimen, yaprak döküntüsü, yosun, yol ve tekerlek izi tek resimde (alfa: toprağın payı) ─────────
def boya(agac):
    """agac: [(x, z, yarıçap)]; altları yaprak döküntüsüyle kahverengileşir"""
    k = 18; X, Z = np.meshgrid(-UX + (np.arange(2 * UX * k) + .5) / k, -UZ + (np.arange(2 * UZ * k) + .5) / k); S = np.stack([X, 0 * X, Z], -1); g = lambda f, t: B.gurultu(S * f, t); ak = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    def kat(c, h, w): return c + (ak(h) - c) * np.clip(w, 0, 1)[..., None]
    n1, n2, n3 = g(.28, 1), g(.9, 2), g(3.2, 4); c = np.broadcast_to(ak('#717a4b'), X.shape + (3,)).copy(); c = kat(c, '#8d8752', B.yum((n1 * .7 + n2 * .3 - .5) * 4) * .7); c = kat(c, '#566a38', B.yum((.47 - n1 * .6 - n2 * .4) * 5) * .8); u = dis(X, Z); c = kat(c, '#56603a', u / 4 * .7)
    golge = np.zeros(X.shape)
    for x, z, q in agac: golge = np.maximum(golge, 1 - np.hypot(X - x, Z - z) / (q * 1.25))
    c = kat(c, '#6b5537', B.yum(golge * 1.5 + (n2 - .5) * .9 + (n3 - .5) * .5) * .72)
    zd = np.arange(-UZ, UZ + .01, .05); dx = np.abs(X - np.interp(Z, zd, [dere(q) for q in zd])); c = kat(c, '#475430', B.yum((2.7 - dx + (n2 - .5)) / 1.1) * .75); c = kat(c, '#5b4c38', B.yum((1.5 - dx + (n3 - .5) * .4) / .3))
    xd = np.arange(-UX, UX + .01, .05); yz = np.interp(X, xd, [yol(q) for q in xd]); v = Z - yz; w = 1.18 + (n2 - .5) * .55 + (n3 - .5) * .35; pay = B.yum((w - np.abs(v)) / .32 + .5); ot_ = B.yum((n1 * .5 + n2 * .6 - .5) * 5) * B.yum(1 - np.abs(v) / .3) * .85
    yc = np.broadcast_to(ak('#84705300'[:7]), c.shape).copy(); yc = kat(yc, '#65543f', B.yum(1 - np.abs(np.abs(v) - .56 - (n1 - .5) * .1) / .2) * .8); yc = kat(yc, '#96825f', B.yum((n2 - .55) * 4) * .5); pay = pay * (1 - ot_); c = c + (yc - c) * pay[..., None]; c *= (.93 + .14 * n3)[..., None]
    np.save(os.path.join(P.KOK, '3d', 'savas-doku', 'orman-boya.npy'), (np.clip(np.dstack([c, .4 + .6 * pay]), 0, 1) * 255 + .5).astype('u1'))

# ───────── Kaya kurucusu ─────────
def kabuk(k, nokta, m, yosun=None):
    """Noktaları saran köşeli kabuk (kaya). yosun: bu yükseklikten yukarıdaki düz yüzler yeşil."""
    v = [k.bm.verts.new(k.M @ Vector((x, -z, y))) for x, y, z in nokta]; r = bmesh.ops.convex_hull(k.bm, input=v)
    atik = [g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert) and not g.link_faces]
    if atik: bmesh.ops.delete(k.bm, geom=list(set(atik)), context='VERTS')
    yuz = list({f for f in r['geom'] if isinstance(f, bmesh.types.BMFace)}); k._boya(yuz, m)
    if yosun is not None:
        for f in yuz: f.normal_update()
        k._boya([f for f in yuz if abs(f.normal.z) > 0.78 and f.calc_center_median().z > yosun], M_YOSUN)
def kaya(k, x, z, r, h, n=9, yosun=True, y=-0.05):
    d = zar.uniform(0, 6.28); p = []
    for q, t in ((0.94, 0), (1.0, 0.35), (0.9, 0.74), (0.58, 1.0)):
        m = n if t < 0.7 else n - 3
        for i in range(m): a = d + t + 2 * math.pi * (i + zar.uniform(-0.25, 0.25)) / m; s = r * q * zar.uniform(0.78, 1.0); p.append((x + s * math.cos(a), y + (h - y) * t * zar.uniform(0.86, 1.0), z + s * math.sin(a)))
    kabuk(k, p, P.M_KAYA, h * 0.55 if yosun else None)
# ───────── Kayalar ─────────
def kayalar():
    S = []
    for i in range(2):                                                 # iri kaya: bir büyük, iki küçük
        k = P.Kutle(); kaya(k, -0.08, -0.06, 0.66, 1.5 - 0.12 * i, 10); kaya(k, 0.42, 0.3, 0.3, 0.6, 7); kaya(k, -0.3, 0.45, 0.24, 0.42, 7); S.append(k.ag('Sablon_Kaya_%d' % i))
    for i, h in enumerate(yerler('kaya'), 1): KY('Kaya_Iri_%d' % i, S[i % 2], P.K_ESYA, yer(h), zar.uniform(0, 360), **oz(h))
    S = []
    for i in range(2):
        k = P.Kutle(); kaya(k, -0.2, -0.1, 0.48, 0.95, 8); kaya(k, 0.36, 0.05, 0.34, 0.68, 7); kaya(k, 0.02, 0.44, 0.27, 0.46, 7); S.append(k.ag('Sablon_Kucuk_Kaya_%d' % i))
    for i, h in enumerate(yerler('kucuk-kaya'), 1): KY('Kaya_Kucuk_%d' % i, S[i % 2], P.K_ESYA, yer(h), zar.uniform(0, 360), **oz(h))
# ───────── Bitkiler: yalnızca yerleri yazılır, biçimleri bitki_parca.py'de ─────────
BITKI = []; BOYA = []; CINAR_Y = None
def bitki(ad, x, z, aci=None, ol=1.0, y=0.0, **ek): BITKI.append((ad, (x, y, z), zar.uniform(0, 360) if aci is None else aci, ol, ek))
TUR = {(7, 2): 'karacam-1', (13, 3): 'mese-1', (8, 5): 'karacam-2', (4, 7): 'mese-2', (5, 12): 'kayin', (15, 12): 'kuru', (12, 4): 'hus-1', (3, 5): 'ladin-1', (10, 11): 'hus-2'}
TAC = {'ulu-cinar': 3.6, 'mese': 1.7, 'kayin': 1.4, 'karacam': 1.5, 'ladin': 1.1, 'hus': 1.0, 'kuru': 0.6, 'u': 1.3}
def boyat(ad, x, z, ol=1.0): BOYA.append((x, z, TAC.get(ad.split('-')[0], TAC.get(ad, 1)) * ol))
def agaclar():
    global CINAR_Y
    n = [yer(h) for h in yerler('ulu-cinar')]; x, z = sum(a for a, _ in n) / 3, sum(b for _, b in n) / 3; CINAR_Y = (x, z); bitki('ulu-cinar', x, z, 0, yon='kuzey'); BOYA.append((x, z, 2.9))
    for h in yerler('agac') + yerler('ince-agac'): x, z = yer(h); bitki(TUR[h], x, z); boyat(TUR[h], x, z)
def calilar():
    for h in yerler('cali'):
        x, z = yer(h); q = B.gurultu(np.array([x * .35, 1, z * .35]), 8); bitki('ardic' if q > .66 else 'bogurtlen' if q < .36 else zar.choice(('findik-1', 'findik-2')), x, z, ol=zar.uniform(0.98, 1.1)); BOYA.append((x, z, 0.8))
def yat(ad, a, b):                                                     # kökü a'da, ucu b'de yatan gövde (x, z)
    bitki(ad, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0])))
def kutukler():
    for h in yerler('kutuk'): x, z = yer(h); bitki('kutuk', x, z); bitki('mantar', x + 0.5, z + 0.42)
    h = yerler('devrik-govde'); x0, z = yer(h[0]); x1, _ = yer(h[-1]); yat('devrik-kisa', (x0, z), (x1, z - 0.03)); bitki('mantar-ak', x1 - 0.2, z + 0.52)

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
    def agac(y, x, z, ol, uzak=False):                                 # batıda iğne yapraklı, derede kayın, doğuda meşe ağır basar
        if CINAR_Y and math.hypot(x - CINAR_Y[0], z - CINAR_Y[1]) < (3.4 if not uzak else 4.2): return
        a = (4, 3, 2, 1, 1) if x < -4 else (1, 1, 1, 5, 2) if abs(x - dere(z)) < 5 else (2, 1, 2, 2, 4); ad = zar.choices(('u-ladin-1', 'u-ladin-2', 'u-cam', 'u-kayin', 'u-mese'), a)[0]
        bitki(ad, x, z, ol=ol, y=tepe(x, z) - 0.04, yon=y, uzak=1 if uzak else 2)                       # uzak 1: gölgesiz, 2: haritanın kenarı; kamera o yandan bakınca ikisi de silinir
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
        if zar.random() < 0.3: kaya(k, x, z, 0.74, zar.uniform(1.3, 2.0), 9); agac(y, x + dx * 0.7 + dz * 0.25, z + dz * 0.7 + dx * 0.25, zar.uniform(0.75, 0.9)); bitki('egrelti-1', x - dx * 0.62 + dz * 0.5, z - dz * 0.62 + dx * 0.5, yon=y)
        else:
            agac(y, x + dx * 0.22, z + dz * 0.22, zar.uniform(0.78, 1.0))
            if zar.random() < 0.55: bitki(zar.choice(('findik-1', 'findik-2', 'bogurtlen', 'fidan-1', 'fidan-2', 'egrelti-1', 'egrelti-1')), x + dz * 0.72 + dx * 0.1, z + dx * 0.72 + dz * 0.1, ol=zar.uniform(0.7, 0.95), yon=y)
            if zar.random() < 0.5: q = zar.choice((-0.5, 0.5)); kaya(k, x - dx * 0.35 + dz * q, z - dz * 0.35 + dx * q, 0.26, zar.uniform(0.35, 0.6), 7)
    # Yolun iki ucu: devrilmiş ağaç
    yat('devrik', (-14.35, 4.3), (-13.7, 1.15)); yat('devrik', (14.85, -2.75), (14.8, 0.6))
    kaya(K['bati'], -14.6, 1.35, 0.6, 1.4, 9); kaya(K['dogu'], 15.2, 0.35, 0.6, 1.3, 9)
    for y, k in K.items(): k.nesne('Kenar_' + y.capitalize(), P.K_DUVAR, k='duvar', yon=y)
    ic.nesne('Kaya_Cikintilari', P.K_DUVAR, k='duvar')
    # Çevredeki orman: sise karışır. Dere ve yol açık kalır ki göz uzağa gitsin
    L = []
    for _ in range(9000):
        x, z = zar.uniform(-24.5, 25), zar.uniform(-18.5, 18.5); u = float(dis(x, z))
        if u < 1.2 or u > 7.6 or abs(x - dere(z)) < 2.3 or abs(z - yol(x)) < 2.2 or any((x - a) ** 2 + (z - b) ** 2 < 2.5 ** 2 for a, b in L): continue
        L.append((x, z)); ay, by = (x - (BX0 + BX1) / 2) / 15.9, z / GUN; agac(('dogu' if x > 0 else 'bati') if abs(ay) > abs(by) else ('guney' if z > 0 else 'kuzey'), x, z, zar.uniform(0.9, 1.3), True)

# ───────── Orman altı: eğrelti, ot, çiçek, mantar, döküntü, dere taşları (hepsi alçak, üzerinden geçilir) ─────────
def susler():
    dolu = set(P.ESYALAR) | P.DUVAR; acik = [yer(h) for h in P.ZEMIN if h not in dolu]; engel = [yer(h) for h, e in P.ESYALAR.items() if e['gecilmez'] and e['k'] not in ('araba', 'sandik', 'ulu-cinar')]
    def bos(x, z, yp=1.35, dp=1.5): return abs(z - yol(x)) > yp and abs(x - dere(z)) > dp
    for x, z in engel:                                                 # eğrelti ve ot, ağaç ve kaya diplerinde
        for _ in range(zar.choice((1, 2, 2, 3))):
            a = zar.uniform(0, 6.28); q = zar.uniform(0.62, 0.82); p, w = x + q * math.cos(a), z + q * math.sin(a)
            if bos(p, w): bitki(zar.choice(('egrelti-1', 'egrelti-2', 'egrelti-2', 'ot-1', 'ot-2')), p, w, ol=zar.uniform(0.75, 1.0))
    for a in (0.2, 1.9, 2.7, 3.6, 4.6, 5.5): bitki('egrelti-1', CINAR_Y[0] + 1.35 * math.cos(a), CINAR_Y[1] + 1.35 * math.sin(a), ol=zar.uniform(0.8, 1.05))
    for _ in range(900):                                               # ot: gürültünün yüksek olduğu yerde öbek öbek
        x, z = zar.uniform(BX0, BX1), zar.uniform(KUZ, GUN); g = float(B.gurultu(np.array([x * 0.45, 0, z * 0.45]), 12))
        if g > zar.uniform(0.42, 0.8) and bos(x, z, 1.25, 1.35): bitki(zar.choice(('ot-1', 'ot-1', 'ot-2', 'ot-3', 'ot-3')), x, z, ol=zar.uniform(0.7, 1.1))
    for ad, (x, z), n in (('cicek-ak', (-8.5, 5.6), 9), ('cicek-sari', (-3.4, -3.6), 8), ('cicek-mor', (8.6, 3.2), 9), ('cicek-ak', (6.2, -4.6), 7), ('cicek-sari', (-11.8, -3.0), 6), ('cicek-mor', (-5.5, -6.2), 6)):
        for _ in range(n): p, w = x + zar.gauss(0, 0.8), z + zar.gauss(0, 0.7); bos(p, w) and bitki(ad, p, w, ol=zar.uniform(0.8, 1.15))
    for x, z, q in BOYA:                                               # dökülmüş yapraklar
        if float(dis(x, z)) < 0.5 and q > 1.25:
            for _ in range(round(q * 3)): a = zar.uniform(0, 6.28); u = q * zar.uniform(0.5, 1.15); p, w = x + u * math.cos(a), z + u * math.sin(a); float(dis(p, w)) == 0 and abs(p - dere(w)) > 1.45 and bitki(zar.choice(('dokuntu-1', 'dokuntu-2')), p, w)
    for x, z in ((-9.2, 7.6), (1.2, -6.9), (9.4, -6.6), (11.2, 7.2)): bitki('mantar', x, z)
    for _ in range(620):                                               # çevredeki alçak bitkiler silinmez: kameraya bakan yan, ağaçları kalkınca çıplak kalmasın
        x, z = zar.uniform(-21, 22), zar.uniform(-16, 16); u = float(dis(x, z))
        if 0.3 < u < 5.5 and bos(x, z, 1.6, 1.8): bitki(zar.choices(('egrelti-1', 'egrelti-2', 'ot-1', 'ot-2', 'findik-2', 'bogurtlen', 'fidan-2', 'kutuk', 'dokuntu-1'), (9, 8, 14, 10, 2, 3, 1, .6, 4))[0], x, z, ol=zar.uniform(0.8, 1.2), y=tepe(x, z) - 0.01)
    k = P.Kutle(); z = -14.0
    while z < 14.2:
        for yan in (-1, 1):
            if not -1.1 < z < 2.4 and zar.random() < 0.7: kaya(k, kiyi(z, yan, zar.uniform(-0.25, 0.12)), z, zar.uniform(0.1, 0.2), zar.uniform(0.05, 0.14), 6, False, -0.1)
            if not -1.4 < z < 2.6 and zar.random() < 0.42: bitki(zar.choice(('ot-2', 'ot-2', 'egrelti-2')), kiyi(z, yan, zar.uniform(0.3, 0.55)), z, ol=zar.uniform(0.8, 1.25))
        z += 0.55
    k.nesne('Dere_Taslari', P.K_ESYA)

zemin(); agaclar(); kayalar(); calilar(); kutukler(); araba(); kopru(); kenar(); susler(); boya(BOYA)
KALIP = {ad: B.HEPSI[ad]() for ad in dict.fromkeys(b[0] for b in BITKI)}; GLB = os.path.join(P.CIKTI, 'orman-bitki.glb')
print('BITKI %d yerde %d kalip, ucgen ic %d, kenar %d, uzak %d, KB %d' % (len(BITKI), len(KALIP), *[sum(KALIP[b[0]].ucgen for b in BITKI if f(b[4])) for f in (lambda e: 'yon' not in e, lambda e: 'yon' in e and e.get('uzak') != 1, lambda e: e.get('uzak') == 1)], B.glb_yaz(GLB, KALIP, BITKI) // 1024))
P.FOTO = False                                                         # resmi sitenin kendi ışığında çekilir: araclar/test/yer_foto.ps1 orman
K_BITKI = P.koleksiyon('Bitkiler'); eski = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB)      # Blender'da görünsün ve gizlenme ölçülsün; dışa yazılmaz
for o in set(bpy.data.objects) - eski: [c.objects.unlink(o) for c in o.users_collection]; K_BITKI.objects.link(o)
P.bitir(goz=((-12.7, 2.5, 3.3), (2, 0.6, 0.2)), ogre=5)
