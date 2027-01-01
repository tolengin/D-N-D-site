/* 3D savaş alanı: DM'in kaydı ve ağa giden hâli (R8 2. iş, 2. adım). Tarayıcı gerekmez: node araclar/test/alan_test.js */
'use strict';
const path = require('path'), assert = require('assert/strict'), kok = path.join(__dirname, '..', '..', 'savas');
['altigen', 'hakem', 'yerler', 'alan'].forEach(d => require(path.join(kok, d + '.js')));
const { HX, HAKEM, YERLER, ALAN } = globalThis;
let gecen = 0, kalan = 0;
const dene = (ad, f) => { try { f(); gecen++; console.log('  geçti  ' + ad); } catch (e) { kalan++; console.log('  KALDI  ' + ad + '\n         ' + String(e.message).split('\n').slice(0, 6).join('\n         ')); } };
const oy = (ek = {}) => ({ taraf: 'oyuncu', hiz: 30, erisim: 5, ...ek }), du = (ek = {}) => ({ taraf: 'dusman', hiz: 30, erisim: 5, ...ek });
const B = () => ({ saaaa: oy(), sbbbb: oy(), n1111: du(), n2222: du(), n3333: du({ gizli: true }) });
const ac = (b = B(), simdi = 'saaaa') => ALAN.esitle(ALAN.kur('zindan'), b, simdi, 1);
const agdan = v => JSON.parse(JSON.stringify(v));
const Z = YERLER.zindan, bos = A => Z.zemin.filter(k => !Z.duvarlar.includes(k) && !Z.esyalar.some(e => e.id === k && e.gecilmez) && !Object.values(A.kisi).includes(k));

console.log('Kayıt');
dene('zindanda başlangıçta iki taraf birbirini görmez', () => { for (const p of Z.baslangic.oyuncu) for (const d of Z.baslangic.dusman) assert.equal(HAKEM.gorunur({ yer: Z, gorus: 'kendi', kisi: { a: p, b: d }, bilgi: { a: oy(), b: du() } }, 'a', 'b'), false, p + ' ' + d); });
dene('herkes yerleşir; bilinmeyen yer kurulmaz', () => { const A = ac(); assert.equal(new Set(Object.values(A.kisi)).size, 5); for (const k of ['ay', '__proto__', 'constructor', null]) assert.equal(ALAN.kur(k), null); });
dene('sonradan gelen eklenir, giden kalkar, kalan kıpırdamaz', () => { const A = ac(), b = B(); delete b.sbbbb; b.scccc = oy(); const C = ALAN.esitle(A, b, 'saaaa', 1); assert.equal(C.kisi.saaaa, A.kisi.saaaa); assert.equal('sbbbb' in C.kisi, false); assert.ok(C.kisi.scccc); });
dene('sıra değişince haklar baştan açılır, aynı turda yeniden açılmaz', () => { let A = ac(); A = ALAN.yuru(A, B(), 'saaaa', HX.komsu(A.kisi.saaaa).find(k => bos(A).includes(k)), 1).alan; assert.equal(A.tur.yur, 5); A = ALAN.esitle(A, B(), 'saaaa', 1); assert.equal(A.tur.yur, 5); assert.ok(A.geri); A = ALAN.esitle(A, B(), 'sbbbb', 1); assert.equal(A.tur.id, 'sbbbb'); assert.equal(A.geri, null); assert.equal(ALAN.esitle(A, B(), 'sbbbb', 2).tur.yur, 0); });
dene('sırası gelen masadan ayrılırsa tur düşer; sıra başlamadan tur yok', () => { const b = B(); delete b.saaaa; assert.equal(ALAN.esitle(ac(), b, 'saaaa', 1).tur, null); assert.equal(ALAN.esitle(ALAN.kur('zindan'), B()).tur, null); });
dene('sayfa yenilenince aynı kayıt; bozuk kayıt atılır', () => { const A = ac(), y = ALAN.yuru(A, B(), 'saaaa', HX.komsu(A.kisi.saaaa).find(k => bos(A).includes(k)), 3).alan; assert.deepEqual(ALAN.kayitOku(agdan(y)), y); for (const v of [null, 5, {}, { yer: 'x' }, []]) assert.equal(ALAN.kayitOku(v), null); });

