/* 3D savaş alanı: iskeletli askerler (R8 2. iş, 2026-12-28). Duruşlar ve hareketler kodla hesaplanır, dosyada animasyon yoktur: bütün sınıflar aynı hareketleri paylaşır.
   store'u, ağı ve sahneyi bilmez. Süreler hareket.js'teki AYAR'dan. Denemesi: node araclar/test/iskelet_test.js · görmek için: araclar/test/karakter-atolyesi.html

   const I = ISKELET(THREE)
     k = I.kalip(asker sahnesi, silah sahnesi, sınıf, tut?)   bir kez: gövde + eldekiler tek ağ olur (kişi başına tek çizim) · tut: { durus, sag, sol }, sınıfınki yerine (karakter ekranı)
     b = I.kur(k, malzeme, tohum)                          kişi başına: b.nesne (1 birim boyunda, ayakları y = 0'da, yüzü +z'ye)
     b.kare(t, { x, z, yaw, boy, sira, guc, kisi, saldiri: { t, Q, iska, kritik }, darbe: { t, d }, kacin: { t, yon }, olum: { t, d }, kalk: { t }, yuru: { t, Y, a }, don, azalt })
     b.devret(t, s): o anki duruş s saniyede yenisine erir · b.yer('sag' | 'sol' | 'uc', V): elin / silah ucunun dünyadaki yeri

   Eksen: x karakterin SOLU (+), y yukarı, z önü (+). Açılar derece: eğim (+ öne), burulma (+ sola), yatma (+ sağa).
   Eller hedefle tutulur: g = kabzanın yeri, d = silahın ucunun baktığı yön; kol kemikleri buna göre hesaplanır (iki kemikli ters kinematik). Ayaklar da öyle: yere basan ayak kaymaz. */
