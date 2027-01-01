/* 3D savaş alanı: saf hesapların denemeleri (R8 2. iş, 1. adım). Tarayıcı gerekmez: node araclar/test/savas_test.js
   Kurallar SRD 5.2.1 (2024) metninden: "Playing on a Grid", "Moving around Other Creatures", "Cover", "Opportunity Attacks",
   "Ranged Attacks in Close Combat", "Dash", "Disengage", "Prone". */
'use strict';
const fs = require('fs'), path = require('path'), assert = require('assert/strict');
const kok = path.join(__dirname, '..', '..');
require(path.join(kok, 'savas', 'altigen.js'));
require(path.join(kok, 'savas', 'hakem.js'));
require(path.join(kok, 'savas', 'yerler.js'));
const { HX, HAKEM } = globalThis;

let gecen = 0, kalan = 0;
const dene = (ad, f) => { try { f(); gecen++; console.log('  geçti  ' + ad); } catch (e) { kalan++; console.log('  KALDI  ' + ad + '\n         ' + String(e.message).split('\n').slice(0, 6).join('\n         ')); } };

// Yarıçapı n olan altıgen biçimli boş yer
const alan = (n, ek = {}) => {
  const zemin = [];
  for (let q = -n; q <= n; q++) for (let r = -n; r <= n; r++) if (Math.abs(q + r) <= n) zemin.push(HX.ad(q, r));
  return { zemin, duvarlar: [], esyalar: [], baslangic: { oyuncu: [], dusman: [] }, ...ek };
};
const oy = (ek = {}) => ({ taraf: 'oyuncu', hiz: 30, erisim: 5, ...ek }), du = (ek = {}) => ({ taraf: 'dusman', hiz: 30, erisim: 5, ...ek });
const durum = (yer, kisiler) => ({ yer, kisi: Object.fromEntries(Object.entries(kisiler).map(([id, [k]]) => [id, k])), bilgi: Object.fromEntries(Object.entries(kisiler).map(([id, [, b]]) => [id, b])) });
const durulan = g => [...g].filter(([, v]) => v.dur).length;

console.log('Altıgen hesabı');
dene('bozuk ad kabul edilmez', () => { for (const v of ['', 'a,b', '1', '1,2,3', '1.5,2', '9999,0', null, undefined, {}, '__proto__', ' 1,2']) assert.equal(HX.coz(v), null, String(v)); assert.deepEqual(HX.coz('-3,4'), [-3, 4]); });
dene('eksi sıfır tek ada iner', () => assert.equal(HX.ad(-0, 0), '0,0'));
dene('komşu altı tane ve hepsi 1 uzakta', () => { const k = HX.komsu('2,-1'); assert.equal(new Set(k).size, 6); k.forEach(x => assert.equal(HX.uzak('2,-1', x), 1)); });
dene('çizgi uçları içerir, her adım komşudur', () => { const c = HX.cizgi('0,0', '4,-2'); assert.equal(c[0], '0,0'); assert.equal(c.at(-1), '4,-2'); assert.equal(c.length, HX.uzak('0,0', '4,-2') + 1); for (let i = 1; i < c.length; i++) assert.equal(HX.uzak(c[i - 1], c[i]), 1); });
dene('konum ve altıgen birbirine döner', () => { for (const k of ['0,0', '3,-5', '-7,2']) { const [x, z] = HX.konum(k); assert.equal(HX.bul(x + 0.3, z - 0.3), k); } });

