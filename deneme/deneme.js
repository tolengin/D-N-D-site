/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — DENEME MASASI (2026-12-31, kullanıcının isteği: "DM tarafını kontrol edebileyim")
   DM-DENE.html ya da index.html?deneme=dm açılınca masa kurulu, yolcular oturmuş gelir. İnternet gerekmez.
   • Site hiçbir şeyin sahte olduğunu bilmez: yalnızca bağlantı kütüphanesinin (window.Peer) yerine buradaki taklidi geçer. DM'in kodu gerçektir,
     yani burada görünen gerçek masada da öyledir.
   • Yolcular gerçek mesajlarla konuşur: zar istenince atar, fısıldayınca cevap verir, hasar alınca canı düşer, sırası gelince vurur.
   • "Gözünden bak": aynı masaya ikinci pencerede oyuncu olarak girilir (?deneme=oyuncu&kim=2). O yolcunun yerine sen geçersin, pencere
     kapanınca yolcu kaldığı yerden sürdürür. İki pencere postMessage ile konuşur (dosyadan açılınca da çalışır).
   • Gerçek kayıtlara dokunmaz: kayıt sekmenin geçici hafızasında (depo), haritalar ayrı bir veritabanında durur.
   Bu dosya yalnızca adreste ?deneme= varken yüklenir (index.html, betiklerin başı).
   ═══════════════════════════════════════════════════════════════════ */
