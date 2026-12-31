# -*- coding: utf-8 -*-
"""Pazarın satıcısı: "Tüccar Mirza, doğudan yeni geldi". Belden yukarısı, üç tavır. Hazır model yok; her nokta buradaki ölçülerden.
  python araclar/agir.py blender araclar/pazar_mirza_blender.py -- CIKTI_KLASORU [normal|hosnut|kirgin …] [hizli] [yuz]
hizli: az örnek, küçük resim · yuz: yalnızca yüzün yakın çekimi. Çıkan PNG'ler Pillow ile 900x1000 webp'ye çevrilir (mirza-<tavır>).
Eksen: X karakterin SOLU (resimde sağ), -Y önü, Z yukarı; göz hizası z = 0. Yüz: YUZ tablosu (sıra × sütun, sol yarı; sağ yarı ayna)."""
import bpy, math, os, random, sys
from mathutils import Matrix, Vector
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['.']; CIKTI = ARG[0]; SEC = set(ARG[1:]); TAVIR = [t for t in ('normal', 'hosnut', 'kirgin') if t in SEC] or ['normal', 'hosnut', 'kirgin']
D = math.pi / 180; V = lambda *a: Vector(a)
def sik(x, a=0.0, b=1.0): return min(b, max(a, x))
def yum(x): x = sik(x); return x * x * (3 - 2 * x)
def kar(a, b, k): return a + (b - a) * k
def rgb(h): return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
def hexe(c): return '#' + ''.join('%02x' % round(sik(x) * 255) for x in c)
def ton(h, k): return hexe([x * k for x in rgb(h)])
def karis(a, b, k): return hexe([kar(x, y, k) for x, y in zip(rgb(a), rgb(b))])
def ara(tab, x):
    """Tablodan (x, a, b, …) düz ara değer"""
    if x <= tab[0][0]: return tab[0][1:]
    for A, B in zip(tab, tab[1:]):
        if x <= B[0]: k = (x - A[0]) / (B[0] - A[0]); return tuple(kar(a, b, k) for a, b in zip(A[1:], B[1:]))
    return tab[-1][1:]

TEN, DUDAK = '#c58c63', '#a86a54'
KAFTAN, ASTAR, SIRMA = '#1b4a60', '#6a2226', '#c0933f'
KREM, SARIK, KULAH, KUSAK = '#e4d5b4', '#e9dcc0', '#7a1f25', '#8a2f2b'
KIR_K, KIR_A, KAS = '#463e39', '#cfc8bd', '#2f2825'

# ───────── Ağ ─────────
class Ag:
    def __init__(s): s.v, s.f = [], []
    def yuz(s, p, renk, m='mat', dis=None):
        """dis: yüzün bakması gereken yön; verilirse sırası ona göre düzelir"""
        q = []
        for a in p:
            if not q or (a - q[-1]).length > 1e-6: q.append(Vector(a))
        if len(q) > 1 and (q[0] - q[-1]).length < 1e-6: q.pop()
        if len(q) < 3: return
        if dis is not None:
            o = sum(q, Vector()) / len(q); n = Vector()
            for i in range(len(q)): n += (q[i] - o).cross(q[(i + 1) % len(q)] - o)
            if n.dot(dis) < 0: q.reverse()
        k = len(s.v); s.v += q; s.f.append((tuple(range(k, k + len(q))), renk, m))
    def kat(s, o, M=None):
        k = len(s.v); s.v += [M @ p if M else p.copy() for p in o.v]; ters = M is not None and M.to_3x3().determinant() < 0
        s.f += [(tuple(i + k for i in (n[::-1] if ters else n)), r, m) for n, r, m in o.f]; return s
    def kabuk(s, H, renk, m='mat', kapali=True, uclar=True, dis=None):
        """Halka dizisi → yüzler. renk: hex ya da (i, j) → hex / None"""
        R = renk if callable(renk) else (lambda i, j: renk); n = len(H[0])
        for i in range(len(H) - 1):
            o = (sum(H[i], Vector()) + sum(H[i + 1], Vector())) / (2 * n)
            for j in range(n if kapali else n - 1):
                r = R(i, j); p = [H[i][j], H[i][(j + 1) % n], H[i + 1][(j + 1) % n], H[i + 1][j]]
                if r: s.yuz(p, r, m, dis if dis is not None else sum(p, Vector()) / 4 - o)
        if uclar and kapali:
            for a, b, i in ((0, 1, 0), (-1, -2, len(H) - 2)):
                r = R(i, 0)
                if r: s.yuz(H[a], r, m, sum(H[a], Vector()) - sum(H[b], Vector()))
    def boru(s, yol, cap, n, renk, m='mat', ust=(0, 0, 1), don=0, uclar=True, dalga=None):
        """Yol boyunca kapalı kesit; cap: (yan, üst) yarıçapları"""
        H = []; u = Vector(ust)
        for i, p in enumerate(yol):
            t = (yol[min(i + 1, len(yol) - 1)] - yol[max(i - 1, 0)]).normalized(); u = (u - t * u.dot(t)).normalized(); y = t.cross(u); a, b = cap[i] if isinstance(cap[i], tuple) else (cap[i], cap[i])
            H.append([p + (y * a * math.cos(q) + u * b * math.sin(q)) * (dalga(i, j) if dalga else 1) for j in range(n) for q in [2 * math.pi * j / n + don]])
        s.kabuk(H, renk, m, uclar=uclar); return H

