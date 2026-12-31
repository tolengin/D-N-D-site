/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — DM'İN ÇUBUĞU (2026-12-31): oyuncunun çubuğuyla (cubuk.js) aynı dil. Onaylı tasarım: "1 Çubuk" + kişiye basınca açılan liste.
   Handa solda yolcular, ortada "Ne olsun?" ve altı eşya, sağda ekranlar. Savaşta orta, sırası gelenin olur: kime, vur, hasar, sıradaki.
   Burada yalnızca çizim var; hesap, ağ ve düğmelerin işi index.html'de (BÖLÜM 11d, DB). Enter, [data-enter] düğmesine basar.
     DMCUBUK.iskelet  değişmeyen gövde      .yolcular(l, sav) .orta(v) .nav(v) .oneri(l)  çubuğun parçaları
     .zar(v) .savas(v) .dusman(v) .insanlar(l) .insan(k) .muzik(v) .masa(v) .esya(v) .zarlar(l)  paneller      .kisi(v)  kişiye basınca açılan liste      .son(l)  son üç zar
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const ic = a => `<svg class="ic" aria-hidden="true"><use href="#${a}"/></svg>`, ENT = '<kbd>Enter</kbd>';
const yuz = x => (x.resim ? `<img src="${h(x.resim)}" alt="" draggable="false">` : `<u aria-hidden="true">${h(((x.ad || '?').trim()[0] || '?').toLocaleUpperCase('tr'))}</u>`);
const pay = x => (x.max > 0 ? Math.round(Math.max(0, Math.min(1, x.can / x.max)) * 100) : 0), hal = p => (p > 50 ? 'ok' : p > 25 ? 'mid' : 'low');
const canCb = x => (x.max > 0 ? `<span class="db-can" data-s="${hal(pay(x))}"><i style="width:${pay(x)}%"></i></span>` : '');
const bas = (ad, act, o = {}) => `<button type="button" class="cb-bas${o.ana ? '' : ' ik'}" data-act="${act}"${o.d || ''}${o.ent ? ' data-enter' : ''}${o.dis ? ' disabled' : ''}${o.basili === undefined ? '' : ` aria-pressed="${!!o.basili}"`}${o.ip ? ` title="${h(o.ip)}"` : ''}>${ad}${o.ent && !o.dis ? ' ' + ENT : ''}</button>`;
const id = x => ` data-id="${h(x)}"`;

const iskelet = `<div class="cb db"><div class="cb-golge"></div><div class="db-par" id="dbPar"></div>
  <div class="db-orta"><form class="db-ne" id="dbNe" autocomplete="off"><input id="dbSoz" maxlength="90" enterkeyhint="go" spellcheck="false" placeholder="Ne olsun? Örnek: herkes etrafı dinlesin" aria-label="Ne olsun?" aria-controls="dbOne"><button class="cb-bas ik">Yap ${ENT}</button><div class="db-one" id="dbOne" aria-live="polite" hidden></div></form><div class="db-or" id="dbOr"></div></div>
  <nav class="cb-nav db-nav" id="dbNav" aria-label="DM'in ekranları"></nav><section class="cb-pan db-pan" id="dbPan" hidden></section></div>`;

/* Yolcular: resim, can, pasif algı (savaşta AC). Basınca o kişiyle ne yapabileceğin açılır */
const yolcular = (l, sav) => (l.length ? l.map(x => `<button type="button" class="db-y${x.sira ? ' sira' : ''}${x.bagli ? '' : ' yok'}" data-act="kisi-ac"${id(x.id)} title="${h(x.ad)}${x.bagli ? '' : ', şu an bağlı değil'}: zar iste, fısılda, ferman"><span class="rs">${yuz(x)}</span><b>${h(x.ad)}</b>${canCb(x)}<small${x.max > 0 && pay(x) <= 25 ? ' class="az"' : ''}>${!x.var ? '<span>kâğıdı bekleniyor</span>' : `<span>${Math.max(0, x.can)} / ${x.max}</span><i>${sav ? `AC ${x.ac}` : `algı ${x.pas}`}</i>`}</small></button>`).join('')
  : `<p class="db-bos">Masada henüz yolcu yok.<button type="button" class="cb-bas" data-act="db-pan" data-k="masa">Masa kodunu göster</button></p>`);

const ESYA = [['zi-ac', 'cubuk/b-zar', 'Zar iste', 'Z', 'Oyunculardan zar iste: hangi zar, kimden, zorluğu'], ['ks-ac', 'kupa', 'Kişiler', 'N', 'Hancı, tüccar, senin yazdıkların: basınca konuşma başlar'], ['db-pan', 'cubuk/s-kilic', 'Savaş', 'S', 'Düşmanları seç, savaşı başlat', 'savas'],
  ['hr-ac', 'cubuk/s-kitap', 'Harita', 'H', 'Haritayı aç ya da yükle'], ['db-pan', 'cubuk/b-canta', 'Eşya', 'E', 'Bir yolcuya eşya ver, pazarı aç', 'esya'], ['db-muzik', 'cubuk/s-lavta', 'Müzik', 'M', 'YouTube linkiyle müzik, sıradaki şarkılar']];
