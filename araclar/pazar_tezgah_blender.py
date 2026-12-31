"""Pazar ekranının arka sahnesi (gece tezgâhı) ve üç parçalı pirinç terazi. Sıfırdan, düz yüzeyli, az parçalı.
   python araclar/agir.py blender araclar/pazar_tezgah_blender.py -- CIKTI [tezgah|terazi|hepsi] [taslak]
   python araclar/pazar_tezgah_blender.py webp CIKTI HEDEF        (PNG'leri kırpar, webp ve tezgah-olcu.json yazar)
Kamera ortografik, tam karşıdan, 12 derece aşağı. Sahne, ekrandaki yüzdelerle kurulur: Z(yüzde, derinlik) o noktanın yüksekliğini verir."""
import json, math, os, random, sys

if len(sys.argv) > 1 and sys.argv[1] == 'webp':
    import numpy as np
    from PIL import Image, ImageFilter
    cikti, hedef = sys.argv[2:4]; os.makedirs(hedef, exist_ok=True); o = {}
    yol = lambda a: os.path.join(cikti, a)
    if os.path.exists(yol('tezgah.png')):
        im = Image.open(yol('tezgah.png')).convert('RGB'); W, H = im.size; a = np.asarray(im).astype(float)
        parlak = np.clip(a - 150, 0, None) * (a.max(2, keepdims=True) > 200); parlak[:int(H * .13)] = 0      # fenerin hâlesi; tenteye taşmaz
        isik = Image.fromarray(np.clip(parlak * 2, 0, 255).astype('uint8'))
        for r, g in ((.012, .35), (.045, .55)): a += np.asarray(isik.filter(ImageFilter.GaussianBlur(H * r))).astype(float) * g
        y, x = np.mgrid[0:H, 0:W]; a *= (1 - .22 * np.clip(np.hypot((x / W - .5) * 1.25, (y / H - .5) * .9) - .3, 0, 1) / .4)[..., None]
        a += np.random.default_rng(3).normal(0, .9, (H, W, 1))                                                 # ince kum: koyu geçişler basamaklanmasın
        Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(os.path.join(hedef, 'tezgah.webp'), quality=91, method=6)
        o['tezgah'] = json.load(open(yol('tezgah.json')))
    if os.path.exists(yol('terazi-ayak.png')):
        ham = json.load(open(yol('terazi.json'))); t = o['terazi'] = {'aciklama': 'Hepsi ayni olcekte. Noktalar her resmin kendi sol ust kosesinden, piksel. Kol "orta" noktasindan doner ve ayagin "mil" noktasina oturur; kefenin "tepe" noktasi kolun uclarina gelir ve kefe hep dik durur. Cizim sirasi: ayak, kol, kefe.'}
        for p, noktalar in ham.items():
            im = Image.open(yol(f'terazi-{p}.png')); x0, y0, x1, y1 = im.getchannel('A').point(lambda v: 255 * (v > 6)).getbbox()
            x0, y0, x1, y1 = x0 - 4, y0 - 4, x1 + 4, y1 + 4; im = im.crop((x0, y0, x1, y1)); im.save(os.path.join(hedef, f'terazi-{p}.webp'), quality=86, method=6, alpha_quality=95)
            t[p] = {'dosya': f'terazi-{p}.webp', 'en': im.width, 'boy': im.height, **{k: [round(v[0] - x0, 1), round(v[1] - y0, 1)] if isinstance(v, list) else v for k, v in noktalar.items()}}
    eski = os.path.join(hedef, 'tezgah-olcu.json'); hepsi = json.load(open(eski, encoding='utf8')) if os.path.exists(eski) else {}
    json.dump({**hepsi, **o}, open(eski, 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=1); sys.exit()

import bpy
from mathutils import Vector
ek = sys.argv[sys.argv.index('--') + 1:]; CIKTI = ek[0]; PARCA = ek[1] if len(ek) > 1 else 'hepsi'; TASLAK = 'taslak' in ek
os.makedirs(CIKTI, exist_ok=True)
ACI = math.radians(12); SN, CS = math.sin(ACI), math.cos(ACI); EN, BOY = 16.0, 9.0
X = lambda p: (p - 50) / 100 * EN                                       # ekran yüzdesi -> x
def Z(p, y): return ((.5 - p / 100) * BOY - y * SN) / CS                # y derinliğindeki noktanın, ekranda yüzde p'ye düşen yüksekliği
def P(y, z): return 100 * (.5 - (z * CS + y * SN) / BOY)                # tersi
DY = lambda dp: dp / 100 * BOY / SN                                     # yatay yüzeyde yüzde dp'lik derinlik

def lin(h): return [c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4 for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
def renk(h, metal=0.0, pur=.8, isik=0, kat=1):
    m = bpy.data.materials.new(h); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); r = (*[min(1, c * kat) for c in lin(h)], 1)
    b.inputs['Base Color'].default_value = r; b.inputs['Roughness'].default_value = pur; b.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = .25 if pur < .9 else 0      # kumaş parlamaz
    if isik: b.inputs['Emission Color'].default_value = r; b.inputs['Emission Strength'].default_value = isik; b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    return m
def gecis(duraklar, isik=False, pur=.9):
    """Ekranın yüksekliğine göre renk geçişi: [(yüzde, renk)]. isik=True ise ışıktan etkilenmez (gökyüzü)."""
    m = bpy.data.materials.new('gecis'); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    k = t.nodes.new('ShaderNodeTexCoord'); a = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB')
    t.links.new(k.outputs['Window'], a.inputs[0]); t.links.new(a.outputs['Y'], r.inputs[0]); e = r.color_ramp.elements
    d = sorted((1 - p / 100, h) for p, h in duraklar)
    while len(e) < len(d): e.new(.5)
    for i, (p, h) in enumerate(d): e[i].position = p; e[i].color = (*lin(h), 1)
    b.inputs['Roughness'].default_value = pur
    if isik: b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Strength'].default_value = 1; t.links.new(r.outputs[0], b.inputs['Emission Color'])
    else: t.links.new(r.outputs[0], b.inputs['Base Color'])
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = 0 if isik else .1
    return m
def ag(v, f, mat, kalin=0):
    m = bpy.data.meshes.new('a'); m.from_pydata(v, [], f); m.update(); o = bpy.data.objects.new('a', m); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat)
    if kalin: k = o.modifiers.new('k', 'SOLIDIFY'); k.thickness = kalin; k.offset = 0
    return o
