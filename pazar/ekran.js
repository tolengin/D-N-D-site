/* KERVANSARAY — PAZAR EKRANI (window.PAZAR; 2026-12-31, onaylı taslak). Çarşı (satıcılar yan yana) ve tezgâh (mallar, terazi, tek hesap).
   Oyunu ve ağı tanımaz: her şeyi index.html BÖLÜM 10g'nin verdiği köprüden (K) okur, her işi ona yaptırır. Kurallar pazar/veri.js'te, resimler masa/pazar/ içinde.
   Oyuncu: mala basar, kefeye uçar; çantasından satar; pazarlık eder; el sıkışır, hesap DM'e gider. DM: mal koyar, gizli tutar, tanıtır, fiyat ve adet değiştirir, hesabı onaylar.
   Ölçü birimi --u: sahnenin yüzde biri. Ekran hangi boyda olursa olsun mallar tezgâhtaki yerinde kalır. */
(() => {
const P = window.PVERI, KLASOR = 'masa/pazar/', yum = () => !matchMedia('(prefers-reduced-motion:reduce)').matches;
const esc = s => String(s ?? '').replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m])), u = n => `calc(${(+n).toFixed(3)}*var(--u))`;
const cz = d => `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
const IK = { eksi: cz('M3 8h10'), arti: cz('M3 8h10M8 3v10'), geri: cz('M10 3 5 8l5 5'), kapa: cz('M3.5 3.5l9 9M12.5 3.5l-9 9'), gizli: cz('M2 8s2.2-4 6-4 6 4 6 4-2.2 4-6 4-6-4-6-4zM2.5 13.5l11-11'), goz: cz('M2 8s2.2-4 6-4 6 4 6 4-2.2 4-6 4-6-4-6-4zM8 6.4a1.6 1.6 0 1 0 0 3.2 1.6 1.6 0 0 0 0-3.2z') };
/* para: 1 altın = 100 */
const para = c => { c = Math.round(Math.abs(c)); const g = Math.floor(c / 100), s = Math.floor(c % 100 / 10), b = c % 10; return [g && g.toLocaleString('tr-TR') + ' altın', s && s + ' gümüş', b && b + ' bakır'].filter(Boolean).join(' ') || '0 altın'; };
const sayi = v => { const n = parseFloat(String(v).replace(',', '.')); return Number.isFinite(n) ? n : 0; };
const OLCU = { sira: [23.9, 36.8], ter: { ayak: { e: 262, b: 453, mil: [131, 88.4] }, kol: { e: 910, b: 61, orta: [455, 32.5], sag: [892, 38.8] }, kefe: { e: 368, b: 296, tepe: [184, 7.1], zemin: 263.3 } } };

let K = null, kap = null, S = null, zam = {};
const $ = s => kap.querySelector(s), yeniS = () => ({ d: '', sec: '', bak: '', tan: '', sekme: '', mod: 'gez', yol: 'persuasion', al: {}, ver: {}, soz: null, kim: 'ben', para: false, zar: null, ara: '', kat: '', prt: '1', gizKoy: true, sil: '', pid: '', karsi: null, oldu: '' });
const D = () => (K ? K.dukkanlar().find(d => d.id === S.d) : null), dm = () => K.dm(), malBul = (d, k) => d && d.mallar.find(m => m.k === k), CN = () => K.canta(), cBul = ad => CN().find(x => x.ad === ad);
const rs = (e, ek = '') => { const r = P.resim(e); return r ? `<img class="rs" src="${KLASOR}e-${r}.webp" alt="" draggable="false" ${ek}>` : `<svg class="rs cizik" aria-hidden="true" ${ek}><use href="#e-${esc((e && e.ic) || 'kese')}"/></svg>`; };
const kisiAd = d => d.satici || P.adi(d), ilkAd = d => kisiAd(d), tavir = d => (dm() ? d.tavir : d.zar ? (d.zar.ok ? 'hosnut' : 'kirgin') : d.tavir);

/* ───────── hesap ───────── */
function hes(d) {
  if (dm()) { const b = bekleyen(d); return b ? { al: b.al, ver: b.ver, net: b.net, dm: b } : { al: [], ver: [], net: 0 }; }
  const b = K.bekleyen(); if (b && b.d === d.id) return { al: b.al, ver: b.ver, net: b.net, kese: b.kim === 'parti' ? K.parti() : K.kese(), bekle: b, eksik: 0, mEksik: 0 };
  const al = Object.entries(S.al).map(([k, n]) => { const m = malBul(d, k); return m && { k, n, cp: m.cp }; }).filter(Boolean), ver = Object.entries(S.ver).map(([ad, n]) => { const c = cBul(ad); return c && { ad, k: c.k, n, cp: c.birim }; }).filter(Boolean);
  const tA = al.reduce((t, x) => t + x.cp * x.n, 0), tV = ver.reduce((t, x) => t + x.cp * x.n, 0), h = P.hesap(tA, tV, d.zar && d.zar.ok && !d.zar.bitti ? d.zar.yuz : 0), net = S.soz === null ? h.net : P.sik(S.soz, h.en, h.net), kese = S.kim === 'parti' ? K.parti() : K.kese();
  return { al, ver, liste: h.net, en: h.en, net, kese, eksik: Math.max(0, net - kese), mEksik: d.kese === null ? 0 : Math.max(0, -net - d.kese), bos: !al.length && !ver.length };
}
const bekleyen = d => { const l = K.bekleyenler(d.id); return l.find(x => x.pid === S.pid) || l[0] || null; };
const kalan = m => (m.stok === null ? Infinity : m.stok - (S.al[m.k] || 0));
function temizle(d) {                                                  // stok ya da çanta değişmiş olabilir: kefede olmayan mal kalmasın
  Object.keys(S.al).forEach(k => { const m = malBul(d, k); if (!m || (m.stok !== null && m.stok <= 0)) delete S.al[k]; else if (m.stok !== null) S.al[k] = Math.min(S.al[k], m.stok); });
  Object.keys(S.ver).forEach(a => { const c = cBul(a); if (!c) delete S.ver[a]; else S.ver[a] = Math.min(S.ver[a], c.n); });
}

/* ───────── çarşı ───────── */
function carsiCiz() {
  const l = K.dukkanlar(), D_ = dm();
  return `<section class="carsi"><header><h1>Çarşı</h1><p>${D_ ? 'Bir satıcıya bas, tezgâhını düzenle. Kapalı tezgâhı oyuncular görmez.' : l.length ? 'Kimin tezgâhına gidiyorsun?' : 'Şu an açık tezgâh yok.'}</p></header>
    <div class="saf${l.length > 6 ? ' cok' : ''}">${l.map(d => `<div class="kk"><button class="kisi${D_ && !d.acik ? ' kapali' : ''}" data-git="${esc(d.id)}"><span class="kr"><img src="${KLASOR}${P.yuzu(d)}-${tavir(d)}.webp" alt="" draggable="false"></span><b>${esc(ilkAd(d))}</b><span>${esc(d.ad)}</span>${D_ ? `<small>${d.acik ? 'Açık' : 'Kapalı'}, ${d.mallar.length} mal${K.bekleyenler(d.id).length ? ', <i>hesap bekliyor</i>' : ''}</small>` : `<small>${d.zar ? (d.zar.ok ? 'Bugün aranız iyi' : 'Bugün sana kırgın') : d.zd ? 'Pazarlık hakkın var' : 'Pazarlık etmez'}</small>`}</button>${D_ ? `<button class="sl${S.sil === d.id ? ' emin' : ''}" data-sil="${esc(d.id)}" aria-label="${esc(ilkAd(d))}: ${S.sil === d.id ? 'silmek için bir daha bas' : 'satıcıyı sil'}">${S.sil === d.id ? 'Gerçekten sil' : 'Sil'}</button>` : ''}</div>`).join('')}</div>
    ${D_ ? `<div class="yeni"><h2>${l.length ? 'Yeni satıcı' : 'İlk satıcını çağır'}</h2><div class="turler">${Object.entries(P.TUR).map(([k, t]) => `<div><b>${t.ad}</b><small>${t.yeni}</small><span class="sr"><button class="dg" data-yeni="${k}:e"${l.length >= 12 ? ' disabled' : ''}>Erkek</button><button class="dg" data-yeni="${k}:k"${l.length >= 12 ? ' disabled' : ''}>Kadın</button></span></div>`).join('')}</div></div>` : ''}</section>`;
}
/* ───────── tezgâh ───────── */
function malCiz(d) {
  const l = d.mallar.filter(m => m.raf).slice(0, P.RAF_EN), D_ = dm();
  $('#pz-mallar').innerHTML = l.map((m, i) => {
    const e = K.esya(m.k), r = P.resim(e), b = P.boy(r), k = kalan(m), yok = k <= 0, y = OLCU.sira[i < 6 ? 0 : 1], x = 36.6 + (i % 6) * 10.15, n = S.al[m.k] || 0;
    const alt = D_ ? `${para(m.cp)}<small>${m.stok === null ? ', bol' : `, ${m.stok} tane`}</small>` : yok ? (n ? 'senin kefende' : 'tükendi') : para(m.cp) + (k === 1 ? '<small>, son 1</small>' : '');
    return `<button class="mal${yok && !D_ ? ' yok' : ''}${m.giz ? ' giz' : ''}${S.sec === m.k || S.tan === m.k ? ' sec' : ''}${S.tan === m.k && S.yeniTan ? ' geldi' : ''}" data-mal="${esc(m.k)}" style="left:${u(x)};top:${u(y - 12.6)}"${yok && !D_ ? ' aria-disabled="true"' : ''}>${rs(e, `style="height:${u(b)};bottom:${u(3.35 - b * .06)}"`)}<span class="etk"><b>${esc(e.ad)}</b><span>${m.giz ? `${IK.gizli}gizli` : alt}</span></span></button>`;
  }).join('');
}
function terKur() {
  const t = OLCU.ter, s = 9.6 / t.ayak.b, px = n => u(n * s), X = 17, Y = t.ayak.mil[1] * s, L = (t.kol.sag[0] - t.kol.orta[0]) * s, f = t.kefe, im = (ad, p, [ox, oy], ek = '') => `<img src="${KLASOR}terazi-${ad}.webp" alt="" style="width:${px(p.e)};height:${px(p.b)};left:${u(X - ox * s)};top:${u(Y - oy * s)};${ek}">`;
  $('#pz-ter').innerHTML = im('ayak', t.ayak, t.ayak.mil) + im('kol', t.kol, t.kol.orta, `transform-origin:${px(t.kol.orta[0])} ${px(t.kol.orta[1])};rotate:var(--pza)`) + [['ver', -1], ['al', 1]].map(([k, y]) => `<div class="kefe" id="pz-k-${k}" style="left:${u(X + y * L - f.tepe[0] * s)};top:${u(Y + (t.kol.sag[1] - t.kol.orta[1] - f.tepe[1]) * s)};width:${px(f.e)};height:${px(f.b)};transform:translate(calc((cos(var(--pza)) - 1)*${(y * L).toFixed(3)}*var(--u)),calc(sin(var(--pza))*${(y * L).toFixed(3)}*var(--u)))"><div class="yuk" style="left:${px(34)};width:${px(f.e - 68)};bottom:${px(f.b - f.zemin + 7)}"></div><img src="${KLASOR}terazi-kefe.webp" alt=""></div>`).join('');
}
const yigin = c => [['altin', Math.floor(c / 100)], ['gumus', Math.floor(c % 100 / 10)], ['bakir', c >= 100 ? 0 : c % 10]].filter(x => x[1]).map(([a]) => `<span class="pr"><img src="${KLASOR}e-${a}.webp" alt=""></span>`).join('');
function terCiz(d) {
  const h = hes(d), geri = !dm() && !h.bekle, pr = S.para || dm() || h.bekle;
  [['al', h.al], ['ver', h.ver]].forEach(([k, l]) => {
    const parali = pr && (k === 'ver' ? h.net > 0 : h.net < 0), kg = k === 'ver' ? h.net - (h.eksik || 0) : -h.net - (h.mEksik || 0);
    $(`#pz-k-${k} .yuk`).innerHTML = l.map(x => { const e = x.k ? K.esya(x.k) : { ic: 'kese' }, ad = x.gor || x.ad || e.ad; return `<${geri ? 'button' : 'span'} class="kf" ${geri ? `data-geri="${k}:${esc(k === 'al' ? x.k : x.ad)}" aria-label="${esc(ad)}, geri al"` : ''} title="${esc(ad)}${x.n > 1 ? ' × ' + x.n : ''}${geri ? ': geri al' : ''}">${rs(e)}${x.n > 1 ? `<i>${x.n}</i>` : ''}</${geri ? 'button' : 'span'}>`; }).join('') + (parali ? yigin(kg) : '');
  });
  const t = pr ? (h.net > 0 ? h.eksik || 0 : -(h.mEksik || 0)) : h.net, top = [...h.al, ...h.ver].reduce((a, x) => a + x.cp * x.n, 0);
  $('#pz-ter').style.setProperty('--pza', (top ? Math.max(-1, Math.min(1, t / Math.max(300, top * .5))) * (t ? 6.5 : 0) + (t ? Math.sign(t) * 2 : 0) : 0) + 'deg');
}
function tart() { S.para = false; clearTimeout(zam.para); const d = D(); if (!d) return; terCiz(d); zam.para = setTimeout(() => { if (!K) return; S.para = true; const o = D(); if (o) terCiz(o); }, yum() ? 620 : 0); }