# ───────── Yüz: sıra sıra (x, öne çıkıklık, z); sütunlar ortadan kulağın arkasına ─────────
#        c0 orta          c1 burun sırtı     c2 burun dibi/pınar  c3 göz içi        c4 göz dışı       c5 göz kuyruğu     c6 şakak/elmacık   c7 kulak önü      c8 kulak arkası
YUZ = [
 [(0, .78, .85),    (.10, .78, .85),   (.20, .77, .85),   (.32, .74, .85),   (.45, .68, .85),   (.57, .63, .85),   (.68, .45, .85),   (.77, .15, .85),  (.80, -.25, .85)],
 [(0, .92, .56),    (.10, .92, .56),   (.21, .91, .56),   (.34, .87, .56),   (.48, .82, .56),   (.60, .69, .55),   (.71, .48, .54),   (.79, .15, .54),  (.82, -.25, .54)],
 [(0, .99, .36),    (.10, 1.01, .36),  (.21, 1.02, .37),  (.34, 1.00, .39),  (.49, .93, .39),   (.62, .79, .35),   (.72, .52, .30),   (.79, .15, .30),  (.82, -.25, .3)],
 [(0, .95, .23),    (.09, .97, .23),   (.19, .97, .235),  (.33, .96, .26),   (.48, .90, .265),  (.61, .78, .225),  (.71, .51, .17),   (.78, .15, .15),  (.81, -.25, .15)],
 [(0, .93, .12),    (.072, .90, .13),  (.16, .78, .14),   (.29, .83, .185),  (.45, .80, .19),   (.575, .72, .13),  (.70, .50, .07),   (.78, .15, .05),  (.81, -.25, .05)],
 [(0, .98, .05),    (.07, .93, .05),   (.172, .76, .038), (.28, .85, .118),  (.44, .83, .120),  (.550, .74, .048), (.70, .50, .0),    (.785, .15, -.05), (.81, -.25, -.05)],
 [(0, 1.04, -.03),  (.075, .98, -.03), (.172, .76, .028), (.28, .83, -.028), (.44, .82, -.030), (.550, .74, .036), (.71, .52, -.07),  (.79, .15, -.12), (.81, -.25, -.12)],
 [(0, 1.15, -.10),  (.078, 1.09, -.10), (.19, .82, -.08), (.30, .83, -.115), (.44, .81, -.12),  (.58, .74, -.07),  (.72, .55, -.13),  (.79, .15, -.18), (.81, -.25, -.18)],
 [(0, 1.21, -.19),  (.080, 1.16, -.19), (.20, .87, -.19), (.33, .90, -.235), (.48, .89, -.225), (.62, .79, -.18),  (.735, .55, -.21), (.79, .14, -.25), (.81, -.25, -.25)],
 [(0, 1.35, -.30),  (.088, 1.28, -.30), (.215, .99, -.32), (.345, .89, -.36), (.49, .83, -.37), (.62, .71, -.34),  (.72, .48, -.35),  (.78, .12, -.37), (.80, -.25, -.37)],
 [(0, 1.16, -.41),  (.10, 1.14, -.40), (.215, .99, -.40), (.335, .90, -.47), (.48, .81, -.49),  (.60, .67, -.48),  (.69, .44, -.47),  (.76, .10, -.47), (.79, -.25, -.47)],
 [(0, 1.12, -.53),  (.09, 1.12, -.525), (.19, 1.05, -.54), (.31, .94, -.58), (.46, .80, -.60),  (.585, .65, -.59), (.675, .42, -.57), (.745, .08, -.56), (.78, -.25, -.55)],
 [(0, 1.09, -.60),  (.09, 1.08, -.595), (.19, 1.02, -.605), (.30, .92, -.62), (.45, .79, -.69), (.57, .63, -.68),  (.66, .40, -.66),  (.73, .06, -.64), (.77, -.25, -.62)],
 [(0, 1.13, -.655), (.09, 1.12, -.65), (.18, 1.05, -.645), (.295, .93, -.65), (.445, .79, -.74), (.565, .62, -.73), (.655, .39, -.70), (.725, .05, -.67), (.77, -.25, -.65)],
 [(0, 1.08, -.72),  (.09, 1.07, -.72), (.18, 1.02, -.715), (.29, .93, -.72), (.44, .79, -.80),  (.56, .62, -.79),  (.65, .38, -.76),  (.72, .04, -.71), (.77, -.25, -.68)],
 [(0, 1.05, -.80),  (.09, 1.04, -.80), (.18, 1.00, -.80), (.29, .92, -.81),  (.42, .78, -.88),  (.53, .60, -.87),  (.62, .36, -.84),  (.70, .02, -.78), (.76, -.25, -.73)],
 [(0, 1.07, -.95),  (.10, 1.06, -.95), (.20, 1.01, -.95), (.30, .90, -.95),  (.41, .74, -.98),  (.51, .56, -.97),  (.60, .32, -.93),  (.68, .0, -.86),  (.75, -.27, -.8)],
 [(0, .93, -1.08),  (.09, .92, -1.08), (.18, .88, -1.07), (.27, .78, -1.06), (.37, .63, -1.05), (.46, .46, -1.03), (.55, .24, -.99),  (.64, -.04, -.92), (.72, -.3, -.85)],
 [(0, .55, -1.12),  (.08, .54, -1.12), (.16, .51, -1.12), (.24, .45, -1.12), (.32, .35, -1.11), (.40, .22, -1.09), (.47, .06, -1.05), (.54, -.1, -1.0), (.60, -.3, -.9)]]
GM, GR = V(.36, -.60, .045), .238                                              # göz yuvarlağı
# sakalın başladığı sıra (sütun aralığı 0–8, göz ortasındaki ek sütunla)
SAKAL = (14, 14, 14, 12.4, 12, 11.4, 10.4, 6, 9)

# tavır: gülüş, kaş içi, kaş ortası, göz açıklığı, ağız açıklığı, baş (yana, öne, eğik)
HAL = {'normal': dict(g=.80, ki=.040, ko=.012, goz=.97, agiz=0, bas=(-3, 1, 1.5)),
       'hosnut': dict(g=1.30, ki=.066, ko=.030, goz=.94, agiz=0, bas=(-2, 6, 3)),
       'kirgin': dict(g=-.10, ki=-.045, ko=.004, goz=.86, agiz=0, bas=(-16, 1, -3.5))}

