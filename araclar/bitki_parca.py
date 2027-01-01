# -*- coding: utf-8 -*-
"""Savaş alanının bitkileri (2027-01-01): ağaç, çalı, eğrelti, ot, kütük. Hazır model ve doku yok; tarz pazardaki satıcılar gibi:
çok sayıda küçük yüz, her birinin tonu az farklı. Yalnızca numpy ister, Blender istemez.
  AGACLAR / CALILAR / KUCUKLER sözlükleri: ad -> Bitki (.odun: gövde ve dal, .yaprak: yaprak, iğne, çiçek)
  glb_yaz(dosya, bitkiler, yerler): kalıplar bir kez, yerleri ayrı ayrı yazılır. Site (savas/sahne.js bitkiKur) hepsini tek çizimde birleştirir.
  glb_kat(ana, ek): ek'teki kalıp ve yerleri ana'ya ekler.
Yaprak öbeği: ortada koyu bir çekirdek, çevresinde katlı yapraklar. Yaprağın ışık aldığı yön öbeğin küresinden gelir, böylece ışık yumuşak dağılır
(yöntem: Simon Schreibt, Airborn Trees). Eksen sitedeki gibi: x doğu, y yukarı, z güney; 1 birim = 1 m'den biraz az, asker 1,8."""
import json, math, struct
import numpy as np

def hx(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)      # doğrusal renk
def nrm(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def kar(a, b, t): return a + (b - a) * t
def yum(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def pal(l, t):
    """Renk dizisinden ara renk; t: 0…1 (dizi olabilir)"""
    l = np.array(l); t = np.clip(t, 0, 1) * (len(l) - 1); i = np.minimum(t.astype(int), len(l) - 2); return l[i] + (l[i + 1] - l[i]) * (t - i)[..., None]
def gurultu(p, s=0):
    """Yumuşak gürültü, 0…1. p: (…, 3)"""
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); son = 0
    for k in range(8):
        o = np.array([k & 1, k >> 1 & 1, k >> 2]); q = i + o; h = (q[..., 0] * 374761393 + q[..., 1] * 668265263 + q[..., 2] * 2147483647 + s * 1274126177) & 0xffffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; son = son + ((h ^ (h >> 16)) & 0xffff) / 65535 * np.prod(np.where(o, f, 1 - f), axis=-1)
    return son

class Ag:
    def __init__(s): s.V, s.N, s.C, s.T, s.n = [], [], [], [], 0
    def ekle(s, v, c, t, n=None):
        v = np.asarray(v, float).reshape(-1, 3); c = np.broadcast_to(c, v.shape); s.V.append(v); s.C.append(c); s.T.append(np.asarray(t, int).reshape(-1, 3) + s.n); s.N.append(nrm(n) if n is not None else np.tile([0., 1, 0], (len(v), 1))); s.n += len(v)
    def al(s): return [np.concatenate(x) if x else np.zeros((0, 3)) for x in (s.V, s.N, s.C, s.T)]
    @property
    def ucgen(s): return sum(len(t) for t in s.T)
class Bitki:
    def __init__(s): s.odun, s.yaprak = Ag(), Ag()
    @property
    def ucgen(s): return s.odun.ucgen + s.yaprak.ucgen

# ───────── Gövde ve dal ─────────
CINAR = [hx(c) for c in ('#6b6450', '#8d8768', '#b3ab86', '#d3cba9')]; MESE = [hx(c) for c in ('#3d332a', '#55473a', '#6e5f4d', '#857661')]
CAM = [hx(c) for c in ('#3f322b', '#5d473a', '#7c5c46')]; CAM_UST = [hx(c) for c in ('#7a4f34', '#9c6840', '#b88353')]; LADIN = [hx(c) for c in ('#33291f', '#4a3b2e', '#5f4d3c')]
HUS = [hx(c) for c in ('#b9b5a6', '#d5d1c2', '#e9e5d8')]; KURU = [hx(c) for c in ('#5b5348', '#7b7263', '#9b9282')]; YOSUN = [hx(c) for c in ('#39442a', '#505c35', '#6c7644')]; OYMA = hx('#1d1611'); KESIK = [hx(c) for c in ('#8a6a45', '#b08d5e', '#cdab78')]
def kabuk(P, tohum=0, sik=2.2, boy=.5, yosun=0.0):
    """Kabuk boyası: gövde boyunca uzayan lekeler + yüz başına küçük ton farkı; yosun: dipte ve kuzeyde yeşil"""
    def f(o, n, r, y0=0):
        t = gurultu(o * [sik, sik * boy, sik], tohum) * 1.25 - .12 + r.uniform(-.07, .07, len(o)); c = pal(P, t) * r.uniform(.93, 1.07, (len(o), 1))
        if yosun: m = yum((yosun * (1.25 - o[:, 1] * .8) + n[:, 1] * .5 - n[:, 2] * .3 + gurultu(o * 2.6, tohum + 9) - 1.05) * 3)[:, None]; c = kar(c, pal(YOSUN, gurultu(o * 5, tohum + 3) + r.uniform(-.2, .2, len(o))), m)
        return c * np.clip(.62 + o[:, 1:2] * .5, .62, 1)                  # dibi koyu: yere otursun
    return f
def boru(ag, yol, cap, n, boya, r, kesit=None, uc=True, oyuk=None):
    """yol (k, 3), cap (k): kapalı boru. kesit(aci (n), i): yarıçap çarpanı · oyuk(nokta (m, 3)) -> 0…1: kovuk (koyu)"""
    yol = np.asarray(yol, float); k = len(yol); cap = np.broadcast_to(cap, k); a = np.arange(n) * 2 * math.pi / n; H = []; t0 = nrm(yol[1] - yol[0]); u = nrm(np.cross(t0, [0, 0, 1.] if abs(t0[2]) < .9 else [1., 0, 0]))
    for i in range(k):
        t = nrm(yol[min(i + 1, k - 1)] - yol[max(i - 1, 0)]); u = nrm(u - t * u.dot(t)); w = np.cross(t, u); q = cap[i] * (kesit(a, i) if kesit else 1) * np.ones(n); H.append(yol[i] + np.outer(np.cos(a) * q, u) + np.outer(np.sin(a) * q, w))
    H = np.array(H); H[1:-1] += r.normal(0, .035, H[1:-1].shape) * cap[1:-1, None, None]; A = H[:-1]; B = H[1:]; Q = np.stack([A, np.roll(A, -1, 1), np.roll(B, -1, 1), B], 2).reshape(-1, 4, 3)      # dörtgenler
    o = Q.mean(1); m = np.repeat((yol[:-1] + yol[1:]) / 2, n, 0); nn = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); ters = (nn * (o - m)).sum(1) < 0; Q[ters] = Q[ters][:, ::-1]; nn = nrm(np.where(ters[:, None], -nn, nn))
    c = boya(o, nn, r); c = kar(c, OYMA, oyuk(o)[:, None]) if oyuk else c
    iki = np.array([[0, 1, 2], [0, 2, 3]]); ag.ekle(Q.reshape(-1, 3), np.repeat(c, 4, 0), (np.arange(len(Q))[:, None, None] * 4 + iki).reshape(-1, 3), np.repeat(nn, 4, 0))
    if uc: h = H[-1]; t = nrm(yol[-1] - yol[-2]); v = np.vstack([h, h.mean(0) + t * cap[-1] * .5]); ag.ekle(v, c[-1], [[i, (i + 1) % n, n] for i in range(n)], np.tile(t, (n + 1, 1)))
    return H