def kutu(x0, x1, y0, y1, z0, z1, mat, pah=0, don=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), rotation=(0, don, 0)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat)
    if pah: b = o.modifiers.new('b', 'BEVEL'); b.width = pah; b.segments = 1
    return o
def silindir(p, q, r, mat, n=8):
    p, q = Vector(p), Vector(q); bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=(q - p).length, location=(p + q) / 2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (q - p).to_track_quat('Z', 'Y'); o.data.materials.append(mat); return o
def torna(x, y, z, profil, mat, n=8, kaydir=.5):
    """Döndürülmüş gövde: profil = [(yarıçap, yükseklik)], aşağıdan yukarı."""
    v = [(x + r * math.cos((i + kaydir) * math.tau / n), y + r * math.sin((i + kaydir) * math.tau / n), z + h) for r, h in profil for i in range(n)]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(profil) - 1) for i in range(n)]
    f += [tuple(reversed(range(n))), tuple(range((len(profil) - 1) * n, len(profil) * n))]; return ag(v, f, mat)
def halka(yer, r, ince, mat, don=(math.pi / 2, 0, 0), n=10, m=5, uzat=1):
    bpy.ops.mesh.primitive_torus_add(location=yer, rotation=don, major_segments=n, minor_segments=m, major_radius=r, minor_radius=ince); o = bpy.context.object; o.scale = (1, uzat, 1); o.data.materials.append(mat); return o
def zincir(p, q, mat, boy=.13, r=.042, ince=.014):
    p, q = Vector(p), Vector(q); d = q - p; n = max(1, round(d.length / boy)); yon = d.to_track_quat('Y', 'Z')
    for i in range(n):
        o = halka(p + d * ((i + .5) / n), r, ince, mat, (0, 0, 0), 8, 4, d.length / n / (2 * r) * 1.12); o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = yon @ Vector((0, 1, 0)).rotation_difference(Vector((0, 1, 0))) @ __import__('mathutils').Quaternion((0, 1, 0), math.pi / 2 * (i % 2) + .5)
def golgesiz(*l):
    for o in l: o.visible_shadow = False

