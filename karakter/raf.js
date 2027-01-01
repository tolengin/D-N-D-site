/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — EŞYA RAFI (2027-01-01): Çanta'da "Eşya ekle"ye basınca solda açılan 3D resimli raf ve çanta aramasının "Ekleyebileceklerin" bölümü
   Oyunu tanımaz: eşyaları ekran.js'ten alır (a.raf(): [{ k, t, g, r, ic, d, lb, grup, s }]), karaktere a.is('al', k) işler.
   Saf işlevlerin denemesi araclar/test/karakter_test.js'te.
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
// Raftaki türler, bu sırayla. 'ozel' yalnızca çantada: oyuncunun kendi yazdıkları
const TUR = [['silah', 'Silahlar'], ['zirh', 'Zırhlar'], ['iksir', 'İksirler'], ['yiyecek', 'Yiyecek'], ['kitap', 'Kitap ve kâğıt'], ['yol', 'Yol ve kamp'], ['alet', 'Aletler'], ['buyu', 'Büyülü'], ['paket', 'Hazır paketler'], ['ozel', 'Kendi eşyaların']];
const KATTAN = { silah: 'silah', cephane: 'silah', zirh: 'zirh', yiyecek: 'yiyecek', kitap: 'kitap', alet: 'alet', paket: 'paket', odak: 'buyu', buyu: 'buyu' };
const YIYECEK = ['Rations', 'Waterskin'], KAGIT = /^(Book|Map|Paper|Parchment|Spellbook|Spell Scroll|Ink|Case, Map)/;
function tur(e) {                                                      // katalogdaki eşya (ESYA) → raftaki türü
  if (YIYECEK.includes(e.k)) return 'yiyecek';
  if (KAGIT.test(e.k)) return 'kitap';
  if (e.alt === 'bIksir' || (e.kat === 'macera' && ['iksir', 'sivi'].includes(e.ic))) return 'iksir';
  return KATTAN[e.kat] || 'yol';
}
const rafta = e => e.kat !== 'binek' && !/^Inn Stay/.test(e.k);        // at ve handa gece çantaya girmez; onlar pazarda
/* Günlük adlar: katalogdaki adı bilmeyen de bulsun ("yatak" yazınca uyku tulumu çıksın) */
const HALK = {
  Bedroll: 'yatak döşek uyku', Blanket: 'yatak yorgan örtü', Tent: 'kamp', Rations: 'yemek azık erzak yiyecek', Waterskin: 'su matara', Torch: 'ışık', Lamp: 'ışık gaz lambası', 'Lantern, Hooded': 'ışık', 'Lantern, Bullseye': 'ışık', Candle: 'ışık',
  Rope: 'ip urgan', String: 'ip', Backpack: 'çanta', Pouch: 'cüzdan', Sack: 'torba', 'Bread (loaf)': 'somun yiyecek', 'Cheese (wedge)': 'yiyecek kaşar', 'Ale (mug)': 'içecek', "Healer's Kit": 'ilk yardım sargı', 'Potion of Healing': 'can iyileşme', Antitoxin: 'zehir ilacı',
  Tinderbox: 'ateş', Mirror: 'cam', Spyglass: 'teleskop', Crowbar: 'demir çubuk', Shovel: 'kazma', "Clothes, Traveler's": 'elbise kıyafet', 'Clothes, Fine': 'elbise kıyafet', Robe: 'elbise kıyafet', Costume: 'elbise kıyafet', 'Ink Pen': 'kalem tüy', Paper: 'defter',
  "Thieves' Tools": 'maymuncuk anahtar', Lute: 'saz', Handaxe: 'nacak', Dagger: 'bıçak', Longsword: 'kılıç', Shortbow: 'ok', Longbow: 'ok', 'Bag of Holding': 'dipsiz çanta', 'Broom of Flying': 'uçmak', 'Hunting Trap': 'tuzak', Net: 'tuzak', Chest: 'kutu',
};
// Büyük küçük harf ve Türkçe harf farkı aramayı bozmasın: "cakmak" da "Çakmak"ı bulur
const sade = s => String(s || '').toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g, c => 'cgiosuaiu'['çğıöşüâîû'.indexOf(c)]).replace(/[’']/g, '');
const metin = (k, t) => sade(`${k} ${t} ${HALK[k] || ''}`);
const uyar = (s, ara) => sade(ara).split(/\s+/).filter(Boolean).every(x => s.includes(x));
// Aramada adı o sözle başlayan öne gelir
const bul = (l, ara) => { const a = sade(ara).trim(), on = e => (sade(e.t).startsWith(a) || sade(e.k).startsWith(a) ? 0 : 1); return l.filter(e => uyar(e.s, a)).sort((x, y) => on(x) - on(y)); };

/* ───────── Görünüş ───────── */
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const resim = e => (e.r ? `<img class="rs" src="masa/pazar/e-${e.r}.webp" alt="" draggable="false" loading="lazy">` : `<svg class="rs" aria-hidden="true"><use href="#${e.ic}"/></svg>`);
const suzgec = (l, sec, ke) => l.map(([k, y]) => `<button data-ke="${ke}" data-k="${k}" aria-pressed="${sec === k}">${y}</button>`).join('');
const iskelet = () => `<section class="ke-raf" aria-label="Eşya rafı" hidden><div class="rf-bas"><h2>Eşya rafı</h2><input class="rf-ara" type="search" placeholder="Rafta ara" aria-label="Rafta ara" autocomplete="off"><button class="bag" data-ke="rafYaz" aria-expanded="false">Kendin yaz</button><button class="bag rf-kapa" data-ke="raf">Rafı kapat</button></div>
  <form class="rf-yaz" hidden><input name="ad" maxlength="60" placeholder="Eşyanın adı (örnek: Dedemin yüzüğü)" aria-label="Eşyanın adı" autocomplete="off"><input name="lb" type="number" min="0" max="1000" step="any" placeholder="Ağırlık (lb)" aria-label="Ağırlığı, lb"><button class="ana">Çantaya koy</button></form>
  <div class="ke-suz rf-suz" role="group" aria-label="Raftaki eşya türü"></div><div class="rf-izg"></div><div class="rf-alt"><p></p><div class="ke-snc"></div></div></section>`;
function izgara(l) {
  let g = '';
  return l.map(e => { const b = e.grup && e.grup !== g ? `<h3>${h(g = e.grup)}</h3>` : ''; return `${b}<button data-ke="al" data-k="${h(e.k)}">${resim(e)}<i></i><b>${h(e.k)}</b><small>${h(e.t)}</small></button>`; }).join('') || '<p>Bu adla bir eşya yok. "Kendin yaz"a basıp ekleyebilirsin.</p>';
}
const satir = e => `<li><button data-ke="al" data-k="${h(e.k)}" title="${h(e.d)}">${resim(e)}<span>${h(e.k)}<small>${h(e.t)}</small></span><em>Ekle</em><span class="n"></span></button></li>`;
const sonuc = s => (s ? `<span role="status"><b>${h(s.ad)}</b> çantanda${s.ek ? `, ${h(s.ek)}` : ''}</span><button class="bag" data-ke="geri">Geri al</button>` : '');
const bilgi = e => (e ? `<b>${h(e.t)}</b> ${h(e.d)}${e.lb ? ` ${h(e.lb)}.` : ''}` : 'Bir eşyanın üstüne gelince ne işe yaradığı burada yazar.');
// Bastığın eşyanın resmi çantana uçar
function uc(el, hedef) {
  const im = el.querySelector('.rs'); if (!im || !im.animate) return; const a = im.getBoundingClientRect(), b = hedef.getBoundingClientRect(), c = im.cloneNode(true);
  c.classList.add('rf-ucan'); c.style.width = c.style.height = a.width + 'px'; hedef.parentElement.append(c);
  c.animate([{ transform: `translate(${a.left}px,${a.top}px)` }, { transform: `translate(${b.left + 30}px,${b.top + b.height * 0.4}px) scale(.45)`, opacity: 0.15 }], { duration: 420, easing: 'cubic-bezier(.4,0,.2,1)' }).finished.catch(() => {}).then(() => c.remove());
}
kok.RAF = { TUR, HALK, tur, rafta, sade, metin, uyar, bul, resim, suzgec, iskelet, izgara, satir, sonuc, bilgi, uc };
})(typeof window !== 'undefined' ? window : globalThis);
