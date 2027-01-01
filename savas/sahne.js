/* 3D savaş alanı: sahne, askerler ve piyonlar (R8 2. iş, 3. adım, 2026-12-28). store'u ve ağı bilmez: kim nerede, kim öldü,
   sıra kimde hepsi kisiler() ile verilir; sahne eski hâlle yenisi arasındaki farkı oynatır (yürüme, düşme, kalkma, can sayısı).
   Hesaplar altigen.js, hakem.js ve hareket.js'ten; dosyasında kemik olan askerlerin duruşu iskelet.js'ten (eldekiler: ac('silahlar')).

   const s = savasSahne(THREE, tuval, sec)
     sec = { etiket: adların konacağı katman (div), ac: ad => Promise(gltf), doku: ad => Promise(resmin adresi), resim: src => src, azalt: () => hareket azaltma açık mı,
             asker3d: false ise herkes resimli piyon, olay: { altigen(k), kisi(id), olcu(o), koptu() } }
   s.yer(YERLER.zindan) → Promise · s.kisiler(liste) · s.isaret({ gezi, benim }) · s.gozler(ids ya da null: hepsi açık)
   s.oynat({ ne: 'vur' / 'hasar', id, hedef }) · s.kamera(id) · s.ekran(id) → [x, y] · s.boyut() · s.altBosluk(px) · s.calis(ac) · s.kapat()
   liste = [{ id, k: 'q,r', ad, model, img, renk, dusman, ben, hedef, simdi, olu, gizli, can, max, yr }]  (can / max null: bilinmiyor) */
