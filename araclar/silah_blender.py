# -*- coding: utf-8 -*-
"""Savaş karakterlerinin silah ve eşya takımı: hepsi burada sıfırdan modellenir (hazır parça, doku resmi yok).
Biçim ve renk kaynağı kullanıcının kendi karakter kâğıtları: gorseller/3d karakterler/*.jpg

  python araclar/agir.py blender araclar/silah_blender.py                (üretir, doğrular, önizleme çizer)
  python araclar/agir.py blender araclar/silah_blender.py -- uret        (yalnızca üretir ve doğrular)
  python araclar/agir.py blender araclar/silah_blender.py -- onizle      (var olan .glb'yi çizer)

Sözleşme (glTF ekseni, Y yukarı; karakter 1 birim boyunda): 0 noktası elin kavradığı yer, silahın ucu +Y,
yassı yüz ±Z, keskin ağız ±X (balta +X). Kalkanın dışı +Z. Yayın kirişi -Z. Arbalet +Z'ye atar. Kitap +Y'ye açık.
Bu dosyada bütün noktalar glTF ekseninde yazılır; Blender eksenine yalnızca en sonda (bitir) çevrilir."""
import base64, json, math, pathlib, struct, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

KOK = pathlib.Path(__file__).resolve().parents[1]
CIK, ONIZ = KOK / 'masa' / 'savas', KOK / '3d' / 'karakter-yeni' / 'silah'
MALZEME = ('mat', 'metal', 'isik')
EN_COK_KB = 400

# ---------- renkler (kâğıtlardan) ----------
AGIZ, CELIK, CELIK2, OLUK = '#E3E9EE', '#AEB7BF', '#8D979F', '#666F77'          # ağız, açık yüz, koyu yüz, oluk
DEMIR, DEMIR2, KARA = '#7C848B', '#5E666D', '#474C53'
ALTIN, ALTIN2, ALTIN3 = '#F3C64F', '#D79E33', '#A06F1F'
KIZIL, KIZIL2, DERI, DERI2, DERI3 = '#8E4028', '#6A2C1C', '#74492F', '#573422', '#3C2418'
BEZ, BEZ2, AL = '#CBB78F', '#A58F68', '#A32E28'
TAHTA, TAHTA2, TAHTA3 = '#8F6340', '#75502F', '#5A3B24'
DAL, DAL2, DAL3 = '#6B4A34', '#543726', '#3E281B'
KAGIT, KAGIT2 = '#E6D3A6', '#BFA675'

def dogrusal(h):
    """'#RRGGBB' -> doğrusal renk (glTF köşe rengi doğrusaldır)."""
    return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))

YON = [Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))       # gölge ışınlarının yönleri (hep aynı)
       for z, a in ((1 - (2 * i + 1) / 72, i * 2.399963) for i in range(72))]

# ---------- biçim yardımcıları: hepsi (noktalar, yüzler, etiketler) verir; etiket = (dilim, kenar) ----------
def ort(a, b, t): return a + (b - a) * t

def dizi(halkalar, kapak=(True, True), kapali=True):
    """Halkaları birbirine örer. Halka tek nokta olabilir (uç). kapali=False: halka açık şerittir."""
    v, f, et, no = [], [], [], []
    for h in halkalar: no.append(list(range(len(v), len(v) + len(h)))); v += [Vector(p) for p in h]
    for i, (a, b) in enumerate(zip(no, no[1:])):
        n = max(len(a), len(b))
        for j in range(n if kapali else n - 1):
            k = (j + 1) % n; q = [a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]
            q = [x for s, x in enumerate(q) if x not in q[:s]]
            if len(q) > 2: f.append(q); et.append((i, j))
    for var, h, e in ((kapak[0], no[0], -1), (kapak[1], no[-1], -2)):
        if var and len(h) > 2: f.append(h[::-1] if e == -1 else h); et.append((e, 0))
    return v, f, et

def boru(yol, r, n=6, faz=0., basik=(1, 1), kapak=(True, True)):
    """Yol boyunca n kenarlı boru. r: tek sayı ya da nokta başına liste. basik: (u, v) ezme oranı ya da listesi."""
    y = [Vector(p) for p in yol]; m = len(y); r = r if isinstance(r, (list, tuple)) else [r] * m; H = []; u = None
    for i, p in enumerate(y):
        t = (y[min(i + 1, m - 1)] - y[max(i - 1, 0)]).normalized()
        if u is None: u = Vector((1, 0, 0)) if abs(t.x) < .9 else Vector((0, 1, 0))
        u = (u - t * u.dot(t)).normalized(); w = t.cross(u); bx, bz = basik[i] if isinstance(basik, list) else basik
        H.append([p] if r[i] <= 0 else [p + u * (math.cos(a) * r[i] * bx) + w * (math.sin(a) * r[i] * bz) for a in (faz + math.tau * j / n for j in range(n))])
    return dizi(H, kapak)

def egri(yol, r, k=2):
    """Kaba yolu (ve yarıçaplarını) Catmull-Rom ile k kat noktalı, yumuşak eğriye çevirir."""
    P = [Vector((*p, q)) for p, q in zip(yol, r)]; c = []
    for i in range(len(P) - 1):
        a, b, e, f = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k): u = j / k; c.append(.5 * (2 * b + (e - a) * u + (2 * a - 5 * b + 4 * e - f) * u * u + (3 * b - a - 3 * e + f) * u ** 3))
    c.append(P[-1]); return [q[:3] for q in c], [max(0., q[3]) for q in c]

def torna(profil, n=8, yer=(0, 0, 0), eksen=(0, 1, 0), faz=0., kapak=(True, True), basik=1.):
    """(yarıçap, yükseklik) çizgisini eksen çevresinde döndürür."""
    M = Matrix.Translation(yer) @ Vector((0, 1, 0)).rotation_difference(Vector(eksen)).to_matrix().to_4x4()
    return dizi([[M @ Vector((0, y, 0))] if r <= 0 else [M @ Vector((r * math.cos(a), y, -r * math.sin(a) * basik)) for a in (faz + math.tau * j / n for j in range(n))]
                 for r, y in profil], kapak)

def levha(cevre, z0, z1):
    """Düz çevreyi (x, y) kalınlaştırır."""
    return dizi([[(x, y, z0) for x, y in cevre], [(x, y, z1) for x, y in cevre]])

def kutu(a, b):
    (x0, y0, z0), (x1, y1, z1) = a, b
    return dizi([[(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)] for y in (y0, y1)])

def cevir(g, M): return [M @ p for p in g[0]], g[1], g[2]
def ayna(g, ek): return [Vector((-p.x if ek == 'x' else p.x, p.y, -p.z if ek == 'z' else p.z)) for p in g[0]], [q[::-1] for q in g[1]], g[2]

def namlu(ist):
    """Yassı bıçak (yüzü ±Z, ağzı ±X). Durak: (y, sol, sağ, yarı kalınlık, oluk yarı eni, oluk derinliği[, orta[, sol çentik, sağ çentik]])."""
    H = []
    for y, a, b, t, o, d, *ek in ist:
        m = ek[0] if ek and ek[0] is not None else (a + b) / 2; ca, cb = ek[1:3] if len(ek) > 2 else (0, 0)
        if b - a < 1e-4: H.append([(m, y, 0)]); continue
        e = (b - a) * .2; on = [(a + e, t), (m - o, t), (m, t - d), (m + o, t), (b - e, t)]
        H.append([(a + ca, y, 0)] + [(x, y, z) for x, z in on] + [(b - cb, y, 0)] + [(x, y, -z) for x, z in on[::-1]])
    return dizi(H)

def namlu_boya(agiz=AGIZ, acik=CELIK, koyu=CELIK2, oluk=OLUK, oluk2=None, agiz2=None):
    """El boyası gibi: bıçağın bir yarısı açık, öteki yarısı koyu; ağız en açık, oluk en koyu."""
    s = [agiz, acik, oluk, oluk2 or oluk, koyu, agiz2 or agiz]; s = s + s[::-1]
    return lambda e: s[e[1]] if e[0] >= 0 else koyu

def siper(ist):
    """Kabza siperi: X boyunca, önü sırtlı. Durak: (x, y, yarı yükseklik, yarı derinlik)."""
    return dizi([[(x, y + h, d * .5), (x, y, d), (x, y - h, d * .5), (x, y - h, -d * .5), (x, y, -d), (x, y + h, -d * .5)] for x, y, h, d in ist])

def alti(ust, orta, alt): return lambda e: (ust, alt, alt, alt, ust, orta)[e[1]] if e[0] >= 0 else orta

def sirali(*r): return lambda e: r[e[1] % len(r)] if e[0] >= 0 else r[-1]                      # kenara göre (tahta damarı)
def dilimli(*r): return lambda e: r[e[0] % len(r)] if e[0] >= 0 else r[-1]                     # dilime göre (sargı)

