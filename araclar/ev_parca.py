# -*- coding: utf-8 -*-
"""Ortaçağ kasaba evi (R8 2. iş, 4. adım, 2027-01-01): kirişli açık sıva duvar, eğimli çatı (beşik, kırma, yarım kırma), kiremit ya da saz, baca.
Haritadaki evlerin (harita/yapi.js: ev25) 3D eşi. yer_parca.py'nin kur() işlevinden SONRA içeri alınır.

Kural: içerideki evlerin çatısı kırmadır ve eğimi 1'i geçmez. Kamera 46 dereceden baktığı için böyle bir çatı, saçağın zaten
gizlediğinden fazlasını gizlemez (ölçen: gizli_olc_blender.py). Çatı ayrı nesnedir (Cati_...): kameraya yakın sıra alçalırken çatısı kalkar,
altından karanlık oda ve duvarın kesiti görünür."""
import math, random
from yer_parca import *
zar = random.Random(21)
M_SIVA_B = malzeme('ZB_Siva_B', (0.50, 0.43, 0.33)); M_KIREMIT_B = malzeme('ZB_Kiremit_B', (0.38, 0.20, 0.14)); M_KIREMIT_C = malzeme('ZB_Kiremit_C', (0.55, 0.33, 0.20))
M_SAZ = malzeme('ZB_Saz', (0.55, 0.42, 0.20)); M_ISIKLI = malzeme('ZB_Pencere', (1.0, 0.62, 0.25), isik=1.5)

def yerles(k, yuz, u, r):
    """k'yi evin bir yüzüne koyar: x yüz boyunca, z dışarı. yuz: g k d b · u: o yüzde yeri · r: (x0, x1, z0, z1)"""
    x0, x1, z0, z1 = r; return k.yerles(*{'g': (u, z1, 0, 0), 'k': (u, z0, 0, 180), 'd': (x1, u, 0, 90), 'b': (x0, u, 0, 270)}[yuz])
def kapi(k, h=1.5, w=0.78):
    k.kutu(-w / 2, w / 2, -0.02, 0.025, 0, h, M_AHSAP).kutu(-w / 2 - 0.1, w / 2 + 0.1, -0.02, 0.16, 0, 0.07, M_TAS)
    for i in (-1, 1): k.kiris((i * (w / 2 + 0.06), 0, 0.03), (i * (w / 2 + 0.06), h + 0.1, 0.03), 0.13, 0.1, (0, 0, 1), M_AHSAP_K, 0.015, sirt=False)
    k.kiris((-w / 2 - 0.17, h + 0.07, 0.04), (w / 2 + 0.17, h + 0.07, 0.04), 0.15, 0.12, (0, 0, 1), M_AHSAP_K, 0.015, sirt=False)
    for y in (0.3, h - 0.3): k.kutu(-w / 2 + 0.02, w / 2 - 0.1, 0.02, 0.045, y, y + 0.06, M_DEMIR)
    k.kutu(w / 2 - 0.15, w / 2 - 0.09, 0.02, 0.07, h * 0.48, h * 0.48 + 0.1, M_DEMIR)
def pencere(k, y, isik=False, w=0.42, h=0.48, kepenk=True):
    k.kutu(-w / 2, w / 2, -0.02, 0.012, y, y + h, M_ISIKLI if isik else M_KOYU)
    for i in (-1, 1): k.kiris((i * (w / 2 + 0.025), y - 0.03, 0.03), (i * (w / 2 + 0.025), y + h + 0.03, 0.03), 0.06, 0.08, (0, 0, 1), M_AHSAP_K, sirt=False, uc=False)
    k.kutu(-w / 2 - 0.06, w / 2 + 0.06, -0.02, 0.09, y + h, y + h + 0.07, M_AHSAP_K).kutu(-w / 2 - 0.08, w / 2 + 0.08, -0.02, 0.13, y - 0.07, y, M_AHSAP_K)
    k.kutu(-0.015, 0.015, 0, 0.03, y, y + h, M_AHSAP_K).kutu(-w / 2, w / 2, 0, 0.03, y + h * 0.55, y + h * 0.55 + 0.03, M_AHSAP_K)
    if kepenk:
        for i in (-1, 1): a = i * (w / 2 + 0.17); k.kutu(a - 0.105, a + 0.105, 0.0, 0.06, y - 0.01, y + h + 0.01, M_AHSAP, )
