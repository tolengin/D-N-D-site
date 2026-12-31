# -*- coding: utf-8 -*-
"""
MAĞARA (HAYDUTLARIN İNİ) — BLOCKOUT (gri taslak)  (R8 2. iş, 4. adım, 2027-01-01)
Dokusuz kütleler; amaç yerleşim, oran ve oynanış. Ortak parçalar: yer_parca.py.

  python araclar/agir.py blender araclar/magara_blockout_blender.py              ("-- fotosuz": önizleme çizilmez)
  node araclar/test/yer_olc.js magara                                            (oynanış ölçüsü)

TEK KAYNAK: HARITA. 3d/magara/ içindeki her şey ondan üretilir, elle değiştirilmez.

Yerleşim (kuzey yukarıda; oyuncular batıda, düşmanlar doğuda):
  • Batı oyuğu: giriş tüneli ve oyuncular; ortasında dikit. Üç çıkışı var: kuzey, doğu (yarığa bakar), güney.
  • Orta: kuzeyden güneye yarık. Geçilmez ama görüşü ve oku kesmez: iki yakadan karşılıklı atış yeri.
  • Orta yol (en kısa, 13 adım): tek kişilik tahta köprü. Çıkışta kaya adası var; iki yanından kampa girilir.
  • Kuzey yolu (siperli): kuzey galerisi, geniş doğal taş köprü; iki yakasında dikit.
  • Güney yolu (dolanır, yandan vurur): sığ dere (zor zemin) yarığa dökülür; geçince kayalıktan kampın altına çıkar.
  • Doğu oyuğu: haydut kampı (sönmüş ateş, yatak, sandık, fıçı). Kaya adası kampı batıdan gizler.
"""
#  _ yok   # kaya duvar   . boş   P oyuncu   D düşman   u uçurum   B tahta köprü   N doğal taş köprü   ~ sığ dere (zor)   m moloz (zor)
#  S dikit (5)   K kaya kümesi (5)   k alçak kaya (2)   F fıçı (2)   C sandık (2)   O sönmüş ateş (geçilmez, siper yok)   H hasır yatak
HARITA = '''
_ _ _ _ # # # # # # # # # # # # _ _ _ _
 _ _ _ # # . . . u u u . . m . # # _ _ _
_ _ # # . . . S . u u . . S . . # # _ _
 _ # # . . . k . . N N . . . . . # # _ _
_ # K . . # # . . N N . . # # . . # # _
 # . . P . # . k u u u . . # # D . C # _
# . . . P # . . u u u u . . . . . . F #
 # . P S . . . . B B B . # # . D . D # _
# . . . P . k . u u u u . # # k D O D #
 # . P . . # . . . u u . . . # D . D . #
# # k . P # # . . u u . . . . . H H D #
 _ # # . . # . . ~ ~ . . K . . . . C # _
_ _ # # . . . ~ ~ . . . . k . . F # # _
 _ _ _ # # m . ~ S . m m . # # # # _ _ _
_ _ _ _ # # # # # # # # # # _ _ _ _ _ _
'''
ORTA = (9, 7)                                   # haritanın (sütun, satır) olarak 0,0'a gelen altıgeni
ESYA = {                                        # harf: (k, siper, geçilmez, zor)
    'u': ('ucurum', 0, True, False),    'B': ('kopru', 0, False, False),   'N': ('tas-kopru', 0, False, False),
    'S': ('dikit', 5, True, False),     'K': ('kaya', 5, True, False),     'k': ('alcak-kaya', 2, True, False),
    'F': ('fici', 2, True, False),      'C': ('sandik', 2, True, False),   'O': ('ates', 0, True, False),
    'H': ('yatak', 0, False, False),    '~': ('dere', 0, False, True),     'm': ('moloz', 0, False, True),
}
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yer_parca as P
import bmesh, math, random
from mathutils import Vector, Matrix, noise
from yer_parca import sx, sz, YARI, M_KAYA, M_ZEMIN, M_UST, M_KOYU, M_SU, M_AHSAP, M_MOLOZ, M_CUVAL, M_BEZ, M_DEMIR, M_ALEV, K_ZEMIN, K_DUVAR, K_ESYA

