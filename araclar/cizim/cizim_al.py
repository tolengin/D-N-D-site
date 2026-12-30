"""Büyü, hak ve sınıf çizimlerini hazırlar (2026-12-30): masa/cizim/<anahtar>.svg
Kaynak: game-icons.net (CC BY 3.0, birkaçı CC0): ücretsiz, ticari kullanım serbest, çizerin adı yazılır (masa/LISANS.txt, index.html Yapımcılar).
esle.tsv satırı: Büyünün adı=çizim[,yedek…]:renk. Çizerin adı her dosyanın içinde yazar.
  python araclar/cizim/cizim_al.py            yeni çizimleri indirir (olanlara dokunmaz)
  python araclar/cizim/cizim_al.py hepsi      hepsini yeniden indirir"""
import json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
KOK = os.path.dirname(os.path.abspath(__file__)); CIK = os.path.join(KOK, '../../masa/cizim'); os.makedirs(CIK, exist_ok=True)
RENK = {'ates': '#ffcf8a,#d8622a', 'buz': '#eaf6ff,#6fa6cc', 'guc': '#e4d8ff,#8d6fce', 'kal': '#dbe9ff,#5f8fd0', 'uyku': '#dfe0f5,#8c8fc0', 'sis': '#eef1f5,#94a3b8', 'nur': '#fff0c4,#d3963a',
        'can': '#d9f2cf,#5c9e66', 'kan': '#f3d3c4,#b5534a', 'celik': '#f1e6d2,#b08d5b', 'zehir': '#ecf5b8,#8aa83c', 'olum': '#e0d6ec,#8a74a6', 'simsek': '#fff8d2,#7ea9e6', 'doga': '#dfeebc,#759c4c',
        'toprak': '#eedcbc,#a37c4b', 'su': '#d6f2f4,#4f9aac', 'zihin': '#f6d9ec,#b56fa5', 'golge': '#d5d7e4,#767994'}
al = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'cizim-al'}), timeout=30).read()
def anahtar(ad): return re.sub(r'[^a-z0-9]+', '-', ad.lower().replace("'", '')).strip('-')   # karakter/cubuk.js'teki cizimAd ile aynı
def cek(is_):
    k, yol, renk = is_; a, b = RENK[renk].split(',')
    s = al(f'https://raw.githubusercontent.com/game-icons/icons/master/{yol}.svg').decode()
    ds = [d for d in re.findall(r' d="([^"<>]+)"', s) if not re.match(r'M0 0h512v512H0', d)]      # yalnızca çizgi verisi alınır; siyah zemin ve başka hiçbir şey alınmaz
    assert ds and all(re.fullmatch(r'[-0-9.,\seEa-zA-Z]+', d) for d in ds), yol
    open(os.path.join(CIK, k + '.svg'), 'w', encoding='utf8', newline='\n').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><!-- game-icons.net {yol}, CC BY 3.0 --><defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs><path fill="url(#g)" d="{" ".join(ds)}"/></svg>')
    return k, yol
agac = {}
for x in json.loads(al('https://api.github.com/repos/game-icons/icons/git/trees/master?recursive=1'))['tree']:
    if x['path'].endswith('.svg'): agac.setdefault(x['path'][:-4].split('/')[-1], []).append(x['path'][:-4])
SIRA = ['lorc', 'delapouite']                                          # aynı adı iki çizer kullanmışsa
isler = []
for l in open(os.path.join(KOK, 'esle.tsv'), encoding='utf8'):
    if not l.strip(): continue
    ad, v = l.strip().split('=', 1); adlar, renk = v.rsplit(':', 1); s = next((x for x in adlar.split(',') if x in agac), None)
    assert s, f'{ad}: çizim yok ({adlar})'
    isler.append((anahtar(ad), sorted(agac[s], key=lambda p: SIRA.index(p.split('/')[0]) if p.split('/')[0] in SIRA else 9)[0], renk))
assert len({k for k, _, _ in isler}) == len(isler)
if 'hepsi' not in sys.argv: isler = [i for i in isler if not os.path.exists(os.path.join(CIK, i[0] + '.svg'))]
with ThreadPoolExecutor(6) as h: list(h.map(cek, isler))
ciz = sorted({re.search(r'game-icons.net ([^/]+)/', open(os.path.join(CIK, f), encoding='utf8').read()).group(1) for f in os.listdir(CIK) if f.endswith('.svg')})
print(len(isler), 'çizim indi;', len(os.listdir(CIK)), 'dosya,', sum(os.path.getsize(os.path.join(CIK, f)) for f in os.listdir(CIK)) // 1024, 'KB; çizerler:', ', '.join(ciz))
