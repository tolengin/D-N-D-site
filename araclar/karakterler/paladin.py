# -*- coding: utf-8 -*-
"""Paladin (insan; erkek ve kadın aynı zırh). Kâğıt: gorseller/3d karakterler/paladin-human-woman.jpg
Kadın hâli paladin_k.py'den çağrılır: yap(kadin=True). Simge güneştir (haç yok)."""
import math, random
from mathutils import Matrix, Vector
from beden import *

SILAH = {'R Tut': 'kilic_kutsal', 'L Tut': 'kalkan_uzun'}
YUMUSAK = 38
CELIK, CELIK_A, CELIK_K, ALTIN, ALTIN_A, ALTIN_K = '#9a9da2', '#b0b3b7', '#777b82', '#cda455', '#e6c67c', '#96733a'
GUNES, GUNES_A = '#e2b24a', '#f6d67e'
BEYAZ, BEYAZ_K, DERI, DERI_K, IC = '#e4e0d6', '#c9c5be', '#6a4530', '#472f24', '#4f4038'
# Gövde zırhının kendisi: bedenin kesit tablosu yerine geçer (altındaki beden hiç görünmez, çizilmez). Kadında göğüs biçimi yok, yalnızca daha dar.
#               z      yan    ön     arka
ZIRH = [(.480, .062, .048, .054), (.515, .086, .060, .074), (.555, .092, .064, .078), (.600, .086, .066, .068), (.640, .089, .070, .066), (.690, .106, .085, .077),
        (.735, .118, .092, .086), (.775, .116, .084, .086), (.806, .092, .062, .076), (.826, .058, .042, .056), (.846, .037, .034, .040), (.890, .034, .034, .036)]
ZIRH_K = [(.480, .062, .048, .056), (.515, .087, .060, .076), (.555, .091, .063, .078), (.600, .077, .060, .063), (.640, .078, .063, .060), (.690, .092, .077, .068),
          (.735, .102, .084, .076), (.775, .100, .077, .076), (.806, .079, .055, .066), (.826, .050, .038, .049), (.846, .032, .030, .035), (.890, .029, .030, .032)]

# ───────── Bu sınıfta yazılan yardımcılar (öbür zırhlılara da yarar) ─────────
def yama(g, H, w, renk, m='mat', dis=(0, -1, 0), ic=None, kapali=False):
    """Izgara (satır × sütun nokta) → yüzler. dis: dışarısı: yön, p → yön ya da satır başına merkez listesi. renk(i, j) → hex, (hex, malzeme) ya da None. ic: arka yüzün rengi (çift yüzlü)"""
    W = w if callable(w) else (lambda i, j, p: w); R = renk if callable(renk) else (lambda i, j: renk); n = len(H[0]); son = n if kapali else n - 1; yn = 0
    for i in range(len(H) - 1):
        for j in range(son):
            a, b, c, e = H[i][j], H[i][(j + 1) % n], H[i + 1][(j + 1) % n], H[i + 1][j]; o = (a + b + c + e) / 4
            yn += (c - a).cross(e - b).dot(o - (dis[i] + dis[i + 1]) / 2 if isinstance(dis, list) else dis(o) if callable(dis) else Vector(dis))
    for kat_ in ((0, 1) if ic else (0,)):
        no = [[g.nokta(p, W(i, j, p)) for j, p in enumerate(h)] for i, h in enumerate(H)]
        for i in range(len(H) - 1):
            for j in range(son):
                r = R(i, j)
                if r is None: continue
                r, mm = r if isinstance(r, tuple) else (r, m); k = (j + 1) % n; q = [no[i][j], no[i][k], no[i + 1][k], no[i + 1][j]]
                if kat_: r, mm = (ic(i, j) if callable(ic) else ic), 'mat'
                g.yuz(q if (yn > 0) != bool(kat_) else q[::-1], r, mm)

def levha(g, P, nu, nv, w, renk, eu=(0, .1), ev=(.1, .1), kab=.003, kal=.004, dis=(0, -1, 0), kenar=ALTIN):
    """Altın kenarlı sert levha. P(u, v, h) → nokta (h: yüzeyden yükseklik). eu / ev: kenar şeridinin payı (baş, son; 0: kenarsız); kab: şeridin kabarıklığı, kal: kenarın içe dönüşü"""
    def dizi(e, n): a, b = e; return ([(0, -1), (0, 1), (a, 1)] if a else [(0, 0)]) + [(kar(a, 1 - b, i / n), 0) for i in range(1, n)] + ([(1 - b, 1), (1, 1), (1, -1)] if b else [(1, 0)])
    U, V_ = dizi(eu, nu), dizi(ev, nv); h = lambda a, b: -kal if -1 in (a, b) else kab if 1 in (a, b) else 0
    def r(i, j): t = {U[i][1], U[i + 1][1]}, {V_[j][1], V_[j + 1][1]}; return (ton(kenar, .7), 'metal') if -1 in t[0] | t[1] else (kenar, 'metal') if {1} in t else (renk(i, j) if callable(renk) else renk, 'metal')
    yama(g, [[P(u, v, h(a, b)) for v, b in V_] for u, a in U], w, r, dis=dis)

def sargi(B, uzuv, satir, T, w, renk, m='metal', kapali=False):
    """Kolu / bacağı saran sert parça. satir: [(t, sis)…], ikisi de sayı ya da te → sayı (sivri, dalgalı kenar). T: açılar (sol uzuvda 0 ön, -90 dış, 90 iç yan)"""
    f = B.kol if uzuv == 'kol' else B.bacak; al = lambda x, t: x(t) if callable(x) else x; g = Ag()
    H = [[f(al(t, a), al(s, a), 1, a)[0] for a in T] for t, s in satir]; C = [sum(f(al(t, 0), 0, 4), V(0, 0, 0)) / 4 for t, _ in satir]; yama(g, H, w, renk, m, dis=C, kapali=kapali); return g