console.log('Oyuncuya giden');
dene('gizli ve görülmeyen düşman pakette hiç geçmez', () => { const s = JSON.stringify(ALAN.paket(ac(), B(), 'saaaa')); for (const id of ['n1111', 'n2222', 'n3333']) assert.equal(s.includes(id), false, id); assert.ok(s.includes('sbbbb')); });
dene('sıra görülmeyen düşmandaysa kimde olduğu gitmez', () => { const A = ac(B(), 'n1111'), p = ALAN.paket(A, B(), 'saaaa'); assert.equal(p.tur, null); assert.equal(JSON.stringify(p).includes('n1111'), false); });
dene('görünen düşman gider; gizli olan görüş alanında da gitmez', () => { const A = ac(); A.kisi.n1111 = '-4,2'; A.kisi.n3333 = '-5,2'; A.kisi.saaaa = '-6,2'; const p = ALAN.paket(A, B(), 'saaaa'); assert.equal(p.kisi.n1111, '-4,2'); assert.equal('n3333' in p.kisi, false); });
dene('yalnız ben: arkadaşımın gördüğü bana gelmez; takımda gelir', () => { const A = ac(); A.kisi.sbbbb = '2,2'; A.kisi.n1111 = '1,2'; A.kisi.saaaa = '-6,-3'; assert.equal('n1111' in ALAN.paket(A, B(), 'saaaa').kisi, false); assert.ok('n1111' in ALAN.paket(A, B(), 'sbbbb').kisi); assert.ok('n1111' in ALAN.paket({ ...A, gorus: 'takim' }, B(), 'saaaa').kisi); });
dene('izleyen, oyunculardan birinin gördüğünü görür', () => { const A = ac(); A.kisi.sbbbb = '2,2'; A.kisi.n1111 = '1,2'; const p = ALAN.paket(A, B(), 'sizle'); assert.ok('n1111' in p.kisi && 'saaaa' in p.kisi); assert.equal('n3333' in p.kisi, false); });
dene('paket ağdan geçip süzülünce aynı kalır', () => { const p = ALAN.paket(ac(), B(), 'saaaa'); assert.deepEqual(ALAN.oku(agdan(p)), p); });
dene('oyuncuda bozuk paket zarar vermez', () => { for (const v of [null, 'x', { yer: 'yok' }, { yer: '__proto__' }]) assert.equal(ALAN.oku(v), null); const o = ALAN.oku({ yer: 'zindan', gorus: 'x', kisi: { saaaa: '99,99', '<b>': '0,0', sbbbb: '-7,-1' }, tur: { id: 'sbbbb', hiz: 1e99, yur: 'a' }, n: -4 }); assert.deepEqual(o.kisi, { sbbbb: '-7,-1' }); assert.equal(o.gorus, 'kendi'); assert.equal(o.tur.hiz, 500); assert.equal(o.tur.yur, 0); assert.equal(o.n, 0); });
dene('tanınmaz: karanlık yerde 20 ft dışındaki ve hiç görülmeyen düşman; yakındaki ve dost tanınır; aydınlık yerde görülen hep tanınır', () => {
  const A = ac(), b = B(), Y = globalThis.YERLER || window.YERLER, eski = Y.zindan.karanlik, g = ALAN.gorduk(A, b, 'saaaa'), t = ALAN.taninmaz(A, b, 'saaaa'), dus = Object.keys(A.kisi).filter(x => b[x].taraf === 'dusman');
  dus.filter(x => !g.has(x)).forEach(x => assert.ok(t.has(x), x)); Object.keys(A.kisi).filter(x => b[x].taraf === 'oyuncu').forEach(x => assert.ok(!t.has(x), x));
  const oy = [...g].filter(x => b[x].taraf === 'oyuncu' && !b[x].baygin); dus.filter(x => g.has(x)).forEach(x => assert.equal(t.has(x), Math.min(...oy.map(o => HX.uzak(A.kisi[o], A.kisi[x]))) > 4, x));
  Y.zindan.karanlik = false; try { const t2 = ALAN.taninmaz(A, b, 'saaaa'); dus.filter(x => g.has(x)).forEach(x => assert.ok(!t2.has(x), x)); } finally { Y.zindan.karanlik = eski; }
  assert.equal(eski, true);
});
dene('karanlık görüş: gece ormanda yalnızca menzili yeten tanır, gündüz herkes; adı bilinmeyen er listesine girmez', () => {
  const Y = YERLER.orman, L = HAKEM.aydin(Y), b = { saaaa: oy({ gor: 60 }), sbbbb: oy(), n1111: du({ erisim: 10 }) }, acik = Y.zemin.filter(k => !Y.duvarlar.includes(k) && !Y.esyalar.some(e => e.id === k) && !L.has(k));
  const gor = (a, c, g = 'kendi') => HAKEM.gorunur({ yer: Y, gorus: g, kisi: { a, c }, bilgi: { a: oy(), c: du() } }, 'a', 'c');
  let u = null; for (const a of acik) { const c = acik.find(c => HX.uzak(a, c) >= 7 && HX.uzak(a, c) <= 11 && gor(a, c)), e = c && HX.komsu(a).find(k => acik.includes(k) && HX.uzak(k, c) > 5 && gor(k, c)); if (e) { u = [a, e, c]; break; } }
  assert.ok(u); const A = { ...ALAN.esitle(ALAN.kur('orman'), b, 'saaaa', 1, 1320), kisi: { saaaa: u[0], sbbbb: u[1], n1111: u[2] } }; assert.equal(A.dk, 1320);
  assert.ok(!ALAN.taninmaz(A, b, 'saaaa').has('n1111'), 'karanlık görüşü olan'); assert.ok(ALAN.taninmaz(A, b, 'sbbbb').has('n1111'), 'olmayan'); assert.ok(!ALAN.taninmaz({ ...A, gorus: 'takim' }, b, 'sbbbb').has('n1111'), 'takımda arkadaşının gözü'); assert.ok(!ALAN.taninmaz({ ...A, dk: 720 }, b, 'sbbbb').has('n1111'), 'gündüz');
  const p = ALAN.paket(A, b, 'sbbbb'); assert.ok('n1111' in p.kisi && !('n1111' in p.er)); assert.deepEqual(p.gk, { saaaa: 60 }); assert.deepEqual(ALAN.oku(agdan(p)), p); assert.deepEqual(ALAN.oku({ ...agdan(p), gk: { saaaa: 1e9, '<b>': 5 } }).gk, { saaaa: 300 });
});
dene('olay: kritik, ıska ve silah vuruşla gider; silah yalnızca vuran görünüyorsa; tanınmayan atılır', () => {
  const A = ac(), f = (id, hedef, ek, ne = 'vur') => ALAN.olay(A, B(), 'saaaa', { ne, id, hedef, ...ek });
  assert.deepEqual(f('saaaa', 'saaaa', { kritik: true, silah: 'hancer' }), { ne: 'vur', id: 'saaaa', hedef: 'saaaa', kritik: true, silah: 'hancer' });
  assert.deepEqual(f('n1111', 'saaaa', { kritik: true, silah: 'balta' }), { ne: 'vur', id: '', hedef: 'saaaa', kritik: true });
  assert.deepEqual(f('saaaa', 'saaaa', { kritik: 1, iska: false, silah: '<b>', x: 5 }), { ne: 'vur', id: 'saaaa', hedef: 'saaaa' });
  assert.deepEqual(f('saaaa', 'saaaa', { kritik: true }, 'hasar'), { ne: 'hasar', id: 'saaaa', hedef: 'saaaa' });
  assert.deepEqual(ALAN.olayOku({ ne: 'vur', id: 'saaaa', hedef: '', iska: true, silah: 'ok', kotu: 1 }), { ne: 'vur', id: 'saaaa', hedef: '', iska: true, silah: 'ok' });
});
dene('olay: görülmeyen taraf boş gider, ikisi de görülmüyorsa hiç gitmez', () => { const A = ac(), f = (id, hedef) => ALAN.olay(A, B(), 'saaaa', { ne: 'hasar', id, hedef }); assert.deepEqual(f('n1111', 'saaaa'), { ne: 'hasar', id: '', hedef: 'saaaa' }); assert.equal(f('n1111', 'n2222'), null); assert.equal(ALAN.olayOku({ ne: 'patla', id: 'saaaa' }), null); assert.deepEqual(ALAN.olayOku({ ne: 'vur', id: 'saaaa', hedef: '<i>' }), { ne: 'vur', id: 'saaaa', hedef: '' }); });