def sahne(ana, dolgu, dunya, saydam, gen, yuk, olcek, hedef=(0, 0, 0), ornek=80, sicak=(1, .80, .56), hava=(.45, .42, .5)):
    s = bpy.context.scene; c = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); s.collection.objects.link(c); s.camera = c; h = Vector(hedef)
    c.location = h + 40 * Vector((0, -CS, SN)); c.rotation_euler = (math.pi / 2 - ACI, 0, 0); c.data.type = 'ORTHO'; c.data.ortho_scale = olcek; c.data.clip_end = 200
    for yon, guc, rn in (((-3, -4, 6), ana, sicak), ((5, -2, 2), dolgu, (.52, .62, 1))):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = guc; l.data.color = rn; l.data.angle = .12; l.rotation_euler = (-Vector(yon)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
    w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*hava, 1); b.inputs[1].default_value = dunya
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 24 if TASLAK else ornek; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.render.threads_mode = 'FIXED'; s.render.threads = 3
    s.view_settings.view_transform = 'Standard'; s.render.film_transparent = saydam; s.render.resolution_x, s.render.resolution_y = gen, yuk
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if saydam else 'RGB'
def bas(ad): s = bpy.context.scene; s.render.filepath = os.path.join(CIKTI, ad + '.png'); bpy.ops.render.render(write_still=True)
def temiz(): bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()

