/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — KARAKTER EKRANI (2026-12-30): solda 3D karakter ve üstündekiler, sağda Çanta, Haklar, Defter
   Oyunu tanımaz: sayıları index.html'deki köprü (BÖLÜM 8f, karVeri) hazır verir; defter defter.js'ten, 3D karakter govde.js'ten, Kâğıdım (bütün ekranı kaplayan açık defter, sekme 'kagit') kagit.js'ten.
     KARAKTER.ac(kök, a, sekme): a = { veri(), detay(i), is(ad, ...): el, giy, tak(i, yer), cikar(i, yer), ayrinti, olustur, ad(yazı), gecmis(ad), puan(k, n), encan(n); defter() → DEFTER.ac'ın ayarı, uc() → { T, ac(ad) } sözü, kalite(), azalt(), kapandi() }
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
const S = { kok: null, a: null, sek: '', sec: -1, ara: '', tur: '', g3: null, model: '', durum: '', sondu: '', donus: null, no: 0, dar: null, v: null, sur: null, tikYok: false, ip: '', zar: '', zar0: '', syf: 'a' };
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), ic = k => `<svg class="ic" aria-hidden="true"><use href="#${k}"/></svg>`, $ = q => S.kok.querySelector(q);
const SEK = { ben: 'Karakter', canta: 'Çanta', hak: 'Haklar', defter: 'Defter', kagit: 'Kâğıdım' };
const YUVA = { sol: [['kask', 'Kask'], ['kolye', 'Kolye'], ['gogus', 'Zırh'], ['sag', 'Sağ el'], ['eldiven', 'Eldiven']], sag: [['pelerin', 'Pelerin'], ['sol', 'Sol el'], ['yuzuk', 'Yüzük'], ['cizme', 'Çizme']] };
const KALKAN = '<svg viewBox="0 0 88 100" aria-hidden="true"><path d="M44 4 82 17v31c0 24-15 39-38 48C21 87 6 72 6 48V17z"/></svg>';
const ALEV = '<svg viewBox="0 0 24 44" aria-hidden="true"><circle class="hl" cx="12" cy="9" r="11"/><path class="gv" d="M6 19q6-3 12 0v21H6z"/><path class="fi" d="M12 18v-4"/><path class="al" d="M12 1q5 7 3.4 10.6a3.6 3.6 0 0 1-6.8 0Q7 8 12 1z"/><path class="dm" d="M12 13q-4-4 0-7t0-6"/></svg>';
// Yanan ve sönen mumlar: basınca harcanır ya da geri gelir. yap(i, yanan) düğmenin data- alanları
const mumlar = (ad, max, kalan, yap) => `<div class="ke-mum" role="group" aria-label="${h(ad)}: ${max} haktan ${kalan} tanesi duruyor">${Array.from({ length: max }, (_, i) => { const y = i < kalan; return `<button class="${y ? '' : 'bit'}${S.sondu === ad && i === kalan ? ' son1' : ''}" ${yap(i, y)} title="${y ? 'Harca' : 'Geri al'}" aria-label="${h(ad)}: ${y ? 'harca' : 'geri al'}">${ALEV}</button>`; }).join('')}</div>`;