console.log('Yürüme isteği');
const git = (A, id, k, n, b = B()) => ALAN.yuru(A, b, id, k, n);
dene('sırası gelen yürür, hakkı azalır, verilen kayıt değişmez', () => { const A = ac(), once = agdan(A), k = bos(A).find(x => HX.uzak(x, A.kisi.saaaa) === 2 && git(A, 'saaaa', x, 1).ok), y = git(A, 'saaaa', k, 1); assert.equal(y.alan.kisi.saaaa, y.yol.at(-1)); assert.equal(y.alan.tur.yur, y.ft); assert.equal(y.alan.geri.yer, A.kisi.saaaa); assert.deepEqual(agdan(A), once); });
dene('sırası olmayan, çok uzak, dolu yer, duvar, bozuk ad reddedilir; asker yerinde', () => { const A = ac(), t = (id, k, neden) => { const y = git(A, id, k, 1); assert.equal(y.ok, false, String(k)); assert.equal(y.neden, neden, String(k)); assert.deepEqual(y.alan.kisi, A.kisi); assert.equal(y.alan.n[id], 1); }; t('sbbbb', bos(A)[0], 'sira'); t('saaaa', '8,0', 'uzak'); t('saaaa', A.kisi.sbbbb, 'dolu'); t('saaaa', Z.duvarlar[0], 'uzak'); for (const k of ['x', null, {}, '1.5,2', '__proto__']) t('saaaa', k, 'gecersiz'); });
dene('eski, çift ya da bozuk numara işlenmez', () => { const A = ac(), k = HX.komsu(A.kisi.saaaa).find(x => bos(A).includes(x)), C = git(A, 'saaaa', k, 5).alan; for (const n of [5, 4, 0, -1, NaN, '6', 6.5, Infinity, undefined, 1e12]) assert.equal(git(C, 'saaaa', A.kisi.saaaa, n).neden, 'eski', String(n)); assert.equal(git(C, 'saaaa', A.kisi.saaaa, 6).ok, true); });
dene('baygın ve hızı sıfır olan yürüyemez; masada olmayan kimlik reddedilir', () => { const A = ac(), k = HX.komsu(A.kisi.saaaa).find(x => bos(A).includes(x)); assert.equal(git(A, 'saaaa', k, 1, { ...B(), saaaa: oy({ baygin: true }) }).neden, 'baygin'); const b = { ...B(), saaaa: oy({ hiz: 0 }) }; assert.equal(git(ac(b), 'saaaa', k, 1, b).ok, false); assert.equal(git(A, 'syoks', k, 1).neden, 'gecersiz'); });
dene('sıra bu arada değiştiyse geç gelen yürüyüş reddedilir', () => { const A = ac(), k = HX.komsu(A.kisi.saaaa).find(x => bos(A).includes(x)); assert.equal(git(ALAN.esitle(A, B(), 'sbbbb', 1), 'saaaa', k, 1).neden, 'sira'); });
dene('birkaç yürüyüşün toplamı hızı geçmez', () => { let A = ac(), n = 0, ft = 0; for (let i = 0; i < 40; i++) { const k = bos(A)[(i * 37) % bos(A).length], y = git(A, 'saaaa', k, ++n); A = y.alan; if (y.ok) ft += y.ft; } for (let i = 0; i < 12; i++) { const k = HX.komsu(A.kisi.saaaa).find(x => bos(A).includes(x)), y = git(A, 'saaaa', k, ++n); A = y.alan; if (y.ok) ft += y.ft; } assert.equal(ft, 30); assert.equal(A.tur.yur, 30); });
dene('gizli düşmanın yerinden geçmek isteyen önünde durur; kim olduğu yalnızca DM\'e', () => { const b = B(); delete b.n1111; delete b.n2222; const A = ac(b); A.kisi.saaaa = '-4,2'; A.kisi.n3333 = '-1,2'; const y = git(A, 'saaaa', '0,2', 1, b); assert.equal(y.ok, true); assert.equal(y.kesen, 'n3333'); assert.equal(y.alan.kisi.saaaa, '-2,2'); assert.equal(JSON.stringify(ALAN.paket(y.alan, b, 'saaaa')).includes('n3333'), false); });
console.log('DM elle koyar');
dene('boş yere konur, kayıt kopyadır; dolu yer, duvar, harita dışı, olmayan kimlik reddedilir', () => { const A = ac(), k = bos(A)[3], once = agdan(A), y = ALAN.koy(A, B(), 'n1111', k); assert.equal(y.kisi.n1111, k); assert.deepEqual(agdan(A), once); assert.deepEqual({ ...y.kisi, n1111: 0 }, { ...A.kisi, n1111: 0 });
  for (const kotu of [A.kisi.saaaa, YERLER.zindan.duvarlar[0], '99,99', '', null, 5, '__proto__']) assert.equal(ALAN.koy(A, B(), 'n1111', kotu), null, String(kotu)); assert.equal(ALAN.koy(A, B(), 'nyokk', k), null); });