function hesCiz(d) {
  const el = $('#pz-hes'), h = hes(d);
  if (dm()) {
    const l = K.bekleyenler(d.id), b = h.dm;
    if (!b) { el.innerHTML = `<div class="tutar">Bekleyen hesap yok</div><div class="alt">${d.kimler.length ? esc(d.kimler.map(x => x.ad).join(', ')) + ' tezgâhta.' : 'Biri el sıkışınca burada görürsün.'}</div>`; return; }
    const kim = l.length > 1 ? `<span class="secim">${l.map(x => `<button data-pid="${esc(x.pid)}" aria-pressed="${x === b}">${esc(x.kimAd)}</button>`).join('')}</span>` : '';
    if (b.karsi !== undefined) { el.innerHTML = `${kim}<div class="tutar">${b.karsi >= 0 ? para(b.karsi) + ' istedin' : para(b.karsi) + ' verdin'}</div><div class="alt">${esc(b.kimAd)} düşünüyor.</div>`; return; }
    const f = b.net - b.liste, dgz = b.ver.filter(x => !x.cp).map(x => x.gor), tur = !b.net && dgz.length ? `${esc(b.kimAd)} fiyat bekliyor` : b.net >= 0 ? `${esc(b.kimAd)} ${para(b.net)} veriyor` : `${esc(b.kimAd)} ${para(b.net)} istiyor`;
    el.innerHTML = S.mod === 'karsi' ? `${kim}<div class="tutar kc">${tur}</div><div class="yaz"><label>${b.liste < 0 || !b.al.length ? 'Vereceğin' : 'İstediğin'} <input id="pz-kr" inputmode="decimal" value="${Math.abs(b.liste) / 100}"> altın</label></div><div class="sr"><button class="dg" data-i="gez">Vazgeç</button><button class="dg ana" data-i="karsi-de">Bunu söyle</button></div>`
      : `${kim}<div class="tutar">${tur}</div><div class="alt">${dgz.length ? `${esc(dgz.join(', '))}: fiyatı yok, sen söyle. ` : ''}${b.kim === 'parti' ? 'Parti kesesinden' : 'Kendi kesesinden'}${f ? `, etiketi ${para(b.liste)}` : ', etiket fiyatı'}</div><div class="sr"><button class="dg" data-i="red">Geri çevir</button><button class="dg" data-i="karsi">Fiyat söyle</button><button class="dg ana" data-i="ok">Onayla</button></div>`;
    return;
  }
  const b = h.bekle;
  if (b && b.karsi !== undefined) { el.innerHTML = `<div class="tutar">${b.karsi >= 0 ? `${para(b.karsi)} istiyor` : `${para(b.karsi)} veriyor`}</div><div class="alt">Sen ${para(b.net)} demiştin.${b.karsi > h.kese ? '<span class="kot">Kesende bu kadar yok.</span>' : ''}</div><div class="sr"><button class="dg" data-i="cevap-hayir">Olmaz</button><button class="dg ana" data-i="cevap-evet"${b.karsi > h.kese ? ' disabled' : ''}>Kabul</button></div>`; return; }
  if (b) { el.innerHTML = `<div class="tutar">${b.net >= 0 ? para(b.net) + ' vereceksin' : para(b.net) + ' alacaksın'}</div><div class="alt">El sıkıştın, DM’in onayı bekleniyor.</div><div class="sr"><button class="dg" data-i="geri-cek">Elini geri çek</button></div>`; return; }
  const baska = K.bekleyen(), t = h.bos ? 'Kefeler boş' : h.eksik ? `${para(h.net)} gerek` : h.net > 0 ? `${para(h.net)} vereceksin` : h.net < 0 ? `${para(h.net)} alacaksın` : h.ver.some(x => !x.cp) ? 'Fiyatı satıcı söyleyecek' : 'Başa baş, para çıkmıyor';
  const degersiz = h.ver.some(x => !x.cp), alt = h.bos ? `Kesende ${para(K.kese())} var.` : h.eksik ? `<span class="kot">${para(h.eksik)} eksik.</span>` : h.mEksik ? `<span class="kot">Satıcının kesesi yetmez, ${para(h.mEksik)} eksik. Yerine mal al.</span>` : degersiz ? 'Fiyatı yazılı olmayan malına satıcı değer biçecek.' : baska ? '<span class="kot">Öbür tezgâhtaki hesabın bekliyor.</span>' : `Kesede ${para(h.kese - h.net)} ${h.net < 0 ? 'olur' : 'kalır'}.`;
  const hak = d.zd && !d.zar, neden = !d.zd ? 'Bu satıcı pazarlık etmez' : d.zar ? 'Bugünkü zarını attın' : h.bos ? 'Önce kefeye bir şey koy' : 'Günde bir zar';
  el.innerHTML = `<div class="tutar">${t}</div><div class="alt"><span>${alt}</span>${!h.bos ? `<span class="secim"><button data-kim="ben" aria-pressed="${S.kim === 'ben'}">Kendi kesem</button><button data-kim="parti" aria-pressed="${S.kim === 'parti'}">Parti kesesi</button></span>` : ''}</div><div class="sr"><button class="dg" data-i="bosalt"${h.bos ? ' disabled' : ''}>Kefeleri boşalt</button><button class="dg" data-i="pazarlik" title="${neden}"${h.bos || !hak ? ' disabled' : ''}>Pazarlık et</button><button class="dg ana" data-i="sikis"${h.bos || h.eksik || h.mEksik || baska ? ' disabled' : ''}>El sıkış</button></div>`;
}

