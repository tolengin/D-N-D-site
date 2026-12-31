/* Harita: tarayıcısız denemeler (motor, kayıt, ağ paketleri). node araclar/test/harita_test.js [motor|taslak|veri]   (parça verilmezse hepsi) */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const KOK = path.join(__dirname, '..', '..'), PARCA = process.argv[2] || '';
let gecen = 0, kalan = 0;
const dene = (ad, f) => { try { f(); gecen++; } catch (e) { kalan++; console.log('  KALDI  ' + ad + '\n         ' + String(e.message).split('\n').slice(0, 6).join('\n         ')); } };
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
console.log(`harita ${PARCA || 'hepsi'}: ${gecen} geçti, ${kalan} kaldı`);
process.exitCode = kalan ? 1 : 0;
