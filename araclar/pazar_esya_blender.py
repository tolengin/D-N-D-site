# -*- coding: utf-8 -*-
"""Pazar tezgâhında duran malların resimleri (e-<ad>.webp). Hepsi burada sıfırdan modellenir; silahlar bizim masa/savas/silahlar.glb'den gelir.
Ortak kamera: tam karşıdan, ortografik, 12 derece aşağı bakış; eşya 25 derece dönük, yere oturur, resmin altına yakın durur. Zemin gölgesi yoktur (CSS koyar).

  python araclar/agir.py blender araclar/pazar_esya_blender.py -- PNG_KLASORU [adlar]     (ad yoksa hepsi; 512 px saydam PNG)
  python araclar/pazar_esya_blender.py webp PNG_KLASORU HEDEF_KLASOR [adlar]              (384 px webp, ayrıca PNG_KLASORU/kontak.png)"""
import math, os, pathlib, random, sys
KOK = pathlib.Path(__file__).resolve().parents[1]
BOSLUK, DON, EGIM = .06, -25, 12            # kenar boşluğu (kareye oran), eşyanın dönüşü, kameranın aşağı bakışı

# ---------- PNG'leri küçültüp webp yapan bölüm (Blender dışında, Pillow ile) ----------
def webp(png, hedef, sec):
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    png, hedef = pathlib.Path(png), pathlib.Path(hedef); hedef.mkdir(parents=True, exist_ok=True)
    for y in sorted(png.glob('e-*.png')):
        ad = y.stem[2:]
        if sec and ad not in sec: continue
        im = Image.open(y).convert('RGBA')
        if ad == 'fener':                                              # sıcak ışıma: kenara varmadan söner
            x0, y0, x1, y1 = im.getbbox(); cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * .58; r = min(cx, 512 - cx, 512 - cy) - 4
            m = Image.new('L', im.size); p = m.load()
            for j in range(512):
                for i in range(512):
                    t = math.hypot(i - cx, j - cy) / r
                    if t < 1: p[i, j] = int(120 * (1 - t) ** 1.8)
            isik = Image.new('RGBA', im.size, (255, 170, 70, 0)); isik.putalpha(m); isik.alpha_composite(im); im = isik
        im.resize((384, 384), Image.LANCZOS).save(hedef / f'e-{ad}.webp', quality=88, method=4)
    ys = sorted(hedef.glob('e-*.webp')); n = 8; k = Image.new('RGB', (n * 200, -(-len(ys) // n) * 330), '#14301f'); d = ImageDraw.Draw(k)
    for i, y in enumerate(ys):                                         # üstte büyük, altta 110 px hâli
        a = Image.open(y).convert('RGBA'); x, z = i % n * 200, i // n * 330
        b = a.resize((196, 196), Image.LANCZOS); k.paste(b, (x + 2, z + 2), b); c = a.resize((110, 110), Image.LANCZOS); k.paste(c, (x + 45, z + 200), c); d.text((x + 8, z + 314), y.stem[2:], fill='#e6d3a6')
        kenar = a.getchannel('A').point(lambda v: 255 * (v > 24)).getbbox(); print(y.name, y.stat().st_size // 1024, 'KB', kenar)
    k.save(png / 'kontak.png')

if len(sys.argv) > 1 and sys.argv[1] == 'webp':
    webp(sys.argv[2], sys.argv[3], sys.argv[4:]); sys.exit()

import bpy
from mathutils import Matrix, Vector
pi, cos, sin = math.pi, math.cos, math.sin

# ---------- yardımcılar ----------
def dogrusal(h): return [c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4 for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
_mal = {}
def renk(h, metal=0.0, pur=.8, isik=0., saydam=1.):
    k = (h, metal, pur, isik, saydam)
    if k in _mal: return _mal[k]
    m = _mal[k] = bpy.data.materials.new(h); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); r = (*dogrusal(h), 1)
    b.inputs['Base Color'].default_value = r; b.inputs['Roughness'].default_value = pur; b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = saydam
    if isik: b.inputs['Emission Color'].default_value = r; b.inputs['Emission Strength'].default_value = isik
    return m
def ag(v, f, mat, no=None):
    """mat: tek malzeme ya da liste; no: yüz başına malzeme numarası."""
    m = bpy.data.meshes.new('p'); m.from_pydata([tuple(p) for p in v], [], f); m.update(); o = bpy.data.objects.new('p', m); bpy.context.collection.objects.link(o)
    for x in (mat if isinstance(mat, (list, tuple)) else [mat]): m.materials.append(x)
    if no: 
        for q, k in zip(m.polygons, no): q.material_index = k
    return o
def orgu(halkalar, mat, boya=None, kapak=(1, 1), kapali=True):
    """Halkaları birbirine örer; halka tek nokta olabilir. boya(dilim, kenar) -> malzeme numarası (kapaklarda dilim -1 / -2)."""
    v, f, no, yer = [], [], [], []; boya = boya or (lambda i, j: 0)
    for h in halkalar: yer.append(list(range(len(v), len(v) + len(h)))); v += h
    for i, (a, b) in enumerate(zip(yer, yer[1:])):
        n = max(len(a), len(b))
        for j in range(n if kapali else n - 1):
            k = (j + 1) % n; q = [a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]; q = [x for s, x in enumerate(q) if x not in q[:s]]
            f.append(q); no.append(boya(i, j))
    for var, h, e in ((kapak[0], yer[0], -1), (kapak[1], yer[-1], -2)):
        if var and len(h) > 2: f.append(h[::-1] if e == -1 else h); no.append(boya(e, 0))
    return ag(v, f, mat, no)
def elips(a, b, z, n=12, faz=0., cx=0., cy=0.): return [(cx + a * cos(faz + 2 * pi * i / n), cy + b * sin(faz + 2 * pi * i / n), z) for i in range(n)]
def torna(profil, mat, n=10, x=0., y=0., z=0., basik=1., boya=None, faz=None):
    faz = pi / n if faz is None else faz
    return orgu([[(x, y, z + h)] if r <= 0 else elips(r, r * basik, z + h, n, faz, x, y) for r, h in profil], mat, boya)
def pahli(w, d, z, c=.12, x=0., y=0.):
    a, b = w / 2, d / 2; return [(x + p, y + q, z) for p, q in ((-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c))]
def boru(yol, r, mat, n=6, burgu=0., kapali=False, boya=None):
    """Yol boyunca n kenarlı boru; burgu: nokta başına dönüş (halat). r tek sayı ya da liste."""
    Y = [Vector(p) for p in yol]; m = len(Y); r = r if isinstance(r, (list, tuple)) else [r] * m; H = []; u = None
    for i, p in enumerate(Y):
        t = (Y[(i + 1) % m] - Y[i - 1]) if kapali else (Y[min(i + 1, m - 1)] - Y[max(i - 1, 0)]); t.normalize()
        if u is None: u = t.orthogonal()
        u = (u - t * u.dot(t)).normalized(); w = t.cross(u)
        H.append([p + (u * cos(2 * pi * j / n + burgu * i) + w * sin(2 * pi * j / n + burgu * i)) * r[i] for j in range(n)])
    if kapali: H.append(H[0]); return orgu(H, mat, boya, (0, 0))
    return orgu(H, mat, boya)
def halka(x, y, z, R, r, mat, n=12, k=5, M=None, basik=1.):
    M = M or Matrix(); return boru([M @ Vector((R * cos(2 * pi * i / n), R * basik * sin(2 * pi * i / n), 0)) + Vector((x, y, z)) for i in range(n)], r, mat, k, kapali=True)
def kutu(x, y, z, a, b, c, mat, don=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=don); o = bpy.context.object; o.scale = (a, b, c); o.data.materials.append(mat); return o
def silindir(p, q, r, mat, n=8, r2=None): return boru([p, q], [r, r if r2 is None else r2], mat, n)
def top(x, y, z, r, mat, n=1, olcek=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=n, radius=r, location=(x, y, z)); o = bpy.context.object; o.scale = olcek; o.data.materials.append(mat); return o
def levha(cevre, y, kalin, mat, mat2=None):
    """x-z düzleminde çizilen çokgen, y boyunca kalın; y ön yüzün yeridir."""
    n = len(cevre); v = [(x, y, z) for x, z in cevre] + [(x, y + kalin, z) for x, z in cevre]
    return ag(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [mat, mat2 or mat], [0, 0] + [1] * n)
def grup(yap, M):
    """yap() içinde doğan her şeyi M ile birlikte oynatır."""
    once = set(bpy.data.objects); yap(); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - once: o.matrix_world = M @ o.matrix_world
def T(x, y, z): return Matrix.Translation((x, y, z))
def D(derece, eksen): return Matrix.Rotation(math.radians(derece), 4, eksen)
def rulo(L, z, r, mat, uc, cizgi, n=12, y=0., tur=2.3, serit=()):
    """x boyunca yatan rulo; iki ucunda sarmal çizgi. serit: [(x, en, malzeme)] rulonun üstündeki kuşaklar."""
    boru([(-L / 2, y, z), (L / 2, y, z)], r, [mat, uc], n, boya=lambda i, j: int(i < 0))
    for s in (-1, 1):
        k = int(tur * 9); boru([(s * (L / 2 + .005), y + r * (.93 - .86 * i / k) * cos(i * 2 * pi / 9), z + r * (.93 - .86 * i / k) * sin(i * 2 * pi / 9)) for i in range(k + 1)], r * .055, cizgi, 4)
    for x, en, m in serit: boru([(x - en / 2, y, z), (x + en / 2, y, z)], r * 1.06, m, n)
def para(x, y, z, tonlar, r=.3, M=None):
    a, b, c = tonlar; h = r * .28
    def yap():
        torna([(0, 0), (r * .92, 0), (r, h * .2), (r, h * .8), (r * .92, h), (r * .74, h), (r * .7, h * .72), (0, h * .72)], [a, b, c], 12, boya=lambda i, j: 1 if i == 2 else (2 if i in (5, 6) else 0))
        torna([(r * .36, h * .7), (r * .22, h * 1.0), (0, h * 1.0)], a, 4, faz=0)
    grup(yap, T(x, y, z) @ (M or Matrix()))
    return h

# ---------- renk takımı ----------
def R(): return dict(tahta=renk('#a8713f'), tahta2=renk('#8a5730'), tahta3=renk('#c08a52'), deri=renk('#a8683a'), deri2=renk('#85492a'), deri3=renk('#c58a50'), koyuderi=renk('#6b3b22'),
    altin=renk('#f0bc45', .35, .4), altin2=renk('#c98a28', .35, .45), gumus=renk('#d3dbe2', .35, .35), celik=renk('#a9b4bd', .35, .4), demir=renk('#7f8b94', .35, .5), krem=renk('#ecdcb2'), bez=renk('#d8c08e'), bez2=renk('#b89a66'), kirmizi=renk('#c0342a'), ip=renk('#d9b777'), ip2=renk('#b28a4d'), mantar=renk('#c99a62'))

# ---------- mallar ----------
def sise(profil, sivi, cam, mantar_z, r, n=10, ip=True):
    c = R(); s1, s2, s3 = sivi; dolu = [(a * .93 if a else 0, h + (.03 if i == 0 else 0)) for i, (a, h) in enumerate(profil[0])]
    torna(dolu, [renk(s1, 0, .5, .12), renk(s2, 0, .5, .22), renk(s3, 0, .5, .45)], n, boya=lambda i, j: min(2, max(0, i * 3 // max(1, len(dolu) - 1))) if i >= 0 else 0)
    hepsi = profil[1]; torna(hepsi, [renk(cam, 0, .3, .1, .16), renk('#ffffff', 0, .3, .1, .3), renk('#200808', 0, .15, 0, .1)], n, boya=lambda i, j: 1 if j == n * 7 // 10 - 1 and i in profil[2] else (2 if i < profil[3] else 0))   # sıvının önündeki cam rengi soldurmasın
    torna([(r * .95, 0), (r * 1.05, .22), (r * .9, .3)], c['mantar'], 8, z=mantar_z)
def iksir():
    c = R(); govde = [(.45, 0), (.82, .2), (1.02, .55), (1.02, .9), (.86, 1.2)]
    sise((govde + [(0, 1.2)], govde + [(.62, 1.46), (.32, 1.62), (.3, 1.95), (.42, 2.0), (.42, 2.1), (.3, 2.12)], (2,), 4), ('#96060f', '#c40c16', '#f0281e'), '#d6efe6', 2.05, .27)
    for x, y, z, r in ((-.42, -.72, .92, .07), (-.2, -.86, .66, .05), (.18, -.84, .98, .06), (.42, -.74, .5, .05)): top(x, y, z, r, renk('#ff8a70', 0, .4, .5))
    for z in (1.68, 1.77): halka(0, 0, z, .35, .055, c['ip'], 10)
    top(-.02, -.4, 1.72, .1, c['ip2']); boru([(-.05, -.42, 1.7), (-.2, -.55, 1.5), (-.22, -.74, 1.28)], .035, c['ip'], 5); boru([(.02, -.42, 1.7), (.16, -.52, 1.54), (.2, -.66, 1.38)], .035, c['ip'], 5)
def panzehir():
    c = R(); g = [(.4, 0), (.48, .1), (.48, .8), (.48, 1.5)]
    sise((g + [(0, 1.5)], g + [(.48, 1.8), (.4, 1.98), (.2, 2.15), (.19, 2.5), (.28, 2.54), (.28, 2.63), (.2, 2.65)], (1, 2), 3), ('#1f8a30', '#3cab3a', '#8fe04c'), '#c4f0c8', 2.58, .18, 8)
    torna([(.5, .55), (.5, 1.12)], [c['krem'], c['bez2']], 8); levha([(-.09, .84), (0, .68), (.09, .84), (0, 1.0)], -.51, .03, renk('#3c8c40'))
    for z in (2.2, 2.28): halka(0, 0, z, .22, .045, c['ip'], 8)
    boru([(-.02, -.25, 2.22), (-.12, -.36, 2.05), (-.14, -.46, 1.82)], .03, c['ip'], 5)
def ip():
    c = R(); random.seed(4); m = [c['ip'], c['ip2'], renk('#e8cd92')]
    def kangal():
        for y, rr, k in ((-.24, .98, .0), (-.08, 1.04, .5), (.09, 1.0, .9), (.25, .95, .3), (-.16, .8, .7), (.02, .83, .2), (.18, .79, .6)):
            n = 34; boru([((rr + .02 * sin(3 * a + k * 6)) * cos(a), y + .03 * sin(2 * a + k * 9), 1.1 + (rr + .02 * sin(3 * a + k * 6)) * sin(a)) for a in (2 * pi * i / n for i in range(n))], .105, m, 6, 2 * pi / 6 * .5, True, lambda i, j: (0, 1, 2)[j % 3])
        for i in range(5):                                             # tepede ortadan boğan sargı
            x = -.24 + i * .12; boru([(x + .03 * sin(a), .44 * cos(a), 2.0 + .25 * sin(a)) for a in (2 * pi * k / 14 for k in range(14))], .075, m, 6, .5, True, lambda i, j: j % 3)
    grup(kangal, D(-9, 'X'))
    boru([(.3, -.42, 1.92), (.52, -.5, 1.62), (.6, -.55, 1.1), (.68, -.58, .5), (.86, -.62, .14), (1.2, -.66, .1), (1.42, -.6, .1)], .1, m, 6, .5, boya=lambda i, j: max(j, 0) % 3)
    torna([(.12, 0), (.15, .1), (.12, .2)], c['deri2'], 6, 1.3, -.63, 0)
def ayaklik(L, egim=18, y=.16, tut=.5, bosluk=.09, en=1.0, diz=.0):
    """Silahın küçük ahşap ayaklığı: taban, silahın arkasından onunla birlikte yatan dikme, tepesinde çatal."""
    c = R(); a = math.radians(egim); d = Vector((sin(a), 0, cos(a))); cx = d.x * L * .3
    orgu([pahli(en, .62, 0, .08, cx, .04), pahli(en, .62, .1, .08, cx, .04), pahli(en - .1, .52, .15, .06, cx, .04)], c['tahta'])
    torna([(.17, .13), (.15, .26)], c['tahta2'], 8, 0, 0)
    p = Vector((0, y, .1)); silindir(p, p + d * (L * tut + .1), .062, c['tahta2'], 6)
    q = Vector((0, y, .16)) + d * L * tut; u = Vector((cos(a), 0, -sin(a))); boru([q - u * (bosluk + .1), q + u * (bosluk + .1)], .055, c['tahta'], 6)
    for s in (-1, 1): boru([q + u * s * (bosluk + .05), q + u * s * (bosluk + .05) + Vector((0, -y - .14, .02))], .042, c['tahta3'], 6)
def mesale():
    c = R(); L = 2.3
    def yap():
        boru([(0, 0, 0), (.02, 0, .5), (-.02, 0, 1.0), (0, 0, 1.6)], [.1, .115, .11, .13], [c['tahta'], c['tahta2'], c['tahta3']], 7, boya=lambda i, j: j % 3)
        torna([(.17, 1.36), (.29, 1.5), (.36, 1.75), (.36, 2.0), (.27, 2.22), (.1, 2.32)], [c['bez2'], renk('#8f7346')], 9, boya=lambda i, j: i % 2)
        for k, z in enumerate((1.46, 1.63, 1.8, 1.97, 2.13)):          # çapraz sargılar
            r = (.27, .355, .385, .37, .3)[k]; boru([(r * cos(b), r * sin(b), z + .05 * sin(b + k * 1.9)) for b in (2 * pi * i / 12 for i in range(12))], .072, c['krem'] if k % 2 else c['bez'], 5, kapali=True)
        torna([(.29, -.02), (.2, .1), (0, .17)], renk('#5a4230'), 9, z=2.2)
        for x, e in ((-.2, -.2), (.1, .16)): ag([(x, -.24, 1.5), (x + .13, -.26, 1.47), (x + .1 + e, -.3, 1.08), (x + e, -.29, 1.14)], [(0, 1, 2, 3)], c['krem'])
        for z in (.3, .4, .5): halka(0, 0, z, .115, .035, c['deri'], 8)
    grup(yap, T(0, 0, .16) @ D(18, 'Y')); ayaklik(L, tut=.42, y=.2, bosluk=.14)
def fener():
    c = R(); m1, m2, m3 = renk('#b98a45', .35, .45), renk('#8f642c', .35, .5), renk('#dcb060', .35, .4)
    torna([(.72, 0), (.74, .1), (.62, .2), (.56, .26)], [m1, m3], 6, boya=lambda i, j: int(i == 1)); torna([(.18, .26), (.16, .62)], renk('#fff0c8', 0, .6, .5), 8)
    orgu([[(0, 0, .6)], elips(.13, .13, .78, 6), elips(.1, .1, .95, 6), [(0, 0, 1.2)]], [renk('#ffd25a', 0, .5, 5)])
    f = pi / 6; torna([(.5, .26), (.5, 1.42)], renk('#ffb648', 0, .3, .75, .5), 6, faz=f)
    for i in range(6): a = f + i * pi / 3; silindir((.52 * cos(a), .52 * sin(a), .24), (.52 * cos(a), .52 * sin(a), 1.44), .05, m2, 5)
    halka(0, 0, .84, .53, .03, m2, 6, 4, D(30, 'Z')); torna([(.6, 1.4), (.72, 1.46), (.72, 1.54), (.4, 1.82), (.24, 1.9), (.24, 2.02), (.3, 2.05), (.1, 2.2), (0, 2.2)], [m1, m3, m2], 6, boya=lambda i, j: (0, 1, 0, 0, 2, 1, 0, 0)[i] if i >= 0 else 0)
    halka(0, 0, 2.4, .24, .045, m3, 12, 5, D(90, 'X'))
    l = bpy.data.objects.new('i', bpy.data.lights.new('i', 'POINT')); l.data.energy = 45; l.data.color = (1, .62, .25); l.data.shadow_soft_size = .1; l.location = (0, 0, .95); bpy.context.collection.objects.link(l)
def canta():
    c = R(); b1, b2, b3 = renk('#b5793f'), renk('#96602f'), renk('#cf9654')
    orgu([pahli(1.3, .78, 0), pahli(1.52, .94, .25, .16), pahli(1.48, .9, 1.2, .16), pahli(1.2, .66, 1.52, .14)], b1)
    orgu([pahli(1.58, 1.0, 1.3, .16), pahli(1.56, .98, 1.5, .16), pahli(1.2, .66, 1.68, .14)], b3)
    levha([(-.66, 1.4), (-.64, .92), (-.36, .78), (.36, .78), (.64, .92), (.66, 1.4)], -.56, .1, b3, b2)
    orgu([pahli(.86, .3, .14, .08, 0, -.52), pahli(.94, .34, .22, .08, 0, -.52), pahli(.9, .3, .66, .08, 0, -.52)], b2)
    for s in (-1, 1):
        orgu([pahli(.3, .5, .12, .08, s * .84), pahli(.36, .56, .2, .08, s * .84), pahli(.34, .52, .7, .08, s * .82)], b2); orgu([pahli(.4, .6, .7, .08, s * .83), pahli(.4, .6, .8, .08, s * .83), pahli(.26, .4, .88, .08, s * .8)], b3)
        kutu(s * .3, -.6, 1.02, .15, .05, .86, c['koyuderi']); kutu(s * .3, -.52, 1.5, .15, .3, .05, c['koyuderi'], (math.radians(35), 0, 0)); kutu(s * .3, -.64, .74, .24, .05, .2, c['altin']); kutu(s * .3, -.665, .74, .12, .03, .09, c['koyuderi'])
    k1, k2 = renk('#c24a38'), renk('#e8d2a0')
    rulo(1.9, 1.95, .31, k1, renk('#d86a50'), k2, 12, 0, 2.2, [(-.8, .1, k2), (.8, .1, k2), (-.42, .13, c['koyuderi']), (.42, .13, c['koyuderi'])])
    for s in (-1, 1): kutu(s * .42, -.335, 1.9, .17, .05, .15, c['altin'])
GOVDE = [(.50, .33, .95), (.56, .37, 1.15), (.68, .45, 1.45), (.70, .44, 1.65), (.62, .34, 1.86), (.36, .25, 1.99)]
def bust(z0=.95):
    c = R(); torna([(.52, 0), (.52, .1), (.42, .17), (.14, .2), (.1, .3)], [c['tahta'], c['tahta3']], 10, boya=lambda i, j: int(i == 1)); silindir((0, 0, .2), (0, 0, 1.2), .095, c['tahta2'], 7)
    torna([(.24, 0), (.19, .12), (.2, .3), (.25, .36), (.2, .46), (0, .5)], [c['tahta3'], c['tahta']], 9, z=1.93, boya=lambda i, j: i % 2)
def deri_zirh():
    c = R(); bust(); d1, d2, d3, k = renk('#b06a38'), renk('#8c4d28'), renk('#cc8a4e'), c['koyuderi']
    orgu([elips(a, b, z, 14, pi / 14) for a, b, z in GOVDE], [d1, d2], lambda i, j: int(i == 0), (1, 0))
    halka(0, 0, 1.99, .36, .06, k, 14, 5, basik=.7)
    levha([(-.42, 1.7), (-.5, 1.42), (-.3, 1.26), (-.05, 1.3), (-.05, 1.76), (-.26, 1.8)], -.5, .12, d3, d2); levha([(.42, 1.7), (.5, 1.42), (.3, 1.26), (.05, 1.3), (.05, 1.76), (.26, 1.8)], -.5, .12, d3, d2)
    for z in (1.36, 1.5, 1.64):
        for s in (-1, 1): boru([(-.09 * s, -.52, z - .06), (.09 * s, -.52, z + .06)], .022, c['krem'], 4)
    for s in (-1, 1):                                                  # üst üste iki kat omuzluk
        for x, z, r, m in ((.76, 1.62, .3, d2), (.68, 1.76, .33, d3)):
            grup(lambda: torna([(r, -.02), (r * .98, .06), (r * .74, .2), (0, .27)], [k, m], 9, basik=1.05, boya=lambda i, j: int(i > 0)), T(s * x, 0, z) @ D(s * 38, 'Y'))
        top(s * .8, -.24, 1.86, .045, c['altin'])
    orgu([elips(a, b, z, 14, pi / 14) for a, b, z in ((.54, .37, .92), (.55, .38, 1.08))], k); kutu(0, -.4, 1.0, .24, .06, .2, c['altin']); kutu(0, -.43, 1.0, .12, .04, .09, k)
    for i in range(10):                                                # etek dilimleri
        a = 2 * pi * (i + .5) / 10; m = d1 if i % 2 else d3; M = T(.5 * cos(a), .34 * sin(a), 0) @ Matrix.Rotation(math.atan2(sin(a) / .34, cos(a) / .5) + pi / 2, 4, 'Z') @ T(0, 0, .95) @ D(-12, 'X')
        grup(lambda: (levha([(-.15, 0), (-.16, -.36), (0, -.46), (.16, -.36), (.15, 0)], -.03, .05, m, d2), top(0, -.04, -.32, .035, c['altin'])), M)
def pul(S, nu, nv, mat, h, sec):
    """Yüzeyi küçük baklava dilimleriyle örter; her dilimin ortası kabarık: zincir dokusu."""
    v, f, no = [], [], []
    for j in range(nv - 1):
        for i in range(nu):
            u = i + .5 * (j % 2); q = [S(u / nu, j / nv), S((u + .5) / nu, (j + 1) / nv), S(u / nu, (j + 2) / nv), S((u - .5) / nu, (j + 1) / nv)]; n = (q[2] - q[0]).cross(q[1] - q[3]).normalized(); o = sum(q, Vector()) / 4; b = len(v)
            v += q + [o - n * h * -S.yon]
            f += [(b, b + 1, b + 4), (b + 1, b + 2, b + 4), (b + 2, b + 3, b + 4), (b + 3, b, b + 4)]; no += [sec(i, j)] * 4
    ag(v, f, mat, no)
def zincir_zirh():
    c = R(); bust(); m = [renk('#b4bfc8', .35, .4), renk('#929ea8', .35, .45), renk('#d0d9e0', .35, .35), renk('#d9a640', .35, .4)]; ic = renk('#66717a')
    P = [(.60, .43, .62), (.58, .4, .85), (.55, .37, 1.02)] + [(a + .03, b + .02, z) for a, b, z in GOVDE[1:]]
    def ara(L, t):
        t = min(max(t, 0), .9999) * (len(L) - 1); i = int(t); return [p + (q - p) * (t - i) for p, q in zip(L[i], L[i + 1])]
    def S(u, v): a, b, z = ara(P, v); return Vector((a * cos(2 * pi * u), b * sin(2 * pi * u), z))
    S.yon = -1; orgu([elips(a * .97, b * .97, z, 14) for a, b, z in P], ic, None, (1, 0)); pul(S, 26, 22, m, .028, lambda i, j: 3 if j < 2 else (i * 7 + j * 3) % 3)
    halka(0, 0, 2.0, .37, .055, m[3], 14, 5, basik=.72)
    for s in (-1, 1):
        K = [(.46, 1.74, .27), (.72, 1.66, .29), (.95, 1.42, .29), (1.06, 1.24, .3)]
        def S2(u, v):
            x, z, r = ara(K, v); d = Vector((.42, 0, -.4)).normalized() if v < .45 else Vector((.45, 0, -.8)).normalized(); w = Vector((-d.z, 0, d.x)); p = Vector((x, 0, z)) + (w * cos(2 * pi * u) + Vector((0, 1, 0)) * sin(2 * pi * u)) * r; p.x *= s; return p
        S2.yon = s; orgu([[S2(i / 12, v) * .985 + Vector((0, 0, .02)) for i in range(12)] for v in (0, .33, .66, .95)], [ic, c['tahta2']], lambda i, j: int(i == -2)); pul(S2, 14, 11, m, .026, lambda i, j: 3 if j > 8 else (i * 7 + j * 3) % 3)
    orgu([elips(a, b, z, 14, pi / 14) for a, b, z in ((.61, .43, .97), (.61, .43, 1.09))], c['deri2']); kutu(0, -.45, 1.03, .22, .06, .18, c['altin']); kutu(0, -.48, 1.03, .1, .04, .08, c['deri2'])
def ok(x, y, z0, z1, tuy, M=None):
    c = R(); silindir((x, y, z0), (x, y, z1), .03, c['tahta3'], 5)
    for k in range(3):
        a = pi / 2 + .5 + k * 2 * pi / 3; dx, dy = cos(a) * .15, sin(a) * .15
        o = ag([(x, y, z1 - .5), (x + dx, y + dy, z1 - .4), (x + dx, y + dy, z1 - .1), (x, y, z1 - .04)], [(0, 1, 2, 3)], tuy); o.modifiers.new('k', 'SOLIDIFY').thickness = .02
    top(x, y, z1, .042, c['krem'])
def okluk():
    c = R(); d1, d2, d3 = renk('#b06a38'), renk('#8c4d28'), renk('#cf9654')
    t = [c['kirmizi'], c['krem'], renk('#e0a63a'), c['krem'], c['kirmizi'], renk('#5f9ac0'), c['krem']]
    for (x, y, h, ex, ey), m in zip(((-.2, -.14, 2.62, -9, 3), (.02, -.2, 2.5, -1, 5), (.22, -.12, 2.66, 8, 3), (-.12, .1, 2.86, -5, -3), (.12, .12, 2.9, 4, -4), (-.26, .02, 2.42, -14, 0), (.27, .06, 2.46, 14, -1)), t): grup(lambda: ok(0, 0, -.4, h - 1.6, m), T(x, y, 1.6) @ D(ex, 'Y') @ D(ey, 'X'))
    torna([(.28, 0), (.32, .08), (.38, 1.0), (.45, 1.72)], [d1, d2], 10, boya=lambda i, j: int(j % 5 == 2)); torna([(.35, .02), (.37, .26)], d2, 10); torna([(.41, 1.0), (.42, 1.12)], d2, 10)
    torna([(.48, 1.5), (.52, 1.6), (.52, 1.76), (.4, 1.78), (.36, 1.6)], [d3, c['koyuderi']], 10, boya=lambda i, j: int(i > 2 or i < 0)); halka(0, 0, .28, .37, .03, c['altin'], 10); halka(0, 0, 1.48, .45, .03, c['altin'], 10)
    levha([(-.12, .74), (0, .56), (.12, .74), (0, .92)], -.43, .1, c['altin'])
    k = c['koyuderi']; boru([(.42, -.1, 1.42), (.56, -.22, 1.2), (.66, -.3, .8), (.72, -.36, .4), (.84, -.42, .12), (1.08, -.42, .06), (1.2, -.2, .06), (1.02, .06, .06), (.7, .1, .08), (.3, .06, .2)], .065, k, 4)
    top(.43, -.1, 1.42, .09, c['altin']); grup(lambda: kutu(0, 0, 0, .2, .12, .2, c['altin']), T(.67, -.31, .74) @ D(8, 'Y'))
def maymuncuk():
    c = R(); d1, d2, d3 = renk('#b06a38'), renk('#8c4d28'), renk('#cf9654')
    # açık rulo arkaya yaslı durur ki takım görünsün; alt ucu öne kıvrık
    def yap():
        levha([(-1.15, .1), (1.15, .1), (1.15, 1.6), (-1.15, 1.6)], 0, .06, d1, d2)
        for x in (-1.1, 1.1): kutu(x, -.02, .85, .05, .03, 1.5, d3)
        levha([(-1.15, .1), (1.15, .1), (1.15, .68), (-1.15, .68)], -.1, .08, d3, d2)
        for i in range(6): kutu(-1.0 + i * .4, -.115, .4, .03, .02, .56, c['krem'])
        m, a = renk('#dfe6ec', .3, .35), c['altin']
        for i, uc in enumerate((((0, 1.32), (.1, 1.42), (.16, 1.36)), ((0, 1.3), (.07, 1.4), (0, 1.47), (.1, 1.55)), ((0, 1.42), (-.12, 1.42), (-.12, 1.34)), ((0, 1.34), (.08, 1.4), (.02, 1.5), (-.08, 1.46)), ((0, 1.45), (.16, 1.45), (.16, 1.3)))):
            x = -.8 + i * .4; boru([(x, -.09, .4), (x, -.09, .8), (x, -.09, 1.1)] + [(x + p, -.09, q) for p, q in uc], .036, m, 5); torna([(.07, .62), (.085, .72), (.07, .86), (.045, .9)], (a, c['kirmizi'])[i % 2], 7, x, -.09)
    grup(yap, T(0, .1, .06) @ D(-24, 'X'))
    boru([(-1.2, .08, .16), (1.2, .08, .16)], .16, d2, 10); 
    def ust(): rulo(2.34, 0, .17, d2, d3, c['koyuderi'], 10, 0, 1.8)
    grup(ust, T(0, .74, 1.56)); boru([(-1.0, .5, 1.62), (-1.0, .56, 1.5)], .05, c['kirmizi'], 5); [boru([(x - .05, .74, 1.56), (x + .05, .74, 1.56)], .185, c['kirmizi'], 10) for x in (-.8, .8)]
    for x in (-.8, .8): silindir((x, .78, 1.45), (x, 1.1, 0), .05, c['tahta2'], 5)
def parsomen():
    c = R(); k1, k2, k3 = renk('#ecd6a0'), renk('#c9a565'), renk('#f6e6bd')
    rulo(2.3, .46, .44, k1, k3, renk('#a87d42'), 12, 0, 2.6)
    for x in (-1.0, 1.0): boru([(x - .03, 0, .46), (x + .03, 0, .46)], .452, k2, 12)
    ag([(-1.13, -.40, .62), (1.13, -.40, .62), (1.13, -.60, .5), (.7, -.62, .47), (.3, -.60, .5), (-.4, -.63, .46), (-1.13, -.60, .5)], [tuple(range(7))], k3)   # açılan kenar
    boru([(-.17, 0, .46), (.17, 0, .46)], .47, c['kirmizi'], 12)
    for x, e in ((-.13, -.22), (.13, .2)): ag([(x - .1, -.50, .4), (x + .1, -.50, .4), (x + .1 + e, -.62, .02), (x + e, -.62, .1), (x - .1 + e, -.62, .02)], [(0, 1, 2, 3, 4)], renk('#d8483a'))
    def muhur():
        torna([(.27, 0), (.29, .05), (.25, .1), (.18, .1), (.17, .07), (0, .07)], [renk('#a81f1c', 0, .45), renk('#d63a2c', 0, .45)], 11, boya=lambda i, j: int(i in (2, 3))); torna([(.13, .06), (.06, .13), (0, .13)], renk('#f0bc45', .3, .4), 5)
    grup(muhur, T(0, -.47, .53) @ D(84, 'X'))
    b = renk('#4aa6e8', 0, .5, .9)                                     # büyünün mavi işaretleri
    for x in (-.72, .66):
        def rune(): 
            for p in (((-.12, -.13), (0, .16), (.12, -.13)), ((-.12, .1), (.12, .1)), ((0, -.16), (0, .02))): boru([(q, r, 0) for q, r in p], .025, b, 4)
        grup(rune, T(x, -.36, .74) @ D(42, 'X'))
def azik():
    c = R(); b1, b2, mavi = c['krem'], renk('#d6c090'), renk('#5f8fb0'); n = 16
    def r(i, k): return k[0] if i % 4 == 0 else (k[2] if i % 4 == 2 else k[1])
    H = [[(r(i, a) * cos(2 * pi * i / n + pi / 4), r(i, a) * sin(2 * pi * i / n + pi / 4) * .92, r(i, z)) for i in range(n)] for a, z in (((.8, .8, .8), (0, 0, 0)), ((1.08, 1.0, .94), (.06, .08, .04)), ((1.26, 1.1, 1.0), (.2, .12, .05)), ((1.42, 1.14, 1.04), (.42, .12, .02)))]
    o = orgu(H, [b1, b2, mavi], lambda i, j: 2 if i == 1 else ((i + j) % 2 if i >= 0 else 0), (1, 0)); s = o.modifiers.new('k', 'SOLIDIFY'); s.thickness = .05
    e1, e2, e3 = renk('#cf8a42'), renk('#b06c2c'), renk('#f0cf8c')
    def ekmek():
        orgu([elips(.3, .2, 0, 10), elips(.78, .4, .08, 10), elips(.84, .44, .28, 10), elips(.66, .36, .52, 10), elips(.3, .16, .64, 10), [(0, 0, .66)]], [e2, e1], lambda i, j: int(i > 0))
        for x in (-.4, -.05, .3): boru([(x - .06, -.31, .5), (x, -.19, .59), (x + .07, .0, .645), (x + .12, .12, .6)], [.03, .065, .065, .03], e3, 5)
    grup(ekmek, T(-.1, .3, .08) @ D(8, 'Z') @ Matrix.Diagonal((1.15, 1.15, 1.45, 1)))
    s1, s2 = renk('#f4c542'), renk('#e0a02c')                          # peynir dilimi
    def peynir():
        ag([(-.5, -.3, 0), (.42, -.3, 0), (.42, .42, 0), (-.5, -.3, .5), (.42, -.3, .5), (.42, .42, .5)], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 5), (0, 2, 1)], [s1, s2, renk('#ffdf78')], [0, 1, 1, 2, 0])
        for x, z, q in ((-.18, .2, .07), (.12, .33, .055), (.22, .13, .08)): grup(lambda: torna([(q, 0), (q * .7, .012), (0, .012)], s2, 7), T(x, -.3, z) @ D(90, 'X'))
    grup(peynir, T(.4, -.42, .06) @ D(16, 'Z') @ Matrix.Diagonal((1.05, 1, 1.35, 1)))
    t1, t2 = renk('#b8432f'), renk('#e8a488')                          # kuru et: sucuk ve iki dilim
    boru([(-.86, -.42, .3), (-.62, -.62, .26), (-.3, -.68, .24), (-.02, -.6, .24)], [.12, .155, .155, .12], [t1, renk('#963222')], 8, boya=lambda i, j: j % 2 if i >= 0 else 0); boru([(-.86, -.42, .3), (-.96, -.34, .36)], .05, c['ip'], 5)
    def dilim(): torna([(.17, 0), (.17, .05), (.13, .055), (0, .055)], [t1, t2], 9, boya=lambda i, j: int(i >= 2))
    grup(dilim, T(.1, -.74, .28) @ D(62, 'X')); grup(dilim, T(-.0, -.82, .2) @ D(50, 'X'))
def matara():
    c = R(); d1, d2, d3 = renk('#bd7a42'), renk('#965428'), renk('#d99c5c')
    H = [(-.1, .3, .22, 0), (-.08, .72, .44, .14), (0, .92, .54, .5), (.08, .86, .52, .9), (.2, .62, .42, 1.3), (.36, .36, .28, 1.62), (.48, .2, .18, 1.84), (.55, .17, .16, 2.02)]
    orgu([elips(a, b, z, 12, pi / 12, cx) for cx, a, b, z in H], [d1, d3, d2], lambda i, j: 2 if i in (-1, 0, 6) else int(i in (3, 4)))
    for s in (-1, 1):                                                  # yan dikiş
        boru([(cx + s * a * .985, 0, z) for cx, a, b, z in H], .045, d2, 5)
    grup(lambda: (torna([(.2, 0), (.22, .05), (.22, .15), (.16, .18)], c['altin'], 9), torna([(.12, .16), (.15, .38), (.12, .43)], c['mantar'], 8)), T(.55, 0, 2.0) @ D(14, 'Y'))
    halka(.48, 0, 1.84, .23, .045, c['ip'], 10, basik=.9)
    boru([(.32, -.02, 1.8), (-.1, -.05, 2.02), (-.62, -.06, 1.9), (-1.0, -.04, 1.45), (-1.08, 0, .9), (-.8, 0, .42)], .075, c['deri2'], 5); top(-.82, 0, .45, .1, c['altin'])
    levha([(-.2, .7), (0, .42), (.2, .7), (0, .98)], -.57, .06, d2); levha([(-.1, .7), (0, .56), (.1, .7), (0, .84)], -.59, .06, c['altin'])
def yatak():
    c = R(); m1, m2, k = renk('#6d8fb5'), renk('#9dbad4'), c['deri2']
    rulo(2.5, .6, .58, m1, m2, renk('#42628a'), 14, 0, 2.8, [(-1.05, .16, c['krem']), (1.05, .16, c['krem']), (-.84, .07, c['krem']), (.84, .07, c['krem']), (-.48, .17, k), (.48, .17, k)])
    ag([(-1.24, -.52, .84), (1.24, -.52, .84), (1.24, -.64, .5), (-1.24, -.64, .5)], [(0, 1, 2, 3)], m2)
    for x in (-.48, .48): kutu(x, -.66, .62, .19, .06, .6, k); kutu(x, -.7, .66, .29, .05, .26, c['altin']); kutu(x, -.73, .66, .15, .03, .12, k)
    boru([(-.48, 0, 1.2), (-.3, 0, 1.4), (.3, 0, 1.4), (.48, 0, 1.2)], .06, k, 5)
def yuzuk():
    c = R(); k1, k2, k3 = renk('#a82a48'), renk('#8a1d3a'), renk('#c23f5c'); N = 8
    def P(i, j, s):
        x, y = -1 + 2 * i / N, -1 + 2 * j / N; h = ((1 - abs(x) ** 2.4) * (1 - abs(y) ** 2.4)) ** .5; ic = 1 - .10 * (1 - abs(x) ** 2) * (abs(y) > .99) - .0; q = 1 - .12 * (1 - y * y) * abs(x) ** 3, 1 - .12 * (1 - x * x) * abs(y) ** 3
        return Vector((x * q[0], y * q[1] * .86, .36 + s * h * (.36 if s > 0 else .34)))
    for s in (-1, 1): ag([P(i, j, s) for i in range(N + 1) for j in range(N + 1)], [(i * (N + 1) + j, (i + 1) * (N + 1) + j, (i + 1) * (N + 1) + j + 1, i * (N + 1) + j + 1) for i in range(N) for j in range(N)], [k1, k2, k3], [(i + j) % 2 if s < 0 else (0, 2)[(i + j) % 2] for i in range(N) for j in range(N)])
    kn = [P(i, 0, 1) for i in range(N)] + [P(N, j, 1) for j in range(N)] + [P(N - i, N, 1) for i in range(N)] + [P(0, N - j, 1) for j in range(N)]; boru(kn, .04, c['altin'], 5, kapali=True)
    for x in (-1, 1):
        for y in (-1, 1): top(x * 1.03, y * .89, .36, .09, c['altin']); torna([(.05, -.3), (.1, -.26), (.05, -.06)], c['altin2'], 7, x * 1.08, y * .94, .36)
    g1, g2 = renk('#dfe6ec', .35, .3), renk('#aab6c0', .35, .35)
    def y():
        boru([(.52 * cos(a), 0, .52 * sin(a)) for a in (2 * pi * i / 18 for i in range(18))], .095, [g1, g2], 6, kapali=True, boya=lambda i, j: j % 2)
        torna([(.12, .5), (.26, .66), (.28, .72)], g1, 8); torna([(.24, .68), (.3, .8), (.2, .95), (0, .96)], [renk('#2f7fe0', 0, .15, .35), renk('#63b0ff', 0, .15, .5), renk('#b5dcff', 0, .15, .6)], 8, boya=lambda i, j: (i + j) % 2 if i < 2 else 2)
        for k in range(4): a = pi / 4 + k * pi / 2; boru([(.25 * cos(a), .25 * sin(a), .66), (.3 * cos(a), .3 * sin(a), .8), (.24 * cos(a), .24 * sin(a), .88)], .035, g1, 5)
    grup(y, T(0, -.02, 1.12) @ D(-6, 'X'))
def pelerin():
    c = R(); y1, y2, y3, ic = renk('#4c9a5c'), renk('#3a7d4a'), renk('#62b070'), renk('#c9a04a'); n = 28
    torna([(.55, 0), (.55, .1), (.44, .17), (.12, .2)], [c['tahta'], c['tahta3']], 10, boya=lambda i, j: int(i == 1)); silindir((0, .05, .1), (0, .05, 2.3), .08, c['tahta2'], 7)
    def halka_(a, b, z, kat, acik):
        h = []
        for i in range(n):
            t = -pi / 2 + acik + (2 * pi - 2 * acik) * i / (n - 1); k = 1 + kat * (1 if i % 2 else -1); h.append((a * k * cos(t), .05 + b * k * sin(t), z - (.05 if i % 2 else 0) * kat * 8))
        return h
    H = [halka_(1.12, .66, .3, .075, .2), halka_(1.0, .58, .9, .07, .17), halka_(.9, .5, 1.45, .055, .13), halka_(.82, .44, 1.85, .03, .1), halka_(.68, .38, 2.12, .01, .07), halka_(.36, .28, 2.34, 0, .06)]
    alt = [(x * 1.012, y * 1.012, z + .13) for x, y, z in H[0]]; H = [H[0], alt] + H[1:]
    o = orgu(H, [y1, y2, c['altin']], lambda i, j: 2 if i == 0 else j % 2, (0, 0), False); s = o.modifiers.new('k', 'SOLIDIFY'); s.thickness = .04
    for u in (0, -1): boru([H[k][u] for k in range(len(H))], .04, c['altin'], 5)
    orgu([elips(.7, .36, .4, 12, 0, 0, .1), elips(.5, .28, 2.2, 12, 0, 0, .08)], renk('#2f6340'))                                       # içi: koyu astar
    # kalkık kapüşon: önü açık, içi koyu, ucu arkaya sivri
    def kap(a, b, z, ac, cy): return [(a * cos(t), cy + b * sin(t), z) for t in (-pi / 2 + ac + (2 * pi - 2 * ac) * i / 10 for i in range(11))]
    K = [kap(.46, .36, 2.24, .35, .05), kap(.46, .4, 2.42, .62, .06), kap(.47, .42, 2.72, .72, .06), kap(.38, .38, 2.98, .66, .08), kap(.16, .24, 3.14, .5, .14), [(0, .34, 3.2)]]
    o = orgu(K, [y3, y1], lambda i, j: (i + j) % 2, (0, 0), False); o.modifiers.new('k', 'SOLIDIFY').thickness = .05
    boru([h[0] for h in K[:-1]] + [h[-1] for h in K[-2::-1]], .042, c['altin'], 5)
    orgu([elips(.38, .26, 2.2, 10, 0, 0, .12), elips(.4, .28, 2.7, 10, 0, 0, .14), elips(.26, .22, 2.98, 10, 0, 0, .16)], renk('#1f4a2d'))
    for s in (-1, 1): grup(lambda: torna([(.13, 0), (.13, .04), (.08, .07), (0, .07)], c['altin'], 8), T(s * .17, -.37, 2.3) @ D(84, 'X'))
    boru([(-.15, -.42, 2.28), (0, -.45, 2.22), (.15, -.42, 2.28)], .035, c['altin2'], 5)
ALTIN, GUMUS, BAKIR = ('#f4c24a', '#c98a28', '#dca238'), ('#c3ccd4', '#83909c', '#a3b0ba'), ('#dc8650', '#99502c', '#bf6a3b')
def kese():
    c = R(); d = [renk('#b97a45'), renk('#a4683a'), renk('#cb8d55')]
    torna([(.62, 0), (.98, .28), (1.06, .62), (.9, 1.0), (.55, 1.3), (.3, 1.46)], d, 10, boya=lambda i, j: j * 7 % 3 if i >= 0 else 0)
    n = 14; orgu([[((r + (k if i % 2 else -k)) * cos(2 * pi * i / n), (r + (k if i % 2 else -k)) * sin(2 * pi * i / n), z + (k * .6 if i % 2 else 0)) for i in range(n)] for r, k, z in ((.3, .02, 1.42), (.28, .03, 1.54), (.46, .06, 1.78), (.6, .09, 1.96), (.4, .05, 1.84), (.2, .02, 1.6))], [d[0], d[2], c['koyuderi']], lambda i, j: 2 if i > 2 else j % 2, (0, 1))
    for z in (1.44, 1.53): halka(0, 0, z, .33, .06, c['altin'], 12)
    top(0, -.38, 1.48, .1, c['altin2'])
    for x in (-1, 1): boru([(x * .03, -.4, 1.46), (x * .18, -.62, 1.24), (x * .2, -.9, 1.0)], .035, c['altin'], 5); top(x * .2, -.92, .97, .07, c['altin2'])
    t = [renk(x, .35, .4) for x in ALTIN]
    for k in range(3): para(-.72 + .03 * (k % 2), -1.0, k * .084, t)
    para(.05, -1.25, 0, t); para(.62, -1.05, 0, t); para(.3, -1.02, .27, t, M=D(64, 'X')); para(-.32, -1.28, .065, t, M=D(12, 'Y'))
def yigin(ton):
    t = [renk(x, .35, .4) for x in ton]; random.seed(7); r = .42; h = r * .28
    for x, y, n in ((-.5, .12, 5), (.42, .28, 3), (.0, -.62, 2)):
        for k in range(n): para(x + random.uniform(-.035, .035), y + random.uniform(-.035, .035), k * h, t, r, D(random.uniform(0, 30), 'Z'))
    para(.62, -.38, .066, t, r, D(-9, 'Y')); para(.42, -.22, .4, t, r, D(20, 'Z') @ D(68, 'X'))
def altin(): yigin(ALTIN)
def gumus(): yigin(GUMUS)
def bakir(): yigin(BAKIR)

# ---------- silahlar ----------
# ad: (kendi ekseninde ön dönüş, kesit kalınlaştırma, çatalın yeri 0-1, çatal boşluğu, dikmenin uzaklığı, taban eni)
SILAH = {'hancer': (0, 1, .2, .09, .17, .95), 'kilic': (0, 1.25, .1, .07, .17, .95), 'balta': (0, 1, .4, .1, .18, 1.1), 'topuz': (0, 1, .42, .08, .18, 1.0), 'yay': (90, 1.35, .5, .1, .16, .95), 'arbalet': (0, 1, .3, .12, .3, 1.1),
         'mizrak': (0, 1.9, .42, .11, .18, .95), 'sopa': (0, 2.1, .5, .11, .18, .95), 'asa_kristal': (0, 1.8, .42, .12, .2, .95), 'kalkan_yuvarlak': (0, 1, 0, 0, 0, 0), 'kalkan_uzun': (0, 1, 0, 0, 0, 0)}
def silah(ad):
    once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(KOK / 'masa' / 'savas' / 'silahlar.glb')); hepsi = [o for o in bpy.data.objects if o not in once]; o = next(q for q in hepsi if q.name.split('.')[0] == ad)
    for m in o.data.materials:
        N = m.node_tree; p = next(q for q in N.nodes if q.type == 'BSDF_PRINCIPLED')
        if not p.inputs['Base Color'].is_linked: c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = o.data.color_attributes[0].name; N.links.new(c.outputs[0], p.inputs['Base Color'])
        if p.inputs['Metallic'].default_value > .3: p.inputs['Metallic'].default_value = .4
        # tezgâhın koyu örtüsünde seçilsin: köşe rengi biraz açılır
        a = p.inputs['Base Color'].links[0].from_socket; g = N.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = .78; N.links.new(a, g.inputs[0]); N.links.new(g.outputs[0], p.inputs['Base Color'])
    for q in hepsi:
        if q is not o: bpy.data.objects.remove(q)
    don, kal, tut, bos, uzak, en = SILAH[ad]; bpy.context.view_layer.update(); M = o.matrix_world.copy()
    if ad == 'arbalet': M = D(180, 'Z') @ D(-90, 'X') @ M
    M = Matrix.Diagonal((kal, kal, 1, 1)) @ D(don, 'Z') @ M; P = [M @ v.co for v in o.data.vertices]; z0, z1 = min(p.z for p in P), max(p.z for p in P); L = 2.3; k = L / (z1 - z0); c = R()
    if ad.startswith('kalkan'):                                        # kalkan: arkaya yaslı, resim sehpası gibi iki ayaklı
        yan = 18 if ad == 'kalkan_yuvarlak' else 10; mx = [min(p[i] for p in P) + max(p[i] for p in P) for i in (0, 1)]
        G = D(-10, 'X') @ T(0, 0, L / 2) @ D(yan, 'Y') @ Matrix.Scale(k, 4) @ T(-mx[0] / 2, 0, -(z0 + z1) / 2) @ M; o.matrix_world = G; alt = min((G @ v.co).z for v in o.data.vertices); o.matrix_world = T(0, 0, .16 - alt) @ G
        for s in (-1, 1):
            boru([(s * .5, -.42, .06), (s * .5, .62, .06)], .07, c['tahta'], 6); boru([(s * .5, .3, .08), (s * .34, .62, 1.7)], .065, c['tahta2'], 6); boru([(s * .5, -.36, .06), (s * .5, -.4, .34)], .06, c['tahta3'], 6)
        boru([(-.72, .16, .1), (.72, .16, .1)], .07, c['tahta2'], 6); boru([(-.6, -.12, .13), (.6, -.12, .13)], .06, c['tahta'], 6); return
    ort = Vector((0, 0, 0)); 
    if ad == 'yay': ort.x = sum((min(p.x for p in P), max(p.x for p in P))) / 2
    o.matrix_world = T(0, 0, .16) @ D(18, 'Y') @ Matrix.Scale(k, 4) @ T(-ort.x, 0, -z0) @ M
    ayaklik(L, 18, uzak, tut, bos, en)

ESYA = dict(iksir=iksir, panzehir=panzehir, ip=ip, mesale=mesale, fener=fener, canta=canta, deri_zirh=deri_zirh, zincir_zirh=zincir_zirh, okluk=okluk, maymuncuk=maymuncuk, parsomen=parsomen, azik=azik, matara=matara, yatak=yatak, yuzuk=yuzuk, pelerin=pelerin, kese=kese, altin=altin, gumus=gumus, bakir=bakir)
ESYA.update({a: (lambda a=a: silah(a)) for a in SILAH})

def ciz(ad, cikti):
    bpy.ops.wm.read_factory_settings(use_empty=True); _mal.clear(); s = bpy.context.scene
    grup(ESYA[ad], D(DON, 'Z')); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in s.objects:
        if o.type == 'MESH': e = o.evaluated_get(dg); P += [e.matrix_world @ v.co for v in e.data.vertices]
    kam = D(90 - EGIM, 'X'); Q = [kam.inverted() @ p for p in P]; x0, x1, y0, y1 = min(q.x for q in Q), max(q.x for q in Q), min(q.y for q in Q), max(q.y for q in Q)
    olcek = max(x1 - x0, y1 - y0) / (1 - 2 * BOSLUK); c = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); s.collection.objects.link(c); s.camera = c
    c.data.type = 'ORTHO'; c.data.ortho_scale = olcek; c.matrix_world = kam @ T((x0 + x1) / 2, y0 + olcek * (.5 - BOSLUK), 20)
    print('ESYA', ad, 'en %.2f boy %.2f enalt %.3f nokta %d' % (x1 - x0, y1 - y0, min(p.z for p in P), len(P)), flush=True)
    for yon, guc, rn in (((-3, -4, 6), 3.6, (1, .86, .66)), ((5, -2, 2), 1.1, (.62, .72, 1))):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = guc; l.data.color = rn; l.data.angle = .02; l.rotation_euler = (-Vector(yon)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.5, .45, .4, 1); b.inputs[1].default_value = .35
    s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.device = 'CPU'; s.cycles.use_denoising = False
    s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 512
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = os.path.join(cikti, f'e-{ad}.png'); bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    ek = sys.argv[sys.argv.index('--') + 1:]; cikti, sec = ek[0], ek[1:] or list(ESYA); os.makedirs(cikti, exist_ok=True); hata = []
    for ad in sec:
        try: ciz(ad, cikti)
        except Exception as e: import traceback; traceback.print_exc(); hata.append(ad)
    print('BITTI', len(sec) - len(hata), 'hata:', hata, flush=True)
