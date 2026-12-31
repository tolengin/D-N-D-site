# -*- coding: utf-8 -*-
"""SOKAK (kervansaraya çıkan çarşı sokağı) — gri taslak (2027-01-01). Ortak parçalar: yer_parca.py.
Çalıştırma: python araclar/agir.py blender araclar/sokak_blockout_blender.py      (sonuna "-- fotosuz": önizleme çizilmez)
Çıktı: 3d/sokak/ (sokak.json, -blockout.blend, -blockout.glb, dört önizleme). Ölçü: node araclar/test/yer_olc.js sokak

Yerleşim (kuzey yukarıda; oyuncular batıda kasaba kapısında, düşmanlar doğuda han kapısının önünde):
  • Orta yol: ana sokak -> meydan -> kemerli geçit. En kısası, ama siperi az; sokak meydanda kuzeye kırılır, iki uç birbirini görmez.
  • Kuzey yolu: çarşı arası; tezgâh, fıçı ve sandıklarla siperli.
  • Güney yolu: arka ara sokak; en uzunu, molozlu, han kapısının yanından çıkar.
  • Meydan: çeşme (büyük siper), yük arabası; iki ara sokakla kuzey ve güney yoluna bağlı."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yer_parca as P

HARITA = '''
# # # # # # # # # # # # # # # # # # # #
 # # # F . . . T T . . . F . # # # # # #
# # # . . . . . . . . . . . . # # # # #
 # # # . . # # # c . . # # . . C . . # #
# F . . . # # # c . . # # . . D . . D #
 # . . P # # # # c E . . . . . . Y D . #
# . P . # # # # c . . . . . . . D . . #
 # . . P . . . . . . . . # # # # . . D #
# U P . . . . . . . A A # # # # . D . #
 # . . . C # # # . . . . # # # # F . . #
# . P . . # # # . . . . # # # # . D . #
 # W . P . # # # Y . . . . m m . . . D #
# # # . . . m m . . . T T . m . . C # #
 # # # Y . . . O . . . . . . . . # # # #
# # # # # # # # # # # # # # # # # # # #
'''
ESYA = {                                        # harf: (k, siper, geçilmez, zor). T ve A yan yana iki altıgendir
    'T': ('tezgah', 2, True, False), 'A': ('araba', 2, True, False), 'E': ('cesme', 5, True, False), 'U': ('kuyu', 2, True, False),
    'F': ('fici', 2, True, False), 'C': ('sandik', 2, True, False), 'Y': ('cuval', 2, True, False), 'O': ('odun', 2, True, False),
    'W': ('alcak-duvar', 2, True, False), 'c': ('camur', 0, False, True), 'm': ('moloz', 0, False, True)}
P.kur('sokak', 'Sokak', HARITA, ESYA, (9, 7))
from yer_parca import *                         # kur'dan sonra: ZS, DUVAR, ESYALAR dolmuş olsun
zar = random.Random(7)
M_CAMUR = malzeme('ZB_Camur', (0.15, 0.115, 0.085), puruz=0.5)
def zk(t): return sz(t) - DUZ                   # satırın düz duvar bandı: kuzey ve güney yüzü
def zg(t): return sz(t) + DUZ
def za(t): return (sz(t) + sz(t + 1)) / 2       # iki satırın arası: bitişik evlerin sınırı
def bx(s0, s1): return bant(s0)[0], bant(s1)[1]

# ───────── Zemin: toprak taban, ana sokakta ve meydanda taş döşeme ─────────
k = Kutle(); k.kutu(-15, 16, sz(0) - 1, sz(14) + 1, -0.3, 0, M_TOPRAK); k.nesne('Zemin_Toprak', K_ZEMIN)
TAS_YOL = {(s, 7) for s in range(1, 12)} | {(s, 6) for s in range(9, 19)} | {(s, 5) for s in range(10, 19)} | {(s, t) for s in range(8, 12) for t in range(4, 11)} | {(s, 8) for s in range(3, 12)} | {(s, 7) for s in range(16, 19)}
TAS_YOL &= ZS - DUVAR
k = Kutle(); z = sz(4) - 0.6
while z < sz(10) + 0.6:
    x = -13.4 + zar.uniform(0, 0.4)
    while x < 14.2:
        en = zar.uniform(0.55, 0.95); ox, oz = x + en / 2, z + 0.26
        if min((ox - sx(*h)) ** 2 + (oz - sz(h[1])) ** 2 for h in TAS_YOL) < 0.72 ** 2 and all((ox - sx(*h)) ** 2 + (oz - sz(h[1])) ** 2 > 0.7 ** 2 for h in DUVAR):
            j = lambda: zar.uniform(-0.03, 0.03); k.cokgen([(x + 0.03 + j(), z + 0.03 + j()), (x + 0.03 + j(), z + 0.49 + j()), (x + en - 0.03 + j(), z + 0.49 + j()), (x + en - 0.03 + j(), z + 0.03 + j())], 0.006, M_ZEMIN if zar.random() < 0.8 else M_DUVAR)
        x += en
    z += 0.52
o = k.nesne('Zemin_Tas', K_ZEMIN)
for f in o.data.polygons:
    if f.normal.z < 0: f.flip()

# ───────── Evler ─────────
def kapi(k, h=1.5, w=0.8):
    k.kutu(-w / 2, w / 2, -0.02, 0.025, 0, h, M_AHSAP).kutu(-w / 2 - 0.1, w / 2 + 0.1, -0.02, 0.12, 0, 0.07, M_TAS)
    for i in (-1, 1): k.kutu(min(i * w / 2, i * (w / 2 + 0.1)), max(i * w / 2, i * (w / 2 + 0.1)), -0.02, 0.1, 0, h, M_AHSAP)
    k.kutu(-w / 2 - 0.2, w / 2 + 0.2, -0.02, 0.12, h, h + 0.13, M_AHSAP)
    for y in (0.3, h - 0.3): k.kutu(-w / 2, w / 2, 0.02, 0.05, y, y + 0.07, M_DEMIR)
def pencere(k, y=1.0, w=0.42, h=0.45):
    k.kutu(-w / 2, w / 2, -0.02, 0.012, y, y + h, M_KOYU); k.kutu(-w / 2 - 0.14, w / 2 + 0.14, -0.02, 0.1, y + h, y + h + 0.09, M_AHSAP).kutu(-w / 2 - 0.1, w / 2 + 0.1, -0.02, 0.12, y - 0.07, y, M_TAS)
    for i in (-1, 1): k.kutu(i * (w / 2 + 0.03) - 0.03, i * (w / 2 + 0.03) + 0.03, -0.02, 0.08, y, y + h, M_AHSAP)
    for i in (-0.07, 0.07): k.kutu(i - 0.015, i + 0.015, -0.02, 0.04, y, y + h, M_AHSAP)
def ev(k, x0, x1, z0, z1, h, parca=(), dam='', kiris='', m=M_SIVA):
    """Düz damlı ev. parca: (yüz g/k/d/b, o yüzde yeri, 'kapi' / 'pencere'); kiris: kiriş uçları görünen yüzler; dam: l loğ taşı, k baca, s serili kilim, m merdiven deliği."""
    k.yerles(); g = h - 0.2; tb = zar.uniform(0.28, 0.42); s = 0.1
    k.kutu(x0, x1, z0, z1, 0, g, m).kutu(x0 - 0.035, x1 + 0.035, z0 - 0.035, z1 + 0.035, 0, tb, M_TAS)
    k.kutu(x0 - s, x1 + s, z0 - s, z1 + s, g, g + 0.07, M_AHSAP).kutu(x0 - 0.05, x1 + 0.05, z0 - 0.05, z1 + 0.05, g + 0.07, g + 0.12, M_TOPRAK)
    for a in ((x0 - 0.06, x1 + 0.06, z0 - 0.06, z0 + 0.12), (x0 - 0.06, x1 + 0.06, z1 - 0.12, z1 + 0.06), (x0 - 0.06, x0 + 0.12, z0 + 0.12, z1 - 0.12), (x1 - 0.12, x1 + 0.06, z0 + 0.12, z1 - 0.12)): k.kutu(*a, g + 0.07, h, m)
    yer = {'g': lambda u: (u, z1, 0, 0), 'k': lambda u: (u, z0, 0, 180), 'd': lambda u: (x1, u, 0, 90), 'b': lambda u: (x0, u, 0, 270)}
    for y in kiris:                                         # tavan kirişlerinin dışarı çıkan uçları
        a, b = (x0, x1) if y in 'gk' else (z0, z1); n = max(2, round((b - a) / 0.62))
        for i in range(n): k.yerles(*yer[y](a + (b - a) * (i + 0.5) / n)).cubuk((0, g - 0.07, -0.05), (0, g - 0.07, 0.14), 0.05, M_AHSAP, n=6)
    for y, u, ne in parca: k.yerles(*yer[y](u)); kapi(k, min(1.6, g - 0.25)) if ne == 'kapi' else pencere(k, min(1.35, g - 0.85))
    k.yerles(); u = g + 0.12; ox, oz = (x0 + x1) / 2, (z0 + z1) / 2; ex, ez = (x1 - x0) / 2 - 0.3, (z1 - z0) / 2 - 0.25
    if 'l' in dam: k.cubuk((ox - ex * 0.7, u + 0.13, oz - ez * 0.3), (ox - ex * 0.7 + 0.7, u + 0.13, oz - ez * 0.3), 0.13, M_TAS, n=10)
    if 'k' in dam: k.kutu(ox + ex - 0.4, ox + ex, oz - ez, oz - ez + 0.36, u - 0.02, u + 0.28, m).kutu(ox + ex - 0.3, ox + ex - 0.1, oz - ez + 0.09, oz - ez + 0.27, u + 0.2, u + 0.285, M_KOYU)
    if 's' in dam: k.kutu(ox - 0.1, ox + min(1.1, ex), oz - ez * 0.2, oz + ez * 0.8, u - 0.02, u + 0.025, M_BEZ)
    if 'm' in dam: k.kutu(ox - ex, ox - ex + 0.6, oz + ez - 0.55, oz + ez, u - 0.02, u + 0.08, M_AHSAP).kutu(ox - ex + 0.08, ox - ex + 0.52, oz + ez - 0.47, oz + ez - 0.08, u, u + 0.085, M_KOYU)
def evler(ad, yon, *liste):
    k = Kutle()
    for a in liste: ev(k, *a[:5], **a[5])
    k.nesne(ad, K_DUVAR, yon=yon)
N0, N1, G0, G1, B0, B1, D0, D1 = sz(0) - 1, zg(0), zk(14), sz(14) + 1, -15, -13.5, 14.25, 16   # dış evlerin arka ve ön yüzleri

# Kuzey sırası
evler('Ev_Kuzey_1', 'kuzey', (B0, -10.5, N0, za(0), 2.3, dict(dam='k')))
evler('Ev_Kuzey_2', 'kuzey', (-10.5, -5.2, N0, N1, 2.95, dict(dam='ls', kiris='g', parca=(('g', -8.0, 'kapi'), ('g', -9.6, 'pencere'), ('g', -6.4, 'pencere')))))
evler('Ev_Kuzey_3', 'kuzey', (-5.2, 0.4, N0, N1, 2.45, dict(dam='k', kiris='g', parca=(('g', -0.6, 'kapi'), ('g', -4.4, 'pencere')))))
evler('Ev_Kuzey_4', 'kuzey', (0.4, 6.75, N0, N1, 2.8, dict(dam='ms', kiris='g', parca=(('g', 2.6, 'kapi'), ('g', 1.2, 'pencere'), ('g', 5.6, 'pencere')))))
evler('Ev_Kuzey_5', 'kuzey', (bx(15, 15)[0], D1, N0, zg(2), 2.6, dict(dam='kl', kiris='g', parca=(('g', 10.0, 'kapi'), ('g', 11.6, 'pencere')))), (6.75, bx(15, 15)[0], N0, zg(1), 1.9, dict(kiris='g', parca=(('g', 7.5, 'pencere'),))))
# Güney sırası
evler('Ev_Guney_1', 'guney', (B0, -10.5, za(13), G1, 2.3, dict(dam='l')))
evler('Ev_Guney_2', 'guney', (-10.5, -4.6, G0, G1, 2.6, dict(dam='ks', kiris='k', parca=(('k', -6.2, 'kapi'), ('k', -8.4, 'pencere')))))
evler('Ev_Guney_3', 'guney', (-4.6, 1.2, G0, G1, 2.9, dict(dam='m', kiris='k', parca=(('k', -1.2, 'kapi'), ('k', 0.4, 'pencere')))))
evler('Ev_Guney_4', 'guney', (1.2, bx(16, 16)[0], G0, G1, 2.4, dict(dam='ls', kiris='k', parca=(('k', 6.6, 'kapi'), ('k', 4.0, 'pencere'), ('k', 8.6, 'pencere')))))
evler('Ev_Guney_5', 'guney', (bx(16, 16)[0], D1, zk(13), G1, 2.7, dict(dam='k', kiris='kb', parca=(('k', 11.0, 'pencere'),))))
# Batı sırası: köşe evleri (kuzeyden / güneyden bakınca alçalır), kasaba kapısının iki yanı
evler('Ev_Bati_1', 'kuzey', (B0, -10.5, za(0), zg(3), 2.05, dict(dam='sk', kiris='gd', parca=(('d', sz(2), 'kapi'), ('g', -11.7, 'pencere')))))
evler('Ev_Bati_2', 'bati', (B0, B1, zg(3), -1.95, 2.5, dict(dam='m', kiris='d', parca=(('d', sz(5) + 0.1, 'pencere'),))))
evler('Ev_Bati_3', 'bati', (B0, B1, 1.95, zk(12), 2.4, dict(kiris='d', parca=(('d', sz(10), 'kapi'),))))
evler('Ev_Bati_4', 'guney', (B0, -10.5, zk(12), za(13), 2.0, dict(dam='s', kiris='kd', parca=(('k', -12.0, 'pencere'), ('d', sz(12) + 0.5, 'pencere')))))
# Doğu sırası: han kapısının iki yanı
evler('Ev_Dogu_1', 'kuzey', (bx(18, 18)[0], D1, zg(2), zg(3), 2.0, dict(kiris='gb')))
evler('Ev_Dogu_2', 'dogu', (D0, D1, zg(3), -2.0, 2.4, dict(dam='k', kiris='b', parca=(('b', sz(4) + 0.1, 'pencere'),))))
evler('Ev_Dogu_3', 'dogu', (D0, D1, 2.0, zk(12), 2.5, dict(dam='l', kiris='b', parca=(('b', sz(10), 'kapi'),))))
evler('Ev_Dogu_4', 'guney', (bx(18, 18)[0], D1, zk(12), zk(13), 2.05, dict(kiris='kb')))
# İç evler
a, b = bx(5, 7)
evler('Ev_Ic_1', 'ic', (a, b, zk(3), za(4), 1.9, dict(dam='ls', kiris='kd', parca=(('k', -5.6, 'kapi'), ('k', -4.0, 'pencere'), ('d', sz(3) + 0.3, 'pencere')))))
evler('Ev_Ic_2', 'ic', (bx(4, 4)[0], b, za(4), zg(6), 1.7, dict(dam='km', kiris='gd', parca=(('g', -4.6, 'kapi'), ('g', -6.6, 'pencere')))))
evler('Ev_Ic_3', 'ic', (*bx(11, 12), zk(3), zg(4), 1.85, dict(dam='s', kiris='kb', parca=(('k', 3.3, 'pencere'), ('b', sz(3) + 0.7, 'kapi')))))
a, b = bx(12, 15)
evler('Ev_Ic_4', 'ic', (a, b, zk(7), za(8), 1.7, dict(dam='kl', kiris='kd', parca=(('k', 6.4, 'kapi'), ('k', 8.0, 'pencere')))))
evler('Ev_Ic_5', 'ic', (a, b, za(8), zg(10), 1.9, dict(dam='sm', kiris='gb', parca=(('g', 5.4, 'kapi'), ('g', 7.6, 'pencere'), ('b', sz(9) + 0.6, 'pencere')))))
evler('Ev_Ic_6', 'ic', (*bx(5, 7), zk(9), zg(11), 1.9, dict(dam='lsk', kiris='gkd', parca=(('k', -4.4, 'kapi'), ('k', -5.9, 'pencere'), ('g', -5.2, 'pencere'), ('d', sz(10), 'pencere')))))

# Kemerli geçit: Ev_Ic_3 ile Ev_Ic_4'ün arasında, iki altıgen açıklık
x0, x1 = bant(12); zo = (sz(5) + sz(6)) / 2; r = (zk(7) - zg(4)) / 2; k = Kutle()
k.yay(x0 + 0.03, x1 - 0.03, zo, r - 0.03, r + 0.34, 0.75, M_TAS, n=14)
for i in (-1, 1): a = zo + i * r; k.kutu(x0 - 0.04, x1 + 0.04, min(a - i * 0.09, a + i * 0.1), max(a - i * 0.09, a + i * 0.1), 0, 0.78, M_TAS)
k.kutu(x0 - 0.02, x1 + 0.02, zo - 0.14, zo + 0.14, 0.75 + r - 0.06, 0.75 + r + 0.4, M_UST).nesne('Kemerli_Gecit', K_DUVAR, yon='ic')

# Han kapısı (doğu ucu): taş taç kapı, iki yanında yuvarlak payanda
k = Kutle(); k.kutu(D0, D1, -2.0, 2.0, 0, 2.8, M_TAS).kutu(D0 - 0.08, D1, -2.06, 2.06, 2.8, 2.98, M_UST).kutu(D0 - 0.05, D0 + 0.1, -2.0, 2.0, 0, 0.3, M_UST)
for i in (-1, 1): k.silindir(D0, i * SATIR, 0.46, 0, 2.3, M_TAS, n=14).silindir(D0, i * SATIR, 0.5, 2.3, 2.42, M_UST, n=14).silindir(D0, i * SATIR, 0.46, 2.42, 2.75, M_TAS, r_ust=0.05, n=14)
k.yay(D0 - 0.05, D0 + 0.02, 0, 0, 0.66, 1.15, M_AHSAP, basik=1.15, dolu=True).yay(D0 - 0.13, D0 + 0.02, 0, 0.66, 0.84, 1.15, M_UST, basik=1.15)
k.kutu(D0 - 0.05, D0 + 0.02, -0.66, 0.66, 0, 1.15, M_AHSAP).kutu(D0 - 0.055, D0, -0.015, 0.015, 0, 1.85, M_KOYU)
for i in (-1, 1): k.kutu(D0 - 0.13, D0 + 0.02, min(i * 0.66, i * 0.84), max(i * 0.66, i * 0.84), 0, 1.15, M_UST)
for y in (0.35, 0.95): k.kutu(D0 - 0.075, D0, -0.64, 0.64, y, y + 0.09, M_DEMIR)
k.kutu(D0 + 0.15, D1 - 0.2, -1.8, 1.8, 2.97, 3.0, M_TOPRAK).nesne('Han_Kapisi', K_DUVAR, yon='dogu')
# Kasaba kapısı (batı ucu): kerpiç duvar, iki kanatlı tahta kapı
k = Kutle(); k.kutu(B0 + 0.5, B1, -1.95, -1.1, 0, 2.1, M_SIVA).kutu(B0 + 0.5, B1, 1.1, 1.95, 0, 2.1, M_SIVA).kutu(B0 + 0.45, B1 + 0.05, -1.95, 1.95, 2.1, 2.24, M_AHSAP)
k.kutu(B1 - 0.5, B1 - 0.42, -1.1, 1.1, 0, 2.1, M_AHSAP).kutu(B1 - 0.43, B1 - 0.41, -0.02, 0.02, 0, 2.1, M_KOYU)
for i in (-1, 1): k.kutu(B1 - 0.55, B1 + 0.05, min(i * 1.0, i * 1.16), max(i * 1.0, i * 1.16), 0, 2.1, M_AHSAP)
k.kutu(B1 - 0.42, B1 - 0.3, -0.75, 0.75, 0.95, 1.1, M_AHSAP).nesne('Kasaba_Kapisi', K_DUVAR, yon='bati')

# Evlerin yanında artan yarım altıgenler: taş seki ve küp (yürünmez, yolu daraltmaz)
def m_seki(): k = Kutle(); k.kutu(0.02, 0.44, -0.4, 0.4, 0.3, 0.4, M_UST).kutu(0.05, 0.38, -0.36, -0.18, 0, 0.3, M_TAS).kutu(0.05, 0.38, 0.18, 0.36, 0, 0.3, M_TAS); return k.ag('Sablon_Seki')
def m_kup():
    k = Kutle()
    for z, u in ((-0.17, 1.0), (0.2, 0.75)):
        for r0, r1, y0, y1 in ((0.1, 0.2, 0, 0.22), (0.2, 0.17, 0.22, 0.42), (0.17, 0.09, 0.42, 0.54), (0.09, 0.12, 0.54, 0.62)): k.silindir(0.27, z, r0 * u, y0 * u, y1 * u, M_KIREMIT, r_ust=r1 * u, n=12)
        k.silindir(0.27, z, 0.085 * u, 0.61 * u, 0.625 * u, M_KOYU, n=12)
    return k.ag('Sablon_Kup')
SEKI, KUP = m_seki(), m_kup()
for i, (x, t, aci, m, kol, yon) in enumerate((
        (bx(5, 7)[1], 3, 0, KUP, 'ic', ''), (bx(5, 7)[1], 5, 0, SEKI, 'ic', ''), (bx(5, 7)[1], 9, 0, SEKI, 'ic', ''), (bx(5, 7)[0], 10, 180, KUP, 'ic', ''), (bx(12, 12)[0], 10, 180, KUP, 'ic', ''),
        (bx(12, 15)[1], 9, 0, SEKI, 'ic', ''), (bx(11, 12)[1], 3, 0, SEKI, 'ic', ''), (B1, 5, 0, KUP, 'bati', ''), (B1, 9, 0, SEKI, 'bati', ''), (D0, 4, 180, SEKI, 'dogu', ''), (D0, 10, 180, KUP, 'dogu', '')), 1):
    koy('Kenar_%s_%d' % ('Seki' if m is SEKI else 'Kup', i), m, K_DUVAR, (x, sz(t)), aci, yon=kol)

# ───────── Eşyalar (başlangıç noktası altıgenin ortası; iki altıgenlikte ikisinin ortası) ─────────
def m_tezgah(tur):
    """İki altıgenlik pazar tezgâhı: tahta sergi, dört direk, çizgili bez tente. Müşteri güneyde. tur 0: meyve ve çömlek, 1: kumaş ve baharat"""
    k = Kutle(); X = 1.12
    k.kutu(-X, X, -0.24, 0.36, 0.72, 0.79, M_AHSAP).kutu(-X + 0.04, X - 0.04, 0.3, 0.34, 0.12, 0.72, M_AHSAP)
    for x in (-X + 0.05, 0, X - 0.05): k.kutu(x - 0.04, x + 0.04, -0.2, -0.12, 0, 0.72, M_AHSAP).kutu(x - 0.04, x + 0.04, 0.24, 0.32, 0, 0.72, M_AHSAP)
    for x in (-X, X): k.cubuk((x, 0, -0.33), (x, 1.98, -0.33), 0.035, M_AHSAP, n=6).cubuk((x, 0, 0.4), (x, 1.7, 0.4), 0.035, M_AHSAP, n=6)
    n = 8; e = 2 * (X + 0.1) / n; q = [(-0.41, 1.99), (0.0, 1.8), (0.42, 1.68), (0.43, 1.52)]          # tente: ortası hafif sarkık, önü saçaklı
    for i in range(n):
        x = -X - 0.1 + e * i; m = (M_BEZ, M_SIVA)[i % 2]
        for (z0, y0), (z1, y1) in zip(q, q[1:]):
            d = Vector((y0 - y1, z1 - z0)).normalized(); c = [(x, y0, z0), (x + e, y0, z0), (x + e, y1, z1), (x, y1, z1)]; k.yuz(c, m, (0, d.y, d.x)); k.yuz([(a, b - 0.02 * d.y, c_ - 0.02 * d.x) for a, b, c_ in c], m, (0, -d.y, -d.x))
    if tur == 0:
        for i, m in enumerate((M_KIREMIT, M_CIM, M_CUVAL)):
            x = -0.86 + 0.52 * i; k.kutu(x - 0.22, x + 0.22, -0.16, 0.3, 0.79, 0.9, M_AHSAP).silindir(x, 0.07, 0.19, 0.9, 1.0, m, r_ust=0.07, n=10)
        for x, z, u in ((0.62, -0.05, 1.0), (0.92, 0.0, 0.8), (0.76, 0.22, 0.6)): k.silindir(x, z, 0.12 * u, 0.79, 0.79 + 0.24 * u, M_KIREMIT, r_ust=0.13 * u, n=10).silindir(x, z, 0.06 * u, 0.79 + 0.24 * u, 0.79 + 0.36 * u, M_KIREMIT, r_ust=0.08 * u, n=10)
    else:
        for i, m in enumerate((M_BEZ, M_MAVI, M_SIVA, M_CIM)): x = -0.92 + 0.21 * i; k.cubuk((x, 0.88, -0.2), (x, 0.88, 0.3), 0.09, m, n=8)
        for i, m in enumerate((M_BEZ, M_SIVA)): k.cubuk((-0.8 + 0.22 * i, 1.03, -0.18), (-0.8 + 0.22 * i, 1.03, 0.28), 0.085, m, n=8)
        for x, z, m in ((0.2, -0.05, M_KIREMIT), (0.5, 0.12, M_CUVAL), (0.8, -0.05, M_CIM)): k.silindir(x, z, 0.12, 0.79, 0.88, M_AHSAP, r_ust=0.17, n=10).silindir(x, z, 0.15, 0.88, 0.99, m, r_ust=0.02, n=10)
    return k.ag('Sablon_Tezgah_%d' % tur)
def m_araba():
    """İki tekerlekli kağnı, oku yere dayalı (hayvansız); kasada çuvallar."""
    k = Kutle(); dy = 0.43; ek = Matrix.Rotation(math.radians(-13), 4, 'Y'); ox = 0.35; k.yerles(ox, 0, dy, ek=ek)
    k.kutu(-0.75, 0.72, -0.29, 0.29, 0.06, 0.12, M_AHSAP).kutu(-1.62, 0.72, -0.04, 0.04, 0.0, 0.08, M_AHSAP)
    for z in (-0.27, 0.27):
        for x in (-0.7, -0.24, 0.22, 0.68): k.kutu(x - 0.025, x + 0.025, z - 0.025, z + 0.025, 0.1, 0.5, M_AHSAP)
        for y in (0.26, 0.44): k.kutu(-0.75, 0.73, z - 0.02, z + 0.02, y, y + 0.07, M_AHSAP)
    for x in (-0.74, 0.72): k.kutu(x - 0.02, x + 0.02, -0.27, 0.27, 0.2, 0.32, M_AHSAP)
    k.kutu(-1.6, -1.52, -0.3, 0.3, -0.01, 0.07, M_AHSAP)             # boyunduruk
    k.yerles(ox, 0, dy).cubuk((0, 0, -0.41), (0, 0, 0.41), 0.045, M_AHSAP)
    for z in (-0.37, 0.37):
        k.cubuk((0, 0, z - 0.035), (0, 0, z + 0.035), 0.43, M_AHSAP, n=18, hucre=3).cubuk((0, 0, z - 0.055), (0, 0, z + 0.055), 0.1, M_DEMIR, n=10)
    for x, z, a in ((-0.42, -0.04, 10), (0.02, 0.03, 60), (0.44, -0.02, 130)): cuval(k.yerles(ox, 0, dy, ek=ek @ Matrix.Translation((x, -z, 0.12)) @ Matrix.Rotation(a, 4, 'Z')), 0.19, 0.5, n=10)
    return k.ag('Sablon_Araba')
def m_cesme():
    """Meydan çeşmesi: taş gövde, doğuya bakan kemerli niş, önünde yalak."""
    k = Kutle(); k.kutu(-0.46, 0.0, -0.5, 0.5, 0, 1.55, M_TAS).kutu(-0.49, 0.04, -0.54, 0.54, 1.55, 1.67, M_UST).kutu(-0.4, -0.05, -0.42, 0.42, 1.67, 1.76, M_TAS)
    k.yay(-0.02, 0.012, 0, 0, 0.3, 0.85, M_KOYU, basik=1.15, dolu=True).kutu(-0.02, 0.012, -0.3, 0.3, 0.4, 0.85, M_KOYU).yay(-0.02, 0.05, 0, 0.3, 0.4, 0.85, M_UST, basik=1.12)
    for i in (-1, 1): k.kutu(-0.02, 0.05, min(i * 0.3, i * 0.4), max(i * 0.3, i * 0.4), 0.4, 0.85, M_UST)
    k.cubuk((0, 0.78, 0), (0.17, 0.75, 0), 0.03, M_DEMIR).cubuk((0.165, 0.75, 0), (0.18, 0.35, 0), 0.015, M_SU, n=6)
    k.kutu(0, 0.5, -0.48, 0.48, 0, 0.12, M_TAS).kutu(0.4, 0.5, -0.48, 0.48, 0.12, 0.44, M_UST).kutu(0.02, 0.4, -0.48, -0.38, 0.12, 0.44, M_UST).kutu(0.02, 0.4, 0.38, 0.48, 0.12, 0.44, M_UST).kutu(0.02, 0.4, -0.38, 0.38, 0.12, 0.35, M_SU)
    return k.ag('Sablon_Cesme')
def m_kuyu():
    k = Kutle(); n = 12
    for i in range(n):                                      # bilezik taşları
        a0, a1 = [2 * math.pi * (i + u) / n for u in (0.02, 0.98)]; h = 0.58 + 0.02 * (i % 3); ic_, d = 0.36, 0.58
        N = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a)); o = (a0 + a1) / 2
        k.yuz([N(d, a0, 0), N(d, a1, 0), N(d, a1, h), N(d, a0, h)], M_TAS, (math.cos(o), 0, math.sin(o))); k.yuz([N(ic_, a0, h), N(ic_, a1, h), N(d, a1, h), N(d, a0, h)], M_UST, (0, 1, 0)); k.yuz([N(ic_, a0, 0.1), N(ic_, a1, 0.1), N(ic_, a1, h), N(ic_, a0, h)], M_TAS, (-math.cos(o), 0, -math.sin(o)))
        k.yuz([N(ic_, a0, h), N(d, a0, h), N(d, a0, 0), N(ic_, a0, 0)], M_DUVAR, (math.sin(a0), 0, -math.cos(a0))); k.yuz([N(ic_, a1, h), N(d, a1, h), N(d, a1, 0), N(ic_, a1, 0)], M_DUVAR, (-math.sin(a1), 0, math.cos(a1)))
    k.silindir(0, 0, 0.37, 0.05, 0.2, M_KOYU, n=12)
    for z in (-0.47, 0.47): k.kutu(-0.05, 0.05, z - 0.05, z + 0.05, 0.55, 1.45, M_AHSAP)
    k.cubuk((0, 1.32, -0.6), (0, 1.32, 0.6), 0.06, M_AHSAP).cubuk((0, 1.32, 0), (0, 0.98, 0), 0.015, M_CUVAL, n=6).silindir(0, 0, 0.09, 0.76, 0.98, M_AHSAP, r_ust=0.12, n=10).cubuk((0, 1.32, 0.6), (0.2, 1.2, 0.6), 0.02, M_DEMIR, n=6)
    return k.ag('Sablon_Kuyu')
def m_cuval(tur):
    k = Kutle()
    for i, (x, z, y, r) in enumerate(((-0.27, -0.22, 0, 0.23), (0.24, -0.26, 0, 0.22), (-0.26, 0.26, 0, 0.22), (0.27, 0.22, 0, 0.23), (0.0, 0.0, 0.4, 0.21))[:5 - tur]): cuval(k.yerles(x, z, y, aci=70 * i), r, 0.56 if y == 0 else 0.48, n=10)
    return k.ag('Sablon_Cuval_%d' % tur)
def m_odun():
    k = Kutle(); r = 0.095
    for y in range(4):                                      # üst üste odunlar, iki yanda kazık
        for i in range(6 - y % 2): x = (i - (5 - y % 2) / 2) * 0.19; b = zar.uniform(-0.03, 0.03); k.cubuk((x, r + y * 0.168, -0.38 + b), (x, r + y * 0.168, 0.38 + b), r * zar.uniform(0.88, 1), M_AHSAP, n=8)
    for x in (-0.61, 0.61):
        for z in (-0.25, 0.25): k.kutu(x - 0.03, x + 0.03, z - 0.03, z + 0.03, 0, 0.9, M_AHSAP)
    return k.ag('Sablon_Odun')
def m_duvarcik():
    k = Kutle()                                             # üstü yıkık bahçe duvarı
    for z0, z1, h in ((-0.6, -0.32, 0.72), (-0.32, 0.06, 1.0), (0.06, 0.34, 0.86), (0.34, 0.6, 0.5)): k.kutu(-0.2, 0.2, z0, z1, 0, h, M_SIVA)
    k.kutu(-0.23, 0.23, -0.62, 0.62, 0, 0.25, M_TAS).kutu(0.28, 0.48, 0.15, 0.38, 0, 0.13, M_SIVA, aci=25); return k.ag('Sablon_Duvarcik')
def m_moloz(tur):
    k = Kutle(); d = random.Random(tur + 3); k.cokgen([(0.66 * u * math.cos(a), 0.66 * u * math.sin(a)) for a, u in ((-2 * math.pi * i / 11, d.uniform(0.8, 1.02)) for i in range(11))], 0.008, M_MOLOZ)
    for i in range(9): a, q, b = d.uniform(0, 6.28), d.uniform(0.1, 0.5), d.uniform(0.08, 0.15); x, z = q * math.cos(a), q * math.sin(a); k.kutu(x - b, x + b, z - b * 0.7, z + b * 0.7, 0, b * d.uniform(0.6, 1.0), (M_SIVA, M_TAS)[i % 3 == 0], aci=d.uniform(0, 90))
    return k.ag('Sablon_Moloz_%d' % tur)
def m_camur(tur):
    k = Kutle(); d = random.Random(tur + 40)
    for r, y, m in ((0.72, 0.007, M_CAMUR), (0.42, 0.010, M_SU)): k.cokgen([(r * u * math.cos(a), r * u * math.sin(a)) for a, u in ((-2 * math.pi * i / 14, d.uniform(0.82, 1.0)) for i in range(14))], y, m)
    return k.ag('Sablon_Camur_%d' % tur)
def yukari(me):                                             # yere serili tek yüzler yukarı baksın
    for f in me.polygons:
        if f.normal.z < -0.9 and me.vertices[f.vertices[0]].co.z > 0.004 and len(f.vertices) > 8: f.flip()
    return me

SABLON = {'tezgah': [m_tezgah(0), m_tezgah(1)], 'araba': [m_araba()], 'cesme': [m_cesme()], 'kuyu': [m_kuyu()], 'fici': [m_fici(i) for i in range(3)], 'sandik': [m_sandik(i) for i in range(3)],
          'cuval': [m_cuval(0), m_cuval(1)], 'odun': [m_odun()], 'alcak-duvar': [m_duvarcik()], 'moloz': [yukari(m_moloz(i)) for i in range(3)], 'camur': [yukari(m_camur(i)) for i in range(3)]}
AD = {'tezgah': 'Tezgah', 'araba': 'Yuk_Arabasi', 'cesme': 'Cesme', 'kuyu': 'Kuyu', 'fici': 'Fici', 'sandik': 'Sandik', 'cuval': 'Cuval', 'odun': 'Odun', 'alcak-duvar': 'Alcak_Duvar', 'moloz': 'Moloz', 'camur': 'Camur'}
say, biten = {}, set()
for h, e in sorted(P.ESYALAR.items(), key=lambda a: (a[0][1], a[0][0])):
    if h in biten: continue
    n = e['k']; i = say[n] = say.get(n, 0) + 1; hs = [h]
    if n in ('tezgah', 'araba'): hs.append((h[0] + 1, h[1])); biten.add(hs[1]); assert P.ESYALAR[hs[1]]['k'] == n
    aci = 180 if n == 'tezgah' and h[1] > 7 else {'moloz': 73 * i, 'camur': 61 * i, 'cuval': 40 * i, 'fici': 0, 'sandik': 0}.get(n, 0)
    ids = [P.ESYALAR[x]['id'] for x in hs]
    koy('%s_%d' % (AD[n], i), SABLON[n][(i - 1) % len(SABLON[n])], K_ESYA, (sum(sx(*x) for x in hs) / len(hs), sz(h[1])), aci, k=n, altigen=' '.join(ids), siper=e['siper'])

# ───────── Denetim: eşya altıgenini, ev kendi bandını taşmasın ─────────
bpy.context.view_layer.update()
def tasma(x, z, hs): return min(max(abs(x - sx(*h)), abs(x - sx(*h)) / 2 + abs(z - sz(h[1])) * math.sqrt(3) / 2) for h in hs) - YARI
for o in K_ESYA.objects:
    hs = [st(i) for i in o['altigen'].split()]; q = [o.matrix_world @ v.co for v in o.data.vertices]; m = max(tasma(p.x, -p.y, hs) for p in q)
    if m > 0.005: print('TASMA %s: %.3f' % (o.name, m))
    if min(p.z for p in q) < -0.02 or min(p.z for p in q) > 0.02: print('YERDE DEGIL %s: %.3f' % (o.name, min(p.z for p in q)))
ACIK = [h for h in ZS - DUVAR]
for o in K_DUVAR.objects:                                   # asker duvara değmesin: tabanı 0,6, gövdesi 0,3
    m = min(math.hypot(p.x - sx(*h), -p.y - sz(h[1])) - (0.6 if p.z < 0.3 else 0.3) for p in (o.matrix_world @ v.co for v in o.data.vertices) if p.z < 1.9 for h in ACIK)
    if m < 0: print('DAR %s: %.3f' % (o.name, m))

P.bitir(goz=((-13.0, 2.5, 1.2), (0, 0.6, -0.6)))
