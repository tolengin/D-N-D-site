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

# ---------- rafın eksik eşyaları (2027-01-01) ----------
def demirler(): return renk('#8b949c', .35, .45), renk('#5f686f', .35, .5), renk('#b9c2c9', .35, .4)
def fici():
    c = R(); d1, d2, d3 = demirler(); m = [c['tahta'], c['tahta2'], c['tahta3']]
    torna([(.78, 0), (.9, .35), (.98, .8), (1.0, 1.15), (.98, 1.5), (.9, 1.95), (.78, 2.3)], m, 14, boya=lambda i, j: (0, 2, 0, 1)[j % 4] if i >= 0 else 1); halka(0, 0, 2.3, .74, .06, c['tahta2'], 14)
    for z, r in ((.2, .87), (.62, .97), (1.68, .97), (2.1, .87)): torna([(r + .005, z - .07), (r + .035, z - .05), (r + .035, z + .05), (r + .005, z + .07)], [d1, d2], 14, boya=lambda i, j: int(i == 2))
    grup(lambda: (torna([(.1, 0), (.1, .2), (.14, .22), (.14, .3), (0, .3)], c['mantar'], 8)), T(0, -.96, 1.15) @ D(90, 'X'))
def sepet():
    c = R(); s1, s2, s3 = renk('#c99a55'), renk('#a87a3c'), renk('#e0b872'); n = 20
    torna([(.72, 0), (.8, .12), (.88, .3), (.94, .48), (1.0, .66), (1.06, .84), (1.1, 1.0)], [s1, s2], n, basik=.78, boya=lambda i, j: (i + j) % 2, )
    for z, r in ((.03, .76), (.98, 1.1)): boru([(r * cos(a), r * .78 * sin(a), z + .03 * sin(a * 10)) for a in (2 * pi * i / 40 for i in range(40))], .085, [s3, s1], 6, .5, True, lambda i, j: j % 2)
    for k in (-.05, .05): boru([(1.06 * cos(a), k + .05 * sin(a * 7), .95 + 1.15 * sin(a)) for a in (pi * i / 18 for i in range(19))], .055, [s3, s2], 6, boya=lambda i, j: i % 2 if i >= 0 else 0)
    for x, y, r, h in ((-.45, -.2, .32, '#c8402f'), (.2, -.32, .34, '#d9912f'), (.5, .15, .3, '#b8332a'), (-.1, .25, .33, '#7fa03c')): top(x, y, 1.05, r, renk(h), 2); silindir((x, y, 1.05 + r * .9), (x + .05, y, 1.05 + r * 1.25), .03, c['tahta2'], 5)
def kupa():
    c = R(); d1, d2, d3 = demirler(); m = [c['tahta'], c['tahta3'], c['tahta2']]
    torna([(.72, 0), (.76, .1), (.7, .9), (.66, 1.7), (.58, 1.7), (.56, 1.56), (0, 1.56)], m, 12, boya=lambda i, j: j % 3 if i >= 0 else 2)
    for z, r in ((.28, .75), (1.38, .685)): torna([(r, z - .08), (r + .04, z - .06), (r + .04, z + .06), (r, z + .08)], [d1, d2], 12, boya=lambda i, j: int(i == 2))
    boru([(.66, 0, 1.38), (1.05, 0, 1.42), (1.24, 0, 1.1), (1.2, 0, .65), (.98, 0, .36), (.7, 0, .36)], .1, [c['tahta2'], c['tahta']], 6, boya=lambda i, j: j % 2)
    random.seed(3); k1, k2 = renk('#fff6e0'), renk('#f1e2bd')
    for i in range(13): a = i * 2.4; r = .1 + .42 * (i / 13) ** .6; top(r * cos(a), r * sin(a), 1.68 + .1 * random.random(), .24 - .07 * i / 13, k1 if i % 2 else k2)