def yuz_noktalari(h):
    g, P = h['g'], []
    for r, sat in enumerate(YUZ):
        S = []
        for c, (x, f, z) in enumerate(sat):
            if g and r in (10, 11, 12, 13, 14, 15):                             # ağız köşesi ve yanak kıvrımı
                e = {10: .45, 11: .9, 12: 1, 13: .9, 14: .55, 15: .25}[r] * {2: .42, 3: 1, 4: .75, 5: .35}.get(c, 0)
                z += .125 * g * e; x += .045 * g * e; f -= .012 * max(g, 0) * e
            if g > 0 and r in (7, 8, 9): e = {7: .5, 8: 1, 9: .8}[r] * {3: .8, 4: 1, 5: .8, 6: .35}.get(c, 0); z += .040 * g * e; f += .045 * g * e
            if g > 0 and r in (12, 13) and c <= 1: z -= .012 * g
            if g > 0 and r in (9, 10) and c == 2: x += .014 * g
            if r in (2, 3): k = {0: .5, 1: .9, 2: 1, 3: .7, 4: .3}.get(c, 0); z += h['ki'] * k + h['ko'] * (1 - k) * (c < 7); f += .35 * max(0, -h['ki']) * k
            if r == 4 and c in (3, 4): z += min(0, h['ki']) * (.5 if c == 3 else .1)
            if r in (5, 6) and c in (3, 4): z = .045 + (z - .045) * (h['goz'] if r == 5 else h['goz'] - .42 * max(0, g - .3))
            if r >= 13 and c <= 3: z -= h['agiz'] * (1 if c < 2 else .7 if c == 2 else .15)
            S.append(V(x, -f, z))
        a, b = S[3], S[4]; o = (a + b) / 2                                       # göz bebeğinin üstüne ek sütun
        if r == 5: o.z += .022 * h['goz']; o.y -= .012
        elif r == 6: o.z -= .012; o.y -= .012
        elif r == 4: o.z += .012; o.y -= .012
        elif r in (2, 3): o.z += .006
        S.insert(4, o)
        if r in (5, 6):                                                          # kapaklar göz yuvarlağının üstünde dursun
            for c in range(2, 7):
                p = S[c]; q = GR ** 2 - (p.x - GM.x) ** 2 - (p.z - GM.z) ** 2; p.y = min(p.y, GM.y - math.sqrt(max(q, 0)) - .022)
        P.append(S)
    return P

def yuzey(P, r, c, kalk=0.0):
    """Yüzün üstünde nokta: r sıra, c sütun (ondalıklı, eksi c sağ yarı); kalk: dışa"""
    s = -1 if c < 0 else 1; c = min(abs(c), 8.999); r = sik(r, 0, len(P) - 1.001); i, j = int(r), int(c); a, b = r - i, c - j
    A, B, C, E = P[i][j], P[i][j + 1], P[i + 1][j], P[i + 1][j + 1]; p = A.lerp(B, b).lerp(C.lerp(E, b), a); n = (B - A + E - C).cross(C - A + E - B); n = n.normalized() if n.length else V(0, -1, 0)
    if n.dot(p - V(0, .1, p.z * .7)) < 0: n = -n
    p = p + n * kalk; return V(0 if i + a > 0 and j + b < .01 else p.x * s, p.y, p.z)        # orta çizgi hep ortada: iki yarı arasında yarık kalmasın