def boya(g, f):
    """Hazır parçayı yeniden boyar: f(normal, merkez, renk, malzeme) → (renk, malzeme)"""
    for i, (n, r, m) in enumerate(g.f): p = [g.v[a] for a in n]; k = (p[1] - p[0]).cross(p[2] - p[0]); k = k.normalized() if k.length > 1e-9 else k; g.f[i] = (n, *f(k, sum(p, V(0, 0, 0))/ len(p), r, m))
    return g

def gozler(B, kas_ince=1.0, **k):
    """goz() + iki düzeltme: akı ve irisi göz çukurunun dibindeki bir noktadan üçgenler (çok köşeli yüz çukurda kabarıp irisi örtüyordu); kaşı istenen incelikte yeniden çizer"""
    g = goz(B, **k); F = []; P = B.kafa; kiz = k['kizgin']
    for n, r, m in g.f:
        if r == k['kas']: continue
        if len(n) < 6: F.append((n, r, m)); continue
        o = g.nokta(P(.508, 23.5, .0026 if r == k['iris'] else .0008), {'Head': 1}); F += [((n[i - 1], a, o), r, m) for i, a in enumerate(n)]
    g.f = F; ic, ds = .592 - .030 * kiz, .606 + .012 * kiz; L = [(ic, 8, .019), (kar(ic, ds, .55) + .007, 20, .023), (ds, 31, .017), (ds - .018, 40, .005)]
    g.kabuk([[P(u - e * kas_ince, t, .0005), P(u - e * .6 * kas_ince, t, .0048), P(u + e * .6 * kas_ince, t, .0048), P(u + e * kas_ince, t, .0005)] for u, t, e in L], {'Head': 1}, k['kas'], alt=True, ust=True); return g

def yuz_(B, ten, dudak, yari=14, dolgun=1.0, allik=.03, burun=1.0, **k):
    """bas() + yeni ağız: tek parça dolgun dudak (kütüphanedeki iki ayrı şerit yerine) ve köşeli allığın silinmesi"""
    g = bas(B, ten, dudak='#010203', **k); al = karis(ten, '#b4483a', .10); eski = {'#010203', ton('#010203', .86), ton('#010203', .45)}; g.f = [(n, karis(ten, '#b4483a', allik) if r == al else r, m) for n, r, m in g.f if r not in eski]
    H = [[], [], [], [], [], []]; u0 = .232
    for t in (-1, -.55, 0, .55, 1):
        f = 1 - t * t
        for h, (u, y) in zip(H, ((-.031 * f, .0006), (-.016 * f, .0014 + .0036 * f * dolgun), (-.0025, .0014 + .0012 * f), (.0030, .0014 + .0012 * f), (.014 * f, .0012 + .0028 * f * dolgun), (.025 * f * (.88 if t == 0 else 1.1), .0006))): h.append(B.kafa(u0 + u, t * yari, y))
    yama(g, H, {'Head': 1}, lambda i, j: (dudak, dudak, ton(dudak, .52), ton(dudak, .86), ton(dudak, .84))[i])
    for y in (1, -1):                                                      # burun altı gölgesi: baş ağının düz yüzüne yatar (kafa() eğrisi orada ağın içinde kalıyor)
        M = lambda k, x: B.kafa(.32, 0).lerp(B.kafa(.385, 0), k).lerp(B.kafa(.32, 18 * y).lerp(B.kafa(.385, 18 * y), k), x) + V(0, -.0016, -.0010)
        g.dis([g.nokta(M(k, x), {'Head': 1}) for k, x in ((.46, 0), (.58, .38 * burun), (.90, .42 * burun), (.90, 0))], ton(ten, .90))
    return g

def percem(g, B, yer, u0, t0, u1, t1, en, kal, renk, n=5, uc=.004, egri=0.0, kat=0.0, kok=False):
    """Sırtlı saç tutamı: tepenin üstünden de geçebilen yolda iki yüzlü kama. yer(u, te) → saç kabuğundaki nokta; egri: yolun yana bükülmesi; kok: başı da sivri (alından geriye taranan saç)"""
    a, b = V((1.02 - u0) * math.sin(t0 * D), (1.02 - u0) * math.cos(t0 * D), 0), V((1.02 - u1) * math.sin(t1 * D), (1.02 - u1) * math.cos(t1 * D), 0); y = V(-(b - a).y, (b - a).x, 0); m = B.cene + V(0, .004, .5 * B.KB); yr = lambda q: yer(1.02 - q.length, math.degrees(math.atan2(q.x, q.y))); Q = [a.lerp(b, i / n) + y * egri * math.sin(i / n * math.pi) for i in range(n + 1)]; P = [yr(q) for q in Q]
    H = []; w = {'Head': 1}
    for i, p in enumerate(P):
        k = i / n; d = yon(P, i); o = (p - m).normalized(); o = (o - d * o.dot(d)).normalized(); e = en / 2 * (.55 + .45 * math.sin(min(1, k * 1.6) * math.pi / 2)) * (1 - max(0, k - .55) / .45 * .62)
        c = yon(Q, i); c = V(-c.y, c.x, 0) * .02; kn = [yr(Q[i] + c * x * e / max(1e-4, (yr(Q[i] + c * x) - p).length)) + o * (.0003 + kat * min(1, 3 * k) * (1 - k * k)) for x in (-1, 1)]      # kenarlar da saçın yüzeyinde: arkası görünmesin
        H.append([kn[0], p + o * (kal * (.55 + .45 * math.sin(k * math.pi)) + kat * min(1, 3 * k) * (1 - k * k)), kn[1]])
    r2 = ton(renk, .90); yama(g, H, w, lambda i, j: (renk, r2)[j], dis=[m] * len(H)); d = yon(P, n); o = (P[-1] - m).normalized(); u = g.nokta(P[-1] + d * en * .45 - o * uc * .5, w); q = [g.nokta(p, w) for p in H[-1]]
    for i in (0, 1): g.dis([q[i], q[i + 1], u], (renk, r2)[i], merkez=m)
    if kok:
        q = Q[0] - (Q[1] - Q[0]).normalized() * .030; u = g.nokta(B.kafa(1.02 - q.length, math.degrees(math.atan2(q.x, q.y)), .0004), w); q = [g.nokta(p, w) for p in H[0]]
        for i in (0, 1): g.dis([q[i], q[i + 1], u], ton(renk, .82), merkez=m)