(function (kok) {
  'use strict';
  const H = kok.HAREKET, HA = H.AYAR, yum = H.yum, yavas = H.yavas, PI = Math.PI, D = PI / 180;
  const sik = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x), kar = (a, b, k) => a + (b - a) * k;
  const aci = a => { a %= 2 * PI; return a > PI ? a - 2 * PI : a < -PI ? a + 2 * PI : a; };

  /* ═════════ KİM NEYİ TUTAR ═════════  durus: aşağıdaki duruş takımı · parla: `isik` malzemesinin rengi · yakinda: dibindekine vururken sağ eline aldığı */
  const SINIF = {
    fighter:   { durus: 'tekel',   sag: 'kilic', sol: 'kalkan_yuvarlak' },
    paladin:   { durus: 'tekel',   sag: 'kilic_kutsal', sol: 'kalkan_uzun' },
    cleric:    { durus: 'tekel',   sag: 'topuz', sol: 'kalkan_yuvarlak', parla: '#ffdc7a' },
    barbarian: { durus: 'iki',     sag: 'balta' },
    rogue:     { durus: 'hancer',  sag: 'hancer', sol: 'hancer' },
    monk:      { durus: 'sopa',    sag: 'sopa' },
    ranger:    { durus: 'yay',     sol: 'yay', yakinda: 'hancer' },
    wizard:    { durus: 'asa',     sag: 'asa_kristal', parla: '#7fc4ff' },
    druid:     { durus: 'asa',     sag: 'asa_dal', parla: '#8fe36b' },
    warlock:   { durus: 'buyucu',  sol: 'kure', parla: '#b56bff' },
    sorcerer:  { durus: 'buyucu',  parla: '#ff8a3c' },
    bard:      { durus: 'lavta',   sol: 'lavta', yakinda: 'hancer', parla: '#ff8fc8' },
    ork:       { durus: 'iki',     sag: 'balta' },
    haydut:    { durus: 'yay',     sol: 'yay', yakinda: 'hancer' },
    goblin:    { durus: 'hancer',  sag: 'hancer', sol: 'hancer' },
    iskelet:   { durus: 'tekel',   sag: 'kilic', sol: 'kalkan_yuvarlak' }
  };
  /* Eldeki eşyanın ele göre dönüşü (derece) ve ölçeği. parmak: ön yüzü parmakların gösterdiği yöne bakar (yay, arbalet). avuc: sapı yoktur, avuçta durur (öbürlerini parmaklar sarar: kavra())
     yer: elin sapta durduğu yükseklik (yazılmazsa 0) · cift: iki elle tutulunca sol elin sağ ele uzaklığı · iki: iki elle tutunca (sag.kay = 1) sağ elin yeri; yazılmazsa sapın dibine kayabildiği kadar.
     Ölçüler araclar/silah_blender.py'deki saplardan: bir el yaklaşık .062 yer kaplar, başparmak .045 yukarıdadır; topuza ve siperliğe binmesin */
  const ESYA = {
    hancer: { olcek: 1.2, yer: -.012 }, kure: { ek: [-90, 0, 0], olcek: 1.2, avuc: 1 }, kitap: { ek: [-90, 0, 0], avuc: 1 }, yay: { parmak: true }, arbalet: { parmak: true }, lavta: { ek: [0, -70, 0] },   // el sapın altından sarar, teller öne bakar
   
    buyuk_kilic: { yer: -.010, cift: -.082, iki: -.010 }, balta: { cift: -.155, iki: -.060 }, sopa: { cift: -.24 }, asa_kristal: { cift: -.17 }, asa_dal: { cift: -.17 }, mizrak: { cift: -.2 },
    kilic: { yer: -.006, cift: -.062, iki: -.004 }, kilic_kutsal: { yer: -.022, cift: -.062, iki: -.012 }, topuz: { cift: -.105, iki: .098 }
  };

  /* ═════════ DURUŞLAR ═════════
     kal: kalçanın kayması · kalD, bel, bas: [eğim, burulma, yatma] (kalça ve baş modelin, bel kalçanın eksenine göre) · basDon: başın kendi ekseninde dönmesi
     L, R (ayak): [x, z, dışa açılma, kalkma, topuk (+) / burun (−) kaldırma, yana devrilme, dizin dışa açılması]
     sag, sol: { g, d, dis: elin sırtının baktığı yön (kalkanın ön yüzü), dirsek: dirseğin baktığı yön, kav: parmakların kapanması } ya da { cift: 1 } (silahı iki elle tutar)
     sag.kay: 0 kabzadan … 1 sapın dibinden tutar (uzun saplılar vururken) · sag.ger: 1 ise yayın kirişi ve ok sağ eldedir
     gU, dU: elinde uzun bir şey varsa g ve d yerine (yere düşerken altında kalmasın) */
  const BOS = { kal: [0, 0, 0], kalD: [0, 0, 0], bel: [0, 0, 0], bas: [0, 0, 0], basDon: 0, omuz: 0, L: [.074, .0, 8], R: [-.074, .0, -8],
    sag: { g: [-.185, .50, .05], d: [.1, -.1, 1], kav: .35 }, sol: { g: [.185, .50, .05], d: [-.1, -.1, 1], kav: .35 } };
  const P = (temel, d) => { const o = { ...temel, ...d }; for (const e of ['sag', 'sol']) if (d[e]) o[e] = d[e].cift ? { ...temel[e], ...d[e] } : { cift: 0, ...d[e] }; return o; };
  const DUR = {};
  // Tek el + kalkan: sol ayak ve kalkan önde, ağırlık arkadaki sağ bacakta
  DUR.tekel = P(BOS, { kal: [-.020, -.016, -.012], kalD: [2, -16, 3], bel: [2, 6, -4], bas: [5, 3, 0], L: [.088, .062, 16], R: [-.086, -.066, -34],
    sag: { g: [-.222, .503, .086], d: [-.744, -.109, .692], dirsek: [-.83, -.61, -.07] }, sol: { g: [.188, .602, .140], d: [-.145, .956, .159], dis: [.868, .104, .516], dirsek: [1.17, -.67, -.29] } });
  DUR.tekelH = P(DUR.tekel, { kal: [-.004, -.050, .0], kalD: [7, -26, 0], bel: [7, 8, 0], bas: [7, 2, 0], L: [.092, .120, 8], R: [-.104, -.104, -48],
    sag: { g: [-.204, .629, .129], d: [-.148, .808, .510], dirsek: [-.92, -.59, -.37] }, sol: { g: [.094, .674, .216], d: [-.086, .953, -.029], dis: [.402, .081, .870], dirsek: [.79, -.27, .06] } });
  // İki elli büyük silah: eller belin önünde, namlu sağ omza doğru yükselir (önden bakınca da boyu görünür)
  DUR.iki = P(BOS, { kal: [-.016, -.022, -.010], kalD: [3, -10, 3], bel: [5, -2, -4], bas: [4, 5, 0], L: [.096, .058, 18], R: [-.100, -.060, -32],
    sag: { g: [-.109, .534, .215], d: [-.691, .461, .539], kay: 1, dirsek: [-2.05, -.51, -.83] }, sol: { cift: 1, g: [-.04, .49, .17], d: [-.691, .461, .539], dirsek: [1.02, -.70, -.43] } });
  DUR.ikiH = P(DUR.iki, { kal: [-.010, -.056, -.006], kalD: [6, -24, 0], bel: [7, -8, 2], bas: [7, 4, 0], L: [.100, .116, 10], R: [-.116, -.100, -46],
    sag: { g: [-.130, .660, .215], d: [-.30, .90, .25], kay: 1, dirsek: [-1, -.3, -.3] }, sol: { cift: 1, g: [-.06, .56, .18], d: [-.36, .90, .22], dirsek: [.6, -.8, .2] } });
  // Asa: yere dayalı, sol el serbest
  DUR.asa = P(BOS, { kal: [-.020, -.012, -.004], kalD: [1, -8, 4], bel: [3, 2, -5], bas: [5, 6, -2], L: [.084, .046, 18], R: [-.076, -.034, -22],
    sag: { g: [-.217, .560, .153], d: [-.053, .944, .122], dirsek: [-.59, -.71, -.54] }, sol: { g: [.190, .505, .075], d: [-.35, .1, 1], kav: .45 } });
  DUR.asaH = P(DUR.asa, { kal: [0, -.040, 0], kalD: [5, -20, 0], bel: [5, 0, 0], bas: [6, 3, 0], L: [.086, .102, 10], R: [-.094, -.086, -44],
    sag: { g: [-.220, .630, .145], d: [.13, .90, .40], dirsek: [-.9, -.6, -.2] }, sol: { g: [.150, .660, .245], d: [-.5, .6, .1], kav: .15, dirsek: [.8, -.7, 0] } });
  // Çift hançer: alçak, tetikte
  DUR.hancer = P(BOS, { kal: [.012, -.034, .0], kalD: [6, 10, -2], bel: [8, -4, 3], bas: [5, -3, 0], L: [.090, -.046, 28], R: [-.086, .056, -14],
    sag: { g: [-.190, .545, .125], d: [.10, .45, .90], dirsek: [-.8, -.5, -.5] }, sol: { g: [.200, .535, .065], d: [-.05, .35, .93], dirsek: [.8, -.5, -.5] } });
  DUR.hancerH = P(DUR.hancer, { kal: [0, -.074, .0], kalD: [12, 16, 0], bel: [12, 4, 0], bas: [4, -2, 0], L: [.108, -.092, 42], R: [-.092, .108, -6],
    sag: { g: [-.121, .631, .249], d: [.184, .767, .672], dirsek: [-2.14, -.33, .38] }, sol: { g: [.190, .655, .135], d: [-.223, .795, .564], dirsek: [.84, -.04, -.14] } });
  // Yay: sol elde, ucu öne sarkık
  DUR.yay = P(BOS, { kal: [-.016, -.012, -.004], kalD: [1, -14, 3], bel: [2, 6, -3], bas: [4, 4, 0], L: [.084, .056, 16], R: [-.080, -.050, -32],
    sag: { g: [-.180, .505, .055], d: [.25, -.05, 1], kav: .45 }, sol: { g: [.200, .520, .120], d: [-.16, .34, .92], dirsek: [.8, -.5, -.5] } });
  DUR.yayH = P(DUR.yay, { kal: [0, -.036, 0], kalD: [4, -34, 0], bel: [4, 2, 0], bas: [5, 2, 0], L: [.080, .104, 4], R: [-.094, -.092, -58],
    sag: { g: [-.060, .610, .160], d: [.30, .2, 1], kav: .8, dirsek: [-1, -.3, -.3] }, sol: { g: [.119, .624, .223], d: [-.373, .684, .559], dirsek: [1.44, -.58, .16] } });
  // Büyücü (elleri boş ya da küreli)
  DUR.buyucu = P(BOS, { kal: [.018, -.012, -.004], kalD: [1, 8, -4], bel: [3, -2, 5], bas: [6, -4, 1], L: [.076, -.036, 22], R: [-.082, .046, -14],
    sag: { g: [-.180, .530, .110], d: [.45, .1, 1], kav: .4 }, sol: { g: [.170, .610, .190], d: [.85, .1, .45], dis: [0, -1, .15], kav: .5, dirsek: [.6, -.7, -.5] } });
  DUR.buyucuH = P(DUR.buyucu, { kal: [0, -.040, 0], kalD: [5, 18, 0], bel: [5, 0, 0], bas: [6, -2, 0], L: [.094, -.086, 42], R: [-.088, .100, -8],
    sag: { g: [-.130, .690, .235], d: [.65, .7, -.1], kav: .1, dirsek: [-1, -.6, 0] }, sol: { g: [.180, .680, .215], d: [.85, .1, .45], dis: [0, -1, .1], kav: .5, dirsek: [.8, -.7, -.2] } });
  // Sopa: iki elle, gövdenin önünde çapraz
  DUR.sopa = P(BOS, { kal: [-.016, -.014, 0], kalD: [2, -12, 3], bel: [3, 4, -4], bas: [4, 5, 0], L: [.082, .050, 14], R: [-.078, -.044, -30],
    sag: { g: [-.226, .555, .154], d: [-.057, .973, .162], dirsek: [-.54, -.48, -.56] }, sol: { g: [.175, .510, .080], d: [-.25, .1, 1], kav: .6 } });
  DUR.sopaH = P(DUR.sopa, { kal: [0, -.064, 0], kalD: [6, -30, 0], bel: [5, 6, 0], bas: [6, 2, 0], L: [.088, .124, 6], R: [-.110, -.108, -56],
    sag: { g: [-.159, .673, .243], d: [-.633, .842, .328], dirsek: [-1.25, -.40, -.27] }, sol: { cift: 1, g: [-.02, .49, .17], d: [-.633, .842, .328], dirsek: [1.05, -.59, -.21] } });
  // Yumruk
  DUR.yumruk = P(BOS, { kal: [-.012, -.016, 0], kalD: [2, -14, 3], bel: [2, 5, -3], bas: [4, 4, 0], L: [.080, .052, 14], R: [-.078, -.046, -30],
    sag: { g: [-.165, .520, .100], d: [.35, 0, 1], kav: .75 }, sol: { g: [.165, .530, .120], d: [-.35, 0, 1], kav: .75 } });
  DUR.yumrukH = P(DUR.yumruk, { kal: [0, -.060, 0], kalD: [6, -32, 0], bel: [7, 8, 0], bas: [7, 2, 0], L: [.086, .118, 6], R: [-.104, -.104, -54],
    sag: { g: [-.080, .690, .150], d: [.55, .8, -.1], kav: 1, dirsek: [-.6, -1, 0] }, sol: { g: [.085, .735, .265], d: [-.4, .9, -.1], kav: 1, dirsek: [.5, -1, 0] } });
  DUR.silahsiz = P(BOS, { kal: [-.018, -.012, 0], kalD: [1, -8, 3], bel: [2, 3, -3], bas: [4, 4, 0], L: [.080, .040, 14], R: [-.076, -.034, -24] });
  DUR.silahsizH = DUR.yumrukH;
  // Lavta: sol el sapta, sağ el tellerde
  DUR.lavta = P(BOS, { kal: [-.016, -.012, 0], kalD: [1, -10, 3], bel: [1, 4, -3], bas: [6, 14, 2], L: [.084, .050, 18], R: [-.078, -.040, -26],
    sag: { g: [-.070, .555, .205], d: [.75, .6, .1], kav: .5, dirsek: [-1, -.3, -.2] }, sol: { g: [.185, .665, .205], d: [.88, .46, .06], dis: [.41, -.87, .28], dirsek: [.8, -.8, 0] } });
  DUR.lavtaH = P(DUR.lavta, { kal: [0, -.030, 0], kalD: [2, -20, 0], bel: [0, 6, 0], bas: [4, 6, 0], L: [.090, .094, 12], R: [-.092, -.078, -44] });

  /* ═════════ SALDIRILAR ═════════
     [an, duruş]: an 0–1 geri çekilme, 1–2 gergin bekleme, 2–3 atılma, 3–4 vuruşta donma, 4–5 geri dönüş (süreleri hareket.js'teki AYAR.saldiri'dan).
     Yakında vuruş 3'te, mermide 2'de olur. Baştaki duruş 0–1 arasında, sondaki 4–5 arasında erir. gizle: o hareket boyunca elindeki görünmez (fırlatılan şeyi sahne çizer) */
  const V_ = (temel, l) => { let o = temel; return l.map(([an, d]) => [an, (o = P(o, d))]); };
  const SAL = {
    // Sağ omzun üstünden sola inen kılıç: ağırlık arkaya, sonra ön ayakla ileri
    capraz: V_(DUR.tekelH, [
      [1, { kal: [-.030, -.048, -.050], kalD: [-3, -38, 3], bel: [-7, -26, 5], bas: [5, 6, 0], sag: { g: [-.190, .950, -.110], d: [.10, .30, -.95], dirsek: [-1, .15, 0] }, sol: { g: [.120, .690, .205], d: [-.1, 1, 0], dis: [.30, .05, 1], dirsek: [.8, -.7, 0] } }],
      [2, { kal: [-.032, -.052, -.058], kalD: [-4, -42, 3], bel: [-8, -30, 6], L: [.090, .130, 6, .018], sag: { g: [-.180, .955, -.135], d: [.12, .18, -.98], dirsek: [-1, .15, 0] } }],
      [2.55, { kal: [-.004, -.054, .040], kalD: [4, -8, 0], bel: [4, 0, 0], L: [.082, .200, 4, .030], sag: { g: [-.200, .900, .195], d: [-.52, .72, .46], dirsek: [-1, .1, 0] } }],
      [3, { kal: [.014, -.074, .090], kalD: [9, 12, -2], bel: [15, 24, -4], bas: [8, 0, 0], L: [.076, .240, 2], sag: { g: [-.010, .660, .440], d: [.06, -.02, 1], dirsek: [-.8, -.6, -.2] }, sol: { g: [.235, .610, .110], d: [0, 1, .1], dis: [.85, .05, .5], dirsek: [.8, -.6, -.4] } }],
      [4, { kal: [.015, -.076, .092], bel: [15, 26, -4], sag: { g: [-.005, .650, .440], d: [.09, -.06, 1], dirsek: [-.8, -.6, -.2] } }],
      [4.22, { kal: [.016, -.078, .086], kalD: [9, 18, -2], bel: [15, 32, -4], sag: { g: [.150, .500, .330], d: [.66, -.44, .60], dirsek: [-.4, -.6, .5] } }],
      [4.45, { kal: [.006, -.066, .066], kalD: [8, 6, 0], bel: [12, 22, -2], sag: { g: [.080, .490, .300], d: [.62, -.42, .66], dirsek: [-.6, -.6, .3] } }]]),
    // Çaprazın tersi: sol omuzdan sağa, elin tersiyle. Çaprazla sırayla gelir (bir sağdan sola, bir soldan sağa)
    ters: V_(DUR.tekelH, [
      [1, { kal: [-.010, -.056, -.034], kalD: [5, -2, -2], bel: [4, 30, -3], bas: [5, -6, 0], sag: { g: [.060, .800, .235], d: [.72, .50, -.48], dirsek: [-.8, -.2, .6] }, sol: { g: [.215, .640, .075], d: [0, 1, .1], dis: [.95, .05, .2], dirsek: [.8, -.6, -.4] } }],
      [2, { kal: [-.012, -.060, -.042], bel: [4, 35, -3], L: [.090, .130, 6, .018], sag: { g: [.075, .805, .215], d: [.72, .42, -.55], dirsek: [-.8, -.2, .6] } }],
      [2.55, { kal: [.0, -.062, .040], kalD: [7, -10, 0], bel: [8, 12, 0], L: [.082, .200, 4, .030], sag: { g: [.060, .800, .375], d: [.80, .30, .52], dirsek: [-1, 0, .3] } }],
      [3, { kal: [.008, -.074, .088], kalD: [9, -22, 2], bel: [13, -8, 3], bas: [8, 4, 0], L: [.076, .240, 2], sag: { g: [-.030, .690, .450], d: [.02, .02, 1], dirsek: [-1, -.4, -.1] } }],
      [4, { kal: [.008, -.076, .090], bel: [13, -10, 3], sag: { g: [-.036, .684, .450], d: [-.02, -.01, 1], dirsek: [-1, -.4, -.1] } }],
      [4.22, { kal: [.004, -.078, .082], kalD: [9, -30, 2], bel: [13, -20, 3], sag: { g: [-.180, .600, .340], d: [-.68, -.22, .66], dirsek: [-1, -.5, -.4] }, sol: { g: [.200, .655, .110], d: [0, 1, .05], dis: [.80, .05, .55], dirsek: [.8, -.6, -.4] } }],
      [4.45, { kal: [.002, -.066, .060], kalD: [8, -28, 0], bel: [11, -14, 2], sag: { g: [-.190, .580, .290], d: [-.50, -.05, .80], dirsek: [-1, -.5, -.3] } }]]),
    // Ağır, tepeden inen vuruş: arka ayak öne geçer
    tepeden: V_(DUR.tekelH, [
      [1, { kal: [-.020, -.036, -.066], kalD: [-10, -26, 2], bel: [-15, -14, 4], bas: [2, 4, 0], sag: { g: [-.115, 1.010, -.090], d: [.10, -.12, -.99], dirsek: [-.8, 1, .3] }, sol: { g: [.130, .760, .215], d: [-.1, 1, .05], dis: [.25, .2, 1], dirsek: [.9, -.6, 0] } }],
      [2, { kal: [-.018, -.034, -.074], kalD: [-12, -28, 2], bel: [-18, -16, 4], sag: { g: [-.110, 1.015, -.110], d: [.08, -.25, -.96], dirsek: [-.8, 1, .3] } }],
      [2.5, { kal: [.0, -.040, .020], kalD: [2, 0, 0], bel: [2, 0, 0], R: [-.070, .080, -14, .050, 10], sag: { g: [-.085, 1.080, .160], d: [-.03, .88, .47], dirsek: [-.9, .6, .4] } }],
      [3, { kal: [-.006, -.105, .115], kalD: [18, 18, 0], bel: [24, 12, 0], bas: [14, 0, 0], L: [.090, .090, 26], R: [-.078, .262, -4], sag: { g: [-.020, .570, .430], d: [.03, -.10, 1], dirsek: [-.8, -.3, -.2] }, sol: { g: [.260, .610, .060], d: [0, 1, .2], dis: [.95, .1, .3], dirsek: [.7, -.4, -.7] } }],
      [4, { kal: [-.006, -.110, .116], bel: [25, 12, 0], sag: { g: [-.018, .555, .430], d: [.04, -.16, .98], dirsek: [-.8, -.3, -.2] } }],
      [4.25, { kal: [-.006, -.106, .108], bel: [26, 16, 0], sag: { g: [.030, .430, .350], d: [.22, -.52, .82], dirsek: [-.8, -.3, 0] } }],
      [4.5, { kal: [-.006, -.085, .080], kalD: [12, 4, 0], bel: [16, 8, 0], sag: { g: [.000, .470, .310], d: [.16, -.46, .87], dirsek: [-.8, -.3, 0] } }]]),
    // İki elle, omzun arkasından öne ve aşağı
    savur: V_(DUR.ikiH, [
      [1, { kal: [-.034, -.050, -.060], kalD: [-6, -42, 4], bel: [-10, -28, 6], bas: [4, 8, 0], sag: { g: [-.150, .935, -.060], d: [-.22, .32, -.92], kay: 1, dirsek: [-1, .3, 0] }, sol: { cift: 1, g: [-.09, .9, .1], d: [-.22, .32, -.92], dirsek: [.5, .1, 1] } }],
      [2, { kal: [-.036, -.052, -.068], kalD: [-7, -46, 4], bel: [-12, -32, 6], L: [.100, .124, 8, .014], sag: { g: [-.140, .945, -.085], d: [-.20, .16, -.97], kay: 1, dirsek: [-1, .3, 0] } }],
      [2.5, { kal: [-.006, -.050, .030], kalD: [2, -8, 0], bel: [2, -2, 0], L: [.092, .190, 6, .034], sag: { g: [-.085, 1.000, .225], d: [-.16, .90, .40], kay: 1, dirsek: [-1, .4, .2] }, sol: { cift: 1, g: [-.06, .85, .16], d: [-.16, .90, .40], dirsek: [.8, -.1, .7] } }],
      [2.75, { kal: [.004, -.074, .068], kalD: [9, 4, 0], bel: [12, 9, 0], bas: [8, 0, 0], sag: { g: [-.040, .800, .440], d: [-.06, .42, .90], kay: 1, dirsek: [-1, 0, .1] }, sol: { cift: 1, g: [-.03, .73, .30], d: [-.06, .42, .90], dirsek: [1, -.2, .3] } }],
      [3, { kal: [.012, -.100, .100], kalD: [16, 14, 0], bel: [22, 18, -2], bas: [12, 0, 0], L: [.086, .246, 4], sag: { g: [.000, .550, .500], d: [.04, -.10, 1], kay: 1, dirsek: [-1, -.3, 0] }, sol: { cift: 1, g: [.04, .58, .38], d: [.05, -.12, 1], dirsek: [1, -.3, 0] } }],
      [4, { kal: [.012, -.106, .102], bel: [23, 19, -2], sag: { g: [.002, .535, .500], d: [.05, -.16, .98], kay: 1, dirsek: [-1, -.3, 0] } }],
      [4.25, { kal: [.014, -.108, .094], kalD: [16, 22, 0], bel: [24, 26, -2], sag: { g: [.098, .444, .427], d: [.44, -.46, .77], kay: 1, dirsek: [-.8, -.3, .3] } }],
      [4.5, { kal: [.004, -.084, .066], kalD: [12, 6, 0], bel: [16, 14, 0], sag: { g: [.010, .470, .385], d: [.22, -.40, .89], kay: 1, dirsek: [-.8, -.3, .2] } }]]),
    // Asanın başıyla iki elle vuruş
    asaVur: V_(DUR.asaH, [
      [1, { kal: [-.024, -.040, -.048], kalD: [-4, -36, 2], bel: [-7, -22, 4], bas: [5, 5, 0], sag: { g: [-.165, .840, .000], d: [-.12, .62, -.78], kay: .8, dirsek: [-1, .1, 0] }, sol: { cift: 1, g: [-.1, .75, .1], d: [-.12, .62, -.78], dirsek: [.5, -.2, 1] } }],
      [2, { kal: [-.026, -.042, -.054], bel: [-8, -25, 4], L: [.086, .110, 8, .014], sag: { g: [-.160, .845, -.020], d: [-.10, .50, -.86], kay: .9, dirsek: [-1, .1, 0] } }],
      [2.5, { kal: [-.004, -.046, .030], kalD: [2, -8, 0], bel: [2, 0, 0], L: [.082, .180, 6, .028], sag: { g: [-.115, .900, .250], d: [-.08, .90, .43], kay: 1, dirsek: [-1, .1, 0] } }],
      [3, { kal: [.010, -.070, .084], kalD: [9, 10, 0], bel: [15, 18, -2], bas: [8, 0, 0], L: [.078, .220, 4], sag: { g: [-.030, .630, .460], d: [.04, .10, .99], kay: 1, dirsek: [-1, -.4, 0] }, sol: { cift: 1, g: [0, .6, .3], d: [.04, .10, .99], dirsek: [1, -.5, 0] } }],
      [4, { bel: [16, 19, -2], sag: { g: [-.028, .620, .462], d: [.05, .05, 1], kay: 1, dirsek: [-1, -.4, 0] } }],
      [4.3, { kal: [.006, -.064, .070], bel: [14, 20, -2], sag: { g: [-.030, .560, .420], d: [.22, -.08, .97], kay: .9, dirsek: [-1, -.4, 0] } }],
      [4.55, { kal: [.002, -.052, .034], kalD: [6, -6, 0], bel: [9, 8, 0], sag: { g: [-.165, .600, .290], d: [.16, .40, .90], kay: .3, dirsek: [-1, -.5, 0] }, sol: { g: [.060, .600, .300], d: [-.5, .4, .5], kav: .4, dirsek: [.8, -.7, 0] } }]]),
    // Çift hançer: sağ saplar, sol ardından keser
    ciftSapla: V_(DUR.hancerH, [
      [1, { kal: [-.010, -.080, -.040], kalD: [8, -14, 0], bel: [8, -30, 0], bas: [5, 3, 0], sag: { g: [-.200, .630, -.070], d: [.05, .06, 1], dirsek: [-.5, 0, -1] }, sol: { g: [.095, .690, .250], d: [-.50, .20, .85], dirsek: [1, -.4, 0] } }],
      [2, { kal: [-.010, -.084, -.048], bel: [8, -34, 0], R: [-.086, .120, -4, .014], sag: { g: [-.200, .630, -.090], d: [.05, .06, 1], dirsek: [-.5, 0, -1] } }],
      [3, { kal: [.0, -.094, .110], kalD: [16, 26, 0], bel: [16, 26, 0], bas: [6, 0, 0], R: [-.074, .262, 0], sag: { g: [-.020, .680, .530], d: [.02, .03, 1], dirsek: [-.8, -.6, 0] }, sol: { g: [.245, .540, .010], d: [-.10, .15, 1], dirsek: [.5, -.3, -1] } }],
      [4, { sag: { g: [-.018, .680, .532], d: [.02, .02, 1], dirsek: [-.8, -.6, 0] } }],
      [4.24, { kal: [.004, -.092, .108], kalD: [14, 0, 0], bel: [14, -18, 0], sag: { g: [-.190, .620, .150], d: [.10, .10, 1], dirsek: [-.7, -.3, -.8] }, sol: { g: [-.030, .700, .480], d: [-.62, .05, .78], dirsek: [1, -.7, 0] } }],
      [4.42, { kal: [.002, -.086, .090], bel: [12, -20, 0], sol: { g: [-.110, .620, .380], d: [-.90, -.10, .42], dirsek: [1, -.6, .1] } }]]),
    // Sopa: alt ucu çekip üst ucu öne kırbaç gibi indirir
    sopaVur: V_(DUR.sopaH, [
      [1, { kal: [-.022, -.060, -.044], kalD: [2, -44, 2], bel: [0, -22, 4], sag: { g: [-.190, .810, .010], d: [-.20, .70, -.68], kay: .7, dirsek: [-1, 0, -.2] }, sol: { cift: 1, g: [-.08, .64, .16], d: [-.2, .7, -.68], dirsek: [.6, -.6, .6] } }],
      [2, { kal: [-.024, -.062, -.050], bel: [0, -26, 4], L: [.088, .132, 6, .014], sag: { g: [-.190, .815, -.010], d: [-.20, .60, -.77], kay: .9, dirsek: [-1, 0, -.2] } }],
      [2.5, { kal: [0, -.062, .034], kalD: [6, -12, 0], bel: [6, 2, 0], L: [.084, .200, 4, .028], sag: { g: [-.130, .850, .280], d: [-.12, .88, .46], kay: 1, dirsek: [-1, 0, 0] } }],
      [3, { kal: [.010, -.086, .094], kalD: [10, 8, 0], bel: [14, 22, -2], bas: [7, 0, 0], L: [.080, .244, 2], sag: { g: [-.040, .620, .490], d: [.02, .08, 1], kay: 1, dirsek: [-1, -.4, 0] }, sol: { cift: 1, g: [.05, .6, .25], d: [.02, .08, 1], dirsek: [1, -.4, -.3] } }],
      [4, { bel: [15, 23, -2], sag: { g: [-.038, .612, .492], d: [.03, .04, 1], kay: 1, dirsek: [-1, -.4, 0] } }],
      [4.28, { kal: [.008, -.080, .080], bel: [13, 28, -2], sag: { g: [.000, .560, .450], d: [.34, -.10, .93], kay: 1, dirsek: [-1, -.4, .2] } }],
      [4.52, { kal: [.002, -.068, .040], kalD: [6, -14, 0], bel: [8, 12, 0], sag: { g: [-.180, .600, .260], d: [.26, .22, .94], kay: .3, dirsek: [-1, -.3, 0] }, sol: { g: [.080, .600, .280], d: [-.4, .5, .6], kav: .5, dirsek: [.9, -.6, 0] } }]]),
    // Ön ayakla iterek tekme (silah iki elde kalır)
    tekme: V_(DUR.sopaH, [
      [1, { kal: [.052, -.036, -.030], kalD: [2, -16, -4], bel: [12, 2, 4], bas: [6, 4, 0], L: [.066, .050, 24], R: [-.050, .130, -6, .260, 30], sag: { g: [-.073, .649, .148], d: [-.633, .842, .328], dirsek: [-1.25, -.40, -.27] } }],
      [2, { kal: [.056, -.034, -.034], kalD: [-2, -12, -5], bel: [15, 0, 5], R: [-.046, .150, -4, .300, 24], sag: { g: [-.082, .650, .155], d: [-.633, .842, .328], dirsek: [-1.25, -.40, -.27] } }],
      [3, { kal: [.052, -.014, .080], kalD: [-30, 16, -8], bel: [-4, -12, 8], bas: [6, 0, 0], L: [.066, .050, 34, 0, 12], R: [.000, .560, 0, .480, -72], sag: { g: [-.074, .617, .050], d: [-.633, .842, .328], dirsek: [-1.25, -.40, -.27] } }],
      [4, { kal: [.052, -.014, .084], R: [.000, .566, 0, .484, -74], sag: { g: [-.095, .623, .045], d: [-.633, .842, .328], dirsek: [-1.25, -.40, -.27] } }],
      [4.2, { kal: [.048, -.034, .020], kalD: [-10, 0, -4], bel: [8, 0, 3], L: [.066, .050, 28], R: [-.050, .230, -6, .300, 10], sag: { g: [-.062, .644, .121], d: [-.633, .842, .328], dirsek: [-1.25, -.40, -.27] } }],
      [4.48, { kal: [.010, -.056, .010], kalD: [4, -16, 0], bel: [7, 4, 0], L: [.080, .080, 14], R: [-.090, .020, -30, .050, 14], sag: { g: [-.088, .628, .108], d: [-.633, .842, .328], dirsek: [-1.25, -.40, -.27] } }]]),
    // Yumruk: kalçadan dönen sağ düz
    yumruk: V_(DUR.yumrukH, [
      [1, { kal: [-.016, -.064, -.030], kalD: [4, -44, 0], bel: [5, -20, 0], sag: { g: [-.150, .680, .010], d: [.4, .9, 0], kav: 1, dirsek: [-.7, -.6, -.7] }, sol: { g: [.050, .730, .290], d: [-.4, .9, 0], kav: 1, dirsek: [.6, -1, 0] } }],
      [2, { kal: [-.018, -.066, -.036], bel: [5, -24, 0], L: [.086, .126, 6, .012] }],
      [3, { kal: [.004, -.074, .088], kalD: [10, 24, 0], bel: [12, 28, 0], bas: [7, 0, 0], L: [.082, .220, 2], sag: { g: [.000, .715, .540], d: [1, .25, 0], kav: 1, dirsek: [-1, -.5, 0] }, sol: { g: [.120, .690, .180], d: [-.4, .9, 0], kav: 1, dirsek: [.7, -.9, -.3] } }],
      [4, { sag: { g: [.000, .713, .544], d: [1, .2, 0], kav: 1, dirsek: [-1, -.5, 0] } }],
      [4.3, { kal: [0, -.068, .060], kalD: [8, -8, 0], bel: [9, 4, 0], sag: { g: [-.070, .690, .260], d: [.7, .7, 0], kav: 1, dirsek: [-.8, -.8, 0] } }]]),
    // Yay: yan dön, kaldır, çeneye kadar ger, bırak
    yayCek: V_(DUR.yayH, [
      [.30, { kal: [0, -.032, .0], kalD: [2, -46, 0], bel: [2, -4, 0], bas: [4, 0, 0], sag: { g: [.045, .690, .270], d: [.35, .9, .1], kav: .9, ger: 1, dirsek: [-1, 0, 0] }, sol: { g: [.105, .710, .330], d: [-.26, .92, .30], dis: [.95, .15, .2], dirsek: [.5, -1, 0] } }],
      [.55, { kal: [0, -.030, .0], kalD: [0, -58, 0], bel: [-1, -10, 0], bas: [2, -2, 0], sag: { g: [.060, .780, .250], d: [.35, .9, .1], kav: .9, ger: 1, dirsek: [-1, .2, 0] }, sol: { g: [.090, .800, .360], d: [-.10, 1, .02], dis: [1, .1, .05], dirsek: [.4, -1, 0] } }],
      [1, { kal: [-.004, -.032, -.014], kalD: [-2, -64, 0], bel: [-3, -16, 2], bas: [1, -4, 4], sag: { g: [-.030, .815, .040], d: [.35, .9, .1], kav: .9, ger: 1, dirsek: [-.8, .25, -1] }, sol: { g: [.085, .815, .390], d: [-.10, 1, .02], dis: [1, .1, .05], dirsek: [.4, -1, 0] } }],
      [2, { kal: [-.006, -.032, -.018], bel: [-4, -18, 2], sag: { g: [-.036, .818, .015], d: [.35, .9, .1], kav: .9, ger: 1, dirsek: [-.8, .25, -1] } }],
      [3, { kal: [-.010, -.032, -.028], bel: [-6, -22, 2], sag: { g: [-.150, .820, -.080], d: [.5, .8, .1], kav: .2, dirsek: [-.9, .1, -.8] }, sol: { g: [.095, .800, .395], d: [-.14, .97, .20], dis: [1, .1, .05], dirsek: [.4, -1, 0] } }],
      [4.25, { sag: { g: [-.160, .800, -.080], d: [.5, .8, .1], kav: .2, dirsek: [-.9, .1, -.8] }, sol: { g: [.095, .795, .390], d: [-.14, .96, .24], dis: [1, .1, .05], dirsek: [.4, -1, 0] } }]]),
    // Fırlatma: sağ el omzun üstünden geçer, sol kol hedefi gösterir
    firlat: V_(DUR.tekelH, [
      [1, { kal: [-.030, -.040, -.060], kalD: [-6, -44, 4], bel: [-12, -26, 6], bas: [3, 8, 0], sag: { g: [-.200, .930, -.150], d: [.06, .18, 1], kav: 1, dirsek: [-1, .3, 0] }, sol: { g: [.140, .740, .270], d: [-.1, 1, 0], dis: [.4, .1, 1], dirsek: [.9, -.6, 0] } }],
      [1.5, { kal: [-.030, -.042, -.066], bel: [-14, -30, 6], L: [.090, .140, 6, .016], sag: { g: [-.195, .935, -.175], d: [.06, .20, 1], kav: 1, dirsek: [-1, .3, 0] } }],
      [2, { kal: [-.006, -.046, .010], kalD: [2, -16, 0], bel: [-2, -4, 0], L: [.084, .195, 5, .026], sag: { g: [-.170, .985, .100], d: [.02, .10, 1], kav: 1, dirsek: [-1, .4, .1] } }],
      [3, { kal: [.014, -.074, .092], kalD: [11, 16, 0], bel: [17, 26, -3], bas: [7, 0, 0], L: [.078, .238, 3], sag: { g: [.010, .770, .460], d: [.05, -.35, .94], kav: .2, dirsek: [-.9, -.2, 0] }, sol: { g: [.235, .620, .070], d: [0, 1, .1], dis: [.9, .05, .35], dirsek: [.8, -.6, -.4] } }],
      [4.22, { kal: [.014, -.080, .088], bel: [20, 32, -3], sag: { g: [.120, .480, .320], d: [.4, -.7, .6], kav: .3, dirsek: [-.6, -.4, .4] } }],
      [4.5, { kal: [.006, -.064, .060], kalD: [8, 4, 0], bel: [13, 18, -1], sag: { g: [.030, .500, .280], d: [.3, -.5, .8], kav: .6, dirsek: [-.7, -.5, 0] } }]]),
    // Asa büyüsü: asayı kaldırır, güç toplar, ucunu hedefe uzatır
    asaBuyu: V_(DUR.asaH, [
      [1, { kal: [-.016, -.026, -.044], kalD: [-5, -26, 2], bel: [-9, -10, 2], bas: [2, 4, 0], sag: { g: [-.230, .790, .090], d: [.06, .98, -.16], dirsek: [-1, -.2, 0] }, sol: { g: [.060, .790, .240], d: [-.5, .8, .1], kav: .1, dirsek: [1, -.4, 0] } }],
      [1.6, { kal: [-.018, -.022, -.052], kalD: [-7, -28, 2], bel: [-12, -12, 2], bas: [0, 4, 0], sag: { g: [-.225, .840, .075], d: [.08, .94, -.32], dirsek: [-1, 0, 0] }, sol: { g: [.030, .830, .230], d: [-.5, .8, .1], kav: 0, dirsek: [1, -.2, 0] } }],
      [2.3, { kal: [.006, -.060, .066], kalD: [6, 0, 0], bel: [12, 10, 0], bas: [6, 0, 0], L: [.080, .176, 6], sag: { g: [-.180, .670, .370], d: [.17, .30, .94], dirsek: [-1, -.4, 0] }, sol: { g: [.120, .740, .400], d: [-.95, .15, .1], dis: [.1, .1, -1], kav: 0, dirsek: [.9, -.6, 0] } }],
      [4, { kal: [.004, -.056, .056], bel: [10, 9, 0], sag: { g: [-.182, .675, .362], d: [.17, .34, .93], dirsek: [-1, -.4, 0] } }],
      [4.35, { kal: [.002, -.050, .040], bel: [8, 6, 0], sag: { g: [-.190, .660, .310], d: [.15, .46, .87], dirsek: [-1, -.4, 0] }, sol: { g: [.140, .690, .330], d: [-.8, .5, .1], dis: [.1, .3, -1], kav: .1, dirsek: [.9, -.6, 0] } }]]),
    // Eller boş: güç belin yanında toplanır, iki avuçla itilir
    itme: V_(DUR.buyucuH, [
      [1, { kal: [-.026, -.050, -.040], kalD: [2, -18, 2], bel: [2, -30, 4], bas: [5, 6, 0], sag: { g: [-.165, .600, .040], d: [.2, .9, .3], kav: .15, dirsek: [-.7, -.2, -1] }, sol: { g: [-.030, .660, .130], d: [-.9, .3, .3], kav: .15, dirsek: [.9, -.4, .4] } }],
      [1.7, { kal: [-.030, -.056, -.050], bel: [3, -36, 4], sag: { g: [-.165, .600, .020], d: [.2, .9, .3], kav: .3, dirsek: [-.7, -.2, -1] }, sol: { g: [-.050, .655, .110], d: [-.9, .3, .3], kav: .3, dirsek: [.9, -.4, .4] } }],
      [2.3, { kal: [.0, -.066, .080], kalD: [8, 12, 0], bel: [14, 6, 0], bas: [6, 0, 0], R: [-.084, .190, -4], sag: { g: [-.070, .735, .470], d: [.95, .2, .1], dis: [-.1, .1, -1], kav: 0, dirsek: [-1, -.4, 0] }, sol: { g: [.080, .730, .460], d: [-.95, .2, .1], dis: [.1, .1, -1], kav: 0, dirsek: [1, -.4, 0] } }],
      [4, { kal: [.0, -.062, .070], bel: [12, 6, 0] }],
      [4.35, { kal: [.0, -.054, .050], kalD: [6, 12, 0], bel: [9, 3, 0], sag: { g: [-.110, .690, .380], d: [.8, .5, .1], dis: [-.1, .4, -1], kav: .1, dirsek: [-1, -.5, 0] }, sol: { g: [.120, .690, .370], d: [-.8, .5, .1], dis: [.1, .4, -1], kav: .1, dirsek: [1, -.5, 0] } }]]),
    // Bir elinde eşya (küre, kalkan): öbür avuçla iter
    tekItme: V_(DUR.buyucuH, [
      [1, { kal: [-.026, -.046, -.044], kalD: [0, -24, 2], bel: [-2, -28, 4], bas: [4, 6, 0], sag: { g: [-.175, .690, -.010], d: [.3, .9, 0], kav: .2, dirsek: [-.8, -.2, -1] }, sol: { g: [.120, .760, .255], d: [.85, .1, .45], dis: [0, -1, .1], kav: .5, dirsek: [.9, -.6, 0] } }],
      [1.7, { kal: [-.030, -.050, -.052], bel: [-3, -34, 4], sag: { g: [-.180, .700, -.040], d: [.3, .9, 0], kav: .4, dirsek: [-.8, -.2, -1] }, sol: { g: [.110, .790, .260], d: [.85, .1, .45], dis: [0, -1, .1], kav: .5, dirsek: [.9, -.5, 0] } }],
      [2.3, { kal: [.0, -.066, .080], kalD: [8, 20, 0], bel: [13, 20, 0], bas: [6, 0, 0], R: [-.084, .190, -4], sag: { g: [-.030, .740, .510], d: [.95, .2, .1], dis: [-.1, .1, -1], kav: 0, dirsek: [-1, -.4, 0] }, sol: { g: [.210, .660, .130], d: [.85, .1, .45], dis: [0, -1, .1], kav: .5, dirsek: [.8, -.6, -.5] } }],
      [4, { kal: [.0, -.062, .070], bel: [11, 19, 0] }],
      [4.35, { kal: [.0, -.054, .046], bel: [8, 10, 0], sag: { g: [-.080, .700, .380], d: [.8, .5, .1], dis: [-.1, .4, -1], kav: .1, dirsek: [-1, -.5, 0] } }]]),
    // Uzun silahı sağda dik tutar, sol avuçla iter
    solItme: V_(DUR.sopaH, [
      [1, { kal: [-.024, -.050, -.044], kalD: [0, -2, 2], bel: [-3, 24, 3], bas: [4, -4, 0], sag: { g: [-.235, .640, .110], d: [.05, .99, .12], dirsek: [-1, -.5, -.3] }, sol: { g: [.180, .660, -.020], d: [-.3, .9, 0], kav: .2, dirsek: [.8, -.2, -1] } }],
      [1.7, { kal: [-.028, -.054, -.052], bel: [-4, 30, 3], sag: { g: [-.235, .645, .110], d: [.05, .99, .08], dirsek: [-1, -.5, -.3] }, sol: { g: [.185, .670, -.050], d: [-.3, .9, 0], kav: .4, dirsek: [.8, -.2, -1] } }],
      [2.3, { kal: [.0, -.068, .080], kalD: [8, -20, 0], bel: [13, -18, 0], bas: [6, 0, 0], L: [.084, .205, 4], sag: { g: [-.245, .565, .085], d: [.03, .98, .20], dirsek: [-.6, -1, -.4] }, sol: { g: [.030, .740, .510], d: [-.95, .2, .1], dis: [.1, .1, -1], kav: 0, dirsek: [1, -.4, 0] } }],
      [4, { kal: [.0, -.064, .070], bel: [11, -17, 0] }],
      [4.35, { kal: [.0, -.058, .046], bel: [8, -8, 0], sag: { g: [-.230, .620, .090], d: [.05, .97, .22], dirsek: [-1, -.5, -.4] }, sol: { g: [.080, .700, .380], d: [-.8, .5, .1], dis: [.1, .4, -1], kav: .1, dirsek: [1, -.5, 0] } }]]),
    // Kutsal büyü (topuz ve kalkanla): silahı göğe kaldırır, hedefe indirir
    kutsal: V_(DUR.tekelH, [
      [1, { kal: [-.010, -.020, -.030], kalD: [-6, -20, 0], bel: [-12, -8, 0], bas: [-8, 2, 0], sag: { g: [-.150, 1.030, .080], d: [.05, 1, .02], dirsek: [-1, .2, .2] }, sol: { g: [.190, .660, .140], d: [-.1, 1, 0], dis: [.6, .2, .8], dirsek: [.9, -.6, 0] } }],
      [1.6, { kal: [-.010, -.014, -.036], bel: [-14, -8, 0], bas: [-10, 2, 0], sag: { g: [-.145, 1.060, .060], d: [.05, 1, -.05], dirsek: [-1, .2, .2] } }],
      [2.3, { kal: [.006, -.060, .060], kalD: [8, 6, 0], bel: [13, 14, 0], bas: [6, 0, 0], L: [.084, .190, 4], sag: { g: [-.050, .800, .440], d: [.05, .25, .97], dirsek: [-1, -.3, 0] } }],
      [4, { kal: [.004, -.056, .052], bel: [12, 13, 0] }],
      [4.4, { bel: [8, 6, 0], sag: { g: [-.110, .700, .330], d: [.05, .30, .95], dirsek: [-1, -.4, 0] } }]]),
    // Lavta: tellere sertçe vurur, ses hedefe gider
    tel: V_(DUR.lavtaH, [
      [1, { kal: [-.014, -.020, -.030], kalD: [-4, -18, 2], bel: [-8, -4, 2], bas: [0, 6, 0], sag: { g: [-.170, .760, .160], d: [.6, .7, 0], kav: .2, dirsek: [-1, .1, 0] }, sol: { g: [.170, .700, .215], d: [.85, .52, .10], dis: [.45, -.84, .28], dirsek: [.8, -.8, 0] } }],
      [1.7, { bel: [-10, -5, 2], sag: { g: [-.180, .790, .150], d: [.6, .7, 0], kav: .2, dirsek: [-1, .1, 0] } }],
      [2.2, { kal: [.004, -.050, .040], kalD: [6, 0, 0], bel: [10, 6, 0], bas: [6, 0, 0], sag: { g: [-.040, .500, .240], d: [.8, .3, .2], kav: .2, dirsek: [-1, -.3, 0] } }],
      [4, { bel: [9, 6, 0] }],
      [4.4, { bel: [5, 5, 0], sag: { g: [-.060, .540, .200], d: [.8, .5, .1], kav: .4, dirsek: [-1, -.3, 0] } }]])
  };
  // Duruş takımı + saldırı türü → hareket (birden çoksa sırayla). gizle: elindeki o sırada görünmez
  const HANGI = {
    tekel: { yakin: ['capraz', 'ters'], hizli: ['capraz', 'ters'], agir: ['tepeden'], firlat: ['firlat'], menzil: ['firlat'], buyu: ['kutsal'] },
    iki: { yakin: ['savur'], hizli: ['savur'], agir: ['savur'], firlat: ['firlat'], menzil: ['firlat'], buyu: ['solItme'] },
    asa: { yakin: ['asaVur'], hizli: ['asaVur'], agir: ['asaVur'], firlat: ['firlat'], menzil: ['firlat'], buyu: ['asaBuyu'] },
    hancer: { yakin: ['ciftSapla'], hizli: ['ciftSapla'], agir: ['ciftSapla'], firlat: ['firlat'], menzil: ['firlat'], buyu: ['tekItme'] },
    yay: { yakin: ['ciftSapla'], hizli: ['ciftSapla'], agir: ['ciftSapla'], firlat: ['firlat'], menzil: ['yayCek'], buyu: ['tekItme'] },
    buyucu: { yakin: ['yumruk'], hizli: ['yumruk'], agir: ['yumruk'], firlat: ['firlat'], menzil: ['firlat'], buyu: ['itme'] },
    sopa: { yakin: ['sopaVur', 'tekme'], hizli: ['sopaVur', 'tekme'], agir: ['sopaVur'], firlat: ['firlat'], menzil: ['firlat'], buyu: ['solItme'] },
    yumruk: { yakin: ['yumruk', 'tekme'], hizli: ['yumruk', 'tekme'], agir: ['yumruk'], firlat: ['firlat'], menzil: ['firlat'], buyu: ['itme'] },
    lavta: { yakin: ['ciftSapla'], hizli: ['ciftSapla'], agir: ['ciftSapla'], firlat: ['firlat'], menzil: ['firlat'], buyu: ['tel'] }
  };
  HANGI.silahsiz = HANGI.yumruk;
  // Savuruşun yanı: 1 vuranın sağından soluna, -1 solundan sağına; yazılmayan yukarıdan iner. Kritik efektinin yayı buna göre akar
  const SAVRUK = { capraz: 1, savur: 1, sopaVur: 1, ters: -1 };
  // Sağ el iş yaparken sol eldeki eşya yana alınır
  const YAN = { yay: { g: [.245, .560, .060], d: [-.05, .35, .93], dirsek: [.8, -.5, -.6] }, lavta: { g: [.255, .630, .120], d: [-.15, .85, -.50], dirsek: [.8, -.6, -.3] } };

  /* ═════════ ÖLÜM VE KALKMA ═════════  an: saniye. Dizler çözülür, gövde yıkılır, yerde bir kez seker, yatık kalır */
  const OLUM = {
    arka: V_(BOS, [
      [.14, { kal: [0, -.040, -.050], kalD: [-8, 0, 3], bel: [-16, 6, 4], bas: [-14, 4, 0], L: [.088, .060, 14, .010], R: [-.090, -.090, -24], sag: { g: [-.300, .660, .080], d: [-.5, .5, .6], dU: [-.02, .97, .22], kav: .9 }, sol: { g: [.300, .680, .090], d: [.2, 1, .2], dis: [.7, .3, .6], kav: .8 } }],
      [.38, { kal: [.004, -.190, -.070], kalD: [-6, 4, 5], bel: [16, 4, 6], bas: [26, 6, 8], L: [.100, .110, 22], R: [-.096, -.040, -26, 0, 24], sag: { g: [-.270, .420, .060], gU: [-.300, .430, .060], d: [-.5, -.45, .7], dU: [-.06, .72, .69], kav: .8 }, sol: { g: [.260, .430, .100], d: [.3, .9, .3], dis: [.85, .35, .3], kav: .8 } }],
      [.58, { kal: [.010, -.345, -.130], kalD: [-42, 6, 6], bel: [4, 4, 8], bas: [-20, 8, 10], L: [.112, .190, 30], R: [-.104, .060, -30, 0, 8], sag: { g: [-.330, .240, -.120], d: [-.9, -.2, .3], dU: [-.10, .30, .95], kav: .7 }, sol: { g: [.310, .260, -.080], d: [.5, .4, .7], dU: [-.1, .5, -.85], dis: [.5, .85, 0], kav: .7 } }],
      [.76, { kal: [.012, -.428, -.150], kalD: [-91, 4, 2], bel: [0, 0, 5], bas: [-84, 0, 0], basDon: 10, L: [.128, .215, 34, 0, 0, 0, 14], R: [-.120, .250, -30, 0, -40, 0, -16], sag: { g: [-.385, .030, -.350], d: [-.80, .02, -.55], dU: [-.10, .015, 1], dis: [0, 1, 0], kav: .5, dirsek: [-.4, -.2, -1] }, sol: { g: [.345, .050, -.300], d: [.75, .05, -.60], dU: [-.08, .02, -1], dis: [.05, 1, 0], kav: .6, dirsek: [.4, -.2, -1] } }],
      [.86, { kal: [.012, -.414, -.152], kalD: [-88, 4, 2], bas: [-74, 0, 0], basDon: 22 }],
      [1.0, { kal: [.012, -.430, -.152], kalD: [-90, 4, 2], bas: [-86, 0, 0], basDon: 42, L: [.136, .195, 40, 0, 0, 0, 26], R: [-.126, .275, -34, 0, -56, -10, -20] }],
      [1.3, { basDon: 50, L: [.142, .185, 42, 0, 0, 0, 34], R: [-.128, .285, -36, 0, -62, -14, -24] }]]),
    one: V_(BOS, [
      [.14, { kal: [0, -.036, .040], kalD: [10, 0, -3], bel: [14, -6, -4], bas: [-6, 0, 0], L: [.086, .070, 12], R: [-.088, -.070, -22], sag: { g: [-.290, .640, .000], dirsek: [-.8, -.2, -.5], d: [-.4, .3, .8], dU: [-.02, .85, .52], kav: .9 }, sol: { g: [.245, .610, .060], d: [.2, 1, .2], dis: [.8, .2, .5], kav: .8 } }],
      [.40, { kal: [0, -.262, .010], kalD: [8, -4, -4], bel: [18, -4, -5], bas: [34, -6, 0], L: [.090, -.185, 8, 0, 62], R: [-.086, -.215, -8, 0, 66], sag: { g: [-.240, .330, .110], gU: [-.290, .340, .110], d: [-.5, -.35, .8], dU: [-.06, .10, 1], kav: .8 }, sol: { g: [.250, .350, .120], d: [.3, .9, .3], dis: [.8, .4, .3], kav: .8 } }],
      [.60, { kal: [0, -.335, .060], kalD: [52, -6, -4], bel: [10, -4, -4], bas: [50, -10, 0], L: [.096, -.400, 10, 0, 84], R: [-.090, -.420, -10, 0, 86], sag: { g: [-.300, .160, .330], d: [-.7, -.1, .7], dU: [-.10, .03, 1], kav: .7 }, sol: { g: [.290, .180, .300], d: [.5, .3, .8], dU: [-.05, .2, 1], dis: [.4, .9, 0], kav: .7 } }],
      [.76, { kal: [0, -.410, .070], kalD: [90, -4, -2], bel: [0, 0, -5], bas: [86, 0, 0], basDon: 30, L: [.104, -.540, 14, 0, 112], R: [-.096, -.555, -16, 0, 116], sag: { g: [-.345, .030, .410], d: [-.55, .02, .83], dU: [-.12, .015, 1], dis: [0, 1, 0], kav: .5, dirsek: [-1, .2, 0] }, sol: { g: [.320, .050, .330], d: [.60, .05, .75], dU: [-.10, .02, 1], dis: [.05, 1, 0], kav: .6, dirsek: [1, .2, 0] } }],
      [.86, { kal: [0, -.394, .072], kalD: [87, -4, -2], bas: [78, 0, 0], basDon: 44 }],
      [1.0, { kal: [0, -.411, .072], kalD: [89, -4, -2], bas: [86, 0, 0], basDon: 58 }],
      [1.3, { basDon: 62, L: [.112, -.540, 18, 0, 114], R: [-.100, -.560, -20, 0, 118] }]])
  };
  const KALK = { arka: V_(BOS, [
    [.34, { kal: [0, -.415, -.120], kalD: [-34, 6, 0], bel: [26, 4, 0], bas: [14, 0, 0], L: [.110, .200, 20], R: [-.110, .190, -24], sag: { g: [-.280, .090, -.260], d: [-.5, .1, -.8], dis: [0, 1, 0], kav: .7, dirsek: [-.5, .5, -1] }, sol: { g: [.250, .300, .050], d: [0, 1, .2], dis: [.8, .3, .4], kav: .8 } }],
    [.66, { kal: [0, -.225, -.010], kalD: [16, -6, 0], bel: [20, 4, 0], bas: [10, 0, 0], L: [.092, .130, 12], R: [-.088, -.190, -14, 0, 62], sag: { g: [-.230, .330, .120], d: [-.35, -.2, .9], kav: .8 }, sol: { g: [.190, .420, .180], d: [0, 1, .1], dis: [.6, .1, .8], kav: .8 } }],
    [.92, { kal: [-.006, -.070, .010], kalD: [14, -14, 0], bel: [14, 6, 0], bas: [6, 0, 0], L: [.090, .090, 12], R: [-.090, -.100, -30, .020, 20], sag: { g: [-.220, .500, .110], d: [-.32, -.3, .9], kav: .9 }, sol: { g: [.200, .570, .150], d: [0, 1, .05], dis: [.6, .05, .8], kav: .9 } }]]),
    // Yüzüstünden: ellerinin üstünde yükselir, bir dizini altına çeker, doğrulur
    one: V_(BOS, [
      [.30, { kal: [0, -.290, -.010], kalD: [66, -4, 0], bel: [-14, -4, 0], bas: [30, 0, 0], L: [.090, -.330, 6, 0, 78], R: [-.090, -.350, -8, 0, 80], sag: { g: [-.200, .060, .340], d: [-.5, .02, .85], dU: [-.12, .03, 1], dis: [0, 1, 0], kav: .6, dirsek: [-1, .3, -.4] }, sol: { g: [.210, .110, .330], d: [.4, .3, .8], dU: [-.05, .15, 1], dis: [.2, 1, 0], kav: .6, dirsek: [1, .3, -.4] } }],
      [.56, { kal: [-.006, -.215, -.010], kalD: [36, -10, 0], bel: [20, 2, 0], bas: [16, 0, 0], L: [.094, .110, 12], R: [-.088, -.230, -14, 0, 64], sag: { g: [-.235, .230, .260], gU: [-.260, .330, .160], d: [-.35, -.1, .9], dU: [-.05, .75, .66], kav: .8 }, sol: { g: [.200, .340, .250], d: [0, 1, .2], dU: [-.1, .6, .8], dis: [.6, .2, .8], kav: .8 } }],
      [.84, { kal: [-.006, -.095, .010], kalD: [18, -14, 0], bel: [16, 6, 0], bas: [8, 0, 0], L: [.090, .090, 12], R: [-.090, -.120, -28, .020, 26], sag: { g: [-.225, .480, .130], d: [-.32, -.3, .9], dU: [-.05, .97, .2], kav: .9 }, sol: { g: [.200, .545, .165], d: [0, 1, .05], dU: [-.3, .5, .8], dis: [.6, .05, .8], kav: .9 } }]]) };
  const AYAR = {
    gecis: .34,                                      // duruş takımları arasında (rahat → hazır) geçiş
    olum: { yer: .76, son: 1.3 }, kalk: 1.15,        // gövdenin yere değdiği an ve bittiği an · kalkma süresi
    kosu: { adim: .70, on: .20, arka: .27, kalk: .115, egim: 11, sek: .020 }     // adım boyu, ayağın gövdeye göre basıp kalktığı yer, dizin kalkması (hepsi boyun oranı), öne eğim
  };

  /* ═════════ KANALLAR: bir duruş 56 sayıdır ═════════ */
  const KAL = 0, KALD = 3, BEL = 6, BAS = 9, BASD = 12, OMUZ = 13, SAG = 14, SOL = 25, CIFT = 36, YER = 37, SAGS = 38, SOLS = 39, KAY = 40, GER = 41, AYL = 42, AYR = 49, N = 56;   // el: yer 3, dönüş 4, dirsek 3, kavrama 1 · ayak: x, z, kalkma, açı, topuk, yatma, diz
  // Aralarını yumuşak bağlayan, taşmayan eğri (monoton kübik)
  function egriKur(anlar, K) {
    const n = anlar.length, E = K.map(() => new Float64Array(N));
    for (let c = 0; c < N; c++) for (let i = 1; i < n - 1; i++) { const h0 = anlar[i] - anlar[i - 1], h1 = anlar[i + 1] - anlar[i], a = (K[i][c] - K[i - 1][c]) / h0, b = (K[i + 1][c] - K[i][c]) / h1; if (a * b > 0) { const w1 = 2 * h1 + h0, w2 = h1 + 2 * h0; E[i][c] = (w1 + w2) / (w1 / a + w2 / b); } }
    return { t: anlar, K, E };
  }
  function egriOku(A, t, o, c0, c1) {
    const T = A.t, n = T.length; let i = 0;
    if (t <= T[0]) { for (let c = c0; c < c1; c++) o[c] = A.K[0][c]; return; }
    if (t >= T[n - 1]) { for (let c = c0; c < c1; c++) o[c] = A.K[n - 1][c]; return; }
    while (t > T[i + 1]) i++;
    const h = T[i + 1] - T[i], u = (t - T[i]) / h, u2 = u * u, u3 = u2 * u, a = 2 * u3 - 3 * u2 + 1, b = (u3 - 2 * u2 + u) * h, d = 3 * u2 - 2 * u3, e = (u3 - u2) * h, P0 = A.K[i], P1 = A.K[i + 1], E0 = A.E[i], E1 = A.E[i + 1];
    for (let c = c0; c < c1; c++) o[c] = a * P0[c] + b * E0[c] + d * P1[c] + e * E1[c];
  }
  function birimQ(o, i) { const m = Math.hypot(o[i], o[i + 1], o[i + 2], o[i + 3]) || 1; o[i] /= m; o[i + 1] /= m; o[i + 2] /= m; o[i + 3] /= m; }
  /* İki duruşu karıştırır. Eller omzun çevresinde yay çizer; yer değiştiren ayak kalkıp basar, ikisi birden kaymaz */
  function kat(o, a, b, k, ayaksiz) {
    if (k <= 0) { if (o !== a) o.set(a); return; } if (k >= 1 && !ayaksiz) { if (o !== b) o.set(b); return; }
    const uz = (p, i) => Math.hypot(p[i], p[i + 1], p[i + 2]), yn = i => (a[i] * b[i] + a[i + 1] * b[i + 1] + a[i + 2] * b[i + 2] + a[i + 3] * b[i + 3] < 0 ? -1 : 1), ay = i => Math.hypot(a[i] - b[i], a[i + 1] - b[i + 1]) + .03 * Math.abs(a[i + 3] - b[i + 3]);
    const rs = kar(uz(a, SAG), uz(b, SAG), k), rl = kar(uz(a, SOL), uz(b, SOL), k), ys = yn(SAG + 3), yl = yn(SOL + 3), dl = ay(AYL), dr = ay(AYR), top = dl + dr;
    for (let c = 0; c < AYL; c++) { const q = c >= SAG + 3 && c < SAG + 7 ? ys : c >= SOL + 3 && c < SOL + 7 ? yl : 1; o[c] = a[c] + (b[c] * q - a[c]) * k; }
    for (let j = 0; j < 2; j++) { const i = j ? SOL : SAG, m = uz(o, i); if (m > .02) { const x = (j ? rl : rs) / m; o[i] *= x; o[i + 1] *= x; o[i + 2] *= x; } birimQ(o, i + 3); }
    if (ayaksiz) return;
    for (let j = 0; j < 2; j++) { const i = j ? AYR : AYL, d = j ? dr : dl, q = top < .02 ? k : yum((k * top - (j ? dl : 0)) / Math.max(d, 1e-6)); for (let c = 0; c < 7; c++) o[i + c] = kar(a[i + c], b[i + c], q); if (top >= .02) o[i + 2] += Math.min(.05, d * .3) * 4 * q * (1 - q); }
  }

  /* ═════════ İSKELET ═════════ */
  const ADLAR = { Pelvis: 'Pelvis', Spine: 'Spine', Spine1: 'Spine1', Neck: 'Neck', Head: 'Head', Etek: 'Etek', Pelerin: 'Pelerin' };
  ['L', 'R'].forEach(y => ['Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger0', 'Finger01', 'Finger1', 'Finger11', 'Tut', 'Thigh', 'Calf', 'Foot', 'Toe0'].forEach(k => { ADLAR[y + k] = y + '_' + k; }));

  kok.ISKELET = function (T) {
    const V3 = T.Vector3, Q4 = T.Quaternion, v3 = (x, y, z) => new V3(x, y, z);
    const X1 = v3(1, 0, 0), Y1 = v3(0, 1, 0), Z1 = v3(0, 0, 1), ASAGI = v3(0, -1, 0), EU = new T.Euler(), M4 = new T.Matrix4();
    // Geçici değişkenler (kare başına çöp üretmemek için)
    const a1 = v3(), a2 = v3(), a3 = v3(), a4 = v3(), a5 = v3(), b1 = v3(), b2 = v3(), b3 = v3(), q1 = new Q4(), q2 = new Q4(), q3 = new Q4(), q4 = new Q4();
    const acili = (q, x, y, z) => q.setFromEuler(EU.set(x, y, z, 'YXZ'));                    // önce yatma, sonra eğim, en son burulma
    const cerceve = (q, u, n) => { b3.crossVectors(u, n); return q.setFromRotationMatrix(M4.makeBasis(u, n, b3)); };   // u ve ona dik n'den dönüş

    /* ───── Kavrama: el, tuttuğu sapın kalınlığına göre kapanır (kalıp kurulurken bir kez) ─────
       n: elin ağı, noktalar { b: kemik (0 el, 1–2 parmaklar, 3–4 başparmak), u: parmakların yönü, y: sapın yönü, a: avucun baktığı yön }, kıyı ve yüz ortaları da içinde (o: karışan noktalar)
       Sap (yarıçapı r) avuca yaslanır; sonra her boğum sapa değene kadar kapanır. → { u, a: sapın yeri, aci: [parmak, ucu, başparmak, ucu] derece } */
    function kavra(el, r) {
      const { n, o, m } = el, c = n.map(() => [0, 0]), BAS = .0012, sar = [0, 0, 0, 0];
      const yerles = (i, k) => { const q = n[i], K1 = k ? 2 : 0, A = sar[K1] * D, B = A + sar[K1 + 1] * D, p = m[K1], p2 = m[K1 + 1], cA = Math.cos(A), sA = Math.sin(A); if (q.b === 0) { c[i][0] = q.u; c[i][1] = q.a; return; } if (q.b === K1 + 1) { const x = q.u - p[0], z = q.a - p[1]; c[i][0] = p[0] + x * cA - z * sA; c[i][1] = p[1] + x * sA + z * cA; return; } const x = p2[0] - p[0], z = p2[1] - p[1], x2 = q.u - p2[0], z2 = q.a - p2[1], cB = Math.cos(B), sB = Math.sin(B); c[i][0] = p[0] + x * cA - z * sA + x2 * cB - z2 * sB; c[i][1] = p[1] + x * sA + z * cA + x2 * sB + z2 * cB; };
      const gr = k => { const uc = 2 + k * 2, orta = uc - 1; return { k, ni: n.map((q, i) => i).filter(i => n[i].b === 0 || n[i].b === uc || n[i].b === orta), ilk: o.filter(x => x.some(i => n[i].b === orta) && x.every(i => n[i].b === orta)), hep: o.filter(x => x.some(i => n[i].b === uc || n[i].b === orta) && x.every(i => n[i].b === 0 || n[i].b === uc || n[i].b === orta)), uc: o.filter(x => x.every(i => n[i].b === uc || n[i].b === orta)) }; };
      const uz = (x, U, A) => { let u = 0, a = 0; for (const i of x) { u += c[i][0]; a += c[i][1]; } return Math.hypot(u / x.length - U, a / x.length - A) - r; }, enaz = (l, U, A) => { let e = 9; for (const x of l) e = Math.min(e, uz(x, U, A)); return e; };
      // Bir parmak grubunu kapat: ilk boğumun her açısı için ucu sapa değene kadar bükülür; sapı en yakından saran seçilir
      const kapat = (g, U, A, son, ucSon) => {
        let en = null; const K1 = g.k ? 2 : 0;
        for (let x = 0; x <= son; x += 5) {
          sar[K1] = x; const dene = y => { sar[K1 + 1] = y; for (const i of g.ni) yerles(i, g.k); return enaz(g.hep, U, A); };
          let y = 0, f = dene(0), oncesi = f; if (f > -BAS) { let ust = ucSon; for (let q = 12; q <= ucSon; q += 12) { const w = dene(q); if (w <= -BAS) { ust = q; break; } y = q; oncesi = w; } if (y < ucSon) for (let k = 0, h = ust; k < 4; k++) { const q = (y + h) / 2; if (dene(q) > -BAS) y = q; else h = q; } }
          dene(y); let t = 0; for (const q of g.uc) t += Math.abs(uz(q, U, A)); t = t / g.uc.length + Math.max(0, -BAS - enaz(g.hep, U, A)) * 6; if (!en || t < en.t) en = { t, x, y };
        }
        return en;
      };
      const P = gr(0), B = gr(1), avuc = o.filter(x => x.every(i => n[i].b === 0 && Math.abs(n[i].y) < .04)); let en = null; n.forEach((q, i) => { if (!q.b) { c[i][0] = q.u; c[i][1] = q.a; } });
      for (let U = -.010; U <= .0101; U += .004) {
        let A = -9; for (const x of avuc) { let u = 0, a = 0; for (const i of x) { u += c[i][0]; a += c[i][1]; } u = u / x.length - U; if (Math.abs(u) < r) A = Math.max(A, a / x.length + Math.sqrt(r * r - u * u)); } if (A < -1) continue; A -= BAS;
        const p = kapat(P, U, A, 100, 110); if (!en || p.t < en.p.t) en = { U, A, p };
      }
      if (!en) return null; const b = kapat(B, en.U, en.A, 100, 100); return { u: en.U, a: en.A, aci: [en.p.x, en.p.y, b.x, b.y] };
    }
    const eller = new WeakMap();                                                             // karakterin ağı → bulunan kavramalar (aynı karakter başka eşya alınca yeniden hesaplanmasın)

    /* ───── Kalıp: sınıfın ağı ve kemik ölçüleri ───── */
    function kalip(sahne, silah, sinif, tut, gor) {                             // gor (isteğe bağlı): { g, ad, bas: sahne } → oyuncunun seçtiği görünüş (karakter/gorunus.js)
      const S = tut || SINIF[sinif] || { durus: 'silahsiz' }; sahne.updateMatrixWorld(true);
      const ters = new T.Matrix4().copy(sahne.matrixWorld).invert(), agaclar = [], kemikler = []; let varM = false;
      sahne.traverse(o => { if (o.isSkinnedMesh) agaclar.push(o); if (o.isBone) kemikler.push(o); if (o.isSkinnedMesh) varM = true; });
      if (!varM) return null;
      const kisa = {}, hepsi = kemikler.map(o => o.name);
      for (const k in ADLAR) { const i = hepsi.findIndex(n => n.replace(/ /g, '_').replace(/^bip_/, '').replace(/_\d+$/, '') === ADLAR[k]); if (i < 0) throw new Error(sinif + ': kemik yok: ' + ADLAR[k]); kisa[k] = i; }
      const K = { sinif, S, durus: S.durus, kisa, kemik: [], y: {}, r: {}, rt: {}, poz: {}, hareket: {} };
      kemikler.forEach((o, i) => { const m = new T.Matrix4().multiplyMatrices(ters, o.matrixWorld), e = { ad: hepsi[i], anne: kemikler.indexOf(o.parent), m, y: v3(), r: new Q4(), ters: m.clone().invert() }; m.decompose(e.y, e.r, a1); K.kemik.push(e); });
      for (const k in kisa) { const e = K.kemik[kisa[k]]; K.y[k] = e.y; K.r[k] = e.r; K.rt[k] = e.r.clone().invert(); }
      // Kollar ve bacaklar: dinlenirkenki yönleri, boyları, eklem ekseni
      const iki = (A, B, C) => { const u = K.y[B].clone().sub(K.y[A]), f = K.y[C].clone().sub(K.y[B]), a = u.length(), b = f.length(); u.divideScalar(a); f.divideScalar(b); const n = u.clone().cross(f).normalize(); return { a, b, u, f, n, uT: cerceve(new Q4(), u, n).invert(), fT: cerceve(new Q4(), f, n).invert() }; };
      for (const y of ['L', 'R']) {
        const k = K[y] = { kol: iki(y + 'UpperArm', y + 'Forearm', y + 'Hand'), bac: iki(y + 'Thigh', y + 'Calf', y + 'Foot'), tut: K.y[y + 'Tut'].clone().sub(K.y[y + 'Hand']), omuz: K.y[y + 'UpperArm'].clone().sub(K.y.Spine1), kopru: K.y[y + 'UpperArm'].clone().sub(K.y[y + 'Clavicle']) };
        k.parmak = v3().copy(k.kol.f).applyQuaternion(K.rt[y + 'Tut']); k.sx = Math.sign(k.parmak.x);                // Tut ekseninde parmakların yönü (±x)
        k.bas = v3(0, 1, 0).applyQuaternion(K.r[y + 'Tut']); k.uz = k.kol.a + k.kol.b; k.bz = k.bac.a + k.bac.b;
        k.eklem = K.y[y + 'Toe0'].clone().sub(K.y[y + 'Foot']); k.bilek = K.y[y + 'Foot'].y; k.topuk = -.05; k.uc = .06;
      }
      // Ağ: bütün parçalar + eldekiler tek geometri. aTur: 0 mat, 1 metal, 2 ışık
      const yer = [], nor = [], renk = [], ki = [], ka = [], tur = [], dizi = []; let bas = 0;
      const ekle = (g, malz, m, kemik) => {
        const p = g.attributes.position, n = g.attributes.normal, c = g.attributes.color, w = g.attributes.skinWeight, s = g.attributes.skinIndex, ad = malz.name || '', t = /metal/.test(ad) ? 1 : /isik/.test(ad) ? 2 : 0, nm = new T.Matrix3().getNormalMatrix(m), r = malz.color || { r: 1, g: 1, b: 1 };
        for (let i = 0; i < p.count; i++) {
          a1.fromBufferAttribute(p, i).applyMatrix4(m); a2.fromBufferAttribute(n, i).applyMatrix3(nm).normalize(); yer.push(a1.x, a1.y, a1.z); nor.push(a2.x, a2.y, a2.z);
          renk.push(...(c ? [c.getX(i), c.getY(i), c.getZ(i)] : [r.r, r.g, r.b])); tur.push(t);
          if (kemik >= 0) { ki.push(kemik, 0, 0, 0); ka.push(1, 0, 0, 0); } else { const e = [w.getX(i), w.getY(i), w.getZ(i), w.getW(i)], T_ = e[0] + e[1] + e[2] + e[3] || 1; ki.push(s.getX(i), s.getY(i), s.getZ(i), s.getW(i)); ka.push(e[0] / T_, e[1] / T_, e[2] / T_, e[3] / T_); }
        }
        const x = g.index; for (let i = 0; i < (x ? x.count : p.count); i++) dizi.push(bas + (x ? x.getX(i) : i)); bas += p.count;
      };
      agaclar.forEach(o => {                                                                   // dosyadaki kemik sırası → bizim sıra
        const h = o.skeleton.bones.map(b => kemikler.indexOf(b)), g = o.geometry.clone(), s = g.attributes.skinIndex, y = new T.BufferAttribute(new Uint16Array(s.count * 4), 4); for (let i = 0; i < s.count; i++) y.setXYZW(i, h[s.getX(i)], h[s.getY(i)], h[s.getZ(i)], h[s.getW(i)]); g.setAttribute('skinIndex', y); ekle(g, o.material, o.bindMatrix, -1);
      });
      if (gor && kok.GORUNUS) bas = kok.GORUNUS.isle(T, { yer, nor, renk, ki, ka, tur, dizi, K, kisa }, gor.g, gor.ad, gor.bas);
      // Tabanlar: ayak ağının yere değen en arka ve en ön noktası
      for (const y of ['L', 'R']) { const i = kisa[y + 'Foot'], j = kisa[y + 'Toe0'], F = K.y[y + 'Foot'], k = K[y]; let a = 9, b = -9; for (let v = 0; v < yer.length / 3; v++) if ((ki[v * 4] === i || ki[v * 4] === j) && yer[v * 3 + 1] < .008) { a = Math.min(a, yer[v * 3 + 2]); b = Math.max(b, yer[v * 3 + 2]); } if (a < b) { k.topuk = a - F.z; k.uc = b - F.z - k.eklem.z; } }
      K.govde = bas;                                                                           // gövdenin nokta sayısı (denemeler için)
      // Yatınca yere değen yüzeylerin kalçaya uzaklığı (sırt, karın): kimse yere gömülmesin
      K.yat = { arka: 0, one: 0 }; for (let v = 0; v < bas; v++) { const k = ki[v * 4]; if ((k !== kisa.Pelvis && k !== kisa.Spine && k !== kisa.Spine1) || ka[v * 4] < .6 || Math.abs(yer[v * 3]) > .10 || yer[v * 3 + 1] < .46 || yer[v * 3 + 1] > .80) continue; K.yat.arka = Math.max(K.yat.arka, -yer[v * 3 + 2]); K.yat.one = Math.max(K.yat.one, yer[v * 3 + 2]); }
      K.yat.arka = sik(K.yat.arka - .105, 0, .06); K.yat.one = sik(K.yat.one - .124, 0, .06); K.kum = { on: .06, arka: .06, dip: .20 };
      /* Kumaş: dosyada Etek kemiğine az da olsa bağlı noktalar. İki bacağın ortasında kalıp delinmesin diye ağırlıkları ön / arka × sol / sağ dört etek parçasına verilir
         (her biri diz hizasından kırılan iki kemik). Öndeki parça en öndeki uyluğu, arkadaki en geridekini izler (etekler()); yanlar kendi bacağında kalır */
      for (const y of ['L', 'R']) for (const o of ['O', 'A']) for (const alt of [0, 1]) {
        const ad = 'Et' + o + y + (alt ? 'A' : ''), m = new T.Matrix4().makeTranslation(...K.y[y + (alt ? 'Calf' : 'Thigh')].toArray()), e = { ad, anne: alt ? K.kemik.length - 1 : kisa.Pelvis, m, y: v3().setFromMatrixPosition(m), r: new Q4(), ters: m.clone().invert() }; kisa[ad] = K.kemik.length; K.kemik.push(e); K.y[ad] = e.y; K.r[ad] = e.r; K.rt[ad] = e.r;
      }
      K.kumas = new Uint8Array(bas); const pay_ = (v, k) => { let a = 0; for (let j = 0; j < 4; j++) if (ki[v * 4 + j] === kisa[k]) a += ka[v * 4 + j]; return a; }, bacak = []; for (let v = 0; v < bas; v++) if (yer[v * 3 + 1] > .36 && yer[v * 3 + 1] < .56 && pay_(v, 'Etek') < .04) { const t = pay_(v, 'LThigh') + pay_(v, 'RThigh'); if (t > .12) bacak.push(yer[v * 3], yer[v * 3 + 1], yer[v * 3 + 2], pay_(v, 'Pelvis')); }
      for (let v = 0; v < bas; v++) {
        const w = {}; for (let j = 0; j < 4; j++) if (ka[v * 4 + j]) w[ki[v * 4 + j]] = (w[ki[v * 4 + j]] || 0) + ka[v * 4 + j]; if (!(w[kisa.Etek] >= .04)) continue; K.kumas[v] = 1; K.kum.on = Math.max(K.kum.on, yer[v * 3 + 2]); K.kum.arka = Math.max(K.kum.arka, -yer[v * 3 + 2]); K.kum.dip = Math.min(K.kum.dip, yer[v * 3 + 1]);
        const x = yer[v * 3], y = yer[v * 3 + 1], z = yer[v * 3 + 2], calf = (w[kisa.LCalf] || 0) + (w[kisa.RCalf] || 0); let pay = 0; for (const k of ['Etek', 'LThigh', 'RThigh', 'LCalf', 'RCalf']) { pay += w[kisa[k]] || 0; delete w[kisa[k]]; }
        const p = w[kisa.Pelvis] || 0; let p2 = p * yum((y - .24) / .16); if (p2 > .02 && y < .54) { let en = .0036, a = p2; for (let i = 0; i < bacak.length; i += 4) { const u = (bacak[i] - x) ** 2 + (bacak[i + 1] - y) ** 2 + (bacak[i + 2] - z) ** 2; if (u < en) { en = u; a = bacak[i + 3]; } } p2 = kar(p2, Math.min(p2, a), yum((.54 - y) / .06)); }   // altındaki bacak ne kadar dönüyorsa o kadar
        if (p) { w[kisa.Pelvis] = p2; pay += p - p2; }
        const yan = yum((Math.abs(x) - .075) / .05) * yum((.095 - Math.abs(z)) / .05), on = yum((z + .03) / .06), sl = yum((x + .05) / .10), alt = yum((.320 - y) / .08), t = x > 0 ? 'L' : 'R', kat_ = (k, a) => { w[kisa[k]] = (w[kisa[k]] || 0) + pay * a; };
        kat_(t + 'Thigh', yan * (calf ? 1 - alt * .4 : 1)); if (calf) kat_(t + 'Calf', yan * alt * .4);
        for (const [o, a] of [['O', on], ['A', 1 - on]]) for (const [s, c] of [['L', sl], ['R', 1 - sl]]) { kat_('Et' + o + s, (1 - yan) * a * c * (1 - alt)); kat_('Et' + o + s + 'A', (1 - yan) * a * c * alt); }
        const l = Object.entries(w).sort((a, b) => b[1] - a[1]).slice(0, 4), T_ = l.reduce((a, c) => a + c[1], 0); for (let j = 0; j < 4; j++) { ki[v * 4 + j] = l[j] ? +l[j][0] : 0; ka[v * 4 + j] = l[j] ? l[j][1] / T_ : 0; }
      }
      K.el = {}; K.uc = v3(0, .06, 0); K.ucSol = v3(0, .06, 0);
      // Yay: kirişin orta noktaları ayrı bir kemiğe bağlanır, bir de ok eklenir; çekerken ikisi de sağ elle gelir
      const kirisKur = (orta, m, tut) => {
        const O_ = v3(); orta.forEach(p => O_.add(p.p)); O_.divideScalar(orta.length); const mk = new T.Matrix4().multiplyMatrices(m, new T.Matrix4().makeTranslation(O_.x, O_.y, O_.z));
        for (const ad of ['Kiris', 'Ok']) { const e = { ad, anne: tut, m: mk, y: v3(), r: new Q4(), ters: mk.clone().invert() }; mk.decompose(e.y, e.r, a1); kisa[ad] = K.kemik.length; K.kemik.push(e); }
        orta.forEach(p => { ki[p.i * 4] = kisa.Kiris; });
        for (const [ad, yuz, r, kes] of [['mat', 4, [.42, .26, .12], [[0, .0055], [.43, .0055]]], ['metal', 4, [.62, .64, .68], [[.42, .001], [.425, .014], [.475, .0005]]], ['mat', 3, [.78, .74, .66], [[.012, .002], [.022, .020], [.075, .017], [.095, .002]]]]) {
          const P_ = [], N_ = [], C_ = [], I_ = []; kes.forEach(([z, R]) => { for (let i = 0; i < yuz; i++) { const a = 2 * PI * i / yuz; P_.push(Math.cos(a) * R, Math.sin(a) * R, z); N_.push(Math.cos(a), Math.sin(a), 0); C_.push(...r); } });
          for (let k = 0; k < kes.length - 1; k++) for (let i = 0; i < yuz; i++) { const j = (i + 1) % yuz, a = k * yuz; I_.push(a + i, a + j, a + yuz + i, a + j, a + yuz + j, a + yuz + i); }
          const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P_, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N_, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C_, 3)); g.setIndex(I_); ekle(g, { name: ad }, mk, kisa.Ok);
        }
      };
      /* Sapın h yüksekliğindeki kesiti: ortası (x, z) ve yarıçapı, eşyanın kendi ekseninde. Eksenden .038'den uzaktaki parçalar (siperlik, kiriş, kalkanın kendisi) sayılmaz */
      const sapKes = (ad, h) => {
        const o = silah && ad && silah.getObjectByName(ad), e = ESYA[ad] || {}; if (!o || e.avuc) return null; const ol = e.olcek || 1; o.updateMatrixWorld(true); const t = new T.Matrix4().copy(o.matrixWorld).invert(), kat = []; for (let q = -.024; q <= .0241; q += .008) kat.push({ y: (h + q) / ol + .00011, k: [9, -9, 9, -9], p: [] });
        o.traverse(p => { if (!p.isMesh) return; const pm = new T.Matrix4().multiplyMatrices(t, p.matrixWorld), q = p.geometry.attributes.position, x = p.geometry.index, A = [v3(), v3(), v3()]; for (let i = 0; i < (x ? x.count : q.count); i += 3) { for (let j = 0; j < 3; j++) A[j].fromBufferAttribute(q, x ? x.getX(i + j) : i + j).applyMatrix4(pm); if (A.some(a => Math.hypot(a.x, a.z) > .038 / ol)) continue; for (const s of kat) for (let j = 0; j < 3; j++) { const a = A[j], b = A[(j + 1) % 3]; if ((a.y - s.y) * (b.y - s.y) >= 0) continue; const u = (s.y - a.y) / (b.y - a.y), X = kar(a.x, b.x, u), Z = kar(a.z, b.z, u); s.p.push([X, Z]); s.k = [Math.min(s.k[0], X), Math.max(s.k[1], X), Math.min(s.k[2], Z), Math.max(s.k[3], Z)]; } } });
        const l = kat.filter(s => s.p.length > 5); if (!l.length) return null; let X = 0, Z = 0, R = 0; for (const s of l) { X += (s.k[0] + s.k[1]) / 2 / l.length; Z += (s.k[2] + s.k[3]) / 2 / l.length; } for (const s of l) R += Math.max(...s.p.map(p => Math.hypot(p[0] - X, p[1] - Z))) / l.length; return { x: X * ol, z: Z * ol, r: sik(R * ol * .97, .006, .03) };
      };
      /* Sapı avuca oturt: Tut kemiği (kabzanın yeri) elin içinde kayar, parmakların açıları sapa göre bulunur */
      const oturt = (y, r) => {
        const k = K[y], i = kisa[y + 'Tut'], e = K.kemik[i]; let d = eller.get(sahne); if (!d) eller.set(sahne, d = {}); const ad = y + Math.round(r * 4000); let q = d[ad];
        if (q === undefined) {
          let el = d[y]; if (!el) {                                                            // elin ağı, kabzanın eksenlerinde
            const hangi = {}; ['Hand', 'Finger1', 'Finger11', 'Finger0', 'Finger01'].forEach((x, j) => { hangi[kisa[y + x]] = j; }); const n = [], no = new Map(), bul = new Map(), o = new Map(), al = v => { if (bul.has(v)) return bul.get(v); const b = v < K.govde ? hangi[ki[v * 4]] : undefined; let j = -1; if (b !== undefined && ka[v * 4] > .5) { a1.set(yer[v * 3], yer[v * 3 + 1], yer[v * 3 + 2]).applyMatrix4(e.ters); const s = b + '|' + a1.toArray().map(x => Math.round(x * 5000)).join(); j = no.has(s) ? no.get(s) : (no.set(s, n.length), n.push({ b, u: a1.x * k.sx, y: a1.y, a: -a1.z }) - 1); } bul.set(v, j); return j; };
            for (let t = 0; t < dizi.length; t += 3) { const a = al(dizi[t]), b = al(dizi[t + 1]), c = al(dizi[t + 2]); if (a < 0 || b < 0 || c < 0) continue; for (const x of [[a], [b], [c], [a, b], [b, c], [a, c], [a, b, c]]) o.set(x.slice().sort((p, q) => p - q).join(), x); }
            el = d[y] = { n, o: [...o.values()], m: ['Finger1', 'Finger11', 'Finger0', 'Finger01'].map(x => { a1.copy(K.y[y + x]).applyMatrix4(e.ters); return [a1.x * k.sx, -a1.z]; }) };
          }
          q = d[ad] = el.n.length ? kavra(el, r) : null;
        }
        if (!q) return; k.aci = q.aci; e.m = new T.Matrix4().multiplyMatrices(e.m, M4.makeTranslation(q.u * k.sx, 0, -q.a)); e.y.setFromMatrixPosition(e.m); e.ters = e.m.clone().invert(); k.tut = e.y.clone().sub(K.y[y + 'Hand']);
      };
      K.ciftO = v3(); for (const [yan, y] of [['sag', 'R'], ['sol', 'L']]) {
        const ad = S[yan] || (yan === 'sag' ? S.yakinda : ''), e = ESYA[ad] || {}, c = ad && sapKes(ad, e.yer || 0); K[y].merkez = c || { x: 0, z: 0 }; if (c) oturt(y, c.r); else if (yan === 'sol' && !ad && S.sag && (ESYA[S.sag] || {}).cift) { const s = ESYA[S.sag], q = sapKes(S.sag, (s.iki === undefined ? s.yer || 0 : s.iki) + s.cift); if (q) { oturt('L', q.r); K.ciftO.set(q.x - K.R.merkez.x, 0, q.z - K.R.merkez.z); if (s.parmak || s.ek) K.ciftO.set(0, 0, 0); } }
      }
      const koy = (yan, ad, gizli) => {
        const o = silah && ad && silah.getObjectByName(ad); if (!o) return;
        const e = ESYA[ad] || {}, y = yan === 'sag' ? 'R' : 'L', yr = e.yer || 0, mz = K[y].merkez, m = new T.Matrix4().multiplyMatrices(K.kemik[kisa[y + 'Tut']].m, new T.Matrix4().compose(v3(0, 0, 0), e.parmak ? new Q4().setFromAxisAngle(Y1, K[y].sx * PI / 2) : e.ek ? new Q4().setFromEuler(new T.Euler(...e.ek.map(x => x * D))) : new Q4(), v3(1, 1, 1)).multiply(new T.Matrix4().compose(v3(-mz.x, -yr, -mz.z), new Q4(), v3(1, 1, 1).multiplyScalar(e.olcek || 1))));
        o.updateMatrixWorld(true); const t = new T.Matrix4().copy(o.matrixWorld).invert(), k = new T.Box3(), orta = []; const b0 = bas;
        o.traverse(p => { if (!p.isMesh) return; const pm = new T.Matrix4().multiplyMatrices(t, p.matrixWorld); p.geometry.computeBoundingBox(); k.union(p.geometry.boundingBox.clone().applyMatrix4(pm)); if (ad === 'yay' && yan === 'sol') for (let i = 0, q = p.geometry.attributes.position; i < q.count; i++) { a1.fromBufferAttribute(q, i).applyMatrix4(pm); if (Math.abs(a1.y) < .01 && a1.z < -.08) orta.push({ i: bas + i, p: a1.clone() }); } ekle(p.geometry, p.material, pm.premultiply(m), kisa[y + 'Tut']); });
        if (orta.length) kirisKur(orta, m, kisa.LTut);
        K.el[yan] = { ad, yer: yr, uc: k.max.y * (e.olcek || 1) - yr, dip: k.min.y * (e.olcek || 1) - yr, kutu: k, gizli: !!gizli, b0, b1: bas };
        (yan === 'sag' ? K.uc : K.ucSol).set(0, k.max.y * (e.olcek || 1) - yr, 0); if (yan === 'sag') { K.cift = e.cift || 0; K.kay = e.iki === undefined ? Math.max(0, -K.el.sag.dip - Math.abs(K.cift || .1) - .025) : yr - e.iki; }
      };
      koy('sag', S.sag || S.yakinda, !S.sag); koy('sol', S.sol);
      const G = new T.BufferGeometry(), F = (a, n) => new T.BufferAttribute(new Float32Array(a), n);
      G.setAttribute('position', F(yer, 3)); G.setAttribute('normal', F(nor, 3)); G.setAttribute('color', F(renk, 3)); G.setAttribute('aTur', F(tur, 1)); G.setAttribute('skinIndex', new T.BufferAttribute(new Uint16Array(ki), 4)); G.setAttribute('skinWeight', F(ka, 4)); G.setIndex(bas > 65535 ? new T.BufferAttribute(new Uint32Array(dizi), 1) : new T.BufferAttribute(new Uint16Array(dizi), 1));
      G.boundingSphere = new T.Sphere(v3(0, .45, 0), 1.15); G.boundingBox = new T.Box3(v3(-1, 0, -1), v3(1, 1.6, 1)); K.geo = G;
      return K;
    }

    /* ───── Gövde: kalça → bel → göğüs (duruş derlenirken de, oynarken de aynı hesap) ───── */
    const G_ = { pel: new Q4(), pelP: v3(), bel: new Q4(), belP: v3(), gog: new Q4(), gogP: v3() };
    function govde(K, o) {
      acili(G_.pel, o[KALD], o[KALD + 1], o[KALD + 2]); G_.pelP.copy(K.y.Pelvis); G_.pelP.x += o[KAL]; G_.pelP.y += o[KAL + 1]; G_.pelP.z += o[KAL + 2];
      G_.belP.copy(K.y.Spine).sub(K.y.Pelvis).applyQuaternion(G_.pel).add(G_.pelP);
      G_.bel.copy(G_.pel).multiply(acili(q1, o[BEL] * .45, o[BEL + 1] * .45, o[BEL + 2] * .45));
      G_.gogP.copy(K.y.Spine1).sub(K.y.Spine).applyQuaternion(G_.bel).add(G_.belP);
      G_.gog.copy(G_.bel).multiply(acili(q1, o[BEL] * .55, o[BEL + 1] * .55, o[BEL + 2] * .55));
    }
    /* Köprücük: kol kalkınca omuz da kalkar, uzanınca öne gider. i: elin kanalı → q: göğse göre dönüş, S: omzun yeri */
    function omuzKur(K, o, y, q, S) {
      const i = y === 'R' ? SAG : SOL, s = y === 'R' ? -1 : 1, k = K[y], yk = sik((o[i + 1] + .06) / .26), on = sik((o[i + 2] - .04) / .30, -.6, 1);
      q.setFromAxisAngle(Y1, -s * on * 15 * D).multiply(q1.setFromAxisAngle(Z1, s * (yk * 20 * D + o[OMUZ])));
      S.copy(k.kopru).applyQuaternion(q).add(K.y[y + 'Clavicle']).sub(K.y.Spine1).applyQuaternion(G_.gog).add(G_.gogP); q.premultiply(G_.gog);
    }
    /* İki kemikli ters kinematik. S: kök, W: hedef (erişilemezse yakına çekilir), yon: eklemin baktığı taraf → u, f: iki kemiğin yönü, n: eklem ekseni */
    function ik(S, W, yon, a, b, u, f, n) {
      a1.copy(W).sub(S); let d = a1.length() || 1e-6; a1.divideScalar(d); d = sik(d, Math.abs(a - b) + .02, (a + b) * .9995); W.copy(S).addScaledVector(a1, d);
      a2.copy(yon).addScaledVector(a1, -yon.dot(a1)); if (a2.lengthSq() < 1e-8) a2.set(0, 0, 1).addScaledVector(a1, -a1.z); a2.normalize();
      const c = sik((a * a + d * d - b * b) / (2 * a * d), -1, 1), s = Math.sqrt(1 - c * c);
      u.copy(a1).multiplyScalar(c).addScaledVector(a2, s); f.copy(W).sub(S).addScaledVector(u, -a).normalize(); n.crossVectors(a2, a1);
    }
    // Silahın yönü (d) ve ön kolun yönünden (f) elin dönüşü: bilek bükülmeden kavrar. duz: boş el, ön kolun devamı
    function elDonusu(q, k, d, f, duz) {
      if (duz) { a4.copy(f); a3.copy(d).addScaledVector(f, -d.dot(f)).normalize(); }
      else { a3.copy(d); a4.copy(f).addScaledVector(d, -f.dot(d)); a5.copy(ASAGI).addScaledVector(d, d.y); a4.addScaledVector(a5, .30).normalize(); }
      a4.multiplyScalar(k.sx); a5.crossVectors(a4, a3); return q.setFromRotationMatrix(M4.makeBasis(a4, a3, a5));
    }
    /* Dirseğin yönü, omuzdan bileğe giden eksenle birlikte taşınır: el nereye giderse gitsin dirsek birden ters dönmez. REF: kolun açıkça durduğu yön; karşıtı gövdenin içidir, oraya el gidemez */
    const REF = { R: v3(-.68, -.25, .69).normalize(), L: v3(.68, -.25, .69).normalize() }, d1 = v3(), dq = new Q4(), dq2 = new Q4();
    function dirsekSakla(o, i, y, S, W, dy, gt) { d1.copy(W).sub(S).applyQuaternion(gt).normalize(); dy.applyQuaternion(gt).addScaledVector(d1, -dy.dot(d1)); if (dy.lengthSq() < 1e-6) dy.set(0, -1, -.3).addScaledVector(d1, d1.y + .3 * d1.z); dy.normalize().applyQuaternion(dq.setFromUnitVectors(d1, REF[y])); o[i + 7] = dy.x; o[i + 8] = dy.y; o[i + 9] = dy.z; }
    const dirsekOku = (v, o, i, y, S, W) => { d1.copy(W).sub(S).applyQuaternion(dq2.copy(G_.gog).invert()).normalize(); return v.set(o[i + 7], o[i + 8], o[i + 9]).applyQuaternion(dq.setFromUnitVectors(REF[y], d1)).applyQuaternion(G_.gog); };
    const PARMAK = {}; for (const y of ['L', 'R']) PARMAK[y] = [[y + 'Finger1', y + 'Hand', 62], [y + 'Finger11', y + 'Finger1', 74], [y + 'Finger0', y + 'Hand', 0], [y + 'Finger01', y + 'Finger0', 18]];
    const elH = (W, k, K, y, qt, G) => W.copy(k.tut).applyQuaternion(q2.copy(qt).multiply(K.rt[y + 'Tut'])).negate().add(G);        // kabzanın yerinden bileğin yeri

    /* Yazılan duruş → 56 sayı. Ellerin yeri göğse göre saklanır: gövde dönünce silah da döner */
    function derle(K, p, gizle) {
      const o = new Float64Array(N); p.kal.forEach((x, i) => { o[KAL + i] = x; });
      for (const [i, a] of [[KALD, p.kalD], [BEL, p.bel], [BAS, p.bas]]) a.forEach((x, j) => { o[i + j] = x * D; }); o[BASD] = p.basDon * D; o[OMUZ] = p.omuz * D;
      for (const [i, a] of [[AYL, p.L], [AYR, p.R]]) { const [x, z, ac = 0, kalk = 0, top = 0, yat = 0, diz = 0] = a; o.set([x, z, kalk, ac * D, top * D, yat * D, diz * D], i); }
      govde(K, o); const gt = G_.gog.clone().invert(), G = v3(), S = v3(), W = v3(), f = v3(), u = v3(), n = v3(), d = v3(), q = new Q4(), c = new Q4(), dy = v3();
      for (const [i, y, e] of [[SAG, 'R', p.sag], [SOL, 'L', p.sol]]) {
        const k = K[y], s = y === 'R' ? -1 : 1, dolu = y === 'R' ? K.S.sag : K.S.sol, dr = e.dirsek || [s * .55, -.75, -.4], uz = K.el[y === 'R' ? 'sag' : 'sol'], U = uz && uz.dip < -.2; G.fromArray(U && e.gU || e.g);
        a1.copy(G).sub(G_.gogP).applyQuaternion(gt).sub(k.omuz); o[i] = a1.x; o[i + 1] = a1.y; o[i + 2] = a1.z; dy.fromArray(dr).normalize(); d.fromArray(U && e.dU || e.d).normalize();
        omuzKur(K, o, y, c, S);
        if (e.dis) { a5.fromArray(e.dis).normalize(); if (y === 'L' && K.S.sol === 'kure' && a5.y > .5) a5.negate();   // yerde küre avucun üstünde durur
          a3.copy(d).addScaledVector(a5, -d.dot(a5)).normalize(); a4.crossVectors(a3, a5); q.setFromRotationMatrix(M4.makeBasis(a4, a3, a5)); }
        else { f.copy(G).sub(S).normalize(); for (let t = 0; t < 6; t++) { elDonusu(q, k, d, f, !dolu && !(gizle !== undefined && y === 'R')); ik(S, elH(W, k, K, y, q, G), dy, k.kol.a, k.kol.b, u, f, n); } }
        elH(W, k, K, y, q, G); dirsekSakla(o, i, y, S, W, dy, gt); q.premultiply(gt); o[i + 3] = q.x; o[i + 4] = q.y; o[i + 5] = q.z; o[i + 6] = q.w; o[i + 10] = e.kav === undefined || (e.cift && K.cift) ? 1 : e.kav;
      }
      o[CIFT] = p.sol.cift && K.cift ? 1 : 0; o[YER] = K.cift || 0; o[SAGS] = K.S.sag ? (gizle ? 0 : 1) : gizle === 0 ? 1 : 0; o[SOLS] = 1; o[KAY] = K.el.sag ? (p.sag.kay || 0) * K.kay : 0; o[GER] = p.sag.ger || 0;
      return o;
    }
    const duz = K => { for (let i = 1; i < K.length; i++) for (const j of [SAG + 3, SOL + 3]) { let s = 0; for (let c = 0; c < 4; c++) s += K[i][j + c] * K[i - 1][j + c]; if (s < 0) for (let c = 0; c < 4; c++) K[i][j + c] *= -1; } return K; };
    const durusu = (K, ad) => (K.poz[ad] = K.poz[ad] || derle(K, DUR[ad]));
    /* Saldırının eğrisi. Elinde tutmadığı takımın hareketini yapınca (kalkanlının fırlatması gibi) kullanılmayan kol kendi hazır duruşunda kalır */
    function saldiriKur(K, ad, tur, Q, iska, kritik) {
      const an = ad + '|' + tur + (iska ? 'i' : '') + (kritik ? 'k' : ''); if (K.hareket[an]) return K.hareket[an];
      const s = [Q.geri, Q.bekle, Q.atil, iska ? 0 : Q.durak + (kritik ? HA.kritik.durak : 0), Q.don * (iska ? HA.iska.don : 1)], b = [0]; s.forEach(x => b.push(b[b.length - 1] + x));
      const zaman = f => { const i = Math.min(4, Math.floor(f)); return b[i] + s[i] * (f - i); }, gizle = ad === 'firlat' ? 1 : K.S.yakinda && !Q.mermi ? 0 : undefined, haz = DUR[K.durus + 'H'];
      let l = SAL[ad].map(([f, p]) => [zaman(f), p]); if (iska) l = l.filter((x, i) => i === 0 || x[0] - l[i - 1][0] > 1e-3);
      const sagKal = ad === 'tekme' && K.durus !== 'sopa', yan = YAN[K.S.sol], solKal = sagKal || (ad === 'firlat' && K.durus !== 'tekel') || (ad === 'ciftSapla' && !K.S.sag) || (ad === 'yumruk' && K.S.sol) || (ad === 'tekItme' && yan);
      const H0 = sagKal || solKal ? derle(K, { ...haz, sol: yan || (haz.sol.cift ? { g: [.18, .57, .23], d: [-.4, .5, .6], kav: .5 } : haz.sol) }) : null;
      const Kk = duz(l.map(([, p]) => { const o = derle(K, p, gizle); if (sagKal) for (let c = SAG; c < SOL; c++) o[c] = H0[c]; if (solKal) { for (let c = SOL; c < CIFT; c++) o[c] = H0[c]; o[CIFT] = 0; } return o; }));
      const E = egriKur(l.map(x => x[0]), Kk); E.son = b[5]; E.bas = l[0][0]; E.cik = l[l.length - 1][0] - .35 * (l[l.length - 1][0] - b[4]); E.vur = Q.mermi ? b[2] : b[3];
      return (K.hareket[an] = E);
    }
    const TEK = ['tekItme'], hangi = (K, tur) => (tur === 'buyu' && K.S.sol && HANGI[K.durus].buyu[0] === 'itme' ? TEK : HANGI[K.durus][tur]);   // elinde küre varsa tek avuçla iter
    const surecKur = (K, ad, l) => (K.hareket[ad] = K.hareket[ad] || egriKur(l.map(x => x[0]), duz(l.map(x => derle(K, x[1])))));

    /* ───── Bir kişi ───── */
    function kur(K, malzeme, tohum = 1) {
      const nesne = new T.Group(), ic = new T.Group(), kem = K.kemik.map(e => { const b = new T.Bone(); b.name = e.ad; return b; }); nesne.add(ic);
      K.kemik.forEach((e, i) => { const b = kem[i], a = e.anne >= 0 ? K.kemik[e.anne] : null; if (a) { M4.copy(a.m).invert().multiply(e.m); kem[e.anne].add(b); } else { M4.copy(e.m); ic.add(b); } M4.decompose(b.position, b.quaternion, b.scale); });
      const ag = new T.SkinnedMesh(K.geo, malzeme); ag.bind(new T.Skeleton(kem, K.kemik.map(e => e.ters)), new T.Matrix4()); ag.frustumCulled = false; ic.add(ag); ag.boundingSphere = K.geo.boundingSphere.clone(); ag.boundingBox = K.geo.boundingBox.clone();
      const b = { K, nesne, ic, ag, son: null, hz: { a: 0, b: 0, t: -9 }, ky: 0, kalinti: null, no: Math.floor(tohum * 7) % 2, sonSal: null, sonT: null, yay: {}, plan: null };
      const D_ = {}, M_ = {}; for (const k in K.kisa) { D_[k] = new Q4(); M_[k] = new Q4(); }
      const kemik = k => kem[K.kisa[k]], tutP = kemik('RTut').position.clone(), KR = K.kisa.Kiris === undefined ? null : { k: kemik('Kiris'), o: kemik('Ok'), p: kemik('Kiris').position.clone() };
      const koy = (k, anne) => { M_[k].copy(D_[k]).multiply(K.r[k]); kemik(k).quaternion.copy(q1.copy(M_[anne]).invert()).multiply(M_[k]); };

      /* Duruş → kemikler */
      const S = v3(), W = v3(), U = v3(), F = v3(), NN = v3(), GR = v3(), DY = v3(), Qw = new Q4(), Qt = new Q4(), Qs = new Q4(), GS = v3(), HY = v3(), CY = v3(), CH = v3(), AY = { L: v3(), R: v3() }, FQ = { L: new Q4(), R: new Q4() }, BU = { L: v3(), R: v3() }, BF = { L: v3(), R: v3() }, TQ = { L: new Q4(), R: new Q4() }, KL = { L: v3(), R: v3() };
      function ayak(o, y, top) {                                                               // ayağın dönüşü ve bileğin yeri: en alçak noktası tam "kalkma" yüksekliğinde
        const i = y === 'L' ? AYL : AYR, k = K[y], x = o[i], z = o[i + 1], ac = o[i + 3], e = k.eklem, q = FQ[y], t = TQ[y], A = AY[y];
        acili(q, top, ac, o[i + 5]); t.copy(q).multiply(q1.setFromAxisAngle(X1, -sik(top, 0, 55 * D)));
        if (top > 0) { a1.set(e.x, 0, e.z).applyAxisAngle(Y1, ac); A.copy(e).applyQuaternion(q).negate(); A.x += x + a1.x; A.z += z + a1.z; A.y += k.bilek + e.y; }
        else { a1.set(0, 0, k.topuk).applyAxisAngle(Y1, ac); A.set(0, -k.bilek, k.topuk).applyQuaternion(q).negate(); A.x += x + a1.x; A.z += z + a1.z; }
        let en = a2.set(0, -k.bilek, k.topuk).applyQuaternion(q).y; en = Math.min(en, a2.set(e.x, -k.bilek, e.z).applyQuaternion(q).y);
        a3.copy(e).applyQuaternion(q); for (const u of [0, k.uc]) en = Math.min(en, a3.y + a2.set(0, -k.bilek - e.y, u).applyQuaternion(t).y);
        A.y = o[i + 2] - en;
      }
      function coz(o) {
        govde(K, o);
        // Bacaklar: arkada kalan ayağın topuğu kalkar, gerekirse kalça alçalır
        const dik = a1.set(0, 1, 0).applyQuaternion(G_.pel).y > .55; let al = 0;
        for (const y of ['L', 'R']) {
          const i = y === 'L' ? AYL : AYR, k = K[y], kl = KL[y].copy(K.y[y + 'Thigh']).sub(K.y.Pelvis).applyQuaternion(G_.pel).add(G_.pelP), en = k.bz * .9985; let top = o[i + 4];
          const eksik = () => { const A = AY[y], yt = Math.hypot(A.x - kl.x, A.z - kl.z); return kl.y - A.y - Math.sqrt(Math.max(0, en * en - yt * yt)) + Math.max(0, yt - en) * 2; };
          ayak(o, y, top);
          if (dik && eksik() > 0 && top >= 0 && o[i + 1] < kl.z) { let a = top, c = 58 * D; ayak(o, y, c); if (eksik() < 0) for (let n = 0; n < 11; n++) { const m = (a + c) / 2; ayak(o, y, m); if (eksik() > 0) a = m; else c = m; } ayak(o, y, c); }
          if (dik) al = Math.max(al, eksik());
        }
        al = Math.min(al, .14); if (al > 0) { G_.pelP.y -= al; G_.belP.y -= al; G_.gogP.y -= al; KL.L.y -= al; KL.R.y -= al; }
        D_.Pelvis.copy(G_.pel); M_.Pelvis.copy(G_.pel).multiply(K.r.Pelvis); kemik('Pelvis').quaternion.copy(M_.Pelvis); kemik('Pelvis').position.copy(G_.pelP);
        for (const y of ['L', 'R']) {
          const i = y === 'L' ? AYL : AYR, k = K[y].bac; DY.set(0, 0, 1).applyAxisAngle(Y1, sik(aci(o[i + 3] - o[KALD + 1]), -1.3, 1.3) * (dik ? .55 : .2) + o[i + 6]).applyQuaternion(G_.pel);
          ik(KL[y], W.copy(AY[y]), DY, k.a, k.b, U, F, NN); if (KL[y].y + k.a * U.y < DIZ) { dizYerde(KL[y], W, k.a, k.b, y === 'L' ? 1 : -1); ik(KL[y], W, DY, k.a, k.b, U, F, NN); } BU[y].copy(U); BF[y].copy(F);
          D_[y + 'Thigh'].copy(cerceve(q3, U, NN)).multiply(k.uT); D_[y + 'Calf'].copy(cerceve(q3, F, NN)).multiply(k.fT); D_[y + 'Foot'].copy(FQ[y]); D_[y + 'Toe0'].copy(TQ[y]);
          koy(y + 'Thigh', 'Pelvis'); koy(y + 'Calf', y + 'Thigh'); koy(y + 'Foot', y + 'Calf'); koy(y + 'Toe0', y + 'Foot');
        }
        D_.Spine.copy(G_.bel); koy('Spine', 'Pelvis'); D_.Spine1.copy(G_.gog); koy('Spine1', 'Spine');
        acili(D_.Head, o[BAS], o[BAS + 1], o[BAS + 2]).multiply(q1.setFromAxisAngle(Y1, o[BASD])); D_.Neck.copy(G_.gog).slerp(D_.Head, .45); koy('Neck', 'Spine1'); koy('Head', 'Neck');
        kol(o, 'R'); kol(o, 'L');
      }
      /* Diz yere girecekse (yatarken, diz çökerken) yana açılır. DY'yi değiştirir */
      const DIZ = .045;
      function dizYerde(S, W, a, b, yan) {
        a1.copy(W).sub(S); const dd = a1.length(); a1.divideScalar(dd); const c = sik((a * a + dd * dd - b * b) / (2 * a * dd), -1, 1), r = a * Math.sqrt(1 - c * c); if (r < .004) return;
        a3.set(0, 1, 0).addScaledVector(a1, -a1.y); const h = a3.length(); if (h < .05) return; a3.divideScalar(h);
        a2.copy(DY).addScaledVector(a1, -DY.dot(a1)).normalize(); a4.set(yan, 0, 0).applyQuaternion(G_.pel); a2.addScaledVector(a4, .20); a2.addScaledVector(a1, -a2.dot(a1)).addScaledVector(a3, -a2.dot(a3)).normalize();
        const sn = sik((DIZ - S.y - a1.y * a * c) / (r * h), -1, 1); DY.copy(a3).multiplyScalar(sn).addScaledVector(a2, Math.sqrt(1 - sn * sn));
      }
      function kol(o, y) {
        const i = y === 'R' ? SAG : SOL, k = K[y], sol = y === 'L', kt = K.rt[y + 'Tut'], dolu = !!K.el[sol ? 'sol' : 'sag'];
        omuzKur(K, o, y, D_[y + 'Clavicle'], S); koy(y + 'Clavicle', 'Spine1');
        GR.set(o[i], o[i + 1], o[i + 2]).add(k.omuz).applyQuaternion(G_.gog).add(G_.gogP); Qw.set(o[i + 3], o[i + 4], o[i + 5], o[i + 6]).normalize().premultiply(G_.gog);
        const cf = sol ? o[CIFT] : 0;
        if (cf > 0) {                                                                          // sol el sağ elin tuttuğu silahta: kabzanın öbür yerini kavrar
          const d = CY.set(0, 1, 0).applyQuaternion(Qs), hedef = CH.copy(GS).addScaledVector(d, o[YER]).add(b2.copy(K.ciftO).applyQuaternion(Qs)); F.copy(hedef).sub(S).normalize();
          for (let t = 0; t < 4; t++) { elDonusu(q4, k, d, F, false); elH(W, k, K, y, q4, hedef); ik(S, W, dirsekOku(DY, o, i, y, S, W), k.kol.a, k.kol.b, U, F, NN); }
          if (q4.dot(Qw) < 0) q4.set(-q4.x, -q4.y, -q4.z, -q4.w); GR.lerp(hedef, cf); Qw.slerp(q4, cf);
        }
        // Bilek en çok 28° yana kırılır; kalanı kabza avucun içinde döner
        let e = 0; const pay = 28 * D, silahli = dolu || cf > .5;
        for (let t = 0; t < 4; t++) {
          Qt.copy(Qw).multiply(q3.setFromAxisAngle(Z1, e)); elH(W, k, K, y, Qt, GR); ik(S, W, dirsekOku(DY, o, i, y, S, W), k.kol.a, k.kol.b, U, F, NN);
          if (t === 3 || !silahli) break;
          b1.set(0, 0, 1).applyQuaternion(Qt); HY.copy(k.parmak).applyQuaternion(Qt); b2.copy(F).addScaledVector(b1, -F.dot(b1)); const az = yum((b2.lengthSq() - .02) / .20); if (az <= 0) break; b2.normalize();
          const dl = Math.atan2(b3.crossVectors(HY, b2).dot(b1), HY.dot(b2)); e = sik(e + (dl - sik(dl, -pay, pay)) * az * yum((PI - Math.abs(dl)) / (55 * D)), -80 * D, 80 * D);   // yön belirsizleştikçe söner: el birden ters dönmez
        }
        D_[y + 'UpperArm'].copy(cerceve(q3, U, NN)).multiply(k.kol.uT); D_[y + 'Forearm'].copy(cerceve(q3, F, NN)).multiply(k.kol.fT); D_[y + 'Hand'].copy(Qt).multiply(kt);
        // Elin dönmesinin bir payını ön kol üstlenir (dirsekte burkulma olmaz)
        q3.copy(D_[y + 'Forearm']).invert().multiply(D_[y + 'Hand']); const bur = aci(2 * Math.atan2(q3.x * k.kol.f.x + q3.y * k.kol.f.y + q3.z * k.kol.f.z, q3.w));
        D_[y + 'Forearm'].multiply(q3.setFromAxisAngle(k.kol.f, sik(bur, -2.4, 2.4) * .55));
        koy(y + 'UpperArm', y + 'Clavicle'); koy(y + 'Forearm', y + 'UpperArm'); koy(y + 'Hand', y + 'Forearm');
        const t = kemik(y + 'Tut'), H_ = M_[y + 'Hand']; t.quaternion.copy(q1.copy(H_).invert()).multiply(Qw); t.scale.setScalar(Math.max(.001, o[sol ? SOLS : SAGS])); if (!sol) t.position.set(0, o[KAY], 0).applyQuaternion(t.quaternion).add(tutP);
        if (sol && KR) {                                                                       // kiriş ve ok: çekerken sağ elde, bırakınca yerinde
          const g = o[GER]; a1.copy(k.tut).applyQuaternion(D_.LHand).add(W); a2.copy(GS).sub(a1).applyQuaternion(q1.copy(Qw).invert()); KR.k.position.copy(KR.p).lerp(a2, sik(g));
          KR.o.position.copy(KR.k.position); KR.o.quaternion.setFromUnitVectors(Z1, a1.copy(KR.k.position).negate().normalize()); KR.o.scale.setScalar(sik((g - .55) * 6, .001, 1));
        }
        if (!sol) { Qs.copy(Qw); GS.copy(k.tut).applyQuaternion(D_.RHand).add(W); }            // kabzanın gerçek yeri (kol yetişmediyse silah eldedir)
        // Parmaklar
        const kv = o[i + 10], p = sol ? -1 : 1, sar = !k.aci ? 0 : sol ? (dolu ? 1 : sik(cf)) : sik(o[SAGS]); PARMAK[y].forEach((f, j) => { D_[f[0]].copy(D_[f[1]]).multiply(q3.setFromAxisAngle(k.bas, p * (sar ? kar(f[2], k.aci[j], sar) : f[2]) * D * kv)); koy(f[0], f[1]); });
      }

      /* Etek ve pelerin: sarkaç. Kök gidince ağırlık arkada kalır, yayla geri gelir */
      function sarkac(ad, anne, uz, k, c, en, dt, d) {
        const s = b.yay[ad] || (b.yay[ad] = { p: v3(), h: v3(), var: false }), q = D_[anne], P0 = anne === 'Pelvis' ? G_.pelP : G_.gogP; const yon = b.sarkY[ad];
        a1.copy(K.y[ad]).sub(K.y[anne]).applyQuaternion(q).add(P0); a2.copy(yon).applyQuaternion(q); const dik = sik(q3.copy(q).dot(q3) && a3.set(0, 1, 0).applyQuaternion(q).y); a4.copy(a2).lerp(ASAGI, .55 * dik).normalize();
        const ky = d.yaw + b.ky; a5.copy(a1).addScaledVector(a4, uz).applyAxisAngle(Y1, ky); a5.x += d.x / d.boy; a5.z += d.z / d.boy;     // ağırlığın durmak istediği yer (dünya, model birimi)
        if (!s.var || !(dt >= 0) || dt > .3 || s.p.distanceTo(a5) > .6) { s.p.copy(a5); s.h.set(0, 0, 0); s.var = true; }
        for (let n = Math.ceil(dt / .012), h = dt / Math.max(1, n); n > 0; n--) { b1.copy(a5).sub(s.p).multiplyScalar(k).addScaledVector(s.h, -c); s.h.addScaledVector(b1, h); s.p.addScaledVector(s.h, h); }
        b1.copy(s.p); b1.x -= d.x / d.boy; b1.z -= d.z / d.boy; b1.applyAxisAngle(Y1, -ky).sub(a1).normalize().applyQuaternion(q2.copy(q).invert());   // anne kemiğin ekseninde yön
        if (ad === 'Pelerin') b1.z = Math.min(b1.z, yon.z + .02);                              // sırta girmesin
        b1.normalize(); q3.setFromUnitVectors(yon, b1); const a = 2 * Math.acos(sik(Math.abs(q3.w))); if (a > en) q3.slerp(q2.identity(), 1 - en / a);
        D_[ad].copy(q).multiply(q3); koy(ad, anne);
      }
      /* Etek parçaları: açı = kalçaya göre öne (+) / arkaya (−). Öndeki, öne en çok çıkan uyluğun; arkadaki, en geride kalanın önünde / arkasında durur; diz altı kendi ağırlığıyla sarkar ama baldırın içine girmez. Sarkacın gecikmesi üstüne biner */
      const oneAci = u => Math.atan2(u.z, -u.y), buy = (p, q, s) => .5 * (p + q + Math.sqrt((p - q) * (p - q) + s * s)), kuc = (p, q, s) => .5 * (p + q - Math.sqrt((p - q) * (p - q) + s * s)), UA = { L: 0, R: 0 }, CA = { L: 0, R: 0 }, BA = { L: 0, R: 0 }, YA = { L: 0, R: 0 };
      const U0 = { L: oneAci(K.L.bac.u), R: oneAci(K.R.bac.u) }, B0 = { L: oneAci(K.L.bac.f), R: oneAci(K.R.bac.f) }, YON = ['L', 'R'], ES = .09, KOM = .72;   // KOM: öbür bacağın çektiği pay
      let UST = 1, ILERI = 0; const egim = (f, u) => u * (Math.sin(f) * ILERI - Math.cos(f) * UST);
      const yerde = (f, h, u, s) => { const r = s > 0 ? K.kum.on : -K.kum.arka, A = u * ILERI + r * UST, B = -u * UST + r * ILERI, c = -h / Math.hypot(A, B); if (c <= -1) return f; const f0 = Math.atan2(A, B), en = Math.acos(Math.min(1, c)); return f0 + sik(aci(f - f0), -en, en); };   // parçanın ucu (h: menteşenin yüksekliği, u: boyu, s: ön / arka) yerin altına inmez
      function etekler() {
        q4.copy(G_.pel).invert(); a1.set(0, -1, 0).applyQuaternion(D_.Etek).applyQuaternion(q4); const e = oneAci(a1), ey = Math.asin(sik(a1.x, -1, 1));
        UST = a1.set(0, 1, 0).applyQuaternion(G_.pel).y; ILERI = a1.set(0, 0, 1).applyQuaternion(G_.pel).y;
        for (const y of YON) { a1.copy(BU[y]).applyQuaternion(q4); UA[y] = oneAci(a1) - U0[y]; YA[y] = Math.asin(sik(a1.x, -1, 1)); a1.copy(BF[y]).applyQuaternion(q4); BA[y] = aci(oneAci(a1) - B0[y]); a1.copy(BU[y]).multiplyScalar(K[y].bac.a).addScaledVector(BF[y], K[y].bac.b * .8).applyQuaternion(q4); CA[y] = Math.min(UA[y], aci(oneAci(a1) - U0[y])); }   // CA: kalçadan baldırın altına
        for (const y of YON) {
          const z = y === 'L' ? 'R' : 'L', yn = YA[y] * .6 + ey * .5, on = buy(buy(UA[y], KOM * UA[z], ES), e, ES), ar = Math.max(-1.25, kuc(kuc(CA[y], KOM * CA[z], ES), e, ES)), onA = buy(buy(BA[y], KOM * BA[z], ES), kar(on, e, .7), ES), arA = Math.max(ar - .30, kuc(kuc(BA[y], BA[z], ES), kar(ar, e, .5), ES));
          const h = KL[y].y, u = K[y].bac.a, uA = Math.max(.05, K.y[y + 'Calf'].y - K.kum.dip), on2 = yerde(on, h, u, 1), ar2 = yerde(ar, h, u, -1);
          parca('EtO' + y, on2, yn, 'Pelvis'); parca('EtO' + y + 'A', yerde(onA, h + egim(on2, u), uA, 1), yn, 'EtO' + y); parca('EtA' + y, ar2, yn, 'Pelvis'); parca('EtA' + y + 'A', yerde(arA, h + egim(ar2, u), uA, -1), yn, 'EtA' + y);
        }
      }
      const parca = (ad, on, yn, anne) => { D_[ad].copy(G_.pel).multiply(q2.setFromAxisAngle(X1, -on)).multiply(q3.setFromAxisAngle(Z1, yn)); koy(ad, anne); };
      b.sarkY = {}; for (const ad of ['Etek', 'Pelerin']) b.sarkY[ad] = v3(0, 1, 0).applyQuaternion(K.r[ad]);

      /* Beklerken: nefes, ağırlık aktarma, bakınma, arada silahını tartma. guc: 0 kıpırdamaz … 2,1 çok */
      function bekle(o, t, kisi, guc) {
        if (guc <= 0) return; const Kk = HA.kisilik[kisi] || HA.kisilik.savasci, g = guc / 2.1, f = tohum * 2.4, s = tohum * 13.7;
        const n = Math.sin(2 * PI * t / (Kk.ritim * .8) + f), ag = H.gezin(t, s + 3, Kk.ritim * 1.7, .1), bk = H.gezin(t, s + 41, Kk.bakma, .35), eg = H.gezin(t, s + 11, Kk.ritim * 1.4, .3), y = Kk.yana / 2, d = 2 * PI * t / Kk.ritim;
        o[KAL] += .020 * g * y * ag; o[KAL + 1] += -.004 * g * (1 + n) - .008 * g * Math.abs(ag); o[KAL + 2] += .006 * g * Kk.sal * Math.sin(d * .5 + f);
        o[KALD + 2] -= 3.6 * D * g * y * ag; o[KALD + 1] += 4 * D * g * ag; o[BEL + 2] += 5 * D * g * y * ag; o[BEL + 1] += Kk.bak * D * g * .55 * bk; o[BEL] += D * g * (-1.8 * n + 3.2 * Kk.sal * eg);
        o[OMUZ] += 2.4 * D * g * n; o[BAS + 1] += Kk.bak * D * g * 1.9 * bk; o[BAS] += D * g * (4 * eg - 1.2 * n); o[BAS + 2] += 3 * D * g * ag;
        for (const [i, z] of [[SAG, 0], [SOL, 1.7]]) { o[i] += .006 * g * Math.sin(d * .7 + z + f); o[i + 1] += .007 * g * Math.sin(2 * PI * t / (Kk.ritim * .8) + f - .7 - z * .2); o[i + 2] += .010 * g * Math.sin(d * .55 + z * 2 + f); }
        const per = 7 + 3 * Math.abs(Math.sin(s)), m = (t + s) / per, u = (m - Math.floor(m)) * per / 1.1; if (u < 1 && Math.sin(Math.floor(m) * 91.7 + s) > -.3) { const h = Math.sin(PI * u) ** 2 * g; o[SAG + 1] += .045 * h; o[SAG + 2] += .02 * h; o[BAS] += 5 * D * h; o[BAS + 1] -= 7 * D * h; }   // silahına bakıp tartar
      }
      /* Hasar: itildiği yöne savrulur, baş gecikir, arka ayağı bir adım kayar. d: itilme yönü (modele göre) */
      function darbe(o, u, T, dx, dz, s) {
        s = .35 + .85 * s; const k = u / T, vur = Math.min(1, u / .05), son = (1 - k) * (1 - k), sal = vur * son * Math.cos(PI * 1.7 * Math.pow(k, .8)), gec = u < .045 ? 0 : Math.min(1, (u - .045) / .06) * son * Math.cos(PI * 1.7 * Math.pow(Math.max(0, k - .05), .8)), it = vur * (1 - yum((k - .25) / .7));
        o[KAL] += .058 * s * dx * it; o[KAL + 2] += .058 * s * dz * it; o[KAL + 1] -= .036 * s * vur * (1 - yum((k - .2) / .6));
        o[KALD] += 7 * D * s * dz * sal; o[KALD + 2] -= 7 * D * s * dx * sal; o[BEL] += 19 * D * s * dz * sal; o[BEL + 2] -= 17 * D * s * dx * sal; o[BEL + 1] += 14 * D * s * sal * (dz < 0 ? 1 : -1);
        o[BAS] += 24 * D * s * dz * gec - 9 * D * s * dz * vur * son * (1 - Math.min(1, u / .1)); o[BAS + 2] -= 20 * D * s * dx * gec; o[BAS + 1] += 13 * D * s * gec;
        for (const [i, y] of [[SAG, -1], [SOL, 1]]) { o[i] += y * .055 * s * gec - .035 * s * dx * sal; o[i + 1] += .050 * s * gec; o[i + 2] -= .050 * s * dz * sal; }
        const i = (dz < 0 ? o[AYL + 1] < o[AYR + 1] : o[AYL + 1] > o[AYR + 1]) ? AYL : AYR, g = yum((u - .03) / .15) * (1 - yum((k - .55) / .33)); o[i] += .055 * s * dx * g; o[i + 1] += .070 * s * dz * g; o[i + 2] += .07 * s * 4 * .3 * g * (1 - g); o[i + 4] += 0;
      }
      /* Iskada kaçınma: yana ve geriye esner, dış ayağa basar */
      function kacin(o, u, yon) {
        const k = u / HA.kacin.sure, g = yum(k / .28) * (1 - yum((k - .45) / .55)), y = yon >= 0 ? 1 : -1, i = y > 0 ? AYL : AYR;
        o[KAL] += .100 * y * g; o[KAL + 1] -= .060 * g; o[KAL + 2] -= .040 * g; o[KALD + 2] -= 6 * D * y * g; o[BEL + 2] -= 21 * D * y * g; o[BEL] -= 13 * D * g; o[BEL + 1] += 16 * D * y * g; o[BAS + 2] -= 8 * D * y * g;
        o[SAG + 1] += .05 * g; o[SOL + 1] += .05 * g; o[SAG + 2] += .03 * g; o[SOL + 2] += .04 * g; o[i] += .075 * y * g; o[i + 2] += .10 * g * (1 - g);
      }
      /* Koşu: adımlar yolun başında planlanır, basan ayak dünyada yerinden kıpırdamaz */
      function planKur(d) {
        const Y = d.yuru.Y, B = d.boy, A = AYAR.kosu, s = b.son || durusu(K, K.durus), L = Y.boy, n = Math.max(2, Math.round(L / (A.adim * B)) + 1), don = (x, z, y) => [x * Math.cos(y) + z * Math.sin(y), z * Math.cos(y) - x * Math.sin(y)];
        const p0 = H.yolYeri(Y, 0), p1 = H.yolYeri(Y, L), bs = durusu(K, K.durus + (d.sira ? 'H' : '')), aa = d.yuru.a, yer = (o, i, p, y) => { const [x, z] = don(o[i] * B, o[i + 1] * B, y); return { x: p.x + x, z: p.z + z, y: y + o[i + 3] }; };
        const F = { [AYL]: [{ ...yer(s, AYL, p0, aa), b: -1 }], [AYR]: [{ ...yer(s, AYR, p0, aa), b: -1 }] }, ilk = Math.cos(p0.yon) * (F[AYL][0].z - p0.z) + Math.sin(p0.yon) * (F[AYL][0].x - p0.x) < Math.cos(p0.yon) * (F[AYR][0].z - p0.z) + Math.sin(p0.yon) * (F[AYR][0].x - p0.x) ? 0 : 1, inis = [];
        for (let i = 1; i <= n; i++) {                                                         // geride duran ayak başlar
          const k = (i + ilk) % 2 ? AYL : AYR, e = F[k], once = e[e.length - 1]; let h;
          if (i >= n - 1) h = yer(bs, k, p1, p1.yon); else { const u = i * L / (n - 1), p = H.yolYeri(Y, u), [x, z] = don((k === AYL ? .046 : -.046) * B, 0, p.yon); h = { x: p.x + x, z: p.z + z, y: p.yon + (k === AYL ? 4 : -4) * D }; }
          const g = Math.min(i, n - 1) * L / (n - 1), onc = Math.max(0, i - 2) * L / (n - 1); h.b = i === n ? L * .995 : Math.max(g - A.on * B, Math.min(L * .3, g * .5)); h.a = i === 1 ? 0 : Math.min(onc + A.arka * B, h.b - .25 * B); if (i === 2) h.a = Math.min(h.a, L * .35); if (once.b > h.a) h.a = once.b;
          e.push(h); inis.push({ s: h.b, y: k === AYL ? 1 : -1 });
        }
        return { F, inis, Y };
      }
      function kos(o, t, d, w) {
        const pl = b.plan, s = w.s, B = d.boy, A = AYAR.kosu, c = Math.cos(d.yaw), sn = Math.sin(d.yaw); let i = 0; while (i < pl.inis.length && pl.inis[i].s <= s) i++;
        const a = i ? pl.inis[i - 1] : { s: 0, y: -pl.inis[0].y }, z = pl.inis[Math.min(i, pl.inis.length - 1)], f = z.s > a.s ? sik((s - a.s) / (z.s - a.s)) : 1, sal = a.y * Math.cos(PI * f) * (1 - yum((s - pl.Y.boy + .60 * B) / (.45 * B)));
        const gc = yum((t - d.yuru.t) / .14) * (1 - yum((t - d.yuru.t - pl.Y.sure + .2) / .2)); b.kosGuc = gc;
        o[KAL] = kar(o[KAL], -.012 * a.y * Math.cos(PI * f), gc); o[KAL + 1] = kar(o[KAL + 1], -.034 - A.sek * Math.cos(2 * PI * (f - .25)), gc); o[KAL + 2] = kar(o[KAL + 2], .012, gc);
        o[KALD] = kar(o[KALD], A.egim * D, gc); o[KALD + 1] = kar(o[KALD + 1], -9 * D * sal, gc); o[KALD + 2] = kar(o[KALD + 2], 2.5 * D * a.y * Math.sin(PI * f), gc);
        o[BEL] = kar(o[BEL], 5 * D, gc); o[BEL + 1] = kar(o[BEL + 1], 20 * D * sal, gc); o[BEL + 2] = kar(o[BEL + 2], -2 * D * a.y * Math.sin(PI * f), gc); o[BAS] = kar(o[BAS], 4 * D, gc); o[BAS + 1] = kar(o[BAS + 1], 0, gc);
        for (const [j, y] of [[SAG, 1], [SOL, -1]]) { const bos = !K.el[j === SAG ? 'sag' : 'sol'], g = (bos ? .115 : .060) * sal * y; o[j + 2] += gc * (g + (bos ? .03 : .01)); o[j + 1] += gc * ((bos ? .05 : .035) + (bos ? .06 : .02) * sal * y); }
        for (const k of [AYL, AYR]) {
          const F_ = pl.F[k]; let m = 0; while (m < F_.length - 1 && s >= F_[m + 1].a && !(m + 1 === 1 && s <= 0)) m++;
          let p = F_[m], x = p.x, zz = p.z, y = p.y, kk = 0, top = 0;
          const h = m ? sik((s - p.a) / Math.max(1e-6, p.b - p.a)) : 1;
          if (m && h < 1) { const q = F_[m - 1], g = kar(h, yum(h), .55); x = kar(q.x, p.x, g); zz = kar(q.z, p.z, g); y = q.y + aci(p.y - q.y) * g; const son = m === F_.length - 1, ilkA = m === 1; kk = A.kalk * (son || ilkA ? .62 : 1) * Math.sin(PI * Math.pow(h, son ? 1 : .8)) * yum(h * 5 + .2); top = (ilkA ? 30 : 34) * D * (1 - yum(h / .5)) * (ilkA ? Math.min(1, h * 8) : 1) + 38 * D * Math.sin(PI * sik(h / .7)) * (son ? .6 : 1) - 13 * D * Math.sin(PI * sik((h - .6) / .4)); }
          else if (m < F_.length - 1) { const u = F_[m + 1].a - s, ilk0 = m === 0; top = (ilk0 ? 0 : 34 * D * (1 - yum(u / (.17 * B)))); }
          x = (x - d.x) / B; zz = (zz - d.z) / B; o[k] = x * c - zz * sn; o[k + 1] = zz * c + x * sn; o[k + 2] = kk; o[k + 3] = aci(y - d.yaw); o[k + 4] = top; o[k + 5] = 0; o[k + 6] = 0;
        }
      }
      /* Yerinde dönerken ayaklar sırayla kalkıp basar, baş önden döner */
      function yerindeDon(o, t, d) {
        const n = d.don, u = sik((t - n.t) / n.s), f = aci(n.b - n.a); if (Math.abs(f) < .02 || u >= 1) return;
        for (const [i, k] of [[AYL, f > 0 ? 0 : 1], [AYR, f > 0 ? 1 : 0]]) { const w = yum((u - k * .5) / .5), y = aci(n.a + f * w - d.yaw), c = Math.cos(y), s = Math.sin(y), x = o[i], z = o[i + 1]; o[i] = x * c + z * s; o[i + 1] = z * c - x * s; o[i + 3] += y; o[i + 2] += Math.min(.05, Math.abs(f) * .05) * 4 * w * (1 - w); }
        const kl = aci(n.a + f - d.yaw); o[BAS + 1] += sik(kl, -1, 1) * .55 * Math.sin(PI * u); o[BEL + 1] -= sik(kl, -1, 1) * .18 * Math.sin(PI * u);
      }

      /* ───── Bir an: katmanlar üst üste ───── */
      const O = new Float64Array(N), Tm = new Float64Array(N), dd = { x: 0, z: 0, yaw: 0, boy: 1 };
      b.kare = (t, d) => {
        const dt = b.sonT === null ? 0 : t - b.sonT; b.sonT = t; const az = !!d.azalt, hd = d.sira || d.saldiri ? 1 : 0;
        const hz = () => b.hz.a + (b.hz.b - b.hz.a) * yum((t - b.hz.t) / AYAR.gecis); if (b.hz.b !== hd) b.hz = { a: hz(), b: hd, t: az ? -9 : t };
        const h = az ? hd : hz(); kat(O, durusu(K, K.durus), durusu(K, K.durus + 'H'), h);
        if (h > 0 && h < 1 && b.hz.b) { const s = Math.sin(PI * h); O[KAL + 1] -= .012 * s; O[BEL] -= 5 * D * s; O[SAG + 1] += .02 * s; }        // sırası gelen toparlanıp doğrulur
        bekle(O, t, d.kisi, az ? 0 : d.guc || 0);
        let ayaksiz = false; const yr = d.yuru && !az ? H.yuru(t - d.yuru.t, d.yuru.Y) : null;
        if (yr) { if (!b.plan || b.plan.yr !== d.yuru) { b.plan = planKur(d); b.plan.yr = d.yuru; } kos(O, t, d, yr); ayaksiz = true; } else b.plan = null;
        if (d.saldiri && !az) {
          const s = d.saldiri, Q = s.Q; if (b.sonSal !== s) { b.sonSal = s; b.no++; const tur = Object.keys(HA.saldiri).find(x => HA.saldiri[x] === Q) || 'yakin', l = s.ad ? [s.ad] : hangi(K, tur); b.savruk = SAVRUK[l[b.no % l.length]] || 0; b.E = saldiriKur(K, l[b.no % l.length], tur, Q, s.iska, s.kritik); }
          const E = b.E, u = t - s.t - (s.kay || 0);   // kay: vuruş anındaki donma (sahne.js verir)
          if (u >= 0 && u < E.son) {
            const on = yum(u / .16) * yum((E.son - u) / .2); egriOku(E, u + .045 * on, Tm, 0, BAS); egriOku(E, u + .02 * on, Tm, BAS, SAG); egriOku(E, u, Tm, SAG, AYL); egriOku(E, u + .03 * on, Tm, AYL, N); birimQ(Tm, SAG + 3); birimQ(Tm, SOL + 3);   // önce kalça, sonra bel, en son kol
            const w = u < E.cik ? yum(u / E.bas) : 1 - yum((u - E.cik) / (E.son - E.cik)); kat(O, O, Tm, w);
            if (s.kritik) { const g = Math.exp(-(((u - E.vur) / .12) ** 2)); O[KAL + 1] -= .02 * g; O[BEL] += 7 * D * g; }
            if (s.iska && !Q.mermi) { const g = Math.sin(PI * yavas(sik((u - E.vur) / (E.son - E.vur)))); O[KAL + 2] += .035 * g; O[KAL] += .02 * g; O[BEL] += 9 * D * g; O[BEL + 2] -= 7 * D * g; }      // boşa giden vuruş sendeletir
          }
        }
        if (d.darbe && !az) { const T_ = HA.darbe.sure, u = t - d.darbe.t - (d.darbe.kay || 0), c = Math.cos(d.yaw), s = Math.sin(d.yaw), [x, z] = d.darbe.d; if (u >= 0 && u < T_) darbe(O, u, T_, x * c - z * s, z * c + x * s, d.darbe.s || 1); }
        if (d.kacin && !az) { const u = t - d.kacin.t; if (u >= 0 && u < HA.kacin.sure) kacin(O, u, d.kacin.yon); }
        if (d.olum) {
          const l = aci(Math.atan2(d.olum.d[0], d.olum.d[1]) - d.yaw), one = Math.cos(l) > 0, E = surecKur(K, one ? 'one' : 'arka', one ? OLUM.one : OLUM.arka), u = az ? 99 : t - d.olum.t; b.yatan = one;
          egriOku(E, u, Tm, 0, N); Tm[KAL + 1] += K.yat[one ? 'one' : 'arka'] * yum((u - .45) / .30); birimQ(Tm, SAG + 3); birimQ(Tm, SOL + 3); kat(O, O, Tm, yum(u / .14)); b.ky = aci(one ? l : l - PI) * yum(u / .55); b.kyK = b.ky;
        } else if (d.kalk && !az && t - d.kalk.t < AYAR.kalk) {
          const u = t - d.kalk.t, n = b.yatan ? 'one' : 'arka', E = surecKur(K, 'kalk' + n, KALK[n]); egriOku(E, u, Tm, 0, N); Tm[KAL + 1] += K.yat[n] * (1 - yum(u / .35)); birimQ(Tm, SAG + 3); birimQ(Tm, SOL + 3); kat(O, O, Tm, 1 - yum((u - .72) / (AYAR.kalk - .72))); b.ky = (b.kyK || 0) * (1 - yum((u - .3) / .7));
        } else b.ky = 0;
        if (b.kalinti) { const k = az ? 1 : yum((t - b.kalinti.t) / b.kalinti.s); if (k >= 1) b.kalinti = null; else kat(O, b.kalinti.o, O, k, ayaksiz); }
        if (d.don && !yr && !az) yerindeDon(O, t, d);
        (b.son = b.son || new Float64Array(N)).set(O); ic.rotation.y = b.ky; coz(O);
        dd.x = d.x || 0; dd.z = d.z || 0; dd.yaw = d.yaw || 0; dd.boy = d.boy || 1; sarkac('Etek', 'Pelvis', .26, 130, 10, 26 * D, dt, dd); etekler(); sarkac('Pelerin', 'Spine1', .32, 85, 7.5, 55 * D, dt, dd);
      };
      b.devret = (t, s) => { if (b.son) b.kalinti = { t, s, o: new Float64Array(b.son) }; };
      b.sonraki = tur => { const l = hangi(K, tur); return l[(b.no + 1) % l.length]; };
      b.yer = (ne, v) => { const k = kemik(ne === 'sol' || ne === 'ucSol' ? 'LTut' : 'RTut'); k.updateWorldMatrix(true, false); return (ne === 'uc' ? v.copy(K.uc) : ne === 'ucSol' ? v.copy(K.ucSol) : v.set(0, 0, 0)).applyMatrix4(k.matrixWorld); };
      b.kemik = kemik; b.at = () => { ag.skeleton.dispose(); };
      return b;
    }
    /* Gövdenin malzemesine metal ve ışık payı (aTur) */
    const MALZ = {
      v: s => s.replace('#include <common>', 'attribute float aTur;\nvarying float vTur;\n#include <common>').replace('#include <begin_vertex>', '#include <begin_vertex>\nvTur=aTur;'),
      f: s => 'varying float vTur;\nuniform vec3 uParla;\n' + s.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nfloat metalP=clamp(1.-abs(vTur-1.),0.,1.),parlaP=clamp(vTur-1.,0.,1.);roughnessFactor=mix(roughnessFactor,.38,metalP);').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor=mix(metalnessFactor,.55,metalP);').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=uParla*parlaP*(.35+vColor.rgb*1.4);')
    };
    return { kalip, kur, MALZ, parla: sinif => new T.Color((SINIF[sinif] || {}).parla || '#ffffff') };
  };
  Object.assign(kok.ISKELET, { SINIF, ESYA, AYAR, DUR, SAL, HANGI, KANAL: { KAL, KALD, BEL, BAS, SAG, SOL, AYL, AYR, N } });
})(typeof window !== 'undefined' ? window : globalThis);
