/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — "NE OLSUN?" (2026-12-31): DM cümlesini yazar, site ne yapılacağını bulur. Yazılan cümle ekrandan çıkmaz.
     DMARA.ara(cümle, b) → en çok 5 iş: [{ ne, ad, alt, … }]
       b: { zarlar (zrTanim listesi), yolcu: [{ id, ad }], kisi: [{ id, ad }], hazir: [{ k, ad }], savas: bool }
   Sayı cümlenin gelişine göre zorluk, adet, hasar, XP ya da süre olur ("borin algı 15", "3 goblin", "2 saat geçti").
   Denemesi araclar/test/dm_ara_test.js. Yeni sözcük eklenince oraya da bir cümle eklenir.
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
const Y = () => kok.YETENEK || (typeof require === 'function' ? require('./ara.js') : null);
const sozler = q => Y().katla(q).split(/[^a-z0-9]+/).filter(Boolean);
/* Sözcüğün başı yeter: "fisil" → fısılda, fısıldamak. Sonunda = varsa tam o sözcük. Yazım katla()'dan geçmiş hâl: küçük, işaretsiz, çift harf tek. */
const IS = [
  ['yolcular', 'Yolcuları göster', 'kim fark eder, kim dayanır, kim konuşur', 'yolcu divan karakterler oyuncular pasif'],
  ['kisiler', 'Kişileri aç', 'hancı, tüccar, senin yazdıkların', 'kisiler npc hanci tucar konus sohbet'],
  ['harita', 'Haritayı aç', 'herkes görür', 'harita ulke bolge kita'],
  ['pazar', 'Pazarı aç', 'dükkânlar, fiyatlar', 'pazar dukan tezgah satici alisveris'],
  ['esya', 'Eşya ver', 'bir yolcunun çantasına', 'esya ganimet hediye odul= sandik hazine'],
  ['muzik', 'Müziği aç', 'link yapıştır, sıraya koy', 'muzik sarki cal= calsin ozan'],
  ['notlar', 'Notları aç', 'kendi sayfan ve masanınki', 'notlar not= notu= ipucu= ipuclari'],
  ['masa', 'Masa kodunu göster', 'kod, davet, vakit, görünüm', 'kod= kodu davet link= masa= ayar'],
  ['gorunum', 'Görünümü değiştir', 'yandan, kuş bakışı, bütün han', 'gorunum kamera kusbakisi tepeden'],
  ['tepsi', 'Kendin zar at', 'gizli zarların yalnızca sende', 'tepsi d20= d6= d8= d10= d12= d4= d100='],
];
const VAKIT = [['Şafak', 360, 'safak= sabah gundogumu'], ['Öğle', 720, 'ogle= oglen ogleyin'], ['Akşam', 1080, 'aksam gunbatimi'], ['Gece', 1320, 'gece geceyarisi']];
/* Oyuncunun başına gelenler: kurtarma zarı. Yaptıkları işler (beceriler) ara.js'in sözlüğünde. */
const BASA = [['save:dex', 'patla alev lav= cok= coker cokuyor yikil tuzak ates= oklar= yildirim sicra'], ['save:con', 'zehir hasta duman bogul sarhos icki sogu donuyor nefes'], ['save:wis', 'korku korkut= dehset buyulen hipnoz akl vesvese'], ['save:str', 'savrul surukle itil ruzgar= firtina akinti dalga'], ['save:cha', 'ruh= ruhu ele= seytan lanetlen'], ['save:int', 'yanilsama zihin zihni illuzyon']];
const DOLGU = new Set('herkes herkese herkesten hepsi hepsine hepsinden iste istiyorum istesin zar zari zarlar at= atsin atsinlar olsun ver verir yap yapsin biri bir bi su bu o ve ile icin simdi lutfen goster ac= acin'.split(' ').map(w => w.replace('=', '')));
const uyar = (w, k) => (k.endsWith('=') ? w === k.slice(0, -1) : k.length > 2 && w.startsWith(k));
const varMi = (ws, l) => ws.some(w => l.split(' ').some(k => uyar(w, k)));
// katla() çift harfi teke indirir (rakamı da: sayı bu yüzden cümlenin kendisinden okunur). Yarım yazılmış sözcük (son sözcük, en az üç harf) da sayılır: "müz" → müzik
const yarim = (ws, l) => ws.length > 0 && ws[ws.length - 1].length > 2 && l.split(' ').some(k => k.replace('=', '').startsWith(ws[ws.length - 1]));