console.log('Yürüme');
dene('düz zeminde 30 ft = 6 adım, kendi yeriyle 127 altıgen', () => { const D = durum(alan(12), { s1: ['0,0', oy()] }); const g = HAKEM.ulas(D, 's1', 30); assert.equal(g.size, 127); assert.equal(HX.yol(g, '6,0').length, 6); assert.equal(g.has('7,0'), false); });
dene('zor zemin iki adım; üst üste binmez', () => { const y = alan(6, { esyalar: [{ k: 'cali', id: '1,0', zor: true }, { k: 'moloz', id: '1,0', zor: true }] }); const D = durum(y, { s1: ['0,0', oy()] }); assert.equal(HAKEM.ulas(D, 's1', 30).get('1,0').bedel, 2); assert.equal(HAKEM.ulas(D, 's1', 5).has('1,0'), false); });
dene('duvardan geçilmez, dolaşılır; kapalı odaya girilmez', () => { const y = alan(6, { duvarlar: ['1,0', '1,-1', '0,1'] }); const D = durum(y, { s1: ['0,0', oy()] }); const g = HAKEM.ulas(D, 's1', 30); assert.equal(g.has('1,0'), false); assert.ok(HX.yol(g, '2,0').length > 2); const k = durum(alan(6, { duvarlar: HX.komsu('0,0') }), { s1: ['0,0', oy()] }); assert.equal(HAKEM.ulas(k, 's1', 30).size, 1); });
dene('kaç turda varılır: bu tur, üç tur, artan ft geçmez, dolu yerde durulmaz', () => {
  const D = durum(alan(16), { s1: ['0,0', oy()] }), g = HAKEM.ulas(D, 's1', 2000);
  assert.deepEqual(HAKEM.turlar(g, '4,0', 30, 30), { tur: 1, ft: 20, kalir: 10, mola: [] });
  const t = HAKEM.turlar(g, '14,0', 30, 30); assert.equal(t.tur, 3); assert.equal(t.ft, 70); assert.equal(t.kalir, 20); assert.equal(t.mola.length, 2); t.mola.forEach((k, i) => assert.equal(HX.uzak('0,0', k), 6 * (i + 1)));
  const s = HAKEM.turlar(g, '4,0', 0, 30); assert.equal(s.tur, 2); assert.deepEqual(s.mola, ['']);
  assert.equal(HAKEM.turlar(g, '4,0', 0, 0), null); assert.equal(HAKEM.turlar(g, '0,0', 30, 30), null);
  const z = alan(8, { esyalar: ['1,0', '2,0', '3,0', '4,0', '5,0', '6,0'].map(id => ({ k: 'moloz', id, zor: true })), duvarlar: alan(8).zemin.filter(k => k.split(',')[1] !== '0') }), Z = HAKEM.ulas(durum(z, { s1: ['0,0', oy()] }), 's1', 2000), y = HAKEM.turlar(Z, '4,0', 25, 25);
  assert.equal(y.ft, 40); assert.equal(y.tur, 2); assert.deepEqual(y.mola, ['2,0']); assert.equal(y.kalir, 5);      // 25 ft'te iki zor adım (20), kalan 5 ft yanar
  const A = durum({ ...z, esyalar: [] }, { s1: ['0,0', oy()], s2: ['6,0', oy()] }), d = HAKEM.turlar(HAKEM.ulas(A, 's1', 2000), '8,0', 30, 30); assert.deepEqual(d.mola, ['5,0']); assert.equal(d.tur, 2);      // turun sonu dostun üstüne denk gelirse bir önceki yer
});
dene('haritanın dışına çıkılmaz', () => assert.equal(HAKEM.ulas(durum(alan(2), { s1: ['0,0', oy()] }), 's1', 30).size, 19));
dene('dostun içinden bedelsiz geçilir, üstünde durulmaz', () => { const D = durum(alan(6), { s1: ['0,0', oy()], s2: ['1,0', oy()] }); const g = HAKEM.ulas(D, 's1', 30); assert.equal(g.get('1,0').dur, false); assert.equal(g.get('2,0').bedel, 2); assert.equal(durulan(g), 126); assert.deepEqual(HX.yol(g, '1,0'), []); });
dene('düşmanın içinden geçilmez', () => { const D = durum(alan(6), { s1: ['0,0', oy()], n1: ['1,0', du()] }); const g = HAKEM.ulas(D, 's1', 30); assert.equal(g.has('1,0'), false); assert.equal(g.get('2,0').bedel, 3); });
dene('yerde yatan düşmanın içinden geçilir ama zor zemindir (SRD)', () => { const D = durum(alan(6), { s1: ['0,0', oy()], n1: ['1,0', du({ baygin: true })] }); const e = HAKEM.ulas(D, 's1', 30).get('1,0'); assert.equal(e.bedel, 2); assert.equal(e.dur, false); });
dene('sürünürken her adım bir fazla (SRD)', () => { const g = HAKEM.ulas(durum(alan(8), { s1: ['0,0', oy({ yerde: true })] }), 's1', 30); assert.equal(g.has('3,0'), true); assert.equal(g.has('4,0'), false); });
dene('uzağa, dolu yere, bozuk ada yürünmez', () => { const D = durum(alan(8), { s1: ['0,0', oy()], s2: ['1,0', oy()] }); for (const h of ['7,0', '1,0', '0,0', 'x', '99,99']) assert.equal(HAKEM.yuru(D, 's1', h, 30).ok, false, h); assert.equal(HAKEM.yuru(D, 'yok', '1,1', 30).ok, false); });
dene('yürüyüş yolu ve ft bedeli döner', () => { const y = HAKEM.yuru(durum(alan(8), { s1: ['0,0', oy()] }), 's1', '3,0', 30); assert.equal(y.ok, true); assert.equal(y.ft, 15); assert.equal(y.yol.at(-1), '3,0'); });
dene('gizli düşman: oyuncu önünde durur, haber yalnızca DM\'e', () => { const y0 = alan(4); y0.zemin = y0.zemin.filter(k => k.endsWith(',0')); const D = durum(y0, { s1: ['0,0', oy()], n1: ['2,0', du({ gizli: true })] }); assert.equal(HAKEM.ulas(D, 's1', 30).has('3,0'), true, 'oyuncunun mavisi gizliyi ele vermez'); for (const h of ['3,0', '2,0']) { const y = HAKEM.yuru(D, 's1', h, 30); assert.equal(y.ok, true); assert.deepEqual(y.yol, ['1,0']); assert.equal(y.ft, 5); assert.equal(y.kesen, 'n1'); } });
dene('gizli düşmandan önceki yer dolu ise daha geride durur', () => { const y0 = alan(4); y0.zemin = y0.zemin.filter(k => k.endsWith(',0')); const D = durum(y0, { s1: ['0,0', oy()], s2: ['2,0', oy()], n1: ['3,0', du({ gizli: true })] }); assert.deepEqual(HAKEM.yuru(D, 's1', '4,0', 30).yol, ['1,0']); });

console.log('Fırsat saldırısı');
const F = durum(alan(8), { s1: ['0,0', oy()], n1: ['1,0', du()], n2: ['0,3', du({ erisim: 10 })] });
dene('erişimden çıkınca doğar', () => assert.deepEqual(HAKEM.firsat(F, 's1', ['-1,0', '-2,0']).map(x => [x.id, x.once]), [['n1', '0,0']]));
dene('erişim içinde dolaşınca doğmaz', () => assert.deepEqual(HAKEM.firsat(F, 's1', ['1,-1']), []));
dene('Disengage kapatır; yerde yatan düşman vuramaz', () => { assert.deepEqual(HAKEM.firsat(F, 's1', ['-1,0'], { ayril: true }), []); const D = durum(alan(8), { s1: ['0,0', oy()], n1: ['1,0', du({ baygin: true })] }); assert.deepEqual(HAKEM.firsat(D, 's1', ['-1,0']), []); });
dene('10 ft erişim iki altıgendir', () => { assert.equal(HAKEM.firsat(F, 's1', ['0,1', '0,0']).some(x => x.id === 'n2'), true); });
dene('gizli düşman yalnızca DM hesabında', () => { const D = durum(alan(8), { s1: ['0,0', oy()], n1: ['1,0', du({ gizli: true })] }); assert.equal(HAKEM.firsat(D, 's1', ['-1,0']).length, 0); assert.equal(HAKEM.firsat(D, 's1', ['-1,0'], { hepsi: true }).length, 1); });