def bas_yap(tavir):
    h, B, z = HAL[tavir], Ag(), random.Random(11); P = yuz_noktalari(h); L = Ag(); g = h['g']; nC = len(P[0]) - 1
    dis = lambda p: p - V(0, .15, p.z * .55)
    # ── ten ──
    for r in range(len(P) - 1):
        for c in range(nC):
            if r == 5 and 2 <= c <= 5: continue                                  # göz deliği
            p = [P[r][c], P[r][c + 1], P[r + 1][c + 1], P[r + 1][c]]; o = sum(p, Vector()) / 4; k = 0
            if r in (7, 8, 9) and 3 <= c <= 6: k = .13
            if r in (8, 9) and c <= 1: k = .20
            renk = karis(TEN, '#b8583f', k); renk = ton(renk, 1 + z.uniform(-.018, .018))
            if r == 4 and 2 <= c <= 5: renk = karis(TEN, '#8d5238', .28)          # kapak
            if r == 6 and 2 <= c <= 5: renk = karis(TEN, '#8a4f3b', .20)
            if r in (0, 1): renk = karis(renk, '#d9a273', .3)
            if r in (11, 12) and c <= 2: renk = DUDAK if r > 11 else ton(DUDAK, .92)
            if r == 13 and c <= 3: renk = karis(TEN, KIR_K, .45)
            if r == 12 and h['agiz'] and c <= 2: continue
            if (r, c) in ((3, 0), (4, 0)): renk = ton(renk, .95)
            d = dis(o)
            if r == 9 and c <= 1: d = V(0, -.3, -1)
            L.yuz(p, renk, 'ten', d)
    ust, alt = [P[5][c] for c in range(2, 7)], [P[6][c] for c in range(2, 7)]; ice = V(0, .05, 0)
    for K, r in ((ust, .72), (alt, .86)):
        for a, b in zip(K, K[1:]): L.yuz([a, b, b + ice, a + ice], ton(TEN, r), 'ten')
    for a, b, k0, k1 in zip(ust, ust[1:], (.004, .014, .019, .017), (.014, .019, .017, .010)):      # kirpik çizgisi
        o = V(0, -.010, 0); L.yuz([a + o + V(0, 0, .003), b + o + V(0, 0, .003), b + o - V(0, 0, k1), a + o - V(0, 0, k0)], '#2a1a14', 'mat', V(0, -1, 0))
    p = P[5][6]; L.yuz([p + V(-.02, -.012, .006), p + V(.030, .012, -.012), p + V(-.012, -.012, -.010)], '#2a1a14', 'mat', V(0, -1, 0))
    # göz kenarı çizgileri, göz altı
    kr = ton(TEN, .66)
    def cizgi(yol, en, renk=kr, A=L, kalk=.004):
        q = [yuzey(P, a, b, kalk) for a, b in yol]
        for i in range(len(q) - 1):
            e0, e1 = [en * math.sin(math.pi * sik((i + k) / (len(q) - 1), .06, .94)) for k in (0, 1)]; A.yuz([q[i] + V(0, 0, e0), q[i + 1] + V(0, 0, e1), q[i + 1] - V(0, 0, e1), q[i] - V(0, 0, e0)], renk, 'ten', V(q[i].x * .6, -1, 0))
    for a, b in (((5.2, 6.25), (4.75, 6.75)), ((5.5, 6.3), (5.6, 6.9)), ((5.9, 6.25), (6.5, 6.75))): cizgi([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], .005 + .003 * max(0, g), ton(TEN, .76))
    cizgi([(9.1, 2.35), (9.8, 2.95), (10.6, 3.55)], .013, ton(TEN, .68), kalk=.007)
    # ── kulak ──
    k = V(.80, .02, -.08); K = [(0, -.05, .20), (.055, .0, .25), (.10, .09, .21), (.115, .13, .08), (.085, .11, -.06), (.05, .05, -.17), (.0, -.03, -.21), (-.01, -.06, -.08), (-.01, -.07, .08)]
    dk = [k + V(*q) for q in K]; ic = [k + V(q[0] * .55 + .012, q[1] * .62 - .01, q[2] * .62 + .01) for q in K]; o = k + V(.0, .02, .0)
    for i in range(9): j = (i + 1) % 9; L.yuz([dk[i], dk[j], ic[j], ic[i]], ton(TEN, 1.0), 'ten', V(1, -1, 0)); L.yuz([ic[i], ic[j], o], ton(TEN, .74), 'ten', V(1, -1, 0)); L.yuz([dk[i], dk[j], V(.70, .16, dk[j].z), V(.70, .16, dk[i].z)], ton(TEN, .9), 'ten', dk[i] - k)
    B.kat(L); B.kat(L, Matrix.Scale(-1, 4, (1, 0, 0)))
    # burun delikleri
    for s in (1, -1):
        q = [yuzey(P, a, s * b, .003) for a, b in ((9.50, .40), (9.45, .92), (9.78, .92), (9.80, .55))]; B.yuz(q, '#5b3022', 'ten', V(0, -.4, -1))
    # ── gözler: ak, iris, bebek, ışık; bakış müşteriye ──
    for s in (1, -1):
        m = V(GM.x * s, GM.y, GM.z); E = Ag()
        H = [[m + V(math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)) * GR for b in [2 * math.pi * j / 14 for j in range(14)]] for a in [x * D for x in (.5, 20, 40, 60, 85)]]; E.kabuk(H, '#e6ddd0', 'goz', dis=V(0, -1, 0))
        b = h['bas']; bak = (Matrix.Rotation(-(12 + b[0]) * D, 3, 'Z') @ Matrix.Rotation(-(7 + (4 if tavir == 'hosnut' else 0)) * D, 3, 'X') @ V(0, -1, 0)).normalized(); sag = bak.cross(V(0, 0, 1)).normalized() * -1; yuk = sag.cross(bak) * -1
        if yuk.z < 0: yuk = -yuk
        if sag.x < 0: sag = -sag
        def kapak(r, d, renk, n=12, dx=0, dz=0, mm='goz'):
            q = [m + (bak + sag * (dx + r * math.cos(t)) + yuk * (dz + r * math.sin(t))).normalized() * (GR + d) for t in [2 * math.pi * i / n + .2 for i in range(n)]]; o = m + (bak + sag * dx + yuk * dz).normalized() * (GR + d)
            for i in range(n): E.yuz([q[i], q[(i + 1) % n], o], renk, mm, V(0, -1, 0))
        kapak(.385, .003, '#2c1a10'); kapak(.325, .005, '#6b4022'); kapak(.24, .0065, '#845229', 10); kapak(.165, .008, '#120b08', 10); kapak(.075, .011, '#fff2da', 6, -.14, .15, 'isik'); kapak(.030, .011, '#ffe6c0', 5, .13, -.12, 'isik'); B.kat(E)
    # ── ağız ──
    a = h['agiz']; agz = [yuzey(P, 12, c, .006) for c in (-3.05, -2, -1, 0, 1, 2, 3.05)]; en = [.004, .010, .010, .009, .010, .010, .004]
    if a:                                                                        # aralık: koyu iç, üst dişler
        ust_ = [yuzey(P, 12, c, 0) for c in (-3, -2, -1, 0, 1, 2, 3)]; alt_ = [yuzey(P, 13, c, 0) for c in (-3, -2, -1, 0, 1, 2, 3)]
        for i in range(6): B.yuz([ust_[i] + V(0, .05, .02), ust_[i + 1] + V(0, .05, .02), alt_[i + 1] + V(0, .05, 0), alt_[i] + V(0, .05, 0)], '#3a1613', 'mat', V(0, -1, 0)); B.yuz([ust_[i] + V(0, .03, .015), ust_[i + 1] + V(0, .03, .015), ust_[i + 1].lerp(alt_[i + 1], .62) + V(0, .032, 0), ust_[i].lerp(alt_[i], .62) + V(0, .032, 0)], '#e9dfcb', 'goz', V(0, -1, 0))
    else:
        for i in range(6): B.yuz([agz[i] + V(0, 0, en[i]), agz[i + 1] + V(0, 0, en[i + 1]), agz[i + 1] - V(0, 0, en[i + 1]), agz[i] - V(0, 0, en[i])], '#4a211b', 'mat', V(0, -1, 0))
    # ── sakal: önce alttaki dolgu, üstünde tutamlar ──
    bs = lambda c: kar(SAKAL[min(8, int(abs(c)))], SAKAL[min(8, int(abs(c)) + 1)], abs(c) % 1)
    DG = [max(SAKAL[max(0, i - 1)], SAKAL[min(8, i)]) for i in range(10)]; dg = lambda c: kar(DG[min(8, int(abs(c)))], DG[min(9, int(abs(c)) + 1)], abs(c) % 1)      # komşusu çıplak olan kenarda kalınlık sıfırlanır
    T = lambda r, c: sik((r - dg(c) + .1) / 2.4) * (.070 + .050 * yum((r - 13) / 4) * (1 - abs(c) / 9)) * (.5 if abs(c) > 6.5 else .8 if abs(c) > 5.5 else 1) + .004
    ak = lambda r, c: sik(.24 + .50 * yum((r - 12.5) / 3.5) * yum(1 - abs(c) / 4.2) + .20 * yum((abs(c) - 5.5) / 2) + z.uniform(-.16, .16))
    for s in (1, -1):
        for r in range(5, 17):
            for c in range(9):
                if r < SAKAL[c] - .5: continue
                p = [yuzey(P, a, s * (b + 1e-4), T(a, b)) for a, b in ((r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c))]; o = sum(p, Vector()) / 4; B.yuz(p, ton(karis(KIR_K, KIR_A, ak(r, c) * .8), .86), 'mat', dis(o))
    def tut(r0, c0, r1, c1, en, kal, renk, uz=0.0, t0=None):
        """Bir tutam sakal: kökü yüzeyde, ortası kabarık, ucu sivri"""
        a, b = yuzey(P, r0, c0, (T(r0, abs(c0)) if t0 is None else t0) - .012), yuzey(P, r1, c1, (T(r1, abs(c1)) if t0 is None else t0) + .005); b.z -= uz; d = (b - a).normalized(); n = dis((a + b) / 2).normalized(); y = d.cross(n).normalized(); rm, cm = kar(r0, r1, .42), kar(c0, c1, .42); o = yuzey(P, rm, cm, (T(rm, abs(cm)) if t0 is None else t0) + .004); o.z -= uz * .3
        l, r, u = o + y * en, o - y * en, o + n * kal; k1, k2 = a + y * en * .55, a - y * en * .55; ku = a + n * kal * .7
        for q, t in (((k1, l, u, ku), 1.0), ((k2, r, u, ku), .93), ((l, b, u), 1.05), ((r, b, u), .95)): B.yuz(list(q), ton(renk, t), 'mat', n)
    for s in (1, -1):                                                            # taranmış sıralar: aşağı ve çeneye doğru
        for i, r in enumerate((5.9, 7.4, 8.9, 10.2, 11.2, 12.2, 13.2, 14.1, 15.0, 15.8)):
            for j in range(12):
                c = (j + (.5 if i % 2 else .02)) * .72 + z.uniform(-.05, .05)
                if j == 0 and i % 2 == 0: c = .001
                if c < 0 or c > 7.9 or (c < .2 and s < 0): continue
                if c > 7.05 and r < 9.6: tut(r, s * c, r + 2.0, s * c, .050, .016, karis(KIR_K, KIR_A, ak(r, c)), t0=.018); continue
                if r + .4 < max(bs(c), dg(c) - .8): continue
                k = 1 - c / 9; r += z.uniform(-.28, .28); tut(r, s * c, min(17, r + 2.1), s * c * (.95 if r > 12 else .985), .046 + .010 * k, .020, karis(KIR_K, KIR_A, ak(r, c)), .05 * yum((r - 13.5) / 2.5) * (.4 + k))
    # ── bıyık: ortadan iki yana tek parça, uçlar gülüşle kalkar ──
    for s in (1, -1):
        yol = [yuzey(P, a, s * b, d) for a, b, d in ((10.30, 0, .050), (10.38, 1.0, .060), (10.55, 2.0, .066), (10.90, 2.9, .062), (11.30, 3.6, .062), (11.55, 4.25, .058))]
        for i, q in enumerate(yol): q.z += .030 * max(0, g) * (i / 5) ** 2 + 0
        kes = [(.034, .044), (.048, .066), (.050, .070), (.044, .056), (.032, .036), (.006, .008)]
        B.boru(yol, kes, 7, lambda i, j: karis(KIR_K, KIR_A, sik((.42, .28, .22, .26, .40)[i] + (.0, .16, .05, .20, .02, .12, .0)[j])), ust=(0, 0, 1), don=.2)
    # ── kaş: kalın, kırık çizgi; üstünde birkaç tutam ──
    for s in (1, -1):
        cs = (1.45, 2.3, 3.3, 4.6, 5.7, 6.55); yol = [yuzey(P, a, s * b, .020) for a, b in zip((2.66, 2.52, 2.38, 2.32, 2.55, 3.15), cs)]
        B.boru(yol, [(.020, .034), (.030, .050), (.032, .052), (.030, .046), (.024, .034), (.006, .008)], 6, lambda i, j: karis(KAS, KIR_A, (.10, .06, .12, .10, .22)[i] + .05 * (j % 2)), ust=(0, 0, 1))
        for b, u in ((1.7, .55), (2.6, .65), (3.6, .8), (4.9, .75)): tut(2.95 - .1 * (b > 2), s * b, 2.05, s * (b + u), .026, .022, karis(KAS, KIR_A, z.uniform(.05, .3)), t0=.034)
    # ── baş arkası, şakak saçı, boyun ──
    H = [[V(.80 * math.sin(a) * math.cos(b), .20 + .92 * math.sin(a) * math.sin(b), .10 + 1.0 * math.cos(a)) for b in [math.pi * (-.05 + 1.1 * j / 9) for j in range(10)]] for a in [x * D for x in (20, 50, 80, 105, 130, 150)]]; B.kabuk(H, karis(KIR_K, KIR_A, .25), kapali=False)
    B.boru([V(0, .12, -.75), V(0, .10, -1.25), V(0, .16, -1.75)], [(.56, .60), (.55, .58), (.66, .66)], 12, ton(TEN, .93), 'ten', ust=(0, -1, 0))
    sarik(B); return B

