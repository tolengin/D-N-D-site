/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — KARAKTER EKRANI (2026-12-30): solda 3D karakter ve üstündekiler, sağda Çanta, Haklar, Defter
   Oyunu tanımaz: sayıları index.html'deki köprü (BÖLÜM 8f, karVeri) hazır verir; defter defter.js'ten, 3D karakter govde.js'ten, Kâğıdım (bütün ekranı kaplayan açık defter, sekme 'kagit') kagit.js'ten.
     KARAKTER.ac(kök, a, sekme): a = { veri(), detay(i), raf() → rafın eşyaları (raf.js); is(ad, ...): al(katalogdaki ad), kendi(ad, lb), geri(), el, giy, tak(i, yer), cikar(i, yer), lv(iş, [değerler]), olustur, ad(yazı), gecmis(ad), puan(k, n), encan(n); defter() → DEFTER.ac'ın ayarı, uc() → { T, ac(ad) } sözü, kalite(), azalt(), kapandi() }
   Seviye atlama (sekme 'seviye') seviye.js'te çizilir; açıkken veri() seviyeden sonraki hâli verir, artan sayılar mum rengindedir (v.fark).
   Geniş ekranda karakter ve sekme yan yana; dar ekranda (dar()) karakterin kendisi de bir sekmedir.
   Eşya çantadan ya da yuvadan sürüklenip karakterin eline, yuvaya ya da çantaya bırakılır (dokunmatikte yana çekerek; yukarı aşağı çekmek listeyi kaydırır); düğmelerle de olur.
   data-act taşıyan düğmeleri sitenin kendi tıklama dağıtıcısı çalıştırır (hak kullanmak, zar atmak); data-ke olanlar buradadır.
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
/* ───────── Eldekiler → 3D model (saf; denemesi araclar/test/karakter_test.js) ─────────
   masa/savas/silahlar.glb'de 17 eşya var: katalogdaki her silah en benzeriyle görünür. Olmayanlar (sapan, kamçı, üfleç, tüfek, tabanca) çizilmez. */
const MODEL = {
  kilic: ['Longsword', 'Shortsword', 'Rapier', 'Scimitar'], buyuk_kilic: ['Greatsword'], balta: ['Handaxe', 'Battleaxe', 'Greataxe'], hancer: ['Dagger', 'Sickle', 'Dart'],
  topuz: ['Club', 'Light Hammer', 'Mace', 'Flail', 'Maul', 'Morningstar', 'Warhammer', 'War Pick'], mizrak: ['Javelin', 'Spear', 'Glaive', 'Halberd', 'Lance', 'Pike', 'Trident'],
  sopa: ['Greatclub', 'Quarterstaff'], arbalet: ['Light Crossbow', 'Heavy Crossbow', 'Hand Crossbow'], yay: ['Shortbow', 'Longbow'],
};
const SIL = Object.fromEntries(Object.entries(MODEL).flatMap(([m, l]) => l.map(k => [k, m])));
const KENDI = { paladin: { kilic: 'kilic_kutsal' }, wizard: { sopa: 'asa_kristal' }, druid: { sopa: 'asa_dal' } };   // sınıfın kendi eşyası
const UZUN = new Set(['sopa', 'mizrak', 'asa_kristal', 'asa_dal']);
// sag, sol: katalogdaki silahın adı ya da ''. iki: sağdakini iki elle tutuyor. kalkan: sol kolunda kalkan
function tutus(sinif, { sag = '', sol = '', iki = false, kalkan = false } = {}) {
  const c = String(sinif || '').replace(/_k$/, ''), mo = k => { const m = SIL[k]; return m && ((KENDI[c] || {})[m] || m); }, R = mo(sag), L = mo(sol), K = c === 'paladin' ? 'kalkan_uzun' : 'kalkan_yuvarlak';
  if (R === 'yay' || L === 'yay') return { durus: 'yay', sol: 'yay' };
  if (L) return { durus: R ? 'hancer' : 'tekel', sag: R, sol: L };
  if (kalkan) return { durus: 'tekel', sag: R, sol: K };
  if (R && iki && R !== 'arbalet') return { durus: UZUN.has(R) ? 'sopa' : 'iki', sag: R };
  if (R) return { durus: UZUN.has(R) ? 'asa' : 'tekel', sag: R };
  return { durus: ['wizard', 'warlock', 'sorcerer'].includes(c) ? 'buyucu' : 'silahsiz' };
}

/* ───────── Ekran ───────── */
const S = { kok: null, a: null, sek: '', sec: -1, ara: '', tur: '', g3: null, model: '', durum: '', sondu: '', donus: null, no: 0, dar: null, v: null, sur: null, tikYok: false, ip: '', zar: '', zar0: '', syf: 'a', bol: 'puan', duz: '', odak: '', raf: false, rafTur: 'yol', rafAra: '', rafYaz: false, rafIp: '', son: null, yeni: -1, liste: null };
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), ic = k => `<svg class="ic" aria-hidden="true"><use href="#${k}"/></svg>`, $ = q => S.kok.querySelector(q);
const SEK = { ben: 'Karakter', canta: 'Çanta', hak: 'Haklar', defter: 'Defter', kagit: 'Kâğıdım', seviye: 'Seviye' }, SEKMESIZ = ['kagit', 'seviye'];   // seviye: "Seviye atla"ya basınca sağ yanı kaplar (seviye.js)
const YUVA = { sol: [['kask', 'Kask'], ['kolye', 'Kolye'], ['gogus', 'Zırh'], ['sag', 'Sağ el'], ['eldiven', 'Eldiven']], sag: [['pelerin', 'Pelerin'], ['sol', 'Sol el'], ['yuzuk', 'Yüzük'], ['cizme', 'Çizme']] };
const KALKAN = '<svg viewBox="0 0 88 100" aria-hidden="true"><path d="M44 4 82 17v31c0 24-15 39-38 48C21 87 6 72 6 48V17z"/></svg>';
const ALEV = '<svg viewBox="0 0 24 44" aria-hidden="true"><circle class="hl" cx="12" cy="9" r="11"/><path class="gv" d="M6 19q6-3 12 0v21H6z"/><path class="fi" d="M12 18v-4"/><path class="al" d="M12 1q5 7 3.4 10.6a3.6 3.6 0 0 1-6.8 0Q7 8 12 1z"/><path class="dm" d="M12 13q-4-4 0-7t0-6"/></svg>';
// Yanan ve sönen mumlar: basınca harcanır ya da geri gelir. yap(i, yanan) düğmenin data- alanları
const mumlar = (ad, max, kalan, yap) => `<div class="ke-mum" role="group" aria-label="${h(ad)}: ${max} haktan ${kalan} tanesi duruyor">${Array.from({ length: max }, (_, i) => { const y = i < kalan; return `<button class="${y ? '' : 'bit'}${S.sondu === ad && i === kalan ? ' son1' : ''}" ${yap(i, y)} title="${y ? 'Harca' : 'Geri al'}" aria-label="${h(ad)}: ${y ? 'harca' : 'geri al'}">${ALEV}</button>`; }).join('')}</div>`;