P.kur('magara', 'Mağara', HARITA, ESYA, ORTA)
zar = random.Random(7)
def turu(*k): return {h for h, e in P.ESYALAR.items() if e['k'] in k}
YARIK = turu('ucurum', 'kopru', 'tas-kopru'); DERE = turu('dere'); BOS = P.ZS - P.DUVAR
DIP = -2.6                                      # yarığın dibi
def sig(z): return min(1, max(0.42, 0.42 + (z - sz(1) - 0.6) * 0.4))   # kuzey ucu sığ: dibi, alçalan kuzey duvarının altından görünmesin

# ───────── Uzaklık ve gürültü: altıgen kenarı belli olmayan sınırlar ─────────
def alti(x, z, h):                              # altıgene işaretli uzaklık (içi eksi)
    a, b = abs(x - sx(*h)), abs(z - sz(h[1])); return max(a - YARI, a * 0.5 + b * 0.866 - YARI)
def yakin(x, z, n=2):                           # çevredeki harita yerleri
    t = round(z / P.SATIR) + ORTA[1]
    for j in range(t - n, t + n + 1):
        s = round((x - sx(0, j)) / P.EN)
        for i in range(s - n, s + n + 1): yield i, j
def uzaklik(x, z, kume, k=0.2):                 # kümeye yumuşatılmış uzaklık: gerçeğinden büyük çıkmaz, girintiyi doldurur
    d = [alti(x, z, h) for h in yakin(x, z) if h in kume]
    if not d: return 9.0
    m = min(d); return m - k * math.log(sum(math.exp((m - q) / k) for q in d))
def gur(x, z, sik=1.0, kay=0.0): return min(1, max(0, 0.5 + 0.62 * noise.fractal(Vector((x * sik + kay, z * sik - kay, kay)), 1.0, 2.0, 3)))   # 0-1
def yon_(f, x, z, e=0.05):                      # f'nin arttığı yön
    v = Vector((f(x + e, z) - f(x - e, z), f(x, z + e) - f(x, z - e))); return v.normalized() if v.length > 1e-6 else Vector((1, 0))

AD = 0.27                                       # üçgen ağın adımı
def ucgenle(f, nerede):
    """f(x, z) >= 0 olan alan, titretilmiş üçgen ağla: [[(anahtar, x, z, sinirda), ...], ...]. nerede(x, z): bakılacak yer."""
    dy = AD * 0.866; nokta = {}
    def n(i, j):
        if (i, j) not in nokta:
            r = random.Random(i * 7919 + j * 104729); x, z = (i + (j % 2) / 2) * AD + r.uniform(-1, 1) * AD * 0.22, j * dy + r.uniform(-1, 1) * AD * 0.22
            v = f(x, z); nokta[i, j] = (x, z, v if abs(v) > 0.02 else math.copysign(0.02, v))
        return nokta[i, j]
    son = []
    for j in range(-int(11 / dy), int(11 / dy)):
        for i in range(-int(17 / AD), int(17 / AD)):
            if not nerede((i + 0.5) * AD, (j + 0.5) * dy): continue
            o = j % 2
            for uc in (((i, j), (i + 1, j), (i + o, j + 1)), ((i + 1, j), (i + 1 + o, j + 1), (i + o, j + 1))):
                p = []
                for a, b in zip(uc, uc[1:] + uc[:1]):
                    (ax, az, fa), (bx, bz, fb) = n(*a), n(*b)
                    if fa > 0: p.append((a, ax, az, False))
                    if fa * fb < 0: u = fa / (fa - fb); p.append((tuple(sorted((a, b))), ax + (bx - ax) * u, az + (bz - az) * u, True))
                if len(p) > 2: son.append(p)
    return son
def kenarlar(cokgenler):
    """Tek çokgenin kullandığı kenarlar: [(a, b, içteki nokta), ...]"""
    say = {}
    for p in cokgenler:
        o = (sum(q[1] for q in p) / len(p), sum(q[2] for q in p) / len(p))
        for a, b in zip(p, p[1:] + p[:1]): say.setdefault(frozenset((a[0], b[0])), []).append((a, b, o))
    return [v[0] for v in say.values() if len(v) == 1]

