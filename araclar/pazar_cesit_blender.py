# -*- coding: utf-8 -*-
"""Pazarın çeşitleri (e-<ad>.webp): iksirci, kitapçı, büyücü ve yolculuk malları. Hepsi burada sıfırdan modellenir.
Yardımcılar, renkler ve ortak kamera pazar_esya_blender.py'den gelir; o dosyadaki eşyalara dokunmaz.

  python araclar/agir.py blender araclar/pazar_cesit_blender.py -- PNG_KLASORU [adlar]     (ad yoksa hepsi; 512 px saydam PNG)
  python araclar/pazar_cesit_blender.py webp PNG_KLASORU HEDEF_KLASOR [adlar]              (384 px webp, ayrıca PNG_KLASORU/kontak.png: yalnızca bu adlar)"""
import math, os, pathlib, random, re, sys

# ışıyan mallar: renk, ışığın merkezi (enine, boyuna oran), güç
ISIMA = dict(ates=((255, 140, 40), .5, .62, 125), tomar=((90, 200, 255), .5, .5, 80), kristal=((130, 190, 255), .5, .5, 95), kure=((150, 140, 255), .5, .4, 100),
             degnek=((255, 170, 80), .86, .2, 95), asa_dal=((150, 255, 140), .62, .2, 80), mum=((255, 180, 80), .5, .3, 115), buyukitabi=((190, 120, 255), .5, .5, 75))