// Değişmeyen parçaya dokunulmaz; değişende odak ve kaydırma yeri korunur
function koy(q, html) {
  const el = $(q); if (!el || el._h === html) return;
  const o = document.activeElement, ici = o && el.contains(o) && o !== el, ad = ici ? ['ke', 'act', 'roll', 'f', 'k', 'i', 'v', 'd', 'n', 'yer', 'kd', 'yol'].filter(x => o.dataset[x] !== undefined).map(x => `[data-${x}="${o.dataset[x]}"]`).join('') || (o.classList[0] ? '.' + o.classList[0] : '') : '', deg = ici && o.tagName === 'INPUT' ? o.value : null, kay = el.scrollTop;
  el._h = html; el.innerHTML = html; el.scrollTop = kay;
  if (!ici) return;
  const y = (ad && el.querySelector(ad)) || el.querySelector('button:not([disabled])') || (S.sek === 'kagit' ? $('.kg') : $('[role=tab][aria-selected=true]'));
  if (!y) return;
  if (deg !== null && y.tagName === 'INPUT') y.value = deg;
  y.focus({ preventScroll: true });
}
function kimCiz(v) {
  const p = v.max ? Math.max(0, Math.min(100, v.can / v.max * 100)) : 0;
  const f = v.fark, on = x => (x !== '' && x !== undefined ? ` class="art" title="önce ${x}"` : '');
  koy('.ke-kim', `<h1>${h(v.ad)}</h1><p>${h(v.alt)}</p>${v.hazir ? `<button class="atla" data-ke="atla">${ic('i-star')}Seviye atla</button>` : ''}<div class="ke-hal"><div class="ke-can"><b${on(f.max)}>${v.can}</b><span${on(f.max)}>/ ${v.max} can${v.gecici ? ` <em>+${v.gecici} geçici</em>` : ''}</span></div>
    <div class="ke-ac" role="img" title="${h(v.acNot)}" aria-label="Zırh sınıfı ${v.ac}. ${h(v.acNot)}">${KALKAN}<div><b${on(f.ac)}>${v.ac}</b><small>AC</small></div></div><div class="ke-cub"><i style="width:${p}%" class="${p > 50 ? '' : p > 25 ? 'orta' : 'az'}"></i></div></div>`);
}
const yuva = (v, [k, ad]) => {
  const y = v.yuva[k];
  if (!y) return `<div class="ke-yv bos" data-yer="${k}"><span>${ad}<small>boş</small></span></div>`;
  if (y.bos) return `<div class="ke-yv bos ${y.b ? 'zs' : 'el'}" data-yer="${k}"><span>${ad}<small>${h(y.bos)}</small></span>${y.b ? `<span class="deg">${h(y.b)}<small>${h(y.a)}</small></span>` : ''}</div>`;
  return `<button class="ke-yv dolu${y.i >= 0 && S.sec === y.i && S.sek === 'canta' ? ' sec' : ''}" data-ke="esya" data-i="${y.i}" data-yer="${k}">${ic(y.ic)}<span><small>${ad}</small><strong>${h(y.ad)}</strong></span>${y.b ? `<span class="deg${v.fark[k] === true ? ' art' : ''}">${h(y.b)}<small>${h(y.a)}</small></span>` : ''}</button>`;
};
function solCiz(v) {
  kimCiz(v);
  koy('.ke-yuva.sol', YUVA.sol.map(y => yuva(v, y)).join('')); koy('.ke-yuva.sag', YUVA.sag.map(y => yuva(v, y)).join(''));
  $('.ke-alti').classList.toggle('puan', !!v.lv);
  koy('.ke-alti', v.lv ? kok.SEVIYE.puanlar(v) : v.ab.map(a => `<button data-act="roll" data-roll="ability" data-k="${a.k}" title="${h(a.en)} (${h(a.tr)}) zarı at" aria-label="${h(a.tr)} ${a.m}, zar at"><small>${h(a.ad)}</small><b>${a.m}</b><small>${a.s}</small></button>`).join(''));
  koy('.ke-son', v.son.length ? `<h2>Masada</h2>${v.son.map((s, i) => `<p${i === v.son.length - 1 ? ' class="son"' : ''}><b>${h(s.kim)}</b> ${h(s.ne)} <strong>${h(s.top)}</strong></p>`).join('')}` : '');
}
/* Çanta */
const rafL = () => (S.liste = S.liste || S.a.raf()), kendiAd = () => S.ara.trim().replace(/\s+/g, ' ');
function cantaCiz(v) {
  const R = kok.RAF, l = v.canta, a = S.ara.trim(), turler = [['', 'Hepsi'], ...R.TUR.filter(([k]) => l.some(e => e.tur === k))]; if (!turler.some(([k]) => k === S.tur)) S.tur = '';
  const gor = l.filter(e => (!S.tur || e.tur === S.tur) && (!a || R.uyar(e.s, a)));
  if (!l.some(e => e.i === S.sec)) S.sec = l.length ? (l.find(e => e.ust) || l[0]).i : -1;
  koy('.ke-canta .ke-suz', `${R.suzgec(turler, S.tur, 'tur')}<span${v.agir ? ' class="cok"' : ''}>Yük ${h(v.yuk)}</span>`);
  // Çantada arayınca altta eklenebilecekler de çıkar; raf açıkken onun kendi araması var
  const yeni = a && !S.raf ? R.bul(rafL(), a).slice(0, 30) : null, satirlar = gor.map(e => `<li><button data-ke="esya" data-i="${e.i}" aria-pressed="${S.sec === e.i}">${R.resim(e)}<span>${h(e.ad)}<small>${h(e.deg || (e.tr !== e.ad ? e.tr : ''))}</small></span><em>${h(e.ust)}</em><span class="n">${e.n !== 1 ? '×' + e.n : ''}</span></button></li>`).join('') || `<li class="yok">${l.length ? 'Bu adla bir eşyan yok.' : 'Çantan boş. "Eşya ekle"ye basınca raf açılır.'}</li>`;
  koy('.ke-ls', !yeni ? satirlar : `<li><h3>Çantanda</h3></li>${satirlar}<li><h3>Ekleyebileceklerin</h3></li>${yeni.map(R.satir).join('')}${yeni.some(e => R.sade(e.k) === R.sade(a) || R.sade(e.t) === R.sade(a)) ? '' : `<li><button class="kendi" data-ke="kendi">${ic('i-plus')}<span>${h(kendiAd())}<small>kendi eşyan olarak</small></span><em>Ekle</em><span class="n"></span></button></li>`}`);
  rafCiz(v);
  const d = S.sec >= 0 ? S.a.detay(S.sec) : null;
  koy('.ke-dt', !d ? '' : `<h2>${h(d.ad)} ${d.tr ? `<small>${h(d.tr)}</small>` : ''}</h2>${d.kr ? `<p class="kr">${h(d.kr)}</p>` : ''}${d.ek ? `<p class="ek">${h(d.ek)}</p>` : ''}${d.not ? `<p>${h(d.not)}</p>` : ''}
    <div class="ke-dg">${d.el ? d.el.map(x => `<button data-ke="el" data-k="${x.k}"${x.k ? ` aria-pressed="${x.on}"` : ''}>${h(x.ad)}</button>`).join('') : ''}${d.giy ? `<button data-ke="giy" data-k="${d.giy.on ? 0 : 1}">${h(d.giy.ad)}</button>` : ''}
      <span class="ke-adet" data-row data-i="${S.sec}"><button data-act="me-adet" data-d="-1" title="Bir azalt (kullandın, harcadın)" aria-label="${h(d.ad)}: bir azalt"${d.n > 0 ? '' : ' disabled'}>${ic('i-minus')}</button><b>${d.n}</b><button data-act="me-adet" data-d="1" title="Bir artır" aria-label="${h(d.ad)}: bir artır">${ic('i-plus')}</button></span></div>`);
}
/* Eşya rafı (raf.js): açıkken karakterin yerini kaplar */
function rafCiz(v) {
  const R = kok.RAF, r = $('.ke-raf'), ac = S.raf && S.sek === 'canta', n = {}; for (const e of v.canta) if (e.k) n[e.k] = (n[e.k] || 0) + e.n;
  r.hidden = !ac; S.kok.firstElementChild.classList.toggle('raf-acik', ac); $('.ke-ust .ana').hidden = ac; $('.ke-ust .bag').hidden = !ac;
  for (const q of S.kok.querySelectorAll('.ke-snc')) { const y = v.geri ? R.sonuc(S.son) : ''; if (q._h !== y) { q._h = y; q.innerHTML = y; } }
  if (ac) {
    const a = S.rafAra.trim(); koy('.rf-suz', R.suzgec(R.TUR.filter(([k]) => k !== 'ozel'), a ? '' : S.rafTur, 'rafTur')); koy('.rf-izg', R.izgara(a ? R.bul(rafL(), a) : rafL().filter(e => e.g === S.rafTur)));
    koy('.rf-alt p', R.bilgi(S.rafIp && rafL().find(e => e.k === S.rafIp))); $('.rf-yaz').hidden = !S.rafYaz; $('[data-ke=rafYaz]').setAttribute('aria-expanded', S.rafYaz);
  }
  for (const b of S.kok.querySelectorAll('.ke [data-ke=al]')) { const x = n[b.dataset.k] || '', y = b.querySelector('i,.n'); if (y.textContent !== String(x)) y.textContent = x; if (x) b.setAttribute('aria-description', `çantanda ${x} tane`); else b.removeAttribute('aria-description'); }
  if (S.yeni >= 0) { const q = $(`.ke-ls [data-ke=esya][data-i="${S.yeni}"]`); S.yeni = -1; if (q) { q.scrollIntoView({ block: 'nearest' }); q.classList.remove('yeni'); void q.offsetWidth; q.classList.add('yeni'); } }
}
function rafAc(on) {
  if (S.sek !== 'canta') return; S.raf = on; S.rafAra = S.rafIp = ''; S.rafYaz = false; S.son = null; $('.rf-ara').value = ''; if (on) { S.ara = ''; $('.ke-ara').value = ''; }
  if (S.g3) S.g3.calis(!on); ciz(); $(on ? '.rf-ara' : '.ke-ust .ana').focus({ preventScroll: true });
}
function eklendi(s) { if (!s || !S.a) return; S.son = s; S.sec = S.yeni = s.i; S.tur = ''; ciz(); }
/* Haklar */
const DOLAR = { hepsi: 'Kısa dinlenmede hepsi yanar', bir: 'Kısa dinlenmede biri, uzunda hepsi yanar', 0: 'Uzun dinlenmede yanar' };
function hakCiz(v) {
  const hak = x => {
    const cok = x.havuz || x.max > 6, dug = x.k === 'elkoy' ? `<input type="number" class="hk-miktar" min="1" max="${x.kalan}" placeholder="Kaç" aria-label="Kaç can verilecek"><button data-act="hak-kullan" data-k="elkoy"${x.kalan ? '' : ' disabled'}>Can ver</button>`
      : x.surer ? '<button data-act="ofke-bit">Öfkeyi bitir</button>' : x.havuz ? '' : x.kalan ? `<button data-act="hak-kullan" data-k="${x.k}">Kullan</button>` : '';
    return `<li class="ke-hak${cok ? ' cok' : ''}"><div><h2 lang="en">${h(x.en)}</h2><p>${h(x.d || x.tr)}</p><div class="ke-dg">${dug}<small>${DOLAR[x.kisa] || DOLAR[0]}</small></div></div>${cok
      ? `<div class="ke-hvz"><button data-act="hak" data-k="${x.k}" data-d="-1" title="Bir harca" aria-label="${h(x.tr)}: bir harca"${x.kalan ? '' : ' disabled'}>${ic('i-minus')}</button><b>${x.kalan}<small>/ ${x.max}</small></b><button data-act="hak" data-k="${x.k}" data-d="1" title="Bir geri al" aria-label="${h(x.tr)}: bir geri al"${x.kalan < x.max ? '' : ' disabled'}>${ic('i-plus')}</button></div>`
      : mumlar(x.en, x.max, x.kalan, (i, y) => `data-act="hak" data-k="${x.k}" data-v="${y ? i : i + 1}"`)}</li>`; };
  koy('.ke-hk', `${v.hak.map(hak).join('')}${v.yuvalar.length ? `<li class="ke-hak tek"><h2>Büyü yuvaların</h2><div class="ke-by">${v.yuvalar.map(y => `<div><small>${y.sv}. seviye</small>${mumlar(y.sv + '. seviye yuva', y.max, y.kalan, i => `data-act="slot-pip" data-i="${y.sv - 1}" data-n="${i}"`)}</div>`).join('')}</div></li>` : ''}
    ${v.usta.length ? `<li class="ke-hak tek"><h2>Silah ustalığın</h2><div class="ke-us">${v.usta.map(u => `<div>${ic(u.ic)}<span><b>${h(u.ad)}</b><small>${h(u.d)}</small></span></div>`).join('')}</div></li>` : ''}
    ${v.hak.length || v.yuvalar.length ? '' : `<li class="ke-hak tek"><p>${v.sinif ? 'Sınıfının sayılan bir hakkı yok.' : 'Sınıfını kâğıda yazınca hakların burada görünür.'}</p></li>`}
    <li class="ke-hak tek"><div class="ke-dg"><button class="ik" data-act="kisa-dinlen">Kısa dinlenme</button><button class="ik" data-act="longrest">Uzun dinlenme</button><small>DM "dinlenebilirsiniz" deyince</small></div></li>`);
}
function sekmeler() {
  const l = Object.keys(SEK).filter(k => !SEKMESIZ.includes(k) && (k !== 'ben' || S.dar));
  koy('.ke-sk', `<div role="tablist" aria-label="Karakter ekranı">${l.map(k => `<button role="tab" id="keS-${k}" data-ke="sek" data-k="${k}" aria-selected="${S.sek === k}" aria-controls="keGov" tabindex="${S.sek === k || (S.sek === 'seviye' && k === l[0]) ? 0 : -1}">${SEK[k]}</button>`).join('')}</div><button data-ke="kagit" title="Puanların ve yeteneklerin (K)">Kâğıdım</button><button class="kapa" data-ke="kapa" title="Masaya dön (Esc)" aria-label="Karakter ekranını kapat">${ic('i-x')}</button>`);
}
function ciz() {
  if (!S.a) return;
  const v = S.v = S.a.veri(), dar = S.a.dar();
  if (dar !== S.dar) { S.dar = dar; if (!dar && S.sek === 'ben') return sekmeAc('canta'); }
  document.body.classList.toggle('kagidim-acik', S.sek === 'kagit');
  const k = S.kok.firstElementChild; k.className = `ke${dar ? ' dar' : ''} s-${S.sek}${S.ilk ? ' ilk' : ''}${S.sur && S.sur.ac ? ' surk' : ''}`;
  if (S.sek === 'kagit') { S.sondu = ''; return kagitCiz(v.kagit); }
  if (S.sek === 'seviye' && !v.lv) return sekmeAc('canta');              // seviye başka yoldan değişti ya da karakter değişti
  sekmeler(); solCiz(v);
  koy('.ke-atl', dar && v.hazir && ['canta', 'hak'].includes(S.sek) ? `<button class="atla" data-ke="atla">${ic('i-star')}Seviye atla</button>` : '');   // dar ekranda adın yanındaki düğme görünmez
  if (S.sek === 'canta') cantaCiz(v); else if (S.sek === 'hak') hakCiz(v); else if (S.sek === 'seviye') seviyeCiz(v, dar);
  koy('.ke-alt', ['defter', 'ben', 'seviye'].includes(S.sek) ? '' : `<span>${h(v.kese)}</span>${S.sek === 'canta' && !dar && v.canta.some(e => e.yer.length) ? `<span class="ip">${S.raf ? 'Raftan tıkla ya da buraya sürükle' : 'Eşyayı karakterine sürükleyebilirsin'}</span>` : ''}`);
  S.sondu = ''; modelVer(v.model); if (S.g3) S.g3.kirlet(); surIsaret();
}
function seviyeCiz(v, dar) {
  for (const [q, y] of Object.entries(kok.SEVIYE.parca(v, dar))) { const e = $('.ke-lv ' + q); if (q === '.lv-ek') { if (e.innerHTML !== y) e.innerHTML = y; e.classList.toggle('hazir', v.lv.tamam); } else koy('.ke-lv ' + q, y); }
}
function parla() {                                                     // seviye alındı: karakterin arkasında bir kez mum ışığı yükselir
  const e = S.a && $('.ke-isik'); if (!e || (S.a.azalt && S.a.azalt())) return;
  e.animate([{ opacity: 0, transform: 'translateY(18%) scale(.7)' }, { opacity: 1, offset: 0.28 }, { opacity: 0, transform: 'translateY(-6%) scale(1.15)' }], { duration: 1900, easing: 'cubic-bezier(.2,.7,.3,1)' });
}
function sekmeAc(k) {
  if (!S.a || !SEK[k]) return;
  if (S.sek === 'defter' && k !== 'defter' && kok.DEFTER) kok.DEFTER.kapat();
  const yeni = S.sek !== k; S.sek = k; if (k !== 'canta') { S.raf = false; S.son = null; } rafCiz(S.v || { canta: [] }); if (S.sur) surBit(); if (yeni) cevirBit(); if (k === 'kagit' && yeni) { S.ip = ''; S.duz = ''; S.syf = 'a'; } if (S.g3) S.g3.calis(k !== 'kagit'); ciz();
  if (k === 'kagit') return;
  const g = $('#keGov'); if (k === 'seviye') { g.removeAttribute('aria-labelledby'); g.setAttribute('aria-label', 'Seviye atlama'); if (yeni) { $('.lv-govde').scrollTop = 0; $('.lv-bas h1').focus({ preventScroll: true }); } } else g.setAttribute('aria-labelledby', 'keS-' + k);
  if (k === 'defter' && yeni) kok.DEFTER.ac($('.ke-df'), Object.assign(S.a.defter(), { gomulu: true }));
}
/* ───────── Kâğıdım ─────────
   İki sayfa yan yana; küçük ekranda tek sayfa ve üstte iki düğme (css'teki .kg-sk). Alttaki satır: yeni zar atılınca zar, bir şeyin üstüne gelince açıklaması. */
