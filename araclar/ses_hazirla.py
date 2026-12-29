# -*- coding: utf-8 -*-
"""
Sesleri site için hazırlar.
Girdi:  gorseller/ses-ham/*.mp3   (Freesound'dan indirilenler, müzikler muzik/ içinde; ham hâlleri, GitHub'a gitmez)
Çıktı:  ses/<ad>.mp3               sitenin çaldığı küçük dosyalar
Çalıştırma (proje klasöründe):  python araclar\\ses_hazirla.py
Gerekenler: Python ve imageio-ffmpeg (pip install imageio-ffmpeg; içinde ffmpeg getirir).

Ne yapar?
1) Efektler (zar, kağıt, kupa…): başındaki sessizliği kırpar (tıklayınca ses gecikmesin), en yüksek yeri -1 dB'e
   getirir (hepsi aynı güçte olsun; aralarındaki denge sitede SES.vol ile ayarlanır), tek kanal 64 kbps.
2) Döngüler (ambiyans, şömine, gece): istenen uzunlukta keser, sesini eşitler ve sonunu başına 2 sn'lik geçişle
   bağlar; böylece döndükçe "dikiş" duyulmaz. Tek kanal 64 kbps.
3) Müzik: hepsi aynı yükseklikte (-23 LUFS; parçanın kendi iniş çıkışı korunur, sitede SES.muzikKat yükseltir), çift kanal 112 kbps.
   Yalnızca müzik: python araclar\\ses_hazirla.py muzik
Yeni ses eklemek: ham dosyayı gorseller/ses-ham/'a koy, aşağıdaki listeye ekle, betiği çalıştır.
"""
import pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg

KOK = pathlib.Path(__file__).resolve().parent.parent
HAM, CIKTI = KOK / 'gorseller' / 'ses-ham', KOK / 'ses'
FF = imageio_ffmpeg.get_ffmpeg_exe()

EFEKTLER = ['zar-salla', 'zar-yuvarlan-1', 'zar-yuvarlan-2', 'zar-yuvarlan-3', 'kagit-ac', 'kagit-ac-rulo', 'kagit-kapa',
            'kapi-ac', 'gecis', 'adim', 'kupa', 'tik', 'dogal-20', 'dogal-1', 'ilham', 'katildi', 'soz']
DONGULER = {'ambiyans': 36, 'ambiyans-2': 27, 'ates': 40, 'gece': 40}   # ad: uzunluk (sn, ham dosyanın başından)
MUZIK = ['snowfall', 'hiraeth', 'night-vigil', 'annas-theme', 'what-we-dont-say', 'golden-hour', 'this-too-shall-pass',
         'the-long-dark', 'echoes']                                     # gorseller/ses-ham/muzik/<ad>.mp3 -> ses/m-<ad>.mp3
DUZELT = {'zar-yuvarlan-3': -9.0}                                    # kulakla düzeltme (dB): diğer zarlardan çok yüksekti
KISALT = {'soz': 1.2}                                                   # en çok bu kadar sn; son 0,3 sn'de kısılarak biter
GECIS = 2.0                                                             # döngünün dikiş geçişi (sn)


def ff(*args):
    r = subprocess.run([FF, '-hide_banner', '-y', *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    return r.stderr


def olc(dosya, on_filtre=''):                                           # (en yüksek yer, ortalama) dB
    out = ff('-i', str(dosya), '-af', (on_filtre + ',' if on_filtre else '') + 'volumedetect', '-f', 'null', '-')
    return float(re.search(r'max_volume: (-?[\d.]+) dB', out)[1]), float(re.search(r'mean_volume: (-?[\d.]+) dB', out)[1])


def efekt(ad):
    kirp = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.01'
    tepe, ort = olc(HAM / f'{ad}.mp3', kirp)
    kazan = min(-1.0 - tepe, -22.0 - ort) + DUZELT.get(ad, 0)           # ortalama -22 dB'e çek ama tepe -1 dB'i aşmasın
    son = f',atrim=0:{KISALT[ad]},afade=t=out:st={KISALT[ad] - 0.3}:d=0.3' if ad in KISALT else ''
    ff('-i', str(HAM / f'{ad}.mp3'), '-af', f'{kirp}{son},volume={kazan:.2f}dB', '-ac', '1', '-b:a', '64k', str(CIKTI / f'{ad}.mp3'))


def dongu(ad, uzun):
    g, son = GECIS, uzun
    # [g, son-g] gövde + (son-g..son kuyruğu kısılarak, 0..g başı açılarak) karışım → çalınan döngü son-g sn,
    # karışımın sonu gövdenin başına (g) birebir denk gelir
    filtre = (f'[0:a]atrim=0:{son},asetpts=N/SR/TB,aformat=channel_layouts=mono,loudnorm=I=-20:TP=-2,asplit=3[a][b][c];'
              f'[a]atrim={g}:{son - g},asetpts=N/SR/TB[govde];'
              f'[b]atrim={son - g}:{son},asetpts=N/SR/TB,afade=t=out:d={g}:curve=qsin[kuyruk];'
              f'[c]atrim=0:{g},asetpts=N/SR/TB,afade=t=in:d={g}:curve=qsin[bas];'
              f'[kuyruk][bas]amix=inputs=2:normalize=0[dikis];'
              f'[govde][dikis]concat=n=2:v=0:a=1[o]')
    ff('-i', str(HAM / f'{ad}.mp3'), '-filter_complex', filtre, '-map', '[o]', '-ar', '44100', '-b:a', '64k', str(CIKTI / f'{ad}.mp3'))


def muzik(ad):
    ham = HAM / 'muzik' / f'{ad}.mp3'
    o = ff('-i', str(ham), '-af', 'ebur128=peak=true', '-f', 'null', '-'); o = o[o.rindex('Summary:'):]
    i, tepe = float(re.search(r'I:\s+(-?[\d.]+) LUFS', o)[1]), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', o)[1]); kazan = -23 - i
    ff('-i', str(ham), '-map', '0:a', '-map_metadata', '-1', '-af', f'volume={kazan:.2f}dB,alimiter=limit=0.891:level=false', '-ar', '44100', '-ac', '2', '-b:a', '112k', str(CIKTI / f'm-{ad}.mp3'))
    return f'm-{ad}: {i:.1f} LUFS, {kazan:+.1f} dB, tepe {tepe + kazan:.1f}'


if __name__ == '__main__':
    CIKTI.mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as havuz:
        print(*havuz.map(muzik, MUZIK), sep='\n')
    if 'muzik' in sys.argv[1:]:
        sys.exit()
    for ad in EFEKTLER:
        efekt(ad)
    for ad, uzun in DONGULER.items():
        dongu(ad, uzun)
    for f in sorted(CIKTI.glob('*.mp3')):
        print(f'{f.name:22} {f.stat().st_size // 1024:5} KB')
