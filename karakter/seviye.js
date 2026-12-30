/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — SEVİYE ATLAMA (2026-12-30): kahraman ekranının sağ yanı, puanlar karakterin altındaki artılarla
   Yalnızca çizer. Sayılar index.html'deki köprüden gelir (BÖLÜM 8f, lvVeri); hesap ve kayıt BÖLÜM 8c'de (lvIsle).
     SEVIYE.puanlar(v)  altı ana puan, altlarında eksi ve artı (geniş ekranda karakterin altında, dar ekranda panelin içinde)
     SEVIYE.parca(v, dar) → { css seçici: html }: her parça ayrı, değişmeyen yeniden çizilmez
   Basılamayan artı `disabled` değil `aria-disabled`: klavyede odak düğmede kalsın.
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), ic = k => `<svg class="ic" aria-hidden="true"><use href="#${k}"/></svg>`;
const puanlar = v => v.ab.map(a => {
  const p = v.lv.puan && v.lv.puan.ab && v.lv.puan.ab[a.k], n = p ? p.n : 0;
  return `<div class="kac${n ? ' art' : ''}" title="${h(a.en)} (${h(a.tr)})"><small>${h(a.ad)}</small><b>${a.m}</b><small>${n ? `${p.once} → ${a.s}` : a.s}</small>${p ? `<div class="ar"><button data-ke="lv" data-f="puan" data-k="${a.k}" data-n="-1" aria-disabled="${!n}" aria-label="${h(a.tr)}: bir puan geri al">−</button><button data-ke="lv" data-f="puan" data-k="${a.k}" data-n="1" aria-disabled="${!p.art}" aria-label="${h(a.tr)} ${a.s}: bir puan ver">+</button></div>` : ''}</div>`;
}).join('');
const sec = (f, k, on, ad) => `<button data-ke="lv" data-f="${f}" data-k="${h(k)}" aria-pressed="${on}">${ad}</button>`;
function puan(v, dar) {
  const p = v.lv.puan; if (!p) return '';
  const bas = p.lutuf ? 'Destansı lütfun' : 'Ana puanların', yol = p.lutuf ? '' : `<div class="lv-sec">${sec('yol', 'puan', !p.huner, 'Puan dağıt')}${sec('yol', 'huner', p.huner, 'Yerine hüner al')}</div>`;
  const hun = p.huner ? `<select data-kd="huner" aria-label="${p.lutuf ? 'Lütuf seç' : 'Hüner seç'}"><option value="">${p.lutuf ? 'Lütuf seç' : 'Hüner seç'}</option>${p.gruplar.map(([g, l]) => `<optgroup label="${h(g)}">${l.map(x => `<option value="${h(x.k)}"${x.k === p.h ? ' selected' : ''}>${h(x.ad)}</option>`).join('')}</optgroup>`).join('')}<option value="yok"${p.h === 'yok' ? ' selected' : ''}>Listede yok, kendim yazacağım</option></select>${p.d ? `<p>${h(p.d)}</p>` : p.lutuf ? '' : '<p>Hüner, kalıcı bir özel yetenektir. Yeni başlıyorsan puan dağıtmak daha kolaydır.</p>'}` : '';
  const say = p.n ? `<p class="lv-say">${p.kalan ? `${p.kalan === p.n ? '' : 'Kalan: '}${p.kalan} puan${p.kalan === p.n ? 'ın var' : ''}${p.dar ? `<small>${h(p.dar)} için</small>` : ''}` : 'Hepsini dağıttın'}</p>${dar ? `<div class="ke-alti puan" role="group" aria-label="Ana puanların">${puanlar(v)}</div>` : ''}${v.lv.etki.length ? `<ul class="lv-et">${v.lv.etki.map(x => `<li>${h(x)}</li>`).join('')}</ul>` : p.huner ? '' : `<p>${h(p.oneri)} Bonus çift sayılarda artar.</p>`}` : '';
  return `<h2>${bas}</h2>${yol}${hun}${say}`;
}
const can = l => `<h2>Can</h2>${l.can ? `<p class="lv-say">+${l.can.n} can<small>${h(l.can.d)}</small></p>` : `<p>Zarı atarsan masadakiler de görür ve sonuç kesindir. İkisine de CON bonusun (${h(l.con)}) eklenir.</p>`}
  ${l.can && l.can.zar ? '' : `<div class="lv-sec">${l.can ? '' : sec('can', 'sabit', false, `Zarsız ${l.sabit} al`)}<button data-ke="lv" data-f="can" data-k="zar">${h(l.hd)} ${l.can ? 'atmayı dene' : 'at'}</button></div>`}`;
