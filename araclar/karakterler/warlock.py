# -*- coding: utf-8 -*-
"""Warlock (insan, erkek). Kâğıt: gorseller/3d karakterler/warlock-human.jpg
Solgun yüz, arkaya taranmış siyah saç, dik ve açık yaka, sivri omuz pelerini, gümüş zincirler, önü açık uzun palto (içi mor), tende parlayan mor işaretler."""
import math, random
from mathutils import Matrix, Vector
from beden import *

SILAH = {'L Tut': 'kure'}
PALTO, PALTO_K, KENAR, ASTAR, YELEK, DERI, PANT, CIZME = '#392f50', '#2b243b', '#8576a8', '#6428a6', '#272130', '#45395a', '#413d40', '#3a323f'
TEN, SAC, SAC_Y, GUMUS, MOR, MOR_A = '#dcc6c0', '#221d29', '#574f68', '#b4b8c4', '#7d12d6', '#8010cc'
ORTA = lambda z: V(0, .004, z)

class Soylu(Beden):
    """Kafası dar ve uzun, çenesi sivri (kâğıttaki yüz)"""
    def kafa(s, u, te, sis=0.0):
        q = super().kafa(u, te, sis) - s.cene; a = abs((te + 180) % 360 - 180)
        o = max(0, 1 - abs(a - 54) / 24) * max(0, 1 - abs(u - .27) / .13); e = max(0, 1 - abs(a - 50) / 22) * max(0, 1 - abs(u - .43) / .08)
        q.x *= (.93 - .20 * (1 - yum(u / .40))) * (1 - .085 * o + .025 * e); q.y *= (1 + .06 * (1 - yum(u / .30)) * max(0, 1 - a / 40)) * (1 - .07 * o + .02 * e); return s.cene + q      # o: çökük yanak, e: elmacık

# ───────── Bu dosyanın yardımcıları (hepsi kumaş / süs; öbür sınıflara da uyar) ─────────
def ortu(g, H, w, renk, m='mat', ic=None, mer=None, ters=False):
    """Açık kumaş: H = satır satır noktalar. renk / ic: (i, j) → hex. mer(i): o satırın iç noktası (yüzler oradan dışa bakar). ters: yalnız içe bakan yüz"""
    W = w if callable(w) else (lambda i, j, p: w); R = renk if callable(renk) else (lambda i, j: renk); I = ic if callable(ic) or not ic else (lambda i, j: ic); mer = mer or (lambda i: ORTA(sum(p.z for p in H[i]) / len(H[i])))
    no = [[g.nokta(p, W(i, j, p)) for j, p in enumerate(h)] for i, h in enumerate(H)]; ni = [[g.nokta(p, W(i, j, p)) for j, p in enumerate(h)] for i, h in enumerate(H)] if ic else None; yn = 0
    for i in range(len(H) - 1):
        for j in range(len(H[0]) - 1): a, b, c, d = H[i][j], H[i][j + 1], H[i + 1][j + 1], H[i + 1][j]; yn += (c - a).cross(d - b).dot((a + b + c + d) / 4 - (mer(i) + mer(i + 1)) / 2)
    don = (yn < 0) != ters
    for i in range(len(H) - 1):
        for j in range(len(H[0]) - 1):
            for n, r, t in ((no, R(i, j), don), (ni, I(i, j) if ic else None, not don)):
                if r and n: q = [n[i][j], n[i][j + 1], n[i + 1][j + 1], n[i + 1][j]]; g.yuz(q[::-1] if t else q, r, m)

def cizgi(g, yol, nor, en, w, renk=MOR, m='isik'):
    """Tene / kumaşa yapışık yassı çizgi (parlayan işaretler): kalınlığı yok"""
    H = []
    for i, p in enumerate(yol): t = (yol[min(i + 1, len(yol) - 1)] - yol[max(i - 1, 0)]).normalized(); y = t.cross(nor[i]).normalized() * (en[i] if isinstance(en, (list, tuple)) else en) / 2; H.append([p - y, p + y])
    for i in range(len(H) - 1):
        a, b, c, d = H[i][0], H[i][1], H[i + 1][1], H[i + 1][0]; q = [g.nokta(p, w) for p in (a, b, c, d)]; g.yuz(q if (c - a).cross(d - b).dot(nor[i]) > 0 else q[::-1], renk, m)