const esyalar = acik => `<div class="cb-gr cb-tr db-es">${ESYA.map(([act, g, ad, t, ip, k]) => { const ac = acik[k || act]; return `<button type="button" class="cb-es cb-ns${ac ? ' ac' : ''}" data-act="${act}"${k ? ` data-k="${k}"` : ''} aria-pressed="${!!ac}" title="${ip}"><kbd>${t}</kbd><img src="masa/${g}.webp" alt="" draggable="false"><span>${ad}</span></button>`; }).join('')}</div>`;

/* Savaşta ortadaki kişi. o: { tur: 'bekle' | 'oyuncu' | 'dusman' | 'dost', … } */
function adim(o) {                                                     // düşmanın hamlesi: vur → sonuç → hasar → bitti
  const sirada = (ana, ent) => bas('Sıradaki', 'sira-ileri', { ana, ent }), yine = bas('Bir daha vur', 'npc-vur', { d: id(o.id) });
  if (o.adim === 'bek') return '<p class="bek">Zar yuvarlanıyor</p>';
  if (o.adim === 'hasarbek') return '<p class="bek">Hasar zarı yuvarlanıyor</p>';
  if (o.adim === 'hasar') return `<div class="db-hs" data-hb="${h(o.hb.id)}"><span>${h(o.hb.ad)}</span><button type="button" class="db-kk" data-act="hb-ayar" data-d="-1" aria-label="Hasarı bir azalt">${ic('i-minus')}</button><input type="number" class="hb-n" id="dbHasar" min="0" max="9999" value="${o.hb.miktar}" aria-label="Vurulacak hasar"><button type="button" class="db-kk" data-act="hb-ayar" data-d="1" aria-label="Hasarı bir artır">${ic('i-plus')}</button>${bas('Yarısı', 'hb-yari')}${bas('Hasarı vur', 'hb-vur', { ana: 1, ent: 1 })}${bas('Vazgeç', 'hb-iptal')}${o.hb.gec ? `<label><input type="checkbox" class="hb-dogrudan"${o.hb.dog ? ' checked' : ''}>Geçici canı atla</label>` : ''}</div>`;
  if (o.adim === 'bitti') return `<p>${h(o.soz)}</p>${sirada(1, 1)}${yine}`;
  if (o.adim === 'sonuc') {
    const z = o.z, p = `<p><b>${h(z.top)}</b> <span class="${z.d === true ? 'iy' : z.d === false ? 'kt' : ''}">${z.krit ? 'kritik vuruş' : z.d === true ? 'değdi' : z.d === false ? 'ıska' : 'değdi mi, sen söyle'}</span>${z.kime ? `<small>${h(z.kime)}${z.ac ? `, AC ${z.ac}` : ''}</small>` : ''}</p>`;
    const hs = ana => bas(`${ana ? '' : 'Yine de h'}${ana ? 'H' : ''}asar at ${h(o.hasar)}`, 'npc-hasar', { ana, ent: ana, d: id(o.id) });
    return z.d === false ? p + sirada(1, 1) + hs(0) : p + hs(1) + sirada(0);
  }
  if (!o.hasar) return `<p>Silahı yazılı değil.</p>${bas('Silahını yaz', 'db-duz', { ana: 1, d: id(o.id) })}${sirada(0)}`;
  return `${bas(`${h(o.silah || 'Saldır')}${o.silah ? ' ile vur' : ''} ${h(o.vur)}`, 'npc-vur', { ana: 1, ent: 1, dis: !o.hedef, d: id(o.id), ip: o.hedef ? '' : 'Önce kime vurduğunu seç' })}${sirada(0, !o.hedef)}`;
}
function orta(v) {
  if (!v.sav) return esyalar(v.acik);
  const o = v.o, biten = o.bitti ? `<div class="db-yap"><p>Ayakta düşman kalmadı.</p>${bas('Savaşı bitir', 'savas', { ana: 1, ent: 1 })}${bas('Sıradaki', 'sira-ileri')}</div>` : '';
  if (o.tur === 'bekle') return `<div class="db-sr tek"><div><h2>Savaş başladı</h2><p>${o.bek.length ? `İnisiyatif zarı beklenen: ${h(o.bek.join(', '))}` : 'Herkes inisiyatifini attı.'}</p><div class="db-yap">${bas('Sırayı başlat', 'sira-ileri', { ana: 1, ent: 1 })}${bas('Savaşı bitir', 'savas')}</div></div></div>`;
  const can = o.max > 0 ? `<div class="db-cs"><b>${Math.max(0, o.can)}</b><span>/ ${o.max} can</span>${canCb(o)}${o.tur === 'oyuncu' ? '' : `<button type="button" class="db-kk" data-act="db-can" data-d="-1"${id(o.id)} aria-label="Canı bir azalt">${ic('i-minus')}</button><button type="button" class="db-kk" data-act="db-can" data-d="1"${id(o.id)} aria-label="Canı bir artır">${ic('i-plus')}</button>`}</div>` : '';
  const kime = o.tur === 'oyuncu' || o.bitti ? '' : `<div class="db-kime" role="group" aria-label="Kime vuruyor"><span>Kime?</span>${o.kime.map(k => `<button type="button" data-act="hedef-yap"${id(k.id)} aria-pressed="${!!k.sec}">${h(k.ad)}</button>`).join('') || '<em>Karşısında kimse yok</em>'}${o.kime.length > 1 ? `<button type="button" class="cok" data-act="hedef-cok" aria-pressed="${!!o.cok}" title="Alan saldırısı: birden çok kişi seç">Birden çok</button>` : ''}</div>`;
  return `<div class="db-sr"><button type="button" class="db-rs" data-act="kisi-ac"${id(o.id)} title="${h(o.ad)}: neler yapabilirsin">${yuz(o)}</button><div><h2>${h(o.ad)}<small>${[o.tur === 'dost' ? 'dost' : '', o.ac ? `AC ${o.ac}` : '', o.gizli ? 'oyuncular görmüyor' : '', ...(o.durum || [])].filter(Boolean).map(h).join(', ')}</small></h2>${can}${kime}${biten || `<div class="db-yap">${o.tur === 'oyuncu' ? `<p>${h(o.oy)} oynuyor, sen bekliyorsun.</p>${bas('Sıradaki', 'sira-ileri', { ent: 1 })}` : o.dustu ? `<p>Yerde yatıyor.</p>${bas('Sıradaki', 'sira-ileri', { ana: 1, ent: 1 })}` : adim(o)}</div>`}</div></div>`;
}

