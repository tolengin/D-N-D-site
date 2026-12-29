# -*- coding: utf-8 -*-
"""
Savaş seslerinin adayları (2026-12-29): internetten CC0 kayıtlar, tür başına 3-4 seçenek. Kullanıcı kulakla seçer.
Bu dosya ikinci tur: savrulma, çıkış, topuz, kritik, öldüren. Seçilen tarif vurus_sesi.py'ye taşınır.
Girdi:  gorseller/ses-ham/vurus/   (fs-<no>: freesound.org/s/<no>; len-*: lentikula; ken-*: Kenney; freesound-kaynak.json)
Çıktı:  gorseller/ses-aday/2-<tür>-<harf>.mp3 ve dinle-2.html (çift tıklanır)
Çalıştırma (proje klasöründe):  python araclar/ses_aday.py [tür ...]
"""
import json, shutil, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from vurus_sesi import KOK, SR, al, gum, kar, guc, dil, sinir, mp3
CIK = KOK / 'gorseller/ses-aday'


# İkinci tur (2026-12-29). İlk turda seçilenler araclar/vurus_sesi.py'de. Her tür: ad, eşlik eden ses (ses/v-<ad>), eşlik kaç ms sonra gelir (oyundaki zamanlama), adaylar
def sav(ad, hiz=1, kaz=1, tepe=.1, sure=.4, alt=0): return al(ad, hiz, kaz, once=tepe, sure=sure, alt=alt)      # savrulma: en güçlü yeri başlangıçtan "tepe" sn sonra, tam vuruştan önce


TUR = {
 'savur-hafif': ('Savrulma: hançer, yumruk, pençe', 'hancer', 120, .13, [
    ('Kısa ve ince hava', lambda: kar(sav('fs-389590', tepe=.08, sure=.25))),
    ('Çok kısa, yumuşak', lambda: kar(sav('fs-59988', tepe=.06, sure=.2, alt=180))),
    ('İnce sopa savrulması', lambda: kar(sav('fs-485279', tepe=.07, sure=.3, alt=90)))]),
 'savur': ('Savrulma: kılıç, topuz, sopa', 'kilic', 150, .13, [
    ('Dolgun hava', lambda: kar(sav('fs-60013', tepe=.09, sure=.36))),
    ('Gerçek kılıç hareketi', lambda: kar(sav('fs-395265', tepe=.06, sure=.4))),
    ('Temiz ve hızlı', lambda: kar(sav('fs-507466', tepe=.11, sure=.35)))]),
 'savur-agir': ('Savrulma: büyük kılıç, balta', 'balta', 190, .14, [
    ('Ağır, gerçek', lambda: kar(sav('fs-542017', tepe=.14, sure=.45))),
    ('Kalın, geniş', lambda: kar(sav('fs-475135', tepe=.15, sure=.5, alt=70))),
    ('Yavaş ve derin', lambda: kar(sav('fs-60013', .62, 1, .14, .55), sav('fs-542017', .8, .5, .14, .4)))]),
 'yay': ('Yayın bırakılması', 'ok', 380, .16, [
    ('Uzun yay, gerçek', lambda: kar(sav('fs-394179', tepe=.02, sure=.25))),
    ('Kiriş ve ok', lambda: kar(sav('fs-443832', tepe=.02, sure=.4))),
    ('Kiriş ve uçan ok', lambda: kar(sav('fs-384917', tepe=.02, sure=.3, alt=110), dil('fs-391444', .42, .85, kaz=.45, gec=.03)))]),
 'arbalet': ('Arbaletin ateşlenmesi', 'ok', 380, .16, [
    ('Tetik ve kiriş, kısa', lambda: kar(sav('fs-384906', tepe=.03, sure=.35))),
    ('Tok, tahta gövdeli', lambda: kar(sav('fs-246015', tepe=.03, sure=.5))),
    ('Ağır arbalet', lambda: kar(dil('fs-249810', .61, 1.2, alt=70)))]),
 'cik-ates': ('Ateş büyüsünün çıkışı', 'ates', 450, .14, [
    ('Alev parlar', lambda: kar(dil('fs-530355', .04, .68, alt=80, sonus=.3))),
    ('Harlayan alev, yumuşak', lambda: kar(dil('fs-475879', .06, .9, alt=80, sonus=.4))),
    ('Güçlü alev savruluşu', lambda: kar(dil('fs-260554', .1, 1., alt=80, sonus=.4)))]),
 'cik-buz': ('Buz büyüsünün çıkışı', 'buz', 450, .14, [
    ('Buzlu rüzgâr', lambda: kar(dil('fs-691005', .1, .9, alt=80, sonus=.4))),
    ('Donan kristal', lambda: kar(dil('fs-880760', .08, .85, sonus=.4))),
    ('İnce ve kısa', lambda: kar(dil('fs-160420', 0, .55, sonus=.3)))]),
 'cik-simsek': ('Şimşek büyüsünün çıkışı', 'simsek', 450, .14, [
    ('Gerçek elektrik', lambda: kar(dil('tiny-sok', 0, .6, sonus=.25))),
    ('Kısa patlayan şok', lambda: kar(dil('com-zap', 0, .6, alt=80, sonus=.3))),
    ('Yükselen elektrik', lambda: kar(dil('fs-535955', .15, .8, sonus=.3)))]),
 'buyu-cik': ('Öbür büyülerin çıkışı', 'buyu', 450, .14, [
    ('Büyülü rüzgâr', lambda: kar(dil('fs-715784', .13, .8, alt=80, sonus=.3))),
    ('Yumuşak, sakin', lambda: kar(dil('fs-876167', .1, 1., sonus=.4))),
    ('Tiz, parlak', lambda: kar(dil('fs-420676', .08, .8, sonus=.4)))]),
 'topuz': ('Topuz, çekiç (vuruş)', '', 0, .2, [
    ('Etli, tok darbe', lambda: kar(al('fs-176545', once=.004, sure=.5), al('ken-punch-0', kaz=.5), oda=.1)),
    ('Sert, kemiğe vuran', lambda: kar(al('fs-360302', once=.03, sure=.4), al('ken-punch-2', kaz=.8), oda=.12)),
    ('Zırha inen demir', lambda: kar(al('tiny-cekic', .7, .5, sure=.45), al('fs-147290', kaz=.9, once=.03, sure=.3), al('ken-punch-1', kaz=.6), oda=.15)),
    ('Silah tokuşur gibi', lambda: kar(dil('fs-541990', .31, .8, .9), al('ken-punch-2', .9, .7), oda=.12))]),
 'kritik': ('Kritik vuruşun ek sesi (kılıçla birlikte)', '+kilic', 0, .17, [
    ('Kırılan, tok yumruk', lambda: kar(al('fs-399183', once=.01, sure=.5), gum(80, 36, .25, .5), oda=.15)),
    ('Kısa demir çınlaması', lambda: kar(al('fs-270588', .9, .7, sure=.6), al('ken-punch-0', .8, .8), oda=.2)),
    ('Parlak kesik', lambda: kar(dil('fs-706204', .09, 1., sonus=.5), al('ken-low', kaz=.5, once=.02, sure=.5)))]),
 'oldur': ('Öldüren vuruşun ek sesi (kılıçla birlikte)', '+kilic', 0, .17, [
    ('Derin, boğuk gümleme', lambda: kar(al('ken-low', .8, 1, once=.02, sure=1), al('ken-punch-0', .65, .9), oda=.3)),
    ('Güçlü darbe, uzun', lambda: kar(dil('fs-855910', 0, 1.8, sonus=.9))),
    ('Yere çöken gövde', lambda: kar(al('ken-punch-1', .7, .9), dil('fs-504626', .4, 1.4, kaz=.7, gec=.05, sonus=.5), al('ken-low', kaz=.6, once=.02, sure=.7), oda=.15))]),
}


