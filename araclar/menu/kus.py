# Kızılgerdan: pencerenin dışına konan kuş. Model de hareket de burada hesaplanır (hazır model yok).
#   python araclar/agir.py blender araclar/menu/kus.py -- <gel|dur|bak|kac> <örnek> <çıktı klasörü> [kare,kare | hepsi] [büyütme]
# Sahne ve ışık pencere.py'den aynen gelir; dışarısı kameraya görünmez, pencere kuşu keser (holdout).
import bpy, sys, math, pathlib, tempfile, struct
import numpy as np
ek = sys.argv[sys.argv.index('--') + 1:]; KLIP, ORNEK, CIK = ek[0], int(ek[1]), pathlib.Path(ek[2]).resolve(); SEC = ek[3] if len(ek) > 3 else 'hepsi'; BUY = float(ek[4]) if len(ek) > 4 else 1
CIK.mkdir(parents=True, exist_ok=True)
D = pathlib.Path(__file__).resolve().parents[2] / 'gorseller/acilis/menu-taslak' / 'kus'; P = pathlib.Path(__file__).resolve().parent / 'pencere.py'
sys.argv = [sys.argv[0], '--', '1920', str(ORNEK)]
ortam = dict(__file__=str(P), __name__='pencere'); exec(compile(P.read_text(encoding='utf-8'), str(P), 'exec'), ortam)
S = bpy.context.scene; lin = ortam['lin']

OLCEK = .01 * 1.45                                # gövde santimetreyle yazıldı; ekranda okunsun diye 1,45 kat büyük
KON = np.array((.35, .42, 1.578))                 # ayakların bastığı yer
rg = np.random.default_rng(5)

# ───────── araçlar ─────────
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array(((1, 0, 0), (0, c, -s), (0, s, c)))
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array(((c, 0, -s), (0, 1, 0), (s, 0, c)))      # + : burun yukarı
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))
def birim(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def rodrig(R, w):                                  # dönüşün w kadarı (w dizi)
    a = math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)))
    if a < 1e-6: return np.repeat(np.eye(3)[None], len(w), 0)
    k = np.array((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1])) / (2 * math.sin(a))
    K = np.array(((0, -k[2], k[1]), (k[2], 0, -k[0]), (-k[1], k[0], 0))); t = (w * a)[:, None, None]
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * (K @ K)

# ───────── gövde yüzeyi: (x boyuna, θ sırttan aşağı) ─────────
IST = np.array((                                  # x, orta z, yarı yükseklik, yarı genişlik
    (-3.7, .42, .22, .3), (-3.1, .32, .75, .78), (-2.1, .1, 1.5, 1.4), (-.9, -.05, 2.05, 1.95), (.3, -.1, 2.25, 2.15), (1.3, .02, 2.1, 2.0),
    (2.1, .3, 1.8, 1.72), (2.8, .62, 1.55, 1.47), (3.5, .84, 1.42, 1.34), (4.1, .9, 1.2, 1.12), (4.55, .86, .86, .8), (4.85, .8, .5, .46), (5.0, .78, .24, .22)))
