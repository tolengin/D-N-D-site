# -*- coding: utf-8 -*-
"""Kendi low poly karakterlerimizin bedeni (R8, 2026-12-28): hazır model yok, her nokta buradaki ölçülerden hesaplanır.
Kaynak: kullanıcının karakter kâğıtları (gorseller/3d karakterler/). Sınıflar araclar/karakterler/<sınıf>.py'de bunun üstüne giydirilir,
araclar/karakter_yap_blender.py hepsini siteye hazırlar.

Eksen (Blender): X karakterin SOLU, -Y önü, Z yukarı; boy 1, ayaklar z = 0'da. Açı (te, derece): 0 ön, 90 sol yan, 180 arka, -90 sağ yan.
Renkler '#rrggbb'. Ağırlık: { kısa kemik adı: pay }. Sol taraf yapılır, sağ taraf ag.ayna() ile çıkar."""
import math, random
from mathutils import Matrix, Vector

D = math.pi / 180
def V(*a): return Vector(a if len(a) == 3 else a[0])
def sik(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def yum(x): x = sik(x); return x * x * (3 - 2 * x)
def kar(a, b, k): return a + (b - a) * k
def ara(tablo, x):
    """Tablodan (x, a, b, …) yumuşak ara değer: köşesiz, taşmayan eğri"""
    if x <= tablo[0][0]: return tablo[0][1:]
    if x >= tablo[-1][0]: return tablo[-1][1:]
    i = next(i for i in range(1, len(tablo)) if x <= tablo[i][0]); A, B = tablo[i - 1], tablo[i]; h = B[0] - A[0]; k = (x - A[0]) / h
    def egim(j, c):
        if j <= 0 or j >= len(tablo) - 1: return 0.0
        a = (tablo[j][c] - tablo[j - 1][c]) / (tablo[j][0] - tablo[j - 1][0]); b = (tablo[j + 1][c] - tablo[j][c]) / (tablo[j + 1][0] - tablo[j][0])
        return 0.0 if a * b <= 0 else 2 * a * b / (a + b)
    c1, c2, c3, c4 = 2 * k ** 3 - 3 * k * k + 1, k ** 3 - 2 * k * k + k, -2 * k ** 3 + 3 * k * k, k ** 3 - k * k
    return tuple(c1 * A[c] + c2 * h * egim(i - 1, c) + c3 * B[c] + c4 * h * egim(i, c) for c in range(1, len(A)))

# ───────── Renk ─────────
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def hexe(c): return '#' + ''.join('%02x' % round(sik(x) * 255) for x in c)
def ton(h, k): return hexe([x * k if k <= 1 else 1 - (1 - x) * (2 - k) for x in rgb(h)])       # k < 1 koyu, 1–2 açık
def karis(a, b, k): return hexe([kar(x, y, k) for x, y in zip(rgb(a), rgb(b))])

# ───────── İskelet: handaki karakterlerle aynı kemik adları (hareketler taşınabilsin) + Tut (elde silah), Etek, Pelerin ─────────
KEMIK = {
    'Pelvis': 'bip Pelvis_02', 'Spine': 'bip Spine_03', 'Spine1': 'bip Spine1_04', 'Neck': 'bip Neck_05', 'Head': 'bip Head_06',
    'L Clavicle': 'bip L Clavicle_07', 'L UpperArm': 'bip L UpperArm_08', 'L Forearm': 'bip L Forearm_09', 'L Hand': 'bip L Hand_010',
    'L Finger0': 'bip L Finger0_011', 'L Finger01': 'bip L Finger01_012', 'L Finger1': 'bip L Finger1_013', 'L Finger11': 'bip L Finger11_014',
    'R Clavicle': 'bip R Clavicle_015', 'R UpperArm': 'bip R UpperArm_016', 'R Forearm': 'bip R Forearm_017', 'R Hand': 'bip R Hand_018',
    'R Finger0': 'bip R Finger0_019', 'R Finger01': 'bip R Finger01_020', 'R Finger1': 'bip R Finger1_021', 'R Finger11': 'bip R Finger11_022',
    'L Thigh': 'bip L Thigh_023', 'L Calf': 'bip L Calf_024', 'L Foot': 'bip L Foot_025', 'L Toe0': 'bip L Toe0_026',
    'R Thigh': 'bip R Thigh_027', 'R Calf': 'bip R Calf_028', 'R Foot': 'bip R Foot_00', 'R Toe0': 'bip R Toe0_029',
    'L Tut': 'bip L Tut_031', 'R Tut': 'bip R Tut_032', 'Etek': 'bip Etek_033', 'Pelerin': 'bip Pelerin_034',
}
ANNE = {'Spine': 'Pelvis', 'Spine1': 'Spine', 'Neck': 'Spine1', 'Head': 'Neck', 'Etek': 'Pelvis', 'Pelerin': 'Spine1'}
for y in 'LR':
    ANNE.update({f'{y} Clavicle': 'Spine1', f'{y} UpperArm': f'{y} Clavicle', f'{y} Forearm': f'{y} UpperArm', f'{y} Hand': f'{y} Forearm', f'{y} Tut': f'{y} Hand',
                 f'{y} Finger0': f'{y} Hand', f'{y} Finger01': f'{y} Finger0', f'{y} Finger1': f'{y} Hand', f'{y} Finger11': f'{y} Finger1',
                 f'{y} Thigh': 'Pelvis', f'{y} Calf': f'{y} Thigh', f'{y} Foot': f'{y} Calf', f'{y} Toe0': f'{y} Foot'})

def ters(ad): return {'L': 'R', 'R': 'L'}[ad[0]] + ad[1:] if ad[:2] in ('L ', 'R ') else ad

# ───────── Ağ ─────────
class Ag:
    """Noktalar (yer, ağırlık) ve yüzler (noktalar, renk, malzeme). Malzeme: 'mat' kumaş / ten / deri, 'metal', 'isik' parlayan"""
    def __init__(s): s.v, s.w, s.f = [], [], []
    def nokta(s, p, w): s.v.append(Vector(p)); s.w.append(dict(w)); return len(s.v) - 1
    def yuz(s, n, renk, m='mat'):
        n = [a for i, a in enumerate(n) if (s.v[a] - s.v[n[i - 1]]).length > 1e-6]
        if len(n) > 2: s.f.append((tuple(n), renk, m))
    def dis(s, n, renk, m='mat', merkez=(0, 0, .93)):
        """Merkezden dışa bakan tek yüz (göz, kaş, dudak gibi yapıştırmalar)"""
        p = [s.v[i] for i in n]; o = sum(p, Vector((0, 0, 0))) / len(p); k = Vector((0, 0, 0))
        for i in range(len(p)): k += (p[i] - o).cross(p[(i + 1) % len(p)] - o)
        s.yuz(n if k.dot(o - Vector(merkez)) > 0 else n[::-1], renk, m)
    def kat(s, o):
        k = len(s.v); s.v += o.v; s.w += o.w; s.f += [(tuple(i + k for i in n), r, m) for n, r, m in o.f]; return s
    def ayna(s):
        """Sağ taraf: X çevrilir, kemiklerin L / R'si değişir"""
        o = Ag(); o.v = [Vector((-p.x, p.y, p.z)) for p in s.v]; o.w = [{ters(k): v for k, v in w.items()} for w in s.w]; o.f = [(n[::-1], r, m) for n, r, m in s.f]; return o
    def tasi(s, M):
        s.v = [M @ p for p in s.v]
        if M.to_3x3().determinant() < 0: s.f = [(n[::-1], r, m) for n, r, m in s.f]
        return s

    def kabuk(s, halka, w, renk, m='mat', kapali=True, alt=False, ust=False, ic=None):
        """Halka dizisi → yüzler. halka: [[nokta…]…] hepsi aynı sayıda. w: sözlük ya da (i, j, p) → sözlük. renk: hex ya da (i, j) → hex / None (delik).
        alt / ust: uçları kapat (True: düz, ya da tepe noktası). ic: verilirse kumaşın içi de çizilir (rengi).
        Yüzler kendiliğinden halkaların ortasından dışa bakar."""
        W = w if callable(w) else (lambda i, j, p: w); R = renk if callable(renk) else (lambda i, j: renk); n = len(halka[0])
        no = [[s.nokta(p, W(i, j, p)) for j, p in enumerate(h)] for i, h in enumerate(halka)]; ni = [[s.nokta(p, W(i, j, p)) for j, p in enumerate(h)] for i, h in enumerate(halka)] if ic else None; son = n if kapali else n - 1; yn = 0
        orta = [sum((Vector(p) for p in h), Vector((0, 0, 0))) / n for h in halka]
        for i in range(len(halka) - 1):
            for j in range(son): a, b, c, e = (Vector(q) for q in (halka[i][j], halka[i][(j + 1) % n], halka[i + 1][(j + 1) % n], halka[i + 1][j])); yn += (c - a).cross(e - b).dot((a + b + c + e) / 4 - (orta[i] + orta[i + 1]) / 2)
        don = yn < 0
        for i in range(len(halka) - 1):
            for j in range(son):
                r = R(i, j)
                if r is None: continue
                k = (j + 1) % n; q = [no[i][j], no[i][k], no[i + 1][k], no[i + 1][j]]
                if don: q = q[::-1]
                s.yuz(q, r, m)
                if ic: q = [ni[i][j], ni[i + 1][j], ni[i + 1][k], ni[i][k]]; s.yuz(q[::-1] if don else q, ic(i, j) if callable(ic) else ic, m)
        for uc, i, yon in ((alt, 0, -1), (ust, len(halka) - 1, 1)):
            if uc is False: continue
            r = R(min(i, len(halka) - 2), 0) or '#000000'; h = no[i] if (yon > 0) != don else no[i][::-1]
            if uc is True: s.yuz(h, r, m)
            else:
                t = s.nokta(uc, W(i, 0, uc))
                for j in range(n if kapali else n - 1): s.yuz([h[j], h[(j + 1) % n], t], R(min(i, len(halka) - 2), j if (yon > 0) != don else n - 1 - j) or r, m)
        return no

    def serit(s, yol, nor, en, kal, w, renk, m='mat', uc=None):
        """Kayış, şerit: yol üstünde yassı kutu. nor: her noktada dışa bakan yön, en: genişlik (sayı ya da liste), uc: son noktanın sivrilmesi"""
        H = []
        for i, p in enumerate(yol):
            t = (yol[min(i + 1, len(yol) - 1)] - yol[max(i - 1, 0)]).normalized(); y = t.cross(nor[i]).normalized(); g = (en[i] if isinstance(en, (list, tuple)) else en) / 2
            a = nor[i].normalized() * kal; H.append([p - y * g, p - y * g + a, p + y * g + a, p + y * g])
        if uc is not None: t = (yol[-1] - yol[-2]).normalized() * uc; o = yol[-1] + t; a = nor[-1].normalized() * kal; H.append([o, o + a, o + a, o])
        return s.kabuk(H, w, renk, m, alt=True, ust=True)

    def kutu(s, yer, olcu, w, renk, m='mat', don=(0, 0, 0), incel=1.0, pah=0.0, yuv=None):
        """Pahlı kutu; incel: üst yüzün küçülmesi. don: derece (x, y, z)"""
        x, y, z = (a / 2 for a in olcu); p = pah
        def halka(k, zz, e): X, Y = x * k - e, y * k - e; q = min(p * 1.4, X * .6, Y * .6) if p else 0; return [(-X + q, -Y, zz), (X - q, -Y, zz), (X, -Y + q, zz), (X, Y - q, zz), (X - q, Y, zz), (-X + q, Y, zz), (-X, Y - q, zz), (-X, -Y + q, zz)] if q else [(-X, -Y, zz), (X, -Y, zz), (X, Y, zz), (-X, Y, zz)]
        H = [halka(1, -z, p), halka(1, -z + p, 0), halka(incel, z - p, 0), halka(incel, z, p)] if p else [halka(1, -z, 0), halka(incel, z, 0)]
        M = Matrix.Translation(yer) @ Matrix.Rotation(don[2] * D, 4, 'Z') @ Matrix.Rotation(don[1] * D, 4, 'Y') @ Matrix.Rotation(don[0] * D, 4, 'X')
        return s.kabuk([[M @ Vector(q) for q in h] for h in H], w, renk, m, alt=True, ust=True)

    def boru(s, yol, r, n, w, renk, m='mat', alt=True, ust=True, on=(0, -1, 0), **k):
        """Yol boyunca yuvarlak kesit. r: her noktada yarıçap ya da (yan, ön)"""
        return s.kabuk([halka(p, yon(yol, i), *(r[i] if isinstance(r[i], (tuple, list)) else (r[i], r[i])), n, on) for i, p in enumerate(yol)], w, renk, m, alt=alt, ust=ust, **k)

def yon(yol, i): return (yol[min(i + 1, len(yol) - 1)] - yol[max(i - 1, 0)]).normalized()
def halka(p, d, ra, rb, n, on=(0, -1, 0), bas=0.0, us=1.0):
    """d yönüne dik halka; te = 0 öne (on) bakar. ra: yana, rb: öne yarıçap. us < 1: köşeli kesit"""
    f = Vector(on); f = (f - d * f.dot(d)).normalized(); y = d.cross(f).normalized(); H = []
    for j in range(n):
        a = bas * D + 2 * math.pi * j / n; c, q = math.cos(a), math.sin(a); H.append(p + f * (rb * math.copysign(abs(c) ** us, c)) + y * (ra * math.copysign(abs(q) ** us, q)))
    return H

# ───────── Beden ─────────
#         z      yan    ön     arka   (yarıçaplar)
GOVDE_ERKEK = [(.480, .060, .046, .052), (.515, .084, .058, .072), (.555, .090, .062, .076), (.600, .083, .061, .062), (.640, .084, .064, .058), (.690, .100, .073, .068),
               (.740, .114, .078, .077), (.780, .112, .069, .077), (.806, .088, .052, .066), (.826, .056, .040, .052), (.846, .037, .034, .040), (.890, .034, .034, .036)]
GOVDE_KADIN = [(.480, .062, .046, .056), (.515, .088, .058, .078), (.555, .092, .060, .078), (.600, .076, .054, .058), (.640, .072, .055, .052), (.690, .084, .072, .060),
               (.735, .094, .083, .066), (.775, .093, .066, .067), (.804, .076, .046, .058), (.824, .049, .036, .046), (.846, .032, .030, .035), (.890, .029, .030, .032)]
#      u (çene 0, tepe 1), yan, ön, arka  (baş boyunun katı)
KAFA = [(.00, .15, .300, .02), (.045, .235, .395, .10), (.13, .305, .415, .20), (.23, .352, .428, .31), (.32, .378, .430, .37), (.38, .390, .430, .40), (.45, .400, .428, .43),
        (.52, .396, .405, .455), (.59, .402, .440, .468), (.71, .400, .434, .470), (.82, .368, .394, .444), (.91, .290, .306, .366), (.965, .190, .200, .245), (1.0, .06, .06, .08)]
#        t (omuz 0, dirsek 1, bilek 2), yan, ön
KOL = [(-.22, .020, .024), (-.06, .036, .038), (.14, .0385, .041), (.5, .034, .037), (.86, .0275, .029), (1.02, .0265, .0275), (1.24, .0305, .0315), (1.6, .0255, .026), (1.94, .0185, .021), (2.05, .0185, .021)]
#          t (kalça 0, diz 1, bilek 2)
BACAK = [(-.10, .046, .052), (.10, .054, .060), (.45, .050, .056), (.86, .037, .041), (1.0, .036, .040), (1.12, .0345, .039), (1.34, .0375, .043), (1.65, .029, .033), (1.93, .0235, .027), (2.05, .024, .028)]

class Beden:
    def __init__(s, kadin=False, govde=None, omuz=1.0, kol=1.0, bacak=1.0, bas=1.10, en=1.0):
        """omuz, kol, bacak, en: kalınlık çarpanı · bas: kafa büyüklüğü (1,10: hafif iri; yukarıdan bakınca okunsun)"""
        s.kadin, s.tab, s.en, s.kk, s.bk = kadin, govde or (GOVDE_KADIN if kadin else GOVDE_ERKEK), en, kol * (.88 if kadin else 1), bacak * (.96 if kadin else 1)
        o = .108 * omuz * (.90 if kadin else 1); s.KB = .142 * bas; s.cene = V(0, -.004, .862)
        s.omuz = V(o, .006, .792); s.dirsek = s.omuz + V(math.sin(33 * D), .03, -math.cos(33 * D)).normalized() * .158
        s.bilek = s.dirsek + V(math.sin(25 * D), -.16, -math.cos(25 * D)).normalized() * .138; s.elY = (s.bilek - s.dirsek).normalized()
        s.kalca, s.diz, s.ayakB = V(.050, .002, .505), V(.063, -.006, .282), V(.072, .012, .058)
        # el eksenleri: elY parmak yönü, elF başparmak yönü (öne), elA avuç yönü (gövdeye)
        s.elF = (V(0, -1, 0) - s.elY * V(0, -1, 0).dot(s.elY)).normalized(); s.elA = s.elF.cross(s.elY).normalized(); s.elA = s.elA if s.elA.x < 0 else -s.elA

    # Kesitler: sis = kumaşın bedenden uzaklığı
    def kesit(s, z, sis=0.0, n=20, te=None, us=.88):
        """Gövdenin z yüksekliğindeki halkası (ya da yalnızca verilen açılardaki noktaları)"""
        x, f, b = ara(s.tab, z); x, f, b = x * s.en + sis, f * s.en + sis, b * s.en + sis; H = []
        for t in (te if te is not None else [360 * j / n for j in range(n)]):
            c, q = math.cos(t * D), math.sin(t * D); r = f if c > 0 else b; H.append(V(x * math.copysign(abs(q) ** us, q), -r * math.copysign(abs(c) ** us, c), z))
        return H
    def yuzey(s, z, te, sis=0.0): return s.kesit(z, sis, te=[te])[0]
    def dis(s, z, te):
        """Gövdenin o noktasında dışa bakan yön"""
        a, b, c = s.yuzey(z, te - 4), s.yuzey(z, te + 4), s.yuzey(z + .006, te); return (b - a).cross(c - (a + b) / 2).normalized()
    def _uzuv(s, tab, A, B, C, t, sis, n, bas, k, us):
        p = A.lerp(B, t) if t <= 1 else B.lerp(C, t - 1); d1, d2 = (B - A).normalized(), (C - B).normalized(); d = d1.lerp(d2, yum((t - .75) / .5)).normalized(); a, b = ara(tab, t); return halka(p, d, a * k + sis, b * k + sis, n, bas=bas, us=us)
    def kol(s, t, sis=0.0, n=10, bas=0.0, us=1.0): return s._uzuv(KOL, s.omuz, s.dirsek, s.bilek, t, sis, n, bas, s.kk, us)
    def bacak(s, t, sis=0.0, n=10, bas=0.0, us=1.0): return s._uzuv(BACAK, s.kalca, s.diz, s.ayakB, t, sis, n, bas, s.bk, us)
    def kafa(s, u, te, sis=0.0):
        """Başın u yüksekliği ve te açısındaki noktası (yüz biçimiyle)"""
        te = (te + 180) % 360 - 180; x, f, b = ara(KAFA, u); a = abs(te); c, q = math.cos(te * D), math.sin(te * D)
        if s.kadin: x *= .955 - .05 * (1 - yum(u / .35)); f *= .97
        X = x * math.copysign(abs(q) ** .92, q); Y = f * abs(c) ** .74 if c > 0 else -b * abs(c) ** .92
        o = lambda m, g: max(0, 1 - abs(u - m) / g)
        if a < 60:
            orta, yan = max(0, 1 - a / 14), max(0, 1 - abs(a - 17) / 10)
            Y += orta * (.080 * o(.392, .080) + .060 * o(.45, .09) + .036 * o(.53, .08) + .010 * o(.21, .06)) * (.86 if s.kadin else 1) + yan * .036 * o(.375, .065)      # burun, kanatları, dudak
            Y -= .034 * max(0, 1 - abs(a - 24) / 16) * o(.515, .075)                                                                                                    # göz çukuru
            Y += (.010 if s.kadin else .022) * max(0, 1 - abs(a - 20) / 26) * o(.60, .06)                                                                               # kaş kemeri
        X += math.copysign(.014, X) * max(0, 1 - abs(a - 58) / 26) * o(.45, .12) if a > 1 else 0                                                                         # elmacık
        n = V(X, -Y, 0); n = n.normalized() if n.length > 1e-6 else V(0, -1, 0); uz = V(n.x, n.y, (u - .5) * (1.4 if u > .7 else .3)).normalized()
        return s.cene + V(X, -Y, u) * s.KB + uz * sis

    # Ağırlıklar
    def wg(s, i, j, p):
        """Gövde ve üstündeki kumaş"""
        z = p.z; a, b, c = yum((z - .555) / .07), yum((z - .635) / .08), yum((z - .835) / .035)
        w = {'Pelvis': 1 - a, 'Spine': a * (1 - b), 'Spine1': b * (1 - c), 'Neck': c}; k = .6 * yum((abs(p.x) - .062) / .05) * yum((z - .74) / .05)
        if k > 0: w = {x: y * (1 - k) for x, y in w.items()}; w[('L' if p.x > 0 else 'R') + ' Clavicle'] = k
        return {x: y for x, y in w.items() if y > .01}
    @staticmethod
    def wk(t):
        """Sol kol: t (omuz 0, dirsek 1, bilek 2)"""
        a, b, c = yum((t + .22) / .3), yum((t - .84) / .32), yum((t - 1.86) / .16); return {k: v for k, v in {'L Clavicle': 1 - a, 'L UpperArm': a * (1 - b), 'L Forearm': b * (1 - c), 'L Hand': c}.items() if v > .01}
    @staticmethod
    def wb(t):
        a, b, c = yum((t + .15) / .3), yum((t - .84) / .32), yum((t - 1.86) / .16); return {k: v for k, v in {'Pelvis': 1 - a, 'L Thigh': a * (1 - b), 'L Calf': b * (1 - c), 'L Foot': c}.items() if v > .01}
    @staticmethod
    def we(p, z0, z1, bacak=.62, etek=.22):
        """Etek ucu: aşağı indikçe bacakları ve Etek kemiğini izler"""
        k = yum((z0 - p.z) / max(.01, z0 - z1)); so = yum((p.x + .05) / .10); w = {'Pelvis': 1 - k * (bacak + etek), 'Etek': k * etek, 'L Thigh': k * bacak * so, 'R Thigh': k * bacak * (1 - so)}
        return {x: y for x, y in w.items() if y > .01}

    def kemikler(s):
        """ad: (baş, uç, Z ekseni) dinlenme duruşu: kollar 33° açık"""
        K = {'Pelvis': (V(0, .004, .520), V(0, .004, .575), V(0, -1, 0)), 'Spine': (V(0, .004, .575), V(0, .004, .660), V(0, -1, 0)), 'Spine1': (V(0, .004, .660), V(0, .008, .826), V(0, -1, 0)),
             'Neck': (V(0, .008, .826), V(0, .000, .872), V(0, -1, 0)), 'Head': (V(0, .000, .872), V(0, .000, 1.0), V(0, -1, 0)), 'Etek': (V(0, .004, .56), V(0, .004, .30), V(0, -1, 0)), 'Pelerin': (V(0, .07, .80), V(0, .10, .45), V(0, -1, 0))}
        tut = s.bilek + s.elY * .048 + s.elA * .024; pr = s.bilek + s.elY * .048
        L = {'Clavicle': (V(.018, .004, .806), s.omuz, V(0, -1, 0)), 'UpperArm': (s.omuz, s.dirsek, V(0, -1, 0)), 'Forearm': (s.dirsek, s.bilek, V(0, -1, 0)), 'Hand': (s.bilek, pr, V(0, -1, 0)),
             'Finger1': (pr, pr + s.elY * .024, V(0, -1, 0)), 'Finger11': (pr + s.elY * .024 + s.elA * .004, pr + s.elY * .046 + s.elA * .012, V(0, -1, 0)),
             'Finger0': (s.bilek + s.elY * .014 + s.elF * .016 + s.elA * .004, s.bilek + s.elY * .032 + s.elF * .030 + s.elA * .010, V(0, -1, 0)), 'Finger01': (s.bilek + s.elY * .032 + s.elF * .030 + s.elA * .010, s.bilek + s.elY * .052 + s.elF * .034 + s.elA * .014, V(0, -1, 0)),
             'Tut': (tut, tut + s.elF * .06, -s.elA), 'Thigh': (s.kalca, s.diz, V(0, -1, 0)), 'Calf': (s.diz, s.ayakB, V(0, -1, 0)), 'Foot': (s.ayakB, V(.076, -.058, .020), V(0, 0, 1)), 'Toe0': (V(.076, -.058, .020), V(.078, -.105, .016), V(0, 0, 1))}
        c = lambda p: V(-p.x, p.y, p.z)
        for ad, (a, b, z) in L.items(): K['L ' + ad] = (a, b, z); K['R ' + ad] = (c(a), c(b), c(z))
        return K

# ───────── Hazır parçalar (hepsi SOL taraf; sağı ag.ayna()) ─────────
def el(B, renk, buyuk=1.12, kivrik=22, tirnak=None):
    """El: avuç + dört ayrı parmak + başparmak. kivrik: parmakların dinlenirken büküklüğü (derece)"""
    g = Ag(); o, y, f, a = B.bilek, B.elY, B.elF, B.elA; b = buyuk * (.88 if B.kadin else 1); kes = lambda d, F0, F1, A0, A1: [o + y * d * b + f * p * b + a * q * b for p, q in ((F0, A0), (F0 * .55, A1), (F1 * .55, A1), (F1, A0), (F1, -A0 * .7), (F1 * .5, -A1 * .85), (F0 * .5, -A1 * .85), (F0, -A0 * .7))]
    g.kabuk([kes(-.006, .017, -.017, .006, .013), kes(.014, .023, -.021, .008, .014), kes(.034, .025, -.024, .008, .013), kes(.050, .0245, -.023, .006, .010)], {'L Hand': 1}, renk, alt=True, ust=True)
    for i, (fk, uz) in enumerate(((.0185, .046), (.0062, .051), (-.0062, .048), (-.0180, .038))):
        p = o + y * (.047 - .002 * (i == 3)) * b + f * fk * b; r = .0066 * b * (.9 if i == 3 else 1); yol, aci = [p], 0
        for j, (pay, ek) in enumerate(((.46, .5), (.32, 1.0), (.22, .8))): aci += kivrik * ek * D; yol.append(yol[-1] + (y * math.cos(aci) + a * math.sin(aci)) * uz * b * pay)
        w = lambda i2, j2, q, y0=p: {'L Finger1': 1} if i2 < 2 else {'L Finger11': 1}
        g.kabuk([halka(q, yon(yol, k), r * (1, 1, .95, .7)[k], r * (1, 1, .95, .7)[k], 5, on=tuple(f)) for k, q in enumerate(yol)], w, (lambda i2, j2: tirnak if tirnak and i2 == 2 else renk), ust=True)
    q0 = o + (y * .010 + f * .014 + a * .003) * b; q1 = o + (y * .030 + f * .030 + a * .010) * b; q2 = o + (y * .044 + f * .034 + a * .016) * b; q3 = o + (y * .055 + f * .033 + a * .020) * b
    g.boru([q0, q1, q2, q3], [(.0085 * b, .0095 * b), (.0085 * b, .0085 * b), (.0075 * b, .0075 * b), (.0048 * b, .005 * b)], 5, lambda i, j, p: {'L Hand': 1} if i == 0 else {'L Finger0': 1} if i == 1 else {'L Finger01': 1}, renk, alt=False, on=tuple(a))
    return g

def ayak(B, renk, taban, sis=0.0, burun=1.0, ucu=.0):
    """Çizme / ayakkabı: topuktan buruna halkalar; tabanı ayrı renk. ucu: burnun yukarı kalkması"""
    g = Ag(); x0, k = .072, 1 + sis; H = []; T = []
    #     y       yarı en  üst z  x kayması
    for y, e, z, dx in ((.046, .016, .046, -.001), (.036, .0245, .066, 0), (.012, .0265, .072, .001), (-.020, .0275, .062, .003), (-.056, .0315, .042, .005), (-.086, .0285, .031, .005), (-.106 * burun, .017, .024, .004)):
        e *= k; zz = z * (1 + sis * .5); u = ucu * yum((-y - .05) / .05); c = x0 + dx
        H.append([V(c + e * a, y, u + b) for a, b in ((-1, .011), (-.93, zz * .55), (-.5, zz * .95), (0, zz * 1.03), (.5, zz * .95), (.93, zz * .55), (1, .011))]); T.append([V(c + (e + .0022) * a, y - (.003 if y < -.08 else -.002 if y > .04 else 0), u + b) for a, b in ((-1, .012), (1, .012), (1, 0), (-1, 0))])
    w = lambda i, j, p: {'L Toe0': yum((-p.y - .045) / .03), 'L Foot': 1 - yum((-p.y - .045) / .03)}
    g.kabuk(H, w, renk, kapali=False)
    for h, t in ((H[0], False), (H[-1], True)):
        g.dis([g.nokta(p, w(0, 0, p)) for p in h], renk(0, 0) if callable(renk) else renk, merkez=(x0, -.03, .02))
    g.kabuk(T, w, taban, alt=True, ust=True); return g

def goz(B, ak='#e9e2d6', iris='#4a5560', kas='#3a2f2a', kizgin=.35, acik=1.0, kirpik='#2a1d1a'):
    """Göz, göz kapağı ve kaş (sol). kizgin: kaşın içe inmesi"""
    g = Ag(); w = {'Head': 1}; P = lambda u, t, s: B.kafa(u, t, s); h = .032 * acik; m = .508
    dis = [(m + .002, 11.5), (m + h * .95, 18), (m + h * .85, 27), (m - .002, 34), (m - h * .75, 27), (m - h * .8, 18)]
    n = [g.nokta(P(u, t, .0012), w) for u, t in dis]; g.dis(n, ak)
    r = [(m + h * .9 * math.cos(a * D), 22.5 + 5.6 * math.sin(a * D)) for a in range(0, 360, 60)]; g.dis([g.nokta(P(u, t, .0022), w) for u, t in r], iris)
    r = [(m + .002 + h * .42 * math.cos(a * D), 22.5 + 2.6 * math.sin(a * D)) for a in range(0, 360, 90)]; g.dis([g.nokta(P(u, t, .0029), w) for u, t in r], '#100c0e')
    g.dis([g.nokta(P(m + h * .55, 19.4, .0034), w), g.nokta(P(m + h * .55, 21.2, .0034), w), g.nokta(P(m + h * .1, 20.4, .0034), w)], '#ffffff')
    for (a, b, c, d) in (((m, 10.5), (m + h, 17.5), (m + h + .013, 17.5), (m + .012, 9.5)), ((m + h, 17.5), (m + h * .9, 27.5), (m + h * .9 + .014, 28), (m + h + .013, 17.5)), ((m + h * .9, 27.5), (m - .004, 36), (m + .010, 37.5), (m + h * .9 + .014, 28))): g.dis([g.nokta(P(u, t, .0036), w) for u, t in (a, b, c, d)], kirpik)
    ic, dis_ = .592 - .030 * kizgin, .606 + .012 * kizgin; L = [(ic, 7.5, .020), (kar(ic, dis_, .55) + .006, 20, .024), (dis_, 31, .018), (dis_ - .018, 41, .005)]
    H = [[P(u - e, t, .0005), P(u - e * .7, t, .0062), P(u + e * .7, t, .0062), P(u + e, t, .0005)] for u, t, e in L]; g.kabuk(H, w, kas, alt=True, ust=True); return g

def kulak(B, renk, sivri=0.0):
    """Kulak (sol). sivri: elf kulağı (0…1)"""
    g = Ag(); w = {'Head': 1}; P = lambda u, t, s: B.kafa(u, t, s) + V(0, 0, 0)
    on = [(.385, 89), (.44, 85), (.54, 84), (.585 + .115 * sivri, 90 + 12 * sivri), (.575 + .03 * sivri, 99), (.50, 102), (.42, 97)]; d = [.003, .002, .003, .006 + .022 * sivri, .0105, .0105, .006]
    dis = [g.nokta(P(u, t, s), w) for (u, t), s in zip(on, d)]; ic = [g.nokta(P(.49, 93, .004), w)]; kok = [g.nokta(P(u, min(t, 97), -.004), w) for u, t in on]
    for i in range(7): k = (i + 1) % 7; g.dis([dis[i], dis[k], ic[0]], ton(renk, .82)); g.dis([dis[k], dis[i], kok[i], kok[k]], renk)
    return g

def bas(B, ten, dudak=None, kes=1.0, boyun=True, alt=0.0, n=20):
    """Baş ve boyun derisi. kes: bu u'nun üstü (saçın altı) çizilmez, yalnızca arkada ve yanda"""
    g = Ag(); U = [.0, .045, .13, .20, .25, .32, .385, .44, .49, .54, .59, .65, .74, .83, .92, .985]; T = [360 * j / n for j in range(n)]
    H = [[B.kafa(u, t) for t in T] for u in U if u >= alt]
    def r(i, j):
        t = ((T[j] + 180 / n) + 180) % 360 - 180; u = U[i + 1]
        if u > kes and abs(t) > 60: return None
        return ton(ten, .93) if u < .1 else karis(ten, '#b4483a', .10) if .36 < u < .50 and 25 < abs(t) < 65 else ten
    g.kabuk(H, {'Head': 1}, r, alt=B.cene + V(0, .012, -.002), ust=B.kafa(1.0, 0) * .5 + B.kafa(1.0, 180) * .5)
    d = dudak or karis(ten, '#8e3b34', .42)
    for a, b, t, s, k in ((.212, .236, 15, .0030, 1), (.238, .262, 14, .0034, .86)): n1 = [g.nokta(B.kafa(a if k == 1 else (a + b) / 2 - .004, x, .0012), {'Head': 1}) for x in (-t, 0, t)]; n2 = [g.nokta(B.kafa(b if k < 1 else b, x, s), {'Head': 1}) for x in (-t * .5, 0, t * .5)]; [g.dis([n1[i], n1[i + 1], n2[i + 1], n2[i]], ton(d, k)) for i in (0, 1)]
    g.dis([g.nokta(B.kafa(u, t, .0036), {'Head': 1}) for u, t in ((.233, -15), (.231, 0), (.233, 15), (.240, 8), (.239, -8))], ton(d, .45))
    if boyun: g.kabuk([B.kesit(z, 0, 12, us=1) for z in (.822, .846, .870, .888)], lambda i, j, p: {'Neck': 1} if i < 2 else {'Neck': .5, 'Head': .5}, ton(ten, .9))
    return g

def sac(B, renk, cizgi, kalin=.012, satir=6, n=24, w=None, tutam=.004, tohum=3, tepe=0.0):
    """Saç kabuğu: cizgi(te) = saçın başladığı u. renk: hex ya da (s 0…1, te) → hex. tutam: düzensizlik. tepe: tepede ek yükseklik"""
    g = Ag(); z = random.Random(tohum); T = [360 * j / n for j in range(n)]; R = renk if callable(renk) else (lambda s, t: renk); aci = lambda t: (t + 180) % 360 - 180; H = []
    for i in range(satir + 1):
        s = i / satir; H.append([])
        for t in T:
            c = cizgi(aci(t)); u = kar(c, .972, s ** .92); k = kalin * (.16 + .84 * yum(s / .3)) + tepe * yum((s - .35) / .5) + (z.uniform(-1, 1) * tutam if 0 < i < satir else 0); H[-1].append(B.kafa(u, t, k))
    for h in H[:1]: h[:] = [B.kafa(cizgi(aci(t)) - .004, t, -.001) for t in T]
    ust = (B.kafa(1.0, 0) + B.kafa(1.0, 180)) * .5 + V(0, 0, (kalin + tepe) * .8); g.kabuk(H, w or {'Head': 1}, lambda i, j: R((i + .5) / satir, aci(T[j] + 180 / n)), ust=ust); return g

def tutam(B, renk, u0, te0, u1, te1, en, kal, kalk=.010, w=None, uc=.0):
    """Tek saç tutamı: kafada (u0, te0)'dan (u1, te1)'e yatan, ucu sivri kama"""
    a, b = B.kafa(u0, te0, kal * .3), B.kafa(u1, te1, kal * .6 + uc); o = (a + b) / 2 + (B.kafa((u0 + u1) / 2, (te0 + te1) / 2, kalk + .02) - B.kafa((u0 + u1) / 2, (te0 + te1) / 2, .02)); g = Ag(); m = B.cene + V(0, 0, .5 * B.KB)
    yol = [a, a.lerp(o, .55), o, o.lerp(b, .6)]; g.serit(yol, [(p - m).normalized() for p in yol], [en * .7, en, en * .9, en * .55], kal, w or {'Head': 1}, renk, uc=(b - yol[-1]).length); return g

def sakal(B, renk, ust, uzun=0.0, kalin=.006, yan=72, n=11, uc=.35, tohum=5, tutam_=.0015):
    """Sakal: ust(te) = üst sınırı (u). uzun: çeneden aşağı sarkan boy; kısa sakalda 0. renk: hex ya da (i, j) → hex"""
    g = Ag(); z = random.Random(tohum); T = [kar(-yan, yan, j / (n - 1)) for j in range(n)]; H = [[B.kafa(ust(t), t, .0004) for t in T], [B.kafa(kar(ust(t), .10, .35), t, kalin + z.uniform(-1, 1) * tutam_) for t in T], [B.kafa(kar(ust(t), .03, .85), t, kalin * 1.15 + z.uniform(-1, 1) * tutam_) for t in T]]
    if uzun:
        for k in (.33, .66, 1.0): H.append([B.kafa(.03, t * (1 - .35 * k), kalin * 1.5) * (1 - k * uc) + (B.kafa(.03, 0, kalin * 1.5)) * (k * uc) + V(z.uniform(-1, 1) * tutam_ * 3, -.010 * k, -uzun * k * (1 - .55 * (abs(t) / yan) ** 1.6) + z.uniform(-1, 1) * .006 * k) for t in T])
    son = [B.kafa(0, t, .0015) * .55 + (B.cene + V(0, .02, -.001)) * .45 for t in T] if not uzun else [V(p.x * .9, p.y + .022, p.z + .012) for p in H[-1]]; H.append(son)
    g.kabuk(H, (lambda i, j, p: {'Head': 1} if p.z > .84 else {'Head': .75, 'Spine1': .25}), renk, kapali=False); return g

def kemer(B, z, en, kal, renk, sis=.0, n=24, w=None, m='mat', us=.88):
    """Bel kemeri. z: sayı ya da te → z (sarkan kemer)"""
    Z = z if callable(z) else (lambda t: z); T = [360 * j / n for j in range(n)]; P = lambda t, dz, k: B.kesit(Z(t) + dz, sis + k, te=[t], us=us)[0]
    g = Ag(); g.kabuk([[P(t, a * en, b) for t in T] for a, b in ((-.5, -.002), (-.5, kal), (.5, kal), (.5, -.002))], w or B.wg, renk, m); return g

def toka(p, dis, olcu, w, renk, m='metal', yukari=(0, 0, 1)):
    """Dört köşe toka: çerçeve + dil"""
    d = dis.normalized(); u = V(yukari); u = (u - d * u.dot(d)).normalized(); y = u.cross(d).normalized(); e, h = olcu[0] / 2, olcu[1] / 2; k = min(e, h) * .42; g = Ag(); M = Matrix((( y.x, u.x, d.x, p.x), (y.y, u.y, d.y, p.y), (y.z, u.z, d.z, p.z), (0, 0, 0, 1)))
    for x, yy, a, b in ((0, h - k / 2, e * 2, k), (0, -h + k / 2, e * 2, k), (e - k / 2, 0, k, h * 2 - k), (-e + k / 2, 0, k, h * 2 - k), (e * .1, 0, e * 1.5, k * .6)): g.kutu((x, yy, 0), (a, b, k * .9), w, renk, m)
    return g.tasi(M)

def etek(B, z0, z1, ac, renk, sis=.010, sutun=28, satir=5, kivrim=.006, sayi=9, yirtik=0.0, panel=((0, 360, 0, 360),), ic=None, tohum=1, w=None, kalin=.0, uc=None, onArka=1.0, bas=.0, bel=None):
    """Etek, cübbe altı, tabar ucu. z0 → z1, uçta ac kadar genişler. panel: (üstte te0, te1, altta te0, te1) parçaları: araları yırtmaç.
    renk: hex ya da (s, te) → hex. kivrim / sayi: pli derinliği ve sayısı. yirtik: ucun düzensizliği. uc: alt kenar şeridinin rengi. onArka: önde / arkada açılma payı"""
    g = Ag(); z = random.Random(tohum); R = renk if callable(renk) else (lambda s, t: renk); W = w or (lambda i, j, p: B.we(p, z0, z1)); bz = bel or z0
    for a0, a1, b0, b1 in panel:
        n = max(2, round(sutun * abs(a1 - a0) / 360)); tam = abs(a1 - a0) >= 359.9; say = n if tam else n + 1; H = []; ek = [z.uniform(-1, 1) for _ in range(say)]; TT = []
        S = [i / satir for i in range(satir + 1)]
        if uc: S = S[:-1] + [kar(S[-2], 1, .55), 1]
        for s in S:
            h = []; TT.append([])
            for j in range(say):
                k = j / n; t = kar(kar(a0, a1, k), kar(b0, b1, k), s); p = B.kesit(bz, sis, te=[t])[0]; d = V(math.sin(t * D), -math.cos(t * D) * onArka, 0); g_ = ac * (s ** .85) + kivrim * s * math.cos(t * D * sayi + bas); zz = kar(z0, z1, s) + (ek[j] * yirtik * yum((s - .5) / .5)); h.append(V(p.x, p.y, 0) + d * g_ + V(0, 0, zz)); TT[-1].append(t)
            H.append(h)
        def rr(i, j, S=S, TT=TT):
            if uc and i == len(S) - 2: return uc
            return R((S[i] + S[i + 1]) / 2, (TT[i][j] + TT[i][min(j + 1, say - 1)]) / 2 if not (tam and j == n - 1) else TT[i][j] + 180 / n)
        g.kabuk(H, W, rr, kapali=tam, ic=ic or (lambda i, j: ton(rr(i, j), .55)))
    return g

def kol_kumas(B, t0, t1, sis, renk, satir=5, n=10, acil=0.0, kirisik=.0025, tohum=2, ic=None, ucu=None, m='mat', bas=0.0, sark=0.0, w=None):
    """Kol kumaşı (sol). acil: uçta genişleme (geniş kol), sark: uçta aşağı sarkma. ucu: son şeridin rengi"""
    g = Ag(); z = random.Random(tohum); H = []; S = [i / satir for i in range(satir + 1)]
    if ucu: S = S[:-1] + [kar(S[-2], 1, .5), 1]
    for i, s in enumerate(S):
        t = kar(t0, t1, s); h = B.kol(t, sis + acil * s ** 1.8 + (z.uniform(-1, 1) * kirisik if 0 < i < len(S) - 1 else 0), n, bas); d = B.elY; asagi = V(0, 0, -1); m0 = sum(h, V(0, 0, 0)) / n; H.append([p + asagi * sark * s ** 2 * max(0, .5 - (p - m0).normalized().z) for p in h])
    g.kabuk(H, w or (lambda i, j, p: B.wk(kar(t0, t1, S[i]))), lambda i, j: ucu if ucu and i == len(S) - 2 else renk(S[i], j) if callable(renk) else renk, m, ic=ic); return g

def bacak_kumas(B, t0, t1, sis, renk, satir=5, n=10, kirisik=.002, tohum=4, ic=None, m='mat', sis1=None):
    g = Ag(); z = random.Random(tohum); s1 = sis if sis1 is None else sis1
    g.kabuk([B.bacak(kar(t0, t1, i / satir), kar(sis, s1, i / satir) + (z.uniform(-1, 1) * kirisik if 0 < i < satir else 0), n) for i in range(satir + 1)], lambda i, j, p: B.wb(kar(t0, t1, i / satir)), lambda i, j: renk(i / satir, j) if callable(renk) else renk, m, ic=ic); return g

def bilezik(B, uzuv, T, renk, n=10, m='mat', w=None, bas=0.0, us=1.0):
    """Kolu / bacağı saran sert parça: T = [(t, sis)…] profili; ilk ve son halka içe kapanır. Manşet, dizlik, bileklik, çember"""
    f = B.kol if uzuv == 'kol' else B.bacak; W = B.wk if uzuv == 'kol' else B.wb; H = [f(t, k, n, bas, us) for t, k in T]; g = Ag(); g.kabuk(H, w or (lambda i, j, p: W(T[i][0])), renk, m); return g

def omuzluk(B, katlar, renk, kenar=None, n=14, m='metal', yari=140, w=None, kaldir=.0, us=1.0):
    """Omuz zırhı (sol): üst üste binen levhalar. katlar: [(t0, t1, r0, r1)…] (kol boyunca başı, sonu, yarıçapları). yari: dışa bakan yarım açı"""
    g = Ag(); W = w or {'L Clavicle': .45, 'L UpperArm': .55}; A, C = B.omuz, B.dirsek; d = (C - A).normalized(); dis = V(1, 0, .55); dis = (dis - d * dis.dot(d)).normalized(); T = [kar(-yari, yari, j / (n - 1)) for j in range(n)]; y = dis.cross(d).normalized()
    def hal(t, r): o = A + d * (t * .158) + V(0, 0, kaldir); return [o + (dis * math.cos(a * D) + y * math.sin(a * D) * .96) * r for a in T]
    for kk, (t0, t1, r0, r1) in enumerate(katlar):
        L = [hal(t0 + (t1 - t0) * s, r0 + (r1 - r0) * math.sin(s * math.pi / 2) ** .8) for s in (0, .25, .55, .85)] if kk == 0 else [hal(t0, r0), hal(kar(t0, t1, .8), kar(r0, r1, .85))]
        L += [hal(t1 - .012, r1 + .0035), hal(t1 + .012, r1 + .0035), hal(t1 + .012, r1 - .004), hal(t0 + (t1 - t0) * .5, kar(r0, r1, .5) - .006)]; k = len(L); c = kenar or ton(renk, 1.25)
        g.kabuk(L, W, lambda i, j, k=k, c=c: c if i in (k - 4, k - 3) or j in (0, n - 2) and i < k - 3 else ton(renk, .5) if i == k - 2 else renk, m, kapali=False, alt=(A + d * (t0 * .158 - .012) + V(0, 0, kaldir)) if kk == 0 else False)
    return g