def sarik(B):
    z = random.Random(5); n = 26
    H = [[V(r * math.sin(2 * math.pi * j / 12), .10 - r * 1.06 * math.cos(2 * math.pi * j / 12), h) for j in range(12)] for r, h in ((.80, .75), (.76, 1.08), (.66, 1.30), (.46, 1.47), (.20, 1.55), (.02, 1.56))]; B.kabuk(H, lambda i, j: ton(KULAH, 1.0 if j % 2 else .88))
    # her dolam: yarıçap, yükseklik, yana ve öne eğim, kalınlık (dışa, yukarı), dönme payı
    for k, (ra, h, yan, on, ka, kb) in enumerate(((.835, .66, 9, 5, .135, .155), (.850, .70, -10, 7, .135, .150), (.850, .86, 11, 3, .150, .150), (.835, .94, -9, 6, .145, .145), (.775, 1.08, 6, 3, .135, .125), (.70, 1.17, -7, 5, .115, .105))):
        R = Matrix.Rotation(yan * D, 3, 'Y') @ Matrix.Rotation(on * D, 3, 'X'); H = []
        for j in range(n):
            t = 2 * math.pi * j / n; d = V(math.sin(t), -math.cos(t), 0); o = V(d.x * ra, d.y * ra * 1.10, 0); s = 1 + .07 * math.sin(3 * t + k * 1.7) + z.uniform(-.02, .02)
            H.append([V(0, .08, h) + R @ (o + d * ka * s * math.cos(a) + V(0, 0, kb * s * math.sin(a))) for a in [x * D for x in (-90, -48, -12, 22, 58, 95, 180)]])
        H.append(H[0]); B.kabuk(H, lambda i, j: ton(SARIK, (.90, .97, 1.0, .985, .93, .9, .8)[j] * (1 - .02 * (i % 2)) * (1, .95, .985, .94, .98, .95)[k]), uclar=False)

# ───────── Gövde ─────────
#        z     yarı en  ön   arka   merkez y
GOVDE = [(-5.9, 1.62, 1.22, .95, .1), (-5.0, 1.55, 1.20, .92, .1), (-4.5, 1.50, 1.17, .90, .1), (-4.0, 1.53, 1.17, .90, .1), (-3.4, 1.62, 1.13, .92, .1), (-2.9, 1.74, 1.06, .94, .1), (-2.5, 1.82, .96, .94, .1), (-2.2, 1.78, .84, .90, .1), (-1.98, 1.50, .70, .80, .12), (-1.80, 1.16, .60, .70, .14), (-1.62, .78, .58, .62, .15), (-1.45, .66, .58, .58, .14)]
def gvd(z, te, d=0.0):
    w, o, a, y = ara(GOVDE, z); s, c = math.sin(te * D), math.cos(te * D); e = .86; f = lambda q: math.copysign(abs(q) ** e, q)
    return V((w + d) * f(s), y - ((o if c > 0 else a) + d) * f(c), z)