(function (kok) {
  'use strict';
  const HX = kok.HX, HK = kok.HAKEM, H = kok.HAREKET, A = H.AYAR, yum = H.yum, PI = Math.PI, D = PI / 180;
  // kisi: beklerken nasıl durduğu (hareket.js) · yakin / uzak: dibindekine ve uzaktakine nasıl vurduğu (hareket.js saldiri) · mermi: ne attığı · silah: elindeki (hakem.js VURUS; sesi ve kıvılcımı ondan) · isik: büyüsünün rengi · boy: sahne birimi (5 ft = 1,5)
  const MODEL = {
    fighter:   { kisi: 'savasci', boy: 1.85, silah: 'kilic', yakin: 'yakin', uzak: 'firlat', mermi: 'mizrak' },
    paladin:   { kisi: 'savasci', boy: 1.95, silah: 'kilic', yakin: 'agir',  uzak: 'firlat', mermi: 'mizrak' },
    barbarian: { kisi: 'ork',     boy: 1.95, silah: 'balta', yakin: 'agir',  uzak: 'firlat', mermi: 'balta' },
    rogue:     { kisi: 'hirsiz',  boy: 1.7, silah: 'hancer',  yakin: 'hizli', uzak: 'firlat', mermi: 'hancer' },
    monk:      { kisi: 'kesis',   boy: 1.75, silah: 'sopa', yakin: 'hizli', uzak: 'firlat', mermi: 'hancer' },
    ranger:    { kisi: 'hirsiz',  boy: 1.8, silah: 'hancer',  yakin: 'hizli', uzak: 'menzil', mermi: 'ok' },
    wizard:    { kisi: 'buyucu',  boy: 1.95, silah: 'sopa', yakin: 'yakin', uzak: 'buyu', isik: '#8fb0ff' },
    sorcerer:  { kisi: 'buyucu',  boy: 1.9, silah: 'yumruk',  yakin: 'yakin', uzak: 'buyu', isik: '#ff8a3c' },
    warlock:   { kisi: 'buyucu',  boy: 1.95, silah: 'yumruk', yakin: 'yakin', uzak: 'buyu', isik: '#b56bff' },
    cleric:    { kisi: 'kesis',   boy: 1.85, silah: 'topuz', yakin: 'yakin', uzak: 'buyu', isik: '#ffdc7a' },
    druid:     { kisi: 'buyucu',  boy: 1.95, silah: 'sopa', yakin: 'yakin', uzak: 'buyu', isik: '#8fe36b' },
    bard:      { kisi: 'hirsiz',  boy: 1.8, silah: 'hancer',  yakin: 'hizli', uzak: 'buyu', isik: '#ff8fc8' },
    ork:       { kisi: 'ork',     boy: 1.95, silah: 'balta', yakin: 'yakin', uzak: 'firlat', mermi: 'mizrak' },
    haydut:    { kisi: 'hirsiz',  boy: 1.8, silah: 'hancer',  yakin: 'hizli', uzak: 'menzil', mermi: 'ok' },
    goblin:    { kisi: 'hirsiz',  boy: 1.35, silah: 'hancer', yakin: 'hizli', uzak: 'menzil', mermi: 'ok' },
    iskelet:   { kisi: 'savasci', boy: 1.75, silah: 'kilic', yakin: 'yakin', uzak: 'menzil', mermi: 'ok' },
    kurt:      { kisi: 'hayvan',  boy: 1.0, silah: 'pence',  yakin: 'hizli', uzak: 'hizli' }
  };
  /* Sesler (site çalar: ses/v-<ad>.mp3, araclar/vurus_sesi.py). SAVUR: silah havada; sonra değdiği türün sesi; kritikte üstüne bir kat daha (öldürende ek ses yok: kullanıcının kararı) */
  const SAVUR = { hancer: 'savur-hafif', yumruk: 'savur-hafif', pence: 'savur-hafif', balta: 'savur-agir', buyukkilic: 'savur-agir' }, EZER = new Set(['topuz', 'sopa', 'yumruk', 'pence']), DELER = new Set(['ok', 'mizrak']), BUYULU = new Set(['ates', 'buz', 'simsek', 'buyu']);
  const SESLER = ['savur-hafif', 'savur', 'savur-agir', 'yay', 'arbalet', 'buyu-cik', 'cik-ates', 'cik-buz', 'cik-simsek', ...HK.VURUS.filter(v => v !== 'arbalet'), 'kritik', 'dus', 'iyiles'];
  /* Kritik ve öldüren vuruşun efekti: [çizim, kalınlık, varsa kendi rengi]. Çizimler vgM'de: 0 savuruş · 1 kısa kesikler · 2 delme · 3 alev · 4 buz · 5 şimşek · 6 büyü · 7 yumruk.
     Ağır silahlar aynı savuruşun kalınını alır; ok, arbalet, mızrak ve atılan her şey aynı delmeyi */
  const EFEKT = { kilic: [0, 1], buyukkilic: [0, 1.45], balta: [0, 1.45], topuz: [0, 1.45], sopa: [0, 1.2], hancer: [1, 2], pence: [1, 3], ok: [2, 1], arbalet: [2, 1.25], mizrak: [2, 1.25], yumruk: [7, 1], ates: [3, 1, '#ff6a1f'], buz: [4, 1, '#58b4f2'], simsek: [5, 1, '#8d86ff'], buyu: [6, 1] };
  const PIYON = { kisi: 'piyon', boy: 1.75, silah: 'kilic', yakin: 'yakin', uzak: 'menzil', mermi: 'ok' };
  /* Yerin görünümü. Malzeme adları Blender'daki taslaktan gelir (ZB_…); dokular, rengi yazılı malzemelere göre yüklenir.
     gok: yukarıdan, alt: yerden gelen ışık · ay: gölge düşüren ışık · mesale: rengi, gücü · isik: ISIK'taki karanlık · tas: her altıgen kendi taşı. Zindanın "gece" ışığını kullanıcı seçti (2026-12-28) */
  //   gizli: kahramanın görmediği yerin ışığı neyle çarpılsın (ışık taşınmayan yerde) · sis: keşif sisi [rengi, keşfedilmemişin yoğunluğu, keşfedilmişin yoğunluğu, sisin boyu, üstünde kalan çatı ve tepelerin örtülmesi, duman kıvrımlarının belirginliği (yoksa 0.44)] · acik: açık hava; görülen yerin sınırı yumuşar, yükseldikçe yayılır ki çatılar altıgen biçiminde kesilmesin · doku: o yerde değişen dokular (DOKU) · yak: pencere gibi kendi ışığı olan malzemeler · iceri: meşalenin ışığı duvardan haritanın ortasına kaç birim kaysın
  const GORUNUM = {
    zindan: { renk: { Zemin: '#5b6370', Su: '#134f4c', Moloz: '#6a6a6c', Duvar: '#646a75', Duvar_Ustu: '#777c86', Tas: '#8b939f', Ahsap: '#8a7050', Koyu: '#0a0c12', Demir: '#262a33', Alev: '#ffc069', Cuval: '#a88c5c' }, fon: '#070a11', gok: ['#6f88b8', 0.95], alt: '#1a2030', ay: ['#a9c2ff', 1.35], mesale: ['#ff8a34', 46], poz: 1.4, isik: 'cok', sis: ['#12151f', 2.4, 0.12, 1.5, 0.94, 1.7] },
    // Akşam: ay çatıları soğutur, pencere ve meşale sıcak kalır. Kiremit soluk: kırmızısı düşmanın rengiyle yarışmasın
    sokak: { renk: { Zemin: '#7d7f86', Duvar: '#6f7178', Toprak: '#5f574c', Camur: '#3d3128', Cim: '#56653f', Moloz: '#7b7368', Duvar_Ustu: '#8b8c90', Tas: '#82848a', Ahsap: '#8a7050', Ahsap_Koyu: '#5a4030', Koyu: '#0c0d12', Demir: '#2b2e36', Alev: '#ffc069', Cuval: '#a08659', Siva: '#b9a988', Siva_B: '#9c8a6c', Kiremit: '#7f5748', Kiremit_B: '#674a42', Kiremit_C: '#8a6850', Saz: '#a18a55', Bez: '#8a4a3a', Oyuncu: '#3f5f86', Su_Duz: '#2b4650', Pencere: '#ff8f35' }, yak: { Pencere: 0.9 },
      doku: { ZB_Zemin: ['doseme', 2.6], ZB_Duvar: ['doseme', 2.6] }, gizli: '#9aa4c2', acik: true, fon: '#0b1020', gok: ['#7f95c9', 1.25], alt: '#2b2622', ay: ['#b4c8ff', 1.7], mesale: ['#ffa04a', 20], poz: 1.35, sis: ['#5a6682', 1.7, 0.13, 1.5, 0.8] },
    // Mağara: kayanın üstü koyu kalır ki yürünen taban ayrılsın; sıcaklık yalnız meşalelerden gelir
    magara: { renk: { Zemin: '#6e675f', Su: '#134a50', Moloz: '#6b645c', Kaya: '#6a6563', Duvar_Ustu: '#3a3638', Ahsap: '#8a7050', Koyu: '#08080b', Demir: '#262a33', Alev: '#ffc069', Cuval: '#a88c5c', Bez: '#7a4a3c' },
      doku: { ZB_Zemin: ['magara', 4], ZB_Kaya: ['kaya', 4.5], ZB_Duvar_Ustu: ['kaya', 4.5] }, fon: '#08070a', gok: ['#6a7ba0', 0.9], alt: '#2a1c16', ay: ['#a3b6dc', 1.15], mesale: ['#ff8a3c', 40], iceri: 1.3, poz: 1.45, isik: 'cok', sis: ['#151219', 2.4, 0.12, 1.5, 0.94, 1.7] },
    // Orman: öğleden sonra, açık hava. Bitkilerin rengi modelin içinde (araclar/bitki_parca.py), zemininki tek resimde (boya: dosya, sol üst köşe ve boyu; duz: oynanan düzlüğün iki köşesi); beyaz: olduğu gibi.
    //   ufuk: harita dışındaki orman kaç birimde sise karışsın
    orman: { renk: { Cim: '#ffffff', Cim_Uzak: '#ffffff', Odun: '#ffffff', Yapraklar: '#ffffff', Toprak: '#6a5943', Yosun: '#68743f', Kaya: '#7f837a', Su: '#35524c', Ahsap: '#94785a', Koyu: '#1a1712', Demir: '#3a3d44', Cuval: '#b0976a', Bez: '#a89a80' },
      doku: { ZB_Kaya: ['yosun', 3.4] }, boya: ['orman-boya', -29, -21, 58, 42], duz: [-15.6, -10.1, 16.2, 10.1], ufuk: 8.5, gizli: '#c3cfd2', sis: ['#b3c1bd', 1.7, 0.13, 1.5, 0.8], acik: true, fon: '#93a59b', gok: ['#cfe3f2', 1.1], alt: '#5a5f3a', ay: ['#ffedc4', 2.7], mesale: ['#ffb060', 0], poz: 1.08,
      vakit: {                                                         // oyunun saatine göre değişenler (VAKIT); gündüz yukarıdaki değerlerdir
        ikindi: { fon: '#b7977a', gok: ['#aebbdc', 0.8], alt: '#6b4f2c', ay: ['#ffb566', 3.5], ufuk: 7.5, poz: 1.08, gizli: '#cdbfae', sis: ['#bfa58a', 1.7, 0.13, 1.5, 0.8] },
        gece: { fon: '#131d30', gok: ['#6f8ad0', 0.85], alt: '#1d2636', ay: ['#a9c4ff', 1.5], ufuk: 7.5, poz: 1.3, gizli: '#8f9fc8', sis: ['#3a4862', 1.7, 0.13, 1.5, 0.8], karart: { karanlik: 0.55, fener: 0.16, canli: 0.1, ic: 3.5, dis: 9.5 } } } }
  };
  /* Oyunun saati (kullanıcının kararı, 2027-01-01): sabah ve öğlen gündüz, öğleden sonra altın ikindi, akşam ve gece ay ışığı. [dakika, gündüz, ikindi, gece payı]; aradaki saatler karışır */
  const VAKIT = [[0, 0, 0, 1], [300, 0, 0, 1], [360, 1, 0, 0], [750, 1, 0, 0], [840, 0, 1, 0], [990, 0, 1, 0], [1080, 0, 0, 1], [1440, 0, 0, 1]];
  const vakitPay = dk => { const d = ((Number(dk) || 0) % 1440 + 1440) % 1440, i = VAKIT.findIndex(v => v[0] > d), a = VAKIT[i - 1], b = VAKIT[i], u = (d - a[0]) / (b[0] - a[0]); return [1, 2, 3].map(n => a[n] + (b[n] - a[n]) * u); };
  // Hangi malzeme hangi dokuyu alır, bir kopyası kaç birim (araclar/savas_doku.py). DOKU_ORT: dokuların ortalama parlaklığı; renk onunla bölünür
  const DOKU = { ZB_Zemin: ['zemin', 3.4], ZB_Moloz: ['moloz', 2.2], ZB_Duvar: ['duvar', 3], ZB_Duvar_Ustu: ['ust', 2.6], ZB_Tas: ['tas', 2.2], ZB_Ahsap: ['ahsap', 1.6], ZB_Ahsap_Koyu: ['ahsap', 1.6],
    ZB_Siva: ['siva', 2.6], ZB_Siva_B: ['siva', 2.6], ZB_Kiremit: ['kiremit', 2.4], ZB_Kiremit_B: ['kiremit', 2.4], ZB_Kiremit_C: ['kiremit', 2.4], ZB_Saz: ['saz', 1.8], ZB_Toprak: ['toprak', 3.4],
    ZB_Cim: ['cimen', 4], ZB_Cim_Uzak: ['cimen', 4], ZB_Yosun: ['cimen', 4] }, DOKU_ORT = 0.3;
  // Yerin kendisi: hologram olmaz
  const YERDE = new Set(['ZB_Zemin', 'ZB_Su', 'ZB_Su_Duz', 'ZB_Camur', 'ZB_Toprak', 'ZB_Cim', 'ZB_Cim_Uzak']);
  // Gerçek ışık veren meşaleler: bu noktalara en yakın olanlar (her nokta ışığı pahalıdır, öbürleri yalnızca parlar)
  //   Sönük meşaleler (yerler.js isik listesinde olmayanlar) sayılmaz. Kamp ateşinin ve kahramanın ışığı ayrıca eklenir (ATES_GUC, EL_GUC)
  const MESALE = { zindan: [[8, -6], [3, -2], [10, 9]], sokak: [[-13, -2], [14, 2], [-3, -4], [-4, 6]], magara: [[6, -2], [14, 3]] }, ATES_GUC = 30, EL_GUC = 13;
  /* Zindan karanlığı: her kahraman çevresine ışık taşır (D&D'de meşale 20 ft aydınlatır, 20 ft daha loş kalır; 1 altıgen = 5 ft = 1,5 birim).
     karanlik: ışığın yetişmediği yerin kararması · golge: kahramanın görmediği yerin parlaklığı (duvarlar silüet kalır) · ic, dis: ışığın tam ve sıfır olduğu uzaklık
     fener: taşınan ışığın gücü · canli: askerin renk gücü. 'eski' (null) iken görüntü 2026-12-28'deki gibidir */
  const ISIK = {
    eski: null,
    cok: { karanlik: 0.78, golge: 0.15, ic: 3.5, dis: 9.5, fener: 0.2, canli: 0.15 }
  };
  const YUK = 0.05, R = 0.6, KAPAK = 0.97;                             // tabanın kalınlığı ve yarıçapı

  /* Gövdenin bükülmesi modelin kendi malzemesinin içinde yapılır: ek çizim yok. Model 1 boyunda, ayakları y = 0'da olmalı.
     uBuk: öne, yana, burulma, nefes · uIsik: vuruş ışığı · uGoz: görünürlük (0…1; saydamlık yerine noktalar atılır, yeniden derleme olmaz) */
  const BUK = `uniform vec4 uBuk;
mat3 bukM(float y){ float h=clamp(y,0.,1.),a=uBuk.x*h,b=-uBuk.y*h,c=uBuk.z*smoothstep(.2,.8,h);
  float ca=cos(a),sa=sin(a),cb=cos(b),sb=sin(b),cc=cos(c),sc=sin(c);
  return mat3(cb,sb,0.,-sb,cb,0.,0.,0.,1.)*mat3(1.,0.,0.,0.,ca,sa,0.,-sa,ca)*mat3(cc,0.,-sc,0.,1.,0.,sc,0.,cc); }
#include <common>`;
  const GOZ = 'if (uGoz < .999 && fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))) >= uGoz) discard;';

  function savasSahne(T, tuval, sec) {
    const olay = sec.olay || {}, et = sec.etiket, azalt = () => !!(sec.azalt && sec.azalt());
    const G = new T.WebGLRenderer({ canvas: tuval, antialias: true });
    G.shadowMap.enabled = true; G.shadowMap.type = T.PCFSoftShadowMap; G.toneMapping = T.ACESFilmicToneMapping;
    const S = new T.Scene(); S.background = new T.Color(); S.fog = new T.Fog('#000', 40, 80);
    const K = new T.PerspectiveCamera(38, 1, 0.1, 100), bak = new T.Vector3(0, 0.5, 0);
    /* Kamera dört sabit açıdan birinde durur, aralarında yumuşakça geçer (kullanıcının kararı, 2026-12-29). Mercek dardır (izometriğe yakın)
       ve ay ışığı kamerayla birlikte döner: her açının ışığı aynı biçimde kurulur. eg: eğim; yakınlaştıkça yatar, uzaklaştıkça tepeden bakar (uz'a göre ara değer). uz: 38 derecelik mercekte ne kadar uzaktan bakılıyorsa o */
    const ACI = [-3, -1, 1, 3].map(k => k * PI / 4), SABIT = { mercek: 25, eg: [0.48, 0.66, 0.84], uz: [7, 17, 34], sure: 0.55, ay: 1.03 }, oran = Math.tan(19 * D) / Math.tan(SABIT.mercek / 2 * D);
    let yaw = ACI[1], uz = 17, eg = 0, odak = '', serbest = false, eskiYaw = null, W = 1, Y = 1, gecis = null, poz = 1, kamDug = null;
    const egim = u => { const [a, b, c] = SABIT.eg, [p, q, r] = SABIT.uz; return u < q ? a + (b - a) * Math.max(0, (u - p) / (q - p)) : b + (c - b) * Math.min(1, (u - q) / (r - q)); };
    let kapandi = false, calisiyor = false, kirli = true, raf = 0;
    const atilacak = [];                                               // kapanınca bellekten silinecekler
    const V = new T.Vector3(), PV = new T.Vector3(), Q1 = new T.Quaternion(), Q2 = new T.Quaternion(), QT = new T.Quaternion(), QX = new T.Quaternion().setFromAxisAngle(new T.Vector3(1, 0, 0), -PI / 2), Y1 = new T.Vector3(0, 1, 0);
    let tohum = 77; const rast = () => (tohum = (tohum * 16807) % 2147483647) / 2147483647;   // yalnızca görüntü (lekeler): her yerde aynı

    /* ───────── Küçük yardımcılar ───────── */
    function doku(w, h, f) {
      const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h);
      const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; atilacak.push(t); return t;
    }
    const mat = o => { const m = new T.MeshStandardMaterial({ roughness: 0.9, ...o }); atilacak.push(m); return m; };
    const golge = (m, a = true, b = true) => { m.castShadow = a; m.receiveShadow = b; return m; };
    const acisi = a => Math.atan2(Math.sin(a), Math.cos(a));
    const ton = (r, k, b) => { const c = new T.Color(r), h = {}; c.getHSL(h, T.SRGBColorSpace); c.setHSL(h.h, h.s * k, h.l * b, T.SRGBColorSpace); return '#' + c.getHexString(); };
    const isikli = (tam, orta) => (g, w) => {                         // ortası parlak, kenara doğru sönen benek
      const c = w / 2, r = g.createRadialGradient(c, c, 0, c, c, c);
      r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(tam, `rgba(255,255,255,${orta})`); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w);
    };

    /* ───────── Işık ───────── */
    const gok = new T.HemisphereLight(), mesaleler = [], mz = {}; S.add(gok);
    const ay = new T.DirectionalLight(); ay.position.set(8, 18, 9); ay.castShadow = true; ay.shadow.mapSize.set(2048, 2048);
    // Grafik kalitesi (sec.kalite, index.html KALITE): çözünürlük boyut()'ta, gölge burada; oyun sırasında da değişebilir
    const kal = () => (sec.kalite ? sec.kalite() : { carp: 1, savas: 1.5, golge: 2048, fps: 30 });
    function golgeKur() { const g = kal().golge; ay.castShadow = g > 0; if (g && ay.shadow.mapSize.x !== g) { ay.shadow.mapSize.set(g, g); if (ay.shadow.map) { ay.shadow.map.dispose(); ay.shadow.map = null; } } }
    golgeKur();
    Object.assign(ay.shadow.camera, { left: -17, right: 17, top: 15, bottom: -15 }); ay.shadow.bias = -0.0006; ay.shadow.normalBias = 0.03; S.add(ay);
    /* Saate bağlı değerler: gündüz, ikindi ve gecenin paylarıyla karışımı. vkH: istenen paylar, vkS: o an görünen (saat ilerleyince 1,5 saniyede kayar) */
    let gorS0 = null, vkH = null, vkS = null; const rk = new T.Color();
    function isikVer(gor) {
      gorS0 = gor; const v = gor.vakit, l = v && vkS ? [[gor, vkS[0]], [{ ...gor, ...v.ikindi }, vkS[1]], [{ ...gor, ...v.gece }, vkS[2]]] : [[gor, 1]];
      const sayi = f => l.reduce((a, [g, p]) => a + f(g) * p, 0), renk = (c, f, cs = T.SRGBColorSpace) => { let r = 0, y = 0, m = 0; l.forEach(([g, p]) => { rk.setStyle(f(g), cs); r += rk.r * p; y += rk.g * p; m += rk.b * p; }); c.setRGB(r, y, m); }, SS = g => g.sis || ['#000', 0, 0, 1, 0];
      renk(S.background, g => g.fon); S.fog.color.copy(S.background); poz = sayi(g => g.poz); if (!vurgu) G.toneMappingExposure = poz;
      renk(gok.color, g => g.gok[0]); gok.intensity = sayi(g => g.gok[1]); renk(gok.groundColor, g => g.alt); renk(ay.color, g => g.ay[0]); ay.intensity = sayi(g => g.ay[1]);
      renk(uGizli.value, g => g.gizli || '#737682'); uUfuk.value = sayi(g => g.ufuk || 0);
      renk(uSisR.value, g => SS(g)[0], T.LinearSRGBColorSpace); uSisK.value.set(sayi(g => SS(g)[1]), sayi(g => SS(g)[2]), sayi(g => SS(g)[3]), uSisK.value.w); uSisU.value.x = sayi(g => SS(g)[4]); uSisU.value.z = sayi(g => SS(g)[5] || 0.44); kirli = true;
      const gc = v && v.gece.karart, w = gc && vkS ? vkS[2] : 0; if (gc) { uIsi.value.set(gc.karanlik * w, 0, gc.fener * w, gc.canli * w); uCap.value.set(gc.ic, gc.dis, w > 0 ? 1 : 0, uCap.value.w); }   // gece: kahramanın ve ateşin ışığı dışında kalan yer kararır
      mesaleler.forEach(l => { if (l.userData.ates) l.intensity = l.userData.guc = ATES_GUC * (gc ? 0.25 + 0.75 * w : 1); });
    }
    let vkDk; function vakit(dk) { if (dk === null || dk === undefined) return; vkDk = dk; vkH = vakitPay(dk); kirli = true; }   // oyunun saati: gün içindeki dakika
    function vakitKay(dt) {
      if (!vkH || !gorS0 || !gorS0.vakit || (vkS && vkS.every((x, i) => x === vkH[i]))) return false; const k = dt / 1.5;
      const f = vkS ? Math.max(...vkH.map((x, i) => Math.abs(x - vkS[i]))) : 0; vkS = !vkS || azalt() || f <= k ? [...vkH] : vkS.map((x, i) => x + (vkH[i] - x) * k / f); isikVer(gorS0); return true;
    }
    function gorunum(gor) {
      if (vkH) vkS = [...vkH];
      mesaleler.forEach(l => { l.color.set(gor.mesale[0]); l.intensity = l.userData.guc = gor.mesale[1]; });
      uYay.value = gor.acik ? 1 : 0; gorK = '';
      for (const ad in mz) { const a = ad.slice(3).split('#')[0], r = gor.renk[a] || '#777', y = (gor.yak || {})[a]; mz[ad].color.set(r); if (y) { mz[ad].emissive.set(r); mz[ad].emissiveIntensity = y; } if (mz[ad].map) mz[ad].color.multiplyScalar(1 / DOKU_ORT); }
      isik(gor.isik || 'eski'); altigenTas(!!gor.tas); isikVer(gor); kirli = true;
    }

    /* ───────── Yer ─────────
       Karanlık: görülen altıgenler küçük bir resme beyaz çizilir, zindanın malzemesi o resme bakıp görülmeyen yeri soldurur (ek çizim yok) */
    let YER = null, alan = new Set(), kapali = new Set(), zor = new Set();
    const kutu = new T.Vector4(0, 0, 1, 1), sisT = document.createElement('canvas'), sis = new T.CanvasTexture(sisT); atilacak.push(sis);
    sis.flipY = false; sis.generateMipmaps = false; sis.minFilter = T.LinearFilter;
    const uSaat = { value: 0 }, uGizli = { value: new T.Color() }, uYay = { value: 0 }, uUfuk = { value: 0 }, uBoya = { value: null }, uBoyaK = { value: new T.Vector4(0, 0, 1, 1) }, uTop = { value: null }, uDuz = { value: new T.Vector4() };
    /* Taşınan ışık ve altıgen taş zemin: ek çizim ve ek ışık kaynağı yok, yerin ve askerin kendi malzemesinde.
       uFener: kahramanların yeri (x, z) ve gücü · uIsi: karanlik, golge, fener, canli · uCap: ic, dis, açık mı, altıgen taş mı */
    const uFener = { value: Array.from({ length: 6 }, () => new T.Vector3()) }, uIsi = { value: new T.Vector4() }, uCap = { value: new T.Vector4(4, 11, 0, 0) };
    // uAyd: yanan meşale ve kamp ateşinin aydınlattığı yerin resmi (HAKEM.aydin) · uGkor: karanlık görüşü olan bakanlar (x, z, menzil); menzilinde karanlık yer gri ama net görünür
    const aydT = document.createElement('canvas'), ayd = new T.CanvasTexture(aydT), uAyd = { value: ayd }, uGkor = { value: Array.from({ length: 6 }, () => new T.Vector3()) }; ayd.flipY = false; ayd.generateMipmaps = false; ayd.minFilter = T.LinearFilter; atilacak.push(ayd);
    const FENER = `uniform vec3 uFener[6],uGkor[6];uniform vec4 uIsi,uCap,uAyK;uniform sampler2D uAyd;varying vec3 vDun;
float gkor(vec2 p){float f=0.;for(int i=0;i<6;i++)if(uGkor[i].z>0.)f=max(f,1.-smoothstep(uGkor[i].z-1.2,uGkor[i].z+.3,distance(p,uGkor[i].xy)));return f;}
vec3 karanlikTa(vec3 c,float f){return mix(c*mix(1.-uIsi.x,1.,f),vec3(dot(c,vec3(.3,.59,.11)))*vec3(1.02,1.12,1.2),gkor(vDun.xz)*(1.-f)*min(1.,uIsi.x*2.5));}
float fener(vec2 p){float f=texture2D(uAyd,(p-uAyK.xy)/uAyK.zw).r;for(int i=0;i<6;i++)f=max(f,uFener[i].z*(1.-smoothstep(uCap.x,uCap.y,distance(p,uFener[i].xy))));return f;}
`, DUN = s => 'varying vec3 vDun;\n' + s.replace('#include <project_vertex>', '#include <project_vertex>\nvDun=(modelMatrix*vec4(transformed,1.)).xyz;');
    /* Altıgen taş: her altıgen taş resminin başka bir yerinden, başka yöne dönük bir parça alır; taş hiçbir zaman komşuya taşmaz.
       tE: kenara uzaklık (kenar elle yontulmuş gibi hafif dalgalı) · tD: 0 derz, 1 taş. Resmin eğimi (tX, tY) elle verilir, yoksa parça sınırında çizgi çıkar */
    const TAS = `vec2 tM=vec2(1.5,2.598076),tA=round(vDun.xz/tM)*tM,tB=(round(vDun.xz/tM-.5)+.5)*tM;tA=distance(vDun.xz,tA)<distance(vDun.xz,tB)?tA:tB;
vec2 tL=vDun.xz-tA,tS=abs(tL);float tK=tS.x*.5+tS.y*.8660254,tE=.75-max(tS.x,tK),tR=fract(sin(dot(floor(tA*4.+.5),vec2(12.9898,78.233)))*43758.5453),tC=cos(floor(tR*6.)*1.0471976),tQ=sin(floor(tR*6.)*1.0471976);
vec2 tG=tS.x>tK?vec2(sign(tL.x),0.):vec2(.5*sign(tL.x),.8660254*sign(tL.y));mat2 tN=mat2(tC,tQ,-tQ,tC);vec2 tU=tN*(tL/3.4)+vec2(tR*7.13,fract(tR*91.7)),tX=tN*dFdx(vMapUv),tY=tN*dFdy(vMapUv);
vec3 tT=textureGrad(map,tU,tX,tY).rgb;tE+=(dot(tT,vec3(.33))-.12)*.05+.012*sin(tL.x*17.+tR*40.)*sin(tL.y*15.+tR*20.);
float tF=fwidth(tE)*.75+.006,tD=smoothstep(.05-tF,.05+tF,tE);
`;
    function isik(a) {
      const o = typeof a === 'string' ? ISIK[a] : a;
      if (o) { uIsi.value.set(o.karanlik, o.golge, o.fener, o.canli); uCap.value.set(o.ic, o.dis, 1, uCap.value.w); } else { uIsi.value.set(0, 0, 0, 0); uCap.value.z = 0; }
      kirli = true;
    }
    const altigenTas = v => { uCap.value.w = v ? 1 : 0; kirli = true; };
    // Işığı kim taşıyor: ayaktaki kahramanlar; oyuncunun kendi karakteri tam güçte, dostları biraz kısık (DM'de hepsi tam)
    let gozK = {}, elIsik = null;                                       // gozK: bakanların karanlık görüşü (ft) · elIsik: kahramanın taşıdığı gerçek ışık (tek kaynak)
    function fenerYeri() {
      if (!uCap.value.z) { if (elIsik) elIsik.intensity = 0; return; }
      const gz = (bakan || []).map(id => kisi.get(id)).filter(p => p && gozK[p.id] > 0); uGkor.value.forEach((u, i) => { const p = gz[i]; if (p) u.set(p.g.position.x, p.g.position.z, gozK[p.id] * 0.3); else u.set(0, 0, 0); });
      const l = [...kisi.values()].filter(p => !p.v.dusman && ayakta(p) && p.goz > 0.01).sort((a, b) => !!b.v.ben - !!a.v.ben), ben = l.some(p => p.v.ben);
      if (elIsik) { const p = ben ? l[0] : l.find(x => x.v.simdi) || l[0]; if (p) elIsik.position.set(p.g.position.x + 0.3, 2.1 + p.g.position.y, p.g.position.z + 0.3); elIsik.intensity = p ? EL_GUC * (vkS && gorS0.vakit ? vkS[2] : 1) * (azalt() ? 1 : 0.95 + 0.05 * Math.sin(uSaat.value * 8.1)) : 0; }
      uFener.value.forEach((u, i) => { const p = l[i]; if (p) u.set(p.g.position.x, p.g.position.z, (p.v.ben || !ben ? 1 : 0.75) * p.goz); else u.set(0, 0, 0); });
    }
    /* Su: tek yüzey, içinde dibi görünen sığ bir tekne. Dip ve basamak modelde yok: derinlik kıyıya uzaklıktan (uKiyi) gelir, göz ışını
       suda kırılıp dibe kadar izlenir. Su derinleştikçe koyulaşır, dibe ışık ağı düşer, kıyıda ince bir çizgi kalır (ek çizim yok) */
    const uKiyi = { value: null }, uKiyiK = { value: new T.Vector4(0, 0, 1, 1) }, uDip = { value: null };
    const SU_ON = `uniform float uSaat;uniform vec4 uKutu,uKiyiK;uniform sampler2D uKiyi,uDip;
float kiyi(vec2 p){return textureLod(uKiyi,(p-uKiyiK.xy)*uKiyiK.zw,0.).r;}
float dip(float d){return step(0.,d)*.15+smoothstep(.15,.18,d)*.17+smoothstep(.2,.6,d)*.2;}
float ag(vec2 p,float t){p+=.6*vec2(sin(p.y*.9+t),cos(p.x*.8-t*.8));float a=sin(p.x+t*.6)+sin(dot(p,vec2(-.5,.87))-t*.5)+sin(dot(p,vec2(-.5,-.87))+t*.4);return pow(max(0.,1.-abs(a)*.7),5.);}
vec2 dalga(vec2 p,float t){p+=.05*sin(p.yx*3.7+t*.5);return vec2(.8,.6)*cos(dot(p,vec2(.8,.6))*8.+t*1.3)*.045+vec2(-.45,.89)*cos(dot(p,vec2(-.45,.89))*12.-t*1.6)*.04+vec2(.97,-.24)*cos(dot(p,vec2(.97,-.24))*19.+t*2.1)*.035+vec2(-.2,-.98)*cos(dot(p,vec2(-.2,-.98))*27.+t*2.6)*.025;}
`, SU = `#include <map_fragment>
vec2 sP=vYer*uKutu.zw+uKutu.xy,sE=dalga(sP,uSaat),sQ=sP;vec3 sG=normalize((vec4(vViewPosition,0.)*viewMatrix).xyz),sR=refract(-sG,normalize(vec3(-sE.x*.5,1.,-sE.y*.5)),.752);sR/=max(.2,-sR.y);
float sK=kiyi(sP),sA=0.,sY=0.;for(int i=0;i<12;i++){sA=sY;sY+=.05;if(dip(kiyi(sP+sR.xz*sY))<sY)break;}
for(int i=0;i<6;i++){float o=(sA+sY)*.5;if(dip(kiyi(sP+sR.xz*o))<o)sY=o;else sA=o;}
sQ=sP+sR.xz*sY;float sD=kiyi(sQ),sT=smoothstep(.02,.1,dip(sD+.012)-dip(sD-.012)),sL=sY*(1.+length(vec3(sR.x,1.,sR.z)));
vec3 sS=textureGrad(uDip,(sQ+sY*.7)*.6,dFdx(sP)*.6,dFdy(sP)*.6).rgb;sS=mix(sS,sS*sS*3.3,.5)*vec3(.6,.66,.56)*mix(1.,.4,sT);
sS*=1.+2.6*(ag(sQ*6.,uSaat*.7)+.5*ag(sQ*10.+4.,uSaat*.9))*(1.-sT)*exp(-sY*1.5);
diffuseColor.rgb=sS*exp(-sL*vec3(3.4,1.35,1.5))+diffuseColor.rgb*(1.-exp(-sL*1.2));
float sF=fwidth(sK),sN=sin(sP.x*9.+sin(sP.y*7.)+uSaat*.5)*sin(sP.y*8.-uSaat*.4)*.006;
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.55,.5),.6*smoothstep(.044+sF,.026-sF,sK+sN)*min(1.,.022/sF)+.16*smoothstep(.75,1.,sin((sK+sN*2.)*46.-uSaat*.9))*exp(-sK*8.));
totalEmissiveRadiance+=diffuseColor.rgb*.05+vec3(.05,.08,.13)*pow(1.-max(0.,sG.y),3.);`;
    /* Keşif sisi (kullanıcının kararı, 2027-01-01): açık yerde açık renk sis, mağara ve zindanda aynı sisin siyahı. Hiç görülmemiş yer yoğun sisin altındadır;
       görülüp arkada kalan yerde ince bir pus kalır; görülen yer açıktır. Ek çizim yok: göz ışını sisin içinden dört adımda geçirilir, bu yüzden sis yere boyanmış gibi değil, yerin üstünde durur.
       uSisY: yumuşatılmış harita (r: şu an görülen, g: keşfedilen) · uSisK: keşfedilmemişin ve keşfedilmişin yoğunluğu, sisin boyu, açık mı · uSisU: sisin üstünde kalanın (çatı, ağaç tepesi) ne kadar örtüldüğü, vuruşta kararma, kıvrımların belirginliği */
    const sisYT = document.createElement('canvas'), sisY = new T.CanvasTexture(sisYT), uSisR = { value: new T.Color() }, uSisK = { value: new T.Vector4(0, 0, 1, 0) }, uSisU = { value: new T.Vector3(0, 1, 0.44) }; atilacak.push(sisY);
    sisY.flipY = false; sisY.generateMipmaps = false; sisY.minFilter = T.LinearFilter;
    const uSisG = { value: (() => {                                   // kenarları birbirine uyan bulut resmi
      const n = 128, d = new Uint8Array(n * n), f = new Float32Array(n * n); let h = 4711; const r = () => (h = (h * 16807) % 2147483647) / 2147483647;
      [[4, 1], [8, 0.55], [16, 0.3], [32, 0.16]].forEach(([b, g]) => { const k = Array.from({ length: b * b }, r), al = (x, y) => k[(y % b) * b + x % b]; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i * b / n, y = j * b / n, a = Math.floor(x), c = Math.floor(y), u = yum(x - a), v = yum(y - c); f[j * n + i] += g * ((al(a, c) * (1 - u) + al(a + 1, c) * u) * (1 - v) + (al(a, c + 1) * (1 - u) + al(a + 1, c + 1) * u) * v); } });
      const en = Math.min(...f), cok = Math.max(...f); f.forEach((v, i) => { d[i] = Math.round((v - en) / (cok - en) * 255); });
      const t = new T.DataTexture(d, n, n, T.RedFormat); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; atilacak.push(t); return t;
    })() };
    const SISLE = `uniform sampler2D uSisY,uSisG;uniform vec3 uSisR;uniform vec4 uSisK;uniform vec3 uSisU;uniform float uSisZ;
float sisB(vec2 p){return texture2D(uSisG,p*.055+vec2(.011,.007)*uSisZ).r*.65+texture2D(uSisG,p*.16+vec2(-.013,.009)*uSisZ).r*.35;}
vec2 sisM(vec2 p,float n){vec2 m=vec2(uUfuk>0.?3.:1.6);return texture2D(uSisY,clamp(p+(n-.5)*1.8-uKutu.xy,m,uKutu.zw-m)/uKutu.zw).rg;}
vec4 sisle(vec3 P){if(uSisK.w<.5)return vec4(0.);float n=sisB(P.xz),sT=0.;vec2 m=sisM(P.xz,n);vec3 D=cameraPosition-P;float q=P.y<uSisK.z?(uSisK.z-P.y)/max(.1,D.y):0.;
if(q>0.){for(int i=0;i<4;i++){vec3 p=P+D*q*(float(i)+.5)*.25;float b=sisB(p.xz+p.y*.7),y=clamp(p.y/uSisK.z,0.,1.);vec2 g=sisM(p.xz,b);sT+=((1.-g.g)*uSisK.x+(1.-g.r)*g.g*uSisK.y)*(1.-y*y)*(.35+1.3*b);}sT*=length(D)*q*.25*mix(1.,.3,m.r);}
return vec4(uSisR*uSisU.y*max(.25,1.+uSisU.z*(n-.5)),max(1.-exp(-sT),(1.-m.g)*uSisU.x));}
`;
    /* Hologram (kullanıcının isteği, 2027-01-01): askeri ya da imlecin yerini örten duvar, çatı, kaya ve yaprak silinmez; yalnızca örten kısmı
       tarama çizgili, saydam bir görüntüye döner. uOrt: görünmesi gereken yerler (dünya; w gücü) · uYakin: kameraya bakan dış sıra; o, oynanan yeri örttüğü kadar saydamlaşır */
    const ORT_EN = 24, uOrt = { value: Array.from({ length: ORT_EN }, () => new T.Vector4()) }, uOrtN = { value: 0 }, uPik = { value: 1 }, yakinlar = [];
    const acT = document.createElement('canvas'), acD = new T.CanvasTexture(acT), uAcik = { value: acD }; acD.flipY = false; acD.generateMipmaps = false; acD.minFilter = T.LinearFilter; atilacak.push(acD);
    const HOLO = `uniform vec4 uOrt[${ORT_EN}];uniform int uOrtN;uniform float uYakin,uPik;uniform sampler2D uAcik;
float hOrt(vec3 p){vec3 d=p-cameraPosition;float o=0.;for(int i=0;i<${ORT_EN};i++){if(i>=uOrtN)break;vec3 a=uOrt[i].xyz-cameraPosition;float l=length(a),t=dot(d,a)/(l*l);if(t<1.-.55/l){vec3 q=(d-a*t)/t;q.y*=.62;o=max(o,uOrt[i].w*(1.-smoothstep(.62,1.05,length(q))));}}
o*=smoothstep(.7,1.2,p.y);if(uYakin>.01&&d.y<0.){vec2 g=(cameraPosition.xz-d.xz*(cameraPosition.y/d.y)-uKutu.xy)/uKutu.zw;o=max(o,uYakin*.86*smoothstep(.25,.75,texture2D(uAcik,g).r)*smoothstep(.1,.45,p.y));}return o;}
`;
    // Boyalı zemin (orman): rengi ve toprağın payı (alfa) haritanın resminden, kumu iki dokudan gelir; yolun kenarını dokuların açığı koyusu tırtıklar.
    // Pişmiş köşe gölgesi düzlüğün kenarında tek tona iner: dışarıdaki ormanla arada çizgi, silinen ağacın altında leke kalmaz
    const BOYA = `vec4 bO=texture2D(uBoya,(vDun.xz-uBoyaK.xy)/uBoyaK.zw);vec3 bC=texture2D(map,vMapUv).rgb,bT=texture2D(uTop,vDun.xz/3.4).rgb;
float bP=smoothstep(.3,.7,clamp((bO.a-.4)/.6,0.,1.)+(dot(bT,vec3(.33))-dot(bC,vec3(.33)))*1.1);diffuseColor.rgb*=mix(bC,bT,bP)*bO.rgb;
float bA=.84;
#ifdef USE_AOMAP
vec2 bD=min(vDun.xz-uDuz.xy,uDuz.zw-vDun.xz);bA=mix(bA,texture2D(aoMap,vAoMapUv).r,smoothstep(.3,2.2,min(bD.x,bD.y)));
#endif
diffuseColor.rgb*=mix(.4,1.,bA);`;
    // Yaprak: ışık yönü öbeğin küresinden gelir (modelde yazılı), arkası da aynı aydınlanır; yükseldikçe rüzgârda sallanır
    const RUZGAR = `#include <begin_vertex>
float rZ=uSaat*1.15+position.x*.35+position.z*.27,rY=clamp(position.y*.17,0.,1.);transformed.xz+=vec2(sin(rZ)+.4*sin(rZ*2.3+position.y*1.7),.7*cos(rZ*.83+position.y))*.05*rY;`;
    const kararir = (m, su, tas, holo, ek) => {                         // ek: 'boya' (boyalı zemin), 'yaprak'                             // holo: bu malzemenin uYakin'i; verilmezse yerdir, saydamlaşmaz
      m.customProgramCacheKey = () => 'yer-' + !!su + !!tas + !!holo + (ek || '');
      m.onBeforeCompile = s => {
        if (su) {
          Object.assign(s.uniforms, { uSaat, uKiyi, uKiyiK, uDip });
          s.fragmentShader = SU_ON + s.fragmentShader.replace('#include <map_fragment>', SU).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nsE+=vec2(.3,.95)*cos(dot(sP,vec2(.3,.95))*41.+sE.x*30.-uSaat*3.)*.04+vec2(-.7,.71)*cos(dot(sP,vec2(-.7,.71))*57.+sE.y*30.+uSaat*3.4)*.03;normal=normalize(normal+(viewMatrix*vec4(-sE.x,0.,-sE.y,0.)).xyz);')
            .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nvec3 sB=reflectedLight.directSpecular;float sM=max(sB.r,max(sB.g,sB.b))+1e-4,sW=sM*.16;reflectedLight.directSpecular=mix(pow(sB/sM,vec3(.7)),vec3(1.,.72,.4),smoothstep(.5,3.,sW))*sW/(1.+sW*.5);');
        }
        else s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n#ifdef USE_AOMAP\ndiffuseColor.rgb*=mix(.4,1.,texture2D(aoMap,vAoMapUv).r);\n#endif');
        if (ek === 'boya') { Object.assign(s.uniforms, { uBoya, uBoyaK, uTop, uDuz }); s.fragmentShader = 'uniform sampler2D uBoya,uTop;uniform vec4 uBoyaK,uDuz;\n' + s.fragmentShader.replace(/#include <map_fragment>\n#ifdef USE_AOMAP[^]*?#endif/, BOYA).replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=bA;'); }
        if (ek === 'yaprak') {
          s.uniforms.uSaat = uSaat; s.vertexShader = 'uniform float uSaat;\n' + s.vertexShader.replace('#include <begin_vertex>', RUZGAR);
          s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal),nonPerturbedNormal=normal;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*.11;');
        }
        if (tas) s.fragmentShader = s.fragmentShader
          .replace('#include <map_fragment>', TAS + `if(uCap.w>.5)diffuseColor.rgb*=mix(texture2D(map,vMapUv,3.).rgb*vec3(.3,.27,.25),tT*mix(.62,1.06,smoothstep(.04,.13,tE))*(.86+.28*fract(tR*53.)),tD);else diffuseColor*=texture2D(map,vMapUv);`)
          .replace('#include <normal_fragment_maps>', `vec3 mapN=uCap.w>.5?textureGrad(normalMap,tU,tX,tY).xyz*2.-1.:texture2D(normalMap,vNormalMapUv).xyz*2.-1.;if(uCap.w>.5)mapN.xy=transpose(tN)*mapN.xy*mix(.3,1.,tD);
mapN.xy*=normalScale;normal=normalize(tbn*mapN);if(uCap.w>.5)normal=normalize(normal+(viewMatrix*vec4(tG.x,0.,tG.y,0.)).xyz*.9*smoothstep(.13,.05,tE)*smoothstep(.02,.05,tE));`);
        s.vertexShader = DUN(s.vertexShader); s.fragmentShader = FENER + s.fragmentShader; Object.assign(s.uniforms, { uFener, uIsi, uCap, uGkor, uAyd, uAyK: { value: kutu } });
        s.uniforms.uSis = { value: sis }; s.uniforms.uKutu = { value: kutu }; s.uniforms.uGizli = uGizli; s.uniforms.uYay = uYay; s.uniforms.uUfuk = uUfuk; Object.assign(s.uniforms, { uSisY: { value: sisY }, uSisG, uSisR, uSisK, uSisU, uSisZ: uSaat });
        s.vertexShader = 'uniform vec4 uKutu;\nvarying vec2 vYer;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvYer=((modelMatrix*vec4(transformed,1.)).xz-uKutu.xy)/uKutu.zw;');
        s.fragmentShader = (su ? '' : 'uniform vec4 uKutu;') + 'uniform sampler2D uSis;uniform vec3 uGizli;uniform float uYay,uUfuk;\nvarying vec2 vYer;\n' + s.fragmentShader.replace('void main() {', SISLE + 'void main() {').replace('#include <opaque_fragment>',
          '#include <opaque_fragment>\nvec2 gY=uUfuk>0.?clamp(vYer,3./uKutu.zw,1.-3./uKutu.zw):vYer;float gG=texture2D(uSis,gY).r;if(uYay>.5){vec2 gR=(.3+.5*clamp(vDun.y,0.,3.))/uKutu.zw;for(int i=0;i<8;i++){float a=float(i)*.785398;gG+=texture2D(uSis,gY+vec2(cos(a),sin(a))*gR*(i%2==0?1.:.55)).r;}gG/=9.;}gG=smoothstep(.12,.88,gG);float gL=dot(gl_FragColor.rgb,vec3(.3,.59,.11));vec3 gC=gl_FragColor.rgb,gA=gC;if(uCap.z>.5){float gF=fener(vDun.xz);gA=karanlikTa(gC,gF)+diffuseColor.rgb*vec3(1.,.78,.52)*uIsi.z*gF;}vec3 gS=uYay>.5?mix(vec3(gL),gC,.8)*uGizli*(1.-uIsi.x*.5):mix(vec3(gL),gC,.7)*vec3(.92,.98,1.2)*uIsi.y;gl_FragColor.rgb=mix(gS,gA,gG);')
          .replace('#include <fog_fragment>', '#include <fog_fragment>\n#ifdef USE_FOG\nif(uUfuk>0.)gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,smoothstep(.3,uUfuk,length(max(abs(vYer-.5)-.5,0.)*uKutu.zw)));\n#endif\nvec4 sSis=sisle(vDun);gl_FragColor.rgb=mix(gl_FragColor.rgb,sSis.rgb,sSis.a);');
        if (holo) {
          Object.assign(s.uniforms, { uOrt, uOrtN, uPik, uAcik, uYakin: holo });
          s.fragmentShader = s.fragmentShader.replace('void main() {', HOLO + 'void main() {\nif(uYakin<-.001&&fract(52.9829189*fract(dot(floor(gl_FragCoord.xy/uPik),vec2(.06711056,.00583715))))<-uYakin)discard;float hO=hOrt(vDun),hR=0.;if(hO>.01){hR=pow(1.-abs(dot(normalize(cross(dFdx(vDun),dFdy(vDun))),normalize(cameraPosition-vDun))),2.);vec2 hP=floor(gl_FragCoord.xy/uPik);float hS=mod(hP.y,4.)<1.?1.:.5*hR*hR;if(fract(52.9829189*fract(dot(hP,vec2(.06711056,.00583715))))>mix(1.,hS,min(1.,hO*1.25)))discard;}')
            .replace('#include <tonemapping_fragment>', 'if(hO>.01){float hL=dot(gl_FragColor.rgb,vec3(.3,.59,.11));gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(.28,.62,.86)*(.1+.9*min(hL*2.2,.5)+.3*hR),hO*.85);}\n#include <tonemapping_fragment>');
        }
      };
      return m;
    };
    // Suyun her noktasının kıyıya uzaklığı küçük bir resme yazılır (dışarısı eksi); havuzun biçimi modelden okunur
    function kiyiKur(o) {
      const p = o.geometry.attributes.position, ix = o.geometry.index.array, K = new Map(), v = new T.Vector3(), nk = i => { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); return [v.x, v.z]; }, N = 28;
      for (let i = 0; i < ix.length; i++) { const a = nk(ix[i]), b = nk(ix[i % 3 < 2 ? i + 1 : i - 2]), k = [a, b].map(q => q.map(x => x.toFixed(3)).join()).sort().join(';'); K.has(k) ? K.set(k, null) : K.set(k, [...a, ...b]); }
      const l = [...K.values()].filter(Boolean), en = i => l.flatMap(k => [k[i], k[i + 2]]), x0 = Math.min(...en(0)) - 0.2, z0 = Math.min(...en(1)) - 0.2, w = Math.ceil((Math.max(...en(0)) + 0.2 - x0) * N), h = Math.ceil((Math.max(...en(1)) + 0.2 - z0) * N), d = new Uint16Array(w * h);
      for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
        const x = x0 + (i + 0.5) / N, z = z0 + (j + 0.5) / N; let u = 9, ic = false;
        for (const [a, b, c, e] of l) { const t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (z - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2))); u = Math.min(u, Math.hypot(x - a - (c - a) * t, z - b - (e - b) * t)); if (b > z !== e > z && x < a + (c - a) * (z - b) / (e - b)) ic = !ic; }
        d[j * w + i] = T.DataUtils.toHalfFloat(ic ? u : -u);
      }
      const t = new T.DataTexture(d, w, h, T.RedFormat, T.HalfFloatType); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; atilacak.push(t); uKiyi.value = t; uKiyiK.value.set(x0, z0, N / w, N / h);
    }
    const zemin = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ visible: false })); zemin.rotation.x = -PI / 2; S.add(zemin);   // yalnızca fareyi yakalar

    /* Yükseklik (2027-01-01): askerin ayağının bastığı yer. KT: çıkılabilen yerler (YERLER.kat: [ft, zar, y, dx, dz, eğimX, eğimZ]) · ft: havadaysa uçtuğu boy.
       Sahnede 1 ft = 0,3 birim; evler ve ağaçlar çizimde alçak olduğundan üstünde durulan yerin boyu ölçülmüş y'dir */
    let KT = {}; const kft = k => (KT[k] ? KT[k][0] : 0);
    const duru = (k, ft) => { const [x, z] = HX.konum(k), t = KT[k]; return t && !(ft > t[0]) ? { x: x + t[3], z: z + t[4], y: t[2], ex: t[5], ez: t[6] } : { x, z, y: ft > 0 ? Math.max(ft * 0.3, t ? t[2] + 0.5 : 0) : 0, ex: 0, ez: 0 }; };
    const yer3 = (k, ft) => { const d = duru(k, ft); return [d.x, d.z, d.y]; };
    // Altıgenin köşeleri, yürüme ve büyü alanının çizgileri
    function kose(k, o) { const [x, z] = HX.konum(k), r = HX.EN / Math.sqrt(3) * o, n = []; for (let i = 0; i < 6; i++) { const a = PI / 6 + i * PI / 3; n.push([x + r * Math.cos(a), z + r * Math.sin(a)]); } return n; }
    const geo = v => new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(v, 3));
    const kat = (r, o) => { const m = new T.Mesh(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: r, transparent: true, opacity: o, depthWrite: false, side: T.DoubleSide, toneMapped: false })); S.add(m); return m; };
    /* Altıgen kümesinin dış kenarı, yumuşak kapalı eğri olarak (altıgenler hesapta durur, ekranda görünmez: kullanıcının kararı, 2027-01-01).
       Kenar ortaları birleşir, iki kez yumuşar. Küçük delikler (tek kişi, tek fıçı) atlanır */
    const yumusakYol = (l, kapaliMi, kez) => { for (; kez--;) { const n = l.length, y = kapaliMi ? [] : [l[0]]; for (let i = 0; i < (kapaliMi ? n : n - 1); i++) { const a = l[i], b = l[(i + 1) % n]; y.push(...[0.25, 0.75].map(k => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, (a[2] || 0) + ((b[2] || 0) - (a[2] || 0)) * k])); } if (!kapaliMi) y.push(l[n - 1]); l = y; } return l; };
    function halkalar(ks) {
      const s = new Set(ks), ad = p => Math.round(p[0] / HX.EN * 2) + ',' + Math.round(p[1] / HX.EN * Math.sqrt(12)), ok = new Map(), r = [];
      s.forEach(k => { const n = kose(k, 1), c = HX.konum(k); HX.komsu(k).forEach(m => { if (s.has(m)) return; const d = HX.konum(m), i = ((Math.round(Math.atan2(d[1] - c[1], d[0] - c[0]) / (PI / 3)) % 6) + 6) % 6; ok.set(ad(n[(i + 5) % 6]), [n[(i + 5) % 6], n[i]]); }); });
      while (ok.size) {
        let [k, e] = ok.entries().next().value, l = []; while (e) { ok.delete(k); l.push([(e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2]); k = ad(e[1]); e = ok.get(k); }
        const delik = l.reduce((t, p, i) => { const q = l[(i + 1) % l.length]; return t + p[0] * q[1] - q[0] * p[1]; }, 0) < 0; if (delik && l.length < 13) continue;
        const n = l.length; l = l.map((p, i) => { const a = l[(i + n - 1) % n], b = l[(i + 1) % n]; return [p[0] / 2 + (a[0] + b[0]) / 4, p[1] / 2 + (a[1] + b[1]) / 4]; }); r.push({ l: yumusakYol(l, true, 2), delik });
      }
      return r;
    }
    // Eğri boyunca şerit: çizgi ve içe doğru sönen parıltı. kapaliMi değilse düz yol (iki yana eşit)
    function seritler(L, y, w, ic, kapaliMi = true) {
      const v = [], c = [], kat = (A, B, i, j, p, q) => { const a = A[i], b = A[j], d = B[i], e = B[j]; [a, b, e, a, e, d].forEach(q => v.push(q[0], y + q[2], q[1])); [p, p, q, p, q, q].forEach(x => c.push(1, 1, 1, x)); };
      L.forEach(l => {
        const n = l.length, yn = l.map((_, i) => { const a = l[kapaliMi ? (i + n - 1) % n : Math.max(0, i - 1)], b = l[kapaliMi ? (i + 1) % n : Math.min(n - 1, i + 1)], x = b[0] - a[0], z = b[1] - a[1], u = Math.hypot(x, z) || 1; return [-z / u, x / u]; });
        const kay = m => l.map((p, i) => [p[0] + yn[i][0] * m, p[1] + yn[i][1] * m, p[2] || 0]), A = kay(-w / 2), B = kay(w / 2), C = ic && kay(ic);
        for (let i = 0; i < (kapaliMi ? n : n - 1); i++) { const j = (i + 1) % n; kat(A, B, i, j, 1, 1); if (ic) kat(B, C, i, j, 0.34, 0); }
      });
      return geo(v).setAttribute('color', new T.Float32BufferAttribute(c, 4));
    }
    const sinirCiz = (ks, y, w = 0.075, ic = 0.6) => seritler(halkalar(ks).map(h => h.l), y, w, ic);
    function duzDolgu(ks, y) {
      const H = halkalar(ks), ici = (p, l) => { let t = false; for (let i = 0, j = l.length - 1; i < l.length; j = i++) if ((l[i][1] > p[1]) !== (l[j][1] > p[1]) && p[0] < (l[j][0] - l[i][0]) * (p[1] - l[i][1]) / (l[j][1] - l[i][1]) + l[i][0]) t = !t; return t; }, v = [], V2 = l => l.map(p => new T.Vector2(p[0], p[1]));
      H.filter(h => !h.delik).forEach(h => { const d = H.filter(x => x.delik && ici(x.l[0], h.l)).map(x => x.l), t = [...h.l, ...d.flat()]; T.ShapeUtils.triangulateShape(V2(h.l), d.map(V2)).forEach(u => u.forEach(i => v.push(t[i][0], y, t[i][1]))); });
      return geo(v);
    }
    const koyGeo = (m, g) => { m.geometry.dispose(); m.geometry = g; };
    const kGit = kat('#7fa2ff', 0.05), kSinir = kat('#a9c4ff', 0.9), kYol = kat('#f2f6ff', 0.9), kYolS = kat('#ffc163', 0.75), kUc = kat('#f2f6ff', 0.55), kKir = kat('#ff4a4a', 0.07), kKirS = kat('#ff5a52', 0.75), kAlan = kat('#ffb347', 0.3), kAlanS = kat('#ffd27a', 0.95), kYuk = kat('#a9c4ff', 0.3);
    [kSinir, kYol, kYolS, kKirS, kAlanS].forEach(k => { k.material.vertexColors = true; }); const daireV = (k, r, e = 0.045, ft = 0) => { const d = duru(k, ft), v = [], n = a => { const q = r * Math.cos(a), w = r * Math.sin(a); return [d.x + q, d.y + e + q * d.ex + w * d.ez, d.z + w]; }; for (let i = 0; i < 28; i++) { const a = i * PI / 14; v.push(d.x, d.y + e, d.z, ...n(a + PI / 14), ...n(a)); } return v; }, daire = (k, r, e, ft) => geo(daireV(k, r, e, ft));

    // Dokuyu yükler; gelmezse düz renk kalır
    const dokuAl = async (ad, renkli) => {
      if (!sec.doku) return null;
      try { const t = await new T.TextureLoader().loadAsync(await sec.doku(ad)); t.flipY = false; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (renkli) t.colorSpace = T.SRGBColorSpace; atilacak.push(t); return t; }
      catch (e) { console.warn('Doku açılamadı, düz renk kalıyor:', ad); return null; }
    };
    // Kumaş köşeli durmasın: aynı yerdeki köşelerin yönleri birleşir (modelde yön bilgisi yok)
    const yumusat = g => {
      g.computeVertexNormals(); const p = g.attributes.position, n = g.attributes.normal, K = {}, l = []; for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(x => x.toFixed(3)).join(); (l[i] = K[k] = K[k] || new T.Vector3()).add(V.fromBufferAttribute(n, i)); }
      l.forEach((v, i) => { v.normalize(); n.setXYZ(i, v.x, v.y, v.z); });
    };
    /* Bitkiler: dosyada her kalıp bir kez, yerleri ayrı ayrı yazılı. Burada aynı yandakiler tek ağda birleşir (yüzlerce çizim yerine yan başına iki).
       uzak: 1 harita dışındaki orman (gölgesiz), 2 haritanın kenarındaki ağaçlar; kameraya bakan yanları dağılıp silinir, çizilmez */
    function bitkiKur(e) {
      const L = e.children.filter(o => o.userData.bitki), K = new Map(), v = new T.Vector3(); if (!L.length) return; e.updateMatrixWorld(true);
      L.forEach(o => { const u = o.userData; o.traverse(m => { if (!m.isMesh) return; const a = [m.material.name, u.yon || '', u.uzak || 0].join('|'); if (!K.has(a)) K.set(a, []); K.get(a).push(m); }); }); L.forEach(o => e.remove(o));
      K.forEach((l, a) => {
        const [ad, yon, uzak] = a.split('|'), yap = ad === 'ZB_Yapraklar'; let n = 0, ni = 0; l.forEach(m => { n += m.geometry.attributes.position.count; ni += m.geometry.index.count; });
        const P = new Float32Array(n * 3), N = yap && new Int8Array(n * 4), C = new Uint8Array(n * 4), I = new Uint32Array(ni), q = new T.Quaternion(); n = ni = 0;
        l.forEach(m => {
          const { position: p, normal: w, color: c } = m.geometry.attributes, ix = m.geometry.index; q.setFromRotationMatrix(new T.Matrix4().extractRotation(m.matrixWorld));
          for (let i = 0; i < ix.count; i++) I[ni++] = ix.getX(i) + n;
          for (let i = 0; i < p.count; i++, n++) {
            v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).toArray(P, n * 3); C[n * 4] = c.getX(i) * 255 + 0.5; C[n * 4 + 1] = c.getY(i) * 255 + 0.5; C[n * 4 + 2] = c.getZ(i) * 255 + 0.5; C[n * 4 + 3] = 255;
            if (yap) { v.fromBufferAttribute(w, i).applyQuaternion(q); N[n * 4] = Math.round(v.x * 127); N[n * 4 + 1] = Math.round(v.y * 127); N[n * 4 + 2] = Math.round(v.z * 127); }
          }
        });
        const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('color', new T.InterleavedBufferAttribute(new T.InterleavedBuffer(C, 4), 3, 0, true)); if (yap) g.setAttribute('normal', new T.InterleavedBufferAttribute(new T.InterleavedBuffer(N, 4), 3, 0, true)); g.setIndex(new T.BufferAttribute(I, 1));
        const h = { value: 0 }, m = kararir(mat(yap ? { vertexColors: true, side: T.DoubleSide, roughness: 0.82 } : { vertexColors: true, flatShading: true }), false, false, h, yap ? 'yaprak' : 'odun'), o = new T.Mesh(g, m);
        mz[ad + '#' + yon + (uzak > 0 ? '#uzak' + uzak : '')] = m; if (yon) yakinlar.push([h, yon.split(' ').map(a => YN[a]), uzak > 0 && o]); golge(o, uzak !== '1'); S.add(o);
      });
    }
    async function yer(y) {
      YER = y; KT = y.kat || {}; alan = new Set(y.zemin); kapali = new Set([...y.duvarlar, ...y.esyalar.filter(e => e.gecilmez).map(e => e.id)]); zor = new Set(y.esyalar.filter(e => e.zor).map(e => e.id));
      const n = y.zemin.map(HX.konum), en = i => [Math.min(...n.map(p => p[i])) - 1.5, Math.max(...n.map(p => p[i])) + 1.5], [x0, x1] = en(0), [z0, z1] = en(1);
      kutu.set(x0, z0, x1 - x0, z1 - z0); sisT.width = Math.round((x1 - x0) * 12); sisT.height = Math.round((z1 - z0) * 12); sis.dispose(); sisD.clear(); kesD.clear(); sisYT.width = Math.ceil(sisT.width / 4); sisYT.height = Math.ceil(sisT.height / 4); sisY.dispose(); gorK = '';
      { const o = 6, g = (acT.width = Math.round((x1 - x0) * o), acT.height = Math.round((z1 - z0) * o), acT.getContext('2d')); g.fillStyle = '#000'; g.fillRect(0, 0, acT.width, acT.height); g.filter = 'blur(2px)'; g.fillStyle = '#fff';
        const duvar = new Set(y.duvarlar); alan.forEach(k => { if (duvar.has(k)) return; g.beginPath(); kose(k, 1.02).forEach(([x, z]) => g.lineTo((x - x0) * o, (z - z0) * o)); g.fill(); }); acD.dispose(); acD.needsUpdate = true; }
      zemin.scale.set(x1 - x0, z1 - z0, 1); zemin.position.set((x0 + x1) / 2, 0, (z0 + z1) / 2);
      const gor = GORUNUM[y.k] || GORUNUM.zindan, DK = { ...DOKU, ...gor.doku }, adlar = [...new Set(Object.keys(gor.renk).map(a => (DK['ZB_' + a] || [])[0]).filter(Boolean))], [g3, golgeT, boyaT, ...dokular] = await Promise.all([sec.ac(y.k), dokuAl(y.k + '-golge'), gor.boya ? dokuAl(gor.boya[0], true) : null, ...adlar.flatMap(a => [dokuAl(a + '-renk', true), dokuAl(a + '-nor'), dokuAl(a + '-puruz')])]);
      const e = g3.scene, mesale = [], B = new T.Box3(), yanar = ad => !y.isik || ad in y.isik;
      if (golgeT) { golgeT.channel = 1; golgeT.wrapS = golgeT.wrapT = T.ClampToEdgeWrapping; }
      const dokulu = ad => {
        const o = { flatShading: ad !== 'ZB_Cuval' }; if (golgeT && ad !== 'ZB_Cim_Uzak') o.aoMap = golgeT;
        if (ad === 'ZB_Su') return { flatShading: true, side: T.DoubleSide, roughness: 0.13 };
        if (ad === 'ZB_Su_Duz') return { ...o, roughness: 0.15 };                                // birikinti, yalak: düz parlak su
        if (ad === 'ZB_Demir') Object.assign(o, { metalness: 0.5, roughness: 0.55 });
        const i = DK[ad] ? adlar.indexOf(DK[ad][0]) * 3 : -1; if (i < 0 || !dokular[i]) return o;
        [0, 1, 2].forEach(n => { if (dokular[i + n]) dokular[i + n].repeat.setScalar(1 / DK[ad][1]); });
        return Object.assign(o, { map: dokular[i], normalMap: dokular[i + 1], normalScale: new T.Vector2(1.1, -1.1), roughnessMap: dokular[i + 2], roughness: 1 });
      };
      if (kapandi) return;
      if (boyaT) { boyaT.wrapS = boyaT.wrapT = T.ClampToEdgeWrapping; uBoya.value = boyaT; uBoyaK.value.fromArray(gor.boya, 1); uDuz.value.fromArray(gor.duz); uTop.value = dokular[adlar.indexOf(DK.ZB_Toprak[0]) * 3]; }
      bitkiKur(e);
      e.traverse(o => {
        if (!o.isMesh) return;
        const ad = o.material.name;
        if (ad === 'ZB_Alev') { o.visible = false; let m = o; while (m.parent && !/^Mesale_\d+$/.test(m.name)) m = m.parent; if (yanar(m.name)) alevler.push(o); return; }                  // yerine canlı alev çizilir
        let n = o; while (n.parent && n.parent !== e) n = n.parent;
        const yon = n.userData.yon || '', ma = YERDE.has(ad) ? ad : ad + '#' + yon;              // her dış yanın malzemesi ayrı: kameraya yakın olan saydamlaşır (derlenen program aynı)
        if (!mz[ma]) {
          const h = YERDE.has(ad) ? null : { value: 0 }; if (h && yon && yon !== 'ic') yakinlar.push([h, yon.split(' ').map(a => YN[a]).filter(Boolean)]);
          mz[ma] = kararir(mat(dokulu(ad)), ad === 'ZB_Su', !!gor.tas && ad === 'ZB_Zemin' && !!dokular[adlar.indexOf('zemin') * 3 + 1], h, boyaT && ad.startsWith('ZB_Cim') ? 'boya' : '');
        }
        if (ad === 'ZB_Cuval') yumusat(o.geometry);
        o.material = mz[ma]; golge(o, !['ZB_Zemin', 'ZB_Su', 'ZB_Su_Duz', 'ZB_Camur'].includes(ad));
      });
      S.add(e); e.updateMatrixWorld(true); uDip.value = dokular[adlar.indexOf((DK[gor.renk.Zemin ? 'ZB_Zemin' : 'ZB_Toprak'])[0]) * 3] || null;
      e.traverse(o => { if (o.isMesh && o.material === mz.ZB_Su) kiyiKur(o); });
      e.children.forEach(o => { if (o.name.startsWith('Kemer')) o.visible = false; }); eskiYaw = null;
      e.traverse(o => { if (/^Mesale_\d+$/.test(o.name) && yanar(o.name)) { const m = o.matrixWorld.elements, v = B.setFromObject(o).getCenter(new T.Vector3()); if (o.userData.dis) { v.y = Math.min(1.95, v.y - 0.1); v.dis = new T.Vector3(m[0], 0, m[2]).normalize(); } mesale.push(v); } });
      if (mesale.length) (MESALE[y.k] || []).forEach(([x, z]) => {
        const v = mesale.reduce((a, b) => (Math.hypot(b.x - x, b.z - z) < Math.hypot(a.x - x, a.z - z) ? b : a)), l = new T.PointLight('#fff', 1, 11, 1.6);
        if (v.dis) l.position.copy(v).addScaledVector(v.dis, 0.35); else if (gor.iceri) { const a = kutu.x + kutu.z / 2 - v.x, b = kutu.y + kutu.w / 2 - v.z, c = gor.iceri / Math.hypot(a, b); l.position.set(v.x + a * c, 2, v.z + b * c); } else l.position.set(v.x, 1.9, v.z + (v.z > 5 ? -0.5 : 0.5)); S.add(l); mesaleler.push(l);
      });
      tunekKur();
      if (y.isik && y.isik.ates) atesKur(y.isik.ates, y.k !== 'magara');
      if (y.karanlik || y.gece) { elIsik = new T.PointLight('#ffb474', 0, 9, 1.5); S.add(elIsik); }
      { const D = HK.aydin(y), o = 3, g = (aydT.width = Math.ceil((x1 - x0) * o), aydT.height = Math.ceil((z1 - z0) * o), aydT.getContext('2d')); g.fillStyle = '#000'; g.fillRect(0, 0, aydT.width, aydT.height); g.filter = 'blur(1px)';
        g.globalCompositeOperation = 'lighten'; D.forEach((u, k) => { const c = u <= 4 ? 255 : u === 5 ? 150 : 60; g.fillStyle = `rgb(${c},${c},${c})`; g.beginPath(); kose(k, 1.15).forEach(([x, z]) => g.lineTo((x - x0) * o, (z - z0) * o)); g.fill(); }); ayd.dispose(); ayd.needsUpdate = true; }
      alevKur(); tozKur(); gorunum(gor);
    }
    /* Ağaçlara çıkılan yerler: dalların arasında çakılmış birkaç tahta ve sarkan ip merdiven (çıkılabildiği uzaktan belli olsun). Hepsi tek ağda */
    function tunekKur() {
      const du = new Set(YER.duvarlar), l = Object.keys(KT).filter(k => KT[k][1] && !du.has(k)); if (!l.length) return;
      const P = [], C = [], M = new T.Matrix4(), N = new T.Matrix4(), rk = new T.Color(), v = new T.Vector3(); let h = 4271; const r = () => (h = (h * 16807) % 2147483647) / 2147483647;
      const kutuK = (renk, sx, sy, sz, x, y, z, rx = 0, rz = 0) => { const g = new T.BoxGeometry(sx, sy, sz).toNonIndexed(), p = g.attributes.position; rk.set(renk).multiplyScalar(0.85 + r() * 0.3); N.makeRotationFromEuler(new T.Euler(rx, (r() - 0.5) * 0.06, rz)).setPosition(x, y, z).premultiply(M); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(N); P.push(v.x, v.y, v.z); C.push(rk.r, rk.g, rk.b); } g.dispose(); };
      l.forEach(k => {
        const d = duru(k), [x, z] = HX.konum(k); M.makeRotationY(Math.atan2(d.x - x, d.z - z)).setPosition(d.x, d.y, d.z);   // +z: gövdeden dışarı
        for (let i = 0; i < 5; i++) kutuK(['#7a5a3a', '#6b4d31', '#846443'][i % 3], 0.2, 0.05, 1.06 + r() * 0.14, -0.44 + i * 0.22, -0.03, (r() - 0.5) * 0.08);
        [-0.32, 0.32].forEach(q => kutuK('#4b3623', 1.16, 0.08, 0.08, 0, -0.1, q)); [-0.34, 0.34].forEach(q => kutuK('#4b3623', 0.07, 0.75, 0.07, q, -0.38, -0.05, 0.75));
        const n = Math.round(d.y / 0.3); [-0.16, 0.16].forEach(q => kutuK('#a8905f', 0.03, d.y, 0.03, q, -d.y / 2, 0.58)); for (let i = 1; i < n; i++) kutuK('#7a5a3a', 0.38, 0.045, 0.05, 0, -i * 0.3, 0.58, 0, (r() - 0.5) * 0.08);
      });
      const g = geo(P); g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); g.computeVertexNormals(); S.add(golge(new T.Mesh(g, kararir(mat({ vertexColors: true, flatShading: true }), false, false, { value: 0 }))));
    }
    /* Kamp ateşi: çatılmış odunlar, kor, üç alev ve kendi ışığı; taş: çemberi de çizilsin mi (mağaranın modelinde zaten var). Kodla çizilir, dosya yok */
    function atesKur(k, tas) {
      const [x, z] = HX.konum(k), g = new T.Group(); g.position.set(x, 0, z); let h = 913; const r = () => (h = (h * 16807) % 2147483647) / 2147483647;
      const koyM = (geo, renk, holo = { value: 0 }, ek) => { const o = golge(new T.Mesh(geo, kararir(mat({ color: renk, flatShading: true, ...ek }), false, false, holo))); atilacak.push(geo); g.add(o); return o; };
      if (tas) for (let i = 0; i < 10; i++) { const a = (i + r() * 0.3) / 10 * 2 * PI, o = koyM(new T.DodecahedronGeometry(0.13 + r() * 0.05), ['#6d6a62', '#5c5a55', '#7a756a'][i % 3]); o.position.set(Math.cos(a) * 0.55, 0.05, Math.sin(a) * 0.55); o.rotation.set(r() * 3, r() * 3, r() * 3); o.scale.y = 0.75; }
      for (let i = 0; i < 6; i++) {                                     // ortada birbirine yaslanan odunlar: ucu yanık
        const a = i / 6 * 2 * PI + r() * 0.3, b = 0.62 + r() * 0.12, o = new T.Group(), u = koyM(new T.CylinderGeometry(0.045, 0.06, b * 0.6, 7), ['#6b4a30', '#7a5537', '#5d402b'][i % 3]), y = koyM(new T.CylinderGeometry(0.03, 0.045, b * 0.4, 7), '#17110d');
        u.position.y = b * 0.3; y.position.y = b * 0.8; o.add(u, y); o.position.set(Math.cos(a) * 0.36, 0.02, Math.sin(a) * 0.36); o.rotation.set(Math.sin(a) * -0.72, 0, Math.cos(a) * 0.72); g.add(o);
      }
      const kor = koyM(new T.CylinderGeometry(0.3, 0.36, 0.05, 11), '#2a1510', undefined, { emissive: '#ff4a10', emissiveIntensity: 0.9 }); kor.position.y = 0.03;
      [[0, 0.42, 0, 2.1], [0.13, 0.3, 0.06, 1.35], [-0.11, 0.28, -0.08, 1.25]].forEach(([a, b, c, boy]) => { const o = new T.Mesh(new T.PlaneGeometry(0.01, 0.01)); o.visible = false; o.position.set(a, b, c); o.userData.boy = boy; g.add(o); alevler.push(o); });
      S.add(g); const l = new T.PointLight('#ff8636', ATES_GUC, 12, 1.6); l.position.set(x, 1.15, z); l.userData.ates = true; l.userData.guc = ATES_GUC; S.add(l); mesaleler.push(l);
    }
    // Kameranın görmesi gerekenler: haritada görünen askerler ve imlecin altındaki yer
    function ortYeri() {
      let n = 0; const koy = (x, y, z, w) => { if (n < ORT_EN) uOrt.value[n++].set(x, y, z, w); };
      kisi.forEach(p => { if (p.goz > 0.05) koy(p.g.position.x, p.g.position.y + (p.olum ? 0.5 : 1), p.g.position.z, p.goz); });
      if (ustunde) { const q = yer3(ustunde); koy(q[0], q[2] + 0.1, q[1], 0.9); } uOrtN.value = n; uPik.value = G.getPixelRatio();
    }
    /* Alevler (hepsi tek çizim): kameraya dönük kareler, biçimi ve titremesi malzemenin içinde. Duvar alçalınca yerleri yeniden okunur */
    const alevler = [], SIS_G = 'uniform sampler2D uSis;\n'; let alevM = null, tozB = null;
    const canliMat = (vs, fs) => { const m = new T.ShaderMaterial({ uniforms: { uSaat, uSis: { value: sis }, uKutu: { value: kutu }, uPx: { value: 1 } }, vertexShader: 'uniform float uSaat,uPx;uniform vec4 uKutu;varying vec2 vU,vS;varying float vT;\n' + vs, fragmentShader: SIS_G + 'uniform float uSaat;varying vec2 vU,vS;varying float vT;\n' + fs, transparent: true, depthWrite: false, blending: T.AdditiveBlending }); atilacak.push(m); return m; };
    function alevKur() {
      if (!alevler.length) return;
      alevM = new T.InstancedMesh(new T.PlaneGeometry(1.5, 1.5), canliMat(
        'varying float vB;void main(){vU=uv*2.-1.;vec4 m=modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.);vT=m.x*1.7+m.z*2.3;vS=(m.xz-uKutu.xy)/uKutu.zw;vec4 g=viewMatrix*m;float b=length(instanceMatrix[0].xyz);vB=b;g.xy+=position.xy*b;g.z+=.25;gl_Position=projectionMatrix*g;}',
        `varying float vB;void main(){float t=uSaat+vT;vec2 p=vU*2.1;p.y+=.28;float y=clamp((p.y+.35)/1.15,0.,1.);
p.x+=(sin(t*7.+p.y*6.)*.07+sin(t*12.3+p.y*11.)*.04)*y;float w=.23*sqrt(max(0.,1.-y))*(.55+.9*smoothstep(0.,.3,y))*(1.+.12*sin(t*9.1));
float a=smoothstep(w,w*.25,abs(p.x))*smoothstep(-.37,-.2,p.y)*smoothstep(.85+.1*sin(t*8.),.25,p.y);
vec3 c=mix(vec3(1.,.32,.05),vec3(1.,.86,.5),smoothstep(.25,.95,a*(1.15-y*.6)))*a*1.5;
float h=max(0.,1.-length(vU));c+=vec3(1.,.45,.14)*h*h*h*(.42+.05*sin(t*6.3)+.04*sin(t*10.7));
gl_FragColor=vec4(c*mix(vB>1.1?.3:.1,1.,smoothstep(.1,.9,texture2D(uSis,vS).r)),1.);}`), alevler.length);
      alevM.frustumCulled = false; S.add(alevM); atilacak.push(alevM.geometry); eskiYaw = null;
    }
    function alevYeri() { const B = new T.Box3(), M = new T.Matrix4(), v = new T.Vector3(); alevler.forEach((o, i) => { o.updateWorldMatrix(true, false); B.copy(o.geometry.boundingBox || (o.geometry.computeBoundingBox(), o.geometry.boundingBox)).applyMatrix4(o.matrixWorld).getCenter(v); let a = o, gor = true; while ((a = a.parent)) if (!a.visible) gor = false; const b = o.userData.boy || 1; alevM.setMatrixAt(i, M.makeScale(b, b, b).setPosition(v.x, gor ? v.y : -50, v.z)); }); alevM.instanceMatrix.needsUpdate = true; }
    // Havada asılı tozlar: tek çizim, yalnızca görülen yerde
    function tozKur() {
      const n = 170, v = new Float32Array(n * 3); for (let i = 0; i < n; i++) { v[i * 3] = kutu.x + rast() * kutu.z; v[i * 3 + 1] = 0.3 + rast() * 3; v[i * 3 + 2] = kutu.y + rast() * kutu.w; }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(v, 3)); atilacak.push(g);
      tozB = new T.Points(g, canliMat(`void main(){vec3 p=position;float f=p.x*3.1+p.z*5.7;p+=vec3(sin(uSaat*.13+f)*.8,sin(uSaat*.21+f*1.7)*.35,cos(uSaat*.11+f*.6)*.8);vT=.5+.5*sin(uSaat*.5+f*2.);
vS=(p.xz-uKutu.xy)/uKutu.zw;vU=vec2(0.);vec4 g=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*g;gl_PointSize=uPx*.055/-g.z;}`,
        'void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(.75,.78,.9)*max(0.,1.-r)*.55*vT*smoothstep(.4,.95,texture2D(uSis,vS).r),1.);}'));
      tozB.frustumCulled = false; S.add(tozB);
    }
    const canli = t => { if (azalt()) return; uSaat.value = t % 3600; mesaleler.forEach((l, i) => { l.intensity = l.userData.guc * (0.93 + 0.05 * Math.sin(t * 7.3 + i * 2.1) + 0.04 * Math.sin(t * 11.9 + i * 4.7)); }); };

    // Kameraya bakan dış duvar, ev ve kayalık: kamera döndükçe uYakin yumuşakça artar (hologram, kararir). Köşedekiler iki yana da bağlıdır ('kuzey bati')
    const YN = { kuzey: [0, -1], guney: [0, 1], bati: [-1, 0], dogu: [1, 0] };
    function duvarlar() {
      if (eskiYaw === yaw) return; eskiYaw = yaw;
      const x = Math.sin(yaw), z = Math.cos(yaw);
      yakinlar.forEach(([h, y, uzak]) => { const v = Math.max(0, ...y.map(a => yum((a[0] * x + a[1] * z - 0.15) / 0.4))); h.value = uzak ? -v : v; if (uzak) uzak.visible = v < 0.99; });
      if (alevM) alevYeri();
    }

    /* ───────── Askerler ───────── */
    const kisi = new Map(), acik = {}, yuzler = {};
    const model = ad => (acik[ad] = acik[ad] || sec.ac(ad));
    const ayakta = p => !p.v.olu;
    // Malzemeye hareket, vuruş ışığı ve görünürlük eklenir. tur: 'govde' (bükülür), 'golge' (gövdenin gölgesi), 'taban', 'isk' (kemikleri iskelet.js oynatır)
    function canlan(m, p, tur) {
      m.onBeforeCompile = s => {
        s.uniforms.uGoz = p.uGoz;
        if (tur === 'isk') {                                           // rengi köşelerinde: kendi ışığı da o renkten; metal ve parlayan yerler aTur'dan
          s.uniforms.uIsik = p.uIsik; s.uniforms.uParla = p.uParla; s.vertexShader = IS.MALZ.v(s.vertexShader);
          s.fragmentShader = 'uniform vec3 uIsik;\n' + IS.MALZ.f(s.fragmentShader).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance*=vColor.rgb;totalEmissiveRadiance+=uIsik*(.3+1.6*diffuseColor.rgb);');
        } else if (tur !== 'taban') { s.uniforms.uBuk = p.uBuk; s.vertexShader = s.vertexShader.replace('#include <common>', BUK).replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed=bukM(position.y)*transformed;transformed.y*=1.+uBuk.w;'); }
        // Işığın dışında kalan asker silüete döner; beyazlatan hiçbir ek ışık yok
        if (tur !== 'golge') { Object.assign(s.uniforms, { uFener, uIsi, uCap, uGkor, uAyd, uAyK: { value: kutu } }); s.vertexShader = DUN(s.vertexShader);
          s.fragmentShader = FENER + s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\nif(uCap.z>.5){vec3 c=karanlikTa(gl_FragColor.rgb,fener(vDun.xz));gl_FragColor.rgb=max(vec3(0.),mix(vec3(dot(c,vec3(.3,.59,.11))),c,1.+uIsi.w));}'); }
        if (tur !== 'golge') s.fragmentShader = 'uniform float uGoz;\n' + s.fragmentShader.replace('void main() {', 'void main() {\n' + GOZ);
        if (tur === 'govde') {
          s.uniforms.uIsik = p.uIsik; s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal=bukM(position.y)*objectNormal;');
          s.fragmentShader = 'uniform vec3 uIsik;\n' + s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=uIsik*(.3+1.6*diffuseColor.rgb);');
        }
      };
      m.customProgramCacheKey = () => 'savas-' + tur;
      return m;
    }
    /* Tabanın yüzü: iki kollu örgü (oyuncu barının kenarıyla aynı), ortası koyu taş.
       Kural: tam renk yalnızca SENİN tabanında; dostlarda aynı renk kısık, düşmanlarda koyu lal */
    const yuz = renk => (yuzler[renk] = yuzler[renk] || doku(384, 384, (g, w) => {
      const c = w / 2, n = 12, R0 = c * 0.8, E = c * 0.105, dil = 2 * PI / n, daire = r => { g.beginPath(); g.arc(c, c, r, 0, 7); };
      g.fillStyle = '#141118'; daire(c); g.fill();
      const gr = g.createRadialGradient(c * 0.8, c * 0.75, 0, c, c, c * 0.7); gr.addColorStop(0, '#5d555c'); gr.addColorStop(1, '#39343d'); g.fillStyle = gr; daire(c * 0.62); g.fill();
      const kol = (f, a, b) => { g.beginPath(); for (let i = 0; i <= 24; i++) { const t = a + (b - a) * i / 24, q = R0 + E * Math.sin(n * t / 2 + f); g.lineTo(c + q * Math.cos(t), c + q * Math.sin(t)); } };
      const ciz = (f, a, b) => {
        kol(f, a, b); g.strokeStyle = '#0a080d'; g.lineWidth = c * 0.125; g.stroke();
        kol(f, a - 0.012, b + 0.012); g.strokeStyle = renk; g.lineWidth = c * 0.078; g.stroke(); g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = c * 0.02; g.stroke();
      };
      for (let i = 0; i < n; i++) ciz(i % 2 ? 0 : PI, (i - 0.5) * dil, (i + 0.5) * dil);   // iki kol her kesişmede sırayla üste çıkar
      for (let i = 0; i < n; i++) ciz(i % 2 ? PI : 0, (i - 0.5) * dil, (i + 0.5) * dil);
      g.strokeStyle = '#0a080d'; g.lineWidth = c * 0.03; daire(c * 0.64); g.stroke();
    }));
    const tabanG = new T.CylinderGeometry(R * KAPAK, R, YUK, 48, 1, true), kapakG = new T.CircleGeometry(R * KAPAK, 48); atilacak.push(tabanG, kapakG);

    /* Resimli piyon: taş çerçeveli yuvarlak resim, küçük ayak. Ölçüler 1 boya göre (hareketler askerinkiyle aynı) */
    const pCerceve = new T.TorusGeometry(0.345, 0.036, 10, 40).translate(0, 0.62, 0), pResim = new T.CircleGeometry(0.33, 40), pAyak = new T.CylinderGeometry(0.07, 0.17, 0.27, 20).translate(0, 0.135, 0);
    const pOn = pResim.clone().translate(0, 0.62, 0.018), pArka = pResim.clone().rotateY(PI).translate(0, 0.62, -0.018); atilacak.push(pCerceve, pResim, pAyak, pOn, pArka);
    function piyonResmi(src, ad, renk) {
      const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
      const harf = () => { g.fillStyle = renk; g.fillRect(0, 0, 256, 256); g.fillStyle = '#e8dfd0'; g.font = '700 150px Eczar, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText((ad.trim()[0] || '?').toLocaleUpperCase('tr'), 128, 140); };
      harf();
      if (src) {
        const im = new Image();
        im.onload = () => {
          const o = Math.max(256 / im.width, 256 / im.height), h = im.height * o, w = im.width * o;
          g.drawImage(im, (256 - w) / 2, (256 - h) * 0.15, w, h);
          try { g.getImageData(0, 0, 1, 1); } catch (e) { c.width = 256; harf(); }      // file:// üzerinde tarayıcı resmi 3D'ye vermez: baş harf kalır
          t.needsUpdate = true; kirli = true;
        };
        im.src = src;                                                   // inmezse baş harf kalır
      }
      return t;
    }
    function piyonKur(p) {
      const g = new T.Group(), tas = canlan(new T.MeshStandardMaterial({ color: '#8d857c', roughness: 0.85, flatShading: false }), p, 'govde');
      const t = piyonResmi(p.v.img ? (sec.resim ? sec.resim(p.v.img) : p.v.img) : '', p.v.ad || '?', ton(p.v.renk, 0.8, 0.5));   // resmi yoksa kendi renginde baş harf
      const res = canlan(new T.MeshStandardMaterial({ map: t, roughness: 0.75, emissive: '#fff', emissiveMap: t, emissiveIntensity: 0.3 }), p, 'govde');
      p.sil.push(tas, res, t);
      [[pCerceve, tas], [pAyak, tas], [pOn, res], [pArka, res]].forEach(([a, m]) => g.add(new T.Mesh(a, m)));
      return g;
    }
    /* İskeletli asker (dosyasında kemik varsa): kolunu, bacağını, silahını iskelet.js oynatır. Sınıf başına bir kalıp (gövde + eldekiler tek ağ), kişi başına yalnızca kemikler ve malzeme */
    let IS = null; const kaliplar = {}, iskGolge = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking }); atilacak.push(iskGolge);
    // Dosya adı → sınıf: 'monk_k' (kadın hâli) keşişin kurallarıyla oynar
    const sinifi = m => (MODEL[m] ? m : String(m).replace(/_k$/, ''));
    const kemikli = s => { let v = false; s.traverse(o => { if (o.isSkinnedMesh) v = true; }); return v; };
    async function iskeletKur(p, ad, asker, gor, sinif) {
      if (!kok.ISKELET) throw new Error('savas/iskelet.js yüklenmemiş');
      const silah = await model('silahlar').then(g => g.scene, e => { console.warn('Silahlar açılamadı, elleri boş duracak:', e); return null; });
      if (kapandi) return new T.Group();
      sinif = sinif || sinifi(ad); const an = gor ? [ad, sinif, gor.yazi].join('|') : ad;
      IS = IS || kok.ISKELET(T); if (!kaliplar[an]) { kaliplar[an] = IS.kalip(asker, silah, sinif, undefined, gor); atilacak.push(kaliplar[an].geo); }
      const m = canlan(new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.74, emissive: '#fff', emissiveIntensity: 0.2 }), p, 'isk'), b = IS.kur(kaliplar[an], m, p.tohum), g = b.nesne;
      p.sil.push(m, { dispose: b.at }); b.parla = IS.parla(sinif); g.isk = b; return g;
    }
    async function askerKur(p, ad) {
      const gor = gorunusu(p.v); if (gor) {                                                    // oyuncunun seçtiği görünüş: gövde kılığından, baş seçtiği modelden, silah sınıfından
        const d = kok.GORUNUS.dosya(gor, /_k$/.test(ad) ? 'f' : ''), b = kok.GORUNUS.bas(gor), [x, y] = await Promise.all([model(d), b === d ? null : model(b)]);
        return iskeletKur(p, d, x.scene, { g: gor, yazi: p.v.gor, ad: d, bas: y && y.scene }, sinifi(ad));
      }
      const ana = sinifi(ad), asker = (await (ana === ad ? model(ad) : model(ad).catch(() => model(ad = ana)))).scene;   // kadın hâli henüz yoksa öbürü gelir
      if (kemikli(asker)) return iskeletKur(p, ad, asker);
      const g = asker.clone(true);
      g.traverse(o => {
        if (!o.isMesh) return;
        const e = o.material, m = canlan(new T.MeshPhysicalMaterial({ map: e.map, color: e.map ? '#fff' : e.color, roughness: 0.7, clearcoat: 0.1, clearcoatRoughness: 0.5, emissive: '#fff', emissiveMap: e.map, emissiveIntensity: e.map ? 0.22 : 0 }), p, 'govde');
        o.material = m; p.sil.push(m);
      });
      return g;
    }
    // Gövdeyi kurar ya da değiştirir (sınıf ya da resim değişince). Model gelene kadar yalnızca taban durur
    const gorunusu = v => (v.gor && kok.GORUNUS ? kok.GORUNUS.coz(v.gor) : null);
    function govde(p) {
      const v = p.v, m3 = sec.asker3d !== false && MODEL[sinifi(v.model)], gr = m3 && gorunusu(v), var3d = gr ? Object.assign({}, m3, { boy: 1.85 * kok.GORUNUS.olcek(gr) }) : m3, an = var3d ? v.model + (gr ? '|' + v.gor : '') : 'p|' + v.img + '|' + (v.ad.trim()[0] || '') + v.renk;
      if (p.an === an) return p.hazir;
      p.an = an; p.M = var3d || PIYON;
      const koy = g => {
        if (kapandi || p.an !== an || !kisi.has(p.id)) return;
        if (p.fig) p.ic.remove(p.fig); if (p.isk) p.isk.at();
        p.isk = g.isk || null; p.kalk = p.kacin = null; p.yatti = false; if (p.isk) { p.uBuk.value.set(0, 0, 0, 0); p.kalinti = null; }
        const gm = p.isk ? iskGolge : canlan(new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking }), p, 'golge'); if (!p.isk) p.sil.push(gm);
        p.fig = g; p.malz = []; p.nokta = []; g.scale.setScalar(p.M.boy); g.position.y = YUK;
        g.traverse(o => { if (!o.isMesh) return; golge(o); o.customDepthMaterial = gm; o.userData.kim = p.id; if (!p.isk) p.nokta.push(o.geometry.attributes.position); if (!p.malz.includes(o.material)) { p.malz.push(o.material); o.material.userData = { renk: o.material.color.clone(), isi: o.material.emissiveIntensity }; } });
        p.ic.add(g); p.golgeli = null; boya(p); if (p.olum) p.olum.son = yatis(p, p.olum.d); kirli = true;
      };
      p.hazir = (var3d ? askerKur(p, v.model).catch(e => { console.warn('Asker açılamadı, resimli piyon konuyor:', e); p.M = PIYON; return piyonKur(p); }) : Promise.resolve(piyonKur(p))).then(koy);
      return p.hazir;
    }
    function boya(p) { const a = ayakta(p); p.malz.forEach(m => { m.color.copy(m.userData.renk).multiplyScalar(a ? 1 : 0.5); m.emissiveIntensity = m.userData.isi * (a ? 1 : 0.3); }); if (p.isk) p.uParla.value.copy(p.isk.parla).multiplyScalar(a ? 1 : 0.15); }
    let sayac = 0;
    function yeni(v) {
      const p = { id: v.id, v, k: v.k, tohum: (sayac++) * 1.37 + 0.6, g: new T.Group(), ic: new T.Group(), uBuk: { value: new T.Vector4() }, uIsik: { value: new T.Vector3() }, uParla: { value: new T.Color() }, uGoz: { value: 0 }, M: PIYON, malz: [], nokta: [], sil: [],
        yaw: 0, don: null, yuru: null, saldiri: null, darbe: null, olum: null, kalinti: null, parla: null, siraT: null, bekI: null, vuran: null, goz: 0, gider: false,
        y: 0, dik: null, egik: false, ip: null,                     // y: ayağının boyu · dik: yerinde yükselme ya da düşme
        isk: null, kacin: null, kalk: null, yatti: false, sonH: -9, guc: null, canG: null, karanlik: false };  // isk: iskelet.js'in askeri (yoksa eski heykelcik) · yatti: ölü ve kıpırdamıyor
      const t = golge(new T.Mesh(tabanG, canlan(new T.MeshStandardMaterial({ color: '#1b1720', roughness: 0.55 }), p, 'taban'))); t.position.y = YUK / 2; t.userData.kim = p.id;
      p.halka = golge(new T.Mesh(kapakG, canlan(new T.MeshStandardMaterial({ roughness: 0.5, emissive: '#fff', emissiveIntensity: 0.2 }), p, 'taban')), false); p.halka.rotation.x = -PI / 2; p.halka.position.y = YUK; p.halka.userData.kim = p.id;
      p.taban = t; p.sil.push(t.material, p.halka.material); p.ic.add(t, p.halka); p.g.add(p.ic); p.g.visible = false; S.add(p.g);
      p.et = document.createElement('div'); p.et.className = 'a3-ad'; p.et.innerHTML = '<b></b><i hidden></i>'; p.et.hidden = true; et.append(p.et);
      kisi.set(p.id, p);
      return p;
    }
    function sil(p) { S.remove(p.g); if (p.ip) p.ip.traverse(o => { if (o.geometry) { o.geometry.dispose(); o.material.dispose(); } }); p.et.remove(); p.sil.forEach(m => m.dispose()); kisi.delete(p.id); kirli = true; }
    // Tabanın rengi ve ad etiketi
    function giydir(p) {
      const v = p.v, r = v.dusman ? (v.hedef ? '#ff4d6d' : ton(v.renk, 0.75, 0.62)) : v.ben ? v.renk : ton(v.renk, 0.4, v.hedef ? 1 : 0.62), t = yuz(r), m = p.halka.material;
      if (m.map !== t) { const ilk = !m.map; m.map = m.emissiveMap = t; if (ilk) m.needsUpdate = true; }
      const c = p.et; c.classList.toggle('ben', !!v.ben); c.classList.toggle('dost', !v.dusman && !v.ben); const olu = !!v.olu && p.canG === null; c.classList.toggle('yerde', olu); c.classList.toggle('simdi', !!v.simdi); c.classList.toggle('hedef', !!v.hedef); c.classList.toggle('gizli', !!v.gizli);
      c.style.setProperty('--k', v.renk); c.firstChild.textContent = (v.ben ? 'Sen' : v.ad) + (v.yr && !v.max && !v.olu ? ', yaralı' : '') + (v.yuk ? `, ${v.yuk} ft havada` : '') + (v.sak ? ', saklı' : ''); c.classList.toggle('sakli', !!v.sak);
      const cn = p.canG !== null ? p.canG : v.can, o = v.max ? Math.max(0, Math.min(1, cn / v.max)) : null, b = c.lastChild; if (p.karanlik) { c.firstChild.textContent = '?'; c.classList.add('karanlik'); } else c.classList.remove('karanlik'); b.hidden = o === null || olu || p.karanlik;
      if (o !== null) { b.style.setProperty('--c', (o * 100).toFixed(0) + '%'); b.dataset.s = o > 0.5 ? 'ok' : o > 0.25 ? 'mid' : 'low'; }
    }

    /* ───────── Verilen hâl → hareket ───────── */
    let dur = null, isler = [];                                        // dur: denemede saati elle ilerletmek için
    const saat = () => (dur === null ? performance.now() / 1000 : dur);
    const sonra = (t, f) => { isler.push({ t, f }); isler.sort((a, b) => a.t - b.t); };
    const bitis = p => (p.yuru ? p.yuru.t + p.yuru.Y.sure : 0);
    const yonu = (a, b) => { const x = b.g.position.x - a.g.position.x, z = b.g.position.z - a.g.position.z, d = Math.hypot(x, z) || 1; return [x / d, z / d]; };

    function kisiler(liste) {
      const t = saat(), gelen = new Set(liste.map(x => x.id)), bekle = [], ilk = !kisi.size;
      kisi.forEach(p => { if (!gelen.has(p.id)) { p.gider = true; p.k0 = p.k; } });
      liste.forEach(v => {
        let p = kisi.get(v.id); const once = p && p.v, taze = !p;
        if (taze) { p = yeni(v); const d = duru(v.k, v.yuk); p.y = d.y; p.g.position.set(d.x, d.y, d.z); }
        const gorunmuyordu = p.gider || p.goz === 0; p.gider = false; p.v = v;
        bekle.push(govde(p));
        if (taze) { if (v.olu) { const a = p.M === PIYON ? yaw + PI : p.tohum; p.yaw = p.M === PIYON ? yaw : 0; p.bakti = true; p.olum = { t: -99, d: [Math.sin(a), Math.cos(a)], son: PI / 2 }; } }
        else {
          if (v.k !== p.k) yurut(p, v.k, t, gorunmuyordu);
          else if ((v.yuk || 0) !== (once.yuk || 0) && !p.yuru && !azalt()) { const f = duru(p.k, v.yuk).y - p.y; p.dik = { a: p.y, t, dus: f < 0 && (v.olu || once.yuk - (v.yuk || 0) > 10), s: f < 0 && (v.olu || once.yuk - (v.yuk || 0) > 10) ? Math.max(0.25, Math.sqrt(Math.abs(f) / 9)) : Math.max(0.4, Math.abs(f) / 4) }; }
          const f = v.max && once.max === v.max ? v.can - once.can : 0, oldu = v.olu && !once.olu;
          // Can azaldı ya da düştü: yazı, can çubuğu ve düşme, vuruşun değdiği ana bağlanır
          if (f < 0 || oldu) { const c = carpisma(p, t), g = oldu ? 4 : p.vuran && p.vuran.kritik && Math.abs(p.vuran.t - c) < 0.7 ? 3 : -f * 2 >= v.max ? 2 : 1; p.guc = { t: c, g }; if (c > t) { p.canG = once.can; sonra(c, () => { p.canG = null; if (kisi.has(p.id)) giydir(p); }); } if (oldu) sonra(c + A.tutus.ani + tutma(p, g), u => devril(p, u)); if (f) yazi(p, '−' + -f, ['', '', 'agir', 'kritik', 'oldur'][g] + (g === 4 && p.vuran && p.vuran.kritik ? ' kritik' : ''), c); }
          else if (f > 0) { const c = Math.max(t, bitis(p)); yazi(p, '+' + f, 'iyi', c); sonra(c, u => iyilesir(p, u)); }
          if (!v.olu && once.olu) kalk(p, t);
        }
        if (v.simdi && !(once && once.simdi)) { p.siraT = t; odak = ''; serbest = false; }
        giydir(p);
      });
      // İlk dizilişte herkes karşı taraftakilerin en yakınına bakar
      kisi.forEach(p => { if (p.bakti || p.gider) return; p.bakti = true; const o = [...kisi.values()].filter(x => !!x.v.dusman !== !!p.v.dusman).sort((a, b) => HX.uzak(a.k, p.k) - HX.uzak(b.k, p.k))[0]; if (o) { const [x, z] = yonu(p, o); p.yaw = Math.atan2(x, z); } else p.yaw = p.v.dusman ? -PI / 2 : PI / 2; });
      if (ilk) { const b = kisi.get((liste.find(x => x.ben) || liste.find(x => x.simdi) || liste[0] || {}).id); if (b) bak.set(b.g.position.x, 0.5, b.g.position.z); }
      gorK = ''; kirli = true;
      return Promise.all(bekle);
    }
    /* Kayarak yürüme. Yolu sahne kendisi bulur (ağdan yol gelmez); bulamazsa ya da asker görünmüyorsa doğrudan yerine geçer */
    function yurut(p, k, t, atla) {
      const simdiki = [p.g.position.x, p.g.position.z], bas = p.yuru ? HX.bul(...simdiki) : p.k, dolu = new Set([...kisi.values()].filter(x => x !== p && !x.v.olu && !x.gider).map(x => x.k)), uc = p.v.yuk || 0;
      p.k = k; p.dik = null;
      const yol = atla || azalt() || !YER || !alan.has(bas) ? [] : HX.yol(HX.gez(bas, 120, (a, o) => { if (!alan.has(a)) return Infinity; if (uc) return kapali.has(a) ? 3 : 1; if (kapali.has(a) && !KT[a]) return Infinity; const f = kft(a) - kft(o); return (dolu.has(a) ? 4 : 1) + (zor.has(a) ? 1 : 0) + (f > 0 || f < -5 ? Math.round(Math.abs(f) * 2 / 5) : 0); }), k);
      const n = [[...simdiki, p.y]]; yol.map(a => yer3(a, uc)).forEach(q => { const s = n[n.length - 1]; if (Math.hypot(q[0] - s[0], q[1] - s[1]) > 0.05) n.push(q); });
      if (n.length < 2) { p.yuru = null; p.don = null; const d = duru(k, uc); p.y = d.y; p.g.position.set(d.x, d.y, d.z); return; }
      const [a, b] = n.slice(-2), y0 = yaw0(p, t);
      if (p.saldiri || p.darbe) devret(p, t);
      const Yl = H.yolKur(n); for (let i = 1; i < n.length; i++) Yl.sure += Math.max(0, Math.abs(n[i][2] - n[i - 1][2]) - 0.4) * 0.3;   // tırmanmak zaman alır
      p.yuru = { t, Y: Yl, a: y0 }; p.don = null; p.yaw = Math.atan2(b[0] - a[0], b[1] - a[1]);
    }
    // Askerin o an baktığı yön. Resimli piyonun yüzü hep kameraya dönük durur (yoksa resmi yandan görünmez); düşünce öyle kalır
    const yaw0 = (p, t) => (p.M === PIYON && !p.olum ? yaw : p.yuru ? (p.yuru.y === undefined ? p.yuru.a : p.yuru.y) : p.don ? p.don.a + acisi(p.don.b - p.don.a) * yum((t - p.don.t) / p.don.s) : p.yaw);
    function cevir(p, b, t) { const a = yaw0(p, t); p.yaw = b; p.don = azalt() ? null : { a, b, t, s: A.donus }; }
    // O anki duruş kısa sürede eriyerek yenisine karışır: sıçrama olmaz
    function devret(p, t, s = 0.18) { const v = durus(p, t); p.saldiri = p.darbe = p.kacin = null; p.siraT = null; if (p.isk) p.isk.devret(t, s); else p.kalinti = { t, v, s }; }

    /* Olaylar (zar yere indikten sonra gelir). 'vur': kimin vurduğu; tuttu mu bilinmez. 'hasar': hedef sarsılır. Düşme ve kalkma listeden okunur */
    // Nasıl vurur: dibindekine yakın, uzaktakine uzak; büyü ve yay dibindekine de kendi hareketiyle
    const bicim = (a, n, sl) => (n > 1 || (BUYULU.has(sl) && a.M.uzak === 'buyu') || ((sl === 'ok' || sl === 'arbalet') && a.M.uzak === 'menzil') ? a.M.uzak : a.M.yakin);
    function oynat(o) {
      const a = kisi.get(o.id), b = kisi.get(o.hedef), t = saat();
      if (o.ne === 'vur' && a && ayakta(a)) {
        const h = b && b !== a ? b : null, c = Math.max(t, bitis(a), h ? bitis(h) : 0);
        if (c <= t) vur(a, h, t, o);                                   // hemen: ardından gelen hasar bu vuruşu bilsin
        else { sonra(c, u => vur(a, h, u, o)); if (h) { const n = HX.uzak(a.k, h.k), Qa = bicim(a, n, o.silah), Q = A.saldiri[Qa]; h.vuran = { d: yonu(a, h), t: c + H.vurusAni(Q) + (Q.mermi ? (n * 1.5 - 0.8) / Q.ucusHizi : 0), kim: a.id, nerede: a.k, hedefte: h.k, Q: Qa, tur: a.M.silah, kritik: !!o.kritik, silah: o.silah }; } }   // yürüyen bitirsin; hasar şimdiden o ana bağlanır
      }
      else if (o.ne === 'hasar' && b) sonra(carpisma(b, t), u => sarsil(b, u, o));
      kirli = true;
    }
    /* Hasar hedefe ne zaman değer? Vuruş sürüyorsa onun değdiği an. Masada hasar zardan sonra, DM onaylayınca gelir: o zaman
       vuran bir kez daha vurur ki darbe ile hasar aynı anda olsun. Vuranı bilinmiyorsa ya da araya yürüyüş girdiyse hemen */
    function carpisma(p, t) {
      const w = p.vuran; if (w && w.t > t - 0.6) return Math.max(t, w.t); if (w && w.tekrar) return Math.max(t, bitis(p));
      const a = w && kisi.get(w.kim); if (!a || a === p || t - w.t > 90 || !ayakta(a) || a.goz < 0.5 || a.k !== w.nerede || p.k !== w.hedefte || a.yuru || p.yuru || azalt()) return Math.max(t, bitis(p));
      vur(a, p, t, { kritik: w.kritik, silah: w.silah }); p.vuran.tekrar = true; return p.vuran.t;
    }
    const tutma = (p, g) => (p.vuran ? A.tutus[p.vuran.Q] || 0 : 0.05) + A.tutus.ek[g];
    const cal = (ad, g = 1) => { if (olay.ses) olay.ses(ad, g); };   // ad: SESLER'den

    // Büyünün ve atılan şeyin çıktığı yer (iskelet.js'teki harekete göre): asanın / silahın ucu, iki avucun arası; yoksa sağ el
    const CIKIS = { asaBuyu: 'uc', kutsal: 'uc', itme: 'iki' };
    // o.kritik: doğal 20, vuruş sertleşir · o.iska: doğal 1, hedef kaçınır · o.silah: hakem.js VURUS'tan. Ses ekranda görünene uyar: eldeki silah vururken o.silah, atarken atılan şey
    function vur(a, b, t, o = {}) {
      const n = b ? HX.uzak(a.k, b.k) : 1, sl = o.silah || '', Qa = bicim(a, n, sl), Q = A.saldiri[Qa], y = yaw0(a, t), d = b ? yonu(a, b) : [Math.sin(y), Math.cos(y)];
      const tur = Q.mermi === 'isik' ? (BUYULU.has(sl) ? sl : 'buyu') : Q.mermi ? { mizrak: 'mizrak', balta: 'balta', hancer: 'hancer' }[a.M.mermi] || 'ok' : sl && sl !== 'ok' && sl !== 'arbalet' ? sl : a.M.silah;
      const br = Q.mermi === 'isik' ? (EFEKT[tur] || [])[2] || a.M.isik : '';                         // büyünün rengi: ateş, buz, şimşek kendi renginde; öbürleri sınıfınkinde
      if (b) { cevir(a, Math.atan2(d[0], d[1]), t); if (ayakta(b) && !b.yuru) cevir(b, Math.atan2(-d[0], -d[1]), t + 0.1); }
      if (azalt()) { if (b) b.vuran = { d, t, kim: a.id, nerede: a.k, hedefte: b.k, Q: Qa, tur, kritik: !!o.kritik, silah: sl }; a.parla = { t, g: 0.12, r: [0.7, 0.7, 0.9] }; return; }
      if (a.saldiri || a.darbe || a.siraT !== null) devret(a, t);
      a.saldiri = { t, Q, d, iska: !!o.iska, kritik: !!o.kritik };
      const cikis = t + H.vurusAni(Q); let varis = cikis;
      if (b && Q.mermi) {
        const p = a.g.position, q = b.g.position, m = Math.max(0.2, Math.hypot(q.x - p.x, q.z - p.z) - 0.8), y0 = p.y + a.M.boy * 0.66, y1 = q.y + b.M.boy * 0.56;
        // yolun üstünde biri duruyorsa mermi onun başının üstünden aşar
        const engel = [...kisi.values()].some(x => { if (x === a || x === b || !ayakta(x)) return false; const e = x.g.position.x - p.x, f = x.g.position.z - p.z, s = e * d[0] + f * d[1]; return s > 0.3 && s < m + 0.5 && Math.abs(e * d[1] - f * d[0]) < 0.65; });
        mermi = { t: cikis, basla: t, s: m / Q.ucusHizi, tur: Q.mermi === 'isik' ? 'isik' : a.M.mermi || 'ok', renk: br || a.M.isik || '#9fbcff', kime: b.id, d, a: [p.x + d[0] * 0.5, y0, p.z + d[1] * 0.5], b: [p.x + d[0] * (0.5 + m), y1, p.z + d[1] * (0.5 + m)], kavis: engel ? 1.5 : Q.mermi === 'isik' ? 0.1 : 0.28 };
        if (a.isk) { mermi.kim = a; mermi.el = Q.mermi === 'isik' ? CIKIS[a.isk.sonraki('buyu')] || 'sag' : 'sag'; }   // iskeletli: elinden çıkar
        varis = cikis + mermi.s; sonAtis = { ...mermi, t: varis }; if (Q.mermi === 'isik') sonra(varis, u => { cak = { t: u, x: q.x - d[0] * 0.4, y: y1, z: q.z - d[1] * 0.4, b: 2.1, r: br }; });
      }
      if (b) b.vuran = { d, t: varis, kim: a.id, nerede: a.k, hedefte: b.k, Q: Qa, renk: br, tur, kritik: !!o.kritik && !o.iska, silah: sl };
      sonra(Math.max(t, cikis - (Q.mermi ? 0 : Q.atil + 0.03)), () => cal(Qa === 'menzil' ? (sl === 'arbalet' ? 'arbalet' : 'yay') : Q.mermi === 'isik' ? (SESLER.includes('cik-' + tur) ? 'cik-' + tur : 'buyu-cik') : Qa === 'agir' ? 'savur-agir' : SAVUR[tur] || 'savur'));
      if (!Q.mermi) kilic = { p: a, t0: t + Q.geri + Q.bekle, t1: t + H.vurusAni(Q), l: [] };
      if (b && o.iska) sonra(varis - A.kacin.once, u => { if (ayakta(b) && !b.saldiri && !b.darbe && !b.yuru) b.kacin = { t: u, yon: n % 2 ? 1 : -1 }; });
    }
    function sarsil(p, t, o = {}) {
      const y = yaw0(p, t), d = p.vuran && t - p.vuran.t < 60 ? p.vuran.d : [-Math.sin(y), -Math.cos(y)];   // vuranı bilinmiyorsa önünden
      p.parla = { t, g: p.isk ? 0.12 : 0.2, r: [1, 0.2, 0.14] };
      if (azalt() || p.olum || (p.v.olu && !(p.guc && Math.abs(p.guc.t - t) < 0.3))) return;   // son vuruşu yiyen de önce sarsılır, sonra düşer
      const w = p.vuran && Math.abs(p.vuran.t - t) < 0.7 ? p.vuran : null, kr = !!(o.kritik || (w && w.kritik)), g = Math.max(p.guc && Math.abs(p.guc.t - t) < 0.3 ? p.guc.g : 1, kr ? 3 : 1), tut = tutma(p, g), a = w && kisi.get(w.kim), tur = w ? w.tur : 'yumruk'; if (w) w.tekrar = true;   // bir vuruş bir kez hasar verir
      cal(tur, g); if (kr) cal('kritik', g);
      if (a && a.saldiri && !a.saldiri.Q.mermi) { a.saldiri.ekT = t; a.saldiri.ek = tut + A.tutus.ani; }      // vuran da donar
      if (g > 1) tekme = { t, d, g: [0, 0, 0.05, 0.11, 0.15][g], yakin: [0, 0, 0.025, 0.09, 0.14][g] };
      if (g > 2) { const at = w && A.saldiri[w.Q].mermi, e = EFEKT[at && at !== 'isik' ? 'ok' : tur] || EFEKT.kilic; vurgu = { t, tut, g, d, p, e, kim: w && w.kim, r: (w && w.renk) || e[2] || (p.v.dusman ? (g === 4 ? '#ff5a2b' : '#ffb02e') : '#c2304f'), tohum: rast() * 50 }; }
      kivilcim(p, t, d, tur, g, w && w.renk);
      const x = p.g.position; cak = { t, x: x.x - d[0] * 0.42, y: x.y + p.M.boy * 0.6, z: x.z - d[1] * 0.42, b: 0.45 + 0.15 * g, r: w && w.renk || undefined }; if (sonAtis && sonAtis.kime === p.id && t - sonAtis.t < 60 && sonAtis.tur !== 'isik') sapla(p, sonAtis);
      if (!p.isk || p.saldiri || p.darbe || p.kacin) devret(p, t, p.isk ? 0.1 : 0.18);       // iskeletlinin sarsılması beklerkenki duruşun üstüne biner: gecikmesin
      p.darbe = { t, d, s: A.tutus.guc[g], tut, kay: 0 };
    }
    /* Nereye devrilsin: vuranın tersine; orada duvar ya da başka asker varsa yakın bir açıya */
    const yatis = (p, d) => { const y = p.yaw, L = Math.atan2(d[0], d[1]) - y; let en = PI; p.nokta.forEach(n => { en = Math.min(en, H.yatisAcisi(n.array, p.M.boy, YUK, R, Math.sin(L), Math.cos(L))); }); return Math.min(en === PI ? PI / 2 : en, Math.atan2(YUK, -R * 0.03)); };
    function devril(p, t) {
      if (ayakta(p) || p.olum) return;
      const { x, z } = p.g.position, y = yaw0(p, t), d = p.vuran && t - p.vuran.t < 60 ? p.vuran.d : [-Math.sin(y), -Math.cos(y)], a0 = p.M === PIYON ? y + PI : Math.atan2(d[0], d[1]);   // piyon sırt üstü düşer: resmi yukarıda kalır
      let en = 1e9, a = a0;
      (p.M === PIYON ? [0, 25, -25] : [0, 25, -25, 50, -50, 80, -80]).forEach(s => {
        const q = a0 + s * D; let c = Math.abs(s) * 0.01;
        for (const m of p.isk ? [0.5, 0.9, 1.3] : [0.9, 1.5, 2.1]) {     // iskeletli olduğu yere yıkılır
          const u = x + Math.sin(q) * m * p.M.boy / 1.95, v = z + Math.cos(q) * m * p.M.boy / 1.95, h = HX.bul(u, v);
          kisi.forEach(o => { if (o !== p) c += 2 * Math.max(0, 1 - Math.hypot(u - o.g.position.x, v - o.g.position.z)); });
          if (!alan.has(h) || kapali.has(h)) c += 3;
        }
        if (c < en) { en = c; a = q; }
      });
      if (!azalt()) devret(p, t);
      p.yuru = null; p.don = null; p.yaw = y; p.kalk = null; const yn = [Math.sin(a), Math.cos(a)];
      p.olum = { t: azalt() ? -99 : t, d: yn, son: yatis(p, yn) }; boya(p);
      if (!azalt()) { const o = A.olum, m = p.isk ? p.M.boy * 0.2 : R - o.tepme + p.M.boy * 0.45; sonra(t + (p.isk ? kok.ISKELET.AYAR.olum.yer : o.dusme), u => { cal('dus'); toz = { t: u, x: x + yn[0] * m, z: z + yn[1] * m, y: p.y, b: p.M.boy * 1.5 }; }); }
    }
    function kalk(p, t) {
      if (p.isk) { if (!p.olum) return; p.olum = null; p.yatti = false; if (!azalt()) { p.isk.devret(t, 0.36); p.kalk = { t }; } boya(p); return; }
      const v = durus(p, t); p.olum = null; p.kalinti = azalt() ? null : { t, v, s: 0.6 }; boya(p);
    }

    /* Bir askerin t anındaki duruşu (dünya ekseninde). Her karede baştan hesaplanır: kare hızına bağlı değil, üst üste binen hareket iz bırakmaz */
    function durus(p, t) {
      const v = { x: 0, z: 0, ex: 0, ez: 0, bx: 0, bz: 0, burul: 0 }, sal = p.saldiri, dar = p.darbe;
      if (sal) sal.kay = sal.ek ? H.donma(t - sal.ekT, sal.ek) : 0;
      if (dar) { const u = t - dar.t; dar.kay = H.donma(u, dar.tut, A.tutus.ani); if (u > 0 && u < dar.tut + A.tutus.ani) { const q = 0.022 * dar.s * Math.sin(u * 190) * (1 - u / (dar.tut + A.tutus.ani)); v.x += dar.d[1] * q; v.z -= dar.d[0] * q; } }   // donarken titrer
      const ekle = (q, d) => { const sx = d[1], sz = -d[0]; v.x += q.ileri * d[0] + q.yan * sx; v.z += q.ileri * d[1] + q.yan * sz; v.ex += q.egim * d[0] + q.yatis * sx; v.ez += q.egim * d[1] + q.yatis * sz; v.bx += q.buk * d[0] + q.bukYan * sx; v.bz += q.buk * d[1] + q.bukYan * sz; v.burul += q.burul; };
      if (p.isk) {                                                     // duruşu iskelet.js hesaplar: burada yalnızca biten hareket silinir
        if (p.saldiri && t - p.saldiri.t - p.saldiri.kay >= H.saldiriSuresi(p.saldiri.Q, p.saldiri)) p.saldiri = null;
        if (p.darbe && t - p.darbe.t - p.darbe.kay >= A.darbe.sure) p.darbe = null;
        if (p.kacin && t - p.kacin.t >= A.kacin.sure) p.kacin = null;
        if (p.kalk && t - p.kalk.t >= kok.ISKELET.AYAR.kalk) p.kalk = null;
        p.siraT = null; return v;
      }
      if (p.saldiri) { const q = H.saldiri(t - p.saldiri.t - p.saldiri.kay, p.saldiri.Q, p.saldiri); if (q) ekle(q, p.saldiri.d); else p.saldiri = null; }
      if (p.darbe) { const q = H.darbe(t - p.darbe.t - p.darbe.kay, p.darbe.s); if (q) ekle(q, p.darbe.d); else p.darbe = null; }
      if (p.kacin) { const q = H.kacin(t - p.kacin.t, p.kacin.yon), y = yaw0(p, t); if (q) ekle(q, [Math.sin(y), Math.cos(y)]); else p.kacin = null; }
      if (p.olum) ekle(H.olum(Math.max(0, t - p.olum.t), p.olum.son), p.olum.d);
      if (p.siraT !== null) { const q = azalt() ? null : H.siraGeldi(t - p.siraT), y = yaw0(p, t); if (q) ekle(q, [Math.sin(y), Math.cos(y)]); else p.siraT = null; }
      if (p.kalinti) { const k = 1 - yum((t - p.kalinti.t) / p.kalinti.s); if (k > 0) for (const n in v) v[n] += p.kalinti.v[n] * k; else p.kalinti = null; }
      return v;
    }
    // Havadakinin altında, kimin üstünde durduğu belli olsun diye ince bir çizgi ve yerde halka
    function ipCiz(p) {
      if (!p.ip) { const m = () => new T.LineBasicMaterial({ color: p.v.renk, transparent: true, opacity: 0.75, depthWrite: false }), h = []; for (let i = 0; i < 32; i++) h.push(0.5 * Math.cos(i * PI / 16), 0, 0.5 * Math.sin(i * PI / 16)); p.ip = new T.Group(); p.ip.add(new T.Line(geo([0, 0, 0, 0, 1, 0]), m()), new T.LineLoop(geo(h), m())); p.g.add(p.ip); }
      const k = HX.bul(p.x, p.z), y = p.g.position.y - (KT[k] ? KT[k][2] : 0) - 0.06; p.ip.visible = !!p.v.yuk && y > 0.3 && p.goz > 0.5; p.ip.position.y = -y; p.ip.children[0].scale.y = Math.max(0.01, y);
    }
    function uygula(p, t) {                                            // döner: hâlâ hareketli mi
      if (p.don && t - p.don.t >= p.don.s) p.don = null;
      if (p.yuru) {
        const w = H.yuru(t - p.yuru.t, p.yuru.Y);
        if (w) { p.x = w.x; p.z = w.z; { const Yl = p.yuru.Y; let i = 1; while (i < Yl.n.length - 1 && Yl.u[i] < w.s) i++; const a = Yl.n[i - 1][2], b = Yl.n[i][2], k = (w.s - Yl.u[i - 1]) / (Yl.u[i] - Yl.u[i - 1]); p.y = a + (b - a) * (b > a ? yum(k / 0.55) : yum((k - 0.45) / 0.55)); }   // çıkarken önce yükselir, inerken önce kenara gelir
          p.yuru.y = p.yuru.a + acisi(w.yon - p.yuru.a) * yum((t - p.yuru.t) / 0.16); } else p.yuru = null;
      }
      let eg = null; if (p.tut) { p.yuru = null; [p.x, p.z, p.y] = p.tut; } else if (!p.yuru) {
        eg = duru(p.gider && p.k0 ? p.k0 : p.k, p.v.yuk); p.x = eg.x; p.z = eg.z; p.y = eg.y;
        if (p.dik) { const u = (t - p.dik.t) / p.dik.s; if (u >= 1) p.dik = null; else p.y = p.dik.a + (eg.y - p.dik.a) * (p.dik.dus ? Math.max(0, u) * u : yum(u)); }
      }
      const suz = p.v.yuk && ayakta(p) && !azalt() ? 0.07 * Math.sin(t * 1.7 + p.tohum) : 0;   // havada hafifçe salınır
      const y = yaw0(p, t), v = durus(p, t);
      // Beklerken hareket: sırası gelen, dövüşen, yürüyen ve ölen kıpırdamaz; geçişler yumuşak
      const ist = p.v.simdi || !ayakta(p) || p.yuru || p.saldiri || p.darbe || azalt() ? 0 : A.beklerken.cok, B = p.bekI, gc = B ? B.a + (B.b - B.a) * yum((t - B.t) / A.beklerken.gecis) : 0;
      if (!B || B.b !== ist) p.bekI = { a: gc, b: ist, t };
      if (p.isk) {
        if (!p.yatti) p.isk.kare(t, { x: p.x, z: p.z, yaw: y, boy: p.M.boy, sira: !!p.v.simdi, guc: gc, kisi: p.M.kisi, saldiri: p.saldiri, darbe: p.darbe, kacin: p.kacin, olum: p.olum, kalk: p.kalk, yuru: p.yuru, don: p.don, azalt: azalt() });
        p.yatti = !!p.olum && t - p.olum.t > kok.ISKELET.AYAR.olum.son + 0.7;   // yerde yatan artık hesaplanmaz
      } else {
        const b = H.beklerken(t, p.M.kisi, p.tohum, gc), s = Math.sin(y), c = Math.cos(y);
        p.uBuk.value.set(v.bx * s + v.bz * c + b.buk, v.bx * c - v.bz * s + b.bukYan, v.burul + b.burul, b.nefes || 0);
      }
      // Taban, eğildiği yöndeki kenarının üstünde döner
      const e = Math.hypot(v.ex, v.ez); p.g.position.set(p.x + v.x, p.y + suz + (p.tut ? 0.4 : 0), p.z + v.z); Q2.setFromAxisAngle(Y1, y);
      if (e > 1e-6) { const dx = v.ex / e, dz = v.ez / e; Q1.setFromAxisAngle(V.set(dz, 0, -dx), e); PV.set(dx * R, 0, dz * R); V.copy(PV).applyQuaternion(Q1); p.ic.position.copy(PV).sub(V); p.ic.quaternion.copy(Q1).multiply(Q2); }
      else { p.ic.position.set(0, 0, 0); p.ic.quaternion.copy(Q2); }
      // Çatıda taban eğime yatar, asker dik durur
      const yat = !!eg && !!(eg.ex || eg.ez); if (yat || p.egik) { p.egik = yat; Q1.copy(p.ic.quaternion).invert(); if (yat) Q1.multiply(QT.setFromUnitVectors(Y1, V.set(-eg.ex, 1, -eg.ez).normalize())); else Q1.identity(); PV.copy(Y1).applyQuaternion(Q1); p.taban.quaternion.copy(Q1); p.taban.position.copy(PV).multiplyScalar(YUK / 2); p.halka.position.copy(PV).multiplyScalar(YUK); p.halka.quaternion.copy(Q1).multiply(QX); }
      if (p.v.yuk || p.ip) ipCiz(p);
      let g = 0; if (p.parla) { const u = (t - p.parla.t) / A.darbe.isik; g = u < 0 ? 0 : (u < 0.35 ? 1 : 1 - yum((u - 0.35) / 1.6)) * p.parla.g; p.uIsik.value.fromArray(p.parla.r).multiplyScalar(g); if (u > 2) p.parla = null; } else p.uIsik.value.set(0, 0, 0);
      p.halka.material.emissiveIntensity = !ayakta(p) ? 0 : p.v.simdi ? 0.85 : p.v.ben || p.v.hedef ? 0.5 : 0.14;
      const oynar = !!(p.saldiri || p.darbe || p.kacin || p.kalk || p.yuru || p.dik || p.kalinti || p.don || p.parla || p.siraT !== null || (p.olum && t - p.olum.t < (p.isk ? kok.ISKELET.AYAR.olum.son : H.olumSuresi())) || t - p.bekI.t < A.beklerken.gecis);
      if (!p.isk) return oynar;
      if (oynar) p.sonH = t; return t - p.sonH < 0.7;                  // eteği ve pelerini oturana kadar
    }

    /* ───────── Görüş: bakanların o an üstünde durduğu altıgene göre, yürürken de ───────── */
    // kesif: şimdiye kadar görülen altıgenler. Sahneyi açan verebilir (sec.kesif) ki sayfa yenilenince sis geri gelmesin; yenisi görülünce olay.kesif(küme) söylenir
    let bakan = null, gorK = '', gorS = new Set(); const sisD = new Map(), kesD = new Map(), kesif = sec.kesif || new Set();
    const tekGoz = ([k, ft]) => HK.gorus({ yer: YER, gorus: 'kendi', kisi: { g: k }, bilgi: { g: { taraf: 'oyuncu' } }, yuk: { g: ft } }, 'g');
    function goruntu(t, dt) {
      const goz = bakan && bakan.map(id => kisi.get(id)).filter(Boolean).map(p => { const k = HX.bul(p.g.position.x, p.g.position.z); return [alan.has(k) && !kapali.has(k) ? k : p.k, p.v.yuk || 0]; }), an = goz ? 'g' + goz.join(';') : 'hep';
      let oynar = false, ciz = false;
      if (an !== gorK) {
        gorK = an; gorS = goz ? new Set(goz.flatMap(k => [...tekGoz(k)])) : alan; uSisK.value.w = goz ? 1 : 0; ciz = true;
        if (goz) { const n = kesif.size; gorS.forEach(k => { if (alan.has(k)) kesif.add(k); }); if (kesif.size > n && olay.kesif) olay.kesif(kesif); }
      }
      kisi.forEach(p => {
        const h = !p.gider && p.fig && (!goz || !p.v.dusman || gorS.has(HX.bul(p.x, p.z))) ? 1 : 0;
        if (p.goz !== h) { p.goz = azalt() ? h : h ? Math.min(1, p.goz + dt / 0.22) : Math.max(0, p.goz - dt / 0.3); oynar = true; }
        if (p.gider && p.goz === 0) { sil(p); return; }
        p.uGoz.value = p.goz * (p.v.sak ? 0.5 : 1); p.g.visible = p.goz > 0; p.et.hidden = p.goz <= 0.5;
        const gl = p.goz > 0.6; if (p.golgeli !== gl) { p.golgeli = gl; p.g.traverse(o => { if (o.isMesh && o !== p.halka) o.castShadow = gl; }); }
      });
      for (const k of alan) {
        // sis görüşten yavaş dağılır: önce yer seçilir, sonra üstündeki sis açılır
        const e = kesif.has(k) ? 1 : 0, ev = kesD.has(k) ? kesD.get(k) : e; if (ev !== e || !kesD.has(k)) { const y = azalt() ? e : Math.min(e, ev + dt / 0.9); kesD.set(k, y); ciz = true; if (y !== e) oynar = true; }
        const h = gorS.has(k) ? 1 : 0, ilk = !sisD.has(k), v = ilk ? h : sisD.get(k);
        if (v === h && !ilk) continue;
        const y = azalt() || ilk ? h : h > v ? Math.min(1, v + dt / 0.28) : Math.max(0, v - dt / 0.5); sisD.set(k, y); ciz = true; if (y !== h) oynar = true;
      }
      if (ciz) {
        // kırmızı: şu an görülen, yeşil: keşfedilen (biraz taşar ki kenardaki duvarın dışı da açılsın)
        const g = sisT.getContext('2d'), o = sisT.width / kutu.z, boya = (D, b, r) => { for (const [k, v] of D) { if (!v) continue; g.fillStyle = g.strokeStyle = r(Math.round(v * 255)); g.lineWidth = 2; g.beginPath(); kose(k, b).forEach(([x, z]) => g.lineTo((x - kutu.x) * o, (z - kutu.y) * o)); g.closePath(); g.fill(); g.stroke(); } };
        g.globalCompositeOperation = 'source-over'; g.fillStyle = uYay.value && gorS === alan ? '#f00' : '#000'; g.fillRect(0, 0, sisT.width, sisT.height);
        g.globalCompositeOperation = 'lighten'; boya(kesD, 1.4, c => `rgb(0,${c},0)`); boya(sisD, 1, c => `rgb(${c},0,0)`);
        const y = sisYT.getContext('2d'); y.filter = 'blur(1px)'; y.drawImage(sisT, 0, 0, sisYT.width, sisYT.height); sis.needsUpdate = sisY.needsUpdate = true;
      }
      return oynar;
    }

    /* ───────── Senin işaretin (ışık) ve küçük etkiler: mermi, vuruş ışığı, toz ───────── */
    const isikM = (m, o) => { const x = new T.MeshBasicMaterial({ map: m, color: '#ffe3b0', transparent: true, opacity: o, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }); atilacak.push(x); return x; };
    const havuz = new T.Mesh(new T.PlaneGeometry(3.5, 3.5), isikM(doku(256, 256, isikli(0.55, 0.36)), 0.5)); havuz.rotation.x = -PI / 2; havuz.position.y = 0.03; S.add(havuz);
    const huzme = new T.Mesh(new T.CylinderGeometry(0.42, 0.78, 4.6, 32, 1, true), isikM(doku(8, 128, (g, w, h) => { const r = g.createLinearGradient(0, 0, 0, h); r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(1, 'rgba(255,255,255,1)'); g.fillStyle = r; g.fillRect(0, 0, w, h); }), 0.17)); huzme.position.y = 2.3; S.add(huzme);
    const benek = doku(128, 128, isikli(0.25, 0.55));
    const parlak = (r, b) => { const s = new T.Sprite(new T.SpriteMaterial({ map: benek, color: r, transparent: true, blending: T.AdditiveBlending, depthWrite: false })); atilacak.push(s.material); s.scale.setScalar(b); s.visible = false; S.add(s); return s; };
    const IZ = [0.62, 0.46, 0.34, 0.25, 0.17], cakim = parlak('#ffe9c8', 1), izler = IZ.map(b => parlak('#9fbcff', b)), lamba = new T.PointLight('#9fbcff', 0, 7, 1.6); S.add(lamba);   // lamba hep sahnede (gücü 0): sonradan eklenirse her şey yeniden derlenir
    /* Atılan şeyler: ok, mızrak, hançer, balta. Hepsi +z'ye bakar; hançer ve balta havada takla atar */
    const SILAH = {}; {
      const agac = mat({ color: '#b98a57' }), celik = mat({ color: '#d5dae2', metalness: 0.6, roughness: 0.35 }), tuy = mat({ color: '#efe8d8' }), koyu = mat({ color: '#4a3324' });
      const kur = (ad, l) => { const g = new T.Group(); l.forEach(([geo, m, x, y, z, rx]) => { const o = golge(new T.Mesh(geo, m), true, false); o.position.set(x, y, z); o.rotation.x = rx || 0; g.add(o); atilacak.push(geo); }); g.visible = false; S.add(g); SILAH[ad] = g; };
      const cub = (r, b, n = 6) => new T.CylinderGeometry(r, r, b, n), kon = (r, b) => new T.ConeGeometry(r, b, 6), kutuG = (a, b, c) => new T.BoxGeometry(a, b, c), Q = PI / 2;
      kur('ok', [[cub(0.024, 1), agac, 0, 0, 0, Q], [kon(0.065, 0.2), celik, 0, 0, 0.58, Q], [kutuG(0.014, 0.2, 0.2), tuy, 0, 0, -0.42], [kutuG(0.2, 0.014, 0.2), tuy, 0, 0, -0.42]]);
      kur('mizrak', [[cub(0.032, 1.5), agac, 0, 0, 0, Q], [kon(0.08, 0.32), celik, 0, 0, 0.88, Q]]);
      kur('hancer', [[cub(0.03, 0.2), koyu, 0, 0, -0.2, Q], [kutuG(0.2, 0.035, 0.05), koyu, 0, 0, -0.08], [kutuG(0.075, 0.02, 0.36), celik, 0, 0, 0.12]]);
      kur('balta', [[cub(0.035, 0.85), koyu, 0, 0, 0, Q], [kutuG(0.05, 0.42, 0.2), celik, 0, 0.12, 0.34]]);
    }
    const okIz = new T.Mesh(new T.PlaneGeometry(1.7, 0.09).translate(-0.85, 0, 0), new T.MeshBasicMaterial({ map: doku(64, 4, (g, w, h) => { const r = g.createLinearGradient(0, 0, w, 0); r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(1, 'rgba(255,255,255,1)'); g.fillStyle = r; g.fillRect(0, 0, w, h); }), color: '#dfe6ff', transparent: true, opacity: 0.55, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide })); atilacak.push(okIz.material); okIz.visible = false; S.add(okIz);
    // Hasar gelince atılan şey hedefin gövdesinde bir süre saplı kalır (ıskada kalmaz: olay tuttu mu söylemez, hasar söyler)
    let sonAtis = null, sapli = [];
    const UC = { ok: 0.68, mizrak: 1.04, hancer: 0.3, balta: 0.44 };   // ucunun ortasına uzaklığı
    function sapla(p, m) {
      if (p.isk) {                                                     // göğüs kemiğine takılır: gövdeyle birlikte sallanır, düşer
        const o = SILAH[m.tur].clone(), g = p.g.position, u = UC[m.tur] - 0.06; o.visible = true; o.position.set(g.x - m.d[0] * u, g.y + p.M.boy * 0.66 + 0.1, g.z - m.d[1] * u); o.lookAt(g.x, g.y + p.M.boy * 0.66, g.z);
        S.updateMatrixWorld(); p.isk.kemik('Spine1').attach(o); sapli.push({ o, p, t: saat() }); sonAtis = null; return;
      }
      const o = SILAH[m.tur].clone(), k = 0.45; o.visible = true; o.position.set(m.b[0] + m.d[0] * k, m.b[1], m.b[2] + m.d[1] * k); o.lookAt(o.position.x + m.d[0], o.position.y - 0.12, o.position.z + m.d[1]); S.updateMatrixWorld(); p.ic.attach(o); sapli.push({ o, p, t: saat() }); sonAtis = null; }
    const tozM = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ color: '#a89c94', transparent: true, depthWrite: false, map: doku(256, 256, (g, w) => {
      const c = w / 2, r = g.createRadialGradient(c, c, w * 0.18, c, c, c); r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(0.55, 'rgba(255,255,255,.8)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w);
      g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 70; i++) { const a = rast() * 6.28, d = w * (0.2 + rast() * 0.3); g.fillStyle = `rgba(0,0,0,${0.15 + rast() * 0.3})`; g.beginPath(); g.arc(c + Math.cos(a) * d, c + Math.sin(a) * d, 8 + rast() * 20, 0, 7); g.fill(); }
    }) })); atilacak.push(tozM.material); tozM.rotation.x = -PI / 2; tozM.position.y = 0.05; tozM.visible = false; S.add(tozM);
    let mermi = null, cak = null, toz = null, yazilar = [];
    /* Kılıcın izi: savuruş boyunca silahın ucu ve ortası kaydedilir, aralarına ışıktan bir şerit çekilir. İskeletsizde aynı yay hesapla çizilir.
       Kıvılcım: tek nokta bulutu. Çeliğe kıvılcım, ezici silaha toz, büyüye kendi rengi; kan yok. İkisi de boştayken ekranda yer kaplamaz */
    let kilic = null, kivil = null, tekme = null; const IZ_N = 28, IZ_S = 0.1, KV = 34;
    const izG = new T.BufferGeometry(), izP = new Float32Array(IZ_N * 6), izR = new Float32Array(IZ_N * 6); izG.setAttribute('position', new T.BufferAttribute(izP, 3)); izG.setAttribute('color', new T.BufferAttribute(izR, 3));
    { const ix = []; for (let i = 0; i < IZ_N - 1; i++) { const q = i * 2; ix.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } izG.setIndex(ix); }
    const izAg = new T.Mesh(izG, new T.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, fog: false })); izAg.frustumCulled = false; S.add(izAg); atilacak.push(izAg.material);
    const kvG = new T.BufferGeometry(), kvP = new Float32Array(KV * 3).fill(-50), kvR = new Float32Array(KV * 3); kvG.setAttribute('position', new T.BufferAttribute(kvP, 3)); kvG.setAttribute('color', new T.BufferAttribute(kvR, 3));
    const kvAg = new T.Points(kvG, new T.PointsMaterial({ size: 0.13, map: benek, vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, fog: false })); kvAg.frustumCulled = false; S.add(kvAg); atilacak.push(kvAg.material);
    const kvY = Array.from({ length: KV }, () => [rast() * 2 - 1, rast(), rast() * 2 - 1, 0.45 + rast() * 0.55]);
    function kivilcim(p, t, d, tur, g, renk) { const x = p.g.position; kivil = { t, d, g, x: x.x - d[0] * 0.3, yer: x.y, y: x.y + p.M.boy * 0.62, z: x.z - d[1] * 0.3, n: Math.min(KV, Math.round((EZER.has(tur) ? 12 : DELER.has(tur) ? 10 : 18) * (0.8 + 0.4 * g))), r: new T.Color(renk || (EZER.has(tur) ? '#b9a88e' : '#ffb055')), hiz: (EZER.has(tur) ? 2.1 : 3.6) * (0.85 + 0.15 * g) }; }
    /* İyileşme: ayaktan başlayıp gövdeyi saran, yükselirken sönen sıcak yeşil ve altın ışık taneleri; yerde hafif bir ışık. Herkes için iki çizim (en çok SF kişi); boşken çizilmez. Huzme denendi: karakteri beyazlatıyordu */
    let sifa = [], sifaSes = -9; const SF = 8, SN = 26, sfP = new Float32Array(SF * SN * 3).fill(-50), sfR = new Float32Array(SF * SN * 3), sfG = new T.BufferGeometry(); sfG.setAttribute('position', new T.BufferAttribute(sfP, 3)); sfG.setAttribute('color', new T.BufferAttribute(sfR, 3));
    const sfAg = new T.Points(sfG, new T.PointsMaterial({ size: 0.17, map: benek, vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, fog: false })); sfAg.frustumCulled = false; sfAg.visible = false; S.add(sfAg); atilacak.push(sfAg.material);
    const sfYer = new T.InstancedMesh(new T.PlaneGeometry(2.5, 2.5).rotateX(-PI / 2), new T.MeshBasicMaterial({ map: havuz.material.map, transparent: true, blending: T.AdditiveBlending, depthWrite: false, fog: false }), SF), sfD = new T.Matrix4(), sfC = new T.Color();
    sfYer.setColorAt(0, sfC); sfYer.frustumCulled = false; sfYer.visible = false; S.add(sfYer); atilacak.push(sfYer.material, sfYer);
    const sfY = Array.from({ length: SN }, (_, i) => [i / SN * PI * 2 + rast() * 0.2, 0.4 + rast() * 0.14, rast() * 0.55, 0.75 + rast() * 0.45, i % 3 ? [0.2, 0.62, 0.1] : [0.8, 0.46, 0.1]]);   // açı, uzaklık, gecikme, boyun kaçı kadar yükselir, renk
    function iyilesir(p, t) {
      if (!kisi.has(p.id) || p.gider || p.goz === 0) return;
      if (Math.abs(t - sifaSes) > 0.2) { sifaSes = t; cal('iyiles'); }           // bir büyü birçok kişiyi iyileştirince ses bir kez
      p.parla = { t, g: 0.5, r: [0.2, 0.42, 0.12] }; if (azalt()) return;
      sifa = sifa.filter(x => x.p !== p).slice(1 - SF); sifa.push({ p, t });
    }
    function sifaCiz(t) {
      sifa = sifa.filter(x => t - x.t < 1.75 && kisi.has(x.p.id)); sfAg.visible = sfYer.visible = sifa.length > 0; if (!sifa.length) return false;
      sfAg.material.size = 0.15 * K.projectionMatrix.elements[5];                 // mercek dar: çarpılmazsa taneler birkaç piksele iner
      sfP.fill(-50); sfR.fill(0);
      sifa.forEach((x, n) => { const g = x.p.g.position, b = x.p.M.boy, w = (t - x.t) / 1.7, q = Math.min(1, w * 6) * (1 - yum((w - 0.35) / 0.65)) * x.p.goz;
        const e = 0.55 + 0.45 * H.yavas(Math.min(1, w * 3)); sfYer.setMatrixAt(n, sfD.makeScale(e, 1, e).setPosition(g.x, g.y + 0.06, g.z)); sfYer.setColorAt(n, sfC.setRGB(0.09 * q, 0.2 * q, 0.04 * q));
        sfY.forEach((y, i) => {
        const u = (t - x.t - y[2]) / 1.15; if (u <= 0 || u >= 1) return; const j = (n * SN + i) * 3, a = y[0] + u * 2.2, r = y[1] * (1 - 0.3 * u), k = Math.sin(PI * Math.sqrt(u)) * x.p.goz;
        sfP[j] = g.x + Math.cos(a) * r; sfP[j + 1] = 0.06 + H.yavas(u) * b * y[3]; sfP[j + 2] = g.z + Math.sin(a) * r; for (let c = 0; c < 3; c++) sfR[j + c] = y[4][c] * k;
      }); });
      sfG.attributes.position.needsUpdate = sfG.attributes.color.needsUpdate = true; sfYer.count = sifa.length; sfYer.instanceMatrix.needsUpdate = sfYer.instanceColor.needsUpdate = true; return true;
    }
    /* Kritik ve öldüren vuruş (çizgi film gibi): kamera yüzüne bakan tek kare, resmi yok, gölgelendiricide çizilir; yerde bir halka. Çizimi silahtan gelir (EFEKT).
       Vuruş donarken parlar, sahne o sürede kararır (beyaz patlama yok), sonra dağılır. Hiçbiri hilale, yıldıza, haça benzemesin: savuruş tek yana kalınlaşır, kesikler birbirini kesmez, kollar düzensizdir; ortası boştur ki vurulan görünsün.
       vP: x vuruşun yönü (uAy: savuruş ters yandansa aynalanır) · vH: ekranın kendisi · uG çıkış, uC dağılma, uZa saniye, uKal kalınlık ya da adet */
    let vurgu = null;
    const vgM = tur => { const m = new T.ShaderMaterial({ transparent: true, depthTest: !!tur, depthWrite: false, side: T.DoubleSide, uniforms: { uG: { value: 0 }, uC: { value: 1 }, uY: { value: 0 }, uCiz: { value: 0 }, uTo: { value: 0 }, uAci: { value: 0 }, uAy: { value: 1 }, uZa: { value: 0 }, uKal: { value: 1 }, uStil: { value: 0 }, uTur: { value: tur }, uB: { value: new T.Color() } },
      vertexShader: 'varying vec2 vP; varying vec2 vH; uniform float uAci,uAy; void main(){ vec2 p=position.xy*2.; vH=p; float c=cos(uAci),s=sin(uAci); vP=vec2(c*p.x+s*p.y,(-s*p.x+c*p.y)*uAy); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec2 vP; varying vec2 vH; uniform float uG,uC,uY,uCiz,uTo,uZa,uKal,uStil,uTur; uniform vec3 uB;
        const vec3 K=vec3(.018,.010,.022), A=vec3(1.,.90,.70);
        float h1(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5453);}
        float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
        float zz(float x,float s){float i=floor(x);return mix(h1(vec2(i,s)),h1(vec2(i+1.,s)),x-i)-.5;}
        float kb(float d){return 1.-smoothstep(-.005,.005,d);}
        float ke(float d){float w=fwidth(d)*.75+1e-4;return 1.-smoothstep(-w,w,d);}
        vec4 S;
        void ust(vec3 c,float a){float o=a+S.a*(1.-a);S=vec4((c*a+S.rgb*S.a*(1.-a))/max(o,1e-4),o);}
        void savurus(vec2 p,float r,float th){ float s=clamp((1.55-th)/2.9,0.,1.),w=.125*uKal*pow(s,1.6)*smoothstep(1.,.90,s)*(1.-uC),R=.84-.20*s,d=abs(r-R)-w+uC*(n2(p*8.+uTo)-.2)*.16; float a=ke(mix(1.6,-1.6,uG)-th)*ke(th-1.55)*ke(-1.35-th);
          ust(K,ke(d-.024*s)*a*.9); ust(uB,ke(d)*a); ust(A,ke(max(d,R+w*.15-r))*a); float R2=R-.17*uKal,d2=abs(r-R2)-w*.22; ust(uB,ke(d2)*a); }
        void kesikler(vec2 p){ bool pen=uKal>2.5; for(int i=0;i<3;i++){ float f=float(i); if(f>uKal-.5) break; float yon=pen||i==0?1.:-1.,g=clamp((uZa-(pen?.012:.085)*f)/.05,0.,1.); if(g<=0.) continue;
            vec2 q=p-vec2((f-(uKal-1.)*.5)*(pen?.25:.36)+(pen?0.:.06),(h1(vec2(f,uTo))-.5)*.12); q.y*=yon; float L=(pen?.60:.74)-.07*f; q.x-=.16*(1.-q.y*q.y/(L*L))*(pen?1.:.8)+q.y*.10*yon; float s=clamp((L-q.y)/(2.*L),0.,1.),w=(pen?.052:.060)*pow(s,.9)*smoothstep(1.,.80,s)*1.5*(1.-uC); if(pen) w*=.8+.4*n2(vec2(q.y*14.,f+uTo));
            float d=abs(q.x)-w,a=ke(mix(L,-L,g)-q.y)*ke(abs(q.y)-L); ust(K,ke(d-.024*s)*a*.9); ust(uB,ke(d)*a); ust(A,ke(max(d,w*.05-q.x))*a); } }
        void delme(vec2 p){ float u=uG*2.05-1.02,w=.066*uKal*pow(clamp((p.x+1.)/1.35,0.,1.),1.6)*smoothstep(.98,.30,p.x)*(1.-uC),d=abs(p.y)-w,a=ke(p.x-u)*ke(-1.-p.x),ds=9.;
          for(int i=0;i<7;i++){ float f=float(i),x=h1(vec2(f,uTo)),y=h1(vec2(uTo,f+5.)),an=(f<3.5?1.:-1.)*(.16+.15*mod(f,4.)+.10*x)*uKal,b0=.14+.16*y+uC*.35,L=(.34+.42*x)*min(1.,uG*1.2); vec2 k=vec2(cos(an),sin(an)),q=vec2(dot(p,k),p.y*k.x-p.x*k.y); float s=(q.x-b0)/L,v=.030*(s<.7?s/.7:(1.-s)/.3)*(1.-uC); if(s>0.&&s<1.) ds=min(ds,abs(q.y)-v); }
          for(int i=0;i<4;i++){ float f=float(i),x=h1(vec2(uTo,f+20.)),yy=(f<1.5?1.:-1.)*(.13+.15*mod(f,2.)+.04*x),s=(p.x+.95-.25*x)/(.55+.25*x); if(s>0.&&s<1.&&p.x<u) ds=min(ds,abs(p.y-yy)-.013*s*(1.-uC)); }
          ust(K,kb(ds-.018)*.85); ust(uB,kb(ds)); ust(K,ke(d-.022)*a*.9); ust(uB,ke(d)*a); ust(A,ke(max(d,p.y-w*.10))*a); }
        void alev(){ vec2 q=vH+vec2(0.,.16); float yk=smoothstep(-.45,.85,q.y),f=n2(vec2(q.x*4.2+uTo,q.y*1.9-uZa*5.))*.60+n2(vec2(q.x*9.-uTo,q.y*4.-uZa*9.))*.40,e=length(vec2(q.x*1.10,q.y>0.?q.y*.80:q.y*1.25)),
            dis=.22+.32*uG+(f-.44)*mix(.30,1.45,yk),ic=.30*uG+.16*uC+(n2(vec2(q.x*6.-uTo,q.y*3.-uZa*6.))-.5)*.22,d=max(e-dis,ic-e)+uC*(.02+.55*n2(q*5.-vec2(uTo,uZa*3.)));
          ust(K,ke(d-.030)*.9); ust(uB*vec3(.72,.30,.4),ke(d)); ust(uB,ke(d+.045)); ust(vec3(1.,.60,.12),ke(d+.105)); ust(A,ke(d+.195)); }
        void buz(vec2 p){ for(int i=0;i<8;i++){ float f=float(i),x=h1(vec2(f,uTo)),y=h1(vec2(uTo,f+3.)),an=(mod(f*3.,8.)-3.5)*.46+(x-.5)*.26,L=(.42+.40*y)*(1.-.30*abs(mod(f*3.,8.)-3.5)/3.5); vec2 u=vec2(cos(an),sin(an)),q=vec2(dot(p,u),p.y*u.x-p.x*u.y); q.x-=.17+uC*.26; L*=max(.02,min(1.,uG*1.2-.2*x)); float s=q.x/L,w=(.060+.050*x)*(s<.30?s/.30:(1.-s)/.70)*(1.-uC),d=abs(q.y)-w,a=step(0.,s)*step(s,1.);
            ust(K,ke(d-.020)*a*.9); ust(q.y>.12*w?vec3(.86,.96,1.):uB,ke(d)*a); ust(uB*.42,ke(max(d,q.y+w*.42))*a); } }
        void simsek(){ float z=floor(uZa*20.),d=9.; vec2 q=vH; { float o=zz(q.y*6.5,uTo+z)*.34*smoothstep(0.,.35,q.y)+zz(q.y*17.,uTo-z)*.08; d=min(d,q.y>0.&&q.y<.99?abs(q.x-o)-(.026+.050*q.y)*(1.-uC):9.); }
          for(int i=0;i<5;i++){ float f=float(i),x=h1(vec2(f,uTo)),an=3.35+f*.98+x*.8,L=(.34+.50*h1(vec2(uTo,f)))*min(1.,uG*1.3); vec2 u=vec2(cos(an),sin(an)),k=vec2(dot(q,u),q.y*u.x-q.x*u.y); float s=k.x/L,o=zz(k.x*9.,f*7.+uTo+z)*.24*smoothstep(0.,.3,s),v=.038*(1.-s)*(1.-uC); if(h1(vec2(z,f+uTo))<uC*.9) continue; d=min(d,s>0.&&s<1.?abs(k.y-o)-v:9.);
            float o2=o+(s-.45)*.55; d=min(d,s>.45&&s<.85&&x>.35?abs(k.y-o2-zz(k.x*15.,f+z)*.07)-v*.6:9.); }
          float c=length(q)-.055*(1.-uC)*(1.+.5*h1(vec2(z,uTo))); d=min(d,c); ust(uB,(1.-smoothstep(0.,.16,d))*.38*(1.-uC)); ust(K,kb(d-.018)*.8); ust(uB,kb(d)); ust(vec3(.95,.95,1.),kb(d+.013)); }
        void buyu(float r,float th){ for(int i=0;i<6;i++){ float f=float(i),x=h1(vec2(f,uTo)),y=h1(vec2(uTo,f+9.)),R=(.28+.115*f)*mix(1.35,1.,uG)+uC*(.10+.12*x),a0=x*6.283+f*2.4+uZa*(9.-f*.9)*(1.-.5*uC),L=1.15+1.5*y,t=fract((a0-th)/6.28319)*6.28319/L,w=.052*pow(max(0.,1.-t),1.4)*smoothstep(0.,.05,t)*uG*(1.-uC),d=abs(r-R+.06*t)-w,a=step(t,1.); ust(K,ke(d-.018*(1.-t))*a*step(.0005,w)*.85); ust(uB,ke(d)*a*step(.0005,w)); ust(A,ke(d+w*.62)*a*step(.004,w)); }
          vec2 g=vH*9.+uTo+vec2(0.,-uZa*1.5),c=floor(g); float x=h1(c),e=length(fract(g)-.5-.52*(vec2(h1(c+7.),h1(c+13.))-.5))-(.07+.13*fract(x*7.3))*(1.-uC)*uG; if(x>.78&&r>.30&&r<.90) ust(x>.86?A:uB,ke(e)); }
        void yumruk(vec2 p){ vec2 q=p-vec2(.10,.04); q.x*=.90; float r=length(q),th=atan(q.y,q.x)+uTo+.22*sin(atan(q.y,q.x)*2.+uTo),a=th/6.28319*11.,i=mod(floor(a+.5),11.),f=abs(fract(a+.5)-.5)*2.,x=h1(vec2(i,uTo)),R=mix(.50+.50*x*x,.34,pow(f,.62))*uG,ic=mix(.34+.16*x,.22,pow(f,.62))*uG+uC*.75,d=max(r-R,ic-r); ust(K,ke(d-.026)*.9); ust(uB,ke(d)); ust(A,ke(max(r-R+.055+.05*x,ic+.03-r))); }
        void main(){ S=vec4(0.); vec2 p=vP; float r=length(p),th=atan(p.y,p.x);
          if(uTur>.5){ float R=mix(.12,.92,uG),d=abs(r-R)-.085*(1.-uC)*(.35+1.1*n2(vec2(cos(th),sin(th))*3.+uTo)); ust(uB,ke(d)*.75); ust(A,ke(d+.035)*.7); }
          else {
            if(uCiz>0.){ float a=atan(vH.y,vH.x)*9.; vec2 c=vec2(floor(a),uTo); float x=h1(c); if(x>.6){ float d=abs(fract(a)-.5)-.30*smoothstep(.45,1.,length(vH))*x; float rr=length(vH); ust(A,ke(d)*uCiz*smoothstep(.45+.25*x,.75,rr)*(1.-smoothstep(.82,1.,rr))); } }
            int i=int(uStil+.5); if(i==0) savurus(p,r,th); else if(i==1) kesikler(p); else if(i==2) delme(p); else if(i==3) alev(); else if(i==4) buz(p); else if(i==5) simsek(); else if(i==6) buyu(r,atan(vH.y,vH.x)); else yumruk(p);
            if(uY>0.){ float a=atan(vH.y,vH.x)/6.28318*7.,i=floor(a+.5),x=h1(vec2(mod(i,7.),uTo)),yl=pow(max(0.,1.-abs(a-i)*2.),5.)*(.16+.46*x)+.055,d=length(vH)-yl*uY; ust(uB,ke(d)); ust(A,ke(length(vH)-yl*uY*.72)); }
          }
          if(S.a<.004) discard; gl_FragColor=S; #include <colorspace_fragment>
        }`.replace(' #include', '\n#include').replace('<colorspace_fragment>', '<colorspace_fragment>\n') }); atilacak.push(m); return m; };
    const vgG = new T.PlaneGeometry(1, 1), vgK = new T.Mesh(vgG, vgM(0)), vgH = new T.Mesh(vgG, vgM(1)); [vgK, vgH].forEach(m => { m.frustumCulled = false; m.renderOrder = 9; m.scale.setScalar(1e-5); S.add(m); }); vgH.rotation.x = -PI / 2;
    const VG = new T.Vector3(), VH = new T.Vector3(), PARILTI = [1, 0.8, 0, 0, 0.6, 0, 0, 0];   // ortadaki parıltı yalnızca bunlarda
    const ekrana = (x, y, z, v) => { v.set(x, y, z).project(K); v.x *= W; v.y *= Y; return v; };
    /* Yay, silahın gittiği yana akar. Yandan gelen vuruşta vuranın sağı ve solu, tepeden inende ucun ekranda gerçekten çizdiği iz sayılır. Döner: [vuruş yönüne eklenecek açı, ayna] */
    function savurusYonu(v, yon, x, y, z) {
      const a = kisi.get(v.kim), yan = a && a.isk ? a.isk.savruk : 0, ay = q => (Math.cos(yon) * q[1] - Math.sin(yon) * q[0] > 0 ? -1 : 1);
      if (yan) { ekrana(x, y, z, VG); ekrana(x + v.d[1] * yan, y, z - v.d[0] * yan, VH); const m = ay([VH.x - VG.x, VH.y - VG.y]); return [-0.2 * m, m]; }
      const l = kilic && a && kilic.p === a ? kilic.l : []; if (l.length < 3) return [-0.25, 1];
      const p = l[Math.floor(l.length * 0.35)], q = l[l.length - 1]; ekrana(p[1], p[2], p[3], VG); ekrana(q[1], q[2], q[3], VH); const g = [VH.x - VG.x, VH.y - VG.y]; if (Math.hypot(g[0], g[1]) < 4) return [-0.25, 1];
      const m = ay(g), f = Math.atan2(g[1], g[0]) + m * PI / 2 - yon; return [Math.max(-0.6, Math.min(0.6, Math.atan2(Math.sin(f), Math.cos(f)))), m];
    }
    function vurguCiz(t) {
      if (!vurgu) return false; const v = vurgu, u = t - v.t, o4 = v.g === 4, son = v.tut + (o4 ? 0.62 : 0.45);
      if (u > son || u < 0) { if (u > son) { vurgu = null; [vgK, vgH].forEach(m => m.scale.setScalar(1e-5)); G.toneMappingExposure = poz; } return u < 0; }
      const cz = yum((u - v.tut - 0.02) / (son - v.tut - 0.02)), x = v.p.g.position, h = x.y + v.p.M.boy * 0.58, U = vgK.material.uniforms, V2 = vgH.material.uniforms;
      G.toneMappingExposure = poz * (1 - (o4 ? 0.62 : 0.45) * Math.min(1, u / 0.03) * (1 - yum((u - v.tut) / 0.3)));
      vgK.position.set(x.x, h, x.z); vgK.quaternion.copy(K.quaternion); vgK.scale.setScalar((o4 ? 5.4 : 4.1) * (1 + 0.10 * cz));
      ekrana(x.x, h, x.z, VG); ekrana(x.x + v.d[0], h, x.z + v.d[1], VH); const yon = Math.atan2(VH.y - VG.y, VH.x - VG.x), [cizim, kalin] = v.e;
      if (!v.sy) v.sy = cizim < 2 ? savurusYonu(v, yon, x.x, h, x.z) : [0, 1]; U.uAci.value = yon + v.sy[0]; U.uAy.value = v.sy[1]; U.uZa.value = u; U.uKal.value = kalin;
      U.uG.value = Math.min(1, u / (cizim > 2 ? 0.09 : 0.055)); U.uC.value = cz; U.uY.value = PARILTI[cizim] * (u < 0.05 ? u / 0.05 : Math.max(0, 1 - (u - 0.05) / (o4 ? 0.26 : 0.18))); U.uCiz.value = o4 ? 0.5 * (1 - yum((u - v.tut * 0.7) / 0.2)) : 0; U.uStil.value = cizim; U.uTo.value = v.tohum; U.uB.value.set(v.r);
      const hu = yum((u - 0.03) / (son * 0.8)); vgH.position.set(x.x, x.y + 0.06, x.z); vgH.scale.setScalar(o4 ? 6 : 4.2); V2.uG.value = Math.sqrt(hu); V2.uC.value = hu; V2.uTo.value = v.tohum; V2.uB.value.set(v.r);
      return true;
    }
    const KU = new T.Vector3(), KE = new T.Vector3();
    function savurusIzi(t) {
      if (!kilic) return false; const k = kilic, p = k.p, biter = k.t1 + 0.02;
      if (t >= k.t0 && t <= biter + 0.05 && p.saldiri && kisi.has(p.id)) {
        const u = Math.min(1, (t - k.t0) / (k.t1 - k.t0));
        if (p.isk) { p.isk.yer('uc', KU); p.isk.yer('sag', KE); KE.lerp(KU, 0.72); }
        else { const d = p.saldiri.d, a = Math.atan2(d[0], d[1]) + 1.25 - 2.1 * Math.pow(u, 1.6), h = p.g.position.y + p.M.boy * (0.95 - 0.4 * u); KU.set(p.g.position.x + Math.sin(a) * 1.15, h, p.g.position.z + Math.cos(a) * 1.15); KE.set(p.g.position.x + Math.sin(a) * 0.9, h - 0.03, p.g.position.z + Math.cos(a) * 0.9); }
        const s = k.l[k.l.length - 1]; if (!s || t > s[0]) k.l.push([t, KU.x, KU.y, KU.z, KE.x, KE.y, KE.z]);
      }
      const son = p.saldiri && p.saldiri.ek && t > p.saldiri.ekT ? Math.min(t, p.saldiri.ekT) + H.donma(t - p.saldiri.ekT - p.saldiri.ek, 9) : t;   // donarken iz de donar
      const l = k.l.filter(q => son - q[0] < IZ_S); izP.fill(-50);
      if (l.length > 1) {
        const kat = (j, f, c) => { const a = l[Math.max(0, j - 1)][c], b = l[j][c], e = l[j + 1][c], g = l[Math.min(l.length - 1, j + 2)][c]; return 0.5 * (2 * b + (e - a) * f + (2 * a - 5 * b + 4 * e - g) * f * f + (3 * b - a - 3 * e + g) * f * f * f); };
        for (let i = 0; i < IZ_N; i++) { const q = i / (IZ_N - 1) * (l.length - 1), j = Math.min(l.length - 2, Math.floor(q)), f = q - j, yas = Math.max(0, 1 - (son - (l[j][0] + (l[j + 1][0] - l[j][0]) * f)) / IZ_S), c = yas * yas * 0.5; for (let n = 0; n < 6; n++) izP[i * 6 + n] = kat(j, f, n + 1); izR.set([c, c * 0.88, c * 0.7, 0, 0, 0], i * 6); }
      }
      izG.attributes.position.needsUpdate = izG.attributes.color.needsUpdate = true;
      if (t > biter + 0.05 && !l.length) { kilic = null; return false; } return true;
    }
    function kivilciz(t) {
      if (!kivil) return false; const k = kivil, sure = 0.5; if (t - k.t > sure) { kivil = null; kvP.fill(-50); kvG.attributes.position.needsUpdate = true; return false; }
      for (let i = 0; i < KV; i++) { const [a, b, c, e] = kvY[i], u = (t - k.t) / e, w = i < k.n && u >= 0 && u < sure ? 1 - u / sure : 0; if (!w) { kvP.fill(-50, i * 3, i * 3 + 3); continue; }
        const s = k.hiz * (1 - Math.exp(-u * 7)) / 7 * 2.4; kvP.set([k.x + (k.d[0] * 0.75 + a * 0.8) * s, Math.max(0.05 + k.yer, k.y + (b * 1.1 - 0.15) * s - 3.2 * u * u), k.z + (k.d[1] * 0.75 + c * 0.8) * s], i * 3); const p = w * 2.6; kvR.set([k.r.r * p, k.r.g * p, k.r.b * p], i * 3); }
      kvG.attributes.position.needsUpdate = kvG.attributes.color.needsUpdate = true; return true;
    }
    /* İskeletli askerde atılan şey elinde tutulur (silahın ucu elin +Y'si), büyü elinde toplanır; çıkana kadar başlangıç noktası eli izler */
    const EL1 = new T.Vector3(), EL2 = new T.Vector3(), EL3 = new T.Vector3(), YATIR = new T.Quaternion().setFromAxisAngle(new T.Vector3(1, 0, 0), -PI / 2), TUTMA = { hancer: 0.2, balta: 0.28 };
    function eldeki(m, t) {
      const b = m.kim.isk; if (!b) m.kim = null; if (!b || t >= m.t) return false;
      b.yer(m.el === 'uc' ? 'uc' : 'sag', EL1); if (m.el === 'iki') EL1.lerp(b.yer('sol', EL2), 0.5);
      if (m.tur === 'isik') { m.a = [EL1.x, EL1.y, EL1.z]; return true; }
      const o = SILAH[m.tur], k = Math.min(1, (t - m.basla - 0.12) / 0.15);
      if (m.tur === 'ok') { b.yer('sol', EL2); EL3.copy(EL2).sub(EL1).normalize(); o.position.copy(EL1).addScaledVector(EL3, 0.5); o.lookAt(EL1.copy(o.position).add(EL3)); }
      else { b.kemik('RTut').getWorldQuaternion(o.quaternion); o.quaternion.multiply(YATIR); o.position.copy(EL1).addScaledVector(EL3.set(0, 0, 1).applyQuaternion(o.quaternion), TUTMA[m.tur] || 0); }
      m.a = [o.position.x, o.position.y, o.position.z]; o.scale.setScalar(Math.max(0.01, k)); o.visible = k > 0; return true;
    }
    function yazi(p, s, c, t) { const el = document.createElement('div'); el.className = 'a3-sayi ' + c; el.textContent = s; el.hidden = true; et.append(el); yazilar.push({ el, t, p }); }

    function etkiler(t) {
      let h = false; const ben = [...kisi.values()].find(p => p.v.ben && !p.gider);
      havuz.visible = huzme.visible = !!ben && ayakta(ben) && ben.goz > 0; if (ben) { havuz.position.x = huzme.position.x = ben.g.position.x; havuz.position.z = huzme.position.z = ben.g.position.z; havuz.position.y = 0.03 + ben.g.position.y; huzme.position.y = 2.3 + ben.g.position.y; }
      for (const n in SILAH) SILAH[n].visible = false; okIz.visible = false; sapli = sapli.filter(x => { const g = t - x.t < 3 && x.p.goz > 0; if (!g) x.o.removeFromParent(); return g; });
      izler.forEach(s => { s.visible = false; }); lamba.intensity = 0;
      if (mermi) {
        h = true; const m = mermi, u = (t - m.t) / m.s, elde = !!m.kim && eldeki(m, t), yeri = q => { q = Math.max(0, Math.min(1, q)); return V.set(m.a[0] + (m.b[0] - m.a[0]) * q, m.a[1] + (m.b[1] - m.a[1]) * q + m.kavis * 4 * q * (1 - q), m.a[2] + (m.b[2] - m.a[2]) * q); };
        if (u >= 1) mermi = null;
        else if (m.tur === 'isik') {
          izler.forEach(s => s.material.color.set(m.renk)); lamba.color.set(m.renk);
          if (u < 0) { const k = yum((t - m.basla) / (m.t - m.basla)); izler[0].visible = true; izler[0].position.set(...m.a); izler[0].scale.setScalar(0.85 * k); izler[0].material.opacity = k; lamba.position.set(...m.a); lamba.intensity = 7 * k; }   // büyü elinde toplanır
          else { izler.forEach((s, i) => { s.visible = true; s.position.copy(yeri(u - i * 0.17 / (m.s * A.saldiri.buyu.ucusHizi))); s.scale.setScalar(IZ[i] * (i ? 1 : 1.15)); s.material.opacity = 1 - i * 0.15; }); lamba.position.copy(izler[0].position); lamba.intensity = 9; }
        } else {
          const o = SILAH[m.tur]; if (!elde) { o.visible = true; o.scale.setScalar(1); }
          if (elde) { /* elinde: yerini eldeki() verdi */ }
          else if (u < 0) { const k = yum((t - m.basla) / (m.t - m.basla) * 1.25), g = 0.42 * k; o.position.set(m.a[0] - m.d[0] * g, m.a[1], m.a[2] - m.d[1] * g); o.lookAt(m.b[0], m.a[1] + (m.b[1] - m.a[1]) * 0.3 + m.kavis, m.b[2]); }   // yayı gerer / elini geri çeker
          else {
            const q = yeri(u + 0.02).clone(); o.position.copy(yeri(u)); if (u < 0.98) o.lookAt(q);
            if (m.tur === 'hancer' || m.tur === 'balta') o.rotateX((t - m.t) * 19);
            else { okIz.visible = true; okIz.position.copy(o.position); q.copy(o.position).project(K); const e = yeri(u - 0.04).clone().project(K); okIz.quaternion.copy(K.quaternion); okIz.rotateZ(Math.atan2((q.y - e.y) / K.aspect, q.x - e.x)); okIz.scale.x = Math.min(1, u * m.s * 8); }
          }
        }
      }
      cakim.visible = false; if (cak) { const u = (t - cak.t) / 0.2; if (u >= 1) cak = null; else { h = true; cakim.visible = true; cakim.position.set(cak.x, cak.y, cak.z); cakim.material.color.set(cak.r || '#ffe9c8'); cakim.scale.setScalar(cak.b * (0.55 + 0.45 * H.yavas(u))); cakim.material.opacity = 0.85 * (1 - yum(u)); } }
      if (savurusIzi(t)) h = true; if (kivilciz(t)) h = true; if (sifaCiz(t)) h = true; if (vurguCiz(t)) h = true;
      tozM.visible = false; if (toz) { const u = (t - toz.t) / 0.8; if (u >= 1) toz = null; else { h = true; tozM.visible = true; tozM.position.set(toz.x, 0.05 + (toz.y || 0), toz.z); tozM.scale.setScalar(toz.b * (0.45 + 0.55 * H.yavas(u))); tozM.material.opacity = 0.75 * (1 - u) * (1 - u); } }
      return h;
    }

    /* ───────── Bir kare ───────── */
    let sonT = 0;
    const koy = (e, x, y, z) => { V.set(x, y, z).project(K); e.style.transform = `translate(-50%,-100%) translate(${((V.x + 1) / 2 * W).toFixed(1)}px,${((1 - V.y) / 2 * Y).toFixed(1)}px)`; };
    function guncelle(t) {
      while (isler.length && isler[0].t <= t) { const i = isler.shift(); i.f(i.t); }
      let h = isler.length > 0; kisi.forEach(p => { if (uygula(p, t)) h = true; });
      const dt = Math.min(0.1, Math.max(0, t - sonT)); sonT = t;
      if (YER && goruntu(t, dt)) h = true;
      if (vakitKay(dt)) h = true;
      if (etkiler(t)) h = true;
      // Işığın dışındaki düşman: silüeti görülür, adı ve canı görülmez (DM hepsini bilir)
      { const l = [...kisi.values()].filter(p => !p.v.dusman && ayakta(p) && !p.gider).map(p => HX.bul(p.x, p.z)), gz = (bakan || []).map(id => kisi.get(id)).filter(p => p && gozK[p.id] > 0).map(p => ({ k: HX.bul(p.x, p.z), gor: gozK[p.id] })); kisi.forEach(p => { const k = !!(bakan && uCap.value.z && p.v.dusman && !HK.taninir(YER, vkDk, HX.bul(p.x, p.z), l, gz)); if (k !== p.karanlik) { p.karanlik = k; giydir(p); } }); }
      uSisU.value.y = G.toneMappingExposure / poz;
      canli(t); if (tozB) tozB.material.uniforms.uPx.value = Y * G.getPixelRatio() * 1.4;
      // Kamera, sırası gelen (ya da kamera() ile seçilen) görünüyorsa onu izler
      const o = serbest ? null : kisi.get(odak) || [...kisi.values()].find(p => p.v.simdi), x = o && o.goz > 0 ? o.g.position.x : bak.x, z = o && o.goz > 0 ? o.g.position.z : bak.z, by = 0.5 + (o && o.goz > 0 ? o.g.position.y * 0.75 : 0), k = azalt() ? 1 : 1 - Math.exp(-dt * 4.5);
      bak.x += (x - bak.x) * k; bak.z += (z - bak.z) * k; bak.y += (by - bak.y) * k; if (Math.hypot(x - bak.x, z - bak.z, by - bak.y) > 0.01) h = true;
      if (gecis) { const u = (t - gecis.t) / SABIT.sure; yaw = gecis.a + (gecis.b - gecis.a) * yum(u); if (u >= 1) { yaw = acisi(gecis.b); gecis = null; } h = true; }
      ay.position.set(Math.sin(yaw + SABIT.ay) * 12, 18, Math.cos(yaw + SABIT.ay) * 12);
      duvarlar();
      // Kritikte ve son vuruşta kamera yaklaşır, vuruşun yönünde bir kez itilir ve söner
      let L = uz * oran, ix = 0, iz_ = 0; if (tekme) { const u = t - tekme.t; if (u > 0.6) tekme = null; else if (u >= 0) { h = true; L *= 1 - tekme.yakin * Math.min(1, u / 0.05) * (1 - yum((u - 0.16) / 0.44)); const q = tekme.g * Math.exp(-u * 11) * Math.cos(u * 46); ix = tekme.d[0] * q; iz_ = tekme.d[1] * q; } }
      const eI = eg || egim(uz); K.position.set(bak.x + Math.sin(yaw) * Math.cos(eI) * L, bak.y + Math.sin(eI) * L, bak.z + Math.cos(yaw) * Math.cos(eI) * L); K.lookAt(bak); K.position.x += ix; K.position.z += iz_; K.updateMatrixWorld(); ortYeri();
      kisi.forEach(p => { if (p.goz <= 0.5) return; const y = p.olum ? p.M.boy * 0.55 : 0; koy(p.et, p.g.position.x + (y && p.olum.d[0] * y), p.g.position.y + (y ? 0.75 : p.M.boy + 0.3), p.g.position.z + (y && p.olum.d[1] * y)); });
      if (!yolEt.hidden && yolEt.yer) koy(yolEt, yolEt.yer[0], yolEt.yer[2] + 0.35, yolEt.yer[1]); turEt.forEach(e => koy(e, e.yer[0], e.yer[2] + 0.05, e.yer[1]));
      yazilar = yazilar.filter(y => {
        const u = (t - y.t) / 1.5; if (u >= 1 || !kisi.has(y.p.id)) { y.el.remove(); return false; }
        h = true; y.el.hidden = u < 0 || y.p.goz <= 0.5; if (!y.el.hidden) { koy(y.el, y.p.g.position.x, y.p.g.position.y + y.p.M.boy + 0.7 + (azalt() ? 0 : 0.45 * H.yavas(u * 1.3)), y.p.g.position.z); y.el.style.opacity = 1 - yum((u - 0.6) / 0.4); y.el.style.scale = azalt() ? 1 : (1 + 0.7 * (1 - yum(u * 1.5 / 0.16))).toFixed(3); } return true;
      });
      return h;
    }
    /* Çizim düzeni: hareket varken ekranın hızında, yalnızca bekleme salınımı varken saniyede en çok 30, hiçbiri yoksa hiç; sekme gizliyken durur */
    let sonCiz = 0, oynuyor = false, say = 0, ms = 0, olcT = 0;
    function kare() { if (kapandi) return; const a = performance.now(); oynuyor = guncelle(saat()); fenerYeri(); G.render(S, K); kirli = false; say++; ms += performance.now() - a; }
    function dongu(n) {
      raf = 0; if (!calisiyor || kapandi) return; raf = requestAnimationFrame(dongu);
      if (n - olcT >= 1000) { if (olay.olcu && olcT) olay.olcu({ kare: Math.round(say * 1000 / (n - olcT)), ms: say ? ms / say : 0, ucgen: G.info.render.triangles, cizim: G.info.render.calls, hareketli: oynuyor }); say = ms = 0; olcT = n; }
      if (dur !== null || document.hidden || !tuval.offsetParent) return;
      const bekler = !azalt() && [...kisi.values()].some(p => !p.v.simdi && ayakta(p) && p.goz > 0);
      if (!(kirli || oynuyor || (bekler && n - sonCiz >= 1000 / Math.min(A.kareBeklerken, kal().fps) - 3))) return;
      sonCiz = n; kare();
    }
    function calis(ac) { calisiyor = !!ac && !kapandi; kirli = true; olcT = say = ms = 0; if (calisiyor && !raf) raf = requestAnimationFrame(dongu); }
    function boyut() {
      const r = tuval.parentNode && tuval.parentNode.getBoundingClientRect(); if (!r || !r.width || !r.height) return;
      const o = Math.min(window.devicePixelRatio || 1, kal().savas) * kal().carp; if (r.width === W && r.height === Y && G.getPixelRatio() === o) return;
      W = r.width; Y = r.height; G.setPixelRatio(o); G.setSize(W, Y, false); K.aspect = W / Y; gorus();
    }
    // Altta arayüzün örttüğü yükseklik (piksel): sahnenin ortası, kalan alanın ortasına kayar
    let pay = 0, solPay = 0;
    function gorus() { K.setViewOffset(W, Y, -Math.round(Math.min(solPay, W * 0.6) / 2), Math.round(Math.min(pay, Y * 0.5) / 2), W, Y); K.updateProjectionMatrix(); kirli = true; }
    function altBosluk(px, sol) { px = Math.max(0, Math.round(px) || 0); sol = Math.max(0, Math.round(sol) || 0); if (px !== pay || sol !== solPay) { pay = px; solPay = sol; gorus(); } }

    function don(yon) {                                                // kamerayı bir açı çevirir
      const son = gecis ? gecis.b : yaw, i = ACI.reduce((x, a, n) => (Math.abs(acisi(a - son)) < Math.abs(acisi(ACI[x] - son)) ? n : x), 0), b = son + acisi(ACI[(i + (yon > 0 ? 1 : 3)) % 4] - son);
      if (azalt()) yaw = b; else gecis = { a: yaw, b, t: saat() }; kirli = true;
    }

    /* ───────── İşaretler ve fare ───────── */
    let gezi = null, ustunde = null, soz = null;
    const yolEt = document.createElement('div'); yolEt.className = 'a3-yol'; yolEt.hidden = true; et.append(yolEt);
    // gezi: hakem.js'in ulas'ı (bu tur gidilebilen yerler) ya da null · plan: aynısı, sonraki turlar da sayılarak (yol buradan çizilir) · benim: sıra bu ekranda oynayanda mı (değilse soluk)
    // kirmizi: düşmanların vurabildiği yerler · yazi(k): üstüne gelinen yer için { ad, alt, kt, mola: her turun biteceği yer } ya da null
    // ucan: yürüyen havadaysa uçtuğu boy (ft)
    let plan = null, ucFt = 0; const turEt = [];
    function yolSil() { [kYol, kYolS, kUc].forEach(m => koyGeo(m, geo([]))); turEt.splice(0).forEach(e => e.remove()); }
    function isaret({ gezi: g = null, plan: pl = g, benim = false, kirmizi = null, yazi: y = null, ucan = 0 } = {}) {
      ucFt = ucan; gezi = g; plan = pl; soz = y; yolEt.hidden = true; yolSil(); ustunde = null; const kr = kirmizi ? [...kirmizi].filter(k => alan.has(k) && !kapali.has(k)) : [], ht = g ? [...g.keys()].filter(k => g.get(k).dur) : [], u = ht.filter(k => ucan || !KT[k]);   // üstüne çıkılanlar yerdeki alana karışmaz, kendi halkası olur
      koyGeo(kYuk, geo(ht.filter(k => !ucan && KT[k] && g.get(k).bedel > 0).flatMap(k => daireV(k, KT[k][1] ? 0.5 : 0.4, 0.06)))); kYuk.material.opacity = benim ? 0.32 : 0.14;
      koyGeo(kKir, duzDolgu(kr, 0.024)); koyGeo(kKirS, sinirCiz(kr, 0.026, 0.05, 0.35)); koyGeo(kGit, duzDolgu(u.length > 1 ? u : [], 0.018)); koyGeo(kSinir, u.length > 1 ? sinirCiz(u, 0.032) : geo([]));
      kGit.material.opacity = benim ? 0.05 : 0.025; kSinir.material.opacity = benim ? 0.9 : 0.4; kirli = true;
    }
    // Yol: bu tur yürünen kısmı beyaz, sonraki turlara kalanı sarı; her turun bittiği yerde tur sayısı
    function yolCiz(k, mola) {
      yolSil(); if (!k || !plan || !plan.has(k)) return; const l = HX.yol(plan, k); if (!l.length) return;
      const bas = [...plan.keys()].find(x => plan.get(x).once === null), n = mola && mola.length ? (mola[0] ? l.indexOf(mola[0]) + 1 : 0) : l.length, N = [bas, ...l].map(x => yer3(x, ucFt)), dik = a => a.flatMap((p, i) => { const q = a[i + 1]; if (!q || Math.abs(q[2] - p[2]) < 0.6) return [p]; const o = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; return [p, [...o, p[2]], [...o, q[2]]]; }),   // tırmanılan yerde çizgi duvara dik çıkar
        ciz = (m, a) => { if (a.length > 1) koyGeo(m, seritler([yumusakYol(dik(a), false, 2)], 0.05, 0.1, 0, false)); };
      ciz(kYol, N.slice(0, n + 1)); ciz(kYolS, N.slice(n)); koyGeo(kUc, daire(k, 0.42, 0.07, ucFt)); kUc.material.color.set(n < l.length ? '#ffc163' : '#f2f6ff');
      (mola || []).forEach((m, i) => { const e = document.createElement('div'); e.className = 'a3-tur'; e.textContent = i + 1; e.yer = m ? yer3(m, ucFt) : N[0]; et.append(e); turEt.push(e); });
    }
    /* Büyünün alanı: nisan(f) fare gezdikçe f(altıgen) → { k: Set, ad, alt, kt } çizer; nisan(f, altıgen) orada sabit tutar; nisan() kapatır */
    let nis = null, nisK = '';
    function nisCiz(k) {
      const s = nis && k ? nis(k) : null, l = s ? [...s.k].filter(x => alan.has(x)) : []; ustunde = k; koyGeo(kAlan, duzDolgu(l, 0.045)); { const d = l.filter(x => KT[x]).flatMap(x => daireV(x, 0.55, 0.06)); if (d.length) koyGeo(kAlan, geo([...(kAlan.geometry.attributes.position ? kAlan.geometry.attributes.position.array : []), ...d])); } koyGeo(kAlanS, sinirCiz(l, 0.05, 0.1, 0.5)); kAlan.material.color.set(s && s.kt ? '#ff6a3d' : '#ffb347'); kAlanS.material.color.set(s && s.kt ? '#ff8a5c' : '#ffd27a'); yolEt.hidden = !s || !!nisK || !s.ad;
      if (!yolEt.hidden) { yolEt.innerHTML = '<b></b><small></small>'; yolEt.firstChild.textContent = s.ad; yolEt.lastChild.textContent = s.alt || ''; yolEt.classList.toggle('uyar', !!s.kt); yolEt.yer = yer3(k); }
      kirli = true;
    }
    function nisan(f = null, k = '') { nis = f; nisK = k; yolSil(); nisCiz(k); }
    const isin = new T.Raycaster(), nokta = new T.Vector2(); let bas = null;
    const isinla = e => { const r = tuval.getBoundingClientRect(); isin.setFromCamera(nokta.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), K); };
    /* Tutup taşımak: olay.tasinir(id) izin verirse asker farenin altında gider, bırakınca olay.birak(id, yer) söylenir (false: yerine döner).
       Boş yerden sürüklemek haritayı kaydırır; sıra değişince kamera yine sırası gelene döner. */
    const yerDz = new T.Plane(new T.Vector3(0, 1, 0), 0), V3a = new T.Vector3(), V3b = new T.Vector3(), yerNokta = (e, v) => { isinla(e); return isin.ray.intersectPlane(yerDz, v); };
    const kimVar = () => { const v = isin.intersectObjects([...kisi.values()].filter(p => p.goz > 0.5).map(p => p.g), true)[0]; return v && kisi.get(v.object.userData.kim); };
    const tasinir = p => !!p && !p.gider && !!olay.tasinir && !!olay.tasinir(p.id);
    const bosMu = (k, p) => !!k && (!kapali.has(k) || !!KT[k] || !!(p && p.v.yuk)) && ![...kisi.values()].some(x => x !== p && !x.gider && x.k === k);
    function birak(k) { const p = bas.kim; yolSil(); kirli = true; if (!p) return; const o = p.k; p.tut = null; if (!bosMu(k, p) || k === o) return; p.k = k; if (olay.birak(p.id, k) === false) p.k = o; }
    // İmlecin altındaki yer: önce kameraya en yakın çıkılabilir yüzey (çatının eğik düzlemi, ağaçtaki tahta, sandığın üstü), yoksa zemin
    const yuzey = new T.Plane(), V3c = new T.Vector3(), V3d = new T.Vector3();
    const yerde = () => {
      let en = 1e9, son = '';
      for (const k in KT) { const t = KT[k], d = duru(k); yuzey.setFromNormalAndCoplanarPoint(V3c.set(-d.ex, 1, -d.ez).normalize(), V3d.set(d.x, d.y, d.z)); if (!isin.ray.intersectPlane(yuzey, V3c)) continue; const u = V3c.distanceTo(isin.ray.origin); if (u < en && (YER.duvarlar.includes(k) ? HX.bul(V3c.x, V3c.z) === k : Math.hypot(V3c.x - d.x, V3c.z - d.z) < (t[1] ? 0.6 : 0.5))) { en = u; son = k; } }
      if (son) return son;
      const z = isin.intersectObject(zemin)[0], k = z && HX.bul(z.point.x, z.point.z); return k && alan.has(k) ? k : '';
    };
    tuval.style.touchAction = 'none';
    tuval.addEventListener('pointerdown', e => { if (bas || e.button > 0) return; isinla(e); const kim = kimVar(); bas = { id: e.pointerId, x: e.clientX, y: e.clientY, s: false, kim: tasinir(kim) ? kim : null, on: e }; yolEt.hidden = true; try { tuval.setPointerCapture(e.pointerId); } catch (h) { /* parmak çoktan kalkmış */ } });
    tuval.addEventListener('pointermove', e => {
      if (bas) {
        if (e.pointerId !== bas.id) return;
        const dx = e.clientX - bas.x, dy = e.clientY - bas.y; if (Math.hypot(dx, dy) > 6) bas.s = true;
        if (!bas.s) return;                                            // sürüklemek tıklama sayılmaz; kamerayı yalnızca oklar çevirir
        if (bas.kim) { if (!kisi.has(bas.kim.id)) { bas.kim = null; return; } if (yerNokta(e, V3a)) { const k = yerde(), q = k && (KT[k] || bas.kim.v.yuk) ? duru(k, bas.kim.v.yuk) : null; bas.kim.tut = q ? [q.x, q.z, q.y] : [V3a.x, V3a.z, 0]; kUc.material.color.set(bosMu(k, bas.kim) ? '#f2f6ff' : '#ff4a4a'); koyGeo(kUc, k ? daire(k, 0.6) : geo([])); } tuval.style.cursor = 'grabbing'; }
        else if (yerNokta(bas.on, V3a) && yerNokta(e, V3b)) { serbest = true; const d = Math.min(1, 3 / (V3a.distanceTo(V3b) || 1)); bak.x = Math.min(kutu.x + kutu.z, Math.max(kutu.x, bak.x + (V3a.x - V3b.x) * d)); bak.z = Math.min(kutu.y + kutu.w, Math.max(kutu.y, bak.z + (V3a.z - V3b.z) * d)); }
        bas.on = e; kirli = true; return;
      }
      isinla(e); if (olay.tasinir) tuval.style.cursor = tasinir(kimVar()) ? 'grab' : '';
      if (nis) { if (!nisK) { const k = yerde(); if (k !== ustunde) nisCiz(k); } return; }
      const k = yerde(); if (k === ustunde) return; ustunde = k; kirli = true; if (!plan) return;
      const y = soz && k ? soz(k) : null; yolEt.hidden = !y; if (y) { yolEt.innerHTML = '<b></b><small></small>'; yolEt.firstChild.textContent = y.ad; yolEt.lastChild.textContent = y.alt || ''; yolEt.classList.toggle('uyar', !!y.kt); yolEt.yer = yer3(k, ucFt); }
      yolCiz(k, y && y.mola);
    });
    tuval.addEventListener('pointercancel', () => { if (bas && bas.kim) bas.kim.tut = null; bas = null; yolSil(); kirli = true; });
    tuval.addEventListener('pointerleave', () => { if (bas) return; ustunde = null; yolEt.hidden = true; if (nis && !nisK) nisCiz(''); yolSil(); kirli = true; });
    tuval.addEventListener('pointerup', e => {
      const b = bas; if (!b || e.pointerId !== b.id) return; isinla(e); if (b.s) { tuval.style.cursor = ''; birak(yerde()); bas = null; return; } bas = null;
      const k = yerde(), kim = kimVar();
      if (nis) { if (k && !nisK && olay.altigen) olay.altigen(k); return; }   // büyünün yeri: hangi altıgen boyandıysa o
      if (kim && !kim.v.ben) { if (olay.kisi) olay.kisi(kim.id); } else if (kim && olay.kendim) olay.kendim(); else if (k && olay.altigen) olay.altigen(k);
    });
    tuval.addEventListener('wheel', e => { e.preventDefault(); uz = Math.min(36, Math.max(7, uz * (e.deltaY > 0 ? 1.08 : 0.926))); kirli = true; }, { passive: false });
    tuval.addEventListener('webglcontextlost', e => { e.preventDefault(); if (!kapandi && olay.koptu) olay.koptu(); });

    function kapat() {
      if (kapandi) return; kapandi = true; calisiyor = false; cancelAnimationFrame(raf); raf = 0;
      kamDug.remove(); yazilar.forEach(y => y.el.remove()); [...kisi.values()].forEach(sil); atilacak.forEach(m => m.dispose());
      S.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) [].concat(o.material).forEach(m => m.dispose()); });
      Object.values(acik).forEach(s => s.then(g => g.scene.traverse(o => { if (o.isMesh) { o.geometry.dispose(); if (o.material.map) o.material.map.dispose(); o.material.dispose(); } }), () => {}));
      G.dispose(); G.forceContextLoss();
    }
    K.fov = SABIT.mercek; K.far = 100 * oran; S.fog.near = 40 * oran; S.fog.far = 80 * oran;
    Object.assign(ay.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17 }); ay.shadow.camera.updateProjectionMatrix();
    // Kamerayı çeviren iki düğme (tek yolu bu)
    { const k = document.createElement('div'); k.className = 'a3-kam'; [[-1, 'sola', 'M15 5l-7 7 7 7'], [1, 'sağa', 'M9 5l7 7-7 7']].forEach(([y, ad, c]) => { const b = document.createElement('button'); b.type = 'button'; b.title = `Kamerayı ${ad} çevir`; b.setAttribute('aria-label', b.title); b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${c}" fill="none" stroke="currentColor" stroke-width="3"/></svg>`; b.onclick = () => don(y); k.append(b); }); et.append(k); kamDug = k; }
    boyut();
    return { yer, vakit, kisiler, isaret, nisan, oynat, boyut, kalite() { golgeKur(); boyut(); kirli = true; }, altBosluk, calis, kapat, don, genel: ac => { if (ac) { serbest = true; uz = 34; bak.set(kutu.x + kutu.z / 2, 0.5, kutu.y + kutu.w / 2); } else { serbest = false; uz = 17; } kirli = true; }, kamera: id => { odak = id; serbest = false; kirli = true; }, gozler: (l, gk) => { bakan = l; gozK = gk || {}; gorK = ''; kirli = true; },
      ekran: id => { const p = kisi.get(id); if (!p || p.goz <= 0.5) return null; const r = tuval.getBoundingClientRect(); V.set(p.g.position.x, p.g.position.y + p.M.boy * 0.9, p.g.position.z).project(K); return [r.left + (V.x + 1) / 2 * r.width, r.top + (1 - V.y) / 2 * r.height]; },
      deneme: { gorunum, kisi, saat: v => (v === undefined ? saat() : (dur = v)), kare, bilgi: G.info, gorulen: () => gorS, kesfedilen: () => kesif, pay: () => vkS, mermi: () => mermi, sapli: () => sapli.length, atilan: () => Object.keys(SILAH).filter(n => SILAH[n].visible), kam: (y, u, e) => { yaw = y; uz = u; if (e) eg = e; kirli = true; }, isik, altigenTas, vurgu: () => vurgu, sifa: () => ({ acik: sfAg.visible, kisi: sifa.length, tane: sfP.filter((y, i) => i % 3 === 1 && y > 0).length }), yon: () => yaw, cizer: G, goz: K, sahne: S } };
  }
  savasSahne.MODEL = MODEL; savasSahne.GORUNUM = GORUNUM; savasSahne.vakitPay = vakitPay; savasSahne.ISIK = ISIK; savasSahne.SESLER = SESLER;
  kok.savasSahne = savasSahne;
})(typeof window !== 'undefined' ? window : globalThis);