# ───────── Zemin: düz altıgenler, yarığın ve derenin kıyısı ─────────
def kiyi(ad, cukur, kara, pay, halka):
    """Çukurun içine doğru eğri büğrü taşan kıyı ve inen yüzü. pay: en az, en çok taşma; halka: (derinlik, içeri, malzeme)."""
    f = lambda x, z: pay[0] + (pay[1] - pay[0]) * gur(x, z, 0.9, 5) - uzaklik(x, z, kara)
    c = ucgenle(f, lambda x, z: min((alti(x, z, h) for h in yakin(x, z) if h in cukur), default=9) < (0.15 if any(alti(x, z, h) < 0.15 for h in DERE - cukur) else 0.6)); k = P.Kutle()
    for p in c: k.yuz([(q[1], -0.002, q[2]) for q in p], M_ZEMIN, (0, 1, 0))
    def dis(q, i):
        if i < 0: return q[1], -0.002, q[2]
        y, ic, _ = halka[i]; v = yon_(lambda x, z: uzaklik(x, z, kara), q[1], q[2]); g = ic * (0.4 + 1.2 * gur(q[1], q[2], 1.6, 9 + i)); return q[1] + v.x * g, y * sig(q[2]), q[2] + v.y * g
    for a, b, o in kenarlar(c):
        if not (a[3] and b[3]): continue
        d = ((a[1] + b[1]) / 2 - o[0], 0.2, (a[2] + b[2]) / 2 - o[1])
        for i, (_, _, m) in enumerate(halka): k.yuz([dis(a, i - 1), dis(b, i - 1), dis(b, i), dis(a, i)], m, d)
    k.nesne(ad, K_ZEMIN)
KAYNAK = {h for h in yakin(sx(7, 14), sz(14), 1) if h[1] == 14 and h[0] in (7, 8)}      # derenin çıktığı kaya
k = P.Kutle()
for h in P.ZEMIN:
    if h not in YARIK | DERE | KAYNAK: k.yuz([(x, 0, z) for x, z in P.altigen(*h)], M_ZEMIN, (0, 1, 0))
k.nesne('Zemin', K_ZEMIN)
kiyi('Yarik_Kiyisi', YARIK, P.ZS - YARIK - DERE, (0.05, 0.42), ((-0.3, 0.0, M_KAYA), (-0.95, 0.16, M_KAYA), (-1.7, 0.24, M_KAYA), (DIP, 0.42, M_KOYU)))
kiyi('Dere_Kiyisi', DERE, P.ZS - YARIK - DERE - KAYNAK, (0.02, 0.3), ((-0.14, 0.05, M_KAYA),))
k = P.Kutle()
for h in YARIK: k.yuz([(x, DIP * sig(z), z) for x, z in P.altigen(*h, 1.0 if h[1] < 3 else 1.3)], M_KOYU, (0, 1, 0))
k.nesne('Yarik_Dibi', K_ZEMIN)

k = P.Kutle(); SU_Y = -0.05                     # dere ve yarığa dökülüşü
for h in DERE | KAYNAK: k.yuz([(x, SU_Y, z) for x, z in P.altigen(*h)], M_SU, (0, 1, 0))
for h in DERE:
    c = P.altigen(*h)
    for i, (ds, dt) in ((5, (0, -1)), (0, (1, -1))):            # kuzeybatı ve kuzeydoğu kenarı
        o = (h[0] + ds + (0 if h[1] % 2 else -1), h[1] + dt)
        if o not in YARIK: continue
        a, b = c[i], c[(i + 1) % 6]
        for (y0, g0), (y1, g1) in zip(((SU_Y, 0), (-0.2, 0.2), (-0.7, 0.34), (DIP, 0.5)), ((-0.2, 0.2), (-0.7, 0.34), (DIP, 0.5))):
            k.yuz([(a[0], y0, a[1] - g0), (b[0], y0, b[1] - g0), (b[0], y1, b[1] - g1), (a[0], y1, a[1] - g1)], M_SU, (0, 0.2, -1))
k.nesne('Dere', K_ZEMIN)

