/* 3D savaş alanında çıkılabilen yerlerin boyu (yükseklik işi, 2027-01-01). Yerin kendi modelini (masa/savas/<yer>.glb) tepeden yoklar,
   ayak basılacak en düz noktayı bulur ve 3d/yukseklik.json'a yazar. Sonra: python araclar/yerler_yaz.py
   Çalıştırma: node araclar/yer_yukseklik.mjs        Yerin modeli değişince yeniden çalıştırılır.
   Dönen: { yer: { 'q,r': [ft, zar, y, dx, dz, egimX, egimZ] } }   ft: kuralın boyu · zar: Athletics ister mi (çatı, ağaç) · y: sahnedeki boy ·
   dx, dz: altıgenin ortasından kayma · egim: çatının yatıklığı (askerin tabanı ona uyar) */
import fs from 'fs'; import path from 'path'; import { pathToFileURL, fileURLToPath } from 'url'; import { register, createRequire } from 'module';
const K = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), three = pathToFileURL(K + '/kutuphaneler/three/').href;
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s,c,n){return s==='three'?{url:'${three}build/three.module.min.js',shortCircuit:true,format:'module'}:n(s,c)}
export async function load(u,c,n){return n(u,u.startsWith('${three}')?{...c,format:'module'}:c)}`));
globalThis.self = globalThis;
const T = await import('three'), { GLTFLoader } = await import(three + 'examples/jsm/loaders/GLTFLoader.js'), iste = createRequire(K + '/x.js');
iste('./savas/altigen.js'); iste('./savas/yerler.js');
const { HX, YERLER } = globalThis;
// Eşyanın türü → kaç ft sayılır. Sütun, dikit, kuyu, tente gibi üstünde durulamayanlar yok
const BOY = { fici: 3, sandik: 3, 'alcak-duvar': 3, odun: 3, sedir: 3, 'kirik-sutun': 3, 'devrik-sutun': 3, 'alcak-kaya': 3, 'kucuk-kaya': 3, kutuk: 3, 'devrik-govde': 3, kaya: 5 };
const CATI = { sokak: ['-2,-4 -1,-4 0,-4 -3,-3 -2,-3 -1,-3 -4,-2 -3,-2 -2,-2 -1,-2 -5,-1 -4,-1 -3,-1 -2,-1', '4,-4 5,-4 3,-3 4,-3', '3,0 4,0 5,0 6,0 2,1 3,1 4,1 5,1 2,2 3,2 4,2 5,2 1,3 2,3 3,3 4,3', '-5,2 -4,2 -3,2 -6,3 -5,3 -4,3 -6,4 -5,4 -4,4'].join(' ').split(' ') };   // ortadaki dört ev; kenardakilerin arkası haritanın dışı
const DAL = { orman: { '7,-6': 1 } }, AGAC_Y = 2.55, sonuc = {};          // ulu çınarın alçak dalı · ağaçtaki tahtanın boyu (sahne.js tunekKur çizer)
for (const ad of Object.keys(YERLER)) {
  const b = fs.readFileSync(`${K}/masa/savas/${ad}.glb`), g = await new Promise((ok, f) => new GLTFLoader().parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '', ok, f)), ag = [], y = YERLER[ad], l = sonuc[ad] = {};
  g.scene.updateMatrixWorld(true); g.scene.traverse(o => { if (o.isMesh && !/Yaprak|Alev/.test(o.material.name)) ag.push(o); });
  // Üçgenler yarım birimlik karelere ayrılır: ışın her seferinde bütün modele değil, yalnızca o karedekilere bakar
  const KARE = 0.5, kutu = new Map(), v = new T.Vector3(), no = (i, j) => i * 4096 + j;
  ag.forEach(o => { const q = o.geometry.attributes.position, ix = o.geometry.index, P = new Float32Array(q.count * 3); for (let i = 0; i < q.count; i++) v.fromBufferAttribute(q, i).applyMatrix4(o.matrixWorld).toArray(P, i * 3);
    for (let i = 0; i < (ix ? ix.count : q.count); i += 3) { const u = [0, 1, 2].flatMap(j => { const k = (ix ? ix.getX(i + j) : i + j) * 3; return [P[k], P[k + 1], P[k + 2]]; }), h = (...l) => [Math.floor(Math.min(...l) / KARE), Math.floor(Math.max(...l) / KARE)], [a, c] = h(u[0], u[3], u[6]), [d, e] = h(u[2], u[5], u[8]); for (let m = a; m <= c; m++) for (let n = d; n <= e; n++) { const k = no(m + 200, n + 200); if (!kutu.has(k)) kutu.set(k, []); kutu.get(k).push(u); } } });
  const kutudaki = (x, z) => kutu.get(no(Math.floor(x / KARE) + 200, Math.floor(z / KARE) + 200)) || [];
  const boy = (x, z) => { let en = 0; for (const [ax, ay, az, bx, by, bz, cx, cy, cz] of kutudaki(x, z)) { const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (Math.abs(d) < 1e-9) continue; const s = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d, t = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d; if (s < -1e-6 || t < -1e-6 || s + t > 1 + 1e-6) continue; en = Math.max(en, s * ay + t * by + (1 - s - t) * cy); } return en; };
  // Modelin h boyundaki kesiti: (x, z) çevresindeki noktalar
  const kesit = (x, z, h, r) => { const l = []; for (let i = x - r - KARE; i <= x + r + KARE; i += KARE) for (let j = z - r - KARE; j <= z + r + KARE; j += KARE) for (const u of kutudaki(i, j)) for (const [a, b] of [[0, 3], [3, 6], [6, 0]]) { const p = u[a + 1] - h, q = u[b + 1] - h; if (p * q > 0 || p === q) continue; const t = p / (p - q), X = u[a] + (u[b] - u[a]) * t, Z = u[a + 2] + (u[b + 2] - u[a + 2]) * t; if (Math.hypot(X - x, Z - z) <= r) l.push([X, Z]); } return l; };
  // Ağaçtaki tahta: dalların en az değdiği yan. u: gövdeden uzaklığı
  const tunek = (k, y0, u) => { const [x, z] = HX.konum(k), s = Array.from({ length: 16 }, (_, i) => { const a = i * Math.PI / 8, X = x + u * Math.cos(a), Z = z + u * Math.sin(a); return { dx: X - x, dz: Z - z, c: [0.4, 0.8, 1.2, 1.6].reduce((t, d) => t + kesit(X, Z, y0 + d, 0.42).length, 0) }; }).sort((p, q) => p.c - q.c)[0]; console.log(ad, k, 'tahta, değen', s.c); yaz(k, 10, 1, y0, s.dx, s.dz); };
  const cember = (x, z, r, n) => Array.from({ length: n }, (_, i) => [r * Math.cos(i * 2 * Math.PI / n), r * Math.sin(i * 2 * Math.PI / n)]).map(([a, c]) => [a, c, boy(x + a, z + c)]);
  // Çevresindeki yüzeye en iyi uyan düzlem: { y, ex, ez, hata }
  const duzlem = (x, z) => { const p = [[0, 0, boy(x, z)], ...cember(x, z, 0.24, 6), ...cember(x, z, 0.45, 8)], n = p.length, top = f => p.reduce((t, q) => t + f(q), 0), o = top(q => q[2]) / n, ex = top(q => q[0] * q[2]) / top(q => q[0] * q[0]), ez = top(q => q[1] * q[2]) / top(q => q[1] * q[1]); return { y: o, ex, ez, hata: Math.max(...p.map(q => Math.abs(q[2] - o - ex * q[0] - ez * q[1]))) }; };
  const kaymalar = [[0, 0], ...[0.12, 0.24, 0.36].flatMap(r => Array.from({ length: 8 }, (_, i) => [r * Math.cos(i * Math.PI / 4), r * Math.sin(i * Math.PI / 4)]))], f2 = v => Math.round(v * 100) / 100;
  const yaz = (k, ft, zar, h, dx = 0, dz = 0, ex = 0, ez = 0) => { l[k] = [ft, zar, h, dx, dz, ex, ez].map(f2); };
  (CATI[ad] || []).forEach(k => { const [x, z] = HX.konum(k), e = kaymalar.map(([a, c]) => ({ a, c, ...duzlem(x + a, z + c) })).sort((p, q) => p.hata + Math.hypot(p.a, p.c) * 0.25 - q.hata - Math.hypot(q.a, q.c) * 0.25)[0]; yaz(k, 10, 1, e.y + Math.min(0.12, e.hata * 0.4), e.a, e.c, Math.max(-0.9, Math.min(0.9, e.ex)), Math.max(-0.9, Math.min(0.9, e.ez))); if (e.hata > 0.3) console.log(ad, k, 'çatı pürüzlü', f2(e.hata)); });
  y.esyalar.forEach(e => {
    const [x, z] = HX.konum(e.id);
    if (BOY[e.k]) {                                                     // taban en yüksek yerine oturur; ortası en yüksek olan nokta seçilir
      const s = kaymalar.slice(0, 17).map(([a, c]) => { const p = [boy(x + a, z + c), ...cember(x + a, z + c, 0.22, 6).map(q => q[2]), ...cember(x + a, z + c, 0.4, 8).map(q => q[2])], en = Math.max(...p); return { a, c, en, bos: p.reduce((t, q) => t + en - q, 0) / p.length + Math.hypot(a, c) * 0.2 }; }).sort((p, q) => p.bos - q.bos)[0]; yaz(e.id, BOY[e.k], 0, s.en, s.a, s.c);
    } else if (DAL[ad] && DAL[ad][e.id]) tunek(e.id, 3.25, 0.3); else if (e.k === 'agac') tunek(e.id, AGAC_Y, 0.52);
  });
}
fs.writeFileSync(`${K}/3d/yukseklik.json`, JSON.stringify(sonuc)); console.log(Object.entries(sonuc).map(([k, v]) => `${k} ${Object.keys(v).length}`).join(' · '));