console.log('Siper ve menzil');
const siperle = (esyalar, ek = {}, duvarlar = []) => HAKEM.siper(durum(alan(8, { esyalar, duvarlar }), { s1: ['0,0', oy()], n1: ['4,0', du()], ...ek }), 's1', 'n1').ac;
dene('arada bir şey yoksa siper yok; yan yana siper yok', () => { assert.equal(siperle([]), 0); assert.equal(HAKEM.siper(durum(alan(3), { s1: ['0,0', oy()], n1: ['1,0', du()] }), 's1', 'n1').ac, 0); });
dene('yarım +2, dörtte üç +5, toplanmaz: en iyisi', () => { assert.equal(siperle([{ k: 'fici', id: '2,0', siper: 2 }]), 2); assert.equal(siperle([{ k: 'fici', id: '2,0', siper: 2 }, { k: 'sutun', id: '3,0', siper: 5 }]), 5); });
dene('aradaki yaratık yarım siper verir (SRD); yerde yatan vermez', () => { assert.equal(siperle([], { s2: ['2,0', oy()] }), 2); assert.equal(siperle([], { s2: ['2,0', oy({ baygin: true })] }), 0); });
dene('duvar tam siper: hedef alınamaz', () => { assert.equal(siperle([], {}, ['2,0']), 9); const D = durum(alan(8, { duvarlar: ['2,0'] }), { s1: ['0,0', oy()], n1: ['4,0', du()] }); assert.equal(HAKEM.menzil(D, 's1', 'n1', { menzil: [150, 600] }).durum, 'kapali'); });
dene('iki altıgenin arasından geçen çizgide saldıranın yararına', () => { const D = durum(alan(4, { duvarlar: ['1,0'] }), { s1: ['0,0', oy()], n1: ['1,1', du()] }); assert.equal(HAKEM.siper(D, 's1', 'n1').ac, 0); });
dene('siper iki yönde aynı', () => { const y = alan(6, { duvarlar: ['1,1', '-2,3'], esyalar: [{ k: 'f', id: '2,-1', siper: 2 }, { k: 's', id: '-1,-1', siper: 5 }] }); for (const a of y.zemin) { const D = durum(y, { s1: ['0,0', oy()], n1: [a, du()] }); if (a !== '0,0') assert.equal(HAKEM.siper(D, 's1', 'n1').ac, HAKEM.siper(D, 'n1', 's1').ac, a); } });
dene('yakın silah: 5 ft yeter, 10 ft uzak; erişimli silah 10 ft', () => { const D = k => durum(alan(8), { s1: ['0,0', oy()], n1: [k, du()] }); assert.equal(HAKEM.menzil(D('1,0'), 's1', 'n1', { erisim: 5 }).durum, 'yeter'); const u = HAKEM.menzil(D('2,0'), 's1', 'n1', { erisim: 5 }); assert.equal(u.durum, 'uzak'); assert.equal(u.ft, 10); assert.equal(HAKEM.menzil(D('2,0'), 's1', 'n1', { erisim: 10 }).durum, 'yeter'); });
dene('Longbow 150 / 600', () => { const y = alan(1); y.zemin = Array.from({ length: 125 }, (_, i) => HX.ad(i, 0)); const m = k => HAKEM.menzil(durum(y, { s1: ['0,0', oy()], n1: [HX.ad(k, 0), du()] }), 's1', 'n1', { menzil: [150, 600] }); assert.equal(m(30).durum, 'yeter'); assert.deepEqual(m(30).dz, []); assert.equal(m(31).durum, 'yeter'); assert.equal(m(31).dz.length, 1); assert.equal(m(120).durum, 'yeter'); assert.equal(m(121).durum, 'uzak'); });
dene('dibinde düşman varken menzilli atış dezavantajlı', () => { const D = b => durum(alan(8), { s1: ['0,0', oy()], n1: ['4,0', du()], n2: ['-1,0', du(b)] }); assert.equal(HAKEM.menzil(D(), 's1', 'n1', { menzil: [80, 320] }).dz.length, 1); assert.equal(HAKEM.menzil(D({ baygin: true }), 's1', 'n1', { menzil: [80, 320] }).dz.length, 0); assert.equal(HAKEM.menzil(D(), 's1', 'n2', { erisim: 5 }).dz.length, 0); });

