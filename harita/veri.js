/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — HARİTA: VERİ (2026-12-31). Oyunu ve ekranı tanımaz; saf işlevler. window.HVERI
   • paketle / ac: haritanın kaydı. Kıyı uzaklığı, yol izleri ve zemin resmi yazılmaz, hesapla geri gelir (yazılsaydı harita başına 6–10 MB).
     ac her zaman temizler: kayıt dosyadan (başkasından) da gelebilir.
   • goc: 2026-12-31'den önce yüklenen resimli haritaları yeni düzene çevirir.
   • oyuncuYer, temiz ve öbür *Temiz işlevleri: ağdan geçen her şey. Gizli, sisli ve içi kapalı yerler pakete hiç girmez.
   Kayıt: { s: 2, id, ust, tur, … }. Yer: { id, x, y, tur, ad, gizli, ic: içindeki haritanın kimliği, acik: oyuncular içine girebilir }
   ═══════════════════════════════════════════════════════════════════ */
(() => {
'use strict';
const { W, H, GX, GY, YER, YAPI, EVT, EKIN, BICIM, yeniM, zeminCiz, yolGuncel, tarlaOlc } = window.HARITA;
const KX = 8, KY = 5, KN = KX * KY, KARE_EN = 60000, NOT_EN = 40, NOT_YAZI = 60, YER_EN = 80, AD_EN = 40;
const say = (v, a, b, o = 0) => { v = typeof v === 'number' ? v : parseFloat(v); return Number.isFinite(v) ? Math.max(a, Math.min(b, v)) : o; };
const yaz = (v, n = AD_EN) => String(v ?? '').replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g, '').slice(0, n);
const kod = v => String(v || '').replace(/[^a-z0-9]/g, '').slice(0, 12);
const liste = (l, n, f) => (Array.isArray(l) ? l : []).slice(0, n).filter(o => o && typeof o === 'object').map(f).filter(Boolean);
const X = v => say(v, -400, W + 400), Y = v => say(v, -400, H + 400), nok = l => liste(l, 1500, q => ({ x: X(q.x), y: Y(q.y) }));
const RESIM = /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/;
const var_ = (nesne, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(nesne, k);
const yeniKod = () => { let s = 'h'; const r = crypto.getRandomValues(new Uint8Array(9)); r.forEach(b => { s += 'abcdefghijklmnopqrstuvwxyz0123456789'[b % 36]; }); return s; };

/* ── Kayıt ── */
const b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s); };
const coz = (s, n) => { const u = new Uint8Array(n); try { const t = atob(String(s || '')); if (t.length !== n) return null; for (let i = 0; i < n; i++) u[i] = t.charCodeAt(i); return u; } catch (e) { return null; } };
const bitYaz = d => { const u = new Uint8Array(Math.ceil(d.length / 8)); d.forEach((v, i) => { if (v) u[i >> 3] |= 1 << (i & 7); }); return b64(u); };
const T = {                                                            // her parçanın bilinen alanları; tanınmayan alan düşer
  dag: o => ({ x: X(o.x), y: Y(o.y), s: say(o.s, .3, 4, 1), t: say(o.t, 0, 1e9) }), yazi: o => ({ x: X(o.x), y: Y(o.y), ad: yaz(o.ad), b: say(o.b, 14, 80, 30) }),
  nehir: p => { const q = nok(p); return q.length > 1 ? q : null; }, yol: y => { const p = nok(y.p); return p.length > 1 ? { p, g: say(y.g, 2, 40, 3) } : null; }, sur: s => { const p = nok(s.p); return p.length > 3 ? { p } : null; },
  tarla: t => { const c = (Array.isArray(t.c) ? t.c : []).slice(0, 3000).filter(Array.isArray).map(q => [say(q[0], -400, 400) | 0, say(q[1], -400, 400) | 0]); return c.length && var_(EKIN, t.u) ? tarlaOlc({ a: say(t.a, -7, 7), c, u: t.u, r: say(t.r, 0, 1), ad: yaz(t.ad) }) : null; },
  ev: o => { const e = { x: X(o.x), y: Y(o.y), w: say(o.w, 3, 200, 20), h: say(o.h, 3, 200, 14), a: say(o.a, -50, 50), r: say(o.r, 0, 1) }; if (var_(EVT, o.t)) e.t = o.t; if (o.ad) e.ad = yaz(o.ad); return e; },
  yapi: o => { if (!var_(YAPI, o.k)) return null; const e = { k: o.k, x: X(o.x), y: Y(o.y), b: say(o.b, .3, 4, 1), ad: yaz(o.ad) }; if (o.a !== undefined) e.a = say(o.a, -50, 50); if (o.gizli) e.gizli = true; return e; },
  yer: o => { if (!var_(YER, o.tur)) return null; const e = { id: kod(o.id) || yeniKod(), x: X(o.x), y: Y(o.y), ad: yaz(o.ad), tur: o.tur, t: say(o.t, 0, 1e9) }; if (o.gizli) e.gizli = true; if (kod(o.ic)) e.ic = kod(o.ic); if (o.acik) e.acik = true; return e; },
};
T.tepe = T.agac = T.dag;
const COK = { dag: 1500, tepe: 1500, agac: 9000, tarla: 400, nehir: 60, yol: 400, ev: 4000, yapi: 400, sur: 20, yer: YER_EN, yazi: 200 };
function paketle(m) {
  const k = { s: 2, id: m.id, ust: m.ust || '', tur: m.tur, tohum: m.tohum, ad: m.ad, adYer: m.adYer, kose: m.kose, ol: m.ol, hazir: m.hazir, resim: m.resimD || '', f: b64(new Uint8Array(m.f.buffer, m.f.byteOffset, m.f.byteLength)), sis: bitYaz(m.sis) };
  for (const d in COK) k[d] = d === 'sur' ? m.sur.map(s => ({ p: s.p.map(q => ({ x: q.x, y: q.y })) })) : d === 'tarla' ? m.tarla.map(({ a, c, u, r, ad }) => ({ a, c, u, r, ad })) : m[d];
  return JSON.parse(JSON.stringify(k));                                // kopya: kayıt sırasında çizim sürerse karışmasın
}
// Kayıttan harita. cizme: zemini hesaplamadan (yalnızca veriye bakılacaksa). Resimli haritada resim sonra yüklenir (m.resimD → m.resim, kare.js)
function ac(k, cizme) {
  if (!k || typeof k !== 'object' || k.s !== 2 || !/^(ulke|sehir)$/.test(k.tur)) return null;
  const m = yeniM(k.tur, say(k.tohum, 0, 1e9, 1) | 0), f = coz(k.f, GX * GY * 4), s = coz(k.sis, GX * GY / 8), iki = v => (Array.isArray(v) && v.length === 2 ? [say(v[0], 0, W), say(v[1], 0, H)] : null);
  if (f) { m.f = new Float32Array(f.buffer); m.f.forEach((v, i) => { if (!(v >= 0 && v <= 1)) m.f[i] = v > 1 ? 1 : 0; }); }
  if (s) m.sis.forEach((_, i) => { m.sis[i] = s[i >> 3] >> (i & 7) & 1; });
  Object.assign(m, { id: kod(k.id) || yeniKod(), ust: kod(k.ust), ad: yaz(k.ad), adYer: iki(k.adYer), kose: iki(k.kose), ol: say(k.ol, .5, 3, 1), resimD: typeof k.resim === 'string' && k.resim.length < 6e6 && RESIM.test(k.resim) ? k.resim : '' });
  m.hazir = k.hazir && var_(BICIM, k.hazir.bicim) ? { bicim: k.hazir.bicim, boy: say(k.hazir.boy, 0, 2) | 0 } : null;
  for (const d in COK) m[d] = d === 'nehir' ? (Array.isArray(k.nehir) ? k.nehir : []).slice(0, COK.nehir).map(T.nehir).filter(Boolean) : liste(k[d], COK[d], T[d]);
  if (!cizme) { zeminCiz(m); yolGuncel(m); }
  return m;
}
// Resmi olan haritada resmin 1600 x 1000 içindeki yeri (oranı bozulmaz, boşluk iki yanda kalır)
const sigdir = (en, boy) => { const o = Math.min(W / en, H / boy); return { x: (W - en * o) / 2, y: (H - boy * o) / 2, w: en * o, h: boy * o }; };