def zincir(g, yol, w, boy=.0105, kal=.0036, renk=GUMUS):
    """Zincir: yol boyunca bir yatık bir dik baklalar (bakla başına 8 üçgen)"""
    uz = [0]; [uz.append(uz[-1] + (b - a).length) for a, b in zip(yol, yol[1:])]; n = max(2, round(uz[-1] / boy)); W = w if callable(w) else (lambda p: w)
    def yer(x): i = next((i for i in range(1, len(uz)) if x <= uz[i] + 1e-9), len(uz) - 1); return yol[i - 1].lerp(yol[i], (x - uz[i - 1]) / max(1e-6, uz[i] - uz[i - 1]))
    for k in range(n):
        a, b = yer(uz[-1] * (k - .12) / n if k else 0), yer(uz[-1] * min(1, (k + 1.12) / n)); d = (b - a).normalized(); y = d.cross(V(.3, -1, .2)).normalized(); f = d.cross(y).normalized(); o = (a + b) / 2; e, h = (kal, kal * .42) if k % 2 else (kal * .42, kal)
        g.kabuk([[o + y * e, o + f * h, o - y * e, o - f * h], [o + y * e, o + f * h, o - y * e, o - f * h]][:1] + [[b] * 4], W(o), ton(renk, 1 if k % 2 else .84), 'metal'); g.kabuk([[a] * 4, [o + y * e, o + f * h, o - y * e, o - f * h]], W(o), ton(renk, 1 if k % 2 else .84), 'metal')

def daire(p, d, r, n, yukari=(0, 0, 1), bas=0.0): u = V(yukari); d = d.normalized(); u = (u - d * u.dot(d)).normalized(); y = u.cross(d).normalized(); return [p + (u * math.cos(a) + y * math.sin(a)) * r for a in [bas * D + 2 * math.pi * j / n for j in range(n)]]
def cember(g, p, d, R, kal, w, renk=GUMUS, n=10, m='metal'):
    """Halka toka: yassı çember"""
    d = d.normalized(); H = [daire(p, d, R, n), daire(p + d * kal * .7, d, R - kal * .3, n), daire(p + d * kal * .7, d, R - kal * .8, n), daire(p, d, R - kal * 1.1, n)]
    N = [[g.nokta(q, w) for q in h] for h in H]
    for i in range(3):
        for j in range(n): k = (j + 1) % n; q = [N[i][j], N[i][k], N[i + 1][k], N[i + 1][j]]; o = sum((g.v[x] for x in q), V(0, 0, 0)) / 4; a = (g.v[q[2]] - g.v[q[0]]).cross(g.v[q[3]] - g.v[q[1]]); g.yuz(q if a.dot(d + (o - p).normalized() * (1 - i)) > 0 else q[::-1], renk, m)
def dugme(g, p, d, r, kal, w, renk=GUMUS, n=4, m='metal', tas=None, bas=0.0, yukari=(0, 0, 1)):
    """Perçin / madalyon / taş: kenarı pahlı, ortası tümsek. tas: ortasına parlayan taş"""
    d = d.normalized(); R = renk if callable(renk) else (lambda i, j: renk); h = [daire(p - d * .002, d, r, n, yukari, bas), daire(p + d * kal * .55, d, r, n, yukari, bas), daire(p + d * kal, d, r * .78, n, yukari, bas)] + ([daire(p + d * kal * .8, d, r * .5, n, yukari, bas)] if tas else [])
    N = [[g.nokta(q, w) for q in s] for s in h]
    for i in range(len(h) - 1):
        for j in range(n): k = (j + 1) % n; q = [N[i][j], N[i][k], N[i + 1][k], N[i + 1][j]]; o = sum((g.v[x] for x in q), V(0, 0, 0)) / 4; a = (g.v[q[2]] - g.v[q[0]]).cross(g.v[q[3]] - g.v[q[1]]); g.yuz(q if a.dot((o - p).normalized() + d * (0, 3, 3)[i]) > 0 else q[::-1], R(i, j), m)
    t = g.nokta(p + d * kal * (1.7 if tas else 1.15), w)
    for j in range(n): q = [N[-1][j], N[-1][(j + 1) % n], t]; a = (g.v[q[1]] - g.v[q[0]]).cross(g.v[q[2]] - g.v[q[0]]); g.yuz(q if a.dot(d) > 0 else q[::-1], tas or R(9, j), 'isik' if tas else m)

def levha(g, B, a0, a1, n, T0, T1, sis, w, renk, kenar, satir=3, ic=None):
    """Kolu dıştan saran sivri uçlu levha. a: kol açısı (0 ön, 180 arka, 270 dış). T0(a), T1(a): başı ve sonu (omuz 0, dirsek 1, bilek 2). sis(s): koldan uzaklık"""
    A = [kar(a0, a1, j / n) for j in range(n + 1)]; S = [i / satir * .86 for i in range(satir + 1)]; P = lambda s, a, k=0: B.kol(kar(T0(a), T1(a), s), sis(s) + k, 1, bas=a)[0]
    H = [[P(s, a) for a in A] for s in S] + [[P(.86, a, .0035) for a in A], [P(1, a, .0035) for a in A], [P(1, a, -.003) for a in A]]; mer = lambda i: sum((q for q in B.kol(kar(T0(270), T1(270), min(1, i / satir)), 0, 4)), V(0, 0, 0)) / 4
    W = lambda i, j, p: w(kar(T0(A[j]), T1(A[j]), min(1, i / (satir + 1)))); ortu(g, H, W, lambda i, j: kenar if i >= satir or j in (0, n - 1) else renk, mer=mer); ortu(g, [H[1], H[-1]], lambda i, j, p: W(i * satir, j, p), ic or ton(renk, .5), mer=lambda i: mer(1 + i * (satir - 1)), ters=True)