console.log('Görüş');
// Ortasında duvar olan yer; duvarın tek açıklığı (0,4)'te. s1 batıda, n1 doğuda
const bolme = ['0,-6', '0,-5', '0,-4', '0,-3', '0,-2', '0,-1', '0,0', '0,1', '0,2', '0,3', '0,5', '0,6'];
const G = (gorus, ek = {}, yer = {}) => ({ ...durum(alan(6, { duvarlar: bolme, ...yer }), { s1: ['-3,0', oy()], n1: ['3,0', du()], ...ek }), gorus });
dene('duvarın ardındaki düşman görünmez; görüş kapalıysa görünür; DM hep görür', () => { assert.equal(HAKEM.gorunur(G('kendi'), 's1', 'n1'), false); assert.equal(HAKEM.gorunur(G(''), 's1', 'n1'), true); assert.equal(HAKEM.gorunur(G('kendi'), 's1', 'n1', { hepsi: true }), true); assert.equal(HAKEM.gorunur(G('kendi'), 'n1', 's1'), true); });
dene('sütun, fıçı ve yaratık görüşü kesmez; tam siper keser', () => { const D = (siper, ek = {}) => ({ ...durum(alan(6, { esyalar: siper ? [{ k: 'x', id: '1,0', siper }] : [] }), { s1: ['0,0', oy()], n1: ['3,0', du()], ...ek }), gorus: 'kendi' }); for (const s of [0, 2, 5]) assert.equal(HAKEM.gorunur(D(s), 's1', 'n1'), true, String(s)); assert.equal(HAKEM.gorunur(D(0, { n2: ['1,0', du()] }), 's1', 'n1'), true); assert.equal(HAKEM.gorunur(D(9), 's1', 'n1'), false); });
dene('görünen hedef alınabilir, görünmeyen alınamaz; iki yönde aynı', () => { const y = alan(6, { duvarlar: bolme }); for (const k of y.zemin) if (!bolme.includes(k) && k !== '-3,0') { const D = { ...durum(y, { s1: ['-3,0', oy()], n1: [k, du()] }), gorus: 'kendi' }, g = HAKEM.gorunur(D, 's1', 'n1'); assert.equal(HAKEM.siper(D, 's1', 'n1').ac !== 9, g, k); assert.equal(HAKEM.siper(D, 'n1', 's1').ac !== 9, g, k); } });
dene('takım: ayaktaki dostun gördüğünü ben de görürüm, baygın dostunkini görmem', () => { const D = (g, b) => G(g, { s2: ['3,2', oy(b)] }); assert.equal(HAKEM.gorunur(D('kendi'), 's1', 'n1'), false); assert.equal(HAKEM.gorunur(D('takim'), 's1', 'n1'), true); assert.equal(HAKEM.gorunur(D('takim', { baygin: true }), 's1', 'n1'), false); });
dene('gizli düşman görüşte de görünmez; dost duvarın ardında da bilinir', () => { const D = { ...durum(alan(4), { s1: ['0,0', oy()], n1: ['2,0', du({ gizli: true })] }), gorus: 'kendi' }; assert.equal(HAKEM.gorunur(D, 's1', 'n1'), false); assert.equal(HAKEM.gorunur(G('kendi', { s2: ['3,2', oy()] }), 's1', 's2'), true); });
dene('görülen altıgenler: kendi yerim ve duvarın önü var, ardı yok', () => { const g = HAKEM.gorus(G('kendi'), 's1'); assert.ok(g.has('-3,0') && g.has('0,0')); assert.equal(g.has('1,0'), false); assert.equal(g.has('3,0'), false); assert.equal(HAKEM.gorus(G(''), 's1').size, 127); });
dene('mavi alan görünmeyen düşmanı ele vermez', () => { const a = HAKEM.ulas(G('kendi'), 's1', 60), D = G('kendi'); delete D.kisi.n1; assert.deepEqual([...a.keys()].sort(), [...HAKEM.ulas(D, 's1', 60).keys()].sort()); });
dene('yolda düşman görünürse orada durulur, kalan yürüme durur', () => { const D = G('kendi', { s1: ['-3,4', oy()], n1: ['4,0', du()] }), y = HAKEM.yuru(D, 's1', '2,4', 30); assert.equal(y.ok, true); assert.deepEqual(y.gordu, ['n1']); assert.ok(y.ft < 25, String(y.ft)); D.kisi.s1 = y.yol.at(-1); assert.equal(HAKEM.gorunur(D, 's1', 'n1'), true); const z = HAKEM.yuru(D, 's1', '2,4', 30 - y.ft); assert.equal(z.yol.at(-1), '2,4'); assert.deepEqual(z.gordu, []); });
dene('duvarın ardından fırsat saldırısı yapılmaz', () => { const D = durum(alan(6, { duvarlar: ['1,0'] }), { s1: ['0,0', oy()], n1: ['2,0', du({ erisim: 10 })] }); assert.equal(HAKEM.firsat(D, 's1', ['-1,0']).length, 0); D.yer.duvarlar = []; assert.equal(HAKEM.firsat(D, 's1', ['-1,0']).length, 1); });

console.log('Tur hakları');
const T0 = () => HAKEM.hakAc('s1', 30), harca = (t, ...is) => is.reduce((x, [ne, ek]) => { const s = HAKEM.hakHarca(x, ne, ek); assert.equal(s.ok, true, ne + ': ' + s.neden); return s.tur; }, t);
dene('Extra Attack: iki vuruş bir eylem, üçüncüsü olmaz', () => { const t = harca(T0(), ['vurus', { hak: 2 }], ['vurus', { hak: 2 }]); assert.equal(t.eylem, 0); assert.equal(HAKEM.hakHarca(t, 'vurus', { hak: 2 }).ok, false); });
dene('Action Surge bir eylem daha; büyüye harcanmaz (SRD)', () => { const t = harca(T0(), ['eylem'], ['surge'], ['vurus', { hak: 2 }], ['vurus', { hak: 2 }]); assert.equal(HAKEM.hakHarca(t, 'eylem').ok, false); const b = harca(T0(), ['eylem', { buyu: true }], ['surge']); assert.equal(HAKEM.hakHarca(b, 'eylem', { buyu: true }).ok, false); assert.equal(HAKEM.hakHarca(b, 'vurus', { hak: 1 }).ok, true); });
dene('önce Action Surge, sonra vuruş: büyü hakkı durur', () => { const t = harca(T0(), ['surge'], ['vurus', { hak: 1 }], ['eylem', { buyu: true }]); assert.equal(t.eylem + t.surge, 0); });
dene('Dash ile 60 ft; hız sıfırsa sıfır', () => { assert.equal(HAKEM.kalanFt(harca(T0(), ['dash'])), 60); assert.equal(HAKEM.kalanFt(harca(HAKEM.hakAc('s1', 0), ['dash'])), 0); });
dene('Rogue Dash\'i bonus eylemle yapar', () => { const t = harca(T0(), ['dash', { bonus: true }]); assert.equal(t.eylem, 1); assert.equal(t.bonus, 0); });
dene('yürüme bölünür, fazlası olmaz', () => { const t = harca(T0(), ['yuru', { ft: 10 }], ['vurus', { hak: 1 }], ['yuru', { ft: 20 }]); assert.equal(HAKEM.kalanFt(t), 0); assert.equal(HAKEM.hakHarca(t, 'yuru', { ft: 5 }).ok, false); });
dene('yerden kalkmak hızın yarısı (SRD)', () => assert.equal(HAKEM.kalanFt(harca(T0(), ['kalk'])), 15));
dene('DM izni hakkı eksiye düşürmez; verilen tur değişmez', () => { const t = harca(T0(), ['eylem']), s = HAKEM.hakHarca(t, 'eylem', { izin: true }); assert.equal(s.ok, true); assert.equal(s.tur.eylem, 0); const a = T0(); HAKEM.hakHarca(a, 'eylem'); assert.equal(a.eylem, 1); });
dene('bilinmeyen iş ve bozuk sayı reddedilir', () => { assert.equal(HAKEM.hakHarca(T0(), 'uc').ok, false); for (const ft of [-5, NaN, Infinity, '10', undefined]) assert.equal(HAKEM.hakHarca(T0(), 'yuru', { ft }).ok, false, String(ft)); });