def kapan():
    c = R(); d1, d2, d3 = demirler()
    halka(0, 0, .1, 1.1, .08, d1, 24, 6)
    def cene(s):
        boru([(1.1 * cos(a), 0, 1.1 * sin(a)) for a in (pi * i / 14 for i in range(15))], .085, [d1, d3], 6, boya=lambda i, j: int(j > 2))
        for i in range(1, 12):
            a = pi * (i + .0) / 12; grup(lambda: torna([(.11, 0), (.07, .17), (0, .36)], d3, 4), T(1.04 * cos(a), 0, 1.04 * sin(a)) @ D(-90 - math.degrees(a) + 180, 'Y') @ D(180, 'X'))
    grup(lambda: cene(1), T(0, .05, .12) @ D(-38, 'X')); grup(lambda: cene(-1), T(0, -.05, .12) @ D(52, 'X'))
    torna([(.34, .1), (.36, .16), (.3, .2), (0, .2)], d2, 10); kutu(0, 0, .08, 2.3, .2, .1, d2); kutu(0, 0, .08, .2, 2.1, .1, d2)
    for s in (-1, 1): kutu(s * 1.2, 0, .18, .34, .42, .28, d2); silindir((s * 1.2, -.28, .24), (s * 1.2, .28, .24), .07, d3, 7)
    for i in range(5): halka(1.5 + i * .17, -.12 - i * .1, .1, .12, .035, d3, 8, 5, D(90 * (i % 2), 'X'))
def ag_():
    c = R(); m = [c['ip'], c['ip2']]; d1, d2, d3 = demirler(); N = 7
    def P(u, v): x, y = u * 2 - 1, v * 2 - 1; r = (x * x + y * y) ** .5; return (x * 1.25, y * .95, .08 + 1.15 * max(0, 1 - r * .95) ** 1.1 + .05 * sin(u * 9 + v * 7))
    for i in range(N + 1):
        boru([P(i / N, k / 12) for k in range(13)], .042, m, 5, boya=lambda a, b: b % 2); boru([P(k / 12, i / N) for k in range(13)], .042, m, 5, boya=lambda a, b: b % 2)
        for j in range(N + 1): top(*P(i / N, j / N), .07, c['ip2'])
    for i in range(N + 1):
        for q in (P(i / N, 0), P(i / N, 1), P(0, i / N), P(1, i / N)): top(q[0] * 1.04, q[1] * 1.05, .1, .11, d1)
def sirik():
    c = R(); m = [c['tahta'], c['tahta3'], c['tahta2']]; d1, d2, d3 = demirler()
    for k, (x, e) in enumerate(((-.16, 9), (.16, -8))):
        grup(lambda: (boru([(0, 0, 0), (.03, 0, .8), (-.02, 0, 1.7), (.02, 0, 2.6)], [.095, .1, .095, .08], m, 7, boya=lambda i, j: (i + j) % 3 if i >= 0 else 1), torna([(.1, 0), (.12, .05), (.12, .25), (.1, .28)], d1, 7)), T(x, k * .22, 0) @ D(e, 'Y'))
    for z in (1.0, 1.08, 1.16): halka(0, .1, z, .25, .05, c['ip'], 10, 5, None, .95)
    boru([(.05, -.18, 1.08), (.18, -.3, .85), (.16, -.34, .55)], .045, c['ip'], 5)
def koc():
    c = R(); d1, d2, d3 = demirler(); m = [c['tahta'], c['tahta2'], c['tahta3']]
    def g():
        torna([(.36, -1.3), (.4, -1.2), (.4, 1.0)], m, 10, boya=lambda i, j: j % 3 if i >= 0 else 2); torna([(.43, .9), (.48, .98), (.48, 1.35), (.4, 1.5), (.2, 1.62), (0, 1.64)], [d1, d3, d2], 10, boya=lambda i, j: (0, 1, 2, 1, 0)[min(i, 4)] if i >= 0 else 2)
        for z in (-1.0, -.1): torna([(.41, z - .09), (.45, z - .07), (.45, z + .07), (.41, z + .09)], d2, 10)
    grup(g, T(0, 0, .62) @ D(90, 'Y'))
    for x in (-.75, .35): boru([(x - .22, -.1, .98), (x - .2, -.12, 1.3), (x + .2, -.12, 1.3), (x + .22, -.1, .98)], .065, c['deri2'], 6)
    for x in (-.8, .6): kutu(x, 0, .1, .22, 1.1, .2, c['tahta2']); kutu(x - .1, -.42, .25, .2, .16, .2, c['tahta']); kutu(x - .1, .42, .25, .2, .16, .2, c['tahta'])
