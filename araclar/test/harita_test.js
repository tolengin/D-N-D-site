/* Harita: tarayıcısız denemeler (motor, kayıt, ağ paketleri). node araclar/test/harita_test.js [motor|taslak|veri]   (parça verilmezse hepsi) */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const KOK = path.join(__dirname, '..', '..'), PARCA = process.argv[2] || '';
let gecen = 0, kalan = 0;
const dene = (ad, f) => { try { f(); gecen++; } catch (e) { kalan++; console.log('  KALDI  ' + ad + '\n         ' + String(e.message).split('\n').slice(0, 6).map(x => x.slice(0, 220)).join('\n         ')); } };
// Tarayıcının çizim yüzeyi yerine boş bir tane: zemin hesabı yine yapılır, yalnızca boyanmaz
const bosCx = new Proxy({}, { get: (t, k) => k === 'createImageData' ? (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }) : k === 'measureText' ? () => ({ width: 50 }) : () => {}, set: () => true });
const belge = { createElement: () => ({ width: 0, height: 0, getContext: () => bosCx }) };
const oku = f => fs.readFileSync(path.join(KOK, f), 'utf8');
// Dosyaları sahte bir pencereyle çalıştırır (vm kutusu Math'i her seferinde kutudan sorduğu için on kat yavaş; o yalnızca sızıntı denemesinde)
function kap(dosyalar) { const w = {}; dosyalar.forEach(f => new Function('window', 'document', oku(f))(w, belge)); return w; }
const MOTOR = ['cizim', 'yapi', 'doga', 'dizgi'].map(f => `harita/${f}.js`);
const ozet = m => JSON.stringify(m, (k, v) => (['zemin', 'kiyi', 'iz', 'resim'].includes(k) ? undefined : ArrayBuffer.isView(v) ? Array.from(v).reduce((a, x) => (Math.imul(a, 31) + Math.round(x * 1e4)) | 0, 7) : v));