def sakal_kisa(B, ten, kil, kal=.0036):
    """Kısa kesilmiş sakal + bıyık, tek örgü: üst kenarı yanaktan şakağa çıkar, arkası çene hattını izleyip kulağa varır; kenar sıraları tene karışır, kalınlık kenarda sıfıra iner"""
    g = Ag(); w = {'Head': 1}; UST = [(0, .172), (8, .178), (14, .232), (19, .304), (27, .288), (38, .262), (50, .292), (62, .372), (74, .470), (83, .490)]; ALT = [(0, 0), (38, 0), (50, .035), (62, .105), (74, .235), (83, .400)]
    A = [a for a, _ in UST]; T = [-a for a in A[:0:-1]] + A; n = len(T); H = []
    for s, k in ((0, .0003), (.17, .75), (.52, 1), (.84, .95), (1, .55)):
        H.append([]); k = k * kal if k > .001 else k
        for j, t in enumerate(T):
            a = abs(t); uc = .013 * (j % 2 - .5) * (s < .1) * (26 < a < 80); H[-1].append(B.kafa(kar(ara(UST, a)[0] + uc, ara(ALT, a)[0], s), t, k * (.35 if a > 80 else 1) * (1 if j % 2 else .80)))
    H.append([B.kafa(0, t, .0022).lerp(B.cene + V(0, .018, -.0035), .45) if abs(t) < 45 else p.copy() for t, p in zip(T, H[-1])])
    def r(i, j): a = abs(T[j] + T[j + 1]) / 2; return karis(ton(kil, .95) if i and j % 2 else kil, ten, min(.8, (.50, .10, 0, .06 + .4 * (a > 45), .10)[i] + (.35 if a > 74 else .12 if a > 62 else 0) - .30 * (i == 0 and a < 17)))
    g.kabuk(H, w, r, kapali=False)
    X = (-19, -13, -6, 0, 6, 13, 19); q = lambda x: (abs(x) / 19) ** 1.7
    g.kabuk([[B.kafa(kar(.264, .240, q(x)), x, .0020), B.kafa(kar(.296, .274, q(x)), x, .0042 - .0006 * q(x)), B.kafa(kar(.326 - .008 * (x == 0), .304, q(x)), x, .0010)] for x in X], w, lambda i, j: (ton(kil, 1.08), kil)[j], kapali=False)
    return g

def disk(g, o, d, halkalar, n, w, renk, m='metal', bas=0.0):
    """o'da d'ye bakan yuvarlak düğme / kabara. halkalar: [(yarıçap, yükseklik)…], sonuncusu tepe noktası (0, h)"""
    d = d.normalized(); H = [halka(o + d * h, d, r, r, n, on=(0, 0, 1), bas=bas) for r, h in halkalar[:-1]]; g.kabuk(H, w, renk, m, ust=o + d * halkalar[-1][1])

def gunes(g, P, w, r=.032, uzun=.073, kisa=.052, n=16):
    """Göğüsteki güneş: kabarık orta + sırtlı ışınlar. P(x, z, h) → göğüs yüzeyindeki nokta"""
    for i in range(n):
        a = 2 * math.pi * i / n; uz = (uzun * (1.03 if i % 8 == 0 else .94 if i % 4 == 0 else 1)) if i % 2 == 0 else kisa; e = .0098 if i % 2 == 0 else .0074; s, c = math.sin(a), math.cos(a); k = lambda d, y, h: g.nokta(P(s * d + c * y, c * d - s * y, h), w)
        q = [k(r * .9, -e, .0030), k(r * .9, 0, .0068), k(r * .9, e, .0030), k(uz * .72, 0, .0060), k(uz, 0, .0030)]; kok = [k(uz * .62, -e * .66, .0030), k(uz * .62, e * .66, .0030)]
        g.dis([q[0], q[1], q[3], kok[0]], GUNES_A, 'metal', (0, .1, .70)); g.dis([q[1], q[2], kok[1], q[3]], GUNES, 'metal', (0, .1, .70)); g.dis([kok[0], q[3], q[4]], GUNES_A, 'metal', (0, .1, .70)); g.dis([q[3], kok[1], q[4]], GUNES, 'metal', (0, .1, .70))
    H = [[P(rr * math.sin(2 * math.pi * j / 14), rr * math.cos(2 * math.pi * j / 14), h) for j in range(14)] for rr, h in ((r * 1.10, .0010), (r * 1.10, .0072), (r * .90, .0078), (r * .86, .0058), (r * .55, .0120))]
    g.kabuk(H, w, lambda i, j: (ALTIN_K, GUNES, ALTIN, GUNES_A, GUNES_A)[i], 'metal', ust=P(0, 0, .0140))

