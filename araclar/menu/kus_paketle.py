# Kareleri tek resme dizer, kus.json'u ve deneme resmini yazar:  python paketle.py <kare klasörü>
import json, math, pathlib, sys
from PIL import Image
G = pathlib.Path(sys.argv[1]); D = pathlib.Path(__file__).resolve().parents[2] / 'gorseller/acilis/menu-taslak' / 'kus'; J = {}; TW, TH = 1920, 1080
for k in ('gel', 'dur', 'bak', 'kac'):
    x0, y0, x1, y1, fps, n = map(int, (G / f'{k}.txt').read_text().split()); K = [Image.open(G / f'{k}-{i:02d}.png').convert('RGBA').convert('RGBa').resize((x1 - x0, y1 - y0), Image.LANCZOS).convert('RGBA') for i in range(n)]   # iki kat büyük çizildi, burada küçülür
    ku = [q.getchannel('A').point(lambda v: 255 if v > 3 else 0).getbbox() for q in K]; ku = [b for b in ku if b]      # bütün karelerin ortak dolu alanı
    a, b, c, d = max(0, min(q[0] for q in ku) - 2), max(0, min(q[1] for q in ku) - 2), min(K[0].width, max(q[2] for q in ku) + 2), min(K[0].height, max(q[3] for q in ku) + 2)
    w, h = c - a, d - b; cols = min(n, max(1, min(8192 // w, round(math.sqrt(n * h / w))))); rows = math.ceil(n / cols); T = Image.new('RGBA', (cols * w, rows * h))
    for i, q in enumerate(K): T.paste(q.crop((a, b, c, d)), (i % cols * w, i // cols * h))
    T.save(D / f'{k}.webp', quality=88, alpha_quality=95, method=6)
    J[k] = dict(file=f'{k}.webp', cols=cols, rows=rows, frames=n, fps=fps, loop=k == 'dur', rect=[round((x0 + a) / TW, 6), round((y0 + b) / TH, 6), round(w / TW, 6), round(h / TH, 6)])
    print(k, T.size, (w, h), (D / f'{k}.webp').stat().st_size // 1024, 'KB')
(D / 'kus.json').write_text(json.dumps(J, indent=1), encoding='utf-8')
j = J['dur']; r = j['rect']; x, y, w, h = round(r[0] * TW), round(r[1] * TH), round(r[2] * TW), round(r[3] * TH); A = Image.open(D.parent / 'a.webp').convert('RGBA').resize((TW, TH), Image.LANCZOS)
A.alpha_composite(Image.open(D / 'dur.webp').convert('RGBA').crop((0, 0, w, h)), (x, y)); m = (x + w // 2, y + h // 2); b = A.crop((m[0] - 75, m[1] - 65, m[0] + 75, m[1] + 65)).resize((600, 520), Image.BICUBIC); A.paste(b, (40, 40)); A.convert('RGB').save(D / 'dene.png')