function kagitCiz(v) {
  const ad = $('.kg-ad'), k = $('.kg'); if (!v) return;
  if (document.activeElement !== ad && ad.value !== v.ad) ad.value = v.ad;
  ad.style.setProperty('--ad', kok.KAGIDIM.adBoy(ad.value)); k.dataset.syf = S.syf; for (const b of S.kok.querySelectorAll('.kg-sk [data-k]')) { if (b.dataset.ke === 'sayfa') { if (S.bol === 'puan' && b.dataset.k === S.syf) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); } }
  k.dataset.bol = v.bol;
  for (const e of S.kok.querySelectorAll('.kg-ic .kg-bl')) e.hidden = e.dataset.b !== v.bol;
  for (const b of S.kok.querySelectorAll('.kg [data-ke=bol]')) { const on = b.dataset.k === v.bol; if (on) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }
  ayraclar(v.bol);
  const o = document.activeElement, yazan = o && o.matches('.kg input:not([type=checkbox]),.kg textarea') ? o : null;
  for (const [q, y] of Object.entries(kok.KAGIDIM.parca(v, { duz: S.duz }))) { const e = $(q); if (yazan && e && e.contains(yazan)) continue; const ac = e ? [...e.querySelectorAll('details')].map(d => d.open) : [], eski = e && e._h; koy(q, y); if (e && e._h !== eski) e.querySelectorAll('details').forEach((d, i) => { if (ac[i]) d.open = true; }); }   // yazarken o parçaya dokunulmaz, kutudan çıkınca yenilenir
  kutular();
  if (S.odak) { const l = [...S.kok.querySelectorAll(`.kg [data-list="${S.odak}"][data-i]`)], y = l.sort((a, b) => a.dataset.i - b.dataset.i).pop(), i = y && y.querySelector('[data-f=name]'); S.odak = ''; if (i) { i.focus(); i.scrollIntoView({ block: 'nearest' }); } }
  const z = v.zar ? v.zar.no : ''; if (S.zar === null) S.zar = S.zar0 = z; if (z === S.zar0) v.zar = null;   // açmadan önce atılan zar yazılmaz
  if (z !== S.zar) { S.zar = z; S.ip = ''; $('.kg-ses').textContent = v.zar ? `${v.zar.ne}: ${v.zar.top}` : ''; }
  kagitNot(v);
}
// Ayraçlar: geçilen bölümlerinki sol sayfada, açık olan ve sonrakiler sağda. Açık sayfadan uzaklaştıkça derinde kalır (--d)
const ayracYer = (b, i, acik) => { b.classList.toggle('sol', i < acik); b.style.setProperty('--d', Math.abs(i - acik)); };
function ayraclar(bol) { const acik = kok.KAGIDIM.SIRA.indexOf(bol); S.kok.querySelectorAll('.kg-ay .kg-ayr').forEach((b, i) => ayracYer(b, i, acik)); }
// Açık bölümdeki yazı kutularına karakterin değerleri (yazılmakta olana dokunmaz)
function kutular() {
  for (const e of S.kok.querySelectorAll('.kg-bl:not([hidden]) :is([data-bind],input[data-f],select[data-f],textarea[data-f])')) {
    if (e === document.activeElement && e.type !== 'checkbox' && e.tagName !== 'SELECT') continue;
    const r = e.dataset.f ? e.closest('[data-list]') : null, d = S.a.oku(r ? `${r.dataset.list}.${r.dataset.i}.${e.dataset.f}` : e.dataset.bind);
    if (e.type === 'checkbox') { if (e.checked !== !!d) e.checked = !!d; } else { const y = String(d ?? ''); if (e.value !== y) e.value = y; }
  }
}
/* Sayfa çevirme: eski ve yeni sayfaların kopyaları dönen bir yaprağın iki yüzüne konur, gerçek sayfalar altında hazır bekler.
   Uzak bölüme giderken en çok üç yaprak art arda döner. Küçük ekranda ve "hareketi azalt"ta yaprak yok. */