def duduk():
    c = R(); a1, a2 = c['altin'], c['altin2']
    def g():
        torna([(.42, -.22), (.46, -.16), (.46, .16), (.42, .22)], [a1, a2], 14, boya=lambda i, j: int(i != 1) if i >= 0 else 0); torna([(.3, .22), (.3, .25), (0, .25)], a2, 12)
    grup(g, T(0, 0, .48) @ D(90, 'X')); kutu(.62, 0, .78, 1.1, .34, .24, a1); kutu(1.2, 0, .78, .1, .4, .3, a2); kutu(.3, 0, .91, .16, .26, .03, renk('#3a2710'))
    halka(-.5, 0, .62, .13, .04, a2, 10, 5, D(90, 'X')); boru([(-.6, 0, .66), (-.95, -.1, .8), (-1.1, -.2, .45), (-.8, -.45, .06), (-.1, -.62, .05), (.5, -.55, .05), (.9, -.7, .05)], .045, c['deri2'], 6)
def kazik():
    c = R(); d1, d2, d3 = demirler()
    def k(x, y, e, d): grup(lambda: (torna([(0, 0), (.05, .12), (.1, .9), (.11, 1.6)], [d1, d3, d2], 4, boya=lambda i, j: j % 3), torna([(.19, 1.58), (.21, 1.64), (.21, 1.76), (.17, 1.82)], [d2, d1], 6, boya=lambda i, j: int(i == 1))), T(x, y, 0) @ D(e, 'Y') @ D(d, 'X'))
    for i, (x, y) in enumerate(((-.34, .1), (-.12, .2), (.12, .2), (.34, .1), (-.24, -.1), (0, -.06), (.24, -.1))): k(x, y, x * 14, -y * 12)
    for z in (.95, 1.05, 1.15): halka(0, .05, z, .46, .05, c['ip'], 14, 5, None, .66)
    grup(lambda: k(0, 0, 0, 0), T(.1, -.62, .12) @ D(20, 'Z') @ D(86, 'Y') @ T(0, 0, -.9))
def igne():
    c = R(); d1, d2, d3 = demirler()
    torna([(.5, 0), (.58, .12), (.56, .55), (.44, .78), (.4, .86), (.5, 1.0), (.46, 1.0), (.36, .9), (0, .88)], [c['deri'], c['deri2']], 11, boya=lambda i, j: int((i + j) % 4 == 0) if i >= 0 else 1); halka(0, 0, .84, .43, .05, c['ip'], 12)
    for i in range(9):
        a = i * 2.4; r = .08 + .03 * i; e = 7 + i * 1.6; grup(lambda: (torna([(.02, 0), (.022, .9), (0, 1.05)], d3, 5), torna([(.02, -.02), (.075, .0), (.055, .2), (.0, .24)], [renk('#c8402f'), renk('#f0e0b8')], 6, boya=lambda i, j: j % 2)), T(r * cos(a), r * sin(a), 1.75 + .05 * (i % 3)) @ D(math.degrees(a), 'Z') @ D(e, 'Y') @ D(180, 'X') @ T(0, 0, 0))
