# -*- coding: utf-8 -*-
"""Wizard (insan, erkek). Kâğıt: gorseller/3d karakterler/wizard-human.jpg"""
import math, random
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
from beden import *

SILAH = {'R Tut': 'asa_kristal'}
MAVI, MAVI_K, MAVI_A, GUMUS, DERI, DERI_K, CIZME = '#374874', '#222d4e', '#495d8e', '#c3cad8', '#704a32', '#4a3022', '#3f322d'
TEN, AK, AK_K, KAGIT, TURKUAZ, PIRINC = '#d6a184', '#e6e5e1', '#c3c5c9', '#dcc79c', '#0c98a3', '#b99a55'
KAFA_W = {'Head': 1}

# ───────── Yardımcılar (öbür sınıflara da yarar) ─────────
class Damga:
    """Hazır yüzeye yapıştırma: ışınla yüzeyi bulur, altındaki yüzün ağırlığını alır (kumaş oynayınca süs kopmaz)"""
    def __init__(s, *aglar):
        g = Ag(); [g.kat(a) for a in aglar]; s.v, s.w, s.f = g.v, g.w, [f[0] for f in g.f]; s.b = BVHTree.FromPolygons(s.v, s.f)
    def isin(s, o, d, uz=1.0):
        """o'dan d yönüne ilk değen yer: (nokta, dışa bakan yön, ağırlık) ya da None"""
        d = Vector(d).normalized(); p, n, i, _ = s.b.ray_cast(Vector(o), d, uz)
        if p is None: return None
        w = {}
        for a, k in zip(s.f[i], poly_3d_calc([s.v[a] for a in s.f[i]], p)):
            for x, y in s.w[a].items(): w[x] = w.get(x, 0) + y * k
        return p, (-n if n.dot(d) > 0 else n), w
    def yandan(s, te, z): d = V(math.sin(te * D), -math.cos(te * D), 0); return s.isin(V(0, 0, z) + d * .7, -d)
    def bas(s, g, sekil, p, d, renk, boy=1.0, don=0.0, yukari=(0, 0, 1), kal=.0022, m='mat'):
        """sekil = (2B noktalar, yüzler), p: yaklaşık yer, d: dışa bakan yön, boy: ölçek, don: derece"""
        h = s.isin(p + d * .03, -d, .09)
        if h is None: return
        o, n, w0 = h; u = V(yukari); u = (u - n * u.dot(n)).normalized(); r = u.cross(n); c, q = math.cos(don * D), math.sin(don * D); no = []
        for a, b in sekil[0]:
            a, b = (a * c - b * q) * boy, (a * q + b * c) * boy; e = o + r * a + u * b; k = s.isin(e + n * .02, -n, .06); no.append(g.nokta((k[0] if k else e) + n * kal, k[2] if k else w0))
        for f in sekil[1]: g.yuz([no[i] for i in f], renk, m)

def yildiz(uc=4, ic=.26, kisa=None):
    """Uçları sivri yıldız; kisa: aradaki uçların boyu"""
    P = [(0, 0)]
    for i in range(uc * 2): a, r = math.pi * i / uc + math.pi / 2, ic if i % 2 else (kisa if kisa and i % 4 else 1); P.append((r * math.cos(a), r * math.sin(a)))
    return P, [(0, 1 + (i - 1) % (uc * 2), 1 + i, 1 + i + 1) for i in range(0, uc * 2, 2)]
def hilal(n=8, r=.80, d=.44):
    """Sağa açık hilal: birim daireden (d, 0) ortalı r yarıçaplı daire çıkar"""
    x = (1 - r * r + d * d) / (2 * d); a, b = math.acos(x), math.acos((x - d) / r); A = [kar(a, 2 * math.pi - a, i / n) for i in range(n + 1)]; I = [kar(b, 2 * math.pi - b, i / n) for i in range(n + 1)]
    return [(math.cos(q) - .2, math.sin(q)) for q in A] + [(d + r * math.cos(q) - .2, r * math.sin(q)) for q in I], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
DORT, CIZGI, OK = ([(0, -1), (.55, 0), (0, 1), (-.55, 0)], [(0, 1, 2, 3)]), ([(-.22, -.9), (.22, -.9), (.22, .9), (-.22, .9)], [(0, 1, 2, 3)]), ([(-.8, -.7), (0, .2), (.8, -.7), (.8, -.1), (0, .8), (-.8, -.1)], [(0, 1, 4, 5), (1, 2, 3, 4)])

def seritli_uc(H, ara_=(.034, .028, .007)):
    """Son halkanın hemen üstüne, uca eşit uzaklıkta halkalar ekler: işleme şeridi ağın kendisinde olur, titremez"""
    a, b = H[-2], H[-1]; return H[:-1] + [[q + (p - q).normalized() * min(d, (p - q).length * .9) for p, q in zip(a, b)] for d in ara_] + [b]
def bant_susu(D_, g, H, i, js, renk, boy=.0085, kapali=True):
    """i. şeridin gözlerine sırayla baklava, çizgi, ok basar"""
    n = len(H[0])
    for s, j in enumerate(js): a, b, c, e = H[i][j], H[i][(j + 1) % n], H[i + 1][(j + 1) % n], H[i + 1][j]; m = sum(H[i], V(0, 0, 0)) / n; o = (a + b + c + e) / 4; d = (b - a).cross(e - a).normalized(); d = d if d.dot(o - m) > 0 else -d; D_.bas(g, (DORT, CIZGI, OK, CIZGI)[s % 4], o, d, renk, boy * (1, .8, .8, .8)[s % 4], yukari=(a + b) / 2 - (c + e) / 2, kal=.0018)