def webp(png, hedef, sec):
    from PIL import Image, ImageDraw
    png, hedef = pathlib.Path(png), pathlib.Path(hedef); hedef.mkdir(parents=True, exist_ok=True)
    benim = re.findall(r"^@mal\('(\w+)'\)", pathlib.Path(__file__).read_text(encoding='utf-8'), re.M); ys = []
    for ad in benim:
        y = png / f'e-{ad}.png'
        if not y.exists() or (sec and ad not in sec): continue
        im = Image.open(y).convert('RGBA')
        if ad in ISIMA:                                                # sıcak ışıma: kenara varmadan söner
            rn, ex, ey, guc = ISIMA[ad]; x0, y0, x1, y1 = im.getbbox(); cx, cy = x0 + (x1 - x0) * ex, y0 + (y1 - y0) * ey; r = min(230, max(150, min(cx, 512 - cx, cy, 512 - cy))); m = Image.new('L', im.size); p = m.load()
            for j in range(512):
                for i in range(512):
                    t = math.hypot(i - cx, j - cy) / r; k = min(1, i / 40, j / 40, (511 - i) / 40, (511 - j) / 40)
                    if t < 1: p[i, j] = int(guc * (1 - t) ** 1.8 * k)
            isik = Image.new('RGBA', im.size, (*rn, 0)); isik.putalpha(m); isik.alpha_composite(im); im = isik
        h = hedef / f'e-{ad}.webp'; im.resize((384, 384), Image.LANCZOS).save(h, quality=88, method=4); ys.append(h)
    n = 8; k = Image.new('RGB', (n * 200, -(-len(ys) // n) * 290), '#14301f'); d = ImageDraw.Draw(k)
    for i, y in enumerate(ys):                                         # üstte büyük, altta 75 px hâli
        a = Image.open(y).convert('RGBA'); x, z = i % n * 200, i // n * 290
        b = a.resize((196, 196), Image.LANCZOS); k.paste(b, (x + 2, z + 2), b); c = a.resize((75, 75), Image.LANCZOS); k.paste(c, (x + 62, z + 199), c); d.text((x + 8, z + 274), y.stem[2:], fill='#e6d3a6')
        print(y.name, y.stat().st_size // 1024, 'KB', a.getchannel('A').point(lambda v: 255 * (v > 24)).getbbox())
    k.save(png / 'kontak.png')

if len(sys.argv) > 1 and sys.argv[1] == 'webp':
    webp(sys.argv[2], sys.argv[3], sys.argv[4:]); sys.exit()

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import pazar_esya_blender as E
from pazar_esya_blender import *
CESIT = {}
def mal(ad):
    def k(f): CESIT[ad] = f; return f
    return k

# ---------- ortak parçalar ----------
def cam(govde, ust, sivi, camr, n=10, parlak=(), basik=1., kal=.2, guc=1.):
    """Cam şişe: govde sıvının durduğu kesit, ust sıvının üstündeki boş cam. sivi: dipten tepeye üç renk."""
    dolu = [(a * .93, h + (.03 if i == 0 else 0)) for i, (a, h) in enumerate(govde)] + [(0, govde[-1][1])]; m = len(dolu) - 1; pj = n * 7 // 10 - 1
    torna(dolu, [renk(s, 0, .5, q * guc) for s, q in zip(sivi, (.12, .22, .45))], n, basik=basik, boya=lambda i, j: min(2, max(0, i * 3 // m)) if i >= 0 else 0)
    torna(govde + ust, [renk(camr, 0, .3, .1, kal), renk('#ffffff', 0, .3, .1, .3), renk('#200808', 0, .15, 0, .1)], n, basik=basik, boya=lambda i, j: 1 if j == pj and i in parlak else (2 if i < len(govde) - 1 else 0))
def tipa(z, r, mat=None): torna([(r * .95, 0), (r * 1.05, .22), (r * .9, .3)], mat or R()['mantar'], 8, z=z)
def one(x, y, z, yap, don=0, egim=0):
    """yap() içinde yatık çizileni izleyene çevirir: yerel x sağ, y yukarı, z izleyene doğru."""
    grup(yap, T(x, y, z) @ D(90 + egim, 'X') @ D(don, 'Z'))
def cizgi(yol, y, r, mat, k=4): boru([(a, y, b) for a, b in yol], r, mat, k)
def damla(x, y, z, b, mat, kalin=.04): levha([(x, z + b), (x - b * .42, z + b * .05), (x - b * .5, z - b * .35), (x - b * .28, z - b * .68), (x + b * .28, z - b * .68), (x + b * .5, z - b * .35), (x + b * .42, z + b * .05)], y, kalin, mat)
def besik(zc, aci, r, xs=(-.55, .55), en=1.7):
    """Eğik duran uzun eşyanın altındaki iki çatallı ahşap ayaklık (sağ uç yukarıda)."""
    c = R(); orgu([pahli(en, .66, 0, .08), pahli(en, .66, .1, .08), pahli(en - .1, .56, .15, .06)], c['tahta'])
    for x in xs:
        z = zc + x * math.tan(math.radians(aci)) - r / cos(math.radians(aci)); silindir((x, 0, .1), (x, 0, z), .075, c['tahta2'], 6)
        boru([(x, y * r, z + h * r) for y, h in ((-1.25, 1.0), (-.95, .3), (0, -.12), (.95, .3), (1.25, 1.0))], .06, c['tahta3'], 6)
def egik(zc, aci): return T(0, 0, zc) @ D(-aci, 'Y')
def yaprak(p, d, boy, en, mat, yan=None):
    p, d = Vector(p), Vector(d).normalized(); w = Vector(yan or (1, 0, 0)); w = (w - d * w.dot(d)).normalized(); u = d.cross(w) * en * .35; q = p + d * boy * .45
    ag([p, q - w * en + u, p + d * boy, q + w * en + u], [(0, 1, 2), (0, 2, 3)], mat)
def alev(x, y, z, b): orgu([[(x, y, z)], elips(b * .3, b * .3, z + b * .28, 6, 0, x, y), elips(b * .2, b * .2, z + b * .62, 6, 0, x, y), [(x + b * .06, y, z + b * 1.15)]], [renk('#ffb03a', 0, .5, 3), renk('#ffe07a', 0, .5, 4)], lambda i, j: j % 2)
def halat(yol, r=.09, kapali=False):
    c = R(); boru(yol, r, [c['ip'], c['ip2'], renk('#e8cd92')], 6, .5, kapali, lambda i, j: max(j, 0) % 3)
def yastik(k1, k2, k3, kenar, en=1.0):
    N = 8
    def P(i, j, s):
        x, y = -1 + 2 * i / N, -1 + 2 * j / N; h = ((1 - abs(x) ** 2.4) * (1 - abs(y) ** 2.4)) ** .5
        return Vector((x * (1 - .12 * (1 - y * y) * abs(x) ** 3) * en, y * (1 - .12 * (1 - x * x) * abs(y) ** 3) * .86, .36 + s * h * (.36 if s > 0 else .34)))
    a = N + 1
    for s in (-1, 1): ag([P(i, j, s) for i in range(a) for j in range(a)], [(i * a + j, (i + 1) * a + j, (i + 1) * a + j + 1, i * a + j + 1) for i in range(N) for j in range(N)], [k1, k2, k3], [(i + j) % 2 if s < 0 else (0, 2)[(i + j) % 2] for i in range(N) for j in range(N)])
    boru([P(i, 0, 1) for i in range(N)] + [P(N, j, 1) for j in range(N)] + [P(N - i, N, 1) for i in range(N)] + [P(0, N - j, 1) for j in range(N)], .04, kenar, 5, kapali=True)
    for x in (-1, 1):
        for y in (-1, 1): top(x * 1.03 * en, y * .89, .36, .09, kenar)
def bakla(M, L=.42, W=.26, r=.05, mat=None):
    """Tek zincir baklası; yerel x boyunca uzanır."""
    a, b = (L - W) / 2, W / 2; Y = [(a + b * cos(t), 0, b * sin(t)) for t in (-pi / 2 + pi * i / 4 for i in range(5))]; Y += [(-x, 0, -z) for x, _, z in Y]
    boru([M @ Vector(p) for p in Y], r, mat, 5, kapali=True)
def zincirle(yol, mat, W=.26, r=.05, carp=1.42, bas=0):
    Y = [Vector(p) for p in yol]
    for i, (p, q) in enumerate(zip(Y, Y[1:])):
        t = (q - p).normalized(); k = Vector((0, 0, 1)) if abs(t.z) < .8 else Vector((0, 1, 0)); s = k.cross(t).normalized(); u = t.cross(s); M = Matrix((t, s, u)).transposed().to_4x4(); M.translation = (p + q) / 2
        bakla(M @ D((40, -50)[(i + bas) % 2], 'X'), (q - p).length * carp, W, r, mat[i % len(mat)] if isinstance(mat, list) else mat)

# ---------- 1. iksirler, otlar ----------
@mal('iksir_mavi')
def _():
    c = R(); cam([(.72, 0), (.98, .08), (1.0, .24), (.72, .8), (.52, 1.2)], [(.32, 1.6), (.29, 1.98), (.42, 2.03), (.42, 2.13), (.3, 2.15)], ('#0d4aa8', '#1c78dd', '#74ccff'), '#d2e8fa', 10, (2,)); tipa(2.08, .27)
    halka(0, 0, 1.66, .34, .065, c['gumus'], 10); boru([(0, -.36, 1.62), (0, -.5, 1.42), (0, -.62, 1.22)], .03, c['gumus'], 5); damla(0, -.72, 1.0, .24, c['gumus']); damla(0, -.76, .99, .14, renk('#9be0ff', 0, .3, .5))
    for x, y, z, r in ((-.45, -.8, .4, .07), (.3, -.84, .45, .06), (.45, -.68, .7, .05)): top(x, y, z, r, renk('#a6dcff', 0, .4, .5))
@mal('iksir_yesil')
def _():
    c = R(); cam([(.86, 0), (1.0, .1), (1.0, .75), (1.0, 1.15)], [(1.0, 1.35), (.86, 1.5), (.4, 1.66), (.38, 2.0), (.56, 2.05), (.56, 2.16), (.4, 2.18)], ('#0b7a4a', '#19a862', '#7af0a4'), '#d0f5de', 4, (), kal=.24); tipa(2.1, .26)
    ag([(-.6, -.72, .2), (-.42, -.72, .2), (-.42, -.72, 1.08), (-.6, -.72, 1.08)], [(0, 1, 2, 3)], renk('#ffffff', 0, .3, .2, .4))
    for s in (-1, 1): boru([(s * .74, -.74, .12), (0, -.77, .66), (-s * .74, -.74, 1.2)], .045, c['ip'], 5); boru([(.74, s * .74, .12), (.77, 0, .66), (.74, -s * .74, 1.2)], .045, c['ip'], 5)
    boru([(x * .75, y * .75, 1.22) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .055, c['ip2'], 5, kapali=True); boru([(x * .75, y * .75, .1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .055, c['ip2'], 5, kapali=True)
    grup(lambda: orgu([[(-.2, 0, 0)], [(0, -.0, .24), (0, -.12, 0), (0, 0, -.24), (0, .06, 0)], [(.2, 0, 0)]], c['altin']), T(0, -.8, .66))
@mal('iksir_mor')
def _():
    c = R(); cam([(.46, 0), (.84, .16), (.96, .45), (.8, .8), (.46, 1.0), (.58, 1.2), (.6, 1.36)], [(.5, 1.58), (.24, 1.74), (.22, 1.96), (.34, 2.0), (.34, 2.08)], ('#5a1c9c', '#8a3fd6', '#d79cff'), '#ead8fa', 10, (1, 4))
    halka(0, 0, 1.0, .5, .08, c['altin'], 12); torna([(.26, 0), (.3, .06), (.14, .14)], c['altin'], 8, z=2.04); top(0, 0, 2.38, .24, renk('#e2b0ff', 0, .2, .5), 1)
    for a in (-120, -80, -40): x, y = .5 * cos(math.radians(a)), .5 * sin(math.radians(a)); damla(x * 1.55, y * 1.75, .78, .12, c['altin'])
    for x, y, z, r in ((-.3, -.86, .4, .07), (.25, -.88, .3, .05), (.1, -.6, 1.25, .05)): top(x, y, z, r, renk('#e6bcff', 0, .4, .6))
@mal('iksir_altin')
def _():
    c = R(); torna([(.52, 0), (.56, .08), (.34, .2), (.3, .3)], [c['altin2'], c['altin']], 10, basik=.8, boya=lambda i, j: int(i == 0))
    def govde():
        cam([(.3, 0), (.72, .18), (.98, .52), (1.06, .88), (1.0, 1.12)], [(.9, 1.36), (.6, 1.68), (.27, 1.82), (.24, 2.1), (.38, 2.14), (.38, 2.24), (.26, 2.26)], ('#c07a08', '#f2a816', '#ffe57e'), '#faf0d2', 12, (2,), .5)
    grup(govde, T(0, 0, .22)); tipa(2.42, .2)
    n = 22; boru([(1.12 * cos(a), 0, 1.08 + .97 * sin(a)) for a in (math.radians(108 + 324 * i / n) for i in range(n + 1))], .07, c['altin'], 6)
    halka(0, 0, 2.08, .29, .06, c['altin'], 10, basik=.6)
    for x, y, z, r in ((-.4, -.5, .9, .06), (.2, -.54, .75, .07), (.45, -.46, 1.1, .05), (-.05, -.54, 1.15, .045)): top(x, y, z, r, renk('#fff3b0', 0, .4, .8))
@mal('iksir_gumus')
def _():
    c = R(); g = c['gumus']; torna([(.6, 0), (.62, .08), (.4, .18), (.36, .3)], [g, c['celik']], 8, boya=lambda i, j: int(i == 1))
    grup(lambda: cam([(.34, 0), (.52, .14), (.42, .6), (.42, 1.0), (.54, 1.42)], [(.5, 1.62), (.22, 1.86), (.2, 2.1)], ('#8797ab', '#c4d0dc', '#ffffff'), '#eef4fa', 8, (1, 2), guc=1.1), T(0, 0, .2))
    for k in range(4):
        a = pi / 8 + k * pi / 2; boru([(r * cos(a), r * sin(a), z) for r, z in ((.5, .12), (.6, .36), (.49, .82), (.5, 1.2), (.62, 1.62), (.52, 1.86), (.26, 2.1))], .045, g, 5)
    halka(0, 0, 1.0, .5, .055, g, 8); torna([(.28, 0), (.32, .06), (.3, .14), (.2, .3), (.07, .38), (.05, .46)], [g, c['celik']], 8, z=2.16, boya=lambda i, j: j % 2); top(0, 0, 2.7, .12, renk('#cfe6ff', 0, .2, .4))
@mal('asit')
def _():
    c = R(); cam([(.86, 0), (1.18, .14), (1.24, .42), (1.04, .78)], [(.7, 1.0), (.36, 1.12), (.34, 1.36), (.5, 1.4), (.5, 1.5), (.36, 1.52)], ('#6f9a08', '#a4d414', '#ecff5e'), '#bfe89a', 10, (1,), kal=.42)
    k1, k2 = renk('#c8372b', 0, .4), renk('#e25543', 0, .4); torna([(.52, 1.38), (.55, 1.5), (.46, 1.62), (.36, 1.66), (.34, 1.84), (.2, 1.92)], [k1, k2], 10, boya=lambda i, j: int((i + j) % 3 == 0))
    for a, b in ((-140, .34), (-100, .5), (-62, .3), (-20, .42)): x, y = .5 * cos(math.radians(a)), .5 * sin(math.radians(a)); boru([(x, y, 1.48), (x * 1.04, y * 1.04, 1.48 - b * .6), (x * 1.06, y * 1.06, 1.48 - b)], [.07, .075, .05], k1, 6)
    levha([(-.3, .24), (.3, .24), (0, .78)], -1.2, .05, renk('#ffcf3c')); damla(0, -1.24, .43, .17, renk('#3a3320'))
    for x, y, z, r in ((-.66, -.9, .5, .08), (-.52, -1.05, .32, .05), (.62, -.95, .52, .07), (.78, -.84, .3, .05)): top(x, y, z, r, renk('#f4ff9c', 0, .4, .7))
@mal('ates')
def _():
    c = R(); cam([(.4, 0), (.8, .16), (1.0, .5), (1.0, .85), (.82, 1.16)], [(.58, 1.4), (.34, 1.52), (.32, 1.8)], ('#d43a06', '#ff7a14', '#ffd84e'), '#ffe6c4', 10, (2,), guc=2.2)
    for x, s, m in ((-.36, .8, '#ffb52e'), (.0, 1.1, '#ffe27a'), (.38, .7, '#ffb52e')): levha([(x, .3 + s * .62), (x - .16 * s, .3 + s * .22), (x - .1 * s, .3), (x + .1 * s, .3), (x + .16 * s, .3 + s * .26)], -1.03 + abs(x) * .2, .05, renk(m, 0, .5, 1.6))
    torna([(.38, 1.42), (.48, 1.5), (.46, 1.72), (.4, 1.86), (.52, 2.06), (.4, 2.2), (.2, 2.24)], [c['krem'], c['bez2'], c['bez']], 9, boya=lambda i, j: (i + j) % 3)
    for z, e in ((1.52, 0), (1.62, 1.4), (1.74, 2.6)): boru([(.47 * cos(b), .47 * sin(b), z + .05 * sin(b + e)) for b in (2 * pi * i / 12 for i in range(12))], .06, c['krem'], 5, kapali=True)
    halka(0, 0, 1.9, .42, .06, c['kirmizi'], 10)
    ag([(.2, -.42, 1.88), (.36, -.38, 1.88), (.66, -.72, 1.36), (.5, -.8, 1.3)], [(0, 1, 2, 3)], c['krem']); ag([(.05, -.44, 1.88), (.2, -.42, 1.88), (.24, -.86, 1.24), (.08, -.86, 1.34)], [(0, 1, 2, 3)], c['bez'])
@mal('kutsalsu')
def _():
    c = R(); g = c['gumus']; cam([(.3, 0), (.52, .12), (.66, .42), (.62, .8), (.46, 1.2)], [(.3, 1.6), (.2, 1.9), (.19, 2.14)], ('#6fb8dc', '#a6dcf4', '#effcff'), '#eaf8ff', 8, (1, 2), kal=.28, guc=1.4)
    torna([(.44, 0), (.46, .1), (.36, .16)], g, 8); torna([(.24, 0), (.3, .06), (.28, .2), (.36, .26), (.2, .46), (.08, .54)], [g, c['celik']], 8, z=2.08, boya=lambda i, j: int(i in (1, 3))); top(0, 0, 2.72, .13, g)
    halka(0, 0, 1.62, .32, .045, g, 8); boru([(-.05, -.33, 1.6), (0, -.5, 1.25), (0, -.6, 1.0)], .025, g, 5)
    one(0, -.68, .72, lambda: (torna([(.27, 0), (.27, .05), (.21, .07)], g, 12), torna([(.2, .06), (.2, .09)], renk('#4f9fd0'), 12)))
    damla(0, -.79, .73, .17, renk('#ffffff', 0, .4, .4))
@mal('yag')
def _():
    c = R(); t1, t2, t3 = renk('#d08048'), renk('#b5652f'), renk('#e6a266')
    torna([(.44, 0), (.52, .08), (.86, .5), (.94, .9), (.78, 1.3), (.42, 1.56), (.3, 1.76), (.3, 1.96), (.44, 2.06), (.42, 2.14), (.3, 2.14)], [t1, t2, t3, c['krem']], 10, boya=lambda i, j: 3 if i == 2 else (1 if i in (0, 5) else (2 if i in (7, 8) else 0)))
    boru([(.36, 0, 1.94), (.74, 0, 2.02), (1.08, 0, 1.72), (1.1, 0, 1.34), (.84, 0, 1.12)], [.08, .1, .1, .1, .08], t2, 6); torna([(.24, 0), (.28, .2), (.2, .28)], c['mantar'], 8, z=2.1)
    halka(0, 0, 1.72, .33, .05, c['ip'], 10); y = renk('#ffc832', .1, .3, .4); damla(0, -.96, .72, .32, renk('#8a4a1e')); damla(0, -.99, .7, .24, y)
@mal('sise')
def _():
    c = R(); m = [renk('#d6f0ee', 0, .2, .18, .42), renk('#ffffff', 0, .2, .45, .75), renk('#a8d6d8', 0, .2, .12, .5)]; P = [(.5, 0), (.62, .08), (.62, .7), (.62, 1.3), (.52, 1.56), (.24, 1.78), (.22, 2.16)]
    torna(P, m, 10, boya=lambda i, j: 1 if j == 6 and i in (1, 2) or j == 7 and i == 4 else (2 if i == 0 else j % 2 * 2))
    for z, r in ((.06, .6), (1.3, .625), (2.16, .27)): halka(0, 0, z, r, .035, renk('#eafcfb', 0, .2, .35, .8), 10, 5, D(18, 'Z'))
    torna([(.3, 2.12), (.31, 2.24), (.2, 2.26)], renk('#e2f7f5', 0, .2, .3, .8), 10); tipa(2.2, .2); halka(0, 0, 1.86, .26, .045, c['ip'], 9); boru([(0, -.27, 1.86), (.14, -.42, 1.64), (.2, -.6, 1.4)], .03, c['ip'], 5)
    levha([(.02, 1.36), (.3, 1.44), (.44, 1.02), (.16, .94)], -.68, .04, c['krem'], c['bez2'])
@mal('sifaci')
def _():
    c = R(); d1, d2, d3 = renk('#b87444'), renk('#92532c'), renk('#d6a064'); ye = renk('#4f9e52')
    def yap():
        levha([(-1.2, 0), (1.2, 0), (1.2, 1.6), (-1.2, 1.6)], 0, .07, d1, d2)
        levha([(-1.1, .1), (1.1, .1), (1.1, 1.5), (-1.1, 1.5)], -.02, .03, renk('#ead9b0'))
        for x, s in ((-.78, '#d8483a'), (-.26, '#5fb84a'), (.26, '#e6a92c')):
            torna([(.17, 0), (.2, .05), (.2, .5), (.13, .6), (.13, .66)], [renk(s, 0, .4, .2), renk('#e8f6f0', 0, .3, .2)], 8, x, -.2, .5, boya=lambda i, j: int(i > 1)); torna([(.15, 0), (.16, .12), (.1, .16)], c['mantar'], 8, x, -.2, 1.14)
        levha([(-1.14, .1), (.56, .1), (.56, .66), (-1.14, .66)], -.4, .05, d3, d2); [kutu(x, -.42, .38, .03, .03, .54, c['krem']) for x in (-1.08, -.52, 0, .5)]
        boru([(.78, -.12, .3), (.86, -.12, .8), (.98, -.12, 1.36)], .045, c['gumus'], 5); boru([(1.0, -.14, .3), (.92, -.14, .8), (.8, -.14, 1.36)], .045, c['gumus'], 5)     # makas
        for x in (.76, 1.02): halka(x, -.13, .26, .13, .04, c['altin'], 9, 5, D(90, 'X'))
        top(.89, -.17, .8, .06, c['altin'])
    grup(yap, T(0, .15, .1) @ D(-20, 'X')); boru([(-1.24, .1, .13), (1.24, .1, .13)], .13, d2, 8)
    b1, b2 = renk('#f6efdc'), renk('#d9ccab')                          # sargı bezleri
    for x, y, r in ((-.7, -.72, .3), (.12, -.86, .27)): grup(lambda: rulo(.44, 0, r, b1, b2, renk('#a8946a'), 12, 0, 2.4), T(x, y, r) @ D(62, 'Z'));
    ag([(.2, -1.12, .02), (.34, -.7, .02), (1.0, -.86, .02), (.92, -1.2, .03)], [(0, 1, 2, 3)], b1)
    grup(lambda: (torna([(.26, 0), (.3, .06), (.3, .26), (.26, .3)], renk('#f0e2bc'), 9), torna([(.24, .3), (.24, .34)], renk('#79c46a', 0, .6, .2), 9)), T(.86, -.62, 0))
    levha([(-.1, .16), (0, .04), (.1, .16), (0, .28)], -.94, .03, ye);
@mal('otlar')
def _():
    c = R(); random.seed(11); y = [renk('#9ed05a'), renk('#c6e07c'), renk('#7dbb4e'), renk('#dcea9c')]; sap = [renk('#b9a65c'), renk('#d2c07a')]
    def yap():
        for i in range(15):
            a = i * 2.4; u = .16 + .5 * (i % 5) / 5; dx, dy = cos(a) * u, sin(a) * u * .7; b = 1.05 + .42 * ((i * 7) % 5) / 5 + (.25 if u < .3 else 0)
            p0, p1, p2 = Vector((-dx * .55, -dy * .55, 0 + .1 * (i % 3))), Vector((dx * .12, dy * .12, .75)), Vector((dx * 1.35, dy * 1.35, .75 + b)); boru([p0, p1, p2], .035, sap[i % 2], 5)
            if i % 5 == 0:                                             # lavanta
                for k in range(7): top(*(p1.lerp(p2, .5 + k * .09)), .1 - .006 * k, renk(('#b98cf0', '#9a68dc', '#d4b4ff')[k % 3]), 1)
            elif i % 5 == 2:                                           # sarı çiçek
                top(*p2, .1, renk('#d98a24'))
                for k in range(6): t = k * pi / 3; yaprak(p2, (cos(t), -.35, sin(t)), .24, .08, renk('#ffd94a'), (sin(t), 0, -cos(t)))
            if i % 5 not in (0,):
                for k in range(7):
                    q = p1.lerp(p2, .3 + .1 * k); s = 1 if k % 2 else -1; t = (p2 - p1).normalized(); yaprak(q, Vector((s * .8, -.45 + .4 * (k % 3), .55)) + t * .3, .4 - .025 * k, .105, y[(i + k) % 4], (0, -.6, .8) if k % 2 else (.3, -.8, .5))
                yaprak(p2 - (p2 - p1).normalized() * .05, p2 - p1, .3, .1, y[i % 4])
    grup(yap, T(0, 0, .02) @ D(10, 'Y') @ Matrix.Diagonal((1.15, 1, 1, 1)))
    for z in (.66, .75, .84): halka(.13, 0, z, .2, .055, c['kirmizi'], 10, basik=.9)
    for s in (-1, 1): boru([(.13, -.2, .75), (.13 + s * .2, -.32, .86), (.13 + s * .3, -.34, .72), (.13 + s * .05, -.24, .74)], .035, c['kirmizi'], 5); boru([(.13, -.2, .75), (.13 + s * .14, -.36, .5), (.13 + s * .2, -.36, .3)], .035, c['kirmizi'], 5)
@mal('havan')
def _():
    c = R(); t1, t2, t3 = renk('#c9cdc8'), renk('#a3a9a6'), renk('#e6e8e0')
    torna([(.62, 0), (.66, .12), (.4, .26), (.42, .36), (.84, .66), (1.02, 1.1), (1.06, 1.36), (1.0, 1.42), (.88, 1.4), (.8, 1.12)], [t1, t2, t3], 10, boya=lambda i, j: 2 if i in (6, 7) else (1 if i in (0, 2, 8, -1) or j % 5 == 3 and i > 2 else 0))
    torna([(.84, 1.2), (.4, 1.3), (0, 1.32)], renk('#6fae48'), 10); random.seed(3)
    for i in range(11): a = i * 2.4; r = .3 + .05 * (i % 6); yaprak((r * cos(a), r * sin(a) - .05, 1.24), (cos(a), sin(a), .9 + .3 * (i % 2)), .42, .13, renk(('#a6d860', '#cdea88', '#82c250')[i % 3]), (sin(a), -cos(a), .2))
    s1, s2 = renk('#d8a062'), renk('#b57a40'); grup(lambda: torna([(.0, 0), (.2, .04), (.24, .22), (.13, .5), (.1, 1.1), (.15, 1.36), (.18, 1.5), (.1, 1.62)], [s1, s2], 8, boya=lambda i, j: j % 2), T(-.12, 0, 1.0) @ D(38, 'Y'))
    levha([(-.24, .98), (0, .8), (.24, .98), (0, 1.16)], -1.02, .1, t2)

# ---------- 2. kitaplar, yazı ----------
def cilt(en, boy, kal, k1, k2, sus, egim=-7, z=0, sayfa=None):
    """Dik duran kapalı kitap; ön kapağı izleyene bakar, sağında sayfaları görünür. sus(yüz) ön kapağı süsler."""
    c = R(); say = sayfa or renk('#f4e6c2'); h = kal / 2
    def yap():
        for y in (-h, h): kutu(0, y, boy / 2, en, .09, boy, k1)
        s = [(-en / 2 + .02, -h - .06), (-en / 2 - .08, -h * .8), (-en / 2 - .14, 0), (-en / 2 - .08, h * .8), (-en / 2 + .02, h + .06)]; orgu([[(x, y, q) for x, y in s] for q in (-.01, boy + .01)], k2)
        kutu(-.02, 0, boy / 2, en - .1, kal - .06, boy - .14, say); n = max(3, int(kal / .09))
        for i in range(1, n): kutu(en / 2 - .066, -h + .05 + (kal - .1) * i / n, boy / 2, .012, .018, boy - .15, c['bez2'])
        kutu(-en / 2 + .16, -h - .05, boy / 2, .035, .03, boy - .02, k2); sus(-h - .045)
    grup(yap, T(0, 0, z) @ D(egim, 'X'))
def koseler(en, boy, y, b, mat, sol=True):
    for sz in (0, 1):
        for sx in ((-1, 1) if sol else (1,)):
            x, z = sx * (en / 2 + .02), -.02 + sz * (boy + .04); u = -1 if sz else 1; P = [(x, z), (x - sx * b, z), (x - sx * b * .45, z + u * b * .45), (x, z + u * b)]; levha(P if sx * u < 0 else P[::-1], y - .035, .06, mat)
@mal('kitap')
def _():
    c = R(); k1, k2 = renk('#b5713a'), renk('#8a4e26')
    def sus(y):
        for a, b, m in ((.62, .84, c['deri3']),): boru([(-a + .1, y - .01, 1.0 - b), (a, y - .01, 1.0 - b), (a, y - .01, 1.0 + b), (-a + .1, y - .01, 1.0 + b)], .028, m, 4, kapali=True)
        kutu(.05, y - .02, 1.0, 1.62, .05, .2, k2); one(.1, y - .03, 1.0, lambda: torna([(.2, 0), (.2, .05), (.13, .1), (0, .1)], [c['altin'], c['altin2']], 10, boya=lambda i, j: int(i > 1)))
        kutu(.8, .25, 1.0, .05, .6, .2, k2)
        for z in (.42, 1.58): levha([(-.12, z), (.05, z - .13), (.22, z), (.05, z + .13)], y - .02, .04, c['deri3'])
    cilt(1.6, 2.0, .46, k1, k2, sus)
    ag([(.2, -.06, .16), (.34, -.06, .16), (.4, -.5, -.02), (.3, -.44, .02), (.22, -.5, -.02)], [(0, 1, 2, 3, 4)], c['kirmizi'])
@mal('kitap_mavi')
def _():
    c = R(); k1, k2, g = renk('#3f7fc4'), renk('#2c5c98'), c['gumus']
    def sus(y):
        koseler(1.6, 2.1, y, .34, g)
        for z in (.55, 1.55): kutu(.62, y - .02, z, .44, .06, .2, g); kutu(.83, .28, z, .06, .72, .16, g); top(.5, y - .06, z, .06, c['celik'])
        one(-.06, y - .01, 1.05, lambda: (torna([(.4, 0), (.4, .04), (.33, .05)], g, 14), torna([(.33, .03), (.33, .045)], renk('#1f4273'), 14)))
        levha([(-.06 + r * cos(a), 1.05 + r * sin(a)) for r, a in [((.27, .12)[i % 2], pi / 2 + i * pi / 5) for i in range(10)]], y - .1, .05, renk('#eaf4ff', 0, .4, .3))   # beş köşeli yıldız
    cilt(1.6, 2.1, .56, k1, k2, sus)
@mal('kitap_kirmizi')
def _():
    c = R(); k1, k2, a = renk('#c63a34'), renk('#96261f'), c['altin']
    def sus(y):
        koseler(1.5, 1.95, y, .46, a); boru([(-.5, y, .3), (.56, y, .3), (.56, y, 1.65), (-.5, y, 1.65)], .025, a, 4, kapali=True)
        levha([(.03 + .34 * cos(t), .975 + .46 * sin(t)) for t in (2 * pi * i / 8 for i in range(8))], y - .04, .06, a); levha([(.03 + .24 * cos(t), .975 + .35 * sin(t)) for t in (2 * pi * i / 8 for i in range(8))], y - .06, .06, k2)
        levha([(-.1, .975), (.03, .76), (.16, .975), (.03, 1.19)], y - .09, .06, renk('#ffd977', .2, .4))
        for z in (.36, 1.59): boru([(.78, -.42, z), (.78, .42, z)], .03, a, 4)
    cilt(1.5, 1.95, .95, k1, k2, sus, -5)
@mal('buyukitabi')
def _():
    c = R(); k1, k2, a = renk('#7a49b0'), renk('#552d86'), c['altin']; p = renk('#e6b8ff', 0, .4, 1.6)
    def sus(y):
        koseler(1.7, 2.1, y, .36, a); one(0, y, 1.05, lambda: (torna([(.44, 0), (.46, .05), (.38, .1), (.3, .08)], a, 12), torna([(.32, .06), (.26, .2), (.12, .28), (0, .28)], [renk('#b04cf0', 0, .15, .7), renk('#d890ff', 0, .15, 1.0), renk('#f4d8ff', 0, .15, 1.2)], 8, boya=lambda i, j: (i + j) % 2 if i < 2 else 2)))
        for k in range(8): t = k * pi / 4 + pi / 8; boru([(q * cos(t), y - .01, 1.05 + q * sin(t) * 1.12) for q in (.54, .68)], .03, p, 4)
        halka(0, y - .01, 1.05, .76, .022, a, 20, 4, D(90, 'X'), 1.1); kutu(.8, y - .02, 1.05, .22, .06, .3, a); kutu(.89, .3, 1.05, .06, .8, .24, a)
    cilt(1.7, 2.1, .62, k1, k2, sus, -12, .2)
    orgu([pahli(1.9, .9, 0, .08, 0, .1), pahli(1.9, .9, .12, .08, 0, .1)], c['tahta']); boru([(-.95, -.42, .18), (.95, -.42, .18)], .08, c['tahta3'], 6)
    for s in (-1, 1): boru([(s * .6, .5, .1), (s * .5, .86, 1.5)], .06, c['tahta2'], 6)
@mal('tomar')
def _():
    c = R(); k1, k2, k3 = renk('#f0dfb2'), renk('#d0b078'), renk('#fbf0cf'); g = c['altin']; m = renk('#3f62b8'); par = renk('#7fe0ff', 0, .3, 1.8)
    def yap():
        rulo(1.7, 0, .36, k1, k3, k2, 12, 0, 2.4, [(-.72, .08, g), (.72, .08, g), (0, .42, m), (-.25, .05, g), (.25, .05, g)])
        for s in (-1, 1): grup(lambda: torna([(.12, 0), (.12, .16), (.2, .2), (.2, .28), (.1, .34), (.17, .46), (.1, .58), (0, .6)], [g, c['altin2']], 8, boya=lambda i, j: int(i in (3, 4))), T(s * .85, 0, 0) @ D(s * 90, 'Y'))
        one(0, -.36, .03, lambda: (torna([(.3, 0), (.32, .06), (.26, .12), (.2, .1)], g, 10), torna([(.22, .08), (.16, .16), (0, .18)], par, 8)), egim=-6)
        for x in (-.5, .5): cizgi([(x - .1, .02), (x, .16), (x + .1, .02), (x, -.12), (x - .1, .02)], -.38, .024, par); cizgi([(x - .1, -.16), (x + .1, -.16)], -.38, .02, par)
    yastik(renk('#8a5cc0'), renk('#6c44a0'), renk('#a478d8'), g, 1.15); grup(yap, T(0, -.08, 1.02) @ D(-9, 'Y') @ Matrix.Scale(1.08, 4))
@mal('kagit')
def _():
    c = R(); random.seed(5); k = [renk('#f7edd2'), renk('#e4d3a8'), renk('#fff8e4')]; y = renk('#8a6a3e')
    for i in range(9): kutu(random.uniform(-.04, .04), -.2 + random.uniform(-.04, .04), .04 + i * .062, 1.75, 1.2, .05, k[i % 3], (0, 0, math.radians(random.uniform(-4, 4))))
    boru([(0, -.86, .0), (0, -.86, .58), (0, .46, .58)], .035, c['kirmizi'], 5); boru([(-.94, -.2, .1), (-.94, -.2, .59), (.94, -.2, .59), (.94, -.2, .0)], .035, c['kirmizi'], 5)
    top(0, -.2, .62, .08, c['kirmizi']); [boru([(0, -.2, .62), (s * .22, -.32, .74), (s * .3, -.2, .62), (0, -.2, .62)], .03, c['kirmizi'], 5) for s in (-1, 1)]
    def yaprak_(x, don, m):                                            # arkaya yaslı yazılı kâğıtlar
        def yap():
            levha([(-.62, 0), (.62, 0), (.62, 1.42), (.44, 1.6), (-.62, 1.6)], 0, .03, m); ag([(.62, -.005, 1.42), (.44, -.005, 1.6), (.43, -.06, 1.41)], [(0, 1, 2)], k[1])
            for i in range(7): kutu((-.06 if i in (2, 6) else 0) - .02, -.012, 1.34 - i * .17, (.92, .92, .7, .92, .92, .92, .5)[i], .015, .045, y)
        grup(yap, T(x, .5, .3) @ D(-10, 'X') @ D(don, 'Y'))
    yaprak_(.32, 9, k[1]); grup(lambda: yaprak_(-.3, -5, k[2]), T(0, -.06, 0))
    kutu(0, .56, .16, 1.7, .3, .3, c['tahta'])
@mal('murekkep')
def _():
    c = R(); torna([(.86, 0), (.98, .1), (.98, .62), (.78, .84), (.42, .94), (.4, 1.1), (.52, 1.14), (.52, 1.26), (.38, 1.28), (.34, 1.1), (0, 1.1)], [renk('#4d74c0', 0, .25, .12), renk('#3a5aa0', 0, .25, .1), renk('#a9c6f4', 0, .2, .25), renk('#141a38')], 4, boya=lambda i, j: 3 if i in (8, 9) else (2 if i in (0, 2, 6) else j % 2))
    levha([(-.46, .18), (.46, .18), (.46, .58), (-.46, .58)], -.73, .04, c['krem'], c['bez2']); damla(0, -.76, .36, .18, renk('#24346e'))
    T1, T2, T3 = renk('#fdf6e4'), renk('#e3d3ae'), renk('#6fa4d8')
    def tuy():                                                         # tüy kalem
        Y = [(0, 0), (.02, .5), (.1, 1.0), (.26, 1.5), (.52, 1.95)]; boru([(x, 0, z) for x, z in Y], [.035, .04, .035, .025, .01], c['altin'], 5)
        sol, sag = [(-.02, .55), (-.22, .72), (-.2, .98), (-.08, 1.04), (-.12, 1.32), (.06, 1.62), (.3, 1.88), (.54, 2.0)], [(.04, .55), (.26, .78), (.38, 1.08), (.32, 1.16), (.5, 1.4), (.56, 1.7), (.54, 2.0)]
        orta = [(.03, .55), (.06, .8), (.1, 1.0), (.18, 1.28), (.26, 1.5), (.38, 1.74), (.54, 2.0)]
        for P, m in ((sol, T1), (sag, T2)): Q = P + orta[-2::-1]; o = ag([(x, 0 if q >= len(P) else .05, z) for q, (x, z) in enumerate(Q)], [tuple(range(len(Q)))], m); o.modifiers.new('k', 'SOLIDIFY').thickness = .025
        ag([(.36, .02, 1.9), (.54, -.02, 2.01), (.57, .02, 1.72), (.4, -.04, 1.72)], [(0, 1, 2, 3)], T3)
    grup(tuy, T(-.1, 0, .85) @ D(12, 'Y') @ Matrix.Diagonal((1.15, 1, 1, 1)))
@mal('harita')
def _():
    c = R(); k1, k2, k3 = renk('#f0dca6'), renk('#cfae70'), renk('#fbeec8'); y = renk('#8a5a2c'); su, kir = renk('#7fbcd4'), renk('#d43a2c')
    def yap():
        levha([(-1.15, .2), (1.15, .2), (1.15, 1.75), (-1.15, 1.75)], 0, .04, k1, k2)
        levha([(-1.15, .3), (-.5, .3), (-.42, .55), (-.62, .8), (-.5, 1.05), (-.72, 1.3), (-.68, 1.62), (-1.15, 1.62)], -.02, .03, su); levha([(.55, 1.28), (.78, 1.18), (.98, 1.26), (.94, 1.44), (.7, 1.48)], -.02, .03, su)
        boru([(x, -.025, z) for x, z in ((-.5, .3), (-.42, .55), (-.62, .8), (-.5, 1.05), (-.72, 1.3), (-.68, 1.62))], .025, y, 4)
        for x, z in ((-.12, 1.3), (.1, 1.38), (.3, 1.26)): boru([(x - .15, -.03, z - .12), (x, -.03, z + .13), (x + .15, -.03, z - .12)], .03, y, 4)
        for x, z in ((.62, .5), (.84, .56), (.76, .42)): levha([(x - .09, z), (x + .09, z), (x, z + .24)], -.03, .03, renk('#6fa650'))
        for x, z, a in ((-.22, .5, 10), (-.02, .56, 20), (.16, .66, 35), (.3, .8, 50), (.44, .93, 30)): kutu(x, -.03, z, .13, .03, .055, kir, (0, -math.radians(a), 0))
        one(.68, -.02, .98, lambda: torna([(.13, 0), (.13, .04), (.07, .05), (.07, .03), (0, .03)], [kir, k3], 10, boya=lambda i, j: int(i > 2)))
        grup(lambda: rulo(2.42, 0, .15, k3, k1, y, 10, 0, 1.6), T(0, .04, 1.86))
    grup(yap, T(0, .1, .12) @ D(-18, 'X')); grup(lambda: rulo(2.42, 0, .27, k3, k1, y, 12, 0, 2.4), T(0, -.02, .27))
    for x in (-.8, .8): silindir((x, .72, 1.7), (x, 1.1, 0), .05, c['tahta2'], 5)
@mal('tup')
def _():
    c = R(); d1, d2, d3 = renk('#b8743e'), renk('#8c5029'), renk('#d8a062'); a = c['altin']; k = [renk('#f6e8c4'), renk('#dcc08a')]
    def yap():
        boru([(-1.05, 0, 0), (.85, 0, 0)], .33, [d1, d2, d3], 12, boya=lambda i, j: 1 if i < 0 else (2 if j % 6 == 2 else 0))
        for x, w, m in ((-1.0, .16, d3), (-.62, .1, d2), (.3, .1, d2), (.78, .18, d3)): boru([(x - w / 2, 0, 0), (x + w / 2, 0, 0)], .37, m, 12)
        for x in (-1.1, .68, .88): boru([(x - .025, 0, 0), (x + .025, 0, 0)], .385, a, 12)
        boru([(.85, 0, 0), (1.26, 0, 0)], .25, k, 10, boya=lambda i, j: int(i < 0)); K = 20; boru([(1.265, .22 * (1 - .9 * i / K) * cos(i * .75), .22 * (1 - .9 * i / K) * sin(i * .75)) for i in range(K + 1)], .016, renk('#a07838'), 4)
        levha([(-.42, -.02), (-.16, -.22), (.1, -.02), (-.16, .18)], -.37, .06, d3); levha([(-.28, -.02), (-.16, -.12), (-.04, -.02), (-.16, .08)], -.4, .06, a)
        boru([(-.62, -.36, .1), (-.7, -.52, -.3), (-.3, -.62, -.62), (.1, -.58, -.44), (.3, -.36, -.06)], .05, d2, 5)
    grup(yap, T(-.1, 0, 1.12) @ D(-84, 'Y'))
    grup(lambda: (boru([(0, 0, 0), (.3, 0, 0)], .37, [d3, d2], 12, boya=lambda i, j: int(i < 0)), boru([(.0, 0, 0), (.05, 0, 0)], .39, a, 12)), T(.62, -.5, .37) @ D(-20, 'Z'))

# ---------- 3. büyülü eşyalar ----------
def billur(x, y, z, r, h, ex, ey, tonlar, n=6):
    m = [renk(t, 0, .2, q) for t, q in zip(tonlar, (.35, .5, .9))]
    grup(lambda: torna([(r * .7, -.1), (r, h * .3), (r * .92, h * .72), (0, h)], m, n, boya=lambda i, j: 2 if i == 2 and j % 2 else (j + i) % 3), T(x, y, z) @ D(ex, 'Y') @ D(ey, 'X'))
@mal('kristal')
def _():
    t1, t2, t3 = renk('#9aa0a8'), renk('#7d848e'), renk('#b9bec4'); orgu([elips(1.0, .7, 0, 9), elips(1.08, .76, .14, 9, .2), elips(.84, .6, .36, 9, .1), elips(.5, .36, .46, 9)], [t1, t2, t3], lambda i, j: (i * 2 + j) % 3)
    a, b = ('#4f8df0', '#7db8ff', '#d2ebff'), ('#8a62ec', '#b08dff', '#e8daff')
    for p in ((0, .05, .3, .36, 1.95, 3, 0, a), (-.44, -.02, .28, .26, 1.3, -24, 4, b), (.46, 0, .28, .27, 1.4, 25, 2, b), (-.16, -.34, .28, .2, .9, -10, 22, a), (.28, -.36, .26, .18, .75, 18, 26, a), (.1, .3, .3, .24, 1.5, 12, -14, a), (-.78, -.1, .2, .15, .62, -40, 8, a), (.8, -.1, .18, .15, .6, 44, 6, a)): billur(*p)
@mal('kure')
def _():
    c = R(); a = c['altin']; m = [renk(h, 0, .25, q) for h, q in (('#4b52d8', .35), ('#7a5cf0', .5), ('#5aa8f8', .6), ('#c6e4ff', 1.1))]
    n, k = 14, 9; torna([(0 if i in (0, k) else .86 * sin(pi * i / k), .86 - .86 * cos(pi * i / k)) for i in range(k + 1)], m, n, z=.66, boya=lambda i, j: 3 if (i, j) in ((6, 8), (6, 7), (5, 7)) else ((j + i * 2) // 3) % 3)
    boru([(.89 * cos(t) * cos(p), .89 * cos(t) * sin(p), 1.52 + .89 * sin(t)) for t, p in ((-.55 + 1.5 * i / 14, math.radians(-165 + 150 * i / 14)) for i in range(15))], [.02 + .035 * sin(pi * i / 14) for i in range(15)], renk('#e2f2ff', 0, .3, 1.6), 5)
    halka(0, 0, .86, .62, .08, a, 14); torna([(.66, 0), (.7, .1), (.5, .18), (.3, .24)], [c['altin2'], a], 10, boya=lambda i, j: int(i == 1))
    for i in range(4):
        t = pi / 4 + i * pi / 2 + .2; boru([(r * cos(t), r * sin(t), z) for r, z in ((.5, .1), (.34, .34), (.44, .6), (.66, .84), (.86, 1.1), (.8, 1.24))], [.09, .075, .07, .075, .06, .035], a, 6); top(.6 * cos(t), .6 * sin(t), .1, .12, c['altin2'])
@mal('degnek')
def _():
    c = R(); a = c['altin']; t = [renk('#8a5732'), renk('#a9713f'), renk('#c48d55')]
    def yap():
        boru([(-1.2, 0, 0), (-1.05, 0, 0), (-.5, 0, 0), (0, 0, .03), (.5, 0, -.01), (.95, 0, .02)], [.1, .15, .13, .12, .105, .085], t, 7, boya=lambda i, j: max(j, 0) % 3)
        K = 26; boru([(-.15 + 1.0 * i / K, .135 * cos(i * .75), .01 + .135 * sin(i * .75)) for i in range(K + 1)], .028, a, 5)
        for x, r in ((-1.12, .17), (-.55, .165), (-.45, .165), (-.2, .155)): boru([(x - .03, 0, 0), (x + .03, 0, 0)], r, a, 8)
        for i in range(4): u = i * pi / 2 + .4; boru([(.9, .08 * cos(u), .02 + .08 * sin(u)), (1.05, .2 * cos(u), .02 + .2 * sin(u)), (1.24, .16 * cos(u), .02 + .16 * sin(u))], .035, a, 5)
        grup(lambda: torna([(.05, 0), (.17, .16), (.15, .3), (0, .54)], [renk('#ff8a2e', 0, .2, .9), renk('#ffc05a', 0, .2, 1.4), renk('#fff0b8', 0, .2, 2)], 6, boya=lambda i, j: (i + j) % 3), T(.94, 0, .02) @ D(90, 'Y')); top(-1.26, 0, 0, .13, renk('#d8483a', 0, .3, .2))
    grup(yap, egik(1.0, 28)); besik(1.0, 28, .15, (-.66, .3), 1.75)
@mal('asa_dal')
def _():
    c = R(); random.seed(6); t = [renk('#a9764a'), renk('#8d5d38'), renk('#c29564')]; y = [renk('#a4d85c'), renk('#cdea86'), renk('#7fc04e')]; L = 2.6
    def yap():
        Y = [(0, 0, 0), (.04, 0, .4), (-.03, .02, .8), (.04, 0, 1.2), (-.02, 0, 1.6), (-.12, 0, 1.9), (-.2, 0, 2.2), (-.08, 0, 2.52), (.2, 0, 2.62), (.42, 0, 2.42), (.38, 0, 2.16), (.2, 0, 2.1)]; boru(Y, [.08, .1, .09, .11, .1, .11, .105, .1, .095, .08, .06, .03], t, 7, boya=lambda i, j: (max(j, 0) + i // 3) % 3)
        boru([(-.02, 0, 1.6), (.2, 0, 1.84), (.32, 0, 1.92)], [.08, .05, .03], t[0], 5); boru([(-.2, 0, 2.2), (-.44, 0, 2.4), (-.5, 0, 2.62)], [.08, .05, .025], t[0], 5); boru([(-.02, 0, .95), (-.22, -.02, 1.12)], [.07, .03], t[1], 5)
        billur(.13, -.02, 2.16, .13, .36, 8, 0, ('#4fd070', '#8cf09c', '#e2ffdc'))
        for i, (x, z, dx, dz) in enumerate(((.32, 1.92, 1, .5), (.3, 1.9, .5, 1), (.26, 1.88, 1, -.4), (-.5, 2.6, -.3, 1), (-.5, 2.56, -1, .4), (-.46, 2.44, -1, -.2), (-.4, 2.36, .1, -1), (.1, 2.62, .2, 1), (.3, 2.6, .8, .9), (-.22, 1.12, -1, .5), (-.2, 1.1, -.7, -.6), (-.12, 2.5, -.8, .9))): yaprak((x, -.03, z), (dx, -.25, dz), .34, .1, y[i % 3], (dz, .3, -dx))
        for k in range(5): halka(.02, 0, 1.28 + k * .07, .125, .038, (c['krem'], c['bez'])[k % 2], 8)
        for s, b in ((-.05, .42), (.08, .34)): boru([(s, -.13, 1.3), (s * 1.6, -.2, 1.3 - b)], .022, c['krem'], 4); top(s * 1.6, -.2, 1.28 - b, .055, renk('#d8623a'))
    grup(yap, T(0, 0, .16) @ D(12, 'Y') @ Matrix.Diagonal((1.25, 1.25, 1, 1))); ayaklik(L, 12, .22, .34, .1, 1.1)
@mal('kolye')
def _():
    c = R(); a = c['altin']; k1, k2 = renk('#9a4668'), renk('#7a3150')
    def yap():
        P = [(-.78, 0), (.78, 0), (.86, .5), (.7, 1.0), (.34, 1.28), (.28, 1.78), (.16, 1.9), (-.16, 1.9), (-.28, 1.78), (-.34, 1.28), (-.7, 1.0), (-.86, .5)]; levha(P, .1, .16, k2); v = [(x, .1, z) for x, z in P] + [(x * .62, -.12, .22 + (z - .1) * .8) for x, z in P]; n = len(P)
        ag(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))], [k1, k2, renk('#b0587c')], [i % 2 for i in range(n)] + [2]); boru([(x, .1, z) for x, z in P], .035, a, 5, kapali=True)
        def zn(t): x = .27 * (1 - t) ** .8 + .30 * sin(pi * t) * (1 - t * .3); return x, -.16 + .14 * (1 - t) ** 4, 1.62 - 1.0 * t
        for s in (-1, 1):
            Z = [zn(i / 13) for i in range(14)]; boru([(s * x, y, z) for x, y, z in Z], .028, c['altin2'], 5)
            for i, (x, y, z) in enumerate(Z): top(s * x, y - .02, z, .055 if i % 2 else .04, a)
        one(0, -.18, .47, lambda: (torna([(.3, 0), (.33, .05), (.27, .12), (.22, .08)], a, 10), torna([(.24, .06), (.2, .17), (.1, .23), (0, .23)], [renk('#1fae6c', 0, .15, .4), renk('#4fe09a', 0, .15, .5), renk('#c8ffe2', 0, .15, .8)], 8, boya=lambda i, j: (i + j) % 2 if i < 2 else 2)))
        for x, z in ((-.17, .16), (0, .08), (.17, .16)): damla(x, -.24, z, .09, a)
    grup(yap, T(0, 0, .13) @ D(-13, 'X')); orgu([pahli(1.5, .8, 0, .08, 0, .12), pahli(1.5, .8, .1, .08, 0, .12), pahli(1.36, .66, .16, .08, 0, .12)], c['tahta'])
@mal('tac')
def _():
    c = R(); a, b = c['altin'], c['altin2']; yastik(renk('#5470c0'), renk('#40589e'), renk('#6c88d6'), c['gumus'], 1.05); n = 28
    def h(t): on = max(0, cos(t + pi / 2)); return .2 + .42 * on ** 8 + .1 * max(0, cos((t + pi / 2) * 6)) * (on > .2)
    def yap():
        H = []
        for i in range(n + 1): t = 2 * pi * i / n - pi / 2; x, y, u = cos(t), sin(t), h(t); H.append([(.78 * x, .66 * y, 0), (.83 * x, .71 * y, 0), (.83 * x, .71 * y, u), (.78 * x, .66 * y, u)])
        orgu(H, [a, b], lambda i, j: int(j in (0, 3)), (0, 0)); boru([(.84 * cos(t), .72 * sin(t), .03) for t in (2 * pi * i / n for i in range(n))], .035, b, 5, kapali=True)
        one(0, -.72, .3, lambda: torna([(.15, 0), (.13, .08), (.06, .13), (0, .13)], [renk('#e0304a', 0, .15, .4), renk('#ff6a78', 0, .15, .5), renk('#ffd0d4', 0, .15, .8)], 8, boya=lambda i, j: (i + j) % 2 if i < 2 else 2))
        for s in (-1, 1):
            for g, r in ((32, .075), (62, .06)): t = math.radians(-90 + s * g); top(.84 * cos(t), .72 * sin(t), .15, r, renk('#8fd8ff', 0, .2, .5))
    grup(yap, T(0, -.05, .78) @ D(17, 'X') @ Matrix.Scale(1.05, 4))
@mal('cizme')
def _():
    c = R(); d1, d2, d3, k = renk('#b5743f'), renk('#94582c'), renk('#d9a263'), c['koyuderi']
    def tek():
        n = 10; orgu([elips(a, b, z, n, pi / n, cx) for cx, a, b, z in ((0, .3, .27, .42), (0, .28, .25, .7), (-.02, .32, .29, 1.1), (-.03, .38, .33, 1.5))], [d1, d2], lambda i, j: int(j % 5 == 2))
        orgu([elips(a, a * .88, z, n, pi / n, -.03) for a, z in ((.42, 1.36), (.47, 1.44), (.5, 1.78), (.46, 1.84), (.38, 1.8), (.34, 1.5))], [d3, c['krem'], k], lambda i, j: 2 if i in (4, -2) else int(i in (2, 3)))
        def kes(x, w, h, z=.12): return [(x, -w, z), (x, -w, z + h * .5), (x, -w * .6, z + h), (x, w * .6, z + h), (x, w, z + h * .5), (x, w, z)]
        orgu([kes(-.34, .16, .3), kes(-.26, .25, .45), kes(.05, .28, .5), kes(.34, .29, .38), kes(.66, .27, .29), kes(.88, .18, .23), kes(.98, .07, .13)], [d1, d2, d3], lambda i, j: 2 if i in (4, 5) or i < 0 else int(j in (0, 4)))
        S_ = [(-.38, -.15), (-.2, -.27), (.35, -.31), (.7, -.29), (.95, -.18), (1.05, 0), (.95, .18), (.7, .29), (.35, .31), (-.2, .27), (-.38, .15)]; orgu([[(x, y, z) for x, y in S_] for z in (.06, .13)], k); kutu(-.18, 0, .05, .38, .46, .1, k)
        boru([(.32 * cos(t) + .02, .3 * sin(t), .62 + .05 * cos(t)) for t in (2 * pi * i / 12 for i in range(12))], .06, k, 5, kapali=True); kutu(.06, -.32, .62, .2, .07, .18, c['altin']); kutu(.06, -.36, .62, .1, .03, .09, k)
        for z in (.95, 1.15): boru([(.36 * cos(t) - .02, .32 * sin(t), z) for t in (2 * pi * i / 12 for i in range(12))], .028, d3, 4, kapali=True)
        levha([(.0, 1.7), (-.12, 1.6), (0, 1.5), (.12, 1.6)], -.48, .06, c['altin'])
    grup(tek, T(.1, .5, 0) @ D(14, 'Z')); grup(tek, T(-.25, -.2, 0) @ D(-4, 'Z'))
@mal('eldiven')
def _():
    c = R(); d1, d2, d3 = renk('#b5603a'), renk('#91472a'), renk('#d88a58'); a = c['altin']; g = [c['gumus'], c['celik']]
    def tek():
        torna([(.52, 0), (.56, .08), (.44, .4), (.36, .7), (.34, .8)], [d2, d1, d3], 10, basik=.72, boya=lambda i, j: 2 if i == 0 else j % 2); boru([(.55 * cos(t), .4 * sin(t), .06) for t in (2 * pi * i / 12 for i in range(12))], .05, a, 5, kapali=True); boru([(.37 * cos(t), .27 * sin(t), .74) for t in (2 * pi * i / 12 for i in range(12))], .05, a, 5, kapali=True)
        orgu([pahli(.66, .34, .72, .1), pahli(.84, .36, 1.0, .1), pahli(.88, .36, 1.32, .1), pahli(.8, .28, 1.46, .1)], d1)
        for x, L, e in ((-.33, .5, -.09), (-.11, .64, -.03), (.12, .62, .04), (.33, .48, .11)):
            Y = [(x, 0, 1.36), (x + e * .5, -.02, 1.4 + L * .5), (x + e, -.05, 1.42 + L), (x + e * 1.1, -.06, 1.5 + L)]; boru(Y, [.12, .115, .1, .05], [d1, d3], 7, boya=lambda i, j: j % 2 if i >= 0 else 1)
            kutu(x + e * .4, -.12, 1.4 + L * .42, .17, .07, .17, g[0], (0, e * 1.4, 0)); kutu(x + e * .8, -.13, 1.41 + L * .78, .14, .06, .13, g[1], (0, e * 1.4, 0))
        boru([(.34, 0, .92), (.6, -.05, 1.14), (.7, -.08, 1.4), (.7, -.08, 1.52)], [.13, .13, .11, .05], d3, 7)
        levha([(-.34, .92), (.32, .92), (.4, 1.3), (.2, 1.42), (-.2, 1.42), (-.4, 1.3)], -.24, .1, g[0], g[1]); one(0, -.24, 1.16, lambda: torna([(.15, 0), (.13, .06), (.05, .1), (0, .1)], renk('#49b4ff', 0, .2, .7), 8))
        levha([(-.3, .14), (.3, .14), (.24, .64), (0, .72), (-.24, .64)], -.42, .1, g[0], g[1])
    grup(tek, T(-.62, -.05, 0) @ D(-7, 'Y') @ Matrix.Diagonal((-1, 1, 1, 1)) @ D(6, 'Z')); grup(tek, T(.66, 0, 0) @ D(7, 'Y') @ D(6, 'Z'))
@mal('kemer')
def _():
    c = R(); d1, d2, d3 = renk('#b06a38'), renk('#87491f'), renk('#d39a5c'); a = c['altin']; n = 30
    def yap():
        def bant(r, z0, z1, m1, m2, k=.06):
            H = []
            for i in range(n + 1): t = 2 * pi * i / n - pi / 2; x, y = cos(t), sin(t); H.append([((1.15 + r) * x, (.8 + r) * y, z0), ((1.15 + r + k) * x, (.8 + r + k) * y, z0), ((1.15 + r + k) * x, (.8 + r + k) * y, z1), ((1.15 + r) * x, (.8 + r) * y, z1)])
            orgu(H, [m1, m2], lambda i, j: int(j in (0, 3)), (0, 0))
        bant(0, 0, .46, d1, d2); bant(.02, .03, .09, d3, d3); bant(.02, .37, .43, d3, d3)
        for i in range(16):
            t = 2 * pi * (i + .5) / 16 - pi / 2
            if 1 <= i <= 14: top(1.22 * cos(t), .87 * sin(t), .23, .075, a)
        levha([(-.36, -.08), (.36, -.08), (.44, .0), (.44, .46), (.36, .54), (-.36, .54), (-.44, .46), (-.44, 0)], -1.0, .12, a, c['altin2']); levha([(-.28, .02), (.28, .02), (.28, .44), (-.28, .44)], -1.03, .06, d2)
        one(0, -1.02, .23, lambda: torna([(.19, 0), (.17, .1), (.08, .16), (0, .16)], [renk('#e0304a', 0, .15, .4), renk('#ff6a78', 0, .15, .5), renk('#ffd0d4', 0, .15, .8)], 8, boya=lambda i, j: (i + j) % 2 if i < 2 else 2))
        for s in (-1, 1): kutu(s * .62, -.8, .23, .1, .16, .54, a, (0, 0, s * .35))
        def kese_(): orgu([pahli(.36, .2, -.34), pahli(.42, .24, -.24, .06), pahli(.42, .24, .12, .06), pahli(.34, .16, .2, .05)], d3); kutu(0, -.13, .04, .4, .04, .2, d2); top(0, -.16, -.04, .045, a)
        grup(kese_, T(1.06, -.62, .2) @ D(52, 'Z'))
    grup(yap, T(0, 0, .3) @ D(24, 'X'))
@mal('gozluk')
def _():
    c = R(); a, b = renk('#dcab52', .35, .4), renk('#a87630', .35, .45); d1, d2 = renk('#9a5a30'), renk('#7a4223'); m = [renk('#58b8e8', 0, .15, .35), renk('#8fdcff', 0, .15, .5), renk('#e2f7ff', 0, .15, .8)]
    def yap():
        for s in (-1, 1):
            one(s * .56, 0, .55, lambda: (torna([(.42, -.3), (.5, -.22), (.5, .06), (.54, .1), (.54, .22), (.46, .26), (.42, .16)], [a, b, renk('#f0c878', .3, .4)], 12, boya=lambda i, j: 1 if i in (0, 2, 5) else (2 if i in (3, 4) else 0)), torna([(.44, .14), (.3, .2), (0, .22)], m, 8, boya=lambda i, j: 2 if j in (3, 4) and i == 0 else (i + j) % 2)), egim=-3)
            for k in range(6): t = k * pi / 3 + .3; top(s * .56 + .5 * cos(t), -.23, .55 + .5 * sin(t), .045, b)
            kutu(s * 1.1, .1, .55, .14, .3, .36, b)
        boru([(-.14, -.05, .62), (0, -.12, .68), (.14, -.05, .62)], .08, b, 6)
        H = []
        for i in range(15): t = pi * i / 14; x, y = cos(t), sin(t); H.append([(1.08 * x, .1 + 1.0 * y, .4), (1.16 * x, .1 + 1.08 * y, .4), (1.16 * x, .1 + 1.08 * y, .72), (1.08 * x, .1 + 1.0 * y, .72)])
        orgu(H, [d1, d2], lambda i, j: int(j in (0, 2))); kutu(.98, .72, .56, .12, .3, .4, a, (0, 0, .6))
    grup(yap, T(0, 0, .0) @ D(12, 'X'))
@mal('supurge')
def _():
    c = R(); random.seed(9); t = [renk('#b07a48'), renk('#94612f'), renk('#cc9a62')]; s = [renk('#e6c46a'), renk('#cda548'), renk('#f4dc94')]; L = 2.6
    def yap():
        boru([(0, 0, 0), (.04, 0, .5), (-.03, 0, 1.0), (.0, 0, 1.4)], [.08, .09, .085, .1], t, 7, boya=lambda i, j: max(j, 0) % 3); n = 15
        orgu([[(a * (1.06 if j % 2 else .94) * cos(2 * pi * j / n), a * .72 * (1.06 if j % 2 else .94) * sin(2 * pi * j / n), z + (.16 if j % 2 == 0 and z > 2.4 else 0)) for j in range(n)] for a, z in ((.12, 1.16), (.2, 1.28), (.19, 1.4), (.42, 1.72), (.62, 2.2), (.7, 2.5))], s, lambda i, j: j * 2 % 3 if i >= 0 else 1)
        for k in range(34): u = k * 2.4; r = .1 + .56 * (k % 6) / 5; boru([(r * .8 * cos(u), r * .6 * sin(u), 2.2), (r * 1.2 * cos(u), r * .85 * sin(u), 2.72 + .06 * (k % 4))], [.05, .02], s[k % 3], 4)
        for k in range(9): u = -pi * (k + .5) / 9; boru([(q * cos(u), q * .72 * sin(u), z) for q, z in ((.24, 1.42), (.46, 1.74), (.66, 2.2), (.76, 2.6))], [.03, .035, .035, .015], s[(1, 2)[k % 2]], 4)
        for z, m in ((1.3, c['kirmizi']), (1.4, c['kirmizi']), (1.64, renk('#e8583e'))): halka(0, 0, z, .23 if z < 1.5 else .4, .045, m, 12, basik=.75)
    grup(yap, T(0, 0, .16) @ D(18, 'Y')); ayaklik(L, 18, .2, .3, .1, 1.05)

# ---------- 4. yolculuk ve ev eşyası ----------
@mal('sandik')
def _():
    c = R(); t = [renk('#b57a45'), renk('#99612f'), renk('#c99158')]; m, m2 = c['altin'], c['altin2']; W, Dp = 1.95, 1.2; n = 8
    kutu(0, 0, .06, W + .08, Dp + .08, .12, t[1])
    for i in range(3): kutu(0, 0, .25 + i * .27, W, Dp, .255, t[i % 3])
    def yay(x, r, r2, z=.98): return [(x, -r * cos(pi * i / n), z + r2 * sin(pi * i / n)) for i in range(n + 1)]
    orgu([yay(-W / 2 - .03, .64, .52), yay(W / 2 + .03, .64, .52)], t, lambda i, j: j % 3 if i >= 0 else 1); kutu(0, 0, .95, W + .05, Dp + .06, .05, c['koyuderi'])
    for x in (-.86, 0, .86): orgu([yay(x - .09, .69, .57), yay(x + .09, .69, .57)], [m, m2], lambda i, j: int(i < 0)); kutu(x, 0, .46, .18, Dp + .08, .92, m)
    for x in (-.86, .86):
        for z in (.2, .72, 1.1): top(x, -.66, z, .045, m2)
    levha([(-.2, .66), (.2, .66), (.24, .8), (.24, 1.14), (-.24, 1.14), (-.24, .8)], -.78, .12, renk('#ffd977', .3, .4), m2); one(0, -.79, .94, lambda: torna([(.06, 0), (.06, .02)], c['koyuderi'], 8)); kutu(0, -.79, .84, .05, .02, .16, c['koyuderi'])
    halka(1.06, 0, .56, .2, .045, m, 10, 5, D(90, 'Y') @ D(90, 'Z'))
@mal('levye')
def _():
    c = R(); m = [renk('#c2ccd4', .3, .4), renk('#98a4ae', .3, .45), renk('#dfe6ec', .3, .35)]; k = renk('#d8483a'); L = 2.4
    def yap():
        boru([(0, 0, .08), (0, 0, .6), (0, 0, 1.2), (0, 0, 1.95), (.05, 0, 2.2), (.2, 0, 2.4), (.42, 0, 2.42), (.58, 0, 2.28)], [.12, .12, .12, .12, .12, .125, .12, .1], m, 6, boya=lambda i, j: max(j, 0) % 3)
        for s in (-1, 1): boru([(.52, s * .05, 2.34), (.68, s * .11, 2.16), (.78, s * .13, 1.96)], [.09, .075, .03], m[2], 5)
        orgu([[(-.12, -.1, .3), (.12, -.1, .3), (.12, .1, .3), (-.12, .1, .3)], [(-.17, -.03, 0), (.17, -.03, 0), (.17, .03, 0), (-.17, .03, 0)]], m[2]); boru([(0, 0, .75), (0, 0, 1.5)], .145, [k, renk('#b5362a')], 8, boya=lambda i, j: j % 2)
        for z in (.75, 1.5): halka(0, 0, z, .14, .035, m[1], 8)
    grup(yap, T(0, 0, .16) @ D(18, 'Y')); ayaklik(L, 18, .22, .26, .13, 1.1)
@mal('kanca')
def _():
    c = R(); m = [renk('#cbd4db', .3, .4), renk('#9aa6b0', .3, .45)]; ay = lambda i, j: max(j, 0) % 2
    for z, r, k in ((.1, .98, 0), (.28, .94, .6), (.46, .97, 1.1), (.1, .74, .4), (.28, .72, 1.3)): halat([((r + .02 * sin(3 * t + k * 5)) * cos(t), (r + .02 * sin(3 * t + k * 5)) * sin(t) * .85, z + .02 * sin(2 * t + k * 9)) for t in (2 * pi * i / 30 for i in range(30))], .105, True)
    halat([(.7, -.2, .5), (.4, -.1, .66), (.1, -.05, .62), (0, 0, .74), (0, 0, .92)], .09); halat([(.6, -.6, .4), (.95, -.75, .14), (1.35, -.7, .1), (1.55, -.5, .1)], .1)
    def yap():
        boru([(0, 0, .2), (0, 0, 1.2)], [.09, .11], m, 6, boya=ay); halka(0, 0, .08, .15, .05, m[0], 10, 5, D(90, 'X'))
        for i in range(4):
            t = pi / 4 + .35 + i * pi / 2; boru([(r * cos(t), r * sin(t), z) for r, z in ((0, 1.12), (.22, 1.4), (.5, 1.5), (.76, 1.34), (.86, 1.02))], [.1, .1, .09, .08, .02], m, 6, boya=ay)
            boru([(r * cos(t), r * sin(t), z) for r, z in ((.74, 1.2), (.6, 1.08))], [.06, .015], m[0], 5)
        torna([(.15, 0), (.2, .1), (.14, .22)], c['altin'], 8, z=1.08); halka(0, 0, .5, .12, .05, c['ip'], 8); halka(0, 0, .4, .12, .05, c['ip2'], 8)
    grup(yap, T(0, 0, .78) @ D(7, 'Y'))
@mal('zincir')
def _():
    m = [renk('#c8d2da', .3, .38), renk('#9ca8b2', .3, .42), renk('#dde4ea', .3, .35)]
    def dolam(r, y, n, faz, z=1.12): return [(r * cos(t), y, z + r * sin(t)) for t in (faz + 2 * pi * i / n for i in range(n + 1))]
    grup(lambda: (zincirle(dolam(.96, -.14, 18, .1), m, .3, .062, 1.5), zincirle(dolam(.93, .14, 18, .3), m, .3, .062, 1.5, 1), zincirle(dolam(.66, 0, 12, .2), m, .3, .062, 1.5)), D(-8, 'X') @ T(0, 0, .06))
    Y = [Vector(p) for p in ((.78, -.3, 1.62), (.82, -.42, 1.3), (.84, -.46, .97), (.9, -.5, .64), (1.0, -.56, .33), (1.22, -.62, .1), (1.52, -.6, .08), (1.8, -.44, .08))]; zincirle(Y, m, .3, .062, 1.45)
    for x, z in ((-.62, .18), (.45, .1)): pass
    R_ = R(); halka(1.98, -.3, .09, .2, .06, R_['altin'], 10, 5)
@mal('kelepce')
def _():
    m, m2, m3 = renk('#c3cdd5', .3, .4), renk('#94a0aa', .3, .45), renk('#dfe6ec', .3, .35); c = R(); n = 16
    def tek():
        H = []
        for i in range(n + 1): t = 2 * pi * i / n + .1; H.append([(r * cos(t), y, r * sin(t)) for r, y in ((.46, -.17), (.6, -.17), (.6, .17), (.46, .17))])
        orgu(H, [m, m2, m3], lambda i, j: 2 if j == 0 else (1 if j in (2, 3) else 0), (0, 0))
        for y in (-.17, .17): halka(0, y, 0, .59, .035, m2, 16, 4, D(90, 'X'))
        kutu(0, -.02, .66, .3, .4, .2, m2); kutu(0, -.23, .66, .16, .04, .12, c['altin']); kutu(0, -.255, .66, .04, .02, .07, c['koyuderi']); [top(x, -.2, z, .05, m2) for x, z in ((-.5, .18), (.5, .18), (-.4, -.35), (.4, -.35))]
    grup(tek, T(-.72, .1, .64) @ D(16, 'Z')); grup(tek, T(.76, -.1, .64) @ D(-6, 'Z'))
    zincirle([(-.72, -.02, 0.12 + .0), (-.62, -.42, .09), (-.36, -.62, .08), (-.06, -.7, .08), (.24, -.72, .08), (.52, -.62, .09), (.74, -.36, .1)], [m3, m], .27, .055, 1.5)
@mal('kilit')
def _():
    c = R(); a, b, k = c['altin'], c['altin2'], renk('#3a2a20'); g, g2 = renk('#ccd5dc', .3, .38), renk('#9aa6b0', .3, .42)
    orgu([[(x * s, y, z * s + .62 * (1 - s)) for x, z in ((-.6, .06), (.6, .06), (.72, .2), (.72, .9), (.56, 1.16), (-.56, 1.16), (-.72, .9), (-.72, .2))] for y, s in ((-.3, .88), (-.22, 1), (.22, 1), (.3, .88))], [a, b], lambda i, j: int(i in (0, 2) and j % 2))
    boru([(-.42, 0, 1.0), (-.42, 0, 1.5), (-.34, 0, 1.78), (-.14, 0, 1.94), (.14, 0, 1.94), (.34, 0, 1.78), (.42, 0, 1.5), (.42, 0, 1.0)], .115, [g, g2], 8, boya=lambda i, j: j % 2); [torna([(.17, 0), (.17, .08)], b, 8, x, 0, 1.13) for x in (-.42, .42)]
    one(0, -.3, .66, lambda: (torna([(.3, 0), (.3, .04), (.25, .06)], renk('#ffdc84', .3, .4), 12), torna([(.1, .05), (.1, .075)], k, 10))); levha([(-.045, .66), (-.09, .42), (.09, .42), (.045, .66)], -.385, .03, k)
    for x in (-.52, .52):
        for z in (.26, .96): top(x, -.29, z, .055, b)
    def anahtar():
        halka(0, 0, 1.36, .24, .075, g, 12, 6, D(90, 'X')); boru([(0, 0, 0), (0, 0, 1.12)], .07, [g, g2], 6, boya=lambda i, j: max(j, 0) % 2); torna([(.12, 0), (.12, .08)], g2, 8, z=1.04); torna([(.1, 0), (.1, .06)], g2, 8, z=.86)
        levha([(.04, .02), (.32, .02), (.32, .14), (.2, .14), (.2, .22), (.34, .22), (.34, .36), (.04, .36)], -.045, .09, g, g2)
    grup(anahtar, T(.88, -.5, .08) @ D(-14, 'X') @ D(12, 'Y'))
@mal('ayna')
def _():
    c = R(); a, b = c['altin'], c['altin2']; m = [renk('#bfe2f2', .1, .15, .35), renk('#e8f8ff', .1, .15, .6), renk('#93c6e2', .1, .15, .3)]
    def yap():
        P = [(.66 * cos(t), .8 * sin(t)) for t in (2 * pi * i / 16 for i in range(16))]; levha([(x, 1.62 + z) for x, z in P], -.02, .1, b); halka(0, -.02, 1.62, .66, .1, a, 20, 6, D(90, 'X'), 1.2)
        Q = [(x * .9, 1.62 + z * .9) for x, z in P]; levha(Q, -.05, .04, m[0]); ag([(-.42, -.06, 1.3), (-.18, -.06, 1.06), (.44, -.06, 1.96), (.2, -.06, 2.2)], [(0, 1, 2, 3)], m[1]); ag([(-.02, -.06, 1.0), (.12, -.06, .98), (.55, -.06, 1.6), (.52, -.06, 1.76)], [(0, 1, 2, 3)], m[1])
        for k in range(8): t = k * pi / 4 + pi / 8; top(.68 * cos(t), -.08, 1.62 + .82 * sin(t), .085, renk('#ffdc84', .3, .4))
        top(0, -.1, 2.44, .13, renk('#e0405a', 0, .2, .4)); torna([(.13, .72), (.2, .8), (.12, .9)], a, 8); boru([(0, 0, .0), (0, 0, .3), (0, 0, .78)], [.13, .09, .11], [c['krem'], c['bez']], 8, boya=lambda i, j: j % 2); torna([(.1, 0), (.17, .08), (.1, .18)], a, 8, z=-.1)
    grup(yap, T(0, -.06, .26) @ D(-6, 'X')); torna([(.56, 0), (.6, .08), (.42, .18), (.2, .24), (.17, .36)], [c['tahta'], c['tahta3']], 10, boya=lambda i, j: int(i == 1))
@mal('buyutec')
def _():
    c = R(); g, g2 = renk('#d5dde4', .3, .35), renk('#a3afb9', .3, .4); m = [renk('#a9dcf4', 0, .15, .35, .55), renk('#f4fcff', 0, .15, .7, .8)]; t = [renk('#8a4a2c'), renk('#a8623c')]
    def yap():
        halka(0, 0, 0, .74, .1, g, 18, 6, D(90, 'X')); halka(0, -.03, 0, .69, .05, g2, 18, 5, D(90, 'X')); one(0, 0, 0, lambda: torna([(.7, -.03), (.62, .04), (.3, .09), (0, .1)], m[0], 14))
        ag([(-.5, -.13, -.02), (-.4, -.13, -.24), (.2, -.13, .46), (.0, -.13, .52)], [(0, 1, 2, 3)], m[1]); ag([(-.16, -.13, -.4), (-.04, -.13, -.46), (.46, -.13, .14), (.42, -.13, .28)], [(0, 1, 2, 3)], m[1])
        boru([(0, 0, -.8), (0, 0, -1.0)], .085, g2, 8); torna([(.13, 0), (.17, .06), (.13, .14)], g, 8, z=-1.06); torna([(.1, 0), (.15, .1), (.13, .45), (.17, .75), (.12, .82)], t, 8, z=-1.86, boya=lambda i, j: j % 2); torna([(.08, 0), (.16, .06), (.14, .14)], g, 8, z=-1.96)
    grup(yap, T(.28, -.1, 1.7) @ D(27, 'Y'))                          # sap sola aşağı iner
    k1, k2 = renk('#c0463c'), renk('#a2352e'); orgu([pahli(1.5, .95, 0, .1, -.45), pahli(1.5, .95, .13, .1, -.45), pahli(1.4, .85, .18, .08, -.45)], [c['tahta'], c['tahta3']], lambda i, j: int(i == 1)); boru([(-.36, .16, .1), (-.14, .1, .72)], .06, c['tahta2'], 6); boru([(-.4, .1, .78), (-.36, -.24, .74)], .045, c['tahta3'], 6); boru([(.1, .1, .58), (.12, -.24, .62)], .045, c['tahta3'], 6); boru([(-.42, .1, .78), (.12, .1, .57)], .055, c['tahta'], 6)
@mal('durbun')
def _():
    c = R(); a, b, h = renk('#e4b04c', .35, .38), renk('#b07c2c', .35, .42), renk('#ffdc8c', .3, .35); d1, d2 = renk('#9a5530'), renk('#7c4022'); m = [renk('#6cc4f0', 0, .15, .4), renk('#a8e6ff', 0, .15, .6), renk('#f0fbff', 0, .15, .9)]
    def yap():
        for x0, x1, r, p in ((-1.4, -.72, .2, (a, h)), (-.78, -.02, .27, (a, h)), (-.08, 1.0, .35, (d1, d2))): boru([(x0, 0, 0), (x1, 0, 0)], r, list(p), 12, boya=lambda i, j: j % 2 if i >= 0 else 0)
        for x, w, r, k in ((-1.42, .1, .26, b), (-.76, .12, .31, h), (-.04, .14, .4, h), (.3, .05, .37, a), (.7, .05, .37, a), (1.0, .2, .43, h), (1.1, .05, .45, b)): boru([(x - w / 2, 0, 0), (x + w / 2, 0, 0)], r, k, 14)
        grup(lambda: torna([(.37, 0), (.3, .05), (0, .08)], m, 10, boya=lambda i, j: 2 if j in (6, 7) and i == 0 else (i + j) % 2), T(1.12, 0, 0) @ D(90, 'Y'))
    grup(yap, egik(1.16, 24)); besik(1.16, 24, .36, (.0, .62), 1.5)
@mal('cadir')
def _():
    c = R(); k = [renk('#ecdcb2'), renk('#d3bd88'), renk('#f8eed0')]; s = renk('#c8503c'); ic = renk('#5a4632'); W, H, L = 1.25, 1.75, 1.05
    ag([(-W * .97, L, 0), (W * .97, L, 0), (0, L, H * .97)], [(0, 1, 2)], ic); ag([(-W, -L + .1, .005), (W, -L + .1, .005), (W, L, .005), (-W, L, .005)], [(0, 1, 2, 3)], renk('#8a6a48'))
    for t in (-1, 1):                                                  # yan bezler: şeritli, ortası hafif çökük
        n = 6; v, f, no = [], [], []
        for i in range(n + 1):
            y = -L + 2 * L * i / n; u = .05 * sin(pi * i / n)
            v += [(0, y, H - u), (t * (W * .5 - u), y, H * .5 - u), (t * (W + .06), y, 0)]
        for i in range(n):
            for j in range(2): f.append((i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3)); no.append(3 if i in (0, 5) else (i + j) % 2)
        o = ag(v, f, k + [s], no); o.modifiers.new('k', 'SOLIDIFY').thickness = .05
        ag([(0, -L - .01, H), (t * W, -L - .01, 0), (t * W * .66, -L - .12, 0), (t * W * .3, -L - .06, H * .52)], [(0, 1, 2, 3)], [k[2], k[0]], [int(t > 0)]).modifiers.new('k', 'SOLIDIFY').thickness = .04
        ag([(t * W * .3, -L - .06, H * .52), (t * W * .66, -L - .12, 0), (t * W * .98, -L - .4, .02), (t * W * .62, -L - .34, H * .4)], [(0, 1, 2, 3)], k[1 if t > 0 else 0]).modifiers.new('k', 'SOLIDIFY').thickness = .04
        for y in (-L - .02, L): boru([(t * W * 1.02, y, 0), (-t * .13, y, H + .22)], .05, c['tahta'], 6)
        for y in (-L, L): halat([(t * .62, y, H * .52), (t * 1.75, y * 1.1, .06)], .03); boru([(t * 1.72, y * 1.1, -.0), (t * 1.8, y * 1.1, .2)], .05, c['tahta3'], 5)
    boru([(0, -L - .2, H + .03), (0, L + .2, H + .03)], .055, c['tahta3'], 6); halka(0, -L - .02, H + .04, .1, .04, c['ip'], 8, 5, D(90, 'X'))
    rulo(.8, .16, .15, renk('#6d9ac4'), renk('#a8c8e0'), renk('#42628a'), 10, -.4)
@mal('kurek')
def _():
    c = R(); m = [renk('#cfd8df', .3, .38), renk('#a2aeb8', .3, .42)]; L = 2.6
    def yap():
        boru([(0, 0, .1), (.02, 0, .8), (0, 0, 1.62)], [.085, .09, .095], [c['tahta3'], c['tahta'], c['tahta2']], 7, boya=lambda i, j: max(j, 0) % 3)
        boru([(-.24, 0, .0), (.24, 0, .0)], .08, c['tahta'], 7); boru([(-.2, 0, .02), (0, 0, .26), (.2, 0, .02)], .055, c['tahta2'], 6); torna([(.12, 0), (.15, .1), (.12, .36)], m[1], 8, z=1.44)
        P = [(-.42, 1.72), (-.46, 1.8), (-.44, 2.25), (-.28, 2.56), (0, 2.76), (.28, 2.56), (.44, 2.25), (.46, 1.8), (.42, 1.72)]; n = len(P); v = [(x, -.06 - .2 * abs(x), z) for x, z in P] + [(0, .06, 1.72), (0, .04, 2.3)]
        o = ag(v, [(0, 1, 2, n + 1, n), (2, 3, 4, n + 1), (4, 5, 6, n + 1), (6, 7, 8, n, n + 1)], m, [0, 1, 0, 1]); o.modifiers.new('k', 'SOLIDIFY').thickness = .06
        boru([(-.44, -.12, 1.76), (0, .02, 1.74), (.44, -.12, 1.76)], .05, m[0], 5); boru([(0, -.02, 1.7), (0, 0, 2.2)], [.09, .02], m[0], 5)
    grup(yap, T(0, 0, .22) @ D(18, 'Y') @ Matrix.Diagonal((1.25, 1.25, 1, 1))); ayaklik(L, 18, .22, .36, .13, 1.1)
@mal('mum')
def _():
    c = R(); m = [renk('#fbeed0', 0, .7, .12), renk('#ecd6a4', 0, .7, .08)]; a = c['altin']
    torna([(.95, 0), (1.12, .1), (1.16, .2), (1.04, .18), (.9, .12), (0, .12)], [c['altin2'], a], 14, basik=.85, boya=lambda i, j: int(i in (1, 2, 4))); halka(1.28, 0, .16, .17, .05, a, 10, 5)
    for x, y, r, h in ((-.42, .02, .3, 1.35), (.22, .22, .28, 1.85), (.4, -.4, .3, .85)):
        torna([(r * 1.08, 0), (r, .08), (r, h), (r * .8, h + .03), (r * .6, h - .05), (0, h - .05)], [m[0], m[1], renk('#fff6cf', 0, .5, .8)], 9, x, y, .12, boya=lambda i, j: 2 if i > 2 else j % 2)
        for t, b in ((-2.2, .45), (-1.4, .3), (-.6, .55)): px, py = x + r * cos(t), y + r * sin(t); boru([(px, py, .12 + h), (px, py, .12 + h * (1 - b))], [.06, .085], m[0], 6)
        boru([(x, y, h + .05), (x, y, h + .22)], .025, c['koyuderi'], 4); alev(x, y, h + .2, .38)
@mal('cakmak')
def _():
    c = R(); a, b = renk('#d8a24a', .35, .4), renk('#a87630', .35, .45); g, g2 = renk('#ccd5dc', .3, .38), renk('#97a3ad', .3, .42); W, Dp = 1.7, 1.05
    kutu(0, 0, .04, W, Dp, .08, b)
    for y in (-1, 1): kutu(0, y * (Dp / 2 - .03), .28, W, .06, .56, a)
    for x in (-1, 1): kutu(x * (W / 2 - .03), 0, .28, .06, Dp, .56, a)
    boru([(x * W / 2, y * Dp / 2, .56) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .045, b, 5, kapali=True); [torna([(.1, .0), (.1, .62)], b, 6, x * W / 2, y * Dp / 2) for x in (-1, 1) for y in (-1, 1)]
    grup(lambda: (kutu(0, 0, .5, W, .07, 1.0, a), kutu(0, -.045, .5, W - .22, .03, .78, b), levha([(-.24, .5), (0, .24), (.24, .5), (0, .76)], -.09, .06, renk('#ffdc84', .3, .4))), T(0, .55, .58) @ D(-14, 'X')); random.seed(2)
    for i in range(16): x, y = random.uniform(-.75, -.05), random.uniform(-.3, .3); boru([(x, y, .4), (x + random.uniform(-.2, .2), y + random.uniform(-.15, .1), .72 + random.uniform(0, .16)), (x + random.uniform(-.3, .3), y - .1, .66 + random.uniform(0, .2))], .03, (c['krem'], c['ip'], c['ip2'])[i % 3], 4)
    orgu([[(.1, 0, .4)], [(.0, -.22, .62), (.34, -.3, .6), (.46, .05, .6), (.2, .2, .66)], [(.06, -.12, .9), (.26, -.16, .94), (.32, .06, .88)], [(.2, -.04, 1.04)]], [renk('#7d8794', 0, .4), renk('#5f6875', 0, .4), renk('#a8b2be', 0, .4)], lambda i, j: (i + j) % 3)
    def celik(): boru([(-.42, 0, .1), (-.46, 0, .34), (-.3, 0, .44), (-.24, 0, .3), (-.3, 0, .12), (0, 0, 0), (.3, 0, .12), (.24, 0, .3), (.3, 0, .44), (.46, 0, .34), (.42, 0, .1), (0, 0, -.12)], .075, [g, g2], 6, kapali=True, boya=lambda i, j: j % 2)
    grup(celik, T(-.05, -.86, .2) @ D(-38, 'X')); grup(lambda: orgu([[(-.2, 0, 0)], elips(.17, .13, .02, 6), elips(.1, .1, .22, 6, .4), [(.04, 0, .28)]], [renk('#7d8794', 0, .4), renk('#a8b2be', 0, .4)], lambda i, j: j % 2), T(.68, -.86, 0))
@mal('can')
def _():
    c = R(); a, b, h = c['altin'], c['altin2'], renk('#ffdf8a', .3, .35)
    def yap():
        torna([(.86, 0), (.94, .06), (.88, .2), (.66, .46), (.56, .9), (.5, 1.16), (.3, 1.34), (.12, 1.4)], [a, b, h], 12, boya=lambda i, j: 1 if i in (0, -1) else (2 if j == 7 and i > 1 else (0 if j % 2 else 0)))
        for z, r in ((.24, .87), (.96, .57), (1.06, .55)): halka(0, 0, z, r, .035, b, 14)
        torna([(.8, 0), (.5, .5)], c['koyuderi'], 12, z=.01); boru([(0, 0, .5), (0, 0, .0)], .05, b, 5); top(0, 0, -.04, .17, b, 1)
        torna([(.16, 1.38), (.18, 1.46), (.1, 1.52)], b, 8); torna([(.1, 1.5), (.17, 1.66), (.14, 1.95), (.2, 2.2), (.16, 2.34), (0, 2.4)], [c['tahta'], c['tahta2'], c['tahta3']], 8, boya=lambda i, j: j % 3)
    grup(yap, T(0, 0, .3) @ D(20, 'Y'));
@mal('tencere')
def _():
    c = R(); m = [renk('#8b97a2', .3, .45), renk('#6f7b87', .3, .5), renk('#aab5be', .3, .4)]; n = 12
    torna([(.4, .2), (.82, .32), (1.08, .68), (1.12, 1.02), (.98, 1.34), (1.08, 1.42), (1.1, 1.5), (1.0, 1.52), (.92, 1.36)], m, n, boya=lambda i, j: 2 if i in (4, 5, 6) else (1 if i in (0, 7) else j % 2 * (i % 2)))
    torna([(.94, 1.38), (.5, 1.42), (0, 1.43)], renk('#e88f3c', 0, .5, .15), n)
    for x, y, r, h in ((-.3, -.3, .13, '#f6c65a'), (.2, -.45, .1, '#8cc452'), (-.05, .1, .14, '#d85a34'), (.4, .1, .12, '#f6c65a'), (-.5, .15, .1, '#8cc452'), (.05, -.6, .09, '#d85a34')): top(x, y, 1.45, r, renk(h), 1, (1, 1, .6))
    for t in (-90, 30, 150): x, y = .66 * cos(math.radians(t)), .66 * sin(math.radians(t)); boru([(x, y, .4), (x * 1.18, y * 1.18, .02)], [.12, .08], m[1], 6)
    for s in (-1, 1): halka(s * 1.12, 0, 1.28, .13, .05, m[2], 9, 5, D(90, 'X'))
    boru([(1.16 * cos(t), .12 * sin(t), 1.3 + 1.0 * sin(t)) for t in (pi * i / 14 for i in range(15))], .055, m[2], 6); boru([(-.24, .11, 2.27), (.0, .12, 2.31), (.24, .11, 2.27)], .1, c['tahta3'], 8)
    boru([(.3, .1, 1.4), (.62, .16, 1.85), (.86, .2, 2.25)], [.05, .055, .07], [c['tahta'], c['tahta3']], 6, boya=lambda i, j: max(j, 0) % 2)
@mal('diken')
def _():
    m = [renk('#cdd6dd', .3, .38), renk('#97a3ae', .3, .42), renk('#e6ecf0', .3, .35)]; q = [Vector(p).normalized() for p in ((0, 0, 1), (.943, 0, -.333), (-.471, .816, -.333), (-.471, -.816, -.333))]
    def tek(b):
        for d in q: boru([(0, 0, 0), d * b * .45, d * b], [.13 * b, .1 * b, .004], m, 5, boya=lambda i, j: max(j, 0) % 3)
        top(0, 0, 0, .15 * b, m[1])
    for x, y, b, d in ((-.7, .3, .98, 10), (.68, .36, .92, 55), (0, -.3, 1.05, 80), (-1.15, -.6, .78, 30), (1.1, -.62, .82, 100), (.02, .95, .85, 20)): grup(lambda: tek(b), T(x, y, b * .333) @ D(d, 'Z'))
@mal('bilye')
def _():
    c = R(); random.seed(8); d = [renk('#6f92b8'), renk('#56789c'), renk('#8cadcf')]; g = [renk('#c6d0d8', .3, .3), renk('#a4b0ba', .3, .35), renk('#eef3f6', .3, .25)]
    def bil(x, y, z, r=.2):
        n, k = 9, 6; torna([(0 if i in (0, k) else r * sin(pi * i / k), r - r * cos(pi * i / k)) for i in range(k + 1)], g, n, x, y, z, boya=lambda i, j: 2 if (i, j) in ((4, 5), (3, 5)) else (i + j) % 2)
    def torba():
        torna([(.5, 0), (.84, .22), (.95, .55), (.86, .95), (.6, 1.24), (.42, 1.38)], d, 10, boya=lambda i, j: j * 7 % 3 if i >= 0 else 1); n = 14
        orgu([[((r + (k if i % 2 else -k)) * cos(2 * pi * i / n), (r + (k if i % 2 else -k)) * sin(2 * pi * i / n), z) for i in range(n)] for r, k, z in ((.42, .02, 1.36), (.42, .03, 1.46), (.56, .05, 1.66), (.68, .07, 1.8), (.5, .04, 1.74), (.36, .02, 1.5))], [d[0], d[2], renk('#2c3f56')], lambda i, j: 2 if i > 2 else j % 2, (0, 1)); halka(0, 0, 1.42, .45, .055, c['ip'], 12)
        for k in range(6): t = k * 1.05; bil(.26 * cos(t), .26 * sin(t), 1.5 + .05 * (k % 2), .18)
    grup(torba, T(-.62, .3, .72) @ D(-20, 'Z') @ D(62, 'Y'))
    boru([(.1, -.2, 1.0), (.2, -.5, .6), (.05, -.7, .1), (-.4, -.85, .04)], .04, c['ip'], 5)
    for x, y in ((.72, -.05), (1.12, .1), (.92, -.42), (1.38, -.32), (.5, -.55), (1.2, -.78), (.75, -.95), (1.62, .05), (.15, -1.05)): bil(x, y, 0)
    bil(.95, -.12, .3)
@mal('kova')
def _():
    c = R(); t = [renk('#c08a52'), renk('#a8713c'), renk('#d3a068')]; m, m2 = renk('#c3ccd4', .3, .4), renk('#98a4ae', .3, .45); n = 14
    torna([(.7, 0), (.78, .4), (.88, .95), (.97, 1.45), (.89, 1.45), (.84, 1.2)], t + [c['tahta2']], n, boya=lambda i, j: 3 if i > 2 else j * 5 % 3)
    for z, r in ((.2, .75), (1.1, .92)): torna([(r, z), (r + .05, z + .02), (r + .08, z + .16), (r + .03, z + .18)], [m, m2], n, boya=lambda i, j: j % 2)
    torna([(.88, 1.33), (0, 1.34)], [renk('#2f9be0', 0, .6, .45)], n); ag([(-.45, -.42, 1.35), (.1, -.6, 1.35), (.35, -.45, 1.35), (-.2, -.3, 1.35)], [(0, 1, 2, 3)], renk('#d2f0ff', 0, .2, .6)); halka(.12, .2, 1.345, .3, .018, renk('#c6eaff', 0, .2, .5), 12, 4)
    for s in (-1, 1): kutu(s * .97, 0, 1.44, .1, .26, .3, t[1]); top(s * 1.04, 0, 1.48, .08, m2)
    boru([(1.04 * cos(a), -.2 * sin(a), 1.48 + .92 * sin(a)) for a in (pi * i / 14 for i in range(15))], .045, m, 6); boru([(-.26, -.2, 2.37), (0, -.21, 2.41), (.26, -.2, 2.37)], .1, t[2], 8)
@mal('giysi')
def _():
    c = R()
    def kat(z, w, d, h, m, m2, m3, y=0, don=0, n=2):
        """Katlanmış kumaş: önü yuvarlak n kıvrım."""
        def yap():
            q = h / n
            for i in range(n):
                P = [(d / 2, 0), (-d / 2 + q * .4, 0), (-d / 2 + q * .08, q * .22), (-d / 2, q * .5), (-d / 2 + q * .08, q * .78), (-d / 2 + q * .4, q * .98), (d / 2, q * .98)]; orgu([[(x, a, i * q + b) for a, b in P] for x in (-w / 2, w / 2)], [m, m2, m3], lambda i, j: 1 if i < 0 else (2 if j in (3, 4, 5) else 0))
                for s in (.36, .66): boru([(w / 2 + .004, d / 2, i * q + q * s), (w / 2 + .004, -d / 2 + q * .5, i * q + q * s)], .014, m2, 4)
        grup(yap, T(0, y, z) @ D(don, 'Z'))
    kat(0, 2.0, 1.4, .46, renk('#6b86ac'), renk('#4c668c'), renk('#86a3ca')); kat(.46, 1.9, 1.32, .44, renk('#b9553f'), renk('#8e3c2b'), renk('#d67059'), .02, 2); kat(.9, 1.8, 1.3, .4, renk('#ead9ae'), renk('#c4ab76'), renk('#fbf0d0'), 0, -2)
    k1, k2, a = renk('#fbf0d0'), renk('#d8c290'), renk('#7a5230')       # en üstte yakası görünen gömlek
    for s in (-1, 1): levha([(0, 0), (s * .12, .28), (s * .5, .36), (s * .44, .04)][::s], 0, .06, k1, k2).matrix_world = T(0, .1, 1.3) @ D(-38, 'X')
    grup(lambda: (halka(0, 0, 0, .34, .07, k2, 12, 5, basik=.7), torna([(.3, 0), (.0, .0)], a, 10, basik=.7)), T(0, .38, 1.52) @ D(24, 'X'))
    for i, y in enumerate((-.1, -.36)): boru([(-.08, y, 1.31), (.08, y - .08, 1.31)], .03, a, 4); boru([(.08, y, 1.31), (-.08, y - .08, 1.31)], .03, a, 4)
    e = renk('#8c4d28'); kutu(-.55, -.0, .65, .2, 1.5, 1.38, e); kutu(-.55, -.77, .72, .3, .06, .28, c['altin']); kutu(-.55, -.8, .72, .15, .04, .14, e)
@mal('ekmek')
def _():
    c = R(); e = [renk('#d6924a'), renk('#b9742f'), renk('#e8ae66')]; k = renk('#fbe6b8')
    orgu([pahli(2.7, 1.5, 0, .2), pahli(2.7, 1.5, .1, .2), pahli(2.62, 1.42, .14, .2)], [c['tahta'], c['tahta3'], c['tahta2']], lambda i, j: int(i == -2 or i == 1)); boru([(1.3, 0, .07), (1.6, 0, .07)], .1, c['tahta'], 7)
    def somun():
        orgu([elips(.62, .56, 0, 12), elips(.82, .74, .16, 12), elips(.82, .74, .42, 12), elips(.6, .54, .76, 12), elips(.28, .25, .9, 12), [(0, 0, .92)]], e, lambda i, j: 1 if i < 1 else (2 if i > 2 else (j % 2) * 2))
        for x in (-.3, 0, .3): boru([(x - .1, -.5 + abs(x) * .3, .68 - abs(x) * .15), (x, -.2, .9 - abs(x) * .3), (x + .08, .2, .92 - abs(x) * .3), (x + .12, .44, .76)], [.03, .075, .075, .03], k, 5)
    grup(somun, T(-.62, .22, .14) @ Matrix.Scale(1.05, 4))
    s1, s2, s3 = renk('#ffd65c'), renk('#eeb438'), renk('#d8622f'); P = [(.62 * cos(t), .62 * sin(t)) for t in (math.radians(-10 + 290 * i / 14) for i in range(15))] + [(0, 0)]; n = len(P)
    ag([(x, y, z) for z in (0, .56) for x, y in P], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [s1, s2, s3], [2, 0] + [1 if i >= n - 2 else 2 for i in range(n)]).matrix_world = T(.72, .1, .14)
    def dilim():
        v = [(0, 0), (.62, -.14), (.62, .2)]; ag([(x, y, z) for z in (0, .5) for x, y in v], [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], [s1, s2, s3], [1, 0, 1, 2, 1])
        for x, z, r in ((.2, .3, .05), (.38, .16, .06), (.48, .36, .045)): grup(lambda: torna([(r, 0), (r * .7, .01)], renk('#d8982a'), 7), T(x, -.235 * x - .004, z) @ D(90, 'X'))
    grup(dilim, T(.38, -.52, .14) @ D(4, 'Z'))
    grup(lambda: orgu([[(-.36, y, 0), (.36, y, 0), (.4, y, .3), (.26, y, .5), (-.26, y, .5), (-.4, y, .3)] for y in (-.07, .07)], [k, e[1]], lambda i, j: int(i >= 0)), T(-.72, -.6, .17) @ D(-24, 'X'))
@mal('alet')
def _():
    c = R(); t = [renk('#bd864c'), renk('#9c6632'), renk('#d3a068')]; g, g2 = renk('#ccd5dc', .3, .38), renk('#97a3ad', .3, .42); W, Dp = 2.2, 1.0
    kutu(0, 0, .05, W, Dp, .1, t[1])
    for y in (-1, 1):
        for i in range(2): kutu(0, y * (Dp / 2), .22 + i * .27, W, .08, .26, t[(i + (y > 0)) % 2 * 2])
    for x in (-1, 1): grup(lambda: ag([(q, y, z) for q in (-.05, .05) for y, z in ((-.54, 0), (.54, 0), (.54, .66), (.16, 1.42), (-.16, 1.42), (-.54, .66))], [(0, 1, 2, 3, 4, 5)[::-1], tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], [t[0], t[1]], [0, 0] + [1] * 6), T(x * W / 2, 0, 0))
    boru([(-W / 2 - .12, 0, 1.26), (W / 2 + .12, 0, 1.26)], .085, t[2], 8)
    for x in (-.9, .9):
        for z in (.22, .48): top(x, -.55, z, .04, g2)
    def cekic(): boru([(0, 0, 0), (0, 0, 1.3)], [.07, .085], [c['kirmizi'], renk('#a42c24')], 7, boya=lambda i, j: max(j, 0) % 2); boru([(-.26, 0, 1.32), (.2, 0, 1.32)], [.15, .13], g, 8); boru([(.2, 0, 1.32), (.42, 0, 1.24)], [.12, .02], g2, 6)
    grup(cekic, T(-.68, -.24, .2) @ D(-9, 'Y'))
    def testere(): levha([(-.2, 0), (.2, 0), (.13, .95), (-.13, .95)], 0, .03, g, g2); [levha([(.2 - .07 * i / 9, .1 * i), (.27 - .07 * i / 9, .05 + .1 * i), (.19 - .07 * i / 9, .1 + .1 * i)], 0, .03, g2) for i in range(9)]; boru([(-.14, 0, .95), (.14, 0, .95), (.16, 0, 1.3), (.0, 0, 1.42), (-.16, 0, 1.28)], .07, t[2], 6, kapali=True)
    grup(testere, T(.0, -.26, .3) @ D(6, 'Y'))
    for x, h, m in ((.42, 1.02, '#e0a63a'), (.62, .92, '#4c8fc0'), (.82, 1.06, '#d8623a')): boru([(x, -.24, .3), (x, -.24, h - .2)], .045, g, 6); torna([(.07, 0), (.1, .08), (.09, .28), (.05, .34)], renk(m), 8, x, -.24, h - .2)
@mal('lavta')
def _():
    c = R(); k1, k2, k3 = renk('#e2ae62'), renk('#c88d42'), renk('#f0c688'); d = [renk('#a35f30'), renk('#85481f'), renk('#c07c44')]; y = renk('#fff3d2')
    def yap():
        P = [(-.12, 1.5), (-.3, 1.3), (-.56, .98), (-.68, .6), (-.6, .26), (-.34, .04), (0, -.03), (.34, .04), (.6, .26), (.68, .6), (.56, .98), (.3, 1.3), (.12, 1.5)]
        orgu([[(x * s, q, .55 + (z - .55) * s) for x, z in P] for s, q in ((1, 0), (.95, .18), (.72, .4), (.3, .52))], d, lambda i, j: j % 2 if i >= 0 else 2); levha(P, -.05, .06, k1, d[1]); boru([(x, -.04, z) for x, z in P], .035, d[1], 5, kapali=True)
        one(0, -.05, .82, lambda: (torna([(.24, 0), (.24, .03), (.18, .035)], k2, 14), torna([(.18, .02), (.18, .04)], renk('#4a2a18'), 12))); [boru([(.17 * cos(t), -.1, .82 + .17 * sin(t)), (-.17 * cos(t), -.1, .82 - .17 * sin(t))], .014, k3, 4) for t in (.4, 1.45, 2.5)]
        kutu(0, -.08, .3, .52, .08, .08, d[1]); kutu(0, 0, 1.92, .2, .12, .9, d[2]); levha([(-.1, 1.3), (.1, 1.3), (.1, 2.38), (-.1, 2.38)], -.09, .05, d[1])
        for i in range(6): kutu(0, -.1, 1.5 + i * .14, .21, .02, .02, k3)
        kutu(0, .16, 2.44, .22, .52, .12, d[0], (math.radians(-28), 0, 0));
        for i in range(3):
            for s in (-1, 1): boru([(s * .08, .06 + i * .14, 2.4 + i * -.07 + .02), (s * .3, .06 + i * .14, 2.44 - i * .07)], [.03, .055], k3, 5)
        for x in (-.07, -.024, .024, .07): boru([(x * 1.8, -.13, .3), (x, -.13, 2.38)], .011, y, 4)
        for s in (-1, 1): boru([(s * .42, -.055, .34), (s * .5, -.055, .56), (s * .4, -.055, .74)], .022, d[1], 4)
    grup(yap, T(-.05, 0, .26) @ D(12, 'Y') @ D(-6, 'X')); ayaklik(2.6, 12, .62, .52, .12, 1.25); boru([(-.4, -.16, .2), (.46, -.16, .2)], .07, c['tahta3'], 6)
@mal('merdiven')
def _():
    c = R(); t = [renk('#c9945a'), renk('#a87340'), renk('#dcae78')]; H = 2.7
    def yap():
        for s in (-1, 1): orgu([[(s * w + x * .075, y * .06, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, z in ((.56, 0), (.5, H * .5), (.44, H))], [t[0], t[1], t[2]], lambda i, j: 2 if j == 0 else (1 if j == 1 else 0))
        for i in range(7): z = .28 + i * .36; w = .56 - .12 * z / H; boru([(-w - .1, 0, z), (w + .1, 0, z)], .062, [t[2], t[0]], 7, boya=lambda i, j: j % 2)
        for z in (.28, 2.44):
            for s in (-1, 1): boru([(s * .5 + .09 * cos(q), .09 * sin(q), z + .06 * cos(q)) for q in (2 * pi * i / 8 for i in range(8))], .04, c['ip'], 5, kapali=True)
    grup(yap, D(-13, 'X'));
    def ark():
        for s in (-1, 1): boru([(s * .36, .62, 2.3), (s * .46, 1.25, 0)], .06, t[1], 6)
        boru([(-.44, 1.0, .9), (.44, 1.0, .9)], .05, t[1], 6)
    ark(); halat([(.44, .1, .72), (.45, .5, .6), (.45, 1.06, .72)], .035)
@mal('eyer')
def _():
    c = R(); d = [renk('#b56a36'), renk('#94501f'), renk('#d08a50')]; a = c['altin']; t = [c['tahta'], c['tahta2'], c['tahta3']]
    boru([(-1.15, 0, 1.12), (1.15, 0, 1.12)], .15, t, 8, boya=lambda i, j: j % 3 if i >= 0 else 2)
    for x in (-.92, .92):
        for s in (-1, 1): boru([(x, s * .06, 1.14), (x * 1.06, s * .6, 0)], .085, t[1 if s > 0 else 0], 6)
        boru([(x * 1.03, -.36, .42), (x * 1.03, .36, .42)], .06, t[2], 6)
    def kes(x, w, zt, s=1.): return [(x, y * w, zt - q * s) for y, q in ((-1, .56), (-.94, .3), (-.7, .1), (-.35, .0), (0, -.02), (.35, 0), (.7, .1), (.94, .3), (1, .56))]
    b1, b2 = renk('#5f8fc0'), renk('#f0dfb0')                          # altındaki örtü
    o = orgu([kes(x, .56, 1.36, 1.35) for x in (-.8, -.7, -.6, .6, .7, .8)], [b1, b2], lambda i, j: int(i in (1, 3)), (0, 0), False); o.modifiers.new('k', 'SOLIDIFY').thickness = .05
    K = [(-.66, .3, 1.84), (-.56, .36, 1.82), (-.42, .44, 1.6), (-.15, .5, 1.47), (.15, .54, 1.48), (.4, .56, 1.62), (.58, .52, 1.86), (.7, .46, 1.92)]
    o = orgu([kes(x, w, z, .8) for x, w, z in K], d, lambda i, j: 2 if i in (0, 5, 6) else (0 if j in (2, 3, 4, 5) else 1), (0, 0), False); o.modifiers.new('k', 'SOLIDIFY').thickness = .1
    boru([kes(*K[-1], .8)[j] for j in range(9)], .06, d[1], 6); boru([kes(*K[0], .8)[j] for j in range(1, 8)], .055, d[1], 6); boru([(-.62, 0, 1.8), (-.68, 0, 2.06)], [.08, .07], d[1], 7); torna([(.1, 0), (.15, .05), (.1, .12)], a, 8, -.69, 0, 2.02)
    levha([(-.36, 1.3), (-.46, .9), (-.32, .5), (0, .38), (.3, .5), (.42, .9), (.36, 1.3)], -.68, .07, d[2], d[1]); boru([(x, -.69, z) for x, z in ((-.3, 1.2), (-.38, .9), (-.27, .56), (0, .46), (.25, .56), (.34, .9), (.3, 1.2))], .02, c['krem'], 4)
    kutu(0, -.72, .86, .12, .05, .9, c['koyuderi']); kutu(0, -.75, 1.08, .2, .05, .18, a); boru([(x, -.76, z) for x, z in ((-.05, .44), (-.2, .26), (-.22, .06), (.22, .06), (.2, .26), (.05, .44))], .05, a, 6, kapali=True); kutu(0, -.76, .06, .46, .18, .07, a)

if __name__ == '__main__':
    E.ESYA.clear(); E.ESYA.update(CESIT)
    ek = sys.argv[sys.argv.index('--') + 1:]; cikti, sec = ek[0], ek[1:] or list(CESIT); os.makedirs(cikti, exist_ok=True); hata = []
    for ad in sec:
        try: ciz(ad, cikti)
        except Exception: import traceback; traceback.print_exc(); hata.append(ad)
    print('BITTI', len(sec) - len(hata), 'hata:', hata, flush=True)
