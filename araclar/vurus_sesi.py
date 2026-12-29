# -*- coding: utf-8 -*-
"""
Savaş alanının vuruş sesleri. Tarz: "Ağır" (üç aday arasından kullanıcı seçti, 2026-12-29); her silahın kendi sesi var.
Girdi:  gorseller/ses-ham/vurus/   (CC0 paketler: OpenGameArt "80 CC0 RPG SFX", "Swishes Sound Pack", "RPG Sound Pack";
        opengameart.org/content/ 80-cc0-rpg-sfx · swishes-sound-pack · rpg-sound-pack; ses/LISANS.txt'de yazılı)
Çıktı:  ses/v-<ad>.mp3   (adlar savas/sahne.js SESLER ile aynı)
Çalıştırma (proje klasöründe):  python araclar/vurus_sesi.py      Gerekenler: numpy, imageio-ffmpeg

Bir vuruş üç katmandır: tok gövde (kalın, hesapla üretilir) + malzeme (çelik, tahta, kumaş, taş) + çatırtı (kısa ve tiz).
Silahı ayıran malzemedir: hançer kısa ve ince, balta tahta ve taş, topuz çınlayan demir, asa kuru tahta, ok saplanıp titrer.
"""
import pathlib, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, imageio_ffmpeg
KOK = pathlib.Path(__file__).resolve().parent.parent
HAM, CIK, FF, SR = KOK / 'gorseller/ses-ham/vurus', KOK / 'ses', imageio_ffmpeg.get_ffmpeg_exe(), 44100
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
DEGIS = {                                                    # silahın değmesi
 'kilic': lambda: kar(gum(120, 42, .26, 1.1), al('blade_03', .82, .7, sure=.3), al('metal_03', .8, .3, sure=.3), al('cloth-heavy', .7, .5), cit(.018, 900, 7000, .6), bas=1.7, oda=.32, kalin=.55),
 'hancer': lambda: kar(gum(170, 72, .10, .9), al('blade_01', 1.2, .9, sure=.13), al('blade_02', 1.3, .5, .02, sure=.12), al('cloth-heavy', 1.15, .4), cit(.007, 2200, 9000, .6), bas=1.5, oda=.2, kalin=.4),
 'buyukkilic': lambda: kar(gum(95, 34, .38, 1.2), al('blade_03', .62, .8, sure=.45), al('metal_03', .58, .55, .015, sure=.45), al('cloth-heavy', .55, .6), cit(.028, 600, 6000, .6), bas=1.9, oda=.42, kalin=.6),
 'balta': lambda: kar(gum(100, 38, .32, 1.2), al('wood_03', .5, .9), al('item_stone_01', .7, .6), al('blade_02', .62, .4, .008, sure=.25), cit(.022, 350, 3800, .7), bas=2, oda=.36, kalin=.58),
 'topuz': lambda: kar(gum(105, 40, .3, 1.2), al('metal-ringing', .72, .55, sure=.4), al('chainmail2', .7, .7), al('item_stone_01', .9, .4), cit(.016, 500, 5000, .5), bas=1.8, oda=.36, kalin=.58),
 'sopa': lambda: kar(gum(135, 58, .18, .9), al('wood_03', .82, 1), al('wood_05', .75, .8, .006), al('cloth-heavy', .9, .4), cit(.009, 800, 4500, .4), bas=1.5, oda=.26, kalin=.45),
 'mizrak': lambda: kar(gum(140, 55, .2, 1), al('wood_05', .85, .5), al('blade_01', .8, .6, sure=.2), al('cloth-heavy', .8, .5, .01), cit(.012, 1200, 7000, .6), bas=1.6, oda=.28, kalin=.52),
 'ok': lambda: kar(gum(185, 82, .08, .9), al('wood_05', 1.25, .8), titre(118, .16, .6, .01), cit(.006, 1500, 8000, .7), bas=1.4, oda=.2, kalin=.42),
 'yumruk': lambda: kar(gum(125, 50, .17, 1.2), al('cloth-heavy', .95, .9), al('chainmail2', 1.1, .15), cit(.014, 250, 1900, .7), bas=1.9, oda=.18, kalin=.6),
 'pence': lambda: kar(gum(130, 55, .14, .9), al('bite-small', .85, .9, sure=.3), al('blade_01', 1.4, .35, .04, sure=.1), al('blade_01', 1.55, .3, .085, sure=.1), al('cloth-heavy', .9, .5), bas=1.6, oda=.22, kalin=.42),
 'buyu': lambda: kar(gum(110, 36, .36, 1.1), al('spell_01', .75, .7, sure=.6), al('spell_fire_07', .8, .45, once=.02), cit(.07, 500, 4500, .4), bas=1.6, oda=.4, kalin=.58),
 'ates': lambda: kar(gum(90, 34, .4, 1.1), al('spell_fire_06', .75, 1, once=.02, sure=.9), al('spell_fire_07', .7, .6, .03, once=.02), cit(.12, 200, 2600, .6), bas=1.8, oda=.35, kalin=.52),
 'buz': lambda: kar(gum(120, 50, .18, .8), al('stones_04', 1.35, .7), al('item_gem_03', .9, .7, .01), al('item_gem_03', 1.35, .5, .06), al('metal-ringing', 1.6, .3, .02, sure=.4), cit(.03, 3500, 11000, .5), bas=1.3, oda=.45, kalin=.35),
 'simsek': lambda: kar(gum(100, 36, .3, 1), cizir(.38, 1), al('spell_02', .8, .6), cit(.02, 1500, 10000, .9), bas=2, oda=.4, kalin=.42),
}
USTE = {                                                     # vuruşun üstüne binen: kritik parlak ve çınlayan, öldüren kalın ve uzun; dus: gövde yere iner
 'kritik': lambda: kar(al('sword-unsheathe5', .8, .9, sure=.5), al('metal-ringing', 1.1, .7, .01, sure=.5), al('metal-ringing', .6, .4, sure=.6), gum(75, 32, .4, 1), bas=1.4, oda=.5, tepe=.8, kalin=.38),
 'oldur': lambda: kar(gum(62, 25, .8, 1.3), al('metal-ringing', .45, .6, sure=.6), al('stones_02', .6, .4, .05), al('sword-unsheathe5', .6, .5, sure=.5), hava(.7, 900, 150, .1, .35, .05), bas=1.7, oda=.6, tepe=.88, kalin=.6),
 'dus': lambda: kar(gum(80, 36, .3, 1.1), al('cloth-heavy', .6, .5), al('chainmail2', .75, .45, .06), al('stones_02', .8, .25, .08), oda=.35, tepe=.8, kalin=.68),
}


