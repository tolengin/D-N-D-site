/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — HARİTA: OYUNCUNUN RESMİ (2026-12-31). window.HKARE
   Oyuncuya haritanın verisi değil resmi gider: gizli yer çizilmez, sisin altı boyanmadan önce örtülür. Kurcalayan da bulamaz.
   Resim 2400 x 1500'dür, 8 x 5 kareye bölünür; her karenin sürümü (v) içeriğinden hesaplanır, yalnızca değişen kare yollanır.
   ═══════════════════════════════════════════════════════════════════ */
(() => {
'use strict';
const { W, H, GX, GY, PW, gur, haritaCiz, kurdele, pusula, cerceve } = window.HARITA, { KX, KY, KN, ozet, gorunur, sigdir } = window.HVERI;
const EN = 2400, BOY = 1500, KE = EN / KX, KB = BOY / KY, KARE_EN = 60000, tuval = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };

/* ── Sis: 160 x 100 hücre, kenarı yumuşak ── */
function sisAc(m, x, y, b, v) {                                         // bir şey değiştiyse true
  const g = 10; let d = false; for (let j = Math.max(0, (y - b) / g | 0); j <= Math.min(GY - 1, (y + b) / g | 0); j++) for (let i = Math.max(0, (x - b) / g | 0); i <= Math.min(GX - 1, (x + b) / g | 0); i++) { const z = j * GX + i; if (m.sis[z] !== v && Math.hypot((i + .5) * g - x, (j + .5) * g - y) < b) { m.sis[z] = v; d = true; } }
  if (d) m.sisR = null; return d;
}
function sisCiz(c, m, a) {
  if (!m.sisR) {
    const k = tuval(GX, GY), g = k.getContext('2d'), im = g.createImageData(GX, GY); for (let i = 0; i < m.sis.length; i++) im.data.set([214, 189, 140, m.sis[i] ? 0 : 255], i * 4); g.putImageData(im, 0, 0);
    const b = m.sisR = tuval(GX * 4, GY * 4), h = b.getContext('2d', { willReadFrequently: true }); h.filter = 'blur(5px)'; const u = tuval(GX * 4, GY * 4), uc = u.getContext('2d'); uc.imageSmoothingEnabled = false; for (let t = 0; t < 12; t++) uc.drawImage(k, Math.cos(t * .5236) * 9, Math.sin(t * .5236) * 9, GX * 4, GY * 4); h.drawImage(u, -10, -8, GX * 4 + 20, GY * 4 + 16); h.filter = 'none';   // önce dışa büyür, sonra yumuşar: kapalı yer hep tam örtülü
    const n = gur(4242).p, q = h.getImageData(0, 0, b.width, b.height); for (let i = 0; i < q.data.length / 4; i++) { const v = n[(i / b.width >> 1) * PW + (i % b.width >> 1)] * 13; q.data[i * 4] += v; q.data[i * 4 + 1] += v; q.data[i * 4 + 2] += v; }
    // Kapalı hücrenin ortası tam örtülür: yarı saydam kenar yalnızca açık yere taşar, altından bir şey seçilmez
    for (let j = 0; j < GY; j++) for (let i = 0; i < GX; i++) if (!m.sis[j * GX + i]) for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) q.data[((j * 4 + y) * b.width + i * 4 + x) * 4 + 3] = 255;
    h.putImageData(q, 0, 0); if (window.HARITA.KAT) { h.globalCompositeOperation = 'source-atop'; h.drawImage(window.HARITA.KAT, 0, 0, b.width, b.height); }
  }
  c.save(); c.globalAlpha = a; c.imageSmoothingEnabled = true; c.drawImage(m.sisR, 0, 0, W, H); c.restore();
}
/* Haritanın oyuncudaki hâli; c'nin dönüşümü hazır gelir (1600 x 1000 birim) */
function oyuncuCiz(c, m) {
  haritaCiz(c, { ...m, yer: m.yer.filter(o => gorunur(m, o)) }, true); if (m.tur === 'sehir') return;
  sisCiz(c, m, 1); cerceve(c); if (m.ad && m.adYer) kurdele(c, m.ad, ...m.adYer); if (m.kose) pusula(c, ...m.kose);
}
const butun = (m, w, h) => { const t = tuval(w, h), c = t.getContext('2d'); c.setTransform(w / W, 0, 0, h / H, 0, 0); oyuncuCiz(c, m); return t; };
/* Haritanın kareleri: [{ i, v, d }]; ekran kasılmasın diye ara ara nefes alır */
async function kareler(m) {
  const t = butun(m, EN, BOY), k = tuval(KE, KB), c = k.getContext('2d'), l = [];
  for (let i = 0; i < KN; i++) {
    c.drawImage(t, (i % KX) * KE, (i / KX | 0) * KB, KE, KB, 0, 0, KE, KB); let d, q = .86; do { d = k.toDataURL('image/jpeg', q); q -= .14; } while (d.length > KARE_EN && q > .2);
    l.push({ i, v: ozet(d), d }); if (i % 4 === 3) await new Promise(r => setTimeout(r));
  }
  return { l, masa: masa(t) };
}
const masa = t => { const k = tuval(1200, 750); const c = k.getContext('2d'); c.imageSmoothingQuality = 'high'; c.drawImage(t, 0, 0, 1200, 750); return k.toDataURL('image/jpeg', .85); };   // hanın masasına serilen kâğıt
const resimAc = d => new Promise((ok, yok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => yok(new Error('resim açılamadı')); i.src = d; });
/* Oyuncu: gelen kareyi yerine koyar */
async function koy(cv, i, d) { const r = await resimAc(d); cv.getContext('2d').drawImage(r, (i % KX) * KE, (i / KX | 0) * KB, KE, KB); }
const bosTuval = () => { const t = tuval(EN, BOY), c = t.getContext('2d'); c.fillStyle = '#d6bd8c'; c.fillRect(0, 0, EN, BOY); return t; };
/* DM'in yüklediği resim: 1600 x 1000'e oranı bozulmadan sığar. m.resimD kayıtta durur, m.resim çizilir */
async function resimKur(m, d) {
  const r = await resimAc(d), k = tuval(W, H), c = k.getContext('2d'), y = sigdir(r.naturalWidth, r.naturalHeight); c.imageSmoothingQuality = 'high'; c.fillStyle = '#d9c091'; c.fillRect(0, 0, W, H); c.drawImage(r, y.x, y.y, y.w, y.h); m.resim = k; m.resimD = d; return m;
}
/* Kayda girecek boy: en çok 1600 x 1000 (harita zaten o ölçüde çizilir), JPEG */
async function resimKucult(dosya) {
  const u = URL.createObjectURL(dosya); try { const r = await resimAc(u), o = Math.min(1, W / r.naturalWidth, H / r.naturalHeight), k = tuval(Math.max(1, Math.round(r.naturalWidth * o)), Math.max(1, Math.round(r.naturalHeight * o))), c = k.getContext('2d'); c.fillStyle = '#d9c091'; c.fillRect(0, 0, k.width, k.height); c.imageSmoothingQuality = 'high'; c.drawImage(r, 0, 0, k.width, k.height); return k.toDataURL('image/jpeg', .88); } finally { URL.revokeObjectURL(u); }
}
/* Listedeki küçük resim: DM'in gördüğü hâliyle (sissiz) */
const kucuk = m => { const t = tuval(320, 200), c = t.getContext('2d'); c.setTransform(.2, 0, 0, .2, 0, 0); haritaCiz(c, m); return t.toDataURL('image/jpeg', .8); };
const masaResmi = m => masa(butun(m, 1200, 750));                     // masada kimse yokken yalnızca bu yeter
window.HKARE = { sisAc, sisCiz, oyuncuCiz, kareler, masa, masaResmi, koy, bosTuval, resimKur, resimKucult, kucuk, EN, BOY };
})();