N = 500; XS = np.linspace(IST[0, 0], IST[-1, 0], N)
def yumusat(k, g=17): c = np.exp(-np.linspace(-2, 2, g) ** 2); c /= c.sum(); y = np.interp(XS, IST[:, 0], IST[:, k]); return np.convolve(np.pad(y, g // 2, 'edge'), c, 'valid')
ZC, HH, WW = yumusat(1), yumusat(2), yumusat(3)
class Yuzey:
    def __init__(s, p):
        Rb = Rz(p['yaw']) @ Ry(p['pitch']) @ Rx(p['roll']); s.Rb = Rb
        H = Rz(p['yaw'] + p['hy']) @ Ry(p['hp']) @ Rx(p['hr'])
        w = ss(1.0, 3.3, XS); s.R = rodrig(Rb.T @ H, w)
        d = np.zeros((N, 3)); d[1:, 0] = np.diff(XS); d[1:, 2] = np.diff(ZC)
        c = np.cumsum(np.einsum('nij,nj->ni', s.R, d), 0); i0 = np.searchsorted(XS, 1.0); s.C = c - c[i0] + np.array((XS[i0], 0, ZC[i0]))
        kab = 1 + p['kabar'] * (1 - ss(2.2, 3.6, XS)) * ss(-3.6, -2.4, XS) + p['nefes'] * np.exp(-((XS - .6) / 1.6) ** 2)
        s.h, s.w = HH * kab, WW * kab
    def __call__(s, x, th, kalk=0, enaz=0):
        x = np.asarray(x, float); th = np.asarray(th, float); f = np.clip((x - XS[0]) / (XS[-1] - XS[0]) * (N - 1), 0, N - 1); i = np.minimum(f.astype(int), N - 2); u = (f - i)[..., None]
        C = s.C[i] * (1 - u) + s.C[i + 1] * u; ta = np.minimum(x - XS[0], 0)
        h = np.maximum(s.h[i], enaz) + kalk; w = np.maximum(s.w[i], enaz) + kalk; ct = np.cos(th)
        y = np.stack((ta, w * np.sin(th), h * ct * np.where(ct < 0, 1.04, .98)), -1)
        return C + np.einsum('...ij,...j->...i', s.R[i], y)
    def kati(s, x, yer): i = int(np.clip(np.searchsorted(XS, x), 0, N - 1)); return s.C[i] + np.asarray(yer, float) @ s.R[i].T

# ───────── renkler ─────────
KAHVE, TURUNCU, GRI, KARIN, YAN, TELEK, UC = (np.array(lin(h)[:3]) for h in ('#67593f', '#bd7652', '#7d8688', '#d8d2c4', '#a3926f', '#4b3f2d', '#8c7a57'))
def kar_(a, b, t): t = np.asarray(t)[..., None]; return a * (1 - t) + b * t
def govde_renk(x, th):
    a = np.degrees(np.abs((th + np.pi) % (2 * np.pi) - np.pi))   # 0 sırt, 180 karın
    r = np.broadcast_to(KAHVE, x.shape + (3,)).copy()
    r = kar_(r, YAN, ss(95, 125, a) * (1 - ss(.6, 1.6, x)))
    r = kar_(r, KARIN, ss(128, 152, a) * (1 - ss(.1, .9, x)))
    sinir = np.interp(x, (.0, .5, 1.2, 2.2, 3.0, 3.7, 4.2, 4.6), (172, 134, 102, 84, 74, 58, 34, 0))      # turuncunun üst kıyısı
    r = kar_(r, GRI, ss(sinir - 26, sinir - 12, a) * ss(.7, 1.6, x) * (1 - ss(4.2, 4.6, x)) * .85)
    return kar_(r, TURUNCU, ss(sinir - 5, sinir + 7, a) * ss(.25, 1.0, x))

# ───────── parçalar: her biri (duruş → köşeler); yüzler ve renkler bir kez ─────────
YUZ, RENK, MADDE, URET = [], [], [], []; say = 0
def ekle(uret, n, yuz, renk, madde=0):
    global say; yuz = np.asarray(yuz); YUZ.extend((yuz + say).tolist()); MADDE.extend([madde] * len(yuz)); RENK.append(np.broadcast_to(renk, (n, 3))); URET.append(uret); say += n
# 1) alttaki dolgu gövde
nx, nt = 60, 32; gx, gt = np.meshgrid(np.linspace(-3.68, 4.99, nx), np.linspace(0, 2 * np.pi, nt, endpoint=False), indexing='ij'); gx, gt = gx.ravel(), gt.ravel()
fy = [(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(nx - 1) for j in range(nt)]
ekle(lambda p, Y: Y(gx, gt, -.06), nx * nt, fy, govde_renk(gx, gt) * np.where(gx > 3.2, .95, .8)[:, None])
# 2) gövde tüyleri: arkaya yatan küçük yapraklar
GOZ = (3.98, math.radians(72))
def tuyler(n):
    x = rg.uniform(-3.5, 4.75, n * 3); ag = np.interp(x, XS, (HH + WW) / 2) * np.interp(x, (2, 4.7), (1, 2.6)); x = x[rg.random(n * 3) < ag / ag.max()][:n]; n = len(x); th = rg.uniform(-np.pi, np.pi, n)
    r = np.interp(x, XS, (HH + WW) / 2); uz = np.hypot(x - GOZ[0], (np.abs(th) - GOZ[1]) * 1.15); k = (uz > .27) & ~((uz < .62) & (x > GOZ[0])); x, th, r = x[k], th[k], r[k]; n = len(x)
    L = np.interp(x, (-3, 0, 2, 3.5, 4.7), (1.25, 1.2, .8, .46, .22)) * rg.uniform(.8, 1.25, n); G = L * rg.uniform(.24, .36, n); kalk = L * rg.uniform(.03, .15, n) * np.where(np.abs(th) > 2, 1.3, 1); yon = rg.normal(0, .12, n)
    renk = govde_renk(x + rg.normal(0, .1, n), th + rg.normal(0, .05, n)) * rg.uniform(.82, 1.16, (n, 1))
    def uret(p, Y):
        o = []
        for t, g in ((0, .35), (.45, 1), (.8, .75), (1, .12)):
            xx = x - L * t; hh = .02 + kalk * t ** 1.4
            for s in (-1, 1): o.append(Y(xx, th + yon * t * L / r + s * g * G / np.maximum(np.interp(xx, XS, (HH + WW) / 2), .5), hh))
        return np.stack(o, 1).reshape(-1, 3)
    yuz = [(8 * i + 2 * k, 8 * i + 2 * k + 1, 8 * i + 2 * k + 3, 8 * i + 2 * k + 2) for i in range(n) for k in range(3)]
    rk = np.repeat(renk[:, None], 8, 1); rk[:, :2] *= .72; rk[:, 6:] *= 1.12; ekle(uret, n * 8, yuz, rk.reshape(-1, 3))
tuyler(3600)
# 3) telekler: K duraklı, üç köşeli şerit
K = 7; TT = np.linspace(0, 1, K); GP = np.array((.45, .8, .98, 1, .95, .74, .2))
SY = [(3 * k + j, 3 * k + j + 1, 3 * k + j + 4, 3 * k + j + 3) for k in range(K - 1) for j in (0, 1)]
def serit(orta, en, nor, bombe=.12):              # orta (n,K,3), en (n,K,3: yarı genişlik yöneyi), nor: kabarıklık yönü
    return np.stack((orta - en, orta + nor * np.linalg.norm(en, axis=-1, keepdims=True) * bombe, orta + en), 2).reshape(-1, 3)
def telek_renk(n, taban, kenar, dis=2):
    c = np.empty((n, K, 3, 3)); c[:] = taban; c[:, :, dis] = taban * .5 + kenar * .5; c[:, -1] = c[:, -1] * .5 + kenar * .5; c[:, :, 1] *= .75; return (c * rg.uniform(.85, 1.12, (n, 1, 1, 1))).reshape(-1, 3)
def cok(n): return [tuple(i * K * 3 + v for v in f) for i in range(n) for f in SY]
# kuyruk
nk = 12; ki = np.linspace(-1, 1, nk)
def kuyruk(p, Y):
    kok = np.array((-3.0, 0, .55)); a = ki * p['yelpaze'] * .5; Rk = Ry(-p['kuyruk'])
    yon = np.stack((-np.cos(a), np.sin(a), 0 * a), -1); L = 5.6 - .25 * (1 - np.abs(ki)) ; kat = -.05 * np.abs(ki)
    orta = kok + (np.stack((0 * ki, ki * .32, kat), -1)[:, None] + yon[:, None] * (L[:, None] * TT)[..., None] + np.array((0, 0, -.25)) * (TT ** 2)[None, :, None]) @ Rk.T
    en = np.stack((np.sin(a), np.cos(a), 0 * a - .06 * ki), -1)[:, None] * (.42 * GP)[None, :, None] @ Rk.T
    return serit(orta, en, Rk[:, 2])
ekle(kuyruk, nk * K * 3, cok(nk), telek_renk(nk, TELEK * 1.05, UC, 2), 1)
# kanat: açık duruş kanat düzleminde (a dışa, b öne), kapalı duruş gövdenin yanında (x, θ)
def satir(ad, n, base, yon, L, G, fx0, ft0, fx1, ft1, kat, el, taban, kenar):
    f = lambda v: np.linspace(v[0], v[1], n) if isinstance(v, tuple) else np.full(n, float(v)); b0 = np.array(base[0]); b1 = np.array(base[1]); t = np.linspace(0, 1, n)[:, None]
    base = b0 + (b1 - b0) * t; yon = np.radians(f(yon)); L, G = f(L), f(G); fx0, ft0, fx1, ft1 = f(fx0), np.radians(f(ft0)), f(fx1), np.radians(f(ft1)); el = f(el); kt = kat + np.linspace(0, .05, n)
    for s in (-1, 1):
        def uret(p, Y, s=s):
            f_, e = p['ac'], p['uz']; om = np.array((1.35, s * 1.5, .75))
            cv = lambda ph: (np.stack((0 * ph, s * np.cos(ph), np.sin(ph)), -1), np.stack((0 * ph, -s * np.sin(ph), np.cos(ph)), -1))
            def cer(ph, tw):
                o, m = cv(ph); b = np.array((1., 0, 0)) * np.cos(tw)[..., None] + m * np.sin(tw)[..., None]; q = m * np.cos(tw)[..., None] - np.array((1., 0, 0)) * np.sin(tw)[..., None]; ile = p['ileri']; o2 = o * math.cos(ile) + b * math.sin(ile); b2 = b * math.cos(ile) - o * math.sin(ile); return o2, b2, q
            A = np.zeros(n); oa, ba, qa = cer(A + p['cirp'], A + p['burk']); oh, bh, qh = cer(p['cirp'] + p['uc'] * el, A + p['burk'] * (1 + .4 * el))
            BL = np.array((3.1 * (.6 + .4 * e), .45)); w = om + oa * BL[0] + ba * BL[1]
            a = base[:, 0] * (.6 + .4 * e); bb = base[:, 1]; ic = om + oa * a[:, None] + ba * bb[:, None]; dis = w + oh * (a - BL[0])[:, None] + bh * (bb - BL[1])[:, None]; q0 = np.where((el > 0)[:, None], dis, ic)
            yy = yon - np.radians(62) * (1 - e) * el; o_, b_, n_ = oh, bh, qh; d = o_ * np.sin(yy)[:, None] - b_ * np.cos(yy)[:, None]; yan = o_ * np.cos(yy)[:, None] + b_ * np.sin(yy)[:, None]
            ac = q0[:, None] + n_[:, None] * kt[:, None, None] + d[:, None] * (L[:, None] * TT)[..., None] + n_[:, None] * (p['egil'] * L[:, None] * TT ** 2 * (.3 + el[:, None]))[..., None]
            acen = yan[:, None] * (G[:, None] * GP)[..., None]
            X = fx0[:, None] + (fx1 - fx0)[:, None] * TT; T = ft0[:, None] + (ft1 - ft0)[:, None] * TT; kal = .03 + (.09 + kt[:, None]) * np.minimum(1, TT * 2.2); kp = Y(X, s * T, kal, 1.0); kp2 = Y(X, s * (T - .1), kal, 1.0)
            kpen = birim(kp2 - kp) * (G[:, None] * GP * .9)[..., None]; dn = birim(np.cross(np.gradient(kp, axis=1), kpen)) * s * -1
            return serit(kp * (1 - f_) + ac * f_, (kpen * (1 - f_) + acen * f_), dn * (1 - f_) + n_[:, None] * f_)
        ekle(uret, n * K * 3, cok(n), telek_renk(n, taban, kenar, 2), 1)
#      ad        n   açık taban (a,b)              yön°      uzunluk    yarı en   kapalı: x0       θ0        x1          θ1       kat   el
satir('birinci', 9, ((3.2, .3), (5.0, .25)), (14, 74), (4.5, 5.6), (.44, .36), (.4, .9), (92, 104), (-3.6, -5.6), (62, 72), .02, (.25, 1), TELEK, UC)
satir('ikinci', 7, ((.5, -.35), (2.9, .2)), (-4, 10), (3.7, 4.3), .5, (.3, .9), (52, 88), (-3.2, -3.9), (42, 60), .06, (0, .2), TELEK * 1.1, UC)
satir('ucuncul', 3, ((-.1, -.4), (.5, -.35)), (-10, -4), (3.0, 3.6), .55, (.4, .5), (40, 50), (-2.4, -3.2), (32, 40), .11, 0, TELEK * 1.2, UC)
satir('ortu1', 13, ((.1, .1), (4.7, .4)), (0, 50), (1.9, 1.7), .42, (.7, 1.35), (40, 100), (-1.0, -.7), (44, 84), .14, (0, 1), KAHVE * .85, UC * 1.15)
satir('ortu2', 12, ((.1, .45), (4.4, .6)), (0, 40), (1.3, 1.0), .38, (1.0, 1.4), (38, 98), (.0, .25), (38, 88), .19, (0, 1), KAHVE, UC)
satir('ortu3', 11, ((.0, .8), (4.0, .78)), (0, 34), (1.0, .7), .36, (1.2, 1.6), (40, 96), (.35, .7), (42, 90), .23, (0, 1), KAHVE * 1.05, KAHVE * 1.2)
satir('alt1', 12, ((.2, .35), (4.6, .45)), (0, 50), (2.0, 1.6), .45, (.6, .9), (50, 90), (-1.0, -.7), (50, 80), -.05, (0, 1), YAN, KARIN)
satir('alt2', 10, ((.1, .85), (4.2, .75)), (0, 40), (1.1, .8), .4, (.9, 1.2), (50, 90), (.2, .3), (50, 80), -.03, (0, 1), YAN * 1.1, KARIN)
# 4) gaga, göz, göz halkası (başa bağlı)
def kure(n=10, m=14): 
    v = [(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)) for a in np.linspace(.01, math.pi - .01, n) for b in np.linspace(0, 2 * math.pi, m, endpoint=False)]; return np.array(v), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
kv, kf = kure()
for s in (-1, 1): 
    def goz(p, Y, s=s): m = Y(GOZ[0], s * GOZ[1], -.07); return m + kv * np.array((.235, .235, .235)) * (1, 1, p['goz'])
    ekle(goz, len(kv), kf, np.array((.004, .0035, .003)), 2)
gv, gf = [], []
for i, t in enumerate(np.linspace(0, 1, 7)):
    for j in range(8): b = 2 * math.pi * j / 8; r = (1 - t) ** .8 * .2 + .012; gv.append((t * 1.25, math.cos(b) * r * .85, math.sin(b) * r - .09 * t * t))
gf = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(6) for j in range(8)]; gv = np.array(gv)
ekle(lambda p, Y: Y.kati(4.88, (0, 0, 0)) + gv @ Y.R[-1].T, len(gv), gf, np.array(lin('#2b2522')[:3]), 3)
# 5) bacaklar: ayak dünyada sabit, kalça gövdede
def boru(a, b, r0, r1, m=7):
    d = birim(b - a); u = birim(np.cross(d, (.3, 1, .2))); v = np.cross(d, u); an = np.linspace(0, 2 * np.pi, m, endpoint=False)[:, None]; c = u * np.cos(an) + v * np.sin(an); return np.concatenate((a + c * r0, b + c * r1))
bf = lambda m=7: [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)]
BACAK = np.array(lin('#5a4136')[:3])
def eklem(h, a, L1, L2, on):                       # iki kemikli bacak: dirsek arkaya
    d = a - h; l = min(np.linalg.norm(d), L1 + L2 - .01); d = d / np.linalg.norm(d); c = (L1 * L1 + l * l - L2 * L2) / (2 * l); s = math.sqrt(max(0, L1 * L1 - c * c)); y = birim(-on - d * np.dot(-on, d)); return h + d * c + y * s