def kirisleme(k, L, y0, y1, acik):
    """Bir yüzün ahşap iskeleti: köşe direkleri, taban ve tavan kirişi, aralarda direk, kenarlarda çapraz payanda. acik: [(yeri, yarı genişliği)] kapı ve pencereler"""
    e = 0.115; X = L / 2 - e / 2; b = lambda p, q, en=e, z=0.02: k.kiris((*p, z), (*q, z), en, 0.06, (0, 0, 1), M_AHSAP_K, 0, sirt=False, uc=False)
    b((-L / 2, y1 - e / 2), (L / 2, y1 - e / 2), z=0.032); b((-L / 2, y0 + e / 2), (L / 2, y0 + e / 2), z=0.032); d = [-X, X]
    for u, w in acik:
        for i in (-1, 1):
            if all(abs(u + i * w - q) > 0.22 for q in d) and abs(u + i * w) < X: d.append(u + i * w)
    d.sort(); son = [d[0]]
    for q in d[1:]:
        a = son[-1]; bos = not any(a - 0.05 < u < q + 0.05 for u, _ in acik); n = max(1, round((q - a) / 0.85)) if bos else 1; son += [a + (q - a) * i / n for i in range(1, n + 1)]
    for q in son: b((q, y0 + e), (q, y1 - e))
    for i, (a, q) in enumerate(zip(son, son[1:])):
        if any(a - 0.05 < u < q + 0.05 for u, _ in acik) or q - a < 0.35: continue
        orta = (y0 + y1) / 2 + 0.05
        if i == 0: b((a + 0.03, orta + 0.1), (q - 0.03, y0 + e * 0.8), 0.09)
        elif i == len(son) - 2: b((q - 0.03, orta + 0.1), (a + 0.03, y0 + e * 0.8), 0.09)
        if y1 - y0 > 1.1: b((a, orta + 0.14), (q, orta + 0.14), 0.09)

def cati_yuz(k, p, m, dis):
    """Çatı yüzü: dokunun u'su saçak boyunca, v'si yokuş yukarı gider (kiremit sırası her yüzde doğru iner)."""
    f = k.yuz(p, m, dis); n = f.normal; v = (Vector((0, 0, 1)) - n * n.z).normalized(); u = v.cross(n)
    for l in f.loops: l[k.uv].uv = (l.vert.co.dot(u) + 100, l.vert.co.dot(v) + 100)