function secim(s) {
  const liste = s.liste.length ? `<select data-kd="sec" data-yol="${h(s.yol)}" aria-label="${h(s.bas)}: listeden seç"><option value="">${s.dug.length ? 'Başka bir silah' : 'Seç'}</option>${s.liste.map(x => `<option value="${h(x.k)}"${x.k === s.v && !s.dug.some(y => y.k === s.v) ? ' selected' : ''}>${h(x.ad)} (${h(x.tr)})</option>`).join('')}</select>` : '';
  return `<div class="lv-s1"><h2>${h(s.bas)}${s.tr ? ` <small>${h(s.tr)}</small>` : ''}${s.sira ? `<small> ${s.sira}</small>` : ''}</h2><p>${h(s.acik)}</p>
    <div class="lv-sec">${s.dug.map(x => `<button data-ke="lv" data-f="sec" data-yer="${h(s.yol)}" data-k="${h(x.k)}" aria-pressed="${x.k === s.v}" title="${h(x.tr)}">${x.ic ? ic(x.ic) : ''}${h(x.ad)}</button>`).join('')}${liste}</div>${s.d ? `<p class="lv-d">${h(s.d)}</p>` : ''}</div>`;
}
const gelen = l => `${l.oz.length || l.kay.length ? '<h2>Kazandıkların</h2>' : ''}${l.kay.length ? `<dl class="lv-ky">${l.kay.map(k => `<div><dt>${h(k.ad)}</dt><dd>${h(k.s)}${k.once ? `<small>önce ${h(k.once)}</small>` : ''}</dd></div>`).join('')}</dl>` : ''}
  ${l.oz.length ? `<ul class="lv-gel">${l.oz.map(x => `<li><h3 lang="en">${h(x.en)} <small lang="tr">${h(x.tr)}</small></h3>${x.son ? `<details><summary>${h(x.ilk)}<span>Devamı</span></summary><p>${h(x.son)}</p></details>` : `<p>${h(x.ilk)}</p>`}</li>`).join('')}</ul>` : ''}
  ${l.sinif ? '' : '<p>Sınıfını Kâğıdım\'daki Hikâye sayfasına yazınca o sınıfın bu seviyede kazandıkları da burada görünür.</p>'}${l.buyu ? `<p class="lv-by">${ic('i-book')}<span>${h(l.buyu)} öğreneceksin. Seviyeyi alınca büyü sayfan açılır, oradan seçersin.</span></p>` : ''}`;
const parca = (v, dar) => ({
  '.lv-bas': `<h1 tabindex="-1">${v.lv.l}. seviye</h1><p>${v.lv.puan && v.lv.puan.n && !dar ? 'Puanlarını karakterinin altındaki artılarla dağıt. ' : ''}${dar ? 'Seçimlerini yap, sonra seviyeyi al.' : 'Soldaki sayılar yeni hâlini gösterir.'}</p>`,
  '.lv-pu': puan(v, dar), '.lv-cn': can(v.lv), '.lv-sc': v.lv.sec.map(secim).join(''), '.lv-gl': gelen(v.lv),
  '.lv-dg': `<button class="al" data-ke="lv" data-f="bitir" aria-disabled="${!v.lv.tamam}">Seviyeyi al</button><button class="ik" data-ke="lvgeri">Sonra</button>`,
  '.lv-ek': h(v.lv.eksik || (v.lv.bos ? 'Seçmediklerini sonra Kâğıdım\'daki Özellikler\'den seçebilirsin.' : 'Hazırsın.')),
});
const iskelet = () => '<div class="ke-lv"><div class="lv-govde"><header class="lv-bas"></header><section class="lv-pu"></section><section class="lv-cn"></section><section class="lv-sc"></section><section class="lv-gl"></section></div><footer><div class="lv-dg"></div><p class="lv-ek" role="status"></p></footer></div>';
kok.SEVIYE = { puanlar, parca, iskelet };
})(typeof window !== 'undefined' ? window : globalThis);
