# Çizilen kareleri tek sayfaya dizer: python araclar/menu/geyik_paketle.py <kare klasörü> [sis 0..1]     sis: daha sisli bir sahnede geyiği havanın rengine karıştırır
import json, pathlib, sys
import numpy as np
from PIL import Image
D = pathlib.Path(__file__).resolve().parents[2] / 'gorseller/acilis/menu-taslak' / 'geyik'; K = pathlib.Path(sys.argv[1]); SIS = float(sys.argv[2]) if len(sys.argv) > 2 else 0; HAVA = np.array([128, 146, 150.])
W, H = 1920, 1080; KLIP = dict(otla=((.48, .51), 12, True), kaldir=((.48, .51), 12, False), bak=((.48, .51), 12, True), kac=((.46, .46), 24, False)); cikti = json.loads((D / 'geyik.json').read_text('utf-8')) if (D / 'geyik.json').exists() else {}      # yalnızca klasörde kareleri olan klipler yenilenir
def temizle(yol):                                  # gölge yumuşar ve maviye döner, belli belirsiz gürültü silinir
    a = np.asarray(Image.open(yol).convert('RGBA')).astype(float); l = a[..., :3].max(2); k = np.clip((14 - l) / 8, 0, 1) * np.clip((235 - a[..., 3]) / 30, 0, 1)
    a[..., 3] *= 1 - .42 * k; a[..., :3] = a[..., :3] * (1 - k[..., None]) + np.array([22, 34, 40]) * k[..., None]
    a[..., :3] = a[..., :3] * (1 - SIS) + HAVA * SIS; a[..., 3] = np.where(a[..., 3] < 5, 0, a[..., 3]); a[a[..., 3] == 0] = 0; return a.round().astype('uint8')
def bindir(ad, kare, maske=True):                  # denemeler için a.webp'nin üstüne koyar
    im = Image.open(D.parent / 'a.webp').convert('RGBA').resize((W, H), Image.LANCZOS); t = Image.new('RGBA', im.size); x, y = KLIP[ad][0]; t.paste(Image.fromarray(kare), (round(x * W), round(y * H))); t = Image.alpha_composite(im, t)
    return Image.composite(im, t, Image.open(K / 'maske.png').convert('RGBA').split()[3]) if maske else t
if __name__ == '__main__':
    for ad, ((x0, y0), fps, dongu) in KLIP.items():
        kare = [temizle(p) for p in sorted(K.glob(f'{ad}-*.png'))]
        if not kare: continue
        if ad == 'bak': bindir('bak', kare[0]).convert('RGB').save(D / 'dene.png', optimize=True)
        d = np.max([k[..., 3] for k in kare], 0) > 6; ys, xs = np.where(d.any(1))[0], np.where(d.any(0))[0]; x, y, w, h = xs[0], ys[0], xs[-1] - xs[0] + 1, ys[-1] - ys[0] + 1
        n = len(kare); cols = min(8192 // w, max(1, round((n * h / w) ** .5))); rows = -(-n // cols); s = Image.new('RGBA', (int(cols * w), int(rows * h)))
        for i, k in enumerate(kare): s.paste(Image.fromarray(k[y:y + h, x:x + w]), (int(i % cols * w), int(i // cols * h)))
        s.save(D / f'{ad}.webp', quality=80, alpha_quality=80, method=6)
        cikti[ad] = dict(file=f'{ad}.webp', cols=int(cols), rows=int(rows), frames=n, fps=fps, loop=dongu, rect=[round(float(q), 6) for q in ((round(x0 * W) + x) / W, (round(y0 * H) + y) / H, w / W, h / H)]); print(ad, s.size, (D / f'{ad}.webp').stat().st_size // 1024, 'KB', cikti[ad]['rect'])
    (D / 'geyik.json').write_text(json.dumps(cikti, indent=1), 'utf-8')