# ───────── Baş ─────────
def yuz_derisi(B):
    """Yüz (önü sık, arkası seyrek; saçın ve yakanın altı yok), ağız ve boyun"""
    g = Ag(); w = {'Head': 1}; q = [0, 7, 15, 25, 38, 53, 70, 88, 108, 134, 160]; T = q + [180] + [360 - t for t in q[:0:-1]]; U = [.0, .045, .13, .195, .235, .27, .32, .385, .44, .49, .54, .59, .65, .74, .84, .92]; orta = lambda j: abs(((T[j] + (T + [360])[j + 1]) / 2 + 180) % 360 - 180)
    def r(i, j):
        u, t = (U[i] + U[i + 1]) / 2, orta(j)
        if t > 78 and u > .74 or t > 125 and u > .30: return None
        return ton(TEN, .90) if u < .1 else ton(TEN, .92) if .32 < u < .385 and t < 14 else ton(TEN, 1.12) if t < 7 and .40 < u < .60 else ton(TEN, .96) if t > 70 else TEN
    g.kabuk([[B.kafa(u, t) for t in T] for u in U], w, r, alt=B.cene + V(0, .012, -.002))
    # göz çevresi: koyu halka (gözün biçimini izler)
    for y in (1, -1):
        dis, ic = [(.512, 7.5), (.556, 16), (.552, 29), (.507, 40), (.462, 29), (.468, 16)], [(.510, 12.5), (.530, 18), (.528, 27), (.507, 33), (.486, 27), (.485, 18)]
        for i in range(6): k = (i + 1) % 6; g.dis([g.nokta(B.kafa(u, t * y, .0009), w) for u, t in (dis[i], dis[k], ic[k], ic[i])], karis(TEN, '#4a3352', .78 if i in (0, 1, 5) else .56))
    for y in (1, -1): g.dis([g.nokta(B.kafa(u, t * y, .0008), w) for u, t in ((.350, 4), (.362, 9), (.350, 14), (.340, 9))], '#7a5054')      # burun delikleri
    # ağız: ince, uçları hafif aşağı
    d = '#a07478'; X = (-18, -8, 0, 8, 18); ust = [(.227, .0008), (.252, .0016), (.249, .0018), (.252, .0016), (.227, .0008)]; ort = [(.224, .0008), (.237, .0022), (.238, .0024), (.237, .0022), (.224, .0008)]; al = [(.222, .0006), (.216, .0014), (.213, .0016), (.216, .0014), (.222, .0006)]; N = lambda h: [g.nokta(B.kafa(u, t, s), w) for t, (u, s) in zip(X, h)]
    a, b, c = N(ust), N(ort), N(al); [g.dis([b[i], b[i + 1], a[i + 1], a[i]], ton(d, .82)) for i in range(4)]; [g.dis([c[i], c[i + 1], b[i + 1], b[i]], d) for i in range(4)]
    g.dis([g.nokta(B.kafa(u, t, .0030), w) for u, t in ((.219, -20), (.235, -8), (.236, 0), (.235, 8), (.219, 20), (.241, 8), (.241, 0), (.241, -8))], '#3d2630')
    g.kabuk([B.kesit(z, 0, 12, us=1) for z in (.804, .824, .846, .870, .890)], lambda i, j, p: {'Spine1': 1} if i < 1 else {'Neck': 1} if i < 3 else {'Neck': .5, 'Head': .5}, ton(TEN, .92)); return g