console.log('Dizilim');
dene('herkes kendi ucunda, kimse üst üste değil; 30 düşman taşmaz', () => {
  const y = alan(8, { duvarlar: ['0,0'], esyalar: [{ k: 'kaya', id: '6,-1', gecilmez: true }], baslangic: { oyuncu: ['-6,0', '-6,1'], dusman: ['6,0', '6,-1'] } });
  const l = [...Array(5)].map((_, i) => ({ id: 's' + i, taraf: 'oyuncu' })).concat([...Array(30)].map((_, i) => ({ id: 'n' + i, taraf: 'dusman' })));
  const k = HAKEM.dizil(y, l), v = Object.values(k); assert.equal(v.length, 35); assert.equal(new Set(v).size, 35); v.forEach(x => assert.ok(y.zemin.includes(x) && x !== '0,0' && x !== '6,-1')); assert.equal(k.s0, '-6,0');
});
dene('sonradan gelen, var olanları kıpırdatmaz', () => { const y = alan(3, { baslangic: { oyuncu: ['0,0'], dusman: ['3,0'] } }); const k = HAKEM.dizil(y, [{ id: 's1', taraf: 'oyuncu' }, { id: 's2', taraf: 'oyuncu' }], { s1: '0,0' }); assert.equal(k.s1, '0,0'); assert.equal(HX.uzak(k.s2, '0,0'), 1); });
dene('yer kalmazsa yersiz kalan listede olmaz', () => { const y = alan(1, { baslangic: { oyuncu: ['0,0'], dusman: [] } }); assert.equal(Object.keys(HAKEM.dizil(y, [...Array(9)].map((_, i) => ({ id: 's' + i, taraf: 'oyuncu' })))).length, 7); });