def zar():
    c = R(); k, b = renk('#a8323a'), renk('#f5ead0'); y, y2 = renk('#3f7d5a'), renk('#f5ead0')
    def z(M, m, n, B=.84):
        def g():
            h = B / 2; p = .09; orgu([pahli(B - p, B - p, 0, .08), pahli(B, B, p / 2, .1), pahli(B, B, B - p / 2, .1), pahli(B - p, B - p, B, .08)], m)
            def nk(M2, l):
                for u, v in l: grup(lambda: torna([(.085, 0), (.06, .012), (0, .012)], n, 8), M2 @ T(u * .24, v * .24, 0))
            nk(T(0, 0, B), ((-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1))); nk(T(0, -h, h) @ D(90, 'X'), ((-1, -1), (0, 0), (1, 1))); nk(T(h, 0, h) @ D(90, 'Y'), ((-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0))); nk(T(-h, 0, h) @ D(-90, 'Y'), ((-1, 0), (1, 0)))
        grup(g, M)
    z(T(-.5, .12, 0) @ D(14, 'Z'), k, b); z(T(.52, -.1, 0) @ D(-22, 'Z'), y, y2); z(T(.02, .1, .84) @ D(38, 'Z'), c['krem'], renk('#3a2418'), .8)
def ufluc():
    c = R(); m = [renk('#c9a45a'), renk('#b08a42'), renk('#dcbd78')]; d1, d2, d3 = demirler()
    grup(lambda: (boru([(0, 0, i * .46) for i in range(6)], .1, m, 8, boya=lambda i, j: j % 3 if i >= 0 else 1), [halka(0, 0, i * .46, .105, .035, m[1], 9, 5) for i in range(1, 5)], torna([(.1, 2.28), (.17, 2.36), (.17, 2.46), (.08, 2.46)], c['deri2'], 8), [halka(0, 0, z, .115, .04, renk('#a8323a'), 9, 5) for z in (.9, .98, 1.06)]), T(0, 0, .16) @ D(18, 'Y'))
    ayaklik(2.4, tut=.5, y=.2, bosluk=.13)
def tufek_(uz, kisa):
    c = R(); d1, d2, d3 = demirler()
    def g():
        silindir((0, 0, .6), (0, 0, uz), .085, [d1], 8, .07); halka(0, 0, uz, .075, .03, c['altin'], 9, 5); kutu(0, .0, uz - .08, .03, .03, .03, d3)
        for z in ((.95, uz - .5) if not kisa else (.9,)): torna([(.15, z - .05), (.155, z), (.15, z + .05)], c['altin'], 9, .03)
        orgu([[(x, -.1, z), (x + w, -.1, z), (x + w, .1, z), (x, .1, z)] for x, w, z in ((.02, .2, uz - .35), (.02, .22, 1.0), (-.03, .3, .7), (-.02, .26, .5))], [c['tahta'], c['tahta2']], lambda i, j: j % 2 if i >= 0 else 1)
        if kisa: boru([(.1, 0, .6), (.14, 0, .42), (.34, 0, .2), (.52, 0, -.02), (.6, 0, -.12)], [.13, .14, .13, .14, .17], [c['tahta'], c['tahta2']], 8, boya=lambda i, j: j % 2 if i >= 0 else 1); top(.62, 0, -.14, .17, c['altin'])
        else: orgu([[(x, -y, z), (x + w, -y, z), (x + w, y, z), (x, y, z)] for x, w, y, z in ((-.02, .26, .1, .52), (.06, .24, .09, .3), (.1, .42, .1, -.1), (.1, .52, .1, -.42))], [c['tahta'], c['tahta2']], lambda i, j: j % 2 if i >= 0 else 1); kutu(.36, 0, -.44, .54, .22, .06, c['altin'])
        kutu(.08, -.13, .62, .2, .06, .34, d2); boru([(.02, -.17, .62), (-.1, -.17, .7), (-.16, -.17, .58)], .045, d3, 6); boru([(.22, 0, .62), (.36, 0, .56), (.36, 0, .4), (.24, 0, .34)], .028, c['altin'], 5); boru([(.24, 0, .56), (.28, 0, .46)], .025, d1, 5)
    return g