# ---------- silah ----------
class Silah:
    def __init__(s, ad):
        s.ad, s.b, s.renk, s.adet = ad, bmesh.new(), [], 0
        s.P = s.b.faces.layers.int.new('p'); s.R, s.T = s.b.faces.layers.int.new('r'), s.b.verts.layers.float.new('t'); s.G = s.b.verts.layers.float.new('g'); s.A = s.b.verts.layers.float.new('a')

    def no(s, c):
        if c not in s.renk: s.renk.append(c)
        return s.renk.index(c)

    def ekle(s, g, renk, mz='mat', pah=0., kenar=1.45, yum=38, ton=None, yon=None, gur=.05, gol=1.):
        """Parçayı silaha katar. renk: '#..' ya da etiketten renk veren işlev. pah: kenar kırma payı (yeni kenar yüzü 'kenar' kat açık boyanır).
        yum: bu açıdan yumuşak kenarlar düz gölgelenir. ton: noktadan parlaklık. yon: açık yüzeyin baktığı yön ('sarim': yazıldığı gibi). gur: boya dalgası. gol: köşe gölgesinin gücü."""
        v, f, et = g; b = bmesh.new(); R = b.faces.layers.int.new('r'); kv = [b.verts.new(p) for p in v]
        for q, e in zip(f, et):
            try: y = b.faces.new([kv[i] for i in q])
            except ValueError: continue
            y[R] = s.no(dogrusal(renk(e) if callable(renk) else renk))
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=2e-5)
        for x in [x for x in b.verts if not x.link_faces]: b.verts.remove(x)
        b.normal_update()
        if yon == 'sarim': pass                                                                          # yüzler yazıldığı sırayla doğru
        elif yon:
            for y in b.faces:
                if y.normal.dot(Vector(yon)) < 0: y.normal_flip()
        else:
            bmesh.ops.recalc_face_normals(b, faces=b.faces); o = sum((x.co for x in b.verts), Vector()) / len(b.verts)
            if any(len(e.link_faces) == 1 for e in b.edges) and sum(y.normal.dot(y.calc_center_median() - o) * y.calc_area() for y in b.faces) < 0: bmesh.ops.reverse_faces(b, faces=b.faces)     # ucu açık boru içe dönmesin
        if pah:
            kk = [e for e in b.edges if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0) > .5]
            for y in bmesh.ops.bevel(b, geom=kk, offset=pah, segments=1, profile=.5, affect='EDGES', clamp_overlap=True)['faces']:
                y[R] = s.no(tuple(min(1., c * kenar + .012) for c in s.renk[y[R]]))
        b.normal_update(); es = {}
        for x in b.verts:
            y = es[x] = s.b.verts.new(x.co); y[s.T] = ton(x.co) if ton else 1.; y[s.G] = gur; y[s.A] = gol
        for y in b.faces:
            z = s.b.faces.new([es[x] for x in y.verts]); z[s.R], z[s.P] = y[R], s.adet; z.material_index = MALZEME.index(mz); z.smooth = True
        for e in b.edges:
            if len(e.link_faces) < 2 or e.calc_face_angle(9) > math.radians(yum): s.b.edges.get([es[x] for x in e.verts]).smooth = False
        b.free(); s.adet += 1; return s

    def bitir(s, mz):
        """Köşe gölgesini hesaplar, renkleri köşelere yazar, Blender eksenine çevirip nesneyi kurar."""
        b = s.b; b.normal_update(); b.verts.ensure_lookup_table(); agac = BVHTree.FromBMesh(b); uzak, isil = .055, {}
        for x in b.verts:
            n, w, t = x.normal, 0., 0.
            for d in YON:
                c = d.dot(n)
                if c <= .08: continue
                h = agac.ray_cast(x.co + n * .0012, d, uzak); t += c
                if h[0]: w += c * (1 - h[3] / uzak)
            golge = 1 - .62 * x[s.A] * min(1., 1.25 * w / max(t, 1e-6))
            isil[x] = golge * x[s.T] * (1 + x[s.G] * noise.noise(x.co * 55 + Vector((3.1, 1.7, 9.2))))
        def gomulu(y):                                                                                    # başka parçanın içinde kalan, hiçbir yerden görünmeyen yüz
            o, n = y.calc_center_median(), y.normal; k = [q.co for q in y.verts]
            return all(agac.ray_cast(p + n * .0004, d, 3)[0] for p in [o] + [q.lerp(o, .06) for q in k] + [q.lerp(r, .5).lerp(o, .06) for q, r in zip(k, k[1:] + k[:1])] for d in YON if d.dot(n) > .05)
        bmesh.ops.delete(b, geom=[y for y in b.faces if gomulu(y)], context='FACES'); assert {y[s.P] for y in b.faces} == set(range(s.adet)), s.ad + ': gorunmeyen parca var'
        me = bpy.data.meshes.new(s.ad); renk = [[min(1., c * isil[k.vert]) for c in s.renk[y[s.R]]] + [1.] for y in b.faces for k in y.loops]
        b.to_mesh(me); b.free()
        for ad in ('p', 'r', 't', 'g', 'a'): me.attributes.remove(me.attributes[ad])
        ca = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
        for i, c in enumerate(renk): ca.data[i].color = c
        me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
        me.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); me.update()
        kul = sorted({p.material_index for p in me.polygons}); esl = {k: i for i, k in enumerate(kul)}; ix = [esl[p.material_index] for p in me.polygons]
        for k in kul: me.materials.append(mz[MALZEME[k]])
        for p, i in zip(me.polygons, ix): p.material_index = i
        o = bpy.data.objects.new(s.ad, me); bpy.context.collection.objects.link(o); return o

    # sık kullanılan parçalar
    def sap(s, y0, y1, r, r1=KIZIL, r2=KIZIL2, n=7, sar=8, x=0., egim=.35):
        """Deri sargılı kabza: eğik halkalar burgulu sargı gibi görünür."""
        H = [[(x + r * k * math.cos(a), ort(y0, y1, i / sar) + math.sin(a) * r * egim * (0 < i < sar), -r * k * math.sin(a)) for a in (math.tau * j / n for j in range(n))]
             for i in range(sar + 1) for k in ((1.1, .93)[i % 2],)]
        return s.ekle(dizi(H, (False, False)), dilimli(r1, r2), yum=60)

    def bilezik(s, y, r, h, renk=DEMIR, mz='metal', n=7, x=0., z=0.):
        return s.ekle(torna([(r * .72, y - h / 2), (r, y - h * .12), (r * .96, y + h * .3), (r * .70, y + h / 2)][:4 if h > .011 else 3], n, (x, 0, z), kapak=(False, False)), renk, mz, yum=80)

    def civi(s, p, yon, r=.0045, h=.0035, renk=AGIZ, n=5): return s.ekle(torna([(r, 0), (0, h)], n, p, yon, kapak=(False, False)), renk, 'metal', yum=80, yon=yon)

    def gunes(s, p, yz, r, r2, ic, kab, n=8, cap=.0, don=.10, r_al=(ALTIN, ALTIN2), taban=lambda x, y: 0.):
        """Kâğıttaki güneş: uzun-kısa ışınlar (ortası sırtlı) ve kubbe. yz: +1 / -1 baktığı yön."""
        px, py, pz = p; v, f, et = [(px, py, pz + yz * kab)], [], []
        for k in range(2 * n):
            for a, q in ((math.tau * (k - .5) / (2 * n), ic), (math.tau * k / (2 * n) + don, r2 if k % 2 else r)):
                x, y = px + q * math.sin(a), py + q * math.cos(a); v.append((x, y, pz + yz * (.0012 + taban(x, y) + (kab * .35 if q == ic else 0))))
        m = 4 * n
        for k in range(m): f.append([0, 1 + k, 1 + (k + 1) % m]); et.append((0, k))
        s.ekle(([Vector(q) for q in v], f, et), lambda e: r_al[e[1] % 2], 'metal', yum=5, yon=(0, 0, yz))
        if cap: s.ekle(torna([(cap, 0), (cap * .96, cap * .22), (cap * .74, cap * .26), (cap * .62, cap * .5), (0, cap * .72)], 12 if cap > .03 else 8, (px, py, pz + yz * kab * .45), (0, 0, yz), kapak=(False, False)),
                       dilimli(ALTIN2, ALTIN3, ALTIN, ALTIN), 'metal', yum=32)
        return s

# ---------- takım ----------
def kilic():
    s = Silah('kilic'); g = .026
    s.ekle(namlu([(.056, -g, g, .0072, .0085, .0040), (.156, -g * .97, g * .97, .0070, .0080, .0040), (.166, -g * .96, g * .96, .0070, .0080, .0040, None, .0075, 0), (.176, -g * .95, g * .95, .0070, .0078, .0040),
                  (.296, -g * .9, g * .9, .0066, .0068, .0036), (.306, -g * .89, g * .89, .0066, .0066, .0034, None, 0, .0075), (.316, -g * .88, g * .88, .0065, .0062, .0030),
                  (.395, -g * .82, g * .82, .0060, .0012, .0), (.452, -g * .66, g * .66, .0050, .0008, .0), (.497, 0, 0, 0, 0, 0)]),
           namlu_boya(), 'metal', yum=8, ton=lambda p: ort(.86, 1.12, (p.y - .05) / .45))
    s.ekle(siper([(-.090, .080, .0110, .0080), (-.060, .068, .0085, .0088), (-.022, .058, .0095, .0110), (0, .056, .0165, .0138), (.022, .058, .0095, .0110), (.060, .068, .0085, .0088), (.090, .080, .0110, .0080)]),
           alti(CELIK, DEMIR, DEMIR2), 'metal', yum=24)
    s.sap(-.078, .044, .0122).bilezik(-.017, .0162, .012, CELIK)
    s.ekle(torna([(.0118, -.076), (.0130, -.084), (.0190, -.099), (.0160, -.110)], 8, faz=math.pi / 8), dilimli(CELIK2, CELIK, AGIZ, CELIK), 'metal', yum=15)
    return s