def lule(g, yol, r, renk, w, n=5, on=(0, -1, 0)):
    """Saç / sakal tutamı: ucu sivrilen yassı boru. r: (yan, ön) en geniş yeri"""
    k = len(yol) - 1; P = [.55, 1, .92, .66, .4][:k] if k <= 5 else [.6] + [1 - .6 * i / k for i in range(1, k)]
    g.boru(yol[:-1], [(r[0] * a, r[1] * a) for a in P], n, w, renk, alt=False, ust=yol[-1], on=on)
def kusak(D_, A, C, a0, a1, sis=.0020, adim=4, sade=.0022):
    """Çapraz askı: A (omuz) ile C'den (kalça) geçen düzlemde bedeni sarar, önden dümdüz çapraz görünür. açı: 0 A, 90 ön, 180 C, 270 arka.
    Gergindir: çukura inmez. Döner: [(nokta, dışa yön, ağırlık)…]"""
    n = round(abs(a1 - a0) / adim); O = (A + C) / 2; e = (A - C).normalized(); f = V(0, -1, 0); Y = [e * math.cos(a * D) + f * math.sin(a * D) for a in [kar(a0, a1, i / n) for i in range(n + 1)]]; h = [D_.isin(O + y * .6, -y, .6) for y in Y]; P = [O + y * ((q[0] - O).length + sis) for y, q in zip(Y, h)]
    k = [0]      # dışbükey sargı: içeride kalan nokta atlanır
    for i in range(1, n + 1):
        while len(k) > 1 and (P[k[-1]] - P[k[-2]]).cross(P[i] - P[k[-1]]).dot(Y[0].cross(Y[1])) < 0: k.pop()
        k.append(i)
    i = 1
    while i < len(k) - 1:      # neredeyse düz giden noktalar atılır
        a, b = P[k[i - 1]], P[k[i + 1]]; d = (b - a).normalized(); q = P[k[i]] - a
        if (q - d * q.dot(d)).length < sade and (b - a).length < .16: k.pop(i)
        else: i += 1
    return [(P[i], (h[i][1] * .5 + Y[i] * 1.5).normalized(), h[i][2]) for i in k]
def canta(c, w, renk, kapak, o=1.0, toka_=True):
    """Yumuşak köşeli deri çanta: altı geniş gövde, öne devrilen kapak, dil. o: boy çarpanı"""
    kes = lambda zz, x, y, e=.010: [V(*q, zz) * o for q in ((-x + e, -y), (x - e, -y), (x, -y + e), (x, y - e), (x - e, y), (-x + e, y), (-x, y - e), (-x, -y + e))]
    c.kabuk([kes(-.066, .045, .014), kes(-.057, .055, .022), kes(-.010, .053, .023), kes(.036, .046, .018)], w, lambda i, j: ton(renk, .86) if i == 0 else renk, alt=True, ust=True)
    c.serit([V(0, y, zz) * o for y, zz in ((.019, .012), (.019, .036), (.008, .043), (-.012, .042), (-.024, .030), (-.0255, .004), (-.0245, -.016))], [V(0, 1, .1), V(0, .8, .8), V(0, .1, 1), V(0, -.4, 1), V(0, -1, .5), V(0, -1, 0), V(0, -1, -.05)], [x * o for x in (.096, .097, .098, .101, .106, .100, .062)], .0050 * o, w, kapak, uc=.007 * o)
    c.serit([V(0, y, zz) * o for y, zz in ((-.030, .010), (-.0305, -.014), (-.0265, -.048))], [V(0, -1, 0)] * 3, .015 * o, .004 * o, w, DERI_K, uc=.006 * o)
    if toka_: c.kutu(V(0, -.034, -.022) * o, (.022 * o, .004, .014 * o), w, '#b6bccb', 'metal'); c.kutu(V(0, -.0365, -.022) * o, (.012 * o, .003, .006 * o), w, DERI_K)
    else: c.kutu(V(0, -.0355, -.020) * o, (.010, .004, .010), w, PIRINC, 'metal')
def sil(g, k=None):
    """Görünmeyen (rengi None ya da k'ye uymayan) yüzleri atar"""
    g.f = [f for f in g.f if f[1] is not None and (k is None or k(sum((g.v[i] for i in f[0]), V(0, 0, 0)) / len(f[0])))]; return g
def ucgenle(g):
    """Dörtgenleri şimdiden böler: Damga ile çizim aynı köşegeni kullanır, yapıştırma kumaşın içine batmaz"""
    g.f = [(t, r, m) for n, r, m in g.f for t in ([(n[0], n[1], n[2]), (n[0], n[2], n[3])] if len(n) == 4 else [n])]; return g