// Değişmeyen parçaya dokunulmaz; değişende odak ve kaydırma yeri korunur
function koy(q, html) {
  const el = $(q); if (!el || el._h === html) return;
  const o = document.activeElement, ici = o && el.contains(o) && o !== el, ad = ici ? ['ke', 'act', 'roll', 'k', 'i', 'v', 'd', 'n', 'yer'].filter(x => o.dataset[x] !== undefined).map(x => `[data-${x}="${o.dataset[x]}"]`).join('') || (o.classList[0] ? '.' + o.classList[0] : '') : '', deg = ici && o.tagName === 'INPUT' ? o.value : null, kay = el.scrollTop;
  el._h = html; el.innerHTML = html; el.scrollTop = kay;
  if (!ici) return;
  const y = (ad && el.querySelector(ad)) || el.querySelector('button:not([disabled])') || (S.sek === 'kagit' ? $('.kg') : $('[role=tab][aria-selected=true]'));
  if (!y) return;
  if (deg !== null && y.tagName === 'INPUT') y.value = deg;
  y.focus({ preventScroll: true });
}
function kimCiz(v) {
  const p = v.max ? Math.max(0, Math.min(100, v.can / v.max * 100)) : 0;
  koy('.ke-kim', `<h1>${h(v.ad)}</h1><p>${h(v.alt)}</p><div class="ke-hal"><div class="ke-can"><b>${v.can}</b><span>/ ${v.max} can${v.gecici ? ` <em>+${v.gecici} geçici</em>` : ''}</span></div>
    <div class="ke-ac" role="img" title="${h(v.acNot)}" aria-label="Zırh sınıfı ${v.ac}. ${h(v.acNot)}">${KALKAN}<div><b>${v.ac}</b><small>AC</small></div></div><div class="ke-cub"><i style="width:${p}%" class="${p > 50 ? '' : p > 25 ? 'orta' : 'az'}"></i></div></div>`);
}
const yuva = (v, [k, ad]) => {
  const y = v.yuva[k];
  if (!y) return `<div class="ke-yv bos" data-yer="${k}"><span>${ad}<small>boş</small></span></div>`;
  if (y.bos) return `<div class="ke-yv bos ${y.b ? 'zs' : 'el'}" data-yer="${k}"><span>${ad}<small>${h(y.bos)}</small></span>${y.b ? `<span class="deg">${h(y.b)}<small>${h(y.a)}</small></span>` : ''}</div>`;
  return `<button class="ke-yv dolu${y.i >= 0 && S.sec === y.i && S.sek === 'canta' ? ' sec' : ''}" data-ke="esya" data-i="${y.i}" data-yer="${k}">${ic(y.ic)}<span><small>${ad}</small><strong>${h(y.ad)}</strong></span>${y.b ? `<span class="deg">${h(y.b)}<small>${h(y.a)}</small></span>` : ''}</button>`;
};
function solCiz(v) {
  kimCiz(v);
  koy('.ke-yuva.sol', YUVA.sol.map(y => yuva(v, y)).join('')); koy('.ke-yuva.sag', YUVA.sag.map(y => yuva(v, y)).join(''));
  koy('.ke-alti', v.ab.map(a => `<button data-act="roll" data-roll="ability" data-k="${a.k}" title="${h(a.en)} (${h(a.tr)}) zarı at" aria-label="${h(a.tr)} ${a.m}, zar at"><small>${h(a.ad)}</small><b>${a.m}</b><small>${a.s}</small></button>`).join(''));
  koy('.ke-son', v.son.length ? `<h2>Masada</h2>${v.son.map((s, i) => `<p${i === v.son.length - 1 ? ' class="son"' : ''}><b>${h(s.kim)}</b> ${h(s.ne)} <strong>${h(s.top)}</strong></p>`).join('')}` : '');
}
/* Çanta */
const TUR = [['', 'Hepsi'], ['silah', 'Silahlar'], ['zirh', 'Zırhlar'], ['diger', 'Diğerleri']], kucuk = s => String(s).toLocaleLowerCase('tr');
function cantaCiz(v) {
  const l = v.canta, a = kucuk(S.ara.trim()), gor = l.filter(e => (!S.tur || e.tur === S.tur) && (!a || kucuk(e.ad + ' ' + e.tr).includes(a)));
  if (!l.some(e => e.i === S.sec)) S.sec = l.length ? (l.find(e => e.ust) || l[0]).i : -1;
  koy('.ke-suz', `${TUR.map(([k, y]) => `<button data-ke="tur" data-k="${k}" aria-pressed="${S.tur === k}">${y}</button>`).join('')}<span${v.agir ? ' class="cok"' : ''}>Yük ${h(v.yuk)}</span>`);
  koy('.ke-ls', gor.map(e => `<li><button data-ke="esya" data-i="${e.i}" aria-pressed="${S.sec === e.i}">${ic(e.ic)}<span>${h(e.ad)}<small>${h(e.deg || (e.tr !== e.ad ? e.tr : ''))}</small></span><em>${h(e.ust)}</em><span class="n">${e.n !== 1 ? '×' + e.n : ''}</span></button></li>`).join('') || `<li class="yok">${l.length ? 'Bu adla bir eşyan yok.' : 'Çantan boş. Bulduklarını masadaki Envanter\'den ekleyebilirsin.'}</li>`);
  const d = S.sec >= 0 ? S.a.detay(S.sec) : null;
  koy('.ke-dt', !d ? '' : `<h2>${h(d.ad)} ${d.tr ? `<small>${h(d.tr)}</small>` : ''}</h2>${d.kr ? `<p class="kr">${h(d.kr)}</p>` : ''}${d.ek ? `<p class="ek">${h(d.ek)}</p>` : ''}${d.not ? `<p>${h(d.not)}</p>` : ''}
    <div class="ke-dg">${d.el ? d.el.map(x => `<button data-ke="el" data-k="${x.k}"${x.k ? ` aria-pressed="${x.on}"` : ''}>${h(x.ad)}</button>`).join('') : ''}${d.giy ? `<button data-ke="giy" data-k="${d.giy.on ? 0 : 1}">${h(d.giy.ad)}</button>` : ''}
      <span class="ke-adet" data-row data-i="${S.sec}"><button data-act="me-adet" data-d="-1" title="Bir azalt (kullandın, harcadın)" aria-label="${h(d.ad)}: bir azalt"${d.n > 0 ? '' : ' disabled'}>${ic('i-minus')}</button><b>${d.n}</b><button data-act="me-adet" data-d="1" title="Bir artır" aria-label="${h(d.ad)}: bir artır">${ic('i-plus')}</button></span></div>`);
}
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
  const l = Object.keys(SEK).filter(k => k !== 'kagit' && (k !== 'ben' || S.dar));
  koy('.ke-sk', `<div role="tablist" aria-label="Karakter ekranı">${l.map(k => `<button role="tab" id="keS-${k}" data-ke="sek" data-k="${k}" aria-selected="${S.sek === k}" aria-controls="keGov" tabindex="${S.sek === k ? 0 : -1}">${SEK[k]}</button>`).join('')}</div><button data-ke="kagit" title="Puanların ve yeteneklerin (K)">Kâğıdım</button><button class="kapa" data-ke="kapa" title="Masaya dön (Esc)" aria-label="Karakter ekranını kapat">${ic('i-x')}</button>`);
}
function ciz() {
  if (!S.a) return;
  const v = S.v = S.a.veri(), dar = S.a.dar();
  if (dar !== S.dar) { S.dar = dar; if (!dar && S.sek === 'ben') return sekmeAc('canta'); }
  document.body.classList.toggle('kagidim-acik', S.sek === 'kagit');
  const k = S.kok.firstElementChild; k.className = `ke${dar ? ' dar' : ''} s-${S.sek}${S.ilk ? ' ilk' : ''}${S.sur && S.sur.ac ? ' surk' : ''}`;
  if (S.sek === 'kagit') { S.sondu = ''; return kagitCiz(v.kagit); }
  sekmeler(); solCiz(v);
  if (S.sek === 'canta') cantaCiz(v); else if (S.sek === 'hak') hakCiz(v);
  koy('.ke-alt', S.sek === 'defter' || S.sek === 'ben' ? '' : `<span>${h(v.kese)}</span>${S.sek === 'canta' && !dar && v.canta.some(e => e.yer.length) ? '<span class="ip">Eşyayı karakterine sürükleyebilirsin</span>' : ''}`);
  S.sondu = ''; modelVer(v.model); if (S.g3) S.g3.kirlet(); surIsaret();
}
function sekmeAc(k) {
  if (!S.a || !SEK[k]) return;
  if (S.sek === 'defter' && k !== 'defter' && kok.DEFTER) kok.DEFTER.kapat();
  const yeni = S.sek !== k; S.sek = k; if (S.sur) surBit(); if (k === 'kagit' && yeni) { S.ip = ''; S.syf = 'a'; } if (S.g3) S.g3.calis(k !== 'kagit'); ciz();
  if (k === 'kagit') return;
  $('#keGov').setAttribute('aria-labelledby', 'keS-' + k);
  if (k === 'defter' && yeni) kok.DEFTER.ac($('.ke-df'), Object.assign(S.a.defter(), { gomulu: true }));
}
/* ───────── Kâğıdım ─────────
   İki sayfa yan yana; küçük ekranda tek sayfa ve üstte iki düğme (css'teki .kg-sk). Alttaki satır: yeni zar atılınca zar, bir şeyin üstüne gelince açıklaması. */