def kilic_kutsal():
    s = Silah('kilic_kutsal'); g = .0235
    s.ekle(namlu([(.058, -g, g, .0074, .0075, .0036), (.330, -g * .88, g * .88, .0068, .0055, .0032), (.410, -g * .8, g * .8, .0062, .0010, 0), (.470, -g * .62, g * .62, .0050, .0008, 0), (.518, 0, 0, 0, 0, 0)]),
           namlu_boya('#FFFFFF', '#DCE4EC', '#B9C4CF', ALTIN2, ALTIN), 'metal', yum=16, ton=lambda p: ort(.9, 1.1, (p.y - .05) / .45))
    kol = [(.0, .056, .0140, .0130), (.026, .058, .0100, .0110), (.056, .067, .0085, .0092), (.080, .083, .0085, .0084), (.094, .102, .0125, .0078)]
    s.ekle(siper([(-x, y, h, d) for x, y, h, d in kol[:0:-1]] + kol), alti(ALTIN, ALTIN2, ALTIN3), 'metal', yum=24)
    for yz in (1, -1): s.gunes((0, .060, yz * .0105), yz, .058, .041, .0250, .0080, 6, .0215)
    s.sap(-.074, .044, .0118, DERI, DERI2).bilezik(-.015, .0156, .012, ALTIN2)
    s.ekle(torna([(.0140, -.068), (.0162, -.076), (.0100, -.084), (.0175, -.092), (.0205, -.103), (.0165, -.114), (.006, -.120), (0, -.124)], 8), dilimli(ALTIN2, ALTIN3, ALTIN2, ALTIN, ALTIN, ALTIN2, ALTIN), 'metal', yum=60)
    return s

def buyuk_kilic():
    s = Silah('buyuk_kilic'); g = .0375
    s.ekle(namlu([(.088, -.024, .024, .0100, .0085, .0040), (.148, -.024, .024, .0100, .0085, .0040), (.166, -.060, .060, .0085, .0090, .0040), (.182, -.034, .034, .0092, .0105, .0045), (.200, -g, g, .0090, .0110, .0048),
                  (.300, -g * .98, g * .98, .0086, .0105, .0046), (.312, -g * .97, g * .97, .0086, .0104, .0046, None, 0, .010), (.326, -g * .97, g * .97, .0085, .0104, .0046),
                  (.470, -g * .92, g * .92, .0078, .0080, .0036), (.535, -g * .88, g * .88, .0072, .0012, 0), (.595, -g * .68, g * .68, .0058, .0010, 0), (.642, 0, 0, 0, 0, 0)]),
           namlu_boya(AGIZ, '#9FA8B1', '#7E8890', '#535B63'), 'metal', yum=16, ton=lambda p: ort(.86, 1.12, (p.y - .09) / .5))
    kes = lambda y, k: [(a * k, y, b * k) for a, b in ((-.0290, 0), (-.0200, .0140), (.0200, .0140), (.0290, 0), (.0200, -.0140), (-.0200, -.0140))]
    s.ekle(dizi([kes(y, k) for y, k in ((.098, .93), (.105, 1.05), (.112, .95), (.119, 1.05), (.126, .95), (.133, 1.05), (.140, .93))]), dilimli(KIZIL, KIZIL2), yum=60)
    kol = [(.0, .078, .0170, .0160), (.030, .077, .0100, .0125), (.078, .070, .0092, .0105), (.112, .060, .0155, .0115)]
    s.ekle(siper([(-x, y, h, d) for x, y, h, d in kol[:0:-1]] + kol), alti(DEMIR, DEMIR2, KARA), 'metal', yum=24)
    for z in (1, -1): s.ekle(torna([(.0125, 0), (.0105, .0045), (0, .0075)], 8, (0, .078, z * .0135), (0, 0, z), kapak=(False, False)), dilimli(ALTIN2, ALTIN), 'metal', yum=20)
    s.sap(-.128, .062, .0128, DERI, DERI3, sar=8).bilezik(-.034, .0172, .014, DEMIR).bilezik(-.128, .0165, .010, ALTIN2)
    s.ekle(torna([(.0125, -.130), (.0240, -.143), (.0240, -.154), (.0140, -.167)], 8, faz=math.pi / 8), dilimli(DEMIR2, CELIK2, DEMIR, CELIK2), 'metal', yum=15)
    return s

def tutamak(s, z, renk=(DERI, DERI2), y=.064):
    """Kalkanın arkasındaki kavrama çubuğu: ortası 0 noktasında, Y boyunca."""
    s.ekle(boru([(0, -y, z), (0, -y * .74, .004), (0, -y * .5, 0), (0, y * .5, 0), (0, y * .74, .004), (0, y, z)], [.0125, .0105, .0118, .0118, .0105, .0125], 6), lambda e: DEMIR2 if e[0] in (0, 4) else renk[e[1] % 2], yum=30)

def kalkan_yuvarlak():
    s = Silah('kalkan_yuvarlak'); R, z0, kub, aci = .180, .046, .020, math.radians(-30); Rt = R - .013; n = 18
    zz = lambda x, y: z0 + kub * (1 - (x * x + y * y) / (R * R)); ca, sa = math.cos(aci), math.sin(aci); m = 6
    ren = [TAHTA2, TAHTA, '#80573A', '#9A6C46', TAHTA2, '#875D3B']
    for k in range(m):
        a, b = (-Rt + 2 * Rt * q / m for q in (k, k + 1)); La = math.sqrt(max(0, Rt * Rt - min(abs(a), abs(b)) ** 2)); pay = .0035; on, ar = [], []
        for t in (-1, -.72, 0, .72, 1):
            if k in (0, m - 1): e = math.sqrt(max(0, Rt * Rt - (t * La) ** 2)); uc = ((max(a, -e), t * La), (min(b, e), t * La))
            else: uc = tuple((o, t * math.sqrt(max(0, Rt * Rt - o * o))) for o in (a, b))
            nk = lambda q, dz: (lambda x, y: (x, y, zz(x, y) + dz))(q[0] * ca - q[1] * sa, q[0] * sa + q[1] * ca)
            ko = lambda u: tuple(ort(uc[0][i], uc[1][i], u) for i in (0, 1)); p = min(.3, pay / max(1e-6, uc[1][0] - uc[0][0]))
            on.append([nk(ko(0), -.006), nk(ko(p), 0), nk(ko(1 - p), 0), nk(ko(1), -.006)]); ar.append([nk(ko(0), -.012), nk(ko(1), -.012)])
        s.ekle(dizi(on, (False, False), False), lambda e, k=k: ren[k] if e[1] == 1 else TAHTA3, yum=25, yon=(0, 0, 1), gur=.10, gol=.45)
        s.ekle(dizi(ar, (False, False), False), (TAHTA3, '#4C3220')[k % 2], yum=30, yon=(0, 0, -1), gur=.08, gol=.3)
    ez = {3: .955, 4: .975, 12: .965}                                                                   # çemberdeki ezikler
    pr = [(Rt - .007, .002), (Rt - .002, .0100), (R - .003, .0070), (R, -.006), (Rt - .009, -.0155)]
    H = [[((r * (ez.get(i % n, 1) if r > Rt else 1)) * math.sin(math.tau * i / n), (r * (ez.get(i % n, 1) if r > Rt else 1)) * math.cos(math.tau * i / n), z0 + dz) for r, dz in pr] for i in range(n + 1)]
    s.ekle(dizi(H, (False, False)), sirali(DEMIR2, CELIK, CELIK2, DEMIR2, KARA), 'metal', yum=24)
    for i in range(9):
        a = math.tau * i / 9; s.civi((math.sin(a) * (R - .009), math.cos(a) * (R - .009), z0 + .0072), (0, 0, 1), .0052, .0042)
    s.ekle(torna([(.064, -.004), (.062, .006), (.044, .009), (.041, .011), (.036, .026), (.020, .037), (0, .041)], 10, (0, 0, z0 + kub - .002), (0, 0, 1), kapak=(False, False)),
           dilimli(DEMIR2, CELIK2, KARA, DEMIR, CELIK2, AGIZ), 'metal', yum=34)
    for i in range(6): a = math.tau * (i + .25) / 6; s.civi((math.sin(a) * .053, math.cos(a) * .053, z0 + kub + .0055), (0, 0, 1), .0042, .0036)
    tutamak(s, z0 + .008, y=.070); return s

