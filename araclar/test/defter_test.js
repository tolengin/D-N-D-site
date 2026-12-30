// Defterin gizliliği ve verisi (karakter/defter.js). Çalıştırma: node araclar/test/defter_test.js
'use strict';
globalThis.window = globalThis; require('../../karakter/defter.js');
const D = globalThis.DEFTER; let n = 0, kal = 0;
const dene = (ad, f) => { n++; try { const s = f(); if (s !== true) throw new Error('sonuç: ' + JSON.stringify(s)); } catch (e) { kal++; console.log('KALDI', ad, '-', e.message); } };
const kur = () => { const d = D.bos(); const a = D.yaz(d, 1, 'GIZLI bir'), b = D.yaz(d, 1, 'DM satiri'), c = D.yaz(d, 2, 'MASA satiri'); D.gun(d, 1).y = 'GIZLI yer'; D.gun(d, 1).z = 777; D.gorunur(d, b.id, 'dm'); D.gorunur(d, c.id, 'masa'); return { d, a, b, c }; };
const paket = d => JSON.stringify(D.paylas(d));

dene('satır kilitli doğar', () => D.yaz(D.bos(), 1, 'x').g === '');
dene('oyunun yazdığı da kilitli doğar', () => D.oto(D.bos(), 1, 'i-d20', 'x').g === '');
dene('kilitli satır pakette yok', () => !/GIZLI/.test(paket(kur().d)));
dene('kilitli satırın kimliği de pakette yok', () => { const { d, a } = kur(); return !paket(d).includes(a.id); });
dene('günün yeri ve zar sayısı pakette yok', () => { const { d } = kur(); return !/777|yer|"[yczk]"/.test(paket(d)); });
dene('açık satırlar pakette', () => /DM satiri/.test(paket(kur().d)) && /MASA satiri/.test(paket(kur().d)));
dene('hiç açık satır yoksa paket boş', () => { const d = D.bos(); D.yaz(d, 1, 'x'); return paket(d) === '{"v":"","g":[]}'; });
dene('yeniden kilitlenen satır paketten çıkar', () => { const { d, b } = kur(); D.gorunur(d, b.id, ''); return !/DM satiri/.test(paket(d)); });
dene('hepsini kilitle: paket boş, yeni satır kilitli', () => { const { d } = kur(); D.hepsi(d, 'dm'); D.hepsi(d, ''); return D.paylas(d).g.length === 0 && D.yaz(d, 2, 'y').g === ''; });
dene('hepsini DM\'e aç: yeni satır da DM\'e açık, masadaki masada kalır', () => { const { d, c } = kur(); D.hepsi(d, 'dm'); return D.yaz(d, 2, 'y').g === 'dm' && D.bul(d, c.id).g === 'masa' && D.sayim(d).dm === 3; });
dene('bilinmeyen görünürlük kabul edilmez', () => { const { d, a } = kur(); return !D.gorunur(d, a.id, 'herkes') && D.bul(d, a.id).g === ''; });
dene('bozuk kayıtta bilinmeyen görünürlük kilitli olur', () => D.temiz({ g: [{ n: 1, l: [{ id: 'a', m: 'x', g: 'all' }, { id: 'b', m: 'y', g: ['dm'] }] }] }).g[0].l.every(s => s.g === ''));
dene('masaya en çok 20 satır', () => { const d = D.bos(); let s = 0; for (let i = 0; i < 25; i++) if (D.gorunur(d, D.yaz(d, 1, 's' + i).id, 'masa')) s++; return s === 20; });

