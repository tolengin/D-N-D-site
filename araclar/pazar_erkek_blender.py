# -*- coding: utf-8 -*-
"""Pazarın erkek satıcıları: silahçı, zırhçı (cüce), iksirci, kitapçı, büyülü eşyacı (elf). Belden yukarısı, üç tavır.
  python araclar/agir.py blender araclar/pazar_erkek_blender.py -- CIKTI [silah-e zirh-e iksir-e kitap-e buyu-e] [normal|hosnut|kirgin …] [hizli] [yuz]
Ağ, yüz tablosu, el, ışık ve kamera pazar_mirza_blender'dan gelir (o dosya değişmez). Burada her kişinin yüz ölçüsü (egri), sakalı, saçı,
giysisi ve duruşu vardır. Eksen aynı: X karakterin SOLU, -Y önü, Z yukarı; göz hizası z = 0. Hazır model yok."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pazar_mirza_blender as P
from pazar_mirza_blender import Ag, D, V, Matrix, Vector, ara, dirsek, el, gvd, kar, karis, sik, ton, yum, yuzey
GOVDE0 = list(P.GOVDE)

# ───────── Kişiler ─────────
# egri: yüzü eğip büken ölçüler → en (z, yana çarpan), boy (z → yeni z), burun (uzun, geniş, kemer, düşük), yanak, cene, kasalti, goz (ara, boy, eğim)
KISI = {
 'silah-e': dict(ten='#a56a45', dudak='#8b4c3c', sac='#2a2120', ak='#5b4d47', kas='#231b19', iris=('#1d120b', '#4a2d18', '#6b4423'), kiris=2, bas_o=1.10, boyun=1.22,
    egri=dict(en=[(-1.1, 1.22), (-.8, 1.16), (-.4, 1.05), (.1, 1.0), (.6, .97), (1.2, .96)], boy=[(-1.2, -1.16), (-.6, -.60), (0, 0), (1.3, 1.22)], burun=(-.03, 1.30, .05, .0), yanak=.0, cene=.10, kasalti=.07, goz=(.012, .95, 0)),
    sakal=(13.4, 13.4, 13.6, 12.6, 12.2, 11.8, 11.0, 7.5, 9), kalin=.42, tel=.8, bk=.72, kas_k=1.15, kas_z=(2.80, 2.62, 2.45, 2.36, 2.56, 3.10), omuz=1.10,
    hal=dict(normal=dict(g=.62, ki=.030, ko=.010, goz=.95, agiz=0, bas=(-4, -3, 1)), hosnut=dict(g=1.20, ki=.055, ko=.030, goz=.94, agiz=0, bas=(-2, 1, -3)), kirgin=dict(g=-.10, ki=-.022, ko=.0, goz=.86, agiz=0, bas=(-15, 2, -3)))),
 'zirh-e': dict(ten='#d2926e', dudak='#ab5f4e', sac='#a8481c', ak='#d98a45', kas='#97401a', iris=('#1a2417', '#3f5a35', '#5f7d4a'), kiris=3, bas_o=1.30, boyun=1.25,
    egri=dict(en=[(-1.1, 1.20), (-.6, 1.20), (-.2, 1.18), (.2, 1.10), (.8, 1.06), (1.2, 1.04)], boy=[(-1.2, -1.08), (-.6, -.55), (0, 0), (.4, .36), (1.3, 1.05)], burun=(.10, 1.55, .02, .03), yanak=.06, cene=0, kasalti=.10, goz=(.030, .92, -.05)),
    sakal=(13.4, 13.4, 13.4, 12, 11, 10, 9, 5.5, 8), kalin=1.2, tel=1.2, bk=1.45, kas_k=1.75, kas_z=(2.75, 2.45, 2.25, 2.20, 2.55, 3.30), omuz=1.06,
    hal=dict(normal=dict(g=1.10, ki=.055, ko=.035, goz=.96, agiz=0, bas=(-3, 0, 1.5)), hosnut=dict(g=1.45, ki=.085, ko=.060, goz=.90, agiz=.075, bas=(1, -4, 5)), kirgin=dict(g=-.10, ki=-.050, ko=.0, goz=.84, agiz=0, bas=(-15, 0, -3)))),
 'iksir-e': dict(ten='#d9ab86', dudak='#b57664', sac='#e6e0d4', ak='#f4f0e6', kas='#d6cfc2', iris=('#1f2a2e', '#4d6a70', '#7d9a9c'), kiris=5, bas_o=1.06, boyun=.80,
    egri=dict(en=[(-1.1, .74), (-.8, .78), (-.45, .84), (-.15, .93), (.2, .93), (.8, .92), (1.2, .92)], boy=[(-1.2, -1.32), (-.6, -.66), (0, 0), (1.3, 1.30)], burun=(.10, .86, .07, .07), yanak=-.08, cene=.04, kasalti=.03, goz=(-.012, .94, -.08)),
    sakal=(14, 14, 14, 13.6, 13.4, 13.0, 12.2, 9.4, 10), kalin=.75, tel=1.0, bk=.85, kas_k=1.05, kas_z=(2.40, 2.20, 2.10, 2.15, 2.60, 3.45), omuz=.88,
    hal=dict(normal=dict(g=.85, ki=.050, ko=.010, goz=.92, agiz=0, bas=(-4, 5, 3)), hosnut=dict(g=1.30, ki=.075, ko=.040, goz=.96, agiz=0, bas=(-1, 3, -4)), kirgin=dict(g=-.12, ki=-.030, ko=.0, goz=.84, agiz=0, bas=(-17, 3, -4)))),
 'kitap-e': dict(ten='#cf9e78', dudak='#bb7d66', sac='#4a2c1a', ak='#7a4c2c', kas='#3a2316', iris=('#1c1a10', '#4b5a2c', '#74803f'), kiris=0, bas_o=1.05, boyun=.82,
    egri=dict(en=[(-1.1, .78), (-.8, .82), (-.45, .90), (-.1, .95), (.3, .95), (.8, .95), (1.2, .95)], boy=[(-1.2, -1.13), (-.6, -.58), (0, 0), (1.3, 1.26)], burun=(-.05, .74, -.02, -.03), yanak=.02, cene=0, kasalti=-.05, goz=(.005, 1.14, .02)),
    sakal=None, bk=.36, genc=3, al=.06, kas_k=.68, kas_z=(2.35, 2.12, 2.00, 2.02, 2.40, 3.00), omuz=.90,
    hal=dict(normal=dict(g=.72, ki=.045, ko=.020, goz=1.02, agiz=0, bas=(-5, 2, -3)), hosnut=dict(g=1.20, ki=.070, ko=.050, goz=1.04, agiz=0, bas=(-1, 3, 4)), kirgin=dict(g=-.20, ki=-.030, ko=.010, goz=.88, agiz=0, bas=(-17, 3, 3)))),
 'buyu-e': dict(ten='#dfc0ab', dudak='#b88582', sac='#b9bdc9', ak='#eceef4', kas='#8b8f9e', iris=('#241a3a', '#5b4a9a', '#9a8be0'), kiris=0, bas_o=1.06, boyun=.80,
    egri=dict(en=[(-1.1, .66), (-.8, .73), (-.45, .86), (-.15, .93), (.3, .90), (.8, .88), (1.2, .88)], boy=[(-1.2, -1.36), (-.6, -.71), (0, 0), (1.3, 1.38)], burun=(-.03, .68, .02, .02), yanak=-.05, cene=.03, kasalti=-.02, goz=(.0, 1.05, .16)),
    sakal=None, bk=0, sivri=1, genc=1, al=.05, kas_k=.62, kas_z=(2.45, 2.18, 1.95, 1.84, 2.0, 2.5), omuz=.92,
    hal=dict(normal=dict(g=.50, ki=.035, ko=.015, goz=.90, agiz=0, bas=(-5, -2, 1)), hosnut=dict(g=.95, ki=.045, ko=.035, goz=.92, agiz=0, bas=(-2, 3, 4)), kirgin=dict(g=-.14, ki=-.026, ko=.0, goz=.80, agiz=0, bas=(-17, -4, -2)))),
}

def egri(e):
    """Başın bütün noktalarını kişinin ölçüsüne göre taşıyan eğri: göz, kapak, kaş, sakal birlikte gider, arada delik açılmaz"""
    ga, gb, ge = e['goz']; bu, bg, bk, bd = e['burun']; tepe = lambda x, a, b: yum(1 - abs(x - a) / b)
    def f(p):
        x, y, z = p; s = -1 if x < 0 else 1; x = abs(x); on = yum((-y - .25) / .35)
        dx, dz = x - P.GM.x, z - P.GM.z; w = (1 - yum((math.hypot(dx, dz) - .27) / .24)) * on                    # göz çevresi: boy ve eğim
        x += w * dx * (gb - 1); z += w * (dz * (gb - 1) + dx * ge) + 0; x += ga * on * sik(x / .14) * (1 - yum((x - .58) / .25)) * tepe(z, 0, .7)
        n = on * (1 - yum((x - .02) / .20)) * yum((z + .47) / .12) * (1 - yum((z - .02) / .20))                  # burun
        y -= n * (bu * yum((.12 - z) / .40) + bk * tepe(z, -.08, .18)); z -= n * bd * yum((-z - .05) / .25); m = on * yum((z + .50) / .12) * (1 - yum((z + .10) / .20)) * (1 - yum((x - .22) / .14)); x *= 1 + (bg - 1) * m
        k = on * tepe(x, .52, .30) * tepe(z, -.45, .38); y -= e['yanak'] * k * 1.2; x += e['yanak'] * k * .6
        y -= e['cene'] * on * tepe(z, -.98, .30) * (1 - yum((x - .15) / .30)); y -= e['kasalti'] * on * tepe(z, .33, .24) * (1 - yum((x - .55) / .2))
        x *= ara(e['en'], z)[0]; b = e['boy']; z = ara(b, z)[0] if b[0][0] < z < b[-1][0] else z + (b[0][1] - b[0][0] if z <= b[0][0] else b[-1][1] - b[-1][0]); return V(x * s, y, z)
    return f

def tutam(B, a, m, b, n, en, kal, renk, mm='mat'):
    """Bir tutam kıl: kökü a, en geniş yeri m, ucu b; n dışa"""
    n = Vector(n).normalized(); d = (b - a).normalized(); y = d.cross(n)
    if y.length < 1e-4: return
    y.normalize(); l, r, u = m + y * en, m - y * en, m + n * kal; k1, k2, ku = a + y * en * .55, a - y * en * .55, a + n * kal * .7
    for q, t in (((k1, l, u, ku), 1.0), ((k2, r, u, ku), .92), ((l, b, u), 1.05), ((r, b, u), .95)): B.yuz(list(q), ton(renk, t), mm, n)

def halka(o, r, u, y, n=14): return [o + u * (r * math.cos(2 * math.pi * i / n)) + y * (r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def cember(B, o, r, u, y, kal, renk, m='metal', n=16, k=5):
    """İnce çember (gözlük, halka): kapalı boru"""
    ek = u.cross(y).normalized(); H = [[o + (u * math.cos(a) + y * math.sin(a)) * (r + kal * math.cos(q)) + ek * kal * math.sin(q) for q in [2 * math.pi * j / k for j in range(k)]] for a in [2 * math.pi * i / n for i in range(n + 1)]]; B.kabuk(H, renk, m, uclar=False)

# ───────── Kafa ızgarası: tepeden enseye; i 0–4 kubbe, 5+ yüzün sırası; j 0–9 yüzün sütunu, 10–14 arka ─────────
def izgara(Y, tepe=.40):
    arka = lambda e, z: [V(e.x * math.cos(b), e.y + (ara([(-1.2, .30), (-.9, .45), (-.6, .72), (-.3, .90), (0, 1.0), (.4, 1.02), (.85, .86)], z)[0] + .1 - e.y) * math.sin(b), z) for b in [math.pi / 2 * k / 5 for k in range(1, 6)]]
    S = [list(r) + arka(r[-1], r[-1].z) for r in Y]; R0, a0, o = S[0], 28 * D, V(0, .12, 0); ust = []
    for a in (90, 76, 62, 49, 38): a *= D; k = math.cos(a) / math.cos(a0); ust.append([V((p.x - o.x) * k, o.y + (p.y - o.y) * k, .85 + tepe * (math.sin(a) - math.sin(a0)) / (1 - math.sin(a0))) for p in R0])
    return ust + S
def kn(K, i, j, d=0.0):
    """Izgarada nokta: eksi j sağ yarı; d dışa"""
    s = -1 if j < 0 else 1; j = min(abs(j), 13.999); i = sik(i, 0, len(K) - 1.001); a, b = int(i), int(j); p = K[a][b].lerp(K[a][b + 1], j - b).lerp(K[a + 1][b].lerp(K[a + 1][b + 1], j - b), i - a)
    n = (p - V(0, .12, sik(p.z, -.3, .30))).normalized(); p = p + n * d; return V(p.x * s, p.y, p.z)
def dis_k(p): return p - V(0, .12, sik(p.z, -.3, .30))
def sac_kabuk(B, K, var, kal, renk, uc=.006, m='mat'):
    """Saç ya da başlık: var(i, j) dolu hücreler; kenarı incelir, çıplak tenle arasında delik kalmaz"""
    def d(i, j):
        for a in (i - 1, i):
            for b in (j - 1, j):
                if a >= 0 and 0 <= b < 14 and a < len(K) - 1 and not var(a, b): return uc
        return kal(i, j)
    for s in (1, -1):
        for i in range(len(K) - 1):
            for j in range(14):
                if var(i, j): p = [kn(K, a, s * (b + 1e-5), d(a, b)) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; B.yuz(p, renk(i, j), m, dis_k(sum(p, Vector()) / 4))
def bant(B, K, i0, i1, d, renk, m='mat', kat=5):
    """Başın çevresinde bant (i0–i1 ızgara sırası)"""
    js = list(range(0, 14)) + [13.99]; js = [-q for q in js[:0:-1]] + js
    H = [[kn(K, kar(i0, i1, a), j if j else 1e-5, e) for a, e in ((0, .0), (.04, d), (.5, d * 1.25), (.96, d), (1, .0))] for j in js]; B.kabuk(H, renk if callable(renk) else (lambda i, j: ton(renk, (.9, 1.05, .95, .75)[j % 4] * (1 - .03 * (i % 2)))), m, kapali=False)

# ───────── Baş ─────────
def pury(Y, n):
    """Genç yüz: yanak ve göz altındaki kırıklar n kez yumuşatılır; göz, burun, ağız yerinde kalır"""
    for _ in range(n):
        E = [[p.copy() for p in q] for q in Y]
        for r in range(7, 12):
            for c in range(3 if r < 9 else 5, 8): Y[r][c] = E[r][c].lerp((E[r - 1][c] + E[r + 1][c] + E[r][c - 1] + E[r][c + 1]) / 4, .6)
    return Y

def bas_yap(kim, tavir):
    k_ = KISI[kim]; h, z = P.HAL[tavir], random.Random(11); TEN, DUDAK, SAC, AK, KAS = k_['ten'], k_['dudak'], k_['sac'], k_['ak'], k_['kas']
    Y = pury(P.yuz_noktalari(h), k_.get('genc', 0)); K = izgara(Y, k_.get('tepe', .40)); B, L, g, nC = Ag(), Ag(), h['g'], len(Y[0]) - 1; SAKAL = k_['sakal']; dis = lambda p: p - V(0, .15, p.z * .55)
    # ── ten ──
    for r in range(len(Y) - 1):
        for c in range(nC):
            if r == 5 and 2 <= c <= 5: continue
            p = [Y[r][c], Y[r][c + 1], Y[r + 1][c + 1], Y[r + 1][c]]; o = sum(p, Vector()) / 4; k = 0
            if r in (7, 8, 9) and 3 <= c <= 6: k = k_.get('al', .12)
            if r in (8, 9) and c <= 1: k = k_.get('al', .13) * 1.2
            renk = ton(karis(TEN, '#b8583f', k), 1 + z.uniform(-.016, .016))
            if r == 4 and 2 <= c <= 5: renk = karis(TEN, '#8d5238', .26)
            if r == 6 and 2 <= c <= 5: renk = karis(TEN, '#8a4f3b', .18 if k_['kiris'] else .10)
            if r in (11, 12) and c <= 2: renk = DUDAK if r > 11 else ton(DUDAK, .92)
            if r == 13 and c <= 3 and SAKAL: renk = karis(TEN, SAC, .35)
            if r == 12 and h['agiz'] and c <= 2: continue
            d = dis(o)
            if r == 9 and c <= 1: d = V(0, -.3, -1)
            L.yuz(p, renk, 'ten', d)
    for i in range(len(K) - 1):                                                  # kubbe ve arka: ten
        for j in range(14):
            if i < 5 or j >= 9: p = [K[i][j], K[i][j + 1], K[i + 1][j + 1], K[i + 1][j]]; L.yuz(p, ton(TEN, 1 + z.uniform(-.015, .015)), 'ten', dis_k(sum(p, Vector()) / 4))
    ust, alt = [Y[5][c] for c in range(2, 7)], [Y[6][c] for c in range(2, 7)]; ice = V(0, .05, 0)
    for Q, r in ((ust, .72), (alt, .86)):
        for a, b in zip(Q, Q[1:]): L.yuz([a, b, b + ice, a + ice], ton(TEN, r), 'ten')
    for a, b, k0, k1 in zip(ust, ust[1:], (.004, .014, .019, .017), (.014, .019, .017, .010)):
        o = V(0, -.010, 0); L.yuz([a + o + V(0, 0, .003), b + o + V(0, 0, .003), b + o - V(0, 0, k1), a + o - V(0, 0, k0)], '#2a1a14', 'mat', V(0, -1, 0))
    p = Y[5][6]; L.yuz([p + V(-.02, -.012, .006), p + V(.030, .012, -.012), p + V(-.012, -.012, -.010)], '#2a1a14', 'mat', V(0, -1, 0))
    def cizgi(yol, en, renk, kalk=.004):
        q = [yuzey(Y, a, b, kalk) for a, b in yol]
        for i in range(len(q) - 1):
            e0, e1 = [en * math.sin(math.pi * sik((i + k) / (len(q) - 1), .06, .94)) for k in (0, 1)]; L.yuz([q[i] + V(0, 0, e0), q[i + 1] + V(0, 0, e1), q[i + 1] - V(0, 0, e1), q[i] - V(0, 0, e0)], renk, 'ten', V(q[i].x * .6, -1, 0))
    kr = k_['kiris']
    for a, b in (((5.2, 6.25), (4.75, 6.75)), ((5.5, 6.3), (5.6, 6.9)), ((5.9, 6.25), (6.5, 6.75)))[:kr]: cizgi([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], .005 + .003 * max(0, g), ton(TEN, .78))
    cizgi([(9.1, 2.35), (9.8, 2.95), (10.6, 3.55)], .013 if kr else .007, ton(TEN, .70 if kr else .84), .007)
    if kr > 3:                                                                   # yaşlı: alın ve göz altı çizgileri
        for r in (1.05, 1.45): cizgi([(r, 0), (r - .10, 1.4), (r - .06, 2.8), (r + .12, 4.4)], .010, ton(TEN, .80), .005)
        cizgi([(6.9, 2.4), (7.35, 3.4), (7.3, 4.6), (6.8, 5.6)], .009, ton(TEN, .80), .006); cizgi([(8.9, 5.0), (9.9, 5.0), (10.8, 4.6)], .012, ton(TEN, .82), .006)
    # ── kulak ──
    k = V(.80, .02, -.08); KU = [(0, -.05, .20), (.055, .0, .25), (.10, .09, .21), (.115, .13, .08), (.085, .11, -.06), (.05, .05, -.17), (.0, -.03, -.21), (-.01, -.06, -.08), (-.01, -.07, .08)]
    if k_.get('sivri'): KU = [(.02, -.06, .24), (.22, .08, .44), (.50, .26, .68), (.29, .18, .24), (.15, .13, -.03), (.06, .06, -.17), (.0, -.03, -.21), (-.01, -.06, -.08), (-.01, -.07, .08)]
    dk = [k + V(*q) for q in KU]; o = k + V(.0, .02, .0); o2 = o + (V(.09, .02, .11) if k_.get('sivri') else V(0, 0, 0)); ic = [q.lerp(o2, .40) + V(.004, -.014, 0) for q in dk]
    for i in range(9): j = (i + 1) % 9; L.yuz([dk[i], dk[j], ic[j], ic[i]], ton(TEN, 1.0), 'ten', V(1, -1, 0)); L.yuz([ic[i], ic[j], o2 + V(.0, .03, 0)], ton(TEN, .78), 'ten', V(1, -1, 0)); L.yuz([dk[i], dk[j], V(.70, .16, min(dk[j].z, .3)), V(.70, .16, min(dk[i].z, .3))], ton(TEN, .9), 'ten', dk[i] - k)
    B.kat(L); B.kat(L, Matrix.Scale(-1, 4, (1, 0, 0)))
    for s in (1, -1): B.yuz([yuzey(Y, a, s * b, .003) for a, b in ((9.50, .40), (9.45, .92), (9.78, .92), (9.80, .55))], ton(TEN, .5), 'ten', V(0, -.4, -1))
    # ── gözler ──
    I1, I2, I3 = k_['iris']; GM, GR = P.GM, P.GR
    for s in (1, -1):
        m = V(GM.x * s, GM.y, GM.z); E = Ag(); H = [[m + V(math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)) * (GR - .012) for b in [2 * math.pi * j / 14 for j in range(14)]] for a in [x * D for x in (.5, 20, 40, 60, 85)]]; E.kabuk(H, '#e6ddd0', 'goz', dis=V(0, -1, 0))
        b = h['bas']; bak = (Matrix.Rotation(-(12 + b[0]) * D, 3, 'Z') @ Matrix.Rotation(-(5 + b[1]) * D, 3, 'X') @ V(0, -1, 0)).normalized(); sag = bak.cross(V(0, 0, 1)).normalized(); yuk = sag.cross(bak)
        if yuk.z < 0: yuk = -yuk
        if sag.x < 0: sag = -sag
        def kapak(r, d, renk, n=12, dx=0, dz=0, mm='goz'):
            q = [m + (bak + sag * (dx + r * math.cos(t)) + yuk * (dz + r * math.sin(t))).normalized() * (GR + d) for t in [2 * math.pi * i / n + .2 for i in range(n)]]; o = m + (bak + sag * dx + yuk * dz).normalized() * (GR + d)
            for i in range(n): E.yuz([q[i], q[(i + 1) % n], o], renk, mm, V(0, -1, 0))
        kapak(.385, .003, I1); kapak(.325, .005, I2); kapak(.24, .0065, I3, 10); kapak(.165, .008, '#120b08', 10); kapak(.070, .010, '#fff2da', 6, -.12, .09, 'isik'); kapak(.030, .011, '#ffe6c0', 5, .13, -.12, 'isik'); B.kat(E)
    # ── ağız çizgisi ──
    agz = [yuzey(Y, 12, c, .006) for c in (-3.05, -2, -1, 0, 1, 2, 3.05)]; en = [.003, .008, .009, .008, .009, .008, .003]
    if h['agiz']:                                                                # aralık ağız: koyu iç, üst dişler
        a_, b_ = [[yuzey(Y, r, c, 0) for c in (-3, -2, -1, 0, 1, 2, 3)] for r in (12, 13)]; ic = V(0, .06, .01)
        for i in range(6): B.yuz([a_[i] + ic, a_[i + 1] + ic, b_[i + 1] + ic, b_[i] + ic], '#3a1613', 'mat', V(0, -1, 0)); B.yuz([a_[i] + V(0, .035, .015), a_[i + 1] + V(0, .035, .015), a_[i + 1].lerp(b_[i + 1], .55) + V(0, .037, 0), a_[i].lerp(b_[i], .55) + V(0, .037, 0)], '#e9dfcb', 'goz', V(0, -1, 0))
    for i in range(0 if h['agiz'] else 6): B.yuz([agz[i] + V(0, 0, en[i]), agz[i + 1] + V(0, 0, en[i + 1]), agz[i + 1] - V(0, 0, en[i + 1]), agz[i] - V(0, 0, en[i])], karis(ton(DUDAK, .45), '#4a211b', .5), 'mat', V(0, -1, 0))
    # ── yanak ve çene sakalı ──
    if SAKAL:
        kal, tel = k_['kalin'], k_['tel']; bs = lambda c: kar(SAKAL[min(8, int(abs(c)))], SAKAL[min(8, int(abs(c)) + 1)], abs(c) % 1); DG = [max(SAKAL[max(0, i - 1)], SAKAL[min(8, i)]) for i in range(10)]; dg = lambda c: kar(DG[min(8, int(abs(c)))], DG[min(9, int(abs(c)) + 1)], abs(c) % 1)
        T = lambda r, c: kal * sik((r - dg(c) + .1) / 2.4) * (.070 + .050 * yum((r - 13) / 4) * (1 - abs(c) / 9)) * (.5 if abs(c) > 6.5 else .8 if abs(c) > 5.5 else 1) + .004
        ak = lambda r, c: sik(k_.get('ak_k', .30) + .30 * yum((r - 12.5) / 3.5) * yum(1 - abs(c) / 4.2) + z.uniform(-.24, .24))
        for s in (1, -1):
            for r in range(5, 17):
                for c in range(9):
                    if r >= SAKAL[c] - .5: p = [yuzey(Y, a, s * (b + 1e-4), T(a, b)) for a, b in ((r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c))]; o = sum(p, Vector()) / 4; B.yuz(p, ton(karis(SAC, AK, ak(r, c) * .8), .86), 'mat', dis(o))
        def tut(r0, c0, r1, c1, en, kl, renk, uz=0.0, t0=None):
            t = lambda r, c: T(r, abs(c)) if t0 is None else t0
            a, b = yuzey(Y, r0, c0, t(r0, c0) - .012), yuzey(Y, r1, c1, t(r1, c1) + .005); b.z -= uz; rm, cm = kar(r0, r1, .42), kar(c0, c1, .42); o = yuzey(Y, rm, cm, t(rm, cm) + .004); o.z -= uz * .3; tutam(B, a, o, b, dis((a + b) / 2), en, kl, renk)
        for s in (1, -1):
            for i, r0 in enumerate((5.9, 7.4, 8.9, 10.2, 11.2, 12.2, 13.2, 14.1, 15.0, 15.8)):
                for j in range(12):
                    r, c = r0, (j + (.5 if i % 2 else .02)) * .72 + z.uniform(-.05, .05)
                    if j == 0 and i % 2 == 0: c = .001
                    if c < 0 or c > 7.9 or (c < .2 and s < 0): continue
                    if c > 7.05 and r < 9.6:
                        if r > SAKAL[7] - 1: tut(r, s * c, r + 2.0, s * c, .050, .016, karis(SAC, AK, ak(r, c)), t0=.018)
                        continue
                    if r + .4 < max(bs(c), dg(c) - .8): continue
                    k = 1 - c / 9; r += z.uniform(-.28, .28); tut(r, s * c, min(17, r + 2.1 * (.75 + .25 * tel)), s * c * (.95 if r > 12 else .985), (.046 + .010 * k) * (.8 + .2 * tel), .020 * tel, karis(SAC, AK, ak(r, c)), .05 * tel * yum((r - 13.5) / 2.5) * (.4 + k))
    # ── bıyık ──
    bk = k_['bk']
    if bk:
        for s in (1, -1):
            yol = [yuzey(Y, a, s * b, d) for a, b, d in ((10.30, 0, .050), (10.38, 1.0, .060), (10.55, 2.0, .066), (10.90, 2.9, .062), (11.30, 3.6, .062), (11.55, 4.25, .058))]
            if bk < .6: yol = [yuzey(Y, a, s * b, d) for a, b, d in ((10.36, .16, .008), (10.34, .8, .014), (10.44, 1.6, .016), (10.66, 2.3, .014), (10.98, 2.85, .012), (11.25, 3.25, .008))]
            for i, q in enumerate(yol): q.z += .030 * max(0, g) * (i / 5) ** 2 if bk >= .6 else 0
            kes = [(a * bk, b * bk) for a, b in ((.034, .044), (.048, .066), (.050, .070), (.044, .056), (.032, .036), (.006, .008))]
            if bk > 1.2:                                                         # cüce: uçları aşağı kıvrılan gür bıyık
                e = yol[-1]; q = sik((g - .85) / .6); yol = yol[:5] + [e + V(s * (.06 + .05 * q), -.06, -.10 + .08 * q), e + V(s * (.10 + .14 * q), -.06, -.30 + .20 * q), e + V(s * (.02 + .34 * q), -.05, -.46 + .42 * q)]; kes = [(.06, .07), (.085, .10), (.095, .11), (.09, .10), (.08, .085), (.065, .07), (.045, .05), (.008, .008)]
                for i, q in enumerate(yol): q.y -= .03 + .012 * i
            B.boru(yol, kes, 7, lambda i, j: karis(SAC, AK, sik((.35, .25, .30, .20, .40, .3, .45)[i] + (.0, .16, .05, .20, .02, .12, .0)[j])), ust=(0, 0, 1), don=.2)
    # ── kaş ──
    kk = k_['kas_k']
    for s in (1, -1):
        cs = (1.45, 2.3, 3.3, 4.6, 5.7, 6.55); yol = [yuzey(Y, a, s * b, .020) for a, b in zip(k_['kas_z'], cs)]
        B.boru(yol, [(.020 * min(kk, 1.3), .034 * kk), (.030 * min(kk, 1.3), .050 * kk), (.032 * min(kk, 1.3), .052 * kk), (.030 * min(kk, 1.3), .046 * kk), (.024, .034 * kk), (.006, .008)], 6, lambda i, j: karis(KAS, AK, (.10, .06, .12, .10, .22)[i] + .05 * (j % 2)), ust=(0, 0, 1))
        if kk > .9:
            for b, u in ((1.7, .55), (2.6, .65), (3.6, .8), (4.9, .75)): a = k_['kas_z'][2]; u *= max(1, kk * .85); q = [yuzey(Y, r, s * c, .034 * max(1, kk * .85)) for r, c in ((a + .45, b), (a + .1, b + u * .42), (a - (.35 if kk < 1.3 else .12), b + u))]; tutam(B, *q, dis(q[1]), .026 * kk, .022 * kk, karis(KAS, AK, z.uniform(.05, .35)))
    SUS[kim](B, Y, K, z, k_, tavir)
    f = egri(k_['egri']); B.v = [f(p) for p in B.v]; EK.get(kim, lambda *a: 0)(B, f, Y, K, z, k_, tavir); bo = k_['boyun']
    B.boru([V(0, .12, -.70), V(0, .10, -1.25), V(0, .16, -1.85)], [(.54 * bo, .56 * min(bo, 1.1)), (.53 * bo, .56 * min(bo, 1.1)), (.66 * bo, .64 * min(bo, 1.1))], 12, ton(TEN, .93), 'ten', ust=(0, -1, 0)); return B

def kutle(B, tab, z, renk, satir, en=.085, sut=9, uz=.42, kal=.045, aci=105):
    """Çeneden sarkan sakal gövdesi; tab: (z, yarı en, ön y, derinlik). Üstü sıra sıra tutamla kaplanır"""
    def p(a, t, d=0.0): w, y, e = ara(tab, a) if a >= tab[0][0] else tab[0][1:]; q = V(w * math.sin(t * D), y + e * (1 - math.cos(t * D)), a); n = V(math.sin(t * D) * e, -math.cos(t * D) * max(w, .05), 0).normalized(); return q + n * d, n
    zs = [q[0] for q in tab[::-1]]; te = [-aci + 2 * aci * i / 12 for i in range(13)]; B.kabuk([[p(a, t)[0] for t in te] for a in zs], lambda i, j: ton(renk(.2), .8), kapali=False)
    for i, a in enumerate(satir):
        for j in range(sut):
            t = (-aci + 2 * aci * (j + (.5 if i % 2 else 0)) / (sut - .5)) + z.uniform(-3, 3); u = uz * z.uniform(.85, 1.15)
            if abs(t) > aci: continue
            q0, n = p(a, t, -.005); q1, _ = p(a - u * .45, t * .97, .012); q2, _ = p(max(a - u, tab[0][0] - .06), t * .92, .010); tutam(B, q0, q1, q2, n, en * z.uniform(.85, 1.1), kal, renk(z.uniform(.0, .75)))
def orgu(B, yol, r, renk, n, on=(0, -1, 0)):
    """Saç örgüsü: yol boyunca iki yandan çapraz gelen dolgun parçalar"""
    top = [0]
    for a, b in zip(yol, yol[1:]): top.append(top[-1] + (b - a).length)
    def nok(t): t = sik(t, 0, 1) * top[-1]; i = next((i for i in range(len(yol) - 1) if t <= top[i + 1] + 1e-9), len(yol) - 2); return yol[i].lerp(yol[i + 1], (t - top[i]) / (top[i + 1] - top[i]))
    on = Vector(on)
    for i in range(n):
        s = 1 if i % 2 else -1; t = i / n; d = 1.55 / n; a, b = nok(t), nok(min(1, t + d)); e = (b - a).normalized(); y = e.cross(on).normalized() * s; k = r * (1 - .35 * t); o = on * k * .25
        B.boru([a + y * k * .55, a.lerp(b, .22) + y * k * .62 + o, a.lerp(b, .55) + y * k * .18 + o * 1.5, a.lerp(b, .85) - y * k * .42 + o * .4, b - y * k * .55], [k * .22, k * .56, k * .62, k * .42, k * .12], 6, lambda q, j: renk((.15, .45, .3, .05)[q] + .12 * (j % 2)), ust=on)
def bilezik(B, o, e, r, renk='#c9a24a', h=.09, n=9): e = Vector(e).normalized(); B.boru([o - e * h, o - e * h * .8, o + e * h * .8, o + e * h], [r * .92, r * 1.12, r * 1.12, r * .92], n, lambda i, j: ton(renk, (.8, 1.05, .8)[i] * (1 - .06 * (j % 2))), 'metal', ust=(0, -1, .1))

# ───────── Gövde ortak parçaları ─────────
def yz(a, t):
    """Gövde yüzeyinde dışa bakan yön"""
    n = (gvd(a, t + 2) - gvd(a, t - 2)).cross(gvd(a + .04, t) - gvd(a - .04, t)); p = gvd(a, t) - V(0, .1, a); return (n if n.dot(p) > 0 else -n).normalized()
def serit(B, yol, en, d, renk, kal=.035, m='mat', uc=False):
    """Gövdeye yatan şerit; yol: (z, açı); d: yüzeyden uzaklık"""
    q = [gvd(a, t, 0) + yz(a, t) * d for a, t in yol]; H = []
    for i, (a, t) in enumerate(yol):
        n = yz(a, t); g = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); y = g.cross(n).normalized(); e = en[i] if isinstance(en, (list, tuple)) else en; H.append([q[i] - y * e - n * .06, q[i] - y * e + n * kal, q[i] + n * kal * 1.15, q[i] + y * e + n * kal, q[i] + y * e - n * .06])
    B.kabuk(H, renk if callable(renk) else (lambda i, j: ton(renk, (.72, 1.0, .97, .78, .7)[j])), m)
def ince(yol, n=4):
    """Kırık yolu eğri gibi sıklaştırır (Catmull)"""
    p = [yol[0]] + list(yol) + [yol[-1]]; S = []
    for i in range(1, len(p) - 2):
        for k in range(n): t = k / n; S.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*p[i - 1:i + 3])))
    return S + [tuple(yol[-1])]
def elbise(B, renk, d=.06, ust=-1.45, dal=.03, tohum=3, alt=-5.9):
    """Kapalı üst: boyundan aşağı bütün gövde"""
    z = random.Random(tohum); zs = [a for a in (-5.9, -5.2, -4.7, -4.3, -3.9, -3.5, -3.1, -2.75, -2.4, -2.15, -1.95, -1.78, -1.62, -1.45) if alt <= a <= ust]; te = [-180 + 15 * i for i in range(25)]; q = [z.uniform(-1, 1) for _ in te]; q[-1] = q[0]
    B.kabuk([[gvd(a, t, d + dal * q[j] * yum((-a - 1.8) / 1.2)) for j, t in enumerate(te)] for a in zs], renk if callable(renk) else (lambda i, j: ton(renk, 1 + .05 * ((i + j) % 2) - .03 * (j % 3 == 0))), kapali=False)
def yaka(B, halkalar, renk, bos=7, son=180, n=9, on=.05):
    """Boynu saran yaka: halkalar (yarıçap, z); bos: öndeki açıklık (derece)"""
    for s in (1, -1): ha = [s * kar(bos, son, i / (n - 1)) for i in range(n)]; B.kabuk([[V(r * math.sin(t * D), .13 - r * .96 * math.cos(t * D), h - on * math.cos(t * D)) for t in ha] for r, h in halkalar], renk if callable(renk) else (lambda i, j: ton(renk, 1 - .10 * i)), kapali=False)
def kusak(B, renk, zler=(-4.10, -4.30, -4.50, -4.68), d=.17, orta=None):
    for i, a in enumerate(zler):
        H = [[gvd(a + .03 * (-1) ** i * math.sin(t * D) + dz, t, d + .03 * (i % 2) + dd) for dz, dd in ((.13, -.06), (.09, .03), (0, .055), (-.09, .02), (-.13, -.06))] for t in [-180 + 360 * j / 28 for j in range(29)]]; B.kabuk(H, lambda k, j: ton(renk if i != 1 or not orta else orta, (1.08, 1.0, .86, .7)[j]), kapali=False)
def kemer(B, a, h, d, renk, toka='#c9a24a', tk=.24, yan=0):
    H = [[gvd(a + dz, t, d + dd - yan * yum((abs(t) - 74) / 14)) for dz, dd in ((h, -.08), (h, .0), (h * .8, .035), (-h * .8, .035), (-h, .0), (-h, -.08))] for t in [-180 + 360 * j / 28 for j in range(29)]]; B.kabuk(H, lambda k, j: ton(renk, (.8, 1.15, 1.0, .8, .6)[j]), kapali=False)
    if toka:
        o = gvd(a, 0, d + .05); x, y = V(1, 0, 0), V(0, 0, 1); n = V(0, -1, 0); dik = lambda w, h, k: [o + x * a_ * w + y * b_ * h + n * k for a_, b_ in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]
        B.kabuk([dik(tk, tk, -.03), dik(tk, tk, .05), dik(tk * .72, tk * .72, .05), dik(tk * .70, tk * .70, .0)], lambda i, j: ton(toka, (.7, 1.05, .6)[i] * (1 - .05 * (j % 2))), 'metal', uclar=False); B.boru([o + V(-tk * .8, -.05, 0), o + V(tk * .1, -.075, 0), o + V(tk * .85, -.05, 0)], [.03, .03, .022], 5, toka, 'metal')

def kol(B, s, W, kutup, tohum, k_, g, a=2.28, b=2.10):
    """Kol: g → renk, kolluk 'uzun' / 'kivrik', manset (renk, renk), genis (ağız payı), dar, ic (içlik), bilek (deri bileklik rengi)"""
    z = random.Random(tohum); om, kal = k_['omuz'], g.get('kal', 1.0); S = V(s * 1.60 * om, .10, -2.36); E = dirsek(S, W, a, b, kutup); u = (E - S).normalized(); f = (W - E).normalized(); b = (W - E).length; renk = g['renk']; TEN = k_['ten']; ust = (0, -1, .3)
    k = [V(s * 1.02 * om, .12, -2.22), V(s * 1.40 * om, .10, -2.24)]; yol = k + [S + u * t * a / 2.28 for t in (.12, .55, 1.0, 1.45, 1.80)] + [E - u * .22, E + (f - u) * .10, E + f * .25]; c = [.40, .47, .53, .53, .50, .48, .46, .45, .45, .45]; n = 10; kiv = g.get('kolluk') == 'kivrik'
    if kiv: yol += [E + f * .42]; c += [.45]
    else: yol += [E + f * t * (b - .36) / 1.74 for t in (.60, 1.0, 1.40, 1.74)]; e = g.get('genis', 0); c += [.44 + e * .3, .42 + e * .6, .41 + e * .9, .42 + e]
    q = [[1 + z.uniform(-.045, .045) + (.05 if i in (5, 7, 9, 11) else -.03 if i in (6, 8, 10) else 0) for j in range(n)] for i in range(len(yol))]; B.boru(yol, [x * kal for x in c], n, lambda i, j: ton(renk, 1 + .05 * ((i + j) % 2)), ust=ust, dalga=lambda i, j: q[i][j], uclar=False)
    if kiv:
        o = E + f * .36; B.boru([o + f * t for t in (0, .03, .10, .17, .20, .27, .33, .34)], [r * kal for r in (.44, .50, .52, .50, .47, .50, .47, .36)], n, lambda i, j: ton(renk, (1.1, 1.18, 1.12, .8, 1.15, 1.05, .8)[i] * (1 - .04 * (j % 2))), ust=ust)
        yo = [E + f * t for t in (.25, .70, .70 + (b - .70) * .35, .70 + (b - .70) * .7, b - .02, b + .10)]; B.boru(yo, [(x * kal, y * kal) for x, y in ((.36, .36), (.395, .38), (.375, .345), (.30, .27), (.225, .19), (.20, .165))], 9, lambda i, j: ton(TEN, 1 - .035 * ((i + j) % 2)), 'ten', ust=ust)
        if g.get('bilek'):
            r = g['bilek']; o0, o1 = b - .86, b - .20; B.boru([E + f * t for t in (o0, o0 + .02, o0 + .10, o0 + .12, o1 - .12, o1 - .10, o1 - .02, o1)], [x * kal for x in (.33, .415, .41, .385, .315, .335, .325, .24)], 10, lambda i, j: ton(r, (.8, 1.25, .9, 1.0, .9, 1.25, .7)[i] * (1 - .06 * (j % 2))), ust=ust, uclar=False)
            for t in (.35, .62): m = kar(o0, o1, t); R = kar(.405, .325, t) * kal; B.boru([E + f * (m - .035), E + f * (m - .03), E + f * (m + .03), E + f * (m + .035)], [R * .9, R * 1.07, R * 1.07, R * .9], 10, ton(r, .62), ust=ust, uclar=False); t_ = (f.cross(V(0, 1, 0))).normalized(); p = E + f * m + V(0, -R * 1.06, 0) + (V(0, 0, .02)); B.boru([p, p + V(0, -.045, 0)], [.05, .035], 6, '#c9a24a', 'metal', ust=(0, 0, 1))
    else:
        m1, m2 = g.get('manset', (renk, renk)); e = g.get('genis', 0); o = E + f * (b - .40); r = (.42 + e) * kal
        B.boru([o, o + f * .02, o + f * .06, o + f * .20, o + f * .25], [r, r + .055, r + .065, r + .055, r + .01], n, lambda i, j: ton(m2 if i in (1, 3) else m1, 1 - .03 * (j % 2)), ust=ust, uclar=False); B.boru([o + f * .235, o + f * .24], [r + .02, .22], n, ton(m1, .5), ust=ust, uclar=False)
        if e: B.boru([o + f * .24, o + f * .02], [r + .005, .24], n, ton(renk, .5), ust=ust, uclar=False)
        ic = g.get('ic', '#e4d5b4'); B.boru([o + f * .05, o + f * .33, o + f * .37], [.27 * min(1, kal * 1.05), .285 * min(1, kal * 1.05), .225], 9, lambda i, j: ton(ic, 1 if i else .95), ust=ust)
    return E

# ───────── Silahçı ─────────
DERI, DERI2 = '#7b4a28', '#4d2d1a'
def sus_silah(B, Y, K, z, k_, tavir):
    var = lambda i, j: i < 6 or (i == 6 and j >= 7) or (7 <= i <= 11 and j >= 8) or (11 < i < 18 and j >= 9)
    sac_kabuk(B, K, var, lambda i, j: .030, lambda i, j: karis(k_['sac'], k_['ak'], z.uniform(0, .22)))
    bant(B, K, 5.30, 6.05, .050, lambda i, j: ton(DERI, (.95, 1.12, 1.0, .75)[j % 4] * (1 - .05 * (i % 2))))
    for j in (-6, -4, -2, 0, 2, 4, 6): o = kn(K, 5.68, j or 1e-5, .058); n = dis_k(o).normalized(); B.boru([o, o + n * .03], [.034, .022], 6, '#c9a24a', 'metal', ust=(0, 0, 1))
def giy_silah(B, k_, t):
    G = '#7a2226'; elbise(B, G, .05); yaka(B, ((.92, -1.70), (.80, -1.50), (.76, -1.36), (.70, -1.37), (.70, -1.55)), lambda i, j: ton(G, (1.0, 1.15, .9, .6)[i]), bos=16, on=.12)
    on = [(-1.74, 7), (-1.95, 5), (-2.2, 3), (-2.36, 0)]                         # göğüs yırtmacı ve bağcık
    for s in (1, -1): serit(B, [(a, s * (t + 2)) for a, t in on], .035, .06, ton(G, 1.2), .03)
    te = lambda a: ara([(-5.9, 86), (-4.5, 82), (-3.9, 74), (-3.45, 56), (-3.0, 40), (-2.62, 33), (-2.38, 31)], a)[0]; zs = (-5.9, -5.2, -4.6, -4.2, -3.8, -3.4, -3.0, -2.65, -2.38)
    H = [[gvd(a, te(a) * u, .135 + .012 * math.cos(u * 9 + a)) for u in [-1 + 2 * j / 12 for j in range(13)]] for a in zs]; B.kabuk(H, lambda i, j: ton(DERI, 1.0 + .05 * ((i * 2 + j) % 3 - 1)), kapali=False)
    for s in (1, -1): serit(B, [(a, s * (te(a) - 1.5)) for a in zs], .05, .13, ton(DERI, 1.28), .035)
    serit(B, [(-2.42, t) for t in range(-32, 33, 8)], .055, .13, ton(DERI, 1.28), .035)
    for s in (1, -1):                                                            # askılar ve tokaları
        serit(B, ince([(-2.52, s * 26), (-2.2, s * 30), (-1.95, s * 38), (-1.74, s * 52), (-1.60, s * 78), (-1.62, s * 105), (-1.85, s * 135), (-2.4, s * 150)], 2), .115, .10, DERI2, .05); o = gvd(-2.42, s * 27.5) + yz(-2.42, s * 27.5) * .19; n = yz(-2.42, s * 27.5); B.boru([o, o + n * .05], [.095, .07], 8, '#c9a24a', 'metal', ust=(0, 0, 1))
    c = [[gvd(a, t, .155) for t in (-17, -8, 0, 8, 17)] for a in (-3.62, -3.0)]; B.kabuk(c, ton(DERI, .88), kapali=False); serit(B, [(-3.0, t) for t in (-18, -9, 0, 9, 18)], .045, .15, ton(DERI, 1.2), .03); serit(B, [(-3.62, t) for t in (-17, 0, 17)], .025, .15, DERI2, .02)
    for s in (1, -1): serit(B, [(a, s * 17.3) for a in (-3.62, -3.3, -3.0)], .025, .15, DERI2, .02)
    kemer(B, -4.28, .17, .20, DERI2, yan=.125)
def cekic(B, W, d, avuc, yon, uz=(.55, 1.15), o=1.0):
    """Elin içinden geçen sap ve demir baş"""
    d, a = Vector(d).normalized(), Vector(avuc).normalized(); y = Vector(yon).normalized(); m = W + d * .78 * o + a * .19 * o; B.boru([m - y * uz[0], m, m + y * uz[1]], [.075, .085, .075], 7, lambda i, j: ton('#8a5a30', 1 - .08 * (j % 2)), ust=tuple(a)); u = m + y * uz[1]; x = y.cross(a).normalized()
    B.boru([u - x * .50, u - x * .45, u - x * .18, u - x * .14, u + x * .14, u + x * .18, u + x * .45, u + x * .50], [.20, .25, .25, .20, .20, .25, .25, .20], 8, lambda i, j: ton('#8f959c', (1, .95, .8, .9, .8, .95, 1)[i] * (1 - .08 * (j % 2))), 'metal', ust=tuple(y), don=math.pi / 8); B.boru([u + y * .15, u + y * .31], [.08, .07], 7, '#8a5a30')
def dur_silah(G, t, k_):
    s1, s2 = dict(renk='#7a2226', kolluk='kivrik', kal=1.10), dict(renk='#7a2226', kolluk='kivrik', bilek=DERI, kal=1.10)
    if t == 'normal':
        W1, W2 = V(1.62, -1.20, -4.05), V(-.78, -1.92, -3.62); kol(G, 1, W1, (.42, 1, 0), 1, k_, s1); kol(G, -1, W2, (-1, .5, -.55), 2, k_, s2)
        el(G, W1, (-.75, -.62, -.22), (-.55, .8, 0), (0, 0, 1), kivrim=(55, 70, 40), acil=1, bas=(30, 20, 20), olcu=1.12); d, a = (1, -.10, -.06), (0, 1, -.10); el(G, W2, d, a, (0, 0, 1), kivrim=(62, 78, 40), acil=1, bas=(30, 34, 24), olcu=1.12); cekic(G, W2, d, a, (.20, -.04, 1), (.62, 1.10), 1.12)
    elif t == 'hosnut':
        W1, W2 = V(2.10, -.55, -6.4), V(-2.02, -2.05, -3.42); kol(G, 1, W1, (1, .8, 0), 1, k_, s1); kol(G, -1, W2, (-.35, .5, -1), 2, k_, s2); davet(G, W2, 1.12)
    else: kavus(G, k_, s1, s2, 1.12)
def davet(G, W, o=1.0, tasi=False, **y):
    """Buyur eden açık el: avuç müşteriye; tasi: avuç yukarı, üstünde bir şey durur"""
    if not tasi: el(G, W, (-.80, -.12, .50), (.2, -.85, .45), (.4, .4, .6), kivrim=(5, 10, 9), acil=8, bas=(40, 4, 4), olcu=o, **y)
    else: el(G, W, (-.42, -.62, .42), (.22, -.55, .80), (-.8, .2, .3), kivrim=(8, 14, 12), acil=8, bas=(44, 8, 6), olcu=o, **y)
def kavus(G, k_, s1, s2, o=1.0, dz=0.0, **y):
    """Kollar göğüste kavuşur"""
    W1, W2 = V(-.40, -1.22, -3.66 + dz + (.16 if s1.get('genis') else 0)), V(.34, -1.84, -3.34 + dz); E = kol(G, 1, W1, (1, .1, -.6), 1, k_, s1, 2.0, 1.9); kol(G, -1, W2, (-1, .1, -.6), 2, k_, s2, 2.0, 1.9); el(G, W1, (-1, .8, -.25), (0, 1, 0), (0, 0, 1), bas=(5, 0, 0), olcu=o); el(G, W2, (1, .30, .20), (-.4, 1, -.1), (0, 0, 1), kivrim=(20, 26, 20), acil=2, bas=(14, 4, 4), olcu=o, **y); return E

def taranmis(B, K, z, k_, kal, en=.075, uz=.7, kabar=.035, ak=(.0, .6), sik_=.15, yan=(5.5, 6.5, 7.5), yan_j=7.0, duz=False):
    """Arkaya taranmış saç: tepede önden arkaya düz giden, yanda kulağın üstünden geriye akan tutamlar"""
    o = V(0, .12, 0); R = [math.atan2(p.x, -(p.y - .12)) for p in K[5]]; aci = (90, 76, 62, 49, 38, 28)
    def yer(x, y):
        t = math.atan2(abs(x), -(y - .12)); j = next((j for j in range(14) if R[j] <= t <= R[j + 1]), 13); c = sik((t - R[j]) / max(1e-6, R[j + 1] - R[j])); q = K[5][j].lerp(K[5][j + 1], c) - o; k = math.hypot(x, y - .12) / math.hypot(q.x, q.y); return k, j + c
    def us(x, y, d):
        k, j = yer(x, y); a = math.acos(sik(k, 0, 1) * math.cos(28 * D)) / D; i = next((n + (aci[n] - a) / (aci[n] - aci[n + 1]) for n in range(5) if a >= aci[n + 1] - 1e-6), 5); return kn(K, i, math.copysign(max(j, 1e-5), x if x else 1), d)
    if duz:                                                                      # düz, sıkı taranmış: önden arkaya kesintisiz şeritler
        rk = lambda: karis(k_['sac'], k_['ak'], z.uniform(*ak)); m = int(.70 / sik_)
        for n in range(-m, m + 1):
            x = n * sik_; H = []; k0, k1 = rk(), rk()
            for i in range(9):
                q = []
                for e, d in ((-.62, kal * .75), (-.2, kal + kabar), (.2, kal + kabar), (.62, kal * .75)):
                    u = (x + e * sik_) * (1 - .10 * (i / 8)); y = -1.2
                    while yer(u, y)[0] > .985: y += .02
                    q.append(us(u, kar(y, .80, (0, .035, .12, .25, .38, .52, .68, .84, 1)[i]), .004 if i == 0 else d))
                H.append(q)
            B.kabuk(H, lambda i, j: (k1, k0, ton(k1, .9))[j], kapali=False, dis=V(0, -.2, 1))
        for s in (1, -1):
            for n, i in enumerate(yan): H = [[kn(K, i + e * .42 + .09 * (j - yan_j), s * min(13.9, j), .004 if j == yan_j else d) for e, d in ((-.7, kal * .7), (-.2, kal + kabar), (.2, kal + kabar), (.7, kal * .7))] for j in [yan_j + (13.9 - yan_j) * t for t in (0, .035, .12, .25, .38, .52, .68, .84, 1)]]; k0, k1 = rk(), rk(); B.kabuk(H, lambda i, j: (k1, k0, ton(k1, .9))[j], kapali=False, dis=V(s, -.1, .1))
        return
    m = int(.74 / sik_)
    for n in range(-m, m + 1):
        x = n * sik_; y = -1.2
        while yer(x, y)[0] > .985: y += .02
        y += .16 * (n % 2); ilk = True
        while y < .75:
            u = uz * z.uniform(.85, 1.15); e = z.uniform(-.3, .3) * sik_; a, b, c = us(x, y, kal * (.70 if ilk else .55)), us(x + e * .5, y + u * .42, kal + .022), us(x + e, min(.92, y + u), kal + .008); tutam(B, a, b, c, dis_k(b), en * z.uniform(.85, 1.15), kabar, karis(k_['sac'], k_['ak'], z.uniform(*ak))); y += u * .52; ilk = False
    for s in (1, -1):
        for n, i in enumerate(yan):
            j = yan_j + (.45 if n % 2 else 0)
            while j < 13: q = i + z.uniform(-.2, .2); u = 2.6 * z.uniform(.85, 1.15); a, b, c = kn(K, q, s * j, kal * .3), kn(K, q + .15, s * min(13.9, j + u * .42), kal + .006), kn(K, q + .35, s * min(13.9, j + u), kal * .75); tutam(B, a, b, c, dis_k(b), en * .95, kabar * .6, karis(k_['sac'], k_['ak'], z.uniform(*ak))); j += .9

# ───────── Zırhçı: cüce ─────────
CELIK, PIRINC = '#a9b0b8', '#c9a24a'
def sus_zirh(B, Y, K, z, k_, tavir):
    rk = lambda i, j: karis(k_['sac'], k_['ak'], z.uniform(0, .35))
    sac_kabuk(B, K, lambda i, j: i < 5 or (5 <= i <= 6 and j >= 7) or (7 <= i <= 10 and j >= 8) or (10 < i < 19 and j >= 9), lambda i, j: .12 if j < 9 or i < 9 else .16, rk, uc=.002); taranmis(B, K, z, k_, .125, 0, 0, .065, (0, .6), .165, (4.7, 5.4, 6.1, 6.8, 7.5, 8.2), 6.7, True)
def ek_zirh(B, f, Y, K, z, k_, tavir):
    rk = lambda t: karis(k_['sac'], k_['ak'], sik(t))
    kutle(B, [(-1.86, .16, -1.00, .06), (-1.62, .44, -1.08, .25), (-1.30, .68, -1.15, .45), (-1.02, .82, -1.18, .65), (-.80, .84, -1.14, .80)], z, rk, (-.80, -.95, -1.12, -1.30, -1.48), .10, 11, .46, .06)
    for x, y0, z0, z1, r in ((.0, -1.20, -1.22, -2.12, .21), (.50, -1.00, -1.12, -1.88, .145), (-.50, -1.00, -1.12, -1.88, .145)):
        yol = [V(x, y0 + .06, z0), V(x * 1.08, y0 - .07, kar(z0, z1, .4)), V(x * 1.10, y0 - .02, z1)]; orgu(B, yol, r, rk, 8 if r > .2 else 7); e = yol[2]; bilezik(B, V(x * .3, y0 - .03, 0) * 0 + yol[0].lerp(yol[1], .30) + V(0, -.02, 0), (0, 0, 1), r * .98, CELIK if x else PIRINC, .055); bilezik(B, e + V(0, 0, .02), (0, 0, 1), r * .62, PIRINC, .07)
        for q in (-1, 0, 1): tutam(B, e + V(q * .03, -.02, -.03), e + V(q * r * .5, -.05, -.16), e + V(q * r * .5, -.02, -.34), V(q * .5, -1, 0), r * .42, .04, rk(.3 + .2 * q))
def giy_zirh(B, k_, t):
    G = '#2f5b3c'; elbise(B, G, .05); yaka(B, ((.98, -1.74), (.86, -1.52), (.80, -1.40), (.72, -1.42)), lambda i, j: (PIRINC, ton(G, .8), ton(G, .6))[i], bos=10)
    for s in (1, -1): serit(B, [(a, s * 5.5) for a in (-5.9, -5.0, -4.4, -3.8, -3.2, -2.6, -2.2)], .05, .06, PIRINC, .03)
    serit(B, ince([(-1.72, 62), (-2.0, 46), (-2.5, 30), (-3.1, 8), (-3.6, -16), (-4.0, -42), (-4.2, -80)], 2), .13, .09, DERI, .05); kemer(B, -4.12, .20, .14, DERI2, PIRINC, .30, .07)
def omuzluk(B, S, E):
    """Çelik omuzluk: kubbe ile iki kat dilim, kenarları pirinç perçinli"""
    u = (E - S).normalized(); A = (V(.62, -.12, .78)).normalized(); x = A.cross(V(0, 1, 0)).normalized(); y = A.cross(x); C = S + V(.02, 0, .02); mv = lambda i, j: ton(CELIK, 1 - .07 * ((i + j) % 2))
    for t0, t1, r0, r1 in ((.98, .60, .62, .70), (.66, .28, .64, .745)):
        B.boru([S + u * t0, S + u * (t0 - .03), S + u * (t0 - .09), S + u * t1], [r1 * .93, r1 + .02, r1, r0], 12, lambda i, j: ton(CELIK, (.7, 1.12, .92)[i] * (1 - .07 * (j % 2))), 'metal', ust=(0, -1, .2), uclar=False)
    H = [[C + (A * math.cos(a * D) * .80 + (x * math.cos(q) * .86 + y * math.sin(q) * .84) * math.sin(a * D)) for q in [2 * math.pi * j / 14 for j in range(14)]] for a in (2, 26, 48, 68, 86)]; B.kabuk(H, mv, 'metal', uclar=False)
    H = [[C + (A * h + (x * math.cos(q) * .86 + y * math.sin(q) * .84) * r) for q in [2 * math.pi * j / 14 for j in range(14)]] for h, r in ((.12, .97), (.10, 1.08), (.0, 1.09), (-.02, .98))]; B.kabuk(H, lambda i, j: ton(PIRINC, (1.1, 1.0, .7)[i]), 'metal', uclar=False)
    for q in [2 * math.pi * j / 14 for j in range(14)]: n = (x * math.cos(q) * .86 + y * math.sin(q) * .84); o = C + A * .30 * .80 + n * .955; e = (n + A * .3).normalized(); B.boru([o, o + e * .05], [.05, .035], 6, PIRINC, 'metal', ust=tuple(A))
    o = C + A * .79; B.boru([o - A * .02, o + A * .05, o + A * .10], [.17, .15, .05], 8, PIRINC, 'metal', ust=(0, -1, 0))
def dur_zirh(G, t, k_):
    s1 = dict(renk='#2f5b3c', kal=1.12, manset=(DERI, PIRINC), ic='#cdbb95'); a, b = 2.05, 1.95; S = V(1.60 * k_['omuz'], .10, -2.36)
    if t == 'normal':
        W1, W2 = V(.62, -1.90, -3.36), V(-.62, -2.02, -3.30); E = kol(G, 1, W1, (1, .5, -.65), 1, k_, s1, a, b); kol(G, -1, W2, (-1, .5, -.65), 2, k_, s1, a, b)
        el(G, W1, (-1, -.10, -.16), (0, 1, -.35), (0, 0, 1), kivrim=(30, 40, 25), acil=2, bas=(25, 10, 10), olcu=1.12); el(G, W2 + V(0, -.12, 0), (1, -.10, -.18), (0, 1, -.25), (0, 0, 1), kivrim=(26, 34, 26), acil=3, bas=(22, 6, 6), olcu=1.12)
    elif t == 'hosnut':
        W1, W2 = V(1.50, -1.30, -3.62), V(-1.92, -1.95, -3.02); E = kol(G, 1, W1, (.55, 1, -.1), 1, k_, s1, a, b); kol(G, -1, W2, (-.35, .5, -1), 2, k_, s1, a, b); davet(G, W2, 1.14)
        el(G, W1, (-.80, -.55, -.10), (-.45, .85, 0), (0, 0, 1), kivrim=(45, 55, 35), acil=2, bas=(30, 20, 15), olcu=1.12)
    else: E = kavus(G, k_, s1, s1, 1.12, .20)
    omuzluk(G, S, E)

# ───────── İksirci ─────────
OKRA, ZEYTIN = '#bd8a3c', '#5d6b35'
def sus_iksir(B, Y, K, z, k_, tavir):
    sac_kabuk(B, K, lambda i, j: (5 <= i <= 7 and j >= 7) or (7 < i <= 11 and j >= 8) or (11 < i < 18 and j >= 9), lambda i, j: .07, lambda i, j: karis(k_['sac'], k_['ak'], z.uniform(0, .8)), uc=.012)
    for s in (1, -1):                                                            # kulağın üstünden taşan ak tutamlar
        for i, j, a, b in ((5.6, 7.0, .10, -.30), (6.0, 7.6, .16, -.26), (6.4, 8.3, .22, -.24), (5.8, 8.8, .26, -.30), (7.2, 9.2, .24, -.34), (8.4, 9.6, .20, -.36), (9.6, 9.6, .16, -.34), (6.8, 7.2, .06, -.30)):
            o = kn(K, i, s * j, .05); m = kn(K, i + .6, s * (j + .15), .10); m.x += s * a * .4; tutam(B, o, m, V(m.x + s * a * .6, m.y - .02, m.z + b * .75), dis_k(m), .085, .05, karis(k_['sac'], k_['ak'], z.uniform(0, .9)))
    bant(B, K, 3.9, 5.55, .085, lambda i, j: ton(ZEYTIN, (.80, .92, .86, .6)[j % 4] * (1 - .05 * (i % 2))))
    H = []
    for h, r, dx, dy in ((.80, .74, 0, .14), (.90, .90, .02, .14), (1.06, 1.00, .06, .16), (1.22, .96, .12, .20), (1.36, .78, .18, .24), (1.45, .48, .24, .28), (1.47, .10, .28, .30)):
        H.append([V(dx + r * math.sin(q) * (1 + .05 * math.sin(5 * q + h * 6)), dy - r * 1.03 * math.cos(q) * (1 + .04 * math.sin(4 * q + 1)), h - .10 * dx * 4 * math.sin(q) + .02 * math.sin(6 * q + h * 9)) for q in [2 * math.pi * j / 16 for j in range(16)]])
    B.kabuk(H, lambda i, j: ton(ZEYTIN, 1.06 + .07 * ((i + j) % 2) - .02 * i)); B.boru([V(.28, .30, 1.44), V(.30, .30, 1.54), V(.36, .30, 1.60)], [.05, .04, .02], 6, ton(ZEYTIN, .8))
def ek_iksir(B, f, Y, K, z, k_, tavir):
    rk = lambda t: karis('#cfc8ba', k_['ak'], sik(t + .15))
    kutle(B, [(-2.12, .02, -1.02, .01), (-1.90, .11, -1.02, .06), (-1.60, .24, -1.04, .16), (-1.32, .36, -1.06, .28), (-1.06, .44, -1.07, .42), (-.90, .46, -1.02, .5)], z, rk, (-.92, -1.06, -1.22, -1.38, -1.55, -1.70), .075, 8, .46, .045)
    c = V(P.GM.x - .012, -1.035, -.02); T = '#b98d3e'                             # gözlük
    for s in (1, -1):
        o = V(c.x * s, c.y, c.z); cember(B, o, .235, V(1, .14 * s, 0).normalized(), V(0, -.10, 1).normalized(), .017, T, 'metal'); B.boru([o + V(s * .235, .035, .03), V(s * .66, -.80, .05), V(s * .78, -.10, .06), V(s * .80, .06, .03)], [.016] * 4, 5, T, 'metal')
    B.boru([V(-.125, -1.055, .03), V(-.05, -1.09, .075), V(.05, -1.09, .075), V(.125, -1.055, .03)], [.017] * 4, 5, T, 'metal')
def giy_iksir(B, k_, tavir):
    elbise(B, OKRA, .05, dal=.045); K2 = '#e3d3ac'; yaka(B, ((.84, -1.70), (.76, -1.48), (.72, -1.34), (.66, -1.35)), lambda i, j: ton(K2, (1, 1.04, .7)[i]), bos=9)
    for s, d in ((1, .055), (-1, .085)):                                         # üst üste kapanan önler
        serit(B, ince([(-1.60, s * 50), (-1.95, s * 32), (-2.5, s * 18), (-3.2, s * 3), (-4.1, -s * 14)], 3), .13, d, ton(ZEYTIN, .85), .035); serit(B, ince([(-1.62, s * 40), (-1.95, s * 26), (-2.5, s * 12.5), (-3.2, -s * 2), (-4.1, -s * 19)], 3), .035, d + .01, K2, .035)
    kusak(B, '#6b4a2a', orta='#8a6238'); H = []                                 # omuz pelerini
    for a, w, o in ((-1.52, .80, .68), (-1.62, 1.12, .80), (-1.76, 1.52, .92), (-2.00, 1.84, 1.00), (-2.34, 2.02, 1.06), (-2.66, 2.12, 1.12)):
        t0 = ara([(-2.66, 38), (-2.1, 32), (-1.55, 36)], a)[0]; H.append([V(w * math.copysign(abs(math.sin(t * D)) ** .86, math.sin(t * D)), .1 - o * math.copysign(abs(math.cos(t * D)) ** .86, math.cos(t * D)), a + (.05 * (-1) ** j if a < -2.6 else 0)) for j, t in enumerate([kar(t0, 360 - t0, i / 24) for i in range(25)])])
    B.kabuk(H, lambda i, j: ton(ZEYTIN, 1 + .06 * ((i + j) % 2) - (0 if i < 4 else .06)), kapali=False); ic = [[p + (V(0, .1, p.z) - p) * .045 for p in h] for h in H]; B.kabuk([ic[-1], ic[-2], ic[-3]], ton(ZEYTIN, .5), kapali=False, dis=V(0, 0, -1))
    for h, g in ((H[-1], ic[-1]),): B.kabuk([[p + V(0, 0, .16) + (p - V(0, .1, p.z)) * .012 for p in h], [p + (p - V(0, .1, p.z)) * .022 for p in h], [p + V(0, 0, -.03) for p in h], g], lambda i, j: (OKRA, ton(OKRA, .7), ton(OKRA, .5))[i], kapali=False)
    for k in (0, -1): B.kabuk([[h[k] + V(0, -.03, 0), h[k] + V((.12 if k == 0 else -.12), .05, 0) * 1.0 + V(0, -.05, 0)] for h in H], OKRA, kapali=False, dis=V(0, -1, .1))
    for x in (-1, 1): o = H[1][0 if x > 0 else -1] + V(0, -.05, -.02); B.boru([o, o + V(0, -.06, 0)], [.085, .06], 8, PIRINC, 'metal', ust=(0, 0, 1))
    a = H[1][-1] + V(0, -.09, -.02); b = H[1][0] + V(0, -.09, -.02); B.boru([a, a.lerp(b, .5) + V(0, -.03, -.10), b], [.025] * 3, 5, PIRINC, 'metal')
    yol = ince([(-2.15, 44), (-2.45, 36), (-2.75, 25), (-3.15, 7), (-3.55, -14), (-3.92, -38)], 3); serit(B, yol, .115, .145, DERI2, .04)
    for (a, t), c in zip([(-2.50, 34), (-2.71, 26), (-2.92, 17), (-3.13, 7.5), (-3.35, -3), (-3.56, -15), (-3.76, -28)], ('#4f9a3c', '#b3262a', '#d8962a', '#2f6fb0', '#4f9a3c', '#8a4ab0', '#d8962a')): sise(B, gvd(a, t) + yz(a, t) * .26, (.22, -.10, 1), c, .088, .46)
    for i in range(0 if tavir == 'kirgin' else 9):                               # kuşağa sokulu ot demeti
        o = gvd(-4.12, 34) + V(.02 * (i - 4), -.24, 0); q = V((i - 4) * .055, -.10 - .02 * (i % 3), .42 + .10 * (i % 2)); tutam(B, o, o + q * .6, o + q, V(0, -1, .1), .05, .03, karis('#4f7a35', '#8aa84a', (i * 37 % 10) / 10))
def sise(B, o, e, renk, r, u):
    """Mantarlı küçük cam şişe; o orta, e yukarı yönü"""
    e = Vector(e).normalized(); a = o - e * u * .5; kes = lambda ts: [a + e * u * t for t in ts]; ust = (0, -1, .1)
    B.boru(kes((0, .05, .60)), [r * .7, r, r], 8, lambda i, j: ton(renk, 1.15 if j in (1, 2) else 1 - .10 * (j % 2)), 'goz', ust=ust); B.boru(kes((.60, .72, .80, .90)), [r, r * .95, r * .55, r * .55], 8, lambda i, j: ton('#c9dcd6', 1.0 if j in (1, 2) else .86), 'goz', ust=ust); B.boru(kes((.89, 1.04)), [r * .62, r * .66], 7, '#a87c4a', ust=ust); B.boru(kes((.84, .885)), [r * .68, r * .68], 8, '#b98d3e', 'metal', ust=ust)
def tut_sise(B, W, d, avuc, renk, o=1.0):
    """Avuçta yuvarlak iksir şişesi"""
    d, a = Vector(d).normalized(), Vector(avuc).normalized(); m = W + d * .78 * o + a * .20 * o; e = V(.06, -.04, 1).normalized(); m = m + e * .10; kes = lambda ts: [m + e * t for t in ts]; ust = (0, -1, .1)
    B.boru(kes((-.10, .22, .30, .44, .62, .74)), [.085, .085, .17, .30, .33, .27], 10, lambda i, j: ton(renk, 1.25 if j in (2, 3) and i > 1 else 1 - .08 * (j % 2)), 'goz', ust=ust); B.boru(kes((.74, .86, .94, 1.12, 1.16)), [.27, .18, .10, .095, .13], 10, lambda i, j: ton('#c9dcd6', 1 - .10 * (j % 2)), 'goz', ust=ust); B.boru(kes((1.14, 1.32)), [.085, .10], 7, '#a87c4a', ust=ust)
def dur_iksir(G, t, k_):
    s1 = dict(renk=OKRA, kal=.86, genis=.12, manset=(ZEYTIN, '#e3d3ac'), ic='#e3d3ac'); o = .95
    if t == 'normal':
        W1, W2 = V(.66, -1.62, -4.00), V(-1.18, -1.98, -3.62); kol(G, 1, W1, (1, .5, -.55), 1, k_, s1); kol(G, -1, W2, (-1, .4, -.6), 2, k_, s1); d, a = (1, -.10, .02), (0, 1, -.10)
        el(G, W1, (-1, -.16, -.05), (0, 1, -.35), (0, 0, 1), kivrim=(22, 30, 20), acil=3, bas=(25, 10, 10), olcu=o); el(G, W2, d, a, (0, 0, 1), kivrim=(60, 74, 40), acil=2, bas=(30, 32, 24), olcu=o); tut_sise(G, W2, d, a, '#2c9c86', o)
    elif t == 'hosnut':
        W1, W2 = V(.70, -1.62, -3.12), V(-1.86, -2.05, -3.36); kol(G, 1, W1, (1, .2, -.8), 1, k_, s1); kol(G, -1, W2, (-.35, .5, -1), 2, k_, s1); davet(G, W2, o)
        el(G, W1, (-1, .12, .26), (0, 1, 0), (0, 0, 1), kivrim=(8, 12, 10), acil=5, bas=(26, 0, 0), olcu=o)
    else: kavus(G, k_, s1, s1, o)

# ───────── Kitapçı ─────────
MUREKKEP, KREM2, MURDUM = '#2b4380', '#ece0c2', '#6d2f42'
def sus_kitap(B, Y, K, z, k_, tavir):
    rk = lambda i, j: karis(k_['sac'], k_['ak'], z.uniform(0, .45))
    sac_kabuk(B, K, lambda i, j: i < 5 or (i == 5 and j >= 5) or (i == 6 and j >= 7) or (7 <= i <= 9 and j >= 8) or (9 < i < 17 and j >= 9), lambda i, j: .09, rk, uc=.015)
    for s in (1, -1):
        for i, j, a, b in ((5.3, 6.2, .06, -.34), (5.4, 7.0, .10, -.42), (5.6, 7.8, .14, -.44), (5.9, 8.6, .16, -.44), (7.0, 8.9, .15, -.42), (8.4, 9.3, .13, -.42), (9.8, 9.5, .10, -.40), (11.2, 9.6, .10, -.36)):
            o = kn(K, i, s * j, .06); m = kn(K, i + .8, s * (j + .1), .11); m.x += s * a * .1; tutam(B, o, m, V(m.x - s * a * .1, m.y - .05, m.z + b * .6), dis_k(m), .10, .06, karis(k_['sac'], k_['ak'], z.uniform(0, .6)))
    for i in range(-2, 9):                                                       # alna düşen perçem
        j = -3.6 + i * .95; o = kn(K, 4.7, j or .01, .07); m = kn(K, 5.45, j + .55, .10); b = kn(K, 6.02 + .22 * (i % 3) - .35 * (i > 5), j + 1.25, .05); tutam(B, o, m, b, dis_k(m), .115, .05, karis(k_['sac'], k_['ak'], .15 + .5 * (i * 7 % 5) / 5))
    R = Matrix.Rotation(-7 * D, 3, 'Y') @ Matrix.Rotation(-4 * D, 3, 'X'); H = [[V(0, .12, .82) + R @ V(r * math.sin(q), -r * 1.06 * math.cos(q), h) for q in [2 * math.pi * j / 16 for j in range(16)]] for h, r in ((-.04, .74), (-.03, .87), (.13, .88), (.15, .92), (.25, 1.05), (.36, 1.06), (.44, .98), (.52, .5), (.54, .02))]
    B.kabuk(H, lambda i, j: ton(MURDUM, (.7, .80, 1.0, .85, 1.0, 1.12, 1.08, 1.12)[i] * (1 - .05 * (j % 2)))); o = V(0, .12, .82) + R @ V(.42, -.84, .03); B.boru([o, o + V(.03, -.08, 0)], [.085, .055], 8, PIRINC, 'metal', ust=(0, 0, 1))
def ek_kitap(B, f, Y, K, z, k_, tavir):
    o = f(V(.86, -.30, .04)) + V(.02, 0, 0); u = f(V(.90, .16, .16)) + V(.05, 0, .02); e = V(1.30, .62, .98); q = [o, u, u.lerp(e, .5) + V(.03, 0, -.02), e]; B.boru(q, [.012, .020, .016, .006], 5, '#d9cba8')      # kulağın arkasında tüy kalem
    d = (e - u).normalized(); y = d.cross(V(0, -1, 0)).normalized()
    for s in (1, -1):
        for i in range(8): t = .10 + .105 * i; a = u.lerp(e, t) + V(.03 * math.sin(math.pi * t), 0, -.02 * math.sin(math.pi * t)); w = .19 * math.sin(math.pi * (.22 + .70 * i / 7)); b = u.lerp(e, t + .17); B.yuz([a, a + y * s * w * .8 + d * .10, a + y * s * w * .92 + d * .20, b], ton('#f1ead9' if i % 3 else '#c9d2dc', 1 if s > 0 else .9), 'mat', V(0, -1, .1))
def giy_kitap(B, k_, t):
    elbise(B, MUREKKEP, .05)
    yaka(B, ((.70, -1.52), (.74, -1.36), (.78, -1.33), (.86, -1.44), (1.04, -1.65), (1.17, -1.76), (1.13, -1.80)), lambda i, j: ton(KREM2, (.7, .85, 1.0, 1.0, .97, .7)[i]), bos=11, on=.24)
    for s in (1, -1): serit(B, [(a, s * 5.2) for a in (-5.9, -5.0, -4.4, -3.8, -3.2, -2.6, -2.1, -1.8)], .028, .06, ton(MUREKKEP, 1.5), .025)
    for a in (-2.12, -2.46, -2.80, -3.14, -3.48, -3.82): o = gvd(a, 0, .05); B.boru([o, o + V(0, -.05, 0)], [.055, .038], 7, PIRINC, 'metal', ust=(0, 0, 1))
    kemer(B, -4.16, .10, .12, DERI2, PIRINC, .16)
def kitap(B, o, x, y, w, h, k, renk='#7b3a24'):
    """Kapalı kitap; o orta, x en yönü (sırt eksi x'te), y boy yönü"""
    x, y = Vector(x).normalized(), Vector(y); y = (y - x * y.dot(x)).normalized(); n = x.cross(y); n = n if n.y < 0 else -n
    def kutu(a, b, c, d, e, g, rk, m='mat'):
        q = [[o + x * u + y * v + n * t for u, v in ((a, c), (b, c), (b, d), (a, d))] for t in (e, g)]; B.kabuk(q, rk, m)
    kutu(-w, w, -h, h, -k, -k * .72, renk); kutu(-w, w, -h, h, k * .72, k, renk); kutu(-w - .04, -w + .03, -h, h, -k, k, ton(renk, .85)); kutu(-w + .02, w - .05, -h + .05, h - .05, -k * .72, k * .72, '#e6d8b2')
    for u, v in ((w - .16, h - .16), (w - .16, -h), (-w, h - .16), (-w, -h)): kutu(u, u + .16, v, v + .16, k * .9, k + .02, PIRINC, 'metal')
    r = [[o + n * (k + e) + x * (math.cos(q) * g) + y * (math.sin(q) * g * 1.25) for q in [2 * math.pi * i / 8 for i in range(8)]] for e, g in ((-.01, .20), (.025, .17), (.025, .09), (.0, .08))]; B.kabuk(r, lambda i, j: ton(PIRINC, 1 - .06 * (j % 2)), 'metal', uclar=False)
def dur_kitap(G, t, k_):
    s1 = dict(renk=MUREKKEP, kal=.86, genis=.05, manset=(KREM2, KREM2), ic=KREM2); o = .94
    if t == 'kirgin':
        kitap(G, V(.04, -1.32, -3.05), (1, 0, -.10), (.10, .06, 1), .50, .68, .13); W1, W2 = V(-.40, -1.62, -3.46), V(.34, -1.92, -3.24); kol(G, 1, W1, (1, .1, -.6), 1, k_, s1, 2.0, 1.9); kol(G, -1, W2, (-1, .1, -.6), 2, k_, s1, 2.0, 1.9)
        el(G, W1, (-1, .55, -.15), (0, 1, 0), (0, 0, 1), bas=(5, 0, 0), olcu=o); el(G, W2, (1, .22, .16), (-.3, 1, -.1), (0, 0, 1), kivrim=(16, 22, 18), acil=3, bas=(16, 4, 4), olcu=o)
    else:
        kitap(G, V(.60, -1.38, -3.02), (1, .12, -.16), (.16, .08, 1), .48, .66, .13); W1 = V(1.18, -1.72, -3.62); kol(G, 1, W1, (1, .5, -.75), 1, k_, s1); el(G, W1, (-1, -.06, .24), (0, 1, .05), (0, 0, 1), kivrim=(16, 22, 16), acil=5, bas=(36, 8, 8), olcu=o)
        if t == 'normal': W2 = V(-.70, -1.86, -3.72); kol(G, -1, W2, (-1, .5, -.55), 2, k_, s1); el(G, W2, (1, .02, .20), (0, 1, -.15), (0, 0, 1), kivrim=(16, 24, 18), acil=4, bas=(28, 6, 6), olcu=o)
        else: W2 = V(-1.88, -2.05, -3.36); kol(G, -1, W2, (-.35, .5, -1), 2, k_, s1); davet(G, W2, o)

# ───────── Büyülü eşyacı: elf ─────────
GECE, GUMUS, TAS = '#38275f', '#c6cbd8', '#7fe6ff'
def sus_buyu(B, Y, K, z, k_, tavir):
    rk = lambda i, j: karis(k_['sac'], k_['ak'], z.uniform(0, .8))
    sac_kabuk(B, K, lambda i, j: i < 5 or (i == 5 and j >= 6) or (i == 6 and j >= 7) or (7 <= i <= 9 and j >= 8) or (9 < i < 18 and j >= 9), lambda i, j: .075, rk, uc=.002); taranmis(B, K, z, k_, .075, 0, 0, .030, (0, .95), .11, (4.7, 5.25, 5.8, 6.35, 6.9), 6.3, True)
    bant(B, K, 5.52, 5.68, .035, GUMUS, 'metal'); o = kn(K, 5.62, .001, .05); B.kabuk([[o + V(x * r, -y, h * r) for x, h in ((0, 1.25), (.8, 0), (0, -1.6), (-.8, 0))] for r, y in ((.075, -.02), (.075, .02), (.03, .045))], lambda i, j: ton(TAS, 1 - .10 * j), 'goz')
def ek_buyu(B, f, Y, K, z, k_, tavir):
    yol = [V(.45, .85, -.45), V(.72, .55, -1.02), V(.92, .02, -1.42), V(.90, -.55, -1.72), V(.80, -.98, -2.15), V(.74, -1.12, -2.62), V(.74, -1.06, -3.02)]; r = [(.26, .22), (.27, .22), (.25, .20), (.24, .17), (.19, .14), (.20, .13), (.03, .03)]
    H = B.boru(yol, r, 10, lambda i, j: karis(k_['sac'], k_['ak'], (.1, .5, .25, .6, .2, .7, .15, .5, .3, .4)[j]), ust=(0, -1, .4)); bilezik(B, yol[4], yol[5] - yol[3], .185, GUMUS, .10, 10)
    for i in range(2, 6):
        for k in range(5): t = (-60 + 30 * k) * D; e = yol[i] + V(math.sin(t) * r[i][0], -math.cos(t) * r[i][1] * 1.02, 0); g = yol[min(6, i + 1)] + V(math.sin(t) * r[min(6, i + 1)][0] * .9, -math.cos(t) * r[min(6, i + 1)][1] * 1.02, 0); i != 4 and tutam(B, e, e.lerp(g, .5) + V(0, -.02, .02), g, V(math.sin(t) * .5, -1, .3), .055, .03, karis(k_['sac'], k_['ak'], z.uniform(.1, .95)))
def giy_buyu(B, k_, t):
    elbise(B, GECE, .05)
    for s in (1, -1):                                                            # dik, açılan yaka: önde alçak, arkada yüksek
        ha = [s * kar(13, 180, i / 9) for i in range(10)]; yk = lambda t: kar(-1.34, -.62, yum((1 - math.cos(t * D)) / 2 * 1.25)); f = lambda t, r, h: V(r * math.sin(t * D), .13 - r * .96 * math.cos(t * D), h)
        dis = [[f(t, r, kar(-1.74, yk(t), k)) for t in ha] for k, r in ((0, .84), (.45, .80), (.88, .93), (1, 1.0))]; ic = [[f(t, r, kar(-1.74, yk(t), k)) for t in ha] for k, r in ((1, .97), (.88, .89), (.45, .75), (0, .75))]
        B.kabuk(dis, lambda i, j: (ton(GECE, 1.05 - .06 * (j % 2)), ton(GECE, 1.15 - .06 * (j % 2)), GUMUS)[i], kapali=False); B.kabuk([dis[-1]] + ic, lambda i, j: (GUMUS, ton(GUMUS, .9), ton('#6d57a8', 1), ton('#6d57a8', .9))[i], kapali=False, dis=V(0, -1, .4)); B.kabuk([[a, b] for a, b in ((dis[0][0], ic[3][0]), (dis[1][0], ic[2][0]), (dis[2][0], ic[1][0]), (dis[3][0], ic[0][0]))], GUMUS, kapali=False, dis=V(-s, -.4, 0))
        serit(B, [(a, s * ara([(-5.9, 9), (-4.2, 5), (-1.75, 6)], a)[0]) for a in (-5.9, -5.0, -4.3, -3.8, -3.2, -2.6, -2.1, -1.8)], .040, .06, GUMUS, .03)
        for y, e in (([(-3.95, 11), (-3.55, 17), (-3.15, 15), (-2.92, 20), (-3.0, 26), (-3.2, 25), (-3.17, 21)], .024), ([(-3.15, 15), (-2.75, 12), (-2.42, 16), (-2.30, 24), (-2.46, 30), (-2.63, 26), (-2.54, 22)], .024), ([(-2.42, 15), (-2.12, 14), (-1.95, 21), (-2.02, 29), (-2.13, 26)], .020), ([(-3.55, 17), (-3.62, 25), (-3.50, 31), (-3.38, 28)], .020)): serit(B, ince([(a, s * t) for a, t in y], 3), e, .055, GUMUS, .022)
        for a, t in ((-3.36, 20.5), (-2.72, 20), (-2.22, 20)): o = gvd(a, s * t) + yz(a, s * t) * .07; B.boru([o, o + yz(a, s * t) * .04], [.045, .02], 6, GUMUS, 'metal', ust=(0, 0, 1))
    kusak(B, '#57407f', (-4.16, -4.34), .11, GUMUS); o = gvd(-1.86, 0, .06); dl = lambda r, y, n=8: [o + V(r * math.sin(2 * math.pi * i / n), -y, r * 1.2 * math.cos(2 * math.pi * i / n)) for i in range(n)]     # ışıyan taşlı broş
    B.kabuk([dl(.20, -.04), dl(.235, .02), dl(.20, .07), dl(.15, .06)], lambda i, j: ton(GUMUS, (.8, 1.05, .8)[i] * (1 - .08 * (j % 2))), 'metal', uclar=False); B.kabuk([dl(.155, .05), dl(.13, .11), dl(.06, .14)], lambda i, j: karis(TAS, '#ffffff', (.0, .25, .55)[min(i, 2)] * (1 if j in (0, 6, 7) else .4)) if j % 2 else ton(TAS, .82), 'isik')
def dur_buyu(G, t, k_):
    s1 = dict(renk=GECE, kal=.86, genis=.16, manset=(ton(GECE, 1.2), GUMUS), ic='#a99ad0'); o = .96
    if t == 'normal':
        W1, W2 = V(.62, -1.70, -3.72), V(-.58, -1.90, -3.58); kol(G, 1, W1, (1, .5, -.55), 1, k_, s1); kol(G, -1, W2, (-1, .5, -.55), 2, k_, s1)
        el(G, W1, (-1, -.10, .02), (0, 1, -.3), (0, 0, 1), kivrim=(16, 22, 16), acil=2, bas=(20, 8, 8), olcu=o); el(G, W2 + V(0, -.10, 0), (1, -.04, -.20), (0, 1, -.2), (0, 0, 1), kivrim=(14, 20, 16), acil=3, bas=(18, 6, 6), olcu=o)
    elif t == 'hosnut':
        W1, W2 = V(2.0, -.45, -6.45), V(-1.80, -2.05, -3.36); kol(G, 1, W1, (1, .8, 0), 1, k_, s1); kol(G, -1, W2, (-.35, .5, -1), 2, k_, s1); davet(G, W2, o, True)
        m = W2 + V(-.30, -.95, 1.18); G.kabuk([[m + V(math.sin(q) * r, -math.cos(q) * r, h) for q in [2 * math.pi * i / 6 + .3 for i in range(6)]] for h, r in ((-.27, .01), (-.02, .15), (.08, .15), (.27, .01))], lambda i, j: karis(TAS, '#ffffff', (.0, .3, .5)[i] * (1 if j % 2 else .3)), 'isik')
    else: kavus(G, k_, s1, s1, o)

# ───────── Ortak ─────────
SUS = {'silah-e': sus_silah, 'zirh-e': sus_zirh, 'iksir-e': sus_iksir, 'kitap-e': sus_kitap, 'buyu-e': sus_buyu}; EK = {'zirh-e': ek_zirh, 'iksir-e': ek_iksir, 'kitap-e': ek_kitap, 'buyu-e': ek_buyu}
GIY = {'silah-e': giy_silah, 'zirh-e': giy_zirh, 'iksir-e': giy_iksir, 'kitap-e': giy_kitap, 'buyu-e': giy_buyu}; DUR = {'silah-e': dur_silah, 'zirh-e': dur_zirh, 'iksir-e': dur_iksir, 'kitap-e': dur_kitap, 'buyu-e': dur_buyu}
# gövde: yana, öne çarpan; aşağı kayma; bütün gövdenin ölçeği
GOV = {'silah-e': (1.08, 1.04, 0, (1, 1, 1)), 'zirh-e': (1.12, 1.10, -.80, (1.08, 1.04, .92)), 'iksir-e': (.86, .90, -.10, (1, 1, 1)), 'kitap-e': (.88, .90, 0, (1, 1, 1)), 'buyu-e': (.90, .92, .04, (1, 1, 1))}
def kur_yap(kim):
    def kur(tavir):
        k_ = KISI[kim]; P.TEN = k_['ten']; P.HAL = k_['hal']; gx, gy, ka, ol = GOV[kim]; P.GOVDE = [(a, w * (gx if a < -1.7 else kar(gx, 1, .6)), o * gy, r * gy, y) for a, w, o, r, y in GOVDE0]
        B, G = Ag(), Ag(); GIY[kim](G, k_, tavir); DUR[kim](G, tavir, k_); yon = P.HAL[tavir]['bas']; p = V(0, .10, -1.25); O = k_['bas_o']; T = Matrix.Translation(V(0, 0, ka)); Q = T @ Matrix.Diagonal((*ol, 1))
        M = Matrix.Translation(Q @ p) @ Matrix.Rotation(yon[0] * D, 4, 'Z') @ Matrix.Rotation(yon[1] * D, 4, 'X') @ Matrix.Rotation(yon[2] * D, 4, 'Y') @ Matrix.Scale(O, 4) @ Matrix.Translation(V(0, -.10, 1.16)); B.kat(G, Q); B.kat(bas_yap(kim, tavir), M); return B, Matrix.Rotation(12 * D, 4, 'Z') @ M
    return kur

if __name__ == '__main__':
    for kim in [k for k in KISI if k in P.SEC] or list(KISI):
        for t in P.TAVIR: P.ciz(kim, t, kur_yap(kim))