# ───────── Baş ─────────
def goz_bilge(B, iris, kirpik='#4a332c'):
    """Yaşlı göz (sol): ortadan yelpaze örülür ki iki göz eş dursun; üstünde sarkık kapak, altında torba"""
    g = Ag(); K_ = B.kafa; m, h = .506, .026
    def yelpaze(o, P, s, r): a = g.nokta(K_(*o, s), KAFA_W); n = [g.nokta(K_(u, t, s), KAFA_W) for u, t in P]; [g.dis([n[i], n[(i + 1) % len(n)], a], r) for i in range(len(n))]
    yelpaze((m, 22.5), [(m, 11.5), (m + h * .72, 16), (m + h, 22), (m + h * .80, 28.5), (m - .003, 34), (m - h * .72, 28), (m - h * .90, 22), (m - h * .66, 16)], .0014, '#ece6dc')
    yelpaze((m + .002, 22.3), [(m + .002 + h * .80 * math.cos(a * D), 22.3 + 5.2 * math.sin(a * D)) for a in range(0, 360, 45)], .0024, iris); yelpaze((m + .002, 22.3), [(m + .002 + h * .40 * math.cos(a * D), 22.3 + 2.5 * math.sin(a * D)) for a in range(0, 360, 60)], .0031, '#14100f')
    g.dis([g.nokta(K_(u, t, .0037), KAFA_W) for u, t in ((m + h * .66, 23.4), (m + h * .66, 25.2), (m + h * .34, 25.0), (m + h * .34, 23.6))], '#ffffff')
    U = [(m - .002, 10), (m + h * .70, 15.5), (m + h * .96, 22), (m + h * .76, 29), (m - .008, 36.5)]      # üst kapak: koyu kirpik çizgisi, üstünde sarkan deri
    g.kabuk([[K_(u, t, .0034) for u, t in U], [K_(u + .010, t, .0044) for u, t in U]], KAFA_W, kirpik, kapali=False); g.kabuk([[K_(u + .009, t, .0042) for u, t in U], [K_(u + .026, t, .0052) for u, t in U], [K_(u + .052, t, .0004) for u, t in U]], KAFA_W, lambda i, j: ton(TEN, (.90, .97)[i]), kapali=False)
    A = [(m - .004, 12), (m - h * .80, 16), (m - h * 1.02, 22), (m - h * .84, 28.5), (m - .010, 35)]; g.kabuk([[K_(u, t, .0016) for u, t in A], [K_(u - .012, t, .0034) for u, t in A], [K_(u - .034, t, .0004) for u, t in A]], KAFA_W, lambda i, j: karis(TEN, '#9a5a48', (.10, .28)[i]), kapali=False); return g

def yuz(B):
    g, L = Ag(), Ag(); K_ = B.kafa
    g.kat(sil(bas(B, TEN, boyun=False, dudak='#b06a5c'), lambda p: p.y < .005 and .880 < p.z < .992)); L.kat(goz_bilge(B, '#5b86a8'))
    # gür kaş: dışa doğru kalkan iki tutam
    lule(L, [K_(.574, 5, .002), K_(.588, 13, .008), K_(.612, 24, .010), K_(.610, 37, .009), K_(.566, 53, .011)], (.0070, .0066), AK, KAFA_W, on=(0, 0, 1)); lule(L, [K_(.600, 15, .004), K_(.634, 26, .010), K_(.644, 38, .011), K_(.626, 54, .015)], (.0052, .0050), AK_K, KAFA_W, n=4, on=(0, 0, 1))
    # kemerli burun: sırtı düz, ucu yuvarlak ve hafif sarkık
    T = (-15, -7, 0, 7, 15); g.kabuk([[K_(u, t * e, (b, a, a, a, b)[j] * (1 if j == 2 else .86)) for j, t in enumerate(T)] for u, e, a, b in ((.580, .55, .0006, .0002), (.530, .60, .0044, .0004), (.480, .66, .0080, .0006), (.430, .78, .0082, .0014), (.385, .95, .0088, .0044), (.352, 1.0, .0078, .0046), (.328, .9, .0022, .0014), (.316, .8, .0002, .0002))], KAFA_W, lambda i, j: karis(TEN, '#c0604a', .22) if i in (3, 4) else ton(TEN, .72) if i > 4 else ton(TEN, 1.06) if j in (1, 2) else TEN, kapali=False)
    # bıyık: burnun altından sakala dökülen iki kalın tutam
    lule(L, [K_(.316, 1, .001), K_(.302, 9, .010), K_(.255, 18, .015), K_(.165, 25, .018), V(.036, -.104, .858), V(.043, -.117, .826)], (.0125, .0095), AK, lambda i, j, p: {'Head': 1} if p.z > .862 else {'Head': .75, 'Spine1': .25}, n=6)
    g.kat(L); g.kat(L.ayna()); return g

def sakal_buyuk(B):
    """Göğse inen sakal: kapalı kütle, sütun sütun kabarık; üstünde ucu sivri tutamlar"""
    g = Ag(); z = random.Random(11); C = [kar(-1, 1, j / 12) for j in range(13)]; ust = lambda t: .185 if t < 9 else kar(.185, .30, yum((t - 9) / 16)) if t < 25 else kar(.30, .54, yum((t - 25) / 48))
    kab = [(-1) ** j * .0032 + z.uniform(-1, 1) * .0010 for j in range(13)]; H = []
    for a, s_, k in ((0, .0004, 0), (.35, .0100, .5), (.75, .0150, 1)): H.append([B.kafa(kar(ust(abs(c) * 76), .04, a), c * 76, s_ + kab[j] * k) for j, c in enumerate(C)] + [V(.030, -.018, .885 - .02 * a), V(0, -.018, .885 - .02 * a), V(-.030, -.018, .885 - .02 * a)])
    for zz, hw, yf, dep, zig in ((.842, .0690, -.104, .066, 0), (.806, .0675, -.122, .054, .003), (.770, .0570, -.133, .036, .006), (.738, .0400, -.137, .024, .010), (.714, .0230, -.134, .013, .012)):
        r = []
        for j, c in enumerate(C): a = c * 84 * D; e = 1 + kab[j] * 14; r.append(V(hw * math.sin(a) * e, yf + dep * (1 - math.cos(a)) - kab[j] * 1.3, zz + .026 * abs(c) ** 2 * (zz < .80) + (-zig if j % 2 == 0 else zig)))
        H.append(r + [V(hw * .62, yf + dep + .006, zz + .012), V(0, yf + dep + .010, zz + .012), V(-hw * .62, yf + dep + .006, zz + .012)])
    w = lambda i, j, p: {'Head': 1 - .84 * yum((.874 - p.z) / .105), 'Spine1': .84 * yum((.874 - p.z) / .105)}      # ucu göğüsle gider: baş eğilince cübbeye girmez
    g.kabuk(H, w, lambda i, j: None if j in (12, 13, 14, 15) and i < 2 else ton(AK_K, .8) if j > 11 else (AK if j % 2 else karis(AK, AK_K, .55)), ust=V(0, -.128, .690))
    for x0, z0, y0, x1, z1, y1, r in ((0, .845, -.093, .005, .664, -.131, .016), (.024, .852, -.083, .023, .688, -.130, .015), (-.025, .850, -.083, -.020, .696, -.130, .015), (.046, .856, -.068, .047, .720, -.115, .015), (-.046, .860, -.068, -.050, .730, -.113, .015)):
        a, b = V(x0, y0, z0), V(x1, y1, z1); yol = [a, a.lerp(b, .30) + V(x0 * .16, -.020, 0), a.lerp(b, .62) + V(x0 * .10, -.017, 0), a.lerp(b, .85) + V(-x0 * .06, -.006, 0), b]; lule(g, yol, (r, .0095), AK if abs(x0) < .03 else karis(AK, AK_K, .4), lambda i, j, p: w(i, j, p))
    return g

