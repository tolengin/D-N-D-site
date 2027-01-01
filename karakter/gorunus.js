/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — KARAKTERİN GÖRÜNÜŞÜ (2027-01-01): boy, yapı, kılık, baş, yüz, kulak, sakal, renkler, türe özgü parçalar.
   Oyunu ve ekranı tanımaz. Kendi modellerimizin iskeleti birebir aynıdır: bir gövdeye başka bir modelin başı takılır, noktalar kaydırılır,
   ten / saç / göz renkleri modelin kendi renginden ayrılıp yenisiyle değişir, boynuz ve gaga gibi parçalar burada kurulur.
     GORUNUS.coz(yazi) → { boy, yapi, … } ya da null · yaz(g) → '175.4.0.…' (kâğıtta ve ağda duran hâli; yalnız sayı) · temiz(yazi)
     hazir(tur, sinif, look) türün başlangıç görünüşü · uydur(g, tur) türün izin verdiği sınırlara çeker · rastgele(tur, sinif)
     dosya(g, look) gövdenin modeli · bas(g) başın modeli · olcek(g) savaştaki ve ekrandaki büyüklük çarpanı
     isle(T, D, g, ad, sahneB) iskelet.js'in kalıbı kurulurken ağı değiştirir; D'deki diziler yerinde değişir, nokta sayısını döndürür
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
const KILIK = [['fighter', 'Savaşçı zırhı'], ['paladin', 'Şövalye zırhı'], ['monk', 'Keşiş giysisi'], ['wizard', 'Büyücü cübbesi'], ['warlock', 'Koyu pelerin']];
const BAS = [['fighter', 'Kısa saç, yara izi'], ['paladin', 'Dalgalı saç, kısa sakal'], ['monk', 'Topuz'], ['warlock', 'Arkaya taranmış'], ['wizard', 'Şapka, uzun ak sakal'], ['paladin_k', 'Yana düşen kâkül'], ['monk_k', 'Kazınmış']];
const YUZ = ['Olağan', 'İnce', 'Köşeli', 'Yuvarlak', 'Uzun'], BURUN = ['Küçük', 'Orta', 'Büyük'], KULAK = ['Yuvarlak', 'Sivri', 'Uzun sivri'], SAKAL = ['Başın kendi hâli', 'Uzun sakal', 'Örgülü sakal'];
const EK = ['Yok', 'Kıvrık boynuz', 'Düz boynuz', 'Alt dişler', 'Ejder başı', 'Baykuş başı'];
const TEN = ['#f0d3c0', '#dfa988', '#d29a78', '#b77b55', '#8d5a3b', '#5d3a28', '#dcd3d6', '#8fa06a', '#5f7f5c', '#a5525a', '#7b6aa8', '#8d97a3', '#b0793c', '#3f6f86', '#a98e6d', '#d9cfbd'];
const SAC = ['#1f1a1c', '#3b2a22', '#6b4429', '#9a5a2c', '#c79f52', '#e3cf9a', '#7a3222', '#8b8b90', '#e6e5e1', '#27405e', '#3d5a3a', '#6b3f78'];
const GOZ = ['#4d3b2c', '#5b86a8', '#5f8f58', '#8a8f96', '#c98a2b', '#b3262e', '#8f5bd0', '#e0c65a'];
const TEN_AD = ['Açık', 'Pembemsi', 'Buğday', 'Esmer', 'Koyu esmer', 'Çok koyu', 'Solgun', 'Açık yeşil', 'Yeşil', 'Kızıl', 'Mor', 'Taş grisi', 'Bronz', 'Mavi', 'Kum', 'Fildişi'];
const SAC_AD = ['Siyah', 'Koyu kahve', 'Kahverengi', 'Kestane', 'Sarı', 'Açık sarı', 'Kızıl', 'Kır', 'Ak', 'Gece mavisi', 'Yosun yeşili', 'Mor'], GOZ_AD = ['Kahverengi', 'Mavi', 'Yeşil', 'Gri', 'Kehribar', 'Kırmızı', 'Mor', 'Altın'];
const ALAN = [['boy', 80, 250], ['yapi', 0, 8], ['kilik', 0, KILIK.length - 1], ['bas', 0, BAS.length - 1], ['yuz', 0, 4], ['burun', 0, 2], ['kulak', 0, 2], ['sakal', 0, 2], ['ten', 0, TEN.length - 1], ['sac', 0, SAC.length - 1], ['goz', 0, GOZ.length - 1], ['ek', 0, EK.length - 1]];
// Tür: boy [en az, en çok, olağan] cm, başlangıç yapısı ve rengi, hangi tenler ve ekler seçilebilir
const INSAN = [0, 1, 2, 3, 4, 5], TUR = {
  Human: { boy: [150, 200, 175], ten: INSAN }, Elf: { boy: [165, 210, 188], yapi: 3, kulak: 2, yuz: 1, ten: [...INSAN, 6, 11] }, Dwarf: { boy: [118, 150, 135], yapi: 7, sakal: 1, yuz: 2, burun: 2, ten: INSAN },
  Halfling: { boy: [85, 112, 98], yapi: 5, yuz: 3, ten: INSAN }, Gnome: { boy: [90, 120, 105], yapi: 4, yuz: 3, burun: 2, kulak: 1, ten: INSAN }, Dragonborn: { boy: [175, 220, 198], yapi: 6, goz: 7, ten: [9, 13, 8, 12, 11, 15], ek: [4], sacsiz: 1 },
  Goliath: { boy: [205, 245, 225], yapi: 7, yuz: 2, ten: [11, 6, 14, ...INSAN] }, Orc: { boy: [175, 215, 195], yapi: 7, yuz: 2, kulak: 1, ten: [8, 7, 11, 4], ek: [3, 0] }, Tiefling: { boy: [155, 198, 176], kulak: 1, goz: 7, ten: [9, 10, 13, ...INSAN], ek: [1, 2] },
  Dhampir: { boy: [155, 200, 178], yapi: 3, kulak: 1, goz: 5, yuz: 1, ten: [6, 0, 1, 11, 4] }, Owlfolk: { boy: [150, 190, 168], yapi: 3, goz: 4, ten: [14, 15, 11, 4, 5], ek: [5], sacsiz: 1 }, Aasimar: { boy: [160, 205, 182], goz: 7, ten: [...INSAN, 6] }
};
const sik = (x, a, b) => Math.min(b, Math.max(a, x)), yum = x => { x = sik(x, 0, 1); return x * x * (3 - 2 * x); }, turu = t => (Object.prototype.hasOwnProperty.call(TUR, t) ? TUR[t] : TUR.Human);
function coz(y) {
  if (typeof y !== 'string' || y.length > 48 || !/^\d+(\.\d+)*$/.test(y)) return null;
  const l = y.split('.').map(Number); if (l.length !== ALAN.length || ALAN.some(([, a, b], i) => l[i] < a || l[i] > b)) return null;
  return Object.fromEntries(ALAN.map(([k], i) => [k, l[i]]));
}
const yaz = g => ALAN.map(([k, a, b]) => Math.round(sik(+g[k] || 0, a, b))).join('.'), temiz = y => (coz(y) ? y : '');
const SINIF_KILIK = { fighter: 0, barbarian: 0, ranger: 0, paladin: 1, cleric: 1, monk: 2, druid: 2, bard: 2, wizard: 3, sorcerer: 3, warlock: 4, rogue: 4 }, KILIK_BAS = [0, 1, 2, 4, 3];
function uydur(g, tur) {
  const t = turu(tur), o = Object.assign({}, g), ek = t.ek || [0]; o.boy = sik(o.boy, t.boy[0], t.boy[1]); if (!t.ten.includes(o.ten)) o.ten = t.ten[0]; if (!ek.includes(o.ek)) o.ek = ek[0];
  if (t.sacsiz) { o.bas = 6; o.sakal = 0; o.kulak = 0; } return o;
}
function hazir(tur, sinif, look) {
  const t = turu(tur), k = SINIF_KILIK[String(sinif).toLowerCase()] || 0;
  return uydur({ boy: t.boy[2] - (look === 'f' ? 8 : 0), yapi: (t.yapi === undefined ? 4 : t.yapi) - (look === 'f' ? 1 : 0), kilik: k, bas: look === 'f' ? 5 : KILIK_BAS[k], yuz: t.yuz || 0, burun: look === 'f' ? 0 : t.burun === undefined ? 1 : t.burun, kulak: t.kulak || 0,
    sakal: look === 'f' ? 0 : t.sakal || 0, ten: t.ten.includes(2) ? 2 : t.ten[0], sac: 2, goz: t.goz || 0, ek: (t.ek || [0])[0] }, tur);
}
function rastgele(tur, sinif) {                                        // kılık sınıfınki kalır; gerisi türün içinden
  const t = turu(tur), r = n => Math.floor(Math.random() * n), bir = l => l[r(l.length)], g = hazir(tur, sinif, '');
  return uydur(Object.assign(g, { boy: t.boy[0] + r(t.boy[1] - t.boy[0] + 1), yapi: sik(g.yapi + r(5) - 2, 0, 8), bas: r(BAS.length), yuz: r(5), burun: r(3), ten: bir(t.ten), sac: r(SAC.length), goz: r(GOZ.length), sakal: t.sakal ? r(3) : Math.random() < 0.2 ? 1 : 0, ek: bir(t.ek || [0]) }), tur);
}
const dosya = (g, look) => { const k = KILIK[g.kilik][0]; return look === 'f' && (k === 'monk' || k === 'paladin') ? k + '_k' : k; }, bas = g => BAS[g.bas][0], olcek = g => g.boy / 175;