console.log('Zar (sitedeki die işlevi, 1\'er milyon atış)');
{
  const kaynak = (fs.readFileSync(path.join(kok, 'index.html'), 'utf8').match(/^function die\(sides\) \{[\s\S]*?^\}/m) || [])[0];
  const kod = fs.readFileSync(path.join(kok, 'index.html'), 'utf8');
  const die = kaynak && new Function('window', 'crypto', kaynak + '; return die;')({ crypto: globalThis.crypto }, globalThis.crypto);
  for (const kim of ['oyuncu', 'düşman']) dene(`${kim}: d20'nin her yüzü %5 ± 0,15`, () => { const s = Array(21).fill(0), N = 1e6; for (let i = 0; i < N; i++) s[die(20)]++; for (let y = 1; y <= 20; y++) assert.ok(Math.abs(s[y] / N * 100 - 5) < 0.15, `${y}: %${(s[y] / N * 100).toFixed(3)}`); });
  dene('düşmanın inisiyatifi de aynı zardan', () => assert.match(kod, /npcler\(\)\.filter\(npcSavasir\)\.map\(n => \(\{ n, d: die\(20\) \}\)\)/));
}
dene('silahın türü: SRD silahlarının hepsi tanınır, İngilizcesi ve Türkçesi aynı türü verir', () => {
  const kod = fs.readFileSync(path.join(__dirname, '../../index.html'), 'utf8'), b = kod.indexOf('const SILAHLAR = ['), l = [...kod.slice(b, kod.indexOf('\n];', b)).matchAll(/\['([^']+)', '([^']+)', '\w+'\]/g)];
  assert.equal(l.length, 38); l.forEach(([, en, tr]) => { const e = HAKEM.vurusTuru(en + ': vuruş zarı'); assert.ok(HAKEM.VURUS.includes(e), en); assert.equal(HAKEM.vurusTuru(tr + ': vuruş zarı'), e, `${en} / ${tr}`); });
  for (const [ad, t] of [['Dagger', 'hancer'], ['Shortsword', 'kilic'], ['Greatsword', 'buyukkilic'], ['Greataxe', 'balta'], ['Warhammer', 'topuz'], ['Quarterstaff', 'sopa'], ['Longbow', 'ok'], ['Hand Crossbow', 'arbalet'], ['Isırık: vuruş zarı', 'pence'], ['Yumruk / tekme: vuruş zarı', 'yumruk'], ['Fire Bolt: büyü saldırısı', 'ates'], ['Ray of Frost: büyü saldırısı', 'buz'], ['Ice Knife: büyü saldırısı', 'buz'], ['Shocking Grasp', 'simsek'], ['Eldritch Blast: büyü saldırısı', 'buyu']]) assert.equal(HAKEM.vurusTuru(ad), t, ad);
  for (const [ad, t] of [['Thorn Whip: büyü saldırısı', 'buyu'], ['Büyü saldırısı', 'buyu'], ['Witch Bolt: büyü saldırısı', 'simsek']]) assert.equal(HAKEM.vurusTuru(ad), t, ad);
  assert.equal(HAKEM.vurusTuru('Kemik çubuk', '1d6+2 bludgeoning'), 'topuz'); assert.equal(HAKEM.vurusTuru('Bilinmeyen', ''), ''); assert.equal(HAKEM.vurusTuru(undefined, null), '');
});
dene('vuruş sesleri: sahnenin çaldığı her ses dosyası ses/ klasöründe', () => {
  const kod = fs.readFileSync(path.join(__dirname, '../../savas/sahne.js'), 'utf8'), l = kod.match(/const SESLER = \[([^\]]+)\]/)[1].match(/'[\w-]+'/g).map(x => x.slice(1, -1)).filter(x => x !== 'arbalet').concat('arbalet', HAKEM.VURUS);
  l.forEach(ad => assert.ok(fs.existsSync(path.join(__dirname, `../../ses/v-${ad}.mp3`)), ad));
});
dene('karanlık: meşale 20 ft; 4 altıgendeki düşman tanınır, 5 altıgendeki tanınmaz, en yakın kahraman sayılır', () => {
  assert.equal(HAKEM.isikta(['0,0'], '4,0'), true); assert.equal(HAKEM.isikta(['0,0'], '5,0'), false); assert.equal(HAKEM.isikta(['0,0', '4,0'], '5,0'), true); assert.equal(HAKEM.isikta([], '0,0'), false);
});
dene('hava: mağara hep karanlık, orman yalnızca gece, sokak hiç; saat bilinmiyorsa gündüz', () => {
  const Y = globalThis.YERLER, k = (y, dk) => HAKEM.karanlikMi(Y[y], dk);
  assert.ok(k('magara', 720) && k('zindan') && !k('sokak', 0) && k('orman', 0) && k('orman', 1080) && k('orman', 1320) && !k('orman', 360) && !k('orman', 720) && !k('orman', 1000) && !k('orman'));
});
dene('yanan ışık: 20 ft çevresini aydınlatır, duvarın ardını aydınlatmaz', () => {
  const z = []; for (let q = -8; q <= 8; q++) for (let r = -8; r <= 8; r++) z.push(q + ',' + r);
  const duvar = []; for (let r = -8; r <= 8; r++) duvar.push('2,' + r);
  const Y = { zemin: z, duvarlar: duvar, esyalar: [], isik: { ates: '0,0' }, karanlik: true }, t = (k, oy = [], goz = []) => HAKEM.taninir(Y, 0, k, oy, goz);
  assert.ok(t('-4,0')); assert.ok(!t('-5,0')); assert.ok(!t('3,0'), 'duvarın ardı'); assert.ok(t('3,0', ['5,0']), 'kahramanın ışığı');
  assert.ok(t('-7,0', [], [{ k: '1,0', gor: 60 }])); assert.ok(!t('6,0', [], [{ k: '1,0', gor: 120 }]), 'karanlık görüş duvarı delmez'); assert.ok(!t('-7,0', [], [{ k: '1,0', gor: 0 }]));
});
dene('karanlık görüş: 60 ft 12 altıgen, 120 ft 24 altıgen', () => {
  const z = []; for (let q = 0; q <= 26; q++) z.push(q + ',0', q + ',1', q + ',-1');
  const Y = { zemin: z, duvarlar: [], esyalar: [], karanlik: true }, t = (k, gor) => HAKEM.taninir(Y, 0, k, [], [{ k: '0,0', gor }]);
  assert.ok(t('12,0', 60) && !t('13,0', 60) && t('13,0', 120) && t('24,0', 120) && !t('25,0', 120));
});
dene('yerlerdeki ışıklar: her biri açık zeminde; oyuncular karanlıkta başlar', () => {
  for (const y of Object.values(globalThis.YERLER)) { const A = HAKEM.aydin(y); Object.values(y.isik || {}).forEach(k => assert.ok(y.zemin.includes(k) && !y.duvarlar.includes(k), y.k + ' ' + k)); y.baslangic.oyuncu.forEach(k => assert.ok(!A.has(k) || A.get(k) > 4, y.k + ' ' + k)); }
});