def bir(a):
    t, i = a; y = TUR[t][4][i][1](); y = sinir(y * TUR[t][3] / guc(y))      # aynı türün adayları eşit güçte duyulsun, yoksa yüksek olan iyi sanılır
    yol = CIK / f'2-{t}-{"abcd"[i]}.mp3'; mp3(y, yol)
    n = 441; e = np.sqrt((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1)); F, f = abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / SR)
    return f'{yol.stem:16s} {len(y) / SR:4.2f} sn · ilk ses {np.nonzero(e > .3 * e.max())[0][0] * 10:3d} ms · tepe {e.argmax() * 10:4d} ms · en yüksek {abs(y).max():.2f} · güç {guc(y):.3f} · kalın %{100 * F[f < 200].sum() / F.sum():2.0f} · {yol.stat().st_size // 1024} KB'


if __name__ == '__main__':
    CIK.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as ex: print(*ex.map(bir, [(t, i) for t in TUR if not sys.argv[1:] or t in sys.argv[1:] for i in range(len(TUR[t][4]))]), sep='\n')
    veri = [dict(k=t, ad=v[0], es=v[1].strip('+'), ara=v[2], l=[x[0] for x in v[4]], yok=t.startswith('savur')) for t, v in TUR.items()]
    for ad in {v['es'] for v in veri} - {''}: shutil.copy(KOK / f'ses/v-{ad}.mp3', CIK / f'es-{ad}.mp3')
    (CIK / 'dinle-2.html').write_bytes((KOK / 'araclar/ses_dinle.html').read_text(encoding='utf8').replace('/*VERI*/[]', json.dumps(veri, ensure_ascii=False)).encode('utf8'))
