/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — KÂĞIDIM (2026-12-30): hanın masasında açık duran defter gibi karakter kâğıdı
   Oyunu tanımaz: sayıları index.html'deki köprü (BÖLÜM 8f, karKagit) hazır verir, bu dosya yalnızca sayfayı yazar. Ekranı ekran.js açar.
     KAGIDIM.iskelet() bir kez kurulan boş defter · KAGIDIM.parca(v) → { '.kg-…': html } değişen parçalar (ekran.js yalnızca değişeni yazar)
   İlk bölüm (Puanlar): solda ana puanlar, kurtarma zarları ve özet; sağda 18 yetenek. Öbür bölümler bolumler.js'te, sayfaların arasındaki deri ayraçlarla açılır; geçilen bölümün ayracı sola geçer. Oyuncunun değiştirebildiği her şey el yazısıdır, hesaplananlar basılıdır.
   Düğmeler: data-act olanları sitenin tıklama dağıtıcısı (zar, yetkinlik, portre), data-ke olanları ekran.js çalıştırır.
   data-ip: üstüne gelince sayfanın altındaki satırda yazan açıklama.
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), ic = k => `<svg class="ic" aria-hidden="true"><use href="#${k}"/></svg>`;
const YET = ['yetkin değil', 'yetkin', 'uzman'], AD_EN = 40;
// İsim uzadıkça küçülür: 15 harfe kadar tam boy
const adBoy = s => Math.max(0.42, Math.min(1, 15 / Math.max(1, String(s || '').length)));
const say = (ke, k, v, ad, az, cok) => `<div class="kg-say" role="group" aria-label="${h(ad)}"><button data-ke="${ke}" data-k="${k}" data-n="-1" aria-label="${h(ad)}: bir azalt"${v <= az ? ' disabled' : ''}>${ic('i-minus')}</button><b>${v}</b><button data-ke="${ke}" data-k="${k}" data-n="1" aria-label="${h(ad)}: bir artır"${v >= cok ? ' disabled' : ''}>${ic('i-plus')}</button></div>`;
const elmas = (act, k, l, ad, oto) => `<button class="kg-el" data-act="${act}" data-k="${k}" aria-label="${h(ad)}: ${YET[l]}. Değiştir" title="${oto ? 'Sınıfının özelliği: hep yetkinsin' : 'Yetkinliği değiştir'}"${oto ? ' disabled' : ''}><i class="kg-mk m${l}"></i></button>`;

function kim(v) {
  return `<p>${v.bos ? 'Türünü ve sınıfını henüz seçmedin.' : h(v.alt)}</p>
    <p><label for="kgGecmis">Geçmişi</label> <select id="kgGecmis" data-ke="gecmis"><option value="">seçilmedi</option>${v.gecmisler.map(([k, tr]) => `<option value="${h(k)}"${k === v.gecmis ? ' selected' : ''}>${h(k)}${tr ? ` (${h(tr)})` : ''}</option>`).join('')}</select></p>
    ${v.bos ? '<p><button class="kg-dug" data-ke="olustur">Karakterini oluştur</button></p>' : v.hazir ? '<p><button class="kg-dug" data-act="seviye-atla">Seviye atla</button></p>' : ''}`;
}
const resim = v => (v.resim ? `<button class="kg-por" data-act="portre-dosya" title="Portreni değiştir" aria-label="Portreni değiştir"><img src="${h(v.resim)}" alt=""></button>`
  : `<button class="kg-por yok" data-act="portre-dosya" title="Portre ekle" aria-label="Portre ekle"><svg viewBox="0 0 32 24" aria-hidden="true"><path d="M27 12v9H3V3h15M3 18l7-7 5 5 3-3 5 5M24 1v8M20 5h8"/></svg></button>`);
const puanlar = v => v.puan.map(p => `<li class="kg-pu" data-ip="${h(`${p.en}, ${p.tr}|${p.ip}`)}"><button class="kg-bn" data-act="roll" data-roll="ability" data-k="${p.k}" title="${h(p.en)} zarı at" aria-label="${h(p.tr)} ${p.m}, zar at">${p.m}</button>
    <span><strong lang="en">${h(p.en)}</strong><small>${h(p.tr)}</small></span>${say('puan', p.k, p.s, p.en, 1, 30)}
    <div class="kg-kz">${elmas('prof-save', p.k, p.kl, p.en + ' kurtarma', p.koto)}<button data-act="roll" data-roll="save" data-k="${p.k}" title="${h(p.en)} kurtarma zarı at" aria-label="${h(p.tr)} kurtarma ${p.kz}, zar at">${p.kz}</button></div></li>`).join('');
