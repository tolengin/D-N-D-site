// Ellerin silahı kavrayışını ölçer (savas/iskelet.js). Çalıştırma: node araclar/test/tutus_olc.js [karakter] [--saldiri] [--govde] [--kod=başka/iskelet.js] [--json=dosya]
// iskelet_test.js de buradaki glbOku ve olcer'i kullanır. Uzunluklar model birimidir: 1 = karakterin boyu (0,01 ≈ 1,8 cm)
// Ölçülenler, her el için: el sapın neresinde (uc: sapın bittiği yere kalan pay, eksi = taşmış) · gir: el ağının en derin girdiği yer · bos: parmak uçlarının sapa uzaklığı · kopuk: elin kavrayışının sapın eksenine (sol el çift tutarken olması gereken yere) uzaklığı · e: kabzanın avuç içinde dönmesi (derece)
'use strict';
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url'), KOK = path.join(__dirname, '..', '..');

// Küçük .glb okuyucu (tarayıcısız): düğümler, ağlar, deri
const glbOku = T => yol => {
  const b = fs.readFileSync(yol), u = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + u)), bin = b.subarray(28 + u), DIZI = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, KAC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
  const oku = i => { const a = J.accessors[i], v = J.bufferViews[a.bufferView], C = DIZI[a.componentType], k = KAC[a.type], y = C.BYTES_PER_ELEMENT, bas = (v.byteOffset || 0) + (a.byteOffset || 0), ad = v.byteStride || k * y, o = new C(a.count * k), d = Buffer.from(bin.subarray(bas, bas + ad * a.count)); for (let j = 0; j < a.count; j++) o.set(new C(d.buffer.slice(d.byteOffset + j * ad, d.byteOffset + j * ad + k * y)), j * k); return new T.BufferAttribute(o, k, !!a.normalized); };
  const kemik = new Set((J.skins || []).flatMap(s => s.joints)), malz = (J.materials || []).map(m => { const x = new T.MeshBasicMaterial(); x.name = m.name; return x; }), D = J.nodes.map((d, i) => { const o = kemik.has(i) ? new T.Bone() : new T.Group(); o.name = (d.name || '').replace(/\s/g, '_'); if (d.translation) o.position.fromArray(d.translation); if (d.rotation) o.quaternion.fromArray(d.rotation); if (d.scale) o.scale.fromArray(d.scale); return o; });
  const kok = new T.Group(); J.nodes.forEach((d, i) => (d.children || []).forEach(c => D[i].add(D[c]))); J.scenes[0].nodes.forEach(i => kok.add(D[i])); kok.updateMatrixWorld(true);
  J.nodes.forEach((d, i) => { if (d.mesh === undefined) return; J.meshes[d.mesh].primitives.forEach(p => {
    const g = new T.BufferGeometry(), a = p.attributes; g.setAttribute('position', oku(a.POSITION)); g.setAttribute('normal', oku(a.NORMAL)); if (a.COLOR_0 !== undefined) g.setAttribute('color', oku(a.COLOR_0)); g.setIndex(oku(p.indices)); let m;
    if (d.skin === undefined) m = new T.Mesh(g, malz[p.material]); else { g.setAttribute('skinIndex', oku(a.JOINTS_0)); g.setAttribute('skinWeight', oku(a.WEIGHTS_0)); const s = J.skins[d.skin], t = oku(s.inverseBindMatrices).array; m = new T.SkinnedMesh(g, malz[p.material]); m.bind(new T.Skeleton(s.joints.map(j => D[j]), s.joints.map((_, k) => new T.Matrix4().fromArray(t, k * 16))), new T.Matrix4()); }
    D[i].add(m); }); });
  kok.updateMatrixWorld(true); return kok;
};

// Elin sapta tutabileceği aralık (araclar/silah_blender.py'deki ölçüler): altında topuz, üstünde siperlik ya da baş vardır
const SAP = { kilic: [-.078, .046], kilic_kutsal: [-.070, .046], buyuk_kilic: [-.128, .063], hancer: [-.046, .033], balta: [-.252, .290], topuz: [-.078, .200], mizrak: [-.440, .388], sopa: [-.460, .460], asa_kristal: [-.44, .30], asa_dal: [-.44, .30], yay: [-.075, .075] };
const KESITSIZ = new Set(['kure', 'kitap', 'lavta', 'arbalet']);   // sap değil: yuvarlak sap ölçüsü bunlara uymaz

