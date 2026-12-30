/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — DEFTER (2026-12-30): oyuncunun şahsi günlüğü
   Bu dosya oyunu tanımaz: veri işleyen saf işlevler + defterin ekranı. Oyuna bağlayan köprü index.html, BÖLÜM 8f.
   • Her satır kilitli doğar. Görünürlük g: '' yalnızca sahibi, 'dm' DM de okur, 'masa' masadaki herkes okur.
   • DM'e giden paket paylas() ile kurulur: kilitli satır, günün yeri, resmi ve zar sayıları pakete hiç girmez.
   Veri: { v: '' | 'dm' (yeni satır nasıl doğsun), g: [{ n gün, y yer, c resim, z atılan zar, k doğal 20,
           l: [{ id, i simge, m yazı, t: 'sen' | 'on' | '', ts, g }] }] }
   ═══════════════════════════════════════════════════════════════════ */
(() => {
const UZUN = 400, YER = 40, GUN_EN = 200, SATIR_EN = 60, OTO_EN = 40, MASA_EN = 20;
const SIMGE = ['i-pencil', 'i-kapi', 'i-d20', 'i-star', 'i-moon', 'i-canta', 'i-flame', 'i-kalkan', 'e-kese', 'e-kisakilic', 'e-uzunkilic', 'e-sifaci', 'e-sandik'];
const RESIM = { han: 'Kervansaray', zindan: 'Zindan', harita: 'Yol haritası', yuz: 'Bir yüz' };
const GOR = ['', 'dm', 'masa'];
const kes = (v, n) => String(v ?? '').replace(/[\u0000-\u001f\u007f\u200b-\u200f\u2028-\u202e\u2060-\u2069\ufeff]+/g, ' ').replace(/ {2,}/g, ' ').trim().slice(0, n);
const say = (v, en) => Math.min(en, Math.max(0, Math.floor(Number(v)) || 0));
const kimlik = () => { let s = ''; while (s.length < 10) s += Math.random().toString(36).slice(2); return s.slice(0, 10); };

/* ───────── Veri ───────── */
const bos = () => ({ v: '', g: [] });
function temiz(d) {                                                  // kayıttan ya da ağdan gelen defter: yalnızca bilinen alanlar
  const son = bos(), gorulen = new Set(), idler = new Set();
  if (!d || typeof d !== 'object') return son;
  son.v = d.v === 'dm' ? 'dm' : '';
  for (const g of (Array.isArray(d.g) ? d.g : []).slice(-GUN_EN)) {
    if (!g || typeof g !== 'object') continue;
    const n = say(g.n, 99999); if (!n || gorulen.has(n)) continue; gorulen.add(n);
    son.g.push({ n, y: kes(g.y, YER), c: Object.hasOwn(RESIM, g.c) ? g.c : '', z: say(g.z, 99999), k: say(g.k, 9999),
      l: (Array.isArray(g.l) ? g.l : []).slice(-SATIR_EN * 2).filter(s => s && typeof s === 'object').map(s => {
        let id = String(s.id || '').replace(/[^a-z0-9]/g, '').slice(0, 12); if (!id || idler.has(id)) id = kimlik(); idler.add(id);
        return { id, i: SIMGE.includes(s.i) ? s.i : 'i-pencil', m: kes(s.m, UZUN), t: s.t === 'sen' || s.t === 'on' ? s.t : '', ts: say(s.ts, 9e15), g: GOR.includes(s.g) ? s.g : '' };
      }).filter(s => s.m) });
  }
  son.g.sort((a, b) => a.n - b.n);
  return son;
}
// DM'e gidecek kopya: yalnızca açık satırlar. Hiç açık satır yoksa boş defter
function paylas(d) {
  return { v: '', g: ((d && d.g) || []).map(g => ({ n: g.n, l: g.l.filter(s => s.g === 'dm' || s.g === 'masa').map(s => ({ id: s.id, i: s.i, m: s.m, t: s.t, ts: s.ts, g: s.g })) })).filter(g => g.l.length) };
}
const satirlar = d => ((d && d.g) || []).flatMap(g => g.l), bul = (d, id) => satirlar(d).find(s => s.id === id);
const sayim = d => { const l = satirlar(d); return { hepsi: l.length, dm: l.filter(s => s.g === 'dm').length, masa: l.filter(s => s.g === 'masa').length }; };
const RES_EKLE = '<svg class="df-re" viewBox="0 0 48 40" aria-hidden="true"><path d="M28 5H7q-3 0-3 3v24q0 3 3 3h31q3 0 3-3V19"/><path d="m5 31 10-11 8 8 6-6 11 11"/><circle cx="14" cy="13" r="2.6"/><path d="M39 3v11M33.5 8.5h11"/></svg>';   // resimsiz sayfada resmin yeri: aynı boyda kalır, yazı kaymaz
function gun(d, n) {                                                 // n. günün sayfası; yoksa açılır (yer ve resim önceki günden sürer)
  let g = d.g.find(x => x.n === n); if (g) return g;
  const o = d.g.filter(x => x.n < n).pop();
  g = { n, y: o ? o.y : '', c: o ? o.c : 'han', z: 0, k: 0, l: [] }; d.g.push(g); d.g.sort((a, b) => a.n - b.n);
  if (d.g.length > GUN_EN) d.g.shift();
  return g;
}
function ekle(d, n, i, m, t) {
  const g = gun(d, n); m = kes(m, UZUN); if (!m) return null;
  const s = { id: kimlik(), i: SIMGE.includes(i) ? i : 'i-pencil', m, t: t || '', ts: Date.now(), g: d.v === 'dm' ? 'dm' : '' };
  g.l.push(s); return s;
}
const yaz = (d, n, m) => gun(d, n).l.length >= SATIR_EN * 2 ? null : ekle(d, n, 'i-pencil', m, 'sen');
// Oyunun kendisi yazar. Aynı cümle aynı gün 3 saat içinde yinelenmez (sayfa yenilenince savaş yeniden başlamış sayılmasın); hep: yinelense de yaz
function oto(d, n, i, m, o = {}) {
  const g = gun(d, n), s = kes(m, UZUN);
  if (g.l.filter(x => x.t !== 'sen').length >= OTO_EN) return null;
  if (!o.hep && g.l.some(x => x.m === s && Date.now() - x.ts < 108e5)) return null;
  return ekle(d, n, i, s, o.on ? 'on' : '');
}
function gorunur(d, id, g) {                                         // bir satırın kilidi; masaya en çok MASA_EN satır
  const s = bul(d, id); if (!s || !GOR.includes(g)) return false;
  if (g === 'masa' && s.g !== 'masa' && sayim(d).masa >= MASA_EN) return false;
  s.g = g; return true;
}
function hepsi(d, g) { d.v = g === 'dm' ? 'dm' : ''; satirlar(d).forEach(s => { if (g !== 'dm') s.g = ''; else if (!s.g) s.g = 'dm'; }); }   // DM'e açınca masaya açık olanlar öyle kalır
const sil = (d, id) => d.g.some(g => { const i = g.l.findIndex(s => s.id === id); if (i < 0) return false; g.l.splice(i, 1); return true; });
const duzelt = (d, id, m) => { const s = bul(d, id); m = kes(m, UZUN); if (!s || s.t !== 'sen' || !m) return false; s.m = m; return true; };

/* Ortak notlar panosu (DM'de): oyuncunun 'masa' satırları panoda bir not olur, kilitleyince kalkar.
   Yalnızca o oyuncunun (kim.pid) defterinden gelmiş notlara dokunur. silinen: DM'in panodan kaldırdıkları. true: pano değişti */
function panoya(notlar, silinen, kim, d, tut) {
  const on = kim.pid + ':', acik = new Map(satirlar(d).filter(s => s.g === 'masa').slice(-MASA_EN).map(s => [on + s.id, s]));
  let degisti = false;
  Object.keys(silinen).forEach(k => { if (k.startsWith(on) && !acik.has(k)) delete silinen[k]; });   // kilitlendi: yeniden açarsa yine gelir
  for (let i = notlar.length - 1; i >= 0; i--) { const n = notlar[i]; if (!n.def || !n.def.startsWith(on)) continue;
    const s = acik.get(n.def); if (!s) { notlar.splice(i, 1); degisti = true; continue; }
    acik.delete(n.def);
    if (n.m !== s.m || n.ad !== kim.ad || n.kim !== kim.seat) { n.m = s.m; n.ad = kim.ad; n.kim = kim.seat; degisti = true; } }
  acik.forEach((s, k) => { if (silinen[k] || notlar.length >= tut) return; notlar.push({ id: kimlik(), kim: kim.seat, ad: kim.ad, m: s.m, ts: Date.now(), ipucu: false, def: k }); degisti = true; });
  return degisti;
}

/* ───────── Ekran ─────────
   ac(kök, a): a = { defter() veri, gun() bugün, ad kimin defteri, oku (DM: yalnızca okur), masada() DM var mı, degisti(kilit) kaydet, kapandi(),
                  gomulu: karakter ekranının (ekran.js) sekmesi olarak açıldı: perde, başlık, kapatma ve odak ekranındır } */
const S = { kok: null, a: null, n: 0, sec: '', duz: '', cev: false, yeni: '', donus: null };
const h = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), ic = k => `<svg class="ic" aria-hidden="true"><use href="#${k}"/></svg>`;
const KIL = { '': ['i-kilit', 'Yalnızca ben'], dm: ['i-eye', 'DM görür'], masa: ['i-users', 'Masa görür'] };
const gunler = () => { const l = S.a.defter().g.map(g => g.n); if (!S.a.oku && !l.includes(S.a.gun())) l.push(S.a.gun()); return l.sort((a, b) => a - b); };
function satir(s) {
  const acik = S.sec === s.id, oku = S.a.oku, k = KIL[s.g];
  if (S.duz === s.id) return `<li class="sen duz"><form data-df="duzelt">${ic(s.i)}<textarea rows="1" maxlength="${UZUN}" aria-label="Satırı düzelt">${h(s.m)}</textarea><button>Tamam</button></form></li>`;
  return `<li class="${s.t}${S.yeni === s.id ? ' yn' : ''}${acik ? ' acik' : ''}">${ic(s.i)}<span>${h(s.m)}</span>${oku ? (s.g === 'masa' ? '<em>masaya açık</em>' : '')
    : `<button class="df-kil${s.g ? ' ver' : ''}" data-df="sec" data-id="${s.id}" aria-expanded="${acik}" title="${k[1]}. Değiştirmek için bas" aria-label="Bu satır: ${k[1]}. Değiştir">${ic(k[0])}${s.g ? `<b>${s.g === 'dm' ? 'DM' : 'Masa'}</b>` : ''}</button>`}
    ${acik && !oku ? `<div class="df-sec" role="group" aria-label="Bu satırı kim görsün?">${GOR.map(g => `<button data-df="kil" data-g="${g}" aria-pressed="${s.g === g}">${ic(KIL[g][0])}${KIL[g][1]}</button>`).join('')}<i></i>${s.t === 'sen' ? '<button data-df="duz">Düzelt</button>' : ''}<button data-df="sil">Sil</button></div>` : ''}</li>`;
}
function altYazi(d) {
  const s = sayim(d), t = s.dm + s.masa, masasiz = S.a.masada() ? '' : ' Bir masaya oturunca geçerli olur.';
  if (!t && !d.v) return `<p>${ic('i-kilit')}<span>Defterin kilitli. Yalnızca sen okursun.</span></p><button data-df="hepsi" data-g="dm">Hepsini DM'e aç</button>`;
  const y = d.v ? `DM defterini okuyabilir${s.masa ? `, ${s.masa} satır masada` : ''}. Yeni yazdıkların da açık olur.` : [s.dm ? `${s.dm} satırı DM` : '', s.masa ? `${s.masa} satırı bütün masa` : ''].filter(Boolean).join(', ') + ' görür. Gerisi kilitli.';
  return `<p class="ver">${ic('i-eye')}<span>${y}${masasiz}</span></p><button data-df="hepsi" data-g="">Hepsini kilitle</button>`;
}
function ayrac(l) {                                                  // deri ayraçlar: en çok 7 gün, gerisine oklarla
  const i = l.indexOf(S.n), bas = Math.max(0, Math.min(i - 3, l.length - 7)), p = l.slice(bas, bas + 7), ok = (n, y, ad) => n === undefined ? '' : `<button class="ok" data-df="gun" data-n="${n}" aria-label="${ad}" title="${ad}">${y}</button>`;
  return ok(bas > 0 ? l[bas - 1] : undefined, '…', 'Daha eski günler') + p.map(n => `<button data-df="gun" data-n="${n}" aria-pressed="${n === S.n}" aria-label="${n}. gün">${n}</button>`).join('') + ok(l[bas + 7], '…', 'Daha yeni günler');
}
function ciz() {
  if (!S.a) return;
  const k = S.kok, d = S.a.defter(), oku = S.a.oku, l = gunler();
  if (!l.includes(S.n)) S.n = l[l.length - 1] || 0;
  const g = d.g.find(x => x.n === S.n) || { n: S.n, y: '', c: S.n === 1 ? 'han' : '', z: 0, k: 0, l: [] };
  if (!bul(d, S.sec)) S.sec = ''; if (!bul(d, S.duz)) S.duz = '';
  const ol0 = k.querySelector('ol'), kay = ol0 ? ol0.scrollTop : 0, o = document.activeElement, od = o && k.contains(o) ? (o.name === 'yaz' || o.name === 'yer' ? { ad: o.name, v: o.value, b: o.selectionStart, s: o.selectionEnd } : { q: ['df', 'id', 'g', 'n'].filter(x => o.dataset[x] !== undefined).map(x => `[data-${x}="${o.dataset[x]}"]`).join('') }) : null;
  const yarim = k.querySelector('[name=yaz]') ? k.querySelector('[name=yaz]').value : '';
  k.innerHTML = `${S.a.gomulu ? `<section class="df gomulu" aria-label="${h(S.a.ad)}">` : `<div class="df-perde${S.ilk ? ' ilk' : ''}" data-df="kapa"></div><section class="df${S.ilk ? ' ilk' : ''}" role="dialog" aria-modal="true" aria-label="${h(S.a.ad)}">
    <header><h1>${h(S.a.ad)}</h1><button class="df-kapa" data-df="kapa" aria-label="Defteri kapat" title="Kapat (Esc)">${ic('i-x')}</button></header>`}
    <div class="df-kitap"><i class="df-kagit"></i><div class="df-yazi">${S.n ? `<h2>${S.n}. gün ${oku ? '' : `<input name="yer" maxlength="${YER}" value="${h(g.y)}" placeholder="neredesin?" aria-label="Bugün neredesin" autocomplete="off">`}</h2>
      ${oku ? '' : `<button class="df-res${g.c ? '' : ' yok'}" data-df="resim" title="${g.c ? 'Resmi değiştir' : 'Resim ekle'}" aria-label="${g.c ? `Sayfanın resmi: ${RESIM[g.c]}. Değiştir` : 'Sayfaya resim ekle'}">${g.c ? `<img src="masa/defter/e-${g.c}.webp" alt="" width="560" height="250">` : RES_EKLE}</button>`}
      <ol tabindex="0" aria-label="${S.n}. günün satırları">${g.l.map(satir).join('') || `<li class="bos">Bu sayfa boş. ${S.n === S.a.gun() ? 'Yolda olanlar kendiliğinden yazılır, sen de aşağıya yazabilirsin.' : ''}</li>`}</ol>
      ${oku || !g.z ? '' : `<p class="df-ozet">${g.z} zar attım${g.k ? `, ${g.k} doğal 20` : ''}.</p>`}
      ${oku ? '' : `<form data-df="yaz"><textarea name="yaz" rows="1" maxlength="${UZUN}" placeholder="Bugünü sen de yaz" aria-label="Deftere yaz" autocomplete="off"></textarea><button>Yaz</button></form>`}` : '<p class="bos">Açık satır kalmadı. Oyuncu defterini kilitledi.</p>'}</div>
      ${S.cev ? '<div class="df-cev"></div>' : ''}<nav class="df-ayrac" aria-label="Günler">${ayrac(l)}</nav></div>
    <footer class="df-alt">${oku ? `<p>${ic('i-eye')}<span>Yalnızca oyuncunun sana açtığı satırlar. Kilitleyince buradan kalkar.</span></p>` : altYazi(d)}</footer></section>`;
  S.cev = S.ilk = false; S.yeni = '';
  const ol = k.querySelector('ol'); if (ol) ol.scrollTop = kay;
  const y = k.querySelector('[name=yaz]'); if (y) y.value = yarim;
  if (S.duz) { const t = k.querySelector('.duz textarea'); t.focus(); t.setSelectionRange(t.value.length, t.value.length); }
  else if (od && od.ad) { const e = k.querySelector(`[name=${od.ad}]`); if (e) { e.value = od.v; e.focus(); e.setSelectionRange(od.b, od.s); } }
  else if (od) (od.q && k.querySelector(od.q) || k.querySelector('.df-kapa') || k.querySelector('ol') || k.querySelector('button')).focus({ preventScroll: true });
}
function kaydet(kilit) { S.a.degisti(!!kilit); ciz(); }              // kilit: bir satır görünmez oldu, DM'e hemen bildirilsin
const sona = () => { const o = S.kok.querySelector('ol'); if (o) o.scrollTop = o.scrollHeight; };
function git(n) { if (n === S.n) return; S.n = n; S.sec = S.duz = ''; S.cev = true; ciz(); const o = S.kok.querySelector('ol'); if (o) o.scrollTop = 0; }
const IS = {
  kapa: () => kapat(),
  gun: b => git(+b.dataset.n),
  sec: b => { S.sec = S.sec === b.dataset.id ? '' : b.dataset.id; S.duz = ''; ciz(); const a = S.kok.querySelector('li.acik'); if (a) a.scrollIntoView({ block: 'nearest' }); },
  kil: b => { const once = S.sec; if (!gorunur(S.a.defter(), once, b.dataset.g)) { if (S.a.uyar) S.a.uyar(`Masaya en çok ${MASA_EN} satır açabilirsin`, 'Yeni birini açmadan önce eskilerden birini kilitle.'); return; } S.sec = ''; kaydet(b.dataset.g !== 'masa'); const g = S.kok.querySelector(`[data-df=sec][data-id="${once}"]`); if (g) g.focus(); },
  hepsi: b => { hepsi(S.a.defter(), b.dataset.g); S.sec = ''; kaydet(!b.dataset.g); const y = S.kok.querySelector('[data-df=hepsi]'); if (y) y.focus(); },
  duz: () => { S.duz = S.sec; S.sec = ''; ciz(); },
  sil: () => { const d = S.a.defter(), id = S.sec, g = d.g.find(x => x.l.some(s => s.id === id)); if (!g) return; const i = g.l.findIndex(s => s.id === id), s = g.l[i]; sil(d, id); S.sec = ''; kaydet(s.g); S.kok.querySelector('ol').focus(); if (S.a.uyar) S.a.uyar('Satır silindi', s.m.slice(0, 60), () => { if (d.v !== 'dm') s.g = ''; g.l.splice(i, 0, s); S.a && S.a.defter() === d ? kaydet() : S.son && S.son(); }); },
  resim: () => { const g = gun(S.a.defter(), S.n), l = [...Object.keys(RESIM), '']; g.c = l[(l.indexOf(g.c) + 1) % l.length]; kaydet(); },
};
function tikla(e) { const b = e.target.closest('[data-df]'); if (b && b.tagName !== 'FORM' && IS[b.dataset.df]) IS[b.dataset.df](b); }
function gonder(e) {
  e.preventDefault(); const f = e.target, t = f.querySelector('textarea'), d = S.a.defter();
  if (f.dataset.df === 'duzelt') { const id = S.duz; duzelt(d, id, t.value); S.duz = ''; kaydet(); const b = S.kok.querySelector(`[data-df=sec][data-id="${id}"]`); if (b) b.focus(); return; }
  const s = yaz(d, S.n, t.value); if (!s) { if (kes(t.value, 1) && S.a.uyar) S.a.uyar('Bu sayfa doldu', 'Eski satırlardan silebilirsin.'); return; }
  t.value = ''; S.yeni = s.id; kaydet(); sona(); S.kok.querySelector('[name=yaz]').focus();
}
function tus(e) {
  if (e.key === 'Escape') { if (S.a.gomulu && !S.duz && !S.sec) return; e.preventDefault(); e.stopPropagation(); if (S.duz || S.sec) { const id = S.duz || S.sec; S.duz = S.sec = ''; ciz(); const b = S.kok.querySelector(`[data-df=sec][data-id="${id}"]`); if (b) b.focus(); } else kapat(); }
  else if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && e.target.tagName === 'TEXTAREA') { e.preventDefault(); e.target.form.requestSubmit(); }
  else if (e.key === 'Enter' && e.target.name === 'yer') { e.preventDefault(); e.target.blur(); }
  else if (e.key === 'Tab' && !S.a.gomulu) {                                        // odak defterde kalsın
    const l = [...S.kok.querySelectorAll('button,input,textarea,[tabindex]')].filter(x => x.offsetParent), i = l.indexOf(document.activeElement);
    if (e.shiftKey ? i <= 0 : i === l.length - 1) { e.preventDefault(); l[e.shiftKey ? l.length - 1 : 0].focus(); }
  }
}
function degis(e) { if (e.target.name === 'yer') { gun(S.a.defter(), S.n).y = kes(e.target.value, YER); S.a.degisti(); } }
function ac(kok, a) {
  if (S.a) kapat();
  S.kok = kok; S.a = a; S.sec = S.duz = ''; S.ilk = true; S.donus = document.activeElement; S.son = a.degisti;
  const l = gunler(); S.n = l[l.length - 1] || 0;
  if (!kok.dataset.hazir) { kok.dataset.hazir = '1'; kok.addEventListener('click', tikla); kok.addEventListener('submit', gonder); kok.addEventListener('keydown', tus); kok.addEventListener('input', degis);
    kok.addEventListener('animationend', e => { if (e.target.classList.contains('df-cev')) e.target.remove(); }); }
  kok.hidden = false; ciz(); sona(); if (!a.gomulu) kok.querySelector('.df-kapa').focus({ preventScroll: true });
}
function kapat() {
  if (!S.a) return; const a = S.a, o = S.donus;
  S.a = null; S.kok.hidden = true; S.kok.innerHTML = ''; if (a.kapandi) a.kapandi(); if (!a.gomulu && o && o.isConnected) o.focus({ preventScroll: true });
}
window.DEFTER = { bos, temiz, paylas, sayim, bul, gun, yaz, oto, gorunur, hepsi, sil, duzelt, panoya, kes, ac, kapat, ciz, acik: () => !!S.a, SIMGE, RESIM: Object.keys(RESIM) };
})();