/* ───────── sol: satıcı konuşur (DM'de: satıcının ya da malın ayarı) ───────── */
const neHTML = e => `<div class="ne">${e.anlat.map(([b, y]) => `<p>${b ? `<b>${esc(b)}</b> ` : ''}${esc(y)}</p>`).join('')}</div>`;
function solCiz(d) {
  const el = $('#pz-sol'), id = S.bak || S.tan || S.sec, m = malBul(d, id);
  if (dm()) {
    const s = malBul(d, S.sec);
    if (S.bak && S.bak !== S.sec) { const e = K.esya(S.bak); el.innerHTML = `<div class="bs"><h2>${esc(e.ad)}</h2><b class="fy">${para(m ? m.cp : e.cp)}</b></div>${neHTML(e)}`; return; }   // üstüne gelince: ne işe yarar
    if (s) {
      const e = K.esya(s.k);
      el.innerHTML = `<div class="bs"><h2>${esc(e.ad)}</h2><button class="dg" data-i="birak">Tamam</button></div>${neHTML(e)}<div class="ay"><button data-f="-1" aria-label="Fiyatı düşür">${IK.eksi}</button><input id="pz-f" inputmode="decimal" value="${s.liste / 100}" aria-label="Fiyat, altın"><i>altın</i><button data-f="1" aria-label="Fiyatı artır">${IK.arti}</button><u></u><button data-n="-1" aria-label="Adedi azalt">${IK.eksi}</button><input id="pz-n" inputmode="numeric" value="${s.stok === null ? '' : s.stok}" placeholder="bol" aria-label="Adet, boşsa sınırsız"><i>tane</i><button data-n="1" aria-label="Adedi artır">${IK.arti}</button></div>
        <div class="sr">${s.giz ? `<button class="dg ana" data-i="tanit"${d.acik ? '' : ' title="Tezgâh kapalı: oyuncular açılınca görür"'}>${d.acik ? 'Tanıt' : 'Gizliden çıkar'}</button>` : `${d.acik ? '<button class="dg" data-i="tanit">Göster</button>' : ''}<button class="dg" data-i="sakla">Gizle</button>`}<button class="dg" data-i="raf"${!s.raf && P.rafDolu({ esya: Object.fromEntries(d.mallar.map(x => [x.k, x])) }) ? ' disabled title="Rafta on iki mal var"' : ''}>${s.raf ? 'Raftan indir' : 'Rafa koy'}</button><button class="dg" data-i="kaldir">Kaldır</button></div>`; return;
    }
    el.innerHTML = `<div class="ikili"><label>Satıcı <input id="pz-kisi" maxlength="40" value="${esc(kisiAd(d))}"${d.bagli ? ' disabled title="Adı Kişiler’deki kişiden geliyor"' : ''}></label><label>Tezgâh <input id="pz-ad" maxlength="40" value="${esc(d.ad)}"></label></div>
      <div class="secim"><button data-cins="e" aria-pressed="${d.cins !== 'k'}">Erkek</button><button data-cins="k" aria-pressed="${d.cins === 'k'}">Kadın</button></div><div class="secim">${['hosnut', 'normal', 'kirgin'].map(k => `<button data-tavir="${k}" aria-pressed="${d.tavir === k}">${P.TAVIR[k].ad}</button>`).join('')}</div>
      <p class="eh">${{ hosnut: 'Fiyatlar yirmide bir iner, pazarlık 2 kolaylaşır.', normal: 'Etiket fiyatı.', kirgin: 'Fiyatlar onda bir artar, pazarlık 2 zorlaşır.' }[d.tavir]} Malın üstüne gel, ne işe yaradığını oku. Basınca tanıtır, gizler, fiyatını değiştirirsin.</p>`; return;
  }
  const h = hes(d), z = d.zar;
  if (S.mod === 'pazarlik') {
    el.innerHTML = `<div class="sz">Söyle bakalım, niye ucuza vereyim?</div><div class="secim">${K.beceriler().map(([k, a, n]) => `<button data-yol="${k}" aria-pressed="${S.yol === k}">${a} ${n < 0 ? '−' : '+'}${Math.abs(n)}</button>`).join('')}</div><p>${d.zd} ya da üstü tutar. Geçtiğin her puan elini güçlendirir, doğal 20’de fiyatı sen söylersin.</p><p class="eh">Tutmazsa bugün onda bir pahalı satar. Günde tek zar.</p><div class="sr"><button class="dg ana" data-i="zar">Zarı at</button><button class="dg" data-i="gez">Vazgeç</button></div>`; return;
  }
  if (S.mod === 'zar' && !S.bak) {
    const a = S.zar, acik = a && a.acik && z;
    el.innerHTML = `<div class="zr"><img class="${acik ? '' : 'don'}" src="masa/cubuk/b-zar.webp" alt=""><div>${acik ? `<b>${z.top}</b><p>Zarda ${z.at}, gereken ${z.zd}${z.ok ? `. En çok %${z.yuz} kırabilirsin.` : ''}</p>` : '<p>Zar dönüyor…</p>'}</div></div>${acik ? sonucHTML(d, h, true) : ''}`; return;
  }
  const bk = h.bekle;
  if (bk && !S.bak) { el.innerHTML = `<h2>${esc(ilkAd(d))}</h2><div class="sz">${bk.karsi !== undefined ? `Bak yolcu, son sözüm bu: ${para(bk.karsi)}.` : 'Hele bir bakalım, hesap tamam mı.'}</div>`; return; }
  if (m) {
    const e = K.esya(m.k), ky = K.kiyas(m.k);
    el.innerHTML = `${S.tan === m.k && !S.bak ? '<p class="tn">Tezgâha yeni çıktı</p>' : ''}<h2>${esc(e.ad)}</h2><div class="sz">${esc(P.soz(e))}</div>${neHTML(e)}${ky ? `<p class="eh">${esc(ky)}</p>` : ''}`; return;
  }
  if (S.oldu === 'oldu') { el.innerHTML = `<h2>${esc(ilkAd(d))}</h2><div class="sz">Hayrını gör. Yolun yine düşerse ben buradayım.</div><p class="iyi">Hesap kapandı, çantan ve kesen güncel.</p>`; return; }
  if (S.oldu === 'red') { el.innerHTML = `<h2>${esc(ilkAd(d))}</h2><div class="sz">Bu hesap olmadı yolcu. Bir daha bakalım.</div><p class="eh">${esc(S.neden || 'Geri çevrildi.')} Kefeler duruyor, değiştirip yeniden el sıkışabilirsin.</p>`; return; }
  if (z && z.ok && !z.bitti && !h.bos) { el.innerHTML = sonucHTML(d, h); return; }
  el.innerHTML = `<h2>${esc(ilkAd(d))}</h2><div class="sz">${tavir(d) === 'kirgin' ? 'Bak bakalım. Fiyat yazılı.' : esc(P.selam(d, K.gun()))}</div><p class="eh">${d.kese === null ? '' : `Kesesinde ${para(d.kese)} var. `}Senden de mal alır, yarı fiyatına.${z && z.ok && !z.bitti ? ` Bugün %${z.yuz} indirim hakkın duruyor.` : z && !z.ok ? ' Bugün sana onda bir pahalı.' : ''}</p>`;
}
function sonucHTML(d, h, ilk) {                                        // tutan pazarlık: oyuncu sınırına kadar istediği fiyatı söyler
  const z = d.zar; if (!z.ok) return `<div class="sz">Ben bu malı dağ aşırıp getirdim. Bugün indirim yok sana.</div><p class="kot">Bugün burada onda bir pahalı. Yarın yine dene, öbür satıcılarda hakkın duruyor.</p>`;
  const v = h.net, oran = h.liste === h.en ? 0 : (h.liste - v) / (h.liste - h.en);
  return `${z.at === 20 ? `<div class="sz">Doğal 20! Fiyatı sen söyle.</div>` : `<div class="sz">${ilk ? 'Dilin tatlıymış. Peki, sen söyle.' : 'Hadi, sen söyle.'}</div>`}${h.bos ? '<p class="eh">Kefeye bir şey koy, fiyatını söyle.</p>' : `<div class="yaz"><label>${h.liste >= 0 ? 'Vereceğin' : 'Alacağın'} <input id="pz-soz" inputmode="decimal" value="${Math.abs(v) / 100}"> altın</label></div><input type="range" id="pz-sur" min="0" max="100" value="${Math.round(oran * 100)}" aria-label="Fiyat"><p class="uclar"><span>etiket ${para(h.liste)}</span><span>${h.en >= 0 || h.liste < 0 ? `en iyi ${para(h.en)}` : `en iyi ${para(h.en)} geri`}</span></p>`}${ilk ? '' : `<p class="eh">En çok %${z.yuz} kırabilirsin. Bu hak bir hesapta kullanılır.</p>`}`;
}