def egri(a, b, c, k=6):
    t = np.linspace(0, 1, k)[:, None]; a, b, c = (np.asarray(x, float) for x in (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
def kokler(a0, say, guc):
    """Dipte açılan kökler: yarıçap çarpanı"""
    return lambda a, y: 1 + guc * math.exp(-y * 2.6) * (.45 + np.maximum(0, np.cos((a - a0) * say)) ** 1.6 * 1.1)

# ───────── Yaprak ─────────
SEKIL = {  # (yana, boyuna) köşeler ve üçgenler; yana 0 olmayan köşeler katlanır
    'genis': ([(0, 0), (.29, .4), (0, 1), (-.29, .4)], [(0, 1, 2), (0, 2, 3)]), 'ince': ([(0, 0), (.2, .45), (0, 1), (-.2, .45)], [(0, 1, 2), (0, 2, 3)]),
    'cinar': ([(0, 0), (.6, .36), (.24, .58), (0, 1.05), (-.24, .58), (-.6, .36)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]),
    'igne': ([(.05, 0), (.42, .8), (-.05, 0), (.1, 1.05), (-.36, .86)], [(0, 1, 2), (0, 3, 2), (0, 4, 2)]),
}
def yapraklar(ag, P, D, boy, renk, r, sekil='genis', N=None, sark=.35, kat=.16):
    """P: dipleri, D: dışa bakan yön, boy: uzunluklar, renk (m, 3), N: ışık yönü"""
    P, D = np.asarray(P, float), nrm(D); m = len(P)
    if not m: return
    K, T = SEKIL[sekil]; K = np.array(K, float); k = len(K); rast = r.normal(size=(m, 3)); tg = nrm(rast - D * (rast * D).sum(1, keepdims=True)); a = nrm(tg * (.35 if sekil == 'igne' else .85) + D * (.9 if sekil == 'igne' else .5) + np.array([0, -sark, 0])); s = nrm(np.cross(a, D)); u = np.cross(s, a)
    b = np.broadcast_to(boy, m)[:, None, None]; V = P[:, None] + b * (a[:, None] * K[None, :, 1:2] + s[:, None] * K[None, :, :1] + u[:, None] * (np.abs(K[None, :, :1]) * kat * 2))
    N = nrm((N if N is not None else D) + u * np.sign((u * D).sum(1, keepdims=True)) * .28 + r.normal(size=(m, 3)) * .1); C = np.repeat(np.asarray(renk)[:, None], k, 1) * (.88 + .2 * K[None, :, 1:2])      # ucu dibinden açık
    ag.ekle(V.reshape(-1, 3), C.reshape(-1, 3), (np.arange(m)[:, None, None] * k + np.array(T)).reshape(-1, 3), np.repeat(N, k, 0))
def ikosfer(alt=1):
    f = (1 + 5 ** .5) / 2; v = [nrm(p) for p in [(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]]
    t = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(alt):
        y, o = [], {}
        def or_(a, b):
            k = (min(a, b), max(a, b))
            if k not in o: o[k] = len(v); v.append(nrm(v[a] + v[b]))
            return o[k]
        for a, b, c in t: d, e, g = or_(a, b), or_(b, c), or_(c, a); y += [(a, d, g), (b, e, d), (c, g, e), (d, e, g)]
        t = y
    return np.array(v), np.array(t)
KURE = [ikosfer(0), ikosfer(1)]
def tac(ag, O, R, say, boy, P, r, sekil='genis', cek=.62, alt=1, merkez=None, sark=.35, sari=.05, dagil=(.84, 1.2), ust=.5):
    """Öbek öbek yaprak. O: öbek ortaları, R: yarıçapları (k, 3), say: birim alana düşen yaprak, P: koyudan açığa renkler. Başka öbeğin içinde kalan yaprak çizilmez"""
    O = np.asarray(O, float); R = np.broadcast_to(np.asarray(R, float), (len(O), 3)); mr = np.asarray(merkez if merkez is not None else O.mean(0), float); y0, y1 = (O - R)[:, 1].min(), (O + R)[:, 1].max(); mx = max(np.linalg.norm((O - mr)[:, [0, 2]], axis=1).max() + R[:, 0].max(), .01)
    def isik(p, n): return .2 + ust * .85 * (p[:, 1] - y0) / (y1 - y0) + .26 * n[:, 1] + .22 * np.linalg.norm((p - mr)[:, [0, 2]], axis=1) / mx
    def gomulu(p, i, q=.86): g = np.zeros(len(p), bool); [np.logical_or(g, (((p - O[j]) / R[j]) ** 2).sum(1) < q * q, g) for j in range(len(O)) if j != i]; return g
    for i, (o, q) in enumerate(zip(O, R)):
        v, t = KURE[alt]; w = o + v * q * cek * r.uniform(.84, 1.1, (len(v), 1)); nv = nrm(nrm(v / q) + .5 * nrm(w - mr)); ic = gomulu(w, i, .8); tt = t[~ic[t].all(1)]
        if len(tt): ag.ekle(w, pal(P, isik(w, nv) * .5 - .1) * .55 * r.uniform(.8, 1.2, (len(w), 1)), tt, nrm(nv + r.normal(0, .35, nv.shape)))
        m = int(say * 4 * math.pi * ((q[0] * q[1]) ** 1.6 / 3 + (q[0] * q[2]) ** 1.6 / 3 + (q[1] * q[2]) ** 1.6 / 3) ** (1 / 1.6)); d = nrm(r.normal(size=(m, 3))); d = d[d[:, 1] > -.8]; p = o + d * q * np.where(r.random((len(d), 1)) < .35, r.uniform(.6, .8, (len(d), 1)), r.uniform(*dagil, (len(d), 1)) * .88); k = ~gomulu(p, i); p, d = p[k], nrm(d[k] / q)
        n = nrm(d + .55 * nrm(p - mr) + [0, .15, 0]); c = pal(P, isik(p, n) + r.normal(0, .09, len(p))) * r.uniform(.88, 1.12, (len(p), 1)); sr = r.random(len(p)) < sari; c[sr] = c[sr] * [1.5, 1.12, .7]
        yapraklar(ag, p, d, boy * r.uniform(.75, 1.25, len(p)), c, r, sekil, n, sark)
def dagit(r, n, f, aday=400):
    """f() ile üretilen noktalardan birbirine en uzak n tanesi"""
    A = np.array([f() for _ in range(aday)]); s = [0]; d = np.linalg.norm(A - A[0], axis=1)
    while len(s) < n: i = int(d.argmax()); s.append(i); d = np.minimum(d, np.linalg.norm(A - A[i], axis=1))
    return A[s]

Y_CINAR = [hx(c) for c in ('#1f2f12', '#3c541e', '#64802f', '#93a746')]; Y_MESE = [hx(c) for c in ('#1b2a13', '#33491f', '#566f2d', '#80923f')]; Y_KAYIN = [hx(c) for c in ('#22331a', '#426026', '#6d8c35', '#a0b44d')]
Y_CAM = [hx(c) for c in ('#14231a', '#26402a', '#42613a', '#6b8549')]; Y_LADIN = [hx(c) for c in ('#101f1a', '#1e3829', '#35573a', '#5b7b4c')]; Y_HUS = [hx(c) for c in ('#33441a', '#5f7a2b', '#90a63f', '#bcc65c')]
Y_FINDIK = [hx(c) for c in ('#1d2e12', '#3a5420', '#64812f', '#94a948')]; Y_BOGURTLEN = [hx(c) for c in ('#1a2a16', '#2f4a24', '#4d6c33', '#7c8f45')]; Y_ARDIC = [hx(c) for c in ('#152522', '#27423a', '#456454', '#71886b')]

def yaprakli(tohum, h=3.0, r0=.3, tac_y=4.6, tac_r=(1.45, 1.2, 1.45), obek=10, obek_r=(.55, .8), say=62, boy=.19, P=Y_MESE, K=MESE, sekil='genis', egim=.25, n=9, alt=1, dal=True, halka=8, kabuk_=None, sark=.35, sari=.05, yosun=.5, cek=.62):
    """Yayvan taçlı ağaç: gövde, tacın öbeklerine uzanan dallar, öbekler"""
    r = np.random.default_rng(tohum); b = Bitki(); ust = np.array([r.uniform(-egim, egim), h, r.uniform(-egim, egim)]); merkez = np.array([ust[0] * 1.3, tac_y, ust[2] * 1.3]); tr = np.array(tac_r)
    def nokta():
        d = nrm(r.normal(size=3)); d[1] = abs(d[1]) * 1.25 - .42; return merkez + nrm(d) * tr * r.uniform(.5, .74)
    O = dagit(r, obek - 1, nokta); O = np.vstack([merkez + [0, tr[1] * .35, 0], O]); q = r.uniform(*obek_r, obek); q[0] = obek_r[1] * 1.1; R = q[:, None] * [1.08, .84, 1.08]
    boya = kabuk_ or kabuk(K, tohum, yosun=yosun); yol = egri([0, -.06, 0], [ust[0] * .1 + r.uniform(-.12, .12), h * .5, ust[2] * .1 + r.uniform(-.12, .12)], ust, halka); yol = np.vstack([yol, kar(ust, merkez, .55)]); ys = yol[:, 1]; kk = kokler(r.uniform(0, 6), 5 if n > 8 else 4, .62)
    boru(b.odun, yol, np.r_[r0 * np.linspace(1, .72, halka), r0 * .3], n, boya, r, lambda a, i: kk(a, max(ys[i], 0)) * (1 + .05 * np.sin(a * 3 + i * 1.3)))
    if dal:
        for o in O[1:]:
            t = r.uniform(.62, 1); a = yol[:-1][int(t * (halka - 1))]; boru(b.odun, egri(a, kar(a, o, .45) + [0, -.1 + .1 * (o[1] - a[1]), 0], kar(a, o, .92), 5), r0 * np.linspace(.42, .13, 5), 5, boya, r, uc=False)
    tac(b.yaprak, O, R, say, boy, P, r, sekil, cek, alt, merkez=merkez - [0, tr[1] * .5, 0], sark=sark, sari=sari); return b

def ulu_cinar(tohum=3):
    """Ulu Doğu çınarı: üç altıgenlik, kovuklu, alacalı gövde; dere kenarında yetişir. Alçak yatay dalına çıkılabilir, kovuğuna girilebilir (kuralı sonra)"""
    r = np.random.default_rng(tohum); b = Bitki(); boya = kabuk(CINAR, 5, 1.5, .7, .42); H = 2.9; Y = np.r_[-.08, .12, .32, .55, .8, 1.06, 1.34, 1.62, 1.9, 2.2, 2.55, H]; k = len(Y)
    yol = np.c_[.16 * np.sin(Y * .9), Y, -.03 * np.maximum(Y, 0) ** 1.3]; cap = np.interp(Y, [0, .5, 1.3, 2.2, H], [1.02, .92, .84, .86, .98]); kk = kokler(.5, 6, .34); KA = 1.25                     # kovuğun yönü (açı)
    def kesit(a, i):
        f = kk(a, max(Y[i], 0)) * (1 + .07 * np.sin(a * 3 + 1) + .05 * np.sin(a * 7 + Y[i] * 2)); d = np.abs((a - KA + math.pi) % (2 * math.pi) - math.pi); yu = yum(1 - abs((Y[i] - .62) / 1.05)) if Y[i] < 1.7 else 0
        return f * (1 - .62 * yum((.62 - d) / .22) * yu ** .6) + .1 * np.exp(-((d - .66) / .16) ** 2) * yu
    def oyuk(o): a = np.arctan2(-(o[:, 2]), -(o[:, 0])) % (2 * math.pi); u = np.linalg.norm(o[:, [0, 2]], axis=1); return yum((.72 - u) / .2) * (o[:, 1] < 1.6)
    boru(b.odun, yol, cap, 26, boya, r, kesit, oyuk=oyuk); uc = yol[-1]
    D = [(2.9, 1.0, .35, .46), (2.7, 2.5, .95, .44), (2.9, 4.1, .8, .48), (2.5, 5.4, 1.05, .4), (1.3, .2, 2.6, .5), (.8, 3.3, 2.5, .44)]; O = []; merkez = uc + [0, 2.2, 0]                # dallar: uzanış, açı, yükseliş, kalınlık
    for u, a, y, c in D:
        s = uc + [math.cos(a) * u, y + .6, math.sin(a) * u]; orta = uc + [math.cos(a) * u * .55, y * .1 + .28, math.sin(a) * u * .55]; L = egri(uc + [math.cos(a) * .42, -.55, math.sin(a) * .42], orta, s, 8); L[1:-1] += r.normal(0, .05, (6, 3)); boru(b.odun, L, c * np.linspace(1, .34, 8), 9, boya, r)
        for t, yan in ((.5, 1), (.66, -1), (.84, 1), (1, 0)):
            p = L[int(t * 7)]; e = p + [math.cos(a + yan * .95) * .95, r.uniform(.55, .95), math.sin(a + yan * .95) * .95]; boru(b.odun, egri(p, kar(p, e, .5) + [0, .1, 0], e, 4), c * np.linspace(.42, .16, 4), 5, boya, r, uc=False); O.append(e + [0, .18, 0])
    O = np.array(O + [merkez + [0, 1.2, 0], merkez + [.9, .9, .6], merkez + [-.8, 1.0, -.6]]); q = r.uniform(.72, 1.0, len(O)); tac(b.yaprak, O, q[:, None] * [1.12, .78, 1.12], 30, .26, Y_CINAR, r, 'cinar', merkez=uc + [0, .8, 0], sark=.55, sari=.07); return b

def karacam(tohum, h=6.6, r0=.3, obek=10, say=50, alt=1, n=9, cek=.6):
    """Karaçam: uzun gövde, yukarısı kızıl; tepeye toplanmış, yassı iğne öbekleri"""
    r = np.random.default_rng(tohum); b = Bitki(); ust = np.array([r.uniform(-.3, .3), h, r.uniform(-.3, .3)]); yol = egri([0, -.06, 0], [r.uniform(-.25, .25), h * .5, r.uniform(-.25, .25)], ust, 11); a1, a2 = kabuk(CAM, tohum, 2.6, .55, .35), kabuk(CAM_UST, tohum, 2.2, .7)
    boya = lambda o, m, rr: kar(a1(o, m, rr), a2(o, m, rr), yum((o[:, 1:2] - h * .38) / (h * .3))); kk = kokler(r.uniform(0, 6), 5, .55); boru(b.odun, yol, r0 * np.linspace(1, .34, 11), n, boya, r, lambda a, i: kk(a, max(yol[i, 1], 0)) * (1 + .05 * np.sin(a * 4 + i)))
    for _ in range(4): y = r.uniform(.3, .5); p = yol[int(y * 10)]; a = r.uniform(0, 6.28); boru(b.odun, [p, p + [math.cos(a) * .3, .04, math.sin(a) * .3], p + [math.cos(a) * r.uniform(.45, .7), .02, math.sin(a) * .55]], [.045, .032, .016], 4, boya, r, uc=False)      # kuru dal kalıntıları
    O, R = [ust + [0, .18, 0]], [(.72, .42, .72)]
    for i in range(obek - 1):
        t = 1 - (i + .6) / obek * .5; a = i * 2.4 + r.uniform(-.3, .3); u = (.62 + .75 * math.sin((1 - t) / .5 * 2.5)) * r.uniform(.85, 1.15); p = yol[int(round(t * 10))]; e = p + [math.cos(a) * u, .28 + .15 * u, math.sin(a) * u]; s = r.uniform(.56, .78)
        boru(b.odun, egri(p, kar(p, e, .6) + [0, -.05, 0], e, 4), r0 * np.linspace(.32, .12, 4), 5, boya, r, uc=False); O.append(e + [0, .1, 0]); R.append((s * 1.15, s * .55, s * 1.15))
    tac(b.yaprak, O, R, say, .27, Y_CAM, r, 'igne', cek=cek, alt=alt, merkez=ust - [0, h * .3, 0], sark=-.15, sari=.03, dagil=(.7, 1.0)); return b

def ladin(tohum, h=6.0, r1=1.15, y0=.7, kat=15, dal=10, par=5):
    """Ladin: etek etek inen dallar. Her dal sırtı yüksek, kenarı dişli bir yelpaze; par: daldaki diş sayısı"""
    r = np.random.default_rng(tohum); b = Bitki(); boru(b.odun, [[0, -.06, 0], [0, .25, 0], [0, h * .5, 0], [0, h * .95, 0]], [.25, .17, .11, .02], 7, kabuk(LADIN, tohum, 3, yosun=.3), r, uc=False); A = b.yaprak
    v, t = [], []; kk = 7                                                      # koyu çekirdek: içi görünmesin
    for i, (y, q) in enumerate(((y0 + .25, .1), (y0 + .4, r1 * .36), (h * .6, r1 * .2), (h * .97, .01))): v += [(math.cos(j * 2 * math.pi / kk) * q, y, math.sin(j * 2 * math.pi / kk) * q) for j in range(kk)]; t += [x for j in range(kk) for x in ((i * kk + j, i * kk + (j + 1) % kk, i * kk - kk + j), (i * kk + (j + 1) % kk, i * kk - kk + (j + 1) % kk, i * kk - kk + j))] if i else []
    v = np.array(v); A.ekle(v, Y_LADIN[0] * .8, t, v * [1, 0, 1] + [0, .2, 0])
    for i in range(kat):
        f = i / (kat - 1); y = y0 + .3 + (h - y0 - .5) * f ** .92; R = r1 * (1 - f) ** .86 + .1; m = max(4, round(dal * (1 - f * .45)))
        for j in range(m):
            a = 2 * math.pi * (j + r.uniform(-.22, .22)) / m + i * 1.3; L = R * r.uniform(.82, 1.14); d = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-d[2], 0, d[0]]); u = np.linspace(0, 1, par + 1); w = (.36 * R + .03) * np.sin(np.clip(u * 1.02 + .14, 0, 1) * math.pi) ** .7 + .03; dus = -.3 * R * u ** 1.4 + .14 * R * u ** 4
            sirt = np.array([0, y, 0]) + np.outer(u * L, d) + np.outer(dus, [0, 1, 0]); V, C, N, T = [], [], [], []; ton = r.uniform(-.1, .1) + f * .22
            for k in range(par):
                p, q = sirt[k], sirt[k + 1]; g = u[k] * .72 + .1 + ton
                for yn in (-1, 1):
                    e = kar(p, q, .9) + s * yn * w[k] * r.uniform(.8, 1.2) - [0, w[k] * .42, 0]; z = len(V); V += [p, q, e]; C += [pal(Y_LADIN, np.array([x]))[0] for x in (g, g + .1, g + .3 + r.uniform(-.06, .06))]; N += [d * .45 + s * yn * o + [0, .75, 0] for o in (.15, .15, .7)]; T.append((z, z + 1, z + 2))
            A.ekle(V, np.array(C) * r.uniform(.88, 1.1), T, N)
    return b

def hus(tohum, h=5.4, r0=.13, obek=11, say=80, alt=0):
    """Huş: ince ak gövde, kara çizgiler, seyrek açık yeşil taç"""
    K = kabuk(HUS, tohum, 2, .4); kara = hx('#2b2723')
    def boya(o, n, r): c = K(o, n, r); k = (gurultu(o * [3, 9, 3], tohum + 4) > .66) | (o[:, 1] < .22); c[k] = kar(c[k], kara, .8); return c
    return yaprakli(tohum, h * .74, r0, h * .76, (.72, 1.35, .72), obek, (.34, .52), say, .16, Y_HUS, HUS, 'genis', .32, 7, alt, True, 15, boya, .8, .1, 0, .42)
def kuru_agac(tohum, h=3.8, r0=.27):
    """Ölmüş ağaç: kırık tepe, çıplak dallar"""
    r = np.random.default_rng(tohum); b = Bitki(); boya = kabuk(KURU, tohum, 2.4, .35, .5); yol = egri([0, -.06, 0], [.25, h * .5, .1], [-.1, h, .15], 9); kk = kokler(1, 5, .6); boru(b.odun, yol, r0 * np.linspace(1, .5, 9), 9, boya, r, lambda a, i: kk(a, max(yol[i, 1], 0)) * (1 + .09 * np.sin(a * 3 + i)) * (1 + (.35 * np.sin(a * 2) if i == 8 else 0)))
    for i in range(6):
        p = yol[3 + i % 5 + (i > 4)]; a = i * 2.2; u = r.uniform(.7, 1.15); m = p + [math.cos(a) * u * .6, .25, math.sin(a) * u * .6]; e = p + [math.cos(a + .3) * u, .75, math.sin(a + .3) * u]; boru(b.odun, [p, m, e], [.085, .05, .014], 5, boya, r, uc=False); boru(b.odun, [m, m + [math.cos(a - .8) * .35, .3, math.sin(a - .8) * .35]], [.035, .01], 4, boya, r, uc=False)
    return b

def cali(tohum, tur):
    """Bir altıgenlik çalı; ortası seyrek (içine girilir). findik: kavisli dallar · bogurtlen: alçak, yayılmış, meyveli · ardic: dikine, iğneli"""
    r = np.random.default_rng(tohum); b = Bitki(); boya = kabuk(MESE, tohum, 4); P, boy, sekil = {'findik': (Y_FINDIK, .19, 'genis'), 'bogurtlen': (Y_BOGURTLEN, .15, 'genis'), 'ardic': (Y_ARDIC, .2, 'igne')}[tur]; n = {'findik': 11, 'bogurtlen': 12, 'ardic': 9}[tur]; O, R = [], []
    for i in range(n):
        a = i * 2.4 + r.uniform(-.35, .35); f = (i + .5) / n
        if tur == 'findik': u, y, q = .3 + .32 * r.random(), .45 + 1.1 * ((i * .618) % 1) * r.uniform(.85, 1.1), r.uniform(.2, .34); s = (q, q * .78, q)
        elif tur == 'bogurtlen': u, y, q = .25 + .48 * f ** .6, .22 + .62 * ((i * .618) % 1), r.uniform(.2, .33); s = (q * 1.2, q * .72, q * 1.2)
        else: u, y, q = .18 + .42 * r.random(), .5 + .35 * ((i * .618) % 1), r.uniform(.15, .22); s = (q, .45 + .35 * r.random(), q)
        o = np.array([math.cos(a) * u, y, math.sin(a) * u]); O.append(o); R.append(s); boru(b.odun, egri([math.cos(a) * .1, -.03, math.sin(a) * .1], [math.cos(a) * u * .45, y * .75, math.sin(a) * u * .45], o, 4), [.035, .028, .02, .012], 4, boya, r, uc=False)
    tac(b.yaprak, O, R, {'findik': 62, 'bogurtlen': 70, 'ardic': 60}[tur], boy, P, r, sekil, cek=.25 if tur == 'ardic' else .5, alt=0, merkez=[0, .2, 0], sark=-.3 if tur == 'ardic' else .25, sari=.06, dagil=(.75, 1.5), ust=.42)
    if tur == 'bogurtlen':                                                     # meyveler: kara ve kızıl
        v, t = KURE[0]
        for _ in range(16): i = r.integers(n); d = nrm(r.normal(size=3) + [0, .6, 0]); b.yaprak.ekle(O[i] + d * np.array(R[i]) * 1.1 + v * .032, hx('#3a1830') if r.random() < .65 else hx('#8c2b2b'), t, v)
    return b

# ───────── Orman altı ─────────
def egrelti(tohum, boy=.62, n=8, cift=8):
    r = np.random.default_rng(tohum); b = Bitki(); P = [hx(c) for c in ('#22341a', '#42602a', '#6f8d3a', '#9cb04e')]
    for i in range(n):
        a = 2 * math.pi * (i + r.uniform(-.25, .25)) / n; L = boy * r.uniform(.8, 1.15); d = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-d[2], 0, d[0]]); u = np.linspace(.12, 1, cift + 1); y = L * (1.05 * u - .78 * u ** 2.3) * r.uniform(.85, 1.15); p = np.outer(u * L, d) + np.outer(y, [0, 1, 0]); w = L * .34 * np.sin(np.clip(u * .9 + .12, 0, 1) * math.pi) ** .8 + .01; V, C, N, T = [], [], [], []; ton = r.uniform(-.1, .1)
        for k in range(cift):
            for yn in (-1, 1): z = len(V); V += [p[k], kar(p[k], p[k + 1], .85), kar(p[k], p[k + 1], .95) + s * yn * w[k] - [0, w[k] * .28, 0]]; g = .3 + .45 * u[k] + ton; C += [pal(P, np.array([x]))[0] for x in (g - .12, g, g + .16)]; N += [[0, 1, 0] + d * .3 + s * yn * .3] * 3; T.append((z, z + 1, z + 2))
        b.yaprak.ekle(V, np.array(C), T, N)
    return b
