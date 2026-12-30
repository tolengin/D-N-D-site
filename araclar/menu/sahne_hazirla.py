# ham-*-1920.png -> a.webp, a-sonuk.webp (tek piksellik parlak benekleri temizler): python araclar/menu/sahne_hazirla.py
import pathlib, numpy as np
from PIL import Image, ImageFilter
D = pathlib.Path(__file__).resolve().parents[2] / 'gorseller/acilis/menu-taslak' / 'sahne'
for e in ('', '-sonuk'):
    h = D / f'ham-a{e}-1920.png'
    if not h.exists(): print('yok', h.name); continue
    im = Image.open(h).convert('RGB'); a = np.asarray(im).astype(int); m = np.asarray(im.filter(ImageFilter.MedianFilter(5))).astype(int); fark = (a - m).max(2); b = np.zeros(fark.shape, bool)
    b[100:900, 955:1430] = b[100:530, 1310:1636] = True; b &= fark > 38; b &= (a[:, :, 0] - a[:, :, 2]) > (m[:, :, 0] - m[:, :, 2]) + 12      # yalnızca camın içinde, sıcak renkli tek noktalar
    a[b] = m[b]; print(h.name, 'benek', int(b.sum())); im = Image.fromarray(a.astype('uint8')); im.save(D / f'a{e}.webp', quality=88, method=6)
    u = D / f'ham-a{e}-1920-ust.png'            # kemerin tepesi: üstteki 162 piksel ayrı çizildi (pencere2.py ... ust=1), 20 piksellik bindirmede yumuşakça karışır
    b_ = Image.new('RGB', (1920, 1242)); b_.paste(im, (0, 162)); m_ = Image.linear_gradient('L').resize((1920, 20)).point(lambda v: 255 - v); k = Image.new('L', (1920, 182), 255); k.paste(m_, (0, 162)); b_.paste(Image.open(u).convert('RGB'), (0, 0), k)
    b_.save(D / f'b{e}.webp', quality=88, method=6); print('birlesti', u.name)

h = D / 'ham-on-1920.png'                       # camın önünde kalanlar (doğrama, camdaki kar, buz): hayvanların üstünü bu örter. pencere2.py -- 1920 64 on
if h.exists():
    a = np.asarray(Image.open(h).convert('RGBA'))[..., 3] / 255; a = np.clip((a - .086) / (1 - .086), 0, 1); r = np.zeros(a.shape + (4,), 'uint8'); r[..., 3] = (a * 255).round()      # .086: temiz camın kendi payı
    Image.fromarray(r).save(D / 'on.webp', quality=80, alpha_quality=85, method=6); print('on.webp')
Image.open(D / 'a-sonuk.webp').convert('RGB').resize((1600, 900), Image.LANCZOS).filter(ImageFilter.GaussianBlur(13)).resize((800, 450), Image.LANCZOS).save(D / 'bugu.webp', quality=82, method=6); print('bugu.webp')      # buğulu camın ardı: tarayıcıda bulanıklaştırmak Safari'de çalışmayabilir