def acik(z): return ara([(-5.9, 14), (-4.5, 9), (-3.7, 17), (-3.0, 23), (-2.4, 30), (-1.98, 40), (-1.62, 62), (-1.40, 78)], z)[0]     # kaftanın önü: yarı açı

def govde_yap():
    B, z = Ag(), random.Random(3)
    # gömlek ve dik yaka
    zs = (-5.9, -4.6, -4.1, -3.6, -3.1, -2.65, -2.25, -1.95, -1.72, -1.58); te = [-84 + 14 * i for i in range(13)]
    B.kabuk([[gvd(a, t, .02 + (.022 if (j + i) % 3 == 0 else 0)) for j, t in enumerate(te)] for i, a in enumerate(zs)], lambda i, j: ton(KREM, .97 + .03 * ((i + j) % 2)), kapali=False, dis=V(0, -1, .2))
    for s in (1, -1):                                                            # yaka: önde küçük yırtmaç
        ha = [s * (7 + 17 * i) for i in range(9)]; f = lambda t, r, h: V(r * math.sin(t * D), .13 - r * .96 * math.cos(t * D), h - .05 * math.cos(t * D) + (.0))
        H = [[f(t, r, h) for t in ha] for r, h in ((.80, -1.66), (.735, -1.44), (.715, -1.26), (.665, -1.25), (.655, -1.45))]; B.kabuk(H, lambda i, j: ton(KREM, (.93, 1.0, 1.04, .7)[i]), kapali=False)
    yk = [gvd(a, 0, .045) for a in (-1.78, -2.0, -2.3, -2.62, -2.70)]; B.kabuk([[p + V(-x, .03, 0), p + V(-x, -.022, 0), p + V(x, -.022, 0), p + V(x, .03, 0)] for p, x in zip(yk, (.085, .085, .085, .085, .01))], lambda i, j: ton(KREM, .90 if j == 1 else .74))
    for a in (-1.82, -2.12, -2.42): B.boru([gvd(a, 0, .05), gvd(a, 0, .10)], [.036, .026], 6, '#6b4527')
    # kaftan: sırtı ve iki önü
    zk = [-5.9, -5.2, -4.7, -4.25, -3.8, -3.4, -3.0, -2.65, -2.35, -2.1, -1.92, -1.76, -1.60, -1.42]; N = 24; dal = [z.uniform(-1, 1) for _ in range(N + 1)]
    for i in range(3): dal[i] = dal[N - i] = 0
    def kf(a, j, d): t = kar(acik(a), 360 - acik(a), j / N); return gvd(a, t if t < 180 else t - 360, d + .035 * dal[j] * yum((-a - 1.9) / 1.2))
    H = [[kf(a, j, .085 + (.03 if a > -1.7 else 0)) for j in range(N + 1)] for a in zk]; B.kabuk(H, lambda i, j: ton(KAFTAN, 1 + .05 * ((i + j) % 2) - .03 * (j % 3 == 0)), kapali=False)
    for s in (1, -1):                                                            # kenar: içi kızıl astar, dışı sırma şerit
        ke = [(gvd(a, s * acik(a), .02), gvd(a, s * acik(a), .115), gvd(a, s * (acik(a) + .085 / (ara(GOVDE, a)[0]) / D), .130), gvd(a, s * (acik(a) + .20 / (ara(GOVDE, a)[0]) / D), .125), gvd(a, s * (acik(a) + .215 / (ara(GOVDE, a)[0]) / D), .06)) for a in zk]
        B.kabuk([list(k) for k in ke], lambda i, j: (ASTAR, ASTAR, SIRMA, ton(SIRMA, .7))[j] if j != 1 else ASTAR, kapali=False, dis=V(0, -1, 0))
    # kuşak: dolanmış kumaş, dört kat
    for i, (a, d, e) in enumerate(((-4.10, .15, 1.6), (-4.28, .19, -1.8), (-4.48, .19, 1.0), (-4.66, .16, -1.0))):
        H = []
        for j in range(29):
            t = -180 + 360 * j / 28; zz = a + .03 * e * math.sin(t * D) + .012 * math.sin(3.2 * t * D + i); H.append([gvd(zz + dz, t, d + dd) for dz, dd in ((.13, -.06), (.09, .03), (0, .055), (-.09, .02), (-.13, -.06))])
        B.kabuk(H, lambda k, j: (ton(KUSAK, (1.08, 1.0, .86, .7)[j]) if i != 1 else (SIRMA if j in (1,) else KUSAK)), kapali=False)
    return B

def atki(B):
    """Sol omuzda çizgili atkı: önden göğse, omuzun üstünden sırta"""
    bant = (0, .13, .25, .42, .58, .75, .87, 1); A, R, S_, L_ = '#e2d2ad', '#96382b', '#bd8833', '#2b3f5c'; rk = (R, A, S_, A, L_, A, R)
    U = [[gvd(a, t0 + (t1 - t0) * b, d + .028 * math.sin(b * 11 + i * .35) - .05 * (2 * b - 1) ** 4) for b in bant] for i, (a, t0, t1, d) in enumerate(((-3.86, 15, 50, .235), (-3.72, 15, 50, .24), (-3.60, 15, 50, .24), (-3.2, 16, 51, .25), (-2.8, 18, 54, .26), (-2.45, 21, 58, .27), (-2.15, 25, 65, .27)))]
    for y, a, b, h in ((-.44, (.70, -1.60), (1.50, -1.86), .0), (-.12, (.74, -1.40), (1.50, -1.72), .03), (.25, (.76, -1.38), (1.50, -1.70), .03), (.70, (.72, -1.62), (1.50, -1.90), 0)): U.append([V(kar(a[0], b[0], k), y - .03 * math.sin(k * 3), kar(a[1], b[1], k) + .02 * math.sin(k * 11) + h * math.sin(k * 3.1)) for k in bant])
    U += [[gvd(a, 162 - 40 * b, .22) for b in bant] for a in (-2.4, -3.0)]
    d = V(.3, -.75, .6); ic = [[V(q.x - .03, q.y + (.05 if q.y < .3 else -.05), q.z - .04) for q in u] for u in U]
    B.kabuk(U, lambda i, j: (S_ if i == 1 else ton(rk[j], 1.0 - .05 * (i % 2))), kapali=False, dis=d); B.kabuk(ic, '#a8946c', kapali=False, dis=-d)
    for k, x in ((0, -1), (-1, 1)):
        for i in range(len(U) - 1): B.yuz([U[i][k], U[i + 1][k], ic[i + 1][k], ic[i][k]], ton(rk[k], .85), 'mat', V(x, -.3, 0))
    for j in range(14): q = U[0][j // 2].lerp(U[0][j // 2 + 1], .25 + .5 * (j % 2)); B.boru([q, q + V(0, -.01, -.10), q + V(.01, -.01, -.21)], [.020, .030, .010], 5, A if j % 2 else '#c9b184')

# ───────── Kol ve el ─────────
def dirsek(S, W, a, b, kutup):
    d = W - S; L = min(d.length, (a + b) * .999); e = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); y = math.sqrt(max(a * a - x * x, 0)); k = Vector(kutup); k = (k - e * k.dot(e)).normalized(); return S + e * x + k * y