def sac_taranmis(B, n=17, satir=9):
    """Alından enseye taranmış saç: tutamlar kulaktan kulağa yan yana, her biri önden arkaya gider"""
    g = Ag(); c = B.cene + V(0, .004, .575 * B.KB); w = {'Head': 1}
    def r(d):
        """Baş yüzeyinin d yönündeki uzaklığı"""
        te = math.degrees(math.atan2(d.x, -d.y)); eg = math.atan2(d.z, math.hypot(d.x, d.y)); a, b = 0.0, 1.0
        for _ in range(18): o = (a + b) / 2; p = B.kafa(o, te) - c; a, b = (o, b) if math.atan2(p.z, math.hypot(p.x, p.y)) < eg else (a, o)
        return (B.kafa((a + b) / 2, te) - c).length
    LA = [kar(-83, 83, j / (n - 1)) for j in range(n)]; alin = [(0, 25), (11, 36), (24, 40), (40, 35), (54, 22), (68, -12), (83, -60)]; ense = [(0, 230), (30, 229), (50, 228), (66, 226), (83, 218)]; H = []
    for i in range(satir + 1):
        s = i / satir; h = []
        for j, la in enumerate(LA):
            f = kar(ara(alin, abs(la))[0], ara(ense, abs(la))[0], s) * D; d = V(math.sin(la * D), -math.cos(la * D) * math.cos(f), math.cos(la * D) * math.sin(f))
            kal = -.002 if i == 0 else (.0125 + .008 * math.sin(math.pi * min(1, s * 1.25))) * yum(s / .16) * kar(1, .40, yum((abs(la) - 22) / 42)) * (1 if i < satir else .75) + (.0020 if j % 2 else -.0016) * (0 if i in (0, satir) else 1)
            h.append(c + d * (r(d) + kal))
        H.append(h)
    ic = [c + (p - c) * .86 for p in H[-1]]; H.append(ic); parla = lambda i, j: karis(SAC, SAC_Y, (kar(.54, .14, yum((abs(LA[j] + 83 / (n - 1)) - 30) / 26)) if j % 2 else .10) * (.45 + .55 * yum(1 - abs(i / satir - .36) / .50)))
    ortu(g, H, w, lambda i, j: parla(i, j) if i < satir else ton(SAC, .6), mer=lambda i: c); return g

# ───────── Yaka ve omuz pelerini ─────────
def pelerin(B):
    """Omuz pelerini: önü açık, omuzda sivri kanat, arkada sivri uç. Döndürdüğü ikinci değer yüzeyin kendisi (madalyonlar üstüne oturur)"""
    #        açı   halka 1         halka 2         uç
    TB = [(18, .074, .800, .090, .760, .096, .716), (45, .086, .818, .111, .786, .122, .738), (70, .096, .841, .139, .824, .158, .784), (90, .099, .851, .144, .842, .166, .814), (110, .095, .842, .138, .824, .158, .782), (135, .084, .816, .112, .780, .126, .732), (160, .080, .806, .102, .764, .114, .704), (180, .080, .802, .100, .758, .110, .684)]
    def C(s, te):
        a = abs((te + 180) % 360 - 180); r1, z1, r2, z2, r3, z3 = ara(TB, a); u = max(0, 1 - abs(a - 90) / 24); r3 += .022 * u; z3 += .012 * u; i = B.kesit(.846, .008, te=[a], us=1)[0]; r0 = math.hypot(i.x, i.y - .004)
        r, z = ara([(0, r0, .850 - .012 * yum((60 - a) / 40)), (.33, r1, z1), (.66, r2, z2), (1, r3, z3)], s); return V(math.sin(te * D) * r, .004 - math.cos(te * D) * r, z)
    def nr(s, te): e = 1e-3; n = (C(s, te + 1) - C(s, te - 1)).cross(C(min(1, s + e), te) - C(s - e, te)).normalized(); return n if n.dot(V(math.sin(te * D), -math.cos(te * D), .6)) > 0 else -n
    g = Ag(); KO = [0, .06, .16, .26, .35, .4375, .52, .61, .71, .81, .91]; KO = KO + [1] + [2 - k for k in KO[::-1]]; TE = lambda s: [kar(kar(36, 20, s), 180, k) if k <= 1 else 360 - kar(kar(36, 20, s), 180, 2 - k) for k in KO]; n = len(KO) - 1
    def W(i, j, p): k = yum((abs(p.x) - .055) / .11); y = 'L' if p.x > 0 else 'R'; return {'Spine1': 1 - .72 * k, y + ' Clavicle': .42 * k, y + ' UpperArm': .30 * k}
    F = lambda s, k: [C(s, t) + nr(s, t) * k for t in TE(s)]; H = [F(s, 0) for s in (0, .2, .42, .66, .88)] + [F(.88, .004), F(1, .004), F(1, -.002)]
    ortu(g, H, W, lambda i, j: KENAR if i > 3 or j in (0, n - 1) else ton(PALTO, 1.07 + .03 * math.cos(j * 1.7)), mer=lambda i: ORTA(.70)); ortu(g, [F(.66, -.004), F(.88, -.004), F(1, -.002)], W, PALTO_K, mer=lambda i: ORTA(.70), ters=True); return g, C