const kim = (ws, l) => l.filter(x => sozler(x.ad).some(a => a.length > 2 && ws.some(w => w.startsWith(a) || (w.length > 2 && a.startsWith(w)))));
function ara(q, b) {
  const ham = sozler(q); if (!ham.length) return [];
  const o = [], say = +((String(q).match(/\d{1,6}/g) || []).find(n => +n > 0) || 0), koy = (ne, ad, alt, ek) => { if (!o.some(x => x.ne === ne && x.ad === ad)) o.push(Object.assign({ ne, ad, alt }, ek)); };
  const yol = kim(ham, b.yolcu), ws = ham.filter(w => !/^\d+$/.test(w)), tek = yol.length === 1 ? yol[0] : null, adsiz = ws.filter(w => !yol.some(y => sozler(y.ad).some(a => w.startsWith(a) || a.startsWith(w))));
  const nt = /^\s*not(?:um|larıma|larima)?(?:\s+(?:al|et|yaz|düş))?\s*[:,]?\s+(\S.*)$/i.exec(String(q)); if (nt) koy('not', 'Kendi notlarına yaz', nt[1].trim(), { m: nt[1].trim() });   // "not: üçüncü kapı yalan söyler"
  // Birine ya da herkese, sayıyla
  if (say && varMi(ws, 'xp= tecrube deneyim')) koy('xp', `${say} XP ver`, tek ? tek.ad : 'herkese', { n: say, id: tek ? tek.id : '' });
  if (say && tek && varMi(ws, 'hasar yarala vurdu= dustu= kaybet')) koy('hasar', `${say} hasar ver`, tek.ad, { n: say, id: tek.id });
  if (say && tek && varMi(ws, 'iyiles sifa= can= cani canini')) koy('iyi', `${say} can ver`, tek.ad, { n: say, id: tek.id });
  if (tek && varMi(ws, 'fisil gizlice= soyle= mesaj')) koy('fis', 'Fısılda', tek.ad, { id: tek.id });
  if (tek && varMi(ws, 'ilham inspiration')) koy('ilham', 'İlham ver', tek.ad, { id: tek.id });
  if (tek && varMi(ws, 'esya hediye ganimet')) koy('esya', 'Eşya ver', tek.ad, { id: tek.id });
  // Vakit
  const sure = say || 1;
  if (varMi(ws, 'saat= sat=') && !varMi(ws, 'kac=')) koy('saat', `${sure} saat geçsin`, 'defterlere ve ışığa işler', { dk: Math.min(sure, 240) * 60 });
  if (say && varMi(ws, 'dakika dk=')) koy('saat', `${say} dakika geçsin`, 'defterlere işler', { dk: Math.min(say, 1440) });
  if (varMi(ws, 'dinlen uyu= uyusun uyuyor kamp= mola=')) { if (!varMi(ws, 'uzun= uyu= uyusun uyuyor kamp=')) koy('saat', '1 saat geçsin', 'kısa dinlenme', { dk: 60 }); koy('saat', '8 saat geçsin', 'uzun dinlenme', { dk: 480 }); }
  VAKIT.forEach(([ad, dk, l]) => { if (varMi(ws, l)) koy('vakit', `Vakit: ${ad}`, 'defterlere yazılır', { dk }); });
  // Savaş ve düşmanlar
  b.hazir.forEach(d => { if (sozler(d.ad).some(a => ws.some(w => !w.startsWith('kurtar') && w.startsWith(a) || (w.length > 2 && a.startsWith(w))))) koy('dusman', `${Math.min(say || 1, 12)} ${d.ad} ekle`, b.savas ? 'savaşa hemen girer' : 'başlatana kadar kimse görmez', { k: d.k, n: Math.min(say || 1, 12) }); });
  const sav = varMi(ws, 'savas dovus kavga saldiri= pusu dusman');
  if (sav && b.savas && varMi(ws, 'bit bitir son= bitsin')) koy('bitir', 'Savaşı bitir', 'han geri gelir');
  else if (sav) koy('savas', b.savas ? 'Savaş panelini aç' : 'Savaş kur', b.savas ? 'düşman ekle, düzenle, bitir' : 'düşmanlar, katılanlar, başlat');
  // Bir kişiyle konuşmak
  kim(adsiz, b.kisi).slice(0, 2).forEach(k => koy('konus', 'Konuşma başlat', k.ad, { id: k.id }));
  // Zar: önce başa gelen, sonra beceriler
  const zs = adsiz.filter(w => !DOLGU.has(w)), kz = BASA.filter(x => varMi(zs, x[1])).map(x => x[0]), zq = zs.join(' ');
  const islem = o.length > 0, z = (zq ? [...new Set([...(varMi(zs, 'kurtarma save= saving=') ? [] : kz), ...Y().ara(zq, b.zarlar)])] : []).slice(0, islem ? 2 : 3);
  const zlar = z.map(k => b.zarlar.find(t => t.z === k)).filter(Boolean).map(t => ({ ne: 'zar', ad: `${t.en} iste`, alt: `${t.tr}. ${tek ? tek.ad : 'Herkesten'}${say ? `, zorluk ${Math.min(say, 30)}` : ''}`, z: t.z, kime: yol.map(y => y.id), zd: say ? Math.min(say, 30) : '' }));
  IS.forEach(([ne, ad, alt, l]) => { if (varMi(adsiz, l)) koy(ne, ad, alt); });
  if (!o.length) IS.forEach(([ne, ad, alt, l]) => { if (yarim(adsiz, l)) koy(ne, ad, alt); });
  zlar.forEach(x => o.push(x));
  if (tek && o.length < 5) koy('ferman', 'Fermanını oku', tek.ad, { id: tek.id });
  if (!o.length) { if (varMi(ws, 'zar= zari zarlar iste=')) koy('zarpan', 'Zar iste', 'hangi zar, kimden'); if (yarim(ws, 'savas dovus dusman')) koy('savas', b.savas ? 'Savaş panelini aç' : 'Savaş kur', 'düşmanlar, katılanlar'); if (yarim(ws, 'fisilda')) koy('fis', 'Fısılda', 'bir yolcuya gizli yaz', { id: '' }); }
  return o.slice(0, 5);
}
kok.DMARA = { ara, sozler };
if (typeof module !== 'undefined') module.exports = kok.DMARA;
})(typeof window === 'undefined' ? globalThis : window);