console.log('Tur hakları');
dene('yalnızca sırası gelen hak harcar; iki vuruş bir eylem; bitince reddedilir, DM izin verirse geçer', () => { let A = ac(); assert.equal(ALAN.hak(A, 'sbbbb', 'eylem').neden, 'sira');
  for (let i = 0; i < 2; i++) { const h = ALAN.hak(A, 'saaaa', 'vurus', { hak: 2 }); assert.ok(h.ok); A = h.alan; } assert.equal(A.tur.eylem, 0); const y = ALAN.hak(A, 'saaaa', 'vurus', { hak: 2 }); assert.equal(y.ok, false); assert.equal(y.alan, A); assert.ok(ALAN.hak(A, 'saaaa', 'vurus', { hak: 2, izin: true }).ok);
  A = ALAN.hak(A, 'saaaa', 'surge').alan; assert.equal(ALAN.hak(A, 'saaaa', 'eylem', { buyu: true }).ok, false); assert.ok(ALAN.hak(A, 'saaaa', 'dash').ok); });
dene('yürüyüş geri alınır: yer ve ft döner, ikinci kez olmaz; yeri dolduysa olmaz', () => { const A = ac(), k = HX.komsu(A.kisi.saaaa).find(x => git(A, 'saaaa', x, 1).ok), C = git(A, 'saaaa', k, 1).alan, G = ALAN.geriAl(C, B(), 'saaaa'); assert.equal(G.kisi.saaaa, A.kisi.saaaa); assert.equal(G.tur.yur, 0); assert.equal(ALAN.geriAl(G, B(), 'saaaa'), null); assert.equal(ALAN.geriAl(C, B(), 'sbbbb'), null);
  assert.equal(ALAN.geriAl({ ...C, kisi: { ...C.kisi, sbbbb: A.kisi.saaaa } }, B(), 'saaaa'), null); });