for s in (-1, 1):
    def nokta(p, s=s):
        yz = Rz(p['yaw']); ters = p['Rb'].T; ay = p['yer'] + yz @ np.array((.55, s * .75, 0)) ; ay = ters @ (ay - p['kok']); cek = np.array((-2.3, s * .8, -1.9)); a = ay * (1 - p['cek']) + cek * p['cek']
        h = np.array((-.7, s * .85, -1.15)); k = eklem(h, a, 2.0, 2.55, ters @ yz @ np.array((1., 0, 0))); return h, k, a, ters @ yz
    ekle(lambda p, Y, f=nokta: (lambda q: boru(q[0], q[1], 1.0, .17))(f(p)), 14, bf(), YAN * .9)
    ekle(lambda p, Y, f=nokta: (lambda q: boru(q[1], q[2], .085, .075))(f(p)), 14, bf(), BACAK, 3)
    for ac_, u in ((-.5, 1.0), (0, 1.25), (.5, 1.0), (math.pi, .85)):
        def parmak(p, Y, f=nokta, ac_=ac_, u=u):
            h, k, a, yz = f(p); d = np.array((math.cos(ac_) * u, math.sin(ac_) * u, 0)); d = yz @ d * (1 - p['cek']) + np.array((-.8, .1 * ac_, .1)) * p['cek']; return boru(a, a + d, .075, .04)
        ekle(parmak, 14, bf(), BACAK, 3)
