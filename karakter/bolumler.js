/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — KÂĞIDIM'IN BÖLÜMLERİ (2026-12-30): Savaş, Büyüler, Envanter, Özellikler, Hikâye, Notlar
   Eski "ayrıntılı kâğıt"ın bütün bölümleri burada, defterin sayfası olarak. kagit.js'ten sonra yüklenir, KAGIDIM'ı genişletir.
     BOL[k] = { ad, not (alttaki satırın boş hâli), a / b: sol ve sağ sayfanın değişmeyen iskeleti, parca(s, o) → { '.kg-…': html } }
     s: index.html'deki köprü (BÖLÜM 8f, karBolum) · o.duz: açık (değiştirilen) satır, "attacks:2" gibi
   Yazı kutuları data-bind (karakterin alanı) ya da data-f (listedeki satırın alanı) taşır: sitenin ortak bağı kaydeder, değerini ekran.js yazar.
   Bu yüzden kutuların HTML'inde değer yoktur; yazarken sayfa yeniden kurulmaz.
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), ic = k => `<svg class="ic" aria-hidden="true"><use href="#${k}"/></svg>`;
const bas = (ad, ek = '', id = '') => `<header class="kg-hb"${id ? ` id="${id}"` : ''}><h2>${ad}</h2>${ek}</header>`;
const kutu = (yol, ad, ip = '', ek = '') => `<label class="kg-al"${ip ? ` data-ip="${h(ad)}|${h(ip)}"` : ''}><span>${ad}</span><input data-bind="${yol}" autocomplete="off" spellcheck="false" ${ek}></label>`;
const alan = (yol, ad, ph, sat = 3) => `<label class="kg-ya"><span>${ad}</span><textarea data-bind="${yol}" rows="${sat}" placeholder="${h(ph)}"></textarea></label>`;
const dug = (yazi, ozellik, sinif = '') => `<button class="kg-db${sinif}" ${ozellik}>${yazi}</button>`;
const adim = (act, ek, v, ad, az, cok) => `<div class="kg-say" role="group" aria-label="${h(ad)}"><button data-act="${act}" ${ek} data-d="-1" aria-label="${h(ad)}: bir azalt"${v <= az ? ' disabled' : ''}>${ic('i-minus')}</button><b>${v}</b><button data-act="${act}" ${ek} data-d="1" aria-label="${h(ad)}: bir artır"${v >= cok ? ' disabled' : ''}>${ic('i-plus')}</button></div>`;
const halka = (act, max, dolu, ek, ad) => `<span class="kg-hl" role="group" aria-label="${h(ad)}">${Array.from({ length: max }, (_, n) => `<button data-act="${act}" ${ek} data-n="${n}" aria-pressed="${n < dolu}" aria-label="${h(ad)} ${n + 1}"><i></i></button>`).join('')}</span>`;
const kalem = (liste, i, acik, ad) => `<button class="kg-kl" data-ke="duz" data-k="${liste}" data-n="${i}" aria-expanded="${acik}" title="${acik ? 'Bitti' : 'Değiştir'}" aria-label="${h(ad)}: ${acik ? 'değiştirmeyi bitir' : 'değiştir'}">${ic(acik ? 'i-check' : 'i-pencil')}</button>`;
const f = (ad, alanAd, ek = '', sinif = '') => `<label class="kg-al${sinif}"><span>${ad}</span><input data-f="${alanAd}" autocomplete="off" spellcheck="false" ${ek}></label>`;
const ac = (alanAd, on, yazi, n, ip) => `<button class="kg-ac" data-act="row-tg" data-f="${alanAd}" data-n="${n}" aria-pressed="${!!on}" title="${h(ip)}"><i class="kg-mk m${on ? 1 : 0}"></i>${yazi}</button>`;
const sil = n => dug('Sil', `data-act="row-del" data-n="${n}"`, ' sil');
const YET = [['str', 'STR, Güç'], ['dex', 'DEX, Çeviklik'], ['con', 'CON, Dayanıklılık'], ['int', 'INT, Zekâ'], ['wis', 'WIS, Bilgelik'], ['cha', 'CHA, Karizma']];
const bosYazi = y => `<p class="kg-bos">${y}</p>`;