if (!PARCA || PARCA === 'motor') {
  const K = kap(MOTOR).HARITA;
  dene('dışarıya yalnızca HARITA çıkar', () => {
    const c = vm.createContext({ document: belge }), once = new Set(Object.getOwnPropertyNames(c)); c.window = c; MOTOR.forEach(f => vm.runInContext(oku(f), c));
    assert.deepEqual(Object.getOwnPropertyNames(c).filter(k => !once.has(k) && k !== 'window'), ['HARITA']); for (const ad of ['W', 'H', 'R', 'kis', 'YAPI', 'MRK']) assert.equal(vm.runInContext(`typeof ${ad}`, c), 'undefined', ad);
  });
  const u = K.hazirUlke(7), sehir = {};
  for (const b of Object.keys(K.BICIM)) sehir[b] = K.sehirHazir({ ad: 'X', bicim: b, boy: 1, tohum: 12 });
  dene('aynı tohum aynı ülkeyi verir', () => assert.equal(ozet(K.hazirUlke(7)), ozet(u)));
  dene('ülkede yerler, yollar ve ad var', () => { assert.ok(u.yer.length >= 5 && u.yol.length >= 4 && u.ad); u.yer.forEach(y => assert.ok(K.kara(u, y.x, y.y), y.ad + ' suda')); });
  dene('altı düzenin hepsinde ev ve yol var', () => { assert.equal(Object.keys(sehir).length, 6); for (const [b, m] of Object.entries(sehir)) assert.ok(m.ev.length > 40 && m.yol.length > 1 && m.yapi.length > 3, b); });
}
if ((!PARCA || PARCA === 'taslak') && fs.existsSync(path.join(KOK, 'gorseller/karakter-taslak/harita'))) {   // taslak yalnızca bu bilgisayarda durur
  const K = kap(MOTOR).HARITA, T = new Function('document', ['cizim', 'yapi', 'doga', 'dizgi'].map(f => oku(`gorseller/karakter-taslak/harita/${f}.js`)).join('\n') + '\nreturn { hazirUlke, sehirHazir };')(belge);
  dene('ülke onaylı taslakla birebir aynı', () => assert.equal(ozet(T.hazirUlke(7)), ozet(K.hazirUlke(7))));
  dene('şehir onaylı taslakla birebir aynı', () => { const o = { ad: 'X', bicim: 'liman', boy: 1, tohum: 12 }; assert.equal(ozet(T.sehirHazir(o)), ozet(K.sehirHazir(o))); });
}
if (!PARCA || PARCA === 'veri') {
  const w = kap([...MOTOR, 'harita/veri.js', 'harita/yol.js']), K = w.HARITA, V = w.HVERI, Y = w.HYOL, json = x => JSON.parse(JSON.stringify(x));
  const u = Object.assign(K.hazirUlke(7), { id: 'hulke', ust: '' }), s = Object.assign(K.sehirHazir({ ad: 'Akburç', bicim: 'tepe', boy: 2, tohum: 12 }), { id: 'hsehir', ust: 'hulke' });
  u.yer.forEach((y, i) => { y.id = 'y' + i; }); K.yolGuncel(u); K.yolGuncel(s);
  for (const [ad, m] of [['ülke', u], ['şehir', s]]) {
    const k = json(V.paketle(m)), g = V.ac(k);
    const duz = v => JSON.stringify(json(ArrayBuffer.isView(v) ? Array.from(v) : v), (q, o) => (o && typeof o === 'object' && !Array.isArray(o) ? Object.fromEntries(Object.entries(o).sort()) : o)), bek = { ...m, nehir: m.nehir.map(p => p.map(({ x, y }) => ({ x, y }))) };   // nehrin noktalarındaki t yalnızca kurulurken kullanılır
    dene(`${ad}: kaydet ve aç aynı haritayı verir`, () => { for (const d of ['f', 'sis', 'dag', 'tepe', 'agac', 'tarla', 'nehir', 'yol', 'ev', 'yapi', 'yer', 'yazi', 'sur', 'hazir', 'kose', 'adYer', 'ol', 'ad', 'tohum']) assert.ok(duz(g[d]) === duz(bek[d]), d + ' değişti: ' + duz(bek[d]).slice(0, 80) + ' / ' + duz(g[d]).slice(0, 80)); });
    dene(`${ad}: hesapla geri gelen parçalar kayıtta yok, kayıt küçük`, () => { for (const a of ['kiyi', 'iz', 'zemin']) assert.ok(!(a in k)); const b = JSON.stringify(k).length; assert.ok(b < 400e3, b + ' harf'); });
  }
  dene('bozuk kayıt haritayı düşürmez, kötü değer girmez', () => {
    assert.equal(V.ac(null), null); assert.equal(V.ac({ s: 2, tur: 'baska' }), null);
    const m = V.ac({ s: 2, tur: 'sehir', f: '!!', sis: 5, ad: 'x'.repeat(500), resim: 'javascript:alert(1)', yapi: [{ k: '__proto__', x: 1 }, { k: 'han', x: 'NaN', y: 1e99, b: -5 }, null, 7], ev: [{ w: 1e9 }], yol: [{ p: [{ x: 1, y: 1 }] }], tarla: [{ u: 'constructor', c: [[0, 0]] }], yer: [{ tur: 'toString' }] });
    assert.equal(m.ad.length, 40); assert.equal(m.resimD, ''); assert.equal(m.yapi.length, 1); assert.ok(m.yapi[0].y <= 1400 && m.yapi[0].b > 0 && m.yapi[0].x === 0); assert.ok(m.ev[0].w <= 200); assert.equal(m.yol.length + m.tarla.length + m.yer.length, 0);
  });
  const R = 'data:image/jpeg;base64,AAAA', eski = { kok: 'hkok', h: { hkok: { ad: 'Ülke haritası', ust: '', en: 1000, boy: 1000, v: 3, n: [{ id: 'n1', x: .5, y: .5, ad: 'Kuzburç', hedef: 'hic', kilit: true }, { id: 'n2', x: 0, y: 1, ad: 'Liman', hedef: '', kilit: false }], i: [{ id: 'i1', x: .5, y: .25, m: 'Kurtlar' }, { id: 'i2', x: 0, y: 0, m: '' }] }, hic: { ad: 'Kuzburç', ust: 'hkok', en: 800, boy: 500, n: [], i: [] } }, p: { hkok: { pid1: [1, 0] } } };
  dene('eski yüklenmiş harita şehirleri, kilitleri, işaretleri ve piyonlarıyla geçer', () => {
    const g = V.goc(eski, { hkok: R, hic: R }), k = V.ac(g.kayit.hkok, 1), i = V.ac(g.kayit.hic, 1);
    assert.equal(g.masada, 'hkok'); assert.equal(g.l.length, 1); assert.equal(k.resimD, R); assert.equal(i.ust, 'hkok');
    assert.deepEqual(json(k.yer.map(y => [y.id, y.x, y.y, y.ad, y.ic || '', !!y.acik])), [['n1', 800, 500, 'Kuzburç', 'hic', false], ['n2', 300, 1000, 'Liman', '', true]]);
    assert.deepEqual(json(k.yazi.map(y => [y.ad, y.x, y.y])), [['Kurtlar', 800, 250]]); assert.deepEqual(json(g.b.hkok.p.pid1), [1300, 0]); assert.ok(k.sis.every(v => v === 1));
    assert.deepEqual(json(g.yer.cev('hkok', 0, 0)), [300 / 1600, 0]); assert.deepEqual(json(V.goc({ kok: '', h: {} }, {}).l), []);
  });
  dene('oyuncunun listesinde gizli, sisli ve içi kapalı yer yok', () => {
    const m = V.ac(json(V.paketle(u)), 1), [a, b, c] = m.yer; m.sis.fill(0); for (const y of [a, b]) m.sis[(y.y / 10 | 0) * 160 + (y.x / 10 | 0)] = 1; b.gizli = true; a.ic = 'hsehir'; c.ic = 'hsehir'; c.acik = true;
    const l = V.oyuncuYer(m); assert.deepEqual(l.map(o => o.id), [a.id]); assert.equal(l[0].ic, ''); a.acik = true; assert.equal(V.oyuncuYer(m)[0].ic, 'hsehir'); assert.ok(!JSON.stringify(l).includes(b.ad) && !JSON.stringify(l).includes(c.ad));
  });
  dene('gelen kare ayıklanır', () => { const d = 'data:image/jpeg;base64,AAAA'; assert.ok(V.kareGecerli({ i: 0, v: 5, d })); for (const k of [{ i: 40, v: 1, d }, { i: -1, v: 1, d }, { i: 1.5, v: 1, d }, { i: 0, v: 'x', d }, { i: 0, v: 1, d: 'data:image/svg+xml;base64,AAAA' }, { i: 0, v: 1, d: d + 'A'.repeat(60001) }, { i: 0, v: 1, d: d + '" onload="x' }, null]) assert.ok(!V.kareGecerli(k)); });
  dene('gelen paket ayıklanır', () => {
    const t = V.temiz({ y: { kok: 'hk', h: { hk: { ad: 5, ust: '../x', yer: [{ id: 'A<b', x: 1e9, y: 'a', ad: 'z'.repeat(99), tur: '__proto__' }, 3], not: [{ id: 'n', s: 's<1', x: 5, y: 5, m: ' ' }, { id: 'n2', s: 'sa', x: 5, y: 5, m: 'k'.repeat(200) }], p: { sa: [5, -5], sb: 'x' } }, '<>': {} }, yol: [{ p: [[1, 2]] }, { p: [[1, 2], [3, 4]], kim: ['sa', {}], gun: 1e9, kip: 'x', t: -4 }], ist: 7 } });
    assert.equal(t.kok, 'hk'); assert.deepEqual(Object.keys(t.h), ['hk']); assert.equal(t.h.hk.yer.length, 1); assert.equal(t.h.hk.yer[0].x, 1600); assert.equal(t.h.hk.yer[0].tur, 'sehir'); assert.equal(t.h.hk.yer[0].ad.length, 40); assert.equal(t.h.hk.not.length, 1); assert.equal(t.h.hk.not[0].m.length, 60); assert.deepEqual(json(t.p.hk), { sa: [1, 0] });
    assert.equal(t.yol.length, 1); assert.equal(t.yol[0].gun, 99); assert.equal(t.yol[0].kip, 'dur'); assert.equal(t.ist, null); for (const b of [undefined, null, 5, { y: [] }, { y: { h: 'a', kok: 'constructor' } }]) assert.equal(V.temiz(b).kok, '');
  });
  dene('rota: yol bulur, gün verir, oradaysa yola çıkmaz', () => { const [a, b] = u.yer, r = Y.rota(u, a, b, b); assert.ok(r.p.length > 1 && r.p.length <= 502 && r.gun >= 1 && !r.deniz); assert.equal(Y.rota(u, a, { x: a.x + 5, y: a.y }, null), null); assert.deepEqual(json(r.p[0].map(v => Math.round(v / 20))), [Math.round(a.x / 20), Math.round(a.y / 20)]); });
  dene('yönelme eki', () => assert.deepEqual(['Akburç', 'Gökdere', 'Karakaya', 'Gümüşköy', 'Sisyurt'].map(Y.ek), ['Akburç’a', 'Gökdere’ye', 'Karakaya’ya', 'Gümüşköy’e', 'Sisyurt’a']));
  dene('yolculuk: bir gün geçer durur, gün değişince kimse yerinden oynamaz, varınca biter', () => {
    const y = { p: [[0, 0], [100, 0], [200, 0], [300, 0]], gun: 3, t: 0, f: 0, kip: 'gun' }; let g = 0; const yuru = () => { for (let i = 0; i < 400 && y.kip !== 'dur'; i++) g += Y.adim(y, .05).gun; };
    yuru(); assert.equal(g, 1); assert.equal(y.t, 1); assert.ok(Math.abs(Y.yerde(y).x - 100) < 1e-6); Y.gunDegis(y, 2); assert.equal(y.gun, 5); assert.ok(Math.abs(Y.yerde(y).x - 100) < 1e-6); assert.deepEqual(json(Y.gunler(y).map(q => [q[0], Math.round(q[1])])), [[2, 150], [3, 200], [4, 250], [5, 300]]);
    Y.gunDegis(y, -9); assert.equal(y.gun, 2); Y.gunDegis(y, 2); y.kip = 'hep'; yuru(); assert.equal(g, 4); assert.equal(y.f, 1); assert.equal(Y.yerde(y).x, 300); assert.equal(y.kip, 'dur');
  });
  dene('yolculuk saatle: 3 saat, sonra 5 saat; gece geçer; olayda durur', () => {
    const y = { p: [[0, 0], [160, 0]], gun: 2, t: 0, f: 0, kip: 'dur' }; let dk = 1440 + 480, gece = 0, olay = null, vardi = false;
    const yuru = (kip, s) => { if (s) y.son = s / 8; y.kip = kip; for (let i = 0; i < 4000 && y.kip !== 'dur'; i++) { const r = Y.adim(y, .04); if (r.gece) { gece++; dk = Y.sabah(dk); } dk += r.dk; olay = r.olay || olay; vardi = r.vardi; } };
    assert.equal(Y.saatDk(y, 3, dk), 1440 + 660); assert.equal(Y.saatDk(y, 11, dk), 2880 + 660);
    yuru('saat', 3); assert.equal(dk, 1440 + 660); assert.equal(Math.round(Y.yerde(y).x), 30); yuru('saat', 8); assert.equal(dk, 1440 + 960); assert.equal(gece, 0);
    assert.ok(Y.olayKoy(y, 11, 'Kurtlar')); assert.ok(!Y.olayKoy(y, 8, 'geçmiş')); assert.ok(!Y.olayKoy(y, 16, 'varış')); Y.gunDegis(y, -5); assert.equal(y.gun, 2);
    yuru('hep'); assert.equal(olay.ad, 'Kurtlar'); assert.equal(y.oldu, 'Kurtlar'); assert.equal(y.olay.length, 0); assert.equal(gece, 1); assert.equal(dk, 2880 + 660); assert.ok(!vardi);
    yuru('hep'); assert.ok(vardi); assert.equal(dk, 2880 + 960); assert.equal(y.oldu, '');
  });
  dene('gece: sabah sekiz; sabaha az kaldıysa sekiz saat dinlenirler', () => { assert.equal(Y.sabah(1440 + 960), 2880 + 480); assert.equal(Y.sabah(1440 + 60), 1440 + 480); assert.equal(Y.sabah(1440 + 360), 1440 + 840); });
  dene('olay oyuncunun paketinden geçse bile atılır', () => assert.ok(!JSON.stringify(V.temiz({ y: { yol: [{ id: 'a', kim: ['s1'], p: [[0, 0], [9, 9]], gun: 2, t: 0, f: 0, kip: 'saat', son: .5, olay: [{ s: 3, ad: 'GIZLI' }], oldu: 'GIZLI' }] } })).includes('GIZLI')));
}
console.log(`harita ${PARCA || 'hepsi'}: ${gecen} geçti, ${kalan} kaldı`);
process.exitCode = kalan ? 1 : 0;