RENK = np.concatenate(RENK)

# ───────── duruşlar ─────────
g = math.radians
OTUR = dict(yaw=g(222), pitch=g(47), roll=0., hy=g(-8), hp=g(2), hr=0., kabar=.06, nefes=0., yelpaze=g(13), kuyruk=g(31), ac=0., uz=1., cirp=0., uc=0., burk=0., ileri=0., egil=0., goz=1., cek=0., yuk=3.95, yer=KON / OLCEK)
def anahtar(t, kl):                                # (an, değer) çiftleri; arası yumuşak
    ts = [k[0] for k in kl]
    if t <= ts[0]: return kl[0][1]
    for (a, x), (b, y) in zip(kl, kl[1:]):
        if t < b: return x + (y - x) * float(ss(a, b, t))
    return kl[-1][1]
def basla(t, olay, ilk, sure=.085):                # kesik kesik baş dönüşleri: (an, dönüş, eğim, yatış)
    v = np.array(ilk, float)
    for a, *h in olay: v = v + (np.array(h, float) - v) * float(ss(a, a + sure, t))
    return v
DON = (-8, 2, 0)
def dur(t):
    p = dict(OTUR); T = 4.0
    b = basla(t, ((.5, 68, 4, 0), (1.17, 30, -14, 12), (1.67, -24, 6, -4), (2.75, -16, 13, 8), (3.08, 14, 3, 0), (3.6, *DON)), DON); p['hy'], p['hp'], p['hr'] = map(g, b)
    p['nefes'] = .018 * math.sin(2 * math.pi * t * 6 / T); p['yuk'] += .05 * math.sin(2 * math.pi * t * 6 / T)
    fl = anahtar(t, ((2.2, 0), (2.28, 1), (2.42, -.25), (2.55, 0))); p['kuyruk'] += g(24) * fl; p['yelpaze'] += g(12) * abs(fl)
    bo = anahtar(t, ((1.1, 0), (1.22, 1), (1.7, 1), (1.8, 0))); p['pitch'] -= g(9) * bo; p['yuk'] -= .2 * bo
    bo = anahtar(t, ((2.17, 0), (2.27, 1), (2.45, 0))); p['pitch'] -= g(8) * bo; p['yuk'] -= .3 * bo
    p['goz'] = 1 - .85 * anahtar(t, ((.42, 0), (.5, 1), (.62, 0))); return p