const dip = v => `<div data-ip="En çok can|Canın bundan yukarı çıkamaz. Seviye atlayınca artar.">${say('encan', '', v.max, 'En çok can', 1, 999)}<small>en çok can</small></div>
    <div data-ip="${h(`Zırh sınıfı|${v.acNot}`)}"><b>${v.ac}</b><small>AC</small></div>
    <button data-act="roll" data-roll="init" data-ip="İnisiyatif|Savaşta sıranı belirler. Basınca zarı atılır." aria-label="İnisiyatif ${v.ini}, zar at"><b>${v.ini}</b><small>inisiyatif</small></button>
    <div data-ip="Yetkinlik bonusu|Elması dolu olan zarlarına eklenir. Seviyenle büyür."><b>${v.pb}</b><small>yetkinlik</small></div>
    <div data-ip="Pasif algı|Zar atmadan fark ettiklerin."><b>${v.pasif}</b><small>pasif algı</small></div>`;
const beceriler = v => v.bec.map(b => `<li class="kg-yb" data-ip="${h(`${b.en}, ${b.tr}|${b.ip}`)}">${elmas('prof-skill', b.k, b.l, b.en)}<button class="kg-ad2" data-act="roll" data-roll="skill" data-k="${b.k}" aria-label="${h(b.en)}, ${h(b.tr)} ${b.b}, zar at"><strong lang="en">${h(b.en)}</strong><small>${h(b.tr)}</small><b>${b.b}</b></button></li>`).join('');
// Alttaki satır: son zar ya da üstünde durulanın açıklaması
function not(v, ip) {
  if (ip) { const [a, b] = ip.split('|'); return `<b>${h(a)}:</b> ${h(b)}`; }
  return v.zar ? `<b class="zar">${h(v.zar.ne)}: ${h(v.zar.top)}</b> ${h(v.zar.nasil)}` : h(kok.KAGIDIM.BOL[v.bol].not);
}
// Her bölümün sol ve sağ sayfası aynı yerde durur, yalnızca açık olan görünür (hidden)
const bolum = x => Object.entries(kok.KAGIDIM.BOL).filter(([, b]) => b[x]).map(([k, b]) => `<div class="kg-bl ${k}" data-b="${k}" hidden>${b[x]}</div>`).join('');
const ayrac = deri => Object.entries(kok.KAGIDIM.BOL).map(([k, b], i) => `<button${deri ? ` class="kg-ayr" style="--i:${i}"` : ''} data-ke="bol" data-k="${k}">${b.ad}</button>`);
const iskelet = () => `<section class="kg" aria-label="Karakter kâğıdın" tabindex="-1">
  <nav class="kg-sk" aria-label="Bölümler"><div>${ayrac().flatMap((d, i) => (i ? [d] : ['<button data-ke="sayfa" data-k="a">Puanlar</button><button data-ke="sayfa" data-k="b">Yetenekler</button>'])).join('')}</div><button class="kapa" data-ke="kapa" title="Masaya dön (Esc)" aria-label="Kâğıdı kapat, masaya dön">${ic('i-x')}</button></nav>
  <div class="kg-kitap"><nav class="kg-ay" aria-label="Defterin bölümleri">${ayrac(1).join('')}</nav><div class="kg-ic"><div class="kg-sy a"><div class="kg-bl puan" data-b="puan" hidden><div class="kg-bas"><div><input class="kg-ad" type="text" maxlength="${AD_EN}" placeholder="Adın" aria-label="Karakterinin adı" autocomplete="off" spellcheck="false"><div class="kg-kim"></div></div><div class="kg-res"></div></div>
      <div class="kg-pb"><h2>Ana puanlar</h2><small>puan</small><small>kurtarma</small></div><ul class="kg-pl"></ul><div class="kg-dip"></div></div>${bolum('a')}</div>
    <div class="kg-sy b"><div class="kg-bl puan" data-b="puan" hidden><header><h2>Yetenekler</h2><span><i class="kg-mk m1"></i> yetkin <i class="kg-mk m2"></i> uzman</span></header><ul class="kg-yl"></ul></div>${bolum('b')}</div></div>
    <p class="kg-not"></p><span class="kg-ses" aria-live="polite"></span>
    <footer class="kg-alt"><button data-ke="kahraman" title="3D karakterin, çantan ve hakların (C)">Karakterim</button><button data-ke="kapa">Masaya dön <kbd>Esc</kbd></button></footer></div></section>`;
kok.KAGIDIM = { iskelet, not, adBoy, AD_EN, parca: (v, o) => (v.bol !== 'puan' ? kok.KAGIDIM.BOL[v.bol].parca(v.s, o) : { '.kg-kim': kim(v), '.kg-res': resim(v), '.kg-pl': puanlar(v), '.kg-dip': dip(v), '.kg-yl': beceriler(v) }) };
kok.KAGIDIM.BOL = {};
})(typeof window !== 'undefined' ? window : globalThis);
