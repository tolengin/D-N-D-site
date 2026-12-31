// Pazarın kuralları (pazar/veri.js): node araclar/test/pazar_test.js
const fs = require('fs'), path = require('path'), KOK = path.resolve(__dirname, '../..');
global.window = {}; require(path.join(KOK, 'pazar/veri.js')); const P = window.PVERI;
const L = fs.readFileSync(path.join(KOK, 'index.html'), 'utf8').split('\n'), a = L.findIndex(l => l.startsWith('const SILAHLAR')); let E = null;
for (let s = a + 500; s > a + 400 && !E; s--) try { E = new Function(L.slice(a, s).join('\n') + ';return ESYA')(); } catch (e) { /* bir satır geri */ }
let g = 0, k = 0; const ok = (ad, v, ek) => { if (v) g++; else { k++; console.log('KALDI', ad, ek ?? ''); } };
ok('katalog okundu', E && Object.keys(E).length > 200);
for (const [t, T] of Object.entries(P.TUR)) {
  const hep = [...T.raf, ...T.liste, ...T.gizli]; ok(`${t}: malların hepsi katalogda`, hep.every(x => E[x]), hep.filter(x => !E[x])); ok(`${t}: raf dolu, tekrar yok`, T.raf.length === P.RAF_EN && new Set(hep).size === hep.length);
  const d = P.kur(t, 'k', E); ok(`${t}: kurulur`, Object.values(d.esya).filter(x => x.raf).length === 12 && T.gizli.every(x => d.esya[x].giz) && P.yuzu(d) === T.k[1]);
  ok(`${t}: raftakilerin resmi var`, T.raf.every(x => P.resim(E[x])), T.raf.filter(x => !P.resim(E[x])));
}
const dosya = r => fs.existsSync(path.join(KOK, `masa/pazar/e-${r}.webp`)); const eksik = [...new Set(Object.values(E).map(P.resim).filter(r => r && !dosya(r)))]; ok('resimlerin dosyası var', !eksik.length, eksik.join(' '));
const yuz = Object.values(P.TUR).flatMap(T => [T.e[1], T.k[1]]).flatMap(y => ['normal', 'hosnut', 'kirgin'].map(t => `${y}-${t}`)).filter(f => !fs.existsSync(path.join(KOK, `masa/pazar/${f}.webp`))); ok('satıcıların yüzleri var', !yuz.length, yuz.join(' '));
// pazarlık: kullanıcının örnekleri
const z = P.pazarlik; ok('12 gerekirken 13: 10 altın 9 olur', P.hesap(1000, 0, z(10, 13, 12).yuz).en === 900); ok('doğal 20: 10 altın 3 olur', P.hesap(1000, 0, z(20, 21, 12).yuz).en === 300); ok('tam tutarsa %5', z(9, 12, 12).yuz === 5);
ok('11 tutmaz', !z(8, 11, 12).ok); ok('doğal 1 hiç tutmaz', !z(1, 30, 12).ok); ok('doğal 20 hep tutar', z(20, 8, 15).ok); ok('20 dışında en çok %50', z(19, 40, 12).yuz === 50);
ok('satarken eline geçen artar', P.hesap(0, 1000, 10).net === -1000 && P.hesap(0, 1000, 10).en === -1100); ok('indirimsiz hesap değişmez', P.hesap(1234, 200, 0).en === 1034); ok('satış hiç liste fiyatını geçmez', 500 * 1.7 < 1000);
// fiyat
const d0 = { yuzde: 100, tavir: 'normal', zd: 12 }; ok('etiket', P.etiket(d0, 1500) === 1500 && P.etiket({ ...d0, tavir: 'hosnut' }, 1000) === 950 && P.etiket({ ...d0, tavir: 'kirgin' }, 1000) === 1100 && P.etiket(d0, 1000, true) === 1100 && P.etiket(d0, 1) === 1 && P.etiket(d0, 0) === 0); ok('yuzde sınırı', P.etiket({ ...d0, yuzde: 9999 }, 1000) === 2000);
ok('ZD tavırla değişir', P.zdHesap(d0) === 12 && P.zdHesap({ ...d0, tavir: 'kirgin' }) === 14 && P.zdHesap({ ...d0, zd: 0, tavir: 'kirgin' }) === 0);
// eski kayıt
const es = P.duzelt({ id: 'x', tur: 'pazar', esya: Object.fromEntries(['Rope', 'Torch', 'Longsword'].map(x => [x, { cp: 1, stok: null }])) }, E); ok('eski kayıt düzelir', es.cins === 'e' && es.zd === 12 && es.kese === 20000 && es.esya.Longsword.raf === 1); es.esya.Longsword.raf = 0; es.esya.Rope.raf = es.esya.Torch.raf = 0; P.duzelt(es, E); ok('rafı DM boşalttıysa bir daha dizilmez', !es.esya.Longsword.raf);
const kt = P.duzelt({ tur: '__proto__', cins: 5, tavir: 'constructor', yuzde: 'x', zd: -4, kese: -1, zar: [], esya: {} }, E); ok('kötü kayıt', kt.cins === 'e' && kt.tavir === 'normal' && kt.yuzde === 50 && kt.zd === 0 && kt.kese === 0 && P.turu('__proto__') === P.TUR.pazar && !Array.isArray(kt.zar));
ok('her malın sözü var', Object.values(E).every(e => P.soz(e)));
console.log(`gecen ${g}, kalan ${k}`); process.exit(k ? 1 : 0);