def ot(tohum, n=11, boy=.26, P=('#3c4a22', '#6c7c36', '#a3a552')):
    r = np.random.default_rng(tohum); b = Bitki(); P = [hx(c) for c in P]
    for _ in range(n):
        a = r.uniform(0, 6.28); o = np.array([math.cos(a), 0, math.sin(a)]) * r.uniform(0, .11); d = nrm(np.array([math.cos(a), 0, math.sin(a)]) + r.normal(0, .5, 3) * [1, 0, 1]); s = np.array([-d[2], 0, d[0]]) * .02; h = boy * r.uniform(.6, 1.25); m = o + d * h * .18 + [0, h * .62, 0]; t = r.uniform(-.12, .12)
        b.yaprak.ekle([o - s, o + s, m + s * .7, m - s * .7, o + d * h * .55 + [0, h, 0]], pal(P, np.array([.05, .05, .55, .55, 1]) + t), [(0, 1, 2), (0, 2, 3), (3, 2, 4)], np.tile([0, 1, 0] + d * .35, (5, 1)))
    return b
def cicek(tohum, renk, n=5):
    r = np.random.default_rng(tohum); b = ot(tohum, 7, .17); c = hx(renk); g = hx('#d9a93a')
    for _ in range(n):
        a = r.uniform(0, 6.28); u = r.uniform(.03, .2); h = r.uniform(.16, .3); o = np.array([math.cos(a) * u, h, math.sin(a) * u]); q = .038; k = np.array([[math.cos(j * 1.047) * q * (1 if j % 2 else .62), .012 * (j % 2), math.sin(j * 1.047) * q * (1 if j % 2 else .62)] for j in range(6)])
        b.yaprak.ekle(np.vstack([o + k, o + [0, .012, 0]]), np.vstack([np.tile(c * r.uniform(.85, 1.1), (6, 1)), g]), [(j, (j + 1) % 6, 6) for j in range(6)], np.tile([0., 1, 0], (7, 1))); b.yaprak.ekle([o * [.7, 0, .7] + [-.006, 0, 0], o * [.7, 0, .7] + [.006, 0, 0], o], hx('#5b6e30'), [(0, 1, 2)], [[0., 1, 0]] * 3)
    return b