const TEK_SAYFA = '(max-width:999px),(max-height:599px),(max-aspect-ratio:1/1)';
function kopya(x) {
  const g = $('.kg-sy.' + x), e = g.cloneNode(true); e._kay = [];
  [...g.children].forEach((b, i) => { const y = e.children[i]; if (b.hidden) { y.dataset.sil = 1; return; } e._kay.push([y, b.scrollTop]); b.querySelectorAll(':scope>.kg-li').forEach((q, n) => e._kay.push([y.querySelectorAll(':scope>.kg-li')[n], q.scrollTop])); const s = y.querySelectorAll('select'); b.querySelectorAll('select').forEach((q, n) => { s[n].value = q.value; }); });
  e.querySelectorAll('[data-sil]').forEach(b => b.remove()); e.querySelectorAll('[id]').forEach(b => b.removeAttribute('id'));
  return e;
}
const bosSayfa = x => Object.assign(document.createElement('div'), { className: 'kg-sy ' + x });
function yuz(x, sayfa, sinif) { const e = document.createElement('div'), i = document.createElement('div'); e.className = `kg-yz ${x} ${sinif}`; i.className = 'kg-ym'; i.append(sayfa); e.append(i, document.createElement('i')); return e; }
function cevirBit() { if (!S.cev) return; const c = S.cev; S.cev = null; c.an.forEach(a => a.cancel()); c.e.remove(); c.ucan.forEach(b => b.classList.remove('ucan')); }
function bolAc(k, syf) {
  if (!kok.KAGIDIM.BOL[k]) return; if (syf) S.syf = syf;
  if (S.sek !== 'kagit') { S.bol = k; S.duz = ''; return; }
  if (S.bol === k) return ciz();
  cevirBit();
  const sira = kok.KAGIDIM.SIRA, bu = sira.indexOf(S.bol), su = sira.indexOf(k), fark = su - bu, ileri = fark > 0, tek = kok.matchMedia(TEK_SAYFA).matches, azalt = S.a.azalt && S.a.azalt(), eski = tek || azalt ? null : [kopya('a'), kopya('b')];
  S.bol = k; S.duz = ''; S.ip = kagitIp.son = ''; ciz(); $('.kg-ic').scrollTop = 0; for (const b of S.kok.querySelectorAll('.kg-bl:not([hidden]),.kg-bl:not([hidden])>.kg-li')) b.scrollTop = 0;
  const sec = $(`.kg-sk [data-k="${k}"][data-ke=bol]`) || $('.kg-sk button'); if (tek) sec.scrollIntoView({ block: 'nearest', inline: 'center' });
  if (document.activeElement === document.body) $('.kg').focus({ preventScroll: true });   // odaktaki kutu eski sayfada kaldıysa
  S.a.is('cevir'); if (azalt) return;
  if (tek) { $('.kg-ic').animate([{ opacity: 0, transform: `translateX(${ileri ? 1.4 : -1.4}rem)` }, { opacity: 1, transform: 'none' }], { duration: 240, easing: 'cubic-bezier(.2,.7,.3,1)' }); return; }
  const kat = document.createElement('div'), n = Math.min(3, Math.abs(fark)), yeni = [kopya('a'), kopya('b')], an = [], EGIM = 0.5;
  kat.className = 'kg-cev'; kat.setAttribute('aria-hidden', 'true'); kat.inert = true;
  kat.append(yuz(ileri ? 'a' : 'b', eski[ileri ? 0 : 1], 'sabit'));      // eski sayfa, yaprak üstüne inene kadar yerinde durur
  for (let i = n - 1; i >= 0; i--) {                                     // i = 0 ilk dönen yaprak; en üstte durur
    const y = document.createElement('div'); y.className = 'kg-yap'; y._i = i;
    if (ileri) y.append(yuz('b', i ? bosSayfa('b') : eski[1], 'on'), yuz('a', i === n - 1 ? yeni[0] : bosSayfa('a'), 'ark'));
    else y.append(yuz('b', i === n - 1 ? yeni[1] : bosSayfa('b'), 'on'), yuz('a', i ? bosSayfa('a') : eski[0], 'ark'));
    kat.append(y);
  }
  // Aradaki bölümlerin ayraçları yaprakla birlikte öbür yana geçer: yaprağın ön yüzünde sağdaki, arka yüzünde soldaki hâli durur
  const ucan = [...S.kok.querySelectorAll('.kg-ay .kg-ayr')].slice(Math.min(bu, su), Math.max(bu, su)), yap = [...kat.querySelectorAll('.kg-yap')];
  ucan.forEach((b, j) => {
    const i = Math.min(bu, su) + j, y = yap.find(q => q._i === Math.min(n - 1, ileri ? j : ucan.length - 1 - j));
    for (const acik of [Math.min(bu, su), Math.max(bu, su)]) { const e = b.cloneNode(true); delete e.dataset.ke; e.removeAttribute('aria-current'); e.style.setProperty('--t', `${((8.4 + i * 7.7 - 6.6) / 0.856).toFixed(2)}%`); ayracYer(e, i, acik); if (i === bu) e.setAttribute('aria-current', 'page'); y.append(e); }
    b.classList.add('ucan');
  });
  $('.kg-kitap').append(kat); for (const e of [...eski, ...yeni]) for (const [b, t] of e._kay) b.scrollTop = t;
  for (const y of kat.querySelectorAll('.kg-yap')) {
    const i = y._i, kalk = (n - 1 - i) * EGIM, in_ = i * EGIM, a0 = ileri ? -kalk : -180 + kalk, a1 = ileri ? -180 + in_ : -in_, z = { duration: 720, delay: i * 120, easing: 'cubic-bezier(.45,.08,.3,1)', fill: 'both' };
    an.push(y.animate([{ transform: `rotateY(${a0}deg)` }, { transform: `rotateY(${a1}deg)` }], z));
    y.querySelectorAll('.kg-yz>i').forEach(g => an.push(g.animate([{ opacity: 0 }, { opacity: 0.55, offset: 0.5 }, { opacity: 0 }], z)));
  }
  const c = S.cev = { e: kat, an, ucan }; Promise.all(an.map(a => a.finished)).then(() => { if (S.cev === c) cevirBit(); }).catch(() => {});
}
function kagitNot(v) { koy('.kg-not', kok.KAGIDIM.not(v || S.v.kagit, S.ip)); }
function kagitIp(e) {                                                  // üstüne gelinen ya da odaklanan şeyin açıklaması
  if (S.sek !== 'kagit' || !S.a || !S.v) return; const q = e.target.closest ? e.target.closest('[data-ip]') : null, ip = q ? q.dataset.ip : '';
  if (kagitIp.son === ip) return; kagitIp.son = S.ip = ip; kagitNot();
}
/* ───────── 3D karakter ───────── */
function yaziKoy(y) { const e = $('.ke-yok'); if (e) { e.textContent = y; e.hidden = !y; } }
function cizgiler() {                                                  // yuvadan karakterin eline inen ince çizgi
  if (!S.a || !S.g3) return;
  haleler();
  const o = S.kok.firstElementChild.getBoundingClientRect(), svg = $('.ke-cizgi');
  for (const y of ['gogus', 'sag', 'sol']) {
    const g = svg.querySelector(`[data-c=${y}]`), b = $(`.ke-yv.dolu[data-yer=${y}]`), p = b && b.offsetParent && S.durum === 'canli' && !S.dar ? S.g3.el(y) : null;
    if (!p) { if (g.style.display !== 'none') g.style.display = 'none'; continue; }
    const r = b.getBoundingClientRect(), sol = r.left - o.left < p[0], x = (sol ? r.right : r.left) - o.left, d = `M${Math.round(x)} ${Math.round(r.top - o.top + r.height / 2)}h${sol ? 22 : -22}L${p[0].toFixed(1)} ${p[1].toFixed(1)}`;
    g.style.display = ''; g.classList.toggle('sec', b.classList.contains('sec') || b.matches(':hover'));
    if (g._d !== d) { g._d = d; g.firstChild.setAttribute('d', d); g.lastChild.setAttribute('cx', p[0].toFixed(1)); g.lastChild.setAttribute('cy', p[1].toFixed(1)); }
  }
}
async function modelVer(m) {
  const an = JSON.stringify(m); if (an === S.model) return;
  S.model = an; const no = ++S.no, a = S.a, eski = () => no !== S.no || S.a !== a;
  if (!m) { S.durum = 'yok'; if (S.g3) S.g3.goster(null); yaziKoy(a.veri().sinif ? 'Bu sınıfın 3D karakteri yok.' : 'Sınıfını kâğıda yazınca karakterin burada görünür.'); return; }
  if (!S.g3) yaziKoy('Karakterin geliyor');
  try {
    const { T, ac } = await a.uc(); if (eski()) return;
    if (!S.g3) {
      const t = $('.ke-tuval'); S.g3 = kok.KARAKTER_3D(T, t, { ac, kalite: a.kalite, azalt: a.azalt, kare: cizgiler,
        kutu: () => { const r = $('.ke-orta').getBoundingClientRect(), q = t.getBoundingClientRect(); return { x: r.left - q.left, y: r.top - q.top, w: r.width, h: r.height }; } });
      t.addEventListener('webglcontextlost', e => { e.preventDefault(); if (S.g3) { S.g3.kapat(); S.g3 = null; S.tuval = null; S.durum = 'bozuk'; if (S.a) yaziKoy('3D karakter kapandı. Ekranı kapatıp açınca geri gelir.'); } });
    }
    S.g3.calis(S.sek !== 'kagit' && !S.raf);
    const canli = await S.g3.goster(m); if (eski() || canli === null) return;
    S.durum = canli ? 'canli' : 'hazir'; S.kok.firstElementChild.classList.add('var3');
    yaziKoy(''); const n = $('.ke-not3'); n.hidden = canli; S.g3.kirlet();
  } catch (e) { if (eski()) return; console.warn('Karakter 3D açılamadı:', e); S.durum = 'bozuk'; yaziKoy('3D karakter açılamadı. Çantan, hakların ve defterin çalışıyor.'); }
}
/* ───────── Sürükleyip takma ─────────
   Fare biraz oynayınca başlar. Parmakta listeden yana çekince: css'teki touch-action:pan-y yukarı aşağıyı tarayıcıya (kaydırma), yanı bize
   bırakır; basılı tutmak denendi, Chrome hareketi kaydırma sayıp iptal ediyordu. Bırakılan yer: yuva, karakterin kendisi (yakın el) ya da çanta. */
