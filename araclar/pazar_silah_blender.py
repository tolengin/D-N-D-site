# -*- coding: utf-8 -*-
"""Pazarda silahçı ile zırhçının malları (e-<ad>.webp). Yardımcılar, kamera ve ışık pazar_esya_blender.py'den gelir; burada yalnızca yeni eşyalar vardır.
Silahlar küçük ahşap ayaklıkta, zırhlar mankende durur. Hepsi burada sıfırdan modellenir.

  python araclar/agir.py blender araclar/pazar_silah_blender.py -- PNG_KLASORU [adlar]     (ad yoksa hepsi)
  python araclar/pazar_silah_blender.py webp PNG_KLASORU HEDEF_KLASOR [adlar]              (384 px webp, ayrıca PNG_KLASORU/kontak.png)"""
import math, os, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
SILAHLAR = 'cekic savascekic gurz buyukbalta buyukkilic teber glaive mec pala kisakilic ucdisli cirit doven civilitopuz orak uzunyay elarbalet agirarbalet kamci kazma sapan dart buyuksopa'.split()
ZIRHLAR = 'kapitone percinli post zincirgomlek pullu gogusluk yarimplaka halkali lamali plaka'.split()
if len(sys.argv) > 1 and sys.argv[1] == 'webp' and len(sys.argv) < 5: sys.argv += SILAHLAR + ZIRHLAR
import pazar_esya_blender as E                  # webp kipinde iş burada yapılır ve biter
from pazar_esya_blender import R, T, D, renk, ag, orgu, elips, torna, pahli, boru, halka, kutu, silindir, top, levha, grup, ayaklik, bust, pul, pi, cos, sin
from mathutils import Matrix, Vector

# ---------- silah yardımcıları ----------
def kur(yap, L, tut=.42, uzak=.18, bosluk=.1, en=1.05, egim=18):
    """Kendi ekseninde (z boyunca) çizilen silahı yatırıp ayaklığa koyar."""
    grup(yap, T(0, 0, .16) @ D(egim, 'Y')); ayaklik(L, egim, uzak, tut, bosluk, en)
def kafa(K, mat, boya=None, z=0.):
    """x boyunca uzanan baş; K: (x, y eni, z boyu, z kayması). En sıfırsa sivri uç."""
    H = []
    for x, a, b, dz in K: H.append([(x, 0, z + dz)] if a <= 0 else [(x, p, z + dz + q) for p, q, _ in pahli(a, b, 0, min(a, b) * .22)])
    return orgu(H, mat, boya)
def agiz(dis, ic, t, yuz, pah, x=0., z=0., ayna=1):
    """Kenarı bilenmiş düz ağız: dış çizgi incedir, iç çizgi t kadar kabarık."""
    n = len(dis); v = [(x + ayna * p, 0, z + q) for p, q in dis] + [(x + ayna * p, -t, z + q) for p, q in ic] + [(x + ayna * p, t, z + q) for p, q in ic]
    f = [tuple(range(n, 2 * n)), tuple(range(3 * n - 1, 2 * n - 1, -1))] + [(i, (i + 1) % n, k + (i + 1) % n, k + i) for k in (n, 2 * n) for i in range(n)]
    return ag(v, f, [yuz, pah], [0, 0] + [1] * (2 * n))
def namlu(K, m1, m2):
    """Baklava kesitli namlu; K: (z, orta x, yarım en, yarım kalınlık), en 0 ise uç."""
    return orgu([[(c, 0, z)] if e <= 0 else [(c - e, 0, z), (c, -t, z), (c + e, 0, z), (c, t, z)] for z, c, e, t in K], [m1, m2], lambda i, j: int(j in (1, 2)))
def sap(L, r, mat, z0=0., n=8, egri=0.):
    k = len(r); return boru([(egri * sin(i * 2.1), 0, z0 + (L - z0) * i / (k - 1)) for i in range(k)], r, mat, n, boya=(lambda i, j: j % len(mat)) if isinstance(mat, list) else None)
