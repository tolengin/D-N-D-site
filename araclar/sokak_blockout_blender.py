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
from ev_parca import *                          # aşağıdaki zar ve M_SU bunun üstüne yazılır
zar = random.Random(7)
M_SU = malzeme('ZB_Su_Duz', (0.13, 0.20, 0.25), puruz=0.2)      # birikinti ve yalak: zindan havuzunun derin suyu değil
M_CAMUR = malzeme('ZB_Camur', (0.15, 0.115, 0.085), puruz=0.5)
def zk(t): return sz(t) - DUZ                   # satırın düz duvar bandı: kuzey ve güney yüzü
def zg(t): return sz(t) + DUZ
def za(t): return (sz(t) + sz(t + 1)) / 2       # iki satırın arası: bitişik evlerin sınırı
def bx(s0, s1): return bant(s0)[0], bant(s1)[1]

# ───────── Zemin: toprak taban, ana sokakta ve meydanda taş döşeme ─────────
k = Kutle(); k.kutu(-16.6, 17.6, sz(0) - 2.6, sz(14) + 2.6, -0.3, 0, M_TOPRAK); k.nesne('Zemin_Toprak', K_ZEMIN)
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

# ───────── Evler: kirişli açık sıva, kiremit ve saz çatı (ev_parca.py) ─────────
N0, N1, G0, G1, B0, B1, D0, D1 = sz(0) - 2.2, zg(0), zk(14), sz(14) + 2.2, -16.2, -13.5, 14.25, 17.2   # dış evlerin arka ve ön yüzleri
K, KB, KC, SZ_, SB = M_KIREMIT, M_KIREMIT_B, M_KIREMIT_C, M_SAZ, M_SIVA_B
# Kuzey sırası (ön yüzü güneye). eksen z: kalkanı sokağa bakar
ev('Kuzey_1', 'kuzey', (-10.5, -7.3, N0, N1), 2.75, 'z', 'g', (('g', -7.95, 'kapi'), ('g', -9.7, 'ust', 1), ('g', -8.2, 'ust')), kat=1.75, cati_m=K, baca=((-0.35, 0.3),), cati_isik=True)
ev('Kuzey_2', 'kuzey', (-7.3, -4.4, N0, N1), 2.15, 'x', 'g', (('g', -5.9, 'kapi'), ('g', -6.8, 'pencere', 1)), m=SB, cati_m=KB, egim=0.8, pencereli=((0.45, -1),), baca=((-0.6, -0.3),))
ev('Kuzey_3', 'kuzey', (-4.4, -2.0, N0, N1), 3.05, 'z', 'g', (('g', -3.95, 'kapi'), ('g', -3.75, 'ust'), ('g', -2.65, 'ust', 1)), kat=1.8, cati_m=KC, egim=1.0)
ev('Kuzey_4', 'kuzey', (-2.0, 1.6, N0, N1), 1.95, 'x', 'g', (('g', 0.1, 'kapi'), ('g', 1.0, 'pencere', 1)), m=SB, cati_m=SZ_, egim=0.95, tip='yarim', o=0.3, baca=((0.5, 0.0),))
ev('Kuzey_5', 'kuzey', (1.6, 4.2, N0, N1), 2.8, 'z', 'g', (('g', 3.2, 'kapi'), ('g', 2.3, 'pencere'), ('g', 2.25, 'ust', 1), ('g', 3.5, 'ust')), kat=1.75, cati_m=K, egim=0.95, baca=((-0.3, -0.35),))
ev('Kuzey_6', 'kuzey', (4.2, 6.75, N0, N1), 2.3, 'x', 'g', (('g', 5.95, 'kapi'), ('g', 5.05, 'pencere')), cati_m=KB, egim=0.8, pencereli=((0.0, -1),))
ev('Kuzey_7', 'kuzey', (6.75, bx(15, 15)[0], N0, zg(1)), 1.75, 'z', 'g', (('g', 7.5, 'pencere', 1),), m=SB, cati_m=SZ_, o=0.2)
ev('Kuzey_8', 'kuzey', (bx(15, 15)[0], bx(18, 18)[0], N0, zg(2)), 2.7, 'z', 'gb', (('g', 10.0, 'kapi'), ('g', 11.5, 'pencere', 1), ('g', 9.3, 'ust'), ('g', 10.5, 'ust', 1), ('g', 11.7, 'ust')), kat=1.75, tas_alt=True, cati_m=K, egim=0.85, baca=((-0.2, 0.4),), cati_isik=True)
ev('Kuzey_9', 'kuzey dogu', (bx(18, 18)[0], D1, N0, zg(3)), 2.2, 'z', 'gb', (('b', sz(3) - 0.1, 'pencere'),), m=SB, tip='kirma', cati_m=KC, egim=0.8)
ev('Kose_KB', 'kuzey bati', (B0, -10.5, N0, zg(3)), 2.35, 'z', 'dg', (('d', sz(2), 'kapi'), ('d', sz(3) + 0.2, 'pencere', 1), ('g', -11.9, 'pencere')), tip='yarim', cati_m=KB, egim=0.75, baca=((0.3, 0.3),))
# Güney sırası (ön yüzü kuzeye)
ev('Guney_1', 'guney', (-10.5, -7.4, G0, G1), 2.2, 'x', 'k', (('k', -7.95, 'pencere', 1),), m=SB, cati_m=K, egim=0.8, baca=((0.55, 0.3),))
ev('Guney_2', 'guney', (-7.4, -4.6, G0, G1), 2.85, 'z', 'k', (('k', -6.4, 'kapi'), ('k', -5.3, 'pencere'), ('k', -6.7, 'ust', 1), ('k', -5.3, 'ust')), kat=1.75, cati_m=KC, egim=0.95)
ev('Guney_3', 'guney', (-4.6, -1.9, G0, G1), 2.0, 'x', 'k', (), cati_m=SZ_, tip='yarim', o=0.3)
ev('Guney_4', 'guney', (-1.9, 1.2, G0, G1), 2.3, 'x', 'k', (('k', -0.9, 'kapi'), ('k', 0.3, 'pencere', 1)), m=SB, cati_m=KB, egim=0.85, pencereli=((-0.1, 1),), baca=((0.6, -0.2),))
ev('Guney_5', 'guney', (1.2, 3.9, G0, G1), 2.9, 'z', 'k', (('k', 3.1, 'kapi'), ('k', 2.0, 'pencere'), ('k', 1.95, 'ust'), ('k', 3.15, 'ust', 1)), kat=1.8, cati_m=K, egim=0.95, baca=((0.3, 0.35),))
ev('Guney_6', 'guney', (3.9, 6.9, G0, G1), 2.1, 'x', 'k', (('k', 6.2, 'kapi'), ('k', 4.8, 'pencere', 1)), cati_m=KC, egim=0.85)
ev('Guney_7', 'guney', (6.9, bx(16, 16)[0], G0, G1), 2.8, 'z', 'k', (('k', 8.6, 'kapi'), ('k', 7.6, 'ust', 1), ('k', 8.9, 'ust')), m=SB, kat=1.75, cati_m=KB, egim=0.9)
ev('Guney_8', 'guney', (bx(16, 16)[0], bx(18, 18)[0], zk(13), G1), 2.2, 'z', 'kb', (('k', 11.0, 'pencere', 1),), cati_m=SZ_, tip='yarim', o=0.28)
ev('Kose_GD', 'guney dogu', (bx(18, 18)[0], D1, zk(12), G1), 2.4, 'z', 'kb', (), m=SB, tip='kirma', cati_m=K, egim=0.8, baca=((0.1, 0.3),))
ev('Kose_GB', 'guney bati', (B0, -10.5, zk(12), G1), 2.25, 'x', 'kd', (('k', -12.0, 'pencere'), ('d', sz(12) + 0.55, 'pencere', 1)), tip='yarim', cati_m=KC, egim=0.75, baca=((-0.3, 0.3),))
# Batı ve doğu sırası: kapıların iki yanı
ev('Bati_1', 'bati', (B0, B1, zg(3), -1.95), 2.6, 'x', 'd', (('d', sz(5) + 0.1, 'ust', 1), ('d', sz(5) + 0.1, 'pencere')), kat=1.7, cati_m=K, egim=0.9)
ev('Bati_2', 'bati', (B0, B1, 1.95, zk(12)), 2.2, 'z', 'd', (('d', sz(10), 'kapi'), ('d', sz(9) - 0.1, 'pencere', 1)), m=SB, cati_m=SZ_, tip='yarim', egim=0.85, o=0.28)
ev('Dogu_1', 'dogu', (D0, D1, zg(3), -2.0), 2.5, 'z', 'b', (('b', sz(4) + 0.1, 'pencere', 1),), cati_m=KB, egim=0.85, baca=((0.2, -0.3),))
ev('Dogu_2', 'dogu', (D0, D1, 2.0, zk(12)), 2.7, 'z', 'b', (('b', sz(10), 'kapi'), ('b', sz(9) + 0.1, 'ust', 1), ('b', sz(10) + 0.3, 'ust')), kat=1.75, m=SB, cati_m=KC, egim=0.85, pencereli=((0.1, -1),))
# İç evler: çatıları kırma, arkalarını saçaktan fazla gizlemezler. yon yok: alçalmazlar
IC = 1.7; a, b = bx(5, 7)
ev('Ic_1', '', (a, b, zk(3), zg(6)), IC + 0.05, 'z', 'kdgb', (('k', -5.6, 'kapi'), ('k', -4.0, 'pencere', 1), ('d', sz(3) + 0.3, 'pencere'), ('d', sz(5) + 0.3, 'pencere', 1), ('g', -4.6, 'kapi')), tip='kirma', cati_m=K, egim=0.8, o=0.2, baca=((-0.2, 0.25),))
ev('Ic_2', '', (bx(4, 4)[0], a, za(4), zg(6)), 1.45, 'z', 'gbk', (('g', -7.5, 'pencere'),), m=SB, tip='kirma', cati_m=SZ_, egim=0.75, o=0.16)
ev('Ic_3', '', (*bx(11, 12), zk(3), zg(4)), IC, 'x', 'kbg', (('k', 3.3, 'pencere', 1), ('b', sz(3) + 0.7, 'kapi')), m=SB, tip='kirma', cati_m=KC, egim=0.85, o=0.2)
a, b = bx(12, 15); o = (a + b) / 2 - 0.1
ev('Ic_4', '', (a, o, zk(7), zg(10)), IC + 0.1, 'z', 'kgb', (('k', 5.0, 'kapi'), ('g', 5.2, 'kapi'), ('b', sz(9) + 0.6, 'pencere', 1), ('b', sz(8), 'pencere')), tip='kirma', cati_m=KB, egim=0.9, o=0.2, baca=((0.3, 0.3),))
ev('Ic_5', '', (o, b, zk(7), zg(10)), IC - 0.1, 'z', 'kgd', (('k', 7.6, 'pencere', 1), ('g', 7.6, 'pencere', 1), ('d', sz(8) + 0.6, 'kapi')), m=SB, tip='kirma', cati_m=SZ_, egim=0.9, o=0.2)
ev('Ic_6', '', (*bx(5, 7), zk(9), zg(11)), IC + 0.05, 'x', 'kgdb', (('k', -4.4, 'kapi'), ('k', -5.9, 'pencere', 1), ('g', -5.2, 'pencere'), ('d', sz(10), 'pencere', 1)), tip='kirma', cati_m=KC, egim=0.85, o=0.2, baca=((0.0, -0.3),))