dene('bozuk veri: boş defter', () => [null, 5, 'a', [], { g: 5 }, { g: [null, 3, { n: 0 }, { n: 'x' }] }].every(x => JSON.stringify(D.temiz(x)) === '{"v":"","g":[]}'));
dene('temizlik iki kez aynı', () => { const { d } = kur(), a = D.temiz(JSON.parse(JSON.stringify(d))); return JSON.stringify(a) === JSON.stringify(D.temiz(JSON.parse(JSON.stringify(a)))) && JSON.stringify(a) === JSON.stringify(d); });
dene('simge, resim ve tür yalnızca listeden', () => { const s = D.temiz({ g: [{ n: 1, c: '../../x', l: [{ id: '"><b', i: 'x" onload="', m: 'a', t: 'kotu' }] }] }).g[0]; return s.c === '' && s.l[0].i === 'i-pencil' && s.l[0].t === '' && /^[a-z0-9]+$/.test(s.l[0].id); });
dene('kalıtılan ad resim sayılmaz', () => D.temiz({ g: [{ n: 1, c: 'constructor', l: [{ m: 'a' }] }] }).g[0].c === '');
dene('aynı kimlik iki kez kalmaz', () => { const l = D.temiz({ g: [{ n: 1, l: [{ id: 'a', m: '1' }, { id: 'a', m: '2' }] }] }).g[0].l; return l[0].id !== l[1].id; });
dene('uzun yazı 400 harfte kesilir, satır sonu ve görünmez harf gider', () => { const s = D.yaz(D.bos(), 1, 'a\n\u202eb' + 'c'.repeat(900)).m; return s.length === 400 && s.startsWith('a b'); });
dene('boş satır yazılmaz', () => D.yaz(D.bos(), 1, ' \n ') === null);
dene('oyun günde en çok 40 satır yazar', () => { const d = D.bos(); for (let i = 0; i < 60; i++) D.oto(d, 1, 'i-d20', 'z' + i, { hep: true }); return D.sayim(d).hepsi === 40 && !!D.yaz(d, 1, 'ben'); });
dene('aynı olay hemen yinelenmez', () => { const d = D.bos(); D.oto(d, 1, 'i-d20', 'savaş'); return D.oto(d, 1, 'i-d20', 'savaş') === null && !!D.oto(d, 1, 'i-d20', 'savaş', { hep: true }) && !!D.oto(d, 2, 'i-d20', 'savaş'); });
dene('yer ve resim ertesi güne taşınır', () => { const d = D.bos(), g = D.gun(d, 1); g.y = 'Orman'; g.c = 'harita'; const h = D.gun(d, 2); return h.y === 'Orman' && h.c === 'harita' && h.z === 0; });
dene('yalnızca kendi yazdığım düzelir', () => { const d = D.bos(), a = D.yaz(d, 1, 'a'), b = D.oto(d, 1, 'i-d20', 'b'); return D.duzelt(d, a.id, 'c') && a.m === 'c' && !D.duzelt(d, b.id, 'c'); });

const kim = { pid: 'p1', seat: 's1', ad: 'Elif' };
dene('panoya: masa satırı bir kez eklenir', () => { const { d } = kur(), l = []; return D.panoya(l, {}, kim, D.paylas(d), 60) && !D.panoya(l, {}, kim, D.paylas(d), 60) && l.length === 1 && l[0].m === 'MASA satiri' && l[0].kim === 's1'; });
dene('panoya: DM\'e özel satır panoya düşmez', () => { const { d } = kur(), l = []; D.panoya(l, {}, kim, D.paylas(d), 60); return !JSON.stringify(l).includes('DM satiri'); });
dene('panoya: kilitleyince kalkar', () => { const { d, c } = kur(), l = []; D.panoya(l, {}, kim, D.paylas(d), 60); D.gorunur(d, c.id, ''); return D.panoya(l, {}, kim, D.paylas(d), 60) && l.length === 0; });
dene('panoya: başkasının notuna dokunmaz', () => { const { d } = kur(), l = [{ id: 'x', kim: 's2', m: 'elle' }, { id: 'y', kim: 's3', m: 'öbür', def: 'p2:zz' }, { id: 'z', m: 'x', def: 'p11:zz' }]; D.panoya(l, {}, kim, D.paylas(d), 60); D.panoya(l, {}, kim, D.bos(), 60); return l.length === 3; });
dene('panoya: DM sildiyse geri gelmez, kilitleyip açınca gelir', () => { const { d, c } = kur(), l = [], sil = { ['p1:' + c.id]: 1 }; D.panoya(l, sil, kim, D.paylas(d), 60); const bir = l.length; D.gorunur(d, c.id, ''); D.panoya(l, sil, kim, D.paylas(d), 60); D.gorunur(d, c.id, 'masa'); D.panoya(l, sil, kim, D.paylas(d), 60); return bir === 0 && l.length === 1; });
dene('panoya: doluysa eklemez', () => { const { d } = kur(), l = Array.from({ length: 60 }, () => ({ m: 'x' })); return !D.panoya(l, {}, kim, D.paylas(d), 60) && l.length === 60; });
console.log(`${n - kal} / ${n} geçti`); process.exit(kal ? 1 : 0);