# ───────── Kaya kütleleri ─────────
def komsu(h): return [i for i in yakin(sx(*h), sz(h[1]), 1) if i != h and math.hypot(sx(*i) - sx(*h), sz(i[1]) - sz(h[1])) < 1.6]
DIS = {h for h in P.DUVAR if any(i not in P.ZS for i in komsu(h))}
TUNEL = (0, 7); TZ = sz(7)                      # giriş: batı duvarında açık koridor
def yan(h):                                     # dış duvar hangi yanda: boş yerlerin tersi
    for n in (1, 2, 3):
        b = [i for i in yakin(sx(*h), sz(h[1]), n) if i in BOS]
        if b: break
    x, z = sum(sx(*i) for i in b) / len(b) - sx(*h), sum(sz(i[1]) for i in b) / len(b) - sz(h[1])
    return ('guney' if z < 0 else 'kuzey') if abs(z) > 0.6 * abs(x) else ('dogu' if x < 0 else 'bati')
GRUP = {h: yan(h) for h in P.DUVAR if h in DIS or any(i in DIS for i in komsu(h))}      # dış duvara yaslanan ikinci sıra da onunla alçalır
kalan, n = P.DUVAR - set(GRUP), 0
while kalan:                                    # içerideki kütleler: birbirine değenler bir nesne
    n += 1; sira = [min(kalan)]; kalan.discard(sira[0])
    while sira:
        h = sira.pop(); GRUP[h] = 'ic_%d' % n
        for i in komsu(h):
            if i in kalan: kalan.discard(i); sira.append(i)
def kaya_f(x, z):
    f = uzaklik(x, z, BOS) + 0.08 - 0.27 * gur(x, z, 1.1, 2)                                              # boş altıgene en çok 0,08 taşar
    f = min(f, 0.4 - 0.25 * gur(x, z, 0.8, 7) - min((alti(x, z, h) for h in yakin(x, z) if h in P.DUVAR), default=9))   # dışa biraz şişer
    return min(f, abs(z - TZ) - 0.62 - 0.12 * gur(x, z, 2, 4)) if x < sx(*TUNEL) + 1 else f
def kaya_y(q):
    x, z, f = q[1], q[2], 0 if q[3] else kaya_f(q[1], q[2])
    d = min((math.hypot(x - sx(*h), z - sz(h[1])) for h in yakin(x, z) if h in DIS), default=9)
    H = 1.65 + 0.15 * min(1, max(0, (1.9 - d) / 0.9)) + 0.4 * gur(x, z, 0.55, 3); a = H * (0.3 + 0.4 * gur(x, z, 1.3, 6))
    return a + (H - a) * min(1, max(0, f) / 0.42) ** 0.8 + 0.1 * (gur(x, z, 2.6, 8) - 0.5)
parca = {}
for p in ucgenle(kaya_f, lambda x, z: any(h in P.DUVAR for h in yakin(x, z, 1))):
    x, z = sum(q[1] for q in p) / len(p), sum(q[2] for q in p) / len(p)
    parca.setdefault(GRUP[min((h for h in yakin(x, z) if h in P.DUVAR), key=lambda h: alti(x, z, h))], []).append(p)
for ad, c in sorted(parca.items()):
    k = P.Kutle(); y = {q[0]: kaya_y(q) for p in c for q in p}
    for p in c:
        for i in range(1, len(p) - 1):
            u = (p[0], p[i], p[i + 1]); v = [Vector((q[1], -q[2], y[q[0]])) for q in u]; nr = (v[1] - v[0]).cross(v[2] - v[0])
            if nr.length < 1e-6: continue
            k.yuz([(q[1], y[q[0]], q[2]) for q in u], M_UST if abs(nr.normalized().z) > 0.72 and min(q.z for q in v) > 1.05 else M_KAYA, (0, 1, 0))
    for a, b, o in kenarlar(c):                 # ayak ve komşu kütleyle ek yeri
        k.yuz([(a[1], y[a[0]], a[2]), (b[1], y[b[0]], b[2]), (b[1], -0.16, b[2]), (a[1], -0.16, a[2])], M_KAYA, ((a[1] + b[1]) / 2 - o[0], 0, (a[2] + b[2]) / 2 - o[1]))
    k.nesne('Kaya_' + ad, K_DUVAR, yon=ad.split('_')[0])

