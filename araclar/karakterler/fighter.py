# -*- coding: utf-8 -*-
"""Fighter (insan, erkek). Kâğıt: gorseller/3d karakterler/fighter-human.jpg"""
import math, random
from mathutils import Matrix, Vector
from beden import *

SILAH = {'R Tut': 'kilic', 'L Tut': 'kalkan_yuvarlak'}
KIZIL, KIZIL_K, ZINCIR, DERI, DERI_K, CELIK, PANT, KUMAS = '#86252f', '#691c27', '#676a70', '#6b4a33', '#4a3224', '#8a8178', '#3b3836', '#75726c'
TEN, SAC, SAC_Y, PIRINC = '#d29a78', '#4a4745', '#7b7873', '#b08d4a'
zincir = lambda i, j: ton(ZINCIR, (1.0, .84)[i % 2] + (.05, -.05)[(i + j) % 2])      # halka örgüsü: sıra sıra açık koyu

def yap():
    B = Beden(omuz=1.06, kol=1.10, bacak=1.06, en=1.02); g, L = Ag(), Ag(); z = random.Random(4)
    # ── Baş: kısa kır saç, kirli sakal, sol gözde yara ──
    g.kat(bas(B, TEN, kes=.70)); L.kat(goz(B, iris='#5d6b74', kas='#3f3a37', kizgin=.9, acik=.88)); L.kat(kulak(B, TEN))
    alin = lambda t: .735 + .03 * math.cos(t * 3 * D) if abs(t) < 48 else kar(.735, .50, yum((abs(t) - 48) / 22)) if abs(t) < 74 else kar(.60, .60, 0) if abs(t) < 104 else kar(.60, .20, yum((abs(t) - 104) / 26))
    g.kat(sac(B, lambda s, t: karis(SAC_Y, SAC, yum((s - .12) / .5)) if abs(t) > 52 else ton(SAC, 1 + .10 * math.sin(t * 7)), alin, kalin=.011, tepe=.007, tutam=.0025))
    for u0, t0, u1, t1, en in ((.86, -34, .765, -44, .022), (.88, -18, .770, -24, .024), (.89, 0, .775, -5, .025), (.88, 16, .775, 15, .024), (.86, 34, .77, 36, .022), (.95, -75, .87, -24, .026), (.95, 75, .87, 26, .026), (.97, 0, .885, -2, .028),
                               (.96, 180, .965, -70, .030), (.96, 150, .965, 60, .030), (.86, 158, .955, 172, .030), (.86, 200, .955, 190, .030), (.72, 172, .85, 180, .032), (.74, 142, .87, 146, .028), (.74, 218, .87, 214, .028)):
        g.kat(tutam(B, ton(SAC, z.uniform(.92, 1.16)), u0, t0, u1, t1, en, .007, kalk=.012, uc=.004 if abs(t1) < 60 else -.002))
    KIR = karis(TEN, SAC, .52); g.kat(sakal(B, lambda i, j: karis(KIR, TEN, .55 if j in (0, 13) else .3 if j in (1, 12) else 0), lambda t: .185 if abs(t) < 9 else .30 if abs(t) < 24 else kar(.26, .46, yum((abs(t) - 24) / 45)), kalin=.0028, yan=80, n=15, tutam_=.0004))
    b = [[B.kafa(u, t, k) for u, t, k in ((.262, x, .0016), (.300, x * .9, .0044), (.318, x * .8, .0016))] for x in (-19, -9, 0, 9, 19)]; g.kabuk(b, {'Head': 1}, ton(KIR, .92), kapali=False)
    for u0, t0, u1, t1 in ((.70, 13, .57, 21), (.47, 25, .36, 33)): g.serit([B.kafa(kar(u0, u1, k), kar(t0, t1, k), .0010) for k in (0, .5, 1)], [B.dis(.8, 20)] * 3, [.0016, .0038, .0016], .0022, {'Head': 1}, '#a5463c')
    # ── Zincir yaka ve omuz örtüsü ──
    T = 22; dis = [z.uniform(-.006, .006) for _ in range(T)]
    H = [[p + V(0, 0, dis[j]) for j, p in enumerate(B.kesit(.752, .021, T))], B.kesit(.782, .022, T), B.kesit(.806, .021, T), B.kesit(.826, .021, T), B.kesit(.843, .021, T, us=1), B.kesit(.860, .025, T, us=1), B.kesit(.872, .024, T, us=1), B.kesit(.872, .016, T, us=1), B.kesit(.850, .010, T, us=1)]
    g.kabuk(H, B.wg, lambda i, j: ton(ZINCIR, .55) if i > 6 else ton(ZINCIR, 1.12) if i in (5, 6) else zincir(i, j))
    # ── Kızıl tabar: gövde ve parça parça etek, altında zincir ──
    g.kabuk([B.kesit(q, .013 + (.002 if q > .7 else 0) + .001 * math.sin(q * 90), 22) for q in (.592, .625, .665, .705, .742, .768)], B.wg, lambda i, j: zincir(i, j) if 62 < (360 * (j + .5) / 22 if (j + .5) < 11 else 360 - 360 * (j + .5) / 22) < 104 else ton(KIZIL, 1 + .07 * math.sin(j * 2.3 + i)))
    g.kat(etek(B, .600, .315, .030, lambda s, t: ton(ZINCIR, .86 if int(s * 9 + .5) % 2 else .66), sis=.009, sutun=20, satir=7, kivrim=.002, w=lambda i, j, p: B.we(p, .60, .28)))
    kir = lambda s, t: karis(KIZIL, '#5a3f35', max(0, s - .62) * 1.5) if int(t / 13) % 4 else karis(KIZIL_K, '#4a342d', max(0, s - .62) * 1.3)
    g.kat(etek(B, .604, .250, .066, kir, sis=.016, sutun=34, satir=6, kivrim=.007, sayi=8, yirtik=.022, panel=((3, 88, 13, 84), (92, 178, 96, 176), (182, 268, 184, 264), (272, 357, 276, 347)), ic=ton(KIZIL_K, .7), tohum=6, bel=.612))
    for x in (1, -1): g.serit([B.kesit(.606, .019, te=[4.5 * x])[0] + V(.0, 0, 0)] + [V(x * kar(.012, .034, k), -kar(.083, .134, k ** .85), kar(.60, .262, k)) for k in (.33, .66, 1)], [V(x * .2, -1, .15)] * 4, .013, .003, lambda i, j, p: B.we(p, .604, .25), DERI)
    # göğüsteki aşınmış rün
    for x0, y0, x1, y1, en in ((-.014, .742, .012, .728, .006), (.010, .742, -.016, .708, .007), (-.026, .700, .022, .716, .006), (-.030, .690, -.012, .700, .005), (.000, .706, .004, .664, .006), (.012, .700, .024, .690, .004)):
        yol = [B.yuzey(kar(y0, y1, k), math.degrees(math.atan2(kar(x0, x1, k), .085)), .0150) for k in (0, .5, 1)]; g.serit(yol, [B.dis(.71, 0)] * 3, [en * .5, en, en * .4], .0022, B.wg, '#a08e79')
    # ── Kemerler, tokalar, sarkan uç ──
    g.kat(kemer(B, .612, .026, .007, DERI, sis=.015)); sark = lambda t: .583 - .030 * math.sin(t * D) - .008 * math.cos(t * D); g.kat(kemer(B, sark, .021, .007, ton(DERI, .85), sis=.021, w={'Pelvis': 1}))
    p = B.yuzey(.612, 0, .024); g.kat(toka(p, V(0, -1, 0), (.034, .036), {'Pelvis': .4, 'Spine': .6}, '#a9a39a')); p = B.yuzey(sark(-12), -12, .030); g.kat(toka(p, B.dis(.58, -12), (.026, .030), {'Pelvis': 1}, '#a9a39a'))
    q = B.yuzey(.600, 8, .028); g.serit([q, q + V(.004, -.004, -.055), q + V(.006, -.012, -.115), q + V(.005, -.018, -.150)], [V(.05, -1, .2)] * 4, [.017, .018, .018, .017], .004, lambda i, j, p: B.we(p, .60, .25), DERI, uc=.014)
    # kese (sağ kalça)
    M = Matrix.Translation(B.yuzey(.560, -52, .040)) @ Matrix.Rotation(-46 * D, 4, 'Z') @ Matrix.Rotation(-6 * D, 4, 'X'); k = Ag(); wp = {'Pelvis': .85, 'R Thigh': .15}
    k.kutu((0, 0, -.004), (.060, .032, .062), wp, DERI, pah=.009, incel=.92); k.kutu((0, -.005, .014), (.064, .034, .034), wp, ton(DERI, .82), pah=.006, incel=.94); k.kutu((0, -.024, -.006), (.012, .006, .020), wp, DERI_K, pah=.002); k.kutu((0, -.026, -.010), (.007, .005, .007), wp, PIRINC, 'metal', pah=.0015); g.kat(k.tasi(M))
    # göğüs kayışı: sağ omuzdan sol kalçaya, önde ve arkada
    on = [(kar(.822, .604, k), kar(-54, 60, yum(k) * .55 + k * .45)) for k in [i / 9 for i in range(10)]]; ar = [(kar(.822, .604, k), kar(-126, -240, yum(k) * .55 + k * .45)) for k in [i / 9 for i in range(10)]]
    for yol in (on, ar): g.serit([B.yuzey(a, t, .0235 if a > .75 else .0175) for a, t in yol], [B.dis(a, t) for a, t in yol], .023, .005, B.wg, DERI)
    a, t = on[3]; g.kat(toka(B.yuzey(a, t, .029), B.dis(a, t), (.030, .034), {'Spine1': 1}, '#a9a39a', yukari=B.yuzey(*on[2]) - B.yuzey(*on[4])))
    # kın (sol kalça): arkaya doğru eğik
    a, b = V(.128, -.022, .575), V(.182, .100, .245); d = (b - a).normalized(); wk_ = {'Pelvis': .8, 'L Thigh': .2}
    g.boru([a.lerp(b, k) for k in (0, .03, .06, .5, .90)], [(.011, .020), (.012, .021), (.0100, .0185), (.0090, .0165), (.0075, .013)], 6, wk_, lambda i, j: PIRINC if i < 2 else DERI_K, on=(0, -.6, -.4)); g.boru([a.lerp(b, k) for k in (.88, .97, 1.03)], [(.0090, .0150), (.0075, .011), (.002, .003)], 6, wk_, CELIK, 'metal', on=(0, -.6, -.4))
    for k0 in (.10, .26): g.boru([a.lerp(b, k0), a.lerp(b, k0 + .045)], [(.0125, .0215), (.012, .021)], 6, wk_, DERI, on=(0, -.6, -.4))
    # ── Kollar: zincir kısa kol, gri gömlek, deri kolluk ve eldiven, iki katlı omuzluk ──
    L.kat(kol_kumas(B, .52, 1.40, .0055, lambda s, j: ton(KUMAS, .92 + .12 * (j % 2)), satir=6, kirisik=.0035)); zk = Ag(); uc = [z.uniform(-.05, .05) for _ in range(12)]
    zk.kabuk([B.kol(t, k, 12) if i < 4 else B.kol(t, k, 12) for i, (t, k) in enumerate(((-.12, .012), (.18, .013), (.44, .014), (.68, .016)))] + [[B.kol(.82 + uc[j], .017, 12)[j] for j in range(12)]], lambda i, j, p: B.wk((-.12, .18, .44, .68, .82)[i]), zincir, ic=ton(ZINCIR, .4)); L.kat(zk)
    L.kat(omuzluk(B, [(-.34, .30, .030, .0625), (.24, .46, .0560, .0600), (.40, .60, .0525, .0560)], CELIK, kenar='#75583f', kaldir=.006))
    L.serit([B.omuz + V(-.030, .046, .024), B.omuz + V(-.036, .018, .046), B.omuz + V(-.036, -.018, .046), B.omuz + V(-.030, -.044, .022)], [V(-.4, .5, 1), V(-1, .1, .5), V(-1, -.1, .5), V(-.4, -.5, 1)], [.020, .030, .030, .020], .006, {'L Clavicle': .7, 'L UpperArm': .3}, '#75583f')
    L.kat(bilezik(B, 'kol', [(1.36, .000), (1.24, .0200), (1.21, .0205), (1.21, .0245), (1.27, .0245), (1.34, .0185), (1.62, .0110), (1.92, .0095), (2.02, .0100), (2.04, .002)], lambda i, j: DERI_K if i < 2 else ton(DERI, 1.12) if i == 3 else DERI, w=lambda i, j, p: {'L Forearm': 1} if i < 7 else {'L Forearm': .5, 'L Hand': .5}))
    for t in (1.50, 1.74): L.kat(bilezik(B, 'kol', [(t, .009), (t, .0165 - (t - 1.5) * .012), (t + .075, .0160 - (t - 1.5) * .012), (t + .075, .009)], DERI_K, w={'L Forearm': 1}))
    L.kat(el(B, DERI, buyuk=1.22, kivrik=24))
    # ── Bacaklar: koyu pantolon, geniş konçlu çizme ──
    L.kat(bacak_kumas(B, .10, 1.42, .008, lambda s, j: ton(PANT, 1 + .10 * (j % 2)), satir=7, kirisik=.003)); camur = lambda s: karis(DERI, '#8a7350', .35 * s)
    L.kat(bilezik(B, 'bacak', [(1.40, .002), (1.12, .0190), (1.10, .0215), (1.12, .0260), (1.24, .0250), (1.46, .0290), (1.48, .0250), (1.46, .0130)], lambda i, j: DERI_K if i in (0, 1, 6) else camur(.8) if i == 4 else ton(DERI, 1.05), n=10, w=lambda i, j, p: B.wb(1.3)))
    L.kat(bacak_kumas(B, 1.38, 2.06, .0125, lambda s, j: karis(ton(DERI, .92), '#8a7350', .3 * s), satir=5, kirisik=.0030, sis1=.0085)); L.kat(ayak(B, karis(DERI, '#8a7350', .22), DERI_K, sis=.10))
    g.kat(L); g.kat(L.ayna()); return B, g