def mantar(tohum, renk='#a5482f', n=4):
    r = np.random.default_rng(tohum); b = Bitki()
    for i in range(n):
        a = i * 2.1; u = .05 + .1 * r.random(); s = r.uniform(.6, 1.2); o = np.array([math.cos(a) * u, 0, math.sin(a) * u]); boru(b.odun, [o, o + [.01, .1 * s, 0]], [.022 * s, .016 * s], 5, lambda q, m, rr: np.tile(hx('#d8cbb0'), (len(q), 1)), r, uc=False)
        k = 8; A = [(.064, .088), (.05, .118), (.02, .136)]; V = np.array([[math.cos(j * 2 * math.pi / k) * q * s, y * s, math.sin(j * 2 * math.pi / k) * q * s] for q, y in A for j in range(k)]) + o; T = [x for e in range(2) for j in range(k) for x in ((e * k + j, e * k + (j + 1) % k, e * k + k + j), (e * k + (j + 1) % k, e * k + k + (j + 1) % k, e * k + k + j))] + [(2 * k, 2 * k + j, 2 * k + j + 1) for j in range(1, k - 1)]
        b.yaprak.ekle(V, hx(renk) * np.repeat([.75, 1, 1.2], k)[:, None] * r.uniform(.85, 1.1), T, (V - o) * [1, 0, 1] + [0, .05, 0])
    return b