dene('fırsat: uzaklaşana vurulur, Disengage yapana vurulmaz; uzun erim pakete yazılır, ağdan süzülür', () => { const b = B(), A = ac(b); const k0 = '-1,2', n = HX.komsu(k0).find(x => YERLER.zindan.zemin.includes(x)); A.kisi.saaaa = k0; A.kisi.n1111 = n; const uz = HX.komsu(k0).find(x => HX.uzak(x, n) === 2);
  const f = ALAN.firsat(A, b, 'saaaa', [uz]).map(x => x.id); assert.ok(b.n1111.gizli || f.includes('n1111'), f.join()); assert.deepEqual(ALAN.firsat({ ...A, tur: { ...A.tur, ayril: true } }, b, 'saaaa', [uz]), []);
  const o = ALAN.oku({ yer: 'zindan', kisi: { n1111: n }, er: { n1111: 999, n2222: 10, '<b>': 5 } }); assert.deepEqual(o.er, { n1111: 60 }); });

console.log('Yükseklik ve saklanma');
{
  const S = YERLER.sokak, cati = Object.keys(S.kat).find(k => S.kat[k][1] && HX.komsu(k).some(n => S.zemin.includes(n) && !S.kat[n] && HAKEM.durulur(S, n))), dip = HX.komsu(cati).find(n => S.zemin.includes(n) && !S.kat[n] && HAKEM.durulur(S, n));
  const kur = (ek = {}) => { const A = ALAN.esitle(ALAN.kur('sokak'), B(), 'saaaa', 1); return { ...A, kisi: { ...A.kisi, saaaa: dip }, ...ek }; };
  dene('tırmanış zarı bekler; geçen çıkar, geçemeyen dibinde kalır, yürümesi iki hâlde de gider', () => {
    const r = ALAN.yuru(kur(), B(), 'saaaa', cati, 1); assert.ok(r.ok); assert.deepEqual(r.alan.tir, { id: 'saaaa', k: cati, ft: 25 }); assert.equal(r.alan.kisi.saaaa, dip); assert.equal(ALAN.yuru(r.alan, B(), 'saaaa', dip, 2).neden, 'tirman');
    const g = ALAN.tirmanBit(r.alan, B(), 'saaaa', true), k = ALAN.tirmanBit(r.alan, B(), 'saaaa', false); assert.equal(g.alan.kisi.saaaa, cati); assert.equal(k.alan.kisi.saaaa, dip); assert.equal(g.alan.tur.yur, 25); assert.equal(k.alan.tur.yur, 25); assert.equal(k.alan.tir, null); assert.equal(ALAN.tirmanBit(g.alan, B(), 'saaaa', true).ok, false);
    assert.equal(ALAN.geriAl(g.alan, B(), 'saaaa').kisi.saaaa, dip); assert.equal(ALAN.esitle(r.alan, B(), 'sbbbb', 1).tir, null); assert.equal(ALAN.paket(r.alan, B(), 'sbbbb').tir, ''); assert.equal(ALAN.paket(r.alan, B(), 'saaaa').tir, cati);
  });
  dene('atlama: 10 ft\'ten 1d6, 5 ft yürüme; yerdeyken atlanmaz; DM sırasız düşürebilir', () => {
    const A = kur(); A.kisi.saaaa = cati; const r = ALAN.dus(A, B(), 'saaaa', dip, { atla: true }); assert.deepEqual([r.ok, r.ft, r.zar, r.alan.kisi.saaaa, r.alan.tur.yur], [true, 10, 1, dip, 5]); assert.equal(ALAN.dus(r.alan, B(), 'saaaa', cati, { atla: true }).ok, false);
    assert.equal(ALAN.dus({ ...A, kisi: { ...A.kisi, sbbbb: cati, saaaa: dip } }, B(), 'sbbbb').zar, 1);
  });
  dene('uçuş: uçamayan yükselemez, yükselmek yürüme tutar, inince biter; bayılan düşenler listesinde', () => {
    const b = B(); assert.equal(ALAN.uc(kur(), b, 'saaaa', 10).neden, 'ucamaz'); b.saaaa.uc = true; const r = ALAN.uc(kur(), b, 'saaaa', 20); assert.ok(r.ok); assert.equal(r.alan.yuk.saaaa, 20); assert.equal(r.alan.tur.yur, 20); assert.equal(ALAN.uc(r.alan, b, 'saaaa', 0).neden, 'yuru');
    const i = ALAN.uc(r.alan, b, 'saaaa', 0, { dm: true }); assert.deepEqual(i.alan.yuk, {}); assert.deepEqual(ALAN.dusenler(r.alan, b), []); b.saaaa.baygin = true; assert.deepEqual(ALAN.dusenler(r.alan, b), ['saaaa']); assert.equal(ALAN.dus(r.alan, b, 'saaaa').zar, 2);
    const s = S.esyalar.find(e => e.k === 'kuyu').id, H2 = { ...r.alan, kisi: { ...r.alan.kisi, saaaa: s } }; assert.equal(ALAN.esitle(H2, B(), 'saaaa', 1).kisi.saaaa, s); assert.equal(ALAN.uc(H2, B(), 'saaaa', 0, { dm: true }).neden, 'inilmez');
  });
  dene('saklanma kaydı: bayılınca biter; oyuncuya sayı değil yalnızca kimin saklandığı gider; görülmeyen düşmanın uçuşu gitmez', () => {
    let A = ALAN.sakla(ac(), 'sbbbb', 17); assert.deepEqual(ALAN.paket(A, B(), 'saaaa').sak, ['sbbbb']); const b = B(); b.sbbbb.baygin = true; assert.deepEqual(ALAN.esitle(A, b, 'saaaa', 1).sak, {}); assert.deepEqual(ALAN.sakBit(A, 'sbbbb').sak, {});
    A = { ...A, yuk: { n1111: 20, sbbbb: 10 } }; assert.deepEqual(ALAN.paket(A, B(), 'saaaa').yuk, { sbbbb: 10 }); const p = ALAN.paket(A, B(), 'saaaa'); assert.deepEqual(ALAN.oku(agdan(p)), p); assert.deepEqual(ALAN.kayitOku(agdan(A)).sak, { sbbbb: 17 });
  });
}
console.log(`\n${gecen} geçti, ${kalan} kaldı`);
process.exitCode = kalan ? 1 : 0;