def kalkan_uzun():
    s = Silah('kalkan_uzun'); z0 = .040
    zz = lambda x, y: z0 + .040 * (1 - (x / .185) ** 2) + .010 * (1 - (y / .32) ** 2)
    sag = [(.0, .268), (.060, .246), (.118, .236), (.180, .262), (.186, .165), (.180, .060), (.160, -.050), (.122, -.150), (.066, -.242), (0, -.316)]
    C = sag + [(-x, y) for x, y in sag[-2:0:-1]]; n = len(C)
    def ic(d, kose=0.):                                                                                  # çevreyi d kadar içeri alır; köşelerde altın genişler
        c = []
        for i, (x, y) in enumerate(C):
            p, q, r = (Vector(C[(i + k) % n]) for k in (-1, 0, 1)); a, b = (q - p).normalized(), (r - q).normalized(); u = Vector((-a.y - b.y, a.x + b.x)).normalized()
            k = d / max(.45, u.dot(Vector((-a.y, a.x)))); c.append(q - u * (k + kose * (i in (3, 9, 15))))
        return c
    hz = lambda c, dz: [(x, y, zz(x, y) + dz) for x, y in c]
    d1, d2, d3 = ic(.005), ic(.021, .020), ic(.024, .021); orta = [(x * .5, ort(.03, y, .5)) for x, y in d3]
    s.ekle(dizi([hz(C, -.012), hz(C, -.001), hz(d1, .0065), hz(d2, .0065), hz(d3, .0005)], (False, False)), dilimli(ALTIN2, '#FFE08A', ALTIN, ALTIN3), 'metal', yum=24)
    BY, BY2 = '#F7F5EF', '#D3D6DA'
    s.ekle(dizi([hz(d3, .0005), hz(orta, .0030), [(0, .03, zz(0, .03) + .004)]], (False, False)), lambda e: BY if e[1] >= n // 2 else BY2, yum=6, yon=(0, 0, 1), gur=.03)
    s.ekle(dizi([hz(C, -.012), hz([(x * .5, ort(.03, y, .5)) for x, y in C], -.012), [(0, .03, zz(0, .03) - .012)]], (False, False)), lambda e: DERI if e[0] else DERI3, yum=30, yon=(0, 0, -1), gur=.12)
    t0 = zz(0, .03) + .003; s.gunes((0, .03, t0), 1, .128, .090, .050, .016, 8, .046, taban=lambda x, y: zz(x, y) + .0015 - t0)
    for i in (0, 3, 6, 9, 12, 15): x, y = ic(.012 if i not in (3, 9, 15) else .022)[i]; s.civi((x, y, zz(x, y) + .006), (0, 0, 1), .0050, .0042, '#FFE9A6')
    tutamak(s, z0 + .030, y=.070); return s

def hancer():
    s = Silah('hancer'); K, K2 = '#6E757E', '#565C65'
    s.ekle(namlu([(.034, -.014, .015, .0066, .0046, .0024, 0), (.050, -.014, .0175, .0066, .0050, .0026, .001), (.058, -.0235, .0195, .0056, .0050, .0026, .001), (.068, -.0135, .0225, .0066, .0050, .0026, .003),
                  (.098, -.0125, .0250, .0064, .0045, .0024, .0050), (.130, -.0170, .0195, .0056, .0012, 0, .0010), (.156, -.0265, .0055, .0044, .0009, 0, -.0105), (.182, -.0400, -.0400, 0, 0, 0, -.0400)]),
           namlu_boya(K, K, K2, ALTIN3, ALTIN2, AGIZ), 'metal', yum=16, ton=lambda p: ort(.92, 1.15, (p.y - .04) / .13))
    s.ekle(siper([(-.040, .064, .0034, .0034), (-.036, .051, .0070, .0064), (-.020, .040, .0076, .0088), (0, .037, .0105, .0120), (.020, .040, .0076, .0088), (.036, .051, .0070, .0064), (.040, .064, .0034, .0034)]),
           alti(CELIK2, DEMIR, KARA), 'metal', yum=30)
    s.sap(-.046, .032, .0112, DERI, DERI3, sar=6).bilezik(-.045, .0135, .009, ALTIN2)
    H = [[(math.sin(a) * r, -.0575 + math.cos(a) * r, z) for r, z in ((.0055, 0), (.0090, .0055), (.0125, 0), (.0090, -.0055))] for a in (math.tau * i / 7 for i in range(8))]
    s.ekle(dizi(H, (False, False)), sirali(CELIK2, CELIK, CELIK, CELIK2), 'metal', yum=50)
    return s

def balta():
    s = Silah('balta')
    s.ekle(boru([(.024, -.252, 0), (.014, -.215, 0), (.005, -.150, 0), (0, -.075, 0), (0, .10, 0), (0, .30, 0), (.001, .478, 0)], [.0185, .0155, .0135, .0130, .0132, .0142, .0160], 7),
           sirali(TAHTA2, TAHTA3, TAHTA2, TAHTA, TAHTA3, TAHTA2, TAHTA), yum=25, gur=.2)
    s.sap(-.072, .066, .0136, DERI, DERI3, sar=7)
    for y0, y1, x in ((-.232, -.176, .011),): s.ekle(boru([(x + .006, y0, 0), (x + .002, (y0 + y1) / 2, 0), (x - .004, y1, 0)], [.0205, .0180, .0170], 7), dilimli(BEZ2, DERI), yum=60)
    s.ekle(kutu((-.034, .338, -.0215), (.034, .446, .0215)), DEMIR, 'metal', pah=.005)                      # başın sapı saran bloğu
    s.ekle(torna([(.0175, 0), (.0150, .010), (.0190, .016), (.0170, .024)], 6, (-.030, .392, 0), (-1, 0, 0), basik=1), dilimli(KARA, DEMIR2, DEMIR), 'metal', yum=20)
    ag = [(.135, .139), (.160, .170), (.183, .208), (.174, .218), (.194, .234), (.208, .282), (.212, .322), (.197, .333), (.211, .345), (.207, .395), (.196, .438), (.176, .476)]       # ağız (çentikli)
    ic = [(.122, .162), (.138, .184), (.156, .216), (.155, .222), (.165, .240), (.177, .286), (.180, .322), (.177, .333), (.179, .345), (.176, .388), (.167, .424), (.151, .455)]        # ağzın bileme çizgisi
    alt, ust = [(.030, .344), (.066, .338), (.092, .322), (.104, .296), (.101, .262), (.088, .224)], [(.092, .446), (.030, .440)]                                                   # sakalın iç kavisi, üst kenar
    kal = lambda x: ort(.0185, .0080, (x - .03) / .15)
    for yz in (1, -1):
        govde = alt + ic + ust
        s.ekle(([Vector((x, y, yz * kal(x))) for x, y in govde], [list(range(len(govde)))], [(0, 0)]), '#89929A', 'metal', yon=(0, 0, yz), gur=.12, ton=lambda p: ort(.62, 1.12, (p.x - .03) / .14))
        s.ekle(dizi([[(x, y, yz * kal(x)) for x, y in ic], [(x, y, 0) for x, y in ag]], (False, False), False), '#D9E0E5', 'metal', yum=9, yon=(0, 0, yz), gur=.08)
    for c in (alt + ic[:1], ic[-1:] + ust):                                # başın kalınlığı
        s.ekle(dizi([[(x, y, kal(x)), (x, y, -kal(x))] for x, y in c], (False, False), False), CELIK, 'metal', yum=30, yon='sarim')
    for a, b in ((0, 0), (-1, -1)): s.ekle(([Vector((*ic[a], kal(ic[a][0]))), Vector((*ic[a], -kal(ic[a][0]))), Vector((*ag[a], 0))], [[0, 1, 2]], [(0, 0)]), AGIZ, 'metal', yon=(-.3, 1 if a else -1, 0))
    for yz in (1, -1):                                                                                    # başı sapa bağlayan çapraz deri
        for a, b in (((-.034, .350), (.036, .434)), ((-.034, .434), (.036, .350))):
            u = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized(); w = Vector((-u.y, u.x, 0)) * .0062; A, B = Vector((*a, yz * .0212)), Vector((*b, yz * .0212)); k = Vector((0, 0, yz * .0042))
            s.ekle(dizi([[A - w, A + w, A + w * .8 + k, A - w * .8 + k], [B - w, B + w, B + w * .8 + k, B - w * .8 + k]]), DERI2)
    s.ekle(boru([(0, .290, 0), (0, .312, 0), (0, .336, 0)], [.0185, .0200, .0185], 7), dilimli(AL, '#7E211D'), yum=60)
    for x, z, d in ((.012, .012, .016), (.004, .017, -.010)): s.ekle(boru([(x, .300, z), (x + d * .4, .262, z + .006), (x + d, .222, z + .003)], [.0075, .0068, .0030], 4, basik=(1, .35)), AL, yum=30)
    return s

def topuz():
    s = Silah('topuz')
    s.ekle(boru([(0, .046, 0), (0, .235, 0)], .0118, 7, kapak=(False, False)), sirali(CELIK2, DEMIR2, DEMIR), 'metal')
    s.ekle(torna([(.0135, .202), (.0205, .210), (.0245, .222), (.0245, .334), (.0205, .346), (.0150, .350)], 6), dilimli(ALTIN2, ALTIN, DEMIR2, ALTIN, ALTIN2), 'metal', yum=25)
    s.ekle(torna([(.0165, .346), (.0150, .354), (0, .402)], 6), dilimli(DEMIR, AGIZ), 'metal', yum=20)
    dis, ick = [(.018, .208), (.053, .218), (.056, .252), (.082, .283), (.056, .314), (.053, .348), (.018, .356)], [(.018, .220), (.042, .229), (.044, .258), (.060, .283), (.044, .308), (.042, .337), (.018, .344)]; m = len(dis)
    v, f, et = [], [], []; v += [Vector((x, y, 0)) for x, y in dis]
    for z in (.0075, -.0075): v += [Vector((x, y, z)) for x, y in ick]
    for t in (m, 2 * m):
        f.append([t + i for i in range(m)]); et.append((0, 0))
        for i in range(m - 1): f.append([i, i + 1, t + i + 1, t + i]); et.append((1, i))
    for k in range(6): s.ekle(cevir((v, f, et), Matrix.Rotation(math.tau * k / 6, 4, 'Y')), lambda e: DEMIR if e[0] == 0 else (ALTIN3, CELIK, AGIZ, CELIK, AGIZ, ALTIN2)[e[1]], 'metal', yum=10)
    s.bilezik(.196, .0185, .018, ALTIN2, n=7).bilezik(.054, .0165, .013, ALTIN2, n=7).bilezik(-.076, .0165, .013, ALTIN2, n=7).sap(-.072, .050, .0122, sar=7)
    s.ekle(torna([(.0125, -.078), (.0185, -.090), (.0165, -.100), (0, -.120)], 6), dilimli(DEMIR2, DEMIR, CELIK2), 'metal', yum=15)
    return s

def sarmal(y0, y1, tur, r0, r1, faz, m, yol=lambda y: (0, 0)):
    """Gövdeye dolanan dalın yolu."""
    c = []
    for i in range(m):
        t = i / (m - 1); y = ort(y0, y1, t); a = faz + math.tau * tur * t; q = ort(r0, r1, t); x, z = yol(y); c.append((x + math.cos(a) * q, y, z + math.sin(a) * q))
    return c

def asa_kristal():
    s = Silah('asa_kristal'); g = lambda y: (.007 * math.sin(y * 13 + .6), .006 * math.sin(y * 10 + 2.2))
    ys = [-.460, -.452, -.36, -.25, -.14, -.03, .08, .19, .285, .345]
    s.ekle(boru([(g(y)[0], y, g(y)[1]) for y in ys], [.0075, .0105, .0120, .0115, .0128, .0122, .0130, .0135, .0165, .0215], 6), sirali(DAL2, DAL3, DAL, DAL2, DAL, DAL3), yum=28, gur=.3)
    for fz, y0, tur, kr in ((0, -.30, 2.6, (DAL, DAL2)), (math.pi, -.16, 2.2, (DAL2, '#785640'))):
        m = 13; s.ekle(boru(sarmal(y0, .335, tur, .0085, .0195, fz, m, g), [.003] + [ort(.0062, .0088, i / m) for i in range(m - 2)] + [.0088], 4), sirali(*kr), yum=60, gur=.3)
    x0, z0 = g(.34)
    for k in range(4):                                                                                    # kristali kavrayan dört dal
        a = math.tau * k / 4 - .05; b = (1, .93, 1.06, .88)[k]
        yol = [(.012, .322, 0), (.038, .348, .25), (.052, .384, .5), (.047, .416 * b + .0, .75), (.034, .440 * b + .01, .95), (.041, .464 * b + .012, 1.1)]
        s.ekle(boru([(x0 + math.cos(a + d) * q, y, z0 + math.sin(a + d) * q) for q, y, d in yol], [.0115, .0105, .0092, .0076, .0058, .0015], 5), sirali(DAL, DAL2, DAL3, DAL2, '#785640'), yum=60, gur=.3)
    s.ekle(torna([(0, .330), (.0275, .366), (.0325, .432), (0, .505)], 6, (x0, 0, z0), faz=.3), lambda e: ('#E8F8FF', '#8ED3F5', '#C4EBFF', '#5DB4E4', '#DDF5FF', '#79C6EE')[(e[1] + 2 * e[0]) % 6], 'isik', yum=5, gur=0)
    return s

def yaprak(s, dip, yon, yan, boy, en, r1='#7DB342', r2='#5A8F2E'):
    """Ortası kırık iki yüzlü yaprak."""
    d, u, w = Vector(dip), Vector(yon).normalized(), Vector(yan).normalized(); w = (w - u * w.dot(u)).normalized(); n = u.cross(w)
    p = [d, d + u * boy * .5 + n * boy * .07, d + u * boy] + [d + u * boy * a + w * en * k * b - n * boy * c for k in (1, -1) for a, b, c in ((.26, .9, .03), (.60, .86, .05))]
    f = [[0, 3, 1], [3, 4, 1], [4, 2, 1], [0, 1, 5], [5, 1, 6], [6, 1, 2]]
    for yz in (1, -1): s.ekle(([q + n * yz * .0006 for q in p], f, [(0, i) for i in range(6)]), lambda e: (r1, r2)[e[1] // 3], yum=5, yon=n * yz, gur=.1)

def asa_dal():
    s = Silah('asa_dal'); A, B, C, D = '#7A5638', '#64452C', '#4B3220', '#8A6342'
    yol = [(.012, -.462, .002), (.010, -.36, -.004), (-.012, -.25, .004), (.003, -.13, .008), (.004, -.02, 0), (-.003, .07, -.004), (-.017, .16, .002), (-.004, .245, .010), (.018, .315, .002), (.016, .375, -.008), (-.004, .425, -.004), (.006, .470, .006)]
    kal = [.0085, .0115, .0140, .0122, .0125, .0130, .0165, .0150, .0190, .0155, .0125, .0040]; ust, ru = egri(yol[5:], kal[5:]); yol, rr = yol[:5] + [tuple(q) for q in ust], kal[:5] + ru
    s.ekle(boru(yol, rr, 6), sirali(A, B, C, B, D, C), yum=30, gur=.3)
    g = lambda y: next(((ort(a[0], b[0], t), ort(a[2], b[2], t)) for a, b in zip(yol, yol[1:]) if a[1] <= y <= b[1] for t in ((y - a[1]) / (b[1] - a[1]),)), (0, 0))
    for y0, y1, tur, fz, r0, kr in ((.06, .375, 1.5, 2.4, .0085, (D, A, B, C, B)), (.17, .400, -1.2, .2, .0072, (A, D, B, C, B))):                                             # tepeye burularak çıkan iki dal
        m = 10; s.ekle(boru(sarmal(y0, y1, tur, .010, .021, fz, m, g), [.002] + [ort(r0 * .8, r0 * 1.15, i / m) for i in range(m - 2)] + [r0 * 1.2], 5, kapak=(False, True)), sirali(*kr), yum=60, gur=.3)
    for c, r in (([(.020, .352, .010), (.046, .378, .018), (.056, .420, .012), (.040, .462, .004)], [.0125, .0105, .0078, .0016]), ([(-.004, .378, -.004), (-.038, .392, -.010), (-.056, .424, -.008), (-.048, .462, -.002)], [.0110, .0092, .0066, .0015]),
                 ([(-.014, .160, .004), (-.036, .180, .014), (-.044, .214, .014)], [.0110, .0074, .0015]), ([(-.010, -.245, .006), (.010, -.230, .020), (.016, -.204, .024)], [.0095, .0062, .0015])):       # çatal dallar ve budaklar
        s.ekle(boru(*(egri(c, r) if len(c) > 3 else (c, r)), 5, kapak=(False, False)), sirali(A, D, B, C, B), yum=60, gur=.3)
    sar = sarmal(-.06, .31, -1.9, .0165, .0255, .4, 14, g)
    s.ekle(boru(sar, [.0010] + [.0036] * 12 + [.0010], 3), sirali('#7BA83F', '#4F7A2A'), yum=60)                                                                                # sarmaşık
    Y2 = ('#94C04C', '#6B9A35')
    for dip, yon, yan, boy, en, *r in (((.005, .458, .005), (.62, .70, .20), (.35, -.45, .9), .098, .0270), ((.003, .458, .003), (-.78, .60, .12), (.4, .55, .9), .090, .0250), ((-.048, .452, -.002), (-.5, .8, .35), (.6, .1, .8), .046, .0135, *Y2),
                                      ((.041, .452, .004), (.5, .75, -.3), (-.6, .4, .8), .048, .0140, *Y2), ((-.043, .204, .014), (-.6, .6, .5), (.6, .5, .6), .046, .0135)):
        yaprak(s, dip, yon, yan, boy, en, *r)
    for i in (2, 6, 10):                                                                               # sarmaşığın yaprakları
        q = Vector(sar[i]); x, z = g(q.y); yn = Vector((q.x - x, 0, q.z - z)).normalized(); yaprak(s, q, yn * .8 + Vector((0, .6, 0)), Vector((-yn.z, .25, yn.x)), .036, .0120, *(Y2 if i == 6 else ()))
    return s

def sopa():
    s = Silah('sopa'); n = 7; A = sirali(TAHTA2, TAHTA, TAHTA3, TAHTA2, TAHTA, '#A07650', TAHTA3)
    for y in (1, -1): s.ekle(boru([(.001, y * .126, 0), (-.003, y * .23, .002), (.002, y * .35, -.002), (0, y * .460, 0), (0, y * .475, 0)], [.0128, .0136, .0132, .0156, .0122], n, kapak=(False, True)), A, yum=28, gur=.3)
    s.sap(-.130, .130, .0150, '#DCCBA6', '#B7A078', sar=12, egim=.55)
    for y in (-.124, .124, -.395, .395): s.bilezik(y, .0182 if abs(y) < .2 else .0168, .013, DERI2, 'mat')
    return s

def yay():
    s = Silah('yay'); yr = [(0, 0), (.060, .001), (.115, .010), (.185, .008), (.255, -.026), (.320, -.074), (.356, -.090), (.380, -.078)]
    ka = [.0105, .0115, .0150, .0142, .0128, .0112, .0106, .0055]; yol, rr = egri([(0, y, z) for y, z in yr], ka); m = len(yol)
    ez = [(1, 1) if i < 3 else (1.12, .80) for i in range(m)]
    s.ekle(boru([(0, -y, z) for _, y, z in yol[:0:-1]] + [tuple(q) for q in yol], rr[:0:-1] + rr, 6, basik=ez[:0:-1] + ez), sirali(TAHTA2, TAHTA, '#A97A4C', '#A97A4C', TAHTA, TAHTA3), yum=32, gur=.25)
    s.sap(-.060, .060, .0145, KIZIL2, DERI3, sar=8)
    def yer(y): return next((ort(a[2], b[2], (y - a[1]) / (b[1] - a[1])) for a, b in zip(yol, yol[1:]) if a[1] <= y <= b[1]), 0)
    for iy in (1, -1):
        s.bilezik(iy * .064, .0178, .012, ALTIN3)
        for y0, y1, r, c in ((.176, .196, .0168, BEZ2), (.276, .306, .0146, BEZ), (.342, .358, .0128, BEZ2)):                                                                       # sargılar
            s.ekle(boru([(0, iy * y, yer(y)) for y in (y0, y1)], [r, r * .97], 6, basik=(1.1, .84), kapak=(False, False)), c, yum=62)
    s.ekle(boru([(0, -.354, -.0945), (0, 0, -.0945), (0, .354, -.0945)], [.0026, .0032, .0026], 4), '#EADFC2', yum=60, gur=0)
    return s

def arbalet():
    s = Silah('arbalet')
    def kes(z, y, w, h, p=.0045): return [(-w, y - h + p, z), (-w, y + h - p, z), (-w + p, y + h, z), (w - p, y + h, z), (w, y + h - p, z), (w, y - h + p, z), (w - p, y - h, z), (-w + p, y - h, z)]
    s.ekle(dizi([kes(-.205, .012, .0165, .0290), (kes(-.195, .012, .0185, .0310)), kes(-.120, .022, .0160, .0230), kes(-.045, .030, .0140, .0165), kes(.030, .032, .0190, .0185), kes(.120, .034, .0185, .0170), kes(.232, .035, .0175, .0155)]),
           lambda e: DERI3 if e[0] < 0 else (TAHTA2, '#A07650', TAHTA, '#A07650', TAHTA2, TAHTA3, TAHTA3, TAHTA3)[e[1]], yum=24, gur=.28)
    s.ekle(kutu((-.0055, .048, .022), (.0055, .0530, .236)), DERI3)                                                                                     # ok yolu
    for x in (-1, 1): s.ekle(kutu((x * .0060, .046, .030), (x * .0125, .0560, .236)), '#A97A4C')
    s.ekle(kutu((-.0215, .022, .196), (.0215, .0585, .238)), DEMIR2, 'metal', pah=.0045)                                                                  # yayı tutan demir
    for x in (-1, 1):
        for z in (.206, .228): s.civi((x * .0212, .036, z), (x, 0, 0), .0042, .0034)
    kol = [(0, .226), (.045, .224), (.092, .208), (.132, .176), (.158, .136), (.170, .104), (.176, .086)]; ka = [.0125, .0130, .0122, .0110, .0096, .0082, .0100]
    s.ekle(boru([(-x, .040, z) for x, z in kol[:0:-1]] + [(x, .040, z) for x, z in kol], ka[:0:-1] + ka, 5, faz=.3, basik=(1.05, .68)), sirali(CELIK, DEMIR2, KARA, DEMIR2, CELIK2), 'metal', yum=35)
    s.ekle(boru([(-.171, .041, .096), (-.012, .0590, .026), (.012, .0590, .026), (.171, .041, .096)], [.0030, .0036, .0036, .0030], 4), BEZ, yum=60, gur=0)   # gergin kiriş
    for x in (-1, 1): s.ekle(boru([(x * .163, .040, .110), (x * .172, .040, .092)], .0112, 5, basik=(1, .8)), DERI2)
    s.ekle(torna([(.0095, -.0125), (.0095, .0125)], 6, (0, .0545, .018), (1, 0, 0)), CELIK, 'metal', yum=20)                                                      # kurma dili
    s.ekle(boru([(-.014, .034, .232), (-.027, .034, .262), (-.022, .034, .290), (.022, .034, .290), (.027, .034, .262), (.014, .034, .232)], .0054, 4), sirali(CELIK2, DEMIR), 'metal', yum=40)   # üzengi
    s.ekle(boru([(0, .018, .066), (0, -.006, .062), (0, -.020, .044), (0, -.036, .034)], [.0055, .0056, .0050, .0040], 4), CELIK2, 'metal', yum=50)               # tetik kolu
    H = [[(r * math.cos(a), y, z - r * 1.15 * math.sin(a)) for a in (math.tau * j / 7 for j in range(7))] for y, z, r in ((.022, -.002, .0130), (.008, 0, .0118), (-.012, -.001, .0128), (-.032, -.003, .0118), (-.052, -.006, .0138), (-.058, -.007, .0110))]
    s.ekle(dizi(H), lambda e: DERI3 if e[0] in (4, -1, -2) else (KIZIL, KIZIL2)[e[0] % 2], yum=60)
    return s

def mizrak():
    s = Silah('mizrak')
    s.ekle(boru([(0, -.440, 0), (0, -.20, 0), (0, .10, 0), (0, .455, 0)], [.0108, .0115, .0115, .0105], 7, kapak=(False, False)), sirali(TAHTA2, TAHTA, TAHTA3, TAHTA2, '#A07650', TAHTA, TAHTA3), yum=25, gur=.25)
    s.ekle(torna([(0, -.480), (.0085, -.452), (.0140, -.442), (.0130, -.418), (.0115, -.414)], 7), dilimli(CELIK, DEMIR, DEMIR2, DEMIR2), 'metal', yum=58)
    s.sap(-.066, .066, .0128, DERI, DERI2, sar=8)
    for y in (-.068, .068, .240): s.bilezik(y, .0152, .010, ALTIN3, n=7)
    s.ekle(torna([(.0125, .418), (.0165, .424), (.0165, .434), (.0135, .440), (.0110, .486)], 7), dilimli(DEMIR2, CELIK2, DEMIR2, DEMIR), 'metal', yum=58)
    g = .031
    s.ekle(namlu([(.470, -.0090, .0090, .0085, .0020, -.0020), (.488, -.0120, .0120, .0072, .0020, -.0035), (.520, -g, g, .0055, .0020, -.0050), (.548, -g * .94, g * .94, .0052, .0018, -.0045), (.592, -g * .6, g * .6, .0044, .0014, -.0032), (.634, 0, 0, 0, 0, 0)]),
           namlu_boya(AGIZ, CELIK, CELIK2, CELIK, DEMIR), 'metal', yum=14, ton=lambda p: ort(.88, 1.1, (p.y - .47) / .16))
    s.ekle(torna([(.0125, .388), (.0185, .394), (.0195, .404), (.0170, .416)], 7), dilimli('#7E211D', AL, AL), yum=60)                                     # al püskül
    for a, u in ((.2, .080), (2.3, .064), (4.4, .074)):
        c, d = math.cos(a), math.sin(a); s.ekle(boru([(c * .014, .402, d * .014), (c * .024, .402 - u * .5, d * .024), (c * .022, .402 - u, d * .022)], [.0068, .0085, .0020], 4, basik=(1, .45)), (AL, '#8A2521')[int(a) % 2], yum=60)
    return s

def lavta():
    s = Silah('lavta'); G = (0, -.245)
    sag = [(0, -.092), (.020, -.104), (.047, -.140), (.074, -.190), (.094, -.245), (.096, -.296), (.076, -.342), (.040, -.368), (0, -.374)]
    C = sag + [(-x, y) for x, y in sag[-2:0:-1]]; n = len(C); ol = lambda k, z, dy=0: [(x * k, G[1] + (y - G[1]) * k + dy, z) for x, y in C]
    K, K2, K3 = '#8A4B26', '#6B3518', '#A35F31'
    s.ekle(dizi([ol(1, .006), ol(.95, -.026), ol(.66, -.056), [(0, G[1], -.065)]], (False, False)), lambda e: (K, K2, K3, K2)[e[1] % 4], yum=40, yon=None, gur=.12)     # dilimli sırt
    s.ekle(dizi([ol(1, .006), ol(.985, .0115), ol(.93, .0120), ol(.90, .0120)], (False, False)), dilimli(K3, DERI2, ALTIN3), yum=30, yon=(0, 0, 1))
    s.ekle(dizi([ol(.90, .0120), [(0, G[1], .0128)]], (False, False)), lambda e: '#DDA55E' if e[1] < n // 2 else '#CE9450', yum=30, yon=(0, 0, 1), gur=.12)                              # ses tahtası
    s.ekle(torna([(.034, 0), (.0325, .0022), (.0265, .0022), (.0255, .0004), (0, .0004)], 12, (0, -.205, .0124), (0, 0, 1), kapak=(False, False)), dilimli(ALTIN3, ALTIN2, K2, '#2E1A10'), yum=30, yon=(0, 0, 1))
    for i in range(6):                                                                                    # gül deliğindeki kafes
        a = math.tau * i / 6; p = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-p.y, p.x, 0)); M = Vector((0, -.205, .0136))
        s.ekle(([M + p * .006, M + p * .016 + w * .0045, M + p * .0245, M + p * .016 - w * .0045], [[0, 1, 2, 3]], [(0, 0)]), ALTIN3, yon=(0, 0, 1))
    for ix in (1, -1):                                                                                    # oyma yapraklar
        for x, y, a, b in ((.052, -.196, 1.0, .026), (.070, -.238, 1.45, .030), (.072, -.286, 1.9, .028), (.050, -.326, 2.6, .024), (.026, -.250, .6, .016), (.028, -.345, 2.9, .016)):
            u = Vector((math.sin(a) * ix, -math.cos(a) * -1, 0)); w = Vector((-u.y, u.x, 0)); M = Vector((x * ix, y, .0134))
            s.ekle(([M - u * b * .5, M + w * b * .24, M + u * b * .5, M - w * b * .24], [[0, 1, 2, 3]], [(0, 0)]), '#8C4A22', yon=(0, 0, 1))
    s.ekle(kutu((-.034, -.327, .012), (.034, -.316, .0185)), DERI3, pah=.002)                             # köprü
    s.ekle(dizi([[(-w, y, z), (-w * .7, y, z - .014), (w * .7, y, z - .014), (w, y, z), (w * .92, y, z + .0045), (-w * .92, y, z + .0045)] for y, w, z in ((-.150, .0185, .0125), (-.080, .0165, .0110), (.112, .0125, .0105))]),
           lambda e: (K2, DERI3, K2, K3, DERI3, K3)[e[1]] if e[0] >= 0 else K2, yum=20)                    # sap ve klavye
    for y in (-.075, -.050, -.022, .008, .042, .078): w = ort(.0165, .0125, (y + .08) / .19) * .98; s.ekle(([Vector(q) for q in ((-w, y - .0014, .0162), (w, y - .0014, .0162), (w, y + .0014, .0166), (-w, y + .0014, .0166))], [[0, 1, 2, 3]], [(0, 0)]), ALTIN2, 'metal', yon=(0, 0, 1))
    M = Matrix.Translation((0, .112, .008)) @ Matrix.Rotation(math.radians(-58), 4, 'X')
    s.ekle(cevir(dizi([[(-w, y, -.007), (-w, y, .007), (w, y, .007), (w, y, -.007)] for y, w in ((-.006, .0135), (.030, .0150), (.066, .0185), (.074, .0150))]), M), K2, pah=.0028)      # burguluk
    for ix in (1, -1):
        for i in range(3): s.ekle(cevir(torna([(.0030, 0), (.0078, .017), (.0060, .025)], 4, (ix * .0145, .010 + i * .021, 0), (ix, 0, 0), kapak=(False, True)), M), dilimli(DERI3, BEZ), yum=20)
    for x in (-.0095, -.0032, .0032, .0095): s.ekle(dizi([[(x * k - .0007, y, z), (x * k + .0007, y, z)] for k, y, z in ((2.2, -.320, .0192), (1, .112, .0170))], (False, False), False), '#EBDCB4', yon=(0, 0, 1), gur=0)
    return s

def kitap():
    s = Silah('kitap'); yk = lambda x: .0045 + .026 * max(0, abs(x) - .012) / .128                          # kapağın üst yüzü
    KP, KP2 = '#7B3B22', '#5E2A17'
    s.ekle(dizi([[(x, yk(x) - .0075, -.098), (x, yk(x) - .0075, .098), (x, yk(x), .098), (x, yk(x), -.098)] for x in (-.142, -.013, .013, .142)]), KP, pah=.0026)
    ust = [(.0, .019), (.010, .036), (.032, .048), (.066, .049), (.102, .046), (.128, .047)]
    py = lambda x: next((ort(a[1], b[1], (abs(x) - a[0]) / (b[0] - a[0])) for a, b in zip(ust, ust[1:]) if a[0] <= abs(x) <= b[0]), ust[-1][1])
    for ix in (1, -1):
        H = [[(ix * x, y, z) for x, y in ust] + [(ix * .131, yk(.131) + .0005, z), (ix * .004, .0045, z)] for z in (-.088, .088)]
        s.ekle(dizi(H), lambda e: KAGIT2 if e[0] < 0 or e[1] > 4 else KAGIT if e[1] else '#DCCBA0', yum=26, gur=.03)
        s.ekle(dizi([[(ix * x, py(x) + .0012 + (.007 if x > .12 else .003 if x > .09 else 0), z) for x in (.010, .032, .066, .100, .126)] for z in (-.084, .080)], (False, False), False), '#EFE0B8', yum=40, yon=(0, 1, 0), gur=.02)     # en üstteki yaprak
        for x, z in ((.142, .098), (.142, -.098)):                                                        # altın köşebentler
            iz = 1 if z > 0 else -1; c = [(x + .002, z + iz * .002), (x - .030, z + iz * .002), (x + .002, z - iz * .030)]
            s.ekle(dizi([[(ix * a, yk(a) + d, b) for a, b in c] for d in (-.0095, .0022)]), dilimli(ALTIN2, ALTIN), 'metal')
        satir = [.060, .042, .024, .006, -.012, -.030, -.048] if ix < 0 else [-.036, -.050, -.064]
        for i, z in enumerate(satir):
            x1 = (.112, .104, .114, .078)[i % 4]; kk = [x for x in (.024, .032, .066, .100) if x < x1 - .004] + [x1]
            s.ekle(dizi([[(ix * x, py(x) + .0026 + (.0058 if x > .11 else .003 if x > .09 else 0), z + d) for x in kk] for d in (-.0026, .0026)], (False, False), False), '#8A6A45', yon=(0, 1, 0), gur=0)
    mx, mz = .066, .022; n = 14                                                                             # sağ sayfada parlayan büyü çemberi
    nk = lambda a, r: (mx + math.cos(a) * r, .0535 + .0006 * (r > .02), mz + math.sin(a) * r)
    s.ekle(dizi([[nk(math.tau * i / n, r) for r in (.0300, .0365)] for i in range(n + 1)], (False, False), False), '#18A8D8', 'isik', yon=(0, 1, 0), gur=0)
    m = 16; s.ekle(([Vector((mx, .0560, mz))] + [Vector(nk(math.tau * i / m, .0225 if i % 2 == 0 else .0110)) for i in range(m)], [[0, 1 + i, 1 + (i + 1) % m] for i in range(m)], [(0, i) for i in range(m)]), lambda e: ('#5FD8F5', '#1590C4')[e[1] % 2], 'isik', yum=5, yon=(0, 1, 0), gur=0)
    s.ekle(boru([(0, .036, .02), (.001, .037, -.080), (.003, .026, -.103), (.004, .002, -.112), (.006, -.022, -.110)], [.0068, .0070, .0072, .0072, .0080], 4, basik=(1, .22)), AL, yum=60)
    return s

def kure():
    s = Silah('kure'); M = Vector((0, .05, 0)); r = .053; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=r); b.verts.index_update()
    g = ([v.co + M for v in b.verts], [[v.index for v in f.verts] for f in b.faces], [(0, 0)] * len(b.faces)); b.free()
    s.ekle(g, '#FFC765', 'isik', yum=60, gur=.22, ton=lambda p: ort(.60, 1.12, max(0, min(1, p.y / .1))) * (1.05 - .25 * max(0, (p.x + p.z) / .1)))
    ek = [Vector(v).normalized() for v in ((.25, .93, .28), (.95, .20, -.25), (-.30, .25, .92))]; n = 14
    for q in ek:                                                                                          # üç demir kuşak
        u = q.orthogonal().normalized(); w = q.cross(u); H = []
        for i in range(n + 1):
            a = math.tau * i / n; d = u * math.cos(a) + w * math.sin(a); H.append([M + d * k + q * e for k, e in ((r - .002, -.0068), (r + .0042, -.0050), (r + .0042, .0050), (r - .002, .0068))])
        s.ekle(dizi(H, (False, False), False), sirali(DEMIR2, CELIK2, DEMIR), 'metal', yum=35, yon=None)
    for i in range(3):
        d = ek[i].cross(ek[(i + 1) % 3]).normalized()
        for y in (d, -d):
            s.ekle(torna([(.0118, 0), (.0104, .0042), (.0068, .0050)], 6, M + y * (r + .0015), y, kapak=(False, False)), dilimli(DEMIR2, CELIK), 'metal', yum=30, yon=y)
            s.ekle(torna([(.0068, 0), (0, .0042)], 6, M + y * (r + .0063), y, kapak=(False, False)), '#FF9A2E', 'isik', yum=80, yon=y, gur=0)
    return s

TAKIM = [kilic, kilic_kutsal, buyuk_kilic, kalkan_yuvarlak, kalkan_uzun, hancer, balta, topuz, asa_kristal, asa_dal, sopa, yay, arbalet, mizrak, lavta, kitap, kure]

# ---------- dosya ----------
def malzemeler():
    d = {}
    for ad, met, pur in (('mat', 0, .85), ('metal', .75, .42), ('isik', 0, .35)):
        m = d[ad] = bpy.data.materials.new(ad); m.use_nodes = True; m.use_backface_culling = True; N = m.node_tree; p = next(q for q in N.nodes if q.type == 'BSDF_PRINCIPLED')
        p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = met, pur
        if ad == 'isik': p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (.24, .24, .24, 1), 1.
        c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Color'; N.links.new(c.outputs[0], p.inputs['Base Color'])
    return d

def paketle(y):
    """Blender'ın yazdığı .glb'yi küçültür: aynı köşeleri birleştirir, köşe rengini 4 bayta indirir (düz glTF, eklenti istemez)."""
    v = y.read_bytes(); n = struct.unpack('<I', v[12:16])[0]; j = json.loads(v[20:20 + n]); ham = v[28 + n:]
    def oku(i):
        a = j['accessors'][i]; b = j['bufferViews'][a['bufferView']]; tur, k = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']], {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        q = np.frombuffer(ham, tur, a['count'] * k, b.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k); return q / (65535. if tur == '<u2' else 255.) if a.get('normalized') else q
    par, acc = [b'', b'', b'', b''], []
    def yaz(g, dizi_, **ek):
        acc.append({'bufferView': g, 'byteOffset': len(par[g]), 'count': len(dizi_), **ek}); par[g] += dizi_.tobytes(); return len(acc) - 1
    for m in j['meshes']:
        for p in m['primitives']:
            P, N, C = (oku(p['attributes'][a]) for a in ('POSITION', 'NORMAL', 'COLOR_0')); C = np.round(np.clip(C[:, :3], 0, 1) * 255).astype('u1')
            _, ilk, ters = np.unique(np.hstack([np.round(P, 6), np.round(N, 3), C]), axis=0, return_index=True, return_inverse=True); sira = np.argsort(ilk); yer = np.empty_like(sira); yer[sira] = np.arange(len(sira)); ilk = ilk[sira]
            P, N, C = P[ilk].astype('<f4'), N[ilk].astype('<f4'), np.hstack([C[ilk], np.full((len(ilk), 1), 255, 'u1')])
            p['indices'] = yaz(0, yer[ters.reshape(-1)][oku(p['indices']).reshape(-1)].astype('<u2'), componentType=5123, type='SCALAR')
            p['attributes'] = {'POSITION': yaz(1, P, componentType=5126, type='VEC3', min=[float(str(x)) for x in P.min(0)], max=[float(str(x)) for x in P.max(0)]), 'NORMAL': yaz(2, N, componentType=5126, type='VEC3'),
                               'COLOR_0': yaz(3, C, componentType=5121, normalized=True, type='VEC4')}
    par[0] += b'\0' * (-len(par[0]) % 4); bas, gor = 0, []
    for i, b in enumerate(par): gor.append({'buffer': 0, 'byteOffset': bas, 'byteLength': len(b), 'target': 34962 if i else 34963}); bas += len(b)
    j.update(accessors=acc, bufferViews=gor, buffers=[{'byteLength': bas}]); j['asset']['generator'] = 'silah_blender.py'
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); g = struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', bas, 0x004E4942) + b''.join(par)
    y.write_bytes(struct.pack('<4sII', b'glTF', 2, 12 + len(g)) + g)