const nav = v => [...(v.sav ? [['zi-ac', 'i-d20', 'Zar iste', 'Z', 'Oyunculardan zar iste', '', v.acik['zi-ac']], ['db-pan', 'i-hancer', 'Savaş', 'S', 'Düşman ekle ya da düzenle, kim katılıyor, savaşı bitir', 'savas', v.acik.savas]] : []),
  ['bildiri', 'i-muhur', 'Yolcular', 'K', 'Kim fark eder, kim dayanır, kim ne hâlde; ada basınca fermanı'], ['fisilda', 'i-mektup', 'Fısılda', 'F', 'Bir oyuncuya gizli yaz, sana fısıldayanları oku', '', v.acik.fisilda, v.fisN], ...(v.sav ? [] : [['db-not', 'i-book', 'Notlar', '', 'Kendi notların (yalnızca sen görürsün) ve masanın ortak notları', '', v.acik.not, v.notN]]),
  ['dice-toggle', 'i-d6', 'Zar at', '', 'Kendin zar at: gizli zarların yalnızca sende'], ['db-pan', 'i-table', 'Masa', '', 'Kod, davet, gizli zar, masadakiler, vakit, görünüm', 'masa', v.acik.masa], ['duzen', 'i-ayar', 'Ayarlar', 'Esc', 'Ses, görüntü, kayıt, karakterler, ana menü', '', v.acik.duzen]]
  .map(([act, i, ad, t, ip, k, ac, n]) => `<button type="button" data-act="${act}"${k ? ` data-k="${k}"` : ''} id="dbN${act === 'db-pan' ? k : act}" title="${h(ip)}"${ac === undefined ? '' : ` aria-pressed="${!!ac}"`}>${ic(i)}<span>${ad}</span>${n ? `<b class="cb-fn">${n}</b>` : t ? `<kbd>${t}</kbd>` : ''}</button>`).join('');
const oneri = l => (l.length ? l.map((x, i) => `<button type="button" data-act="db-oneri" data-i="${i}"><b>${h(x.ad)}</b><small>${h(x.alt)}</small></button>`).join('') : '<p>Bunu bulamadım. Zar, savaş, düşman, akşam, fısılda, müzik, harita yazabilirsin.</p>');
const son = l => l.map(x => `<button type="button" data-act="db-pan" data-k="zarlar"${x.gizli ? ' class="giz"' : ''} title="Bütün zarları göster"><span>${h(x.kim)}${x.ne ? `, ${h(x.ne)}` : ''}${x.gizli ? ', gizli' : ''}</span><b>${h(x.top)}</b></button>`).join('');

