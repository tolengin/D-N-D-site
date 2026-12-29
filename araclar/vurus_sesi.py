# -*- coding: utf-8 -*-
"""
Savaş alanının vuruş sesleri: üç aday takım. Kullanıcı savas-dene.html'de dinleyip birini seçer.
Girdi:  gorseller/ses-ham/vurus/   (CC0 paketlerden: OpenGameArt "80 CC0 RPG SFX", "Swishes Sound Pack", "RPG Sound Pack";
        opengameart.org/content/ 80-cc0-rpg-sfx · swishes-sound-pack · rpg-sound-pack). Seçilen takım ses/ klasörüne geçince ses/LISANS.txt'ye de yazılır
Çıktı:  gorseller/ses-aday/{a,b,c}/<ad>.mp3
Çalıştırma (proje klasöründe):  python araclar/vurus_sesi.py      Gerekenler: numpy, imageio-ffmpeg

Bir vuruş üç katmandır: tok gövde (kalın, hesapla üretilir) + malzeme (kılıç, tahta, kumaş) + çatırtı (kısa ve tiz).
A kuru: kısa, odasız. B ağır: gövde kalın ve uzun, taş oda yankısı. C yumuşak: tizi kısık, uzun oturumda yormaz.
"""
import pathlib, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, imageio_ffmpeg
KOK = pathlib.Path(__file__).resolve().parent.parent
HAM, CIK, FF, SR = KOK / 'gorseller/ses-ham/vurus', KOK / 'gorseller/ses-aday', imageio_ffmpeg.get_ffmpeg_exe(), 44100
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