# ───────── Taş, dikit ─────────
def tas(k, x, z, rx, rz, h, m=M_KAYA, y=0.0, aci=0.0, ayr=2):
    """Yontuk kaya: rx, rz'yi aşmaz, tabanı yere gömülü."""
    kay = zar.uniform(0, 50); v = bmesh.ops.create_icosphere(k.bm, subdivisions=ayr, radius=1)['verts']
    for q in v:
        n = q.co.normalized(); q.co = n * (1 - 0.34 * gur(n.x * 1.1 + n.z, n.y * 1.1 - n.z, 1.0, kay)); q.co.z = max(-0.12, q.co.z)
        if q.co.z > 0.62: q.co.z = 0.62 + (q.co.z - 0.62) * 0.4                                            # tepesi yassı
    k._ekle(v, Matrix.Translation((x, -z, y)) @ Matrix.Rotation(math.radians(aci), 4, 'Z') @ Matrix.Diagonal((rx, rz, h / 0.7, 1)), m); return k
def dikit(k, x, z, r, h, n=9):
    """Yerden yükselen sivri taş."""
    kay = zar.uniform(0, 50); T = (0, 0.07, 0.22, 0.42, 0.63, 0.83); bm = k.bm; H = []
    for t in T:
        w = r * (1 - t) ** 0.85 * (1 if t == 0 else 0.84); H.append([bm.verts.new((x + w * (0.8 + 0.2 * gur(i * 0.9, t * 3, 1, kay)) * math.cos(a), -z + w * (0.8 + 0.2 * gur(i * 0.9, t * 3, 1, kay)) * math.sin(a), t * h))
            for i in range(n) for a in [2 * math.pi * i / n]])
    uc = bm.verts.new((x + 0.03, -z, h)); y = [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(H, H[1:]) for i in range(n)]
    k._boya(y + [bm.faces.new((H[-1][i], H[-1][(i + 1) % n], uc)) for i in range(n)], M_KAYA); return k
S_DIKIT = [dikit(dikit(dikit(P.Kutle(), -0.14, 0.05, 0.54, 2.0), 0.42, -0.2, 0.28, 1.05), 0.2, 0.45, 0.24, 0.7).ag('Sablon_Dikit_0'),
           dikit(dikit(dikit(P.Kutle(), 0.2, 0.14, 0.5, 1.7), -0.32, -0.22, 0.36, 1.3), -0.22, 0.44, 0.22, 0.55).ag('Sablon_Dikit_1')]
S_KAYA = [tas(tas(tas(P.Kutle(), -0.1, -0.08, 0.6, 0.56, 1.5), 0.36, 0.3, 0.36, 0.34, 0.8, aci=30), -0.4, 0.42, 0.24, 0.22, 0.35, ayr=1).ag('Sablon_Kaya')]
S_ALCAK = [tas(tas(P.Kutle(), -0.08, -0.04, 0.64, 0.5, 0.8), 0.4, 0.36, 0.28, 0.26, 0.42, ayr=1).ag('Sablon_AlcakKaya_0'),
           tas(tas(tas(P.Kutle(), -0.28, 0.1, 0.44, 0.5, 0.74, aci=20), 0.34, -0.12, 0.4, 0.44, 0.86), 0.2, 0.5, 0.2, 0.18, 0.28, ayr=1).ag('Sablon_AlcakKaya_1')]

# ───────── Köprüler ─────────
N_ = turu('tas-kopru'); nx = sum(sx(*h) for h in N_) / len(N_); nz = sum(sz(h[1]) for h in N_) / len(N_)
k = P.Kutle(); c = ucgenle(lambda x, z: 0.03 + 0.25 * gur(x, z, 1.2, 12) - uzaklik(x, z, N_, 0.1), lambda x, z: any(h in N_ for h in yakin(x, z, 1)))
for p in c: k.yuz([(q[1], 0.004, q[2]) for q in p], M_KAYA, (0, 1, 0))
def alt_(q, i):                                 # altı kemerli: ortası ince, uçları kalın
    kal = 0.42 + 0.42 * min(1.6, abs(q[1] - nx) / 1.3) ** 2; o, d = ((0, 0), (-0.06, 0.4), (0.35, 0.85), (1, 1))[i]
    return q[1], 0.004 - kal * d * (1 if i in (0, 3) else 0.8 + 0.4 * gur(q[1], q[2], 2, i)), q[2] + (nz - q[2]) * o
