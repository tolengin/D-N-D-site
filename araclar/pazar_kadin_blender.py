# -*- coding: utf-8 -*-
"""Pazarın kadın satıcıları: altı kişi, üçer tavır. Mirza'nın takımı (Ag, yuzey, el, ciz) kullanılır; hazır model yok, her nokta buradaki ölçülerden.
  python araclar/agir.py blender araclar/pazar_kadin_blender.py -- CIKTI [kisi …] [normal|hosnut|kirgin …] [hizli] [yuz]
kisi: pazar-k (gezgin tüccar) · silah-k (silahçı) · zirh-k (zırhçı, cüce) · iksir-k (şifacı) · kitap-k (kâtip) · buyu-k (büyücü eşyası, elf)
Çıkan PNG'ler Pillow ile 900x1000 webp'ye çevrilir (gorseller/karakter-taslak/pazar/satici). Eksenler Mirza'daki gibi: X sol, -Y ön, Z yukarı."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pazar_mirza_blender as P
from pazar_mirza_blender import V, D, sik, yum, kar, ton, karis, ara, yuzey, dirsek
from mathutils import Matrix, Vector

class Ag(P.Ag):
    def boru(s, yol, cap, n, renk, m='mat', ust=(0, 0, 1), **k):
        """Dik giden boruda üst yön yola koşut kalmasın (yoksa kesit kapanır, boru görünmez)"""
        t = (yol[1] - yol[0]).normalized(); return P.Ag.boru(s, yol, cap, n, renk, m, ust=(0, -1, 0) if abs(t.dot(Vector(ust).normalized())) > .985 else ust, **k)

# ───────── Yüz: Mirza'nınkiyle aynı sıra × sütun; çene ve burun küçük, göz iri, alın düz ─────────
YUZ = [
 [(0, .74, .86),     (.10, .74, .86),    (.20, .73, .86),    (.32, .70, .86),    (.45, .63, .86),    (.54, .52, .83),    (.60, .37, .78),   (.67, .10, .74),   (.70, -.25, .72)],
 [(0, .90, .60),     (.10, .90, .60),    (.21, .89, .60),    (.34, .855, .60),   (.47, .78, .60),    (.585, .65, .59),   (.68, .45, .58),   (.75, .14, .57),   (.78, -.25, .56)],
 [(0, .945, .42),    (.10, .95, .42),    (.21, .95, .43),    (.34, .925, .45),   (.48, .86, .45),    (.605, .73, .42),   (.70, .49, .36),   (.76, .14, .34),   (.79, -.25, .32)],
 [(0, .92, .27),     (.085, .925, .27),  (.185, .92, .28),   (.33, .91, .315),   (.48, .865, .32),   (.61, .745, .28),   (.705, .49, .20),  (.765, .14, .17),  (.79, -.25, .15)],
 [(0, .90, .14),     (.050, .875, .15),  (.15, .79, .16),    (.285, .835, .215), (.455, .805, .22),  (.60, .71, .165),   (.705, .49, .09),  (.77, .14, .05),   (.79, -.25, .05)],
 [(0, .935, .06),    (.046, .89, .06),   (.162, .765, .040), (.275, .85, .138),  (.455, .83, .143),  (.585, .72, .070),  (.71, .49, .0),    (.775, .14, -.05), (.79, -.25, -.05)],
 [(0, .985, -.03),   (.048, .935, -.03), (.162, .765, .028), (.275, .83, -.045), (.455, .815, -.048), (.585, .72, .054), (.72, .51, -.08),  (.78, .14, -.12),  (.79, -.25, -.12)],
 [(0, 1.05, -.11),   (.050, 1.0, -.11),  (.15, .845, -.09),   (.29, .845, -.13),  (.45, .83, -.14),   (.60, .735, -.10),  (.725, .53, -.15), (.775, .13, -.19), (.79, -.25, -.19)],
 [(0, 1.12, -.19),   (.050, 1.075, -.19), (.145, .885, -.19),  (.32, .895, -.225), (.48, .875, -.23),  (.625, .76, -.20),  (.72, .52, -.23),  (.765, .12, -.26), (.785, -.25, -.26)],
 [(0, 1.22, -.275),  (.055, 1.175, -.28), (.145, .975, -.30), (.325, .905, -.335), (.48, .85, -.35),  (.61, .705, -.33),  (.695, .45, -.35), (.75, .10, -.37),  (.78, -.25, -.37)],
 [(0, 1.07, -.36),   (.062, 1.055, -.355), (.143, .97, -.36), (.31, .91, -.42),  (.46, .815, -.455), (.575, .65, -.45),  (.655, .41, -.45), (.705, .08, -.46),  (.75, -.25, -.46)],
 [(0, 1.045, -.478), (.07, 1.05, -.465), (.155, 1.01, -.485), (.285, .915, -.535), (.43, .79, -.565), (.54, .62, -.555), (.625, .38, -.55), (.665, .06, -.55),  (.71, -.25, -.54)],
 [(0, 1.05, -.55),   (.07, 1.045, -.545), (.155, 1.005, -.55), (.275, .91, -.565), (.40, .78, -.645), (.50, .595, -.64), (.585, .36, -.63), (.635, .04, -.62),  (.675, -.25, -.61)],
 [(0, 1.045, -.645), (.07, 1.04, -.648), (.165, .995, -.648),  (.27, .91, -.60),   (.38, .775, -.70),  (.475, .58, -.69),  (.56, .34, -.68), (.605, .02, -.66), (.64, -.25, -.64)],
 [(0, 1.0, -.70),    (.07, .995, -.70),  (.15, .97, -.695),  (.26, .90, -.68),   (.36, .765, -.755), (.45, .57, -.75),  (.535, .32, -.73), (.58, .0, -.70),   (.615, -.25, -.67)],
 [(0, 1.0, -.78),    (.07, .995, -.78),  (.15, .97, -.78),   (.25, .89, -.775),  (.33, .74, -.83),   (.415, .54, -.82),  (.50, .29, -.80), (.55, -.02, -.76), (.59, -.25, -.71)],
 [(0, 1.02, -.90),   (.075, 1.01, -.90), (.155, .97, -.90),  (.24, .87, -.90),   (.295, .70, -.92),  (.375, .49, -.91),  (.46, .25, -.88),  (.525, -.04, -.83), (.575, -.27, -.77)],
 [(0, .90, -1.0),    (.07, .89, -1.0),   (.14, .85, -.995),  (.21, .75, -.99),   (.285, .60, -.985), (.365, .41, -.97),  (.45, .18, -.94),  (.485, -.08, -.88), (.535, -.3, -.81)],
 [(0, .55, -1.03),   (.06, .54, -1.03),  (.13, .51, -1.03),  (.20, .44, -1.03),  (.27, .34, -1.02),  (.34, .20, -1.0),   (.41, .05, -.97),  (.44, -.12, -.93), (.49, -.3, -.86)]]

# ───────── Kişiler ─────────
# en: yüz eni · cene: çene eni · alt: gözden aşağısının boyu · goz: göz açıklığı · cekik: göz kuyruğu yukarı · bur: burun (en, çıkıklık, boy, kemer) · dud: dudak dolgunluğu · ag: ağız eni · elma: elmacık · yas: çizgiler 0–1
NOR = dict(en=1, cene=1, alt=1, goz=1, cekik=0, bur=(1, 1, 0, 0), dud=0, ag=1, elma=0, yas=0, O=1.16, omuz=1, boyun=None, kalin=1, iner=0, elz=0, elo=.84, kanat=.4, kasr=.018, kask=0, iris=('#2c1a10', '#6b4022', '#845229'), al='#b8583f')
KISI = {
 'pazar-k': dict(NOR, ten='#c08a62', dudak='#a4523f', kas='#3a2a22', en=1.05, cene=1.04, alt=.99, goz=1.04, cekik=-.05, boyun='#7d1f27', bur=(1.10, 1.04, -.015, .012), elma=.025, yas=.5, omuz=1.05, kalin=1.06, kasr=.020),
 'silah-k': dict(NOR, ten='#a86f49', dudak='#8d4636', kas='#1d1512', en=1.02, cene=1.12, alt=1.03, goz=.92, bur=(1.06, 1.0, -.02, .02), elma=.02, omuz=1.14, kalin=1.13, kasr=.023, kask=-.015),
 'zirh-k': dict(NOR, ten='#d9a07c', dudak='#b4574a', kas='#7c3517', en=1.15, cene=1.20, alt=.93, goz=.96, bur=(1.65, 1.06, .015, -.03), kanat=.1, elma=.06, yas=.15, O=1.36, omuz=1.20, kalin=1.24, iner=-.50, elz=.22, elo=.98, kasr=.026, iris=('#20301f', '#4a6b3c', '#66894e'), al='#cf5f48'),
 'iksir-k': dict(NOR, ten='#d0a07f', dudak='#a86557', kas='#8d8780', en=1.0, cene=1.04, alt=1.02, goz=.90, cekik=-.07, kanat=.1, bur=(1.10, 1.12, -.035, .03), dud=-.010, elma=.03, yas=1, omuz=.95, kalin=.98, iris=('#2a3327', '#57705a', '#7b9575')),
 'kitap-k': dict(NOR, ten='#e0b594', dudak='#b9655a', kas='#4a3022', en=.95, cene=.90, alt=1.0, goz=1.06, bur=(.92, .95, .01, 0), dud=.004, omuz=.92, kalin=.90, elo=.80, O=1.14, boyun='#e3d8bd'),
 'buyu-k': dict(NOR, ten='#d3b2a4', dudak='#8e4a5c', kas='#17141c', en=.90, cene=.80, alt=1.10, goz=.98, cekik=.16, kanat=1, bur=(.86, 1.05, -.03, .01), dud=.004, ag=.95, elma=.02, omuz=.94, kalin=.90, elo=.82, O=1.14, kask=.02, iris=('#241a38', '#5a4a93', '#8a78c8'), al='#a8506a')}
HAL = {'normal': dict(g=.50, ki=.022, ko=.006, goz=1.0, agiz=0, bas=(-4, 1, 2)),
       'hosnut': dict(g=.88, ki=.045, ko=.030, goz=.97, agiz=0, bas=(-3, 5, 5)),
       'kirgin': dict(g=-.32, ki=-.060, ko=.006, goz=.86, agiz=0, bas=(-20, 2, -4))}

OZEL = {('buyu-k', 'kirgin'): dict(bas=(6, -5, 3), g=-.30), ('kitap-k', 'kirgin'): dict(bas=(4, 5, 4), g=-.35), ('silah-k', 'normal'): dict(bas=(-6, 0, -2), g=.42), ('zirh-k', 'hosnut'): dict(g=1.1, bas=(-4, 3, -4)), ('buyu-k', 'normal'): dict(bas=(-7, -2, -2), g=.38), ('buyu-k', 'hosnut'): dict(g=.75, bas=(-8, 3, 3)), ('iksir-k', 'normal'): dict(bas=(-2, 3, 5), g=.62)}
def hal(o, tavir): return dict(HAL[tavir], **OZEL.get((o['ad'], tavir), {}))
def yuz_kur(o):
    """Kişinin yüz tablosu: YUZ + ölçüler"""
    T = []; be, bo, bu, bk = o['bur']
    for r, sat in enumerate(YUZ):
        S = []
        for c, (x, f, z) in enumerate(sat):
            if c <= 2 and r >= 5:                                                # burun
                if r <= 10: f += (bo - 1) * max(0, f - .90) * (1 if c < 2 else .3)
                if r in (6, 7, 8): f += bk * (1, .8, 0)[c]
                if r in (8, 9, 10): z += bu * (.6 if r == 8 else 1)
                if r in (7, 8, 9, 10): x *= be if r > 7 else (1 + be) / 2
            if 4 <= r <= 6 and 2 <= c <= 5: z = .045 + (z - .045) * o['goz'] + o['cekik'] * (x - .37)
            if r in (2, 3): z += o['cekik'] * .5 * max(0, x - .3)
            if r in (11, 12, 13) and c <= 3: x *= o['ag']
            if r == 11 and c <= 2: z += o['dud']
            if r in (13, 14) and c <= 2: z -= o['dud'] * 1.3
            if r in (7, 8, 9) and 3 <= c <= 6: f += o['elma'] * (.5, 1, .7)[r - 7] * (.4, 1, 1, .5)[c - 3]
            if z < -.2: z = -.2 + (z + .2) * o['alt']
            x *= o['en'] * (1 + (o['cene'] - 1) * yum((-.22 - z) / .55) * (1 if c > 3 else .6 if r > 14 else 0)); S.append((x, f, z))
        T.append(S)
    return T

# ───────── Baş ─────────
def bas_yap(o, tavir, ek):
    h, B, z, L = hal(o, tavir), Ag(), random.Random(11), Ag(); P.YUZ = yuz_kur(o); P.GM, P.GR = V(.372 * o['en'], -.585, .045), .255; GM, GR = P.GM, P.GR; Y = P.yuz_noktalari(h); g, TEN, yas = h['g'], o['ten'], o['yas']; nC = len(Y[0]) - 1
    for r in (11, 12, 13, 14): Y[r][2].z -= .022 * max(0, g)                     # gülüş V değil U olsun
    for r in (3, 4, 7):                                                          # göz yuvarlağı kapağın dışından çıkmasın
        for p in Y[r][2:8]:
            q = GR ** 2 - (p.x - GM.x) ** 2 - (p.z - GM.z) ** 2
            if q > 0: p.y = min(p.y, GM.y - math.sqrt(q) - .035)
    dis = lambda p: p - V(0, .15, p.z * .55)
    for r in range(len(Y) - 1):
        for c in range(nC):
            if r == 5 and 2 <= c <= 5 or r == 0 and c >= (3 if o['boyun'] else 6): continue
            p = [Y[r][c], Y[r][c + 1], Y[r + 1][c + 1], Y[r + 1][c]]; q = sum(p, Vector()) / 4; k = 0
            if r in (7, 8, 9) and 3 <= c <= 6: k = .17
            if r in (8, 9) and c <= 1: k = .13
            renk = ton(karis(TEN, o['al'], k), 1 + z.uniform(-.010, .010) * (1 + yas))
            if r == 4 and 2 <= c <= 5: renk = karis(TEN, '#7d4438', .26)
            if r == 6 and 2 <= c <= 5: renk = karis(TEN, '#8a4f3b', .07 + .12 * yas)
            if r in (11, 12) and c <= 2: renk = o['dudak']
            L.yuz(p, renk, 'ten', V(0, -.3, -1) if r == 9 and c <= 1 else dis(q))
    # kapak kalınlığı, kirpik: kuyruğa doğru kalınlaşan koyu çizgi, ucu dışa çekik
    ust, alt = [Y[5][c] for c in range(2, 7)], [Y[6][c] for c in range(2, 7)]; ice = V(0, .05, 0); kp = '#1c110e'
    for K, r in ((ust, .66), (alt, .86)):
        for a, b in zip(K, K[1:]): L.yuz([a, b, b + ice, a + ice], ton(TEN, r), 'ten')
    ka = (.004, .018, .027, .030, .022); w = V(0, -.012, 0)
    for i in range(4): a, b = ust[i], ust[i + 1]; L.yuz([a + w + V(0, 0, .006), b + w + V(0, 0, .008), b + w - V(0, 0, ka[i + 1]), a + w - V(0, 0, ka[i])], kp, 'mat', V(0, -1, 0))
    a = ust[4]; L.yuz([a + V(-.035, -.014, .014), a + V(.026 + .030 * o['kanat'], .004, .006 + .030 * o['kanat']), a + V(.0, -.014, -.020)], kp, 'mat', V(0, -1, 0))
    for i in range(1, 4): a, b = alt[i], alt[i + 1]; L.yuz([a + w + V(0, 0, .002), b + w + V(0, 0, .002), b + w - V(0, 0, .008), a + w - V(0, 0, .005)], ton(TEN, .55), 'mat', V(0, -1, 0))
    def cizgi(yol, en, renk, kalk=.004):
        q = [yuzey(Y, a, b, kalk) for a, b in yol]
        for i in range(len(q) - 1):
            e0, e1 = [en * math.sin(math.pi * sik((i + k) / (len(q) - 1), .06, .94)) for k in (0, 1)]; L.yuz([q[i] + V(0, 0, e0), q[i + 1] + V(0, 0, e1), q[i + 1] - V(0, 0, e1), q[i] - V(0, 0, e0)], renk, 'ten', V(q[i].x * .6, -1, 0))
    if yas > .3:                                                                 # gülmekten kalan çizgiler
        for a, b in (((5.2, 6.35), (4.75, 6.85)), ((5.6, 6.4), (5.7, 6.95)), ((6.0, 6.35), (6.6, 6.8))): cizgi([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], .006 * yas + .002, ton(TEN, .80))
        cizgi([(7.0, 2.6), (7.35, 4), (7.1, 5.4)], .005 + .003 * yas, ton(TEN, .84))
    if yas > .7: cizgi([(1.35, .001), (1.3, 2), (1.4, 4)], .006, ton(TEN, .86)); cizgi([(1.0, .001), (.95, 1.6), (1.02, 3)], .005, ton(TEN, .88))
    if yas or g > 1: cizgi([(9.2, 2.45), (9.9, 2.95), (10.7, 3.45)], .006 + .007 * yas, ton(TEN, .80 - .06 * yas), .006)
    if ek.get('kulak'): kulak(L, o, ek['kulak'])
    B.kat(L); B.kat(L, Matrix.Scale(-1, 4, (1, 0, 0)))
    for s in (1, -1):
        B.yuz([yuzey(Y, a, s * b, .003) for a, b in ((9.52, .50), (9.47, .95), (9.74, .95), (9.76, .62))], karis(TEN, '#3a1a14', .62), 'ten', V(0, -.4, -1))
        m = V(GM.x * s, GM.y, GM.z); E = Ag()                                     # göz
        H = [[m + V(math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)) * GR for b in [2 * math.pi * j / 14 for j in range(14)]] for a in [x * D for x in (.5, 20, 40, 60, 85)]]; E.kabuk(H, '#ebe4d9', 'goz', dis=V(0, -1, 0))
        b = h['bas']; bak = (Matrix.Rotation(-(12 + b[0]) * D, 3, 'Z') @ Matrix.Rotation(-(8 + (4 if tavir == 'hosnut' else 0)) * D, 3, 'X') @ V(0, -1, 0)).normalized(); sag = V(0, 0, 1).cross(bak).normalized(); yuk = bak.cross(sag)
        if yuk.z < 0: yuk = -yuk
        if sag.x < 0: sag = -sag
        def kapak(r, d, renk, n=14, dx=0, dz=0, mm='goz'):
            q = [m + (bak + sag * (dx + r * math.cos(t)) + yuk * (dz + r * math.sin(t))).normalized() * (GR + d) for t in [2 * math.pi * i / n + .2 for i in range(n)]]; e = m + (bak + sag * dx + yuk * dz).normalized() * (GR + d)
            for i in range(n): E.yuz([q[i], q[(i + 1) % n], e], renk, mm, V(0, -1, 0))
        i0, i1, i2 = o['iris']; kapak(.40, .003, i0); kapak(.345, .005, i1); kapak(.25, .0065, i2, 10); kapak(.175, .008, '#120b08', 10); kapak(.080, .011, '#fff2da', 6, -.14, .16, 'isik'); kapak(.034, .011, '#ffe6c0', 5, .14, -.13, 'isik'); B.kat(E)
    # dudaklar: yüzün üstünde iki kabarık sıra
    cs = [-3.0, -2.35, -1.6, -.8, 0, .8, 1.6, 2.35, 3.0]; sr = [(11.0, .003, 0), (11.55, .012, .026), (12.0, .008, .004), (12.42, .012, .040), (12.98, .003, 0)]
    kb = lambda c: 1 - (abs(c) / 3) ** 2.2
    H = [[yuzey(Y, kar(12, r, max(.10, kb(c) ** .36) * (1 + (.26 + .28 * max(0, g)) * math.sin(math.pi * abs(c) / 3) * (r > 12))), c if abs(c) > .01 else 1e-6, k0 + k1 * kb(c)) for c in cs] for r, k0, k1 in sr]
    B.kabuk(H, lambda i, j: ton(o['dudak'], (.90, .84, 1.06, 1.0)[i] * (1 + .03 * (j % 2))), 'ten', kapali=False, dis=V(0, -1, 0))
    for i in range(8): a, b = [q + V(0, -.004, 0) for q in H[2][i:i + 2]]; e0, e1 = [.0035 + .0045 * kb(c) for c in cs[i:i + 2]]; B.yuz([a + V(0, 0, e0), b + V(0, 0, e1), b - V(0, 0, e1), a - V(0, 0, e0)], ton(o['dudak'], .42), 'mat', V(0, -1, 0))
    # kaş: ince, yay gibi
    for s in (1, -1):
        yol = [yuzey(Y, a, s * b, .010) + V(0, 0, o['kask']) for a, b in zip((2.36, 2.22, 2.10, 2.04, 2.22, 2.66), (1.8, 2.5, 3.4, 4.6, 5.7, 6.45))]; k = o['kasr']
        for q, u in zip(yol, (.048, .034, .010, 0, 0, 0)): q.z += u
        B.boru(yol, [(.012, k * 1.1), (.016, k * 1.35), (.016, k * 1.3), (.015, k * 1.1), (.012, k * .8), (.004, .005)], 6, lambda i, j: ton(o['kas'], 1 + .10 * (j % 2)), ust=(0, 0, 1))
    k = 1.22 if o['boyun'] else 1; B.boru([V(0, .14, -.70), V(0, .12, -1.25), V(0, .16, -1.75)], [(.45 * k, .47 * k), (.42 * k, .43 * k), (.45 * k, .42 * k)], 12, o['boyun'] or ton(TEN, .92), 'mat' if o['boyun'] else 'ten', ust=(0, -1, 0))
    return B, Y

def kulak(L, o, tur):
    k = V(.775 * o['en'], .04, -.06); u = tur == 'elf'
    K = [(0, -.05, .17), (.05, .0, .22), (.09, .08, .18), (.10, .11, .07), (.075, .10, -.05), (.045, .05, -.15), (.0, -.02, -.18), (-.01, -.05, -.07), (-.01, -.06, .07)]
    if u: K[0], K[1], K[2], K[3] = (.03, -.05, .22), (.30, .16, .62), (.17, .13, .24), (.13, .12, .08)
    dk = [k + V(*q) for q in K]; ic = [k + V(q[0] * .58 + .012, q[1] * .62 - .012, q[2] * (.70 if u else .62) + .005) for q in K]; e = k + V(.0, .02, 0); T = o['ten']
    for i in range(9): j = (i + 1) % 9; L.yuz([dk[i], dk[j], ic[j], ic[i]], T, 'ten', V(1, -1, 0)); L.yuz([ic[i], ic[j], e], ton(karis(T, o['al'], .25), .82), 'ten', V(1, -1, 0)); L.yuz([dk[i], dk[j], V(k.x - .10, .18, kar(k.z, dk[j].z, .7)), V(k.x - .10, .18, kar(k.z, dk[i].z, .7))], ton(T, .9), 'ten', dk[i] - k)

# ───────── Başın üstü: örtü, saç, örgü ─────────
def yolu(yol, n):
    """Kırık yolu n eşit parçaya böler (tuple ya da Vector)"""
    p = [Vector(a) for a in yol]; u = [0]
    for a, b in zip(p, p[1:]): u.append(u[-1] + (b - a).length)
    tab = [(l, *q) for l, q in zip(u, p)]; return [Vector(ara(tab, u[-1] * i / (n - 1))) for i in range(n)]
def egri(yol, n):
    """Noktalardan geçen yumuşak yol (Catmull-Rom)"""
    p = [Vector(a) for a in yol]; p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]; C = []
    for i in range(n):
        t = (len(p) - 3) * i / (n - 1); k = min(int(t), len(p) - 4); t -= k; a, b, c, d = p[k:k + 4]; C.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return C
def kenar(Y, on, arka=(), n=15, kalk=.012):
    """Örtünün / saçın yüzdeki kenarı: on (sıra, sütun) yüz üstünde, arka (x, y, z) serbest; sol yarı → iki yarı"""
    p = [yuzey(Y, a, max(c, 1e-6), kalk) for a, c in on] + [Vector(q) for q in arka]; p[0].x = 0; p[-1].x = 0; p = yolu(p, n); p[0].x = p[-1].x = 0
    return p + [V(-q.x, q.y, q.z) for q in p[-2:0:-1]]
def ortu(B, K, R, renk, sira=9, kalin=.05, dalga=None, kutup=(0, 1, .12), C=(0, .12, .12), ilk=.35, m='mat'):
    """Kenar halkasından başın arkasına kapanan kabuk. R: (yan, arka-ön, üst, alt) yarıçaplar. renk/dalga: (i, j)"""
    C, k1 = Vector(C), Vector(kutup).normalized(); H = [K]; n = len(K); T = [0] + [.045 + .925 * (i / (sira - 1)) for i in range(sira)]
    for i, t in enumerate(T):
        h = []
        for j, e in enumerate(K):
            d0 = (e - C); L0 = d0.length + kalin; d0.normalize(); w = math.acos(sik(d0.dot(k1), -1, 1)); d = (d0 * math.sin((1 - t) * w) + k1 * math.sin(t * w)) / math.sin(w); L1 = 1 / math.sqrt((d.x / R[0]) ** 2 + (d.y / R[1]) ** 2 + (d.z / (R[2] if d.z > 0 else R[3])) ** 2)
            h.append(C + d * (kar(L0, L1, yum(t / ilk)) * (1 + (dalga(i, j) if dalga and 0 < i < sira else 0))))
        H.append(h)
    o0 = Vector(C)
    for i in range(len(H) - 1):
        for j in range(n): p = [H[i][j], H[i][(j + 1) % n], H[i + 1][(j + 1) % n], H[i + 1][j]]; B.yuz(p, renk(i, j), m, sum(p, Vector()) / 4 - o0 + (V(0, -.8, 0) if i == 0 else V(0, 0, 0)))
    B.yuz(H[-1], renk(len(H) - 2, 0), m, k1); return H
def dolam(B, C, rx, ry, yan, on, ka, kb, renk, tohum=0, n=26, m='mat'):
    """Dolanmış kumaş halkası (sarıktaki gibi)"""
    z = random.Random(tohum); R = Matrix.Rotation(yan * D, 3, 'Y') @ Matrix.Rotation(on * D, 3, 'X'); H = []; C = Vector(C)
    for j in range(n):
        t = 2 * math.pi * j / n; d = V(math.sin(t), -math.cos(t), 0); s = 1 + .08 * math.sin(3 * t + tohum * 1.7) + z.uniform(-.02, .02); H.append([C + R @ (V(d.x * rx, d.y * ry, 0) + d * ka * s * math.cos(a) + V(0, 0, kb * s * math.sin(a))) for a in [x * D for x in (-90, -48, -12, 22, 58, 95, 180)]])
    H.append(H[0]); B.kabuk(H, lambda i, j: ton(renk, (.88, .97, 1.0, .985, .93, .9, .78)[j] * (1 - .02 * (i % 2))), m, uclar=False)
def orgu(B, yol, r, renk, n=12, ust=(0, -1, 0), uc=None):
    """Saç örgüsü: iki yandan sırayla binen dolgun boğumlar; uc: bağın rengi"""
    q = egri(yol, 60); top = lambda t: q[min(59, max(0, round(t * 59)))]; z = random.Random(7)
    for k in range(n * 2):
        t = k / (n * 2); c = top(t); d = (top(t + .05) - top(t - .05)).normalized(); u = Vector(ust); u = (u - d * u.dot(d)).normalized(); y = d.cross(u); s = 1 if k % 2 else -1; R = (r(t) if callable(r) else r); L = R * 1.55; e = (d * .80 - y * s * .60).normalized(); o = c + y * s * R * .40
        B.boru([o - e * L * .62, o - e * L * .25 + u * R * .12, o + e * L * .25 + u * R * .12, o + e * L * .66], [(R * .22, R * .25), (R * .58, R * .66), (R * .56, R * .62), (R * .14, R * .18)], 7, lambda i, j, a=z.uniform(.90, 1.08): ton(renk, a * (1 + .07 * (j % 2))), ust=u)
    e = top(1); d = (top(1) - top(.93)).normalized(); R = r(1) if callable(r) else r
    if uc: B.boru([e - d * R * .5, e - d * R * .2, e + d * R * .3, e + d * R * .6], [R * .5, R * .72, R * .72, R * .5], 8, uc, 'metal' if uc[1:3] == uc[3:5] or uc == '#b9bec4' else 'mat', ust=ust)
    B.boru([e + d * R * .4, e + d * R * 1.3, e + d * R * 2.6], [R * .42, R * .62, .008], 7, lambda i, j: ton(renk, 1 + .10 * (j % 2)), ust=ust)
def bukle(B, yol, en, renk, n=12, ust=(0, -1, 0), kes=7, yassi=.55, bas=.16):
    """Tutam: yol boyunca yassı, ucu sivri"""
    q = egri(yol, n); B.boru(q, [(en * k, en * k * yassi) for k in [math.sin(math.pi * kar(bas, .995, (i / (n - 1)) ** .8)) ** .6 for i in range(n)]], kes, lambda i, j: ton(renk, 1 + (.09, -.06, .04, -.04, .07, -.03, 0)[j % 7]), ust=ust)

TAM = [(.85, 0), (.88, 1.8), (1.02, 2.8), (1.10, 4.2), (1.75, 5.9), (3.4, 6.95), (6, 7.25), (8, 7.3), (10, 7.3), (12, 7.2), (14, 7.1), (16, 6.8), (17.2, 5.6), (17.75, 3.4), (17.85, 0)]      # yüzü çepeçevre saran örtü

# ───────── Gövde ─────────
GVD = [(-5.9, 1.52, 1.10, .92, .1), (-5.0, 1.42, 1.06, .90, .1), (-4.5, 1.35, 1.03, .88, .1), (-4.0, 1.35, 1.01, .88, .1), (-3.4, 1.41, .99, .88, .1), (-2.9, 1.50, .95, .88, .1), (-2.5, 1.55, .88, .88, .1), (-2.2, 1.48, .77, .84, .1), (-1.98, 1.22, .65, .74, .12), (-1.80, .93, .56, .64, .14), (-1.62, .64, .50, .54, .15), (-1.45, .52, .48, .49, .14)]
gvd = P.gvd
def govde_ayar(o): P.GOVDE = [(z, w * kar(o['omuz'], 1, yum((z + 2.0) / .45)), a * kar(o['kalin'], 1, yum((z + 2.0) / .45)), b * kar(o['kalin'], 1, yum((z + 2.0) / .45)), y) for z, w, a, b, y in GVD]
def elbise(B, renk, d=.02, a=(-5.9, -1.5), dalga=.02, tohum=3):
    """Kapalı giysi: bütün gövdeyi sarar. renk: hex ya da (z, açı) → hex"""
    z = random.Random(tohum); zs = [q for q in (-5.9, -5.2, -4.7, -4.3, -3.9, -3.5, -3.1, -2.75, -2.45, -2.2, -2.0, -1.84, -1.68, -1.5) if a[0] <= q <= a[1]]; te = [-180 + 12 * j for j in range(31)]; f = renk if callable(renk) else lambda q, t: renk; dl = [z.uniform(-1, 1) for _ in te]; dl[-1] = dl[0]
    B.kabuk([[gvd(q, t, d + dalga * dl[j] * yum((-q - 1.9) / 1.0)) for j, t in enumerate(te)] for q in zs], lambda i, j: ton(f((zs[i] + zs[i + 1]) / 2, te[j] + 6), 1 + .035 * ((i + j) % 2)), kapali=False)
def yaka(B, renk, r=.56, alt=-1.70, ust=-1.22, acik=0, kenar_=None, disa=.0, y=.13):
    """Dik yaka: boynu saran halka; acik: önde yırtmaç yarı açısı; disa: üstte dışa açılma"""
    te = [kar(acik, 360 - acik, j / 22) for j in range(23)]; f = lambda t, R, h: V(R * math.sin(t * D), y - R * .97 * math.cos(t * D), h - .05 * math.cos(t * D))
    B.kabuk([[f(t, R, h) for t in te] for R, h in ((r + .10, alt), (r + .03, kar(alt, ust, .5)), (r + .02 + disa, ust - .09), (r + .02 + disa * 1.2, ust), (r - .035 + disa * 1.1, ust), (r - .05, alt))], lambda i, j: (ton(renk, .95 + .03 * (j % 2)), ton(renk, 1.0 + .03 * (j % 2)), kenar_ or renk, kenar_ or renk, ton(renk, .7))[i], kapali=False)
def kaftan(B, renk, astar, sirma, ac, d=.085, serit=.20, tohum=3):
    """Önü açık üst giysi. ac: (z, yarı açı) tablosu"""
    z = random.Random(tohum); acik = lambda a: ara(ac, a)[0]; zk = [-5.9, -5.2, -4.7, -4.25, -3.8, -3.4, -3.0, -2.65, -2.35, -2.1, -1.92, -1.76, -1.60]; N = 24; dal = [z.uniform(-1, 1) for _ in range(N + 1)]
    for i in range(3): dal[i] = dal[N - i] = 0
    def kf(a, j): t = kar(acik(a), 360 - acik(a), j / N); return gvd(a, t if t < 180 else t - 360, d + .03 * dal[j] * yum((-a - 1.9) / 1.2))
    B.kabuk([[kf(a, j) for j in range(N + 1)] for a in zk], lambda i, j: ton(renk, 1 + .05 * ((i + j) % 2) - .03 * (j % 3 == 0)), kapali=False)
    for s in (1, -1):
        e = lambda a, k: s * (acik(a) + k / ara(P.GOVDE, a)[0] / D); B.kabuk([[gvd(a, e(a, 0), d - .065), gvd(a, e(a, 0), d + .03), gvd(a, e(a, serit * .42), d + .045), gvd(a, e(a, serit), d + .04), gvd(a, e(a, serit + .015), d - .02)] for a in zk], lambda i, j: (astar, astar, sirma, ton(sirma, .7))[j], kapali=False, dis=V(0, -1, 0))
def kusak(B, renk, kat, serit=None, d=.0):
    """Belde dolanmış kuşak; kat: (z, dışa, dalga)"""
    for i, (a, dd, e) in enumerate(kat):
        H = []
        for j in range(29): t = -180 + 360 * j / 28; zz = a + .03 * e * math.sin(t * D) + .012 * math.sin(3 * t * D + i); H.append([gvd(zz + dz, t, d + dd + k) for dz, k in ((.13, -.06), (.09, .03), (0, .055), (-.09, .02), (-.13, -.06))])
        B.kabuk(H, lambda k, j: (serit if serit and i == 1 and j == 1 else ton(renk, (1.08, 1.0, .86, .7)[j])), kapali=False)
def bant(B, yol, en, renk, kal=.05, d=.12, n=14, m='mat', ust=None):
    """Gövdenin üstünde giden kayış / şerit. yol: (z, açı)"""
    q = [gvd(p.x, p.y, d) for p in egri([(a, t, 0) for a, t in yol], n)]; H = []
    for i, p in enumerate(q):
        t = (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized(); u = V(p.x, p.y - .1, .35 if p.z > -2.3 else 0); u = (u - t * u.dot(t)).normalized(); y = t.cross(u); e = en if not callable(en) else en(i / (n - 1)); H.append([p + y * e - u * .04, p + y * e + u * kal, p + u * kal * 1.15, p - y * e + u * kal, p - y * e - u * .04])
    B.kabuk(H, lambda i, j: ton(renk if not callable(renk) else renk(i, j), (.8, 1, .96, .7, .5)[j]), m); return q

# ───────── Kollar ─────────
def kol(B, o, s, W, kutup, st, a=2.05, b=1.95):
    """st: tur (kaftan | rulo | genis | dar), renk, astar, serit, ic"""
    z = random.Random(5 + s); k = o['kalin']; a *= kar(1, o['omuz'], .5); b *= kar(1, o['omuz'], .5); om = ara(P.GOVDE, -2.4)[0]; S = V(s * (om - .22 * k), .10, -2.42); W = Vector(W); E = dirsek(S, W, a, b, kutup); u = (E - S).normalized(); f = (W - E).normalized(); n = 10; U = (0, -1, .3); tur, R = st['tur'], st['renk']
    bas = [V(s * om * .62, .12, -2.28), V(s * om * .82, .10, -2.29)]; c0 = [q * k for q in (.33, .40, .455, .455, .43, .41)]; ust = bas + [S + u * t * a for t in (.05, .24, .44, .64)]; ton_ = lambda i, j: ton(R, 1 + .05 * ((i + j) % 2))
    def dl(i, j, r=random.Random(11 + s), t={}): return t.setdefault((i, j), 1 + r.uniform(-.045, .045) + (.05 if i in (5, 7, 9) else -.03 if i in (6, 8) else 0))
    if tur == 'rulo':                                                            # kıvrık kol, çıplak ön kol, bileklik
        yol = ust + [E - u * .20, E + (f - u) * .09, E + f * .20, E + f * .42]; B.boru(yol, c0 + [q * k for q in (.40, .40, .39, .39)], n, ton_, ust=U, dalga=dl)
        for t, r in ((.40, .43), (.52, .425)): p = E + f * t; B.boru([p - f * .07, p - f * .05, p + f * .02, p + f * .08, p + f * .09], [q * k for q in (r - .08, r, r + .025, r - .01, r - .12)], n, lambda i, j: ton(R, (.95, 1.08, 1.0, .8)[i] + .03 * (j % 2)), ust=U)
        T = o['ten']; B.boru([E + f * .40, E + f * .75, E + f * (b - .55), E + f * (b - .05)], [.31 * k, .325 * k, .25 * k, .185 * k], 9, lambda i, j: ton(T, .97 + .03 * (j % 2)), 'ten', ust=U)
        if st.get('bilek'): x = st['bilek']; g = b - .82; B.boru([E + f * g, E + f * (g + .02), E + f * (g + .10), E + f * (g + .56), E + f * (g + .64), E + f * (g + .66)], [q * k for q in (.27, .325, .335, .262, .262, .20)], 9, lambda i, j: x[1] if i in (1, 3) else ton(x[0], 1 + .06 * (j % 2)), ust=U)
        return E
    if tur == 'genis':
        yol = ust + [E - u * .20, E + (f - u) * .09, E + f * .25] + [E + f * t * (b - .30) for t in (.45, .72, .90, 1.0)]; B.boru(yol, c0 + [q * k for q in (.41, .42, .43, .46, .52, .58, .62)], n, ton_, ust=U, dalga=dl, uclar=False)
        p = E + f * (b - .30); B.boru([p - f * .10, p - f * .08, p + f * .02, p + f * .04, p + f * .03], [q * k for q in (.60, .635, .66, .64, .54)], n, st['serit'], ust=U, uclar=False); B.boru([p + f * .03, p - f * .25], [.60 * k, .26], n, ton(st['astar'], .62), ust=U)
        B.boru([p - f * .30, p + f * .10, p + f * .22, p + f * .24], [.27, .235, .225, .16], 9, lambda i, j: ton(st['ic'], 1 + .04 * (j % 2)), ust=U); return E
    yol = ust + [E - u * .20, E + (f - u) * .09, E + f * .24] + [E + f * t * (b - .34) for t in (.40, .62, .82, 1.0)]; e = (.40, .39, .385, .385, .37, .355, .36) if tur == 'kaftan' else (.38, .37, .355, .34, .30, .265, .24)
    B.boru(yol, c0 + [q * k for q in e], n, ton_, ust=U, dalga=dl, uclar=False); p = E + f * (b - .36); r = (.42 if tur == 'kaftan' else .275) * k
    B.boru([p - f * .02, p, p + f * .05, p + f * .16, p + f * .21], [r - .05, r, r + .01, r, r - .04], n, lambda i, j: st['serit'] if i in (1, 3) else st['astar'], ust=U, uclar=False); B.boru([p + f * .20, p + f * .205], [r - .03, .16], n, ton(st['astar'], .6), ust=U, uclar=False)
    B.boru([p + f * .08, p + f * .28, p + f * .32], [.235, .245, .19] if tur == 'kaftan' else [.21, .215, .17], 9, lambda i, j: ton(st['ic'], 1 if i else .95), ust=U); return E

def poz(G, o, st, tur, ayna=False):
    """Kolların duruşu; açık avuçta bileğin yerini döner. ayna: öbür kol üstte"""
    uz = o['elz']
    if ayna: T = Ag(); poz(T, o, st, tur); G.kat(T, Matrix.Scale(-1, 4, (1, 0, 0))); return
    e, om = o['elo'], o['omuz']; el = lambda *a, **k: P.el(G, *a, olcu=e, **k); K = lambda s, W, ku, a=2.05, b=1.95: kol(G, o, s, W, ku, st, a, b); on = (o['kalin'] - 1) * .9; yz = st.get('yuzuk')
    def asagi(s, x=1.80): W = V(s * x * om, -.45, -6.1); K(s, W, (s, .8, 0)); el(W, (0, -.3, -1), (-s, 0, 0), (0, -1, 0))
    if tur == 'kavusuk':
        W1, W2 = V(.60, -1.62 - on, -3.56 + uz), V(-.56, -1.74 - on, -3.52 + uz); K(1, W1, (1, .5, -.55)); K(-1, W2, (-1, .5, -.55))
        el(W1, (-1, -.10, -.16), (0, 1, -.35), (0, 0, 1), kivrim=(30, 40, 25), acil=2, bas=(25, 10, 10)); el(W2 + V(0, -.10, 0), (1, -.10, -.18), (0, 1, -.25), (0, 0, 1), kivrim=(26, 34, 26), acil=3, bas=(22, 6, 6), yuzuk=yz)
    elif tur == 'gogus':
        asagi(1); W2 = V(-.62, -1.42 - on, -3.06); K(-1, W2, (-1, .1, -.8)); el(W2, (1, .14, .30), (0, 1, 0), (0, 0, 1), kivrim=(6, 9, 8), acil=5, bas=(24, -2, 0), yuzuk=yz)
    elif tur in ('davet', 'davet2'):                                             # açık avuç yana: buyurun
        W2 = V(-1.62 * kar(1, om, .6), -1.55 - on, -3.15); K(-1, W2, (-.8, .5, -1) if om < 1.1 else (-.45, .9, -1)); el(W2, (-.74, -.30, .40), (.20, -.85, .50), (0, .6, .8), kivrim=(8, 12, 10), acil=7, bas=(40, 6, 4), yuzuk=yz)
        if tur == 'davet': asagi(1)
        else: W1 = V(1.62 * kar(1, om, .6), -1.55 - on, -3.25); K(1, W1, (.8, .5, -1)); el(W1, (.74, -.30, .40), (-.20, -.85, .50), (0, .6, .8), kivrim=(8, 12, 10), acil=7, bas=(40, 6, 4)); W2 = (W1, W2)
        return W2
    elif tur == 'bel':                                                           # bir el belde, öbürü tezgâhta
        W1 = V(1.16 * om, -.86 - on, -3.95); K(1, W1, (1, 1.0, 0), 1.72, 1.58); el(W1, (-.75, -.55, -.45), (-.2, .9, -.4), (0, 0, 1), kivrim=(16, 20, 14), acil=4, bas=(30, 6, 6))
        W2 = V(-.92 * om, -1.72 - on, -3.92); K(-1, W2, (-1, .5, -.3)); el(W2, (.55, -.80, -.25), (.1, .2, -1), (1, 0, 0), kivrim=(14, 20, 16), acil=5, bas=(34, 6, 4), yuzuk=yz)
    else:                                                                        # kollar kavuşuk
        W1, W2 = V(-.42 * om, -1.08 - on, -3.62 + uz * .6), V(.34 * om, -1.62 - on, -3.32 + uz * .6); K(1, W1, (1, .1, -.6), 1.86, 1.80); el(W1, (-1, .8, -.25), (0, 1, 0), (0, 0, 1), bas=(5, 0, 0)); K(-1, W2, (-1, .1, -.6), 1.86, 1.80); el(W2, (1, .30, .20), (-.4, 1, -.1), (0, 0, 1), kivrim=(20, 26, 20), acil=2, bas=(14, 4, 4), yuzuk=yz)

# ───────── Kişilerin giysisi ─────────
def motif(B, H, i0, i1, renk, b=.055, atla=2):
    """Örtünün gözlerine küçük baklava desen"""
    n = len(H[0])
    for i in range(i0, i1):
        for j in range(n):
            if (j + i * (atla // 2)) % atla: continue
            p = [H[i][j], H[i][(j + 1) % n], H[i + 1][(j + 1) % n], H[i + 1][j]]; o = sum(p, Vector()) / 4; x, y = ((p[1] + p[2]) - (p[0] + p[3])) / 2, ((p[2] + p[3]) - (p[0] + p[1])) / 2
            if x.length < .06 or y.length < .06: continue
            u = x.normalized().cross(y.normalized()).normalized(); u = u if u.dot(o - V(0, .12, .12)) > 0 else -u; x, y = x.normalized() * b * .8, y.normalized() * b
            B.yuz([o + u * .02 + q for q in (x, y, -x, -y)], renk, 'mat', u)

def pazar_k(o, tavir):
    G = Ag(); govde_ayar(o); KZ, KR, SR, TL = '#7d1f27', '#ead9b6', '#c0933f', '#1f5f66'
    elbise(G, lambda z, t: '#d9b877' if abs(t) < 90 else TL); kaftan(G, TL, '#6a2226', SR, [(-5.9, 16), (-4.5, 11), (-3.7, 17), (-3.0, 23), (-2.4, 30), (-1.98, 42), (-1.6, 62)])
    for a in (-2.55, -2.9, -3.25, -3.6): G.boru([gvd(a, 0, .03), gvd(a, 0, .09)], [.045, .03], 7, SR, 'metal')
    kusak(G, '#8a2f2b', ((-4.10, .13, 1.6), (-4.28, .17, -1.8), (-4.48, .17, 1.0), (-4.68, .14, -1.0)), SR)
    sal(G, o, ('#e2d2ad', '#2b3f5c', '#bd8833', '#96382b'))
    for i, (h, r, ya, on, kl) in enumerate(((-1.92, .88, 5, 9, .20), (-1.68, .75, -7, 7, .19), (-1.44, .60, 6, 4, .19))): dolam(G, (0, .10, h), r, r * .90, ya, on, kl, .17, (KZ, ton(KZ, 1.08), KZ)[i], i)
    poz(G, o, dict(tur='kaftan', renk=TL, astar='#6a2226', serit=SR, ic='#d9b877', yuzuk=2), {'normal': 'kavusuk', 'hosnut': 'davet', 'kirgin': 'kavli'}[tavir])
    def ust(B, Y):
        K = kenar(Y, TAM, n=17); H = ortu(B, K, (.96, 1.12, 1.15, 1.22), lambda i, j: KR if i == 0 else ton(KR, .93) if i == 1 else ton(KZ, 1 + .05 * ((i + j) % 2)) if i != 4 else ton(KR, .96), sira=11, kalin=.055, dalga=lambda i, j: .016 * math.sin(j * 1.9 + i * .7)); motif(B, H, 3, 4, SR, .085, 2); motif(B, H, 5, 11, KR, .095, 2)
        for j in list(range(-6, 7)): q = H[1][j % len(K)]; p = q + V(0, -.022, -.045); B.boru([p, p + V(0, -.014, 0)], [.046, .040], 8, '#d9ab4a', 'metal', ust=(0, 0, 1))      # alında pul dizisi
        for s in (1, -1):                                                        # iri küpe, örtünün üstünde
            e = V(s * .80 * o['en'], -.44, -.42); B.boru([e + V(0, 0, .13), e + V(0, 0, .02)], [.014, .014], 5, '#d9ab4a', 'metal'); B.boru([e + V(math.sin(t) * .10, 0, math.cos(t) * .10 - .08) for t in [2 * math.pi * i / 10 for i in range(11)]], [.020] * 11, 5, '#d9ab4a', 'metal', ust=(0, 1, 0)); B.boru([e + V(0, 0, -.19), e + V(0, 0, -.24), e + V(0, 0, -.30)], [.02, .045, .008], 6, '#2f7f84', 'goz')
    return G, ust, {}

def sal(B, o, rk):
    """Sol omuzda çizgili şal: göğüsten omuzun üstüne"""
    A, L_, S_, R = rk; bn = (0, .13, .25, .42, .58, .75, .87, 1); cr = (R, A, S_, A, L_, A, R); w = o['omuz']; k = o['kalin']
    U = [[gvd(a, t0 + (t1 - t0) * b, d + .028 * math.sin(b * 11 + i * .35) - .05 * (2 * b - 1) ** 4) for b in bn] for i, (a, t0, t1, d) in enumerate(((-3.86, 17, 54, .22), (-3.72, 17, 54, .225), (-3.60, 17, 54, .225), (-3.2, 18, 55, .235), (-2.8, 20, 58, .245), (-2.45, 23, 62, .255), (-2.15, 28, 68, .26)))]
    for y, a, b, h in ((-.40, (.62, -1.62), (1.30, -1.92), .0), (-.10, (.64, -1.46), (1.30, -1.80), .03), (.25, (.66, -1.44), (1.30, -1.78), .03), (.68, (.62, -1.66), (1.30, -1.96), 0)): U.append([V(kar(a[0], b[0], q) * w, y * k - .03 * math.sin(q * 3), kar(a[1], b[1], q) + .02 * math.sin(q * 11) + h * math.sin(q * 3.1)) for q in bn])
    U += [[gvd(a, 162 - 40 * b, .22) for b in bn] for a in (-2.4, -3.0)]; d = V(.3, -.75, .6); ic = [[V(q.x - .03, q.y + (.05 if q.y < .3 else -.05), q.z - .04) for q in u] for u in U]
    B.kabuk(U, lambda i, j: (S_ if i == 1 else ton(cr[j], 1.0 - .05 * (i % 2))), kapali=False, dis=d); B.kabuk(ic, '#a8946c', kapali=False, dis=-d)
    for q, x in ((0, -1), (-1, 1)):
        for i in range(len(U) - 1): B.yuz([U[i][q], U[i + 1][q], ic[i + 1][q], ic[i][q]], ton(cr[q], .85), 'mat', V(x, -.3, 0))
    for j in range(14): q = U[0][j // 2].lerp(U[0][j // 2 + 1], .25 + .5 * (j % 2)); B.boru([q, q + V(0, -.01, -.10), q + V(.01, -.01, -.21)], [.020, .030, .010], 5, A if j % 2 else '#c9b184')

def lev(B, o, x, y, z, renk, m='mat', kal=.0):
    """Küçük kutu: yarım eksenler x, y, z"""
    k = [o + x * a + y * b + z * c for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    for f in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)): q = [k[i] for i in f]; B.yuz(q, renk, m, sum(q, Vector()) / 4 - o)
def kemer(B, z, renk, toka, en=.15, d=.10, m='metal', w=.26):
    """Belde kayış ve tokası"""
    H = [[gvd(z + dz, -180 + 360 * j / 28, d + k) for dz, k in ((en, -.06), (en, .03), (0, .045), (-en, .03), (-en, -.06))] for j in range(29)]; B.kabuk(H, lambda i, j: ton(renk, (1.1, 1, .92, .7)[j]), kapali=False)
    o = gvd(z, 0, d + .06); q = [o + V(x, 0, y) for x, y in ((-w, en), (0, en * 1.35), (w, en), (w, -en), (0, -en * 1.35), (-w, -en))]; q += [q[0]]; B.boru(q, [.045] * 7, 5, toka, m, ust=(0, -1, 0)); B.boru([o + V(-w * .8, -.03, 0), o + V(w * .8, -.03, 0)], [.028, .028], 5, toka, m)

ACIK = lambda e: [(.35, 0), (.30, 2), (.50, 4.0), (1.1, 5.6), (2.4, 6.9), (4.0, 7.6)]
def sac(B, Y, o, renk, serit=None, kulakli=True, ayrik=0):
    """Alından arkaya taranmış saç; serit: (j aralığı, renk)"""
    e = o['en']; arka = [(.81 * e, -.04, .20), (.87 * e, .14, .10), (.86 * e, .26, -.20), (.62 * e, .52, -.72), (0, .75, -.85)] if kulakli else [(.80 * e, -.12, -.10), (.80 * e, .0, -.45), (.62 * e, .45, -.80), (0, .75, -.85)]
    K = kenar(Y, ACIK(e), arka, n=20, kalk=.006); n = len(K); f = lambda j: min(j, n - j)
    dl = lambda i, j: (.018 if j % 2 else -.012) + (-.035 * yum(1 - i / 6) if f(j - ayrik) == 0 else 0); z = random.Random(4); t = [z.uniform(.90, 1.12) for _ in range(n)]
    return ortu(B, K, (.90 * e + .02, 1.08, 1.06, 1.05), lambda i, j: serit[1] if serit and j in serit[0] else ton(renk, t[j] * (1 + .04 * (i % 2))), sira=9, kalin=.05, dalga=dl, ilk=.25)
def perde(B, o, renk, ayrik=0., en=.17, uc=None):
    """Ayrımdan iki yana, kulağın üstünden arkaya giden dolgun tutamlar"""
    e = o['en']; bukle(B, [(ayrik, -.84, .84), (ayrik, -.74, .97), (ayrik, -.55, 1.05), (ayrik, -.2, 1.09), (ayrik, .25, 1.02)], .13, renk, 10, ust=(0, -.4, 1), yassi=.6)
    for s in (1, -1):
        for k, (dz, dy, w) in enumerate(((0, 0, en), (.12, .16, en * 1.05), (.20, .36, en))):
            bukle(B, [(ayrik + s * .03, -.74 + dy, 1.02 + dz * .5), (ayrik * .4 + s * .34 * e, -.80 + dy, .88 + dz * .7), (s * .66 * e, -.60 + dy, .60 + dz), (s * .84 * e, -.20 + dy * .7, .26 + dz), (s * .88 * e, .16 + dy * .5, .04 + dz * .8), (s * .72 * e, .50, -.25)], w, uc[2] if uc and (s, k) == uc[:2] else ton(renk, (1, .88, 1.08)[k]), 12, ust=(s * .3, -.6, 1))
def halka(B, o, r, renk, eks=(0, 1, 0), kal=.02, m='metal', n=10):
    e = Vector(eks).normalized(); a = e.cross(V(0, 0, 1) if abs(e.z) < .9 else V(1, 0, 0)).normalized(); b = e.cross(a); B.boru([o + (a * math.cos(t) + b * math.sin(t)) * r for t in [2 * math.pi * i / n for i in range(n + 1)]], [kal] * (n + 1), 5, renk, m, ust=e)
def kupe(B, o, renk, tas, y=-.02, z=-.27, x=.83):
    for s in (1, -1): e = V(s * x * o['en'], y, z); B.boru([e + V(0, 0, .06), e], [.012, .012], 5, renk, 'metal'); B.boru([e, e + V(0, 0, -.06), e + V(0, 0, -.14)], [.015, .040, .008], 6, tas, 'goz')

def silah_k(o, tavir):
    G = Ag(); govde_ayar(o); PAS, DERI, KOYU, CEL = '#8c4124', '#6f4a2e', '#3e2a1d', '#aab2b8'
    elbise(G, PAS, .03); yaka(G, PAS, .58, -1.72, -1.36, acik=13, kenar_=ton(PAS, 1.15))
    zs = (-2.62, -2.72, -3.0, -3.4, -3.8, -4.3, -4.8, -5.4, -5.9); w = (27, 29, 32, 37, 44, 50, 54, 56, 58); n = 10      # deri önlük
    H = [[gvd(a, kar(-b, b, j / n), .11) for j in range(n + 1)] for a, b in zip(zs, w)]; ic = [[p + V(0, .09, 0) for p in q] for q in H]; B = G
    B.kabuk(H, lambda i, j: ton(DERI, .86 if i == 0 or j in (0, n - 1) else 1 + .05 * ((i + j) % 2)), kapali=False, dis=V(0, -1, 0)); B.kabuk([H[0], ic[0]], KOYU, kapali=False, uclar=False, dis=V(0, 0, 1))
    for j, x in ((0, -1), (n, 1)): B.kabuk([[H[i][j], ic[i][j]] for i in range(len(zs))], KOYU, kapali=False, uclar=False, dis=V(x, -.2, 0))
    for s in (1, -1):
        bant(B, [(-2.80, s * 25), (-2.45, s * 30), (-2.15, s * 40), (-1.95, s * 58), (-1.90, s * 85), (-2.0, s * 120)], .10, KOYU, .045, .10); halka(B, gvd(-2.72, s * 25.5, .20), .075, CEL, (0, 1, 0), .022)
        for a in (-2.9, -3.3, -3.7): B.boru([gvd(a, s * (ara(list(zip([-q for q in zs], w)), -a)[0] - 3), .10), gvd(a, s * (ara(list(zip([-q for q in zs], w)), -a)[0] - 3), .145)], [.035, .02], 6, '#b98a4a', 'metal')
    q = [gvd(a, t, .135) for a, t in ((-2.95, 4), (-2.95, 21), (-3.42, 23), (-3.50, 14), (-3.42, 3))]; B.yuz(q, ton(DERI, .84), 'mat', V(0, -1, 0)); q = [gvd(a, t, .15) for a, t in ((-2.93, 3.5), (-2.93, 21.5), (-3.04, 21.5), (-3.04, 3.5))]; B.yuz(q, KOYU, 'mat', V(0, -1, 0))
    B.boru([gvd(-3.02, 9, .13), gvd(-2.74, 8.5, .15), gvd(-2.70, 8.5, .15)], [.05, .05, .03], 6, '#8d8f8c'); B.boru([gvd(-3.02, 16, .13), gvd(-2.80, 16, .15), gvd(-2.62, 16, .15)], [.028, .028, .006], 5, CEL, 'metal')      # cepte bileği taşı ile biz
    kemer(G, -4.30, KOYU, CEL, .13, .13)
    poz(G, o, dict(tur='rulo', renk=PAS, bilek=(KOYU, '#b98a4a')), {'normal': 'bel', 'hosnut': 'davet', 'kirgin': 'kavli'}[tavir])
    SC = '#33211a'; orgu(G, [(.42, .30, -1.05), (.74, -.10, -1.50), (.88, -.72, -2.02), (.80, -1.12, -2.62), (.72, -1.26, -3.20), (.70, -1.28, -3.55)], lambda t: .235 - .07 * t, SC, 9, uc='#3f6672')
    def ust(B, Y):
        sac(B, Y, o, SC); perde(B, o, SC, .10); BZ = '#3f6672'
        for dz, k, w, r in ((0, 0, .120, BZ), (.055, .025, .060, ton(BZ, 1.20))):      # alın bağı: saçın üstünden dolanır
            q = [V(x * o['en'], y - k * (1 if y < 0 else -1), z + dz) for x, y, z in ((0, -.955, .655), (.28, -.94, .655), (.52, -.87, .665), (.73, -.67, .665), (.875, -.28, .62), (.90, .15, .53), (.72, .72, .42), (0, 1.06, .38))]; q = egri(q + [V(-p.x, p.y, p.z) for p in q[-2::-1]], 41); B.boru(q, [(.040, w)] * 41, 8, lambda i, j, r=r: ton(r, 1 + .05 * (j % 2) - .04 * (i % 3 == 0)), uclar=False)
        for a in (0, 1): bukle(B, [(-.86, .10, .56), (-.98, .20, .50 - .05 * a), (-1.02 - .06 * a, .22, .18), (-.98 + .08 * a, .20, -.16 - .10 * a)], .085, ton(BZ, 1 - .1 * a), 8, ust=(-1, -.4, 0))
        B.boru([V(-.88, .02, .66), V(-.95, .06, .58), V(-.95, .08, .49)], [.05, .095, .05], 7, ton(BZ, 1.1))
        for i, (r, c, a, b) in enumerate(((8.7, 5.1, .50, 1.05), (9.3, 5.6, .40, .75), (8.0, 4.6, .16, .5))):      # is lekesi
            q = [yuzey(Y, r + a * math.sin(t) * k, -(c + b * math.cos(t) * k), .016) for t, k in zip([2 * math.pi * u / 9 for u in range(9)], (1, .75, 1.1, .8, 1, .7, 1.05, .85, .9))]; m_ = yuzey(Y, r, -c, .024)
            for u in range(9): B.yuz([q[u], q[(u + 1) % 9], m_], karis(o['ten'], '#2a211d', .36 - .05 * i), 'ten', V(-.5, -1, 0))
        kupe(B, o, '#b98a4a', '#b98a4a')
    return G, ust, dict(kulak='insan')

def omuzluk(B, o, s):
    """Üst üste binen çelik levhalı omuzluk"""
    om = ara(P.GOVDE, -2.4)[0]; C = V(s * (om - .10), .06, -2.52); k = o['kalin']; C1, C2, K1 = '#b4bdc6', '#8e99a5', '#c29a4b'; e = V(s * .50, -.10, .86).normalized(); a = e.cross(V(0, 1, 0)).normalized(); b = e.cross(a)
    for i, (r, t0, t1, dz) in enumerate(((.88, 40, 74, -.36), (.84, 34, 68, -.17), (.80, 0, 62, .04))):
        O_ = C + V(s * -.03 * (2 - i), 0, dz); f = lambda t, u, R: O_ + (e * math.cos(t) * .92 + (a * math.cos(u) + b * math.sin(u)) * math.sin(t) * 1.02) * R * k
        ts = [kar(t0, t1, q / 4) * D for q in range(5)]; H = [[f(max(t, .02), 2 * math.pi * j / 18, r) for j in range(18)] for t in ts]; H += [[f(t1 * D, 2 * math.pi * j / 18, r + .035) for j in range(18)], [f((t1 + 6) * D, 2 * math.pi * j / 18, r + .035) for j in range(18)], [f((t1 + 6) * D, 2 * math.pi * j / 18, r - .06) for j in range(18)]]
        B.kabuk(H, lambda q, j: K1 if q >= 4 else ton((C1, C2)[(i + 1) % 2], 1 + .05 * ((q + j) % 2)), 'celik', uclar=False)
        if i == 2:
            for j in range(0, 18, 3): p = f(52 * D, 2 * math.pi * j / 18, r); B.boru([p, p + (p - O_).normalized() * .045], [.050, .025], 6, K1, 'celik')
    B.boru([C + e * .80 * k * .90 + V(0, 0, .04), C + e * (.80 * k + .0) + V(0, 0, .04)], [.17, .11], 8, K1, 'celik')

def zirh_k(o, tavir):
    G = Ag(); govde_ayar(o); YES, DERI, PR, BAKIR = '#47683f', '#5b3a24', '#c29a4b', '#a34a24'
    elbise(G, YES, .03); yaka(G, YES, .66, -1.80, -1.30, kenar_=PR, disa=.05)
    for a, b in ((-1.95, -4.0),): bant(G, [(a, 0), (-2.3, 0), (-3.0, 0), (b, 0)], .16, lambda i, j: PR if j in (0, 3) else '#2f4a30', .03, .05)
    for a in (-2.15, -2.55, -2.95, -3.35): G.boru([gvd(a, 0, .08), gvd(a, 0, .14)], [.07, .045], 6, PR, 'metal')
    bant(G, [(-1.95, -62), (-2.3, -44), (-2.9, -18), (-3.5, 12), (-4.1, 44), (-4.4, 70)], .13, DERI, .05, .09, 18); p = gvd(-3.16, -5, .20); q = [p + V(x, 0, z) for x, z in ((-.20, .08), (.04, .20), (.20, -.08), (-.04, -.20), (-.20, .08))]; G.boru(q, [.035] * 5, 5, '#b4bdc6', 'celik', ust=(0, -1, 0))
    kemer(G, -4.12, DERI, PR, .17, .13, w=.30)
    poz(G, o, dict(tur='dar', renk=YES, astar=DERI, serit=PR, ic=ton(DERI, 1.3)), {'normal': 'kavusuk', 'hosnut': 'gogus', 'kirgin': 'kavli'}[tavir]); omuzluk(G, o, -1)
    for s in (1, -1):
        yol = [(s * .62, .10, -1.10), (s * .92, -.42, -1.55), (s * .98, -.98, -2.10), (s * .90, -1.28, -2.62), (s * .86, -1.36, -3.10), (s * .85, -1.38, -3.38)]; orgu(G, yol, lambda t: .255 - .06 * t, BAKIR, 8, uc='#b9bec4'); q = egri(yol, 21)
        for i, r in ((10, .235), (15, .225)): d = (q[i + 1] - q[i - 1]).normalized(); G.boru([q[i] - d * .075, q[i] - d * .06, q[i] + d * .06, q[i] + d * .075], [r - .03, r + .02, r + .02, r - .03], 9, lambda a, b: PR if i == 10 else '#b4bdc6', 'celik', ust=(0, -1, 0))
    def ust(B, Y):
        sac(B, Y, o, BAKIR); perde(B, o, BAKIR, 0, .20); kupe(B, o, PR, '#3f7f56')
        for s in (1, -1): orgu(B, [(s * .06, -.80, 1.13), (s * .42, -.84, 1.04), (s * .82, -.60, .80), (s * 1.08, -.18, .46), (s * 1.08, .25, .10)], .125, ton(BAKIR, 1.12), 8, ust=(s * .5, -.6, .8))
    return G, ust, dict(kulak='insan')

def iksir_k(o, tavir):
    G = Ag(); govde_ayar(o); HAR, IC, KAH, KREM = '#8f8436', '#56643a', '#5a3d27', '#d9cba4'
    elbise(G, lambda z, t: '#a59a5c' if abs(t) < 13 else IC if abs(t) < 90 else HAR); yaka(G, KREM, .56, -1.72, -1.28, acik=7)
    kaftan(G, HAR, KAH, '#5f6b34', [(-5.9, 36), (-4.5, 28), (-3.4, 31), (-3.0, 34), (-2.4, 41), (-1.98, 54), (-1.6, 72)], .11, .26, 4)
    for a in (-2.3, -2.7, -3.1, -3.5): G.boru([gvd(a, 0, .03), gvd(a, 0, .09)], [.05, .03], 7, KAH)
    kusak(G, '#7a5a34', ((-4.12, .17, 1.4), (-4.32, .20, -1.6), (-4.52, .17, 1.2)), KREM)
    sise = [(-2.55, '#d08a2c'), (-2.88, '#3f9a8c'), (-3.21, '#b5403c'), (-3.54, '#7a5aa8'), (-3.87, '#7fa83c')]; yol = [(-1.96, 62), (-2.25, 50), (-2.7, 32), (-3.2, 10), (-3.7, -12), (-4.15, -34)]; bant(G, yol, .12, KAH, .05, .20, 20); tb = [(-a, t) for a, t in yol]
    for i, (a, r) in enumerate(sise):                                            # göğüste çapraz kayış, gözlerinde şişeler
        t = ara(tb, -a)[0]; p = gvd(a, t, .33); G.boru([p + V(0, 0, -.19), p + V(0, 0, -.16), p + V(0, 0, .03), p + V(0, 0, .09), p + V(0, 0, .16)], [.06, .092, .092, .045, .045], 8, lambda q, j, r=r: ton(r, (1, 1.05, .9, 1.2)[q] * (1 + .10 * (j % 2))), 'goz'); G.boru([p + V(0, 0, .15), p + V(0, 0, .23)], [.055, .050], 6, '#b98d5b')
        q = [gvd(a - .05 + dz, t + dt, dd) for dt, dd in ((-9, .24), (-5, .43), (5, .43), (9, .24)) for dz in (0,)]; G.kabuk([[x + V(0, 0, h) for x in q] for h in (.055, -.055)], ton(KAH, 1.25), kapali=False, uclar=False, dis=V(0, -1, 0))
    poz(G, o, dict(tur='genis', renk=HAR, astar='#6d7a45', serit='#5f6b34', ic=KREM), {'normal': 'kavusuk', 'hosnut': 'gogus', 'kirgin': 'kavli'}[tavir])
    YS = '#8d9061'
    for a in (0, 1): bukle(G, [(-.30, .55, -1.25), (-.70, .30, -1.50 - .05 * a), (-.92 - .10 * a, -.25, -1.92), (-.98 - .12 * a, -.72, -2.35), (-.95 - .16 * a, -.98, -2.80 - .2 * a)], .19, ton(YS, 1 - .10 * a), 12, ust=(-.3, -1, .4), yassi=.30)
    def ust(B, Y):
        KIR = '#a9a59c'; sac(B, Y, o, KIR, kulakli=False); perde(B, o, KIR, .0, .15); e = o['en']
        K = yolu([(0, -.72, 1.02), (.40, -.66, .96), (.74, -.40, .62), (.90 * e, -.10, .22), (.93 * e, .0, -.25), (.84 * e, .08, -.66), (.52, .55, -1.0), (0, .80, -1.05)], 16); K = K + [V(-q.x, q.y, q.z) for q in K[-2:0:-1]]
        H = ortu(B, K, (1.02, 1.17, 1.18, 1.10), lambda i, j: ton(YS, 1.14) if i < 2 else ton(YS, 1 + .05 * ((i + j) % 2)), sira=10, kalin=.095, dalga=lambda i, j: .016 * math.sin(j * 2.1 + i * .6), ilk=.22); motif(B, H, 4, 5, '#d9cba4', .06, 2)
        s = -1; p0 = V(s * .80, -.36, .50); yol = [p0, p0 + V(s * .10, -.10, .28), p0 + V(s * .24, -.12, .55), p0 + V(s * .42, -.10, .78)]; B.boru(egri(yol, 8), [.020] * 7 + [.008], 5, '#5b6b2f'); q = egri(yol, 8)      # örtüye sokulmuş ot dalı
        for i in range(1, 8):
            for y in (1, -1):
                d = (V(y * .8, -.15, .55) if i < 7 else V(y * .3 - .3, 0, .9)).normalized(); L = .24 - .014 * i; w = d.cross(V(0, -1, 0)).normalized() * .060; a, b, c = q[i], q[i] + d * L * .5 + V(0, -.03, 0), q[i] + d * L
                for g_, k in ((w, 1.1), (-w, .85)): B.yuz([a, b + g_, c, b], ton('#6f8f3a', k * (1 + .06 * (i % 3))), 'mat', V(0, -1, 0)); B.yuz([a + V(0, .01, 0), b + g_ + V(0, .01, 0), c + V(0, .01, 0), b + V(0, .01, 0)], '#55702c', 'mat', V(0, 1, 0))
        for i in (5, 7): B.boru([q[i] + V(0, -.05, .02), q[i] + V(0, -.09, .02)], [.05, .02], 6, '#d9c25a')
    return G, ust, {}

def tuy(B, a, b, renk, en=.13):
    """Tüy kalem: a uç, b tepe"""
    a, b = Vector(a), Vector(b); d = b - a; y = d.cross(V(0, -1, 0)).normalized(); q = [a + d * t + y * .10 * d.length * t * t for t in [i / 10 for i in range(11)]]; B.boru(q, [.018 - .0012 * i for i in range(11)], 5, '#cfc3a4')
    w = (0, 0, 0, .55, .9, 1, 1, .92, .78, .5, .02)
    for i in range(3, 10):
        for s, k in ((1, 1), (-1, .7)): p = [q[i], q[i + 1], q[i + 1] + (y * s * k * w[i + 1] + d.normalized() * .45 * (w[i + 1] > .1)) * en, q[i] + (y * s * k * w[i] + d.normalized() * .45) * en]; r = ton(renk, (1 if s > 0 else .86) * (1 - .06 * (i % 2))); B.yuz([x + V(0, -.012, 0) for x in p], r, 'mat', V(0, -1, 0)); B.yuz([x + V(0, .012, 0) for x in p], ton(r, .8), 'mat', V(0, 1, 0))
def kitap(B, C, R, w=.52, h=.70, t=.13, renk='#7d3430'):
    """Kapalı kitap: iki kapak, sırt, sayfalar, köşe demirleri"""
    x, y, z = [R @ V(*q) for q in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]; lev(B, C, x * (w - .04), y * (t - .03), z * (h - .05), '#e6d8b4')
    for s in (1, -1): lev(B, C + y * s * t, x * w, y * .028, z * h, renk)
    lev(B, C - x * w, x * .03, y * (t + .028), z * h, ton(renk, .8)); G_ = '#c9a04c'; f = C - y * (t + .036)
    for a in (1, -1):
        for b in (1, -1): p = f + x * a * w + z * b * h; B.yuz([p, p - x * a * .20, p - z * b * .20], G_, 'metal', -y)
    B.yuz([f + x * a * w * .42 + z * b * h * .42 for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], G_, 'metal', -y); B.yuz([f - y * .006 + x * a * w * .30 + z * b * h * .30 for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], ton(renk, .75), 'mat', -y)

def kitap_k(o, tavir):
    G = Ag(); govde_ayar(o); MUR, KREM, ACIK_ = '#27406f', '#ece0c4', '#6d7fa6'
    elbise(G, lambda z, t: ACIK_ if abs(t) < 90 else MUR); kaftan(G, MUR, '#1b2c4e', KREM, [(-5.9, 5), (-4.5, 5), (-3.7, 8), (-3.0, 14), (-2.4, 23), (-1.98, 36), (-1.6, 58)], .085, .30)
    for a in (-3.3, -3.65, -4.0): G.boru([gvd(a, 0, .02), gvd(a, 0, .09)], [.05, .03], 7, KREM)
    kusak(G, '#1b2c4e', ((-4.22, .13, 1.0), (-4.42, .15, -1.2)), '#c9a04c'); BS = '#efe4ca'
    for i, (h, r, ya, on, kl) in enumerate(((-1.76, .72, -5, 9, .16), (-1.48, .60, 7, 4, .17))): dolam(G, (0, .10, h), r, r * .92, ya, on, kl, .17, (ton(BS, .93), BS)[i], i + 3)
    st = dict(tur='dar', renk=MUR, astar=KREM, serit=KREM, ic=ACIK_)
    if tavir == 'normal':                                                        # kitabı göğsüne yaslamış
        R = Matrix.Rotation(-9 * D, 3, 'Y') @ Matrix.Rotation(8 * D, 3, 'X'); kitap(G, V(.18, -1.20, -3.42), R); e = o['elo']
        W1, W2 = V(1.02, -1.38, -3.86), V(-.88, -1.36, -3.30); kol(G, o, 1, W1, (1, .5, -.7), st, 1.95, 1.75); kol(G, o, -1, W2, (-1, .4, -.8), st, 1.95, 1.75)
        P.el(G, W1, (-1, -.16, .10), (0, 1, 0), (0, 0, 1), olcu=e, kivrim=(8, 14, 12), acil=4, bas=(35, 4, 4)); P.el(G, W2, (1, -.18, .16), (0, 1, 0), (0, 0, 1), olcu=e, kivrim=(8, 14, 12), acil=4, bas=(35, 4, 4), yuzuk=2)
    else: poz(G, o, st, {'hosnut': 'davet', 'kirgin': 'kavli'}[tavir], tavir == 'kirgin')
    def ust(B, Y):
        K = kenar(Y, TAM, n=17); H = ortu(B, K, (.94, 1.12, 1.15, 1.20), lambda i, j: ACIK_ if i == 0 else ton(BS, 1 - .05 * ((i + j) % 2) - .05 * (i == 1)), sira=11, kalin=.055, dalga=lambda i, j: .022 * math.sin(j * 1.3 + i * .9)); e = o['en']
        for k in range(4): n = len(K); bukle(B, [H[2 + k][j_ % n] * 1.005 for j_ in range(-6 + k, 10 - k)], .075, ton(BS, 1.03 - .05 * (k % 2)), 26, ust=(.3, -.7, .7), yassi=.45, bas=.02)      # örtünün kat yerleri
        g, r = P.GM, .262                                                        # yuvarlak gözlük
        for s in (1, -1):
            c = V(s * g.x * 1.04, -.985, .025); a = V(math.cos(16 * D), s * math.sin(16 * D), 0); B.boru([c + a * r * math.cos(t) + V(0, 0, r * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(17)]], [.021] * 17, 5, '#8a6a34', 'metal', ust=(0, -1, 0))
            B.boru([c + a * s * r + V(0, 0, .03), V(s * .72 * e, -.62, .06), V(s * .78 * e, -.40, .06)], [.018] * 3, 5, '#8a6a34', 'metal')
        x = g.x * 1.04 - r * .96; B.boru([V(-x, -1.055, .06), V(-x * .4, -1.09, .10), V(x * .4, -1.09, .10), V(x, -1.055, .06)], [.019] * 4, 5, '#8a6a34', 'metal')
        tuy(B, (-.74 * e, -.52, .10), (-1.16, -.30, 1.30), '#dfe6ee', .15)
    return G, ust, {}

def buyu_k(o, tavir):
    G = Ag(); govde_ayar(o); MOR, GUM, KOYU, LEY = '#3d2b66', '#c3c8d4', '#251a42', '#7d6bb0'
    elbise(G, lambda z, t: KOYU if abs(t) < 90 else MOR); kaftan(G, MOR, LEY, GUM, [(-5.9, 12), (-4.5, 8), (-3.7, 12), (-3.0, 17), (-2.4, 25), (-1.98, 38), (-1.6, 60)], .085, .09)
    yaka(G, KOYU, .57, -1.72, -1.24, kenar_=GUM); yaka(G, MOR, .68, -1.86, -1.02, acik=60, kenar_=GUM, disa=.08)      # iç dik yaka, dışında arkadan yükselen yaka
    for i, a in enumerate((-2.15, -2.5, -2.85, -3.2, -3.55)):                      # göğüste gümüş işleme
        p = gvd(a, 0, .035); b = .085; G.yuz([p + V(b * .8, 0, 0), p + V(0, 0, b), p + V(-b * .8, 0, 0), p + V(0, 0, -b)], GUM, 'mat', V(0, -1, 0))
        for s in (1, -1): q = [gvd(a - .17 + .10 * math.sin(k * 1.57), s * (2 + 5.5 * k), .045) for k in (0, .5, 1, 1.5, 2)]; G.boru(q, [.010, .018, .020, .016, .006], 5, GUM, ust=(0, -1, 0))
    for s in (1, -1):
        for k in (0, 1): bant(G, [(-1.98, s * (62 + 10 * k)), (-2.3, s * (50 + 8 * k)), (-2.8, s * (40 + 8 * k)), (-3.4, s * (36 + 9 * k)), (-4.0, s * (42 + 6 * k))], .018, GUM, .02, .135)
    kusak(G, KOYU, ((-4.16, .13, 1.0), (-4.34, .15, -1.0)), GUM); p = gvd(-4.22, 0, .27); G.boru([p, p + V(0, -.05, 0)], [.15, .11], 8, GUM, 'celik', ust=(0, 0, 1)); G.boru([p + V(0, -.04, 0), p + V(0, -.10, 0)], [.085, .03], 6, '#7fd4e8', 'isik', ust=(0, 0, 1))
    W = poz(G, o, dict(tur='genis', renk=MOR, astar=LEY, serit=GUM, ic=KOYU, yuzuk=1), {'normal': 'kavusuk', 'hosnut': 'davet', 'kirgin': 'kavli'}[tavir], tavir == 'kirgin'); SY, GS = '#1d1926', '#b9bdc9'
    if W: p = W + V(-.58, -.42, 1.06); r = .20; H = [p + V(math.cos(t) * r * .62, math.sin(t) * r * .62, 0) for t in [2 * math.pi * i / 6 for i in range(6)]]; [G.yuz([H[i], H[(i + 1) % 6], p + V(0, 0, z_)], ton('#8fdcf0', (.80, 1, .9, .72, 1.05, .85)[i]), 'isik', H[i] - p + V(0, 0, z_)) for i in range(6) for z_ in (.34, -.30)]      # avucunun üstünde duran taş
    for s in (1, -1):                                                            # uzun saç: omuzdan öne
        for k, (dx, dy, dz, w) in enumerate(((0, 0, 0, .25), (.20, .10, -.10, .23), (-.14, .05, .10, .19), (.34, .24, .05, .20))):
            bukle(G, [(s * (.62 + dx * .4), .16 + dy, -.55), (s * (.86 + dx * .6), -.06 + dy, -1.15), (s * (.94 + dx), -.46 + dy, -1.80), (s * (.88 + dx), -.98 + dy, -2.45), (s * (.80 + dx), -1.16 + dy, -3.05), (s * (.84 + dx), -1.14 + dy, -3.72 + dz)], w, ton(SY, 1 + .22 * (k % 2)), 14, ust=(s * .3, -1, .2), yassi=.5)
    bukle(G, [(.74, .0, -.62), (.82, -.26, -1.15), (.88, -.66, -1.78), (.82, -1.16, -2.42), (.74, -1.34, -3.02), (.78, -1.32, -3.80)], .105, GS, 14, ust=(.3, -1, .2), yassi=.5)      # tek gümüş tutam
    def ust(B, Y):
        sac(B, Y, o, SY); perde(B, o, SY, 0, .15, (1, 0, GS)); e = o['en']
        for s in (1, -1): bukle(B, [(s * .80 * e, .10, .45), (s * .92 * e, .26, .05), (s * .90 * e, .30, -.45), (s * .80 * e, .26, -1.0), (s * .84 * e, .2, -1.4)], .26, SY, 10, ust=(s, -.5, 0), yassi=.6)
        yol = [yuzey(Y, a, c, .045) for a, c in ((1.55, -7.0), (1.25, -5.6), (1.10, -4), (1.18, -2), (1.38, -.6), (1.55, 1e-6), (1.38, .6), (1.18, 2), (1.10, 4), (1.25, 5.6), (1.55, 7.0))]; q = egri(yol, 31); B.boru(q, [(.018, .026)] * 31, 6, GUM, 'celik', ust=(0, 0, 1))
        p = yuzey(Y, 1.62, 1e-6, .05); B.boru([p + V(0, .02, 0), p + V(0, -.03, 0)], [.095, .075], 8, GUM, 'celik', ust=(0, 0, 1)); a = [p + V(math.cos(t) * .055, -.03, math.sin(t) * .080) for t in [2 * math.pi * i / 8 for i in range(8)]]
        for i in range(8): B.yuz([a[i], a[(i + 1) % 8], p + V(0, -.075, 0)], ton('#8fdcf0', 1 + .10 * (i % 2) - .14 * (i in (5, 6))), 'isik', V(0, -1, 0))
    return G, ust, dict(kulak='elf')

GIY = {'pazar-k': pazar_k, 'silah-k': silah_k, 'zirh-k': zirh_k, 'iksir-k': iksir_k, 'kitap-k': kitap_k, 'buyu-k': buyu_k}
_mlz = P.malzeme
def malzeme():
    """Mirza'nın malzemeleri + soluk çelik (karanlık yansımada kararmasın)"""
    import bpy
    M = _mlz(); x = next(m for a, m in M if a == 'metal').copy(); x.name = 'celik'; p = next(n for n in x.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = .38; p.inputs['Metallic'].default_value = .45; return M + [('celik', x)]
P.malzeme = malzeme
def kur_icin(kisi):
    o = dict(KISI[kisi], ad=kisi)
    def kur(tavir):
        P.TEN = o['ten']; h = hal(o, tavir); G, ust, ek = GIY[kisi](o, tavir); B = Ag(); bas, Y = bas_yap(o, tavir, ek); ust(bas, Y); yon = h['bas']; p = V(0, .10, -1.25)
        M = Matrix.Translation(p) @ Matrix.Rotation(yon[0] * D, 4, 'Z') @ Matrix.Rotation(yon[1] * D, 4, 'X') @ Matrix.Rotation(yon[2] * D, 4, 'Y') @ Matrix.Scale(o['O'], 4) @ Matrix.Translation(V(0, -.10, 1.16)); T = Matrix.Translation(V(0, 0, o['iner']))
        B.kat(G, T); B.kat(bas, T @ M); return B, Matrix.Rotation(12 * D, 4, 'Z') @ T @ M
    return kur

if __name__ == '__main__':
    for k in [k for k in GIY if k in P.SEC] or list(GIY):
        for t in P.TAVIR: P.ciz(k, t, kur_icin(k))