/* ───────── Büyünün alanı (10. adım) ───────── */
const ALAN_YER = { k: 'dene', ad: 'Dene', zemin: [], duvarlar: [], esyalar: [], basla: { oyuncu: [], dusman: [] } };
for (let q = -12; q <= 12; q++) for (let r = -12; r <= 12; r++) if (HX.uzak('0,0', q + ',' + r) <= 12) ALAN_YER.zemin.push(q + ',' + r);
const alD = (kisi, yer = ALAN_YER) => ({ yer, gorus: '', kisi, bilgi: Object.fromEntries(Object.keys(kisi).map(k => [k, { taraf: k[0] === 's' ? 'oyuncu' : 'dusman', erisim: 5, hiz: 30, gizli: false, baygin: false, yerde: false }])) });
const yonler = HX.komsu('0,0');
dene('Fireball: 20 ft = merkezden 4 altıgen, 61 altıgen; atan da içindeyse yanar', () => {
  const D = alD({ s1: '0,0', n1: '4,0', n2: '5,0' }), r = HAKEM.alan(D, 's1', ['daire', 20], '1,0', 150);
  assert.equal(r.k.size, 61); assert.deepEqual(r.kisi.sort(), ['n1', 'n2', 's1']); assert.equal(r.durum, 'yeter');
  assert.deepEqual(HAKEM.alan(D, 's1', ['daire', 20], '9,0', 150).kisi.sort(), ['n2']);
});
dene('Burning Hands: 15 ft koni altı yöne de aynı sayıda altıgen, atanı ve arkasını yakmaz', () => {
  const b = yonler.map(y => HAKEM.alan(alD({ s1: '0,0' }), 's1', ['koni', 15], y));
  assert.equal(new Set(b.map(x => x.k.size)).size, 1); assert.ok(b[0].k.size >= 6 && b[0].k.size <= 9, String(b[0].k.size));
  b.forEach((x, i) => { assert.ok(x.k.has(yonler[i])); assert.ok(!x.k.has('0,0')); assert.ok(!x.k.has(yonler[(i + 3) % 6])); assert.ok([...x.k].every(k => HX.uzak('0,0', k) <= 3)); });
});
dene('Lightning Bolt: 100 ft düz çizgi, kopuksuz, tek sıra; Gust of Wind daha geniş', () => {
  for (const h of ['3,0', '2,-1', '1,1', '-1,4']) { const r = HAKEM.alan(alD({ s1: '0,0' }), 's1', ['cizgi', 100], h), l = [...r.k].sort((a, b) => HX.uzak('0,0', a) - HX.uzak('0,0', b)); assert.equal(l.length, 12); l.forEach((k, i) => assert.equal(HX.uzak('0,0', k), i + 1)); }
  assert.ok(HAKEM.alan(alD({ s1: '0,0' }), 's1', ['cizgi', 60, 10], '1,0').k.size > 12);
});
dene('Thunderwave: 15 ft küp atanın önünde; arkadakine değmez', () => {
  const r = HAKEM.alan(alD({ s1: '0,0', n1: '1,0', n2: '-1,0', n3: '3,0', n4: '4,0' }), 's1', ['on', 15], '1,0'); assert.deepEqual(r.kisi.sort(), ['n1', 'n3']); assert.ok(r.k.size >= 8 && r.k.size <= 13, String(r.k.size));
});
dene('Web 20 ft kare: yaklaşık 16 karelik yer; Spirit Guardians 15 ft çevre, atanın kendisi sayılmaz', () => {
  const w = HAKEM.alan(alD({ s1: '0,0' }), 's1', ['kare', 20], '5,0', 60).k.size; assert.ok(w >= 16 && w <= 25, String(w));
  const g = HAKEM.alan(alD({ s1: '0,0', n1: '3,0', n2: '4,0' }), 's1', ['ben', 15], '0,0'); assert.equal(g.k.size, 36); assert.deepEqual(g.kisi, ['n1']);
});
dene('menzil dışı ve önü kapalı yer söylenir; duvarın arkasına alan girmez; yönsüz ya da bozuk yer null', () => {
  const Y = { ...ALAN_YER, duvarlar: ALAN_YER.zemin.filter(k => k.split(',')[0] === '3') }, D = alD({ s1: '0,0', n1: '5,0' }, Y);
  assert.deepEqual([HAKEM.alan(D, 's1', ['daire', 5], '-9,0', 30)].map(x => [x.durum, x.fazla])[0], ['uzak', 15]);
  assert.equal(HAKEM.alan(D, 's1', ['daire', 5], '5,0', 150).durum, 'kapali'); assert.ok(!HAKEM.alan(D, 's1', ['daire', 20], '1,0', 150).kisi.includes('n1'));
  assert.equal(HAKEM.alan(D, 's1', ['koni', 15], '0,0'), null); assert.equal(HAKEM.alan(D, 's1', ['koni', 15], 'x'), null); assert.equal(HAKEM.alan(D, 'yok', ['daire', 5], '1,0'), null);
});

