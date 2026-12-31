// DM'in "Ne olsun?" kutusu: cümleden doğru iş çıkıyor mu.   node araclar/test/dm_ara_test.js
'use strict';
const fs = require('fs'), path = require('path'), KOK = path.join(__dirname, '../..'); require(path.join(KOK, 'karakter/ara.js')); require(path.join(KOK, 'karakter/dm-ara.js'));
const s = fs.readFileSync(path.join(KOK, 'index.html'), 'utf8'), al = (a, b, ek = '') => { const i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw Error('bulunamadı: ' + a); return s.slice(i, j) + ek; };
const L = new Function(al('const ABIL =', '\n];', '\n];') + al('const SKILLS =', '\n];', '\n];') + 'const SKILL=Object.fromEntries(SKILLS.map(x=>[x.k,x]));' + al('const KURT_IPUCU', 'const zrBonus') + ';return ZAR_HEPSI.map(zrTanim)')();
const B = savas => ({ zarlar: L, savas, yolcu: [['s1', 'Borin'], ['s2', 'Elvan Gümüşdal'], ['s3', 'Kuzgun'], ['s4', 'Sera']].map(([id, ad]) => ({ id, ad })), kisi: [{ id: 'k1', ad: 'Hancı Halil' }, { id: 'k2', ad: 'Tüccar Mirza' }], hazir: [['goblin', 'Goblin'], ['ork', 'Ork'], ['iskelet', 'İskelet'], ['haydut', 'Haydut'], ['kurt', 'Kurt']].map(([k, ad]) => ({ k, ad })) });
let gecti = 0, kaldi = 0; const ok = (ad, v, ek) => { if (v) gecti++; else { kaldi++; console.log('KALDI ', ad, JSON.stringify(ek)); } };
// [cümle, ilk çıkan iş, onun alanları, savaşta mı]
const ILK = [
  ['herkes etrafı dinlesin', 'zar', { z: 'skill:perception', kime: [] }], ['herkes gizlensin 15', 'zar', { z: 'skill:stealth', zd: 15 }], ['Borin algı 12', 'zar', { z: 'skill:perception', kime: ['s1'], zd: 12 }],
  ['elvan ve kuzgun gizlensin', 'zar', { z: 'skill:stealth', kime: ['s2', 's3'] }], ['tuzak patladı', 'zar', { z: 'save:dex' }], ['zehirli duman yayılıyor', 'zar', { z: 'save:con' }], ['ejderhanın dehşeti', 'zar', { z: 'save:wis' }], ['dex kurtarma 14', 'zar', { z: 'save:dex', zd: 14 }], ['perception', 'zar', { z: 'skill:perception' }],
  ['3 goblin', 'dusman', { k: 'goblin', n: 3 }], ['ork ekle', 'dusman', { k: 'ork', n: 1 }], ['iki yüz goblin', 'dusman', { n: 1 }], ['99 kurt', 'dusman', { k: 'kurt', n: 12 }], ['savaş başlasın', 'savas', {}], ['savaş bitti', 'bitir', {}, true], ['düşman ekle', 'savas', {}],
  ['Elvan\'a fısılda', 'fis', { id: 's2' }], ['serayı ilhamla ödüllendir', 'ilham', { id: 's4' }], ['borine 5 hasar', 'hasar', { id: 's1', n: 5 }], ['kuzguna 8 can', 'iyi', { id: 's3', n: 8 }], ['50 xp', 'xp', { n: 50, id: '' }], ['Sera 100 xp', 'xp', { n: 100, id: 's4' }], ['Borine eşya ver', 'esya', { id: 's1' }],
  ['akşam oldu', 'vakit', { dk: 1080 }], ['sabah olsun', 'vakit', { dk: 360 }], ['2 saat geçti', 'saat', { dk: 120 }], ['10 dakika geçti', 'saat', { dk: 10 }], ['uzun dinlenme', 'saat', { dk: 480 }], ['kısa dinlenme yapıyorlar', 'saat', { dk: 60 }],
  ['Mirza ile konuş', 'konus', { id: 'k2' }], ['müzik', 'muzik', {}], ['müz', 'muzik', {}], ['haritayı aç', 'harita', {}], ['pazarı aç', 'pazar', {}], ['kod', 'masa', {}], ['sera', 'ferman', { id: 's4' }], ['zar iste', 'zarpan', {}], ['notları göster', 'notlar', {}], ['kuş bakışı kamera', 'gorunum', {}],
];
for (const [q, ne, ek, savas] of ILK) { const r = DMARA.ara(q, B(!!savas)); ok(`"${q}" → ${ne}`, r[0] && r[0].ne === ne && Object.entries(ek).every(([k, v]) => JSON.stringify(r[0][k]) === JSON.stringify(v)), r.slice(0, 2)); }
for (const q of ['', '   ', '???', '12', 'a', 'x'.repeat(200), '<img src=x>', 'asdkfj qwoeir', '0 goblin', '-5 hasar borin']) { let r = null; try { r = DMARA.ara(q, B(false)); } catch (e) { r = String(e); } ok(`bozuk cümle: "${q.slice(0, 20)}"`, Array.isArray(r) && r.length <= 5, r); }
ok('yolcu yokken de çalışır', DMARA.ara('herkes gizlensin', Object.assign(B(false), { yolcu: [], kisi: [] }))[0].ne === 'zar'); ok('hiçbiri adıyla karışmaz', DMARA.ara('kapıyı kırsınlar', B(false))[0].z === 'skill:athletics', DMARA.ara('kapıyı kırsınlar', B(false)));
console.log(`Ne olsun: ${gecti} geçti, ${kaldi} kaldı`); process.exit(kaldi ? 1 : 0);