def dokuntu(tohum, n=13, yay=.5, P=('#6b4423', '#93602b', '#b98a3a', '#7d7434')):
    """Yere düşmüş yapraklar"""
    r = np.random.default_rng(tohum); b = Bitki(); P = [hx(c) for c in P]; a = r.uniform(0, 6.28, n); u = yay * np.sqrt(r.random(n)); p = np.c_[np.cos(a) * u, np.full(n, .018), np.sin(a) * u]
    for i in range(n): y = r.uniform(0, 6.28); d, s = np.array([math.cos(y), .08, math.sin(y)]), np.array([-math.sin(y), 0, math.cos(y)]); q = r.uniform(.09, .15); b.yaprak.ekle([p[i], p[i] + d * q * .45 + s * q * .34 + [0, .014, 0], p[i] + d * q, p[i] + d * q * .45 - s * q * .34 + [0, .014, 0]], P[r.integers(4)] * r.uniform(.8, 1.15), [(0, 1, 2), (0, 2, 3)], np.tile([0., 1, 0], (4, 1)))
    return b
def kutuk(tohum=1, r0=.44, h=.62):
    r = np.random.default_rng(tohum); b = Bitki(); boya = kabuk(MESE, tohum, 2.4, .6, .75); kk = kokler(.4, 5, .3); Y = np.array([-.06, .08, .22, .4, h]); H = boru(b.odun, np.c_[0 * Y, Y, 0 * Y], r0 * np.linspace(1, .86, 5), 14, boya, r, lambda a, i: kk(a, max(Y[i], 0)) * (1 + .04 * np.sin(a * 5)), uc=False)
    kesik(b, H[-1], np.array([0, 1., 0]), r); return b