def uret():
    bpy.ops.wm.read_factory_settings(use_empty=True); mz = malzemeler()
    for f in TAKIM: f().bitir(mz)
    CIK.mkdir(parents=True, exist_ok=True); y = CIK / 'silahlar.glb'
    bpy.ops.export_scene.gltf(filepath=str(y), export_format='GLB', export_animations=False, export_skins=False, export_morph=False, export_texcoords=False, export_attributes=False, export_extras=False,
                              export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_yup=True)
    paketle(y); v = y.read_bytes(); (CIK / 'silahlar.js').write_bytes(b'window.SILAHLAR_ASKER_GLB="%s";\n' % base64.b64encode(v))
    dogrula()

def dogrula():
    """Yazılan dosyayı Blender'dan bağımsız okur: ad, ölçü, üçgen, COLOR_0, malzeme."""
    v = (CIK / 'silahlar.glb').read_bytes(); n = struct.unpack('<I', v[12:16])[0]; j = json.loads(v[20:20 + n]); A = j['accessors']; top = kose = 0
    assert base64.b64decode((CIK / 'silahlar.js').read_bytes().split(b'"')[1]) == v, '.js ile .glb ayni degil'
    kok = [j['nodes'][i] for i in j['scenes'][0]['nodes']]; assert {k['name'] for k in kok} == {f.__name__ for f in TAKIM} and len(kok) == len(TAKIM), 'adlar'
    assert {m['name'] for m in j['materials']} <= set(MALZEME) and not j.get('images') and not j.get('textures'), 'malzeme'
    for f in TAKIM:
        k = next(q for q in kok if q['name'] == f.__name__); assert not {'translation', 'rotation', 'scale', 'matrix', 'children'} & set(k), k['name'] + ' donusum tasiyor'
        P = j['meshes'][k['mesh']]['primitives']; assert all('COLOR_0' in p['attributes'] and 'NORMAL' in p['attributes'] for p in P), k['name'] + ' COLOR_0'
        q = [A[p['attributes']['POSITION']] for p in P]; lo, hi = [min(a['min'][i] for a in q) for i in range(3)], [max(a['max'][i] for a in q) for i in range(3)]
        u = sum(A[p['indices']]['count'] for p in P) // 3; top += u; kose += sum(a['count'] for a in q)
        print('SILAH %-16s ucgen %4d kose %4d  en(x) %.3f boy(y) %.3f derin(z) %.3f  x[%.3f %.3f] y[%.3f %.3f] z[%.3f %.3f] %s' % (k['name'], u, sum(a['count'] for a in q), *(b - a for a, b in zip(lo, hi)), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
              '+'.join(j['materials'][p['material']]['name'] for p in P)))
        assert 150 <= u <= 900, k['name'] + ' ucgen siniri'
    print('TAMAM %d silah, %d ucgen, %d kose, %.1f KB glb, %.1f KB js' % (len(kok), top, kose, len(v) / 1024, (CIK / 'silahlar.js').stat().st_size / 1024), flush=True)
    if len(v) > EN_COK_KB * 1024: print('UYARI: dosya siniri asti')