def tufek(): grup(tufek_(2.7, False), T(-.1, 0, .6) @ D(18, 'Y')); ayaklik(2.7, tut=.55, y=.2, bosluk=.14)
def tabanca(): grup(tufek_(1.7, True), T(-.35, 0, .95) @ D(58, 'Y')); c = R(); orgu([pahli(1.5, .62, 0, .08, .35), pahli(1.5, .62, .1, .08, .35), pahli(1.4, .52, .15, .06, .35)], c['tahta']); silindir((.0, .0, .1), (.0, .0, 1.0), .07, c['tahta2'], 6); silindir((.8, .0, .1), (.8, .0, 1.5), .07, c['tahta2'], 6)
def peynir():
    c = R(); s1, s2, s3 = renk('#f4c542'), renk('#e0a02c'), renk('#ffdf78')
    orgu([pahli(2.3, 1.4, 0, .2), pahli(2.3, 1.4, .1, .2)], c['tahta']); orgu([pahli(2.2, 1.3, .1, .2), pahli(2.16, 1.26, .14, .2)], c['tahta3'])
    def dilim():
        ag([(-.95, -.3, 0), (.75, -.5, 0), (.75, .5, 0), (-.95, -.3, .85), (.75, -.5, .85), (.75, .5, .85)], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 5), (0, 2, 1)], [s1, s2, s3], [0, 1, 1, 2, 0])
        for x, z, q in ((-.45, .3, .1), (.05, .58, .13), (.3, .22, .11), (.55, .62, .07), (-.1, .16, .06)): grup(lambda: torna([(q, 0), (q * .7, .02), (0, .02)], s2, 9), T(x, -.3 - (x + .95) / 1.7 * .2 - .002, z) @ D(-6.7, 'Z') @ D(90, 'X'))
    grup(dilim, T(-.05, .1, .14)); grup(lambda: ag([(-.22, -.2, 0), (.2, -.24, 0), (.16, .18, 0), (-.16, -.16, .24), (.15, -.18, .22), (.1, .12, .2)], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 5)], [s1, s2, s3], [0, 1, 1, 2]), T(-.75, -.4, .14))
def yemek():
    c = R(); m = [c['tahta'], c['tahta2'], c['tahta3']]; cr = renk('#b8622a', 0, .5); h1, h2, y = renk('#e08a34'), renk('#e9d3a0'), renk('#5f9440')
    torna([(.5, 0), (.56, .1), (.95, .45), (1.1, .85), (1.0, .85), (.93, .7), (0, .7)], [*m, cr], 14, boya=lambda i, j: 3 if i == 5 or i == -2 else ((i + j) % 3 if i >= 0 else 1))
    random.seed(8)
    for i in range(13): a = i * 2.4; r = .78 * ((i + .5) / 13) ** .5; kutu(r * cos(a), r * sin(a), .74, .2, .17, .12, (h1, h2, renk('#8a4a2c'))[i % 3], (.2 * (i % 3), .15, a))
    for i in range(7): a = i * 1.9; r = .2 + .08 * i; top(r * cos(a), r * sin(a), .8, .06, y, olcek=(1.5, 1, .5))
    boru([(.55, .1, .78), (.85, .2, 1.1), (1.25, .32, 1.55)], [.05, .06, .075], c['tahta3'], 6)
    for k, (x, r) in enumerate(((-.3, .0), (.02, .12), (.28, -.05))): boru([(x, .2, 1.1), (x + .07 + r * .3, .2, 1.32), (x - .05, .2, 1.52), (x + .05, .2, 1.74)], [.02, .045, .04, .01], renk('#ffffff', 0, .9, .25, .28), 6)
ESYA = dict(iksir=iksir, panzehir=panzehir, ip=ip, mesale=mesale, fener=fener, canta=canta, deri_zirh=deri_zirh, zincir_zirh=zincir_zirh, okluk=okluk, maymuncuk=maymuncuk, parsomen=parsomen, azik=azik, matara=matara, yatak=yatak, yuzuk=yuzuk, pelerin=pelerin, kese=kese, altin=altin, gumus=gumus, bakir=bakir)
ESYA.update({a: (lambda a=a: silah(a)) for a in SILAH})
ESYA.update(fici=fici, sepet=sepet, kupa=kupa, kapan=kapan, ag=ag_, sirik=sirik, koc=koc, duduk=duduk, kazik=kazik, igne=igne, zar=zar, ufluc=ufluc, tufek=tufek, tabanca=tabanca, peynir=peynir, yemek=yemek)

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