/* ───────── Paneller ───────── */
const ust = (ad, alt) => `<header><h2>${h(ad)}</h2>${alt ? `<p>${alt}</p>` : ''}<button type="button" class="cb-px" data-act="db-kapat">Kapat <kbd>Esc</kbd></button></header>`;
const kisiler = (l, act, ip) => `<div class="db-yuz">${l.map(x => `<button type="button" data-act="${act}"${id(x.id)}${x.sec === undefined ? '' : ` aria-pressed="${!!x.sec}"`}${ip ? ` title="${h(ip(x))}"` : ''}>${yuz(x)}<span>${h(x.ad)}${x.alt ? `<small>${h(x.alt)}</small>` : ''}</span></button>`).join('')}</div>`;
/* Zar iste. Kullanıcının şartı (2026-12-31): açıklama zarın altında durur; sağa yaslı yazı yandaki sütunun zarıyla karışıyordu */
const KISA = { 'skill:perception': 'fark etmek, duymak', 'skill:stealth': 'gizlenmek', 'skill:insight': 'niyeti sezmek', 'skill:investigation': 'ipucu aramak', 'skill:persuasion': 'ikna etmek', 'skill:athletics': 'tırmanmak, itmek',
  'save:str': 'itilmeye direnmek', 'save:dex': 'kaçınmak, sıçramak', 'save:con': 'zehre dayanmak', 'save:int': 'zihnini korumak', 'save:wis': 'korkuya direnmek', 'save:cha': 'ruhunu korumak' };