def sargi(z0, z1, r, m1, m2, k=6, n=8):
    """Kabza sargısı: boğum boğum deri."""
    P = []
    for i in range(k): a = z0 + (z1 - z0) * i / k; b = (z1 - z0) / k; P += [(r * .9, a), (r * 1.08, a + b * .5)]
    torna(P + [(r * .9, z1)], [m1, m2], n, boya=lambda i, j: (i // 2) % 2 if i >= 0 else 0)
def bilezik(z, r, mat, h=.07, n=8): torna([(r * .92, z), (r * 1.12, z + h * .3), (r * 1.12, z + h * .7), (r * .92, z + h)], mat, n)
def koni(p, yon, boy, r, mat, n=5):
    p, d = Vector(p), Vector(yon).normalized(); boru([p, p + d * boy], [r, .004], mat, n)
def tahtalar(): c = R(); return [c['tahta3'], c['tahta']]
def yivli(): return renk('#dfe6ec', .3, .35), renk('#a3afb9', .35, .4)              # namlunun aydınlık ve gölgeli yüzü

# ---------- silahlar ----------
def cekic():
    c = R(); a, b = yivli()
    def yap():
        sap(1.72, [.115, .095, .09, .1], tahtalar()); sargi(.06, .62, .125, c['deri'], c['deri2'], 5); bilezik(.64, .115, c['altin']); torna([(.13, -.02), (.13, .06)], c['altin2'], 8)
        kafa([(-.62, .3, .07, -.03), (-.5, .3, .14, -.02), (-.2, .28, .32, 0), (-.13, .26, .3, 0)], [b, a], lambda i, j: int(i in (0, -1)), 1.5)
        kafa([(-.14, .32, .38, 0), (.14, .32, .38, 0)], b, None, 1.5)
        kafa([(.13, .24, .28, 0), (.24, .24, .28, 0), (.3, .36, .42, 0), (.5, .36, .42, 0), (.56, .28, .34, 0)], [b, a], lambda i, j: int(i in (2, 3, -2)), 1.5)
        torna([(.11, 1.66), (.12, 1.74), (.06, 1.8)], c['tahta3'], 8)
    kur(yap, 1.7, .5, .19, .11, 1.05)
def savascekic():
    c = R(); a, b = yivli()
    def yap():
        sap(2.0, [.08, .075, .075, .08], tahtalar()); sargi(.1, .72, .1, c['kirmizi'], renk('#8f2620'), 6); bilezik(.74, .09, c['altin']); torna([(.06, -.04), (.13, .0), (.13, .07), (.08, .11)], c['altin'], 8)
        for s in (-1, 1): kutu(0, s * .08, 1.5, .1, .03, .62, b)
        kutu(0, 0, 1.9, .27, .27, .34, b)
        kafa([(.12, .16, .2, 0), (.3, .16, .2, 0), (.38, .32, .38, 0), (.6, .32, .38, 0)], [b, a, c['altin']], lambda i, j: 1 if i in (2, -2) else 0, 1.9)
        for y in (-.09, .09):
            for z in (-.1, .1): koni((.59, y, 1.9 + z), (1, 0, 0), .12, .07, a, 4)
        kafa([(-.12, .18, .24, 0), (-.36, .15, .2, -.01), (-.6, .1, .14, -.07), (-.86, 0, 0, -.2)], [a, b], lambda i, j: j % 2, 1.9)
        torna([(.13, 2.06), (.09, 2.14), (.1, 2.2), (0, 2.62)], [b, a], 4, boya=lambda i, j: int(i == 2), faz=0)
    kur(yap, 2.2, .4, .19, .1)
def gurz():
    c = R(); a, b = yivli(); t = [renk('#b9c2c9', .25, .5), renk('#98a4ad', .25, .5)]
    def yap():
        sap(2.3, [.1, .09, .09, .1], tahtalar()); sargi(.08, .5, .115, c['deri'], c['deri2'], 5); sargi(.86, 1.2, .115, c['deri'], c['deri2'], 4); torna([(.13, -.04), (.15, .02), (.12, .08)], c['demir'], 8)
        kafa([(-.74, .5, .5, 0), (-.68, .62, .64, 0), (-.42, .62, .64, 0), (-.36, .52, .54, 0), (.36, .52, .54, 0), (.42, .62, .64, 0), (.68, .62, .64, 0), (.74, .5, .5, 0)], [t[1], a, t[0]], lambda i, j: 1 if i in (0, 1, 5, 6, -1, -2) else (0 if i == 3 else 2), 1.92)
        for x in (-.2, .2): kafa([(x - .06, .57, .59, 0), (x + .06, .57, .59, 0)], c['altin'], None, 1.92)
        torna([(.17, 2.18), (.17, 2.27), (.1, 2.33)], c['demir'], 8); torna([(.1, 1.5), (.15, 1.62)], c['demir'], 8)
        levha([(-.1, 1.92), (0, 1.8), (.1, 1.92), (0, 2.04)], -.29, .06, c['altin'])
    kur(yap, 2.35, .42, .2, .12, 1.3)
def buyukbalta():
    c = R(); a, b = yivli(); y = renk('#b3bec7', .35, .4)
    dis = [(.08, .15), (.26, .17), (.46, .34), (.6, .62), (.78, .36), (.86, 0), (.78, -.4), (.58, -.7), (.44, -.36), (.26, -.17), (.08, -.15)]; ic = [(.08, .11), (.26, .12), (.44, .25), (.56, .42), (.66, .27), (.71, 0), (.66, -.3), (.55, -.48), (.42, -.26), (.26, -.12), (.08, -.11)]
    def yap():
        sap(2.35, [.085, .08, .08, .085], tahtalar()); sargi(.1, .46, .1, c['deri'], c['deri2'], 4); sargi(.8, 1.12, .1, c['kirmizi'], renk('#8f2620'), 4); torna([(.12, -.04), (.13, .04), (.09, .1)], c['altin'], 8)
        for s in (1, -1): agiz(dis, ic, .075, y, a, 0, 1.86, s); levha([(s * .3, 1.86), (s * .4, 1.75), (s * .5, 1.86), (s * .4, 1.97)][::s], -.095, .19, c['altin'])
        torna([(.13, 1.62), (.15, 1.68), (.15, 2.04), (.13, 2.1)], b, 8); bilezik(1.6, .13, c['altin']); bilezik(2.05, .13, c['altin']); torna([(.09, 2.3), (.1, 2.36), (0, 2.56)], [b, a], 6)
    kur(yap, 2.4, .4, .19, .1, 1.2)
def buyukkilic():
    c = R(); a, b = yivli()
    def yap():
        namlu([(.86, 0, .13, .06), (1.08, 0, .13, .06), (1.12, 0, .185, .065), (2.2, 0, .15, .06), (2.62, 0, .11, .05), (2.9, 0, 0, 0)], a, b)
        for s in (-1, 1): agiz([(.08, 1.0), (.32, 1.24), (.16, 1.2), (.08, 1.2)], [(.09, 1.04), (.2, 1.17), (.15, 1.18), (.09, 1.18)], .035, a, b, ayna=s)
        boru([(0, -.066, 1.13), (0, -.064, 1.95)], [.034, .012], c['altin'], 4)
        sargi(.14, .46, .09, c['kirmizi'], renk('#8f2620'), 4); bilezik(.44, .09, c['altin']); sargi(.5, .78, .095, c['kirmizi'], renk('#8f2620'), 4); top(0, 0, .04, .14, c['altin'], 2, (1, .8, 1))
        boru([(-.56, 0, .98), (-.36, 0, .86), (0, 0, .82), (.36, 0, .86), (.56, 0, .98)], [.055, .065, .085, .065, .055], c['altin'], 7); [top(s * .57, 0, .99, .08, c['altin2']) for s in (-1, 1)]
    kur(yap, 2.8, .1, .17, .08, 1.0)
def teber():
    c = R(); a, b = yivli(); y = renk('#b3bec7', .35, .4)
    dis = [(.06, .22), (.3, .2), (.6, .42), (.72, .1), (.7, -.24), (.56, -.54), (.36, -.26), (.06, -.22)]; ic = [(.06, .16), (.3, .13), (.52, .24), (.57, .07), (.56, -.17), (.48, -.34), (.34, -.18), (.06, -.16)]
    def yap():
        sap(2.2, [.07, .068, .068, .07], tahtalar()); sargi(.95, 1.3, .085, c['kirmizi'], renk('#8f2620'), 4); torna([(.09, -.03), (.1, .05), (.07, .12)], c['demir'], 8)
        for s in (-1, 1): kutu(0, s * .07, 1.55, .09, .03, .5, b)
        grup(lambda: agiz(dis, ic, .07, y, a), T(0, 0, 2.05) @ Matrix.Diagonal((1.25, 1, 1.2, 1))); kafa([(-.06, .1, .26, 0), (-.28, .08, .17, 0), (-.5, .05, .1, -.07), (-.64, 0, 0, -.24)], [a, b], lambda i, j: j % 2, 2.05)
        torna([(.1, 1.8), (.12, 1.84), (.12, 2.26), (.1, 2.3)], b, 8); bilezik(1.78, .105, c['altin']); bilezik(2.24, .105, c['altin'])
        namlu([(2.28, 0, .05, .05), (2.42, 0, .12, .06), (2.6, 0, .09, .05), (3.05, 0, 0, 0)], a, b)
    kur(yap, 2.6, .4, .18, .09, .95)
def glaive():
    c = R(); a, b = yivli(); y = renk('#b3bec7', .35, .4)
    dis = [(-.09, 0), (.1, 0), (.2, .22), (.27, .5), (.26, .8), (.14, 1.08), (-.1, 1.3), (-.06, 1.0), (-.08, .7), (-.24, .62), (-.12, .5), (-.1, .25)]; ic = [(-.06, .02), (.05, .02), (.1, .24), (.15, .5), (.14, .77), (.06, .98), (-.05, 1.14), (-.03, .97), (-.05, .7), (-.12, .61), (-.08, .5), (-.07, .25)]
    def yap():
        sap(1.86, [.07, .068, .068, .07], [c['kirmizi'], renk('#a02a22')]); sargi(.85, 1.2, .085, c['krem'], c['bez2'], 4); torna([(.09, -.03), (.1, .06), (.07, .14)], c['altin'], 8)
        grup(lambda: agiz(dis, ic, .06, y, a), T(0, 0, 1.88) @ Matrix.Diagonal((1.35, 1, 1, 1))); torna([(.08, 1.62), (.12, 1.7), (.09, 1.8), (.14, 1.88), (.1, 1.94)], [c['altin'], c['altin2']], 8, boya=lambda i, j: i % 2)
        for x, e in ((-.05, -.16), (.05, .06)): torna([(.03, 0), (.075, -.12), (.09, -.34), (0, -.36)], c['kirmizi'], 6, x + e * .5, -.11, 1.68)
    kur(yap, 2.6, .36, .18, .09, .95)
def mec():
    c = R(); a, b = yivli(); g = c['altin']
    def yap():
        namlu([(.7, 0, .085, .06), (1.5, 0, .072, .055), (2.25, 0, .055, .045), (2.6, 0, 0, 0)], a, b); torna([(.05, -.03), (.1, .02), (.11, .1), (.05, .17)], g, 8); sargi(.15, .62, .085, c['kirmizi'], c['altin2'], 7)
        torna([(.31, .6), (.32, .63), (.3, .7), (.23, .78), (.11, .83), (.06, .84)], [g, c['gumus'], c['altin2']], 12, boya=lambda i, j: 0 if i < 1 else (1 if (i + j) % 2 else 1))
        for k in range(6): q = 2 * pi * k / 6 + .26; boru([(.31 * cos(q), .31 * sin(q), .67), (.24 * cos(q), .24 * sin(q), .79), (.11 * cos(q), .11 * sin(q), .85)], .022, g, 4)
        boru([(-.56, 0, .62), (-.3, 0, .57), (.3, 0, .57), (.56, 0, .62)], .038, g, 6); [top(x, 0, .62, .07, g) for x in (-.57, .57)]
        boru([(-.3, 0, .57), (-.36, 0, .38), (-.28, 0, .15), (-.06, 0, .05)], .036, g, 6)
    kur(yap, 2.4, .06, .17, .07, .95)
def pala():
    c = R(); a, b = yivli(); y = renk('#b3bec7', .35, .4); D1, D2, I1, I2 = [], [], [], []
    for i in range(10):                                                # sırt ve ağız: uca doğru genişleyip eğilen namlu
        t = i / 9; x = -.08 + .5 * t ** 2.1; z = .5 + 1.72 * t; e = (.2 + .16 * max(0, 1 - abs(t - .68) / .4)) * (1 if t < .8 else max(0, (1 - t) / .2) ** .7)
        D1.append((x, z)); D2.append((x + e, z - .12 * t)); I1.append((x + .02, z - .02 * t)); I2.append((x + e * .6, z - .1 * t))
    D1[-1], I1[-1] = (.46, 2.28), (.42, 2.14); D2, I2 = D2[:-1], I2[:-1]
    def yap():
        agiz(D1 + D2[::-1], I1 + I2[::-1], .05, y, a)
        sargi(.08, .42, .085, c['kirmizi'], renk('#8f2620'), 5); boru([(-.02, 0, .1), (-.05, 0, .0), (-.16, 0, -.03)], [.09, .11, .06], c['altin'], 7)
        boru([(-.42, 0, .56), (-.3, 0, .46), (0, 0, .46), (.3, 0, .46), (.42, 0, .36)], [.05, .06, .075, .06, .05], c['altin'], 7); [top(x, 0, z, .075, c['altin']) for x, z in ((-.43, .57), (.43, .35))]; top(0, -.08, .47, .06, renk('#2f7fe0', 0, .2, .4))
    kur(yap, 2.2, .1, .17, .07, .95)
def kisakilic():
    c = R(); a, b = yivli()
    def yap():
        namlu([(.5, 0, .17, .05), (.8, 0, .135, .055), (1.15, 0, .175, .055), (1.42, 0, .165, .05), (1.85, 0, 0, 0)], a, b)
        sargi(.12, .42, .09, c['deri3'], c['deri2'], 4); top(0, 0, .0, .15, c['altin'], 2, (1, .8, 1)); torna([(.12, .1), (.1, .14)], c['altin2'], 8)
        orgu([pahli(.5, .22, .4, .06), pahli(.56, .26, .46, .07), pahli(.46, .2, .55, .06)], [c['altin'], c['altin2']], lambda i, j: int(i < 1))
    kur(yap, 1.8, .13, .17, .08, .95)
def ucdisli():
    c = R(); a, b = yivli()
    def yap():
        sap(1.9, [.072, .068, .068, .072], tahtalar()); sargi(.85, 1.2, .088, renk('#3f86b5'), renk('#2d6688'), 4); torna([(.09, -.03), (.1, .05), (.07, .12)], c['altin'], 8)
        torna([(.09, 1.6), (.13, 1.68), (.1, 1.78), (.15, 1.88), (.12, 1.98)], [c['altin'], c['altin2']], 8, boya=lambda i, j: i % 2)
        boru([(-.42, 0, 2.34), (-.4, 0, 2.1), (-.24, 0, 1.96), (0, 0, 1.92), (.24, 0, 1.96), (.4, 0, 2.1), (.42, 0, 2.34)], [.055, .065, .07, .08, .07, .065, .055], a, 6); boru([(0, 0, 1.9), (0, 0, 2.46)], [.08, .06], a, 6)
        for x, z in ((-.42, 2.3), (0, 2.42), (.42, 2.3)): namlu([(z, x, .05, .05), (z + .06, x, .14, .05), (z + .2, x, .08, .045), (z + .5, x, 0, 0)], a, b)
    kur(yap, 2.6, .37, .18, .09, .95)
def cirit():
    c = R(); a, b = yivli()
    for x, y, e, m in ((-.26, .03, 7, c['kirmizi']), (.02, -.03, 18, renk('#3f86b5')), (.3, .03, 29, renk('#e0a63a'))):
        def yap():
            sap(2.05, [.05, .062, .062, .055], tahtalar(), 0, 7); sargi(.9, 1.22, .078, c['krem'], m, 4, 7); bilezik(1.9, .068, c['altin'], .1, 7); namlu([(1.98, 0, .045, .045), (2.12, 0, .115, .055), (2.3, 0, .085, .05), (2.62, 0, 0, 0)], a, b)
        grup(yap, T(x, y, .16) @ D(e, 'Y'))
    ayaklik(2.4, 18, .2, .42, .5, 1.35)
    for x in (-.26, .3): torna([(.13, .13), (.115, .24)], c['tahta2'], 8, x, .03)
def dikenli(r, mat, uc, boy, kal, n=1, M=None):
    top(0, 0, 0, r, mat, 2); import bpy; P = [v.co.copy() for v in ag_ico(n)]
    for p in P: koni(p.normalized() * r * .9, p, boy, kal, uc, 5)
def ag_ico(n):
    import bpy; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=n, radius=1); o = bpy.context.object; v = [q for q in o.data.vertices]; k = [type('N', (), {'co': q.co.copy()})() for q in v]; bpy.data.objects.remove(o); return k
def doven():
    c = R(); a, b = yivli(); L = 1.95
    def yap():
        sap(L, [.085, .08, .08, .09], tahtalar()); sargi(.1, .6, .105, c['deri'], c['deri2'], 5); torna([(.11, -.04), (.13, .03), (.09, .1)], c['demir'], 8); bilezik(.62, .1, c['altin'])
        torna([(.1, 1.66), (.12, 1.7), (.12, 1.96), (.08, 2.02), (0, 2.04)], b, 8); bilezik(1.64, .105, c['altin']); halka(0, 0, 2.1, .09, .032, a, 10, 5, D(90, 'X'))
    grup(yap, T(0, 0, .16) @ D(12, 'Y')); ayaklik(L, 12, .18, .42, .1, 1.5)
    t = T(0, 0, .16) @ D(12, 'Y') @ Vector((0, 0, 2.14)); Y = [t + Vector(p) for p in ((.06, 0, .03), (.2, -.02, .06), (.34, -.04, -.02), (.42, -.05, -.16), (.45, -.06, -.32), (.46, -.06, -.48))]
    for i, p in enumerate(Y):
        d = (Y[min(i + 1, 5)] - Y[max(i - 1, 0)]).normalized(); M = d.to_track_quat('X', 'Y').to_matrix().to_4x4() @ D(90 * (i % 2) + 45, 'X') @ Matrix.Diagonal((1.35, .85, 1, 1)); halka(*p, .085, .03, a, 10, 5, M)
    grup(lambda: dikenli(.3, b, a, .22, .085), T(*(Y[-1] + Vector((0, 0, -.4)))) @ D(20, 'Y'))
def civilitopuz():
    c = R(); a, b = yivli()
    def yap():
        sap(1.6, [.09, .085, .085, .09], tahtalar()); sargi(.1, .62, .108, c['deri'], c['deri2'], 5); torna([(.11, -.04), (.14, .03), (.09, .1)], c['altin'], 8); bilezik(.64, .1, c['altin'])
        torna([(.1, 1.25), (.13, 1.3), (.12, 1.5), (.2, 1.62)], b, 8); bilezik(1.22, .11, c['altin']); grup(lambda: dikenli(.4, b, a, .3, .11), T(0, 0, 1.92) @ D(0, 'Y')); 
    kur(yap, 2.1, .36, .19, .1, 1.1)
def orak():
    c = R(); a, b = yivli(); y = renk('#b3bec7', .35, .4); C = Vector((.1, 1.5)); Do, Di, Io, Ii = [], [], [], []
    for i in range(17):
        t = i / 16; q = math.radians(-100 - 235 * t); w = .1 + .2 * sin(pi * min(1, t * 1.15)) if t < .85 else .0 + .19 * (1 - t) / .15; r = .72
        u = Vector((cos(q), sin(q))); Do.append(tuple(C + u * r)); Di.append(tuple(C + u * (r - w))); Io.append(tuple(C + u * (r - w * .12))); Ii.append(tuple(C + u * (r - w * .55)))
    def yap():
        agiz(Do + Di[:-1][::-1], Io + Ii[:-1][::-1], .045, y, a); boru([(0, 0, 0), (.02, 0, .2), (-.01, 0, .42), (0, 0, .68)], [.12, .1, .11, .09], tahtalar(), 8, boya=lambda i, j: j % 2); torna([(.1, -.03), (.14, .02), (.12, .08)], c['altin2'], 8); bilezik(.62, .095, c['altin'], .1); torna([(.085, .7), (.06, .84)], b, 7)
    kur(yap, 2.0, .16, .18, .1, 1.05, 12)
def uzunyay():
    c = R(); L = 3.1; n = 18; K = [renk('#e8c98c'), renk('#d08a48'), renk('#b9703a')]
    def yap():
        def x(t): return .3 - .62 * abs(2 * t - 1) ** 2.1
        Y = [(x(i / n), 0, L * i / n) for i in range(n + 1)]; boru(Y, [.05 + .055 * sin(pi * i / n) ** .8 for i in range(n + 1)], K, 6, boya=lambda i, j: (0, 1, 2, 2, 1, 0)[j % 6])
        for s, z in ((1, 0), (-1, L)): boru([(-.31, 0, z + s * .1), (-.325, 0, z), (-.4, 0, z - s * .09)], [.055, .05, .015], c['krem'], 6)
        boru([(-.325, 0, .03), (-.325, 0, L - .03)], .028, c['krem'], 4)
        for z0, z1, m1, m2 in ((L / 2 - .2, L / 2 + .2, c['kirmizi'], renk('#8f2620')),): grup(lambda: sargi(z0, z1, .125, m1, m2, 5), T(.3, 0, 0))
        for z in (.55, .62, 1.12, L - 1.12, L - .62, L - .55): t = z / L; halka(x(t), 0, z, .1, .026, c['altin'], 8, 4)
        boru([(-.325, 0, L / 2 - .12), (-.325, 0, L / 2 + .12)], .042, c['kirmizi'], 5)
    grup(yap, T(.1, 0, .22) @ D(10, 'Y')); ayaklik(L, 10, .2, .5, .3, 1.15)
    # yanında duran uzun ok: yayın boyunu gösterir
    grup(lambda: (E.ok(0, 0, -1.5, .0, c['kirmizi'])), T(1.08, -.06, 1.62) @ D(13, 'Y')); namlu_ = (T(1.08, -.06, 1.62) @ D(13, 'Y') @ Vector((0, 0, -1.5))); torna([(.09, .13), (.08, .22)], c['tahta2'], 8, namlu_.x, namlu_.y)
def arbalet_yay(x, z, g, m, r, ip, z_ip, uc=None):
    """Yay kolu (eğik), kiriş ve uçları."""
    boru([(x * u, 0, z - g * abs(u) ** 2) for u in (-1, -.8, -.55, -.25, 0, .25, .55, .8, 1)], [r * k for k in (.5, .7, .9, 1.05, 1.1, 1.05, .9, .7, .5)], m, 6, boya=lambda i, j: j % len(m))
    boru([(-x, 0, z - g), (0, -.09, z_ip), (x, 0, z - g)], .022, ip, 5)
    for s in (-1, 1): top(s * x, 0, z - g, r * .95, uc or ip)
def elarbalet():
    c = R(); a, b = yivli(); t1, t2 = c['tahta3'], c['tahta']
    def yap():                                                         # z namlu yönü, -y üst, +y kabza tarafı
        orgu([pahli(.17, .2, 0, .04), pahli(.2, .24, .12, .05), pahli(.17, .2, .7, .04), pahli(.16, .18, 1.32, .04)], [t1, t2], lambda i, j: j % 2)
        boru([(0, .06, .2), (0, .24, .12), (0, .46, -.02), (0, .62, -.1)], [.1, .1, .105, .13], [c['kirmizi'], renk('#8f2620')], 8, boya=lambda i, j: i % 2); top(0, .64, -.11, .12, c['altin'])
        boru([(0, .1, .62), (0, .3, .6), (0, .34, .44), (0, .2, .32)], .025, c['altin'], 5); boru([(0, .1, .5), (0, .22, .46)], .025, b, 4)
        kutu(0, 0, 1.18, .26, .3, .16, c['altin']); arbalet_yay(.78, 1.24, .34, [a, b], .075, c['krem'], .56, c['altin']); torna([(.07, .48), (.07, .62)], c['altin2'], 7, 0, -.1)
        silindir((0, -.13, .6), (0, -.13, 1.42), .028, c['krem'], 5); koni((0, -.13, 1.4), (0, 0, 1), .2, .06, a, 4)
    c2 = T(-.1, 0, 1.42) @ D(62, 'Y') @ D(-52, 'Z') @ T(0, 0, -.62); grup(yap, c2)
    orgu([pahli(1.15, .7, 0, .1), pahli(1.15, .7, .1, .1), pahli(1.05, .6, .15, .08)], c['tahta']); torna([(.17, .13), (.14, .26)], c['tahta2'], 8); silindir((0, 0, .1), (0, .02, 1.2), .07, c['tahta2'], 7)
    q = T(-.1, 0, 1.42) @ D(62, 'Y'); boru([Vector((-.2, -.12, 1.32)), Vector((-.1, 0, 1.2)), Vector((.1, 0, 1.14)), Vector((.24, .1, 1.2))], .05, c['tahta3'], 6)
def agirarbalet():
    c = R(); a, b = yivli(); d1, d2 = renk('#8f4f2a'), renk('#a9632f')
    def yap():
        orgu([pahli(.36, .3, 0, .06), pahli(.34, .3, .3, .06), pahli(.24, .26, .7, .05), pahli(.26, .28, 1.95, .05)], [d2, d1], lambda i, j: j % 2)
        for z in (.16, .8, 1.5): orgu([pahli(.33 if z < .5 else .29, .34, z, .06), pahli(.33 if z < .5 else .29, .34, z + .09, .06)], c['altin'])
        kutu(0, 0, 1.92, .44, .4, .24, b); arbalet_yay(1.02, 2.0, .42, [a, renk('#c2ccd4', .35, .4), b], .125, c['krem'], 1.02, c['altin'])
        for s in (-1, 1): boru([(s * .1, -.16, 1.78), (s * .24, -.1, 2.08)], .04, c['ip'], 5); boru([(s * .24, -.1, 1.78), (s * .1, -.16, 2.08)], .04, c['ip'], 5)
        boru([(-.12, 0, 2.0), (-.2, 0, 2.2), (-.16, 0, 2.42), (.16, 0, 2.42), (.2, 0, 2.2), (.12, 0, 2.0)], .04, b, 5)
        torna([(.1, .94), (.1, 1.08)], c['altin2'], 8, 0, -.14); silindir((0, -.18, 1.1), (0, -.18, 2.05), .04, c['tahta3'], 6); koni((0, -.18, 2.05), (0, 0, 1), .26, .085, a, 4)
        # dipteki çıkrık: iki kollu makara ve ipi
        silindir((-.34, -.24, .42), (.34, -.24, .42), .09, c['demir'], 8); [silindir((s * .1 - .03, -.24, .42), (s * .1 + .03, -.24, .42), .12, c['altin'], 8) for s in (-1, 1)]
        for s in (-1, 1): boru([(s * .34, -.24, .42), (s * .4, -.24, .42), (s * .42, -.24 - .06, .42 + s * .3), (s * .68, -.3, .42 + s * .3)], [.045, .045, .04, .04], a, 6); silindir((s * .5, -.3, .42 + s * .3), (s * .74, -.3, .42 + s * .3), .065, c['tahta3'], 7); boru([(s * .05, -.32, .44), (s * .05, -.2, 1.0)], .022, c['krem'], 4)
    kur(yap, 2.3, .28, .3, .17, 1.3)
def kamci():
    c = R(); m = [c['deri3'], c['deri'], renk('#d9a566')]; n = 26
    def yap():
        Y, r = [], []
        for i in range(int(n * 3.6)):
            q = 2 * pi * i / n - .6; k = i / n; R0 = .82 - .035 * k + .03 * sin(q * 2.3); Y.append(((R0 * cos(q)) * 1.0, -.2 + .13 * (k % 4) + .03 * sin(3 * q), 1.3 + R0 * sin(q) * .95 - .05 * k)); r.append(.105 - .013 * k)
        Y += [(-.62, .1, .5), (-.8, -.1, .22), (-.98, -.34, .1), (-1.12, -.52, .07)]; r += [.055, .048, .04, .035]; boru(Y, r, m, 6, .5, boya=lambda i, j: max(j, 0) % 3)
        koni((-1.12, -.52, .07), (-.5, -.2, -.05), .28, .06, c['kirmizi'], 5)
        a, b = Vector((.62, -.3, .62)), Vector((-.36, -.46, 1.72)); M = T(*a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = (b - a).length
        grup(lambda: (sargi(0, L, .125, c['kirmizi'], renk('#8f2620'), 9), bilezik(-.04, .13, c['altin'], .12), bilezik(L - .06, .13, c['altin'], .1), top(0, 0, L + .12, .15, c['altin'], 2)), M)
        boru([a, (.74, -.26, .72), (.78, -.22, .98)], [.1, .1, .1], m, 6, .5, boya=lambda i, j: max(j, 0) % 3)
        halka(-.02, 0, 2.08, .22, .045, c['krem'], 10, 5, D(90, 'Y') @ Matrix.Diagonal((1, 1.6, 1, 1)))
    grup(yap, T(0, 0, .02)); orgu([pahli(1.3, .7, 0, .1, 0, .16), pahli(1.3, .7, .1, .1, 0, .16), pahli(1.2, .6, .15, .08, 0, .16)], c['tahta'])
    silindir((0, .46, .1), (0, .46, 2.3), .085, c['tahta2'], 7); torna([(.13, 2.26), (.14, 2.34), (.06, 2.44)], c['tahta3'], 8, 0, .46); silindir((0, .5, 1.94), (0, -.36, 2.0), .07, c['tahta3'], 7)
def kazma():
    c = R(); a, b = yivli()
    def yap():
        sap(2.05, [.085, .08, .08, .09], tahtalar()); sargi(.1, .66, .105, c['deri'], c['deri2'], 5); torna([(.11, -.04), (.13, .03), (.09, .1)], c['altin'], 8); bilezik(.68, .1, c['altin'])
        for s in (-1, 1): kutu(0, s * .085, 1.5, .11, .03, .5, b)
        kutu(0, 0, 1.86, .28, .28, .32, b); kafa([(.12, .2, .27, 0), (.4, .17, .22, -.01), (.7, .13, .16, -.08), (.95, .08, .1, -.2), (1.16, 0, 0, -.38)], [a, b], lambda i, j: int(j in (0, 1, 7)), 1.86)
        kafa([(-.12, .16, .2, 0), (-.28, .16, .2, 0), (-.34, .28, .32, 0), (-.5, .28, .32, 0), (-.54, .2, .24, 0)], [b, a], lambda i, j: int(i in (2, -2)), 1.86); torna([(.12, 2.02), (.13, 2.08), (.05, 2.16)], c['altin'], 8)
    kur(yap, 2.1, .4, .19, .1, 1.15)
def sapan():
    c = R(); tas = [renk('#b9bfc0'), renk('#9aa3a6'), renk('#d0d3cf')]; d = c['deri3']; p = Vector((.0, -.1, .0))
    orgu([pahli(1.7, .95, 0, .12, .1, .05), pahli(1.7, .95, .1, .12, .1, .05), pahli(1.58, .84, .15, .1, .1, .05)], c['tahta'])
    silindir((-.05, .3, .1), (-.05, .3, 2.22), .085, c['tahta2'], 7); torna([(.14, .13), (.13, .24)], c['tahta2'], 8, -.05, .3); torna([(.13, 2.18), (.14, 2.26), (.06, 2.36)], c['tahta3'], 8, -.05, .3); silindir((-.05, .34, 2.0), (-.05, -.3, 2.06), .07, c['tahta3'], 7)
    m = [c['ip'], c['ip2'], renk('#e8cd92')]
    for s in (-1, 1): boru([(-.05, -.12 + .06 * s, 2.13), (-.05 + s * .16, -.14, 1.98), (-.05 + s * .3, -.16, 1.6), (-.05 + s * .42, -.18, 1.12)], .058, m, 6, .6, boya=lambda i, j: max(j, 0) % 3)
    # kösele yuva: iki ucu iplere bağlı beşik, içinde taş
    H = []
    for i in range(9):
        t = -1 + i / 4; w = .06 + .26 * (1 - t * t) ** .7; cx, cz = -.05 + .46 * t, .74 + .42 * t * t; H.append([(cx, -.2 + w * u, cz + (.62 * u * u) * w * 1.1) for u in (-1, -.5, 0, .5, 1)])
    o = orgu(H, [d, c['deri'], c['deri2']], lambda i, j: (i + j) % 2, (0, 0), False); o.modifiers.new('k', 'SOLIDIFY').thickness = .05
    top(-.05, -.2, .98, .25, tas[0], 2, (1.05, .95, .95)); [halka(-.05 + s * .43, -.18, 1.12, .07, .04, c['kirmizi'], 8, 5, D(12 * s, 'Y')) for s in (-1, 1)]
    boru([(-.02, -.2, 2.1), (.2, -.24, 1.95), (.55, -.22, 1.75), (.7, -.2, 1.45)], .05, m, 6, .6, boya=lambda i, j: max(j, 0) % 3); halka(.72, -.2, 1.28, .13, .042, c['ip'], 10, 5, D(80, 'X'))
    for x, y, z, r, k in ((.55, -.1, .33, .2, 1), (.22, -.24, .3, .16, 2), (.72, .2, .31, .18, 0), (.5, .1, .58, .17, 2), (-.5, -.14, .3, .16, 1)): top(x, y, z, r, tas[k], 1, (1.1, 1, .88))
def dart():
    c = R(); a, b = yivli()
    orgu([pahli(1.35, .8, 0, .12), pahli(1.4, .84, .1, .12), pahli(1.4, .84, .34, .12), pahli(1.28, .72, .42, .1)], [c['tahta'], c['tahta3'], c['altin2']], lambda i, j: int(i in (2, -2)))
    for x, y, e, m in ((-.38, .04, -13, c['kirmizi']), (.02, -.1, 3, c['krem']), (.4, .04, 18, renk('#e0a63a'))):
        def yap():
            sap(1.5, [.05, .055, .06], [c['tahta3'], c['tahta']], .1, 7); torna([(.07, 1.02), (.11, 1.12), (.11, 1.36), (.07, 1.5)], [b, c['altin']], 8, boya=lambda i, j: int(i == 1)); namlu([(1.48, 0, .06, .06), (1.6, 0, .11, .07), (2.05, 0, 0, 0)], a, b)
            for k in range(4):
                q = pi / 4 * 0 + k * pi / 2 + .5; dx, dy = cos(q) * .24, sin(q) * .24
                o = ag([(0, 0, .92), (dx * .5, dy * .5, .8), (dx, dy, .5), (dx, dy, .3), (0, 0, .42)], [tuple(range(5))], m); o.modifiers.new('k', 'SOLIDIFY').thickness = .025
        grup(yap, T(x, y, .3) @ D(e, 'Y')); torna([(.1, .41), (.09, .47)], c['tahta2'], 8, x, y)
def buyuksopa():
    c = R(); t = [renk('#b87c45'), renk('#a06a38'), renk('#c98f55')]
    def yap():
        boru([(0, 0, 0), (.01, 0, .3), (-.02, 0, .7), (.02, 0, 1.1), (.0, 0, 1.45), (.03, 0, 1.85), (.02, 0, 2.2), (0, 0, 2.38)], [.12, .1, .125, .19, .26, .34, .35, .2], t, 9, .12, boya=lambda i, j: max(0, j) * 7 % 3); sargi(.08, .56, .13, c['deri'], c['deri2'], 5)
        for z, r in ((1.42, .265), (2.06, .365)): torna([(r, z), (r * 1.06, z + .03), (r * 1.06, z + .12), (r, z + .15)], c['celik'], 10, .02)
        for z, r, f in ((1.7, .315, 0), (1.9, .35, .5)):
            for k in range(7): q = 2 * pi * (k + f) / 7; koni((.02 + r * .9 * cos(q), r * .9 * sin(q), z), (cos(q), sin(q), .1), .2, .07, c['gumus'], 5)
        for x, y, z, r in ((.1, -.09, .82, .07), (-.14, -.12, 1.12, .08), (.2, -.1, 1.22, .07)): top(x, y, z, r, t[1])
    kur(yap, 2.35, .38, .24, .14, 1.15)

# ---------- zırh yardımcıları ----------
def ara(L, t):
    t = min(max(t, 0), .9999) * (len(L) - 1); i = int(t); return [p + (q - p) * (t - i) for p, q in zip(L[i], L[i + 1])]
def govde_yuzey(P):
    def S(u, v): a, b, z = ara(P, v); return Vector((a * cos(2 * pi * u), b * sin(2 * pi * u), z))
    S.yon, S.asagi = -1, False; return S
def kol_yuzey(s, K=((.46, 1.74, .27), (.72, 1.66, .29), (.95, 1.42, .29), (1.06, 1.24, .3))):
    def S(u, v):
        x, z, r = ara(K, v); d = Vector((.42, 0, -.4)).normalized() if v < .45 else Vector((.45, 0, -.8)).normalized(); w = Vector((-d.z, 0, d.x)); p = Vector((x, 0, z)) + (w * cos(2 * pi * u) + Vector((0, 1, 0)) * sin(2 * pi * u)) * r; p.x *= s; return p
    S.yon, S.asagi = s, True; return S
def yer(S, u, v, don=0):
    """Yüzeydeki noktada duran eksen takımı: -y dışarı, z yukarı."""
    e = .004; t = S(u + e, v) - S(u - e, v); y = S(u, min(v + e, .999)) - S(u, max(v - e, 0)); n = (y.cross(t)).normalized() * S.yon; z = (-y if S.asagi else y).normalized(); x = (-n).cross(z)
    M = Matrix((x, -n, z)).transposed().to_4x4(); M.translation = S(u, v); return M @ D(don, 'Y')
def kapla(S, yerler, cizgi, orta, mat, no):
    """Her yere aynı küçük parçayı (pul, tutam) koyar; tek ağ olur. cizgi: (x, dışarı, z) kenar noktaları, orta: kabaran nokta."""
    v, f, k = [], [], []
    for i, (u, w, olc, don) in enumerate(yerler):
        M = yer(S, u, w, don); b = len(v); n = len(cizgi); v += [M @ Vector((x * olc, -d, z * olc)) for x, d, z in (*cizgi, orta)]; f += [(b + j, b + (j + 1) % n, b + n) for j in range(n)]; k += [no(i)] * n
    ag(v, f, mat, k)
def sira(nu, nv, v0=0., v1=1., u0=0., u1=1.): return [(u0 + (u1 - u0) * (i + .5 * (j % 2)) / nu, v0 + (v1 - v0) * j / (nv - 1), 1, 0) for j in range(nv) for i in range(nu)]
def kutle(P, mat, n=16, boya=None, kapak=(1, 0), faz=0.): return orgu([elips(a, b, z, n, faz) for a, b, z in P], mat, boya, kapak)
def kol_kutle(S, mat, r=1., son=.95): orgu([[S(i / 12, v) * r + Vector((0, 0, .02 * (r < 1))) for i in range(12)] for v in (0, .33, .66, son)], mat, lambda i, j: int(i == -2))
def kemer(z, a, b, mat, toka=None, h=.12, y=None):
    c = R(); orgu([elips(a, b, q, 14, pi / 14) for q in (z, z + h)], mat); y = y or -b - .02; kutu(0, y, z + h / 2, .24, .06, .2, toka or c['altin']); kutu(0, y - .03, z + h / 2, .11, .04, .09, mat)
def omuz(katlar, egim, kenar, basik=1.05, n=10):
    """Üst üste binen omuz kapakları; katlar: (x, z, r, malzeme)."""
    for s in (-1, 1):
        for x, z, r, m in katlar:
            grup(lambda: (torna([(r * 1.0, -.04), (r * 1.0, .07), (r * .76, .22), (r * .4, .3), (0, .32)], m, n, basik=basik), torna([(r * 1.0, -.07), (r * 1.06, -.05), (r * 1.06, .01), (r * .98, .02)], kenar, n, basik=basik)), T(s * x, 0, z) @ D(s * egim, 'Y'))
G2 = [(.50, .33, .95), (.56, .37, 1.15), (.68, .45, 1.45), (.70, .44, 1.65), (.62, .34, 1.86), (.36, .25, 1.99)]
def ab(z, ek=0.):
    for p, q in zip(G2, G2[1:]):
        if z <= q[2] or q is G2[-1]: t = min(1, max(-.6, (z - p[2]) / (q[2] - p[2]))); return p[0] + (q[0] - p[0]) * t + ek, p[1] + (q[1] - p[1]) * t + ek
def gogus(m1, m2, kenar, z0=1.0, ek=.05, sirt=.09, satir=7, bel=None):
    """Göğüs plakası: ortası sırtlı, boynu ve kolları oyuk kabuk; kenarı kabartma şeritli."""
    n = 16; H = []; acilar = [math.radians(-205 + 230 * i / n) for i in range(n + 1)]
    def ust(q):
        d = abs(math.degrees(q) + 90); return 1.74 + .16 * min(1, d / 34) ** 1.5 if d <= 34 else (1.9 - .42 * min(1, (d - 34) / 36) ** .8 if d < 70 else 1.48)
    for k in range(satir + 1):
        h = []
        for q in acilar:
            z = z0 + (ust(q) - z0) * k / satir; a, b = ab(z, ek); g = math.exp(-((math.degrees(q) + 90) / 16) ** 2) * sirt * sin(pi * min(1, max(.12, (z - z0 + .1) / .95))) + .03 * math.exp(-((abs(math.degrees(q) + 90) - 38) / 16) ** 2) * math.exp(-((z - 1.52) / .16) ** 2); h.append((a * cos(q) * (1 + g * .3), b * sin(q) - g, z))
        H.append(h)
    o = orgu(H, [m1, m2], lambda i, j: 0, (0, 0), False); o.modifiers.new('k', 'SOLIDIFY').thickness = .035
    boru(H[-1], .034, kenar, 6); boru(H[0], .036, kenar, 6); return H
def etek(n, m1, m2, w, h, a=.56, b=.4, z=1.0, egim=-14, on=None):
    """Belden sarkan plakalar."""
    for i in range(n):
        q = 2 * pi * (i + .5) / n; M = T(a * cos(q), b * sin(q), 0) @ Matrix.Rotation(math.atan2(sin(q) / b, cos(q) / a) + pi / 2, 4, 'Z') @ T(0, 0, z) @ D(egim, 'X'); m = m1 if i % 2 else m2
        grup(lambda: (levha([(-w, 0), (-w * 1.05, -h * .8), (0, -h), (w * 1.05, -h * .8), (w, 0)], -.03, .05, m), on() if on else None), M)

# ---------- zırhlar ----------
def kapitone():
    c = R(); bust(); m = [renk('#ecdcb2'), renk('#dcc794'), renk('#f4e8c8')]; k = renk('#a83a30')
    P = [(.62, .45, .62), (.6, .42, .85), (.56, .38, 1.04), (.6, .4, 1.18), (.72, .48, 1.45), (.74, .47, 1.65), (.65, .37, 1.86), (.39, .28, 1.99)]; S = govde_yuzey(P)
    kutle([(a * .96, b * .96, z) for a, b, z in P], m[1]); pul(S, 13, 13, m, .075, lambda i, j: (i * 2 + j) % 3)
    for s in (-1, 1): K = kol_yuzey(s); kol_kutle(K, [m[1], c['tahta2']], .985); pul(K, 8, 8, m, .06, lambda i, j: (i * 2 + j) % 3); boru([K(i / 14, .95) for i in range(14)], .05, k, 5, kapali=True)
    halka(0, 0, 2.0, .39, .075, k, 14, 6, basik=.72); boru([(a * cos(q), b * sin(q), .62) for a, b in ((.62, .45),) for q in (2 * pi * i / 18 for i in range(18))], .05, k, 5, kapali=True)
    boru([(0, S(.75, v).y - .05, S(.75, v).z) for v in (i / 9 for i in range(10))], .045, k, 5)
    for v in (.32, .47, .62, .77, .9): p = S(.75, v); boru([(-.15, p.y - .06, p.z), (.0, p.y - .1, p.z), (.15, p.y - .06, p.z)], .032, k, 5); top(.0, p.y - .11, p.z, .055, c['altin'])
    kemer(1.0, .61, .43, c['deri2'])
def percinli():
    c = R(); bust(); d1, d2, d3, k = renk('#9a5a30'), renk('#7d4525'), renk('#b3703e'), c['koyuderi']; g = renk('#eef2f5', .3, .3)
    P = [(.6, .44, .66), (.56, .39, .92), (.54, .37, 1.04), (.58, .39, 1.16), (.7, .47, 1.45), (.72, .46, 1.65), (.63, .36, 1.86), (.37, .26, 1.99)]; S = govde_yuzey(P); kutle(P, [d1, d2], 16, lambda i, j: int(i in (0, 1)))
    def percin(S, yerler, r):
        for u, v, _, _ in yerler: top(*S(u, v), r, g, 1)
    percin(S, sira(14, 9, .06, .9), .04)
    for s in (-1, 1): K = kol_yuzey(s, ((.46, 1.74, .27), (.68, 1.68, .3), (.88, 1.5, .3), (.97, 1.34, .31))); kol_kutle(K, [d3, k], 1, .97); percin(K, sira(9, 4, .3, .85), .04); boru([K(i / 14, .97) for i in range(14)], .04, k, 5, kapali=True)
    halka(0, 0, 2.0, .37, .06, k, 14, 5, basik=.72); halka(0, 0, .66, .6, .035, k, 16, 5, basik=.73); kemer(1.0, .59, .42, k, renk('#d3dbe2', .35, .35))
    for z in (1.3, 1.42, 1.54, 1.66): boru([(-.1, -ab(z)[1] - .05, z - .05), (.1, -ab(z)[1] - .05, z + .05)], .022, c['krem'], 4); boru([(.1, -ab(z)[1] - .05, z - .05), (-.1, -ab(z)[1] - .05, z + .05)], .022, c['krem'], 4)
def post():
    c = R(); bust(); random.seed(5); m = [renk('#a87a4c'), renk('#8d6239'), renk('#c59a68'), renk('#b98a58')]; ac = [renk('#e3cfa6'), renk('#cdb27f'), renk('#f0e2c2')]; d = renk('#8c4d28')
    P = [(.6, .44, .72), (.57, .4, .95), (.58, .39, 1.14), (.7, .47, 1.45), (.72, .46, 1.65), (.63, .36, 1.86), (.38, .27, 1.99)]; S = govde_yuzey(P); kutle(P, m[1])
    tut = [(-.075, .015, .1), (-.085, .06, -.04), (0, .13, -.24), (.085, .06, -.04), (.075, .015, .1)]
    def yerler(nu, nv, v0, v1, o): return [(u + random.uniform(-.008, .008), v, o * random.uniform(.85, 1.25), random.uniform(-16, 16)) for u, v, _, _ in sira(nu, nv, v0, v1)]
    kapla(S, yerler(20, 9, .04, .8, 1.1), tut, (0, .1, .0), m, lambda i: random.randrange(4))
    # omuzlara atılmış açık renkli kürk
    Q = [(.86, .56, 1.56), (.84, .52, 1.74), (.7, .42, 1.9), (.44, .32, 2.04), (.34, .26, 2.12)]; S2 = govde_yuzey(Q); kutle(Q, ac[1]); kapla(S2, yerler(18, 5, .02, .92, 1.45), tut, (0, .11, .0), ac, lambda i: random.randrange(3))
    kemer(1.0, .73, .56, d, c['altin'], .13)
    boru([(-.3, -.68, 1.8), (-.16, -.74, 1.72), (0, -.76, 1.69), (.16, -.74, 1.72), (.3, -.68, 1.8)], .035, d, 5)
    for x, e in ((-.14, 10), (0, 0), (.14, -10)): grup(lambda: boru([(0, 0, 0), (0, -.02, -.1), (.01, 0, -.22)], [.055, .045, .004], renk('#fffaf0'), 6), T(x, -.79, 1.69) @ D(e, 'Y'))
def zincirgomlek():
    c = R(); bust(); m = [renk('#b4bfc8', .35, .4), renk('#929ea8', .35, .45), renk('#d0d9e0', .35, .35)]; ic = renk('#66717a'); k = c['krem']
    P = [(.53, .36, .98), (.57, .39, 1.12), (.71, .47, 1.45), (.73, .46, 1.65), (.65, .36, 1.86), (.42, .29, 1.97)]; S = govde_yuzey(P)
    kutle([(.55, .39, .8), (.52, .36, .98), (.5, .34, 1.05)], [k, c['bez']], 20, lambda i, j: j % 2); kutle([(a * .97, b * .97, z) for a, b, z in P], ic); pul(S, 30, 21, m, .024, lambda i, j: (i * 7 + j * 3) % 3)
    for s in (-1, 1):
        A = kol_yuzey(s, ((.46, 1.74, .27), (.62, 1.69, .29), (.76, 1.58, .3), (.84, 1.46, .31))); kol_kutle(A, [ic, c['tahta2']], .985); pul(A, 18, 10, m, .022, lambda i, j: (i * 7 + j * 3) % 3); B = kol_yuzey(s, ((.72, 1.58, .25), (.84, 1.46, .26), (.95, 1.3, .27), (1.0, 1.22, .27))); kol_kutle(B, [k, c['bez2']])
    d = c['deri']; torna([(.42, 1.93), (.45, 1.97), (.4, 2.06), (.34, 2.06)], [d, c['deri3']], 14, basik=.72, boya=lambda i, j: int(i == 1))
    # yakadaki deri yırtmaç ve bağı
    y = -.47; levha([(-.13, 1.96), (-.1, 1.56), (0, 1.48), (.1, 1.56), (.13, 1.96)], -.4, .08, d)
    for z in (1.62, 1.74, 1.86):
        b = -max(ab(z)[1] + .06, .42)
        for s in (-1, 1): boru([(-.1 * s, b, z - .05), (.1 * s, b, z + .05)], .022, k, 4)
def pullu():
    c = R(); bust(); m = [renk('#c3ccd4', .35, .38), renk('#a4b0ba', .35, .42), renk('#dbe2e8', .35, .35), renk('#e0ac48', .35, .4)]; ic = renk('#6b3b22')
    P = [(.63, .46, .64), (.6, .42, .85), (.57, .38, 1.04), (.6, .4, 1.18), (.71, .47, 1.45), (.73, .46, 1.65), (.64, .36, 1.86), (.39, .28, 1.99)]; S = govde_yuzey(P); kutle(P, ic)
    p = [(-.085, .012, .09), (-.095, .045, -.05), (-.06, .06, -.12), (0, .065, -.155), (.06, .06, -.12), (.095, .045, -.05), (.085, .012, .09)]
    kapla(S, [(u, v, 1.12, 0) for u, v, _, _ in sira(18, 13, .05, .94)], p, (0, .085, -.03), m, lambda i: 3 if i // 18 in (0, 1) else (i * 5 + i // 18) % 3)
    for s in (-1, 1): K = kol_yuzey(s); kol_kutle(K, [ic, c['tahta2']], .985); kapla(K, [(u, v, 1.05, 0) for u, v, _, _ in sira(10, 6, .1, .88)], p, (0, .085, -.03), m, lambda i: 3 if i // 10 == 5 else (i * 5 + i // 10) % 3)
    halka(0, 0, 2.0, .39, .06, c['deri2'], 14, 6, basik=.72); kemer(1.0, .64, .47, c['deri2'])
def celikler(): return renk('#ccd5dc', .35, .33), renk('#a9b5bf', .35, .4), renk('#e6ecf1', .3, .3)
def gogusluk():
    c = R(); bust(); a, b, e = celikler(); y, y2 = renk('#b03a32'), renk('#8f2b26')
    kutle([(.62, .46, .6), (.55, .38, .96), (.55, .37, 1.15), (.67, .44, 1.45), (.69, .43, 1.65), (.61, .33, 1.86), (.37, .26, 1.99)], [y, y2], 20, lambda i, j: j % 2 if i == 0 else 0); halka(0, 0, 2.0, .36, .05, c['altin2'], 14, 5, basik=.72)
    for s in (-1, 1): K = kol_yuzey(s, ((.46, 1.74, .25), (.64, 1.68, .27), (.78, 1.56, .28), (.86, 1.44, .3))); kol_kutle(K, [y, c['tahta2']], 1, .97); boru([K(i / 14, .97) for i in range(14)], .035, c['altin2'], 5, kapali=True)
    gogus(a, b, c['altin'], .98, .07, .11)
    for s in (-1, 1): boru([(s * .4, -.33, 1.86), (s * .46, -.1, 1.93), (s * .46, .15, 1.9)], .06, c['deri2'], 5); kutu(s * .41, -.36, 1.84, .13, .05, .12, c['altin'], (.5, 0, 0))
    kemer(.94, .66, .49, c['deri2'], None, .12)
def faldir(b, a, kenar, n=3, z=1.03, x=.58, y=.42):
    """Belin altına kat kat inen çelik kuşaklar."""
    for i in range(n): k = 1 + i * .06; orgu([elips((x - .02) * k, (y - .02) * k, z - i * .1, 16), elips((x + .05) * k, (y + .05) * k, z - .13 - i * .1, 16)], a if i % 2 else b, None, (0, 0)); halka(0, 0, z - .13 - i * .1, (x + .05) * k, .022, kenar, 16, 4, basik=(y + .05) / (x + .05))
def zincir_alt(kol=True, alt=.62):
    m = [renk('#929ea8', .35, .45), renk('#7f8b95', .35, .5), renk('#a6b2bb', .35, .4)]; ic = renk('#59636b'); P = [(.6, .44, alt), (.56, .39, .95), (.55, .37, 1.12)]; kutle([(.57, .41, alt), (.53, .36, .95), (.55, .37, 1.15), (.66, .43, 1.45), (.68, .42, 1.65), (.6, .33, 1.86), (.37, .26, 1.99)], ic); pul(govde_yuzey(P), 26, 10, m, .024, lambda i, j: (i * 7 + j * 3) % 3)
    if kol:
        for s in (-1, 1): K = kol_yuzey(s, ((.46, 1.74, .25), (.72, 1.66, .27), (.93, 1.42, .27), (1.02, 1.24, .28))); kol_kutle(K, [ic, R()['tahta2']], .985); pul(K, 14, 11, m, .024, lambda i, j: (i * 7 + j * 3) % 3)
def yarimplaka():
    c = R(); bust(); a, b, e = celikler(); zincir_alt(); gogus(a, b, e, 1.0, .07, .11)
    omuz(((.8, 1.6, .3, b), (.7, 1.75, .35, a)), 36, c['altin']); halka(0, 0, 2.0, .37, .055, c['deri2'], 14, 5, basik=.72); kemer(.96, .66, .49, c['deri2'], None, .12)
    for s in (-1, 1): grup(lambda: (levha([(-.2, 0), (-.23, -.3), (-.1, -.44), (.1, -.44), (.23, -.3), (.2, 0)], -.05, .06, a, e), boru([(0, -.07, -.02), (0, -.09, -.4)], .03, e, 4)), T(s * .32, -.42, .95) @ D(s * 24, 'Z') @ D(-14, 'X'))
def halkali():
    c = R(); bust(); d1, d2, k = renk('#a8683a'), renk('#8c5029'), c['koyuderi']; g, g2 = renk('#e6ecf1', .3, .3), renk('#bcc7d0', .35, .35)
    P = [(.62, .45, .64), (.58, .41, .88), (.55, .37, 1.04), (.58, .39, 1.18), (.7, .46, 1.45), (.72, .45, 1.65), (.63, .35, 1.86), (.38, .27, 1.99)]; S = govde_yuzey(P); kutle(P, [d1, d2], 16, lambda i, j: int(i < 2))
    def halkalar(S, yerler, r):
        for i, (u, v, _, _) in enumerate(yerler): M = yer(S, u, v); p = M @ Vector((0, -.025, 0)); halka(*p, r, .024, g if i % 3 else g2, 9, 4, M.to_quaternion().to_matrix().to_4x4() @ D(90, 'X'))
    halkalar(S, sira(13, 8, .07, .86), .092)
    for s in (-1, 1): K = kol_yuzey(s); kol_kutle(K, [d1, c['tahta2']], 1); halkalar(K, sira(8, 4, .28, .8), .092); boru([K(i / 14, .95) for i in range(14)], .042, k, 5, kapali=True)
    halka(0, 0, 2.0, .38, .065, k, 14, 5, basik=.72); halka(0, 0, .64, .62, .04, k, 16, 5, basik=.73); kemer(1.0, .61, .44, k)
def serit(S, u0, u1, v0, v1, mat, n=6, h=.045):
    """Yüzey boyunca uzanan hafif kabarık çelik lama."""
    H = []
    for i in range(n + 1):
        v = v0 + (v1 - v0) * i / n; q = []
        for t, d in ((0, 0), (.06, h), (.5, h * 1.6), (.94, h), (1, 0)): u = u0 + (u1 - u0) * t; q.append(yer(S, u, v) @ Vector((0, -d, 0)))
        H.append(q)
    orgu(H, mat, None, (1, 1))
def lamali():
    c = R(); bust(); a, b, e = celikler(); d, k = renk('#96542c'), c['koyuderi']; g = c['altin']
    P = [(.6, .43, .8), (.55, .38, 1.0), (.57, .38, 1.15), (.69, .45, 1.45), (.71, .44, 1.65), (.62, .34, 1.86), (.37, .26, 1.99)]; S = govde_yuzey(P); kutle(P, d); n = 15
    for i in range(n): serit(S, (i + .1) / n, (i + .9) / n, .33, .78, (a, b)[i % 2]); serit(S, (i + .1) / n, (i + .9) / n, .0, .2, (b, a)[i % 2], 3)
    for v in (.4, .72):
        boru([yer(S, i / 24, v) @ Vector((0, -.075, 0)) for i in range(24)], .035, k, 4, kapali=True)
        for i in range(n): top(*(yer(S, (i + .5) / n, v) @ Vector((0, -.11, 0))), .032, g)
    for s in (-1, 1):
        K = kol_yuzey(s); kol_kutle(K, [d, c['tahta2']], 1)
        for i in range(9): serit(K, (i + .1) / 9, (i + .9) / 9, .16, .9, (a, b)[i % 2], 5, .04)
        for v in (.35, .8): boru([yer(K, i / 16, v) @ Vector((0, -.07, 0)) for i in range(16)], .032, k, 4, kapali=True)
    halka(0, 0, 1.99, .38, .075, k, 14, 5, basik=.72); kemer(1.0, .63, .46, k)
def plaka():
    c = R(); bust(); a, b, e = celikler(); g = c['altin']; zincir_alt(False, .6); faldir(b, a, g); H = gogus(a, b, g, 1.02, .08, .15)
    for s in (-1, 1):                                                  # göğüsteki altın kabartma ve uyluk plakaları
        grup(lambda: (levha([(-.21, 0), (-.25, -.3), (-.12, -.5), (.12, -.5), (.25, -.3), (.21, 0)], -.05, .06, a, g), boru([(0, -.07, -.02), (0, -.09, -.46)], .034, e, 4)), T(s * .34, -.47, .78) @ D(s * 24, 'Z') @ D(-12, 'X'))
        K = kol_yuzey(s); kol_kutle(K, [b, c['tahta2']], 1); [boru([K(i / 14, v) * 1.0 for i in range(14)], .035, m, 5, kapali=True) for v, m in ((.95, g), (.72, e))]
    omuz(((.92, 1.5, .33, b), (.84, 1.64, .38, a), (.72, 1.8, .42, e)), 34, g, 1.08, 11)
    for s in (-1, 1): grup(lambda: levha([(-.2, 0), (-.16, .2), (.1, .24), (.24, .1), (.24, 0)][::-s], 0, .05, e, g), T(s * .56, -.1, 2.0) @ D(s * 20, 'Y') @ D(90, 'Z'))
    torna([(.5, 1.86), (.46, 1.94), (.37, 2.0), (.35, 2.12), (.4, 2.2)], [b, a], 12, basik=.8, boya=lambda i, j: int(i > 1)); halka(0, 0, 2.2, .4, .035, g, 12, 5, basik=.8); halka(0, 0, 1.95, .465, .03, g, 12, 5, basik=.8)
    kemer(.98, .62, .47, c['deri2'], None, .1, -.52)

E.ESYA.clear(); E.ESYA.update({a: globals()[a] for a in SILAHLAR + ZIRHLAR})
if __name__ == '__main__':
    ek = sys.argv[sys.argv.index('--') + 1:]; cikti, sec = ek[0], ek[1:] or list(E.ESYA); os.makedirs(cikti, exist_ok=True); hata = []
    for ad in sec:
        try: E.ciz(ad, cikti)
        except Exception: import traceback; traceback.print_exc(); hata.append(ad)
    print('BITTI', len(sec) - len(hata), 'hata:', hata, flush=True)