def kesik(b, H, t, r, kat=(1, .9, .68, .42, .16)):
    """Kesik yüz: kabuk halkası ve yaş halkaları"""
    o = H.mean(0); n = len(H)
    for i, (x, y) in enumerate(zip(kat, kat[1:])):
        for j in range(n): k = (j + 1) % n; q = [kar(o, H[j], x), kar(o, H[k], x), kar(o, H[k], y), kar(o, H[j], y)]; b.odun.ekle(q, (MESE[1] if not i else pal(KESIK, np.array([.25 + .5 * (i % 2)]))[0]) * r.uniform(.85, 1.1), [(0, 1, 2), (0, 2, 3)], [t] * 4)
    b.odun.ekle(np.array([kar(o, p, kat[-1]) for p in H]), KESIK[0] * .7, [(0, j, j + 1) for j in range(1, n - 1)], [t] * n)
def devrik(tohum, L=4.4, r0=.46, r1=.34, dallar=4, kok=True):
    """Yatan gövde: -x ucunda sökülmüş kökler, +x ucu kesik; üstü yosunlu, yanında mantar"""
    r = np.random.default_rng(tohum); b = Bitki(); k = 12; x = np.linspace(-L / 2, L / 2, k); q = np.linspace(r0, r1, k); ya = np.c_[x, q * .9, .05 * np.sin(x * 1.4)]; ana = kabuk(MESE, tohum, 2.2, 1)
    def boya(o, n, rr): c = ana(np.c_[o[:, 0], o[:, 1] + .5, o[:, 2]], n, rr); m = yum((n[:, 1] * 1.1 + gurultu(o * 1.9, 7) * 1.5 - 1.28) * 3)[:, None]; return kar(c, pal(YOSUN, gurultu(o * 5, 2) + rr.uniform(-.2, .2, len(o))), m)
    H = boru(b.odun, ya, q, 13, boya, r, lambda a, i: 1 + .05 * np.sin(a * 4 + i * .6) + (.22 if i == 0 and kok else 0), uc=False); kesik(b, H[-1], np.array([1., 0, 0]), r)
    if kok:
        o = ya[0]
        for i in range(9): a = i * .7 + r.uniform(-.2, .2); u = r0 * r.uniform(1.3, 1.9); d = np.array([-.35, math.sin(a), math.cos(a)]); e = o + d * u * [1, .9, 1]; e[1] = max(e[1], .03); boru(b.odun, [o + d * r0 * .3 + [.25, 0, 0], o + d * r0 * .95, e], [.16, .1, .02], 5, boya, r, uc=False)
        b.odun.ekle(H[0], hx('#3a2c20'), [(0, j + 1, j) for j in range(1, 12)], [[-1., 0, 0]] * 13)
    for i in range(dallar): t = .25 + .6 * i / max(1, dallar - 1); p = ya[int(t * (k - 1))]; a = (.9, 2.3, 1.5, .6)[i % 4]; d = np.array([.45, math.sin(a), math.cos(a)]); boru(b.odun, [p + d * .25, p + d * r.uniform(.55, .95)], [.075, .03], 6, boya, r)
    return b

