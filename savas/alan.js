/* 3D savaş alanı: DM'in kaydı ve oyunculara giden hâli (R8 2. iş, 2. adım, 2026-12-28). Saf hesap: ekranı ve ağı bilmez, verileni
   değiştirmez. Hakem DM'in tarayıcısıdır; oyuncu yalnızca "şuraya yürüyorum" der.

   Kayıt (A, DM'de store.alan) = { yer: 'zindan', gorus: 'kendi' / 'takim' / '', kisi: { id: 'q,r' }, tur: hakAc'ın verdiği ya da null,
     tk: 'tur|sıradaki' (aynı tur iki kez açılmasın), geri: { id, yer, bedel } ya da null, n: { id: son işlenen istek } }
   dk: oyunun saati (orman gece karanlıktır)
   bilgi = { id: { taraf, erisim, baygin, yerde, gizli, hiz, gor (karanlık görüşü, ft) } } (index.html her seferinde kağıttan ve düşman listesinden kurar)
   Denemesi: node araclar/test/alan_test.js */
(function (kok) {
  'use strict';
  const HX = kok.HX, H = kok.HAKEM, EN_COK = 120, GORUS = ['kendi', 'takim', ''];
  const varMi = (o, k) => !!o && Object.prototype.hasOwnProperty.call(o, k);
  const yerBul = k => (typeof k === 'string' && varMi(kok.YERLER, k) ? kok.YERLER[k] : null);
  const kimlik = v => typeof v === 'string' && /^[sn][a-z0-9]{4,10}$/.test(v);
  const tam = (v, a, b) => { const n = Math.trunc(Number(v)); return Number.isFinite(n) ? Math.min(b, Math.max(a, n)) : a; };
  const durum = (A, bilgi) => ({ yer: yerBul(A.yer), gorus: A.gorus, bilgi, kisi: Object.fromEntries(Object.entries(A.kisi).filter(([id]) => varMi(bilgi, id))) });

  const kur = (yer, gorus = 'kendi') => (yerBul(yer) ? { yer, gorus: GORUS.includes(gorus) ? gorus : 'kendi', kisi: {}, tur: null, tk: '', geri: null, n: {} } : null);

  /* Kaydı masayla eşitler: yeni gelen boş yere konur, giden kalkar, yeri belli olan kıpırdamaz. simdi: sırası gelen, turNo: kaçıncı tur.
     Sıra değiştiyse haklar baştan açılır. */
  function esitle(A, bilgi, simdi = '', turNo = 0, dk) {
    const kisi = H.dizil(yerBul(A.yer), Object.keys(bilgi).slice(0, EN_COK).map(id => ({ id, taraf: bilgi[id].taraf })), A.kisi);
    const tk = simdi ? `${turNo}|${simdi}` : '', B = { ...A, kisi, n: Object.fromEntries(Object.entries(A.n).filter(([id]) => varMi(bilgi, id))) };
    if (Number.isFinite(dk)) B.dk = dk;
    if (tk !== A.tk) { B.tk = tk; B.geri = null; B.tur = varMi(kisi, simdi) ? H.hakAc(simdi, bilgi[simdi].hiz) : null; }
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
      geri: !!A.geri && A.geri.id === id, n: A.n[id] || 0 };
  }
  /* Oyuncunun yürüme isteği: { ok, neden, alan, yol, ft, kesen, gordu }. n isteğin numarasıdır: eski ya da çift gelen işlenmez ('eski').
     Reddedilince de n ilerler, yer değişmez; çağıran gerçek hâli geri yollar. */
  function yuru(A, bilgi, id, hedef, n) {
    const yok = (neden, alan = A) => ({ ok: false, neden, alan, yol: [], ft: 0, kesen: '', gordu: [] });
    if (!varMi(A.kisi, id) || !varMi(bilgi, id)) return yok('gecersiz');
    if (!Number.isSafeInteger(n) || n <= (A.n[id] || 0) || n > (A.n[id] || 0) + 1000) return yok('eski');
    const B = { ...A, n: { ...A.n, [id]: n } };
    if (!A.tur || A.tur.id !== id) return yok('sira', B);
    if (bilgi[id].baygin) return yok('baygin', B);
    const y = H.yuru(durum(A, bilgi), id, hedef, H.kalanFt(A.tur));
    if (!y.ok) return { ...yok(y.neden, B), kesen: y.kesen };
    const h = H.hakHarca(A.tur, 'yuru', { ft: y.ft });
    if (!h.ok) return yok(h.neden, B);
    return { ...y, alan: { ...B, tur: h.tur, geri: { id, yer: A.kisi[id], bedel: y.ft }, kisi: { ...A.kisi, [id]: y.yol[y.yol.length - 1] } } };
  }
  /* DM bir askeri eliyle koyar (hazırlıkta ya da savaşta; hak harcamaz): yeni kayıt, yer dolu ya da kapalıysa null. */
  function koy(A, bilgi, id, k) {
    if (!varMi(A.kisi, id) || !varMi(bilgi, id) || typeof k !== 'string') return null;
    if (Object.keys(A.kisi).some(x => x !== id && A.kisi[x] === k)) return null;
    const kisi = { ...A.kisi, [id]: k };
    if (H.dizil(yerBul(A.yer), [{ id, taraf: bilgi[id].taraf }], { [id]: k })[id] !== k) return null;   // duvar, sütun ya da haritanın dışı
    return { ...A, kisi, geri: A.geri && A.geri.id === id ? null : A.geri };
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
    return { yer: v.yer, gorus: GORUS.includes(v.gorus) ? v.gorus : 'kendi', er, gk, kisi, geri: v.geri === true, n: tam(v.n, 0, 1e9),
      tur: t && typeof t === 'object' && varMi(kisi, t.id) ? { id: t.id, hiz: tam(t.hiz, 0, 500), yur: tam(t.yur, 0, 5000), eylem: tam(t.eylem, 0, 9), surge: tam(t.surge, 0, 9), surgeOldu: t.surgeOldu === true,
        vurus: tam(t.vurus, 0, 9), bonus: tam(t.bonus, 0, 9), dash: tam(t.dash, 0, 5000), ayril: t.ayril === true } : null };
  }
  // DM'in sayfası yenilenince: tarayıcıdaki kayıt bozuksa null
  function kayitOku(v) {
    const a = oku(v);
    if (!a) return null;
    const n = {}; Object.entries(v.n && typeof v.n === 'object' ? v.n : {}).slice(0, EN_COK).forEach(([id, x]) => { if (kimlik(id)) n[id] = tam(x, 0, 1e9); });
    const g = v.geri, geri = g && typeof g === 'object' && varMi(a.kisi, g.id) && HX.coz(g.yer) ? { id: g.id, yer: g.yer, bedel: tam(g.bedel, 0, 5000) } : null;
    return { yer: a.yer, gorus: a.gorus, kisi: a.kisi, tur: a.tur, tk: typeof v.tk === 'string' ? v.tk.slice(0, 20) : '', geri, n };
  }

  kok.ALAN = { kur, esitle, gorduk, taninmaz, paket, yuru, koy, hak, geriAl, firsat, durum, olay, olayOku, oku, kayitOku };
})(typeof window !== 'undefined' ? window : globalThis);