const BOL = {
  puan: { ad: 'Puanlar', not: 'Sayıya basınca zar atılır. Elmas doluysa o konuda eğitimlisin.' },

  savas: { ad: 'Savaş', not: 'Önce vuruş sayısına bas. Tutturursan hasara bas.',
    a: `${bas('Canın', '<span class="kg-dn"><button class="kg-db" data-act="kisa-dinlen" data-ip="Kısa dinlenme|Bir saat. Bazı hakların dolar, can zarı harcayıp iyileşirsin.">Kısa dinlenme</button><button class="kg-db" data-act="longrest" data-ip="Uzun dinlenme|Sekiz saat. Canın, can zarların, hakların ve büyü yuvaların yenilenir.">Uzun dinlenme</button></span>')}
      <div class="kg-can"></div>
      <div class="kg-vur"><input class="kg-mik" type="number" min="0" inputmode="numeric" placeholder="Kaç" aria-label="Hasar ya da iyileşme miktarı">${dug('Hasar al', 'data-act="hp" data-k="dmg"')}${dug('İyileş', 'data-act="hp" data-k="heal"')}${kutu('hp.temp', 'Geçici can', 'Büyüden ya da yetenekten gelen fazladan can. Hasar önce bundan düşer.', 'type="number" min="0"')}</div>
      <div class="kg-uc">${kutu('ac', 'AC', 'Sana vurmak için tutturulması gereken sayı. Zırhını giyince kendiliğinden hesaplanır.', 'type="number"')}
        <div data-ip="İnisiyatif|Savaşta sıranı belirler. Basınca zarı atılır."><span>İnisiyatif</span><button class="kg-ini" data-act="roll" data-roll="init" aria-label="İnisiyatif zarı at"></button></div>
        ${kutu('initBonus', 'Ek bonus', 'İnisiyatifine DEX dışında eklenen sayı.', 'type="number"')}${kutu('speed', 'Hız (ft)', 'Bir turda yürüyebileceğin mesafe. Haritada her altıgen 5 ft.', 'type="number" min="0" step="5"')}</div>
      <div class="kg-zr"></div>${bas('Üzerindeki etkiler')}<div class="kg-ks"></div>`,
    b: `${bas('Saldırıların', `<span>${dug('Silah seç', 'data-act="kat-ac" data-sek="silah"')}${dug('Elle ekle', 'data-act="add" data-list="attacks"')}</span>`)}<ul class="kg-sl kg-li"></ul>`,
    parca(s, o) {
      const ek = x => (o.duz === `attacks:${x.i}` ? `<div class="kg-dz">${f('Adı', 'name', '', ' uz')}<label class="kg-al"><span>Yetenek</span><select data-f="ab">${YET.map(([k, ad]) => `<option value="${k}">${ad}</option>`).join('')}</select></label>${f('Ek bonus', 'bonus', 'type="number"')}${f('Hasar', 'dmg', 'placeholder="1d8+3 slashing"', ' uz')}${f('Not', 'note', 'placeholder="Menzil, özellik"', ' uz')}<div class="kg-ds">${ac('prof', x.prof, 'Bu silahta yetkinim', x.i, 'Yetkinsen yetkinlik bonusun vuruşa eklenir')}${sil(x.i)}</div></div>` : '');
      return {
        '.kg-can': `<div class="kg-cs">${adim('hp-adim', '', s.can, 'Can', 0, s.max)}<span>/ ${s.max}</span></div><div class="kg-cz"><i style="width:${s.max ? Math.max(0, Math.min(100, s.can / s.max * 100)) : 0}%"></i></div>${s.canNot ? `<p class="kizil">${h(s.canNot)}</p>` : ''}`,
        '.kg-ini': h(s.ini),
        '.kg-zr': `<div data-ip="Can zarı|Kısa dinlenmede harcayıp can yenilersin: zar ve CON bonusun."><span>Can zarı</span><b>${s.hdKalan} / ${s.seviye}</b><small>${h(s.hdTur)}</small>${dug('Harca', 'data-act="hitdie"')}</div>
          <div data-ip="Ölüm zarı|Canın 0 iken her turunun başında atılır. 10 ve üstü başarıdır."><span>Ölüm zarı</span><div class="cift"><small>Başarı</small>${halka('ds-s', 3, s.ds.s, '', 'Başarı')}</div><div class="cift"><small>Kayıp</small>${halka('ds-f', 3, s.ds.f, '', 'Başarısızlık')}</div>${dug('Zar at', 'data-act="roll" data-roll="death"')}</div>
          <div data-ip="İlham|Attığın bir zarı hemen yeniden atabilirsin. Masada ilhamı DM verir."><span>İlham</span><button class="kg-ac" data-act="insp" aria-pressed="${s.ilham}"><i class="kg-mk m${s.ilham ? 1 : 0}"></i>${s.ilham ? 'Var. Kullanınca söndür' : 'Yok'}</button></div>`,
        '.kg-ks': `<div class="kg-et">${s.kosul.map(k => `<button data-act="cond" data-k="${k.k}" aria-pressed="${k.on}" data-ip="${h(`${k.en}, ${k.tr}|${k.d}`)}">${h(k.tr)}</button>`).join('')}</div>${s.kosul.filter(k => k.on).map(k => `<p><b>${h(k.tr)} <span lang="en">(${h(k.en)})</span>:</b> ${h(k.d)}</p>`).join('')}
          <div class="kg-bt" data-ip="Bitkinlik|Her kademe zarlarından 2, hızından 5 ft düşürür. 6. kademede karakter ölür."><span>Bitkinlik</span>${adim('exh', '', s.bitkin, 'Bitkinlik', 0, 6)}<small>${h(s.bitkinNot)}</small></div>`,
        '.kg-sl': s.sal.map(x => `<li data-list="attacks" data-i="${x.i}"${o.duz === `attacks:${x.i}` ? ' class="acik"' : ''}><div class="kg-st">${ic(x.ic)}<span class="kg-an"><strong>${h(x.ad || 'Adsız saldırı')}</strong>${x.not ? `<small>${h(x.not)}</small>` : ''}</span><button class="kg-vr" data-act="roll" data-roll="attack" data-n="${x.i}" title="Vuruş zarı at" aria-label="${h(x.ad)}: vuruş ${x.b}, zar at">${x.b}</button><button class="kg-hs" data-act="roll" data-roll="damage" data-n="${x.i}" title="Hasar zarı at" aria-label="${h(x.ad)}: hasar ${h(x.dmg)}, zar at">${h(x.dmg || 'hasar yok')}</button>${kalem('attacks', x.i, o.duz === `attacks:${x.i}`, x.ad)}</div>${ek(x)}</li>`).join('')
          + `<li data-ip="Yumruk ya da tekme|Hasar vermek yerine tutabilir ya da itebilirsin: hedef ${s.yumruk.zd} zorluğa karşı STR ya da DEX kurtarması atar."><div class="kg-st">${ic('i-hancer')}<span class="kg-an"><strong>Yumruk, tekme</strong><small>Silahsız vuruş</small></span><button class="kg-vr" data-act="roll" data-roll="silahsiz" title="Vuruş zarı at" aria-label="Yumruk: vuruş ${s.yumruk.b}, zar at">${s.yumruk.b}</button><button class="kg-hs" data-act="roll" data-roll="silahsiz-hasar" title="Hasar zarı at" aria-label="Yumruk: hasar, zar at">${h(s.yumruk.dmg)} ezici</button><i></i></div></li>`,
      };
    } },

  buyu: { ad: 'Büyüler', not: 'Elması dolu büyü bugün hazır. Adına basınca açıklaması çıkar.',
    a: `${bas('Büyü gücün')}<label class="kg-al" data-ip="Büyü yeteneği|Büyülerin bu yeteneğinle güçlenir. Sınıfın belirler."><span>Büyü yeteneğin</span><select data-bind="spellAbility"><option value="">Büyü kullanmıyorum</option><option value="int">INT, Zekâ (Wizard)</option><option value="wis">WIS, Bilgelik (Cleric, Druid, Ranger)</option><option value="cha">CHA, Karizma (Bard, Sorcerer, Warlock, Paladin)</option></select></label>
      <div class="kg-bg"></div><div class="kg-bo"></div>${bas('Büyü yuvaların', '<span class="kg-dl"></span>')}<div class="kg-yv"></div>`,
    b: `${bas('Büyülerin', `<span>${dug('Büyü seç', 'data-act="by-ac"')}${dug('Elle ekle', 'data-act="add" data-list="spells"')}</span>`)}<div class="kg-bl2 kg-li"></div>`,
    parca(s, o) {
      const satir = x => { const a = o.duz === `spells:${x.i}`;
        return `<li data-list="spells" data-i="${x.i}"${a ? ' class="acik"' : ''}><div class="kg-st">${x.hep ? `<span class="kg-el" title="Her zaman hazır"><i class="kg-mk m2"></i></span>` : x.lvl ? `<button class="kg-el" data-act="row-tg" data-f="prep" data-n="${x.i}" aria-pressed="${x.prep}" title="Bugün için hazırla ya da bırak" aria-label="${h(x.ad)}: ${x.prep ? 'hazır' : 'hazır değil'}"><i class="kg-mk m${x.prep ? 1 : 0}"></i></button>` : '<span class="kg-el"></span>'}
          <button class="kg-an" data-ke="duz" data-k="spells" data-n="${x.i}" aria-expanded="${a}"><strong lang="en">${h(x.ad || 'Adsız büyü')}</strong><small>${h(x.tr)}</small></button><small class="kg-mt">${h(x.kisa)}</small></div>
          ${a ? `<div class="kg-dz">${x.acik}<label class="kg-al"><span>Seviye</span><select data-f="lvl">${Array.from({ length: 10 }, (_, n) => `<option value="${n}">${n ? n + '. seviye' : 'Cantrip'}</option>`).join('')}</select></label>${f('Adı', 'name', '', ' uz')}${f('Süre', 'cast', 'placeholder="1 action"')}${f('Menzil', 'range', 'placeholder="60 ft"')}${f('Not', 'note', 'placeholder="Etkisi, hasarı"', ' uz')}<div class="kg-ds">${ac('c', x.c, 'Konsantrasyon', x.i, 'Büyü sürerken dikkatini ister; hasar alırsan bozulabilir')}${ac('r', x.r, 'Ritüel', x.i, '10 dakika fazladan harcarsan yuva gitmez')}${ac('m', x.m, 'Malzeme', x.i, 'Bir malzeme ya da büyü odağı ister')}${sil(x.i)}</div></div>` : ''}</li>`; };
      const sv = [...new Set(s.liste.map(x => x.lvl))].sort((a, b) => a - b);
      return {
        '.kg-bg': s.yet ? `<div data-ip="Büyü zorluğu|Büyünden kurtulmak isteyen düşman bu sayıyı tutturmalı."><b>${s.dc}</b><small>büyü zorluğu</small></div><button data-act="roll" data-roll="spellatk" data-ip="Büyü saldırısı|Büyüyle vururken d20 zarına eklenir. Basınca zar atılır." aria-label="Büyü saldırısı ${s.sald}, zar at"><b>${s.sald}</b><small>büyü saldırısı</small></button>` : '',
        '.kg-bo': s.ozet, '.kg-dl': s.doldur ? dug('Seviyeme göre doldur', `data-act="fill-slots" title="${h(s.doldur)}"`) : '',
        '.kg-yv': s.yuva.map((y, i) => (y.t || s.yet ? `<div class="kg-ys${y.t ? '' : ' yok'}"><span>${i + 1}. seviye</span>${y.t ? halka('slot-pip', y.t, y.t - y.u, `data-i="${i}"`, `${i + 1}. seviye yuva`) : '<small>yuva yok</small>'}${adim('slot-total', `data-i="${i}"`, y.t, `${i + 1}. seviye toplam yuva`, 0, 9)}</div>` : '')).join('') || bosYazi('Büyü yapan bir sınıfın olunca yuvaların burada görünür.'),
        '.kg-bl2': s.liste.length ? sv.map(n => `<h3>${n ? n + '. seviye' : 'Cantrip: yuva harcamaz'}</h3><ul>${s.liste.filter(x => x.lvl === n).map(satir).join('')}</ul>`).join('') : bosYazi(s.yet ? 'Henüz büyün yok. "Büyü seç" sınıfının listesini açar.' : 'Karakterin büyü kullanmıyor.'),
      };
    } },

  envanter: { ad: 'Envanter', not: 'Silahını eline Karakterim ekranında alırsın.',
    a: `${bas('Eşyaların', `<span>${dug('Listeden seç', 'data-act="kat-ac" data-sek="macera"')}${dug('Elle ekle', 'data-act="add" data-list="items"')}</span>`)}<ul class="kg-es kg-li"></ul>`,
    b: `${bas('Kesen', '<small class="kg-tp"></small>')}<div class="kg-pr">${[['cp', 'Bakır', 'CP. 10 bakır 1 gümüş eder.'], ['sp', 'Gümüş', 'SP. 10 gümüş 1 altın eder.'], ['ep', 'Elektrum', 'EP. Yarım altın eder.'], ['gp', 'Altın', 'GP. Fiyatların çoğu altınla yazılır.'], ['pp', 'Platin', 'PP. 10 altın eder.']].map(([k, ad, ip]) => kutu('coins.' + k, ad, ip, 'type="number" min="0"')).join('')}</div>
      ${bas('Yükün')}<p class="kg-yk"></p><div class="kg-kt"></div>
      ${bas('Büyülü eşya bağın')}<div class="kg-by" data-ip="Büyülü eşya bağı|Bazı büyülü eşyalar seninle bağ kurmadan çalışmaz. En çok üç eşyayla kurulur.">${[0, 1, 2].map(i => `<input data-bind="attune.${i}" placeholder="${i + 1}. eşya" aria-label="Bağ kurduğun ${i + 1}. eşya" autocomplete="off">`).join('')}</div>
      ${alan('equipmentNotes', 'Listeye sığmayanlar', 'At, ev, mektuplar, ganimet', 4)}`,
    parca(s, o) {
      return {
        '.kg-es': s.liste.map(x => { const a = o.duz === `items:${x.i}`;
          return `<li data-list="items" data-i="${x.i}" data-ip="${h(`${x.ad || 'Eşya'}|${x.ne || x.tr || ''}`)}"${a ? ' class="acik"' : ''}><div class="kg-st"><button class="it-tut" type="button" data-sirala="items" title="Sürükleyerek sırala (klavyede Alt ile ok)" aria-label="${h(x.ad)}: sırasını değiştir">${ic('i-tut')}</button>${ic(x.ic)}<span class="kg-an"><strong>${h(x.ad || 'Adsız eşya')}${x.n !== 1 ? ` <em>${x.n} tane</em>` : ''}</strong>${x.tr && x.tr !== x.ad ? `<small>${h(x.tr)}</small>` : ''}</span>
            ${x.giy ? `<button class="kg-ac" data-ke="kusan" data-n="${x.i}" data-v="${x.ust ? 0 : 1}" aria-pressed="${x.ust}"><i class="kg-mk m${x.ust ? 1 : 0}"></i>${x.ust ? 'Üstünde' : 'Çantada'}</button>` : x.el ? `<small class="kizil">${h(x.el)}</small>` : ''}${kalem('items', x.i, a, x.ad)}</div>
            ${a ? `<div class="kg-dz">${f('Adı', 'name', 'list="esyaAdlar"', ' uz')}${f('Adet', 'qty', 'type="number" min="0"')}${f('Ağırlık (lb)', 'wt', 'type="number" min="0" step="0.5"')}<div class="kg-ds">${sil(x.i)}</div></div>` : ''}</li>`; }).join('') || `<li>${bosYazi('Çantan boş. "Listeden seç" kurallardaki eşyaları açar.')}</li>`,
        '.kg-tp': h(s.toplam), '.kg-yk': h(s.yuk), '.kg-kt': s.kitap ? `${bas('Kitapların')}${s.kitap}` : '',
      };
    } },

  ozellik: { ad: 'Özellikler', not: 'Soldaki sayı, özelliğin kaçıncı seviyede geldiğini söyler.',
    a: `<div class="kg-oz kg-o1"></div>${alan('features', 'Kendi notların', 'Listede olmayanları buraya yaz', 4)}`,
    b: `<div class="kg-oz kg-o2"></div>${alan('traits', 'Türünle ilgili notların', 'Türünden gelen, listede olmayan özellikler', 3)}<div class="kg-oz kg-o3"></div>
      ${bas('Hünerlerin')}<ul class="kg-hn kg-li"></ul><div class="kg-hs2"><select class="huner-sec" aria-label="Listeden hüner seç"></select>${dug('Elle ekle', 'data-act="add" data-list="feats"')}</div>
      ${bas('Eğitimin')}<div class="kg-eg">${[['light', 'Hafif zırh'], ['medium', 'Orta zırh'], ['heavy', 'Ağır zırh'], ['shields', 'Kalkan']].map(([k, ad]) => `<label><input type="checkbox" data-bind="profs.${k}"><i class="kg-mk"></i>${ad}</label>`).join('')}</div>
      ${kutu('profs.weapons', 'Silahlar', '', 'placeholder="Simple, Martial"')}${kutu('profs.tools', 'Aletler', '', 'placeholder="Thieves\' Tools"')}${kutu('profs.languages', 'Diller', '', 'placeholder="Common, Elvish"')}`,
    parca(s, o) {
      return { '.kg-o1': s.sinif, '.kg-o2': s.tur, '.kg-o3': s.gecmis, '.huner-sec': s.hunerSec,
        '.kg-hn': s.huner.map(x => { const a = o.duz === `feats:${x.i}`; return `<li data-list="feats" data-i="${x.i}"${a ? ' class="acik"' : ''}><div class="kg-st"><span class="kg-an"><strong>${h(x.ad || 'Adsız hüner')}</strong></span>${kalem('feats', x.i, a, x.ad)}</div>${a ? `<div class="kg-dz">${f('Adı', 'name', '', ' uz')}<label class="kg-ya uz"><span>Ne işe yarar</span><textarea data-f="desc" rows="3"></textarea></label><div class="kg-ds">${sil(x.i)}</div></div>` : x.d ? `<p>${h(x.d)}</p>` : ''}</li>`; }).join('') || `<li>${bosYazi('Henüz hünerin yok. Geçmişin sana bir tane verir.')}</li>` };
    } },

  hikaye: { ad: 'Hikâye', not: 'Yazdıkların kendiliğinden kaydedilir.',
    a: `${bas('Kimsin?')}<div class="kg-ki">${[['species', 'Tür', 'dl-species', 'Human, Elf'], ['cls', 'Sınıf', 'dl-class', 'Fighter, Wizard'], ['subclass', 'Alt sınıf', '', '3. seviyede seçilir']].map(([k, ad, dl, ph]) => `<label class="kg-al"><span>${ad}</span><input data-bind="${k}"${dl ? ` data-sec="${dl}" role="combobox" aria-expanded="false" aria-autocomplete="list"` : ''} placeholder="${ph}" autocomplete="off" spellcheck="false"></label>`).join('')}</div>
      <div class="kg-sv"></div>${bas('Görünüşün')}<div class="kg-gr">${kutu('age', 'Yaş')}${kutu('height', 'Boy')}${kutu('weight', 'Kilo')}${kutu('eyes', 'Göz')}${kutu('hair', 'Saç')}
        <label class="kg-al"><span>Beden</span><select data-bind="size"><option value="Small">Küçük</option><option value="Medium">Orta</option><option value="Large">Büyük</option></select></label>
        <label class="kg-al" data-ip="Figürün|Masada ve savaşta hangi modelle görüneceğin."><span>Figürün</span><select data-bind="look"><option value="">Belirtilmedi</option><option value="f">Kadın</option><option value="m">Erkek</option></select></label></div>
      ${alan('appearance', 'İlk bakışta ne görürler?', 'Yara izleri, kıyafet, duruş', 2)}<div class="kg-ps"></div>${bas('Yönelimin')}<div class="kg-yn"></div>`,
    b: `${bas('Hikâyen')}<label class="kg-ya bas"><span class="kg-ses2">Geçmiş hikâyesi</span><textarea data-bind="backstory" rows="9" placeholder="Nerede doğdun, yola neden çıktın?"></textarea></label>
      ${alan('personality', 'Kişiliğin', 'Nasıl konuşur, nasıl davranırsın?', 2)}${alan('ideals', 'İnandıkların', 'Ne uğruna savaşırsın?', 2)}${alan('bonds', 'Bağların', 'Kime ya da neye bağlısın?', 2)}${alan('flaws', 'Kusurların', 'Zayıf noktan, korkun, kötü alışkanlığın', 2)}`,
    parca(s) {
      return {
        '.kg-sv': `<div data-ip="Seviye|Seviyeni oyunda XP yükseltir. Bu düğmeler elle düzeltmek içindir."><span>Seviye</span>${adim('lvl', '', s.seviye, 'Seviye', 1, 20)}</div><div class="xp"><span>${h(s.xpYazi)}</span><i><b style="width:${s.pct}%"></b></i></div>
          <div class="dg">${s.hazir ? '<button class="kg-dug" data-act="seviye-atla">Seviye atla</button>' : ''}${s.geri ? dug('Son seviyeyi geri al', 'data-act="lv-geri"') : ''}</div>${s.oneri ? `<p>${h(s.oneri)} ${dug('Uygula', 'data-act="apply-class"')}</p>` : ''}`,
        '.kg-ps': `${bas('Portren', `<span>${dug('Dosyadan seç', 'data-act="portre-dosya"')}${s.resim ? dug('Kaldır', 'data-act="portrait-remove"') : ''}</span>`)}<div>${s.portre.map(p => `<button data-act="portre-sec" data-k="${h(p.k)}" aria-pressed="${p.on}" aria-label="${h(p.ad)}" title="${h(p.ad)}"><img src="${h(p.src)}" alt="" loading="lazy"></button>`).join('')}</div>`,
        '.kg-yn': `<div>${s.yon.map(y => `<button data-act="align" data-k="${h(y.k)}" aria-pressed="${y.on}" data-ip="${h(`${y.tr}|${y.d}`)}">${h(y.tr)}</button>`).join('')}</div>`,
      };
    } },

  not: { ad: 'Notlar', not: 'Notların yalnızca senindir. Kutuyu işaretlersen DM de okur.',
    a: `${bas('Notların', '<label class="kg-dm"><input type="checkbox" data-bind="notDm"><i class="kg-mk"></i>DM okuyabilsin</label>')}<label class="kg-ya tam"><span class="kg-ses2">Notların</span><textarea data-bind="notes" placeholder="Tanıştığın kişiler, görevler, ipuçları"></textarea></label>`,
    b: `${bas('Günlüğünden', dug('Günlüğü aç', 'data-ke="gunluk"'))}<div class="kg-gn"></div>`,
    parca(s) {
      return { '.kg-gn': s.gun.map(g => `<h3>${g.n}. gün${g.y ? `, ${h(g.y)}` : ''}</h3><ul>${g.l.map(x => `<li>${ic(x.i)}<span>${h(x.m)}</span></li>`).join('')}</ul>`).join('') || bosYazi('Günlüğün henüz boş. Masada yaşadıkların buraya kendiliğinden yazılır.') };
    } },
};
const SIRA = Object.keys(BOL);
if (kok.KAGIDIM) Object.assign(kok.KAGIDIM, { BOL, SIRA });
})(typeof window !== 'undefined' ? window : globalThis);
