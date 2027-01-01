// Karakter ekranının saf kısmı: hangi silah hangi modelle ve hangi duruşla görünür; her duruş gerçek modelle kurulur mu.   node araclar/test/karakter_test.js
'use strict';
const fs = require('fs'), path = require('path'), KOK = path.join(__dirname, '../..');
for (const d of ['savas/altigen', 'savas/hakem', 'savas/hareket', 'savas/iskelet', 'karakter/raf', 'karakter/ekran']) require(path.join(KOK, d + '.js'));
const { tutus, SIL } = globalThis.KARAKTER; let gecti = 0, kaldi = 0;
const ok = (ad, v, ek) => { if (v) gecti++; else { kaldi++; console.log('KALDI ', ad, ek === undefined ? '' : JSON.stringify(ek)); } }, es = (ad, a, b) => ok(ad, JSON.stringify(a) === JSON.stringify(b), a);
es('kılıç ve kalkan', tutus('fighter', { sag: 'Longsword', kalkan: true }), { durus: 'tekel', sag: 'kilic', sol: 'kalkan_yuvarlak' });
es('paladin kendi kılıcı ve kalkanı', tutus('paladin', { sag: 'Longsword', kalkan: true }), { durus: 'tekel', sag: 'kilic_kutsal', sol: 'kalkan_uzun' });
es('iki hançer', tutus('rogue', { sag: 'Dagger', sol: 'Dagger' }), { durus: 'hancer', sag: 'hancer', sol: 'hancer' });
es('büyük kılıç', tutus('fighter', { sag: 'Greatsword', iki: true }), { durus: 'iki', sag: 'buyuk_kilic' });
es('iki elle uzun kılıç', tutus('fighter', { sag: 'Longsword', iki: true }), { durus: 'iki', sag: 'kilic' });
es('iki elle asa', tutus('monk', { sag: 'Quarterstaff', iki: true }), { durus: 'sopa', sag: 'sopa' });
es('büyücünün asası', tutus('wizard', { sag: 'Quarterstaff' }), { durus: 'asa', sag: 'asa_kristal' });
es('yay hep yay duruşunda', tutus('ranger', { sag: 'Longbow', iki: true }), { durus: 'yay', sol: 'yay' });
es('boş el', tutus('fighter'), { durus: 'silahsiz' }); es('boş elli büyücü', tutus('wizard', {}), { durus: 'buyucu' });
es('kadın hâli aynı kurallarla', tutus('paladin_k', { sag: 'Longsword' }), tutus('paladin', { sag: 'Longsword' }));
es('modeli olmayan silah: el boş', tutus('fighter', { sag: 'Whip' }), { durus: 'silahsiz' });
es('yalnızca sol elde', tutus('fighter', { sol: 'Dagger' }), { durus: 'tekel', sol: 'hancer' });
// Silah adları modelde, duruş adları iskelette var mı; katalogdaki silahların hangisi eksik
const b = fs.readFileSync(path.join(KOK, 'masa/savas/silahlar.glb')), glb = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))).nodes.map(n => n.name), html = fs.readFileSync(path.join(KOK, 'index.html'), 'utf8');
const i0 = html.indexOf('const SILAH_DEGER = {'), kat = [...html.slice(i0, html.indexOf('\n};', i0)).matchAll(/^\s*'([^']+)':/gm)].map(m => m[1]);
ok('katalog okundu', kat.length === 38, kat.length); es('modeli olmayanlar', kat.filter(k => !SIL[k]), ['Sling', 'Whip', 'Blowgun', 'Musket', 'Pistol']); ok('yanlış ad yok', Object.keys(SIL).every(k => kat.includes(k)), Object.keys(SIL).filter(k => !kat.includes(k)));
for (const s of ['fighter', 'paladin', 'wizard', 'druid', 'monk']) for (const k of [...kat, '']) for (const o of [{}, { iki: true }, { kalkan: true }, { sol: 'Dagger' }]) {
  const t = tutus(s, { sag: k, ...o }); if (!(ISKELET.DUR[t.durus] && [t.sag, t.sol].every(m => !m || glb.includes(m)))) ok(`${s} ${k}`, false, t); else gecti++; }
// Eşya rafı: türler, günlük adlarla arama, sözcük listesindeki adlar gerçekten katalogda mı
const R = globalThis.RAF, ara = (l, a) => R.bul(l.map(([k, t]) => ({ k, t, s: R.metin(k, t) })), a).map(e => e.k), ORN = [['Bedroll', 'Uyku tulumu'], ['Tinderbox', 'Çakmak takımı'], ["Healer's Kit", 'Şifacı çantası'], ['Backpack', 'Sırt çantası'], ['Rope', 'Halat']];
es('yatak uyku tulumunu bulur', ara(ORN, 'yatak'), ['Bedroll']); es('Türkçe harfsiz arama', ara(ORN, 'cakmak'), ['Tinderbox']); es('büyük harf ve kesme', ara(ORN, 'HEALERS'), ["Healer's Kit"]); es('iki söz birlikte', ara(ORN, 'sirt canta'), ['Backpack']); es('boş arama hepsini verir', ara(ORN, '  ').length, 5);
es('raftaki türler', [{ k: 'Dagger', kat: 'silah' }, { k: 'Arrows', kat: 'cephane' }, { k: 'Acid', kat: 'macera', ic: 'iksir' }, { k: 'Rations', kat: 'macera', ic: 'kumanya' }, { k: 'Book', kat: 'macera', ic: 'kitap' }, { k: 'Rope', kat: 'macera', ic: 'halat' }, { k: 'Potion of Climbing', kat: 'buyu', alt: 'bIksir' }, { k: 'Ring of Protection', kat: 'buyu', alt: 'bYuzuk' }].map(R.tur), ['silah', 'silah', 'iksir', 'yiyecek', 'kitap', 'yol', 'iksir', 'buyu']);
es('at ve oda rafta yok', [{ k: 'Inn Stay, Poor (night)', kat: 'yiyecek' }, { k: 'Camel', kat: 'binek' }, { k: 'Bread (loaf)', kat: 'yiyecek' }].map(R.rafta), [false, false, true]);
es('günlük adların eşyaları katalogda', Object.keys(R.HALK).filter(k => !html.includes(`'${k}'`) && !html.includes(`"${k}"`)), []);
console.log(`${gecti} geçti, ${kaldi} kaldı`); process.exit(kaldi ? 1 : 0);
