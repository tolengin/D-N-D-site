/* 3D savaş alanı: DM'in kaydı ve oyunculara giden hâli (R8 2. iş, 2. adım, 2026-12-28). Saf hesap: ekranı ve ağı bilmez, verileni
   değiştirmez. Hakem DM'in tarayıcısıdır; oyuncu yalnızca "şuraya yürüyorum" der.

   Kayıt (A, DM'de store.alan) = { yer: 'zindan', gorus: 'kendi' / 'takim' / '', kisi: { id: 'q,r' }, tur: hakAc'ın verdiği ya da null,
     tk: 'tur|sıradaki' (aynı tur iki kez açılmasın), geri: { id, yer, bedel } ya da null, n: { id: son işlenen istek },
     yuk: { id: ft } (havada olanlar), sak: { id: Stealth toplamı } (saklananlar), tir: { id, k, ft } ya da null (Athletics zarını bekleyen tırmanış) }
   dk: oyunun saati (orman gece karanlıktır)
   bilgi = { id: { taraf, erisim, baygin, yerde, gizli, hiz, gor (karanlık görüşü, ft), tir (tırmanma hızı var), uc (uçabilir) } } (index.html her seferinde kağıttan ve düşman listesinden kurar)
   Denemesi: node araclar/test/alan_test.js */