const YERE = { sag: 'Sağ eline', sol: 'Sol eline', gogus: 'Üstüne', canta: 'Çantana' }, ELDE = ['sag', 'sol'];
const yereYaz = (e, y) => (!y ? '' : e.iki && ELDE.includes(y) ? 'İki eline' : e.kol && y === 'sol' ? 'Koluna' : YERE[y] || 'Üstüne');
function haleler() {
  for (const q of S.kok.querySelectorAll('.ke-hale')) {
    const y = q.dataset.hal, p = S.sur && S.sur.ac && S.sur.e.yer.includes(y) && S.durum === 'canli' ? S.g3.el(y) : null;
    q.hidden = !p; if (p) q.style.transform = `translate(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px)`;
  }
}
function surIsaret() {
  const s = S.sur && S.sur.ac ? S.sur : null, ust = y => !!s && !!s.h && (s.h === y || (s.e.iki && ELDE.includes(s.h) && ELDE.includes(y)));
  for (const q of S.kok.querySelectorAll('.ke-yv')) { q.classList.toggle('hedef', !!s && s.e.yer.includes(q.dataset.yer)); q.classList.toggle('ust', ust(q.dataset.yer)); }
  for (const q of S.kok.querySelectorAll('.ke-hale')) q.classList.toggle('ust', ust(q.dataset.hal));
  $('.ke-pn').classList.toggle('ust', !!s && s.h === 'canta');
}
function surYer(x, y) {
  const s = S.sur, q = document.elementFromPoint(x, y); if (!q || !S.kok.contains(q)) return '';
  const l = q.closest('.ke-yv'); if (l) return s.e.yer.includes(l.dataset.yer) ? l.dataset.yer : '';
  if (q.closest('.ke-pn')) return s.yer || s.e.raf ? 'canta' : ''; if (s.e.raf) return '';
  const o = $('.ke-orta').getBoundingClientRect(); if (x < o.left || x > o.right || y < o.top || y > o.bottom) return '';
  if (s.e.yer.length === 1) return s.e.yer[0];
  const t = $('.ke-tuval').getBoundingClientRect(), uz = k => { const p = S.durum === 'canli' && S.g3 ? S.g3.el(k) : null; return p ? Math.hypot(p[0] + t.left - x, p[1] + t.top - y) : k === 'sag' ? x - o.left : o.right - x; };   // yüzü bize dönük: sağ eli solda
  return uz('sag') <= uz('sol') ? 'sag' : 'sol';
}
function surGit(x, y) {
  const s = S.sur, g = $('.ke-sur'); s.x = x; s.y = y; s.h = surYer(x, y);
  g.style.transform = `translate(${Math.max(4, Math.min(innerWidth - g.offsetWidth - 4, x + 14))}px,${Math.max(4, Math.min(innerHeight - g.offsetHeight - 4, y - (s.fare ? 18 : 64)))}px)`;
  const y2 = s.h === s.yer ? '' : yereYaz(s.e, s.h), m = g.querySelector('small'); if (m.textContent !== y2) m.textContent = y2;
  surIsaret();
}
function surAc() {
  const s = S.sur, g = $('.ke-sur'); s.ac = true;
  g.innerHTML = `${s.e.r !== undefined ? kok.RAF.resim(s.e) : ic(s.e.ic)}<span>${h(s.e.ad)}<small></small></span>`; g.hidden = false; S.kok.firstElementChild.classList.add('surk');
  if (S.g3) { haleler(); S.g3.kirlet(); } surGit(s.x, s.y);
}
function surBasla(x) {
  if (!S.a || S.sur || S.sek === 'seviye' || x.button || !x.isPrimary) return;
  const f = x.target.closest('.rf-izg [data-ke=al]'), fe = f && rafL().find(q => q.k === f.dataset.k);   // raftan çantaya
  if (fe) { S.sur = { e: { raf: true, k: fe.k, ad: fe.k, ic: fe.ic, r: fe.r, yer: [] }, yer: '', x: x.clientX, y: x.clientY, x0: x.clientX, y0: x.clientY, id: x.pointerId, fare: x.pointerType !== 'touch', ac: false, h: '' }; return; }
  const b = x.target.closest('.ke-ls button[data-i],.ke-yv.dolu[data-i]'), e = b && S.v.canta.find(q => q.i === +b.dataset.i); if (!e || !e.yer.length || getComputedStyle($('.ke-tuval')).visibility === 'hidden') return;   // telefonda dik: karakter başka sekmede, düğmeler var
  S.sur = { e, yer: b.dataset.yer || '', x: x.clientX, y: x.clientY, x0: x.clientX, y0: x.clientY, id: x.pointerId, fare: x.pointerType !== 'touch', ac: false, h: '' };
}
function surOyna(x) {
  const s = S.sur; if (!s || x.pointerId !== s.id) return;
  if (s.ac) return surGit(x.clientX, x.clientY);
  const dx = Math.abs(x.clientX - s.x0), dy = Math.abs(x.clientY - s.y0); if (Math.hypot(dx, dy) < 7) return;
  if (s.fare || s.yer || dx > dy) { s.x = x.clientX; s.y = x.clientY; surAc(); } else surBit();
}
function surBit(birak) {
  const s = S.sur; if (!s) return; S.sur = null; if (!s.ac || !S.a) return;
  $('.ke-sur').hidden = true; S.kok.firstElementChild.classList.remove('surk'); surIsaret(); if (S.g3) haleler();
  S.tikYok = true; setTimeout(() => { S.tikYok = false; }, 60);        // bırakınca gelen tıklama bir düğmeye basmasın
  if (s.e.raf) { if (birak && s.h) eklendi(S.a.is('al', s.e.k)); else ciz(); return; }
  if (birak && s.h && s.h !== s.yer) { S.sec = s.e.i; S.a.is(s.h === 'canta' ? 'cikar' : 'tak', s.e.i, s.h === 'canta' ? s.yer : s.h); }
  ciz();
}
/* ───────── Olaylar ───────── */
const IS = {
  kapa: () => kapat(),
  sek: b => { sekmeAc(b.dataset.k); $(`#keS-${b.dataset.k}`).focus({ preventScroll: true }); },
  kagit: () => { sekmeAc('kagit'); $('.kg').focus({ preventScroll: true }); },
  kahraman: () => { sekmeAc('canta'); $('#keS-canta').focus({ preventScroll: true }); },
  sayfa: b => { bolAc('puan', b.dataset.k); $(`.kg-sy.${S.syf}`).scrollTop = 0; },
  bol: b => bolAc(b.dataset.k),
  duz: b => { const k = `${b.dataset.k}:${b.dataset.n}`, ac = S.duz !== k; S.duz = ac ? k : ''; ciz(); if (ac && b.dataset.k !== 'spells' && !kok.matchMedia('(pointer:coarse)').matches) { const i = $(`.kg [data-list="${b.dataset.k}"][data-i="${b.dataset.n}"] [data-f=name]`); if (i) i.focus({ preventScroll: true }); } const l = $('.kg li.acik'); if (l) l.scrollIntoView({ block: 'nearest' }); },
  kusan: b => S.a.is('giy', +b.dataset.n, b.dataset.v === '1'),
  gunluk: () => { sekmeAc('defter'); $('#keS-defter').focus({ preventScroll: true }); },
  olustur: () => { const a = S.a; kapat(); a.is('olustur'); },
  puan: b => S.a.is('puan', b.dataset.k, +b.dataset.n),
  atla: () => S.a.is('lv', 'ac', []),
  lv: b => { if (b.getAttribute('aria-disabled') === 'true') return; const d = b.dataset; S.a.is('lv', d.f, d.f === 'puan' ? [d.k, +d.n] : d.f === 'sec' ? [d.yer, d.k] : [d.k]); },
  lvgeri: () => { sekmeAc('canta'); $('#keS-canta').focus({ preventScroll: true }); },
  encan: b => S.a.is('encan', +b.dataset.n),
  tur: b => { S.tur = b.dataset.k; ciz(); $('.ke-ls').scrollTop = 0; },
  raf: () => rafAc(!S.raf),
  rafTur: b => { S.rafTur = b.dataset.k; S.rafAra = S.rafIp = ''; $('.rf-ara').value = ''; ciz(); $('.rf-izg').scrollTop = 0; },
  rafYaz: () => { S.rafYaz = !S.rafYaz; ciz(); if (S.rafYaz) $('.rf-yaz [name=ad]').focus(); },
  al: b => { if (S.raf && !(S.a.azalt && S.a.azalt())) kok.RAF.uc(b, $('.ke-pn')); eklendi(S.a.is('al', b.dataset.k)); },
  kendi: () => { const ad = kendiAd(); S.ara = $('.ke-ara').value = ''; eklendi(S.a.is('kendi', ad, 0)); $('.ke-ara').focus({ preventScroll: true }); },
  geri: () => { S.son = null; S.a.is('geri'); ciz(); $(S.raf ? '.rf-ara' : '.ke-ara').focus({ preventScroll: true }); },
  esya: b => { const i = +b.dataset.i, yer = b.closest('.ke-yv'); if (i < 0) return; S.sec = i; if (yer) { S.ara = S.tur = ''; $('.ke-ara').value = ''; if (S.sek !== 'canta') sekmeAc('canta'); } ciz(); if (yer) { const e = $(`.ke-ls [data-i="${i}"]`); if (e) e.scrollIntoView({ block: 'nearest' }); } },
  el: b => S.a.is('el', S.sec, b.dataset.k),
  giy: b => S.a.is('giy', S.sec, b.dataset.k === '1'),
};
function tikla(e) {
  if (S.tikYok) { e.preventDefault(); e.stopPropagation(); return; }
  const b = e.target.closest('[data-ke]'); if (b) { if (IS[b.dataset.ke]) IS[b.dataset.ke](b); return; }
  const y = e.target.closest('.kg [data-act=add],.kg [data-act=row-del]'); if (y) { const L = y.dataset.list; if (L) { S.duz = `${L}:${S.a.oku(L).length}`; S.odak = L; } else S.duz = ''; return; }   // yeni satır açık gelir; silinince açık satır kalmaz
  const m = e.target.closest('.ke-hk [data-act=hak-kullan], .ke-mum button:not(.bit)'); if (m) { const l = m.closest('.ke-mum') || m.closest('li').querySelector('.ke-mum'); S.sondu = l ? l.getAttribute('aria-label').split(':')[0] : ''; }
}
function tus(e) {
  if (e.key === 'Escape' && S.sur && S.sur.ac) { e.preventDefault(); e.stopPropagation(); surBit(); return; }
  if (e.key === 'Escape' && e.target.dataset.sec && S.a.secKapa && S.a.secKapa()) { e.preventDefault(); e.stopPropagation(); return; }   // açık öneri listesi varsa önce o kapanır
  if (S.sek === 'kagit' && ['PageUp', 'PageDown'].includes(e.key) && !e.target.matches('textarea')) { const l = kok.KAGIDIM.SIRA, y = l[l.indexOf(S.bol) + (e.key === 'PageDown' ? 1 : -1)]; e.preventDefault(); if (y) bolAc(y); return; }
  if (e.key === 'Escape' && S.raf && !e.defaultPrevented) { e.preventDefault(); e.stopPropagation(); if (S.rafYaz) { S.rafYaz = false; ciz(); $('[data-ke=rafYaz]').focus(); } else if (S.rafAra) { S.rafAra = $('.rf-ara').value = ''; ciz(); } else rafAc(false); return; }   // önce raf kapanır, sonra ekran
  if (e.key === 'Escape') { if (e.defaultPrevented) return; e.preventDefault(); e.stopPropagation(); if (e.target.matches('.ke-ara') && S.ara) { S.ara = e.target.value = ''; ciz(); } else kapat(); return; }
  const sekme = e.target.closest('[role=tab]');
  if (sekme && ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) { const l = [...S.kok.querySelectorAll('[role=tab]')], i = l.indexOf(sekme), n = e.key === 'Home' ? 0 : e.key === 'End' ? l.length - 1 : (i + (e.key === 'ArrowRight' ? 1 : l.length - 1)) % l.length; e.preventDefault(); IS.sek(l[n]); return; }
  if (e.target.matches('.ke-tuval') && ['ArrowLeft', 'ArrowRight'].includes(e.key) && S.g3) { e.preventDefault(); S.g3.cevir(e.key === 'ArrowRight' ? 0.2 : -0.2); return; }
  if (e.key === 'Tab') {                                               // odak ekranda kalsın
    const l = [...S.kok.querySelectorAll('button:not([disabled]),input,select,textarea,[tabindex="0"]')].filter(x => x.tabIndex >= 0 && x.offsetParent && getComputedStyle(x).visibility !== 'hidden'), i = l.indexOf(document.activeElement);
    if (e.shiftKey ? i <= 0 : i === l.length - 1) { e.preventDefault(); l[e.shiftKey ? l.length - 1 : 0].focus(); }
  }
}
let tutulan = null;
function kur(k) {
  k.innerHTML = `<div class="ke"><div class="ke-arka"></div><i class="ke-isik" aria-hidden="true"></i><i class="ke-orta"></i>
    <svg class="ke-cizgi" aria-hidden="true">${['gogus', 'sag', 'sol'].map(y => `<g data-c="${y}" style="display:none"><path/><circle r="3.4"/></g>`).join('')}</svg>
    ${[['gogus', 'Üstüne'], ['sag', 'Sağ el'], ['sol', 'Sol el']].map(([y, ad]) => `<i class="ke-hale" data-hal="${y}" aria-hidden="true" hidden><span>${ad}</span></i>`).join('')}
    <p class="ke-yok" role="status"></p><p class="ke-not3" hidden>Bu sınıfın kendi modeli henüz yapılmadı. Eline aldıkların figürde değişmez.</p>
    <div class="ke-kim"></div><div class="ke-yuva sol"></div><div class="ke-yuva sag"></div><div class="ke-alti" role="group" aria-label="Yetenek zarları"></div><div class="ke-son" aria-live="polite"></div>
    <section class="ke-pn"><div class="ke-sk"></div><div id="keGov" class="ke-gov" role="tabpanel">
      <div class="ke-canta"><div class="ke-ust"><input class="ke-ara" type="search" placeholder="Çantanda ara ya da eklemek istediğini yaz" aria-label="Çantanda ara ya da eklemek istediğini yaz" autocomplete="off"><button class="ana" data-ke="raf">Eşya ekle</button><button class="bag" data-ke="raf" hidden>Rafı kapat</button></div><div class="ke-suz" role="group" aria-label="Eşya türü"></div><ul class="ke-ls"></ul><div class="ke-snc"></div><div class="ke-dt"></div></div>
      <div class="ke-atl"></div><ul class="ke-hk"></ul><div class="ke-df"></div>${kok.SEVIYE.iskelet()}</div><div class="ke-alt"></div></section>${kok.RAF.iskelet()}<div class="ke-sur" aria-hidden="true" hidden></div>${kok.KAGIDIM.iskelet()}</div>`;
  const e = k.firstElementChild; let t = S.tuval;
  if (!t) {                                                            // tuval bir kez kurulur, ekran kapanınca saklanır
    t = S.tuval = Object.assign(document.createElement('canvas'), { className: 'ke-tuval', tabIndex: 0 });
    t.addEventListener('pointerdown', x => { tutulan = x.clientX; t.setPointerCapture(x.pointerId); });
    t.addEventListener('pointermove', x => { if (tutulan === null || !S.g3) return; S.g3.cevir((x.clientX - tutulan) * 0.009); tutulan = x.clientX; });
    for (const n of ['pointerup', 'pointercancel']) t.addEventListener(n, () => { tutulan = null; });
  }
  t.setAttribute('role', 'img'); t.setAttribute('aria-label', 'Karakterin. Sağ ve sol okla ya da sürükleyerek çevir'); e.insertBefore(t, e.querySelector('.ke-cizgi'));
  e.querySelector('.ke-ara').addEventListener('input', x => { S.ara = x.target.value; ciz(); $('.ke-ls').scrollTop = 0; });
  e.querySelector('.rf-ara').addEventListener('input', x => { S.rafAra = x.target.value; S.rafIp = ''; ciz(); $('.rf-izg').scrollTop = 0; });
  e.querySelector('.rf-yaz').addEventListener('submit', x => { x.preventDefault(); const f = x.target.elements, ad = f.ad.value.trim().replace(/\s+/g, ' '); if (!ad) { f.ad.focus(); return; } const lb = f.lb.value; x.target.reset(); eklendi(S.a.is('kendi', ad, lb)); f.ad.focus(); });
  for (const n of ['pointerover', 'focusin']) e.querySelector('.rf-izg').addEventListener(n, x => { const b = x.target.closest('[data-k]'); if (b && b.dataset.k !== S.rafIp) { S.rafIp = b.dataset.k; koy('.rf-alt p', kok.RAF.bilgi(rafL().find(q => q.k === S.rafIp))); } });
  e.querySelector('.kg-ad').addEventListener('input', x => { x.target.style.setProperty('--ad', kok.KAGIDIM.adBoy(x.target.value)); S.a.is('ad', x.target.value); });
  e.querySelector('.kg-ad').addEventListener('keydown', x => { if (x.key === 'Enter') x.target.blur(); });
  if (S.hazir) return; S.hazir = true;
  k.addEventListener('pointerover', x => { if (x.pointerType === 'mouse') kagitIp(x); }); k.addEventListener('focusin', kagitIp);
  k.addEventListener('change', x => { const d = x.target.dataset; if (!S.a) return; if (d.ke === 'gecmis') S.a.is('gecmis', x.target.value); else if (d.kd) S.a.is('lv', d.kd, d.kd === 'sec' ? [d.yol, x.target.value] : [x.target.value]); });
  k.addEventListener('focusout', x => { if (S.a && S.sek === 'kagit' && x.target.matches('.kg input,.kg textarea')) setTimeout(() => { if (S.basili) S.bekler = true; else if (S.a && S.sek === 'kagit') ciz(); }, 0); });   // yazarken bekletilen parçalar yenilensin
  k.addEventListener('pointerdown', () => { S.basili = true; }, true); for (const n of ['pointerup', 'pointercancel']) document.addEventListener(n, () => setTimeout(() => { S.basili = false; if (S.bekler) { S.bekler = false; if (S.a) ciz(); } }, 0));   // kutudan düğmeye basarken düğme yenilenip kaybolmasın
  k.addEventListener('click', tikla, true); k.addEventListener('keydown', tus);
  k.addEventListener('pointerdown', surBasla); document.addEventListener('pointermove', surOyna);
  document.addEventListener('pointerup', x => { if (S.sur && x.pointerId === S.sur.id) surBit(true); }); document.addEventListener('pointercancel', x => { if (S.sur && x.pointerId === S.sur.id) surBit(); });
  document.addEventListener('keydown', x => { if (S.a && x.target === document.body && !document.querySelector('.modal:not([hidden])')) tus(x); });   // üstteki pencere kapanınca odak boşta kalır: Esc yine çalışsın
  k.addEventListener('dragstart', x => x.preventDefault());
  kok.addEventListener('resize', () => { if (S.a) ciz(); });
}
function ac(k, a, sek) {
  if (S.a) kapat(); S.bol = 'puan'; S.duz = S.odak = '';
  S.kok = k; S.a = a; S.sek = ''; S.model = ''; S.dar = null; S.ara = S.tur = ''; S.raf = false; S.son = S.liste = null; S.donus = document.activeElement; S.ilk = true; S.zar = null; S.ip = ''; kagitIp.son = '';
  k.hidden = false; kur(k); sekmeAc(sek || 'canta'); S.ilk = false;
  $(S.sek === 'kagit' ? '.kg' : S.sek === 'seviye' ? '.lv-bas h1' : '[role=tab][aria-selected=true]').focus({ preventScroll: true });
}
function kapat() {
  if (!S.a) return; surBit(); cevirBit(); const a = S.a, o = S.donus;
  if (S.sek === 'defter' && kok.DEFTER) kok.DEFTER.kapat();
  S.a = null; S.no++; if (S.g3) S.g3.calis(false);                     // 3D karakter bellekte kalır: yeniden açınca beklemesin
  document.body.classList.remove('kagidim-acik'); S.kok.hidden = true; S.kok.innerHTML = ''; if (a.kapandi) a.kapandi(); if (o && o.isConnected) o.focus({ preventScroll: true });
}
kok.KARAKTER = { tutus, SIL, ac, kapat, ciz, sekmeAc, parla, acik: () => !!S.a, sekme: () => S.sek, bolum: () => S.bol, bolAc, durum: () => S.durum, uc3: () => S.g3, kalite: () => { if (S.g3) S.g3.boyut(); } };
})(typeof window !== 'undefined' ? window : globalThis);