def bak(t):
    p = dict(OTUR); b = basla(t, ((.08, 24, 0, 0), (.5, 27, -4, 12)), DON); p['hy'], p['hp'], p['hr'] = map(g, b); p['nefes'] = .018 * math.sin(2 * math.pi * t * 1.5)
    bo = anahtar(t, ((.05, 0), (.17, 1))); p['yuk'] += .22 * bo; p['kabar'] -= .035 * bo; p['pitch'] += g(4) * bo; return p
def kanat(p, faz, gen, orta, ac=1.):                # faz 0 → yukarıda, yarısı aşağı vuruş
    c = math.cos(2 * math.pi * faz); s_ = math.sin(2 * math.pi * faz); p['cirp'] = g(orta) + g(gen) * c; p['uc'] = g(-26) * -s_ ; p['burk'] = g(-20) * s_; p['uz'] = 1 - .55 * max(0, -s_) ** 1.5; p['egil'] = .16 * s_; p['ac'] = ac; p['ileri'] = g(6 - 14 * c)
TI = .70                                           # konma anı
def gel(t):
    p = dict(OTUR); u = min(1, t / TI); k = (1 - u) ** 1.55; son = KON + np.array((0, 0, 0)); bas = np.array((1.34, 2.4, 2.36))
    yer = son + (bas - son) * k + np.array((.10, 0, -.13)) * math.sin(math.pi * min(1, u)) * (1 - u) ** .3
    kon = float(ss(TI - .06, TI + .02, t)); p['yer'] = (yer if u < 1 else son) / OLCEK
    fl = float(ss(TI - .34, TI - .06, t)); sk = float(ss(TI - .01, TI + .13, t))      # kabarıp frenleme, sonra oturma
    p['yaw'] = g(238) * (1 - sk) + OTUR['yaw'] * sk; p['pitch'] = (g(12) * (1 - fl) + g(62) * fl) * (1 - sk) + OTUR['pitch'] * sk; p['roll'] = g(16) * math.sin(math.pi * u) * (1 - fl)
    p['kabar'] = -.10 * (1 - sk) + .06 * sk; p['yelpaze'] = (g(14) + g(66) * fl) * (1 - sk) + OTUR['yelpaze'] * sk; p['kuyruk'] = (g(2) + g(40) * fl) * (1 - sk) + OTUR['kuyruk'] * sk
    kanat(p, t * 10.2 + .35, 52 + 8 * fl, 14 + 8 * fl, 1 - float(ss(TI + .01, TI + .13, t))); p['cek'] = 1 - float(ss(TI - .22, TI - .05, t))
    p['yuk'] += anahtar(t, ((TI - .02, .25), (TI + .05, -.75), (TI + .13, .14), (TI + .2, 0))); p['hy'], p['hp'] = g(-8) * sk, g(2) - g(8) * (1 - sk); return p