/* ── Eski düzen: { kok, h: { id: { ad, ust, en, boy, n: [{ id, x, y, ad, hedef, kilit }], i: [{ x, y, m }] } }, p: { id: { pid: [x, y] } } } ── */
function goc(eski, resimler) {
  const h = eski && eski.h && typeof eski.h === 'object' ? eski.h : {}, kok = eski && var_(h, eski.kok) ? eski.kok : '', kayit = {}, yer = {}, son = { kayit, l: [], masada: '', b: {}, yer };
  if (!kok) return son;
  const kutu = id => sigdir(say(h[id].en, 1, 9000, W), say(h[id].boy, 1, 9000, H)), cev = (id, x, y) => { const k = kutu(id); return { x: k.x + say(x, 0, 1) * k.w, y: k.y + say(y, 0, 1) * k.h }; };
  yer.cev = (id, x, y) => (var_(h, id) ? (q => [q.x / W, q.y / H])(cev(id, x, y)) : [x, y]);   // dükkân iğneleri için (0–1)
  for (const id of Object.keys(h)) {
    const ulke = id === kok, m = yeniM(ulke ? 'ulke' : 'sehir', 1);
    Object.assign(m, { id: kod(id), ust: kod(h[id].ust), ad: yaz(h[id].ad) || 'Haritam', resimD: typeof resimler[id] === 'string' && RESIM.test(resimler[id]) ? resimler[id] : '', ol: ulke ? 1 : 1.3 }); m.f.fill(1); m.sis.fill(1);
    m.yer = liste(h[id].n, YER_EN, n => ({ id: kod(n.id) || yeniKod(), ...cev(id, n.x, n.y), ad: yaz(n.ad), tur: 'sehir', t: 1, ...(var_(h, n.hedef) ? { ic: kod(n.hedef) } : {}), ...(n.kilit === false ? { acik: true } : {}) }));
    m.yazi = liste(h[id].i, 40, n => (n.m ? { ...cev(id, n.x, n.y), ad: yaz(n.m), b: 26 } : null));
    kayit[m.id] = paketle(m);
  }
  const p = {}, pc = {};
  Object.entries(eski.p && typeof eski.p === 'object' ? eski.p : {}).forEach(([id, l]) => { if (!var_(h, id)) return; const o = id === kok ? p : pc[id] = {}; Object.entries(l || {}).forEach(([pid, q]) => { if (Array.isArray(q)) { const z = cev(id, q[0], q[1]); o[pid] = [z.x, z.y]; } }); });
  son.masada = kod(kok); son.l = [{ id: kod(kok), ad: kayit[kod(kok)].ad, t: Date.now() }]; son.b[kod(kok)] = { p, pc, yol: [], not: [] };
  return son;
}