for a, b, o in kenarlar(c):
    d = ((a[1] + b[1]) / 2 - o[0], -0.1, (a[2] + b[2]) / 2 - o[1])
    for i in range(3): k.yuz([alt_(a, i), alt_(b, i), alt_(b, i + 1), alt_(a, i + 1)], M_KAYA, d if i < 2 else (0, -1, 0))
k.nesne('Tas_Kopru', K_ZEMIN)

B_ = sorted(turu('kopru')); bz = sz(B_[0][1]); b0, b1 = sx(*B_[0]) - YARI, sx(*B_[-1]) + YARI; k = P.Kutle()
n = round((b1 - b0) / 0.235)
for i in range(n):                              # tahtalar: boyları ve aralıkları biraz oynak
    x = b0 + (b1 - b0) * (i + 0.5) / n; a, b = 0.68 + zar.uniform(-0.06, 0.05), 0.68 + zar.uniform(-0.06, 0.05)
    k.kutu(x - 0.1, x + 0.1, bz - a, bz + b, -0.055, 0.008, M_AHSAP, aci=zar.uniform(-2, 2))
for u in (-0.46, 0.46): k.kutu(b0 - 0.3, b1 + 0.3, bz + u - 0.07, bz + u + 0.07, -0.24, -0.056, M_AHSAP)
for u in (-0.74, 0.74):                         # direkler ve sarkan halat
    X = [b0 + 0.12, sx(*B_[1]), b1 - 0.12]
    for x in X: k.cubuk((x, -0.5, bz + u), (x, 0.82, bz + u), 0.05, M_AHSAP); k.kutu(x - 0.05, x + 0.05, bz + min(u, u * 0.5), bz + max(u, u * 0.5), -0.2, -0.1, M_AHSAP)
    for xa, xb in zip(X, X[1:]):
        for y, s in ((0.74, 0.16), (0.42, 0.12)):
            q = [(xa + (xb - xa) * j / 5, y - s * 4 * (j / 5) * (1 - j / 5), bz + u) for j in range(6)]
            for a, b in zip(q, q[1:]): k.cubuk(a, b, 0.018, M_CUVAL, n=5)
k.nesne('Tahta_Kopru', K_ESYA)

# ───────── Giriş tüneli ─────────
tx = sx(*TUNEL); k = P.Kutle()
for u in (-1, 1): k.cubuk((tx + 0.36, -0.05, TZ + u * 0.56), (tx + 0.36, 1.5, TZ + u * 0.5), 0.085, M_AHSAP)
k.cubuk((tx + 0.36, 1.55, TZ - 0.66), (tx + 0.36, 1.55, TZ + 0.66), 0.09, M_AHSAP)
k.kutu(tx - 0.95, tx + 0.3, TZ - 0.8, TZ + 0.8, 1.5, 1.62, M_KAYA); tas(k, tx - 0.3, TZ, 0.75, 1.15, 0.55, y=1.58)
k.yuz([(tx - 0.5, 0, TZ - 0.8), (tx - 0.5, 0, TZ + 0.8), (tx - 0.5, 1.55, TZ + 0.8), (tx - 0.5, 1.55, TZ - 0.8)], M_KOYU, (1, 0, 0))
k.nesne('Giris', K_DUVAR, yon='bati')

# ───────── Eşyalar ─────────
def ates():
    """Sönmüş ateş: taş çember, kömürleşmiş odun, kül."""
    k = P.Kutle(); k.silindir(0, 0, 0.42, 0, 0.03, M_KOYU, n=12)
    for i in range(9): a = 2 * math.pi * i / 9; tas(k, 0.5 * math.cos(a), 0.5 * math.sin(a), 0.15, 0.13, 0.17, aci=zar.uniform(0, 90), ayr=1)
    for a in (15, 80, 140): c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); k.cubuk((-0.32 * c_, 0.06, -0.32 * s_), (0.3 * c_, 0.17, 0.3 * s_), 0.05, M_KOYU, n=6)
    return k.ag('Sablon_Ates')