AGACLAR = {
    'ulu-cinar': lambda: ulu_cinar(), 'mese-1': lambda: yaprakli(11), 'mese-2': lambda: yaprakli(12, 2.8, .34, 4.5, (1.6, 1.1, 1.5), 11), 'kayin': lambda: yaprakli(13, 3.3, .24, 5.1, (1.15, 1.6, 1.15), 11, (.5, .7), 66, .17, Y_KAYIN, KURU, yosun=.35),
    'karacam-1': lambda: karacam(21), 'karacam-2': lambda: karacam(22, 7.4, .33, 9), 'ladin-1': lambda: ladin(31), 'ladin-2': lambda: ladin(32, 7.0, 1.3, .8, 17, 11), 'hus-1': lambda: hus(41), 'hus-2': lambda: hus(42, 4.7, .11, 8), 'kuru': lambda: kuru_agac(51),
    'fidan-1': lambda: yaprakli(61, 1.1, .06, 1.6, (.45, .55, .45), 6, (.2, .3), 34, .15, Y_KAYIN, MESE, n=5, alt=0, halka=4, yosun=0), 'fidan-2': lambda: ladin(62, 1.7, .5, .12, 7, 6, 4),
    # Kenar ve uzak: az yüzlü eşleri
    'u-mese': lambda: yaprakli(71, 2.0, .22, 3.5, (1.15, 1.1, 1.15), 6, (.62, .8), 27, .26, Y_MESE, MESE, n=6, alt=0, dal=False, halka=4, yosun=0), 'u-kayin': lambda: yaprakli(72, 2.4, .18, 4.3, (.95, 1.5, .95), 6, (.6, .78), 28, .25, Y_KAYIN, KURU, n=6, alt=0, dal=False, halka=4, yosun=0),
    'u-ladin-1': lambda: ladin(73, 5.2, 1.05, .45, 11, 9, 3), 'u-ladin-2': lambda: ladin(74, 6.4, 1.2, .5, 13, 9, 3), 'u-cam': lambda: karacam(75, 6.2, .22, 7, 22, 0, 6, .36),
}
CALILAR = {'findik-1': lambda: cali(81, 'findik'), 'findik-2': lambda: cali(82, 'findik'), 'bogurtlen': lambda: cali(83, 'bogurtlen'), 'ardic': lambda: cali(84, 'ardic')}
KUCUKLER = {'egrelti-1': lambda: egrelti(91), 'egrelti-2': lambda: egrelti(92, .46, 7, 7), 'ot-1': lambda: ot(93), 'ot-2': lambda: ot(94, 8, .36, ('#41491f', '#7c7f38', '#b9ab5c')), 'ot-3': lambda: ot(95, 13, .17), 'cicek-ak': lambda: cicek(96, '#e8e4d4'), 'cicek-sari': lambda: cicek(97, '#d8b23c'), 'cicek-mor': lambda: cicek(98, '#7d6aa8'),
    'mantar': lambda: mantar(99), 'mantar-ak': lambda: mantar(100, '#cdb58c', 5), 'dokuntu-1': lambda: dokuntu(101), 'dokuntu-2': lambda: dokuntu(102, 9, .35), 'kutuk': lambda: kutuk(), 'devrik': lambda: devrik(111, 3.5, .42, .31), 'devrik-kisa': lambda: devrik(112, 2.85, .44, .36, 3)}
