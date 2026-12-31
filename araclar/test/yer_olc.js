/* 3D savaş alanı: bir yerin oynanış ölçüleri (3d/<yer>/<yer>.json). Sayılar sınırın dışındaysa UYARI yazar.
   Çalıştırma: node araclar/test/yer_olc.js sokak */
require('../../savas/altigen.js'); require('../../savas/hakem.js');
const fs = require('fs'), path = require('path'), ad = process.argv[2] || 'zindan', { HX, HAKEM } = globalThis;
const y = JSON.parse(fs.readFileSync(path.join(__dirname, `../../3d/${ad}/${ad}.json`), 'utf8'));
const duvar = new Set(y.duvarlar), kapali = new Set([...duvar, ...y.esyalar.filter(e => e.gecilmez).map(e => e.id)]), acik = y.zemin.filter(k => !kapali.has(k)), A = new Set(acik), zor = new Set(y.esyalar.filter(e => e.zor).map(e => e.id));
const P = y.baslangic.oyuncu, D = y.baslangic.dusman, siperli = new Set(y.esyalar.filter(e => e.siper === 2 || e.siper === 5).map(e => e.id));
let hata = 0; const yaz = (ne, v, iyi, bekle) => { if (!iyi) hata++; console.log(`${iyi ? '  ' : 'UYARI '}${ne}: ${v}   (beklenen ${bekle})`); };
const gorur = (a, b) => HAKEM.gorunur({ yer: y, gorus: 'kendi', kisi: { a, b }, bilgi: { a: { taraf: 'oyuncu' }, b: { taraf: 'dusman' } } }, 'a', 'b');
const gez = (b, dis = new Set()) => HX.gez(b, 99, k => (A.has(k) && !dis.has(k) ? (zor.has(k) ? 2 : 1) : Infinity));
const bagli = gez(P[0]); yaz('Açık altıgen', acik.length, acik.length >= 120 && acik.length <= 200, '120-200'); yaz('Ulaşılamayan açık altıgen', acik.filter(k => !bagli.has(k)).join(' ') || 0, acik.every(k => bagli.has(k)), 0);
yaz('Başlangıç yerleri', `${P.length} oyuncu, ${D.length} düşman`, P.length >= 6 && D.length >= 8, 'en az 6 ve 8');
const yol = Math.min(...P.flatMap(p => { const g = gez(p); return D.map(d => g.get(d)?.bedel ?? 99); })); yaz('En kısa yol (adım)', yol, yol >= 7 && yol <= 13, '7-13');
const cift = P.flatMap(p => D.map(d => gorur(p, d))), g = cift.filter(Boolean).length; yaz('Başlangıçta birbirini gören çift', `${g} / ${cift.length}`, g <= cift.length * .15, 'en çok %15; mağarada 0');
// Ayrık yollar: aynı altıgeni paylaşmayan kaç yol var (her bulunan yol kapatılır; kaba ölçü)
const dis = new Set(); let n = 0; for (; n < 9; n++) { let en = null; for (const p of P) for (const d of D) { const m = gez(p, dis), l = HX.yol(m, d); if (l.length && (!en || l.length < en.length)) en = l; } if (!en) break; en.slice(1, -2).forEach(k => dis.add(k)); }
yaz('Birbirine değmeyen yol', n, n >= 3, 'en az 3');
const yanSiper = acik.filter(k => HX.komsu(k).some(x => siperli.has(x))).length / acik.length; yaz('Yanında siper olan yer', `%${Math.round(yanSiper * 100)}`, yanSiper >= .3 && yanSiper <= .75, '%30-75');
let dar = 0; acik.forEach(k => { const s = HX.komsu(k).filter(x => A.has(x)).length; if (s <= 2) dar++; }); yaz('Tek kişilik dar yer', dar, dar <= 8, 'en çok 8');
let uz = 0; for (let i = 0; i < acik.length; i += 2) for (let j = i + 2; j < acik.length; j += 2) { const u = HX.uzak(acik[i], acik[j]); if (u > uz && gorur(acik[i], acik[j])) uz = u; } yaz('En uzun görüş', `${uz} altıgen (${uz * 5} ft)`, uz >= 8, 'en az 8: menzilli silah işe yarasın');
const sut = y.zemin.map(k => HX.konum(k)), en = Math.max(...sut.map(p => p[0])) - Math.min(...sut.map(p => p[0])), boy = Math.max(...sut.map(p => p[1])) - Math.min(...sut.map(p => p[1])); yaz('Boyut', `${en.toFixed(1)} x ${boy.toFixed(1)}`, en <= 30 && boy <= 19, 'en çok 30 x 19');
const zr = acik.filter(k => zor.has(k)).length / acik.length; yaz('Zor zemin', `%${Math.round(zr * 100)}`, zr >= .05 && zr <= .22, '%5-22');
process.exit(hata ? 1 : 0);
