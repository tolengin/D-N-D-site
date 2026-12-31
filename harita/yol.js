/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — HARİTA: YOLCULUK (2026-12-31). Rota ve günler; ekranı ve ağı tanımaz. window.HYOL
   Oyuncu gideceği yeri sorar, DM gün sayısına ve yola karar verir. Piyon kendiliğinden yürümez: DM "Bir gün geçsin" ya da "Varana kadar" der.
   Yolculuk: { id, kim: [kişi], p: [[x, y]…], gun, t: geçen gün, f: yolun yürünen bölümü (0–1), kip: 'dur' | 'gun' | 'hep', yerE: "Akburç’a", ac: geçtikleri yer açılsın }
   ═══════════════════════════════════════════════════════════════════ */
(() => {
'use strict';
const { kara, yolBul, orn, chai, yakin, uz, W, H } = window.HARITA, GUN_YOL = 150, GUN_SN = 1.5, GUN_EN = 60;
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
// dt saniye ilerletir: kalan yol, kalan günlere eşit bölünür (gün sayısı yolda değişse de kimse yerinden oynamaz). Döner: { gun: biten gün, vardi }
function adim(y, dt) {
  if (y.kip === 'dur') return { gun: 0, vardi: false };
  const g0 = Math.floor(y.t + 1e-6), son = y.kip === 'gun' ? g0 + 1 : y.gun, t = Math.min(son, y.t + dt / GUN_SN), kal = y.gun - y.t;
  y.f = t >= y.gun - 1e-6 ? 1 : y.f + (1 - y.f) * (t - y.t) / kal; y.t = t;
  const vardi = y.f === 1; if (vardi) y.t = y.gun; if (t >= son - 1e-6) { y.t = son; y.kip = 'dur'; }
  return { gun: Math.floor(y.t + 1e-6) - g0, vardi };
}
function gunDegis(y, fark) { y.gun = kis(y.gun + fark, Math.floor(y.t + 1e-6) + 1, GUN_EN); }
// Önümüzdeki günlerin yoldaki yeri: [[gün, x, y]…]
const gunler = y => { const l = []; for (let g = Math.floor(y.t + 1e-6) + 1; g <= y.gun; g++) { const q = nokta(y.p, y.f + (1 - y.f) * (g - y.t) / (y.gun - y.t)); l.push([g, q.x, q.y]); } return l; };
window.HYOL = { rota, ek, nokta, yerde, adim, gunDegis, gunler, GUN_SN, GUN_EN };
})();