# ---------- önizleme: yazılan .glb yeniden içeri alınır ----------
SAYFA = {   # ad: (görüntü eni birim, kameranın yüksekliği derece, [(silah, x, y, dönüş derece, eğim derece)])
    'levha': (3.2, 8, [('mizrak', -1.50, .30, 25), ('asa_kristal', -1.29, .42, 0), ('asa_dal', -1.05, .38, 0), ('sopa', -.84, .44, 0), ('buyuk_kilic', -.60, .29, 20), ('kilic', -.34, .43, 20), ('kilic_kutsal', -.10, .41, 20), ('balta', .13, .44, 12), ('topuz', .47, .52, 10),
                      ('hancer', .66, .60, 15), ('yay', .86, .54, 60), ('arbalet', 1.22, .62, 35), ('kalkan_yuvarlak', -1.10, -.55, 20), ('kalkan_uzun', -.66, -.50, 20), ('lavta', -.24, -.42, 20), ('kitap', .16, -.52, 0, 40), ('kure', .50, -.60, 0), ('arbalet', .88, -.52, 150), ('yay', 1.32, -.36, 110)]),
    'yakin-1': (1.42, 10, [('kilic', -.60, -.18, 25), ('kilic_kutsal', -.38, -.18, 25), ('buyuk_kilic', -.12, -.24, 25), ('balta', .14, -.10, 15), ('topuz', .45, -.14, 15), ('hancer', .61, .13, 20), ('hancer', .61, -.22, 200)]),
    'yakin-2': (1.60, 10, [('kalkan_yuvarlak', -.57, .22, 25), ('kalkan_yuvarlak', -.57, -.22, 205), ('kalkan_uzun', -.16, .02, 25), ('kalkan_uzun', .24, .02, 200), ('arbalet', .57, .22, 40), ('arbalet', .57, -.20, 160)]),
    'yakin-3': (1.45, 12, [('lavta', -.60, .10, 25), ('lavta', -.36, .10, 160), ('kitap', .02, .20, 15, 35), ('kure', .02, -.16, 0), ('yay', .32, 0, 60), ('yay', .54, 0, 115)]),
    'yakin-4': (1.80, 8, [('asa_kristal', -.74, -.02, 0), ('asa_kristal', -.50, -.02, 120), ('asa_dal', -.20, -.02, 0), ('asa_dal', .10, -.02, 120), ('sopa', .36, 0, 0), ('mizrak', .58, -.08, 25), ('mizrak', .76, -.08, 90)]),
    'oyun-acisi': (2.9, 42, [(a, -1.30 + .325 * i, y, 25) for sira, y in ((('mizrak', 'asa_kristal', 'asa_dal', 'sopa', 'buyuk_kilic', 'yay', 'balta', 'kilic', 'kilic_kutsal'), .42), (('topuz', 'hancer', 'kalkan_yuvarlak', 'kalkan_uzun', 'arbalet', 'lavta', 'kitap', 'kure'), -.45)) for i, a in enumerate(sira)]),
}

