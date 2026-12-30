/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — DM'İN BİLDİRİSİ (2026-12-31, onaylı "Huzurda" ve "Divan" tasarımları)
   Divan: bütün yolcular yan yana, dört soruyla. Bir ada basınca Huzurda açılır: o yolcunun fermanı.
   Yalnızca çizer. Veriyi ve işleri index.html'deki köprü verir (BÖLÜM 8g):
     S = { veri() → [yolcu], is(ne, pid, x), zar(pid, z) → { ne, top, nasil } ya da null, kapandi() }
   ═══════════════════════════════════════════════════════════════════ */
window.BILDIRI = (() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const sg = n => (n < 0 ? '−' + -n : '+' + n), kucult = s => String(s || '').toLocaleLowerCase('tr');
  const RES = 'masa/bildiri/';
  const SEK = [['sil', 'Silahları'], ['buy', 'Büyüleri'], ['yuk', 'Yükü'], ['bec', 'Becerileri'], ['oz', 'Özellikleri'], ['hik', 'Hikâyesi'], ['def', 'Defteri']];
  const SIRA = ['', 'Birinci', 'İkinci', 'Üçüncü', 'Dördüncü', 'Beşinci', 'Altıncı', 'Yedinci', 'Sekizinci', 'Dokuzuncu', 'Onuncu', 'On birinci', 'On ikinci', 'On üçüncü', 'On dördüncü', 'On beşinci', 'On altıncı', 'On yedinci', 'On sekizinci', 'On dokuzuncu', 'Yirminci'];
  // Divan'ın soruları: [başlık, veriyi alan, tür]  tür 1: artılı sayı, 2: yazı, 3: can
  const bc = k => y => (y.bec.find(b => b.k === k) || {}).b;
  const SORU = {
    fark: ['Kim fark eder?', [['pasif algı', y => y.pas[0]], ['pasif araştırma', y => y.pas[1]], ['pasif sezgi', y => y.pas[2]], ['gizlenme', bc('stealth'), 1]]],
    daya: ['Kim dayanır?', ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA'].map((a, i) => [a, y => y.alti[i].s, 1])],
    kon: ['Kim konuşur?', [['ikna', bc('persuasion'), 1], ['gözdağı', bc('intimidation'), 1], ['aldatma', bc('deception'), 1], ['diller', y => y.dil || 'Yazmamış', 2]]],
    hal: ['Kim ne hâlde?', [['can', y => y.can, 3], ['AC', y => y.ac], ['büyü zorluğu', y => y.dc || ''], ['durumu', y => y.hal.join(', ') || 'İyi', 2]]],
  };
  const HALKA = '<svg viewBox="0 0 100 60" preserveAspectRatio="none" aria-hidden="true"><path vector-effect="non-scaling-stroke" d="M58 5C28 1 5 12 4 31s26 26 52 24 42-13 39-29S66 3 38 8"/></svg>';
  let kat = null, S = null, G = null, tus = null, once = null;         // G: { pid ('' = Divan), sek, soru, xp, xpv }

  const $k = q => kat.querySelector(q);
  const resim = y => (y.resim ? `<img src="${esc(y.resim)}" alt="">` : `<span class="yok" aria-hidden="true">${esc((y.ad[0] || '?').toLocaleUpperCase('tr'))}</span>`);
  const muhur = y => `<img src="${RES}m-${esc(y.muhur)}.webp" alt="">`;

  /* ── Huzurda ── */
  function giris(y) {
    const a = y.soy || y.gec ? `Huzurunuza çıkan bu yolcunun ${[y.soy && `soyu <b>${esc(kucult(y.soy))}</b>`, y.gec && `geçmişi <b>${esc(kucult(y.gec))}</b>`].filter(Boolean).join(', ')}.` : 'Huzurunuza yeni bir yolcu çıktı.';
    return `${a} ${y.sn ? `${SIRA[y.sv] || y.sv + '.'} seviye bir <b>${esc(kucult(y.sn))}</b>.` : 'Sınıfını henüz seçmedi.'}${y.dil ? ` Bildiği diller: ${esc(y.dil)}.` : ''}`;
  }
  const canCubuk = y => `<span class="bl-can"><i class="${y.max && y.can / y.max <= .5 ? 'az' : ''}" style="width:${y.max ? Math.max(0, Math.min(100, y.can / y.max * 100)) : 0}%"></i></span>`;
  const say = y => `<div class="bl-say">
      <dl><div><dt>pasif algı</dt><dd>${y.pas[0]}</dd></div><div><dt>pasif araştırma</dt><dd>${y.pas[1]}</dd></div><div><dt>pasif sezgi</dt><dd>${y.pas[2]}</dd></div></dl>
      <dl><div><dt>can${y.gecici ? `, +${y.gecici} geçici` : ''}${canCubuk(y)}</dt><dd>${y.can}<small> / ${y.max}</small></dd></div><div><dt title="Armor Class: ona vurmak için tutturulması gereken sayı">AC</dt><dd>${y.ac}</dd></div>${y.dc ? `<div><dt title="Büyüsüne karşı atılan kurtarma zarının tutturması gereken sayı">büyü zorluğu</dt><dd>${y.dc}</dd></div>` : ''}</dl></div>`;
  const zarDug = (z, n, ad, ek = '') => `<button class="bl-z${ek}" data-b="z:${z}" title="${esc(ad)}: onun adına gizli zar at">${n}</button>`;
  const alti = y => `<table class="bl-alti"><thead><tr><td></td>${y.alti.map(a => `<th scope="col" title="${esc(a.tr)}">${a.k.toUpperCase()}</th>`).join('')}</tr></thead><tbody>
      <tr><th scope="row">zar</th>${y.alti.map(a => `<td>${zarDug('ability:' + a.k, sg(a.m), a.tr)}</td>`).join('')}</tr>
      <tr class="krt"><th scope="row">kurtarma</th>${y.alti.map(a => `<td>${zarDug('save:' + a.k, sg(a.s), a.tr + ' kurtarma' + (a.y ? ' (yetkin)' : ''), a.y ? ' iyi' : '')}</td>`).join('')}</tr></tbody></table>`;
  const becDug = b => `<button class="bl-bc" data-b="z:skill:${b.k}" title="${esc(b.tr)}: onun adına gizli zar at"><span lang="en">${esc(b.en)}</span><small>${esc(b.tr)}</small><b>${sg(b.b)}</b></button>`;
  const enIyi = y => y.bec.filter(b => b.b > 0).sort((a, b) => b.l - a.l || b.b - a.b).slice(0, 4).sort((a, b) => b.b - a.b);
  const el = (bas, s) => (s ? `<section><h3>${bas}</h3><p class="bl-el">${esc(s)}</p></section>` : '');
  const satir = (a, b, tr) => `<li><span${tr === undefined ? '' : ' lang="en"'}>${esc(a)}${tr ? ` <small lang="tr">${esc(tr)}</small>` : ''}</span><b>${esc(b)}</b></li>`;
  const bos = s => `<p class="bl-bos">${s}</p>`;
  function icerik(y, k) {
    if (k === 'sil') return y.sil.length ? `<ul>${y.sil.map(a => satir(a.ad, [a.b, a.d].filter(Boolean).join(', '))).join('')}</ul>` : bos('Yanında silah yok.');
    if (k === 'buy') return y.buy.length || y.yuva.length ? `${y.yuva.length ? `<p class="bl-yuva">Kalan yuvaları: ${y.yuva.map(v => `${v.s}. seviye <b>${v.k} / ${v.t}</b>`).join(', ')}</p>` : ''}<ul>${y.buy.map(b => satir(b.ad, b.s ? b.s + '. seviye' : 'cantrip', b.tr || '')).join('')}</ul>` : bos('Büyü bilmiyor.');
    if (k === 'yuk') return `<ul>${y.yuk.map(e => satir(e.ad, e.n, e.tr || '')).join('')}${satir('Kesesi', y.altin)}</ul>`;
    if (k === 'bec') return `<div class="bl-becler">${y.bec.map(becDug).join('')}</div>`;
    if (k === 'oz') return y.oz.length ? `<ul class="oz">${y.oz.map(o => `<li><span lang="en">${esc(o.ad)}</span><small>${esc(o.d)}</small></li>`).join('')}</ul>` : bos('Kâğıdında yazılı bir özellik yok.');
    if (k === 'hik') return y.ulku || y.gorunus || y.hikaye ? `<div class="bl-hik">${el('Ülküsü', y.ulku)}${el('Görünüşü', y.gorunus)}${el('Geçmişi', y.hikaye)}</div>` : bos('Hikâyesini henüz yazmadı.');
    return y.def.length ? y.def.map(g => `<section class="bl-gun"><h3>${g.n}. gün</h3>${g.l.map(m => `<p class="bl-el">${esc(m)}</p>`).join('')}</section>`).join('') : bos('Defterinden sana henüz bir satır açmadı.');
  }
  function huzurda(y) {
    if (!y.var) return `<div class="bl-bekle"><h2 tabindex="-1">${esc(y.ad)}</h2><p>Kâğıdı henüz gelmedi. Karakterini seçince burada okursun.</p></div>`;
    const soz = el('Kendi ağzından', y.kis) + el('Bağı', y.bag) + el('Kusuru', y.kus);
    return `<div class="bl-huzur">
      <aside class="bl-sol"><div class="bl-res">${resim(y)}<span class="mhr">${muhur(y)}</span></div><div class="bl-soz" tabindex="0" aria-label="Kendi sözleri">${soz || '<p class="bl-bos">Kendini anlatan bir satır yazmadı.</p>'}</div></aside>
      <div class="bl-sag">
        <header><h2 tabindex="-1"${y.ad.length > 18 ? ' class="uzun"' : ''}>${esc(y.ad)}</h2><p class="bl-oy">${esc(y.oy)} oynuyor${y.bagli ? '' : ', şu an masada değil'}</p><p class="bl-giris">${giris(y)}</p>${y.hal.length ? `<p class="bl-hal">Şu an: ${esc(y.hal.join(', '))}</p>` : ''}</header>
        ${say(y)}${alti(y)}
        <section class="bl-eniyi"><h3>En iyi yaptıkları</h3><div>${enIyi(y).map(becDug).join('') || bos('Yetkin olduğu bir beceri yok.')}</div></section>
        <section class="bl-alt"><div class="bl-sek" role="tablist" aria-label="Kâğıdının geri kalanı">${SEK.map(([k, a]) => `<button role="tab" id="blS-${k}" aria-controls="blIc" aria-selected="${k === G.sek}" tabindex="${k === G.sek ? 0 : -1}" data-b="sek:${k}">${a}${k === 'def' && y.def.length ? ` (${y.def.reduce((n, g) => n + g.l.length, 0)})` : ''}</button>`).join('')}</div>
          <div class="bl-icerik" id="blIc" role="tabpanel" tabindex="0" aria-labelledby="blS-${G.sek}">${icerik(y, G.sek)}</div></section>
      </div></div>`;
  }

  /* ── Divan ── */
  function divan(l) {
    const [, S_] = SORU[G.soru], v = l.filter(y => y.var), hal = G.soru === 'hal';
    const en = S_.map(([, f, t]) => { if (hal || t === 2) return null; const s = v.map(f), b = Math.max(...s); return s.some(x => x !== b) ? b : null; });   // hepsi aynıysa kimse işaretlenmez
    const oran = y => (y.max ? y.can / y.max : 1), dizi = [...v].sort((a, b) => (hal ? oran(a) - oran(b) : S_[0][1](b) - S_[0][1](a))).concat(l.filter(y => !y.var));
    const hucre = y => S_.map(([ad, f, t], j) => { const x = f(y); if (t === 2) return `<td class="yz" data-ad="${ad}">${esc(x)}</td>`;
      const s = x === '' ? '<small>yok</small>' : t === 1 ? sg(x) : t === 3 ? `${x}<small> / ${y.max}</small>${canCubuk(y)}` : x;
      return `<td data-ad="${ad}">${en[j] !== null && x === en[j] ? `<span class="en">${s}${HALKA}<span class="bl-gz">, en iyisi</span></span>` : s}</td>`; }).join('');
    return `<div class="bl-divan"><h2 class="bl-gz" tabindex="-1">Bütün yolcular</h2>
      <div class="bl-soru" role="group" aria-label="Neye bakıyorsun?">${Object.entries(SORU).map(([k, a]) => `<button data-b="soru:${k}" aria-pressed="${k === G.soru}">${a[0]}</button>`).join('')}</div>
      <div class="bl-kay" tabindex="0" aria-label="Yolcuların tablosu">${l.length ? `<table class="bl-sira n${S_.length}"><thead><tr><th scope="col">Yolcu</th>${S_.map(s => `<th scope="col">${s[0]}</th>`).join('')}</tr></thead><tbody>${dizi.map(y => `<tr${y.bagli ? '' : ' class="yok"'}><th scope="row"><button class="bl-kim" data-b="ac:${esc(y.pid)}" title="Fermanını aç">${resim(y)}<span><b>${esc(y.ad)}</b><small>${esc([[y.soy, kucult(y.sn)].filter(Boolean).join(' '), y.oy].filter(Boolean).join(', '))}${y.bagli ? '' : ', masada değil'}</small></span></button></th>${y.var ? hucre(y) : `<td class="yz" colspan="${S_.length}">Kâğıdı henüz gelmedi.</td>`}</tr>`).join('')}</tbody></table>`
        : '<div class="bl-bekle"><p>Henüz kimse katılmadı. Masa kodunu oyuncularına gönder; geldikçe adları buraya yazılır.</p></div>'}</div>
      ${v.length ? `<p class="bl-not">${hal ? 'En yaralı olan en üstte.' : v.length > 1 ? 'Halka içindeki, o işte en iyi olan. Oyuncuya sormadan bakarsın.' : 'Oyuncuya sormadan bakarsın.'} Ada basınca fermanı açılır.</p>` : ''}</div>`;
  }

  /* ── Alttaki işler ── */
  const xpForm = kime => `<form data-xp><label>${kime} kaç XP?<input type="number" name="xp" min="1" max="100000" inputmode="numeric" data-b="xpv" value="${esc(G.xpv)}"></label><button data-b="xp-ver">Ver</button><button type="button" data-b="xp">Vazgeç</button></form>`;
  function isler(y, l) {
    const don = '<button data-b="kapat">Masaya dön<kbd>Esc</kbd></button>';
    if (G.xp) return xpForm(y ? esc(y.ad) + ' için' : 'Herkese');
    if (y) return `${y.bagli && y.var ? `<button data-b="is:zar">Zar iste</button><button data-b="is:fis">Fısılda</button><button data-b="is:esya">Eşya ver</button><button data-b="is:ilham">${y.ilham ? 'İlhamı geri al' : 'İlham ver'}</button><button data-b="xp">XP ver</button>` : ''}<button class="ayri" data-b="divan">Hepsini yan yana gör</button>${don}`;
    return `${l.some(x => x.bagli) ? '<button data-b="is:zar">Hepsinden zar iste</button><button data-b="xp">Hepsine XP ver</button>' : ''}${don}`;
  }

  function ciz(yeni) {
    if (!kat) return;
    const l = S.veri(), y = G.pid ? l.find(x => x.pid === G.pid) : null;
    if (G.pid && !y) G.pid = '';                                       // masadan ayrıldı: Divan'a dönülür
    const a = document.activeElement, od = kat.contains(a) ? a.dataset.b || (a.id === 'blIc' ? '#' : '') : null, kay = ['.bl-sag', '.bl-soz', '.bl-kay', '.bl-ic'].map(q => [q, ($k(q) || {}).scrollTop]);
    $k('.bl-muh').innerHTML = l.length > 1 && y ? l.map(x => `<button data-b="ac:${esc(x.pid)}" aria-pressed="${x === y}">${muhur(x)}<span>${esc(x.ad)}</span></button>`).join('') : '';
    const ic = $k('.bl-ic'); ic.innerHTML = y ? huzurda(y) : divan(l);
    $k('.bl-is').innerHTML = isler(y, l);
    $k('.bl-kagit').setAttribute('aria-label', y ? `${y.ad} için ferman` : 'Divan: bütün yolcular');
    kat.dataset.g = y ? 'huzur' : 'divan';
    if (yeni) { ic.classList.remove('yeni'); void ic.offsetWidth; ic.classList.add('yeni'); ic.scrollTop = 0; }
    else kay.forEach(([q, t]) => { const e = $k(q); if (e && t) e.scrollTop = t; });
    if (od !== null) { const e = yeni === 'odak' ? null : od === '#' ? $k('#blIc') : od && [...kat.querySelectorAll('[data-b]')].find(x => x.dataset.b === od); (e || $k('.bl-ic h2')).focus({ preventScroll: true }); }
  }
  // Uzun bir sekme sığmıyorsa sayfa sekmelerin başına kayar, liste bütün boyuyla görünür
  function gor() {
    const p = [$k('.bl-sag'), $k('.bl-ic')].find(e => e && e.scrollHeight > e.clientHeight + 4), a = $k('.bl-alt'); if (!p || !a) return;
    p.scrollTo({ top: p.scrollTop + a.getBoundingClientRect().top - p.getBoundingClientRect().top - 4, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
  }
  function sonuc(r) { const z = $k('.bl-zar'); z.innerHTML = r ? `<b>${esc(r.top)}</b><span>${esc(r.ne)}<small>${esc(r.nasil)}. Oyuncular sayıyı görmez.</small></span>` : ''; z.classList.toggle('on', !!r); }

  function bas(b) {
    const [ne, ...r] = b.split(':'), x = r.join(':');
    if (ne !== 'z') sonuc(null);
    if (ne === 'kapat') kapat();
    else if (ne === 'ac') { G.pid = x; G.xp = false; ciz('odak'); S.is('cevir'); }
    else if (ne === 'divan') { G.pid = ''; G.xp = false; ciz('odak'); S.is('cevir'); }
    else if (ne === 'sek') { G.sek = x; ciz(); gor(); }
    else if (ne === 'soru') { G.soru = x; ciz(); }
    else if (ne === 'z') sonuc(S.zar(G.pid, x));
    else if (ne === 'xp') { G.xp = !G.xp; G.xpv = ''; ciz(); const i = $k(G.xp ? '[name=xp]' : '[data-b=xp]'); if (i) i.focus({ preventScroll: true }); }
    else if (ne === 'is') S.is(x, G.pid);
  }

  function ac(k, ayar, pid) {
    if (kat) kapat();
    kat = k; S = ayar; G = { pid: pid || '', sek: 'sil', soru: 'fark', xp: false, xpv: '' }; once = document.activeElement;
    kat.innerHTML = `<div class="bl-perde"></div><nav class="bl-muh" aria-label="Yolcular"></nav><section class="bl-kagit"><div class="bl-zemin"></div><div class="bl-ic"></div></section><div class="bl-zar" role="status"></div><div class="bl-is"></div>`;
    kat.onclick = e => { const b = e.target.closest('[data-b]'); if (b && kat.contains(b) && b.tagName === 'BUTTON' && b.dataset.b !== 'xp-ver') bas(b.dataset.b); else if (e.target.classList.contains('bl-perde')) kapat(); };
    kat.oninput = e => { if (e.target.name === 'xp') G.xpv = e.target.value; };
    kat.onsubmit = e => { e.preventDefault(); if (S.is('xp', G.pid, G.xpv) !== false) { G.xp = false; G.xpv = ''; ciz(); const d = $k('[data-b=xp]'); if (d) d.focus({ preventScroll: true }); } };
    tus = e => {
      if (e.cancelBubble || document.querySelector('.modal:not([hidden])')) return;   // üstte açılan pencerenin (Zar iste, Eşya ver) tuşları kendisinin; Esc onu kapattıysa ferman kalır
      if (e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); if (G.xp) bas('xp'); else kapat(); return; }
      if (e.target.getAttribute && e.target.getAttribute('role') === 'tab' && ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) {
        const n = SEK.findIndex(s => s[0] === G.sek), i = e.key === 'Home' ? 0 : e.key === 'End' ? SEK.length - 1 : (n + (e.key === 'ArrowRight' ? 1 : -1) + SEK.length) % SEK.length;
        e.preventDefault(); bas('sek:' + SEK[i][0]); $k('#blS-' + SEK[i][0]).focus(); return;
      }
      if (e.key !== 'Tab') return;
      const l = [...kat.querySelectorAll('button,input,[tabindex="0"]')].filter(x => x.tabIndex >= 0 && x.offsetParent), i = l.indexOf(document.activeElement);
      if (e.shiftKey ? i <= 0 : i === l.length - 1 || i < 0) { e.preventDefault(); l[e.shiftKey ? l.length - 1 : 0].focus(); }
    };
    document.addEventListener('keydown', tus, true);
    kat.hidden = false; ciz(); $k('.bl-ic h2').focus({ preventScroll: true });
  }
  function kapat() {
    if (!kat) return;
    const k = kat, s = S, o = once; document.removeEventListener('keydown', tus, true);
    k.hidden = true; k.innerHTML = ''; k.onclick = k.oninput = k.onsubmit = null; kat = S = G = tus = once = null;
    s.kapandi(); if (o && o.isConnected && o.focus) o.focus({ preventScroll: true });
  }
  return { ac, kapat, ciz: () => ciz(), acik: () => !!kat, kim: () => (G ? G.pid : '') };
})();