/* ───────── sağ: liste ───────── */
function sagCiz(d) {
  const el = $('#pz-sag'), eski = el.querySelector('.lst, .kur'), oy = eski ? eski.scrollTop : 0, D_ = dm(), sek = D_ ? [['ufak', 'Raf dışı'], ['koy', 'Mal koy'], ['ayar', 'Tezgâh']] : [['ufak', 'Ufak tefek'], ['canta', 'Çantandan sat'], ['kese', 'Kese']];
  if (!sek.some(x => x[0] === S.sekme)) S.sekme = 'ufak'; let ic = '';
  if (S.sekme === 'ufak') {
    const l = d.mallar.filter(m => !m.raf);
    ic = `<ul class="lst">${l.map(m => { const e = K.esya(m.k), k = kalan(m), n = S.al[m.k] || 0; return D_ ? `<li><button class="ek${S.sec === m.k ? ' on' : ''}" data-mal="${esc(m.k)}">${rs(e)}<b>${esc(e.ad)}<small>${m.giz ? 'gizli' : m.stok === null ? '' : m.stok + ' tane'}</small></b><span>${para(m.cp)}</span></button><div class="sg">${m.giz ? `<button class="dg kck" data-tanit="${esc(m.k)}">${d.acik ? 'Tanıt' : 'Çıkar'}</button>` : ''}</div></li>`
      : `<li><button class="ek${S.tan === m.k ? ' on' : ''}" data-mal="${esc(m.k)}"${k > 0 ? '' : ' aria-disabled="true"'}>${rs(e)}<b>${esc(e.ad)}<small>${k > 0 ? (k < 4 ? k + ' kaldı' : '') : n ? 'hepsi kefede' : 'tükendi'}</small></b><span>${para(m.cp)}</span></button>${adet('al', m.k, e.ad, n)}</li>`; }).join('') || `<li class="bos">${D_ ? 'Bütün mallar rafta. “Mal koy”dan yenisini ekle.' : 'Bunun dışında bir şeyi yok.'}</li>`}</ul>`;
  } else if (S.sekme === 'canta') {
    ic = `<ul class="lst">${CN().map(c => { const e = c.k ? K.esya(c.k) : { ic: 'kese' }, n = S.ver[c.ad] || 0, k = c.n - n; return `<li><button class="ek" data-sat="${esc(c.ad)}"${k > 0 ? '' : ' aria-disabled="true"'}>${rs(e)}<b>${esc(c.gor)}<small>${[c.n > 1 ? (k ? k + ' tane' : 'hepsi kefede') : n ? 'kefede' : '', c.not].filter(Boolean).join(', ')}</small></b><span>${c.birim ? para(c.birim) : '<small>fiyatını satıcı söyler</small>'}</span></button>${adet('ver', c.ad, c.gor, n)}</li>`; }).join('') || '<li class="bos">Çantanda satacak bir şey yok.</li>'}</ul>`;
  } else if (S.sekme === 'kese') {
    ic = `<div class="kur"><p><b>Kesen</b> ${para(K.kese())}</p><p><b>Parti kesesi</b> ${para(K.parti())}</p><div class="yaz"><label><input id="pz-prt" inputmode="decimal" value="${esc(S.prt)}" aria-label="Miktar, altın"> altın</label><button class="dg" data-i="parti-koy">Partiye koy</button><button class="dg" data-i="parti-al">Partiden al</button></div><p class="eh">Parti kesesi herkesindir. Koyan da alan da masada görünür.</p></div>`;
  } else if (S.sekme === 'koy') {
    const q = S.ara.trim().toLocaleLowerCase('tr'), kt = S.kat || { silah: 'silah', zirh: 'zirh', iksir: 'macera', kutuphane: 'kitap', buyu: 'buyu' }[d.tur] || 'macera', var_ = new Set(d.mallar.map(m => m.k)), l = K.katalog().filter(e => !var_.has(e.k) && (q ? `${e.k} ${e.ad}`.toLocaleLowerCase('tr').includes(q) : e.kat === kt)).slice(0, 120);
    ic = `<div class="koy"><div class="yaz"><input type="search" id="pz-ara" placeholder="Mal ara" aria-label="Mal ara" value="${esc(S.ara)}" autocomplete="off"><select id="pz-kat" aria-label="Türü"${q ? ' disabled' : ''}>${K.turler().map(([k, a]) => `<option value="${k}"${k === kt ? ' selected' : ''}>${a}</option>`).join('')}</select></div><div class="secim"><button data-gk="1" aria-pressed="${S.gizKoy}">Gizli koy</button><button data-gk="0" aria-pressed="${!S.gizKoy}">Koyunca tanıt</button></div><ul class="lst">${l.map(e => `<li><button class="ek" data-koy="${esc(e.k)}">${rs(e)}<b>${esc(e.ad)}</b><span>${para(e.cp)}</span></button></li>`).join('') || '<li class="bos">Bulunamadı.</li>'}</ul></div>`;
  } else {
    const giz = d.mallar.filter(m => m.giz).length;
    ic = `<div class="kur"><div class="alan"><div><label for="pz-yz">Pahalılık</label><output>%${d.yuzde}</output></div><input id="pz-yz" type="range" min="50" max="200" step="5" value="${d.yuzde}"></div><div class="yaz"><label>Pazarlık zarı <select id="pz-zd">${P.ZD.map(([n, a]) => `<option value="${n}"${n === d.zdHam ? ' selected' : ''}>${a}</option>`).join('')}</select></label></div><div class="yaz"><label>Satıcının kesesi <input id="pz-ks" inputmode="decimal" value="${d.kese === null ? '' : d.kese / 100}" placeholder="sınırsız"> altın</label></div><div class="yaz"><label>Parti kesesi <input id="pz-pk" inputmode="decimal" value="${K.parti() / 100}"> altın</label></div>
      <div class="sr"><button class="dg" data-i="hepgiz">${giz === d.mallar.length && giz ? 'Hepsini çıkar' : 'Hepsini gizle'}</button><button class="dg" data-i="harita">${d.haritada ? 'Haritada taşı' : 'Haritaya koy'}</button>${d.haritada ? '<button class="dg" data-i="haritadan">Haritadan kaldır</button>' : ''}<button class="dg" data-i="diz">${S.sil === 'diz' ? 'Emin misin? Diz' : 'Baştan diz'}</button></div></div>`;
  }
  el.innerHTML = `<div class="secim" role="tablist">${sek.map(([k, a]) => `<button role="tab" data-sekme="${k}" aria-selected="${S.sekme === k}">${a}</button>`).join('')}</div>${ic}`; const y = el.querySelector('.lst, .kur'); if (y) y.scrollTop = oy;
}
const adet = (k, id, ad, n) => `<div class="sg">${n ? `<button class="ekle" data-geri="${k}:${esc(id)}" aria-label="${esc(ad)}, bir tane geri al">${IK.eksi}</button><span class="say">${n}</span>` : ''}</div>`;