def onizle(sec=()):
    ONIZ.mkdir(parents=True, exist_ok=True)
    for ad, (en, yuk, dizim) in SAYFA.items():
        if sec and ad not in sec: continue
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(CIK / 'silahlar.glb')); sc = bpy.context.scene
        for m in bpy.data.materials:
            if not m.node_tree or m.name not in MALZEME: continue
            N = m.node_tree; p = next(q for q in N.nodes if q.type == 'BSDF_PRINCIPLED')
            if not p.inputs['Base Color'].is_linked:
                c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = bpy.data.meshes[0].color_attributes[0].name; N.links.new(c.outputs[0], p.inputs['Base Color'])
        ana = {o.name: o for o in sc.objects if o.type == 'MESH'}; kam = Matrix.Rotation(math.radians(90 - yuk), 4, 'X')
        for ad2, x, y, don, *eg in dizim:
            o = bpy.data.objects.new('k', ana[ad2].data); sc.collection.objects.link(o)
            o.matrix_world = Matrix.Translation(kam @ Vector((x, y, 0))) @ Matrix.Rotation(math.radians(eg[0] if eg else 0), 4, 'X') @ Matrix.Rotation(math.radians(don), 4, 'Z')
        for o in ana.values(): bpy.data.objects.remove(o)
        k = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); sc.collection.objects.link(k); k.data.type = 'ORTHO'; k.data.ortho_scale = en; k.matrix_world = kam @ Matrix.Translation((0, 0, 4)); sc.camera = k
        for guc, don, renk in ((2.7, (48, 12, 38), (1, .96, .88)), (.7, (60, 0, -70), (.78, .86, 1)), (1.0, (-60, 0, 160), (1, .92, .8))):
            g = bpy.data.lights.new('g', 'SUN'); g.energy, g.color = guc, renk; g.angle = .1; o = bpy.data.objects.new('g', g); o.rotation_euler = [math.radians(a) for a in don]; sc.collection.objects.link(o)
        w = bpy.data.worlds.new('d'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .47, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
        sc.render.engine = next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT') if e in {i.identifier for i in sc.render.bl_rna.properties['engine'].enum_items} or e == 'BLENDER_EEVEE_NEXT')
        sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'
        sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = 1600, 1000, str(ONIZ / f'{ad}.png'); bpy.ops.render.render(write_still=True)
        print('ONIZLEME', sc.render.filepath, flush=True)

if __name__ == '__main__':
    ne = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if not ne or 'uret' in ne: uret()
    if not ne or 'onizle' in ne: onizle([a for a in ne if a in SAYFA])