def yaka(B, C):
    """Dik, dışa açılan yaka: önde sivri uçlu, içi mor"""
    on = lambda x, z, sis: next(B.yuzey(z, t / 2, sis) for t in range(0, 180) if B.yuzey(z, t / 2, sis).x >= x); y = lambda r, te, z: V(math.sin(te * D) * r, .004 - math.cos(te * D) * r, z)
    alt = [on(.031, .752, .017), on(.037, .785, .016), on(.043, .812, .015), y(.052, 62, .834), y(.050, 90, .842), y(.049, 120, .846), y(.049, 150, .848), y(.049, 180, .848)]
    ust = [on(.036, .752, .024), V(.050, -.094, .800), V(.072, -.086, .846), V(.112, -.060, .888), V(.101, .004, .904), y(.101, 122, .918), y(.099, 151, .926), y(.098, 180, .928)]
    alt += [V(-p.x, p.y, p.z) for p in alt[-2::-1]]; ust += [V(-p.x, p.y, p.z) for p in ust[-2::-1]]; n = len(alt) - 1; g = Ag()
    def F(s): return [a.lerp(b, s) + V((a - b).x, (a - b).y, 0) * .55 * math.sin(math.pi * s) * .5 for a, b in zip(alt, ust)]
    H = [F(s) for s in (0, .3, .6, .86, 1)]; W = lambda i, j, p: {'Spine1': .82, 'Neck': .18} if i > 1 else {'Spine1': 1}
    ortu(g, H, W, lambda i, j: KENAR if i == 3 or j in (0, n - 1) else ton(PALTO, 1.05), ic=lambda i, j: KENAR if i == 3 else ton(ASTAR, 1.0 if j % 2 else .88))
    TT = [44, 54, 68, 90, 130, 180, 230, 270, 292, 306, 316]; ortu(g, [[C(.02, t) for t in TT], [B.kesit(.840, -.003, te=[t], us=1)[0] for t in TT]], {'Spine1': .6, 'Neck': .4}, ton(TEN, .78), mer=lambda i: ORTA(.70)); return g      # yaka dibi: boynun yanından içerisi görünmesin

# ───────── Palto eteği ─────────
KOLON = [0, .035, .09, .15, .21, .27, .33, .39, .445, .5]; KOLON = KOLON + [1 - k for k in KOLON[-2::-1]]; BEL = .602
uc_z = lambda a: kar(.112, .196, yum((a - 40) / 34)) if a < 74 else kar(.196, .176, yum((a - 74) / 106))
def palto_yer(B, s, te, ek=0.0, kat=True):
    """Palto eteğinin noktası: s (bel 0, uç 1), te açısı"""
    a = abs((te + 180) % 360 - 180); p = B.kesit(BEL, .015, te=[te])[0]; q = V(.192 * math.sin(te * D), (-.128 if a < 90 else -.180) * math.cos(te * D), 0); k = s ** .92; d = V(math.sin(te * D), -math.cos(te * D), 0)
    return V(kar(p.x, q.x, k), kar(p.y, q.y, k), kar(BEL, uc_z(a), s)) + d * ((.0105 * yum(s / .8) * math.cos((a - 44) * D * 9) * yum((a - 40) / 20) if kat else 0) + ek)
def palto_w(p, ust=.60, hiz=.26, bacak=.74, etek=.16):
    """Uzun eteğin ağırlığı: hemen bacağı izlemeye başlar; dizden aşağısı biraz da baldırı (adımda çizme kumaştan çıkmasın)"""
    k = yum((ust - p.z) / hiz) * .5 + min(1, max(0, (ust - p.z) / hiz)) * .5; so = yum((p.x + .035) / .07); b = .22 * yum((.33 - p.z) / .14) * bacak * k; w = {'Pelvis': 1 - k * (bacak + etek), 'Etek': k * etek}
    for y, q in (('L', so), ('R', 1 - so)): w[y + ' Thigh'] = (k * bacak - b) * q; w[y + ' Calf'] = b * q
    w = dict(sorted(((x, y) for x, y in w.items() if y > .012), key=lambda q: -q[1])[:4]); t = sum(w.values()); return {x: y / t for x, y in w.items()}
def palto_z(B, z, te, ek=.004): a = abs((te + 180) % 360 - 180); return palto_yer(B, (BEL - z) / (BEL - uc_z(a)), te, ek)