def sac_uzun(B):
    """Şapkanın altından omuza inen saç: yan yana iri tutamlar (her biri uca doğru sivrilir) + önde omuza düşen iki ayrı tutam"""
    g = Ag(); z = random.Random(5); m = 9; a0, a1 = 51, 309; en = (a1 - a0) / m; T, K, M_ = [], [], []
    for i in range(m):
        for k, d in ((0, 0), (.20, 1), (.80, 1)): T.append(a0 + en * (i + k)); K.append(d); M_.append(i)
    T.append(a1); K.append(0); M_.append(m - 1); uz = [z.uniform(-.007, .007) for _ in range(m)]; ka = [z.uniform(-5, 5) for _ in range(m)]; H = []
    for s, (zz, rx, rb) in enumerate(((.985, .067, .075), (.952, .0725, .084), (.918, .0775, .092), (.884, .083, .097), (.854, .090, .102), (.822, .096, .104))):
        r = []
        for t, k, i in zip(T, K, M_):
            o = a0 + en * (i + .5); a = min(o, 360 - o); boy = (-.022 if a < 90 else -.006 if a < 120 else .012) + uz[i]; f = (s / 5) ** 2; tt = t + ka[i] * math.sin(s * 1.5) * .6 * k
            if s == 5 and k: tt = kar(tt, o, .48)
            c, q = math.cos(tt * D), math.sin(tt * D); kb = (.0045 if k else -.0050) * min(1, s / 2) - (.006 if t in (a0, a1) else 0); r.append(V((rx + kb) * q, (rb if c < 0 else .080 + .010 * f) * -c - kb * c, zz + f * (boy + (-.008 if k else .016))))
        H.append(r)
    w = lambda i, j, p: {'Head': 1 - .35 * yum((.89 - p.z) / .06), 'Spine1': .35 * yum((.89 - p.z) / .06)}
    g.kabuk(H, w, lambda i, j: ton(AK if j % 3 == 1 else karis(AK, AK_K, .8), 1 - .10 * (i == 0)), kapali=False, ic=lambda i, j: ton(AK_K, .8) if i > 2 else None); sil(g)
    for i in (1, -1):
        for (x, y, zz), (x1, y1, z1), r, kk in (((.055, -.030, .962), (.096, -.056, .786), .0225, .15), ((.066, -.014, .945), (.108, -.030, .800), .0220, .5)):
            a, b = V(x * i, y, zz), V(x1 * i, y1, z1 + .010 * (i < 0)); d = V(i, -.75, 0).normalized(); e = V(d.y * i, -d.x * i, 0) * -1; yol = [a, a.lerp(b, .22) + d * .007 + e * .003, a.lerp(b, .46) + d * .006 - e * .004, a.lerp(b, .70) + d * .009 - e * .003, a.lerp(b, .88) + d * .014 + e * .005, b + d * .010 + e * .012]
            lule(g, yol, (r, .0100), karis(AK, AK_K, kk), w, n=6, on=tuple(d))
    return g

def sapka(B):
    """Geniş kenarlı, tepesi kırık sivri şapka. Önü kalkık: yukarıdan bakınca yüz büsbütün kapanmasın"""
    g = Ag(); z = random.Random(8); n = 24; T = [360 * j / n for j in range(n)]; MER = V(0, .004, .967)
    def hal(k, rx, rf, rb, dz):
        """k 0 başta, 1 kenarda"""
        r = []
        for t in T: c, q = math.cos(t * D), math.sin(t * D); y = -c * (kar(.084, rf, k) if c > 0 else kar(.088, rb, k)); r.append(MER + V(kar(.079, rx, k) * q, y, -y * (.18 + .14 * k * max(0, c)) + dz + k * k * (.004 * math.sin(3 * t * D + .8) - .013 * abs(q) ** 1.5 + .032 * max(0, c) ** 1.4)))
        return r
    R = (.178, .110, .172); ALT = ton(MAVI_K, .72)
    g.kabuk([hal(0, *R, .006), hal(.45, *R, .004), hal(.85, *R, .000), hal(1.0, *R, -.004), hal(1.0, *R, -.010), hal(.5, *R, -.006), hal(-.12, *R, -.004)], KAFA_W, lambda i, j: ton(MAVI, .84) if i < 2 else MAVI_A if i in (2, 3) else ALT)
    yol = [V(*p) for p in ((0, .004, .964), (0, .007, .988), (0, .010, 1.004), (.001, .015, 1.024), (.002, .019, 1.039), (.003, .026, 1.066), (.005, .033, 1.084), (.009, .043, 1.112), (.017, .053, 1.137), (.031, .063, 1.154), (.050, .073, 1.152), (.069, .081, 1.136), (.086, .087, 1.126))]; rr = [(.082, .088), (.088, .093), (.075, .079), (.0795, .082), (.0645, .067), (.0665, .068), (.0525, .054), (.0475, .049), (.037, .038), (.029, .030), (.021, .022), (.014, .015), (.009, .009)]; H = []
    for i, p in enumerate(yol): d = (yon(yol, i) + V(z.uniform(-1, 1), z.uniform(-1, 1), 0) * (.17 if 1 < i < 9 else 0)).normalized(); H.append([q + (q - p).normalized() * z.uniform(-1, 1) * .0018 for q in halka(p, V(0, .18, 1).normalized() if i < 2 else d, *rr[i], 14)])
    g.kabuk(H, KAFA_W, lambda i, j: ton(MAVI, .80) if i in (1, 3, 5) else ton(MAVI, .92 + .05 * (j % 2)), ust=V(.103, .092, 1.133)); return g