def kac(t):
    p = dict(OTUR); S0 = .15; q = max(0, t - S0); son = KON; T = .77
    u = min(1, q / T) ** 1.32; P0, P1, P2 = son, np.array((.18, .85, 2.02)), np.array((-1.85, 4.3, 3.05)); yer = P0 * (1 - u) ** 2 + 2 * P1 * u * (1 - u) + P2 * u * u; p['yer'] = yer / OLCEK
    ca = anahtar(t, ((0, 0), (.09, 1), (.13, 1), (S0 + .05, 0))); p['yuk'] -= 1.15 * ca; p['pitch'] -= g(16) * ca; ug = float(ss(S0 - .03, S0 + .08, t)); don = float(ss(S0 - .04, S0 + .2, t))
    p['yaw'] = OTUR['yaw'] + (g(118) - OTUR['yaw']) * don; p['pitch'] = p['pitch'] * (1 - don) + don * (g(48) - g(26) * float(ss(S0 + .1, S0 + .5, t))); p['roll'] = -g(38) * math.sin(math.pi * don)
    b = basla(t, ((.0, 30, 6, 0), (.1, -20, 14, 0)), DON, .05); p['hy'], p['hp'], p['hr'] = g(b[0]) * (1 - don), g(b[1]), 0; p['kabar'] = .06 - .16 * ug
    p['yelpaze'] = OTUR['yelpaze'] + g(48) * math.sin(math.pi * min(1, max(0, (t - .08) / .4))); p['kuyruk'] = OTUR['kuyruk'] * (1 - ug) + g(3) * ug - g(14) * ca; p['cek'] = float(ss(S0 + .03, S0 + .17, t))
    kanat(p, (t - .15) * 11.2, 58 - 8 * ug * min(1, q * 2), 14, float(ss(.07, .16, t))); return p