const COK = ['perception', 'stealth', 'insight', 'investigation', 'persuasion', 'athletics'].map(k => 'skill:' + k);
function zar(v) {
  const bul = z => v.hepsi.find(t => t.z === z), z = (t, alt, ad) => `<button type="button" class="db-z" data-act="zi-z" data-z="${t.z}" aria-pressed="${v.z === t.z}" title="${h(t.hint)}"><b lang="en">${h(ad || t.en)}</b><small>${h(alt || t.tr)}</small></button>`;
  const sec = v.z && bul(v.z), acik = v.acik || (sec && !COK.includes(v.z) && sec.tur !== 'save');
  return `${ust('Zar iste', 'Oyuncunun ekranında tek düğme çıkar; nereden atacağını aramaz.')}
    <div class="db-zg"><section><h3>En çok istenenler</h3><div class="db-z3">${COK.map(k => z(bul(k), KISA[k])).join('')}</div></section><section class="kz"><h3>${ic('i-kalkan')}Kurtarma zarları</h3><div class="db-z3">${v.hepsi.filter(t => t.tur === 'save').map(t => z(t, KISA[t.z], t.ab.toUpperCase())).join('')}</div></section></div>
    <button type="button" class="db-ac" data-act="zi-hepsi" aria-expanded="${!!acik}">${acik ? 'Bütün zarları gizle' : 'Bütün zarlar'}${ic(acik ? 'i-minus' : 'i-plus')}</button>
    <div class="db-z6"${acik ? '' : ' hidden'}>${v.ab.map(a => `<section><h3>${a.k.toUpperCase()}<small>${h(a.tr)}</small></h3>${v.hepsi.filter(t => t.ab === a.k && t.tur !== 'save').map(t => (t.tur === 'ability' ? z(t, 'düz yetenek zarı') : z(t))).join('')}</section>`).join('')}</div>
    <h3>Kimden?</h3>${v.kisiler.length ? `<div class="db-kimden"><button type="button" class="cb-bas ik" data-act="zi-herkes" aria-pressed="${v.kisiler.every(x => x.sec)}">Herkes</button>${kisiler(v.kisiler, 'zi-kime')}</div>` : '<p class="cb-yok">Masada bağlı oyuncu yok.</p>'}
    <div class="db-alt"><label class="zd">Zorluk<input type="number" id="ziZd" data-zi="zd" min="1" max="30" value="${h(v.zd)}" placeholder="yok"></label><label class="ne">Neden<input id="ziNeden" data-zi="neden" maxlength="120" value="${h(v.neden)}" placeholder="İstersen yaz, oyuncu okur"></label>
      <button type="button" class="cb-bas ik" data-act="zi-gizli" aria-pressed="${v.gizli}" title="Sonucu yalnızca sen görürsün; oyuncu kendi zarının yüzünü bile görmez">Gizli zar</button>${bas(sec ? `${h(sec.en)} iste` : 'Önce zar seç', 'zi-gonder', { ana: 1, ent: 1, dis: !sec || !v.kisiler.some(x => x.sec) })}</div><p class="cb-pn">Zorluğu yalnızca sen görürsün: kim geçti, kim geçemedi sana yazılır.</p>`;
}
const DUR = { katil: 'savaşta', izle: 'izliyor', dis: 'dışarıda' };
/* Savaş paneli. v: { aktif, hazir: [{ k, ad, alt, resim, n }], l: [{ id, ad, alt, resim, dost, olu }], yolcu: [{ id, ad, resim, d }], gizli } */
function savas(v) {
  return `${ust('Savaş', v.aktif ? 'Eklediğin düşman inisiyatifini atar, sıraya girer.' : 'Başlatana kadar eklediklerini kimse görmez.')}
    <div class="db-iki"><section><h3>Hazır düşmanlar</h3>${v.hazir.map(x => `<div class="db-gir">${yuz(x)}<span>${h(x.ad)}<small>${h(x.alt)}</small></span><button type="button" class="db-kk" data-act="db-azalt" data-k="${x.k}" aria-label="${h(x.ad)}: birini çıkar"${x.n ? '' : ' disabled'}>${ic('i-minus')}</button><b>${x.n}</b><button type="button" class="db-kk" data-act="npc-hazir" data-k="${x.k}" aria-label="${h(x.ad)}: bir tane ekle">${ic('i-plus')}</button></div>`).join('')}
      <div class="cb-dug">${bas('Kendi düşmanını yaz', 'npc-ekle')}${bas('Dost ekle', 'npc-ekle', { d: ' data-dost="1"', ip: 'Oyuncuların yanında savaşır, sen yönetirsin' })}</div></section>
    <section><h3>${v.aktif ? 'Savaş alanındakiler' : 'Karşılarına çıkacaklar'}</h3>${v.l.length ? `<div class="db-lst">${v.l.map(x => `<div class="db-gir${x.olu ? ' olu' : ''}">${yuz(x)}<span>${h(x.ad)}<small>${h(x.alt)}</small></span>${bas('Düzenle', 'db-duz', { d: id(x.id) })}<button type="button" class="db-kk" data-act="npc-sil"${id(x.id)} title="Kaldır" aria-label="${h(x.ad)}: kaldır">${ic('i-x')}</button></div>`).join('')}</div>` : '<p class="cb-yok">Henüz kimse yok. Soldan ekle.</p>'}</section></div>
    ${v.yolcu.length ? `<h3>Kim katılıyor?</h3>${kisiler(v.yolcu.map(x => ({ id: x.id, ad: x.ad, resim: x.resim, alt: DUR[x.d], sec: x.d === 'katil' })), 'katil', x => `${x.ad}: ${x.alt}. Basınca değişir: savaşta, izliyor, dışarıda`)}` : ''}
    <div class="db-alt son">${v.aktif ? bas('Savaşı bitir', 'savas', { ip: 'Han geri gelir; düşmanlar listede kalır' }) : `${v.gizli ? `<p>${v.gizli} tanesi pusuda: savaş başlayınca da görünmez.</p>` : ''}${bas('Savaşı başlat', 'savas', { ana: 1, ent: 1, dis: !v.l.length })}`}</div>`;
}
/* Tek düşmanın kartı. n: kaydın kendisi; v: { img: seçenekler html, kurt: ['str'…], durumlar: [{ k, en, tr }], resim } */
function dusman(n, v) {
  const say = (k, ad, d, ek = '') => `<label>${ad}<input type="number" id="npc-${k}" data-npc="${k}" value="${h(d)}"${ek}></label>`, yz = (k, ad, d, ek) => `<label class="uz">${ad}<input id="npc-${k}" data-npc="${k}" value="${h(d)}" ${ek}></label>`;
  const ac = (act, ad, on, ip, dis) => bas(ad, act, { d: id(n.id), basili: on, ip, dis });
  return `${ust(n.ad || (n.dost ? 'Yeni dost' : 'Yeni düşman'), n.dost ? 'Dost: oyuncuların yanında savaşır, sen yönetirsin.' : 'Yazdığın anda kaydolur.')}<div class="npc db-npc" data-id="${h(n.id)}">
    <div class="db-form"><span class="rs">${yuz({ ad: n.ad, resim: v.resim })}</span><div>${yz('ad', 'Adı', n.ad, 'maxlength="40" placeholder="Goblin, Haydut başı…"')}<label>Resmi<select data-npc="img">${v.img}</select></label></div></div>
    <div class="db-form say">${say('can', 'Can', n.can)}${say('max', 'En çok can', n.max, ' min="0"')}${say('ac', 'AC', n.ac, ' min="0"')}${say('ini', 'İnisiyatif', n.ini, ' title="Savaş başlayınca d20 zarına eklenir"')}</div>
    <div class="db-form">${yz('silah', 'Silahı', n.silah || '', 'list="npcSilahList" maxlength="40" placeholder="Scimitar"')}${say('vur', 'Vuruş', n.vur, ' title="d20 zarına eklenir"')}${yz('hasar', 'Hasarı', n.hasar || '', 'maxlength="30" placeholder="1d6+2"')}</div>
    <h3>Kurtarma zarları</h3><div class="db-form say">${v.kurt.map(a => say('kz-' + a, a.toUpperCase(), (n.kz || {})[a] || 0)).join('')}</div>
    <h3>Durumu</h3><div class="db-dr">${v.durumlar.map(d => `<button type="button" data-act="npc-durum" data-k="${d.k}"${id(n.id)} aria-pressed="${(n.dr || []).includes(d.k)}" title="${h(d.d)}"><b lang="en">${h(d.en)}</b><small>${h(d.tr)}</small></button>`).join('')}</div>
    <div class="db-alt">${n.hzr ? ac('npc-pusu', 'Pusuda başlasın', false, 'Savaş başlayınca da oyuncular görmez; sen gösterirsin') : ac('npc-gor', 'Oyuncular görsün', !!n.gor, 'Kapalıysa yalnızca sen görürsün')}${ac('npc-can', 'Canı görünsün', !!n.canGor || !!n.dost, 'Oyuncular canını ve AC değerini de görür', !!n.dost)}${ac('npc-dost', 'Dost', !!n.dost, 'Oyuncuların yanında savaşır')}<span></span>${bas('Kaldır', 'npc-sil', { d: id(n.id) })}${bas('Tamam', 'db-pan', { ana: 1, d: ' data-k="savas"' })}</div></div>`;
}
/* Kişiler. l: [{ id, ad, alt, resim, konus }]. Resme basınca konuşma başlar (oyunda en çok yapılan iş), düzenlemek altındaki düğmede */
const insanlar = l => { const k = l.find(x => x.konus); return `${ust('Kişiler', l.length ? 'Kiminle konuşuyorlarsa ona bas: adı ve resmi herkesin ekranında çıkar.' : '')}
    ${l.length ? `<div class="db-kg">${l.map(x => `<div class="db-k${x.konus ? ' sec' : ''}"><button type="button" class="db-kb" data-act="${!x.ad ? 'ks-duz' : x.konus ? 'ks-bitir' : 'ks-konus'}"${id(x.id)} aria-pressed="${!!x.konus}" title="${h(!x.ad ? 'Önce adını yaz' : x.konus ? 'Konuşmayı bitir' : `${x.ad} ile konuşmaya başla`)}"><span class="rs">${yuz(x)}</span><b>${h(x.ad || 'Adsız')}</b><small>${h(x.konus ? 'şu an konuşuyor' : x.alt)}</small></button><button type="button" class="db-kd" data-act="ks-duz"${id(x.id)} aria-label="${h(x.ad || 'Adsız')}: düzenle">Düzenle</button></div>`).join('')}</div>` : '<p class="cb-yok">Oyuncuların konuşacağı kimse yok: hancı, tüccar, kral. Bir ad ve bir resim yeter.</p>'}
    <div class="db-alt son">${bas('Yeni kişi', 'ks-yeni', { ana: !l.length })}${k ? bas('Konuşmayı bitir', 'ks-bitir', { ana: 1, ent: 1 }) : ''}</div>`; };
