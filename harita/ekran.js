/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — HARİTA: EKRAN (2026-12-31, onaylı taslaktan). window.HEKRAN
   Oyunu ve ağı tanımaz; her şeyi köprüden (index.html, BÖLÜM 10d) sorar: ac(a).
   DM: üç büyük başlangıç, araçlar, küçük pencereler, geri al, yolculuk kartları. Oyuncu: resmini görür; yola çıkmak ister, yer gösterir, not yazar.
   Kenara alınca (kenar) küçük bir cam olur: yalnızca bakılır ve yer gösterilir, masa arkada oynanır.
   Fare: basılı tut çiz, tekerlek yakınlaştır, boş yeri tutup kaydır. Dokunmatik: tek parmak çizer, iki parmak yakınlaştırır ve kaydırır.
   ═══════════════════════════════════════════════════════════════════ */
(() => {
'use strict';
const { zeminCiz, yuz, yumusak, orn, yaz, kurdele, haritaCiz, W, H, GX, GY, rng, kis, kar, uz, gur, R, BOYALI, kara, kiyiUz, YAPI, YER, chai, kule25, sur25, evCiz, tarlaCiz, MRK, cizR, norm, EVT, agacCiz, dagCiz, tepeCiz, tarlaOlc, tarlaKutu, tarlaEkle, tarlaSinir, TK, EKIN, tYerel, tAd, tarlaKes, tYol,
  yolGuncel, yakin, surGuncel, evDizYol, evFirca, yapiKoy, yolEkle, sehirHazir, nehirYap, yolBul, hazirUlke, yeniM, isimYap, sec, BINAAD, yapiMer, yapiR, BICIM } = window.HARITA;
const { acikMi, yeniKod, NOT_YAZI } = window.HVERI, { sisAc, sisCiz, oyuncuCiz, resimKur, resimKucult } = window.HKARE, HYOL = window.HYOL;
const kes = t => String(t ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), zar = Math.random, im = d => `<svg class="im" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
const SIM = Object.fromEntries(Object.entries({
  sec: '<path d="M5 3l5.5 16 2.6-6.4L19.5 10z"/>', sil: '<path d="M8.5 19.5 3.5 14.5 13 5l6.5 6.5-8 8zM8 10l6.500 6.500M7 19.500h13"/>', yazi: '<path d="M5 7V4.500h14V7M12 4.500v15M9 19.500h6"/>', geri: '<path d="M8.500 5 4 9.500 8.500 14M4 9.500h10a5.500 5.500 0 0 1 0 11h-3"/>',
  sol: '<path d="M14.500 5 7.500 12l7 7"/>', dag: '<path d="M2.500 19 9 7l4 7 2.500-4 6 9z"/>', yer: '<path d="M12 21s-6.500-6-6.500-11a6.500 6.500 0 0 1 13 0c0 5-6.500 11-6.500 11z"/><circle cx="12" cy="10" r="2.300"/>', ev: '<path d="M3.500 11.500 12 4l8.500 7.500M6 9.500v10.500h12V9.500M10.200 20v-5.500h3.600V20"/>', duzen: '<path d="M4 4h6.500v6.500H4zM13.500 4H20v6.500h-6.500zM4 13.500h6.500V20H4zM13.500 13.500H20V20h-6.500z"/>',
  goz: '<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12z"/><circle cx="12" cy="12" r="2.800"/>', gizli: '<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12zM4 20 20 4"/>', piyon: '<circle cx="12" cy="6.500" r="3.200"/><path d="M10.500 9.500c0 4-1.500 6-4 8.500v2.500h11V18c-2.500-2.500-4-4.500-4-8.500"/>',
  goster: '<circle cx="12" cy="12" r="2.500"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="9.500"/>', not: '<path d="M4.500 19.500 5.500 15 16 4.500l3.500 3.500L9 18.500zM13.500 7l3.500 3.500"/>', zar: '<rect x="4" y="4" width="16" height="16" rx="2.500"/><path d="M8.500 8.500h.010M15.500 15.500h.010M15.500 8.500h.010M8.500 15.500h.010M12 12h.010" stroke-width="2.600"/>', yeni: '<path d="M6 3.500h8l4.500 4.500v12.500H6zM14 3.500V8h4.500M12 11.500v5.500M9.200 14.200h5.600"/>',
  kapi: '<path d="M5 20.500V10a7 7 0 0 1 14 0v10.500M3 20.500h18M12 3v17.500M9.500 13v1.500M14.500 13v1.500"/>', kilit: '<rect x="5" y="10.500" width="14" height="9.500"/><path d="M8 10.500V8a4 4 0 0 1 8 0v2.500M12 14v2.500"/>', acik: '<rect x="5" y="10.500" width="14" height="9.500"/><path d="M8 10.500V7a4 4 0 0 1 7.700-1.500M12 14v2.500"/>', cop: '<path d="M4 7h16M9.500 7V4.500h5V7M6 7l1 13h10l1-13M10 11v5.500M14 11v5.500"/>',
  dondur: '<path d="M19.500 12a7.500 7.500 0 1 1-2.500-5.600M17.500 2.500v4.200h-4.200"/>', kucult: '<circle cx="12" cy="12" r="8.500"/><path d="M8 12h8"/>', buyut: '<circle cx="12" cy="12" r="8.500"/><path d="M8 12h8M12 8v8"/>', ekin: '<path d="M12 21V9M12 9c0-2.600 0-4.400 0-6 1.700 1.300 2.200 3.400 0 6zM12 14c-3 0-4.600-1.600-4.700-4.400C10 9.700 12 11 12 14zM12 14c3 0 4.600-1.600 4.700-4.400C14 9.700 12 11 12 14zM12 19c-3 0-4.600-1.600-4.700-4.400C10 14.700 12 16 12 19zM12 19c3 0 4.600-1.600 4.700-4.400C14 14.700 12 16 12 19z"/>',
  kapa: '<path d="M6 6l12 12M18 6 6 18"/>', kenar: '<path d="M4 5h16v14H4zM13 12h7v7h-7z"/>', tam: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>', menu: '<path d="M4 7h16M4 12h16M4 17h16"/>', savas: '<path d="M4 4l11.500 11.500M20 4 8.500 15.500M4 4v3M4 4h3M20 4v3M20 4h-3M12.500 18.500l6-6M11.500 18.500l-6-6M15.500 15.500 20 20M8.500 15.500 4 20"/>', masa: '<ellipse cx="12" cy="8" rx="9" ry="3.500"/><path d="M12 11.500V20M8 20h8"/>',
}).map(([k, d]) => [k, im(d)]));

/* ── Durum: ekran kapansa da araç, geçmiş ve bakış kalır ── */
const S = { a: null, m: null, u: null, cYer: null, sek: { ulke: 'arazi', sehir: 'zemin' }, goz: 'dm', arac: 'sec', aracO: 'git', boy: 60, yolG: 11, yolEv: false, evB: 1, sira: [], no: -1, soru: null, istek: null, hedefSec: '', v: { k: 1, x: 0, y: 0 }, kenar: false, menu: false, koy: null };
let kok = null, cv = null, cx = null, taban = null, raf = 0, kirli = true, ciz = true, fare = null, secili = null, cizgi = null, surukle = null, tutma = null, kutu = null, aclNe = null, basTur = 'ulke', silinecek = '', cw = 1, ch = 1, dpr = 1;
const FI = { bas: null }, parmak = new Map(); let ikili = null;
const $ = q => kok.querySelector('#hk-' + q), $$ = q => [...kok.querySelectorAll(q)], M = () => S.m, ulkede = () => !!S.m && S.m.tur === 'ulke', dmMi = () => !!S.a && S.a.dm, dm = () => dmMi() && S.goz === 'dm', arac = () => (dmMi() ? S.arac : S.aracO), uyan = () => { ciz = true; }, kirlet = () => { kirli = true; };
const de = t => { const e = $('de'); if (S.kenar) return S.a.de(t); e.textContent = t; e.classList.add('var'); clearTimeout(de.z); de.z = setTimeout(() => e.classList.remove('var'), 3600); };
const adYaz = () => { const t = S.m && S.m.ad || 'Harita'; $('adi').textContent = t; $('kadi').textContent = t; };
const oynandi = m => { if (dmMi()) S.a.degisti(m || M()); };

/* ── Geri al ── */
const DIZI = ['dag', 'tepe', 'agac', 'tarla', 'nehir', 'yol', 'ev', 'yapi', 'yazi'], gecmis = new WeakMap(), gec = m => gecmis.get(m) || [];
function kopya(m) { const o = { f: m.f.slice(), sis: m.sis.slice(), ad: m.ad, adYer: m.adYer && m.adYer.slice(), sur: m.sur.map(s => ({ p: s.p.map(q => ({ x: q.x, y: q.y })) })), yer: m.yer.map(y => ({ ...y })), hazir: m.hazir }; DIZI.forEach(k => { o[k] = structuredClone(m[k]); }); return o; }
const anla = () => { const l = gec(M()); l.push(kopya(M())); if (l.length > 30) l.shift(); gecmis.set(M(), l); $('geri').disabled = false; oynandi(); };
const vazgec = () => { gec(M()).pop(); };
function geriAl() { const l = gec(M()); if (!l.length) return; aclKapat(); const o = l.pop(), m = M(), degis = o.f.some((x, i) => x !== m.f[i]); Object.assign(m, o, { sisR: null }); if (degis) zeminCiz(m); yolGuncel(m); oynandi(); arayuz(); }

/* ── Kurma ── */
function bosHarita(tur, ad) { const m = yeniM(tur, zar() * 1e6 | 0); m.ad = ad; m.adYer = [W / 2, 84]; m.kose = [118, H - 108]; zeminCiz(m); yolGuncel(m); return m; }
function git(m) { aclKapat(); S.m = m; S.u = m ? (m.tur === 'ulke' || !m.ust ? m : S.a.kokM(m)) : null; S.arac = 'sec'; S.aracO = !m || m.tur === 'ulke' ? 'git' : 'goster'; S.soru = S.istek = null; S.hedefSec = ''; bakis0(); if (m) S.a.baktin(m.id); arayuz(); }
function sehirOner(y, m) {                                               // yerin çevresine bakıp şehre uygun biçimi seçer
  const boy = y.tur === 'koy' ? 0 : y.tur === 'kale' ? 1 : 2; let b = 'eski'; if (m && !m.resim && m.tur === 'ulke') { if (kiyiUz(m, y.x, y.y) < 62) b = 'liman'; else if (m.nehir.some(p => p.some(q => uz(q, y) < 60))) b = 'nehir'; else if (y.tur === 'kale' || m.dag.some(d => uz(d, y) < 100)) b = 'tepe'; else if (y.tur === 'koy') b = 'yol'; else if (y.x % 2 > 1) b = 'duzenli'; }
  return { bicim: b, boy };
}
const sehirKur = (o, ad) => sehirHazir({ ad, tohum: zar() * 1e6 | 0, ...o });
async function iceri(y) {
  aclKapat(); if (!y.ic) { if (!dmMi()) return de('DM bu yerin içini henüz göstermedi.'); S.cYer = { y, m: M() }; return basla('sehir'); }
  const m = await S.a.yukle(y.ic); if (!S.a) return; if (!m) { if (dmMi()) { S.cYer = { y, m: M() }; return basla('sehir'); } return de('Şehrin haritası geliyor, birazdan yeniden dene.'); } git(m);
}
async function disari() { const m = await S.a.yukle(M().ust); if (m && S.a) git(m); }

/* ── Açılış: üç büyük seçenek ve kayıtlı haritalar ── */
const ornekT = 4, basAcik = () => !!kok && !$('bas').hidden;
const kalem = (c, x, y) => { c.save(); c.translate(x, y); c.rotate(.7); c.scale(2.4, 2.4); c.lineWidth = 1.6; c.strokeStyle = R.murek; yuz(c, [[0, 0], [-6, -16], [6, -16]], R.duvar); yuz(c, [[-6, -16], [6, -16], [6, -90], [-6, -90]], '#b98a34'); yuz(c, [[-6, -90], [6, -90], [6, -102], [-6, -102]], R.kirmizi); c.restore(); };
function basla(tur) {
  basTur = tur; const s = tur === 'sehir', y = s && S.cYer.y; $('bas').hidden = false; kok.dataset.bas = 1; $('basB').textContent = s ? `${y.ad || 'Burası'} nasıl bir yer?` : 'Haritan nasıl başlasın?'; $('basA').textContent = s ? 'İçini nasıl kurmak istersin? Sonradan her şeyi değiştirebilirsin.' : 'Hangisini seçersen seç, üstünde sonradan her şeyi değiştirebilirsin. Oyuncular, sen “Masaya aç” diyene kadar görmez.';
  $('y1').textContent = s ? 'Hazır şehir' : 'Hazır harita'; $('y1a').textContent = s ? 'Sokakları, hanı, demircisi yerinde bir yer çıkar.' : 'Denizi, dağları, şehirleri ve yollarıyla bir ülke çıkar.'; $('y2a').textContent = s ? 'Sokağı sen çekersin, evleri yanına sen koyarsın.' : 'Boş bir denize karaları, dağları, şehirleri sen koyarsın.'; $('y3a').textContent = s ? 'Şehrin çizimi varsa koy, üstüne binalar ekle.' : 'Elindeki haritayı koy, üstüne şehirler ve yollar ekle.';
  $('basVaz').hidden = !M(); const [a, b, c] = $$('.hk-uclu canvas').map(q => { const g = q.getContext('2d'); g.setTransform(.4, 0, 0, .4, 0, 0); g.clearRect(0, 0, W, H); return g; });
  const o = s ? sehirKur(sehirOner(y, S.cYer.m), y.ad) : hazirUlke(M() || S.a.liste().length ? zar() * 1e6 | 0 : ornekT); basla.o = o; haritaCiz(a, o);
  const n = bosHarita(tur, ''); n.kose = null; if (s) { n.yol = [{ p: chai([{ x: -20, y: 620 }, { x: 420, y: 520 }, { x: 800, y: 560 }, { x: 1150, y: 450 }]), g: 26 }]; yolGuncel(n); const r = rng(5); evDizYol(n, { p: n.yol[0].p.filter(q => q.x < 800), g: 26 }, r, 2.6); yapiKoy(n, 'han', 960, 700, 2.4, ''); } else { for (let j = 0; j < GY; j++) for (let i = 0; i < GX; i++) n.f[j * GX + i] = kis(1.25 - Math.hypot((i - 70) / 46, (j - 55) / 30), 0, 1); zeminCiz(n); n.dag = [[560, 480, 1.9], [660, 540, 2.2], [770, 500, 1.8]].map(([x, y, k], i) => ({ x, y, s: k, t: i * 77 + 5 })); } haritaCiz(b, n);
  kalem(b, s ? 1150 : 1010, s ? 450 : 400); const r = bosHarita('ulke', ''); r.f = hazirUlke(ornekT + 3).f; r.tohum = ornekT + 3; zeminCiz(r, BOYALI); c.fillStyle = '#d9c091'; c.fillRect(0, 0, W, H); c.imageSmoothingEnabled = true; c.save(); c.translate(800, 500); c.rotate(-.05); c.fillStyle = '#f4efe4'; c.shadowColor = 'rgba(40,20,5,.5)'; c.shadowBlur = 24; c.fillRect(-660, -410, 1320, 820); c.shadowColor = 'transparent'; c.drawImage(r.zemin, -620, -372, 1240, 744); c.lineWidth = 1.2; c.strokeStyle = R.murek; for (const [k, x, y, b] of s ? [['han', -160, 40, 3], ['tapinak', 170, -30, 3]] : [['kale', -160, 40, 1.7], ['konak', 180, -40, 2]]) { c.save(); c.translate(x, y); c.scale(b, b); YAPI[k].ciz(c); c.restore(); } c.restore();
  listeCiz(); $('bas').scrollTop = 0; const i = kok.querySelector('.hk-uclu button'); i.focus({ preventScroll: true });
}
function listeCiz() {
  const l = basTur === 'ulke' ? S.a.liste() : [], k = $('kayitli'); k.hidden = !l.length && basTur !== 'ulke'; $('dosyaS').hidden = basTur !== 'ulke';
  $('liste').innerHTML = l.map(h => `<li data-id="${kes(h.id)}"><button data-l="ac"><img alt="" data-k="${kes(h.id)}"><span class="hk-y"><strong>${kes(h.ad || 'Adsız diyar')}</strong><small>${h.masada ? 'Masada açık' : 'Yalnızca sende'}</small></span></button><button data-l="sil" class="hk-kirmizi">${silinecek === h.id ? 'Emin misin? İçindeki şehirlerle silinir' : 'Sil'}</button></li>`).join('');
  $('listeB').textContent = l.length ? 'Haritaların' : ''; l.forEach(h => S.a.kucuk(h.id).then(d => { const i = kok && kok.querySelector(`img[data-k="${h.id}"]`); if (i && d) i.src = d; }));
}
async function secim(ne) {
  if (ne === 'resim') return $('dosya').click(); const s = basTur === 'sehir'; let m;
  if (s) { m = ne === 'hazir' ? basla.o : bosHarita('sehir', S.cYer.y.ad); if (ne === 'bos') m.ol = [1.5, 1.22, 1][sehirOner(S.cYer.y, S.cYer.m).boy]; S.sek.sehir = 'zemin'; }
  else if (ne === 'hazir') { S.sira.length = 0; S.sira.push(basla.o); S.no = 0; m = basla.o; S.sek.ulke = 'yerler'; } else { m = bosHarita('ulke', 'Adsız diyar'); S.sek.ulke = 'arazi'; }
  bitir(m); if (ne === 'bos') { S.boy = 110; aracSec(s ? 'yol' : 'kara'); }
}
function bitir(m) { basKapat(); if (basTur === 'sehir') { m.ad = S.cYer.y.ad; S.a.yeni(m, S.cYer.m); S.cYer.y.ic = m.id; oynandi(S.cYer.m); } else S.a.yeni(m, null); git(m); }
const basKapat = () => { $('bas').hidden = true; delete kok.dataset.bas; silinecek = ''; boyutla(); };
function rastgele(yon) {                                                 // hazır haritalar arasında gez; dokunulmamış olan kayıttan düşer
  const e = S.sira[S.no], y = S.no + yon; if (y < 0) return; aclKapat(); if (y >= S.sira.length) S.sira.push(hazirUlke(zar() * 1e6 | 0));
  if (e && !gec(e).length && !e.yer.some(o => o.ic) && !S.a.masadaMi(e.id)) S.a.sil(e.id); S.no = y; const m = S.sira[y]; S.a.yeni(m, null); git(m);
}
async function dosyaSec(d) {
  if (!d) return; if (!/^image\/(png|jpeg|webp)$/.test(d.type)) return de('Bu dosya bir resim değil. PNG, JPG ya da WEBP seç.'); if (d.size > 25e6) return de('Bu resim çok büyük. 25 MB’tan küçük bir resim seç.');
  let u; try { u = await resimKucult(d); } catch (e) { return de('Bu resim açılamadı. Başka bir resim dene.'); }
  const m = bosHarita(basTur, 'Haritam'); m.f.fill(1); zeminCiz(m); await resimKur(m, u); m.kose = m.adYer = null; m.ol = basTur === 'sehir' ? 1.3 : 1; m.sis.fill(1); if (!S.a) return; S.sek[basTur] = basTur === 'sehir' ? 'binalar' : 'yerler'; bitir(m); de('Resmin hazır. Soldan yer seçip üstüne koyabilirsin.');
}

/* ── Bakış: harita alanı doldurur, 1600 x 1000 birim onun içinde yakınlaşır ve kayar ── */
const olcu = () => { const s = Math.min(cw / W, ch / H) * S.v.k; return { r: cv.getBoundingClientRect(), s }; };
const harY = e => { const { r, s } = olcu(); return { x: (e.clientX - r.x) / s + S.v.x, y: (e.clientY - r.y) / s + S.v.y }; }, ekranda = q => { const { r, s } = olcu(); return [r.x + (q.x - S.v.x) * s, r.y + (q.y - S.v.y) * s]; };
function bakisDuz() { const s = Math.min(cw / W, ch / H) * S.v.k, vw = cw / s, vh = ch / s; S.v.x = W <= vw ? (W - vw) / 2 : kis(S.v.x, 0, W - vw); S.v.y = H <= vh ? (H - vh) / 2 : kis(S.v.y, 0, H - vh); if ($('tum')) $('tum').hidden = S.v.k < 1.01; kirlet(); }
const bakis0 = () => { S.v = { k: 1, x: 0, y: 0 }; if (cv) bakisDuz(); };
function yakinlas(k, px, py) { const e = { clientX: px, clientY: py }, q = harY(e); S.v.k = kis(k, 1, dmMi() ? 6 : 4); const { r, s } = olcu(); S.v.x = q.x - (px - r.x) / s; S.v.y = q.y - (py - r.y) / s; bakisDuz(); }
function boyutla() { if (!cv) return; const r = cv.parentElement.getBoundingClientRect(); cw = Math.max(50, r.width); ch = Math.max(50, r.height); dpr = Math.min(devicePixelRatio || 1, 2); cv.width = taban.width = cw * dpr | 0; cv.height = taban.height = ch * dpr | 0; bakisDuz(); }
const donus = c => { const s = olcu().s * dpr; c.setTransform(s, 0, 0, s, -S.v.x * s, -S.v.y * s); };

/* ── Çizim ── */
function tabanCiz() {
  const c = taban.getContext('2d'), m = M(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, taban.width, taban.height); kirli = false; ciz = true; if (!m) return; c.save(); donus(c); c.beginPath(); c.rect(0, 0, W, H); c.clip();
  if (!dmMi()) { c.imageSmoothingQuality = 'high'; if (m.cv) c.drawImage(m.cv, 0, 0, W, H); } else if (S.goz !== 'dm') oyuncuCiz(c, m); else { haritaCiz(c, m); if (m.tur === 'ulke' && /^(ac|kapat)$/.test(S.arac)) sisCiz(c, m, .78); }
  c.restore();
}
function yolIzi(c, y, renk) { const p = y.p.map(q => ({ x: q[0], y: q[1] })); yumusak(c, p); c.setLineDash([2, 11]); c.lineCap = 'round'; c.lineWidth = 6; c.strokeStyle = renk; c.stroke(); c.setLineDash([]); for (const [g, x, z] of HYOL.gunler(y)) { c.fillStyle = '#f3e6c4'; c.strokeStyle = R.murek; c.lineWidth = 2; c.beginPath(); c.arc(x, z, 11, 0, 7); c.fill(); c.stroke(); c.fillStyle = R.yazi; c.font = '700 15px Figtree, sans-serif'; c.letterSpacing = '0px'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(g, x, z + 1); }
  for (const o of y.olay || []) { const q = HYOL.yolda(y, o.s / HYOL.SAAT); c.save(); c.translate(q.x, q.y); c.rotate(Math.PI / 4); c.fillStyle = R.kirmizi; c.strokeStyle = '#f3e6c4'; c.lineWidth = 2.5; c.beginPath(); c.rect(-7, -7, 14, 14); c.fill(); c.stroke(); c.restore(); } }
function piyonCiz(c, p) { c.save(); c.translate(p.x, p.y); c.lineJoin = 'round'; c.lineWidth = 2.2; c.strokeStyle = p.ben ? '#fff3d6' : '#24160c'; c.fillStyle = 'rgba(50,28,10,.35)'; c.beginPath(); c.ellipse(4, 2, 14, 5, 0, 0, 7); c.fill(); c.fillStyle = p.renk; c.beginPath(); c.moveTo(-11, 2); c.quadraticCurveTo(-4, -8, -4, -19); c.lineTo(4, -19); c.quadraticCurveTo(4, -8, 11, 2); c.quadraticCurveTo(0, 6, -11, 2); c.fill(); c.stroke(); c.beginPath(); c.arc(0, -25, 8, 0, 7); c.fill(); c.stroke(); c.fillStyle = '#fff'; c.strokeStyle = 'rgba(20,10,4,.75)'; c.lineWidth = 2; c.font = '700 11px Figtree, sans-serif'; c.letterSpacing = '0px'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.strokeText([...p.ad][0] || '?', 0, -24.5); c.fillText([...p.ad][0] || '?', 0, -24.5); c.restore(); }
function piyonlar() {                                                  // aynı yerdekiler yan yana, yerin adının altında durur
  const m = M(), l = S.a.piyonlar(m.id), yl = m.tur === 'ulke' ? S.a.yolculuk() : [];
  l.forEach(p => { const y = yl.find(o => o.kim.includes(p.s)); if (y) Object.assign(p, HYOL.yerde(y)); p.x0 = p.x; p.y0 = p.y; });
  return l.map(p => { const ayni = l.filter(q => uz({ x: q.x0, y: q.y0 }, { x: p.x0, y: p.y0 }) < 6), s = ayni.indexOf(p); return { ...p, x: p.x0 + (s - (ayni.length - 1) / 2) * 23, y: p.y0 + 8 + (m.tur === 'ulke' ? 68 * kis(1.3 - Math.min(99, ...m.yer.map(q => uz(q, { x: p.x0, y: p.y0 }))) / 50, 0, 1) : 0) }; }).sort((a, b) => a.y - b.y);
}
const notKutu = (c, n) => { c.font = '30px Caveat, cursive'; c.letterSpacing = '0px'; return c.measureText(n.m).width + 18; };
function kare() {
  raf = 0; if (!S.a) return; raf = requestAnimationFrame(kare); if (basAcik() || document.hidden) return; const m = M(), png = m ? S.a.pingler(m.id) : [], yuru = m && m.tur === 'ulke' && S.a.yolculuk().some(y => y.kip !== 'dur');
  if (kirli) tabanCiz(); if (!ciz && !png.length && !yuru && !kare.png) return; ciz = false; kare.png = png.length > 0;
  const c = cx; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, cv.width, cv.height); c.drawImage(taban, 0, 0); if (!m) return; donus(c); c.lineJoin = c.lineCap = 'round';
  S.a.pinler(m.id).forEach(d => { c.save(); c.translate(d.x, d.y); c.globalAlpha = d.acik ? 1 : .55; c.lineWidth = 1.4; c.strokeStyle = R.murek; YAPI[d.tur === 'pazar' ? 'pazar' : 'dukkan'].ciz(c, { a: 0 }); c.restore(); yaz(c, d.ad + (d.acik ? '' : ' (kapalı)'), d.x, d.y + 24, 20); });
  if (m.tur === 'ulke') { S.a.yolculuk().forEach(y => yolIzi(c, y, '#a3211c')); const t = S.istek || S.soru || (dmMi() ? S.a.istekler()[0] : S.a.istegim()); if (t && t.p) yolIzi(c, { f: 0, t: 0, ...t }, '#2f5f8a'); }
  piyonlar().forEach(p => piyonCiz(c, p));
  S.a.notlar(m.id).forEach(n => { c.save(); const w = notKutu(c, n), sol = n.x + w + 20 > W; c.textAlign = 'left'; c.textBaseline = 'middle'; c.translate(n.x, n.y); const x0 = sol ? -10 - w : 10; c.fillStyle = 'rgba(246,235,205,.94)'; c.strokeStyle = 'rgba(74,47,26,.45)'; c.lineWidth = 1; c.beginPath(); c.rect(x0, -20, w, 38); c.fill(); c.stroke(); c.fillStyle = n.gizli ? '#6b5b48' : '#1d4f7c'; c.fillText(n.m, x0 + 9, 0); c.beginPath(); c.fillStyle = n.renk; c.arc(0, 0, 6, 0, 7); c.fill(); c.strokeStyle = R.murek; c.lineWidth = 2; c.stroke(); c.restore(); });
  const z = performance.now(); png.forEach(i => { const t = (z - i.t0) / 900 % 1; c.strokeStyle = i.renk; c.lineWidth = 5; c.globalAlpha = 1 - t; c.beginPath(); c.arc(i.x, i.y, 12 + t * 46, 0, 7); c.stroke(); c.globalAlpha = 1; c.fillStyle = i.renk; c.beginPath(); c.arc(i.x, i.y, 8, 0, 7); c.fill(); yaz(c, i.ad, i.x, i.y - 26, 24); });
  if (secili && m === secili.m) { const o = secili.o, k = secili.t; c.setLineDash([7, 6]); c.strokeStyle = R.kirmizi; c.lineWidth = 2.5; c.beginPath(); if (k === 'yapi') { const q = yapiMer(o); c.arc(q.x, q.y, yapiR(o) + 5, 0, 7); } else if (k === 'tarla') tYol(c, tarlaSinir(o, -2)); else c.arc(o.x, o.y - (k === 'yer' ? 10 : 0), k === 'ev' ? 20 : 40, 0, 7); c.stroke(); c.setLineDash([]); }
  if (fare && dm() && !S.kenar) izCiz(c, m);
}
function izCiz(c, m) {                                                  // farenin altında: fırça halkası, konacak bina, çizilen çizgi
  const a = S.arac; c.strokeStyle = 'rgba(60,34,14,.75)'; c.lineWidth = 2;
  if (a.startsWith('e-')) { c.save(); c.globalAlpha = .72; evCiz(c, tekEv(fare)); c.restore(); }
  else if (a.startsWith('t-')) { const k = kutu || { p: fare, a: tarlaAci(m, fare) }, C = Math.cos(k.a), D = Math.sin(k.a), h = kutu ? kutuHucre(k, fare) : null, t = tarlaOlc({ a: k.a, u: a.slice(2), r: .4, c: h || tarlaKutu(k.a, k.p, { x: k.p.x + C * 24 - D * 24, y: k.p.y + D * 24 + C * 24 }) }); if (h) { c.save(); c.globalAlpha = .8; tarlaCiz(c, t); c.restore(); } c.setLineDash([7, 5]); c.strokeStyle = 'rgba(60,34,14,.85)'; c.lineWidth = 2; tYol(c, tarlaSinir(t, -1)); c.stroke(); c.setLineDash([]); }
  else if (FIRCA.test(a)) { c.beginPath(); c.arc(fare.x, fare.y, fircaR(), 0, 7); c.stroke(); }
  else if (/^(b|y)-/.test(a)) { c.save(); c.globalAlpha = .65; c.translate(fare.x, fare.y); c.lineWidth = 1.4; c.strokeStyle = R.murek; if (a[0] === 'b') c.scale(m.ol, m.ol); (a[0] === 'b' ? YAPI : YER)[a.slice(2)].ciz(c, { a: aci(fare), t: 0 }); c.restore(); }
  if (cizgi && cizgi.length > 1) { yumusak(c, cizgi); c.lineWidth = a === 'yol' ? (m.tur === 'sehir' ? S.yolG * m.ol : 4) : 6; c.strokeStyle = a === 'nehir' ? R.su : a === 'yol' && m.tur === 'sehir' ? '#f7ecc9' : '#8b5a34'; c.stroke(); }
}

/* ── Araçlar ── */
const FIRCA = /^(kara|deniz|su|toprak|dag|tepe|orman|agac|ev|ac|kapat|sil)$/, fircaR = () => (S.arac === 'sil' ? Math.max(12, S.boy * .4) : S.boy);
const IPUC = { sec: 'Bir şeye tıkla: adı, ayarları açılır. Basılı tutup taşı.', kara: 'Basılı tutup gezdir, kara çıkar.', deniz: 'Basılı tutup gezdir, kara denize döner.', su: 'Nehir, göl ya da deniz için gezdir. Yol sudan geçerse köprü olur.', toprak: 'Suyu karaya çevirir.', dag: 'Gezdir, dağlar dizilir.', tepe: 'Gezdir, tepeler dizilir.', orman: 'Gezdir, orman büyür.', agac: 'Gezdir, ağaç dikilir.', nehir: 'Karada bir yere tıkla. Nehir denize yolunu kendi bulur.', yazi: 'Yazının yerine tıkla.', sil: 'Üstünden geçtiğin her şey silinir. Geri al ile döner.', ev: 'Gezdir, evler en yakın yola göre dizilir.', sur: 'Şehrin çevresini çiz. Kapılar yolun geçtiği yerde açılır.', ac: 'Oyuncuların göreceği yerin üstünden geç.', kapat: 'Oyunculardan saklanacak yerin üstünden geç.', git: 'Gitmek istediğin yere tıkla.', goster: 'Tıkladığın yer herkeste parlar.', not: 'Notun yerine tıkla.', burada: 'Şehrin neresindeysen oraya tıkla.' };
function aracSec(a) { aclKapat(); S.soru = null; if (dmMi()) { S.arac = a; if (S.goz !== 'dm' && !/^(sec|goster)$/.test(a)) S.goz = 'dm'; } else S.aracO = a; if (a !== 'sec' && matchMedia('(max-width:760px)').matches) S.menu = false; kirlet(); arayuz(1); }
function arayuz(yok) {
  if (!yok) kirlet(); uyan(); if (!kok) return; const m = M(), a = arac(), D = dmMi(); kok.dataset.sahne = m ? m.tur : 'ulke'; kok.dataset.goz = D ? 'dm' : 'oyuncu'; kok.classList.toggle('kenar', S.kenar); kok.classList.toggle('menu', S.menu); m && m.resim ? kok.dataset.resim = 1 : delete kok.dataset.resim;
  adYaz(); $('yeni').lastElementChild.textContent = m && m.tur === 'sehir' ? 'Baştan kur' : 'Haritalar'; $('don').hidden = !m || !m.ust; $('bos').hidden = !!m || D;
  $$('[data-a]').forEach(b => b.setAttribute('aria-pressed', b.dataset.a === a)); $$('[data-g]').forEach(b => b.setAttribute('aria-pressed', (S.goz !== 'dm') + '' === 'true')); const sh = m && m.hazir; $$('#hk-bicim button').forEach(b => b.setAttribute('aria-pressed', !!sh && sh.bicim === b.dataset.k)); $$('#hk-boyut button').forEach(b => b.setAttribute('aria-pressed', !!sh && sh.boy === +b.dataset.b));
  $('geri').disabled = !m || !gec(m).length; if (m) { $$('[data-sek]').forEach(b => b.setAttribute('aria-selected', S.sek[m.tur] === b.dataset.sek)); $$('[data-pane]').forEach(p => p.toggleAttribute('data-yok', S.sek[m.tur] !== p.dataset.pane)); } $('rast').hidden = !S.sira.includes(m); $('onc').disabled = S.no < 1;
  const b = $('masada'), acik = D && S.u && S.a.masadaMi(S.u.id); b.hidden = !D || !m; b.setAttribute('aria-pressed', !!acik); b.lastElementChild.textContent = acik ? 'Masada açık' : 'Masaya aç'; b.title = acik ? 'Oyuncular görüyor. Basınca masadan kaldırırsın.' : 'Oyuncular görmüyor. Basınca açtığın yerleri görürler.';
  $('ip').textContent = !m ? '' : S.koy ? `${S.koy}: haritada yerine tıkla.` : S.hedefSec ? 'Yeni gidecekleri yere tıkla.' : S.goz !== 'dm' && D ? 'Oyuncular haritayı böyle görüyor.' : (a[1] === '-' && a[0] === 'e' ? 'Her tıklamada bir ev konur. R tuşu döndürür.' : a.startsWith('t-') ? 'Basılı tutup kutu çiz. Aynı ekine değen kutular birleşir. R döndürür.' : a.startsWith('b-') ? 'Haritada yerine tıkla. R tuşu döndürür.' : IPUC[a]) || (a === 'yol' ? (ulkede() ? 'Bir şehirden ötekine çek, yolu kendi bulur. Boşlukta elinle çizersin.' : 'Basılı tutup sokağı çek.') : /^[by]-/.test(a) ? 'Haritada yerine tıkla.' : ''); cv.style.cursor = a === 'sec' && !S.koy && !S.hedefSec ? 'default' : 'crosshair';
  let h = ''; if (dm() && m) { if (FIRCA.test(a)) h += `<label>Fırça<input type="range" id="hk-fb" min="25" max="170" value="${S.boy}"></label>`; if (a === 'ev' || a.startsWith('e-')) h += [['Küçük', .82], ['Orta', 1], ['Büyük', 1.4]].map(([t, v]) => `<button data-eb="${v}" aria-pressed="${S.evB === v}">${t}</button>`).join(''); if (a === 'yol' && !ulkede()) h = [['Cadde', 15], ['Sokak', 11], ['Patika', 7]].map(([t, v]) => `<button data-yg="${v}" aria-pressed="${S.yolG === v}">${t}</button>`).join('') + `<label><input type="checkbox" id="hk-ye" ${S.yolEv ? 'checked' : ''}>Yanına ev de diz</label>`; } $('ayar').innerHTML = h; kartlar();
}
const vur = q => {                                                      // tıklanan şey: [tür, nesne]
  const m = M(), g = !dm(), l = []; m.yer.forEach(o => { if (!(g && dmMi() && (o.gizli || !acikMi(m, o))) && Math.abs(q.x - o.x) < 40 && q.y > o.y - 40 && q.y < o.y + 34) l.push(['yer', o]); });
  if (!g) {
    m.yapi.slice().sort((a, b) => b.y - a.y).forEach(o => { if (Math.abs(q.x - o.x) < YAPI[o.k].r * o.b && q.y > o.y - YAPI[o.k].h * o.b && q.y < o.y + 26 * o.b) l.push(['yapi', o]); }); m.yazi.forEach(o => { if (Math.abs(q.x - o.x) < o.ad.length * (o.b || 30) * .36 && Math.abs(q.y - o.y) < 20) l.push(['yazi', o]); });
    if (m.ad && m.adYer && Math.abs(q.x - m.adYer[0]) < 190 && Math.abs(q.y - m.adYer[1]) < 32) l.push(['kurdele', { get x() { return m.adYer[0]; }, set x(v) { m.adYer[0] = v; }, get y() { return m.adYer[1]; }, set y(v) { m.adYer[1] = v; } }]);
    m.ev.forEach(o => { if (uz(o, q) < o.w * .7) l.push(['ev', o]); }); m.tarla.forEach(o => { const v = tYerel(o.a, q), i = Math.floor(v[0] / TK), j = Math.floor(v[1] / TK); if (o.c.some(k => k[0] === i && k[1] === j)) l.push(['tarla', o]); });
  }
  if (dmMi() && S.arac === 'sec') piyonlar().forEach(p => { if (Math.abs(q.x - p.x) < 12 && q.y > p.y - 35 && q.y < p.y + 6) l.unshift(['piyon', p]); });
  S.a.pinler(m.id).forEach(o => { if (Math.abs(q.x - o.x) < 26 && q.y > o.y - 40 && q.y < o.y + 32) l.unshift(['pin', o]); });
  S.a.notlar(m.id).forEach(o => { const w = notKutu(cx, o), sol = o.x + w + 20 > W; if (Math.abs(q.y - o.y) < 22 && (sol ? q.x < o.x + 12 && q.x > o.x - w - 12 : q.x > o.x - 12 && q.x < o.x + w + 12)) l.unshift(['not', o]); }); return l[0];
};
function firca(q, kenar) {
  const m = M(), a = S.arac, b = fircaR(); if (!kenar && /^(kara|deniz|su|toprak)$/.test(a)) { if (q.y < 60) firca({ x: q.x, y: -10 }, 1); if (q.y > H - 60) firca({ x: q.x, y: H + 10 }, 1); if (q.x < 60) firca({ x: -10, y: q.y }, 1); if (q.x > W - 60) firca({ x: W + 10, y: q.y }, 1); }
  if (/^(kara|deniz|su|toprak)$/.test(a)) { const e = a === 'kara' || a === 'toprak', n = gur(m.tohum).n, k = m.tur === 'ulke' ? .5 : .16; for (let j = Math.max(0, (q.y - b * 1.4) / 10 | 0); j <= Math.min(GY - 1, (q.y + b * 1.4) / 10 | 0); j++) for (let i = Math.max(0, (q.x - b * 1.4) / 10 | 0); i <= Math.min(GX - 1, (q.x + b * 1.4) / 10 | 0); i++) { const x = (i + .5) * 10, y = (j + .5) * 10, d = Math.hypot(x - q.x, y - q.y) / (b * (1 + (n(x / 70 + 3, y / 70, 3) - .5) * k)), v = kis((1.35 - d) / .7, 0, 1), z = j * GX + i; m.f[z] = e ? Math.max(m.f[z], v) : Math.min(m.f[z], 1 - v); } FI.zemin = 1; }
  else if (a === 'dag' || a === 'tepe') { const l = m[a]; for (let i = 0; i < 10; i++) { const t = zar() * 6.283, u = Math.sqrt(zar()) * b * .9, o = { x: q.x + Math.cos(t) * u, y: q.y + Math.sin(t) * u, s: a === 'dag' ? .8 + zar() * .7 : .7 + zar() * .6, t: zar() * 1e6 | 0 }; if (kara(m, o.x, o.y) && kiyiUz(m, o.x, o.y) > 22 && ![...m.dag, ...m.tepe].some(z => Math.hypot(z.x - o.x, (z.y - o.y) * 1.7) < (a === 'dag' ? 58 : 46)) && !m.yer.some(z => uz(z, o) < 56)) { l.push(o); m.agac = m.agac.filter(z => Math.abs(z.x - o.x) > 26 || z.y < o.y - 34 || z.y > o.y + 14); } } }
  else if (a === 'orman' || a === 'agac') for (let i = 0; i < (a === 'orman' ? 14 : 5); i++) { const t = zar() * 6.283, u = Math.sqrt(zar()) * b, o = { x: q.x + Math.cos(t) * u, y: q.y + Math.sin(t) * u, s: .95 + zar() * .5, t: zar() * 1e6 | 0 }; if (m.agac.length < 9000 && kara(m, o.x, o.y) && kiyiUz(m, o.x, o.y) > 9 && !m.agac.some(z => Math.hypot(z.x - o.x, (z.y - o.y) * 1.3) < 15) && !m.dag.some(z => Math.abs(z.x - o.x) < 26 && o.y > z.y - 34 && o.y < z.y + 12) && !m.yer.some(z => uz(z, o) < 44) && !m.ev.some(z => uz(z, o) < 22) && !m.yapi.some(z => uz(yapiMer(z), o) < yapiR(z) + 8) && !yakin(m, o, 14)) m.agac.push(o); }
  else if (a === 'ev') evFirca(m, q, Math.max(b, 20), zar, S.evB * m.ol, 8);
  else if (a === 'ac' || a === 'kapat') sisAc(m, q.x, q.y, b, a === 'ac' ? 1 : 0);
  else if (a === 'sil') sil(m, q, b);
  kirlet();
}
const yakinDoru = (a, b, q) => { const x = b.x - a.x, y = b.y - a.y, t = kis(((q.x - a.x) * x + (q.y - a.y) * y) / (x * x + y * y || 1), 0, 1); return Math.hypot(a.x + x * t - q.x, a.y + y * t - q.y); };
function sil(m, q, b) {
  const uzak = o => uz(o, q) > b; for (const k of ['dag', 'tepe', 'agac', 'yazi']) m[k] = m[k].filter(uzak); m.ev = m.ev.filter(o => uz(o, q) > b + o.w * .3); m.yapi = m.yapi.filter(o => uz(yapiMer(o), q) > b * .6 + yapiR(o) * .5); m.yer = m.yer.filter(o => uz({ x: o.x, y: o.y - 10 }, q) > b * .6 + 14); tarlaKes(m, o => uz(o, q) < b);
  const bol = p => { const y = []; let l = []; for (const o of orn(p, 8)) if (uz(o, q) < b) { if (l.length > 3) y.push(l); l = []; } else l.push(o); if (l.length > 3) y.push(l); return y; }, deg = p => p.some((o, i) => uz(o, q) < b || (i && yakinDoru(o, p[i - 1], q) < b)); let v = 0;
  m.yol = m.yol.flatMap(y => (deg(y.p) ? (v = 1, bol(y.p).map(p => ({ p, g: y.g }))) : [y])); m.sur = m.sur.flatMap(s => (deg(s.p) ? (v = 1, bol(s.p).map(p => ({ p }))) : [s])); m.nehir = m.nehir.filter(p => !deg(p)); if (v) yolGuncel(m);
}
const ayikla = m => { const k = o => kara(m, o.x, o.y); for (const d of ['dag', 'tepe', 'agac', 'ev']) m[d] = m[d].filter(k); tarlaKes(m, o => !k(o)); if (m.tur === 'ulke') m.yer = m.yer.filter(k); m.yapi = m.yapi.filter(o => YAPI[o.k].suda || k(o)); m.ev = m.ev.filter(o => kiyiUz(m, o.x, o.y) > 13); };
function cizgiBit() {
  const m = M(), a = S.arac, p = cizgi, olmadi = t => { vazgec(); arayuz(1); de(t); }; cizgi = null;
  if (a === 'nehir') { if (p.length < 3) { if (!nehirYap(m, p[0].x, p[0].y)) return olmadi('Nehir buradan denize çıkamadı. Denize biraz daha yakın dene.'); } else m.nehir.push(p); }
  else if (a === 'sur') { if (p.length < 5) return olmadi('Suru basılı tutup çiz.'); p.push({ ...p[0] }); const s = { p: chai(chai(orn(p, 40))) }; m.sur.push(s); surGuncel(m); const y = o => { let u = 1e9; s.q.forEach(z => { u = Math.min(u, uz(z, o)); }); return u; }; m.ev = m.ev.filter(o => y(o) > 22); m.agac = m.agac.filter(o => y(o) > 24); }
  else if (m.tur === 'ulke') { const n = o => m.yer.find(y => uz(y, o) < 52), b = n(p[0]), s = n(p[p.length - 1]); if (b && s && b !== s) { const y = m.resim ? chai(orn(p, 24)) : yolBul(m, b, s); if (!y) return olmadi('Bu iki yerin arasında deniz var. Yol karadan gidemiyor.'); m.yol.push({ p: y, g: 3 }); } else if (p.length > 3) m.yol.push({ p: chai(orn(p, 24)), g: 3 }); else return olmadi('Yolu bir yerden ötekine basılı tutup çek.'); yolGuncel(m); }
  else { if (p.length < 3) return olmadi('Sokağı basılı tutup çek.'); const q = chai(orn(p, 26)); for (const i of [0, q.length - 1]) { const z = yakin(m, q[i], 26); if (z) q[i] = { x: z.px, y: z.py }; } const y = yolEkle(m, q, S.yolG * m.ol); surGuncel(m); if (S.yolEv) evDizYol(m, y, zar, S.evB * m.ol, null, .95); }
  oynandi(); arayuz();
}
const tarlaAci = (m, q) => { const t = m.tarla.find(t => { const s = tAd(t.c), v = tYerel(t.a, q); return [[0, 0], [12, 0], [-12, 0], [0, 12], [0, -12]].some(([i, j]) => s.has(Math.floor((v[0] + i) / TK) + ',' + Math.floor((v[1] + j) / TK))); }); return t ? t.a : (S.tarlaA || 0) * Math.PI / 8; };
/* Çizilen kutu; yalnızca tıklanırsa orta boy bir tarla */
const kutuHucre = (k, q) => { if (uz(k.p, q) > 9) return tarlaKutu(k.a, k.p, q); const C = Math.cos(k.a), D = Math.sin(k.a), P = (i, j) => ({ x: k.p.x + C * i - D * j, y: k.p.y + D * i + C * j }); return tarlaKutu(k.a, P(-50, -30), P(50, 30)); };
const aci = q => { const z = yakin(M(), q, 60 * M().ol); return (z ? z.a : 0) + (S.don || 0); }, tekEv = q => { S.evR ??= zar(); const k = S.evB * M().ol; return { x: q.x, y: q.y, w: 23 * k, h: 15.5 * k, a: aci(q), r: S.evR, t: S.arac.slice(2) }; };
const disi = q => q.x < 0 || q.y < 0 || q.x > W || q.y > H;

/* ── Fare ve parmak ── */
function basildi(e) {
  e.preventDefault(); const vardi = !$('acl').hidden, q = harY(e), m = M(), a = arac(), tutBasla = () => { tutma = { x: e.clientX, y: e.clientY, v: { ...S.v }, q, git: 0, vardi }; }; aclKapat(); document.activeElement?.blur?.(); if (!m) return; if (e.pointerType !== 'touch') { fare = q; uyan(); }
  if (e.button) { tutBasla(); tutma.git = 1; return; }
  if (!dm() || S.kenar || S.koy || S.hedefSec || a === 'goster') { tutBasla(); tutma.is = !vardi; return; }     // iş, parmak kalkınca (kaydırmak iş sayılmaz)
  if (vardi || (disi(q) && a !== 'sec')) return; if (e.pointerType === 'touch') fare = q;
  if (a === 'sec') { const v = vur(q); if (!v) { secili = null; return tutBasla(); } if (v[0] === 'not') return aclAc('not', v[1]); if (v[0] === 'pin') return S.a.pinBas(v[1].id); if (v[0] === 'piyon') { surukle = { t: 'piyon', o: v[1], q, x: v[1].x, y: v[1].y }; return; } surukle = { t: v[0], o: v[1], q, x: v[1].x, y: v[1].y, c: v[1].c }; return; }
  if (/^[by]-/.test(a)) {
    const k = a.slice(2), y = a[0] === 'y'; if (!m.resim && !kara(m, q.x, q.y) && !(YAPI[k] && !y && YAPI[k].suda)) return de('Burası su. Karada bir yer seç.'); if (YAPI[k]?.suda && !y && !m.resim && kiyiUz(m, q.x, q.y) > 60) return de('İskele suyun kenarına konur.'); if (y && m.yer.length >= window.HVERI.YER_EN) return de(`Bir haritada en çok ${window.HVERI.YER_EN} yer olur.`); anla(); let o;
    if (y) { o = { id: yeniKod(), x: q.x, y: q.y, tur: k, ad: '', t: zar() * 1e6 | 0 }; m.yer.push(o); m.agac = m.agac.filter(z => uz(z, o) > 44); m.dag = m.dag.filter(z => uz(z, o) > 40); m.tepe = m.tepe.filter(z => uz(z, o) > 44); } else { const ac = aci(q); o = yapiKoy(m, k, q.x, q.y, m.ol, ''); o.a = ac; S.don = 0; }
    oynandi(); arayuz(); return aclAc(y ? 'yer' : 'yapi', o, 1);
  }
  if (a === 'yazi') { anla(); const o = { x: q.x, y: q.y, ad: '', b: 30 }; m.yazi.push(o); return aclAc('yazi', o, 1); }
  if (a.startsWith('t-')) { kutu = { p: q, a: tarlaAci(m, q) }; return; }
  if (a.startsWith('e-')) { if (!m.resim && !kara(m, q.x, q.y)) return de('Burası su. Karada bir yer seç.'); anla(); { const e = tekEv(q); m.ev.push(e); tarlaKes(m, o => uz(o, q) < e.w * .62); } m.agac = m.agac.filter(z => uz(z, q) > 16); S.evR = zar(); return arayuz(); }
  anla(); if (/^(yol|sur|nehir)$/.test(a)) cizgi = [q]; else { FI.bas = q; firca(q); }
}
function oynadi(e) {
  const q = harY(e); uyan(); if (e.pointerType !== 'touch' || FI.bas || cizgi || kutu) fare = q;
  if (tutma) { if (!tutma.git && Math.hypot(e.clientX - tutma.x, e.clientY - tutma.y) < 7) return; tutma.git = 1; const s = olcu().s; S.v.x = tutma.v.x - (e.clientX - tutma.x) / s; S.v.y = tutma.v.y - (e.clientY - tutma.y) / s; bakisDuz(); return; }
  if (surukle) {
    const s = surukle; if (!s.git && uz(q, s.q) < 5) return; if (s.t === 'piyon') { s.git = 1; S.a.piyonTasi(s.o.s, q.x, q.y, false); return; } if (!s.git) { anla(); s.git = 1; }
    if (s.t === 'tarla') { const v = tYerel(s.o.a, { x: q.x - s.q.x, y: q.y - s.q.y }), i = Math.round(v[0] / TK), j = Math.round(v[1] / TK); if (i !== s.i || j !== s.j) { s.i = i; s.j = j; s.o.c = s.c.map(k => [k[0] + i, k[1] + j]); tarlaOlc(s.o); kirlet(); } return; } s.o.x = kis(s.x + q.x - s.q.x, 0, W); s.o.y = kis(s.y + q.y - s.q.y, 0, H); kirlet(); return;
  }
  if (cizgi) { if (uz(q, cizgi[cizgi.length - 1]) > 9) cizgi.push(q); return; }
  if (FI.bas) { const u = uz(q, FI.bas), ad = Math.max(8, fircaR() * .35); if (u > ad) { const n = Math.min(6, u / ad | 0); for (let i = 1; i <= n; i++) firca({ x: kar(FI.bas.x, q.x, i / n), y: kar(FI.bas.y, q.y, i / n) }); FI.bas = q; } if (FI.zemin) { FI.zemin = 0; FI.son = 1; zeminCiz(M()); } }
}
function birak(e) {
  uyan(); if (tutma) { const t = tutma; tutma = null; if (!t.git && t.is && !(e && e.type === 'pointercancel')) tiklandi(t.q); return; } if (cizgi) return cizgiBit();
  if (kutu) { const k = kutu, m = M(); kutu = null; if (!fare) return; const c = kutuHucre(k, fare); anla(); if (!tarlaEkle(m, k.a, c, S.arac.slice(2), zar())) { vazgec(); de('Burası su. Karada bir yer seç.'); } oynandi(); return arayuz(); }
  if (surukle) {
    const s = surukle, m = M(); surukle = null; if (s.t === 'piyon') { if (s.git && fare) S.a.piyonTasi(s.o.s, kis(fare.x, 0, W), kis(fare.y, 0, H), true); return arayuz(1); } if (!s.git) return aclAc(s.t, s.o);
    if (s.t === 'tarla') { m.tarla = m.tarla.filter(o => o !== s.o); if (!tarlaEkle(m, s.o.a, s.o.c, s.o.u, s.o.r, s.o.ad)) { m.tarla.push(tarlaOlc(Object.assign(s.o, { c: s.c }))); de('Orası su. Tarla eski yerine döndü.'); } }
    if (s.t === 'yapi') { m.yapi = m.yapi.filter(o => o !== s.o); if (!m.resim && !YAPI[s.o.k].suda && !kara(m, s.o.x, s.o.y)) { s.o.x = s.x; s.o.y = s.y; de('Orası su. Bina eski yerine döndü.'); } const y = yapiKoy(m, s.o.k, s.o.x, s.o.y, s.o.b, s.o.ad); if (s.o.gizli) y.gizli = true; y.a = s.o.a; }
    if (s.t === 'yer' && !m.resim && !kara(m, s.o.x, s.o.y)) { s.o.x = s.x; s.o.y = s.y; de('Orası su. Eski yerine döndü.'); } oynandi(); return arayuz();
  }
  if (FI.bas) { FI.bas = null; if (FI.son || FI.zemin) { FI.son = FI.zemin = 0; zeminCiz(M()); ayikla(M()); yolGuncel(M()); } oynandi(); arayuz(); }
}
function cizimVazgec() {                                                // ikinci parmak değdi: yarım kalan iş hiç olmamış gibi
  if (cizgi) { cizgi = null; vazgec(); } if (FI.bas) { FI.bas = null; FI.son = FI.zemin = 0; geriAl(); } if (surukle) { const s = surukle; surukle = null; if (s.git && s.t !== 'piyon') geriAl(); } kutu = tutma = null; fare = null; oynandi(); arayuz(1);
}
function dinle() {
  const orta = () => { const [a, b] = [...parmak.values()]; return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, u: Math.hypot(a.x - b.x, a.y - b.y) || 1 }; };
  cv.addEventListener('pointerdown', e => {
    try { cv.setPointerCapture(e.pointerId); } catch (h) { /* yok say */ } if (e.pointerType === 'touch') { parmak.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (parmak.size === 2) { cizimVazgec(); ikili = { ...orta(), k: S.v.k }; return; } if (parmak.size > 2 || ikili) return; }
    basildi(e);
  });
  cv.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch' && parmak.has(e.pointerId)) { parmak.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (ikili) { if (parmak.size < 2) return; const o = orta(), s = olcu().s; S.v.x -= (o.x - ikili.x) / s; S.v.y -= (o.y - ikili.y) / s; yakinlas(ikili.k * o.u / ikili.u, o.x, o.y); ikili.x = o.x; ikili.y = o.y; return; } }
    oynadi(e);
  });
  const kalk = e => { if (e.pointerType === 'touch') { parmak.delete(e.pointerId); if (ikili) { if (!parmak.size) ikili = null; return; } } birak(e); if (e.pointerType === 'touch') { fare = null; uyan(); } };
  cv.addEventListener('pointerup', kalk); cv.addEventListener('pointercancel', kalk); cv.addEventListener('pointerleave', () => { if (!FI.bas && !kutu && !surukle) { fare = null; uyan(); } }); cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('dblclick', e => { if (!M()) return; const v = vur(harY(e)); if (v && v[0] === 'yer' && arac() === 'sec') iceri(v[1]); });
  cv.addEventListener('wheel', e => { e.preventDefault(); aclKapat(); yakinlas(S.v.k * Math.exp(-e.deltaY * .0018), e.clientX, e.clientY); }, { passive: false });
}
/* Oyuncunun (ve "göster" ile DM'in) tek tıklaması */
function tiklandi(q) {
  const m = M(), a = arac(); if (disi(q)) return; if (S.koy) { S.koy = null; S.a.pinKoy(m.id, q.x, q.y); return arayuz(1); } if (S.hedefSec) { const id = S.hedefSec; S.hedefSec = ''; const v = vur(q); S.a.yon(id, q, v && v[0] === 'yer' ? v[1] : null); return arayuz(1); }
  const v = vur(q); if (v && v[0] === 'pin') return S.a.pinBas(v[1].id); if (S.kenar || a === 'goster' || (dmMi() && S.goz !== 'dm')) return S.a.goster(m.id, q.x, q.y); if (dmMi()) return;
  if (v && v[0] === 'not') return aclAc('not', v[1]); if (a === 'not') return aclAc('not', { x: q.x, y: q.y, m: '', ben: true, gizli: false }, 1); if (a === 'burada') return S.a.piyonTasi('', q.x, q.y, true);
  const y = v && v[0] === 'yer' ? v[1] : null; if (y && y.ic) return aclAc('gyer', y); S.a.sor(q, y);
}

/* ── Küçük pencere: ad, boy, gizle, sil ── */
function aclKapat() { const a = $('acl'); if (a.hidden) return; const n = aclNe; aclNe = null; secili = null; a.hidden = true; if (n && n.yeni && n.t !== 'not' && !n.o.ad) { if (n.t === 'yazi') n.m.yazi = n.m.yazi.filter(o => o !== n.o); else if (n.t === 'yer') n.o.ad = isimYap(zar); else if (n.t === 'yapi') n.o.ad = sec(zar, BINAAD[n.o.k]); oynandi(n.m); } if (n && n.t !== 'not' && n.t !== 'gyer') kirlet(); uyan(); adYaz(); }
function aclAc(t, o, yeni) {
  if (t === 'piyon' || t === 'pin') return; const m = M(), a = $('acl'); aclNe = { t, o, m, yeni }; secili = /^(kurdele|not|gyer)$/.test(t) ? null : { t, o, m }; let h = '';
  const ib = (is, s, y, ek = '') => `<button type="button" class="ib ${ek}" data-is="${is}" ${is === 'giz' ? `aria-pressed="${!!o.gizli}"` : ''}>${SIM[s]}<span>${y}</span></button>`, sat = (...l) => `<div class="sat">${l.join('')}</div>`;
  const ad = (b, y, d) => `<b>${kes(b)}</b><div class="ust2"><input type="text" id="hk-aAd" maxlength="40" autocomplete="off" aria-label="${kes(b)}" placeholder="${kes(y)}" value="${kes(d || '')}"><button class="ana">Tamam</button></div>`, giz = () => ib('giz', o.gizli ? 'gizli' : 'goz', o.gizli ? 'Gizli' : 'Görünür'), sl = ib('sil', 'cop', 'Sil', 'sil'), boy = ib('kucult', 'kucult', 'Küçült') + ib('buyut', 'buyut', 'Büyüt');
  const sv = dmMi() && /^(yer|yapi|ev)$/.test(t) && S.a.savasYeri(t, o), svB = sv ? `<button type="button" class="ib yan" data-is="savas" title="Oyuncular görmez. Savaş paneli açılır, başlatana kadar savaş başlamaz.">${SIM.savas}<span>Burada savaş${sv.ad ? `<small>${kes(sv.ad)} alanında</small>` : ''}</span></button>` : '';
  if (t === 'yer') h = ad(YER[o.tur].ad, 'Adı', o.ad) + sat(ib('ic', 'kapi', o.ic ? 'İçine gir' : 'İçini kur'), o.ic ? ib('acik', o.acik ? 'acik' : 'kilit', o.acik ? 'İçi açık' : 'İçi kapalı') : '', m.tur === 'ulke' ? ib('yolla', 'piyon', 'Yolcuları yolla') : '', giz(), sl) + svB + (o.ic ? `<p>${o.acik ? 'Oyuncular içine girip bakabilir.' : 'Oyuncular içini göremez. Açmak için “İçi kapalı”ya bas.'}</p>` : '');
  else if (t === 'gyer') h = `<b>${kes(o.ad)}</b>` + sat(ib('ic', 'kapi', 'İçine gir'), m.tur === 'ulke' ? ib('gidelim', 'piyon', 'Buraya gidelim') : '');
  else if (t === 'yapi') h = ad(YAPI[o.k].ad, 'Adı', o.ad) + sat(boy, ib('dondur', 'dondur', 'Döndür'), giz(), sl) + svB; else if (t === 'ev') h = ad(EVT[o.t] || 'Ev', 'Kimin evi?', o.ad) + sat(boy, ib('dondur', 'dondur', 'Döndür'), ib('baska', 'zar', 'Değiştir'), sl) + svB; else if (t === 'tarla') h = ad('Tarla: ' + EKIN[o.u], 'Kimin tarlası?', o.ad) + sat(ib('ekin', 'ekin', 'Ekini değiştir'), ib('dondur', 'dondur', 'Döndür'), sl); else if (t === 'yazi') h = ad('Yazı', 'Örnek: Yaban Ormanı', o.ad) + sat(boy, sl); else if (t === 'kurdele') h = ad('Haritanın adı', 'Adı', m.ad);
  else if (t === 'not') h = !o.ben ? `<b>${kes(o.kim)} yazmış</b><p>${kes(o.m)}</p>${dmMi() ? sat(sl) : ''}` : `<b>Haritaya not</b><input type="text" id="hk-aAd" maxlength="${NOT_YAZI}" autocomplete="off" aria-label="Notun" placeholder="Örnek: Kurtlar burada!" value="${kes(o.m)}"><label><input type="checkbox" id="hk-aHer" ${o.gizli ? '' : 'checked'}>Masadakiler de görsün</label><p>İşareti kaldırırsan notu yalnızca sen görürsün, DM bile görmez.</p><div class="ust2"><button class="ana">Tamam</button>${yeni ? '' : '<button type="button" class="sil" data-is="sil">Sil</button>'}</div>`;
  a.innerHTML = h; a.hidden = false; const [x, y] = ekranda(o), b = a.getBoundingClientRect(); let l = x + 46; if (l + b.width > innerWidth - 12) l = x - b.width - 46; a.style.left = kis(l, 8, Math.max(8, innerWidth - b.width - 8)) + 'px'; a.style.top = kis(y - b.height / 2, 8, Math.max(8, innerHeight - b.height - 12)) + 'px'; const i = $('aAd'); if (i && !matchMedia('(pointer:coarse)').matches) { i.focus(); if (!yeni) i.select(); } kirlet();
}
const evYok = o => { const l = Object.keys(EVT); o.t = l[(l.indexOf(o.t || 'ev') + 1) % l.length]; };
function aclYaz(e) { const n = aclNe; if (!n || n.t === 'not') return; if (e.target.id === 'hk-aAd') { const v = e.target.value; if (n.t === 'kurdele') n.m.ad = v; else n.o.ad = v; if (n.t === 'yer' && n.o.ic) S.a.adDegis(n.o.ic, v); oynandi(n.m); } kirlet(); }
function aclTik(e) {
  const b = e.target.closest('button'), n = aclNe; if (!b || !n || !b.dataset.is) return; const i = b.dataset.is, o = n.o; if (!/^(ic|yolla|gidelim|sil|savas)$/.test(i)) oynandi(n.m);
  if (i === 'kucult' || i === 'buyut') { const d = i === 'buyut' ? 1 : -1; if (n.t === 'ev') { o.w = kis(o.w * (d > 0 ? 1.12 : .89), 8, 120); o.h = kis(o.h * (d > 0 ? 1.12 : .89), 5, 90); } else if (n.t === 'yazi') o.b = kis((o.b || 30) + d * 5, 18, 70); else { o.b = kis(+(o.b + d * .15).toFixed(2), .7, 2.5); if (d > 0) { const q = yapiMer(o), r = yapiR(o); n.m.ev = n.m.ev.filter(z => uz(z, q) > r * .9 + z.w * .45); } } }
  if (i === 'sil') { if (n.t === 'not') { S.a.notSil(M().id, o); aclKapat(); return uyan(); } n.yeni = 0; anla(); n.m[n.t] = n.m[n.t].filter(z => z !== o); aclKapat(); return arayuz(); }
  if (i === 'baska') { o.r = zar(); evYok(o); } if (i === 'ekin') { const l = Object.keys(EKIN); o.u = l[(l.indexOf(o.u) + 1) % l.length]; $('acl').querySelector('b').textContent = 'Tarla: ' + EKIN[o.u]; }
  if (i === 'dondur' && n.t === 'tarla') { const m0 = tYerel(o.a, o), a1 = norm(o.a + Math.PI / 8), m1 = tYerel(a1, o), f = k => Math.round(m1[k] / TK - m0[k] / TK), di = f(0), dj = f(1); o.c = o.c.map(q => [q[0] + di, q[1] + dj]); o.a = Math.abs(a1) < 1e-9 ? 0 : a1; tarlaOlc(o); } else if (i === 'dondur') o.a = norm((o.a || 0) + Math.PI / 8);
  if (i === 'giz') { o.gizli = !o.gizli; b.setAttribute('aria-pressed', o.gizli); b.innerHTML = SIM[o.gizli ? 'gizli' : 'goz'] + `<span>${o.gizli ? 'Gizli' : 'Görünür'}</span>`; }
  if (i === 'acik') { o.acik = !o.acik; const y = n.yeni; aclAc('yer', o, y); S.a.kilit(); }
  if (i === 'savas') { const t = n.t; aclKapat(); return S.a.savas(t, o); }
  if (i === 'ic') { if (dmMi() && !o.ad) o.ad = isimYap(zar); return iceri(o); } if (i === 'yolla') { if (!o.ad) o.ad = isimYap(zar); aclKapat(); return dmYolla(o); } if (i === 'gidelim') { aclKapat(); return S.a.sor(o, o); } kirlet();
}
function aclTamam(e) { e.preventDefault(); const n = aclNe; if (n && n.t === 'not' && n.o.ben) { const m = $('aAd').value.trim(), gizli = !$('aHer').checked; if (m) S.a.notKoy(M().id, { ...n.o, m, gizli }); else if (!n.yeni) S.a.notSil(M().id, n.o); } aclKapat(); arayuz(1); }

/* ── Yolculuk kartları: oyuncu sorar, DM karar verir ── */
function dmYolla(o) { const l = S.a.piyonlar(S.u.id); if (!l.length) return de('Masada henüz yolcu yok. Oyuncular oturunca yollayabilirsin.'); const r = S.a.dmRota(o, l.map(p => p.s)); if (!r) return de('Yolcular zaten orada.'); S.istek = { ...r, o, kim: l.map(p => p.s), hep: l, ac: true }; kartlar(); }
const say = (n, en, ek) => `<div class="sayi"><button data-k="az" ${n <= en ? 'disabled' : ''} aria-label="Bir gün azalt">−</button><output>${n} gün</output><button data-k="cok" ${n >= HYOL.GUN_EN ? 'disabled' : ''} aria-label="Bir gün artır">+</button></div>`, buyukH = t => t[0].toLocaleUpperCase('tr') + t.slice(1), adlar = l => { const k = S.a.kisiler(), a = l.map(s => (k.find(o => o.s === s) || { ad: 'Biri' }).ad); return l.length > 1 && l.length >= k.length ? 'Yolcular' : a.length > 1 ? a.slice(0, -1).join(', ') + ' ve ' + a[a.length - 1] : a[0] || 'Yolcular'; };
/* Yoldaki grubun kartı. DM'de o günün sekiz yürüyüş saati oyunun saatiyle dizilir: saate basınca "buraya kadar yürüsünler" ya da oraya gizli bir olay */
const saatYazi = dk => `${String(dk / 60 % 24 | 0).padStart(2, '0')}:${String(dk % 60).padStart(2, '0')}`;
const sureYazi = (y, D) => { const n = HYOL.saatNo(y), g = HYOL.gunNo(y), k = n - g * HYOL.SAAT, ek = D ? 'yürüdüler' : 'yürüdünüz'; return !n ? (D ? 'Yola çıkmaya hazırlar.' : 'Yola çıkmaya hazırsınız.') : k ? `${g + 1}. gün, ${k} saat ${ek}.` : `${g}. gün bitti, mola verdiler.`; };
function yolKart(y, D) {
  const dur = y.kip === 'dur', n = HYOL.saatNo(y), N = HYOL.SAAT, bas = `<div class="kart" data-i="y" data-id="${kes(y.id)}"><div><b>${kes(adlar(y.kim))} ${kes(y.yerE)} gidiyor</b>`;
  if (!D) return bas + `<p>${dur ? sureYazi(y) + (n ? ' DM anlatıyor.' : '') : `${HYOL.gunNo(y) + 1}. gün, yürüyorsunuz.`}</p></div><div class="d"><p>${y.gun} günlük yol</p></div></div>`;
  if (!dur) return bas + `<p>${HYOL.gunNo(y) + 1}. gün, yürüyorlar.</p></div><div class="d"><button class="ana" data-k="dur">Durdur</button></div></div>`;
  if (!S.yk || S.yk.id !== y.id || S.yk.n !== n) S.yk = { id: y.id, n, g: HYOL.gunNo(y), s: 0, yazi: '' };
  const K = S.yk, l = y.olay || [], simdi = S.a.simdi(), en = HYOL.gunEnAz(y), sn = HYOL.sonraki(y); K.g = kis(K.g, 0, y.gun - 1); if (K.s > y.gun * N) K.s = 0;
  const kutu = Array.from({ length: N }, (_, i) => { const s = K.g * N + i + 1, o = l.some(q => q.s === s), z = s <= n, t = saatYazi(HYOL.saatDk(y, s, simdi)); return `<button data-k="saat" data-s="${s}" class="${z ? 'gecti' : o ? 'olay' : ''}" ${z ? 'disabled' : ''} aria-pressed="${K.s === s}" aria-label="${i + 1}. saatin sonu${z ? ', yürüdüler' : `, saat ${t}`}${o ? ', olay var' : ''}">${z ? '✓' : t}</button>`; }).join('');
  const sec = K.s ? l.find(o => o.s === K.s) : null, son = K.s === y.gun * N;
  return bas + `<p>${sureYazi(y, 1)} Saat ${saatYazi(simdi)}.</p>${y.oldu ? `<p class="oldu">Şimdi: ${kes(y.oldu)}</p>` : ''}</div><div class="d">${say(y.gun, en)}</div>
<div class="serit"><div class="gun">${y.gun > 1 ? `<button data-k="gunO" ${K.g ? '' : 'disabled'} aria-label="Önceki gün">‹</button>` : ''}<b>${K.g + 1}. gün</b>${y.gun > 1 ? `<button data-k="gunS" ${K.g < y.gun - 1 ? '' : 'disabled'} aria-label="Sonraki gün">›</button>` : ''}${K.s ? '' : '<p>Bir saate bas: oraya kadar yürüsünler ya da oraya olay koy.</p>'}</div>
<div class="saatler">${kutu}</div>
${K.s ? `<div class="olayKoy"><button class="ana" data-k="yuru">${son ? 'Varana kadar yürüsünler' : `${saatYazi(HYOL.saatDk(y, K.s, simdi))} olana kadar yürüsünler`}</button>${son ? '' : `<input type="text" data-k="yazi" maxlength="60" placeholder="Ne olacak? Yalnızca sen görürsün" aria-label="Bu saatte ne olacak"><button data-k="olay">${sec ? 'Olayı değiştir' : 'Olay koy'}</button>${sec ? '<button class="sil" data-k="olay-sil">Kaldır</button>' : ''}`}</div>` : ''}
${l.length ? `<div class="olaylar">${l.map(o => `<span><b>${Math.ceil(o.s / N)}. gün ${saatYazi(HYOL.saatDk(y, o.s, simdi))}</b> ${kes(o.ad || 'Bir olay')}</span>`).join('')}</div>` : ''}</div>
<div class="d"><button class="${K.s ? '' : 'ana'}" data-k="hep">${sn ? 'Sıradaki olaya kadar' : 'Varana kadar yürüsünler'}</button>${y.gun - y.t > 1 ? '<button data-k="gun">Gün bitene kadar</button>' : ''}<button data-k="yon">Yönü değiştir</button>${S.a.savasYeri('yol') ? '<button data-k="savas" title="Oyuncular görmez. Savaş paneli açılır, başlatana kadar savaş başlamaz.">Burada savaş</button>' : ''}<button data-k="kal">Burada kalsınlar</button></div></div>`;
}
function yolTik(id, k, b) {
  const K = S.yk;
  if (k === 'savas') return S.a.savas('yol'); if (k === 'yon') { S.hedefSec = id; return arayuz(1); } if (!K || K.id !== id) return S.a.yolKomut(id, k);
  if (k === 'saat') { const s = +b.dataset.s, y = S.a.yolculuk().find(o => o.id === id), o = y && (y.olay || []).find(q => q.s === s); K.s = K.s === s ? 0 : s; K.yazi = o && K.s ? o.ad : ''; }
  else if (k === 'gunO' || k === 'gunS') { K.g += k === 'gunS' ? 1 : -1; K.s = 0; K.yazi = ''; }
  else if (k === 'yuru') S.a.yolKomut(id, 'saat', K.s);
  else if (k === 'olay' || k === 'olay-sil') { S.a.yolKomut(id, k, K.s, K.yazi); K.s = 0; K.yazi = ''; }
  else if (k !== 'yazi') S.a.yolKomut(id, k);
}
function kartlar() {
  uyan(); if (!kok || !S.a) return; let h = ''; const D = dmMi(), m = M();
  if (m && m.tur === 'ulke' && !basAcik() && !(D && S.goz !== 'dm')) {
    S.a.yolculuk().forEach(y => { h += yolKart(y, D); });
    if (D) {
      if (S.istek) { const r = S.istek; h += `<div class="kart" data-i="d"><div><b>${kes(adlar(r.kim))} ${kes(r.yerE)} gidecek</b><p>${r.deniz ? 'Arada deniz var, gemi gerekir. ' : ''}Haritaya göre ${r.tah || r.gun} gün. Kaç gün süreceğine sen karar ver.</p><div class="kim">${r.hep.map(p => `<label><input type="checkbox" data-k="kim" data-s="${kes(p.s)}" ${r.kim.includes(p.s) ? 'checked' : ''}>${kes(p.ad)}</label>`).join('')}<label><input type="checkbox" data-k="ac" ${r.ac ? 'checked' : ''}>Geçtikleri yerler açılsın</label></div></div><div class="d">${say(r.gun, 1)}<button class="ana" data-k="izin">Yola çıkar</button><button data-k="olmaz">Vazgeç</button></div></div>`; }
      const l = S.a.istekler(), r = l[0]; if (r && !S.istek) h += `<div class="kart" data-i="s" data-id="${kes(r.id)}"><div><b>${kes(r.ad)} soruyor: ${r.hepsi ? '' : 'tek başıma '}${kes(r.yerE)} gidebilir ${r.hepsi ? 'miyiz' : 'miyim'}?</b><p>${r.deniz ? 'Arada deniz var, gemi gerekir. ' : ''}Haritaya göre ${r.tah} gün. Kaç gün süreceğine sen karar ver.${l.length > 1 ? ` Sırada ${l.length - 1} istek daha var.` : ''}</p><label><input type="checkbox" data-k="ac" ${r.ac ? 'checked' : ''}>Geçtikleri yerler açılsın</label></div><div class="d">${say(r.gun, 1)}<button class="ana" data-k="izin">İzin ver</button><button data-k="olmaz">Olmaz</button></div></div>`;
    } else {
      const r = S.a.istegim(); if (r) h += `<div class="kart" data-i="i"><div><b>${kes(buyukH(r.yerE))} gitmek istedin</b><p>DM’in cevabı bekleniyor.</p></div><div class="d"><button data-k="vazgec">Vazgeç</button></div></div>`;
      if (S.soru && !r) { const r = S.soru; h += `<div class="kart" data-i="o"><div><b>${kes(buyukH(r.yerE))} ${r.hepsi ? 'gidelim mi' : 'gideyim mi'}?</b><p>${r.deniz ? 'Arada deniz var, gemi gerekir. ' : ''}Tahminen ${r.gun} gün. Yolda ne olacağını DM bilir.</p></div><div class="d"><label><input type="radio" name="hk-kim" data-k="hep1" ${r.hepsi ? 'checked' : ''}>Hepimiz</label><label><input type="radio" name="hk-kim" data-k="tek" ${r.hepsi ? '' : 'checked'}>Yalnız ben</label><button class="ana" data-k="sor">DM’e sor</button><button data-k="vaz">Vazgeç</button></div></div>`; }
    }
  } if (kartlar.h !== h) { const od = document.activeElement, k = od && od.closest && od.closest('.hk-kartlar') && od.dataset.k; const os = k && od.dataset.s; $('kartlar').innerHTML = kartlar.h = h; const yz = $('kartlar').querySelector('[data-k=yazi]'); if (yz) yz.value = S.yk.yazi; if (k) { const y = $('kartlar').querySelector(`[data-k="${k}"]${os ? `[data-s="${os}"]` : ''}`); if (y) y.focus({ preventScroll: true }); } } kok.classList.toggle('kartli', !!h);
}
function kartTik(e) {
  const b = e.target.closest('[data-k]'); if (!b) return; const kt = b.closest('.kart'), i = kt.dataset.i, id = kt.dataset.id, k = b.dataset.k, f = k === 'cok' ? 1 : -1;
  if (i === 'o') { if (k === 'hep1') S.soru.hepsi = true; else if (k === 'tek') S.soru.hepsi = false; else { if (k === 'sor') { S.a.iste(S.soru); de('DM’e soruldu.'); } S.soru = null; } } else if (i === 'i') S.a.vazgec();
  else if (i === 'd') { const r = S.istek; if (k === 'ac') r.ac = b.checked; if (k === 'kim') { const l = r.hep.map(p => p.s).filter(s => (s === b.dataset.s ? b.checked : r.kim.includes(s))), y = l.length && S.a.dmRota(r.o, l); if (y) Object.assign(r, y, { kim: l, tah: 0 }); else { kartlar.h = ''; if (!l.length) de('En az bir yolcu seç.'); } } if (k === 'az' || k === 'cok') { r.tah ||= r.gun; r.gun = kis(r.gun + f, 1, HYOL.GUN_EN); } if (k === 'izin') { S.istek = null; S.a.yolaCik(r); } if (k === 'olmaz') S.istek = null; }
  else if (i === 's') { if (k === 'ac') S.a.istekDegis(id, { ac: b.checked }); else if (k === 'az' || k === 'cok') S.a.istekDegis(id, { fark: f }); else S.a.karar(id, k === 'izin'); }
  else if (i === 'y') yolTik(id, k, b); if (S.a) kartlar();
}

/* ── Kuruluş ── */
const kareB = (a, r, ad, oz = 'data-a', s = '') => `<button ${oz}="${a}" class="${s}"><canvas width="150" height="104" data-r="${r}"></canvas>${ad}</button>`, dgm = (oz, s, ad, ek = '') => `<button ${oz} class="ib ${ek}">${SIM[s]}<span>${ad}</span></button>`;
const ISKELET = () => `<aside aria-label="Harita araçları">
<div class="hk-bas">${dgm('id="hk-don" title="Üstteki haritaya dön"', 'sol', 'Geri', 'yan')}<h1 id="hk-adi">Harita</h1></div>
<div class="hep dm">${dgm('data-a="sec"', 'sec', 'Seç')}${dgm('data-a="sil"', 'sil', 'Sil')}${dgm('data-a="yazi"', 'yazi', 'Yazı')}${dgm('id="hk-geri"', 'geri', 'Geri al')}</div>
<div class="sek ulke dm" role="tablist"><button role="tab" data-sek="arazi">${SIM.dag}<span>Arazi</span></button><button role="tab" data-sek="yerler">${SIM.yer}<span>Yerler</span></button><button role="tab" data-sek="gorus">${SIM.goz}<span>Oyuncular</span></button></div>
<div class="sek sehir dm" role="tablist"><button role="tab" data-sek="zemin">${SIM.dag}<span>Zemin</span></button><button role="tab" data-sek="binalar">${SIM.ev}<span>Binalar</span></button><button role="tab" data-sek="duzen">${SIM.duzen}<span>Hazır</span></button></div>
<section class="ulke dm pal" data-pane="arazi">${[['kara', 'kara', 'Kara', 1], ['deniz', 'deniz', 'Deniz', 1], ['nehir', 'nehir', 'Nehir', 1], ['dag', 'dag', 'Dağ'], ['tepe', 'tepe', 'Tepe'], ['orman', 'orman', 'Orman'], ['yol', 'yolU', 'Yol']].map(([a, r, t, z]) => kareB(a, r, t, 'data-a', z ? 'resimsiz' : '')).join('')}</section>
<section class="ulke dm pal" data-pane="yerler">${Object.entries(YER).map(([k, y]) => kareB('y-' + k, 'y-' + k, y.ad)).join('')}</section>
<section class="ulke dm" data-pane="gorus"><p>Oyuncular yalnızca açtığın yerleri görür.</p><div class="pal">${kareB('ac', 'ac', 'Yer aç')}${kareB('kapat', 'kapat', 'Yer kapat')}</div><div class="pal"><button id="hk-hepac"><canvas width="150" height="104" data-r="hepac"></canvas>Hepsini aç</button><button id="hk-hepkapat"><canvas width="150" height="104" data-r="hepkapat"></canvas>Hepsini kapat</button></div></section>
<section class="sehir dm" data-pane="zemin"><div class="pal">${[['yol', 'yolS', 'Yol'], ['sur', 'sur', 'Sur'], ['agac', 'agac', 'Ağaç'], ['su', 'su', 'Su', 1], ['toprak', 'toprak', 'Kara', 1]].map(([a, r, t, z]) => kareB(a, r, t, 'data-a', z ? 'resimsiz' : '')).join('')}</div><h2>Tarlalar</h2><div class="pal">${Object.entries(EKIN).map(([k, ad]) => kareB('t-' + k, 't-' + k, ad)).join('')}</div></section>
<section class="sehir dm" data-pane="binalar"><h2>Evler</h2><div class="pal">${Object.entries(EVT).map(([k, ad]) => kareB('e-' + k, 'e-' + k, ad)).join('')}${kareB('ev', 'toplu', 'Toplu diz')}</div><h2>Özel yerler</h2><div class="pal">${Object.entries(YAPI).map(([k, y]) => kareB('b-' + k, 'b-' + k, y.ad)).join('')}</div></section>
<section class="sehir dm" data-pane="duzen"><p class="resimsiz">Bir düzen seç, şehir baştan kurulur. Geri al ile eskisi döner.</p><div class="pal resimsiz" id="hk-bicim">${Object.entries(BICIM).map(([k, ad]) => kareB(k, 'd-' + k, ad, 'data-k')).join('')}</div><h2 class="resimsiz">Büyüklük</h2><div class="pal resimsiz" id="hk-boyut">${['Köy', 'Kasaba', 'Şehir'].map((t, i) => kareB(i, 'b' + i, t, 'data-b')).join('')}</div>${dgm('id="hk-diz"', 'zar', 'Yeniden diz', 'yan resimsiz')}<p class="resimli">Yüklediğin resmin üstünde hazır düzen kurulmaz. Binaları tek tek koyabilirsin.</p></section>
<section class="oyuncu"><h2>Ne yapmak istersin?</h2>${dgm('data-a="git"', 'piyon', 'Yola çıkalım', 'yan ulke')}${dgm('data-a="burada"', 'piyon', 'Buradayım', 'yan sehir')}${dgm('data-a="goster"', 'goster', 'Bir yeri göster', 'yan')}${dgm('data-a="not"', 'not', 'Haritaya not yaz', 'yan')}</section>
<div class="dm alt"><div id="hk-rast" class="ulke" hidden>${dgm('id="hk-onc"', 'geri', 'Önceki', 'yan')}${dgm('id="hk-bsk"', 'zar', 'Başka harita', 'yan')}</div>${dgm('id="hk-yeni"', 'yeni', 'Haritalar', 'yan')}</div>
</aside><div class="hk-ana"><header class="ust"><button id="hk-ac" class="ib yan" aria-label="Harita araçlarını aç ya da kapat">${SIM.menu}</button><h2 class="kadi" id="hk-kadi"></h2><div id="hk-ipucu"><span id="hk-ip"></span><span id="hk-ayar" class="dm"></span></div><div class="sag"><button id="hk-tum" hidden>Bütün harita</button>${dgm('data-a="goster" title="Bir yeri oyunculara göster"', 'goster', 'Göster', 'yan dm')}${dgm('data-g="1" title="Oyuncuların gördüğü hâli"', 'goz', 'Oyuncu gözü', 'yan dm')}${dgm('id="hk-masada"', 'masa', 'Masaya aç', 'yan altin')}${dgm('id="hk-kenarD" title="Küçült: masa arkada görünsün" aria-label="Haritayı kenara al ya da büyüt"', 'kenar', '', 'yan tek')}${dgm('id="hk-kapa" title="Kapat (H)" aria-label="Haritayı kapat"', 'kapa', '', 'yan tek')}</div></header>
<div class="alan"><canvas id="hk-h" aria-label="Harita"></canvas><p id="hk-bos" hidden>DM henüz harita açmadı.</p></div><div id="hk-kartlar" class="hk-kartlar"></div><div id="hk-de" role="status"></div><span class="hk-boyutla" aria-hidden="true"></span></div>
<div id="hk-bas" hidden><div class="hk-bb"><h1 id="hk-basB"></h1><p id="hk-basA"></p></div><div class="hk-uclu">${[['hazir', 'y1', 'y1a'], ['bos', 'y2', 'y2a', 'Sıfırdan çiz'], ['resim', 'y3', 'y3a', 'Resim yükle']].map(([y, b, a, t]) => `<button data-y="${y}"><canvas width="640" height="400"></canvas><span class="hk-y"><strong id="hk-${b}">${t || ''}</strong><small id="hk-${a}"></small></span></button>`).join('')}</div><section id="hk-kayitli"><h2 id="hk-listeB"></h2><ul id="hk-liste"></ul></section><p id="hk-dosyaS">Haritaların, notların ve karakterin yalnızca bu tarayıcıda durur. <button data-d="al">Hepsini dosyaya kaydet</button><button data-d="yukle">Dosyadan yükle</button></p><button id="hk-basVaz" class="hk-vaz" hidden>Vazgeç</button><button id="hk-basKapa" class="ib tek" aria-label="Haritayı kapat">${SIM.kapa}</button></div>
<form id="hk-acl" hidden></form><input type="file" id="hk-dosya" accept="image/png,image/jpeg,image/webp" hidden>`;
const ornekM = () => kucukler.m || (kucukler.m = hazirUlke(ornekT));
function kucukler() {                                                   // menüdeki küçük resimler haritanın kendi çizimleridir
  const kara_ = (c, f) => { c.fillStyle = '#c1bfa4'; c.fillRect(0, 0, 150, 104); c.beginPath(); f(); c.fillStyle = '#e5cea0'; c.fill(); c.strokeStyle = MRK; c.lineWidth = 2.5; c.stroke(); }, su = (c, g, l) => { for (const [k, r] of [[g + 5, MRK], [g, '#a3b1a6']]) { yumusak(c, l); c.strokeStyle = r; c.lineWidth = k; c.stroke(); } }, N = (...l) => l.map(([x, y]) => ({ x, y })), yolc = (c, g, l) => { for (const [k, r] of [[g + 2.5, 'rgba(74,47,26,.55)'], [g, '#efdfb6']]) { yumusak(c, l); c.strokeStyle = r; c.lineWidth = k; c.stroke(); } }, evler = (c, l, w = 21) => l.map(([x, y, a], i) => ({ x, y, a: a || 0, w, h: w * .68, r: .31 + i * .137 % .6 })).sort((p, q) => p.y - q.y).forEach(e => evCiz(c, e)), kagit = (c, ac) => { c.save(); c.scale(150 / W, 104 / H); haritaCiz(c, kucukler.m); c.restore(); if (ac) { c.save(); c.beginPath(); if (ac !== 1) { if (ac === 'dis') c.rect(0, 0, 150, 104); c.arc(75, 52, 32, 0, 7, ac === 'dis'); } if (ac !== 1) c.clip('evenodd'); c.fillStyle = '#d6bd8c'; c.fillRect(0, 0, 150, 104); c.restore(); if (ac !== 1) { c.strokeStyle = MRK; c.lineWidth = 2; c.setLineDash([5, 4]); c.beginPath(); c.arc(75, 52, 32, 0, 7); c.stroke(); c.setLineDash([]); } } };
  ornekM();
  const CIZ = {
    kara: c => kara_(c, () => { c.moveTo(28, 60); c.bezierCurveTo(20, 20, 60, 30, 78, 18); c.bezierCurveTo(110, 8, 140, 40, 122, 66); c.bezierCurveTo(110, 98, 40, 98, 28, 60); }), deniz: c => { kara_(c, () => { c.moveTo(-5, -5); c.lineTo(62, -5); c.bezierCurveTo(40, 30, 74, 60, 46, 110); c.lineTo(-5, 110); }); c.strokeStyle = '#7d8b7c'; c.lineWidth = 2; for (const [x, y] of [[80, 26], [106, 48], [78, 68], [112, 84]]) { c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 7, y - 7, x + 14, y); c.quadraticCurveTo(x + 21, y - 7, x + 28, y); c.stroke(); } },
    nehir: c => su(c, 10, N([20, -8], [50, 26], [38, 52], [92, 68], [120, 112])), dag: c => { c.save(); c.translate(68, 90); c.scale(1.35, 1.35); dagCiz(c, { x: 0, y: 0, s: 1, t: 3 }); c.restore(); }, tepe: c => { c.save(); c.scale(1.8, 1.8); tepeCiz(c, { x: 56, y: 32, s: .85, t: 12 }); tepeCiz(c, { x: 36, y: 46, s: 1.05, t: 5 }); c.restore(); }, orman: c => [[38, 52], [72, 46], [108, 54], [54, 78], [90, 80], [122, 88], [26, 92]].forEach(([x, y], i) => agacCiz(c, { x, y, s: 1.75, t: i * 331 + 1, tur: i % 3 === 2 ? 'cam' : 'mese' })), agac: c => { agacCiz(c, { x: 50, y: 84, s: 3.2, t: 4, tur: 'mese' }); agacCiz(c, { x: 104, y: 90, s: 2.7, t: 9, tur: 'cam' }); },
    yolU: c => { c.setLineDash([12, 9]); yumusak(c, N([10, 88], [50, 60], [90, 70], [142, 20])); c.strokeStyle = '#7a3320'; c.lineWidth = 4; c.stroke(); c.setLineDash([]); }, yolS: c => { yolc(c, 17, N([-10, 80], [50, 58], [100, 66], [160, 34])); yolc(c, 11, N([74, 62], [70, 30], [84, -8])); }, su: c => { su(c, 28, N([58, -10], [84, 34], [60, 70], [82, 116])); }, toprak: c => kara_(c, () => { c.moveTo(-5, 110); c.lineTo(-5, 46); c.bezierCurveTo(40, 20, 90, 70, 155, 34); c.lineTo(155, 110); }),
    sur: c => { const r = cizR(3); c.save(); c.scale(1.7, 1.7); sur25(c, [8, 44], [40, 50], 15, r); sur25(c, [40, 50], [80, 42], 15, r); kule25(c, 40, 52, 8, 25, { s: 2 }); c.restore(); }, 
    ac: c => kagit(c, 'dis'), kapat: c => kagit(c, 'ic'), hepac: c => kagit(c), hepkapat: c => kagit(c, 1),
    toplu: c => { yolc(c, 11, N([-10, 62], [70, 52], [160, 60])); evler(c, [[20, 40], [48, 36], [78, 34], [110, 36], [136, 40], [24, 80], [54, 76], [86, 74], [118, 78]], 24); }, b0: c => { yolc(c, 9, N([-8, 70], [75, 56], [158, 62])); evler(c, [[46, 42], [88, 78], [112, 42]], 26); }, b1: c => { yolc(c, 8, N([-8, 62], [75, 52], [158, 58])); evler(c, [[30, 42], [56, 38], [84, 36], [112, 40], [42, 78], [70, 74], [100, 74], [128, 78]], 21); }, b2: c => { evler(c, Array.from({ length: 24 }, (_, i) => [34 + i % 6 * 17, 32 + (i / 6 | 0) * 17, (i % 5 - 2) * .1]), 14); c.strokeStyle = MRK; c.lineWidth = 3; c.beginPath(); c.ellipse(76, 54, 64, 44, 0, 0, 7); c.stroke(); },
    'd-nehir': c => { su(c, 16, N([64, -8], [86, 36], [70, 72], [90, 114])); yolc(c, 6, N([-8, 56], [76, 52], [158, 46])); evler(c, [[20, 38], [40, 36], [30, 74], [52, 72], [108, 34], [130, 32], [112, 68], [134, 66]], 16); }, 'd-liman': c => { kara_(c, () => { c.moveTo(-5, -5); c.lineTo(155, -5); c.lineTo(155, 72); c.bezierCurveTo(100, 52, 60, 88, -5, 66); }); evler(c, [[24, 24], [48, 20], [74, 24], [100, 20], [126, 26], [36, 48], [64, 50], [92, 48], [120, 48]], 16); c.fillStyle = R.tahta; c.fillRect(66, 66, 8, 28); c.strokeStyle = MRK; c.lineWidth = 1.5; c.strokeRect(66, 66, 8, 28); }, 'd-tepe': c => { tepeCiz(c, { x: 76, y: 52, s: 2.4, t: 5 }); c.save(); c.translate(76, 40); c.scale(.62, .62); YAPI.kale.ciz(c, { a: 0 }); c.restore(); evler(c, [[34, 74], [58, 80], [84, 78], [110, 76], [46, 94], [72, 96], [98, 94]], 15); }, 'd-yol': c => { yolc(c, 9, N([-8, 78], [50, 58], [100, 54], [158, 26])); evler(c, [[20, 52, -.3], [46, 44, -.2], [74, 40, -.05], [104, 36, -.2], [30, 88, -.3], [58, 78, -.1], [88, 74, -.05], [120, 62, -.4]], 17); }, 'd-duzenli': c => { for (const x of [50, 100]) yolc(c, 6, N([x, -8], [x, 52], [x, 112])); for (const y of [36, 72]) yolc(c, 6, N([-8, y], [75, y], [158, y])); evler(c, [22, 74, 126].flatMap(x => [20, 56, 92].flatMap(y => [[x - 9, y], [x + 9, y]])), 15); }, 'd-eski': c => { yolc(c, 6, N([-8, 70], [60, 56], [158, 40])); yolc(c, 6, N([70, -8], [66, 50], [40, 112])); evler(c, [[30, 34, .5], [48, 24, .3], [90, 26, -.5], [110, 34, -.8], [26, 52, -.2], [86, 72, .3], [108, 64, -.2], [62, 88, 1], [84, 92, .4], [22, 88, -.6], [128, 60, .6]], 16); },
  };
  $$('[data-r]').forEach(k => { const n = k.dataset.r, c = k.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 150, 104); c.lineJoin = c.lineCap = 'round'; c.strokeStyle = R.murek; if (CIZ[n]) return CIZ[n](c); const q = n.slice(2); if (n[0] === 't' && EKIN[q]) { c.scale(1.5, 1.5); const h = tarlaKutu(0, { x: 10, y: 10 }, { x: 90, y: 40 }).concat(tarlaKutu(0, { x: 10, y: 40 }, { x: 50, y: 60 })); return tarlaCiz(c, tarlaOlc({ a: 0, r: .3, u: q, c: h })); } if (n[0] === 'e') return evCiz(c, { x: 73, y: 62, w: q === 'uzun' ? 50 : 56, h: q === 'uzun' ? 34 : 38, a: q === 'ev' ? .5 : .22, r: { ev: .62, uzun: .3, kose: .52, kirma: .4, kulube: .5, ciftlik: .35 }[q], t: q }); c.lineWidth = 1.3; if (n[0] === 'y') { c.translate(75, { sehir: 74, koy: 66, kale: 92, harabe: 76, magara: 78 }[q]); c.scale(q === 'kale' ? 1.05 : 1.45, q === 'kale' ? 1.05 : 1.45); return YER[q].ciz(c, { t: 0 }); } const ac = { demirci: .25, ahir: .3, dukkan: 0, han: .12 }[q] || 0, g = kucukler.t ||= document.createElement('canvas').getContext('2d', { willReadFrequently: true }); g.canvas.width = g.canvas.height = 300; g.lineJoin = g.lineCap = 'round'; g.lineWidth = 1.3; g.strokeStyle = R.murek; g.translate(150, 200); YAPI[q].ciz(g, { a: ac });
    const d = g.getImageData(0, 0, 300, 300).data; let x0 = 300, x1 = 0, y0 = 300, y1 = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 150) { const x = (i >> 2) % 300, y = (i >> 2) / 300 | 0; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }   // çizimin gerçek sınırı: hiçbir çatı kesilmez
    const s = Math.min(132 / (x1 - x0), 90 / (y1 - y0), 2.1); c.translate(75 - ((x0 + x1) / 2 - 150) * s, 52 - ((y0 + y1) / 2 - 200) * s); c.scale(s, s); YAPI[q].ciz(c, { a: ac }); });
}
function sehirDegis(o) { const m = M(), e = m.hazir || sehirOner({ x: 0, y: 0, tur: 'sehir' }, null); anla(); const y = sehirKur({ ...e, ...o }, m.ad); for (const k of [...DIZI, 'f', 'sur', 'yer', 'hazir', 'adYer', 'kose', 'ol', 'tohum', 'zemin', 'kiyi', 'iz']) m[k] = y[k]; aclKapat(); oynandi(); arayuz(); }
function tikla(e) {
  const b = e.target.closest('button'); if (!b || b.closest('#hk-acl') || b.closest('#hk-kartlar') || !kok.contains(b)) return; const d = b.dataset, id = b.id.replace('hk-', '');
  if (d.sek) { S.sek[M().tur] = d.sek; aclKapat(); if (S.arac !== 'sec') S.arac = 'sec'; arayuz(); } else if (d.a) { if (S.goz !== 'dm' && d.a !== 'goster') S.goz = 'dm'; aracSec(d.a === arac() && d.a !== 'sec' && dmMi() ? 'sec' : d.a); } else if (d.g) { aclKapat(); S.goz = S.goz === 'dm' ? 'oyuncu' : 'dm'; S.arac = 'sec'; arayuz(); } else if (d.y) secim(d.y);
  else if (d.yg) { S.yolG = +d.yg; arayuz(1); } else if (d.eb) { S.evB = +d.eb; arayuz(1); } else if (b.closest('#hk-bicim')) sehirDegis({ bicim: d.k }); else if (b.closest('#hk-boyut')) sehirDegis({ boy: +d.b });
  else if (d.l) { const h = b.closest('li').dataset.id; if (d.l === 'ac') { basKapat(); S.sira.length = 0; S.no = -1; S.a.yukle(h).then(m => (m && S.a ? git(m) : m || !S.a || (basla('ulke'), de('Bu harita açılamadı.')))); } else if (silinecek !== h) { silinecek = h; listeCiz(); const y = kok.querySelector(`li[data-id="${h}"] [data-l="sil"]`); if (y) y.focus(); } else { silinecek = ''; if (S.u && S.u.id === h) { S.m = S.u = null; $('basVaz').hidden = true; } S.sira = S.sira.filter(m => m.id !== h); S.no = S.sira.length - 1; S.a.sil(h); listeCiz(); } }
  else if (d.d) S.a.dosya(d.d);
  else ({ geri: geriAl, don: disari, tum: bakis0, onc: () => rastgele(-1), bsk: () => rastgele(1), diz: () => sehirDegis({}), ac: () => { S.menu = !S.menu; arayuz(1); setTimeout(boyutla); }, kapa: () => S.a.kapat(), basKapa: () => S.a.kapat(), kenarD: () => kenaraAl(!S.kenar),
    yeni: async () => { aclKapat(); if (M().tur === 'sehir') { const u = await S.a.yukle(M().ust), y = u && u.yer.find(o => o.ic === M().id); if (!y) return; S.cYer = { y, m: u }; return basla('sehir'); } basla('ulke'); }, basVaz: () => { basKapat(); arayuz(); },
    masada: () => { if (S.a.masadaMi(S.u.id)) { S.a.masayaAc(''); de('Harita masadan kalktı, oyuncular artık görmüyor.'); } else { S.a.masayaAc(S.u.id); de(S.u.sis.some(v => v) ? 'Harita masada. Oyuncular yalnızca açık yerleri görüyor.' : 'Harita masada. Yalnızca yolcuların durduğu yer açılır; gerisini “Oyuncular” sayfasından aç.'); } arayuz(1); },
    hepac: () => { anla(); M().sis.fill(1); M().sisR = null; oynandi(); de('Oyuncular bütün haritayı görüyor.'); arayuz(); }, hepkapat: () => { anla(); M().sis.fill(0); M().sisR = null; S.a.piyonlar(M().id).forEach(p => sisAc(M(), p.x, p.y, 120, 1)); oynandi(); de('Yalnızca yolcuların çevresi açık kaldı.'); arayuz(); } }[id] || (() => {}))();
}
function kenaraAl(v) { S.kenar = v; aclKapat(); if (v) { S.soru = null; S.arac = 'sec'; } S.a.kenar(v); yerlestir(); arayuz(); boyutla(); const b = $('kenarD'); b.innerHTML = SIM[v ? 'tam' : 'kenar']; b.title = v ? 'Büyüt' : 'Küçült: masa arkada görünsün'; }
const yerlestir = () => { const y = S.a.camYeri(); kok.style.cssText = S.kenar ? `left:${kis(y.x, 0, 92)}%;top:${kis(y.y, 0, 90)}%;width:${kis(y.w, 18, 100)}%;height:${kis(y.h, 18, 100)}%` : ''; };
function camSurukle(e) {                                                // kenardaki cam: başlığından taşınır, köşesinden büyür
  if (!S.kenar || e.button || e.target.closest('button')) return; const b = e.target.closest('.hk-boyutla') ? 'boy' : e.target.closest('.ust') ? 'tasi' : ''; if (!b) return; e.preventDefault(); const y = { ...S.a.camYeri() }, x0 = e.clientX, y0 = e.clientY, el = e.target;
  const o = z => { const dx = (z.clientX - x0) / innerWidth * 100, dy = (z.clientY - y0) / innerHeight * 100; S.a.camYeri(b === 'boy' ? { ...y, w: kis(y.w + dx, 18, 100 - y.x), h: kis(y.h + dy, 18, 100 - y.y) } : { ...y, x: kis(y.x + dx, 0, 100 - y.w), y: kis(y.y + dy, 0, 100 - y.h) }); yerlestir(); if (b === 'boy') boyutla(); }, s = () => { el.removeEventListener('pointermove', o); el.removeEventListener('pointerup', s); el.removeEventListener('pointercancel', s); boyutla(); };
  try { el.setPointerCapture(e.pointerId); } catch (h) { /* yok say */ } el.addEventListener('pointermove', o); el.addEventListener('pointerup', s); el.addEventListener('pointercancel', s);
}
function tus(e) {                                                       // harita tam ekranken masanın kısayolları çalışmaz
  if (!S.a || S.kenar || S.a.ustte()) return; const yaziyor = /^(INPUT|TEXTAREA)$/.test(e.target.tagName) && /^(text|)$/.test(e.target.type || ''), k = e.key.toLowerCase(); e.stopPropagation();
  if (e.key === 'Escape') { e.preventDefault(); if (!$('acl').hidden) aclKapat(); else if (S.yk && S.yk.s && !basAcik()) { S.yk.s = 0; S.yk.yazi = ''; kartlar(); } else if (S.koy || S.hedefSec || S.soru) { S.koy = S.soru = null; S.hedefSec = ''; arayuz(1); } else if (basAcik()) { if (M()) { basKapat(); arayuz(); } else S.a.kapat(); } else if (dmMi() && S.arac !== 'sec') aracSec('sec'); else S.a.kapat(); return; }
  if (yaziyor || e.altKey) return; if ((e.ctrlKey || e.metaKey) && k === 'z' && dm() && !basAcik() && M()) { e.preventDefault(); return geriAl(); } if (e.ctrlKey || e.metaKey || e.repeat) return; if (k === 'h') { e.preventDefault(); return S.a.kapat(); }
  if (k === 'r' && dm() && !basAcik()) { if (S.arac.startsWith('t-')) { S.tarlaA = ((S.tarlaA || 0) + 1) % 4; if (kutu) kutu.a = S.tarlaA * Math.PI / 8; } else if (/^[be]-/.test(S.arac)) S.don = (S.don || 0) + Math.PI / 8; uyan(); }
}
function kur(yer) {
  kok = yer; kok.classList.add('hk'); kok.innerHTML = ISKELET(); cv = $('h'); cx = cv.getContext('2d'); taban = document.createElement('canvas'); dinle();
  kok.addEventListener('click', tikla); $('acl').addEventListener('input', aclYaz); $('acl').addEventListener('click', aclTik); $('acl').addEventListener('submit', aclTamam); $('kartlar').addEventListener('click', kartTik); $('kartlar').addEventListener('input', e => { if (e.target.dataset.k === 'yazi' && S.yk) S.yk.yazi = e.target.value; }); $('kartlar').addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.dataset.k === 'yazi') { e.preventDefault(); const y = e.target.closest('.kart'); yolTik(y.dataset.id, 'olay'); kartlar(); } }); $('dosya').addEventListener('change', e => { const d = e.target.files[0]; e.target.value = ''; dosyaSec(d); });
  $('ayar').addEventListener('input', e => { if (e.target.id === 'hk-fb') { S.boy = +e.target.value; uyan(); } if (e.target.id === 'hk-ye') S.yolEv = e.target.checked; }); kok.addEventListener('pointerdown', camSurukle); window.addEventListener('keydown', tus, true);
  new ResizeObserver(() => { if (S.a && !kok.hidden) { aclKapat(); boyutla(); } }).observe(cv.parentElement);
}
/* a: köprü (index.html, BÖLÜM 10d). m: ilk gösterilecek harita (yoksa DM'de başlangıç ekranı) */
async function ac(a, yer, m) {
  if (!kok) kur(yer); S.a = a; kok.hidden = false; S.goz = 'dm'; S.koy = null; S.menu = !matchMedia('(max-width:760px)').matches; yerlestir(); $('kenarD').innerHTML = SIM[S.kenar ? 'tam' : 'kenar'];
  await Promise.all(['600 20px Eczar', 'italic 600 20px Eczar', '30px Caveat', '700 15px Figtree'].map(f => document.fonts.load(f, 'aışğ'))).catch(() => {}); if (!S.a) return; if (a.dm && !kucukler.oldu) { kucukler.oldu = 1; kucukler(); }
  git(m || null); boyutla(); if (!m && a.dm) basla('ulke'); else basKapat(); if (!raf) raf = requestAnimationFrame(kare); if (!S.kenar && m) cv.parentElement.parentElement.querySelector('#hk-kapa').focus({ preventScroll: true });
}
function kapat() { if (!S.a) return; aclKapat(); S.koy = S.soru = null; S.hedefSec = ''; cizgi = surukle = tutma = kutu = null; FI.bas = null; parmak.clear(); ikili = null; S.a = null; kok.hidden = true; if (raf) cancelAnimationFrame(raf); raf = 0; }
window.HEKRAN = { ac, kapat, acik: () => !!S.a, tam: () => !!S.a && !S.kenar, kenarda: () => S.kenar, ciz: yok => { if (S.a) arayuz(yok); }, kartlar: () => { if (S.a) kartlar(); }, uyan, git: m => { if (S.a) { basKapat(); git(m); } }, bakilan: () => (S.m ? S.m.id : ''), sorGeldi: r => { if (S.a) { S.soru = r; kartlar(); } }, koyBasla: ad => { S.koy = ad; if (S.a) arayuz(1); }, de: t => { if (S.a) de(t); }, liste: () => { if (S.a && basAcik()) listeCiz(); }, unut: id => { if (S.m && (S.m.id === id || S.m.ust === id)) S.m = S.u = null; }, basla: () => { if (S.a) basla('ulke'); }, durum: S };
})();