def yatak():
    """Hasır, başında dürülü battaniye. Alçak: üstünde durulur."""
    k = P.Kutle()
    for i in range(6): k.kutu(-0.33 + 0.11 * i + 0.004, -0.22 + 0.11 * i - 0.004, -0.56 + zar.uniform(-0.03, 0.03), 0.6 + zar.uniform(-0.03, 0.03), 0, 0.01, M_CUVAL)
    k.cubuk((-0.3, 0.07, -0.6), (0.3, 0.07, -0.6), 0.07, M_BEZ); return k.ag('Sablon_Yatak')
def moloz():
    """Dağınık taş: ortası boş ki asker otursun."""
    k = P.Kutle(); k.yuz([(0.68 * r * math.cos(a), 0.006, 0.68 * r * math.sin(a)) for i in range(11) for a, r in [(2 * math.pi * i / 11, zar.uniform(0.8, 1))]], M_MOLOZ, (0, 1, 0))
    for i in range(8): a = 2 * math.pi * (i + zar.uniform(-0.3, 0.3)) / 8; e = zar.uniform(0.08, 0.13); tas(k, 0.6 * math.cos(a), 0.6 * math.sin(a), e, e * 0.9, e * 1.1, M_MOLOZ, ayr=1)
    for i in range(6): a = zar.uniform(0, 6.28); r = zar.uniform(0.05, 0.42); tas(k, r * math.cos(a), r * math.sin(a), 0.1, 0.08, 0.02, M_MOLOZ, aci=zar.uniform(0, 180), ayr=1)
    return k.ag('Sablon_Moloz')
SABLON = {'dikit': S_DIKIT, 'kaya': S_KAYA, 'alcak-kaya': S_ALCAK, 'fici': [P.m_fici(0), P.m_fici(1)], 'sandik': [P.m_sandik(2), P.m_sandik(1)], 'ates': [ates()], 'yatak': [yatak()], 'moloz': [moloz()]}
sayi = {}
for h in sorted(P.ESYALAR, key=lambda h: (h[1], h[0])):
    e = P.ESYALAR[h]; k_ = e['k']
    if k_ not in SABLON: continue
    i = sayi[k_] = sayi.get(k_, 0) + 1; aci = {'fici': 0, 'sandik': 0, 'yatak': (8, -12)[i % 2]}.get(k_, zar.uniform(0, 360))
    P.koy('%s_%d' % (k_.capitalize(), i), SABLON[k_][i % len(SABLON[k_])], K_ZEMIN if k_ in ('moloz', 'yatak') else K_ESYA, (sx(*h), sz(h[1])), aci, k=k_, altigen=e['id'], siper=e['siper'])

# ───────── Meşaleler: boş altıgenden duvara doğru ilk kaya yüzüne asılır ─────────
MESALE = []
for i, (bos, duv) in enumerate((((1, 5), (0, 5)), ((6, 1), (6, 0)), ((14, 1), (14, 0)), ((13, 6), (13, 5)), ((16, 4), (17, 4)), ((18, 9), (19, 9)), ((15, 12), (15, 13)), ((6, 12), (5, 11))), 1):
    assert duv in P.DUVAR and duv in komsu(bos), 'Meşale duvara komşu değil: %s' % (bos,)
    A, B = Vector((sx(*bos), sz(bos[1]))), Vector((sx(*duv), sz(duv[1]))); d = (B - A).normalized(); p = A.copy()
    while kaya_f(p.x, p.y) < 0 and (p - A).length < 1.6: p += d * 0.03
    k = P.Kutle(); c, u = p + d * 0.3, p - d * 0.04
    k.cubuk((c.x, 0.85, c.y), (u.x, 1.2, u.y), 0.04, M_AHSAP); k.silindir(u.x, u.y, 0.07, 1.16, 1.28, M_DEMIR, n=8).silindir(u.x, u.y, 0.075, 1.28, 1.52, M_ALEV, r_ust=0.01, n=8)
    k.nesne('Mesale_%d' % i, K_DUVAR, yon=GRUP[duv].split('_')[0]); q = u - d * 0.25; MESALE.append((q.x, 1.6, q.y))

P.bitir(goz=((-12.0, 2.1, -0.9), (0, 0.5, -0.2)), mesale=MESALE)
