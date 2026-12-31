"""Çubuktaki eşya resimleri (masa/cubuk/b-*.webp): açık harita ve pazar tezgâhı. Düz yüzeyli, az parçalı; çanta, mum ve zarla aynı dil.
   python araclar/agir.py blender araclar/cubuk_esya_blender.py -- CIKTI_KLASORU
   Çıkan PNG'ler Pillow ile 256 px webp'ye çevrilir (b-harita, b-tezgah)."""
import bpy, math, sys, os
from mathutils import Vector
CIKTI = sys.argv[sys.argv.index('--') + 1]

def temiz():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
def renk(hex_, metal=0.0, pur=.8):
    m = bpy.data.materials.new(hex_); m.use_nodes = True
    r = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]; r = [c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4 for c in r]
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*r, 1); b.inputs['Roughness'].default_value = pur; b.inputs['Metallic'].default_value = metal
    return m
def ag(ad, v, f, mat, kalin=0):
    m = bpy.data.meshes.new(ad); m.from_pydata(v, [], f); m.update(); o = bpy.data.objects.new(ad, m); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    if kalin: k = o.modifiers.new('k', 'SOLIDIFY'); k.thickness = kalin; k.offset = 0
    return o
def kutu(x, y, z, a, b, c, mat, don=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=don); o = bpy.context.object; o.scale = (a, b, c); o.data.materials.append(mat); return o
def silindir(p, q, r, mat, n=8):
    p, q = Vector(p), Vector(q); bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=(q - p).length, location=(p + q) / 2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (q - p).to_track_quat('Z', 'Y'); o.data.materials.append(mat); return o
def top(x, y, z, r, mat, n=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=n, radius=r, location=(x, y, z)); o = bpy.context.object; o.data.materials.append(mat); return o

def harita():
    kagit, kagit2, murekkep, kirmizi, su, yesil = renk('#d9bd86'), renk('#b98f55'), renk('#4a2d17'), renk('#c22a22'), renk('#5f93a0'), renk('#6f8a4a')
    # kâğıt: hafif dalgalı şerit, iki ucu rulo; x boyunca açılır
    N, W, H = 6, 2.5, 1.0
    def z(x): return .10 * math.sin(x * 2.1 + .5)
    v = []; xs = [-W / 2 + W * i / N for i in range(N + 1)]
    for x in xs: v += [(x, -H, z(x)), (x, H, z(x))]
    ag('kagit', v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)], kagit, .035)
    for s in (-1, 1):
        x = s * (W / 2 + .1); zz = z(s * W / 2) + .1
        silindir((x, -H * 1.02, zz), (x, H * 1.02, zz), .2, kagit2, 8)
        for y in (-1, 1): silindir((x, y * H * 1.02, zz), (x, y * (H * 1.02 + .02), zz), .13, murekkep, 8)
    def yassi(noktalar, mat, h=.05):                                   # kâğıdın üstüne yatan düz parça
        ag('p', [(x, y, z(x) + h) for x, y in noktalar], [tuple(range(len(noktalar)))], mat, .02)
    yassi([(-1.2, .98), (-.1, .98), (-.3, .62), (-.62, .5), (-.8, .2), (-1.2, .1)], su)
    for x, y, b in ((.28, .5, .3), (.62, .62, .36), (.92, .42, .27)):  # dağlar
        yassi([(x - b * .75, y - b * .7), (x + b * .75, y - b * .7), (x, y + b * .75)], murekkep); yassi([(x - b * .28, y + b * .2), (x + b * .28, y + b * .2), (x, y + b * .75)], renk('#efe3c4'), .07)
    for x, y in ((-.95, -.28), (-.68, -.42), (-.98, -.58)): yassi([(x + .15 * math.cos(a * math.pi / 3), y + .15 * math.sin(a * math.pi / 3)) for a in range(6)], yesil)
    for x, y in ((-.42, -.72), (-.2, -.5), (.06, -.38), (.32, -.36), (.55, -.45)): yassi([(x - .075, y - .05), (x + .075, y - .02), (x + .075, y + .05), (x - .075, y + .02)], murekkep)
    for a in (1, -1):                                                  # kırmızı çarpı: varılacak yer
        dx, dy, k = .2, .2 * a, .06; nx, ny = -dy / .283 * k, dx / .283 * k; cx, cy = .9, -.55
        yassi([(cx - dx - nx, cy - dy - ny), (cx + dx - nx, cy + dy - ny), (cx + dx + nx, cy + dy + ny), (cx - dx + nx, cy - dy + ny)], kirmizi, .08 if a > 0 else .1)
    return (0, 0, .05), (1.1, -3.4, 5.6), 3.25