/* ═════════ AĞI DEĞİŞTİRME ═════════  Ölçüler model birimi: boy 1, yüz +z'ye bakar, çene y .86, kafanın tepesi ~1.017 */
const CENE = 0.86, KB = 0.157, AK = [0.363, 0.338, 0.299];
const lin = h => [1, 3, 5].map(i => { const x = parseInt(h.slice(i, i + 2), 16) / 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; });
const top = c => c[0] + c[1] + c[2] + 1e-6, krom = c => { const t = top(c); return [c[0] / t, c[1] / t, c[2] / t]; }, ayri = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]);
// Modellerin kendi renkleri (araclar/karakterler/*.py)
const RENK = { fighter: ['#d29a78', '#4a4745', '#5d6b74'], wizard: ['#d6a184', '#e6e5e1', '#5b86a8'], monk: ['#cf9670', '#2f2622', '#4d3b2c'], monk_k: ['#dda582', '#5d5049', '#5e4632'], paladin: ['#d39a75', '#c79f52', '#3f74ad'], paladin_k: ['#dfa988', '#c79f52', '#3f74ad'], warlock: ['#dcc6c0', '#221d29', '#8f5bd0'] };
const sade = n => String(n).replace(/ /g, '_').replace(/^bip_/, '').replace(/_\d+$/, '');
function isle(T, D, g, ad, sahneB) {
  const { yer, nor, renk, ki, ka, tur, dizi, K, kisa } = D, adB = bas(g), baskaBas = adB !== ad && sahneB, pay = (v, k) => { let a = 0; for (let j = 0; j < 4; j++) if (ki[v * 4 + j] === k) a += ka[v * 4 + j]; return a; };
  const hw = v => pay(v, kisa.Head), nw = v => pay(v, kisa.Neck) + hw(v), al = (l, v) => [l[v * 3], l[v * 3 + 1], l[v * 3 + 2]];
  const akMi = c => top(c) > 0.5 && ayri(krom(c), krom(lin('#e6e5e1'))) < 0.05, sakalUcu = (v, c) => hw(v) > 0.05 && akMi(c);   // büyücünün göğsüne inen sakalı
  const tenMi = (c, R, e = 0.06) => ayri(krom(c), krom(lin(R[0]))) < e; const bundan = yer.length / 3;   // bundan sonraki noktalar yeni başın
  if (baskaBas) {
    const A = RENK[ad], B = RENK[adB], boyun = adB !== 'wizard', at = new Uint8Array(bundan); for (let v = 0; v < bundan; v++) if (hw(v) > 0.5 || (ad === 'wizard' && sakalUcu(v, al(renk, v))) || (boyun && nw(v) > 0.6 && tenMi(al(renk, v), A))) at[v] = 1;
    let n = 0; for (let i = 0; i < dizi.length; i += 3) if (!(at[dizi[i]] || at[dizi[i + 1]] || at[dizi[i + 2]])) { dizi[n] = dizi[i]; dizi[n + 1] = dizi[i + 1]; dizi[n + 2] = dizi[i + 2]; n += 3; } dizi.length = n;
    const no = {}; K.kemik.forEach((k, i) => { no[sade(k.ad)] = i; }); sahneB.updateMatrixWorld(true); let hy = null; const ters = new T.Matrix4().copy(sahneB.matrixWorld).invert(), m = new T.Matrix4(), a = new T.Vector3(), nm = new T.Matrix3();
    sahneB.traverse(o => { if (o.isBone && sade(o.name) === 'Head') hy = new T.Vector3().setFromMatrixPosition(m.multiplyMatrices(ters, o.matrixWorld)); });
    sahneB.traverse(o => {
      if (!o.isSkinnedMesh) return; const q = o.geometry, p = q.attributes.position, N = q.attributes.normal, c = q.attributes.color, s = q.attributes.skinIndex, w = q.attributes.skinWeight, es = new Int32Array(p.count).fill(-1), ke = o.skeleton.bones.map(b => no[sade(b.name)]), t = /metal/.test(o.material.name) ? 1 : /isik/.test(o.material.name) ? 2 : 0; nm.getNormalMatrix(o.bindMatrix);
      for (let v = 0; v < p.count; v++) {
        const I = [s.getX(v), s.getY(v), s.getZ(v), s.getW(v)].map(i => ke[i]), W = [w.getX(v), w.getY(v), w.getZ(v), w.getW(v)]; let h = 0, b = 0; I.forEach((i, j) => { if (i === kisa.Head) h += W[j]; if (i === kisa.Head || i === kisa.Neck) b += W[j]; });
        const C = [c.getX(v), c.getY(v), c.getZ(v)]; if (!(h > 0.5 || (!boyun && h > 0.05 && akMi(C)) || (boyun && b > 0.6 && tenMi(C, B)))) continue;
        es[v] = yer.length / 3; a.fromBufferAttribute(p, v).applyMatrix4(o.bindMatrix); yer.push(a.x + K.y.Head.x - hy.x, a.y + K.y.Head.y - hy.y, a.z + K.y.Head.z - hy.z); a.fromBufferAttribute(N, v).applyMatrix3(nm).normalize(); nor.push(a.x, a.y, a.z); renk.push(...C); tur.push(t); ki.push(...I.map(i => i || 0)); ka.push(...W);
      }
      const x = q.index; for (let i = 0; i < x.count; i += 3) { const u = [0, 1, 2].map(j => es[x.getX(i + j)]); if (u.every(y => y >= 0)) dizi.push(...u); }
    });
  }
  // ── Renkler ──
  const yT = lin(TEN[g.ten]), sacsiz = g.ek > 3, yS = sacsiz ? yT.map(x => x * 0.72) : lin(SAC[g.sac]), yG = lin(GOZ[g.goz]), LY = Math.max(0.02, top(yS));
  const ayar = f => { const R = RENK[f], t = lin(R[0]), s = lin(R[1]); return { R, t, s, kt: krom(t), ks: krom(s), ki: krom(lin(R[2])), ls: top(s), lt: top(t) }; }, GA = ayar(ad), GB = ayar(baskaBas ? adB : ad);
  for (let v = 0; v < yer.length / 3; v++) {
    const basta = hw(v) > 0.5, G = v >= bundan ? GB : GA, c = al(renk, v), L = top(c), kr = krom(c), dt = ayri(kr, G.kt); if (tur[v] === 2 && !basta) continue;
    const sak = !basta && (G === GA ? ad : adB) === 'wizard' && sakalUcu(v, c);
    const ten = () => c.map((x, i) => Math.min(1, x / G.t[i] * yT[i])), sac = () => { const q = sik(L / G.ls, 0.35, 1.9); return yS.map(x => Math.min(1, x * (LY < 0.12 ? q : Math.min(q, 1.3)))); }; let y = null;
    if (sak) y = sac(); else if (!basta) { if (dt < 0.045 && (nw(v) > 0.4 || ['Hand', 'Forearm', 'UpperArm', 'Foot', 'Toe0'].some(k => pay(v, kisa['L' + k]) + pay(v, kisa['R' + k]) > 0.4) || pay(v, kisa.LTut) + pay(v, kisa.RTut) > 0.4 || K.kemik[ki[v * 4]].ad.includes('Finger'))) y = ten(); }
    else {
      const u = (yer[v * 3 + 1] - CENE) / KB, goz = u > 0.44 && u < 0.58 && Math.abs(yer[v * 3]) > 0.008 && Math.abs(yer[v * 3]) < 0.046 && yer[v * 3 + 2] > 0.03, ds = ayri(kr, G.ks);
      if (goz && tur[v] !== 2 && ayri(kr, AK) < 0.03 && L > 1.1) continue;                                     // göz akı
      if (goz && (tur[v] === 2 || (ayri(kr, G.ki) < 0.05 && L > 0.07 && L < 0.5 * G.lt))) y = yG.map(x => Math.min(1, x * 1.15));
      else if (tur[v] === 2) continue;
      else if (sacsiz && u < 0.36) y = yT.map(x => x * sik(L / G.lt, 0.8, 1));                // gaganın ve ejder burnunun altında dudak kalmasın
      else if (dt < 0.06 || (kr[0] > G.kt[0] + 0.05 && kr[0] > 0.5)) y = ten();               // ten, dudak, yara
      else if (ds < 0.07 || (ds < dt && dt > 0.1 && kr[2] < 0.3)) y = sac();                  // saç ve saçın açık telleri
      else if (kr[2] > 0.45) continue;                                                        // şapkanın mavisi
      else { const a = dt / (dt + ds), t = ten(), s = sac(); y = t.map((x, i) => x * (1 - a) + s[i] * a); }
    }
    if (y) { renk[v * 3] = y[0]; renk[v * 3 + 1] = y[1]; renk[v * 3 + 2] = y[2]; }
  }
  // ── Eklenen parçalar (hepsi başa bağlı) ── yuz: noktaları dışarı (merkezden uzağa) bakan düz yüz
  const yuz = (p, r, m) => { const e = (i, j) => [0, 1, 2].map(k => p[i][k] - p[j][k]), a = e(1, 0), b = e(2, 0); let n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; const l = Math.hypot(...n) || 1; n = n.map(x => x / l);
    const o = [0, 1, 2].map(k => p.reduce((t, q) => t + q[k], 0) / p.length - m[k]); if (n[0] * o[0] + n[1] * o[1] + n[2] * o[2] < 0) { p = p.slice().reverse(); n = n.map(x => -x); }
    const k0 = yer.length / 3; p.forEach(q => { yer.push(...q); nor.push(...n); renk.push(...r); tur.push(0); ki.push(kisa.Head, 0, 0, 0); ka.push(1, 0, 0, 0); }); for (let i = 1; i < p.length - 1; i++) dizi.push(k0, k0 + i, k0 + i + 1); };
  const boru = (yol, cap, r, n = 6, basik = 1) => { const V = yol.map(p => new T.Vector3(...p)), H = V.map((p, i) => { const d = V[Math.min(i + 1, V.length - 1)].clone().sub(V[Math.max(0, i - 1)]).normalize(), x = new T.Vector3(1, 0, 0).addScaledVector(d, -d.x); if (x.lengthSq() < 0.05) x.set(0, 0, 1); x.normalize(); const y = d.clone().cross(x); return Array.from({ length: n }, (_, k) => { const a = 2 * Math.PI * k / n; return p.clone().addScaledVector(x, Math.cos(a) * cap[i]).addScaledVector(y, Math.sin(a) * cap[i] * basik).toArray(); }); });
    for (let i = 0; i < H.length - 1; i++) { const m = V[i].clone().add(V[i + 1]).multiplyScalar(0.5).toArray(), t = 1 + (i % 2 ? -0.1 : 0.04); for (let k = 0; k < n; k++) yuz([H[i][k], H[i][(k + 1) % n], H[i + 1][(k + 1) % n], H[i + 1][k]], r.map(x => x * t), m); } yuz(H[H.length - 1], r, V[V.length - 2].toArray()); };
  const iki = f => [1, -1].forEach(f), KEMIK = lin('#cbbfa4'), KOYU = lin('#4a4038'), tenK = yT.map(x => x * 0.8);
  if (g.kulak) iki(s => { const u = g.kulak === 2, k = [[0.056, 0.918, 0.006], [0.060, 0.953, 0.002], [0.056, 0.942, -0.022]].map(p => [p[0] * s, p[1], p[2]]), t = u ? [0.104 * s, 0.988, -0.052] : [0.084 * s, 0.974, -0.032], o = [0.085 * s, 0.945, -0.012], m = [0.060 * s, 0.94, -0.01];
    yuz([k[0], k[1], t], yT, [0.05 * s, 0.94, -0.06]); yuz([k[1], k[2], t], tenK, m); yuz([k[2], k[0], t], tenK, [0.06 * s, 0.94, 0.04]); yuz([k[0].map((x, i) => x + (o[i] - x) * 0.12), k[1].map((x, i) => x + (o[i] - x) * 0.16), t.map((x, i) => x + (o[i] - x) * 0.24)].map(p => [p[0] + 0.0012 * s, p[1], p[2] + 0.0016]), yT.map((x, i) => x * (i ? 0.62 : 0.78)), [0.05 * s, 0.94, -0.06]); });
  if (g.ek === 1) iki(s => boru([[0.030, 0.990, 0.046], [0.044, 1.030, 0.046], [0.066, 1.050, 0.020], [0.082, 1.040, -0.018], [0.084, 1.008, -0.040], [0.074, 0.984, -0.034]].map(p => [p[0] * s, p[1], p[2]]), [0.0125, 0.0118, 0.0102, 0.008, 0.0052, 0.0008], KOYU));
  if (g.ek === 2) iki(s => boru([[0.030, 0.990, 0.046], [0.040, 1.028, 0.048], [0.050, 1.066, 0.036], [0.054, 1.104, 0.012]].map(p => [p[0] * s, p[1], p[2]]), [0.012, 0.0098, 0.0066, 0.0006], KOYU));
  if (g.ek === 3) iki(s => boru([[0.0145, 0.890, 0.071], [0.0170, 0.902, 0.081], [0.0185, 0.919, 0.083]].map(p => [p[0] * s, p[1], p[2]]), [0.0046, 0.0038, 0.0005], KEMIK, 5));
  if (g.ek === 4) {
    boru([[0, 0.918, 0.030], [0, 0.917, 0.070], [0, 0.911, 0.102], [0, 0.906, 0.126], [0, 0.902, 0.136]], [0.046, 0.034, 0.0265, 0.0205, 0.0095], yT, 8, 0.62); boru([[0, 0.886, 0.030], [0, 0.886, 0.072], [0, 0.887, 0.104], [0, 0.889, 0.122]], [0.040, 0.029, 0.021, 0.010], yT.map(x => x * 0.55), 8, 0.45); boru([[0, 0.944, 0.070], [0, 0.930, 0.098], [0, 0.921, 0.118]], [0.010, 0.0085, 0.003], tenK, 5, 0.7);
    iki(s => { boru([[0.0095 * s, 0.9165, 0.122], [0.0105 * s, 0.9205, 0.127]], [0.0036, 0.0012], yT.map(x => x * 0.2), 5); boru([[0.0155 * s, 0.898, 0.112], [0.0165 * s, 0.887, 0.114]], [0.0026, 0.0003], KEMIK, 4); boru([[0.018, 0.958, 0.066], [0.040, 0.966, 0.056], [0.064, 0.974, 0.016]].map(p => [p[0] * s, p[1], p[2]]), [0.006, 0.008, 0.003], tenK, 5);
      boru([[0.036, 0.992, 0.010], [0.050, 1.010, -0.030], [0.056, 1.014, -0.078], [0.054, 1.004, -0.112]].map(p => [p[0] * s, p[1], p[2]]), [0.013, 0.0105, 0.0065, 0.0006], KEMIK); boru([[0.054, 0.905, 0.006], [0.074, 0.900, -0.022]].map(p => [p[0] * s, p[1], p[2]]), [0.009, 0.0008], tenK, 5); });
    [[1.012, 0.044], [1.022, 0.008], [1.014, -0.030], [0.988, -0.062]].forEach(([y, z], i) => boru([[0, y - 0.010, z], [0, y + 0.022 - i * 0.002, z - 0.018]], [0.0105, 0.0008], lin(SAC[g.sac]), 4));
  }
  if (g.ek === 5) {
    const ac = yT.map(x => Math.min(1, x * 1.45 + 0.05)), ty = lin(SAC[g.sac]); boru([[0, 0.938, 0.064], [0, 0.926, 0.090], [0, 0.908, 0.100], [0, 0.890, 0.094]], [0.0195, 0.0180, 0.0115, 0.0008], lin('#d39b36'), 6, 1);
    iki(s => { const o = [0.028 * s, 0.942, 0.0725], H = [0.0165, 0.033].map((q, j) => Array.from({ length: 10 }, (_, k) => { const a = 2 * Math.PI * k / 10, x = o[0] + Math.cos(a) * q; return [x, o[1] + Math.sin(a) * q * 1.05, o[2] - (Math.max(0, x * s - 0.022) ** 1.3) * 1.5 - j * 0.003]; })); for (let k = 0; k < 10; k++) yuz([H[0][k], H[0][(k + 1) % 10], H[1][(k + 1) % 10], H[1][k]], ac.map(x => x * (k % 2 ? 0.86 : 1)), [o[0], o[1], -0.1]);
      boru([[0.036, 0.985, 0.040], [0.050, 1.020, 0.030], [0.066, 1.062, 0.006]].map(p => [p[0] * s, p[1], p[2]]), [0.016, 0.011, 0.0006], ty, 5, 0.6); for (const [y, r] of [[0.915, 0.020], [0.890, 0.017]]) boru([[0.050 * s, y, 0.030], [0.066 * s, y - 0.020, 0.004]], [r, 0.001], ac, 4, 0.5); });
  }
  if (g.sakal) {
    const S = lin(SAC[g.sac]), u = g.sakal === 1, R = [[0.914, 0.0585, 0.0600, 0.006], [0.890, 0.0580, 0.0690, 0.008], [0.862, 0.0520, 0.0690, 0.012], [0.828, 0.0410, 0.0560, 0.024], u ? [0.782, 0.0230, 0.0340, 0.044] : [0.806, 0.0330, 0.0420, 0.034], ...(u ? [[0.742, 0.0050, 0.0080, 0.062]] : [])], A = Array.from({ length: 11 }, (_, i) => (-80 + 16 * i) * Math.PI / 180);
    const H = R.map(([y, rx, rz, z0], i) => A.map((a, j) => [Math.sin(a) * rx * 1.06, (i ? y : Math.abs(j - 5) < 2 ? 0.889 : 0.914) + (i > 2 && j % 2 ? 0.006 : 0), z0 + Math.cos(a) * rz * (i ? 1.10 : Math.abs(j - 5) < 2 ? 1.17 : 1.03)])); for (let i = 0; i < H.length - 1; i++) for (let j = 0; j < 10; j++) yuz([H[i][j], H[i][j + 1], H[i + 1][j + 1], H[i + 1][j]], S.map(x => x * (j % 2 ? 0.84 : 1.06)), [0, 0.86, 0]);
    iki(s => boru([[0.001 * s, 0.9015, 0.082], [0.014 * s, 0.899, 0.081], [0.031 * s, 0.885, 0.068]], [0.0052, 0.0060, 0.0008], S.map(x => x * 0.95), 5));
    if (!u) iki(s => { const y = [0.815, 0.795, 0.775, 0.755, 0.735, 0.715]; boru(y.map((q, i) => [0.018 * s, q, 0.074 - i * 0.001]), y.map((_, i) => (i === 5 ? 0.003 : i % 2 ? 0.0075 : 0.0125)), S, 6); boru([[0.018 * s, 0.742, 0.072], [0.018 * s, 0.730, 0.072]], [0.0105, 0.0105], lin('#b99a55'), 6); });
  }
  // ── Yüzün biçimi ve başın büyüklüğü: küçük boylularda baş gövdeye göre büyük, devlerde küçük ──
  const bo = sik((175 / g.boy) ** 0.34, 0.9, 1.26), bump = (u, o, w) => yum(1 - Math.abs(u - o) / w), sayi = yer.length / 3;
  for (let v = 0; v < sayi; v++) {
    const h = hw(v); if (h <= 0) continue; let [x, y, z] = al(yer, v); const u = (y - CENE) / KB;
    if (h > 0.5) {
      if (g.burun !== 1 && Math.abs(x) < 0.018 && u > 0.29 && u < 0.53 && z > 0.055) z += (g.burun - 1) * 0.0095 * yum(1 - Math.abs(x) / 0.018) * bump(u, 0.37, 0.16);
      if (g.yuz === 1) x *= 1 - 0.10 * yum((1.15 - u) / 0.5); else if (g.yuz === 2) { const q = bump(u, 0.10, 0.42); x *= 1 + 0.17 * q; z *= 1 + 0.03 * q; } else if (g.yuz === 3) { x *= 1 + 0.11 * bump(u, 0.34, 0.5); if (u < 0.3) y += 0.010 * yum(1 - u / 0.3) * (u > -0.2 ? 1 : 0); } else if (g.yuz === 4) { x *= 0.965; if (u < 0.45) y -= 0.016 * yum((0.45 - u) / 0.45); }
    }
    const q = 1 + (bo - 1) * h; x *= q; z *= q; y = CENE - 0.01 + (y - CENE + 0.01) * q; yer[v * 3] = x; yer[v * 3 + 1] = y; yer[v * 3 + 2] = z;
  }
  // ── Yapı: gövdenin yüzeyi dışa ya da içe. Aynı yerdeki noktalar birlikte gider, dikiş açılmaz ──
  const it = (g.yapi - 4) / 4 * 0.016;
  if (it) {
    const grup = new Map(), an = v => Math.round(yer[v * 3] * 4000) + ',' + Math.round(yer[v * 3 + 1] * 4000) + ',' + Math.round(yer[v * 3 + 2] * 4000), ana = new Array(sayi), KAT = {};
    for (const [k, i] of Object.entries(kisa)) KAT[i] = /Head/.test(k) ? 0 : /Hand|Tut|Finger|Foot|Toe/.test(k) ? 0 : /Forearm|Calf/.test(k) ? 0.55 : /UpperArm|Thigh|Clavicle/.test(k) ? 0.85 : /Neck/.test(k) ? 0.5 : 1;
    for (let v = 0; v < sayi; v++) { const a = ana[v] = an(v), t = grup.get(a) || [0, 0, 0]; t[0] += nor[v * 3]; t[1] += nor[v * 3 + 1]; t[2] += nor[v * 3 + 2]; grup.set(a, t); }
    for (let v = 0; v < sayi; v++) { let k = 0; for (let j = 0; j < 4; j++) k += ka[v * 4 + j] * (KAT[ki[v * 4 + j]] || 0); if (!k) continue; const n = grup.get(ana[v]), l = Math.hypot(n[0], n[2]) || 1, e = Math.min(1, l / (Math.hypot(...n) || 1)); yer[v * 3] += n[0] / l * it * k * e; yer[v * 3 + 2] += n[2] / l * it * k * e; }
  }
  return sayi;
}
kok.GORUNUS = { KILIK, BAS, YUZ, BURUN, KULAK, SAKAL, EK, TEN, SAC, GOZ, TEN_AD, SAC_AD, GOZ_AD, TUR, turu, coz, yaz, temiz, uydur, hazir, rastgele, dosya, bas, olcek, isle };
})(typeof window !== 'undefined' ? window : globalThis);
