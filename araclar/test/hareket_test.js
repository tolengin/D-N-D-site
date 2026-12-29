// Askerlerin hareketleri (savas/hareket.js) ve verilen yerin tutarlılığı. Çalıştırma: node araclar/test/hareket_test.js
'use strict';
const yol = require('path').join(__dirname, '..', '..', 'savas');
['altigen', 'hareket'].forEach(d => require(require('path').join(yol, d + '.js')));
const H = globalThis.HAREKET, A = H.AYAR; let n = 0, kal = 0;
const dene = (ad, f) => { n++; try { const s = f(); if (s !== true) throw new Error('sonuç: ' + JSON.stringify(s)); } catch (e) { kal++; console.log('KALDI', ad, '·', e.message); } };
const buyuk = p => Math.max(...Object.values(p).map(Math.abs));
// Bir hareket yerinde başlar, yerinde biter ve kare atlamadan akar (1/120 sn'de en çok "adim" kadar değişir)
function akis(f, sure, adim) {
  let once = f(0), en = 0;
  if (buyuk(once) > 1e-6) return 'yerinde başlamıyor';
  for (let t = 1 / 120; t < sure; t += 1 / 120) { const p = f(t); if (!p) return 'erken bitti ' + t; for (const k in p) { if (!Number.isFinite(p[k])) return 'sayı değil ' + k; en = Math.max(en, Math.abs(p[k] - once[k])); } once = p; }
  if (en > adim) return 'sıçrama ' + en.toFixed(3);
  if (buyuk(once) > 0.05) return 'yerine dönmüyor ' + buyuk(once).toFixed(3);
  return f(sure + 0.01) === null || 'bitmiyor';
}
for (const tur in A.saldiri) {
  const Q = A.saldiri[tur];
  dene(`saldırı ${tur}: akıyor, yerine dönüyor`, () => akis(t => H.saldiri(t, Q), H.saldiriSuresi(Q), 0.2));
  dene(`saldırı ${tur}: vuruş anı hareketin içinde`, () => H.vurusAni(Q) > 0 && H.vurusAni(Q) < H.saldiriSuresi(Q));
  dene(`saldırı ${tur}: tohumsuz tekrar aynı`, () => JSON.stringify(H.saldiri(0.3, Q)) === JSON.stringify(H.saldiri(0.3, Q)));
}
dene('yakın vuruşta öne atılır', () => H.saldiri(H.vurusAni(A.saldiri.yakin) + 0.01, A.saldiri.yakin).ileri > 0.3);
dene('okta geri teper', () => H.saldiri(H.vurusAni(A.saldiri.menzil) + 0.065, A.saldiri.menzil).ileri < 0);
dene('hasar: akıyor, yerine dönüyor', () => akis(t => H.darbe(t), A.darbe.sure, 0.2));
dene('ölüm: yerde kalır, açısı verilen', () => Math.abs(H.olum(99, 1.4).egim - 1.4) < 1e-9);
dene('ölüm: yerin altına geçmez', () => { for (let t = 0; t < 2; t += 0.01) if (H.olum(t, 1.4).egim > 1.4 + 1e-9) return t; return true; });
dene('beklerken: iki asker aynı anda aynı şeyi yapmaz', () => Math.abs(H.beklerken(5, 'savasci', 0.6, 2.1).buk - H.beklerken(5, 'savasci', 1.97, 2.1).buk) > 1e-4);
dene('beklerken: gücü 0 iken kıpırdamaz', () => buyuk(H.beklerken(5, 'ork', 1, 0)) === 0);
dene('beklerken: her kişilik tanımlı ve küçük', () => Object.keys(A.kisilik).every(k => { for (let t = 0; t < 60; t += 0.25) if (buyuk(H.beklerken(t, k, 1.3, A.beklerken.cok)) > 0.9) return false; return true; }));
dene('yürüme: doğru yerde başlar ve biter', () => { const Y = H.yolKur([[0, 0], [1.5, 0], [2.25, 1.3]]), a = H.yuru(0, Y), b = H.yuru(Y.sure - 1e-6, Y); return Math.hypot(a.x, a.z) < 1e-6 && Math.hypot(b.x - 2.25, b.z - 1.3) < 1e-3 && H.yuru(Y.sure, Y) === null; });
dene('yürüme: hız sınırını aşmaz', () => { const Y = H.yolKur([[0, 0], [1.5, 0], [3, 0], [3.75, 1.3]]); let o = H.yuru(0, Y), en = 0; for (let t = 1 / 60; t < Y.sure; t += 1 / 60) { const p = H.yuru(t, Y); en = Math.max(en, Math.hypot(p.x - o.x, p.z - o.z) * 60); o = p; } return en < A.yurume.hiz * 1.15 || en; });
dene('donma: ani gelmeden 0, sonra birlikte artar, tut kadar bekletir', () => H.donma(0.02, 0.1, 0.045) === 0 && Math.abs(H.donma(0.095, 0.1, 0.045) - 0.05) < 1e-9 && H.donma(5, 0.1, 0.045) === 0.1 && H.donma(5, 0) === 0);
dene('donma: ağır silah en çok, hiçbiri oyunu bekletmez (öldürende bile 0,41 sn altı)', () => { const T = A.tutus, k = ['hizli', 'yakin', 'agir', 'menzil', 'firlat', 'buyu']; return k.every(x => T[x] > 0 && T[x] <= T.agir && T[x] + T.ani + Math.max(...T.ek) <= 0.41) && Object.keys(A.saldiri).every(x => T[x] > 0); });
console.log(kal ? `${kal} / ${n} KALDI` : `${n} deneme geçti`); process.exit(kal ? 1 : 0);