/* ── Oyuncunun gördüğü ── */
const acikMi = (m, q) => m.tur === 'sehir' || !!m.sis[say(q.y / 10 | 0, 0, GY - 1) * GX + say(q.x / 10 | 0, 0, GX - 1)];
const gorunur = (m, o) => !o.gizli && acikMi(m, o);
const oyuncuYer = m => m.yer.filter(o => gorunur(m, o)).map(o => ({ id: o.id, x: Math.round(o.x), y: Math.round(o.y), ad: o.ad, tur: o.tur, ic: o.ic && o.acik ? o.ic : '' }));
const ozet = s => { let a = 0xdeadbeef ^ s.length, b = 0x41c6ce57; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); a = Math.imul(a ^ c, 2654435761); b = Math.imul(b ^ c, 1597334677); } return ((a ^ a >>> 16) ^ Math.imul(b ^ b >>> 13, 3266489909)) >>> 0; };
const kareGecerli = k => !!k && typeof k === 'object' && Number.isInteger(k.i) && k.i >= 0 && k.i < KN && Number.isInteger(k.v) && typeof k.d === 'string' && k.d.length <= KARE_EN && /^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(k.d);
const kipler = ['dur', 'saat', 'gun', 'hep'];
const koltuk = v => String(v || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 24);
const yolTemiz = l => liste(l, 12, y => { const p = (Array.isArray(y.p) ? y.p : []).slice(0, 600).filter(Array.isArray).map(q => [X(q[0]), Y(q[1])]); return p.length > 1 ? { id: kod(y.id), kim: (Array.isArray(y.kim) ? y.kim : []).slice(0, 12).map(koltuk).filter(Boolean), p, gun: say(y.gun, 1, 99, 1) | 0, t: say(y.t, 0, 99), f: say(y.f, 0, 1), kip: kipler.includes(y.kip) ? y.kip : 'dur', son: say(y.son, 0, 99), yerE: yaz(y.yerE, 60) } : null; });
const notTemiz = l => liste(l, 400, n => { const m = yaz(n.m, NOT_YAZI).trim(); return m ? { id: kod(n.id), s: koltuk(n.s), x: say(n.x, 0, W), y: say(n.y, 0, H), m } : null; });
const piyonTemiz = o => { const p = {}; Object.entries(o && typeof o === 'object' ? o : {}).slice(0, 12).forEach(([s, q]) => { if (koltuk(s) && Array.isArray(q)) p[koltuk(s)] = [say(q[0], 0, 1), say(q[1], 0, 1)]; }); return p; };
function temiz(msg) {                                                  // oyuncu: DM'den gelen harita paketi
  const y = msg && msg.y && typeof msg.y === 'object' ? msg.y : {}, h = {}, p = {};
  Object.entries(y.h && typeof y.h === 'object' ? y.h : {}).slice(0, YER_EN).forEach(([id, o]) => {
    id = kod(id); if (!id || !o || typeof o !== 'object') return;
    h[id] = { id, ad: yaz(o.ad), ust: kod(o.ust), tur: o.tur === 'sehir' ? 'sehir' : 'ulke', en: W, boy: H, bos: !!o.bos, yer: liste(o.yer, YER_EN, n => ({ id: kod(n.id), x: say(n.x, 0, W), y: say(n.y, 0, H), ad: yaz(n.ad), tur: var_(YER, n.tur) ? n.tur : 'sehir', ic: kod(n.ic) })), not: notTemiz(o.not) };
    p[id] = piyonTemiz(o.p);
  });
  const kok = kod(y.kok), i = y.ist && typeof y.ist === 'object' ? { yerE: yaz(y.ist.yerE, 60) } : null;
  return { kok: var_(h, kok) ? kok : '', h, p, yol: yolTemiz(y.yol), ist: i };
}
window.HVERI = { paketle, ac, goc, sigdir, acikMi, gorunur, oyuncuYer, ozet, kareGecerli, temiz, yolTemiz, notTemiz, yaz, say, kod, yeniKod, RESIM, KX, KY, KN, NOT_EN, NOT_YAZI, YER_EN };
})();
