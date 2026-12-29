# -*- coding: utf-8 -*-
"""
Savaş alanının sesleri. Vuruşlar gerçek kayıtlardan, kullanıcı kulakla seçti (2026-12-29): kılıç, büyük kılıç, balta, hançer, ok, yumruk, dört büyü, iyileşme.
Mızrak, sopa, pençe, düşme aynı havaya getirildi. Savrulma, yay, arbalet, büyünün çıkışı, topuz, kritik, öldüren hâlâ eski; adayları araclar/ses_aday.py'de.
Girdi:  gorseller/ses-ham/vurus/   (hepsi CC0; kaynakları ses/LISANS.txt'de. fs-<no>: freesound.org/s/<no>, len-: lentikula, ken-: Kenney)
Çıktı:  ses/v-<ad>.mp3   (adlar savas/sahne.js SESLER ile aynı)
Çalıştırma (proje klasöründe):  python araclar/vurus_sesi.py      Gerekenler: numpy, imageio-ffmpeg
"""
import pathlib, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, imageio_ffmpeg
KOK = pathlib.Path(__file__).resolve().parent.parent
HAM, CIK, FF, SR = KOK / 'gorseller/ses-ham/vurus', KOK / 'ses', imageio_ffmpeg.get_ffmpeg_exe(), 44100
GUC = .2
rast, bellek = np.random.default_rng(7), {}