function olcer(T) {
  const v = new T.Vector3(), a = new T.Vector3(), M = new T.Matrix4(), EL = ['Hand', 'Finger1', 'Finger11', 'Finger0', 'Finger01'];
  const nesne = K => { if (K.olc) return K.olc; const g = K.geo, SI = g.attributes.skinIndex, ix = g.index.array, el = { L: [], R: [] }, si = { sag: [], sol: [] }, ad = {}; for (const y of ['L', 'R']) for (const e of EL) ad[K.kisa[y + e]] = [y, e];
    for (let i = 0; i < ix.length; i += 3) { const t = [ix[i], ix[i + 1], ix[i + 2]]; if (t[0] < K.govde) { const q = t.map(j => ad[SI.getX(j)]); if (q.every(x => x && x[0] === q[0][0])) el[q[0][0]].push({ t, e: q.map(x => x[1]) }); } else for (const s in si) if (K.el[s] && t[0] >= K.el[s].b0 && t[0] < K.el[s].b1) si[s].push(t); }
    return (K.olc = { el, si }); };
  const deri = (b, i, o) => { const g = b.K.geo, P = g.attributes.position, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight, s = b.ag.skeleton; v.fromBufferAttribute(P, i); o.set(0, 0, 0); for (let j = 0; j < 4; j++) { const w = SW.getComponent(i, j); if (!w) continue; const k = SI.getComponent(i, j); o.addScaledVector(a.copy(v).applyMatrix4(M.multiplyMatrices(s.bones[k].matrixWorld, s.boneInverses[k])), w); } return o; };
  /* b: kur()'un verdiği kişi, kare() çağrılmış. hafif: yalnızca kopukluk ve açılar (hızlı). → { R: { … }, L: { … } }, elinde bir şey olmayan el atlanır */
  return function olc(b, hafif) {
    const K = b.K, N = nesne(K), son = {}; b.nesne.updateMatrixWorld(true); const cift = b.son && b.son[36] > .5;
    for (const y of ['R', 'L']) {
      const s = y === 'R' ? 'sag' : cift ? 'sag' : 'sol', E = K.el[s]; if (!E || (E.gizli)) continue;
      // Silahın ekseni: Tut kemiğinin y'si; silah ağı o kemiğe yapışık olduğu için bütün hesap silahın kendi ekseninde yapılır
      const T_ = b.kemik((s === 'sag' ? 'R' : 'L') + 'Tut').matrixWorld, inv = new T.Matrix4().copy(T_).invert(), kp = {}, sp = new Map(), kes = new Map();
      const P = K.geo.attributes.position, rest = K.kemik[K.kisa[(s === 'sag' ? 'R' : 'L') + 'Tut']].ters, SN = i => { let x = sp.get(i); if (!x) sp.set(i, x = new T.Vector3().fromBufferAttribute(P, i).applyMatrix4(rest)); return x; };
      const dar = /yay|kalkan/.test(E.ad), ky = E.yer || 0, kesit = h => { const k = Math.round(h / .002); let q = kes.get(k); if (q) return q; const Y = k * .002 + .00013; q = []; for (const t of N.si[s]) { const A = t.map(SN), z = []; if (dar && A.some(p => Math.hypot(p.x, p.z) > .026)) continue; for (let i = 0; i < 3; i++) { const p = A[i], r = A[(i + 1) % 3]; if ((p.y - Y) * (r.y - Y) < 0) { const u = (Y - p.y) / (r.y - p.y); z.push([p.x + (r.x - p.x) * u, p.z + (r.z - p.z) * u]); } } if (z.length === 2) q.push(z); } let x0 = 9, x1 = -9, z0 = 9, z1 = -9; for (const z of q) for (const [x, w] of z) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, w); z1 = Math.max(z1, w); } q.c = [(x0 + x1) / 2, (z0 + z1) / 2]; kes.set(k, q); return q; };
      const uzak = p => { const q = kesit(p.y); if (!q.length) return null; const dx = p.x - q.c[0], dz = p.z - q.c[1], m = Math.hypot(dx, dz) || 1e-6, ux = dx / m, uz = dz / m; let R = 0; for (const [A, B] of q) { const ex = B[0] - A[0], ez = B[1] - A[1], d = ux * ez - uz * ex; if (Math.abs(d) < 1e-9) continue; const wx = A[0] - q.c[0], wz = A[1] - q.c[1], r = (wx * ez - wz * ex) / d, u = (wx * uz - wz * ux) / d; if (r > 0 && u >= -1e-6 && u <= 1 + 1e-6) R = Math.max(R, r); } return m - R; };
      const nk = new Map(), n = i => { let p = nk.get(i); if (!p) nk.set(i, p = deri(b, i, new T.Vector3()).applyMatrix4(inv)); return p; }, r = { gir: {}, bos: {} }; let y0 = 9, y1 = -9;
      if (!hafif) for (const { t, e } of N.el[y]) { const [A, B, C] = t.map(n); for (const [i, j, k] of [[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3, 1 / 3, 1 / 3]]) { a.set(0, 0, 0).addScaledVector(A, i).addScaledVector(B, j).addScaledVector(C, k); const p = a.clone(), ad = i === 1 ? e[0] : j === 1 ? e[1] : k === 1 ? e[2] : e[0]; if (/Finger1/.test(ad)) { y0 = Math.min(y0, p.y); y1 = Math.max(y1, p.y); } if (KESITSIZ.has(E.ad)) continue; const d = uzak(p); if (d === null) continue; r.gir[ad] = Math.max(r.gir[ad] || 0, -d); r.bos[ad] = Math.min(r.bos[ad] === undefined ? 9 : r.bos[ad], d); } }
      // Tut'un el kemiğine göre dönmesi = kabzanın avuç içindeki açısı (sol el çift tutarken sağdaki silahın eksenine göre)
      const H = b.kemik(y + 'Hand').getWorldQuaternion(new T.Quaternion()).multiply(K.rt[y + 'Hand']), bas = K[y].bas.clone().applyQuaternion(H), ek = new T.Vector3(0, 1, 0).transformDirection(T_); r.e = Math.acos(Math.max(-1, Math.min(1, bas.dot(ek)))) * 180 / Math.PI;
      const Fo = b.kemik(y + 'Forearm'), p0 = Fo.getWorldPosition(new T.Vector3()), p1 = b.kemik(y + 'Hand').getWorldPosition(new T.Vector3()), py = K[y].parmak.clone().applyQuaternion(K.r[y + 'Tut']).applyQuaternion(H); r.bilek = p1.sub(p0).normalize().angleTo(py) * 180 / Math.PI;
      r.y0 = y0; r.y1 = y1; r.ad = E.ad; const S = SAP[E.ad], o = E.ad === 'hancer' ? 1.2 : 1; if (S) r.uc = Math.min(y0 + ky - S[0] * o, S[1] * o - y1 - ky);
      const w = new T.Vector3().copy(K.y[y + 'Tut']).applyMatrix4(K.kemik[K.kisa[y + 'Hand']].ters).applyMatrix4(b.kemik(y + 'Hand').matrixWorld).applyMatrix4(inv), O_ = s === 'sag' && y === 'L' && K.ciftO || { x: 0, z: 0 }; r.kopuk = Math.hypot(w.x - O_.x, w.z - O_.z); if (s === 'sag' && y === 'L') { const z = new T.Vector3().copy(K.y.RTut).applyMatrix4(K.kemik[K.kisa.RHand].ters).applyMatrix4(b.kemik('RHand').matrixWorld).applyMatrix4(inv); r.kopuk = Math.hypot(r.kopuk, w.y - z.y - K.cift); } r.yer = w.y - ky; son[y] = r;
    }
    if (son.R && son.L && cift) son.ara = Math.max(son.R.y0 - son.L.y1, son.L.y0 - son.R.y1); return son;
  };
}
/* Gövdeye girme: el noktalarının, kol dışındaki bütün ağa göre sarım sayısı (> .5 içeride). Kumaş katları açık olsa da çalışır */
function govdeyeGirme(T, b) {
  const K = b.K, g = K.geo, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight, P = g.attributes.position, s = b.ag.skeleton, M = s.bones.map((k, i) => new T.Matrix4().multiplyMatrices(k.matrixWorld, s.boneInverses[i])), v = new T.Vector3(), a = new T.Vector3(), n = new Float32Array(K.govde * 3);
  for (let i = 0; i < K.govde; i++) { v.set(0, 0, 0); for (let j = 0; j < 4; j++) { const w = SW.getComponent(i, j); if (w) v.addScaledVector(a.fromBufferAttribute(P, i).applyMatrix4(M[SI.getComponent(i, j)]), w); } n.set([v.x, v.y, v.z], i * 3); }
  const kol = new Set(['L', 'R'].flatMap(y => ['UpperArm', 'Forearm', 'Hand', 'Finger1', 'Finger11', 'Finger0', 'Finger01'].map(e => K.kisa[y + e]))), ix = g.index.array, tri = []; for (let i = 0; i < ix.length; i += 3) if (ix[i] < K.govde && ![0, 1, 2].some(j => kol.has(SI.getX(ix[i + j])))) tri.push(ix[i] * 3, ix[i + 1] * 3, ix[i + 2] * 3);
  const o = {}; for (const y of ['L', 'R']) { const h = new Set(['Hand', 'Finger1', 'Finger11'].map(e => K.kisa[y + e])); let c = 0, t = 0; for (let i = 0, q = 0; i < K.govde; i++) { if (!h.has(SI.getX(i)) || q++ % 5) continue; t++; const X = n[i * 3], Y = n[i * 3 + 1], Z = n[i * 3 + 2]; let w = 0; for (let k = 0; k < tri.length; k += 3) { const A = tri[k], B = tri[k + 1], C = tri[k + 2], ax = n[A] - X, ay = n[A + 1] - Y, az = n[A + 2] - Z, bx = n[B] - X, by = n[B + 1] - Y, bz = n[B + 2] - Z, cx = n[C] - X, cy = n[C + 1] - Y, cz = n[C + 2] - Z, la = Math.hypot(ax, ay, az), lb = Math.hypot(bx, by, bz), lc = Math.hypot(cx, cy, cz); w += Math.atan2(ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx), la * lb * lc + (ax * bx + ay * by + az * bz) * lc + (bx * cx + by * cy + bz * cz) * la + (cx * ax + cy * ay + cz * az) * lb); } if (w / (2 * Math.PI) > .5) c++; } o[y] = c / Math.max(1, t); } return o;
}
/* Karakter ekranının verebileceği bütün tutuşlar + sınıfın kendi takımı */
function tutuslar(sinif) {
  if (!globalThis.KARAKTER) require(path.join(KOK, 'karakter', 'ekran.js')); const t = globalThis.KARAKTER.tutus, o = [];
  for (const k of ['Longsword', 'Greatsword', 'Greataxe', 'Dagger', 'Mace', 'Spear', 'Quarterstaff']) for (const iki of k === 'Dagger' ? [false] : [false, true]) o.push([k + (iki ? ' iki elle' : ''), t(sinif, { sag: k, iki })]);
  o.push(['Light Crossbow', t(sinif, { sag: 'Light Crossbow' })], ['Longbow', t(sinif, { sag: 'Longbow' })], ['Longsword + kalkan', t(sinif, { sag: 'Longsword', kalkan: true })], ['iki Dagger', t(sinif, { sag: 'Dagger', sol: 'Dagger' })], ['Shortsword + Dagger', t(sinif, { sag: 'Shortsword', sol: 'Dagger' })]);
  for (const s of ['wizard', 'druid']) { const c = globalThis.ISKELET.SINIF[s]; o.push([c.sag, { durus: 'asa', sag: c.sag }], [c.sag + ' iki elle', { durus: 'sopa', sag: c.sag }]); }
  o.push(['kure', { durus: 'buyucu', sol: 'kure' }], ['lavta', { durus: 'lavta', sol: 'lavta' }], ['kitap', { durus: 'buyucu', sol: 'kitap' }]); return o;
}
const KISILER = ['fighter', 'wizard', 'warlock', 'monk', 'monk_k', 'paladin', 'paladin_k'];
module.exports = { glbOku, olcer, govdeyeGirme, tutuslar, KISILER, SAP, KESITSIZ };