def yap():
    B = Soylu(omuz=.98, kol=.98, bacak=.98, bas=1.06, en=.92); g, L = Ag(), Ag(); z = random.Random(9)
    # ── Baş: taranmış saç, hafif sivri kulak, parlayan mor göz ──
    g.kat(yuz_derisi(B)); g.kat(sac_taranmis(B)); G = goz(B, ak='#c9bac6', iris=MOR, kas='#1d1821', kizgin=1.0, acik=.80, kirpik='#1c131d'); G.f = [(n, MOR_A if r == MOR else r, 'isik' if r == MOR else m) for n, r, m in G.f]; L.kat(G); L.kat(kulak(B, TEN, sivri=.45))
    # favori: kulağın önünde sivri tutam
    L.serit([B.kafa(u, t, -.0010) for u, t in ((.76, 70), (.65, 71), (.54, 75), (.45, 78))], [B.dis(.8, 80)] * 4, [.010, .024, .018, .010], .0030, {'Head': 1}, SAC, uc=.012)
    # ── Göğüs açıklığı ve parlayan işaretler ──
    T = [-70, -36, -15, 0, 15, 36, 70]; ortu(g, [B.kesit(q, .002, te=T) for q in (.738, .765, .790, .814, .840)], B.wg, lambda i, j: TEN if i < 3 else ton(TEN, .95))
    gv = lambda x, q, s=.0032: next(B.yuzey(q, t / 2, s) for t in range(0, 140) if B.yuzey(q, t / 2, s).x >= x)
    for yol in (((.005, .764), (.007, .784), (.018, .796), (.026, .812)), ((.014, .774), (.024, .784), (.034, .800))): cizgi(L, [gv(x, q) for x, q in yol], [B.dis(q, 8) for x, q in yol], [.0045, .0062, .0058, .0025][-len(yol):], {'Spine1': 1})
    for te, a, b in ((34, .838, .866), (54, .832, .872), (76, .836, .876)): cizgi(L, [B.kesit(kar(a, b, k), .0032, te=[te + 9 * math.sin(k * 5)], us=1)[0] for k in (0, .35, .7, 1)], [V(math.sin(te * D), -math.cos(te * D), 0)] * 4, [.004, .008, .007, .003], {'Neck': 1})
    # ── Palto gövdesi: V yaka, önde yelek, dikiş çizgileri ──
    T = [0, 7, 15, 24, 36, 50, 66, 84, 104, 124, 144, 163, 180]; T = T + [360 - t for t in T[-2:0:-1]]; ac = lambda t: abs((t + 180) % 360 - 180); ust = lambda t: kar(.744, .806, yum(ac(t) / 34) * .5 + min(1, ac(t) / 34) * .5) if ac(t) < 34 else .806
    H = [[B.kesit(kar(.596, ust(t), s), .0125 + .001 * math.sin(s * 9), te=[t])[0] for t in T] for s in (0, .16, .34, .52, .70, .86, 1)] + [[B.kesit(ust(t), .004, te=[t])[0] for t in T]]
    def rg(i, j): a = ac((T[j] + (T + [360])[j + 1]) / 2); return ton(KENAR, .80) if a < 7 else YELEK if a < 24 else ton(PALTO, .72) if 24 < a < 36 else ton(PALTO, 1.08) if 144 < a else PALTO
    g.kabuk(H, B.wg, lambda i, j: KENAR if i > 5 and ac(T[j]) < 40 else rg(i, j))
    # ── Omuz pelerini, yaka ──
    P, C = pelerin(B); g.kat(P); g.kat(yaka(B, C))
    # ── Madalyonlar, göğüs zincirleri, baklava düğmeler ──
    m = C(.46, 43); nm = (C(.46, 46) - C(.46, 40)).cross(C(.50, 43) - C(.42, 43)).normalized(); nm = nm if nm.y < 0 else -nm; dugme(L, m + nm * .003, nm, .0185, .007, {'Spine1': 1}, lambda i, j: ton(GUMUS, (.50 if j % 2 else 1) if i else .8), n=12, tas=None); dugme(L, m + nm * .008, nm, .0065, .005, {'Spine1': 1}, tas=MOR, n=6)
    sark = lambda a, b, s, n=9, on=0.0: [a.lerp(b, k) + V(0, -on * math.sin(math.pi * k), -s * 4 * k * (1 - k)) for k in [i / (n - 1) for i in range(n)]]; ay = lambda p: V(-p.x, p.y, p.z); a = m + nm * .006 + V(-.010, -.002, -.010)
    zincir(g, sark(a, ay(a), .018, on=.016), {'Spine1': 1}); zincir(g, sark(a + V(-.002, 0, -.004), ay(a + V(-.002, 0, -.004)), .044, 11, on=.018), {'Spine1': 1})
    for q in (.702, .670):
        p = gv(.038, q, .0145); d = B.dis(q, 26); dugme(L, p, d, .0125, .006, B.wg(0, 0, p), n=4); dugme(L, p + d * .005, d, .005, .003, B.wg(0, 0, p), renk=ton(GUMUS, .7), n=4); zincir(g, sark(p + d * .005 + V(-.006, 0, 0), ay(p + d * .005 + V(-.006, 0, 0)), .014, 7, on=.014), lambda p: B.wg(0, 0, p))
    # ── Kuşak, kemer, yuvarlak toka ──
    n = 22; g.kabuk([B.kesit(q, k, n) for q, k in ((.562, .013), (.566, .0205), (.584, .0235), (.588, .0200), (.612, .0215), (.628, .0200), (.632, .0235), (.645, .0205), (.648, .010))], lambda i, j, p: {'Pelvis': .55, 'Spine': .45} if p.z < .6 else {'Pelvis': .25, 'Spine': .75}, lambda i, j: ton(PALTO, (.7, .92, .75, .8, .8, .75, .96, .7)[i]))
    wk_ = {'Pelvis': .4, 'Spine': .6}; g.kat(kemer(B, .610, .025, .0045, DERI, sis=.0215, n=n, w=wk_)); d = V(0, -1, 0); p = B.yuzey(.610, 0, .0280); cember(g, p, d, .0225, .0060, wk_, n=12); g.kutu(p + V(.006, -.003, 0), (.028, .004, .005), wk_, GUMUS, 'metal')
    for te in (40, 62, 100, 140, 180, -48, -70, -100, -140): dugme(g, B.yuzey(.610, te, .0255), B.dis(.610, te), .0042, .003, wk_, n=4, bas=45)
    for te in (27, -27):
        p = B.yuzey(.612, te, .028); d = B.dis(.612, te); g.serit([p + V(0, 0, .016), p, p + V(0, 0, -.030)], [d] * 3, .015, .004, wk_, ton(DERI, 1.12)); cember(g, B.yuzey(.570, te, .029), d, .0125, .0042, {'Pelvis': 1}, n=8)
    # ── Çapraz kalça kayışı, sol kalçada sarkan zincirler ──
    wp = {'Pelvis': 1}; yol = [(kar(.566, .528, k ** .9), kar(24, -70, k)) for k in [i / 8 for i in range(9)]]; pt = [palto_z(B, q, t, .012) for q, t in yol]; no = [V(math.sin(t * D), -math.cos(t * D), .1) for q, t in yol]; g.serit(pt, no, .0185, .005, wp, DERI)
    for i in (2, 4, 6): dugme(g, pt[i] + no[i].normalized() * .005, no[i], .0045, .003, wp, n=4, bas=45)
    g.kat(toka(pt[5] + no[5].normalized() * .006, no[5], (.026, .024), wp, GUMUS))
    a, b = (.560, 30), (.545, 84)
    for sk in (.030, .058, .090): zincir(g, [palto_z(B, kar(a[0], b[0], k) - sk * 4 * k * (1 - k), kar(a[1], b[1], k), .011) for k in [i / 9 for i in range(10)]], lambda p: palto_w(p + V(.03, 0, 0)), boy=.0120, kal=.0040)
    # ── Zincirli kitap (sağ kalça) ──
    k = Ag(); wt = {'Pelvis': .8, 'R Thigh': .2}; KAP = '#4a2d3b'; k.kutu((0, 0, 0), (.058, .024, .080), wt, '#cdbfa4'); k.kutu((-.002, -.0145, 0), (.068, .006, .088), wt, KAP, pah=.0015); k.kutu((-.002, .0145, 0), (.068, .006, .088), wt, KAP, pah=.0015); k.kutu((.0325, 0, 0), (.007, .034, .088), wt, ton(KAP, .82), pah=.002)
    for x, y in ((-.0305, .0385), (-.0305, -.0385), (.0265, .0385), (.0265, -.0385)): k.kutu((x, -.0165, y), (.0115, .0065, .0115), wt, ton(GUMUS, .80), 'metal')
    dugme(k, V(-.002, -.0175, 0), V(0, -1, 0), .0175, .006, wt, n=8, tas=MOR, bas=22.5)
    for yl in ((V(-.038, -.020, .022), V(-.014, -.021, .012)), (V(.034, -.020, .026), V(.010, -.021, .012)), (V(-.038, -.020, -.020), V(-.014, -.021, -.010)), (V(.034, -.020, -.026), V(.010, -.021, -.010))): zincir(k, list(yl), wt)
    zincir(k, [V(-.012, -.002, .044), V(-.004, -.004, .068)], wt); zincir(k, [V(.014, -.002, .044), V(.006, -.004, .068)], wt); g.kat(k.tasi(Matrix.Translation(palto_z(B, .468, -58, .024)) @ Matrix.Rotation(-54 * D, 4, 'Z') @ Matrix.Rotation(-11 * D, 4, 'X')))
    # ── Uzun palto eteği: önü açık, içi mor ──
    S = [0, .12, .28, .46, .64, .80, .95, 1]; te_ = lambda s, k: kar(kar(23, 40, s ** .8), 360 - kar(23, 40, s ** .8), k); n = len(KOLON) - 1; H = [[palto_yer(B, s, te_(s, k)) for k in KOLON] for s in S]; we = lambda i, j, p: palto_w(p)
    ortu(g, H, we, lambda i, j: KENAR if j in (0, n - 1) or i == len(S) - 2 else ton(PALTO, (.92, 1.0, 1.06)[(j * 2 + 1) % 3]), ic=lambda i, j: ton(ASTAR, (.72, .88)[j % 2]))
    # ── Öndeki iki sivri kumaş ──
    K_ = [0, .20, .5, .8, 1]; S = [0, .18, .40, .62, .82, .90, 1]
    H = [[B.kesit(.602, .014, te=[kar(3, 31, k)])[0].lerp(V(kar(.030, .098, k), -kar(.108, .094, k), 0), s ** .8) * 1 for k in K_] for s in S]
    for i, s in enumerate(S):
        for j, k in enumerate(K_): H[i][j].z = kar(.602, kar(.318, .372, k), s) if s < .85 else kar(.602, kar(.318, .372, k), s)
    ortu(L, H, lambda i, j, p: palto_w(V(p.x + .02, p.y, p.z), hiz=.16, bacak=.86, etek=.08), lambda i, j: KENAR if j == 0 or i > 3 and i >= 5 else ton(PALTO, (.9, 1.12, .96)[j % 3]), ic=PALTO_K)
    # ── Kollar: buruşuk yen, omuz kapağı, sivri kolluk, işaretli eller ──
    L.kat(kol_kumas(B, -.05, 1.24, .0095, lambda s, j: ton(PALTO, .94 + .12 * (j % 2)), satir=9, kirisik=.0036, tohum=11)); dis = lambda a: max(0, 1 - abs(a - 270) / 110)
    levha(L, B, 188, 358, 8, lambda a: .06, lambda a: .15 + .51 * yum(dis(a)), lambda s: .013 + .010 * s, B.wk, ton(PALTO, 1.04), KENAR)
    L.kat(bilezik(B, 'kol', [(1.08, .004), (1.08, .0150), (1.20, .0135), (1.60, .0090), (1.90, .0085), (1.93, .001)], lambda i, j: ton(DERI, .72 if i else .6), w={'L Forearm': 1}))
    for t in (1.24, 1.50, 1.74): L.kat(bilezik(B, 'kol', [(t, .008), (t, .0165 - (t - 1.2) * .008), (t + .085, .0155 - (t - 1.2) * .008), (t + .085, .007)], DERI, w={'L Forearm': 1}))
    levha(L, B, 176, 366, 8, lambda a: 1.13 - .13 * yum(dis(a) * 1.1), lambda a: 1.90 + .16 * yum(dis(a)), lambda s: .0225 - .012 * s + .008 * max(0, s - .7), lambda t: {'L Forearm': 1}, ton(DERI, 1.1), KENAR)
    eT = karis(TEN, '#8f6bb0', .22); L.kat(el(B, eT, buyuk=1.16, kivrik=24, tirnak=karis(TEN, '#6d3fa0', .45))); b = 1.16; E = lambda y, f, q=-.0128: B.bilek + B.elY * y * b + B.elF * f * b + B.elA * q * b
    for yol in (((.012, .010), (.026, .012), (.036, .004), (.030, -.004)), ((.010, 0), (.020, -.004), (.034, -.012), (.046, -.012)), ((.008, -.010), (.018, -.015), (.030, -.018)), ((.040, .014), (.048, .006), (.050, -.004))): cizgi(L, [E(*p) for p in yol], [-B.elA] * len(yol), .0042, {'L Hand': 1})
    # ── Bacaklar: bol pantolon, geniş konçlu çizme ──
    T = [-75, -45, -15, 15, 45, 75]; ortu(g, [B.kesit(q, .009, te=T) for q in (.600, .555, .515, .478)], lambda i, j, p: {'Pelvis': 1}, ton(PANT, .8))
    L.kat(bacak_kumas(B, -.02, 1.30, .012, lambda s, j: ton(PANT, 1 + .10 * (j % 2)), satir=8, kirisik=.0045, sis1=.020, tohum=8))
    L.kat(bilezik(B, 'bacak', [(1.38, .002), (1.20, .0170), (1.18, .0215), (1.20, .0255), (1.30, .0250), (1.47, .0285), (1.49, .0250), (1.46, .0130)], lambda i, j: ton(CIZME, .7) if i in (0, 6) else KENAR if i == 5 else ton(CIZME, 1.14), n=10, w=lambda i, j, p: B.wb(1.3)))
    L.kat(bacak_kumas(B, 1.40, 2.06, .0120, lambda s, j: ton(CIZME, .94 + .08 * (j % 2)), satir=5, kirisik=.0030, sis1=.0085)); L.kat(ayak(B, CIZME, '#231e27', sis=.10))
    g.kat(L); g.kat(L.ayna()); return B, g
