/* 3D savaş alanı: askerlerin hareketleri (R8 2. iş, 3. adım, 2026-12-28). İskeletsiz: heykelcik bütün gövdesiyle oynar.
   Saf hesap: ekranı, three.js'i ve saati bilmez. Denemesi: node araclar/test/hareket_test.js
   Her işlev "başladığından beri geçen saniye"yi alır, duruşu verir; bitince null döner (asker tam yerindedir).
   Duruş (poz): ileri, yan = kayma (sahne birimi; komşu iki altıgenin arası 1,5)
                egim, yatis = tabanıyla birlikte devrilme (radyan; ileri / yana)
                buk, bukYan = yalnızca gövdenin bükülmesi (ayaklar yerinde kalır), burul = belden dönme
   "ileri" saldırıda hedefe doğru, darbede ve ölümde vuranın tersine doğrudur. */
(function (kok) {
  'use strict';

  /* ═════════ AYARLAR: bütün süreler (saniye) ve şiddetler (sahne birimi / derece) burada ═════════ */
  const AYAR = {
    kareBeklerken: 30,            // beklerken saniyede en çok kaç kare
    donus: 0.24,                  // hedefe dönme süresi
    zar: 0.7, zarBekle: 0.45,     // zarın dönmesi · sonuç okunsun diye bekleme
    yurume: { hiz: 4.2, kalkis: 0.18, kose: 0.38 },   // birim/sn · kalkış ve duruş payı (sn) · köşe yuvarlama (birim)
    saldiri: {
      //  geri: hazırlanma · bekle: gergin duruş · atil: atılma · durak: vuruş anında donma · don: geri dönüş
      yakin:  { geri: .36, bekle: .08, atil: .12, durak: .07, don: .55, geriKay: .13, ileriKay: .37, geriEgim: 6,  ileriEgim: 13, geriBuk: 8,  ileriBuk: 12, geriBurul: 30, ileriBurul: 26 },
      hizli:  { geri: .24, bekle: .05, atil: .09, durak: .06, don: .45, geriKay: .10, ileriKay: .42, geriEgim: 5,  ileriEgim: 11, geriBuk: 7,  ileriBuk: 9,  geriBurul: 24, ileriBurul: 24 },
      agir:   { geri: .62, bekle: .14, atil: .16, durak: .10, don: .85, geriKay: .16, ileriKay: .34, geriEgim: 7,  ileriEgim: 12, geriBuk: 12, ileriBuk: 17, geriBurul: 24, ileriBurul: 20 },
      // menzilli ve büyüde "atılma" yerinde geri tepmedir (ileriKay ve ileriEgim eksi); mermi "atil" başlarken çıkar
      menzil: { geri: .40, bekle: .20, atil: .06, durak: .02, don: .60, geriKay: .03, ileriKay: -.12, geriEgim: 2, ileriEgim: -5, geriBuk: 3,  ileriBuk: -5, geriBurul: 16, ileriBurul: -6, mermi: 'ok',   ucusHizi: 14 },
      // atma (mızrak, hançer, balta): geri kurulur, bütün gövdesiyle öne savurur; mermi savuruşun başında çıkar
      firlat: { geri: .42, bekle: .10, atil: .13, durak: .04, don: .60, geriKay: .12, ileriKay: .24, geriEgim: 5, ileriEgim: 9, geriBuk: 10, ileriBuk: 12, geriBurul: 32, ileriBurul: 28, mermi: 'ok', ucusHizi: 11 },
      buyu:   { geri: .55, bekle: .18, atil: .08, durak: .03, don: .75, geriKay: .04, ileriKay: -.14, geriEgim: 2, ileriEgim: -6, geriBuk: 7,  ileriBuk: -4, geriBurul: 10, ileriBurul: -8, mermi: 'isik', ucusHizi: 10 }
    },
    kritik: { siddet: 1.2, durak: .09, darbe: 1.55, sarsinti: .045, sarsintiSure: .24 },  // darbe: hasar sarsıntısının çarpanı
    iska:   { tasma: 1.18, yana: .16, yatis: 7, don: 1.25 },                               // boşa giden vuruş hedefi geçer, yana sendeler
    /* Vuruş hissi (2026-12-29): değdiği anda vuran ve vurulan birlikte donar (sn). ek: güce göre eklenen; güç 1 olağan, 2 ağır (canının yarısı), 3 kritik, 4 öldüren */
    tutus:  { hizli: .07, yakin: .10, agir: .16, menzil: .05, firlat: .08, buyu: .10, ek: [0, 0, .04, .14, .20], ani: .045, guc: [1, 1, 1.3, 1.5, 1.6] },
    darbe:  { sure: .85, itme: .22, egim: 13, buk: 10, burul: 12, isik: .16 },
    kacin:  { once: .12, sure: .62, yana: .27, yatis: 8, buk: 7 },                         // once: vuruştan kaç sn önce başlar
    olum:   { dusme: .62, itme: .10, tepme: .42, sek1: 6, sek1Sure: .20, sek2: 1.8, sek2Sure: .12 }, // tepme: devrilirken tabanın vurana doğru kayması
    sira:   { sure: .5, buk: 4 },                                                          // sırası gelenin doğrulması
    beklerken: { kapali: 0, az: 1, cok: 2.1, gecis: .45 },
    // Beklerken kimin nasıl durduğu · sal: öne arkaya, yana: ağırlık değiştirme, bak: sağa sola bakma (derece) · ritim: sn · nefes: boy payı
    kisilik: {
      savasci: { sal: .9,  yana: 2.0, bak: 12, ritim: 4.2, bakma: 5.5, nefes: .006 },
      hirsiz:  { sal: .8,  yana: 2.4, bak: 20, ritim: 3.1, bakma: 3.4, nefes: .005 },
      buyucu:  { sal: 1.8, yana: 1.3, bak: 8,  ritim: 5.6, bakma: 6.5, nefes: .006 },
      kesis:   { sal: .7,  yana: .8,  bak: 6,  ritim: 6.2, bakma: 8.0, nefes: .012 },
      ork:     { sal: 1.7, yana: 2.6, bak: 14, ritim: 2.9, bakma: 4.1, nefes: .009 },
      ogre:    { sal: 1.6, yana: 2.8, bak: 10, ritim: 5.0, bakma: 7.0, nefes: .012 },
      hayvan:  { sal: .5,  yana: .8,  bak: 16, ritim: 2.6, bakma: 3.2, nefes: .014 },
      piyon:   { sal: .6,  yana: .9,  bak: 7,  ritim: 5.2, bakma: 6.0, nefes: 0 }        // resimli piyon: az, taş gibi
    }
  };

  const D = Math.PI / 180, PI = Math.PI;
  const sik = x => x < 0 ? 0 : x > 1 ? 1 : x;
  const yum = x => { x = sik(x); return x * x * (3 - 2 * x); };       // yumuşak başla, yumuşak bit
  const yavas = x => 1 - Math.pow(1 - sik(x), 3);                     // hızlı başla, yavaşla
  const hizlan = x => Math.pow(sik(x), 2.3);                          // ağırlık öne düşer gibi hızlan
  const kar = (a, b, k) => a + (b - a) * k;
  const bos = () => ({ ileri: 0, yan: 0, egim: 0, yatis: 0, buk: 0, bukYan: 0, burul: 0 });

  // Vuruşun hedefe değdiği (ya da merminin çıktığı) an
  const vurusAni = A => A.geri + A.bekle + (A.mermi ? 0 : A.atil);
  const saldiriSuresi = (A, o = {}) => A.geri + A.bekle + A.atil + (o.iska ? 0 : A.durak + (o.kritik ? AYAR.kritik.durak : 0)) + A.don * (o.iska ? AYAR.iska.don : 1);

  /* Saldırı: geri yaslan → gergin bekle → atıl → (değince) çok kısa don → yerine dön. o: { iska, kritik } */
  function saldiri(t, A, o = {}) {
    if (t < 0) return bos();
    const s = o.kritik ? AYAR.kritik.siddet : 1, p = bos(), yakin = !A.mermi;
    const G = { ileri: -A.geriKay * s, egim: -A.geriEgim * D * s, buk: -A.geriBuk * D * s, burul: -A.geriBurul * D * s };
    const tas = o.iska && yakin ? AYAR.iska.tasma : 1;
    const I = { ileri: A.ileriKay * tas * (yakin ? 1 : s), egim: A.ileriEgim * D * s * tas, buk: A.ileriBuk * D * s, burul: A.ileriBurul * D * s * tas };
    const koy = (a, b, k) => { for (const n in a) p[n] = kar(a[n], b[n], k); };
    const S = { ileri: 0, egim: 0, buk: 0, burul: 0 };
    if (t < A.geri) { koy(S, G, yum(t / A.geri)); return p; }
    t -= A.geri;
    if (t < A.bekle) { koy(S, G, 1 + .06 * yum(t / A.bekle)); return p; }     // gerilme sürer, donup kalmaz
    t -= A.bekle;
    const G2 = {}; for (const n in G) G2[n] = G[n] * 1.06;
    if (t < A.atil) { koy(G2, I, hizlan(t / A.atil)); return p; }
    t -= A.atil;
    const durak = o.iska ? 0 : A.durak + (o.kritik ? AYAR.kritik.durak : 0);
    if (t < durak) { koy(S, I, 1); return p; }
    t -= durak;
    const don = A.don * (o.iska ? AYAR.iska.don : 1);
    if (t >= don) return null;
    const w = yum(t / don), k = 1 - w;
    p.ileri = I.ileri * k;
    p.egim = I.egim * k * Math.cos(w * PI * .85);                             // dönerken hafifçe geriye yaslanıp oturur
    p.buk = I.buk * k * Math.cos(w * PI * .9);
    p.burul = I.burul * k;
    if (o.iska && yakin) { const y = Math.sin(PI * yavas(t / don)); p.yan = AYAR.iska.yana * y; p.yatis = AYAR.iska.yatis * D * y; }
    return p;
  }

  // Donma payı: t (vuruştan beri geçen süre) ani'ye varınca tut kadar bekletilir. Döner: hareketin saatinden düşülecek süre
  const donma = (t, tut, ani = 0) => Math.min(Math.max(t - ani, 0), tut || 0);

  /* Hasar: geri itilir, tabanının kenarında sönerek sallanır. s: şiddet çarpanı */
  function darbe(t, s = 1) {
    const A = AYAR.darbe, T = A.sure * (s > 1.2 ? 1.2 : 1);
    if (t < 0) return bos();
    if (t >= T) return null;
    const p = bos(), u = t / T, son = (1 - u) * (1 - u), faz = 2 * PI * (1.25 * u + .75 * u * u);   // sallanma söndükçe sıklaşır
    p.ileri = A.itme * s * yavas(t / .09) * (1 - yum((t - .14) / (T - .14)));
    p.egim = A.egim * D * s * Math.sin(faz) * son;
    p.buk = A.buk * D * s * Math.sin(faz * .9 + .35 * Math.min(1, t / .05)) * son * Math.min(1, t / .04);
    p.burul = A.burul * D * s * Math.sin(PI * yavas(u)) * (1 - u);
    return p;
  }

  /* Iskada hedefin yana çekilmesi. yon: 1 ya da -1 */
  function kacin(t, yon = 1) {
    const A = AYAR.kacin;
    if (t < 0) return bos();
    if (t >= A.sure) return null;
    const u = t / A.sure, k = yum(u / .28) * (1 - yum((u - .45) / .55)), p = bos();
    p.yan = A.yana * k * yon; p.yatis = A.yatis * D * k * yon * (1 - .6 * u); p.bukYan = A.buk * D * k * yon;
    return p;
  }

  /* Ölüm: darbeyle itilir, tabanın kenarından devrilir, yere oturur, iki kez hafifçe seker. son: yere değen açı (yatisAcisi) */
  const olumSuresi = () => AYAR.olum.dusme + AYAR.olum.sek1Sure + AYAR.olum.sek2Sure;
  function olum(t, son) {
    const A = AYAR.olum, p = bos(), u = sik(t / A.dusme);
    p.egim = son * (.16 * u + .84 * Math.pow(u, 2.7));                       // önce ağır ağır, sonra ağırlığıyla hızlanır
    p.ileri = A.itme * yavas(t / .1) - A.tepme * yum((u - .3) / .7);
    p.buk = 9 * D * Math.sin(PI * u) * (1 - u);
    const s1 = (t - A.dusme) / A.sek1Sure, s2 = (t - A.dusme - A.sek1Sure) / A.sek2Sure;
    if (s1 > 0 && s1 < 1) p.egim -= A.sek1 * D * 4 * s1 * (1 - s1);
    if (s2 > 0 && s2 < 1) p.egim -= A.sek2 * D * 4 * s2 * (1 - s2);
    return p;
  }

  /* Devrilen askerin yere değdiği açı: noktalardan hangisi önce yere değerse.
     noktalar: [x,y,z,…] (askerin kendi ekseni) · olcek, yuk: modelin boyu ve tabandan yüksekliği · r: taban yarıçapı · (dx,dz): askere göre düşme yönü */
  function yatisAcisi(noktalar, olcek, yuk, r, dx, dz) {
    let en = PI;
    for (let i = 0; i < noktalar.length; i += 3) {
      const a = Math.atan2(noktalar[i + 1] * olcek + yuk, (noktalar[i] * dx + noktalar[i + 2] * dz) * olcek - r);
      if (a < en) en = a;
    }
    return en;
  }

  /* Sırası gelen hafifçe doğrulur, sonra kıpırdamaz */
  function siraGeldi(t) {
    const A = AYAR.sira, p = bos();
    if (t < 0) return p;
    if (t >= A.sure) return null;
    p.buk = -A.buk * D * Math.sin(PI * yum(t / A.sure));
    return p;
  }

  /* Beklerken: her askerin tohumu ayrı, bu yüzden hiçbiri ötekiyle aynı anda aynı şeyi yapmaz */
  const rast = (tohum, n) => { const x = Math.sin(n * 127.1 + tohum * 311.7) * 43758.5453; return x - Math.floor(x); };
  // Dura dura gezinen değer (-1…1): bir yerde bekler, sonra yenisine geçer. bosluk: ortaya dönme olasılığı
  function gezin(t, tohum, sure, bosluk) {
    const n = Math.floor(t / sure), u = t / sure - n;
    const v = m => rast(tohum, m) < bosluk ? 0 : rast(tohum + 7, m) * 2 - 1;
    return kar(v(n - 1), v(n), yum((u - rast(tohum + 3, n) * .5) / .3));
  }
  function beklerken(t, kisi, tohum, guc) {
    const K = AYAR.kisilik[kisi], p = bos(), f = tohum * 2.4;
    p.nefes = 0;
    if (!guc) return p;
    p.buk = K.sal * D * guc * (.7 * Math.sin(2 * PI * t / K.ritim + f) + .5 * gezin(t, tohum + 11, K.ritim * 1.7, .2));
    p.bukYan = K.yana * D * guc * gezin(t, tohum + 23, K.ritim * 1.3, .15);
    p.burul = K.bak * D * guc * gezin(t, tohum + 41, K.bakma, .4);
    p.nefes = K.nefes * guc * Math.sin(2 * PI * t / (K.ritim * .8) + f);
    return p;
  }

  /* Kayarak yürüme: noktalar [[x,z],…] üstünde kaç birim gidildi → konum ve bakış yönü; köşeler yuvarlanır */
  function yolKur(n) {
    const u = [0]; for (let i = 1; i < n.length; i++) u.push(u[i - 1] + Math.hypot(n[i][0] - n[i - 1][0], n[i][1] - n[i - 1][1]));
    const boy = u[u.length - 1];
    return { n, u, boy, sure: boy / AYAR.yurume.hiz + AYAR.yurume.kalkis };
  }
  function yolda(Y, s) {
    s = Math.max(0, Math.min(Y.boy, s)); let i = 1; while (i < Y.n.length - 1 && Y.u[i] < s) i++;
    const k = (s - Y.u[i - 1]) / (Y.u[i] - Y.u[i - 1]); return [kar(Y.n[i - 1][0], Y.n[i][0], k), kar(Y.n[i - 1][1], Y.n[i][1], k)];
  }
  function yuru(t, Y) {
    if (t >= Y.sure) return null;
    // yumuşak kalkış ve duruş: hız yamuk biçiminde
    const T = Y.sure, a = AYAR.yurume.kalkis, v = Y.boy / (T - a); t = Math.max(0, t);
    const s = t < a ? v * t * t / (2 * a) : t > T - a ? Y.boy - v * (T - t) * (T - t) / (2 * a) : v * (t - a / 2);
    return yolYeri(Y, s);
  }
  // Yolun s birim gidilmiş yeri (iskeletli askerin adımları da bundan planlanır)
  function yolYeri(Y, s) {
    s = Math.max(0, Math.min(Y.boy, s));
    const d = Math.min(AYAR.yurume.kose, s, Y.boy - s), p = yolda(Y, s - d), q = yolda(Y, s + d), b = yolda(Y, s + .3), c = yolda(Y, s - .3);
    return { x: (p[0] + q[0]) / 2, z: (p[1] + q[1]) / 2, yon: Math.atan2(b[0] - c[0], b[1] - c[1]), s };
  }

  kok.HAREKET = { AYAR, bos, yum, yavas, saldiri, vurusAni, saldiriSuresi, donma, darbe, kacin, olum, olumSuresi, yatisAcisi, siraGeldi, beklerken, gezin, yolKur, yolYeri, yuru };
})(typeof window !== 'undefined' ? window : globalThis);