/* Tek kişinin kartı. k: { id, ad, unvan, resim, konus, sil, dukkan: [{ id, ad, sec, dolu }] } */
const insan = k => `${ust(k.ad.trim() || 'Yeni kişi', 'Yazdığın anda kaydolur.')}<div class="db-form kisi"><button type="button" class="rs" data-act="ks-resim"${id(k.id)} aria-label="Resim seç">${k.resim ? yuz(k) : ic('i-plus')}<small>${k.resim ? 'Resmi değiştir' : 'Resim seç'}</small></button>
    <div><label class="uz">Adı<input id="ksAd" data-ks="ad" value="${h(k.ad)}" maxlength="40" placeholder="Hancı Halil"></label><label class="uz">Ne iş yapar?<input id="ksIs" data-ks="unvan" value="${h(k.unvan)}" maxlength="50" placeholder="demirci, hancı, kral"></label>
    ${k.dukkan.length ? `<label class="uz">Dükkânı<select id="ksDk" data-ks="dukkan"><option value="">Yok</option>${k.dukkan.map(d => `<option value="${h(d.id)}"${d.sec ? ' selected' : ''}>${h(d.ad)}${d.dolu ? `, şimdi ${h(d.dolu)} duruyor` : ''}</option>`).join('')}</select></label>` : ''}</div></div>
    <div class="db-alt">${bas(k.sil ? 'Emin misin? Sil' : 'Sil', 'ks-sil', { d: id(k.id) })}<span></span>${bas('Bütün kişiler', 'ks-ac')}${k.konus ? bas('Konuşmayı bitir', 'ks-bitir', { ana: 1 }) : bas('Konuşmaya başla', 'ks-konus', { ana: 1, ent: 1, d: id(k.id), dis: !k.ad.trim(), ip: k.ad.trim() ? '' : 'Önce adını yaz' })}</div>`;