# ───────── Cübbe ─────────
def cubbe_w(p, ust=.60, hiz=.30, bacak=.74, etek=.14):
    """Uzun cübbe eteği: uyluğu izler; dizden aşağıda baldırı da. Arkası baldıra daha çok bağlı (koşuda geriye kalkan çizme kumaşı da götürür), önü dizle gider"""
    k = yum((ust - p.z) / hiz); so = yum((p.x + .045) / .09); b = k * bacak * yum((.37 - p.z) / .20) * (.14 + .40 * yum((p.y + .03) / .10)); w = {'Pelvis': 1 - k * (bacak + etek), 'Etek': k * etek}
    for y, q in (('L', so), ('R', 1 - so)): w[y + ' Thigh'] = (k * bacak - b) * q; w[y + ' Calf'] = b * q
    w = dict(sorted(((x, y) for x, y in w.items() if y > .012), key=lambda q: -q[1])[:4]); t = sum(w.values()); return {x: y / t for x, y in w.items()}
def etek_plili(B, z0, uc, ac, renk, acik=None, w=None, ek=(), dolu=26, pli=.015, faz=0.0, satir=(0, .10, .28, .52, .76), ic=None, sis=.014, tohum=1, susle=True):
    """Geniş, düz pileli etek. uc(te) → z, ac: (yan, ön, arka) açılma, acik: (üstte, altta) ön yırtmacın yarım açısı. Döner: Ag, halkalar (H), sütun açıları"""
    g = Ag(); z = random.Random(tohum); bas_ = acik[1] + 14 if acik else 0; m = round(dolu / 3); per = (360 - 2 * bas_) / (m - .48) if acik else 360 / m; T, K = [], []; t = bas_ + faz
    for i in range(m * 3 - (1 if acik else 0)): T.append(t); K.append((1, 1, -1)[i % 3] * z.uniform(.7, 1.15)); t += per * (.52, .24, .24)[i % 3]      # iki sırt + bir oluk = bir pile
    def P(te, s, k): p = B.kesit(.612, sis, te=[te])[0]; c, q = math.cos(te * D), math.sin(te * D); a = s ** .85; o = pli * k * s ** .7 * (.5 if k > 0 else 1); return V(p.x + q * (ac[0] * a + o), p.y - c * ((ac[1] if c > 0 else ac[2]) * a + o), kar(z0, uc(te), s) + (.004 * s if k < 0 else 0))
    BOY = z0 - uc(60); S = list(satir) + ([1 - .036 / BOY, 1 - .029 / BOY, 1 - .008 / BOY] if susle else [1 - .0055 / BOY]) + [1]; H, TT = [], []
    for s in S:
        kn = []
        if acik: e = kar(acik[0], acik[1], s); rx = .097 + ac[0] * s ** .85; kn = [e + math.degrees(d / rx) for d in (0, .007, .029, .036)]
        aa = kn + T + [360 - a for a in kn[::-1]]; kk = [0] * len(kn) + K + [0] * len(kn); TT.append(aa); H.append([P(a, s, k) for a, k in zip(aa, kk)])
    n, sn = len(H[0]), len(S) - 1; W = w or (lambda i, j, p: cubbe_w(p))
    def r(i, j):
        c = min(j, n - 2 - j) if acik else 9; q = sn - 1 - i if susle or i == sn - 1 else 9
        if c == 0 or q == 0 or (c == 2 and q >= 2) or (q == 2 and c >= 2): return GUMUS
        if c == 1 or q == 1: return ton(MAVI_K, .82)
        jj = j - (4 if acik else 0); return renk((S[i] + S[i + 1]) / 2, TT[i][j], 1 if 0 <= jj < len(K) and K[jj] > 0 and K[(jj + 1) % len(K)] > 0 else 0)
    g.kabuk(H, W, r, kapali=not acik, ic=ic); return g, H, TT, S

def tavan(g, h):
    """Eteğin içini kapatan, aşağı bakan karanlık yüz: yere düşünce ya da adım açılınca ayak yönünden boşluk görünmez"""
    a = g.nokta(sum(h, V(0, 0, 0)) / len(h) + V(0, 0, .02), cubbe_w(V(0, 0, h[0].z))); n = [g.nokta(p, cubbe_w(p)) for p in h]
    for i in range(len(n)): g.dis([n[i], n[(i + 1) % len(n)], a], ton(MAVI_K, .34), merkez=(0, 0, 9))