def yap(kadin=False):
    B = Beden(kadin=kadin, govde=ZIRH_K if kadin else ZIRH, omuz=1.08, kol=1.10, bacak=1.06, en=1.0); g, L = Ag(), Ag(); z = random.Random(11); Y = B.yuzey; ko = .90 if kadin else 1.0; GW = {'Spine1': 1}
    bas_(B, g, L, kadin, z)

    # ── Göğüs zırhı: önü beyaz tabar, yanı ve sırtı çelik, kol evinin kenarı altın ──
    gw = lambda i, j, p: {'Pelvis': .35, 'Spine': .65} if p.z < .625 else {'Spine': .45, 'Spine1': .55} if p.z < .655 else GW; Z = (.598, .640, .688, .735, .775, .806, .832); T = [58 + 244 * j / 12 for j in range(13)]
    yama(g, [[Y(q, t, 0) for t in T] for q in Z], gw, lambda i, j: (CELIK_K if j in (0, 11) else CELIK if j not in (5, 6) else CELIK_A, 'metal'), dis=lambda o: V(o.x, o.y, 0))
    T = [-50 + 10 * j for j in range(11)]; yama(g, [[Y(q, t, .004 - .0012 * (j % 2) * (q < .70)) for j, t in enumerate(T)] for q in Z[:-1]], gw, lambda i, j: karis(BEYAZ_K, BEYAZ, sik(i / 2.2 + .3 * (j % 2))))
    for y in (1, -1): yama(g, [[Y(q, y * t, h) for t, h in ((48, .002), (48.5, .0095), (58, .0095), (60, -.002))] for q in Z[:-1]], gw, lambda i, j: (ALTIN if j == 1 else ALTIN_K, 'metal'), dis=lambda o: V(o.x, o.y, 0))
    def gogus(x, zz, h):                                                   # göğüste (x, z)'nin yüzeydeki yeri
        a, b = 0, 88
        for _ in range(18): m = (a + b) / 2; a, b = (m, b) if Y(zz, m).x < abs(x) else (a, m)
        p = Y(zz, a, .004 + h); return V(math.copysign(p.x, x), p.y, p.z)
    gunes(g, lambda x, y, h: gogus(x, .704 + y, h), GW)

    # ── Altın gerdanlık (önde ve arkada sivri), kabara dizisi, dik çelik boyunluk (önü açık) ──
    ACI = lambda t: abs((t + 180) % 360 - 180); alt = lambda t: ara([(0, .762), (14, .773), (34, .786), (62, .799), (95, .806), (140, .806), (166, .798), (180, .786)], ACI(t))[0]; n = 22; T = [360 * j / n for j in range(n)]
    yama(g, [[Y(kar(alt(t), .832, k), t, h) for t in T] for k, h in ((0, -.001), (0, .0115), (.13, .0115), (.16, .0085), (.55, .0100), (1.0, .0105), (1.01, .0015))], GW, lambda i, j: (ALTIN_K, ALTIN_A, ALTIN_K, ton(ALTIN_K, 1.12), ton(ALTIN_K, 1.12), ALTIN_A)[i], 'metal', dis=lambda o: V(o.x, o.y, .06), kapali=True)
    for t in (-52, -34, -17, 0, 17, 34, 52):
        q = kar(alt(t), .832, .46); e = .0110 if t else .0135; dt = 7.6 if t else 8.5; s = [Y(q - e, t, .0080), Y(q, t + dt, .0080), Y(q + e, t, .0080), Y(q, t - dt, .0080)]; uc = g.nokta(Y(q, t, .0140), GW); nn = [g.nokta(p, GW) for p in s]
        for i in range(4): g.dis([nn[i], nn[(i + 1) % 4], uc], GUNES_A if i in (1, 2) else ALTIN, 'metal', (0, 0, .76))
    T = [20, 25] + [25 + 310 * j / 12 for j in range(1, 12)] + [335, 340]; ust = lambda t: .852 + .026 * yum((ACI(t) - 20) / 110); bw = {'Spine1': .8, 'Neck': .2}
    yama(g, [[Y(kar(.822, ust(t), k), t, h + .010 * k) for t in T] for k, h in ((0, .001), (.80, .006), (.80, .0085), (1, .0085), (1, .0035), (.35, .0025))], bw, lambda i, j: (ALTIN if j in (0, 13) or i in (1, 2) else ALTIN_K if i == 3 else CELIK_K if i == 4 else CELIK_A, 'metal'), dis=lambda o: V(o.x, o.y, 0))

    def tb(p, on=1):
        """Tabarın ağırlığı: her yarısı kendi uyluğunu izler (öne atılan diz kumaştan çıkmasın); arkadaki parça diz altında baldırı da izler"""
        k, so = yum((.555 - p.z) / .125), yum((p.x + .032) / .064); b = 0 if on == 1 else .5 * yum((.300 - p.z) / .07); u = k * (.94 if on == 1 else .88); w = {'Pelvis': 1 - k, 'Etek': k - u}
        for y, q in (('L', so), ('R', 1 - so)): w[y + ' Thigh'], w[y + ' Calf'] = u * q * (1 - b), u * q * b
        return {x: q for x, q in w.items() if q > .01}

    # ── Bel: karın eteği (fauld), kemerler, toka, sarkan uç ──
    fs = lambda q: .006 + .026 * sik((.606 - q) / .046) ** .8; fz = lambda t: .562 - .018 * max(0, 1 - ACI(t) / 42) - .010 * max(0, 1 - (180 - ACI(t)) / 50); n = 24; T = [360 * j / n for j in range(n)]; F = lambda q, t, h: Y(q, t, fs(q) + h)
    yama(g, [[F(.604, t, 0) for t in T], [F((.604 + fz(t) + .011) / 2, t, 0) for t in T], [F(fz(t) + .011, t, 0) for t in T], [F(fz(t) + .010, t, .004) for t in T], [F(fz(t), t, .004) for t in T], [F(fz(t), t, -.006) for t in T]], {'Pelvis': 1}, lambda i, j: (CELIK, CELIK, ALTIN_K, ALTIN, ALTIN_K)[i], 'metal', dis=lambda o: V(o.x, o.y, 0), kapali=True)
    g.kat(kemer(B, .613, .026, .008, DERI, sis=.004, w={'Pelvis': .5, 'Spine': .5}))
    sark = lambda t: .586 - .027 * math.sin(t * D) - .004 * math.cos(t * D); yama(g, [[F(sark(t) + a, t, h) for t in T] for a, h in ((-.0095, .001), (-.0095, .0075), (.0095, .0075), (.0095, .001))], {'Pelvis': 1}, lambda i, j: ton(DERI, .86) if i == 1 else DERI_K, dis=lambda o: V(o.x, o.y, 0), kapali=True)
    g.kat(toka(Y(.613, -7, .013), B.dis(.613, -7), (.034, .038), {'Pelvis': .5, 'Spine': .5}, ALTIN_A)); p = F(sark(38), 38, .009); g.kat(toka(p, B.dis(.58, 38), (.024, .028), {'Pelvis': 1}, ALTIN_A))
    q = Y(.606, 6, .014); yol = [q, V(.010, -.110 + (.004 if kadin else 0), .560), V(.012, -.114, .505), V(.012, -.116, .462)]; tw = lambda i, j, p: tb(p); g.serit(yol, [V(.05, -1, .1)] * 4, [.018, .019, .019, .018], .004, tw, DERI)
    g.serit([V(.012, -.1165, .470), V(.012, -.1175, .452)], [V(.05, -1, .1)] * 2, .0215, .0055, tw, ALTIN, 'metal', uc=.013)
    # koyu deri iç giysi: kalça (altı kapalı); levhaların arasından bu görünür
    g.kabuk([B.kesit(q, s, 14) for q, s in ((.474, -.020), (.490, -.004), (.530, .003), (.600, .002))], {'Pelvis': 1}, IC, alt=True)

    # ── Uzun beyaz tabar parçaları: önde ve arkada, altın kenarlı, ucu sivri ──
    X = (-1, -.80, -.42, 0, .42, .80, 1); S = (0, .22, .44, .66, .84, .955, 1)
    for on in (1, -1):
        y0, y1, h0, h1, zt = (.090, .112, .047, .061, .575) if on == 1 else (.098, .128, .050, .063, .575)
        def P(s, x, k=0, y0=y0, y1=y1, h0=h0, h1=h1, zt=zt, on=on): return V(x * kar(h0, h1, s), -on * (kar(y0, y1, s ** .9) - .020 * x * x + .0050 * s * math.cos(x * 7.4) * (abs(x) < .9) + k), kar(zt, .204 - .042 * (1 - abs(x)), s))
        yama(g, [[P(s, x) for x in X] for s in S], lambda i, j, p: tb(p, on), lambda i, j: (ALTIN, 'metal') if j in (0, 5) or i == 5 else (karis(BEYAZ, BEYAZ_K, (.0, .55, .15, .45)[j - 1] * .8 + .1 * (i > 3)), 'mat'), dis=(0, -on, 0), ic=lambda i, j: ALTIN_K if j in (0, 5) or i == 5 else ton(BEYAZ_K, .74))
        for y in (1, -1):                                                  # alt köşelerdeki alev süsü
            n = [g.nokta(P(s, y * x, .0022), tb(P(s, y * x), on)) for s, x in ((.957, .79), (.957, .50), (.905, .55), (.930, .68), (.840, .70), (.880, .80))]
            for t in ((0, 1, 2, 3), (0, 3, 4, 5)): g.dis([n[i] for i in t], ALTIN, 'metal', (0, 0, .25))

    # ── Sırtta çapraz deri kayış (sağ omuzdan sol kalçaya) ve sol kalçada boş kın ──
    yol = [(kar(.818, .622, k), kar(214, 122, k ** .9)) for k in [i / 7 for i in range(8)]]; g.serit([Y(a, t, .012 if a > .795 else .0035) for a, t in yol], [B.dis(a, t) for a, t in yol], .024, .006, gw, DERI)
    a, t = yol[2]; g.kat(toka(Y(a, t, .0105), B.dis(a, t), (.028, .034), GW, ALTIN_A, yukari=Y(*yol[1]) - Y(*yol[3])))
    a, b = V(.131, .048, .594), V(.153, .168, .262); kw = {'Pelvis': .8, 'L Thigh': .2}; k = lambda *K: [a.lerp(b, q) for q in K]; on = (0, -.6, -.4)
    g.boru(k(.05, .5, .88), [(.0098, .0180), (.0090, .0165), (.0078, .014)], 6, kw, DERI, alt=False, ust=False, on=on); g.boru(k(0, .015, .085, .10), [(.0118, .0205), (.0130, .0220), (.0130, .0220), (.0100, .0185)], 6, kw, lambda i, j: ALTIN if i == 1 else ALTIN_K, 'metal', ust=False, on=on)
    g.boru(k(.84, .85, .95, 1.03), [(.0085, .0150), (.0098, .0168), (.0085, .0130), (.002, .003)], 6, kw, lambda i, j: ALTIN, 'metal', alt=False, on=on); g.boru(k(.22, .265), [(.0125, .0215), (.0120, .021)], 6, kw, DERI_K, on=on)

    omuz_(B, L, ko); kol_(B, L); bacak_(B, L)
    # ── Kalça levhası: altın kenarlı, en alt ucu yanda ──
    kz = lambda t: ara([(24, .530), (44, .486), (66, .444), (84, .422), (104, .430), (128, .468), (152, .515)], t)[0]
    def P(u, v, h): t = kar(24, 152, v); p = Y(.560, t, .014 + .029 * u ** 1.1 + h); return V(p.x, p.y, kar(.570, kz(t), u))
    levha(L, P, 3, 6, {'Pelvis': .55, 'L Thigh': .45}, lambda i, j: CELIK_A if j in (4, 5) else CELIK, eu=(0, .12), ev=(.085, .085), kab=.0035, kal=.007, dis=lambda o: V(o.x, o.y, 0))
    for t in (46, 72): p = [Y(.560, t, h) + V(0, 0, q) for h, q in ((.030, -.008), (.030, -.018), (.032, -.036))]; L.serit(p, [B.dis(.56, t)] * 3, .012, .004, {'Pelvis': .8, 'L Thigh': .2}, DERI_K, uc=.006)
    g.kat(L); g.kat(L.ayna()); return B, g