# Kemerli geçit: Ev_Ic_3 ile Ev_Ic_4'ün arasında, iki altıgen açıklık
x0, x1 = bant(12); zo = (sz(5) + sz(6)) / 2; r = (zk(7) - zg(4)) / 2; k = Kutle()
k.yay(x0 + 0.03, x1 - 0.03, zo, r - 0.03, r + 0.34, 0.75, M_TAS, n=14)
for i in (-1, 1): a = zo + i * r; k.kutu(x0 - 0.04, x1 + 0.04, min(a - i * 0.09, a + i * 0.1), max(a - i * 0.09, a + i * 0.1), 0, 0.78, M_TAS)
k.kutu(x0 - 0.02, x1 + 0.02, zo - 0.14, zo + 0.14, 0.75 + r - 0.06, 0.75 + r + 0.4, M_UST).nesne('Kemerli_Gecit', K_DUVAR)

# Han kapısı (doğu ucu): taş taç kapı, iki yanında külahlı payanda, üstünde kiremit çatı
k = Kutle(); k.kutu(D0, D1, -2.0, 2.0, 0, 2.8, M_TAS).kutu(D0 - 0.08, D1, -2.06, 2.06, 2.8, 2.98, M_UST).kutu(D0 - 0.05, D0 + 0.1, -2.0, 2.0, 0, 0.3, M_UST)
for i in (-1, 1): k.silindir(D0, i * SATIR, 0.46, 0, 2.5, M_TAS, n=14).silindir(D0, i * SATIR, 0.52, 2.5, 2.62, M_UST, n=14)
k.yay(D0 - 0.05, D0 + 0.02, 0, 0, 0.66, 1.15, M_AHSAP, basik=1.15, dolu=True).yay(D0 - 0.13, D0 + 0.02, 0, 0.66, 0.84, 1.15, M_UST, basik=1.15)
k.kutu(D0 - 0.05, D0 + 0.02, -0.66, 0.66, 0, 1.15, M_AHSAP).kutu(D0 - 0.055, D0, -0.015, 0.015, 0, 1.85, M_KOYU)
for i in (-1, 1): k.kutu(D0 - 0.13, D0 + 0.02, min(i * 0.66, i * 0.84), max(i * 0.66, i * 0.84), 0, 1.15, M_UST)
for y in (0.35, 0.95): k.kutu(D0 - 0.075, D0, -0.64, 0.64, y, y + 0.09, M_DEMIR)
k.nesne('Han_Kapisi', K_DUVAR, yon='dogu')
k = Kutle(); cati(k, (D0 + 0.25, D1, -2.0, 2.0), 2.98, 'z', 'kirma', 0.85, M_KIREMIT_B, 0.2, baca=((-0.5, 0.3), (0.5, 0.3))); k.yerles()
for i in (-1, 1): k.silindir(D0, i * SATIR, 0.62, 2.62, 3.6, M_KIREMIT_B, r_ust=0.03, n=14)
k.nesne('Cati_Han', K_DUVAR, yon='dogu')
# Kasaba kapısı (batı ucu): taş duvar, iki kanatlı tahta kapı, üstünde küçük çatı
k = Kutle(); k.kutu(B1 - 1.2, B1, -1.95, -1.1, 0, 2.1, M_TAS).kutu(B1 - 1.2, B1, 1.1, 1.95, 0, 2.1, M_TAS)
k.kutu(B1 - 0.5, B1 - 0.42, -1.1, 1.1, 0, 2.1, M_AHSAP).kutu(B1 - 0.43, B1 - 0.41, -0.02, 0.02, 0, 2.1, M_KOYU)
for i in (-1, 1): k.kutu(B1 - 0.55, B1 + 0.05, min(i * 1.0, i * 1.16), max(i * 1.0, i * 1.16), 0, 2.1, M_AHSAP_K)
for i in (-1, 1): k.kiris((B1 - 0.02, 1.5, i * 1.05), (B1 - 0.02, 2.1, i * 0.5), 0.12, 0.1, (1, 0, 0), M_AHSAP_K)
k.kutu(B1 - 0.42, B1 - 0.3, -0.75, 0.75, 0.95, 1.1, M_AHSAP_K).nesne('Kasaba_Kapisi', K_DUVAR, yon='bati')
k = Kutle(); cati(k, (B1 - 1.2, B1, -1.95, 1.95), 2.3, 'z', 'besik', 0.95, K, 0.25, ahsap=False); k.yerles().kutu(B1 - 1.2, B1 + 0.05, -1.95, 1.95, 2.1, 2.3, M_AHSAP_K); k.nesne('Cati_Kasaba', K_DUVAR, yon='bati')