def genis_kol(B):
    """Geniş, sarkan kol (sol). Sarkma önkolun ARKASINA: kol öne kalkınca kendiliğinden aşağı düşer"""
    n = 12; z = random.Random(3); sark = (-B.elF * .80 + B.elA * .10 + B.elY * .62).normalized(); H = []; T_ = []
    for t, s_, ger, kir in ((-.20, .006, 0, 0), (.02, .007, 0, .001), (.30, .010, 0, .002), (.58, .013, .002, .003), (.84, .018, .008, .004), (1.06, .023, .022, .004), (1.32, .029, .050, .003), (1.62, .034, .088, .002), (1.90, .038, .130, 0)):
        h = B.kol(t, 0, n); o = sum(h, V(0, 0, 0)) / n; r = []
        for j, p in enumerate(h): te = 360 * j / n; c = math.cos(te * D); r.append(p + (p - o).normalized() * (s_ * (1 - .42 * max(0, c)) + z.uniform(-1, 1) * kir) + sark * ger * max(0, math.cos((te - 176) * D)) ** 1.25)
        H.append(r); T_.append(t)
    H = seritli_uc(H, (.036, .029, .008)); T_ = T_[:-1] + [1.8] * 3 + [1.9]; g = Ag(); m = len(H) - 1
    w = lambda i, j, p: B.wk(min(T_[i], 1.7)); g.kabuk(H, w, lambda i, j: GUMUS if i in (m - 1, m - 3) else ton(MAVI_K, .82) if i == m - 2 else ton(MAVI, (1.0, .96)[j % 2]), ic=lambda i, j: ton(MAVI_K, .55) if i > 5 else None); ucgenle(sil(g))
    D_ = Damga(g); bant_susu(D_, g, H, m - 2, range(0, n), GUMUS, .0075); return g

def pelerin(B):
    """Geniş yakalı omuz pelerini + arkaya düşen başlık"""
    n = 24; T = [360 * j / n for j in range(n)]; H = []
    def hal(rx, rf, rb, zf):
        r = []
        for t in T: c, q = math.cos(t * D), math.sin(t * D); r.append(V(rx * math.copysign(abs(q) ** .9, q), .004 - (rf if c > 0 else rb) * c, zf(abs((t + 180) % 360 - 180))))
        return r
    H = [hal(.052, .050, .052, lambda t: .850), hal(.090, .074, .078, lambda t: .842 - .004 * math.cos(2 * t * D)), hal(.128, .096, .096, lambda t: .822 - .012 * abs(math.cos(t * D)))]
    uc = lambda t: .784 - .046 * yum((62 - t) / 40) - .036 * yum((t - 112) / 50) + .022 * max(0, 1 - t / 16)
    son = hal(.180, .121, .116, uc)
    for j, t in enumerate(T): k = max(0, 1 - abs(abs((t + 180) % 360 - 180) - 88) / 24); son[j] = son[j] + V(math.copysign(.014 * k, son[j].x), 0, .004 * k)
    H = seritli_uc(H + [son], (.034, .028, .007)); m = len(H) - 1; g = Ag()
    def w(i, j, p): a, b, y = yum((abs(p.x) - .055) / .085), yum((abs(p.x) - .115) / .07), 'L' if p.x > 0 else 'R'; return {'Spine1': 1 - .66 * a, y + ' Clavicle': .66 * a * (1 - .45 * b), y + ' UpperArm': .66 * a * .45 * b}
    g.kabuk(H, w, lambda i, j: GUMUS if i in (m - 1, m - 3) else ton(MAVI_K, .82) if i == m - 2 else ton(MAVI, (1, .95)[j % 2]), alt=V(0, .004, .850), ic=lambda i, j: ton(MAVI_K, .5) if i > 1 else None); ucgenle(sil(g))
    # başlık: boynu saran kalın yaka, arkada torba
    N = 19; TT = [kar(28, 332, j / (N - 1)) for j in range(N)]; P = []
    for t in TT:
        a = abs((t + 180) % 360 - 180); b = yum((a - 80) / 70); u = max(0, 1 - abs(a - 180) / 52) ** .8; c, q = math.cos(t * D), math.sin(t * D); p = lambda r, zz: V(r * q, .004 - r * c, zz)
        P.append([p(.050, .834), p(.066 + .014 * b, .857 - .014 * b), p(.084 + .018 * b, .859 - .020 * b), p(.095 + .028 * b, .842 - .026 * b), p(.086 + .020 * b, .832 - .036 * b - .008 * u), p(.098 + .042 * b, .823 - .046 * b - .012 * u), p(.090 + .032 * b, .812 - .048 * b - .062 * u), p(.070 + .022 * b, .808 - .046 * b - .044 * u)])
    P = [[P[j][i] for j in range(N)] for i in range(8)]
    k = Ag(); k.kabuk(P, {'Spine1': 1}, lambda i, j: ton(MAVI_K, .6) if i == 0 else GUMUS if i == 1 else ton(MAVI, .72) if i in (4, 6) else ton(MAVI_A, (.98, .90)[j % 2]), kapali=False); return g, H, m, k