if (require.main === module) (async () => {
  const ark = process.argv.slice(2), sec = k => (ark.find(x => x.startsWith('--' + k + '=')) || '').split('=')[1], kod = sec('kod') || path.join(KOK, 'savas', 'iskelet.js');
  ['altigen', 'hareket'].forEach(d => require(path.join(KOK, 'savas', d + '.js'))); require(path.resolve(kod));
  const T = await import(pathToFileURL(path.join(KOK, 'kutuphaneler', 'three', 'build', 'three.module.min.js')).href), I = globalThis.ISKELET(T), glb = glbOku(T), silah = glb(path.join(KOK, 'masa', 'savas', 'silahlar.glb')), olc = olcer(T), S = globalThis.ISKELET, A = globalThis.HAREKET.AYAR, f = x => (x === undefined ? '    ' : (x * 1000).toFixed(1).padStart(5)), json = {}, kisi = ark.find(x => !x.startsWith('--'));
  const top = { gir: [], bos: [], uc: [], e: [], ara: [] };
  for (const ad of KISILER) {
    if (kisi && ad !== kisi) continue; const sinif = ad.replace(/_k$/, ''), sahne = glb(path.join(KOK, 'masa', 'savas', ad + '.glb'));
    for (const [is, tut] of tutuslar(ad)) {
      const K = I.kalip(sahne, silah, sinif, tut);
      const yaz = (hal, b) => { const r = olc(b), gv = ark.includes('--govde') ? govdeyeGirme(T, b) : {}; for (const y of ['R', 'L']) { const q = r[y]; if (!q) continue; const pg = Math.max(...Object.values(q.gir), 0), uz = KESITSIZ.has(q.ad) ? undefined : q.bos.Finger11; json[[ad, is, hal, y].join('|')] = { gir: pg, bos: uz, uc: q.uc, kopuk: q.kopuk, e: q.e, bilek: q.bilek, ara: r.ara, govde: gv[y] };
        top.gir.push(pg); if (uz !== undefined) top.bos.push(uz); if (q.uc !== undefined) top.uc.push(q.uc); top.e.push(q.e); if (r.ara !== undefined) top.ara.push(r.ara);
        if (kisi) console.log(`${is.padEnd(24)} ${hal.padEnd(6)} ${y} ${q.ad.padEnd(15)} uc ${f(q.uc)} ara ${f(r.ara)} kopuk ${f(q.kopuk)} | gir avuç ${f(q.gir.Hand)} p1 ${f(q.gir.Finger1)} p2 ${f(q.gir.Finger11)} b0 ${f(q.gir.Finger0)} b1 ${f(q.gir.Finger01)} | boş p2 ${f(q.bos.Finger11)} b1 ${f(q.bos.Finger01)} | e ${q.e.toFixed(0).padStart(3)} bilek ${q.bilek.toFixed(0).padStart(3)}${gv[y] ? ' GÖVDEDE %' + (gv[y] * 100).toFixed(0) : ''}`); } };
      for (const [hal, sira] of [['rahat', false], ['hazır', true]]) { const b = I.kur(K, null, 1.3), d = { x: 0, z: 0, yaw: 0, boy: 1, sira, guc: 0, kisi: 'savasci' }; b.kare(0, d); b.kare(3, d); yaz(hal, b); }
      if (ark.includes('--saldiri')) { const b = I.kur(K, null, 1.3); for (const tur in A.saldiri) for (const h of S.HANGI[K.durus][tur]) { const Q = A.saldiri[tur], son = globalThis.HAREKET.saldiriSuresi(Q, {}), en = {}; for (let t = 0; t <= son + .05; t += 1 / 60) { b.kare(10 + t, { x: 0, z: 0, yaw: 0, boy: 1, sira: true, guc: 0, kisi: 'savasci', saldiri: { t: 10, Q, ad: h } }); const r = olc(b, true); for (const y of ['R', 'L']) if (r[y] && !(b.son[38] < .5) && !(y === 'L' && b.son[36] > .5 && b.son[36] < .97)) { const E = en[y + r[y].ad] = en[y + r[y].ad] || { kop: 0, e: 0 }; E.kop = Math.max(E.kop, r[y].kopuk); E.e = Math.max(E.e, r[y].e); } } for (const y in en) console.log(`   ${ad} ${is} ${tur}/${h} ${y}: el kabzadan en çok ${f(en[y].kop)} uzak, e ${en[y].e.toFixed(0)}`); } }
    }
  }
  const oz = (l, k) => { l = l.filter(Number.isFinite).sort((x, y) => x - y); return l.length ? k.map(q => l[Math.min(l.length - 1, Math.floor(q * l.length))]) : []; };
  console.log(`\nÖZET (${top.e.length} el): girme ortanca / en çok ${oz(top.gir, [.5, 1]).map(f)} · parmak boşluğu ${oz(top.bos, [.5, 1]).map(f)} · uçta kalan pay en az / ortanca ${oz(top.uc, [0, .5]).map(f)} · taşan el ${top.uc.filter(x => x < -.002).length} / ${top.uc.length} · eller arası en az ${oz(top.ara, [0]).map(f)} · kabza açısı ortanca / en çok ${oz(top.e, [.5, 1]).map(x => x.toFixed(0))}, 35°'yi aşan ${top.e.filter(x => x > 35).length}`);
  if (sec('json')) fs.writeFileSync(sec('json'), JSON.stringify(json));
})();