def tezgah():
    tahta, koyu, kirmizi, krem, altin, elma, yesil, mavi = renk('#8a5730'), renk('#5b3519'), renk('#a3211c'), renk('#e6d3a6'), renk('#e0a63a', .35, .4), renk('#c8402c'), renk('#7d9a45'), renk('#3f6f8a')
    kutu(0, 0, .5, 2.3, .95, .9, tahta)
    for x in (-.77, 0, .77): kutu(x, -.49, .48, .05, .04, .86, koyu)
    kutu(0, -.06, 1.0, 2.55, 1.2, .12, koyu)
    for x in (-1.12, 1.12):
        for y, h in ((-.5, 2.35), (.45, 2.75)): silindir((x, y, 0), (x, y, h), .065, koyu, 6)
    n = 6; g = 2.75 / n                                                # çizgili tente, öne eğik; önünde sarkan dilimler
    for i in range(n):
        a, b = -1.375 + i * g, -1.375 + (i + 1) * g; m = kirmizi if i % 2 == 0 else krem
        ag('t', [(a, -.85, 2.2), (b, -.85, 2.2), (b, .6, 2.85), (a, .6, 2.85)], [(0, 1, 2, 3)], m, .05)
        ag('s', [(a, -.86, 2.22), (b, -.86, 2.22), (b, -.88, 1.98), ((a + b) / 2, -.88, 1.84), (a, -.88, 1.98)], [(0, 4, 3, 2, 1)], m, .04)
    for x, y, zz in ((-.85, -.3, 1.2), (-.6, -.34, 1.2), (-.73, -.1, 1.2), (-.73, -.25, 1.4)): top(x, y, zz, .155, elma)
    for i, (x, y) in enumerate(((.02, -.36), (.3, -.32))):
        for k in range(3 if i else 5): silindir((x, y, 1.08 + k * .075), (x, y, 1.14 + k * .075), .15, altin, 9)
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=.2, radius2=.09, depth=.32, location=(.82, -.22, 1.22)); bpy.context.object.data.materials.append(mavi)
    silindir((.82, -.22, 1.38), (.82, -.22, 1.52), .07, krem, 7)
    return (0, 0, 1.42), (2.6, -6.6, 3.5), 3.5

for ad, yap in (('b-harita', harita), ('b-tezgah', tezgah)):
    temiz(); hedef, kam, olcek = yap(); hedef = Vector(hedef)
    s = bpy.context.scene; c = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); s.collection.objects.link(c); s.camera = c
    c.location = hedef + Vector(kam); c.rotation_euler = (hedef - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.type = 'ORTHO'; c.data.ortho_scale = olcek
    for yon, guc, rn in (((-3, -4, 6), 3.6, (1, .86, .66)), ((5, -2, 2), 1.1, (.62, .72, 1))):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = guc; l.data.color = rn; l.data.angle = .02; l.rotation_euler = (-Vector(yon)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
    w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .45, .4, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.device = 'CPU'; s.cycles.use_denoising = False
    s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 512
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = os.path.join(CIKTI, ad + '.png'); bpy.ops.render.render(write_still=True)