KLIPLER = dict(gel=(gel, 24, 22, 0), dur=(dur, 12, 48, 1), bak=(bak, 24, 24, 0), kac=(kac, 24, 23, 0)); fn, FPS, KARE, _ = KLIPLER[KLIP]
def kur(t):
    p = fn(t % 4 if KLIP == 'dur' else max(0, t)); Y = Yuzey(p); p['Rb'] = Y.Rb; p['kok'] = np.array(p['yer']) + np.array((0, 0, p['yuk'])) + Rz(p['yaw']) @ np.array((.75, 0, 0))
    return (np.concatenate([f(p, Y).reshape(-1, 3) for f in URET]) @ Y.Rb.T + p['kok']) * OLCEK

# ───────── ağ, malzeme ─────────
me = bpy.data.meshes.new('kus'); v0 = kur(0); me.from_pydata(v0.tolist(), [], YUZ); me.shade_smooth(); kus = bpy.data.objects.new('kus', me); S.collection.objects.link(kus)
at = me.color_attributes.new('renk', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate((np.clip(RENK, 0, 1), np.ones((len(RENK), 1))), 1).ravel().astype('f'))
def mad(ad, puruz, gecir=0, sheen=0, parlak=.3):
    m = bpy.data.materials.new(ad); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = puruz; b.inputs['Specular IOR Level'].default_value = parlak; b.inputs['Sheen Weight'].default_value = sheen
    a = n.new('ShaderNodeAttribute'); a.attribute_name = 'renk'; l.new(a.outputs['Color'], b.inputs['Base Color'])
    if gecir: t = n.new('ShaderNodeBsdfTranslucent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = gecir; l.new(a.outputs['Color'], t.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(t.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n['Material Output'].inputs[0])
    me.materials.append(m)
mad('tuy', .85, .18, .15, .15); mad('telek', .7, .3, 0, .2); mad('goz', .06, 0, 0, .6); mad('gaga', .7)
me.polygons.foreach_set('material_index', MADDE)
ARA = 8; onb = pathlib.Path(tempfile.gettempdir()) / f'kus-{KLIP}-{CIK.name}.pc2'; BAS = 2                       # her karede 8 ara duruş; hareket bulanıklığı bunlardan
with open(onb, 'wb') as f:
    n = (KARE + 2 * BAS) * ARA; f.write(b'POINTCACHE2\0' + struct.pack('<iiffi', 1, len(v0), 0., 1., n))
    for i in range(n): f.write(kur((i / ARA - BAS) / FPS).astype('<f4').tobytes())
mc = kus.modifiers.new('onbellek', 'MESH_CACHE'); mc.cache_format = 'PC2'; mc.filepath = str(onb); mc.frame_start = -BAS; mc.frame_scale = ARA; mc.interpolation = 'LINEAR'

# ───────── yalnız kuşa düşen iki ışık: kardan yansıyan soğuk dolgu, içerideki mumun sıcak kenarı ─────────
kol = bpy.data.collections.new('kus'); kol.objects.link(kus)
def isik(yer, hedef, guc, boy, renk):
    from mathutils import Vector
    a = bpy.data.lights.new('kusI', 'AREA'); a.energy = guc; a.size = boy; a.color = renk; o = bpy.data.objects.new('kusI', a); o.location = yer; o.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); o.light_linking.receiver_collection = kol
    kose = bpy.data.collections.new('golge'); kose.objects.link(kus); o.light_linking.blocker_collection = kose     # gölgeyi yalnız kuş yapar