def el(B, W, d, avuc, bas_yon, kivrim=(18, 28, 20), acil=5, bas=(38, 18, 14), olcu=1.0, yuzuk=None, kiv=(0, 0, 0, 0)):
    """W bilek; d parmak yönü; avuc: avucun baktığı yön; bas_yon: başparmağın yanı"""
    d = Vector(d).normalized(); a = Vector(avuc); a = (a - d * a.dot(d)).normalized(); y = d.cross(a); y = -y if y.dot(Vector(bas_yon)) < 0 else y; o = olcu; r = lambda t, f=1.0: ton(karis(TEN, '#b8583f', t), f)
    def don(v, aci, e): return Matrix.Rotation(aci * D, 3, e) @ v
    eks = d.cross(a); eks = eks if don(d, 10, eks).dot(a) > 0 else -eks
    H = []
    for t, en, ka, kay in ((-.12, .200, .165, 0), (.05, .205, .150, .0), (.28, .300, .165, .02), (.52, .335, .150, .015), (.68, .320, .120, 0)):
        m = W + d * t * o + y * kay * o; H.append([m + (y * en * u - a * ka * v) * o for u, v in ((1, .15), (.72, .85), (.25, 1), (-.25, 1), (-.72, .80), (-1, .1), (-.75, -.75), (0, -.8), (.75, -.8))])
    B.kabuk(H, lambda i, j: r(.05 * (i > 2) + .02 * (j % 2)), 'ten')
    for i, (yer, uz, ka) in enumerate(((.245, .60, .083), (.085, .67, .086), (-.078, .62, .083), (-.232, .49, .074))):
        q = W + (d * (.64 - .025 * (i == 3) - .01 * (i == 0)) + y * yer - a * -.0) * o; v = don(d, (1.5 - i) * acil * (1 if y.dot(d.cross(eks)) else 1), a if d.cross(y).dot(a) < 0 else -a); yol = [q - a * .035 * o]; c = [(ka * 1.10 * o, ka * 1.12 * o)]
        for k, (p, kk) in enumerate(((.44, 1.0), (.31, .93), (.25, .80))):
            v = don(v, kivrim[k] + kiv[i], eks); q = q + v * uz * p * o; yol += [q]; c.append((ka * kk * o, ka * kk * o))
        yol.append(q + v * .035 * o); c.append((ka * .42 * o, ka * .42 * o)); B.boru(yol, c, 6, lambda k, j: r((.10, .0, .06, .16)[min(k, 3)], 1 - .03 * (j % 2)), 'ten', ust=-a)
        if yuzuk == i: e = yol[0].lerp(yol[1], .62); f = (yol[1] - yol[0]).normalized(); B.boru([e - f * .03, e + f * .03], [ka * 1.22 * o] * 2, 8, '#c9ccd0', 'metal', ust=-a); B.boru([e - a * ka * 1.1 * o, e - a * ka * 1.65 * o], [.050, .034], 6, '#8e2420', 'goz', ust=f)
    q = W + (d * .10 + y * .17 + a * .03) * o; v = (d * math.cos(bas[0] * D) + y * math.sin(bas[0] * D)).normalized(); yol = [q]; c = [(.10 * o, .12 * o)]
    for k, (p, kk) in enumerate(((.30, .108), (.25, .090), (.19, .076))): v = (don(v, bas[1 + (k > 1)] * (k > 0), a if y.cross(d).dot(a) > 0 else -a) + a * .10).normalized(); q = q + v * p * o; yol.append(q); c.append((kk * o, kk * o))
    yol.append(q + v * .035 * o); c.append((.035 * o, .035 * o)); B.boru(yol, c, 6, lambda k, j: r((.04, .02, .08, .16)[min(k, 3)], 1 - .03 * (j % 2)), 'ten', ust=-a)

def kol(B, s, W, kutup, tohum, a=2.28, b=2.10):
    """Kaftan kolu: omuz → dirsek → bilek; ucu dönük kızıl astar, içinden krem gömlek"""
    z = random.Random(tohum); S = V(s * 1.60, .10, -2.36); E = dirsek(S, W, a, b, kutup); u = (E - S).normalized(); f = (W - E).normalized(); k = [V(s * 1.02, .12, -2.22), V(s * 1.40, .10, -2.24)]
    yol = k + [S + u * t * a / 2.28 for t in (.12, .55, 1.0, 1.45, 1.80)] + [E - u * .22 , E + (f - u) * .10, E + f * .25] + [E + f * t * (b - .36) / 1.74 for t in (.60, 1.0, 1.40, 1.74)]; c = [.40, .47, .53, .53, .50, .48, .46, .45, .45, .45, .44, .42, .41, .42]
    n = 10; g = [[1 + z.uniform(-.045, .045) + (.05 if i in (5, 7, 9, 11) else -.03 if i in (6, 8, 10) else 0) for j in range(n)] for i in range(len(yol))]
    B.boru(yol, c, n, lambda i, j: ton(KAFTAN, 1 + .05 * ((i + j) % 2)), ust=(0, -1, .3), dalga=lambda i, j: g[i][j], uclar=False)
    b = E + f * (b - .40); B.boru([b, b + f * .02, b + f * .06, b + f * .20, b + f * .25], [.42, .475, .485, .475, .43], n, lambda i, j: SIRMA if i in (1, 3) else ASTAR, ust=(0, -1, .3), uclar=False)
    B.boru([b + f * .235, b + f * .24], [.44, .24], n, ton(ASTAR, .6), ust=(0, -1, .3), uclar=False); B.boru([b + f * .1, b + f * .33, b + f * .37], [.27, .285, .235], 9, lambda i, j: ton(KREM, 1 if i else .95), ust=(0, -1, .3)); return E

