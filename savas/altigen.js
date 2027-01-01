/* 3D savaş alanı: altıgen hesabı (R8 2. iş, 1. adım, 2026-12-28). Saf hesap: ekranı, kaydı ve ağı bilmez.
   Bir altıgenin adı 'q,r' (eğik iki eksen; üçüncüsü hep -q-r). 1 altıgen = 5 ft. Sivri ucu yukarı bakar.
   Denemesi: node araclar/test/savas_test.js */
(function (kok) {
  'use strict';
  const EN = 1.5, YUK = Math.sqrt(3) / 2;                               // EN: iki komşunun ortaları arası (sahne birimi; 1 ft = 0,3)
  const YON = [[1, 0], [1, -1], [0, -1], [-1, 0], [-1, 1], [0, 1]];

  const ad = (q, r) => (q + 0) + ',' + (r + 0);                         // + 0: eksi sıfır sıfır olur
  // Ağdan da gelir: biçimi tutmayan ad null döner
  function coz(id) {
    const m = typeof id === 'string' && /^(-?\d{1,3}),(-?\d{1,3})$/.exec(id);
    return m ? [Number(m[1]) + 0, Number(m[2]) + 0] : null;
  }
  function uzak(a, b) {
    const [q, r] = coz(a), [x, y] = coz(b), d = q - x, e = r - y;
    return (Math.abs(d) + Math.abs(e) + Math.abs(d + e)) / 2;
  }
  const komsu = id => { const [q, r] = coz(id); return YON.map(([a, b]) => ad(q + a, r + b)); };

  // Ondalıklı konumu en yakın altıgene yuvarlar
  function yuvarla(q, r) {
    const s = -q - r;
    let a = Math.round(q), b = Math.round(r);
    const c = Math.round(s), da = Math.abs(a - q), db = Math.abs(b - r), dc = Math.abs(c - s);
    if (da > db && da > dc) a = -b - c; else if (db > dc) b = -a - c;
    return ad(a, b);
  }
  /* a'dan b'ye düz çizginin altıgenleri (iki uç da içinde). Çizgi tam iki altıgenin arasından geçebilir;
     yan (1 ya da -1) hangisinin sayılacağını seçer. */
  function cizgi(a, b, yan = 1) {
    const [q, r] = coz(a), [x, y] = coz(b), n = uzak(a, b), k = 1e-6 * yan, l = [];
    for (let i = 0; i <= n; i++) { const t = n ? i / n : 0; l.push(yuvarla(q + (x - q) * t + k, r + (y - r) * t + 2 * k)); }
    return l;
  }

  /* bas'tan en çok "adim" bedelle gidilebilen yerler: Map id → { bedel, once, dur }.
     bedel(id, onceki): o altıgene öncekinden girmek kaç adım (geçilmiyorsa Infinity) · kapali(id): geçilir ama üstünde durulmaz (dur: false). */
  function gez(bas, adim, bedel, kapali = () => false) {
    const m = new Map([[bas, { bedel: 0, once: null, dur: true }]]), raf = [[bas]];   // raf[n]: bedeli n olanlar
    for (let n = 0; n < raf.length && n <= adim; n++) for (const id of raf[n] || []) {
      if (m.get(id).bedel !== n) continue;                              // sonradan daha ucuz yol bulunmuş
      for (const k of komsu(id)) {
        const b = n + bedel(k, id);
        if (!(b <= adim) || (m.has(k) && m.get(k).bedel <= b)) continue;
        m.set(k, { bedel: b, once: id, dur: !kapali(k) });
        (raf[b] = raf[b] || []).push(k);
      }
    }
    return m;
  }
  // gez'in sonucundan yol: başlangıç hariç, hedef dahil. Gidilemiyorsa ya da orada durulamıyorsa boş
  function yol(gezi, hedef) {
    const l = [];
    if (!gezi.has(hedef) || !gezi.get(hedef).dur) return l;
    for (let k = hedef; gezi.get(k).once !== null; k = gezi.get(k).once) l.unshift(k);
    return l;
  }

  const konum = id => { const [q, r] = coz(id); return [EN * (q + r / 2), EN * YUK * r]; };   // sahnedeki [x, z]
  const bul = (x, z) => { const r = z / (EN * YUK); return yuvarla(x / EN - r / 2, r); };     // sahnedeki noktanın altıgeni

  kok.HX = { EN, ad, coz, uzak, komsu, cizgi, gez, yol, konum, bul };
})(typeof window !== 'undefined' ? window : globalThis);