(function (kok) {
  'use strict';
  const HX = kok.HX, H = kok.HAKEM, EN_COK = 120, GORUS = ['kendi', 'takim', ''];
  const varMi = (o, k) => !!o && Object.prototype.hasOwnProperty.call(o, k);
  const yerBul = k => (typeof k === 'string' && varMi(kok.YERLER, k) ? kok.YERLER[k] : null);
  const kimlik = v => typeof v === 'string' && /^[sn][a-z0-9]{4,10}$/.test(v);
  const tam = (v, a, b) => { const n = Math.trunc(Number(v)); return Number.isFinite(n) ? Math.min(b, Math.max(a, n)) : a; };
  const durum = (A, bilgi) => ({ yer: yerBul(A.yer), gorus: A.gorus, bilgi, yuk: A.yuk || {}, kisi: Object.fromEntries(Object.entries(A.kisi).filter(([id]) => varMi(bilgi, id))) });

  const kur = (yer, gorus = 'kendi') => (yerBul(yer) ? { yer, gorus: GORUS.includes(gorus) ? gorus : 'kendi', kisi: {}, tur: null, tk: '', geri: null, n: {}, yuk: {}, sak: {}, tir: null } : null);
  const suz = (o, f) => Object.fromEntries(Object.entries(o || {}).filter(([id, v]) => f(id, v)));

  /* Kaydı masayla eşitler: yeni gelen boş yere konur, giden kalkar, yeri belli olan kıpırdamaz. simdi: sırası gelen, turNo: kaçıncı tur.
     Sıra değiştiyse haklar baştan açılır. */
  function esitle(A, bilgi, simdi = '', turNo = 0, dk) {
    const kisi = H.dizil(yerBul(A.yer), Object.keys(bilgi).slice(0, EN_COK).map(id => ({ id, taraf: bilgi[id].taraf, ucar: !!(A.yuk && A.yuk[id]) })), A.kisi);
    const tk = simdi ? `${turNo}|${simdi}` : '', B = { ...A, kisi, n: Object.fromEntries(Object.entries(A.n).filter(([id]) => varMi(bilgi, id))),
      yuk: suz(A.yuk, id => varMi(kisi, id)), sak: suz(A.sak, id => varMi(kisi, id) && !bilgi[id].baygin), tir: A.tir && varMi(kisi, A.tir.id) ? A.tir : null };
    if (Number.isFinite(dk)) B.dk = dk;
    if (tk !== A.tk) { B.tk = tk; B.geri = B.tir = null; B.tur = varMi(kisi, simdi) ? H.hakAc(simdi, bilgi[simdi].hiz) : null; }
    else if (A.tur && !varMi(kisi, A.tur.id)) { B.tur = null; B.geri = null; }
    return B;
  }

  /* Bu oyuncunun gördükleri: Set. Savaşta karakteri olmayan (izleyen) ayaktaki oyunculardan birinin gördüğünü görür. */
  function gorduk(A, bilgi, id) {
    const D = durum(A, bilgi), hep = Object.keys(D.kisi);
    const goz = varMi(D.kisi, id) ? [id] : hep.filter(x => bilgi[x].taraf === 'oyuncu' && x.startsWith('s') && !bilgi[x].baygin);
    return new Set(hep.filter(x => goz.some(g => g === x || H.gorunur(D, g, x))));
  }
  /* Bu oyuncunun tanımadığı düşmanlar: Set. Karanlık yerde ne ışıkta ne de karanlık görüşünün menzilinde olanlar (HAKEM.taninir) ve hiç görmedikleri. Göz kimin: kendisi; takım görüşünde ve izleyende ayaktaki oyuncular.
     Adı, resmi ve canı ona yollanmaz; haritada silüeti durur, adı "?" yazar. */
  function taninmaz(A, bilgi, id) {
    const g = gorduk(A, bilgi, id), yer = yerBul(A.yer), D = durum(A, bilgi), goz = (varMi(D.kisi, id) ? H.bakanlar(D, id) : Object.keys(D.kisi).filter(x => bilgi[x].taraf === 'oyuncu' && x.startsWith('s') && !bilgi[x].baygin)).map(x => ({ k: D.kisi[x], gor: bilgi[x].gor || 0 })), kr = [...g].filter(x => bilgi[x].taraf === 'oyuncu' && !bilgi[x].baygin).map(x => A.kisi[x]);
    return new Set(Object.keys(A.kisi).filter(x => varMi(bilgi, x) && bilgi[x].taraf === 'dusman' && (!g.has(x) || (!!yer && !H.taninir(yer, A.dk, A.kisi[x], kr, goz)))));
  }
  /* er: erişimi 5 ft'ten uzun olanlar (tanınmayanınki gitmez) · gk: oyuncuların karanlık görüşü (ft; yalnızca olanlar). Oyuncuya giden hâl. Görmediği ve gizli düşman hiç yazılmaz; sıra onlardan birindeyse tur da yazılmaz. geri ve n yalnızca kendisininki. */
  function paket(A, bilgi, id) {
    const g = gorduk(A, bilgi, id), ty = taninmaz(A, bilgi, id);
    return { yer: A.yer, gorus: A.gorus, er: Object.fromEntries([...g].filter(x => !ty.has(x) && bilgi[x].erisim > 5).map(x => [x, bilgi[x].erisim])), gk: Object.fromEntries([...g].filter(x => bilgi[x].taraf === 'oyuncu' && bilgi[x].gor > 0).map(x => [x, bilgi[x].gor])), kisi: Object.fromEntries(Object.entries(A.kisi).filter(([x]) => g.has(x))), tur: A.tur && g.has(A.tur.id) ? A.tur : null,
      geri: !!A.geri && A.geri.id === id, n: A.n[id] || 0, yuk: suz(A.yuk, x => g.has(x)), sak: Object.keys(A.sak || {}).filter(x => g.has(x)), tir: A.tir && A.tir.id === id ? A.tir.k : '' };
  }
  /* Oyuncunun yürüme isteği: { ok, neden, alan, yol, ft, kesen, gordu }. n isteğin numarasıdır: eski ya da çift gelen işlenmez ('eski').
     Reddedilince de n ilerler, yer değişmez; çağıran gerçek hâli geri yollar.
     Yolda zar isteyen bir tırmanış varsa kişi dibine kadar gider, alan.tir zarı bekler (tirmanBit). ek.zarsiz: DM'in yürüttüğü atmaz */
  function yuru(A, bilgi, id, hedef, n, ek) {
    const yok = (neden, alan = A) => ({ ok: false, neden, alan, yol: [], ft: 0, kesen: '', gordu: [] });
    if (!varMi(A.kisi, id) || !varMi(bilgi, id)) return yok('gecersiz');
    if (!Number.isSafeInteger(n) || n <= (A.n[id] || 0) || n > (A.n[id] || 0) + 1000) return yok('eski');
    const B = { ...A, n: { ...A.n, [id]: n } };
    if (!A.tur || A.tur.id !== id) return yok('sira', B);
    if (bilgi[id].baygin) return yok('baygin', B);
    if (A.tir) return yok('tirman', B);
    const y = H.yuru(durum(A, bilgi), id, hedef, H.kalanFt(A.tur), ek);
    if (!y.ok) return { ...yok(y.neden, B), kesen: y.kesen };
    const tir = y.tirman && { id, ...y.tirman };
    if (!y.ft) return { ...y, alan: { ...B, tir } };                     // zaten dibinde
    const h = H.hakHarca(A.tur, 'yuru', { ft: y.ft });
    if (!h.ok) return yok(h.neden, B);
    return { ...y, alan: { ...B, tir, tur: h.tur, geri: { id, yer: A.kisi[id], bedel: y.ft }, kisi: { ...A.kisi, [id]: y.yol[y.yol.length - 1] } } };
  }
  /* Bekleyen tırmanışın zarı atıldı: geçtiyse yukarıda, geçemediyse dibinde kalır; tırmanmaya harcadığı yürüme iki hâlde de gider. { ok, cikti, yer, alan } */
  function tirmanBit(A, bilgi, id, gecti) {
    const t = A.tir; if (!t || t.id !== id || !A.tur || A.tur.id !== id || !varMi(bilgi, id)) return { ok: false, cikti: false, alan: A };
    const cikti = !!gecti && !bilgi[id].baygin && !Object.values(A.kisi).includes(t.k), tur = H.hakHarca(A.tur, 'yuru', { ft: t.ft, izin: true }).tur;
    return { ok: true, cikti, yer: A.kisi[id], alan: { ...A, tir: null, tur, geri: cikti ? { id, yer: A.kisi[id], bedel: t.ft } : null, kisi: cikti ? { ...A.kisi, [id]: t.k } : A.kisi } };
  }
  /* Uçmak: ft yerden yükseklik (5'in katı); üstünde durduğu yere inince uçuş biter. Yükselmek ve alçalmak ft'i kadar yürüme tutar. ek.dm: DM'in eli, hak harcamaz. { ok, neden, alan } */
  const tavan = A => (yerBul(A.yer).karanlik ? 20 : 60);
  function uc(A, bilgi, id, ft, ek = {}) {
    const yok = neden => ({ ok: false, neden, alan: A }), b = varMi(bilgi, id) && bilgi[id], k = A.kisi[id]; if (!b || !k) return yok('gecersiz');
    const taban = H.katFt(yerBul(A.yer), k), h = H.yukseklik(durum(A, bilgi), id), y = Math.min(tavan(A), tam(Math.round(ft / 5) * 5, 0, 300)); let tur = A.tur;
    if (b.baygin || b.yerde) return yok('baygin');
    if (y <= taban && !H.durulur(yerBul(A.yer), k)) return yok('inilmez');  // sütunun ya da uçurumun üstünde
    if (Math.max(y, taban) === h) return yok('ayni');
    if (!ek.dm) {
      if (!A.tur || A.tur.id !== id) return yok('sira');
      if (!b.uc && y > h) return yok('ucamaz');
      const x = H.hakHarca(A.tur, 'yuru', { ft: Math.abs(Math.max(y, taban) - h) }); if (!x.ok) return yok(x.neden); tur = x.tur;
    }
    const yuk = { ...A.yuk }; if (y > taban) yuk[id] = y; else delete yuk[id];
    return { ok: true, neden: '', alan: { ...A, tur, yuk, geri: null, tir: null } };
  }
  /* Düşmek ya da aşağı atlamak: { ok, neden, alan, ft, zar (kaç d6) }. hedef: inilecek yer (yoksa havadaki altına, öbürü en alçak boş komşuya). ek.atla: oyuncunun kendi isteği, sırası ve 5 ft yürümesi gerekir */
  function dus(A, bilgi, id, hedef, ek = {}) {
    const yok = neden => ({ ok: false, neden, alan: A, ft: 0, zar: 0 }); if (!varMi(A.kisi, id) || !varMi(bilgi, id)) return yok('gecersiz');
    const D = durum(A, bilgi), Y = yerBul(A.yer), ben = A.kisi[id], h = H.yukseklik(D, id), l = H.inis(D, id), hava = H.havada(D, id); let tur = A.tur;
    const k = l.includes(hedef) ? hedef : ek.atla ? '' : hava && l.includes(ben) ? ben : l.sort((a, b) => H.katFt(Y, a) - H.katFt(Y, b))[0] || (hava ? ben : '');
    if (!k) return yok('inilmez');
    if (ek.atla) { if (!A.tur || A.tur.id !== id) return yok('sira'); if (bilgi[id].baygin) return yok('baygin'); const x = H.hakHarca(A.tur, 'yuru', { ft: 5 }); if (!x.ok) return yok(x.neden); tur = x.tur; }
    const ft = h - H.katFt(Y, k), yuk = { ...A.yuk }; delete yuk[id];
    return { ok: true, neden: '', ft, zar: H.dusme(ft), alan: { ...A, tur, yuk, kisi: { ...A.kisi, [id]: k }, geri: null, tir: A.tir && A.tir.id === id ? null : A.tir } };
  }
  // Dikey uzaklaşınca (yükselirken) kimin erişiminden çıktı: [{ id, once }]
  function firsatUc(A, B, bilgi, id) {
    const a = durum(A, bilgi), b = durum(B, bilgi); if (bilgi[id].gizli || (A.tur && A.tur.id === id && A.tur.ayril)) return [];
    return Object.keys(a.kisi).filter(x => { const e = Math.max(1, Math.floor((bilgi[x].erisim || 5) / 5)); return x !== id && bilgi[x].taraf !== bilgi[id].taraf && !bilgi[x].baygin && H.mesafe(a, x, id) <= e && H.mesafe(b, x, id) > e; }).map(x => ({ id: x, once: A.kisi[id] }));
  }
  // Havada kalamayanlar: bayılan, etkisiz kalan ya da yere serilen uçan (SRD Flying)
  const dusenler = (A, bilgi) => Object.keys(A.yuk || {}).filter(id => varMi(bilgi, id) && varMi(A.kisi, id) && (bilgi[id].baygin || bilgi[id].yerde));
  // Saklanmak: toplam, arayanın tutturması gereken sayıdır. goren: onu şu an açıkta görebilen düşmanlar (kimse yoksa saklı kalır)
  const sakla = (A, id, toplam) => (varMi(A.kisi, id) ? { ...A, sak: { ...A.sak, [id]: tam(toplam, 0, 99) } } : A);
  const sakBit = (A, id) => (varMi(A.sak, id) ? { ...A, sak: suz(A.sak, x => x !== id) } : A);
  const gorenler = (A, bilgi, id) => (varMi(A.kisi, id) && varMi(bilgi, id) ? H.gorenler(durum(A, bilgi), id, A.dk) : []);
  /* DM bir askeri eliyle koyar (hazırlıkta ya da savaşta; hak harcamaz): yeni kayıt, yer dolu ya da kapalıysa null. */
  function koy(A, bilgi, id, k) {
    if (!varMi(A.kisi, id) || !varMi(bilgi, id) || typeof k !== 'string') return null;
    if (Object.keys(A.kisi).some(x => x !== id && A.kisi[x] === k)) return null;
    const kisi = { ...A.kisi, [id]: k };
    if (H.dizil(yerBul(A.yer), [{ id, taraf: bilgi[id].taraf, ucar: !!(A.yuk && A.yuk[id]) }], { [id]: k })[id] !== k) return null;   // duvar, sütun ya da haritanın dışı
    return { ...A, kisi, geri: A.geri && A.geri.id === id ? null : A.geri, tir: A.tir && A.tir.id === id ? null : A.tir || null };
  }
  /* Tur hakkı harcar (HAKEM.hakHarca): yalnızca sırası gelen. { ok, neden, alan } */
  function hak(A, id, ne, ek) {
    if (!A.tur || A.tur.id !== id) return { ok: false, neden: 'sira', alan: A };
    const h = H.hakHarca(A.tur, ne, ek);
    return { ok: h.ok, neden: h.neden, alan: h.ok ? { ...A, tur: h.tur } : A };
  }
  /* Son yürüyüşü geri alır (DM izin verince): yeri boşsa döner, yürüme hakkı geri gelir. Olmazsa null */
  function geriAl(A, bilgi, id) {
    const g = A.geri; if (!g || g.id !== id || !A.tur || A.tur.id !== id) return null;
    const B = koy(A, bilgi, id, g.yer);
    return B && { ...B, geri: null, tur: { ...A.tur, yur: Math.max(0, A.tur.yur - g.bedel) } };
  }
  /* Bu yürüyüşte kimler fırsat saldırısı yapabilir (hakem gözüyle, gizliler dahil): [{ id, once }]. A: yürümeden önceki kayıt */
  const firsat = (A, bilgi, id, yol) => H.firsat(durum(A, bilgi), id, yol, { hepsi: true, ayril: !!(A.tur && A.tur.id === id && A.tur.ayril) });
  /* Olay kime nasıl gider: { ne, id, hedef } ya da null; vuruşta { kritik, iska, silah } da olabilir (silah yalnızca vuran görünüyorsa). Oyuncunun görmediği taraf boş yazılır ("bir yerden vuruldun"). */
  const NE = ['vur', 'hasar', 'dus', 'kalk'];
  function olay(A, bilgi, seat, o) {
    const g = gorduk(A, bilgi, seat), id = g.has(o.id) ? o.id : '', hedef = g.has(o.hedef) ? o.hedef : '';
    return id || hedef ? { ne: o.ne, id, hedef, ...ek(o, !!id) } : null;
  }
  const ek = (o, silah) => (o.ne !== 'vur' ? {} : { ...(o.kritik === true && { kritik: true }), ...(o.iska === true && { iska: true }), ...(silah && H.VURUS.includes(o.silah) && { silah: o.silah }) });
  const olayOku = o => (o && typeof o === 'object' && NE.includes(o.ne) && (kimlik(o.id) || kimlik(o.hedef)) ? { ne: o.ne, id: kimlik(o.id) ? o.id : '', hedef: kimlik(o.hedef) ? o.hedef : '', ...ek(o, true) } : null);

  // Oyuncuda: ağdan geleni süzer. Tanınmayan yer ya da bozuk biçim null (kartlı ekran kalır)
  function oku(v) {
    const yer = v && typeof v === 'object' && yerBul(v.yer);
    if (!yer) return null;
    const zemin = new Set(yer.zemin), kisi = {}, t = v.tur;
    Object.entries(v.kisi && typeof v.kisi === 'object' ? v.kisi : {}).slice(0, EN_COK).forEach(([id, k]) => { if (kimlik(id) && HX.coz(k) && zemin.has(k)) kisi[id] = k; });
    const er = {}; Object.entries(v.er && typeof v.er === 'object' ? v.er : {}).slice(0, EN_COK).forEach(([id, x]) => { if (varMi(kisi, id)) er[id] = tam(x, 5, 60); });
    const gk = {}; Object.entries(v.gk && typeof v.gk === 'object' ? v.gk : {}).slice(0, EN_COK).forEach(([id, x]) => { if (varMi(kisi, id)) gk[id] = tam(x, 0, 300); });
    const yuk = {}; Object.entries(v.yuk && typeof v.yuk === 'object' ? v.yuk : {}).slice(0, EN_COK).forEach(([id, x]) => { const h = tam(x, 0, 300); if (varMi(kisi, id) && h) yuk[id] = h; });
    return { yer: v.yer, gorus: GORUS.includes(v.gorus) ? v.gorus : 'kendi', er, gk, kisi, yuk, sak: Array.isArray(v.sak) ? v.sak.slice(0, EN_COK).filter(id => varMi(kisi, id)) : [], tir: typeof v.tir === 'string' && zemin.has(v.tir) ? v.tir : '', geri: v.geri === true, n: tam(v.n, 0, 1e9),
      tur: t && typeof t === 'object' && varMi(kisi, t.id) ? { id: t.id, hiz: tam(t.hiz, 0, 500), yur: tam(t.yur, 0, 5000), eylem: tam(t.eylem, 0, 9), surge: tam(t.surge, 0, 9), surgeOldu: t.surgeOldu === true,
        vurus: tam(t.vurus, 0, 9), bonus: tam(t.bonus, 0, 9), dash: tam(t.dash, 0, 5000), ayril: t.ayril === true } : null };
  }
  // DM'in sayfası yenilenince: tarayıcıdaki kayıt bozuksa null
  function kayitOku(v) {
    const a = oku(v);
    if (!a) return null;
    const n = {}; Object.entries(v.n && typeof v.n === 'object' ? v.n : {}).slice(0, EN_COK).forEach(([id, x]) => { if (kimlik(id)) n[id] = tam(x, 0, 1e9); });
    const g = v.geri, geri = g && typeof g === 'object' && varMi(a.kisi, g.id) && HX.coz(g.yer) ? { id: g.id, yer: g.yer, bedel: tam(g.bedel, 0, 5000) } : null;
    const sak = {}; Object.entries(v.sak && typeof v.sak === 'object' ? v.sak : {}).slice(0, EN_COK).forEach(([id, x]) => { if (varMi(a.kisi, id)) sak[id] = tam(x, 0, 99); });
    return { yuk: a.yuk, sak, tir: null, yer: a.yer, gorus: a.gorus, kisi: a.kisi, tur: a.tur, tk: typeof v.tk === 'string' ? v.tk.slice(0, 20) : '', geri, n };
  }

  kok.ALAN = { kur, esitle, gorduk, taninmaz, paket, yuru, koy, hak, geriAl, firsat, firsatUc, tirmanBit, uc, dus, dusenler, sakla, sakBit, gorenler, durum, olay, olayOku, oku, kayitOku };
})(typeof window !== 'undefined' ? window : globalThis);