# Duvar meşaleleri: dört yolun ağzında; alev sitede canlı çizilir, ışığı sahne.js MESALE verir
MESALE = []
def mesale(i, x, z, aci, yon='', y=1.45):
    k = Kutle(); k.kutu(-0.02, 0.04, -0.07, 0.07, y - 0.32, y - 0.02, M_DEMIR).cubuk((0.02, y - 0.25, 0), (0.24, y - 0.08, 0), 0.025, M_DEMIR, n=6).cubuk((0.22, y - 0.3, 0), (0.27, y + 0.08, 0), 0.045, M_AHSAP_K, n=7).silindir(0.265, 0, 0.065, y + 0.02, y + 0.12, M_DEMIR, r_ust=0.085, n=8)
    k.silindir(0.27, 0, 0.07, y + 0.1, y + 0.34, M_ALEV, r_ust=0.01, n=7).nesne('Mesale_%d' % i, K_DUVAR, (x, z), aci, dis=1, **({'yon': yon} if yon else {})); a = math.radians(aci); MESALE.append((x + 0.5 * math.cos(a), y + 0.3, z - 0.5 * math.sin(a)))
mesale(1, B1, -1.5, 0, 'bati'); mesale(2, D0, 2.35, 180, 'dogu'); mesale(3, -2.96, sz(4) + 0.25, 0, y=1.0); mesale(4, 4.4, zk(7), 90, y=1.0); mesale(5, -3.6, zg(11), 270, y=1.0); mesale(6, 6.9, zg(0), 270, 'kuzey')