console.log('Yükseklik');
{ // açık bir alan: 3,0'da 3 ft sandık, 0,3'te 5 ft kaya, 3,-3 çevresinde 10 ft çatı (zar ister), 5,0'da sütun
  const zemin = HX.icinde ? [] : [], R = 9; for (let q = -R; q <= R; q++) for (let r = -R; r <= R; r++) if (HX.uzak('0,0', `${q},${r}`) <= R) zemin.push(`${q},${r}`);
  const CATI = ['3,-3', '4,-3', '3,-4', '4,-4'], Y = { zemin, duvarlar: CATI, esyalar: [{ k: 'sandik', id: '3,0', siper: 2, gecilmez: true }, { k: 'kaya', id: '0,3', siper: 5, gecilmez: true }, { k: 'sutun', id: '5,0', siper: 5, gecilmez: true }, { k: 'cali', id: '-3,0', siper: 9, zor: true }, { k: 'ucurum', id: '-5,0', gecilmez: true }], baslangic: { oyuncu: ['0,0'], dusman: ['6,-6'] }, kat: { '3,0': [3, 0], '0,3': [5, 0], ...Object.fromEntries(CATI.map(k => [k, [10, 1]])) } };
  const o = (e = {}) => ({ taraf: 'oyuncu', erisim: 5, ...e }), d = (e = {}) => ({ taraf: 'dusman', erisim: 5, ...e }), D = (kisi, ek = {}) => ({ yer: Y, gorus: 'kendi', kisi, bilgi: Object.fromEntries(Object.keys(kisi).map(x => [x, x[0] === 's' ? o(ek[x]) : d(ek[x])])), yuk: ek.yuk });
  const bed = (D, id, k, ft = 200) => (HAKEM.ulas(D, id, ft).get(k) || {}).bedel;
  dene('tırmanmak her ft için bir ft fazla tutar; tırmanma hızı olan ödemez; 5 ft ve altı bedava iner', () => {
    assert.equal(bed(D({ s1: '2,0' }), 's1', '3,0'), 2); assert.equal(bed(D({ s1: '0,2' }), 's1', '0,3'), 3); assert.equal(bed(D({ s1: '3,-2' }), 's1', '3,-3'), 5);
    assert.equal(bed(D({ s1: '3,-2' }, { s1: { tir: true } }), 's1', '3,-3'), 3); assert.equal(bed(D({ s1: '0,3' }), 's1', '0,2'), 1); assert.equal(bed(D({ s1: '3,-3' }), 's1', '3,-2'), 5); assert.equal(bed(D({ s1: '3,-3' }), 's1', '4,-3'), 1);
  });
  dene('çatı zar ister: kişi dibinde durur; tırmanma hızı olan, uçan ve DM\'in yürüttüğü istemez; sandık istemez', () => {
    const r = HAKEM.yuru(D({ s1: '3,0' }), 's1', '3,-3', 100); assert.ok(r.ok); assert.deepEqual(r.tirman, { k: '3,-3', ft: 25 }); assert.equal(HX.uzak(r.yol[r.yol.length - 1], '3,-3'), 1);
    assert.deepEqual(HAKEM.yuru(D({ s1: '3,-2' }), 's1', '3,-3', 30).yol, []); assert.equal(HAKEM.yuru(D({ s1: '3,-2' }, { s1: { tir: true } }), 's1', '3,-3', 30).tirman, null); assert.equal(HAKEM.yuru(D({ s1: '3,-2' }), 's1', '3,-3', 30, { zarsiz: true }).tirman, null);
    assert.equal(HAKEM.yuru(D({ s1: '2,0' }), 's1', '3,0', 30).tirman, null); assert.equal(HAKEM.yuru(D({ s1: '3,-2' }), 's1', '3,-3', 20).ok, false);
  });
  dene('uçan, alçak engelin, zor zeminin ve uçurumun üstünden geçer; sütunun içinden geçemez', () => {
    const u = D({ s1: '-4,0' }, { yuk: { s1: 20 } }); assert.equal(bed(u, 's1', '-5,0'), 1); assert.equal(bed(D({ s1: '-4,0' }), 's1', '-5,0'), undefined); assert.equal(bed(D({ s1: '-2,0' }, { yuk: { s1: 10 } }), 's1', '-3,0'), 1); assert.equal(bed(D({ s1: '4,0' }, { yuk: { s1: 20 } }), 's1', '5,0'), undefined);
  });
  dene('uzaklık yükseklikle büyür: çatıdaki 10 ft yukarıda, 5 ft erişim yetmez, 10 ft yeter; büyü alanı da öyle', () => {
    const c = D({ s1: '3,-2', n1: '3,-3' }); assert.equal(HAKEM.mesafe(c, 's1', 'n1'), 2); assert.equal(HAKEM.menzil(c, 's1', 'n1', { erisim: 5 }).durum, 'uzak'); assert.equal(HAKEM.menzil(c, 's1', 'n1', { erisim: 10 }).durum, 'yeter');
    assert.equal(HAKEM.mesafe(D({ s1: '2,0', n1: '3,0' }), 's1', 'n1'), 1); assert.ok(!HAKEM.alan(D({ s1: '0,0', n1: '2,0' }, { yuk: { n1: 40 } }), 's1', ['daire', 20], '2,0', 60).kisi.includes('n1'));
    assert.equal(HAKEM.firsat(D({ s1: '3,-3', n1: '3,-2' }), 's1', ['4,-4', '4,-5']).length, 0);
  });
  dene('görüş ve siper: çatının arkası yerden görünmez, yüksekten görünür; yüksekten bakan alçak engeli saymaz', () => {
    const on = '2,0', arka = '5,-6'; const yer = D({ s1: on, n1: arka }); assert.equal(HAKEM.gorunur(yer, 's1', 'n1'), false); assert.equal(HAKEM.gorunur(D({ s1: on, n1: arka }, { yuk: { s1: 50 } }), 's1', 'n1'), true);
    assert.ok(HAKEM.gorunur(D({ s1: '0,0', n1: '3,-3' }), 's1', 'n1')); assert.equal(HAKEM.siper(D({ s1: '2,0', n1: '4,0' }), 's1', 'n1').ac, 2); assert.equal(HAKEM.siper(D({ s1: '2,0', n1: '4,0' }, { yuk: { s1: 20 } }), 's1', 'n1').ac, 0); assert.equal(HAKEM.siper(D({ s1: '4,0', n1: '6,0' }, { yuk: { s1: 20 } }), 's1', 'n1').ac, 5);
  });
  dene('düşme: 10 ft\'te 1d6, en çok 20d6; inilecek yerler boş ve alçak', () => { assert.deepEqual([0, 5, 9, 10, 19, 30, 900].map(HAKEM.dusme), [0, 0, 0, 1, 1, 3, 20]); const l = HAKEM.inis(D({ s1: '3,-3', n1: '3,-2' }), 's1'); assert.ok(l.includes('2,-2') && !l.includes('3,-2') && !l.includes('4,-3')); });
  dene('saklanmak: açıkta olmaz; duvar arkasında, dörtte üç siperde ve çalının içinde olur; baygın düşman sayılmaz', () => {
    const g = (k, ek) => HAKEM.gorenler(D(k, ek), 's1', 720); assert.deepEqual(g({ s1: '0,0', n1: '2,0' }), ['n1']); assert.deepEqual(g({ s1: '2,0', n1: '5,-6' }), []); assert.deepEqual(g({ s1: '4,0', n1: '6,0' }), []); assert.deepEqual(g({ s1: '-3,0', n1: '-2,0' }), []); assert.deepEqual(g({ s1: '0,0', n1: '2,0' }, { n1: { baygin: true } }), []);
  });
  dene('karanlıkta ışıksız duran saklanabilir; yanında meşaleli dost ya da karanlık görüşlü düşman varsa olmaz', () => {
    const k = { ...Y, karanlik: true }, g = (kisi, ek) => HAKEM.gorenler({ ...D(kisi, ek), yer: k }, 's1', 720); assert.deepEqual(g({ s1: '0,0', n1: '2,0' }), []); assert.deepEqual(g({ s1: '0,0', s2: '0,1', n1: '2,0' }), ['n1']); assert.deepEqual(g({ s1: '0,0', n1: '2,0' }, { n1: { gor: 60 } }), ['n1']);
  });
  dene('düz zeminde yükseklik hiçbir şeyi değiştirmez (dört yerin hepsi, kat olmadan ve katla)', () => {
    Object.entries(globalThis.YERLER).forEach(([ad, y]) => { const d0 = { ...y, kat: undefined }, B = HAKEM.ulas({ yer: d0, gorus: '', kisi: { s1: y.baslangic.oyuncu[0] }, bilgi: { s1: o() } }, 's1', 60), K = HAKEM.ulas({ yer: y, gorus: '', kisi: { s1: y.baslangic.oyuncu[0] }, bilgi: { s1: o() } }, 's1', 60); B.forEach((v, k) => assert.ok(K.get(k) && K.get(k).bedel <= v.bedel, ad + ' ' + k)); });
  });
}
console.log(`\n${gecen} geçti, ${kalan} kaldı`);
process.exitCode = kalan ? 1 : 0;
