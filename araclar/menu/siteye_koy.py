# Menünün görsellerini siteye koyar (masa/menu/) ve taslak sayfayı (menu-2.html) aynı verilerle yeniler: python araclar/menu/siteye_koy.py
# Sıra: pencere2.py -> sahne_hazirla.py | geyik.py -> geyik_paketle.py | kus.py -> kus_paketle.py | sonra bu
import json, pathlib, re, shutil
from PIL import Image
K = pathlib.Path(__file__).resolve().parents[2]; D = K / 'gorseller/acilis/menu-taslak'; C = K / 'masa/menu'; C.mkdir(exist_ok=True)
yer = json.loads(re.search(r'/\*YER\*/(.*?)/\*YER\*/', (D / 'menu.html').read_text('utf-8'))[1])['a']      # pencerenin ekrandaki yeri
hay = {k: json.loads((D / f'{k}/{k}.json').read_text('utf-8')) for k in ('geyik', 'kus')}
for c in hay['kus'].values(): c['rect'][0] = round(c['rect'][0] - 62 / 1920, 6)      # kuş fenerin önüne denk gelmesin
O, CX, AY, KX, KY = 1.05, 1110, 872, 4, 8      # geyik ayaklarından büyür: cama bakarken yüzü çerçevenin üstünde, açıkta kalır; sise uysun diye koyulaşır
for ad, c in hay['geyik'].items():
    x, y, w, g = (q * b for q, b in zip(c['rect'], (1920, 1080, 1920, 1080))); c['rect'] = [round(q, 6) for q in ((CX + (x - CX) * O + KX) / 1920, (AY + (y - AY) * O + KY) / 1080, w * O / 1920, g * O / 1080)]
    r, gr, b, al = Image.open(D / 'geyik' / c['file']).convert('RGBA').split(); c['file'] = f'koyu-{ad}.webp'
    Image.merge('RGBA', [q.point(lambda v, m=m: int(v * m)) for q, m in zip((r, gr, b), (.88, .9, .91))] + [al]).save(D / 'geyik' / c['file'], quality=84, method=6)
h = D / 'menu-2.html'; s = h.read_text('utf-8')
for ad, v in (('YER', json.dumps(yer)), ('HAY', json.dumps(hay))): s = re.sub(rf'/\*{ad}\*/.*?/\*{ad}\*/', lambda m: f'/*{ad}*/{v}/*{ad}*/', s)
h.write_text(s, 'utf-8', newline='\n')
for a, b in (('b', 'pencere'), ('b-sonuk', 'pencere-sonuk'), ('on', 'on'), ('bugu', 'bugu')): shutil.copyfile(D / f'sahne/{a}.webp', C / f'{b}.webp')
for k, kl in hay.items():
    for ad, c in kl.items(): shutil.copyfile(D / k / c['file'], C / f'{k}-{ad}.webp'); c['file'] = f'{k}-{ad}.webp'
(C / 'veri.js').write_text('// araclar/menu/siteye_koy.py yazar, elle değiştirme: pencerenin ekrandaki yeri, hayvanların kare sayfaları\nwindow.MENU_VERI = ' + json.dumps(dict(yer=yer, hayvan=hay)) + ';\n', 'utf-8', newline='\n')
print('masa/menu:', sum(f.stat().st_size for f in C.iterdir()) // 1024, 'KB', sorted(f.name for f in C.iterdir()))