# Evlerin yanında artan yarım altıgenler: taş seki ve yağmur fıçısı (yürünmez, yolu daraltmaz)
def m_seki(): k = Kutle(); k.kutu(0.02, 0.44, -0.4, 0.4, 0.3, 0.4, M_UST).kutu(0.05, 0.38, -0.36, -0.18, 0, 0.3, M_TAS).kutu(0.05, 0.38, 0.18, 0.36, 0, 0.3, M_TAS); return k.ag('Sablon_Seki')
def m_kup(): k = Kutle(); varil(k.yerles(0.3, 0, 0, aci=20), 0.72, 0.25, n=12, kapak=False); k.yerles().silindir(0.3, 0, 0.19, 0.6, 0.64, M_SU, n=12); return k.ag('Sablon_Yagmur_Ficisi')      # saçağın altında yağmur fıçısı
SEKI, KUP = m_seki(), m_kup()
for i, (x, t, aci, m, kol, yon) in enumerate((
        (bx(5, 7)[1], 3, 0, KUP, 'ic', ''), (bx(5, 7)[1], 5, 0, SEKI, 'ic', ''), (bx(5, 7)[1], 9, 0, SEKI, 'ic', ''), (bx(5, 7)[0], 10, 180, KUP, 'ic', ''), (bx(12, 12)[0], 10, 180, KUP, 'ic', ''),
        (bx(12, 15)[1], 9, 0, SEKI, 'ic', ''), (bx(11, 12)[1], 3, 0, SEKI, 'ic', ''), (B1, 5, 0, KUP, 'bati', ''), (B1, 9, 0, SEKI, 'bati', ''), (D0, 4, 180, SEKI, 'dogu', ''), (D0, 10, 180, KUP, 'dogu', '')), 1):
    koy('Kenar_%s_%d' % ('Seki' if m is SEKI else 'Fici', i), m, K_DUVAR, (x, sz(t)), aci, **({} if kol == 'ic' else {'yon': kol}))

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
    m = min((math.hypot(p.x - sx(*h), -p.y - sz(h[1])) - (0.6 if p.z < 0.3 else 0.3) for p in (o.matrix_world @ v.co for v in o.data.vertices) if p.z < 1.9 for h in ACIK), default=1)
    if m < 0: print('DAR %s: %.3f' % (o.name, m))

P.bitir(mesale=MESALE, goz=((-13.0, 2.5, 1.2), (0, 0.6, -0.6)))