def bas_(B, g, L, kadin, z):
    """Baş. Kadın (kâğıttaki): sağdan ayrılıp sola inen yatık perçem, sivri favori, ince çene, dolgun dudak. Erkek: alından geriye taranmış kısa saç, geniş çene, kısa sakal"""
    TEN, SAC, SAC_A, SAC_K = ('#dfa988' if kadin else '#d39a75'), '#c79f52', '#dfbd72', '#9a7437'; esk = B.kafa; ACI = lambda t: (t + 180) % 360 - 180
    def kafa(u, t, s=0.0):                                                  # yüzün biçimi: kaş arası dolgun (kütüphanede çukur bir şerit kalıyor); kadında sivrilen, erkekte köşeli çene
        p = esk(u, t, s); a = abs(ACI(t)); y = p.y - .0032 * max(0, 1 - a / 14) * max(0, 1 - abs(u - .545) / .055); al = 1 - yum(u / .34); zz = p.z + (.008 if kadin else .006) * yum((a - 8) / 62) * (1 - yum(u / .22))
        return V(p.x * (1 - .21 * al), y + .005 * (1 - yum(u / .25)) * max(0, -y) / .06, zz) if kadin else V(p.x * (1 + .10 * (1 - yum((u - .10) / .26))), y - .0025 * (1 - yum(u / .16)) * max(0, -y) / .06, zz)
    B.kafa = kafa
    g.kat(yuz_(B, TEN, '#c47a69' if kadin else karis(TEN, '#8e3b34', .38), yari=15 if kadin else 13.5, dolgun=.55 if kadin else .35, burun=.80 if kadin else 1.0, kes=.78))
    L.kat(gozler(B, iris='#3f74ad', kas='#74512c' if kadin else '#94703a', kizgin=.30 if kadin else .55, acik=1.10 if kadin else .96, kas_ince=.66 if kadin else 1.05)); L.kat(kulak(B, TEN))
    ON = [(-76, .49), (-62, .60), (-50, .755), (-38, .845), (-20, .835), (0, .805), (20, .765), (38, .715), (54, .640), (66, .53), (76, .48)] if kadin else [(-74, .475), (-64, .56), (-54, .745), (-40, .805), (-20, .790), (0, .780), (20, .790), (40, .805), (54, .745), (64, .56), (74, .475)]
    def cizgi(t): a = abs(t); return ara(ON, t)[0] if a < 80 else kar(.48, .615, yum((a - 80) / 5)) if a < 104 else kar(.615, .20 if kadin else .30, yum((a - 104) / (34 if kadin else 26)))
    kal, tepe = (.0095, .013) if kadin else (.0085, .012)
    def yer(u, t):                                                          # saç kabuğunun yüzeyi: hacim yana değil yukarı; erkekte yanlar kısa, alnın üstü kabarık
        t = ACI(t); c = cizgi(t); s = sik((u - c) / (.985 - c)); on = 0 if kadin else yum((u - .77) / .13) * max(0, math.cos(t * D)); k = kal if kadin else kal * kar(.55, 1, yum((u - .66) / .14))
        return B.kafa(u, t, .0012 + k * (.12 + .88 * yum(s / .3))) + V(0, -.005 * on, tepe * yum((u - .66) / .30) + .009 * on)
    A = [360 * j / 20 for j in range(20)]; SR = (0, .10, .26, .46, .66, .84, 1); g.kabuk([[yer(kar(cizgi(ACI(t)), .975, s), t) if i else B.kafa(cizgi(ACI(t)) - .004, t, -.001) for t in A] for i, s in enumerate((0,) + SR)], {'Head': 1}, lambda i, j: karis(SAC_K, SAC, .15 + .7 * yum(i / 4)), ust=(yer(.999, 0) + yer(.999, 180)) / 2)
    ENSE = [(.95, 125, .575, 86, .042, 0), (.94, 140, .60, 102, .044, 0), (.93, 155, .50, 122, .046, 0), (.95, -120, .60, -100, .044, 0), (.94, -150, .50, -122, .046, 0), (.96, 175, .52, 146, .048, 0), (.97, 180, .50, 172, .050, 0), (.96, -170, .52, -150, .048, 0)]
    if kadin:                                                               # ayrım sağda (te -42): perçemler alnı çapraz geçip sol şakağa iner; sağ yan ayrımdan kulağa
        S = [(.875, -40, .772, 5, .032, .10), (.900, -43, .712, 25, .038, .11), (.925, -47, .660, 42, .044, .11), (.945, -54, .610, 55, .046, .10), (.965, -78, .575, 66, .046, .07), (.955, 105, .485, 75, .038, 0),
             (.890, -44, .690, -56, .034, 0), (.905, -56, .490, -73, .034, 0), (.93, -72, .565, -84, .040, 0)] + ENSE + [(.62, 158, .30, 160, .044, 0), (.62, -158, .30, -160, .044, 0), (.62, 180, .27, 180, .046, 0)]
    else:                                                                   # alından tepeye ve hafif sola taranmış; yanlar kısa, geriye yatık
        S = [(.795, -43, .90, -150, .040, .04), (.775, -26, .93, -176, .048, .06), (.782, -9, .93, 162, .042, .06), (.765, 8, .92, 146, .052, .06), (.785, 26, .90, 130, .042, .05), (.790, 43, .86, 112, .044, .04),
             (.80, -57, .61, -106, .042, 0), (.80, 57, .61, 106, .042, 0), (.70, -60, .49, -74, .030, 0), (.70, 60, .49, 74, .030, 0)] + ENSE[2:3] + ENSE[4:] + [(.62, 158, .36, 156, .044, 0), (.62, -158, .36, -156, .044, 0), (.62, 180, .34, 180, .048, 0)]
    for i, (u0, t0, u1, t1, en, e) in enumerate(S):
        percem(g, B, yer, u0, t0, u1, t1, en, z.uniform(.0050, .0075) if kadin else z.uniform(.0045, .0085) if i < 6 else .0032, karis(SAC, SAC_A, z.uniform(0, 1)), egri=e, kat=.0030 * (i % 2) if kadin or i < 6 else 0, kok=not kadin and i < 10)
    if not kadin: g.kat(sakal_kisa(B, TEN, karis(TEN, '#94692f', .66)))

