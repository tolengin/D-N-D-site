/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — HARİTA: YOLCULUK (2026-12-31). Rota ve günler; ekranı ve ağı tanımaz. window.HYOL
   Oyuncu gideceği yeri sorar, DM gün sayısına ve yola karar verir. Piyon kendiliğinden yürümez: DM "Buraya kadar", "Gün bitene kadar" ya da "Varana kadar" der.
   Bir günde 8 saat yürünür (SRD 5.2.1); oyunun saati yürüdükçe ilerler, ertesi gün yola çıkarken gece geçer (sabah()).
   Yolculuk: { id, kim: [kişi], p: [[x, y]…], gun, t: geçen gün (1/8 = bir saat), f: yolun yürünen bölümü (0–1), kip: 'dur' | 'saat' | 'gun' | 'hep',
     son: 'saat' kipinde durulacak t, yerE: "Akburç’a", ac: geçtikleri yer açılsın, olay: [{ s: kaçıncı yürüyüş saati, ad }], oldu: şimdi olan olayın adı }
   Olaylar yalnızca DM'de durur, oyuncuya hiç gitmez.
   ═══════════════════════════════════════════════════════════════════ */
(() => {
'use strict';
const { kara, yolBul, orn, chai, yakin, uz, W, H } = window.HARITA, GUN_YOL = 150, GUN_EN = 60, SAAT = 8, HIZ = { saat: 5, gun: 4, hep: 2 }, OLAY_EN = 24, E = 1e-6;   // HIZ: bir yürüyüş gününün ekranda kaç saniye sürdüğü
const kis = (v, a, b) => Math.max(a, Math.min(b, v));
/* Yönelme eki: Akburç’a, Gökdere’ye */
const ek = ad => { const u = [...ad].filter(c => 'aıoueiöüâîûAIOUEİÖÜ'.includes(c)).pop() || 'e', k = 'aıouâûAIOU'.includes(u) ? 'a' : 'e'; return `${ad}’${/[aıoueiöüâîû]$/i.test(ad) ? 'y' : ''}${k}`; };
// m haritası, b başlangıç, q hedef, yer: oradaki yer (varsa; ad'ı yazılır). Zaten oradaysa null
function rota(m, b, q, yer) {
  const s = yer || q; if (uz(b, s) < 30) return null;
  let p = m.resim && !m.yol.length ? null : yolBul(m, { x: b.x, y: b.y - 4 }, { x: s.x, y: s.y - 4 }); const deniz = !p && !m.resim;
  if (!p) p = [{ x: b.x, y: b.y }, { x: s.x, y: s.y }];
  p = orn(chai(p), 8); let u = 0;
  for (let i = 1; i < p.length; i++) { const o = p[i], y = yakin(m, o, 14), d = m.dag.some(z => uz(z, o) < 30); u += uz(o, p[i - 1]) * (y ? 1 : 1.35) * (d ? 1.6 : 1); }
  const ad = yer ? yer.ad : ''; return { p: seyrelt(p), gun: kis(Math.round(u / GUN_YOL), 1, GUN_EN), yerE: ad ? ek(ad) : 'işaretli yere', deniz };
}
const seyrelt = p => { const n = Math.ceil(p.length / 500); return p.filter((_, i) => i % n === 0 || i === p.length - 1).map(q => [Math.round(kis(q.x, 0, W)), Math.round(kis(q.y, 0, H))]); };
const nokta = (p, t) => { const u = kis(t, 0, 1) * (p.length - 1), i = Math.min(p.length - 2, u | 0), a = u - i; return { x: p[i][0] + (p[i + 1][0] - p[i][0]) * a, y: p[i][1] + (p[i + 1][1] - p[i][1]) * a }; };
const yerde = y => nokta(y.p, y.f);
const gunNo = y => Math.floor(y.t + E), saatNo = y => Math.floor(y.t * SAAT + E);
const sonraki = y => (y.olay || []).find(o => o.s / SAAT > y.t + E);
// Bu yürüyüş en çok nereye kadar sürer (t): istenen yer, varış ya da araya konmuş ilk olay
const hedef = y => { const o = sonraki(y); return Math.min(y.gun, y.kip === 'gun' ? gunNo(y) + 1 : y.kip === 'saat' ? Math.max(y.t, y.son || 0) : y.gun, o ? o.s / SAAT : Infinity); };
/* dt saniye ilerletir: kalan yol, kalan günlere eşit bölünür (gün sayısı yolda değişse de kimse yerinden oynamaz).
   Döner: { gun: biten gün, dk: yürünen dakika, gece: önce gece geçti mi, olay: karşılarına çıkan, vardi } */
function adim(y, dt) {
  const r = { gun: 0, dk: 0, gece: false, olay: null, vardi: false }; if (y.kip === 'dur') return r;
  const t0 = y.t, g0 = gunNo(y), son = hedef(y), t = Math.max(t0, Math.min(son, g0 + 1, t0 + dt / HIZ[y.kip])), kal = y.gun - t0;
  r.gece = t > t0 && g0 > 0 && t0 - g0 < E; if (t > t0) y.oldu = '';
  y.f = t >= y.gun - E ? 1 : y.f + (1 - y.f) * (t - t0) / kal; y.t = t;
  r.vardi = y.f === 1; if (r.vardi) y.t = y.gun;
  if (t >= son - E) { y.t = son; const o = (y.olay || []).find(q => Math.abs(q.s / SAAT - son) < E); if (o) { r.olay = o; y.olay = y.olay.filter(q => q !== o); y.oldu = o.ad || 'Bir şey oluyor'; } y.kip = 'dur'; }
  r.dk = Math.floor(y.t * SAAT * 60 + E) - Math.floor(t0 * SAAT * 60 + E); r.gun = gunNo(y) - g0; return r;
}
/* Gece geçer: sıradaki sabah 08.00. Sabaha dört saatten az kaldıysa oldukları yerde 8 saat dinlenirler. dk: günün başından değil, baştan beri geçen dakika */
const sabah = dk => { const g = Math.floor(dk / 1440), s = (dk % 1440 < 480 ? g : g + 1) * 1440 + 480; return s - dk < 240 ? dk + 480 : s; };
// Yürüyüş saati s (1…) bitince oyunun saati ne gösterir; simdi: şu anki dakika
function saatDk(y, s, simdi) { let dk = simdi, z = y.t * SAAT; while (z < s - E) { const g = Math.floor(z / SAAT + E); if (g > 0 && z - g * SAAT < E) dk = sabah(dk); const n = Math.min(s, (g + 1) * SAAT); dk += Math.round((n - z) * 60); z = n; } return dk; }
const gunEnAz = y => Math.max(gunNo(y) + 1, ...(y.olay || []).map(o => Math.floor(o.s / SAAT) + 1));   // konmuş olay yolun dışında kalmaz
function gunDegis(y, fark) { y.gun = kis(y.gun + fark, gunEnAz(y), GUN_EN); }
// s. saate olay koyar; ad null ise kaldırır
function olayKoy(y, s, ad) { s = Math.round(s); if (!(s > y.t * SAAT + E && s < y.gun * SAAT)) return false; const l = (y.olay || []).filter(o => o.s !== s); if (ad !== null) { if (l.length >= OLAY_EN) return false; l.push({ s, ad }); } y.olay = l.sort((a, b) => a.s - b.s); return true; }
const yolda = (y, t) => nokta(y.p, y.f + (1 - y.f) * (t - y.t) / (y.gun - y.t));
// Önümüzdeki günlerin yoldaki yeri: [[gün, x, y]…]
const gunler = y => { const l = []; for (let g = Math.floor(y.t + 1e-6) + 1; g <= y.gun; g++) { const q = yolda(y, g); l.push([g, q.x, q.y]); } return l; };
window.HYOL = { rota, ek, nokta, yerde, yolda, adim, gunDegis, gunEnAz, gunler, gunNo, saatNo, sonraki, sabah, saatDk, olayKoy, SAAT, GUN_EN };
})();