(() => {
const Q = new URLSearchParams(location.search), ROL = Q.get('deneme') === 'oyuncu' ? 'oyuncu' : 'dm', KOD = 'DENEME';
const YOL = window.DENEME_YOLCU, KIM = Math.min(YOL.length, Math.max(1, parseInt(Q.get('kim'), 10) || 1)) - 1;
const PID = i => 'deneme' + (i + 1), kopya = o => JSON.parse(JSON.stringify(o)), bekle = (a, b) => a + Math.random() * (b - a);
const HEDEF = location.protocol === 'file:' ? '*' : location.origin, bizden = e => (location.protocol === 'file:' ? e.origin === 'null' || e.origin === 'file://' : e.origin === location.origin) && e.data && e.data.kervan === 1;
const esc = s => String(s ?? '').replace(/[&<>"]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]));

/* ───────── Kayıt: gerçek localStorage'a hiç dokunulmaz ───────── */
const GELEN = ROL === 'oyuncu' ? location.hash : '';                  // yolcunun DM penceresindeki son hâli
const ANAHTAR = `kervansaray-deneme-${ROL}${ROL === 'oyuncu' ? KIM + 1 : ''}`;
function ilkKayit() {
  const s = { v: 1, welcomed: true, acilisGordu: true, order: [], chars: {}, activeId: 'benim' };
  if (ROL === 'dm') {
    s.chars.benim = { id: 'benim', view: 'sade', name: 'Hancı Halil', species: 'Human', cls: 'Fighter', level: 5, xp: 6500, abilities: { str: 14, dex: 12, con: 14, int: 11, wis: 15, cha: 13 }, hp: { cur: 40, max: 40, temp: 0 }, ac: 12 };
    s.net = { role: 'dm', code: KOD, name: 'Usta', pid: 'denemedm' }; s.saat = { gun: 3, dk: 1170 };
    const npc = (id, ad, img, can, max, ac, ini, silah, vur, hasar, ek) => Object.assign({ id, ad, img, can, max, ac, ini, silah, vur, hasar, gor: true, canGor: false, kz: { str: 0, dex: 1, con: 1, int: 0, wis: 0, cha: 0 } }, ek);
    s.npcs = [npc('ndene1', 'Goblin', 'goblin', 10, 10, 15, 2, 'Scimitar', 4, '1d6+2 slashing'), npc('ndene2', 'Goblin 2', 'goblin', 4, 10, 15, 2, 'Scimitar', 4, '1d6+2 slashing', { canGor: true }),
      npc('ndene3', 'Ork', 'ork', 15, 15, 13, 1, 'Greataxe', 5, '1d12+3 slashing', { gor: false }), npc('ndene4', 'Muhafız Kaya', '', 11, 11, 16, 1, 'Spear', 3, '1d6+1 piercing', { dost: true })];
    s.kisiler = [{ id: 'kdene1', ad: 'Hancı Halil', unvan: 'Kervansaray’ın sahibi', img: '', kucuk: '' }, { id: 'kdene2', ad: 'Tüccar Mirza', unvan: 'Doğudan yeni geldi', img: '', kucuk: '' }];
    s.dukkanlar = [{ id: 'ddene1', tur: 'pazar', ad: 'Mirza’nın tezgâhı', acik: true, calisan: 'kdene2' }, { id: 'ddene2', tur: 'silah', ad: 'Demirciler sokağı', acik: true, cins: 'k' }, { id: 'ddene3', tur: 'iksir', ad: 'Şifa kapısı', acik: true, cins: 'e' }, { id: 'ddene4', tur: 'buyu', ad: 'Kapalı sandık', acik: false, cins: 'k' }];   // mallar masa açılınca dizilir (baslat)
    s.partiKese = 21000;
    s.notlar = [{ id: 'notdene1', kim: 'dm', ad: 'Usta', m: 'Üçüncü kapı yalan söyler.', ts: Date.now(), ipucu: true }];
  } else {
    let c = null; try { c = JSON.parse(decodeURIComponent(GELEN.slice(3))); } catch (e) { /* adresle gelmedi: baştaki hâli */ }
    s.chars.benim = Object.assign(kopya(YOL[KIM].c), c, { id: 'benim', view: 'sade' });
    s.net = { role: 'player', code: KOD, name: YOL[KIM].ad, pid: PID(KIM) };
  }
  s.order = ['benim']; return JSON.stringify(s);
}
const yedek = {};                                                     // sekme hafızası kapalıysa
const depo = {
  getItem() { let v = null; try { v = sessionStorage.getItem(ANAHTAR); } catch (e) { v = yedek.v || null; } return v || ilkKayit(); },
  setItem(k, v) { try { sessionStorage.setItem(ANAHTAR, v); } catch (e) { yedek.v = v; } },
};
if (GELEN) { try { sessionStorage.removeItem(ANAHTAR); } catch (e) { /* yok say */ } history.replaceState(null, '', location.pathname + location.search); }   // yeni açıldı: DM'deki son hâliyle başla; yenilenirse kendi kaydı sürer

/* ───────── Taklit bağlantı: PeerJS'in sitenin kullandığı kadarı ───────── */
class Olay { constructor() { this.d = {}; } on(k, f) { (this.d[k] = this.d[k] || []).push(f); return this; } ol(k, v) { (this.d[k] || []).forEach(f => f(v)); } }
class Bag extends Olay {                                               // bir ucu site, öbür ucu alici(mesaj)
  constructor(meta, alici, biter) { super(); Object.assign(this, { metadata: meta, alici, biter, open: false }); }
  ac() { if (!this.bitti) { this.open = true; this.ol('open'); } }
  send(m) { if (this.open) { const k = kopya(m); setTimeout(() => { if (this.open) this.alici(k); }, 15); } }
  close() { if (this.bitti) return; this.bitti = true; this.open = false; setTimeout(() => { this.ol('close'); if (this.biter) this.biter(); }); }
}
let sunucu = null;                                                    // DM'in açık masası
class Peer extends Olay {
  constructor() { super(); this.destroyed = this.disconnected = false; if (ROL === 'dm') sunucu = this; setTimeout(() => { if (!this.destroyed) { this.ol('open', KOD); if (ROL === 'dm') masaAcildi(); } }, 30); }
  connect(kod, o) {                                                    // oyuncu penceresi: masa, bu pencereyi açan penceredir
    const ust = window.opener, b = new Bag(o.metadata, m => ust.postMessage({ kervan: 1, t: 'veri', m }, HEDEF), () => { try { ust.postMessage({ kervan: 1, t: 'kapat' }, HEDEF); } catch (e) { /* kapanmış */ } });
    if (!ust || ust.closed) { setTimeout(() => this.ol('error', { type: 'peer-unavailable' }), 50); return b; }
    this.bag = b; ust.postMessage({ kervan: 1, t: 'baglan', kim: KIM }, HEDEF); return b;
  }
  reconnect() {} destroy() { this.destroyed = true; if (this.bag) this.bag.close(); if (sunucu === this) { sunucu = null; yolcular.forEach(y => { clearInterval(y.nabiz); y.bag = null; }); } }
}
window.Peer = Peer;

/* ───────── Yolcular (DM penceresinde) ───────── */
let A = null, dolu = 4;                                               // A: sitenin verdiği işlevler (baslat)
const yolcular = YOL.map((y, i) => ({ i, y, c: null, bag: null, pen: null, seat: '', koptu: false, savas: '', tur: '', sozNo: 0, nabiz: 0 }));
const masada = () => yolcular.slice(0, dolu), hazir = () => masada().filter(o => o.bag && o.bag.open && !o.pen), adi = o => (o.c && o.c.name) || o.y.ad;
function masaAcildi() { yolcular.forEach(o => { if (o.i < dolu && !o.koptu) setTimeout(() => otur(o), 80 + o.i * 160); }); ciz(); }
function otur(o) {                                                     // yolcunun kendisi (bilgisayar) masaya bağlanır
  if (!sunucu || o.bag || o.pen) return;
  if (!o.c) o.c = A.normalize(kopya(o.y.c));
  const b = o.bag = new Bag({ pid: PID(o.i), name: o.y.ad }, m => duy(o, m), () => { if (o.bag === b) { o.bag = null; ciz(); } });
  sunucu.ol('connection', b); b.ac(); soyle(o, { t: 'hello' }); kagit(o, true); clearInterval(o.nabiz); o.nabiz = setInterval(() => { if (o.bag && !o.pen) soyle(o, { t: 'ping' }); }, 4000); ciz();
}
const soyle = (o, m) => { if (o.bag && !o.pen) o.bag.ol('data', kopya(m)); };
function kagit(o, resim) { const c = o.c; soyle(o, Object.assign({ t: 'sheet', char: Object.assign({}, c, { portrait: '', notes: c.notDm ? c.notes : '', defter: window.DEFTER.paylas(c.defter) }) }, resim ? { portrait: c.portrait } : {})); ciz(); }
const imza = n => (n > 0 ? `+ ${n}` : n < 0 ? `− ${-n}` : '');
function d20(o, ad, bonus, ek = {}) {                                  // sitedeki zarla aynı biçim: d20 + bonus
  const d = A.die(20), krit = d === 20, iska = d === 1;
  soyle(o, Object.assign({ t: 'roll', roll: { label: ad, total: String(d + bonus), detail: `d20 (${d}) ${imza(bonus)}`, flag: krit ? 'crit-hit' : iska ? 'crit-miss' : '', note: '', dice: [{ s: 20, v: d }] } }, ek.vur ? { krit, iska } : {}, ek)); return { d, top: d + bonus, krit, iska };
}
function zar(o, z, ek) { const t = A.zrTanim(z); return d20(o, `${t.en} (${t.tr})${ek || ''}`, A.zrBonus(o.c, z)); }
function vur(o, hedef) {
  const a = o.c.attacks[0]; if (!a || !hedef) return;
  o.vurus = { a, hedef, no: (o.vn = (o.vn || 0) + 1) };
  o.vurus.krit = d20(o, `${a.name}: vuruş zarı → ${hedef.ad}`, A.calc(o.c, () => A.mod(a.ab) + A.pb()), { vur: true, vn: o.vurus.no, hedef: hedef.id, silah: a.name }).krit;
}
function hasarAt(o) {
  const v = o.vurus; if (!v) return; o.vurus = null;
  const [, n, s] = /(\d+)d(\d+)/.exec(v.a.dmg) || [0, 1, 6], dice = Array.from({ length: n * (v.krit ? 2 : 1) }, () => ({ s: +s, v: A.die(+s) })), b = A.calc(o.c, () => A.mod(v.a.ab));
  soyle(o, { t: 'roll', roll: { label: `${v.a.name}: hasar → ${v.hedef.ad}`, total: String(Math.max(1, dice.reduce((t, d) => t + d.v, 0) + b)), detail: `${dice.length}d${s} (${dice.map(d => d.v).join(', ')}) ${imza(b)}`, flag: '', note: '', dice }, hedef: v.hedef.id, hasar: true, silah: v.a.name });
}
function duy(o, m) {                                                   // DM'den gelen mesaj: gerçek oyuncunun yapacağını yapar
  const c = o.c, sonra = (f, a = 900, b = 2600) => setTimeout(() => { if (o.bag && !o.pen) f(); }, bekle(a, b));
  if (m.you) o.seat = m.you;
  if (m.t === 'pong' && m.want) kagit(o, true);
  else if (m.t === 'zar-iste') { o.istek = m.id; sonra(() => {        // gizli istekte zar kimseye gösterilmez, yalnızca sonucu gider
    if (o.istek !== m.id) return; const t = A.zrTanim(m.z); if (!t) return; let r;
    if (m.gizli) { const d = A.die(20); r = { d, top: d + A.zrBonus(c, m.z), krit: d === 20 }; } else r = zar(o, m.z, ' · DM istedi');
    setTimeout(() => soyle(o, { t: 'zar-sonuc', id: m.id, total: r.top, kept: r.d, krit: r.krit }), m.gizli ? 0 : 1500);
  }); }
  else if (m.t === 'zar-iptal') { if (o.istek === m.id) o.istek = ''; }
  else if (m.t === 'hasar') { A.hasarDus(c, m.miktar, !!m.dogrudan); kagit(o); }
  else if (m.t === 'iyi') { c.hp.cur = Math.min(c.hp.max, Math.max(0, c.hp.cur) + m.miktar); kagit(o); }
  else if (m.t === 'xp') { c.xp += m.miktar; kagit(o); }
  else if (m.t === 'insp') { c.insp = !!m.on; kagit(o); }
  else if (m.t === 'esya-ver') { c.items.push({ qty: m.n || 1, name: m.k || (m.o && m.o.name) || 'Eşya', wt: 0, eq: false }); kagit(o); }
  else if (o.hesap && /^hesap-/.test(m.t) && m.id === o.hesap.id) {     // pazar: DM onayladı, geri çevirdi ya da başka fiyat söyledi
    if (m.t === 'hesap-karsi') sonra(() => soyle(o, { t: 'hesap-cevap', id: m.id, evet: true })); else { if (m.t === 'hesap-ok') { c.coins.gp = Math.max(0, (+c.coins.gp || 0) - Math.round(m.net / 100)); o.hesap.ver.forEach(([ad]) => { const i = c.items.findIndex(x => x.name === ad); if (i >= 0 && --c.items[i].qty <= 0) c.items.splice(i, 1); }); o.hesap.al.forEach(([k]) => c.items.push({ qty: 1, name: k, wt: 0, eq: false })); kagit(o); } o.hesap = null; soyle(o, { t: 'dukkan-bak', d: '' }); }
  }
  else if (m.t === 'kurt-sor') sonra(() => zar(o, 'save:' + m.sv));
  else if (m.t === 'soz') sonra(() => soyle(o, { t: 'soz', m: /\?\s*$/.test(m.m) ? 'Evet, öyle yapıyorum.' : 'Anladım. Kimseye belli etmem.' }), 1800, 3500);
  else if (m.t === 'vurus') { if (m.tuttu) sonra(() => hasarAt(o)); else o.vurus = null; }
  else if (m.t === 'kick') { o.koptu = true; o.bag.close(); }
  if ('savas' in m) {                                                  // welcome, roster, alan: savaş sırası (müziğin de 'sira'sı var, o değil)
    const s = m.sira, ben = s && s.liste.find(e => e.id === o.seat);
    if (!s) { o.savas = o.tur = ''; }
    else if (ben && ben.ini === null && o.savas !== 'ini') { o.savas = 'ini'; sonra(() => d20(o, 'İnisiyatif', A.calc(c, () => A.mod('dex')) + (c.initBonus || 0), { ini: true })); }
    else if (ben && s.simdi === o.seat && o.tur !== 't' + s.tur) { o.tur = 't' + s.tur; sonra(() => { const h = (m.npcs || []).filter(n => !n.dost && !s.liste.some(e => e.id === n.id && e.olu)); if (c.hp.cur > 0 && h.length) vur(o, h[A.die(h.length) - 1]); }, 1500, 2600); }
  }
}

/* ───────── "Gözünden bak": oyuncu penceresi ───────── */
function gozunden(i) {
  const o = yolcular[i]; if (o.pen && o.pen.w && !o.pen.w.closed) { o.pen.w.focus(); return; }
  const c = kopya(o.c || o.y.c); if (/^data:/.test(c.portrait || '')) delete c.portrait;
  const w = window.open(`${location.pathname}?deneme=oyuncu&kim=${i + 1}#c=${encodeURIComponent(JSON.stringify(c))}`, `kervan-deneme-${i + 1}`, `popup,width=${Math.min(1440, screen.availWidth - 80)},height=${Math.min(860, screen.availHeight - 80)},left=60,top=40`);
  if (!w) A.notify('Pencere açılamadı', 'Tarayıcı açılır pencereyi engelledi. Adres çubuğunun sağındaki simgeden izin ver.');
}
function penBit(o) { const b = o.pen && o.pen.b; o.pen = null; if (b) b.close(); setTimeout(() => otur(o), 900); ciz(); }
window.addEventListener('message', e => {
  if (!bizden(e)) return;
  const m = e.data;
  if (ROL === 'oyuncu') {                                              // oyuncu penceresi: masadan gelenler
    const b = e.source === window.opener && window.__dnBag; if (!b) return;
    if (m.t === 'acildi') b.ac(); else if (m.t === 'veri') { if (b.open) b.ol('data', m.m); } else if (m.t === 'kapat') b.close();
    return;
  }
  const o = m.t === 'baglan' ? yolcular[m.kim] : yolcular.find(x => x.pen && x.pen.w === e.source);
  if (!o || !sunucu) return;
  if (m.t === 'baglan') {
    const w = e.source, b = new Bag({ pid: PID(o.i), name: o.y.ad }, v => w.postMessage({ kervan: 1, t: 'veri', m: v }, HEDEF), () => { if (o.pen && o.pen.b === b) { try { w.postMessage({ kervan: 1, t: 'kapat' }, HEDEF); } catch (x) { /* kapanmış */ } penBit(o); } });
    o.pen = { w, b }; o.koptu = false; o.bag = null; clearInterval(o.nabiz); if (o.i >= dolu) dolu = o.i + 1;
    sunucu.ol('connection', b); b.ac(); w.postMessage({ kervan: 1, t: 'acildi' }, HEDEF); ciz();
  } else if (m.t === 'veri') {
    if (m.m && m.m.t === 'sheet') o.c = A.normalize(Object.assign(kopya(m.m.char), { portrait: m.m.portrait === undefined ? (o.c || {}).portrait || '' : m.m.portrait }));   // pencere kapanınca kaldığı yerden sürsün
    o.pen.b.ol('data', m.m);
  } else if (m.t === 'kapat') penBit(o);
});
if (ROL === 'dm') setInterval(() => yolcular.forEach(o => { if (o.pen && o.pen.w.closed) penBit(o); }), 1000);
else Object.defineProperty(Peer.prototype, 'bag', { get() { return window.__dnBag; }, set(b) { window.__dnBag = b; } });

/* ───────── Kumanda ───────── */
const IS = {
  zar: ['Zar atsınlar', 'Her yolcu bir yetenek zarı atar', () => hazir().forEach((o, i) => setTimeout(() => zar(o, ['skill:athletics', 'skill:arcana', 'skill:stealth', 'skill:persuasion', 'skill:religion', 'skill:survival', 'skill:performance', 'ability:wis'][o.i]), i * 700))],
  soz: ['Biri fısıldasın', 'Sırayla bir yolcu sana gizlice yazar', () => { const l = hazir().filter(o => o.y.soz), o = l[(IS.n = (IS.n || 0) + 1) % l.length]; if (o) soyle(o, { t: 'soz', m: o.y.soz[o.sozNo++ % o.y.soz.length] }); }],
  yara: ['Yaralansınlar', 'Herkes canının üçte birini yitirir', () => hazir().forEach(o => { A.hasarDus(o.c, Math.ceil(o.c.hp.max / 3)); kagit(o); })],
  iyi: ['İyileşsinler', 'Herkesin canı dolar, durumları kalkar', () => hazir().forEach(o => { Object.assign(o.c.hp, { cur: o.c.hp.max }); o.c.conds = []; o.c.exh = 0; o.c.ds = { s: 0, f: 0 }; kagit(o); })],
  sat: ['Biri el sıkışsın', 'Açık bir tezgâhta bir yolcu mal alır ve çantasından satar', () => { const l = (A.store.dukkanlar || []).filter(x => x.acik), d = l[(IS.s = (IS.s || 0) + 1) % (l.length || 1)], o = hazir().find(x => x.c.items.length && !x.hesap); if (!d) return A.notify('Açık tezgâh yok', 'Önce Pazar’dan bir tezgâh aç.'); if (!o) return; const k = Object.keys(d.esya).filter(x => !d.esya[x].giz && d.esya[x].stok !== 0 && d.esya[x].cp <= 1500)[0], it = o.c.items[0]; o.hesap = { id: A.kod().toLowerCase(), d: d.id, al: k ? [[k, 1]] : [], ver: [[it.name, 1]] }; soyle(o, { t: 'dukkan-bak', d: d.id }); soyle(o, Object.assign({ t: 'hesap', kim: 'ben', net: 1e8 }, o.hesap)); }],
  not: ['Defter açılsın', 'Bir yolcu defterinden sana yeni bir satır açar', () => { const o = hazir()[(IS.d = (IS.d || 0) + 1) % (hazir().length || 1)]; if (!o) return; const s = window.DEFTER.yaz(o.c.defter, 3, `Bu geceyi unutmayacağım. (${IS.d}. deneme satırı)`); if (s) s.g = 'dm'; kagit(o); }],
  kop: ['Biri kopsun', 'Sıradaki yolcunun bağlantısı gider; yeniden basınca döner', () => { const g = masada().find(o => o.koptu); if (g) { g.koptu = false; otur(g); } else { const o = hazir().pop(); if (o) { o.koptu = true; o.bag.close(); } } }],
  yeni: ['Yeni yolcu gelsin', 'En çok sekiz yolcu; sonuncusunun kâğıdı bomboş', () => { if (dolu < YOL.length) otur(yolcular[dolu++]); }],
};
let kutu = null, acik = true;
function ciz() {
  if (!kutu || ROL !== 'dm') return;
  const v = document.activeElement, odak = kutu.contains(v) ? v.dataset.d : '';
  kutu.innerHTML = `<button class="dn-bas" data-d="ac" aria-expanded="${acik}"><b>Deneme masası</b><span>${acik ? 'Küçült' : 'Aç'}</span></button>` + (acik ? `
    <p>Yolcular sahte, geri kalan her şey gerçek. Kayıtlı karakterlerine ve masana dokunmaz.</p>
    <h3>Oyuncunun gözünden bak</h3><ul>${masada().map(o => `<li><span><b>${esc(adi(o))}</b> ${o.pen ? 'sende' : o.koptu ? 'koptu' : esc(o.y.ad)}</span><button data-d="goz:${o.i}">${o.pen ? 'Pencereye geç' : 'Gözünden bak'}</button></li>`).join('')}</ul>
    <h3>Bir şey olsun</h3><div class="dn-is">${Object.entries(IS).filter(([, x]) => Array.isArray(x)).map(([k, [ad, ne]]) => `<button data-d="is:${k}" title="${ne}"${k === 'yeni' && dolu >= YOL.length ? ' disabled' : ''}>${k === 'kop' && masada().some(o => o.koptu) ? 'Kopan dönsün' : ad}</button>`).join('')}</div>
    <div class="dn-alt"><button data-d="bastan">Baştan başla</button><button data-d="cik">Denemeden çık</button></div>` : '');
  if (odak) { const b = kutu.querySelector(`[data-d="${odak}"]`); if (b) b.focus(); }
}
function bas(e) {
  const b = e.target.closest('[data-d]'); if (!b) return; const [k, v] = b.dataset.d.split(':');
  if (k === 'ac') { acik = !acik; ciz(); } else if (k === 'goz') gozunden(+v); else if (k === 'is') { IS[v][2](); ciz(); }
  else if (k === 'bastan' || k === 'cik') { yolcular.forEach(o => { if (o.pen && !o.pen.w.closed) o.pen.w.close(); }); depo.setItem = () => {}; try { sessionStorage.removeItem(ANAHTAR); sessionStorage.removeItem('kervan-iceride'); } catch (x) { /* yok say */ } if (k === 'cik') location.href = location.pathname; else location.reload(); }
}
function baslat(api) {                                                 // index.html, BÖLÜM 12: site kuruldu
  A = api;
  const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'deneme/deneme.css'; document.head.append(l);
  document.body.classList.add('deneme');
  if (ROL === 'dm') { kutu = document.createElement('aside'); kutu.id = 'denemeKutu'; kutu.setAttribute('aria-label', 'Deneme masası'); kutu.addEventListener('click', bas); document.body.append(kutu); ciz(); }
  else document.title = `${YOL[KIM].c.name || YOL[KIM].ad} (deneme)`;
}
window.DENEME = { rol: ROL, depo, baslat, db: 'kervansaray-deneme', yolcular, gozunden, is: k => IS[k][2]() };
})();