def ham(ad):
    if ad not in bellek:
        r = subprocess.run([FF, '-v', 'error', '-i', str(next(HAM.glob(ad + '.*'))), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        bellek[ad] = np.frombuffer(r, np.float32).astype(float)
    return bellek[ad]


def suz(x, alt=0, ust=0):                                    # alt Hz'in altını, ust Hz'in üstünü yumuşakça keser
    n = len(x) + 2048; F, f = np.fft.rfft(x, n), np.fft.rfftfreq(n, 1 / SR)
    if alt: F *= 1 / np.sqrt(1 + (alt / np.maximum(f, 1)) ** 4)
    if ust: F *= 1 / np.sqrt(1 + (f / ust) ** 4)
    return np.fft.irfft(F, n)[:len(x)]


def al(ad, hiz=1, kaz=1, gec=0, alt=0, ust=0, once=.004, sure=.6):      # ham ses; tepesi tam vuruş anına gelsin diye önü kırpılır. once: tepeden önce kalan (sn)
    x = ham(ad); t = int(np.argmax(abs(x))); x = x[max(0, t - int(once * SR * hiz)):]
    x = np.interp(np.arange(0, len(x) - 1, hiz), np.arange(len(x)), x)[:int(sure * SR)]; n = min(len(x), 60); x[:n] *= np.linspace(0, 1, n)
    x = suz(x, alt, ust); return gec, x / max(1e-6, abs(x).max()) * kaz


def dil(ad, bas, son, hiz=1, kaz=1, gec=0, alt=0, ust=0, giris=.004, sonus=.15):   # kaydın bas-son (sn) arası; al() tepeyi kendi bulur, bu elle verilen yeri alır
    x = ham(ad)[int(bas * SR):int(son * SR)]; x = np.interp(np.arange(0, len(x) - 1, hiz), np.arange(len(x)), x)
    a, b = min(len(x), int(giris * SR) + 1), min(len(x), int(sonus * SR)); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b) ** 1.5
    x = suz(x, alt, ust); return gec, x / abs(x).max() * kaz


def gum(f0, f1, sure, kaz=1, gec=0):                         # tok gövde: hızla kalınlaşan ve sönen ses
    t = np.arange(int(sure * 3 * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t / .03)
    return gec, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / sure * 1.7) * np.minimum(1, t / .002) * kaz


def cit(sure, alt, ust, kaz=1, gec=0):                       # kısa hışırtı: değme anının çatırtısı
    t = np.arange(int(sure * 5 * SR)) / SR; x = suz(rast.standard_normal(len(t)), alt, ust) * np.exp(-t / sure); return gec, x / abs(x).max() * kaz


def hava(sure, f0, f1, tepe=.6, kaz=1, gec=0):               # havayı yaran silah: gürültü, tizliği f0'dan f1'e çıkar, tepe anında en yüksek
    n = int(sure * SR); t = np.arange(n) / n; x, y, l, b = rast.standard_normal(n), np.zeros(n), 0., 0.
    f = 2 * np.sin(np.pi * np.minimum((f0 + (f1 - f0) * t ** 2) / SR, .2)); z = np.where(t < tepe, (t / tepe) ** 2, ((1 - t) / (1 - tepe)) ** 1.5)
    for i in range(n): l += f[i] * b; b += f[i] * (x[i] - l - .9 * b); y[i] = b
    y *= z; return gec, y / abs(y).max() * kaz


def kar(*k, bas=0, oda=0, tepe=.89, kalin=0):                # katmanları üst üste koyar. bas: doyum (kalınlık), oda: taş oda yankısı, kalin: 200 Hz altının payı (küçük hoparlör orayı çalamaz; pay büyürse vuruş orada duyulmaz)
    n = max(int(g * SR) + len(x) for g, x in k) + int((.45 if oda else .03) * SR); y = np.zeros(n)
    for g, x in k: i = int(g * SR); y[i:i + len(x)] += x
    if kalin:
        for _ in range(6): F, f = abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(n, 1 / SR); q = F[f < 200].sum() / F.sum(); a = suz(y, ust=200); y = y + a * (np.sqrt(kalin / q * (1 - q) / (1 - kalin)) - 1) * .8
    if bas: y = np.tanh(y * bas) / np.tanh(bas)
    if oda:
        t = np.arange(int(.42 * SR)) / SR; h = suz(rast.standard_normal(len(t)), 250, 3200) * np.exp(-t / .1); h[:int(.012 * SR)] = 0; h /= np.sqrt((h ** 2).sum())
        m = n + len(h); y = y + oda * np.fft.irfft(np.fft.rfft(y, m) * np.fft.rfft(h, m), m)[:n]
    s = np.nonzero(abs(y) > .004 * abs(y).max())[0][-1] + 1; y = y[:s]; q = min(len(y), 900); y[-q:] *= np.linspace(1, 0, q); return y / abs(y).max() * tepe


def titre(f, sure, kaz=1, gec=0):                             # saplanan okun sapı: hızla sönen titreşim
    t = np.arange(int(sure * 3 * SR)) / SR; return gec, np.sin(2 * np.pi * f * t) * (.5 + .5 * np.sin(2 * np.pi * 27 * t)) * np.exp(-t / sure * 2) * kaz


def cizir(sure, kaz=1, gec=0):                               # şimşek: rastgele kesilen tiz çıtırtı
    t = np.arange(int(sure * SR)) / SR; k = np.repeat(rast.random(len(t) // 180 + 1) > .45, 180)[:len(t)]; x = suz(rast.standard_normal(len(t)) * k, 1800, 9000) * np.exp(-t / sure * 2.5); return gec, x / abs(x).max() * kaz


SAVUR = {                                                    # havayı yaran silah, gerilen yay, elden çıkan büyü
 'savur-hafif': lambda: kar(hava(.13, 800, 3600), al('swish-9', 1.25, .5, .03), oda=.1, tepe=.38),
 'savur': lambda: kar(hava(.22, 300, 1900), al('swish-7', .85, .5, .07), oda=.15, tepe=.45),
 'savur-agir': lambda: kar(hava(.38, 140, 1100), gum(70, 45, .16, .3, .14), al('swish-3', .7, .5, .16), oda=.2, tepe=.6),
 'yay': lambda: kar(gum(170, 85, .09, 1), al('wood_03', .85, .5), hava(.2, 700, 2600, .25, .45), oda=.2, tepe=.6, kalin=.5),
 'arbalet': lambda: kar(al('item_misc_04', .8, .9), al('wood_05', .7, .8, .012), gum(190, 80, .08, .9, .012), al('metal-small2', .9, .4, .03), hava(.14, 900, 3200, .2, .4, .02), oda=.2, tepe=.65, kalin=.4),
 'buyu-cik': lambda: kar(al('magic1', .85, .8, once=.15, sure=.6), hava(.35, 300, 1800, .5, .5), oda=.35, tepe=.5),
}
DEGIS = {                                                    # silahın değmesi: gerçek kayıtlar, kullanıcının seçtikleri (2026-12-29)
 'kilic': lambda: kar(al('fs-420674', once=.03), al('fs-442769', kaz=.35, sure=.3), gum(120, 50, .14, .5), oda=.12),
 'buyukkilic': lambda: kar(dil('fs-547042', 0, 1.2, .7, sonus=.5), al('fs-270588', .55, .35, sure=.8), al('ken-low', kaz=.8, once=.02, sure=.8), oda=.35),
 'balta': lambda: kar(al('fs-385966', .95, 1, once=.03), al('wood_03', .6, .5), oda=.15),
 'hancer': lambda: kar(al('fs-179222', once=.05, sure=.4), oda=.1),
 'topuz': lambda: kar(gum(105, 40, .3, 1.2), al('metal-ringing', .72, .55, sure=.4), al('chainmail2', .7, .7), al('item_stone_01', .9, .4), cit(.016, 500, 5000, .5), bas=1.8, oda=.36, kalin=.58),
 'ok': lambda: kar(al('fs-205938', once=.05, sure=.5), oda=.1),
 'yumruk': lambda: kar(al('fs-390462', kaz=1, once=.02), al('ken-punch-0', kaz=.7), cit(.01, 400, 3000, .35), oda=.12),
 'ates': lambda: kar(dil('fs-186932', 1.8, 3.9, sonus=1.1), gum(80, 32, .35, .4)),
 'buz': lambda: kar(dil('fs-709888', .52, 2.2, sonus=.8), gum(110, 50, .15, .4)),
 'simsek': lambda: kar(dil('fs-535952', .3, 2.3, sonus=1), dil('heavyzap', 0, .7, kaz=.7), al('ken-low', kaz=.6, once=.02, sure=.8)),
 'buyu': lambda: kar(dil('len-ruzgar-4', 1.1, 2.9, sonus=.8), dil('fs-413224', .31, 1.2, kaz=.6)),
 # seçilenlerin havasına getirilenler (kullanıcı ayrıca seçmedi)
 'mizrak': lambda: kar(al('fs-205938', .72, .7, once=.05, sure=.5), al('fs-179222', .8, .9, once=.05, sure=.4), oda=.12),
 'sopa': lambda: kar(al('fs-464498', once=.03, sure=.4), al('wood_03', .82, .6), oda=.12),
 'pence': lambda: kar(al('hayvan', kaz=1, once=.03, sure=.4), al('fs-420674', 1.25, .55, once=.02, sure=.25), oda=.1),
}
USTE = {                                                     # vuruşun üstüne binen: kritik parlak ve çınlayan, öldüren kalın ve uzun; dus: gövde yere iner
 'kritik': lambda: kar(al('sword-unsheathe5', .8, .9, sure=.5), al('metal-ringing', 1.1, .7, .01, sure=.5), al('metal-ringing', .6, .4, sure=.6), gum(75, 32, .4, 1), bas=1.4, oda=.5, tepe=.8, kalin=.38),
 'oldur': lambda: kar(gum(62, 25, .8, 1.3), al('metal-ringing', .45, .6, sure=.6), al('stones_02', .6, .4, .05), al('sword-unsheathe5', .6, .5, sure=.5), hava(.7, 900, 150, .1, .35, .05), bas=1.7, oda=.6, tepe=.88, kalin=.6),
 'dus': lambda: kar(dil('fs-504626', .4, 1.4, sonus=.5), al('ken-punch-2', .8, .5), oda=.12, tepe=.8),
}


def guc(y):                                                  # kulağa gelen güç: 180 Hz üstünün en yüksek 60 ms'lik ortalaması
    z = suz(y, 180) ** 2; n = int(.06 * SR); k = np.cumsum(np.concatenate([[0], z, np.zeros(n)])); return np.sqrt((k[n:] - k[:-n]).max() / n)


def sinir(y): return np.where(abs(y) > .7, np.sign(y) * (.7 + .28 * np.tanh((abs(y) - .7) / .28)), y)      # .7 üstünü yumuşakça bastırır, ses kırpılmaz


def mp3(y, yol): subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '96k', str(yol)], input=y.astype(np.float32).tobytes(), check=True)


def yaz(a):
    ad, y = a; yol = CIK / f'v-{ad}.mp3'; mp3(y, yol)
    F, f = abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / SR); u = f > 180
    return f"{ad:11s} {len(y) / SR:.2f} sn · tepe {abs(y).max():.2f} · güç {guc(y):.3f} · renk {(F * f)[u].sum() / F[u].sum():5.0f} Hz · kalın %{100 * F[f < 200].sum() / F.sum():3.0f} · {yol.stat().st_size // 1024} KB"


if __name__ == '__main__':
    # her vuruş aynı güçte (GUC), iyileşme daha sakin
    l = [(a, f()) for a, f in SAVUR.items()] + [(a, sinir((y := f()) * GUC / guc(y))) for a, f in DEGIS.items()] + [(a, f()) for a, f in USTE.items()]
    y = kar(dil('len-iyi-1', .3, 2.4, giris=.08, sonus=.9)); l.append(('iyiles', sinir(y * .13 / guc(y))))
    with ThreadPoolExecutor(3) as ex: print(*ex.map(yaz, l), sep='\n')