/* ───────── bütünü ───────── */
let cizili = '';
function ustCiz(d) {
  const cok = dm() || K.dukkanlar().length > 1;
  $('#pz-ust').innerHTML = `${d && cok ? `<button class="dg" data-i="carsi">${IK.geri}Çarşı</button>` : ''}${d && dm() ? `<button class="dg${d.acik ? '' : ' ana'}" data-i="kapi"${!d.acik && !d.mallar.length ? ' disabled' : ''}>${d.acik ? 'Tezgâhı kapat' : 'Tezgâhı aç'}</button><button class="dg${S.sil === 'sil' ? ' emin' : ''}" data-i="sil">${S.sil === 'sil' ? 'Emin misin? Sil' : 'Satıcıyı sil'}</button><span class="drm">${d.acik ? 'Oyuncular görüyor' : 'Tezgâh kapalı'}</span>` : ''}<button class="dg kapa" data-i="kapa" aria-label="Pazardan çık" title="Çık (Esc)">${IK.kapa}</button>`;
  const o = $('#pz-orada'); if (o) { o.hidden = !d || !d.kimler.length; o.innerHTML = d ? d.kimler.map(x => `<span><i style="background:${esc(x.renk)}"></i>${esc(x.ad)}</span>`).join('') + '<span class="t">tezgâhta</span>' : ''; }
}
function ciz() {
  if (!K) return; const d = D(); if (S.d && !d) { S = Object.assign(yeniS(), { sekme: S.sekme }); }
  if (!d && !dm() && K.dukkanlar().length === 1) { S.d = K.dukkanlar()[0].id; K.bak(S.d); return ciz(); }
  const ae = document.activeElement, odak = ae && kap.contains(ae) ? (ae.id ? '#' + ae.id : [...ae.attributes].filter(a => a.name.startsWith('data-')).map(a => `[${a.name}="${CSS.escape(a.value)}"]`).join('')) : '', bas = ae && ae.id && 'selectionStart' in ae ? ae.selectionStart : null, yazili = odak && ae.tagName === 'INPUT' && ae.type !== 'range' ? ae.value : null;
  const tur = d ? 'tezgah' : 'carsi';
  if (cizili !== tur) {
    cizili = tur; kap.innerHTML = `<div class="sahne ${tur}"><img class="zemin" src="${KLASOR}tezgah.webp" alt="">${d ? `<div class="satici"></div><div id="pz-mallar"></div><div class="orada" id="pz-orada"></div><section class="ortu"><div class="sol" id="pz-sol" aria-live="polite"></div><div class="orta"><div class="ter" id="pz-ter"></div><div class="hes" id="pz-hes"></div></div><div class="sag" id="pz-sag"></div></section>` : '<div id="pz-carsi"></div>'}<nav class="ust" id="pz-ust"></nav></div>`;
    if (d) terKur();
  }
  ustCiz(d);
  if (!d) $('#pz-carsi').innerHTML = carsiCiz();
  else {
    if (!dm()) temizle(d); const y = P.yuzu(d), sc = $('.satici'); if (sc.dataset.y !== y) { sc.dataset.y = y; sc.innerHTML = ['normal', 'hosnut', 'kirgin'].map(t => `<img data-m="${t}" src="${KLASOR}${y}-${t}.webp" alt="" draggable="false">`).join(''); }
    const tv = S.mod === 'zar' && !(S.zar && S.zar.acik) ? 'normal' : S.oldu === 'oldu' && tavir(d) !== 'kirgin' ? 'hosnut' : tavir(d); sc.querySelectorAll('img').forEach(i => i.classList.toggle('on', i.dataset.m === tv)); sc.setAttribute('aria-label', kisiAd(d));
    malCiz(d); terCiz(d); hesCiz(d); solCiz(d); sagCiz(d);
  }
  if (odak && document.activeElement !== ae) { const y = kap.querySelector(odak); if (y) { y.focus({ preventScroll: true }); if (yazili !== null && y.tagName === 'INPUT') { y.value = yazili; try { y.setSelectionRange(bas, bas); } catch (e) { /* sayı kutusu */ } } } }
}
function uc(img, k) {                                                  // mal kefeye uçar
  const h = $(`#pz-k-${k} .yuk`); if (!yum() || !img || !h) return; const a = img.getBoundingClientRect(), b = h.getBoundingClientRect(), c = img.cloneNode(true); c.setAttribute('class', 'uc'); c.style.cssText = `left:${a.left}px;top:${a.top}px;width:${a.width}px;height:${a.height}px`; kap.append(c);
  const dx = b.left + b.width / 2 - a.left - a.width / 2, dy = b.bottom - a.top - a.height * .6; c.animate([{ transform: 'none' }, { transform: `translate(${dx * .5}px,${dy * .5 - 60}px) scale(.8)`, offset: .45 }, { transform: `translate(${dx}px,${dy}px) scale(${Math.min(1, 58 / a.height)})`, opacity: .9 }], { duration: 430, easing: 'cubic-bezier(.3,.1,.2,1)' }).onfinish = () => c.remove();
}
const kilit = () => { const b = K.bekleyen(); return !!b && b.d === S.d; };
const oynadi = () => { S.oldu = ''; S.soz = null; S.tan = ''; if (S.mod !== 'gez') S.mod = 'gez'; };