TAKIM = {
 'a': lambda: {
  'savur': kar(hava(.17, 500, 2600), al('swish-9', kaz=.35, gec=.05), tepe=.4), 'savur-agir': kar(hava(.28, 260, 1500), al('swish-7', .8, .5, .11), tepe=.5),
  'yay': kar(gum(210, 120, .05, .8), al('wood_03', 1.1, .5), hava(.16, 900, 3000, .25, .45), tepe=.5), 'buyu-cik': kar(al('magic1', 1.15, .8, once=.12, sure=.5), hava(.25, 700, 2400, .4, .4), tepe=.45),
  'kes': kar(gum(150, 72, .10, .9), al('blade_02', kaz=.75, ust=9000, sure=.25), al('cloth-heavy', kaz=.45), cit(.012, 1500, 8000, .5), kalin=0.45),
  'ez': kar(gum(130, 62, .13, 1), al('wood_03', .8, .6), al('cloth-heavy', .9, .55), cit(.010, 700, 4000, .4), kalin=0.55),
  'del': kar(gum(170, 90, .07, .8), al('wood_05', 1.2, .55), al('blade_01', 1.1, .4, sure=.15), cit(.008, 1500, 7000, .5), kalin=0.45),
  'buyu': kar(gum(140, 60, .16, .8), al('spell_01', kaz=.8, sure=.5), cit(.05, 900, 5000, .3), kalin=0.5),
  'kritik': kar(al('metal-ringing', .8, .7, sure=.5), gum(90, 48, .22, 1), tepe=.7, kalin=0.4), 'dus': kar(gum(95, 50, .16, 1), al('cloth-heavy', .75, .6), al('chainmail2', .9, .4, .05), tepe=.7, kalin=0.6) },
 'b': lambda: {
  'savur': kar(hava(.22, 300, 1900), al('swish-7', .85, .5, .07), oda=.15, tepe=.45), 'savur-agir': kar(hava(.38, 140, 1100), gum(70, 45, .16, .3, .14), al('swish-3', .7, .5, .16), oda=.2, tepe=.6),
  'yay': kar(gum(170, 85, .09, 1), al('wood_03', .85, .5), hava(.2, 700, 2600, .25, .45), oda=.2, tepe=.6), 'buyu-cik': kar(al('magic1', .85, .8, once=.15, sure=.6), hava(.35, 300, 1800, .5, .5), oda=.35, tepe=.5),
  'kes': kar(gum(120, 42, .26, 1.1), al('blade_03', .82, .7, sure=.3), al('metal_03', .8, .3, sure=.3), al('cloth-heavy', .7, .5), cit(.018, 900, 7000, .6), bas=1.7, oda=.32, kalin=0.55),
  'ez': kar(gum(105, 38, .32, 1.2), al('item_stone_01', .8, .6), al('wood_03', .65, .5), cit(.02, 400, 3500, .5), bas=1.9, oda=.36, kalin=0.65),
  'del': kar(gum(140, 55, .18, 1), al('wood_05', .9, .5), al('blade_01', .85, .5, sure=.2), cit(.012, 1200, 7000, .6), bas=1.6, oda=.28, kalin=0.52),
  'buyu': kar(gum(110, 36, .36, 1.1), al('spell_01', .75, .7, sure=.6), al('spell_fire_07', .8, .45, once=.02), cit(.07, 500, 4500, .4), bas=1.6, oda=.4, kalin=0.58),
  'kritik': kar(gum(70, 30, .5, 1.2), al('metal-ringing', .6, .5, sure=.6), al('stones_02', .7, .35, .04), bas=1.5, oda=.45, tepe=.8, kalin=0.55), 'dus': kar(gum(80, 36, .3, 1.1), al('cloth-heavy', .6, .5), al('chainmail2', .75, .45, .06), al('stones_02', .8, .25, .08), oda=.35, tepe=.8, kalin=0.68) },
 'c': lambda: {
  'savur': kar(hava(.18, 250, 1200), tepe=.32), 'savur-agir': kar(hava(.3, 150, 800), tepe=.42), 'yay': kar(gum(180, 110, .06, 1), hava(.16, 500, 1600, .3, .35), tepe=.42), 'buyu-cik': kar(al('magic1', .9, .9, once=.14, ust=2500, sure=.5), oda=.2, tepe=.38),
  'kes': kar(gum(125, 62, .15, 1), al('cloth-heavy', .85, .6, ust=2500), al('blade_02', .8, .3, ust=4500, sure=.22), oda=.1, tepe=.8, kalin=0.6), 'ez': kar(gum(110, 55, .18, 1), al('cloth-heavy', .7, .7, ust=1800), al('wood_03', .7, .3, ust=2200), oda=.1, tepe=.8, kalin=0.66),
  'del': kar(gum(145, 78, .10, 1), al('wood_05', .85, .4, ust=2800), al('cloth-heavy', 1.1, .35, ust=2500), oda=.08, tepe=.75, kalin=0.58), 'buyu': kar(gum(115, 52, .22, 1), al('spell_01', .8, .6, ust=2400, sure=.5), oda=.25, tepe=.75, kalin=0.62),
  'kritik': kar(gum(85, 42, .34, 1), al('metal-ringing', .55, .22, ust=3000, sure=.5), oda=.25, tepe=.7, kalin=0.62), 'dus': kar(gum(85, 45, .2, 1), al('cloth-heavy', .6, .7, ust=1600), oda=.12, tepe=.65, kalin=0.7) },
}


def yaz(a):
    t, ad, y = a; (CIK / t).mkdir(parents=True, exist_ok=True)
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '64k', str(CIK / t / f'{ad}.mp3')], input=y.astype(np.float32).tobytes(), check=True)
    F, f = abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / SR); ilk = np.argmax(abs(y) > .5 * abs(y).max()) / SR * 1000
    return f"{t} {ad:11s} {len(y) / SR:.2f} sn · tepe {abs(y).max():.2f} · ilk yarı güç {ilk:4.0f} ms · kalın (<200) %{100 * F[f < 200].sum() / F.sum():3.0f} · tiz (>2k) %{100 * F[f > 2000].sum() / F.sum():3.0f} · {(CIK / t / f'{ad}.mp3').stat().st_size // 1024} KB"


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex: print(*ex.map(yaz, [(t, ad, y) for t, f in TAKIM.items() for ad, y in f().items()]), sep='\n')