isik((-1.3, -1.2, 2.2), (.3, .5, 1.65), 8.5, 1.4, (.80, .90, 1)); isik((1.25, .15, 1.75), (.35, .45, 1.66), 2.6, .15, (1, .55, .22))

# ───────── sahne: yalnızca kuş görünür, pencere keser ─────────
for o in S.objects:
    if o is kus or o.type != 'MESH': continue
    if o.name.split('.')[0] in ('duvar', 'sira', 'sove', 'denizlik', 'dograma', 'kayit'): o.is_holdout = True
    else: o.visible_camera = False
bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = 'karOnu'; o.scale = (1.6, .03, .06); o.location = (0, .385, 1.573 - .03); o.is_holdout = True; o.visible_shadow = o.visible_diffuse = False      # pervazdaki karın ön yüzü: kuyruk aşağı inince önünde kalmasın
S.camera = ortam['K']['a']; S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '8'
S.render.fps = FPS; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .62 if FPS == 24 else .3; kus.cycles.use_motion_blur = True; kus.cycles.use_deform_motion = True; kus.cycles.motion_steps = 4
S.render.use_persistent_data = True; S.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
RECT = dict(gel=(.676, .33, .860, .675), dur=(.712, .52, .795, .67), bak=(.712, .52, .795, .67), kac=(.492, .20, .80, .675))[KLIP]   # x0,y0,x1,y1 (üstten)
px = [round(RECT[0] * 1920), round(RECT[1] * 1080), round(RECT[2] * 1920), round(RECT[3] * 1080)]
r = S.render; r.resolution_x, r.resolution_y = round(1920 * BUY), round(1080 * BUY); r.use_border = r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (px[0] + .01) / 1920, (px[2] + .01) / 1920, 1 - (px[3] - .01) / 1080, 1 - (px[1] - .01) / 1080
(CIK / f'{KLIP}.txt').write_text(' '.join(map(str, px + [FPS, KARE])))
for i in range(KARE) if SEC == 'hepsi' else map(int, SEC.split(',')):
    S.frame_set(i); r.filepath = str(CIK / f'{KLIP}-{i:02d}.png'); bpy.ops.render.render(write_still=True)