def yap():
    B = Beden(omuz=.96, kol=.94, bacak=.96, en=.97); g, L = Ag(), Ag()
    # ── Baş ──
    for p in (yuz(B), sakal_buyuk(B), sac_uzun(B), sapka(B)): g.kat(p)
    # ── Cübbenin gövdesi: önde iki işleme şeridi ──
    on = [0, 10, 18, 21, 32, 35, 50, 68, 86, 104, 122, 141, 160]; T = on + [180] + [360 - t for t in on[:0:-1]]; n = len(T); G = Ag()
    HG = [B.kesit(q, s_, te=T) for q, s_ in ((.556, .004), (.600, .014), (.630, .021), (.660, .023), (.700, .019), (.745, .017), (.785, .013))]
    ser = lambda j: min(j, n - 1 - j); G.kabuk(HG, B.wg, lambda i, j: GUMUS if ser(j) in (2, 4) else ton(MAVI_K, .82) if ser(j) == 3 else ton(MAVI_K, 1.05) if ser(j) < 2 else ton(MAVI, (1, .96)[j % 2]))
    # ── Etekler: içte tam kat, üstte önü açık, ucu işlemeli kat ──
    ic_, HI, TI, SI = etek_plili(B, .604, lambda t: .096, (.100, .064, .074), lambda s, t, k: None if s < .55 and 40 < t < 320 else ton(MAVI_K, (.92, 1.12)[k]), pli=.013, faz=9, satir=(0, .14, .34, .62), sis=.006, tohum=4, susle=False, ic=lambda i, j: ton(MAVI_K, .4) if i > 2 else None); sil(ic_); tavan(ic_, HI[3])
    ucz = lambda t: .176 - .026 * math.cos(2 * t * D); dis_, HD, TD, SD = etek_plili(B, .604, ucz, (.120, .078, .094), lambda s, t, k: ton(MAVI, (.90, 1.05)[k] * (1 - .08 * s)), acik=(16, 21), pli=.017, tohum=2, ic=lambda i, j: ton(MAVI_K, .5) if i > 3 or j < 5 or j > 27 else None); ucgenle(sil(dis_)); ucgenle(G)
    PE, HP, mp, BA = pelerin(B)
    # ── İşlemeler ──
    DE, DG, DP = Damga(dis_), Damga(G), Damga(PE); sd, nd = len(HD) - 1, len(HD[0]); sus = Ag()
    bant_susu(DE, sus, HD, sd - 2, range(4, nd - 4), GUMUS, .0085)
    for i in range(1, sd - 3):
        for j in (1, nd - 3):
            for k in ((.5,) if SD[i + 1] - SD[i] < .15 else (.28, .74)): a, b = HD[i][j].lerp(HD[i][j + 1], .5), HD[i + 1][j].lerp(HD[i + 1][j + 1], .5); p = a.lerp(b, k); DE.bas(sus, (DORT, CIZGI)[(i + int(k * 3)) % 2], p, V(p.x * .4, -1, .2).normalized(), GUMUS, .0085)
    for i, zz in enumerate((.650, .678, .706, .734)):
        for x in (1, -1): p = B.yuzey(zz, 26.5 * x, .02); DG.bas(sus, (DORT, CIZGI)[i % 2], p, B.dis(zz, 26.5 * x), GUMUS, .0075)
    bant_susu(DP, sus, HP, mp - 2, [j for j in range(24) if 1 < j < 22], GUMUS, .0080); buyuk, kucuk, ay = yildiz(4, .20, None), yildiz(4, .24), hilal(); sekiz = yildiz(8, .30, .55)
    for pl, zz, sek, boy, don in ((0, .256, ay, .0285, 34), (0, .388, sekiz, .021, 0), (1, .350, kucuk, .014, 0), (2, .268, buyuk, .020, 0), (2, .392, kucuk, .012, 0), (3, .318, kucuk, .015, 0), (4, .372, sekiz, .017, 0)):      # pl: önden arkaya pilenin düz sırtı (9 sırt: 4 tam arkada)
        for x in (1, -1)[:1 if pl == 4 else 2]:
            a = 4 + 3 * (pl if x > 0 else 8 - pl); L_ = [h[a].lerp(h[a + 1], .5) for h in HD]; i = next(i for i in range(len(L_) - 1) if L_[i + 1].z <= zz); q = L_[i].lerp(L_[i + 1], (L_[i].z - zz) / (L_[i].z - L_[i + 1].z)); DE.bas(sus, sek, q, V(q.x, q.y * 1.6, .03).normalized(), GUMUS, boy, don=don if x > 0 else 180 - don, kal=.0028)
    for x in (1, -1):
        h = DG.yandan(57 * x, .716); DG.bas(sus, sekiz, h[0], h[1], GUMUS, .0150)
        h = DP.isin(V(.134 * x, -.030, 1), (0, 0, -1)); DP.bas(sus, sekiz, h[0], h[1], GUMUS, .0140, yukari=(0, 1, 0))
    for q in (ic_, dis_, G, PE, BA): g.kat(q)
    # ── Kemer, toka, sarkan uç, arkada ikinci kemer ──
    KE = kemer(B, .612, .028, .007, DERI, sis=.021); sark = lambda t: .578 - .022 * math.sin((t - 200) * D); KE.kat(kemer(B, sark, .018, .006, ton(DERI, .84), sis=.031, w={'Pelvis': 1})); g.kat(KE)
    p = B.yuzey(.612, 6, .031); d = B.dis(.612, 6); u = V(0, 0, 1); y = u.cross(d).normalized(); c8 = lambda r, k: [p + d * k + (y * math.cos(a * D) + u * math.sin(a * D)) * r for a in range(0, 360, 45)]
    g.kabuk([c8(.0125, 0), c8(.0205, 0), c8(.0195, .005), c8(.0135, .005), c8(.0125, 0)], {'Pelvis': .4, 'Spine': .6}, '#b6bccb', 'metal'); g.kutu(p + d * .005 + y * .004, (.022, .004, .005), {'Pelvis': .4, 'Spine': .6}, '#b6bccb', 'metal')
    DK = Damga(dis_, ic_, KE); a = []; 
    for zz, x in ((.600, .004), (.555, .006), (.500, .007), (.445, .006), (.400, .005)): h = DK.isin(V(x, -.6, zz), (0, 1, 0)); a.append(h)
    yol = [h[0] + V(0, -.004, 0) for h in a]; g.serit(yol, [V(0, -1, .15)] * 5, .021, .004, lambda i, j, p: a[i][2], ton(DERI, .95)); g.serit([yol[-1] + V(0, -.0008, .010), yol[-1] + V(0, -.0012, -.010)], [V(0, -1, .15)] * 2, .023, .0055, a[-1][2], '#b6bccb', 'metal', uc=.014)
    for k in (1, 2, 3): g.kutu(yol[k].lerp(yol[k - 1], .4) + V(0, -.0045, 0), (.005, .003, .005), a[k][2], PIRINC, 'metal')
    # ── Kese (sağ kalça, önde) ──
    k = Ag(); canta(k, {'Pelvis': .86, 'R Thigh': .14}, DERI, ton(DERI, .80), o=.66, toka_=False); h = DK.yandan(-52, .556); g.kat(k.tasi(Matrix.Translation(h[0] + V(math.sin(-52 * D), -math.cos(-52 * D), 0) * .0155) @ Matrix.Rotation(-50 * D, 4, 'Z') @ Matrix.Rotation(-8 * D, 4, 'X')))
    # ── Omuz çantası (sol kalça, önde) + parşömenler ──
    te = 51; wc = {'Pelvis': .78, 'L Thigh': .22}; c = Ag(); CD = ton(DERI, .93)
    canta(c, wc, CD, ton(DERI, .74))
    for x in (1, -1): c.kutu((.049 * x, 0, .026), (.008, .020, .026), wc, DERI_K)
    for x, y, eg, on_, uz, r in ((-.024, .002, -10, 6, .058, .0125), (.004, .008, 4, -8, .078, .0130), (.028, .000, 17, 10, .064, .0120), (-.006, -.008, -20, 14, .044, .0105)):
        M = Matrix.Translation((x, y + .004, .030)) @ Matrix.Rotation(eg * D, 4, 'Y') @ Matrix.Rotation(on_ * D, 4, 'X'); q = [M @ V(0, 0, s) for s in (0, uz, uz - .0015, uz - .010)]; c.kabuk([halka(q[0], (q[1] - q[0]).normalized(), r, r, 7), halka(q[1], (q[1] - q[0]).normalized(), r, r, 7), halka(q[2], (q[1] - q[0]).normalized(), r * .66, r * .66, 7), halka(q[3], (q[1] - q[0]).normalized(), r * .5, r * .5, 7)], wc, lambda i, j: KAGIT if i == 0 and j % 3 else ton(KAGIT, .88) if i == 0 else ton(KAGIT, 1.35) if i == 1 else ton(KAGIT, .45), ust=True)
    h = DK.yandan(te, .492); MC = Matrix.Translation(h[0] + V(math.sin(te * D), -math.cos(te * D), 0) * .026) @ Matrix.Rotation((te - 4) * D, 4, 'Z') @ Matrix.Rotation(-10 * D, 4, 'X'); g.kat(c.tasi(MC))
    # ── Çapraz askı: sağ omuzdan çantaya, önde ve arkada ──
    DA = Damga(G, PE, BA, KE, dis_); q = kusak(DA, V(-.092, .004, .84), V(.125, .004, .535), 162, -156); kc = lambda x: (MC @ V(x, 0, .034), (MC.to_3x3() @ V(math.copysign(1, x), -.4, .3)).normalized(), wc); q = [kc(-.047)] + q + [kc(.047)]
    g.serit([a[0] for a in q], [a[1] for a in q], .021, .0045, lambda i, j, p: q[min(i, len(q) - 1)][2], ton(DERI, .90))
    # ── İksir şişesi: kemerin arkasında iki ince zincirle ──
    te = -146; h = DK.yandan(te, .500); r_ = V(math.sin(te * D), -math.cos(te * D), 0); y = V(0, 0, 1).cross(r_); o = h[0] + r_ * .022; ws = h[2]; s_ = Ag()
    s_.kabuk([halka(o + V(0, 0, a), V(0, 0, 1), b, b, 8) for a, b in ((-.021, .010), (-.012, .0195), (.002, .0215), (.013, .015), (.019, .0075))], ws, TURKUAZ, 'isik', alt=True); s_.boru([o + V(0, 0, a) for a in (.018, .034, .035, .039)], [.0070, .0070, .0095, .0095], 6, ws, lambda i, j: '#8fd8de' if i == 0 else '#b6bccb', alt=False); s_.boru([o + V(0, 0, a) for a in (.038, .050)], [.0065, .0075], 6, ws, '#9a6c42', alt=False)
    kb = DK.yandan(te, .574)[0] + r_ * .004
    for x in (1, -1):
        a, b = kb + y * .013 * x, o + V(0, 0, .035) + y * .007 * x
        for i in range(4): m = [a.lerp(b, (i + e) / 4) for e in (-.06, .3, .7, 1.06)]; s_.boru(m[1:3], [(.0042, .0022) if i % 2 else (.0022, .0042)] * 2, 4, ws if i else {'Pelvis': 1}, ton(PIRINC, (1.2, .9)[i % 2]), alt=m[0], ust=m[3], on=tuple(r_))
    g.kat(s_); g.kat(sus)
    # ── Kollar, eller, çizmeler ──
    L.kat(genis_kol(B)); L.kat(kol_kumas(B, 1.30, 2.02, .0035, ton(MAVI_K, .9), satir=2, n=8, kirisik=0, ucu=ton(MAVI_K, 1.25))); L.kat(el(B, TEN, buyuk=1.16, kivrik=20))
    L.kat(bacak_kumas(B, 1.22, 2.05, .009, lambda s, j: ton(CIZME, (1, .9)[j % 2]), satir=4, n=9, kirisik=.0030, sis1=.0085)); L.kat(ayak(B, ton(CIZME, 1.04), '#241b18', sis=.08))
    g.kat(L); g.kat(L.ayna()); return B, g