def tezgah():
    R = random.Random(7); temiz()
    kiremit, krem, astar = renk('#8a2a22', kat=.9), renk('#e6d3a6', kat=.55), renk('#2a1712')
    direk, tahta, masa = renk('#6a4326'), renk('#4a2f1f'), renk('#643f26')
    ortu, gumus = renk('#173e36', pur=.95), renk('#c9d0d2', .5, .4)
    # --- gece: arkadaki gökyüzü, uzak çadırlar ve çamlar (ışıktan etkilenmez, çok az zıtlık)
    y = 14.; ag([(X(-5), y, Z(75, y)), (X(105), y, Z(75, y)), (X(105), y, Z(-5, y)), (X(-5), y, Z(-5, y))], [(0, 1, 2, 3)], gecis([(12, '#120b22'), (34, '#221433'), (50, '#3a203c'), (62, '#4d2b3a')], True))
    uzak, uzak2, pencere = renk('#1c1230', isik=1), renk('#150d25', isik=1), renk('#c07f42', isik=.4)
    for px, taban, tepe, gen in ((6.5, 62, 34, 4), (13, 62, 39, 3.6), (29, 62, 36, 4.2), (33.5, 62, 31, 4)):
        for k in range(3): a = taban - 6 - k * (taban - tepe) * .27; ag([(X(px - gen * (1 - k * .26)), 13.5 - k * .01, Z(a, 13.5)), (X(px + gen * (1 - k * .26)), 13.5 - k * .01, Z(a, 13.5)), (X(px), 13.5 - k * .01, Z(a - (taban - tepe) * .42, 13.5))], [(0, 1, 2)], uzak)
    for px, gen, tepe in ((9, 5, 49), (26, 6, 47)):                    # uzak çadırlar
        y = 13; v = [(X(px - gen), y, Z(54.5, y)), (X(px + gen), y, Z(54.5, y)), (X(px), y, Z(tepe, y)), (X(px - gen * .82), y, Z(66, y)), (X(px + gen * .82), y, Z(66, y))]; ag(v, [(0, 1, 2), (3, 4, 1, 0)], uzak2)
        ag([(X(px - .9), y - .1, Z(66, y)), (X(px + .9), y - .1, Z(66, y)), (X(px), y - .1, Z(56, y))], [(0, 1, 2)], pencere)
    # --- arka raflar: sergi basamaklarının arkasında, koyu
    koyu, arka = renk('#3a2620'), renk('#221620'); YR = 7.4; x0, x1 = X(35.2), X(98)
    kutu(x0, X(99), YR + .9, YR + 1, Z(68, YR), Z(5, YR), arka)
    for i in range(9): a = x0 + (x1 - x0) * i / 9; kutu(a - .012, a + .012, YR + .87, YR + .9, Z(68, YR), Z(5, YR), renk('#120b12'))
    kutu(x0 - .12, x0 + .1, YR - .05, YR + .9, Z(66, YR), Z(5, YR), koyu, .02)
    RAF = (Z(22.8, YR), Z(33.6, YR))
    for z in RAF: kutu(x0, x1, YR - .02, YR + .9, z - .09, z, koyu, .015)
    ton = lambda *l: [renk(h) for h in l]
    kumas = ton('#44222e', '#273a4c', '#2c4234', '#4e3c28', '#382c46'); kil = ton('#4a2e22', '#3c3032', '#2c3a42'); kitap = ton('#4a2422', '#26374a', '#31452f', '#5a4628', '#38284a'); uc = renk('#6a5a44')
    def toplar(x, z, n, r=.17):                                         # yatık kumaş topları, üst üste
        for sira in range(n):
            for i in range(n - sira):
                a, b = x + (i + sira / 2) * 2.05 * r, z + r + sira * 1.75 * r; m = R.choice(kumas); silindir((a, YR + .03, b), (a, YR + .8, b), r, m, 9); silindir((a, YR + .0, b), (a, YR + .05, b), r * .34, uc, 7)
    def kup(x, z, b, m): torna(x, YR + .4, z, [(.16 * b, 0), (.3 * b, .24 * b), (.31 * b, .4 * b), (.13 * b, .64 * b), (.12 * b, .72 * b), (.18 * b, .8 * b)], m)
    def kap(x, z, m, r=.2, h=.42): torna(x, YR + .4, z, [(r, 0), (r, h), (r * 1.12, h), (r * 1.12, h + .07), (r * .4, h + .12), (r * .2, h + .2)], m)
    def kitaplar(x, z, n):
        for i in range(n): g = R.uniform(.09, .15); h = R.uniform(.42, .62); kutu(x, x + g, YR + .1, YR + .6, z, z + h, R.choice(kitap), .012); x += g + .015
        kutu(x + .06, x + .17, YR + .1, YR + .6, z, z + .5, R.choice(kitap), .012, -.22)
    def sandik(x, z, g, h): kutu(x, x + g, YR + .08, YR + .8, z, z + h, renk('#4a3020'), .02); kutu(x + g * .42, x + g * .58, YR + .05, YR + .1, z + h * .35, z + h * .7, renk('#6b5a3a'), .01)
    a, b = RAF
    toplar(x0 + .4, a, 3); kup(x0 + 1.75, a, .85, kil[0]); kup(x0 + 2.3, a, .7, kil[2]); kitaplar(x0 + 2.75, a, 5); sandik(x0 + 3.9, a, .75, .42); kap(x0 + 5.5, a, kil[1]); kap(x0 + 5.98, a, kil[0], .17, .3); toplar(x0 + 6.45, a, 3, .165); kitaplar(x0 + 7.6, a, 4); kup(x0 + 8.75, a, .9, kil[0]); kup(x0 + 9.35, a, .75, kil[2])
    kup(x0 + .5, b, .95, kil[2]); kap(x0 + 1.05, b, kil[0]); sandik(x0 + 1.45, b, .8, .45); kitaplar(x0 + 2.5, b, 6); toplar(x0 + 3.85, b, 3); kup(x0 + 5.2, b, .9, kil[0]); kup(x0 + 5.8, b, .75, kil[1]); kitaplar(x0 + 6.3, b, 5); sandik(x0 + 7.4, b, .75, .4); toplar(x0 + 8.5, b, 3)
    # --- asılı baharat ve ot demetleri
    ot, ip = ton('#3c4a2a', '#5a2a20', '#5a4624'), renk('#4a3a28'); YB = 5.2
    kutu(X(1), X(99), YB, YB + .16, Z(12.8, YB), Z(10.8, YB), tahta, .02)
    for px, t, h in ((4.2, 0, .8), (6.4, 1, .62), (51.6, 2, .5), (81.6, 0, .55)):
        zt = Z(12.4, YB); silindir((X(px), YB - .05, zt), (X(px), YB - .05, zt - .18), .014, ip, 4)
        torna(X(px), YB - .05, zt - .18 - h, [(.05, 0), (.17, .16), (.15, h * .55), (.05, h * .86), (.08, h)], ot[t], 7)
    # --- tezgâhın üstü, iki basamaklı sergi
    ARKA = DY(4); zm = Z(66, 0); kutu(X(-4), X(104), 0, ARKA, zm - .3, zm, masa)
    for i in (1, 2, 3): kutu(X(-4), X(104), ARKA * i / 4 - .012, ARKA * i / 4 + .012, zm, zm + .002, renk('#3a2314'))
    s0, s1 = X(36), X(97); ya = DY(.5); za = Z(61, ya); da = DY(6); o = kutu(s0, s1, ya, ya + da + .3, zm, za, ortu, .03); o.data.materials.append(renk('#326a4e', pur=.95)); next(q for q in o.data.polygons if q.normal.y < -.9).material_index = 1                                       # alt basamak
    yr = ya + da; yu = yr - .22; zu = Z(38, yu); du = DY(6); kutu(s0 + .06, s1 - .06, yr, yr + 1.5, za - .1, zu - .1, renk('#14332e', pur=.95))             # arka yüz
    kutu(s0, s1, yu, yu + du, Z(42.5, yu), zu, ortu, .03)                                                                                                # üst basamak
    # --- önden sarkan örtü: ortası dümdüz, iki kenarda birkaç yumuşak kıvrım
    v = []; xs = [X(-3)] + [X(p) for p in (0, .8, 1.6, 2.5, 3.4, 4.3, 5.2, 6.4)]; ys = [0, -.05, -.16, -.20, -.10, -.04, -.10, -.08, 0]; xs += [-x for x in reversed(xs)]; ys += list(reversed(ys))
    for i, x in enumerate(xs): v += [(x, -.03 + ys[i] * .15, zm + .012), (x, -.05 + ys[i] * .55, zm - .5), (x, -.05 + ys[i] * 2.3, Z(106, 0))]
    n = len(xs); ag(v, [(3 * i + k, 3 * i + 3 + k, 3 * i + 4 + k, 3 * i + 1 + k) for i in range(n - 1) for k in (0, 1)], gecis([(66, '#387753'), (80, '#316c4b'), (100, '#275d40')]))
    r, z = .035, zm - .03; adim = .11; i = 0                             # gümüş ip: burulmuş küçük parçalar, altında ince düz tel
    say = int((X(103) - X(-3)) / adim); vv, ff = [], []
    for i in range(say):
        x = X(-3) + i * adim; k = len(vv)
        for a, zz in ((x - .01, z - r), (x + .075, z - r * .2), (x + adim + .01, z + r), (x + .035, z + r * .2)): vv.append((a, -.11, zz))
        vv.append((x + adim / 2, -.15, z)); ff += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
    ag(vv, ff, gumus); kutu(X(-3), X(103), -.1, -.08, zm - .165, zm - .147, renk('#8d979a', .4, .5))
    for yy, zz in ((ya - .012, Z(65.2, ya)), (yu - .012, Z(42.25, yu))): kutu(s0, s1, yy, yy + .02, zz - .01, zz + .01, renk('#78877f', .3, .5))              # basamakların altında tek ince tel
    # --- tente ve direkler
    for px in (1.7, 98.3): kutu(X(px) - .13, X(px) + .13, .12, .38, zm, Z(4, .2), direk, .035); kutu(X(px) - .17, X(px) + .17, .08, .42, zm, zm + .22, tahta, .03)
    n = 16; g = EN * 1.06 / n; yo = -.75; ya_ = 2.2; zo, zg = Z(4.6, yo), Z(-4, ya_)
    for i in range(n):
        a, b = X(-3) + i * g, X(-3) + (i + 1) * g; m = kiremit if i % 2 == 0 else krem; ort = (a + b) / 2; sar = .03 * (i % 2)
        golgesiz(ag([(a, yo, zo), (b, yo, zo), (b, ya_, zg), (a, ya_, zg)], [(0, 1, 2, 3)], m, .03),
                 ag([(a, yo, zo), (b, yo, zo), (b, yo - .05 - sar, Z(10.4, yo)), (b - g * .2, yo - .06 - sar, Z(12, yo)), (ort, yo - .07 - sar, Z(12.7, yo)), (a + g * .2, yo - .06 - sar, Z(12, yo)), (a, yo - .05 - sar, Z(10.4, yo))], [(0, 6, 5, 4, 3, 2, 1)], m, .04))
    golgesiz(kutu(X(-3), X(103), yo - .1, yo - .04, Z(4.9, yo), Z(4.3, yo), renk('#a98a52')))
    # --- fenerler
    cam, cerceve = renk('#ffc46a', isik=1.15), renk('#2b1c16', .3, .5)
    for px, ust, b, guc in ((30, 15.2, 1, 480), (66, 14.2, .92, 560), (92.5, 14.6, .72, 190)):
        x, y, z = X(px), 1.6, Z(ust, 1.6); l = [silindir((x, y, z), (x, y, z + 1), .016, cerceve, 5), torna(x, y, z - .18 * b, [(.3 * b, 0), (.24 * b, .05 * b), (.06 * b, .18 * b)], cerceve, 6), torna(x, y, z - .66 * b, [(.17 * b, 0), (.225 * b, .48 * b)], cam, 6), torna(x, y, z - .74 * b, [(.14 * b, 0), (.23 * b, .03 * b), (.23 * b, .08 * b)], cerceve, 6)]
        for i in range(6): t = (i + .5) * math.tau / 6; l.append(silindir((x + .175 * b * math.cos(t), y + .175 * b * math.sin(t), z - .66 * b), (x + .235 * b * math.cos(t), y + .235 * b * math.sin(t), z - .17 * b), .02 * b, cerceve, 4))
        golgesiz(*l); p = bpy.data.objects.new('f', bpy.data.lights.new('f', 'POINT')); p.location = (x, y - .4, z - .4 * b); p.data.energy = guc; p.data.color = (1, .66, .32); p.data.shadow_soft_size = .3; p.visible_camera = False; bpy.context.scene.collection.objects.link(p)
    sahne(.85, .4, .13, False, *((960, 540) if TASLAK else (2560, 1440)), EN, ornek=80); bas('tezgah')
    f = lambda q: round(q, 2)
    json.dump({'dosya': 'tezgah.webp', 'en': 2560, 'boy': 1440, 'kamera': 'ortografik, tam karsidan, 12 derece asagi', 'birim_piksel': 160, 'yuzdeler': 'y: resmin yuksekliginin yuzdesi, x: genisliginin yuzdesi',
        'sergi_x': [36, 97], 'ust_basamak': {'ust_yuzey': [f(P(yu + du, zu)), f(P(yu, zu))], 'ust_yuzey_orta': f(P(yu + du / 2, zu)), 'on_yuz': [f(P(yu, zu)), 42.5]},
        'alt_basamak': {'ust_yuzey': [f(P(yr, za)), f(P(ya, za))], 'ust_yuzey_orta': f(P(ya + da / 2, za)), 'on_yuz': [f(P(ya, za)), f(P(ya, zm))]}, 'arka_yuz': [42.5, f(P(yr, za))],
        'tezgah_ustu': {'arka_kenar': f(P(ARKA, zm)), 'on_kenar': f(P(0, zm))}, 'satici_x': [5, 33], 'ortu': {'baslangic': f(P(0, zm)), 'bordur_alti': f(P(-.1, zm - .165))}, 'tente_alt': f(P(yo - .07, Z(12.7, yo))), 'fener_x': [30, 66, 92.5]}, open(os.path.join(CIKTI, 'tezgah.json'), 'w'), indent=1)