def kur(tavir):
    B, G = Ag(), govde_yap(); atki(G); yon = HAL[tavir]['bas']
    if tavir == 'normal':
        W1, W2 = V(.66, -1.80, -3.50), V(-.60, -1.94, -3.46)
        kol(G, 1, W1, (1, .5, -.55), 1); kol(G, -1, W2, (-1, .5, -.55), 2)
        el(G, W1, (-1, -.10, -.16), (.0, 1, -.35), (0, 0, 1), kivrim=(30, 40, 25), acil=2, bas=(25, 10, 10)); el(G, W2 + V(0, -.10, 0), (1, -.10, -.18), (0, 1, -.25), (0, 0, 1), kivrim=(26, 34, 26), acil=3, bas=(22, 6, 6), yuzuk=2)
    elif tavir == 'hosnut':
        W1, W2 = V(2.05, -.45, -6.45), V(-.66, -1.60, -3.06)
        kol(G, 1, W1, (1, .8, 0), 1); el(G, W1, (0, -.3, -1), (-1, 0, 0), (0, -1, 0))
        kol(G, -1, W2, (-1, .1, -.8), 2); el(G, W2, (1, .16, .30), (0, 1, 0), (0, 0, 1), kivrim=(6, 9, 8), acil=5, bas=(24, -2, 0), yuzuk=2)
    else:
        W1, W2 = V(-.40, -1.16, -3.66), V(.32, -1.78, -3.34)
        kol(G, 1, W1, (1, .1, -.6), 1, 2.0, 1.9); el(G, W1, (-1, .8, -.25), (0, 1, 0), (0, 0, 1), bas=(5, 0, 0))
        kol(G, -1, W2, (-1, .1, -.6), 2, 2.0, 1.9); el(G, W2, (1, .30, .20), (-.4, 1, -.1), (0, 0, 1), kivrim=(20, 26, 20), acil=2, bas=(14, 4, 4), yuzuk=2)
    p = V(0, .10, -1.25); O = 1.10
    M = Matrix.Translation(p) @ Matrix.Rotation(yon[0] * D, 4, 'Z') @ Matrix.Rotation(yon[1] * D, 4, 'X') @ Matrix.Rotation(yon[2] * D, 4, 'Y') @ Matrix.Scale(O, 4) @ Matrix.Translation(V(0, -.10, 1.16))
    B.kat(G); B.kat(bas_yap(tavir), M); return B, Matrix.Rotation(12 * D, 4, 'Z') @ M

# ───────── Sahne ─────────
def malzeme():
    M = []
    for ad, pur, met in (('mat', .85, 0), ('ten', .58, 0), ('metal', .35, .8), ('goz', .18, 0), ('isik', .5, 0)):
        x = bpy.data.materials.new(ad); x.use_nodes = True; N = x.node_tree; p = next(n for n in N.nodes if n.type == 'BSDF_PRINCIPLED'); c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Renk'; N.links.new(c.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = pur; p.inputs['Metallic'].default_value = met
        if ad == 'isik': N.links.new(c.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .9
        M.append((ad, x))
    return M
def dogrusal(h): return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb(h)]
def ciz(kisi, tavir, kur=kur):
    """Bir satıcının bir tavrını çizer: <kisi>-<tavir>.png. Öbür satıcılar (pazar_erkek / pazar_kadin) kendi kur'unu verir."""
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; B, MB = kur(tavir); MZ = malzeme(); ad = [a for a, _ in MZ]
    me = bpy.data.meshes.new(tavir); me.from_pydata([tuple(p) for p in B.v], [], [f[0] for f in B.f]); ob = bpy.data.objects.new(tavir, me); s.collection.objects.link(ob); ob.rotation_euler.z = 12 * D
    for _, m in MZ: me.materials.append(m)
    rn = me.color_attributes.new('Renk', 'FLOAT_COLOR', 'CORNER')
    for p, f in zip(me.polygons, B.f):
        p.material_index = ad.index(f[2]); p.use_smooth = False
        for li in p.loop_indices: rn.data[li].color = dogrusal(f[1]) + [1]
    # kamera: ortografik, karşıdan, 12 derece yukarıdan
    a = 12 * D; geri = V(0, -math.cos(a), math.sin(a)); yuk = V(0, math.sin(a), math.cos(a)); EN, BOY = 900, 1000
    if 'yuz' in SEC: hedef, olcek, EN, BOY = MB @ V(0, -.6, .15), 3.0, 900, 1000
    else: olcek = 6.85; hedef = V(.05, 0, 0) + yuk * (2.08 - olcek / 2)
    c = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); s.collection.objects.link(c); s.camera = c; c.location = hedef + geri * 20; c.rotation_euler = (-geri).to_track_quat('-Z', 'Y').to_euler(); c.data.type = 'ORTHO'; c.data.ortho_scale = olcek
    # ışık: soldan üstten sıcak ana, sağdan soğuk dolgu, arkadan ince soğuk kenar
    for yon, guc, r, ac in (((-3.4, -5, 4.2), 3.5, (1, .84, .62), .10), ((5, -3, 1.5), 1.0, (.55, .68, 1), .5), ((4, 4, 4), 1.6, (.60, .74, 1), .2), ((-1, -5, -1), .35, (1, .72, .45), .6)):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = guc; l.data.color = r; l.data.angle = ac; l.rotation_euler = (-Vector(yon)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .44, .52, 1); bg.inputs[1].default_value = .40
    hiz = 'hizli' in SEC; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 20 if hiz else 96; s.cycles.use_denoising = True; s.cycles.max_bounces = 4
    s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = EN, BOY; s.render.resolution_percentage = 70 if hiz else 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = os.path.join(CIKTI, f"{kisi}-{tavir}{'-yuz' if 'yuz' in SEC else ''}.png"); bpy.ops.render.render(write_still=True); print('KISI', kisi, tavir, len(me.polygons), 'yuz', flush=True)

if __name__ == '__main__':
    for t in TAVIR: ciz('mirza', t)