HEPSI = {**AGACLAR, **CALILAR, **KUCUKLER}

# ───────── Dosya ─────────
def _paket(j, bin_): js = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * (-len(js) % 4); bin_ = bytes(bin_) + b'\0' * (-len(bin_) % 4); return struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(bin_)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(bin_), b'BIN\0') + bin_
def glb_ac(yol): d = open(yol, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; return json.loads(d[20:20 + n]), bytearray(d[28 + n:])
def glb_yaz(dosya, bitkiler, yerler):
    """bitkiler: ad -> Bitki · yerler: [(ad, (x, y, z), açı (derece), ölçek, ek bilgi)]. Konum tam sayı değil (12 bayt), ışık yönü ve renk 4'er bayt"""
    b = bytearray(); j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[dict(name='ZB_Odun'), dict(name='ZB_Yapraklar', doubleSided=True)], extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization']); S = {}
    def koy(a, tur, tip, hedef, **ek):
        b.extend(b'\0' * (-len(b) % 4)); h = a.tobytes(); j['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(h), target=hedef, **({'byteStride': len(h) // len(a)} if hedef == 34962 else {}))); b.extend(h); j['accessors'].append(dict(bufferView=len(j['bufferViews']) - 1, componentType=tur, count=len(a) if hedef == 34962 else a.size, type=tip, **ek)); return len(j['accessors']) - 1
    for ad in dict.fromkeys(y[0] for y in yerler):
        P = []
        for m, ag in enumerate((bitkiler[ad].odun, bitkiler[ad].yaprak)):
            if not ag.n: continue
            V, N, C, T = ag.al(); V = V.astype('<f4'); q = dict(POSITION=koy(V, 5126, 'VEC3', 34962, min=V.min(0).tolist(), max=V.max(0).tolist()), COLOR_0=koy(np.c_[np.clip(C, 0, 1) ** 1 * 255 + .5, np.full(len(C), 255)].astype('u1'), 5121, 'VEC4', 34962, normalized=True))
            if m: q['NORMAL'] = koy(np.c_[np.round(N * 127), np.zeros(len(N))].astype('i1'), 5120, 'VEC3', 34962, normalized=True)
            T = T.ravel(); P.append(dict(attributes=q, material=m, indices=koy(T.astype('<u2' if len(V) < 65536 else '<u4'), 5123 if len(V) < 65536 else 5125, 'SCALAR', 34963)))
        S[ad] = len(j['meshes']); j['meshes'].append(dict(name=ad, primitives=P))
    for i, (ad, p, aci, ol, ek) in enumerate(yerler):
        a = math.radians(aci) / 2; j['scenes'][0]['nodes'].append(i); j['nodes'].append(dict(name='Bitki_%s_%d' % (ad, i), mesh=S[ad], translation=[round(float(x), 3) for x in p], rotation=[0, round(math.sin(a), 4), 0, round(math.cos(a), 4)], scale=[round(ol, 3)] * 3, extras=dict(bitki=1, **ek)))
    j['buffers'] = [dict(byteLength=len(b))]; open(dosya, 'wb').write(_paket(j, b)); return len(b)
def glb_kat(ana, ek):
    """ek dosyasının kalıp ve yerlerini ana dosyaya ekler"""
    (a, ab), (e, eb) = glb_ac(ana), glb_ac(ek); ab.extend(b'\0' * (-len(ab) % 4)); kay = len(ab); ab += eb; n = {k: len(a.get(k, [])) for k in ('bufferViews', 'accessors', 'materials', 'meshes', 'nodes')}
    for v in e['bufferViews']: v['byteOffset'] += kay
    for c in e['accessors']: c['bufferView'] += n['bufferViews']
    for m in e['meshes']:
        for p in m['primitives']: p['attributes'] = {k: v + n['accessors'] for k, v in p['attributes'].items()}; p['indices'] += n['accessors']; p['material'] += n['materials']
    for d in e['nodes']: d['mesh'] += n['meshes']
    for k in n: a[k] = a.get(k, []) + e[k]
    a['scenes'][0]['nodes'] += [i + n['nodes'] for i in e['scenes'][0]['nodes']]; a['buffers'] = [dict(byteLength=len(ab))]
    for k in ('extensionsUsed', 'extensionsRequired'): a[k] = sorted(set(a.get(k, []) + e.get(k, [])))
    open(ana, 'wb').write(_paket(a, ab))

if __name__ == '__main__':                                                     # python araclar/bitki_parca.py [çıktı.glb]: bütün kalıplar yan yana
    import sys; B = {k: f() for k, f in HEPSI.items()}; x, L = 0, []
    for k, b in B.items(): g = max(np.ptp(v[:, 0]) for v in (b.odun.al()[0], b.yaprak.al()[0]) if len(v)); L.append((k, (x + g / 2, 0, 0), 0, 1, {})); x += g + .4; print('%-12s %6d ucgen' % (k, b.ucgen))
    if len(sys.argv) > 1: print('KB', glb_yaz(sys.argv[1], B, L) // 1024, 'en', round(x, 1))