def guc(y):                                                  # kulağa gelen güç: 180 Hz üstünün en yüksek 60 ms'lik ortalaması
    z = suz(y, 180) ** 2; n = int(.06 * SR); k = np.cumsum(np.concatenate([[0], z, np.zeros(n)])); return np.sqrt((k[n:] - k[:-n]).max() / n)


def yaz(a):
    ad, y = a; yol = CIK / f'v-{ad}.mp3'
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '64k', str(yol)], input=y.astype(np.float32).tobytes(), check=True)
    F, f = abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / SR); u = f > 180
    return f"{ad:11s} {len(y) / SR:.2f} sn · tepe {abs(y).max():.2f} · güç {guc(y):.3f} · renk {(F * f)[u].sum() / F[u].sum():5.0f} Hz · kalın %{100 * F[f < 200].sum() / F.sum():3.0f} · {yol.stat().st_size // 1024} KB"


if __name__ == '__main__':
    kilic = DEGIS['kilic'](); hedef = guc(kilic)             # bütün silahlar kılıç kadar duyulsun
    def esit(y): return np.tanh(y * hedef / guc(y) * 1.02) * .98 if hedef > guc(y) else y * hedef / guc(y)
    l = [(a, f()) for a, f in SAVUR.items()] + [(a, kilic if a == 'kilic' else esit(f())) for a, f in DEGIS.items()] + [(a, f()) for a, f in USTE.items()]
    with ThreadPoolExecutor(3) as ex: print(*ex.map(yaz, l), sep='\n')