function kagitCiz(v) {
  const ad = $('.kg-ad'), k = $('.kg'); if (!v) return;
  if (document.activeElement !== ad && ad.value !== v.ad) ad.value = v.ad;
  ad.style.setProperty('--ad', kok.KAGIDIM.adBoy(ad.value)); k.dataset.syf = S.syf; for (const b of S.kok.querySelectorAll('.kg-sk [data-k]')) b.setAttribute('aria-pressed', String(b.dataset.k === S.syf));
  for (const [q, y] of Object.entries(kok.KAGIDIM.parca(v))) koy(q, y);
  const z = v.zar ? v.zar.no : ''; if (S.zar === null) S.zar = S.zar0 = z; if (z === S.zar0) v.zar = null;   // açmadan önce atılan zar yazılmaz
  if (z !== S.zar) { S.zar = z; S.ip = ''; $('.kg-ses').textContent = v.zar ? `${v.zar.ne}: ${v.zar.top}` : ''; }
  kagitNot(v);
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
    S.g3.calis(S.sek !== 'kagit');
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
  if (q.closest('.ke-pn')) return s.yer ? 'canta' : '';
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
  g.innerHTML = `${ic(s.e.ic)}<span>${h(s.e.ad)}<small></small></span>`; g.hidden = false; S.kok.firstElementChild.classList.add('surk');
  if (S.g3) { haleler(); S.g3.kirlet(); } surGit(s.x, s.y);
}
function surBasla(x) {
  if (!S.a || S.sur || x.button || !x.isPrimary) return;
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
  if (birak && s.h && s.h !== s.yer) { S.sec = s.e.i; S.a.is(s.h === 'canta' ? 'cikar' : 'tak', s.e.i, s.h === 'canta' ? s.yer : s.h); }
  ciz();
}
/* ───────── Olaylar ───────── */
const IS = {
  kapa: () => kapat(),
  sek: b => { sekmeAc(b.dataset.k); $(`#keS-${b.dataset.k}`).focus({ preventScroll: true }); },
  kagit: () => { sekmeAc('kagit'); $('.kg').focus({ preventScroll: true }); },
  kahraman: () => { sekmeAc('canta'); $('#keS-canta').focus({ preventScroll: true }); },
  sayfa: b => { S.syf = b.dataset.k; ciz(); $(`.kg-sy.${S.syf}`).scrollTop = 0; },
  ayrinti: () => { const a = S.a; kapat(); a.is('ayrinti'); },
  olustur: () => { const a = S.a; kapat(); a.is('olustur'); },
  puan: b => S.a.is('puan', b.dataset.k, +b.dataset.n),
  encan: b => S.a.is('encan', +b.dataset.n),
  tur: b => { S.tur = b.dataset.k; ciz(); $('.ke-ls').scrollTop = 0; },
  esya: b => { const i = +b.dataset.i, yer = b.closest('.ke-yv'); if (i < 0) return; S.sec = i; if (yer) { S.ara = S.tur = ''; $('.ke-ara').value = ''; if (S.sek !== 'canta') sekmeAc('canta'); } ciz(); if (yer) { const e = $(`.ke-ls [data-i="${i}"]`); if (e) e.scrollIntoView({ block: 'nearest' }); } },
  el: b => S.a.is('el', S.sec, b.dataset.k),
  giy: b => S.a.is('giy', S.sec, b.dataset.k === '1'),
};
function tikla(e) {
  if (S.tikYok) { e.preventDefault(); e.stopPropagation(); return; }
  const b = e.target.closest('[data-ke]'); if (b) { if (IS[b.dataset.ke]) IS[b.dataset.ke](b); return; }
  const m = e.target.closest('.ke-hk [data-act=hak-kullan], .ke-mum button:not(.bit)'); if (m) { const l = m.closest('.ke-mum') || m.closest('li').querySelector('.ke-mum'); S.sondu = l ? l.getAttribute('aria-label').split(':')[0] : ''; }
}
function tus(e) {
  if (e.key === 'Escape' && S.sur && S.sur.ac) { e.preventDefault(); e.stopPropagation(); surBit(); return; }
  if (e.key === 'Escape') { if (e.defaultPrevented) return; e.preventDefault(); e.stopPropagation(); if (e.target.matches('.ke-ara') && S.ara) { S.ara = e.target.value = ''; ciz(); } else kapat(); return; }
  const sekme = e.target.closest('[role=tab]');
  if (sekme && ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) { const l = [...S.kok.querySelectorAll('[role=tab]')], i = l.indexOf(sekme), n = e.key === 'Home' ? 0 : e.key === 'End' ? l.length - 1 : (i + (e.key === 'ArrowRight' ? 1 : l.length - 1)) % l.length; e.preventDefault(); IS.sek(l[n]); return; }
  if (e.target.matches('.ke-tuval') && ['ArrowLeft', 'ArrowRight'].includes(e.key) && S.g3) { e.preventDefault(); S.g3.cevir(e.key === 'ArrowRight' ? 0.2 : -0.2); return; }
  if (e.key === 'Tab') {                                               // odak ekranda kalsın
    const l = [...S.kok.querySelectorAll('button:not([disabled]),input,select,textarea,[tabindex="0"]')].filter(x => x.tabIndex >= 0 && x.offsetParent), i = l.indexOf(document.activeElement);
    if (e.shiftKey ? i <= 0 : i === l.length - 1) { e.preventDefault(); l[e.shiftKey ? l.length - 1 : 0].focus(); }
  }
}
let tutulan = null;
function kur(k) {
  k.innerHTML = `<div class="ke"><div class="ke-arka"></div><i class="ke-orta"></i>
    <svg class="ke-cizgi" aria-hidden="true">${['gogus', 'sag', 'sol'].map(y => `<g data-c="${y}" style="display:none"><path/><circle r="3.4"/></g>`).join('')}</svg>
    ${[['gogus', 'Üstüne'], ['sag', 'Sağ el'], ['sol', 'Sol el']].map(([y, ad]) => `<i class="ke-hale" data-hal="${y}" aria-hidden="true" hidden><span>${ad}</span></i>`).join('')}
    <p class="ke-yok" role="status"></p><p class="ke-not3" hidden>Bu sınıfın kendi modeli henüz yapılmadı. Eline aldıkların figürde değişmez.</p>
    <div class="ke-kim"></div><div class="ke-yuva sol"></div><div class="ke-yuva sag"></div><div class="ke-alti" role="group" aria-label="Yetenek zarları"></div><div class="ke-son" aria-live="polite"></div>
    <section class="ke-pn"><div class="ke-sk"></div><div id="keGov" class="ke-gov" role="tabpanel">
      <div class="ke-canta"><input class="ke-ara" type="search" placeholder="Çantada ara" aria-label="Çantada ara" autocomplete="off"><div class="ke-suz" role="group" aria-label="Eşya türü"></div><ul class="ke-ls"></ul><div class="ke-dt"></div></div>
      <ul class="ke-hk"></ul><div class="ke-df"></div></div><div class="ke-alt"></div></section><div class="ke-sur" aria-hidden="true" hidden></div>${kok.KAGIDIM.iskelet()}</div>`;
  const e = k.firstElementChild; let t = S.tuval;
  if (!t) {                                                            // tuval bir kez kurulur, ekran kapanınca saklanır
    t = S.tuval = Object.assign(document.createElement('canvas'), { className: 'ke-tuval', tabIndex: 0 });
    t.addEventListener('pointerdown', x => { tutulan = x.clientX; t.setPointerCapture(x.pointerId); });
    t.addEventListener('pointermove', x => { if (tutulan === null || !S.g3) return; S.g3.cevir((x.clientX - tutulan) * 0.009); tutulan = x.clientX; });
    for (const n of ['pointerup', 'pointercancel']) t.addEventListener(n, () => { tutulan = null; });
  }
  t.setAttribute('role', 'img'); t.setAttribute('aria-label', 'Karakterin. Sağ ve sol okla ya da sürükleyerek çevir'); e.insertBefore(t, e.querySelector('.ke-cizgi'));
  e.querySelector('.ke-ara').addEventListener('input', x => { S.ara = x.target.value; ciz(); });
  e.querySelector('.kg-ad').addEventListener('input', x => { x.target.style.setProperty('--ad', kok.KAGIDIM.adBoy(x.target.value)); S.a.is('ad', x.target.value); });
  e.querySelector('.kg-ad').addEventListener('keydown', x => { if (x.key === 'Enter') x.target.blur(); });
  if (S.hazir) return; S.hazir = true;
  k.addEventListener('pointerover', x => { if (x.pointerType === 'mouse') kagitIp(x); }); k.addEventListener('focusin', kagitIp);
  k.addEventListener('change', x => { if (x.target.dataset.ke === 'gecmis' && S.a) S.a.is('gecmis', x.target.value); });
  k.addEventListener('click', tikla, true); k.addEventListener('keydown', tus);
  k.addEventListener('pointerdown', surBasla); document.addEventListener('pointermove', surOyna);
  document.addEventListener('pointerup', x => { if (S.sur && x.pointerId === S.sur.id) surBit(true); }); document.addEventListener('pointercancel', x => { if (S.sur && x.pointerId === S.sur.id) surBit(); });
  k.addEventListener('dragstart', x => x.preventDefault());
  kok.addEventListener('resize', () => { if (S.a) ciz(); });
}
function ac(k, a, sek) {
  if (S.a) kapat();
  S.kok = k; S.a = a; S.sek = ''; S.model = ''; S.dar = null; S.ara = S.tur = ''; S.donus = document.activeElement; S.ilk = true; S.zar = null; S.ip = ''; kagitIp.son = '';
  k.hidden = false; kur(k); sekmeAc(sek || 'canta'); S.ilk = false;
  $(S.sek === 'kagit' ? '.kg' : '[role=tab][aria-selected=true]').focus({ preventScroll: true });
}
function kapat() {
  if (!S.a) return; surBit(); const a = S.a, o = S.donus;
  if (S.sek === 'defter' && kok.DEFTER) kok.DEFTER.kapat();
  S.a = null; S.no++; if (S.g3) S.g3.calis(false);                     // 3D karakter bellekte kalır: yeniden açınca beklemesin
  document.body.classList.remove('kagidim-acik'); S.kok.hidden = true; S.kok.innerHTML = ''; if (a.kapandi) a.kapandi(); if (o && o.isConnected) o.focus({ preventScroll: true });
}
kok.KARAKTER = { tutus, SIL, ac, kapat, ciz, sekmeAc, acik: () => !!S.a, sekme: () => S.sek, durum: () => S.durum, uc3: () => S.g3, kalite: () => { if (S.g3) S.g3.boyut(); } };
})(typeof window !== 'undefined' ? window : globalThis);