/* Müzik. v: { link, simdi: { ad, alt, cal } | null, not, engel, ses, sira: [{ id, ad, kim, simdi, hata }] } */
const muzik = v => `${ust('Müzik', 'Masadaki herkes aynı şarkıyı duyar.')}<div class="db-iki"><section><h3>${v.simdi ? (v.simdi.cal ? 'Çalıyor' : 'Durdu') : 'Şarkı yok'}</h3>${v.simdi ? `<div class="db-sm"><b>${h(v.simdi.ad)}</b><small>${h(v.simdi.alt)}</small></div><div class="cb-dug">${v.engel ? bas('Müziği aç', 'mz-ac', { ana: 1 }) : bas(v.simdi.cal ? 'Durdur' : 'Çal', 'mz-cal', { ana: !v.simdi.cal })}${v.sira.length > 1 ? bas('Sonraki şarkı', 'mz-sonraki') : ''}</div>` : '<p>Aşağıya bir YouTube linki yapıştır ya da listeden seç.</p>'}${v.not ? `<p>${h(v.not)}</p>` : ''}
      <h3>Yeni şarkı</h3><div class="db-form lnk"><input id="dbLink" value="${h(v.link)}" inputmode="url" spellcheck="false" autocomplete="off" placeholder="YouTube linki" aria-label="YouTube linki">${bas('Başlat', 'mz-baslat', { ana: 1, ent: 1 })}</div>
      <h3>Sesi<small>yalnızca sende</small></h3><input class="ses-sur" type="range" id="dbSes" min="0" max="100" value="${v.ses}" style="--v:${v.ses}%" aria-label="Müziğin sesi"></section>
    <section><h3>Liste<small>${v.sira.length ? `${v.sira.length} şarkı` : ''}</small></h3>${v.sira.length ? `<div class="db-lst mz">${v.sira.map(x => `<div class="db-gir${x.simdi ? ' sec' : ''}${x.hata ? ' olu' : ''}"><button type="button" class="ad" data-act="mz-sec"${id(x.id)} title="Bunu çal">${h(x.ad)}<small>${h(x.kim)}</small></button>${bas('Çıkar', 'mz-sil', { d: id(x.id) })}</div>`).join('')}</div>` : '<p class="cb-yok">Liste boş.</p>'}</section></div>`;
/* Masa. v: { kod, durum, link, gizli, acik, saat: { gun, saat, vakit } | null, gor: [{ act, ad, on }], tam, l: [{ pid, ad, alt, on }], isimlik: [{ k, ad, resim, sec }] } */
function masa(v) {
  const sat = (ad, alt, sag) => `<div class="db-gir"><span>${ad}${alt ? `<small>${alt}</small>` : ''}</span>${sag}</div>`, anahtar = (k, on) => `<label class="db-an"><input type="checkbox" data-net="${k}"${on ? ' checked' : ''}><span></span></label>`;
  return `${ust('Masa', h(v.durum))}<div class="db-iki"><section><div class="db-kod"><strong>${h(v.kod)}</strong><small>Oyuncular ana menüde “Masaya katıl” deyip bu kodu yazar. Bu sekme açık kaldığı sürece masa açıktır.</small><div class="cb-dug">${bas('Kodu kopyala', 'copy-code', { ana: 1 })}${v.link ? bas('Davet linkini kopyala', 'copy-link') : ''}</div></div>
      ${sat('Benim zarlarım gizli kalsın', 'Oyuncular yalnızca zar attığını görür', anahtar('dmSecret', v.gizli))}${sat('Oyuncular birbirinin zarını görsün', '', anahtar('publicRolls', v.acik))}
      <h3>Masadakiler</h3>${v.l.length ? v.l.map(x => sat(`${h(x.ad)}`, h(x.alt), bas('Çıkar', 'kick', { d: ` data-pid="${h(x.pid)}"`, ip: 'Masadan çıkar' }))).join('') : '<p class="cb-yok">Henüz kimse katılmadı.</p>'}</section>
    <section><h3>Oyunun vakti${v.saat ? `<small>${v.saat.gun}. gün, ${h(v.saat.saat)}, ${h(v.saat.vakit.toLocaleLowerCase('tr'))}</small>` : ''}</h3><div class="cb-dug">${[['Şafak', 360], ['Öğle', 720], ['Akşam', 1080], ['Gece', 1320]].map(([ad, d]) => bas(ad, 'saat-vakit', { d: ` data-dk="${d}"` })).join('')}</div><div class="cb-dug">${[['10 dakika geçsin', 10], ['1 saat', 60], ['8 saat', 480], ['1 saat geri al', -60]].map(([ad, d]) => bas(ad, 'saat-ekle', { d: ` data-dk="${d}"` })).join('')}</div>${v.saat ? `<div class="db-form"><label>Gün<input type="number" id="saatGun" min="1" max="9999" value="${v.saat.gun}"></label><label>Saat<input type="time" id="saatDk" value="${h(v.saat.saat)}"></label>${bas('Ayarla', 'saat-yaz')}</div>` : ''}
      <h3>Görünüm</h3><div class="cb-dug">${v.gor.map(g => bas(g.ad, g.act, { basili: g.on })).join('')}</div>
      ${v.isimlik.length ? `<h3>İsimliğindeki resim</h3><div class="db-yuz">${v.isimlik.map(x => `<button type="button" data-act="dm-portre" data-k="${x.k}" aria-pressed="${!!x.sec}">${x.resim ? `<img src="${h(x.resim)}" alt="">` : ic('i-d20')}<span>${x.ad}</span></button>`).join('')}</div>` : ''}
      <h3>Öbür işler</h3><div class="cb-dug">${bas('Kendi karakterlerim', 'mode-sheet')}${bas('Aktarıcı', 'table-open', { ip: 'Bağlantı zorlanırsa: aktarıcı bilgisi ve masa ayrıntıları' })}</div><div class="cb-dug">${bas('Kodu yenile', 'table-newcode')}${bas('Masayı kapat', 'table-close')}</div></section></div>`;
}
const esya = l => `${ust('Eşya ve XP', 'Kurallardaki eşyalardan seçersin ya da kendin yazarsın.')}<h3>Eşyayı kime vereceksin?</h3>${l.length ? kisiler(l, 'esya-ver-ac') : '<p class="cb-yok">Masada henüz yolcu yok.</p>'}${l.length ? `<h3>Herkese XP</h3><div class="db-alt xp"><label>Her birine<input type="number" id="xpMiktar" min="1" max="100000" placeholder="Kaç"></label>${bas('Herkese ver', 'xp-ver', { ent: 1 })}</div>` : ''}<h3>Dükkânlar</h3><p>Oyuncular açık dükkânlardan kendi paralarıyla alır.</p><div class="cb-dug">${bas('Pazarı ve dükkânları aç', 'pazar', { ana: !l.length })}</div>`;
const zarlar = l => `${ust('Bütün zarlar', 'En yenisi üstte')}${l.length ? `<ol class="db-zl">${l.map(x => `<li class="${x.flag || ''}${x.gizli ? ' giz' : ''}"><b>${h(x.top)}</b><span>${h(x.kim)}, ${h(x.ne)}<small>${h(x.nasil)}${x.gizli ? ' Gizli.' : ''}</small></span><time>${h(x.t)}</time></li>`).join('')}</ol><div class="cb-dug">${bas('Listeyi temizle', 'feed-clear')}</div>` : '<p class="cb-yok">Henüz zar atılmadı.</p>'}`;