def omuz_(B, L, ko):
    """Omuz (sol): iri kubbe, boyna yükselen kanat, önde altın düğme, altında üç kat kol levhası"""
    w, wk = {'L UpperArm': 1}, {'L Clavicle': 1}; A = B.omuz; C = A + V(.010, -.002, -.036) * ko; e = 2 * D; up, ex, ey = V(math.sin(e), 0, math.cos(e)), V(math.cos(e), 0, -math.sin(e)), V(0, 1, 0); n = 14
    hal = lambda s, h: [C + up * h * ko + (ex * .073 * math.cos(2 * math.pi * j / n) + ey * .067 * math.sin(2 * math.pi * j / n)) * s * ko for j in range(n)]; ic = lambda j: abs(j + .5 - n / 2) < 2.6
    H = [hal(math.sin(p * D) ** .94, .074 * math.cos(p * D)) for p in (17, 38, 60, 80)] + [hal(1.0, .0), hal(1.075, .001), hal(1.12, -.018), hal(1.0, -.016)]
    L.kabuk(H[::-1], w, lambda i, j: None if ic(j) and i < 3 else (ALTIN_K, ALTIN, ALTIN_K, CELIK_K, CELIK, CELIK, CELIK)[i], 'metal', ust=C + up * .0750 * ko)
    # kanat: kubbenin boyun yanında, önden arkaya yarım çember; tepesi en yüksek
    W = A + V(-.036, -.004, -.024) * ko; F = [-104 + 208 * i / 12 for i in range(13)]; H = []
    for f in F:
        s, c = math.sin(f * D), math.cos(f * D); k = 1.10 + .80 * max(0, math.cos(f * D * .86)) ** 1.3; p = lambda k, x: W + V(x + (k - 1) * .034, s * .068 * (1 + (k - 1) * .42), c * .052 * k) * ko
        H.append([p(.80, -.004), p(k - .16, -.004), p(k - .14, -.006), p(k, -.005), p(k, .003), p(k - .14, .004), p(k - .16, .002), p(.80, .002)])
    yama(L, H, wk, lambda i, j: (ALTIN_K, ALTIN_K, ALTIN_A, ALTIN_A, ALTIN_A, ALTIN_K, ALTIN)[j], 'metal', dis=[W + V(0, 0, .055)] * 13)
    o = W + V(.004, -.074, -.006) * ko; disk(L, o, V(.10, -1, .12), [(.0225 * ko, -.012), (.0225 * ko, .004), (.0175 * ko, .0065), (.0155 * ko, .0040), (.0070 * ko, .0085), (0, .0100)], 10, wk, lambda i, j: (ALTIN_K, ALTIN_A, ALTIN_K, ALTIN, ALTIN_A, ALTIN_A)[i])
    # kol levhaları
    T = [-205 + 250 * j / 9 for j in range(10)]; uc = lambda t: .035 * max(0, 1 - abs(t + 80) / 60)
    for i, (t0, t1, s0, s1) in enumerate(((.38, .56, .003, .0100), (.52, .70, .0085, .0125), (.66, .84, .0085, .0120))):
        L.kat(sargi(B, 'kol', [(t0, s0), (lambda a: t1 - .045 + uc(a), s1), (lambda a: t1 + uc(a), s1 + .0015), (lambda a: t1 + uc(a), .003)], T, w, lambda i2, j: (CELIK, ALTIN, ALTIN_K)[i2]))

