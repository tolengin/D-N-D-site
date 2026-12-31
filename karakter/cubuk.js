/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — MASADAKİ ÇUBUK (2026-12-30): oyuncunun ekranın altındaki kendi yeri. Onaylı tasarım: "kahraman solda"
   Solda resmin, adın ve canın; ortada her an aynı yerde altı yetenek (tek basış zar, üstüne gelince becerileri), altında handa eşyalar,
   savaşta silahlar, büyüler ve haklar; sağda ekranların. Burada yalnızca çizim var: hesap ve zar index.html'de (BÖLÜM 11c, CB).
     CUBUK.html(v)  çubuğun tamamı        CUBUK.kart(k)  sonuç ya da açıklama kartı        CUBUK.buyuler(v)  büyü kitabı
     CUBUK.silahResim(ic)  silahın resmi (3D, yoksa çizim)        CUBUK.cizim(ad)  büyünün çizimi (masa/cizim, game-icons.net CC BY 3.0)
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const ic = a => `<svg class="ic" aria-hidden="true"><use href="#${a}"/></svg>`;
const YER = 'masa/cubuk/', CIZ = 'masa/cizim/';
const cizimAd = ad => String(ad || '').toLowerCase().replace(/['’]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');   // araclar/cizim/cizim_al.py ile aynı
const cizim = ad => `${CIZ}${cizimAd(ad)}.svg`, esya = ad => `${YER}${ad}.webp`;
/* Silahın simgesinden (SILAH_DEGER'deki ikon adı) resmine: çoğu sitenin kendi 3D silahı, kalanı çizim */
const SILAH3 = { sopa: 'sopa', buyuksopa: 'sopa', topuz: 'topuz', civilitopuz: 'topuz', hancer: 'hancer', elbalta: 'balta', savasbalta: 'balta', buyukbalta: 'balta', cirit: 'mizrak', mizrak: 'mizrak', uzunmizrak: 'mizrak', kargi: 'mizrak',
  asa: 'asa_dal', asaodak: 'asa_kristal', arbalet: 'arbalet', elarbalet: 'arbalet', agirarbalet: 'arbalet', kisayay: 'yay', uzunyay: 'yay', uzunkilic: 'kilic', kisakilic: 'kilic', buyukkilic: 'buyuk_kilic' };
const SILAH2 = new Set(['doven', 'kamci', 'sapan', 'dart', 'orak', 'kazma', 'ucdisli', 'gurz', 'cekic', 'savascekic', 'pala', 'mec', 'glaive', 'teber', 'ufluc', 'tufek', 'tabanca']);
const silahResim = i => (SILAH3[i] ? esya('s-' + SILAH3[i]) : `${CIZ}w-${SILAH2.has(i) ? i : 'silah'}.svg`);
const img = (g, tembel) => `<img src="${h(g)}" alt="" draggable="false"${tembel ? ' loading="lazy"' : ''}>`;
const ALEV = '<symbol id="cbAlev" viewBox="0 0 12 18"><path d="M6 0C7 4 11 7 11 12a5 5.4 0 0 1-10 0C1 9 3 8 3.4 5 4.6 6 5 7 5.2 8 6.4 5.6 6.4 3 6 0Z" fill="#e58a35"/><path d="M6 8c.6 2 2.4 3 2.4 5a2.4 2.8 0 0 1-4.8 0C3.6 11.4 5.4 10.4 6 8Z" fill="#ffe2a0"/></symbol><symbol id="cbIgne" viewBox="0 0 24 24"><path d="M6 3h12v18l-6-4.6L6 21z"/></symbol>';
const alev = (n, m) => `<span class="cb-al" role="img" aria-label="${m} mumdan ${n} tanesi yanıyor">${Array.from({ length: m }, (_, i) => `<svg class="${i < n ? '' : 's'}" aria-hidden="true"><use href="#cbAlev"/></svg>`).join('')}</span>`;

// Bir eşya: resim, büyük sayı, ad. Bitmişse soluk durur ama basılır: neden olmadığını kart söyler
const es = (x, t) => `<button class="cb-es${x.bitti ? ' bitti' : ''}${x.acik ? ' ac' : ''}" data-act="cb" data-k="${h(x.k)}"${x.bitti ? ' aria-disabled="true"' : ''}${x.acik === undefined ? '' : ` aria-pressed="${!!x.acik}"`} aria-label="${h(x.ad)}${x.say ? ', ' + h(x.say) : ''}${x.bitti ? ', bitti' : ''}">${t ? `<kbd>${t}</kbd>` : ''}${img(x.img)}<b>${h(x.say)}</b><span>${h(x.ad)}</span>${x.uz ? `<i class="cb-uz${x.uk ? ' uzk' : ''}">${h(x.uz)}</i>` : ''}</button>`;
/* Savaşta sıra sendeyken: kalan hakların. t: { ey, bo, vurus, kalan, top, yer: 3D alan açık mı, dug: [{ ad, act, ip, dis }] } */
const pip = (ad, n, ip) => `<span class="cb-pip${n ? '' : ' bos'}" title="${h(ip)}">${Array.from({ length: Math.max(1, n) }, () => '<i></i>').join('')}${ad}</span>`;
const tur = t => `<div class="cb-tur">${t.yer ? `${pip(t.vurus ? `${t.vurus} vuruşun daha var` : 'Eylem', t.ey || (t.vurus ? 1 : 0), 'Vurmak, büyü yapmak, koşmak')}${pip('Bonus eylem', t.bo, 'Öbür elle vurmak, bonus eylemli büyüler ve haklar')}<span class="cb-yur" title="Bu turda kalan yürümen. Haritada mavi yere bas"><i style="width:${t.top ? Math.round(Math.max(0, Math.min(1, t.kalan / t.top)) * 100) : 0}%"></i>${t.kalan} / ${t.top} ft yürüme</span>` : ''}${t.dug.map(d => `<button class="${d.ana ? 'cb-bas' : 'cb-bas ik'}" data-act="${d.act}" title="${h(d.ip)}"${d.dis ? ' disabled' : ''}>${h(d.ad)}</button>`).join('')}</div>`;
const nesne = (n, no) => `<button class="cb-es cb-ns${n.acik ? ' ac' : ''}${n.isik ? ' isik' : ''}" data-act="${n.act}"${n.d ? ` data-k="${n.d}"` : ''}${n.menu ? ` aria-expanded="${!!n.acik}"` : ''} title="${h(n.ip)}">${n.tus ? `<kbd>${n.tus}</kbd>` : no ? `<kbd>${no}</kbd>` : ''}${img(n.img)}${n.say ? `<b>${h(n.say)}</b>` : ''}<span>${h(n.ad)}</span></button>`;

/* Altı yetenek: basınca o yeteneğin zarı; fareyle üstüne gelince ya da klavyeyle içine girince becerileri ve kurtarması açılır */
const IM = '<i class="yt-im" aria-hidden="true"></i>', im = p => (p ? `<span class="yt-ims">${IM.repeat(p)}</span>` : '');
const yet = v => `<div class="cb-zs">${v.ab.map(a => `<div class="cb-yg"><button class="cb-yb" data-act="roll" data-roll="ability" data-k="${a.k}" title="${h(a.en)} (${h(a.tr)}) zarı at">${a.k.toUpperCase()}<b>${a.b}</b></button>
  <div class="cb-yp"><p>${h(a.tr)}</p>${a.bec.map(t => `<button data-act="roll" data-roll="skill" data-k="${t.k}" title="${h(t.tr)}: ${h(t.hint)}"><span lang="en">${im(t.p)}${h(t.en)}</span><b>${t.b}</b></button>`).join('')}
  <button class="kz" data-act="roll" data-roll="save" data-k="${a.k}" title="${h(a.kz.hint)}"><span>${ic('i-kalkan')}${im(a.kz.p)}Kurtarma</span><b>${a.kz.b}</b></button></div></div>`).join('')}${v.sav ? `<button class="cb-hep" data-act="yet-ac" aria-expanded="${v.sek === 'beceri'}" title="Bütün zarların; ne yapmak istediğini yazarsan zarını bulur">Bütün zarlar<kbd>Y</kbd></button>` : ''}</div>`;

const kim = v => {
  const y = Math.round(v.max ? Math.max(0, Math.min(1, v.can / v.max)) * 100 : 0), g = v.max ? Math.min(100 - y, Math.round(v.gec / v.max * 100)) : 0;
  return `<div class="cb-kk">${v.cip.length ? `<div class="cb-cip">${v.cip.map(d => (d.act ? `<button data-act="${d.act}"${d.d ? ` data-k="${d.d}"` : ''} class="${d.cls || ''}" title="${h(d.ip)}">${d.ad}</button>` : `<span class="${d.cls || ''}" title="${h(d.ip)}">${d.ad}</span>`)).join('')}</div>` : ''}
    <button class="cb-ben" data-act="me-sek" data-k="ben" aria-expanded="${v.sek === 'ben'}" title="Can, ölüm zarı, inisiyatif, hız ve dinlenme"><span class="cb-ad">${h(v.ad)}</span><span class="cb-cn"><b>${Math.max(0, v.can)}</b>/ ${v.max} can${v.gec ? `<i title="Geçici can: önce bu gider">+${v.gec}</i>` : ''}<em title="AC, zırh sınıfı: sana vurmak için tutturulması gereken sayı">AC ${v.ac}</em></span>
    <span class="cb-cb" role="meter" aria-label="Can" aria-valuemin="0" aria-valuemax="${v.max}" aria-valuenow="${Math.max(0, v.can)}" data-s="${y > 50 ? 'ok' : y > 25 ? 'mid' : 'low'}"><i class="iz" style="width:${y}%"></i><i class="dol" style="width:${y}%"></i>${g ? `<i class="gec" style="left:${y}%;width:${g}%"></i>` : ''}</span></button></div>`;
};
const resim = v => (v.resim ? `<button class="cb-res" data-act="me-sek" data-k="ben" tabindex="-1" aria-hidden="true">${img(v.resim)}</button>`
  : `<button class="cb-res bos" data-act="portrait" title="Kendi resmini koy">${img(CIZ + 'c-' + (v.sinif || 'sinifsiz') + '.svg')}<span>Resmini koy</span></button>`);

/* Kart. k: { img, ad, alt, p, on (yalnızca açıklama), z: { n, alt, cls } | null, bek, dug: [{ ad, ana }], mik } */
const kart = k => (!k ? '' : `<section class="cb-kart${k.on ? ' on' : ''}"${k.on ? '' : ' aria-live="polite"'}>${img(k.img)}<div class="cb-kb"><h3>${h(k.ad)}${k.alt ? `<small>${h(k.alt)}</small>` : ''}</h3>${k.p ? `<p>${h(k.p)}</p>` : ''}
  ${!k.on && k.dug && k.dug.length ? `<div class="cb-kd">${k.mik ? `<label>Kaç can <input id="cbMik" type="number" min="1" max="${k.mik}" value="${Math.min(5, k.mik)}"></label>` : ''}${k.dug.map((d, i) => `<button class="${d.ana ? 'cb-bas' : 'cb-bas ik'}" data-act="cb-is" data-i="${i}">${h(d.ad)}</button>`).join('')}</div>` : ''}</div>
  ${k.bek ? '<div class="cb-zr bek"><small>Zar yuvarlanıyor</small></div>' : k.z ? `<div class="cb-zr">${k.z.n !== undefined && k.z.n !== '' ? `<b>${h(k.z.n)}</b>` : ''}<small class="${k.z.cls || ''}">${h(k.z.alt)}</small></div>` : ''}${k.on ? '' : `<button class="cb-kx" data-act="cb-kapa" aria-label="Kartı kapat">${ic('i-x')}</button>`}</section>`);

const pan = (id, ad, ek, ic_) => `<section class="cb-pan cb-${id}" aria-label="${h(ad)}"><header><h2>${h(ad)}</h2>${ek ? `<p>${ek}</p>` : ''}<button class="cb-px" data-act="cb-pkapa">Kapat <kbd>Esc</kbd></button></header>${ic_}</section>`;
/* Büyü kitabı. v: { ust: 'ZD 13…' html, grup: [{ s, kalan, top, l: [{ k, i, img, ad, y, bilgi, bitti, sec, yuva: [2, 3] }] }], not } */
const buyuler = v => pan('buyu', 'Büyülerim', v.ust, `<div class="cb-kt" style="--n:${Math.min(3, Math.max(1, v.grup.length))}">${v.grup.map(g => `<div class="cb-grp"><h3>${g.s ? g.s + '. seviye' : 'Sınırsız'}${g.top ? `<button class="cb-mum" data-act="cb-yuva" data-i="${g.s - 1}" title="Mumları elle düzelt: bir tane söndür, hepsi sönükse yeniden yak">${alev(g.kalan, g.top)}</button>` : ''}</h3>${g.l.map(b => `<div class="cb-bs${b.bitti ? ' bitti' : ''}"><button class="y" data-act="cb" data-k="${b.k}"${b.bitti ? ' aria-disabled="true"' : ''}>${img(b.img, true)}<span><strong>${h(b.ad)}<i>${h(b.bilgi)}</i></strong><small>${h(b.y)}</small></span></button>${b.yuva.length > 1 ? `<select class="cb-yv" aria-label="${h(b.ad)}: hangi seviyeden" title="Üst seviyeden yaparsan güçlenir">${b.yuva.map(y => `<option value="${y}">${y}. sv</option>`).join('')}</select>` : '<i></i>'}<button class="cb-ig" data-act="cb-igne" data-k="${h(b.ad)}" aria-pressed="${!!b.sec}" title="${b.sec ? 'Çubuktan al' : 'Çubuğa koy'}" aria-label="${h(b.ad)}: ${b.sec ? 'çubuktan al' : 'çubuğa koy'}">${ic('cbIgne')}</button></div>`).join('')}</div>`).join('') || '<p class="cb-yok">Hazır büyün yok. Kâğıdım (K), Büyüler bölümünden "Büyü seç" ile ekle.</p>'}</div>${v.not ? `<p class="cb-pn">${v.not}</p>` : ''}`);

const NAV = [['hr-ac', 'i-harita', 'Harita', 'H', 'Ülke ve şehir haritası'], ['karakter', 'i-kalkan', 'Karakterim', 'C', 'Üstündekiler, çantan ve hakların'], ['kagidim', 'i-scroll', 'Kâğıdım', 'K', 'Puanların, büyülerin ve hikâyen'], ['defter', 'i-book', 'Defter', 'J', 'Şahsi defterin: kilitli, istediğin satırı sen açarsın'], ['fisilda', 'i-mektup', 'Fısılda', 'F', 'DM\'e gizli yaz: başka kimse görmez'], ['duzen', 'i-ayar', 'Ayarlar', 'Esc', 'Ses, görüntü, kayıt, karakterler, ana menü']];
/* v: { ad, can, max, gec, ac, resim, sinif, cip: [{ ad (html), act, d, ip, cls }], sek, sav, ab, satir (html), es: [[…]…], ns, ust, yuva: [{ s, n, m }], fis: bool, fisN, hr: bool (savaşta dar ekranda Harita düğmesi), atla, panel (html), kart } */
function html(v) {
  let t = 0; const no = () => (++t < 10 ? t : 0);
  const sira = v.sav ? v.es.filter(g => g.length).map(g => `<div class="cb-gr">${g.map(x => (x.act ? nesne(x) : es(x, no()))).join('')}</div>`).join('') : `<div class="cb-gr cb-tr"${v.ns.length > 5 ? ` style="--est:${(40.6 / v.ns.length).toFixed(2)}rem"` : ''}>${v.ns.map(n => nesne(n)).join('')}</div>`;
  const n = v.sav ? v.es.reduce((a, g) => a + g.length, 0) : 0;
  return `<div class="cb${v.sav ? ' sav' : ' han'}${v.resim ? '' : ' resimsiz'}"><svg hidden>${ALEV}</svg><div class="cb-golge"></div>${resim(v)}${kim(v)}
    <div class="cb-or"><div class="cb-kartyer" id="cbKart">${kart(v.kart)}</div>${v.ust && v.ust.length ? `<div class="cb-ust">${v.ust.map(x => es(x, no())).join('')}</div>` : v.satir ? `<div class="cb-sr">${v.satir}</div>` : ''}${yet(v)}<div class="cb-sira"${n > 7 ? ` style="--es:${(40.6 / n).toFixed(2)}rem"` : ''}>${sira}</div>${v.sav && v.yuva.length ? `<div class="cb-yuv">${v.yuva.map(y => `<span>${y.s}. seviye ${alev(y.n, y.m)}</span>`).join('')}</div>` : ''}</div>
    <nav class="cb-nav${v.sav && v.hr ? ' alti' : ''}" aria-label="Ekranların">${v.atla ? '<button class="cb-atla" data-act="seviye-atla" title="XP\'n doldu, seviye atlayabilirsin">Seviye atla</button>' : ''}${NAV.filter(x => (x[0] !== 'fisilda' || v.fis) && (x[0] !== 'hr-ac' || (v.sav && v.hr))).map(x => `<button data-act="${x[0]}" title="${h(x[4])}"${x[0] === 'fisilda' ? ' id="cbFis"' : ''}${x[0] === 'duzen' || x[0] === 'hr-ac' ? ` aria-pressed="${!!(x[0] === 'duzen' ? v.ayar : v.hrA)}"` : ''}>${ic(x[1])}<span>${x[2]}</span>${x[0] === 'fisilda' && v.fisN ? `<b class="cb-fn">${v.fisN}</b>` : `<kbd>${x[3]}</kbd>`}</button>`).join('')}</nav>${v.panel || ''}</div>`;
}
kok.CUBUK = { html, tur, es, kart, buyuler, pan, alev, cizim, cizimAd, esya, silahResim, SILAH3, SILAH2 };
if (typeof module !== 'undefined') module.exports = kok.CUBUK;
})(typeof window === 'undefined' ? globalThis : window);
