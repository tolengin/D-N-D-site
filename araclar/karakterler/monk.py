# -*- coding: utf-8 -*-
"""Monk (insan). Kâğıt: gorseller/3d karakterler/monk-human-woman.jpg. yap(): erkek (yanlar kazınmış, tepe topuz), yap(kadin=True): kâğıttaki kadın (kazınmış saç).
Kıyafet ikisinde aynı. Kâğıtta açık olan göğüs üçgeni ve kollar koyu içlikle, ayağın üstü sargıyla kapandı."""
import math, random
from mathutils import Matrix, Vector
from beden import *

SILAH = {'R Tut': 'sopa'}
TURUNCU, TURUNCU_K, YAKA, KUSAK, SALVAR, ICLIK, SARGI, IP, TABAN = '#d4822b', '#a9581d', '#6d4f38', '#5c4231', '#66503f', '#4b3a32', '#c0ab85', '#b98f58', '#5a3d2a'
KABAK, KAYIS, BONCUK = '#b88544', '#5b3524', '#6a3a28'
aci = lambda t: (t + 180) % 360 - 180
cizgi_ = lambda *n: (lambda x: ara([(a, b) for a, b in n], x)[0])      # noktalardan geçen yumuşak eğri

# ───────── Yardımcılar (hepsi SOL taraf) ─────────
def sargi(B, uzuv, t0, t1, kat, sis, kal, renk, n=8, egim=.34, faz=0.0):
    """Kola / bacağa dolanan bez: üst üste binen, eğimi değişen bantlar. kal: bant kenarının kalınlığı; basamak yüzü koyu (sargı çizgisi)"""
    f, W = (B.kol, B.wk) if uzuv == 'kol' else (B.bacak, B.wb); d = (t1 - t0) / kat; g = Ag(); H, TT = [], []
    sinir = [[t0 + d * k + (egim * d * math.cos(2 * math.pi * j / n + faz + k * 2.5) if 0 < k < kat else 0) for j in range(n)] for k in range(kat + 1)]
    for k in range(kat):
        for T, s in ((sinir[k], sis + kal), (sinir[k + 1], sis)): H.append([f(T[j], s, n)[j] for j in range(n)]); TT.append(T)
    H.append([f(t1, -.004, n)[j] for j in range(n)]); TT.append(sinir[-1])
    g.kabuk(H, lambda i, j, p: W(TT[i][j]), lambda i, j: ton(renk, .58) if i % 2 else ton(renk, (1.0, .92, 1.08)[(i // 2) % 3])); return g

def ip(g, yol, r, w, renk=IP, on=(0, -1, 0), alt=True, ust=True, bur=32):
    """Bükülmüş ip: her halkada biraz dönen dört köşe kesit; açık koyu yüzler ip boyunca kendiliğinden sarmal olur. bur: halka başına dönüş (derece)"""
    g.kabuk([halka(p, yon(yol, i), r, r, 4, on, bas=bur * i) for i, p in enumerate(yol)], w, lambda i, j: ton(renk, 1.10) if j % 2 else ton(renk, .74), alt=alt, ust=ust)

def ciftkat(g, H, kal, w, renk, ic):
    """İki katlı kumaş (açık yüzey): içi dışından kal kadar içeride (üst üste binen yüzler gölgede kumlanır), alt kenarı kapalı"""
    a, b, c = Ag(), Ag(), Ag(); n = len(H[0]); a.kabuk(H, w, renk, kapali=False); o = sum((p for h in H for p in h), V(0, 0, 0)) / (n * len(H)); I = []
    for i, h in enumerate(H):
        I.append([])
        for j, p in enumerate(h): u = (h[min(j + 1, n - 1)] - h[max(j - 1, 0)]).cross(H[min(i + 1, len(H) - 1)][j] - H[max(i - 1, 0)][j]).normalized(); I[-1].append(p - u * kal * (1 if u.dot(V(p.x, p.y - .004, 0)) > 0 else -1) * (.3 if i == 0 else 1))
    b.kabuk(I, w, ic, kapali=False); b.f = [(q[::-1], r, m) for q, r, m in b.f]; x = [c.nokta(p, w(len(H) - 1, j, p)) for j, p in enumerate(H[-1])]; y = [c.nokta(p, w(len(H) - 1, j, H[-1][j])) for j, p in enumerate(I[-1])]
    for j in range(n - 1): c.dis([x[j], x[j + 1], y[j + 1], y[j]], ton(ic, 1.15), merkez=(0, 0, 9))
    g.kat(a).kat(b).kat(c)

YT = (0, 4.5, 10, 16.5, 24, 32, 42, 54, 69, 86, 107, 130, 155, 180); YT = YT + tuple(360 - t for t in YT[-2:0:-1])      # başın sütunları: önde sık (burun, göz), arkada seyrek
def yuz_bicimi(B):
    """B.kafa'nın yerine geçen baş: burun sırtı, kanatları, göz çukuru, elmacık, avurt, çene. Göz, kaş, saç, kulak kendiliğinden uyar"""
    k = B.kadin; en = cizgi_((0, .80), (.10, .83), (.22, .865), (.36, .91), (.48, .935), (1, .95)) if k else cizgi_((0, .98), (.06, .99), (.15, .985), (.26, .955), (.42, .950), (1, .97))
    burun = cizgi_((.330, 0), (.345, .014), (.362, .102), (.390, .112), (.43, .088), (.475, .060), (.515, .042), (.555, .024), (.60, 0)); G = lambda u, a, u0, a0, su, sa: math.exp(-((u - u0) / su) ** 2 - ((a - a0) / sa) ** 2)
    #        u     açı    boy   en   erkek  kadın   (dışarı +, içeri -; baş boyunun payı)
    BIC = ((.435, 47, .060, 15, .026, .026), (.290, 52, .075, 17, -.026, -.020), (.522, 22, .042, 11, -.030, -.026), (.535, 11, .035, 5, -.020, -.014), (.602, 21, .034, 17, .024, .008), (.600, 63, .070, 14, -.014, -.012),
           (.060, 0, .045, 13, .030, .022), (.155, 0, .028, 15, -.014, -.010), (.235, 0, .070, 21, .018, .020), (.185, 74, .060, 15, .014, -.006), (.374, 9.5, .018, 3.2, .024, .018))
    def kafa(u, te, sis=0.0):
        te = aci(te); x, f, b = ara(KAFA, u); x *= en(u); f *= .975 if k else 1; a = abs(te); c, q = math.cos(te * D), math.sin(te * D); X = x * math.copysign(abs(q) ** .92, q); Y = f * abs(c) ** .74 if c > 0 else -b * abs(c) ** .92
        n = V(X, -Y, 0); n = n.normalized() if n.length > 1e-6 else V(0, -1, 0); r = sum(z[4 + k] * G(u, a, *z[:4]) for z in BIC) if a < 125 else 0; X += n.x * r; Y -= n.y * r
        ao = kar(11, 8, yum((u - .39) / .10)); Y += burun(u) * (.86 if k else 1) * (1 - sik((a - 3) / (ao - 3))) if .33 < u < .60 else 0
        return B.cene + V(X, -Y, u) * B.KB + V(n.x, n.y, (u - .5) * (1.4 if u > .7 else .3)).normalized() * sis
    B.kafa = kafa

def yuzlu_bas(B, ten, dudak, alin, golge):
    """Baş ve boyun: yüzün düzlemleri hafif ton farkıyla okunur; ağız kapalı ve hacimli. alin: saç çizgisi (üstü çizilmez), golge: kirli sakal rengi"""
    g = Ag(); U = [.0, .045, .095, .15, .20, .25, .30, .343, .362, .392, .43, .475, .515, .555, .60, .66, .73, .80]; T = YT; w = {'Head': 1}; n = len(T)
    def r(i, j):
        a0, a1 = abs(aci(T[j])), abs(aci(T[(j + 1) % n])); u, a = (U[i] + U[i + 1]) / 2, (a0 + a1) / 2
        if U[i] > max(alin(a0), alin(a1)) + .012: return None
        if i == 0: return ton(ten, .90)
        if .343 < u < .362 and a < 10: return ton(ten, .78)
        G = lambda u0, a0, su, sa: math.exp(-((u - u0) / su) ** 2 - ((a - a0) / sa) ** 2); c = karis(ten, '#b4483a', (.15 if B.kadin else .09) * G(.415, 43, .06, 18)); c = karis(c, '#7d4334', .15 * G(.52, 22, .035, 15) + .08 * G(.45, 8, .06, 3))
        return c if B.kadin else karis(c, golge, .10 * yum((.36 - u) / .14) * yum((100 - a) / 40))
    g.kabuk([[B.kafa(u, t) for t in T] for u in U], w, r, alt=B.cene + V(0, .012, -.002))
    #         u      dışarı  kenarda u'nun yaklaştığı çizgi: .234
    L = ((.178, -.0006), (.200, .0036), (.2265, .0042), (.2325, .0026), (.2370, .0038), (.256, .0032), (.276, -.0006)) if B.kadin else ((.186, -.0006), (.205, .0024), (.2275, .0030), (.2325, .0021), (.2365, .0028), (.252, .0022), (.268, -.0006))
    H = [[B.kafa(kar(u, .234, (abs(t) / 17) ** 2), t * (1.02 if B.kadin else 1.02) * (.95 if i in (2, 3) else 1), kar(s, -.0004, (abs(t) / 17) ** 2)) for t in (-17, -11, -5, 0, 5, 11, 17)] for i, (u, s) in enumerate(L)]
    g.kabuk(H, w, lambda i, j: (karis(ten, dudak, .25), dudak, ton(dudak, .55), ton(dudak, .62), ton(dudak, .88), karis(ten, dudak, .3))[i], kapali=False)
    g.kabuk([B.kesit(q, 0, 12, us=1) for q in (.846, .870, .888)], lambda i, j, p: {'Neck': 1} if i < 1 else {'Neck': .5, 'Head': .5}, ton(ten, .9)); return g

def bakis(B, ten, iris, kas, acik=1.0, kalin=1.0, ince=0.0):
    """Sakin göz: badem biçimli, hafif bombeli ak, üstü kapakla kesilen iri iris, kapak kıvrımı, dışa çekik kirpik, düz kaş. kalin: kaş, ince: kaşın kavsi ve kirpik kuyruğu"""
    g = Ag(); w = {'Head': 1}; P = B.kafa; m, h = .506, .031 * acik; yz = lambda L, k, r: g.dis([g.nokta(P(u, t, k), w) for u, t in L], r)
    ust = lambda t: m + h * .92 * math.sin(math.pi * sik((t - 11) / 24)) ** .7 + .010 * (t - 22) / 24; alt = lambda t: m - h * .70 * math.sin(math.pi * sik((t - 11) / 24)) ** .8 + .010 * (t - 22) / 24
    T = (11, 15.5, 20, 25.5, 30.5, 35); A, Y = ([g.nokta(P(f(t), t, .0010 + .0010 * math.sin(math.pi * (t - 11) / 24)), w) for t in T] for f in (alt, ust)); [g.dis([A[i], A[i + 1], Y[i + 1], Y[i]], '#e6ddcf') for i in range(5)]
    c = 23; yz([(ust(c - 3.5) - .001, c - 3.5), (ust(c + 3.5) - .001, c + 3.5), (m + .002, c + 6.4), (m - h * .52, c + 4), (m - h * .74, c), (m - h * .52, c - 4), (m + .002, c - 6.4)], .0027, iris)
    yz([(m + h * .62, c - 2.4), (m + h * .62, c + 2.4), (m + h * .05, c + 3.2), (m - h * .36, c), (m + h * .05, c - 3.2)], .0033, '#100c0e'); yz([(m + h * .62, c - 3.6), (m + h * .62, c - 1.4), (m + h * .16, c - 2.5)], .0038, '#ffffff')
    K = [(t, (.003, .008, .012, .013, .012, .004)[i]) for i, t in enumerate(T)] + [(39 + 3 * ince, .002)]; us_ = lambda t: ust(t) if t < 36 else m + .012 + .010 * ince
    a, b, e = ([g.nokta(P(us_(t) + (q * k + o if t < 36 else min(q, 1) * k), t, s if t < 36 else .0035), w) for t, k in K] for q, o, s in ((0, -.001, .0034), (1, 0, .0036), (1.9, .006, .0010)))
    for i in range(len(K) - 1): g.dis([a[i], a[i + 1], b[i + 1], b[i]], '#2a1c18'); g.dis([b[i], b[i + 1], e[i + 1], e[i]], karis(ten, '#6b3527', .30))
    L = [(.584 + .012 * ince, 8.5, .013), (.600 + .010 * ince, 19, .016), (.607 + .007 * ince, 30, .013), (.590 + .006 * ince, 41, .003)]; g.kabuk([[P(u - e * kalin, t, .0004), P(u - e * kalin * .7, t, .0046), P(u + e * kalin * .7, t, .0046), P(u + e * kalin, t, .0004)] for u, t, e in L], w, kas, alt=True, ust=True); return g

def kazinmis(B, renk, cizgi, kalin=.0034, S=(0, .07, .19, .45, .66, .80, .91, 1), son=lambda a: .978):
    """Dibinden kazınmış saç: başın sütunlarını izleyen ince kabuk. son(açı): bittiği u (tepede başka saç varsa oraya kadar)"""
    g = Ag(); T = YT; n = len(T); al = [cizgi(abs(aci(t))) for t in T]; so = [son(abs(aci(t))) for t in T]; H = [[B.kafa(kar(al[j], max(so[j], al[j] + .001), s), t, kalin * max((.30, .72, 1)[min(i, 2)], .8 if abs(aci(t)) > 100 else 0)) for j, t in enumerate(T)] for i, s in enumerate(S)]
    g.kabuk(H, {'Head': 1}, lambda i, j: renk((S[i] + S[i + 1]) / 2) if max(so[j] - al[j], so[(j + 1) % n] - al[(j + 1) % n]) > .012 else None, ust=((B.kafa(1.0, 0) + B.kafa(1.0, 180)) * .5 + V(0, 0, kalin * .8)) if so[0] > .95 else False); return g

def toplanmis(B, cizgi, c, renk, n=24, S=(0, .06, .18, .36, .56, .76, .95)):
    """Geriye taranıp c noktasında toplanmış saç: her sütun saç çizgisinden c'ye başın üstünden gider; dipte kalınlığı sıfır, sırtlar ve oluklar düğümde birleşir"""
    g = Ag(); m = B.cene + V(0, 0, .55 * B.KB); T = [360 * j / n for j in range(n)]; e1 = (c - m).normalized(); H = [[] for _ in S]
    def yer(y, sis):      # y yönünde başın yüzeyi
        t = math.degrees(math.atan2(y.x, -y.y)); ye = lambda p: (p.z - m.z) / max(1e-6, math.hypot(p.x - m.x, p.y - m.y)); hd = y.z / max(1e-6, math.hypot(y.x, y.y)); a, b = .40, 1.0
        for _ in range(18): o = (a + b) / 2; a, b = (o, b) if ye(B.kafa(o, t)) < hd else (a, o)
        p = B.kafa(b, t, sis); q = min(1, ye(B.kafa(1, t)) / max(hd, 1e-6)); return V(m.x + (p.x - m.x) * q, m.y + (p.y - m.y) * q, p.z)
    for j, t in enumerate(T):
        e0 = (B.kafa(cizgi(abs(aci(t))), t) - m).normalized(); on = (1 + math.cos(t * D)) / 2; sirt = 1 if j % 2 else -1
        for i, s in enumerate(S): H[i].append(yer(e0.slerp(e1, s), .0012 + .0022 * (on < .75) if i == 0 else kar(.0062, .0120, on) * math.sin(math.pi * kar(.05, .86, s)) ** .8 + .0014 * sirt))
    g.kabuk(H, {'Head': 1}, lambda i, j: renk(i, j)); return g

def sandal(B, ten, bez, k=1.0):
    """Sargılı ayak, açık parmaklar, ip sandalet"""
    g = Ag(); x0 = .073; w = lambda i, j, p: {'L Toe0': yum((-p.y - .045) / .03), 'L Foot': 1 - yum((-p.y - .045) / .03)}; W = lambda p: w(0, 0, p)
    #      y      yarı en  üst z  x kayması
    TAB = [(.043, .014, .044, -.001), (.033, .0215, .064, 0), (.012, .0235, .074, .001), (-.018, .0250, .060, .002), (-.048, .0280, .041, .004), (-.076, .0275, .027, .004)]
    PR = [(-1, 0), (-.95, .55), (-.5, .95), (0, 1.04), (.5, .95), (.95, .55), (1, 0)]
    def ust(y, a, s=0.0):
        e, z, dx = ara([(-q[0],) + q[1:] for q in TAB], -y); b = ara([(p, h) for p, h in PR], a)[0]; return V(x0 + dx + (e * k + s) * a, y, .010 + (z * (.94 + .06 * k) - .010) * b + s * (b > .3))
    g.kabuk([[ust(q[0], a) for a, _ in PR] for q in TAB], w, lambda i, j: ten if i == 4 else ton(bez, (1, .90, 1.05, .94)[i]), kapali=False)
    g.dis([g.nokta(ust(TAB[0][0], a), {'L Foot': 1}) for a, _ in PR], bez, merkez=(x0, -.03, .02)); g.dis([g.nokta(ust(TAB[-1][0], a), W(ust(TAB[-1][0], a))) for a, _ in PR], ton(ten, .8), merkez=(x0, -.03, .02))
    for dx, r, y1 in ((-.0185, .0092, .031), (-.0050, .0066, .033), (.0062, .0062, .029), (.0162, .0058, .023), (.0252, .0052, .015)):      # parmaklar
        c = V(x0 + .004 + dx * k, -.070, .010 + r * .95); g.boru([c + V(0, 0, .003), c + V(0, -y1 * .62, .001), c + V(0, -y1, -.002)], [(r, r * 1.05), (r * .98, r), (r * .6, r * .6)], 5, {'L Toe0': 1}, ten, on=(0, 0, 1), alt=False)
    # taban: ayaktan biraz geniş, köşesiz
    T = []
    for y, a, b in ((.052, -.013, .012), (.044, -.022, .021), (.012, -.0285, .0275), (-.030, -.0300, .0320), (-.066, -.0290, .0370), (-.092, -.0270, .0350), (-.108, -.0190, .0220)): T.append([V(x0 + .002 + a * k, y, .011), V(x0 + .002 + b * k, y, .011), V(x0 + .002 + b * k, y, 0), V(x0 + .002 + a * k, y, 0)])
    g.kabuk(T, w, lambda i, j: ton(TABAN, 1.25) if j == 0 else TABAN, alt=True, ust=True)
    # ipler: parmak arasından iki yana, ayağın üstünden çapraz, topuktan
    u = lambda y, a, s=.0024: ust(y, a, s)
    for yol in ([V(x0 - .0085 * k, -.079, .014), u(-.066, -.32), u(-.050, -.80), u(-.034, -1.02)], [V(x0 - .0085 * k, -.079, .014), u(-.064, .10), u(-.048, .70), u(-.030, 1.02)], [u(-.034, -1.02), u(-.020, -.7), u(-.008, 0), u(.002, .7), u(.016, 1.02)], [u(.016, -1.02), u(.002, -.7), u(-.010, 0), u(-.018, .7), u(-.030, 1.02)]):
        g.kabuk([halka(p, yon(yol, i), .0036, .0030, 4, on=(0, 0, 1) if 0 < i < len(yol) - 1 else (0, -.3, 1)) for i, p in enumerate(yol)], w, lambda i, j: ton(IP, .92 if i % 2 else 1.08))
    return g

def yap(kadin=False):
    B = Beden(kadin=kadin, omuz=.99 if kadin else 1.02, kol=1.04, bacak=1.02, en=.98); g, L = Ag(), Ag(); z = random.Random(11); TEN = '#dda582' if kadin else '#cf9670'; SAC = '#5d5049' if kadin else '#2f2622'
    # ── Baş: kadında kazınmış saç (kâğıttaki), erkekte yanlar kazınmış, tepe geriye toplanmış topuz ──
    al = cizgi_((0, .752), (22, .772), (44, .755), (58, .62), (66, .52), (76, .50), (86, .60), (103, .60), (114, .42), (132, .24), (180, .20)); alin = lambda t: al(abs(t)); KAZIK = karis(TEN, SAC, .66)
    yuz_bicimi(B); g.kat(yuzlu_bas(B, TEN, '#b8685a' if kadin else karis(TEN, '#8e3b34', .36), alin, SAC)); L.kat(bakis(B, TEN, '#5e4632' if kadin else '#4d3b2c', '#33261f', *((1.12, .80, 1.0) if kadin else (.92, 1.30, .0)))); L.kat(kulak(B, TEN))
    if kadin: g.kat(kazinmis(B, lambda s: karis(TEN, KAZIK, .55 + .45 * yum(s / .22)), alin))
    else:
        tac = cizgi_((0, .752), (22, .772), (40, .770), (56, .800), (75, .815), (110, .800), (180, .770)); c = B.kafa(.915, 180, .004); d = V(0, .74, .67).normalized()      # tac: uzun saçın başladığı çizgi
        g.kat(kazinmis(B, lambda s: karis(TEN, SAC, kar(.50, .84, yum(s * 1.1))), alin, S=(0, .10, .36, .68, 1), son=lambda a: tac(a) + (.030 if a > 48 else 0)))
        g.kat(toplanmis(B, tac, c, lambda i, j: karis(ton(SAC, 1.10 if j % 2 else .95), KAZIK, .22 if i == 0 else 0)))
        g.boru([c + d * a for a in (-.010, .008, .009, .016, .028, .038, .043)], [(.0165, .0165), (.0150, .0150), (.0170, .0165), (.0250, .0225), (.0255, .0225), (.0160, .0145), (.0050, .005)], 8, {'Head': 1}, lambda i, j: IP if i == 0 else ton(SAC, 1.14 if (j + i // 2) % 2 else .98), alt=False)
    # ── Koyu içlik: göğüs üçgeni ve dik boyun ──
    g.kabuk([B.kesit(q, k, 14, us=1) for q, k in ((.838, .0080), (.856, .0062), (.872, .0060), (.872, .0010))], B.wg, lambda i, j: ton(ICLIK, 1.18) if i else ICLIK)
    # ── Kruvaze yelek: sütunlar yakaya koşut iner (pliler), sırtta çapraz; alt ucu kuşağın üstüne dökülür ──
    yL = cizgi_((.640, -36), (.675, -21), (.705, -11), (.735, -3), (.757, 2), (.790, 11), (.812, 23), (.830, 40), (.842, 62), (.852, 86)); yR = lambda q: -yL(q) if q > .756 else yL(q) + 5; sirt = lambda q: kar(204, 166, yum((q - .64) / .20))
    YS = cizgi_((.636, .012), (.647, .0225), (.664, .0215), (.690, .0165), (.718, .0145), (.772, .0140), (.815, .0130), (.832, .0110), (.846, .0090)); ys = lambda q, t: YS(q) * (1 - .22 * kadin * yum((.70 - q) / .04)) + .013 * math.exp(-((q - .826) / .016) ** 2) * abs(math.sin(t * D)) ** 5      # yeleğin bedenden uzaklığı
    T = [kar(-88, 88, j / 10) for j in range(11)]; g.kabuk([[B.kesit(q, kar(.0085, ys(q, t) - .0050, yum((abs(t) - 28) / 34) * yum((q - .77) / .03)), te=[t])[0] for t in T] for q in (.742, .770, .800, .815, .832, .846)], B.wg, ICLIK, kapali=False)
    nl, nr = 11, 10; HH = []
    for q in (.636, .647, .664, .690, .718, .746, .772, .795, .815, .832, .846):
        TE = [kar(yL(q), sirt(q), j / nl) for j in range(nl)] + [kar(sirt(q), 360 + yR(q), j / nr) for j in range(nr + 1)]; so = yum((.80 - q) / .08)
        HH.append([B.kesit(q, ys(q, t) + (.0042 if j % 3 == 1 else -.0012 if j % 3 == 2 else 0) * so, te=[t])[0] for j, t in enumerate(TE)])
    g.kabuk(HH, B.wg, lambda i, j: ton(TURUNCU, (.93, 1.06, .97)[j % 3] * (.94 if i < 2 else 1)), kapali=False)
    # ── Yaka bantları: sol üstte, sağ kuşağa kadar iner ──
    def bant(yon_, son, sis, r):
        Y = [(.861, 180, .010), (.861, 150, .010), (.859, 118, .010), (.855, 88, .0125), (.847, 64, .0165)] + [(q, yL(q), ys(q, yL(q)) + (.0055 if q > .80 else .0030 if q > .75 else -.0012)) for q in (.827, .808, .784, .757) + ((.728, .698, .668, .649) if son else ())] + ([(.640, yL(.640), .0125), (.630, yL(.640) - 2, .001)] if son else []); yum_ = lambda L: [L[0]] + [(L[i - 1] + L[i] * 2 + L[i + 1]) / 4 for i in range(1, len(L) - 1)] + [L[-1]]; g.serit(yum_([B.yuzey(q, t * yon_, k + sis + .0008) for q, t, k in Y]), yum_([(V(math.sin(t * yon_ * D), -math.cos(t * D), .25)).normalized().lerp(B.dis(q, t * yon_), yum((.842 - q) / .05)).normalized() for q, t, _ in Y]), [.024, .025, .026, .026, .028] + [.031] * (len(Y) - 5), .0055, B.wg, r)
    bant(-1, False, -.0015, ton(YAKA, .92)); bant(1, True, .001, YAKA)
    # ── Şalvarın üstü, geniş kuşak (üç kat) ──
    g.kabuk([B.kesit(q, k, 14) for q, k in ((.462, .000), (.500, .006), (.575, .006))], {'Pelvis': 1}, SALVAR, alt=B.kesit(.450, 0, te=[0])[0] * .5 + B.kesit(.450, 0, te=[180])[0] * .5)
    eg = lambda t, a, f: a * math.sin((t + f) * D); T = [18 * j for j in range(20)]
    g.kabuk([[B.kesit(q + eg(t, a, f), k, te=[t])[0] for t in T] for q, k, a, f in ((.562, .008, 0, 0), (.562, .0190, 0, 0), (.588, .0215, .004, 40), (.588, .0180, .004, 40), (.616, .0215, .004, 200), (.616, .0180, .004, 200), (.643, .0205, 0, 0), (.643, .010, 0, 0))], B.wg, lambda i, j: ton(KUSAK, .62) if i in (2, 4) else ton(KUSAK, (1.0, 1, 1.10, 1, .98, 1, 1.2)[i]))
    # ── Etek: önde düz panel, yanlardan arkaya inen sivri uç ──
    ue, ua = .0600, .0680; tp = lambda x: math.degrees(math.asin(sik(x / .104, -1, 1)))
    def onP(x, q, s=0.0): k = sik((.578 - q) / .316); a = B.kesit(.575, .0110, te=[tp(x)])[0].y; b = -.113 + .012 * (x / .068) ** 2; return V(x, kar(a, b, k ** .9) - s, q)
    pl = [.0, .0050, .0010, -.0015, .0035, .0005, -.0010, .0045, .0]; SO = (0, .16, .38, .62, .84, 1); H = [[onP(kar(-1, 1, j / 8) * kar(ue, ua, s), kar(.578, .262 + .004 * (j % 3), s), pl[j] * yum(s * 2.5)) for j in range(9)] for s in SO]
    ciftkat(g, H, .0035, lambda i, j, p: B.we(p, .575, .40, .80, .16), lambda i, j: ton(TURUNCU, (1.0, 1.08, .95, 1.03, .96, 1.05, .98, 1.04)[j] * (1 - .10 * SO[i])), TURUNCU_K)
    uc = cizgi_((26, .475), (44, .425), (66, .355), (88, .318), (112, .304), (146, .272), (180, .240)); n = 20; T = [kar(27, 333, j / n) for j in range(n + 1)]; T[10] = 180; ya = cizgi_((26, .024), (60, .036), (90, .046), (180, .042)); H = []
    for s in (0, .14, .34, .58, .80, 1):
        h = []
        for j, t in enumerate(T): a = abs(aci(t)); p = B.kesit(.575, .0095, te=[t])[0]; h.append(V(p.x, p.y, 0) + V(math.sin(t * D), -math.cos(t * D), 0) * (ya(a) * s ** .8 + (.0050 if j % 3 == 1 else -.002 if j % 3 == 2 else 0) * s) + V(0, 0, kar(.578, uc(a), s)))
        H.append(h)
    ciftkat(g, H, .0035, lambda i, j, p: B.we(p, .575, .40 if p.y < .02 else .34, kar(.80, .52, yum((p.y + .02) / .09)), .18), lambda i, j: ton(TURUNCU, (1.05, .94, .99)[j % 3] * (1 - .05 * i / 2)), TURUNCU_K)
    # ── İp kemer: iki tur, arkada çapraz, solda düğüm, iki püsküllü uç ──
    dt = 26; HB = lambda f: [(kar(dt, dt + 360, i / 20), kar(.604, .604, 0) + .0165 * f * math.sin(2 * math.pi * i / 20) * (1.0 if i < 11 else 1.15)) for i in range(21)]
    for f in (1, -1): ip(g, [B.yuzey(q, t, .0255 + (.002 if f > 0 else 0)) for t, q in HB(f)], .0074, B.wg, on=(0, 0, 1), alt=False, ust=False)
    c = B.yuzey(.604, dt, .032); g.kutu(c, (.030, .022, .034), {'Pelvis': .4, 'Spine': .6}, IP, don=(0, 18, dt), pah=.007); d = B.dis(.604, dt)
    y_ = V(0, 0, 1).cross(d).normalized(); ip(g, [c + y_ * a - V(0, 0, 1) * b + d * k for a, b, k in ((-.015, .012, .004), (-.006, .002, .0135), (.007, -.006, .0135), (.015, -.013, .004))], .0070, {'Pelvis': .4, 'Spine': .6}, on=tuple(d), alt=False, ust=False)
    for x0, x1, z1 in ((.034, .030, .420), (.050, .060, .488)):
        yol = [V(kar(x0, x1, k), min(onP(min(.067, kar(x0, x1, k)), q, .012).y, c.y + .004 if k < .1 else 0), q) for k, q in ((k, kar(.594, z1, k)) for k in (0, .2, .4, .6, .8, 1))]; W = lambda i, j, p: B.we(p, .575, .40, .74, .20); ip(g, yol, .0068, W); p = yol[-1]
        g.boru([p + V(0, 0, a) for a in (.004, -.004, -.010, -.014, -.036, -.044)], [.0072, .0104, .0100, .0072, .0125, .0070], 6, W, lambda i, j: ton(IP, .85) if i < 3 else ton(IP, 1.14 if j % 2 else .98))
    # ── Su kabağı (sağ arka) ve sade boncuk dizisi (sağ ön) ──
    a = -128; p0 = B.yuzey(.575, a, .020); dd = V(math.sin(a * D), -math.cos(a * D), 0); o = p0 + dd * .040 + V(0, 0, -.092); W = {'Pelvis': .55, 'Etek': .25, 'R Thigh': .20}; eks = (V(0, 0, 1) + dd * -.10).normalized()
    g.boru([o + eks * h for h in (-.026, -.021, -.008, .008, .021, .029, .037, .048, .058, .064, .066, .074)], [.010, .020, .0275, .0265, .0165, .0105, .0145, .0170, .0125, .0070, .0078, .0066], 8, W, lambda i, j: TABAN if i > 8 else ton(KABAK, kar(.88, 1.12, i / 8)))
    g.boru([o + eks * h for h in (.0245, .0285, .0325)], [.0145, .0150, .0145], 8, W, KAYIS, alt=False, ust=False)
    for s in (1, -1): y_ = dd.cross(V(0, 0, 1)) * s; g.boru([o + eks * .0285 + y_ * .013, o + eks * .060 + y_ * .021, p0 + V(0, 0, .010) + y_ * .010], [.0030] * 3, 4, W, KAYIS, on=tuple(dd), alt=False, ust=False)
    say = 15
    for k in range(say):
        f = 2 * math.pi * k / say; q = .536 + .046 * math.cos(f); t = -56 + 9.5 * math.sin(f) * (1 - .25 * math.cos(f)); p = B.kesit(.575, .0095, te=[t])[0]; p = V(p.x, p.y, 0) + V(math.sin(t * D), -math.cos(t * D), 0) * (.036 * max(0, (.578 - q) / .24) ** .8 + .0115) + V(0, 0, q); r = .0076
        if q < .574: g.boru([p + V(0, 0, h * r) for h in (-1, -.45, .45, 1)], [r * .4, r, r, r * .4], 6, B.we(p, .575, .40, .80, .16), ton(BONCUK, 1.0 if k % 2 else 1.10))
    # ── Kollar: yeleğin kısa omzu, bol koyu kol, dirsekten ele sargı ──
    ks = lambda te: (1 - math.sin(te)) / 2; m = 12; KV = (1.0, -.55, .45, -.75) * 3; o = B.omuz; e = .90 if kadin else 1; H = [halka(o + V(*k) * e, V(*d).normalized(), ra * e, rb * e, m) for k, d, ra, rb in (((-.064, .002, .024), (1, 0, -.40), .013, .024), ((-.034, .001, .008), (1, 0, -.60), .028, .036), ((-.010, 0, -.001), (.80, .05, -.75), .0385, .0425))]
    KT = ((.05, .10, .0050, .0014), (.13, .21, .0085, .0036), (.22, .32, .0120, .0062), (.255, .355, .0128, .0068), (.22, .31, .0045, .0040))      # kısa kolun halkaları: koltuk altında ve dış yanda t, bolluk, pli derinliği
    for i, (a0, a1, s, kv) in enumerate(KT): H.append([B.kol(kar(a0, a1, ks(2 * math.pi * j / m)) + (.030 * KV[j] if i > 1 else 0), s + kv * KV[j], m)[j] for j in range(m)])
    L.kabuk(H, lambda i, j, p: ({'Spine1': .7, 'L Clavicle': .3}, {'Spine1': .25, 'L Clavicle': .75}, {'L Clavicle': .6, 'L UpperArm': .4})[i] if i < 3 else B.wk((.08, .17, .27, .31, .27)[i - 3]), lambda i, j: ton(TURUNCU_K, .8) if i == 6 else ton(TURUNCU, .74) if i == 5 else ton(TURUNCU, (.93, 1.06, .95, 1.03)[j % 4]))
    L.kat(kol_kumas(B, .17, 1.10, .0050, lambda s, j: ton(ICLIK, 1.05 + .10 * (j % 2)), satir=5, n=9, acil=.0045, kirisik=.0028, ucu=YAKA, ic=ton(ICLIK, .6)))
    L.kat(sargi(B, 'kol', 1.00, 1.97, 6, .0032, .0030, SARGI, n=9)); e = el(B, TEN, buyuk=1.16, kivrik=24); e.f = [(n_, ton(SARGI, (1.0, .90, 1.05)[(i // 8) % 3]), m_) if i < 26 else (n_, r, m_) for i, (n_, r, m_) in enumerate(e.f)]; L.kat(e)
    # ── Şalvar: diz altında büzülen bol paça; altında sargı, ip halhal, sandalet ──
    sis = cizgi_((-.10, .004), (.10, .008), (.45, .012), (.80, .024), (1.05, .034), (1.20, .033), (1.31, .022), (1.375, .006)); PT = (-.10, .16, .44, .72, .96, 1.12, 1.23, 1.32, 1.375); H = []; n = 10
    for i, t in enumerate(PT):
        h = B.bacak(t, sis(t), n)
        for j, p in enumerate(h): f = p - (B.kalca.lerp(B.diz, t) if t < 1 else B.diz.lerp(B.ayakB, t - 1)); k = (.88, 1.10)[j % 2] if i in (4, 5, 6) else 1; p.x += f.x * (k - 1) * .5; p.y += f.y * (k - 1) * .5; p.x = max(p.x, .007 + .010 * yum((t - .2) / .8)); p.z -= .008 * (j % 2) * (i in (5, 6))
        H.append(h)
    L.kabuk(H, lambda i, j, p: B.wb(PT[i]), lambda i, j: ton(SALVAR, (1.0 if j % 2 else 1.09) * kar(1.05, .90, i / 8)))
    L.kat(sargi(B, 'bacak', 1.33, 1.93, 6, .0060, .0034, SARGI, n=9, faz=1.2))
    L.kat(bilezik(B, 'bacak', [(1.885, .004), (1.89, .0115), (1.945, .0125), (1.965, .003)], lambda i, j: ton(IP, .78 if (i + j) % 2 else 1.0), n=10)); L.kat(sandal(B, TEN, SARGI, .93 if kadin else 1.0))
    g.kat(L); g.kat(L.ayna()); return B, g