def kol_(B, L):
    """Kol (sol): koyu deri iç kol, dirseklik, kolluk, eldiven konçu, üstü çelik altı deri el"""
    L.kat(sargi(B, 'kol', [(t, k) for t, k in ((.06, -.012), (.34, .001), (.58, .003), (.80, .004), (.92, .0035), (1.0, .0045), (1.08, .0035), (1.20, .004), (1.36, .002))], [360 * j / 8 for j in range(8)], lambda i, j, p: B.wk((.06, .34, .58, .80, .92, 1.0, 1.08, 1.20, 1.36)[i]) if i else {'L UpperArm': 1}, lambda i, j: ton(IC, 1.0 + .22 * (i % 2)), 'mat', kapali=True)); T = [360 * j / 10 for j in range(10)]; dis = lambda t: max(0, math.cos((t + 118) * D)); FW = {'L Forearm': 1}
    b, s = (lambda t: .075 + .085 * dis(t) ** 1.5), (lambda t: .0105 + .006 * dis(t)); y = lambda k: (lambda t: 1.0 + b(t) * k)
    L.kat(sargi(B, 'kol', [(y(-1), lambda t: .002 + .0105 * dis(t)), (y(-1), s), (y(-.60), s), (y(0), lambda t: .0115 + .0165 * dis(t) ** 2), (y(.60), s), (y(1), s), (y(1), .002)], T, {'L UpperArm': .4, 'L Forearm': .6}, lambda i, j: (ALTIN_K, ALTIN, CELIK_A, CELIK, ALTIN, ALTIN_K)[i], kapali=True))
    ust = lambda k: (lambda t: 1.255 + k - .075 * max(0, math.cos((t + 80) * D)))
    L.kat(sargi(B, 'kol', [(ust(0), .003), (ust(0), .0150), (ust(.075), .0130), (1.52, .0080), (1.70, .0070), (1.70, .0100), (1.765, .0100), (1.765, .003)], T, FW, lambda i, j: (ALTIN_K, ALTIN, CELIK_A if j in (7, 8) else CELIK, CELIK, ALTIN_K, ALTIN, ALTIN_K)[i], kapali=True))
    L.kat(sargi(B, 'kol', [(1.80, .003), (1.80, .0165), (1.865, .0140), (2.02, .0070), (2.06, .0020)], T, {'L Forearm': .45, 'L Hand': .55}, lambda i, j: (ALTIN_K, ALTIN, CELIK, CELIK_K)[i], kapali=True))
    L.kat(boya(el(B, DERI_K, buyuk=1.24, kivrik=26), lambda n, o, r, m: (CELIK if n.dot(-B.elA) > .55 else CELIK_K, 'metal') if n.dot(-B.elA) > .05 or n.dot(B.elF) > .75 else (r, m)))