def terazi():
    """1 birim = 100 piksel. Kol 9 birim; ayak yaklaşık 4,1 birim yüksek. Her parça ayrı çizilir, kamera ve ışık aynıdır."""
    G, Y = 1100, 520; olc = {}; pirinc = lambda: (renk('#c2a04a', .35, .4), renk('#7d6330', .35, .5), renk('#ecd183', .35, .35))
    def pik(p, h): d = Vector(p) - Vector(h); return [G / 2 + d.x * 100, Y / 2 - (d.z * CS + d.y * SN) * 100]
    def ciz(ad, h, noktalar, **ek2):
        sahne(2.9, .8, .38, True, G, Y, G / 100, h, 96, (1, .86, .66), (.5, .45, .4)); bas('terazi-' + ad); olc[ad] = {**{k: pik(v, h) for k, v in noktalar.items()}, **ek2}
    M = 3.35
    temiz(); orta, koyu, acik = pirinc()                                # ayak: taban, direk, çatal, tepe
    torna(0, 0, 0, [(1.25, 0), (1.25, .1), (1.05, .2), (.5, .3), (.3, .42)], orta, 10); torna(0, 0, -.07, [(1.33, 0), (1.33, .07), (1.25, .1)], koyu, 10)
    torna(0, 0, .42, [(.22, 0), (.26, .07), (.15, .15), (.11, .6), (.11, 1.2)], orta); torna(0, 0, 1.55, [(.12, 0), (.21, .08), (.21, .16), (.12, .24)], acik)
    torna(0, 0, 1.75, [(.11, 0), (.085, 1.15)], orta); torna(0, 0, 2.85, [(.09, 0), (.18, .08), (.13, .18)], acik)
    kutu(-.13, .13, -.06, .06, 2.98, M + .3, orta, .03); torna(0, 0, M + .28, [(.08, 0), (.17, .06), (.17, .12), (.06, .2), (.13, .3), (.1, .4), (.015, .55)], acik)
    silindir((0, -.2, M), (0, .1, M), .05, koyu)
    ciz('ayak', (0, 0, 2), {'mil': (0, -.12, M), 'taban_orta': (0, 0, -.07)})
    temiz(); orta, koyu, acik = pirinc(); U = 4.5 - .13                 # kol: ortası kalın, uçlara incelen düz kol
    prof = [(-4.29, .045), (-3.9, .055), (-1.2, .1), (-.3, .15), (0, .17), (.3, .15), (1.2, .1), (3.9, .055), (4.29, .045)]; v, f = [], []
    for x, h in prof: v += [(x, -.05, -h), (x, -.075, 0), (x, -.05, h), (x, .05, h), (x, .05, -h)]
    for i in range(len(prof) - 1): f += [(5 * i + k, 5 * i + 5 + k, 5 * i + 5 + (k + 1) % 5, 5 * i + (k + 1) % 5) for k in range(5)]
    f += [(0, 1, 2, 3, 4), tuple(5 * (len(prof) - 1) + k for k in (4, 3, 2, 1, 0))]; ag(v, f, orta)
    silindir((0, -.16, 0), (0, .06, 0), .24, acik, 8); silindir((0, -.2, 0), (0, -.14, 0), .12, koyu, 8)
    for s in (-1, 1):
        halka((s * U, 0, 0), .1, .032, acik); torna(s * 4.0, 0, 0, [(.0, -.09), (.09, 0), (.0, .09)], acik, 6)
        for x in (1.2, 2.6): kutu(s * x - .04, s * x + .04, -.09, .06, -.13 + x * .012, .13 - x * .012, acik, .012)
    ciz('kol', (0, 0, 0), {'orta': (0, -.12, 0), 'sol_uc': (-U, 0, -.09), 'sag_uc': (U, 0, -.09)})
    temiz(); orta, koyu, acik = pirinc(); L = 2.42; r = 1.72             # kefe: geniş, sığ tabak; zincirler solda, sağda ve arkada
    n = 14; hal = [(.55, -.30), (1.25, -.22), (r, 0), (r + .06, .015), (r + .06, .05), (r - .03, .05), (1.2, -.15), (.5, -.22)]
    v = [(R_ * math.cos((i + .5) * math.tau / n), R_ * math.sin((i + .5) * math.tau / n), -L + h) for R_, h in hal for i in range(n)]
    f = [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(len(hal) - 1) for i in range(n)]; o = ag(v, f + [tuple(reversed(range(n))), tuple(range(7 * n, 8 * n))], orta); o.data.materials.append(koyu); o.data.materials.append(acik)
    for i, q in enumerate(o.data.polygons):
        if i // n in (0, 1) or i == len(o.data.polygons) - 2: q.material_index = 1
        if i // n in (2, 3, 4): q.material_index = 2
    halka((0, 0, -.09), .09, .028, acik); torna(0, 0, -.33, [(.05, 0), (.11, .05), (.1, .1), (.04, .16)], acik, 7)
    for a in (187, 353, 90): t = math.radians(a); u = (r * math.cos(t), r * math.sin(t), -L + .1); zincir((.06 * math.cos(t), .06 * math.sin(t), -.3), u, acik if a != 90 else koyu, .15, .045, .016); halka((u[0], u[1], -L + .05), .06, .022, acik, n=8)
    ciz('kefe', (0, 0, -1.4), {'tepe': (0, 0, 0), 'zemin_orta': (0, 0, -L - .2), 'kenar_sol': (-r, 0, -L + .04), 'kenar_sag': (r, 0, -L + .04), 'zemin_on': (0, -1.2, -L - .15), 'zemin_arka': (0, 1.2, -L - .15)}, zemin_yaricap_x=120)
    json.dump(olc, open(os.path.join(CIKTI, 'terazi.json'), 'w'), indent=1)

if PARCA in ('tezgah', 'hepsi'): tezgah()
if PARCA in ('terazi', 'hepsi'): terazi()