def cati(k, r, h, eksen, tip='besik', egim=0.9, m=None, o=0.24, sark=0.05, baca=(), pencereli=(), ahsap=True, sv=None, cati_isik=False):
    """eksen: mahyanın yönü x / z · tip: besik, kirma, yarim · baca: [(mahyada yeri -1..1, yana kaçış)] · pencereli: [(yeri, yüz 1 / -1)] çatı pencereleri"""
    m = m or M_KIREMIT; sv = sv or M_SIVA; x0, x1, z0, z1 = r; saz = m is M_SAZ; t = 0.2 if saz else 0.09; s = egim
    if eksen == 'x': yer_ = ((x0 + x1) / 2, (z0 + z1) / 2, 0, 0); L, D = (x1 - x0) / 2, (z1 - z0) / 2
    else: yer_ = ((x0 + x1) / 2, (z0 + z1) / 2, 0, 90); L, D = (z1 - z0) / 2, (x1 - x0) / 2
    k.yerles(*yer_); g = o * (0.7 if tip == 'besik' else 1); X, Z = L + g, D + o; ye, ym = h + t - o * s, h + t + D * s; yz = lambda z: ym - abs(z) * s; hat = []
    if tip == 'kirma' and X < Z: raise AssertionError('kirma catida mahya uzun eksende olmali')
    if tip == 'besik':
        n = max(2, round(X * 2 / 1.1)); xs = [-X + 2 * X * i / n for i in range(n + 1)]; my = [ym - sark * (1 - (x / X) ** 2) for x in xs]; yuz = []
        for i in range(n):
            for d in (1, -1): yuz.append(([(xs[i], ye, d * Z), (xs[i + 1], ye, d * Z), (xs[i + 1], my[i + 1], 0), (xs[i], my[i], 0)], (0, 1, d)))
        dis = [(-X, ye, Z), (X, ye, Z), (X, ym, 0), (X, ye, -Z), (-X, ye, -Z), (-X, ym, 0)]; hat = [((xs[i], my[i], 0), (xs[i + 1], my[i + 1], 0)) for i in range(n)]
    elif tip == 'kirma':
        a = X - Z; yuz = [([(-X, ye, d * Z), (X, ye, d * Z), (a, ym, 0)] + ([(-a, ym, 0)] if a > 0.02 else []), (0, 1, d)) for d in (1, -1)] + [([(d * X, ye, Z), (d * X, ye, -Z), (d * a, ym, 0)], (d, 1, 0)) for d in (1, -1)]
        dis = [(-X, ye, Z), (X, ye, Z), (X, ye, -Z), (-X, ye, -Z)]; hat = [((i * X, ye, j * Z), (i * a, ym, 0)) for i in (-1, 1) for j in (-1, 1)] + ([((-a, ym, 0), (a, ym, 0))] if a > 0.05 else [])
    else:
        q = 0.45 * Z; yk = yz(q); a = X - q; dis = [(-X, ye, Z), (X, ye, Z), (X, yk, q), (X, yk, -q), (X, ye, -Z), (-X, ye, -Z), (-X, yk, -q), (-X, yk, q)]
        yuz = [([(-X, ye, d * Z), (X, ye, d * Z), (X, yk, d * q), (a, ym, 0), (-a, ym, 0), (-X, yk, d * q)], (0, 1, d)) for d in (1, -1)] + [([(d * X, yk, q), (d * X, yk, -q), (d * a, ym, 0)], (d, 1, 0)) for d in (1, -1)]
        hat = [((-a, ym, 0), (a, ym, 0))] + [((i * X, yk, j * q), (i * a, ym, 0)) for i in (-1, 1) for j in (-1, 1)]
    alt = lambda p: (p[0], p[1] - t, p[2])
    for p, d in yuz: cati_yuz(k, p, m, d); k.yuz([alt(q) for q in p], M_AHSAP_K, (0, -1, 0))        # altı da kapalı: gölgeyi alttaki yüz düşürür
    for a, b in zip(dis, dis[1:] + dis[:1]): c = ((a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2); f = k.yuz([a, b, alt(b), alt(a)], m if saz else M_AHSAP_K, (c[0] if abs(a[0] - b[0]) < 0.01 else 0, 0, c[2] if abs(a[2] - b[2]) < 0.01 else 0))
    for a, b in hat: k.cubuk(a, b, 0.11 if saz else 0.06, m, n=6)                     # mahya
    if tip != 'kirma':
        for d in (1, -1):                                                              # kalkan duvarı, iskeleti ve alın tahtaları
            yt = h + D * s - 0.02; w = [(d * L, h, -D), (d * L, h, D)] + ([(d * L, yt, 0)] if tip == 'besik' else [(d * L, yz(0.45 * Z) - t, 0.45 * Z - 0.02), (d * L, yz(0.45 * Z) - t, -0.45 * Z + 0.02)])
            k.yuz(w, sv, (d, 0, 0)); ust = yt - 0.1 if tip == 'besik' else yz(0.45 * Z) - t - 0.02
            if ahsap:
                bb = lambda a, b, en=0.1: k.kiris((d * (L + 0.012), *a), (d * (L + 0.012), *b), en, 0.06, (d, 0, 0), M_AHSAP_K, 0, sirt=False, uc=False)
                bb((h + 0.05, -D), (h + 0.05, D), 0.12); bb((h, 0), (ust, 0))
                if D > 1.0: q = D * 0.52; y = h + (D - q) * s - 0.06; [bb((h + 0.05, i * q), (y, i * q)) for i in (-1, 1)]; bb((y, -q), (y, q))
                if D > 1.2 and tip == 'besik': [k.kutu(min(d * L, d * (L + e)), max(d * L, d * (L + e)), -w_, w_, h + a_, h + b_, mm) for e, w_, a_, b_, mm in ((0.05, 0.13, 0.22, 0.52, M_ISIKLI if cati_isik else M_KOYU), (0.07, 0.18, 0.17, 0.22, M_AHSAP_K), (0.07, 0.18, 0.52, 0.57, M_AHSAP_K), (0.065, 0.014, 0.22, 0.52, M_AHSAP_K), (0.065, 0.13, 0.36, 0.385, M_AHSAP_K))]
            if not saz:
                for i in (1, -1): zu, yu = (0, ym) if tip == 'besik' else (0.45 * Z * i, yz(0.45 * Z)); k.kiris((d * (X + 0.015), ye - t / 2, i * Z), (d * (X + 0.015), yu - t / 2, zu), 0.17, 0.04, (d, 0, 0), M_AHSAP_K, 0)
    if saz:                                                                            # mahyayı tutan çapraz sopalar
        a = max(abs(q[0]) for p in hat[-1:] + hat[:1] for q in p) if tip == 'besik' else max(0.1, X - (Z if tip == 'kirma' else 0.45 * Z)); n = max(1, round(a * 2 / 0.6))
        for i in range(n + 1): x = -a + 2 * a * i / n; [k.cubuk((x - 0.1 * j, ym + 0.17, -0.1 * j), (x + 0.1 * j, yz(0.45) + 0.03, 0.45 * j), 0.025, M_AHSAP_K, n=5) for j in (1, -1)]
    for u, c in baca:
        x, z = u * L, c * D; y = yz(z); tp = max(ym + 0.3, y + 0.5)
        k.kutu(x - 0.19, x + 0.19, z - 0.17, z + 0.17, y - 0.45, tp, M_TAS).kutu(x - 0.24, x + 0.24, z - 0.22, z + 0.22, tp - 0.08, tp, M_UST).kutu(x - 0.11, x + 0.11, z - 0.09, z + 0.09, tp - 0.02, tp + 0.012, M_KOYU)
    for u, d in pencereli:                                                             # çatı penceresi: küçük beşik çatılı kutu
        x, zf = u * L, D * 0.72; y0 = yz(zf); yt = y0 + 0.5; geri = lambda y: (ym - y) / s; zi = lambda z: d * z; aa = lambda a, b: (min(a, b), max(a, b))
        k.kutu(x - 0.3, x + 0.3, *aa(zi(geri(yt) - 0.1), zi(zf)), y0 - 0.12, yt, sv)
        k.kutu(x - 0.17, x + 0.17, *aa(zi(zf), zi(zf + 0.015)), y0 + 0.1, yt - 0.06, M_ISIKLI if cati_isik else M_KOYU); k.yuz([(x - 0.3, yt, zi(zf)), (x + 0.3, yt, zi(zf)), (x, yt + 0.3, zi(zf))], sv, (0, 0, d))
        for i in (-1, 1): k.kiris((x + i * 0.27, y0 - 0.05, zi(zf + 0.01)), (x + i * 0.27, yt, zi(zf + 0.01)), 0.08, 0.05, (0, 0, d), M_AHSAP_K, 0, sirt=False, uc=False); q = [(x + i * 0.42, yt - 0.1, zi(zf + 0.12)), (x, yt + 0.34, zi(zf + 0.12)), (x, yt + 0.34, zi(max(0, geri(yt + 0.34)))), (x + i * 0.42, yt - 0.1, zi(geri(yt - 0.1)))]; cati_yuz(k, q, m, (i, 1, 0)); k.yuz([(a, b - 0.06, c) for a, b, c in q], M_AHSAP_K, (-i, -1, 0)); k.yuz([q[0], q[1], (x, yt + 0.28, q[0][2]), (q[0][0], yt - 0.16, q[0][2])], M_AHSAP_K, (0, 0, d))
        k.kutu(x - 0.22, x + 0.22, *aa(zi(zf), zi(zf + 0.05)), y0 + 0.04, y0 + 0.1, M_AHSAP_K)

def ev(ad, yon, r, h, eksen='x', yuzler='', parca=(), kat=0, tas_alt=False, m=None, cati_m=None, cik=0.2, **ct):
    """Bir ev: Ev_<ad> (duvarlar) ve Cati_<ad>. r: (x0, x1, z0, z1) · h: saçağın yüksekliği · yuzler: ahşap iskeletli yüzler, ilki ön yüz ·
    parca: (yüz, o yüzde yeri, 'kapi' / 'pencere' / 'ust' [üst kat penceresi], ışıklı mı) · kat: üst katın başladığı yükseklik; üst kat önden cik kadar taşar · ct: cati()'nın ayarları"""
    m = m or M_SIVA; k = Kutle(); x0, x1, z0, z1 = r; tb = zar.uniform(0.3, 0.42); D = 0.13
    u = list(r)
    if kat and cik: i = {'g': 3, 'k': 2, 'd': 1, 'b': 0}[yuzler[0]]; u[i] += cik * (1 if i in (1, 3) else -1)
    def govde(q, y0, y1, mm):                                # dört duvar; içi boş, üstü açık (çatı kalkınca oda görünür)
        a, b, c, d = q; k.yerles(); k.kutu(a, b, c, c + D, y0, y1, mm).kutu(a, b, d - D, d, y0, y1, mm).kutu(a, a + D, c + D, d - D, y0, y1, mm).kutu(b - D, b, c + D, d - D, y0, y1, mm)
    alt = kat or h; govde(r, 0, alt, M_TAS if tas_alt else m)
    if kat: govde(u, kat, h, m)
    k.yerles(); n = max(1, round((u[1] - u[0]) / 1.3)); en = (u[1] - u[0] - 2 * D) / n      # çatı kalkınca görünen oda: döşeme tahtaları
    for i in range(n): k.kiris((u[0] + D + en * (i + 0.5), h - 0.9, u[2] + D), (u[0] + D + en * (i + 0.5), h - 0.9, u[3] - D), en, 0.04, (0, 1, 0), M_AHSAP_K, 0, sirt=False, uc=False)
    if not tas_alt: k.kutu(x0 - 0.04, x1 + 0.04, z0 - 0.04, z1 + 0.04, 0, tb, M_TAS)
    for y in yuzler:
        a, b = (r[0], r[1]) if y in 'gk' else (r[2], r[3]); o = (a + b) / 2; yn = 1 if y in 'gb' else -1; p = [q for q in parca if q[0] == y]
        yer_ = lambda q: yn * (q[1] - o); gen = lambda q: 0.52 if q[2] == 'kapi' else 0.5
        yerles(k, y, o, r)
        if not tas_alt: kirisleme(k, b - a, tb, alt, [(yer_(q), gen(q)) for q in p if q[2] != 'ust'])
        if kat:
            a, b = (u[0], u[1]) if y in 'gk' else (u[2], u[3]); o2 = (a + b) / 2; yerles(k, y, o2, u); kirisleme(k, b - a, kat, h, [(yn * (q[1] - o2), 0.5) for q in p if q[2] == 'ust'])
            if y == yuzler[0] and cik: n = max(2, round((b - a) / 0.6)); [k.cubuk(((i + 0.5) * (b - a) / n - (b - a) / 2, kat - 0.06, -cik - 0.05), ((i + 0.5) * (b - a) / n - (b - a) / 2, kat - 0.06, 0.04), 0.06, M_AHSAP_K, n=6) for i in range(n)]
        for q in p:
            isik_ = len(q) > 3 and q[3]; yerles(k, y, q[1], u if q[2] == 'ust' else r)
            if q[2] == 'kapi': kapi(k, min(1.55, alt - 0.22))
            elif q[2] == 'ust': pencere(k, kat + (h - kat) * 0.34, isik_, h=min(0.48, (h - kat) * 0.46))
            else: pencere(k, min(0.95, alt - 0.8), isik_)
    oz = {'yon': yon} if yon else {}; k.nesne('Ev_' + ad, K_DUVAR, **oz); c = Kutle(); cati(c, u, h, eksen, m=cati_m, sv=m, **ct); c.nesne('Cati_' + ad, K_DUVAR, **oz)