def bacak_(B, L):
    """Bacak (sol): uyluk zırhı, koyu diz içi, kat kat dizlik, sırtlı baldır zırhı, demir ayakkabı"""
    T = [360 * j / 10 for j in range(10)]; ic = lambda s: (lambda t: s * (1 - .75 * max(0, math.sin(t * D)))); ark = lambda t0, k: (lambda t: t0 + k * max(0, -math.cos(t * D)) ** .7); wt = lambda i, j, p: {'Pelvis': .4, 'L Thigh': .6} if i == 0 else {'L Thigh': 1}
    L.kat(sargi(B, 'bacak', [(-.02, ic(.006)), (.22, ic(.010)), (.52, ic(.011)), (ark(.80, .075), .0095), (ark(.80, .075), .001)], T, wt, lambda i, j: (CELIK_K, CELIK, CELIK, CELIK_K)[i] if j not in (0, 9) or i == 3 else CELIK_A, kapali=True))
    L.kat(bacak_kumas(B, .72, 1.30, .004, lambda s, j: ('#8a6a54', '#6e513f')[int(s * 6) % 2], satir=6, n=8, kirisik=.0012))
    T = [-138, -104, -74, -46, -22, 0, 22, 46, 76, 112]; siv = lambda t: max(0, 1 - abs(t) / 75); on = lambda t: max(0, math.cos(t * D)); u = lambda k: (lambda t: .845 - .095 * siv(t) + k); a = lambda k: (lambda t: 1.115 + .085 * siv(t) + k)
    L.kat(sargi(B, 'bacak', [(u(0), .002), (u(0), .0165), (u(.055), .0165), (.945, lambda t: .013 + .007 * on(t)), (1.02, lambda t: .013 + .018 * on(t) ** 2), (a(-.055), lambda t: .013 + .005 * on(t)), (a(0), .0165), (a(0), .004)], T, {'L Thigh': .5, 'L Calf': .5},
                lambda i, j: (ALTIN_K, ALTIN, CELIK, CELIK_A, CELIK, ALTIN, ALTIN_K)[i]))
    L.kat(sargi(B, 'bacak', [(1.10, .0085), (a(.090), .0135), (a(.145), .0145), (a(.145), .004)], T, {'L Calf': 1}, lambda i, j: (CELIK_K, ALTIN, ALTIN_K)[i]))
    o = B.bacak(1.0, .0150, 1, -92)[0]; disk(L, o, V(1, -.12, .05), [(.0300, -.010), (.0300, .001), (.0240, .0035), (.0220, .0015), (0, .0075)], 8, {'L Thigh': .5, 'L Calf': .5}, lambda i, j: (ALTIN_K, ALTIN, ALTIN_K, CELIK, CELIK)[i], bas=22.5)
    T = [360 * j / 10 for j in range(10)]; sirt = lambda s: (lambda t: s + (.0045 if t == 0 else 0)); kon = lambda k: (lambda t: 1.895 - .040 * math.cos(t * D) + k)
    L.kat(sargi(B, 'bacak', [(ark(1.16, -.055), .0075), (1.36, sirt(.0085)), (1.62, sirt(.0085)), (kon(0), sirt(.0085)), (kon(0), .0125), (kon(.050), .0155), (kon(.050), .004)], T, {'L Calf': 1}, lambda i, j: (ALTIN_K, ALTIN, ALTIN_K)[i - 3] if i > 2 else CELIK_A if j == 9 else CELIK_K if j in (2, 3, 4) else CELIK, kapali=True))
    L.kat(sargi(B, 'bacak', [(1.80, .001), (1.95, .0035), (2.06, .004)], [360 * j / 8 for j in range(8)], lambda i, j, p: {'L Calf': 1} if i == 0 else {'L Calf': .4, 'L Foot': .6} if i == 1 else {'L Foot': 1}, DERI, 'mat', kapali=True))
    # demir ayakkabı: üst üste binen dört levha, sivri burun; topuğu ve tabanı deri
    H, R = [], []; w = lambda i, j, p: {'L Toe0': yum((-p.y - .045) / .03), 'L Foot': 1 - yum((-p.y - .045) / .03)}
    for y, e, q, dx, r in ((.053, .0190, .056, -.001, CELIK), (.036, .0280, .079, 0, CELIK_K), (.004, .0290, .076, .001, None), (.004, .0310, .080, .001, CELIK), (-.022, .0310, .064, .003, None), (-.022, .0330, .067, .003, CELIK), (-.048, .0335, .050, .004, None), (-.048, .0350, .0525, .004, CELIK_A), (-.088, .0285, .034, .005, CELIK), (-.118, .009, .020, .004, None)):
        c = .072 + dx; H.append([V(c + e * a, y, b) for a, b in ((-1, .010), (-.95, q * .55), (-.52, q * .93), (0, q * 1.06), (.52, q * .93), (.95, q * .55), (1, .010))]); R.append(r)
    g = Ag(); yama(g, H, w, lambda i, j: (R[i], 'mat' if R[i] == DERI_K else 'metal') if R[i] else (CELIK_K, 'metal'), dis=lambda o: V(o.x - .074, 0, o.z)); o = V(.071, .0570, .026); [g.dis([g.nokta(p, {'L Foot': 1}) for p in (H[0][i], H[0][i + 1], o)], CELIK if 1 < i < 4 else CELIK_K, 'metal', merkez=(.072, 0, .02)) for i in range(6)]; g.dis([g.nokta(p, {'L Toe0': 1}) for p in H[-1]], CELIK, 'metal', merkez=(.072, 0, .02))
    g.kabuk([[V(.072 + h[3].x - .072 + (e + .002) * a, h[0].y + dy, b) for a, b in ((-1, .011), (1, .011), (1, 0), (-1, 0))] for h, e, dy in ((H[0], .019, .006), (H[1], .0275, 0), (H[3], .031, 0), (H[7], .035, 0), (H[8], .0285, 0), (H[9], .009, -.002))], w, DERI_K, alt=True, ust=True); L.kat(g)
