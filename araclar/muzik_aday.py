"""Menü müziği adayları: ham dosyaları aynı yüksekliğe getirir, dinleme sayfasını kurar (2026-12-29).

    python araclar/muzik_aday.py <ham klasör> [tur]     (tur 1: a1.mp3 … b4.mp3, tur 2: c1.mp3 … c6.mp3)

Çıktı: gorseller/ses-aday/muzik/dinle.html, 2. tur dinle-2.html (GitHub'a gitmez). Sayfanın kalıbı: araclar/muzik_dinle.html
Lisanslar her parçanın kendi sayfasından okundu; seçilen parça ses/LISANS.txt'ye yazılır.
"""
import json, pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg

KOK = pathlib.Path(__file__).resolve().parent.parent
CIK = KOK / 'gorseller/ses-aday/muzik'
FF = imageio_ffmpeg.get_ffmpeg_exe()
LUFS = -23                                                              # hepsi bu yükseklikte çalar
A, B = 'A. Yaylılar, piyano, insan sesi', 'B. Doğu sazları'
CCBY = 'CC BY 4.0: ticari kullanılır, adı yazılır'
CC0 = 'CC0: ticari kullanılır, ad şart değil'
VERI1 = [
    ('A1', A, 'Snowfall', 'Piyano ve yaylılar. Besteci, İsveç\'te kış ortasının karlı karanlığını anlatmış.', 'Scott Buckley, 2018', CCBY,
     'https://www.scottbuckley.com.au/library/snowfall/'),
    ('A2', A, 'Hiraeth', 'Yaylılar ve tek bir çello. Adı, dönemeyeceğin bir eve duyulan özlem demek.', 'Scott Buckley, 2020', CCBY,
     'https://www.scottbuckley.com.au/library/hiraeth/'),
    ('A3', A, 'Night Vigil', 'Koro, flüt, çello ve kontrbas. Besteci "içinde derin bir hüzün var" diyor.', 'Kevin MacLeod, 2020', CCBY,
     'https://incompetech.com/music/royalty-free/'),
    ('A4', A, "Anna's Theme", 'Hüzünlü piyano, yaylılar ve koro. Sakin, geri planda duran bir parça.', 'Scott Buckley, 2013', CCBY,
     'https://www.scottbuckley.com.au/library/annas/'),
    ('B1', B, 'Duduk ve kanun', 'Kısa bir döngü. Uzatılması gerekir.', 'muri_kuri (Freesound)', CC0,
     'https://freesound.org/people/muri_kuri/sounds/690455/'),
    ('B2', B, 'Ney', 'Tek başına ney, evde kaydedilmiş. Parçanın kime ait olduğu yazmıyor, seçilirse sorulmalı.', 'avnonsen (Freesound)', CC0,
     'https://freesound.org/people/avnonsen/sounds/440815/'),
    ('B3', B, 'Jasmine', 'Tek başına bas duduk. Kayıt sade ve ham.', 'rivv3t (Freesound)', CC0,
     'https://freesound.org/people/rivv3t/sounds/112774/'),
    ('B4', B, 'Mystery Bazaar', 'Santur, yaylılar ve vurmalılar. Hüzünden çok gizem.', 'Kevin MacLeod, 2017', CCBY,
     'https://incompetech.com/music/royalty-free/'),
]
SES, KIS, BUC = 'İçinde insan sesi olanlar', 'Kış ve çello', 'https://www.scottbuckley.com.au/library/'
VERI2 = [
    ('C1', SES, "What We Don't Say", 'Piyano, yaylılar, üflemeliler ve insan sesi. İçe dönük, yakın bir parça.', 'Scott Buckley, 2021', CCBY, BUC + 'what-we-dont-say/'),
    ('C2', SES, 'Golden Hour', 'Kadın sesi ve yaylılar. Öbürlerinden daha sıcak ve umutlu.', 'Scott Buckley, 2023', CCBY, BUC + 'golden-hour/'),
    ('C3', SES, 'This Too Shall Pass', 'Sade yaylılar, koro ve piyano. Adı "bu da geçer" demek.', 'Scott Buckley, 2021', CCBY, BUC + 'this-too-shall-pass/'),
    ('C4', KIS, 'The Long Dark', 'Hüzünlü piyano ve yaylılar. Kuzey İsveç\'in uzun, karanlık kışı.', 'Scott Buckley, 2023', CCBY, BUC + 'the-long-dark/'),
    ('C5', KIS, 'Midvinter', 'Piyanoyla yavaş bir ninni, arkada yumuşak yaylılar.', 'Scott Buckley, 2021', CCBY, BUC + 'midvinter/'),
    ('C6', KIS, 'Echoes', 'Tek çello ve yaylılar. Sakin başlar, 3. dakikadan sonra yükselir.', 'Scott Buckley, 2024', CCBY, BUC + 'echoes/'),
]


def hazirla(ham, kod):
    kay = pathlib.Path(ham) / f'{kod.lower()}.mp3'
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', str(kay), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    son = r[r.rindex('Summary:'):]
    i, tepe = float(re.search(r'I:\s+(-?[\d.]+) LUFS', son)[1]), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', son)[1])
    kazanc = LUFS - i                                                   # tepeyi alimiter -1 dB'de tutar
    if tepe + kazanc > -1: print(f'{kod}: tepeler {tepe + kazanc + 1:.1f} dB kısıldı')
    h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r).groups()
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(kay), '-map', '0:a', '-map_metadata', '-1',
                    '-af', f'volume={kazanc:.2f}dB,alimiter=limit=0.891:level=false', '-ar', '44100', '-b:a', '192k', str(CIK / f'{kod.lower()}.mp3')], check=True)
    return kod, int(h) * 3600 + int(m) * 60 + float(s), i, kazanc


def ana(ham, tur=1):
    VERI = VERI2 if tur == 2 else VERI1
    ek = '-2' if tur == 2 else ''
    CIK.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as havuz:
        olcu = {k: (sn, i, g) for k, sn, i, g in havuz.map(lambda v: hazirla(ham, v[0]), VERI)}
    veri = [dict(h=k, g=g, ad=ad, **{'not': n}, kim=kim, lis=lis, d=k.lower() + '.mp3', sn=round(olcu[k][0], 1)) for k, g, ad, n, kim, lis, _ in VERI]
    kalip = (KOK / 'araclar/muzik_dinle.html').read_text(encoding='utf-8')
    assert kalip.count('/*VERI*/[]') == 1 and kalip.count('/*TUR*/1') == 1
    kalip = kalip.replace('/*TUR*/1', str(tur))
    (CIK / f'dinle{ek}.html').write_bytes(kalip.replace('/*VERI*/[]', json.dumps(veri, ensure_ascii=False)).encode('utf-8'))
    (CIK / f'KAYNAK{ek}.txt').write_bytes('\n'.join(f'{k} | {ad} | {kim} | {lis} | {u}' for k, _, ad, _, kim, lis, u in VERI).encode('utf-8'))
    for k, (sn, i, g) in olcu.items():
        print(f'{k}  {sn:6.1f} sn  {i:6.1f} LUFS  {g:+5.1f} dB  sonuç {i + g:6.1f}')


if __name__ == '__main__':
    ana(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
