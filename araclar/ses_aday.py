# -*- coding: utf-8 -*-
"""
Savaş seslerinin adayları (2026-12-29): internetten CC0 kayıtlar, tür başına 3-4 seçenek. Kullanıcı kulakla seçer.
Bu dosya üçüncü tur: buz büyüsünün çıkışı ve öldüren vuruş. Seçilen tarif vurus_sesi.py'ye taşınır.
Girdi:  gorseller/ses-ham/vurus/   (fs-<no>: freesound.org/s/<no>; len-*: lentikula; ken-*: Kenney; freesound-kaynak.json)
Çıktı:  gorseller/ses-aday/3-<tür>-<harf>.mp3 ve dinle-3.html (çift tıklanır)
Çalıştırma (proje klasöründe):  python araclar/ses_aday.py [tür ...]
"""
import json, shutil, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from vurus_sesi import KOK, SR, al, gum, kar, guc, dil, sinir, mp3
CIK = KOK / 'gorseller/ses-aday'


# Üçüncü tur (2026-12-29); seçilenler vurus_sesi.py'ye taşınır. Her tür: ad, eşlik eden ses (ses/v-<ad>; + ile başlarsa aynı anda), kaç ms sonra gelir (oyundaki zamanlama), güç, adaylar
TUR = {
 'cik-buz': ('Buz büyüsünün çıkışı', 'buz', 450, .14, [
    ('Buzlu rüzgâr', lambda: kar(dil('fs-844260', .9, 1.75, alt=150, giris=.12, sonus=.4))),
    ('Donduran nefes', lambda: kar(dil('fs-519438', .55, 1.4, giris=.05, sonus=.4))),
    ('Donup çatırdayan buz', lambda: kar(dil('fs-396447', 2.45, 3.2, giris=.03, sonus=.35))),
    ('Büyülü rüzgâr ve buz kırığı', lambda: kar(dil('fs-715784', .13, .8, alt=80, sonus=.3), dil('fs-536807', .19, .9, kaz=.45, sonus=.4)))]),
 'oldur': ('Öldüren vuruşun ek sesi (kılıçla birlikte)', '+kilic', 0, .17, [
    ('Taş salonda yankılanan darbe', lambda: kar(dil('fs-701308', 0, 1.7, sonus=1.1))),
    ('Derin film darbesi', lambda: kar(dil('fs-671375', 0, 1.5, sonus=.8), al('ken-punch-0', .8, .5), oda=.15)),
    ('Kısa ve sert, yankısız', lambda: kar(al('fs-94778', .85, 1, once=.03, sure=.45), al('ken-punch-2', .7, .7))),
    ('Kritiğin daha ağırı: parlak kesik uzar', lambda: kar(dil('fs-706204', .09, 1.5, .78, sonus=.9), al('ken-low', .8, .9, once=.02, sure=.9), al('ken-punch-1', .75, .6), oda=.25))]),
}


def bir(a):
    t, i = a; y = TUR[t][4][i][1](); y = sinir(y * TUR[t][3] / guc(y))      # aynı türün adayları eşit güçte duyulsun, yoksa yüksek olan iyi sanılır
    yol = CIK / f'3-{t}-{"abcd"[i]}.mp3'; mp3(y, yol)
    n = 441; e = np.sqrt((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1)); F, f = abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / SR)
    return f'{yol.stem:16s} {len(y) / SR:4.2f} sn · ilk ses {np.nonzero(e > .3 * e.max())[0][0] * 10:3d} ms · tepe {e.argmax() * 10:4d} ms · en yüksek {abs(y).max():.2f} · güç {guc(y):.3f} · kalın %{100 * F[f < 200].sum() / F.sum():2.0f} · {yol.stat().st_size // 1024} KB'


if __name__ == '__main__':
    CIK.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as ex: print(*ex.map(bir, [(t, i) for t in TUR if not sys.argv[1:] or t in sys.argv[1:] for i in range(len(TUR[t][4]))]), sep='\n')
    veri = [dict(k=t, ad=v[0], es=v[1].strip('+'), ara=v[2], l=[x[0] for x in v[4]], yok=t == 'oldur') for t, v in TUR.items()]
    for ad in {v['es'] for v in veri} - {''}: shutil.copy(KOK / f'ses/v-{ad}.mp3', CIK / f'es-{ad}.mp3')
    (CIK / 'dinle-3.html').write_bytes((KOK / 'araclar/ses_dinle.html').read_text(encoding='utf8').replace('/*VERI*/[]', json.dumps(veri, ensure_ascii=False)).encode('utf8'))