/* ───────── basınca ───────── */
const IS = {
  kapa: () => K.kapat(), carsi: () => git(''), gez: () => { S.mod = 'gez'; }, birak: () => { S.sec = ''; }, bosalt: () => { S.al = {}; S.ver = {}; S.sec = ''; oynadi(); },
  pazarlik: () => { S.mod = 'pazarlik'; S.sec = S.bak = S.tan = ''; },
  zar: d => { S.mod = 'zar'; S.zar = { acik: false }; S.soz = null; ciz(); K.pazarlik(d.id, S.yol); clearTimeout(zam.zar); const bas = Date.now(), bak = () => { if (!K || !S.zar) return; const o = D(); if (o && o.zar && Date.now() - bas > (yum() ? 950 : 0)) { S.zar.acik = true; ciz(); tart(); } else if (Date.now() - bas > 6000) { S.mod = 'gez'; ciz(); } else zam.zar = setTimeout(bak, 80); }; bak(); return true; },
  sikis: d => { const h = hes(d); if (h.bos || h.eksik || h.mEksik) return; S.oldu = ''; S.sec = S.tan = ''; S.mod = 'gez'; K.elSikis({ d: d.id, al: h.al.map(x => [x.k, x.n]), ver: h.ver.map(x => [x.ad, x.n]), net: h.net, liste: h.liste, kim: S.kim }); },
  'geri-cek': () => K.geriCek(), 'cevap-evet': () => K.cevap(true), 'cevap-hayir': () => K.cevap(false),
  'parti-koy': () => K.partiKoy(Math.round(sayi($('#pz-prt').value) * 100)), 'parti-al': () => K.partiAl(Math.round(sayi($('#pz-prt').value) * 100)),
  ok: d => { const b = bekleyen(d); if (b) K.karar(b.pid, 'ok'); }, red: d => { const b = bekleyen(d); if (b) K.karar(b.pid, 'red'); }, karsi: () => { S.mod = 'karsi'; }, 'karsi-de': d => { const b = bekleyen(d); if (b) { const v = Math.round(sayi($('#pz-kr').value) * 100); S.mod = 'gez'; K.karar(b.pid, 'karsi', b.liste < 0 || !b.al.length ? -v : v); } },
  tanit: d => { const k = S.sec; S.sec = ''; K.tanit(d.id, k); }, sakla: d => K.mal(d.id, S.sec, { giz: 1 }), raf: d => K.mal(d.id, S.sec, { raf: malBul(d, S.sec).raf ? 0 : 1 }), kaldir: d => { const k = S.sec; S.sec = ''; K.mal(d.id, k, null); },
  kapi: d => K.ayar(d.id, { acik: !d.acik }), hepgiz: d => K.hepsi(d.id, !d.mallar.every(m => m.giz)), harita: d => K.harita(d.id), haritadan: d => K.ayar(d.id, { yer: null }),
  diz: d => { if (S.sil !== 'diz') S.sil = 'diz'; else { S.sil = ''; S.sec = ''; K.diz(d.id); } }, sil: d => { if (S.sil !== 'sil') S.sil = 'sil'; else { S.sil = ''; K.sil(d.id); git(''); } },
};
function git(id) { S = Object.assign(yeniS(), { d: id, sekme: S.sekme, gizKoy: S.gizKoy, kim: S.kim }); K.bak(id); ciz(); if (id) S.para = true; }
function bas(e) {
  const b = e.target.closest('button'); if (!K || !b || b.disabled) return; const v = b.dataset, d = D(); if (v.sil) { if (S.sil === v.sil) { S.sil = ''; K.sil(v.sil); } else S.sil = v.sil; return ciz(); } if (v.i !== 'sil' && v.i !== 'diz') S.sil = '';
  if (v.i) { if (IS[v.i] && IS[v.i](d) !== true && K) { ciz(); if (v.i === 'bosalt') tart(); } if (v.i === 'karsi') { const y = $('#pz-kr'); if (y) y.select(); } return; }
  if (v.git) return git(v.git); if (v.yeni) { const [t, c] = v.yeni.split(':'), id = K.yeni(t, c); if (id) git(id); return; } if (!d) return;
  if (v.mal) {
    if (dm()) { S.sec = S.sec === v.mal ? '' : v.mal; return ciz(); }
    const m = malBul(d, v.mal); if (!m) return; if (kilit() || kalan(m) <= 0) { S.sec = v.mal; return ciz(); }
    oynadi(); S.sec = v.mal; uc(b.querySelector('.rs'), 'al'); S.al[v.mal] = (S.al[v.mal] || 0) + 1; ciz(); return tart();
  }
  if (v.sat) { const c = cBul(v.sat); if (!c || kilit() || (S.ver[v.sat] || 0) >= c.n) return; oynadi(); S.sec = ''; uc(b.querySelector('.rs'), 'ver'); S.ver[v.sat] = (S.ver[v.sat] || 0) + 1; ciz(); return tart(); }
  if (v.geri) { if (kilit()) return; const n = v.geri.indexOf(':'), k = v.geri.slice(0, n), id = v.geri.slice(n + 1); oynadi(); if (--S[k][id] <= 0) delete S[k][id]; ciz(); return tart(); }
  if (v.koy) { K.mal(d.id, v.koy, { yeni: 1, giz: S.gizKoy ? 1 : 0 }); if (!S.gizKoy) K.tanit(d.id, v.koy); S.bak = ''; S.sec = malBul(D(), v.koy) ? v.koy : ''; return ciz(); } if (v.tanit) { K.tanit(d.id, v.tanit); return ciz(); }
  if (v.f || v.n) { const m = malBul(d, S.sec); if (!m) return; if (v.f) K.mal(d.id, m.k, { cp: Math.max(0, m.liste + +v.f * (m.liste >= 10000 ? 1000 : m.liste >= 2000 ? 500 : m.liste >= 100 ? 100 : m.liste >= 10 ? 10 : 1)) }); else K.mal(d.id, m.k, { stok: m.stok === null ? (+v.n > 0 ? 1 : null) : m.stok + +v.n < 0 ? 0 : m.stok + +v.n }); return ciz(); }
  if (v.sekme) S.sekme = v.sekme; else if (v.kim) S.kim = v.kim; else if (v.yol) S.yol = v.yol; else if (v.pid) { S.pid = v.pid; S.mod = 'gez'; } else if (v.gk) S.gizKoy = v.gk === '1'; else if (v.tavir) K.ayar(d.id, { tavir: v.tavir }); else if (v.cins) K.ayar(d.id, { cins: v.cins }); else return; ciz();
}
function girdi(e) {                                                    // yazarken
  const t = e.target, d = K && D(); if (!d) return;
  if (t.id === 'pz-prt') S.prt = t.value; else if (t.id === 'pz-ara') { S.ara = t.value; ciz(); } else if (t.id === 'pz-yz') { t.closest('.alan').querySelector('output').textContent = '%' + t.value; }
  else if (t.id === 'pz-sur' || t.id === 'pz-soz') {
    const h = hes(d); S.soz = t.id === 'pz-sur' ? Math.round(h.liste - (h.liste - h.en) * t.value / 100) : Math.round(sayi(t.value) * 100) * (h.liste < 0 ? -1 : 1); const y = hes(d);
    if (t.id === 'pz-sur') { if (Math.abs(y.net) >= 1000) { S.soz = Math.max(h.en, Math.round(S.soz / 10) * 10); } $('#pz-soz').value = Math.abs(hes(d).net) / 100; } else $('#pz-sur').value = h.liste === h.en ? 0 : Math.round((h.liste - y.net) / (h.liste - h.en) * 100); hesCiz(d); terCiz(d);
  }
}
function degisti(e) {                                                  // yazıp çıkınca
  const t = e.target, d = K && D(); if (!d) return; const cp = () => Math.round(sayi(t.value) * 100);
  if (t.id === 'pz-f') K.mal(d.id, S.sec, { cp: cp() }); else if (t.id === 'pz-n') K.mal(d.id, S.sec, { stok: t.value.trim() === '' ? null : Math.max(0, P.tam(t.value)) }); else if (t.id === 'pz-kisi') K.ayar(d.id, { kisi: t.value }); else if (t.id === 'pz-ad') K.ayar(d.id, { ad: t.value });
  else if (t.id === 'pz-yz') K.ayar(d.id, { yuzde: P.tam(t.value) }); else if (t.id === 'pz-zd') K.ayar(d.id, { zd: P.tam(t.value) }); else if (t.id === 'pz-ks') K.ayar(d.id, { kese: t.value.trim() === '' ? null : cp() }); else if (t.id === 'pz-pk') K.partiYaz(cp()); else if (t.id === 'pz-kat') { S.kat = t.value; } else if (t.id === 'pz-soz') { t.blur(); } else return; ciz();
}
function ustunde(e) {                                                  // üstüne gelince satıcı o malı anlatır
  if (!K || S.mod === 'pazarlik' || (S.mod === 'zar' && !(S.zar && S.zar.acik))) return; const d = D(); if (!d) return; const b = e.target.closest && e.target.closest('[data-mal],[data-koy]'), k = b ? b.dataset.mal || b.dataset.koy : ''; if (k === S.bak) return; if (!k && kap.contains(document.activeElement) && (document.activeElement.id === 'pz-soz' || (dm() && document.activeElement.matches('#pz-sol input')))) return; S.bak = k; solCiz(d);
}
function tus(e) {
  if (!K || !document.getElementById('modal').hidden) return; const yazi = e.target.matches && e.target.matches('input:not([type=range]),select,textarea');
  if (e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); if (yazi) e.target.blur(); else if (S.mod === 'pazarlik' || S.mod === 'karsi' || S.sec) { S.mod = 'gez'; S.sec = ''; ciz(); } else K.kapat(); }
  else if (e.key === 'Enter' && yazi) { e.preventDefault(); if (e.target.id === 'pz-kr') { IS['karsi-de'](D()); ciz(); } else e.target.blur(); }
  else if (!yazi && (e.key === 'p' || e.key === 'P') && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); e.stopImmediatePropagation(); K.kapat(); }
}
window.PAZAR = {
  ac(kopru, el, id) {
    K = kopru; kap = el; S = Object.assign(yeniS(), S ? { sekme: S.sekme, gizKoy: S.gizKoy } : {}); cizili = ''; kap.className = 'pzr'; kap.hidden = false; const l = K.dukkanlar(); S.d = id && l.some(d => d.id === id) ? id : ''; S.para = true; K.bak(S.d); ciz();
    if (!kap._bagli) { kap._bagli = 1; kap.addEventListener('click', bas); kap.addEventListener('input', girdi); kap.addEventListener('change', degisti); kap.addEventListener('pointerover', ustunde); kap.addEventListener('focusin', ustunde); document.addEventListener('keydown', tus, true); }
    kap.tabIndex = -1; kap.focus({ preventScroll: true });
  },
  kapat() { if (!K) return; Object.values(zam).forEach(clearTimeout); K.bak(''); K = null; kap.hidden = true; kap.innerHTML = ''; cizili = ''; },
  acik: () => !!K, bakilan: () => (K && S ? S.d : ''), ciz,
  oldu(d) { if (K && S.d === d) { S.al = {}; S.ver = {}; S.soz = null; S.oldu = 'oldu'; S.mod = 'gez'; S.sec = S.bak = S.tan = ''; ciz(); } },
  red(d, neden) { if (K && S.d === d) { S.oldu = 'red'; S.neden = neden; S.mod = 'gez'; S.sec = S.tan = ''; ciz(); } },
  tanit(d, k) {                                                        // DM bir malı tanıttı: mal rafa iner, satıcı anlatır
    if (!K || dm() || S.d !== d || !malBul(D(), k)) return false; Object.assign(S, { tan: k, sec: '', bak: '', yeniTan: true, sekme: malBul(D(), k).raf ? S.sekme : 'ufak' }); if (S.mod === 'gez') S.oldu = ''; ciz(); S.yeniTan = false; if (!malBul(D(), k).raf) { const y = [...kap.querySelectorAll('.lst [data-mal]')].find(x => x.dataset.mal === k); if (y) { const l = y.closest('.lst'); l.scrollTop += y.getBoundingClientRect().top - l.getBoundingClientRect().top - l.clientHeight / 2; } } return true;
  },
};
})();