/* Kişiye basınca. v: { id, pid, ad, alt, tur: 'oyuncu' | 'npc', bagli, ilham, defter, hedef: null | bool, gizli, hzr } */
function kisi(v) {
  const s = (ad, act, ek = '', ip = '') => `<button type="button" data-act="${act}"${id(v.id)}${ek}${ip ? ` title="${h(ip)}"` : ''}>${ad}</button>`, pid = ` data-pid="${h(v.pid || '')}"`;
  const l = v.tur === 'oyuncu' ? [v.bagli ? s('Zar iste', 'zi-ac') : '', v.bagli ? s('Fısılda', 'kp-fis', pid) : '', s('Eşya ver', 'esya-ver-ac'), v.var ? s(v.ilham ? 'İlhamı geri al' : 'İlham ver', 'give-insp', pid, 'Heroic Inspiration: attığı bir zarı yeniden atabilir') : '', s('Fermanını oku', 'bildiri', pid), v.defter ? s(`Defterini oku (${v.defter})`, 'defter-dm', pid) : '']
    : [s(v.hzr ? 'Pusuda başlasın' : v.gizli ? 'Oyunculara göster' : 'Oyunculardan gizle', v.hzr ? 'npc-pusu' : 'npc-gor'), s('Durumu ve sayıları', 'db-duz'), s('Kaldır', 'npc-sil')];
  return `<div class="kp-ad">${h(v.ad)}<small>${h(v.alt)}</small></div>${v.hedef === null ? '' : `<button type="button" class="hd" data-act="hedef-yap"${id(v.id)}>${v.hedef ? 'Hedef olmaktan çıkar' : 'Ona vurulsun'}</button>`}${l.join('')}
    ${v.tur === 'npc' || v.bagli ? `<div class="kp-say"><input type="number" id="kpN" min="1" max="100000" placeholder="Kaç" aria-label="Miktar">${s('Hasar', 'kp-hasar')}${s('Can', 'kp-iyi', '', 'İyileştir')}${v.tur === 'oyuncu' ? s('XP', 'xp-ver') : ''}</div>` : '<p>Şu an bağlı değil.</p>'}`;
}
kok.DMCUBUK = { iskelet, yolcular, orta, nav, oneri, son, zar, savas, dusman, insanlar, insan, muzik, masa, esya, zarlar, kisi };
if (typeof module !== 'undefined') module.exports = kok.DMCUBUK;
})(typeof window === 'undefined' ? globalThis : window);
