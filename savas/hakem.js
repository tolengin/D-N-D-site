/* 3D savaş alanı: kurallar (R8 2. iş, 1. adım, 2026-12-28). Saf hesap: ekranı, kaydı ve ağı bilmez; verileni değiştirmez.
   Kurallar SRD 5.2.1'den (Wizards of the Coast, CC-BY-4.0; 2024), sözler bizim. Site uyarır, engellemez: "ok: false" gelince
   ne yapılacağına çağıran karar verir (DM izin verirse hakHarca'ya izin: true).

   Durum (D) = { yer, kisi, bilgi, gorus }
     yer   = { zemin: ['q,r'…], duvarlar: ['q,r'…], esyalar: [{ k, id, siper: 0 / 2 / 5 / 9, gecilmez, zor }], baslangic: { oyuncu, dusman } }
     kisi  = { id: 'q,r' }
     bilgi = { id: { taraf: 'oyuncu' / 'dusman', erisim (ft), baygin (bir şey yapamaz), yerde (sürünür), gizli } }   dost NPC'nin tarafı 'oyuncu'
     gorus = 'kendi' (yalnızca kendi gözüm) / 'takim' (ayaktaki dostların gördüğü de) / '' (görüş kapalı, herkes görünür)
   Gizli ya da görüş dışındaki düşman oyuncunun hesabına girmez (mavisi, siperi, uyarısı onu ele vermesin); DM için
   { hepsi: true } verilir. */
(function (kok) {
  'use strict';
  const HX = kok.HX, FT = 5;
  const adimla = ft => Math.max(0, Math.floor((Number(ft) || 0) / FT));
  const varMi = (o, k) => !!o && Object.prototype.hasOwnProperty.call(o, k);

  // Yerin hızlı bakılan hâli
  function bak(yer) {
    const zemin = new Set(yer.zemin), duvar = new Set(yer.duvarlar), kapali = new Set(duvar), zor = new Set(), siper = new Map();
    for (const e of yer.esyalar) {
      if (e.gecilmez) kapali.add(e.id);
      if (e.zor) zor.add(e.id);
      if (e.siper) siper.set(e.id, Math.max(siper.get(e.id) || 0, e.siper));
    }
    return { zemin, duvar, zor, siper, acik: id => zemin.has(id) && !kapali.has(id) };
  }
  // DM'in hesabı: düşmanı o yürütür, her şeyi bilir
  const goruyor = (D, id, ek) => !!(ek && ek.hepsi) || D.bilgi[id].taraf === 'dusman';

  /* Görüş (2026-12-28). a altıgeninden b görünür mü (y: bak'ın sonucu). Duvar ve tam siper keser; sütun, fıçı ve yaratık kesmez:
     tam siperde olan görünmez, görünen hedef alınabilir. Yön yok, herkes her yana bakar. */
  const acikMi = (y, a, b) => [1, -1].some(yan => HX.cizgi(a, b, yan).slice(1, -1).every(k => y.zemin.has(k) && !y.duvar.has(k) && y.siper.get(k) !== 9));
  const bakanlar = (D, id) => (D.gorus !== 'takim' ? [id] : Object.keys(D.kisi).filter(x => x === id || (D.bilgi[x] && D.bilgi[x].taraf === D.bilgi[id].taraf && !D.bilgi[x].baygin)));
  // id, x'i görür mü. Dostlar hep bilinir; DM'in gizlediği hiç görünmez
  function gorunur(D, id, x, ek, y = bak(D.yer)) {
    if (goruyor(D, id, ek)) return true;
    if (D.bilgi[x].gizli) return false;
    return !D.gorus || D.bilgi[x].taraf === D.bilgi[id].taraf || bakanlar(D, id).some(b => acikMi(y, D.kisi[b], D.kisi[x]));
  }
  // id'nin gördüğü bütün altıgenler (görünen duvarlar da içinde): ekranda gerisi karanlık
  function gorus(D, id, ek) {
    const y = bak(D.yer), hepsi = !D.gorus || goruyor(D, id, ek), l = bakanlar(D, id).map(b => D.kisi[b]);
    return new Set(D.yer.zemin.filter(k => hepsi || l.some(a => acikMi(y, a, k))));
  }

  // Benden başka, görebildiğim kişiler: [{ id, k, b }]
  function digerleri(D, id, ek) {
    const y = bak(D.yer);
    return Object.keys(D.kisi).filter(x => x !== id && D.bilgi[x] && gorunur(D, id, x, ek, y)).map(x => ({ id: x, k: D.kisi[x], b: D.bilgi[x] }));
  }

  /* Nereye gidebilir: Map id → { bedel, once, dur }. Dostun içinden bedelsiz geçilir; bir şey yapamayacak düşmanın içinden zor
     zemin gibi geçilir; öbür düşmanlardan geçilmez. Kimsenin üstünde durulmaz. Yerdeyken her adım bir fazla. */
  function ulas(D, id, ft, ek) {
    const y = bak(D.yer), ben = D.bilgi[id], dolu = new Map();
    digerleri(D, id, ek).forEach(x => dolu.set(x.k, x.b));
    return HX.gez(D.kisi[id], adimla(ft), k => {
      const b = dolu.get(k), dusman = b && b.taraf !== ben.taraf;
      if (!y.acik(k) || (dusman && !b.baygin)) return Infinity;
      return 1 + (y.zor.has(k) || dusman ? 1 : 0) + (ben.yerde ? 1 : 0);
    }, k => dolu.has(k));
  }
  /* Uzak bir yere kaç turda varılır: { tur, ft, kalir, mola } ya da null (yol yok, hız 0). g: ulas'ın geniş bütçeli sonucu ·
     kalan: bu turun kalan yürümesi (ft) · hiz: sonraki turların yürümesi. mola: her turun biteceği altıgenler (kimsenin üstü değil).
     Yürümesi adımın bedeline yetmiyorsa o tur orada biter: artan ft sonraki tura geçmez. */
  function turlar(g, hedef, kalan, hiz) {
    const y = HX.yol(g, hedef), mola = []; if (!y.length) return null;
    const bas = k => g.get(k).bedel * FT; let tur = 1, sol = kalan, cik = 0, son = 0;      // cik: turun başladığı yerin bedeli · son: turda en son durulabilen yerden sonraki adım
    for (let i = 0, ilk = 0; i < y.length;) {
      if (bas(y[i]) - cik <= sol) { i++; if (g.get(y[i - 1]).dur) son = i; continue; }
      if (son === ilk && tur > 1) return null;                          // bir turda hiç ilerleyemiyor
      mola.push(son ? y[son - 1] : ''); cik = son ? bas(y[son - 1]) : 0; i = ilk = son; sol = hiz; tur++;
    }
    return { tur, ft: bas(hedef), kalir: sol - (bas(hedef) - cik), mola };
  }
  /* Yürüyüş isteği: { ok, neden, yol, ft, kesen, gordu }. Yolda yeni bir düşman görünürse oyuncu orada durur, kalan yürümesi
     cebinde kalır; gordu o düşmanlardır. Göremediği biri yolun üstündeyse ondan önceki uygun yerde durur; kesen onun kimliğidir ve
     yalnızca DM'e söylenir. */
  function yuru(D, id, hedef, ft, ek) {
    const yok = (neden, kesen = '') => ({ ok: false, neden, yol: [], ft: 0, kesen, gordu: [] });
    if (!varMi(D.kisi, id) || !varMi(D.bilgi, id) || !HX.coz(hedef)) return yok('gecersiz');
    if (hedef === D.kisi[id]) return yok('ayni');
    const g = ulas(D, id, ft, ek);
    let y = HX.yol(g, hedef), kesen = '', gordu = [];
    if (!y.length) return yok(g.has(hedef) ? 'dolu' : 'uzak');
    if (!goruyor(D, id, ek)) {
      const h = bak(D.yer), sakli = Object.keys(D.kisi).filter(x => x !== id && D.bilgi[x] && !gorunur(D, id, x, ek, h));
      let son = 0;                                                      // en son durulabilen yere kadar adım sayısı
      for (let i = 0; i < y.length; i++) {
        kesen = sakli.find(x => D.kisi[x] === y[i]) || '';
        if (kesen) { y = y.slice(0, son); break; }
        gordu = sakli.filter(x => gordu.includes(x) || (!D.bilgi[x].gizli && acikMi(h, y[i], D.kisi[x])));
        if (!g.get(y[i]).dur) continue;
        son = i + 1;
        if (gordu.length) { y = y.slice(0, son); break; }
      }
      if (!y.length) return yok('kesildi', kesen);
    }
    return { ok: true, neden: '', yol: y, ft: g.get(y[y.length - 1]).bedel * FT, kesen, gordu };
  }
  /* Bu yolda kimler fırsat saldırısı yapabilir: [{ id, once }]; once: erişiminden çıkmadan hemen önceki yer. Bir düşman bir kez,
     yalnızca gördüğüne (aradaki duvarın ardına vuramaz).
     ek.ayril: Disengage yapılmış. Saldırıyı site atmaz, DM karar verir. */
  function firsat(D, id, yol, ek = {}) {
    if (ek.ayril || D.bilgi[id].gizli) return [];
    const iz = [D.kisi[id], ...yol], l = [], y = bak(D.yer);
    digerleri(D, id, ek).filter(x => x.b.taraf !== D.bilgi[id].taraf && !x.b.baygin).forEach(x => {
      const e = Math.max(1, adimla(x.b.erisim || FT)), i = iz.findIndex((k, n) => n + 1 < iz.length && HX.uzak(k, x.k) <= e && HX.uzak(iz[n + 1], x.k) > e && acikMi(y, x.k, k));
      if (i >= 0) l.push({ id: x.id, once: iz[i] });
    });
    return l;
  }

  /* a'dan b'ye bakınca siper: { ac: 0 / 2 / 5 / 9, neden } (9: tam siper, hedef alınamaz). Toplanmaz, en iyisi sayılır; aradaki
     ayakta her yaratık yarım siperdir. AC'ye ve DEX kurtarmasına eklenir. Çizgi iki altıgenin arasındaysa saldıranın yararına olan. */
  function siper(D, a, b, ek) {
    const y = bak(D.yer), kisiler = new Map(digerleri(D, a, ek).filter(x => x.id !== b && !x.b.baygin).map(x => [x.k, x.id]));
    const say = yan => HX.cizgi(D.kisi[a], D.kisi[b], yan).slice(1, -1).reduce((en, k) => {
      const v = !y.zemin.has(k) || y.duvar.has(k) ? { ac: 9, neden: 'duvar' } : y.siper.has(k) ? { ac: y.siper.get(k), neden: 'esya' } : kisiler.has(k) ? { ac: 2, neden: kisiler.get(k) } : null;
      return v && v.ac > en.ac ? v : en;
    }, { ac: 0, neden: '' });
    const s = say(1), t = say(-1);
    return s.ac <= t.ac ? s : t;
  }
  /* a, b'ye bu silahla yetişir mi. silah: { erisim: ft } ya da { menzil: [olağan, uzun] } (tek menzilde [ft]).
     Dönen: { ft, durum: 'yeter' / 'uzak' / 'kapali', dz: [dezavantaj nedenleri], siper }. */
  function menzil(D, a, b, silah, ek) {
    const n = HX.uzak(D.kisi[a], D.kisi[b]), ft = n * FT, s = siper(D, a, b, ek), dz = [], m = silah.menzil;
    const son = m ? m[1] || m[0] : silah.erisim || FT;
    if (m) {
      if (ft > m[0]) dz.push('uzun menzil');
      if (digerleri(D, a, ek).some(x => x.b.taraf !== D.bilgi[a].taraf && !x.b.baygin && HX.uzak(x.k, D.kisi[a]) <= 1)) dz.push('dibinde düşman var');
    }
    return { ft, durum: ft > son ? 'uzak' : s.ac === 9 ? 'kapali' : 'yeter', dz, siper: s };
  }

  /* Büyünün alanı. al: [biçim, ft, genişlik] (masa/buyuler.js). daire, kare: hedef altıgeninde · koni, cizgi, on (küp): kim'den hedefe doğru ·
     ben: kim'in çevresinde. Çıktığı noktadan önü duvarla kapanan yerlere girmez. mz: büyünün menzili (ft), yalnızca noktaya atılanlarda.
     Dönen: { k: Set, kisi: [içindekiler], durum: 'yeter' / 'uzak' / 'kapali', fazla } ya da null (yön yok). Senden çıkan alan seni içine almaz. */
  function alan(D, kim, al, hedef, mz) {
    const y = bak(D.yer), ben = D.kisi[kim], [b, ft, gen] = al, n = ft / FT, noktada = b === 'daire' || b === 'kare', kok = noktada ? hedef : ben, bir = HX.konum('1,0')[0];
    if (!ben || !HX.coz(kok) || (!noktada && b !== 'ben' && (!HX.coz(hedef) || hedef === ben))) return null;
    const [ox, oz] = HX.konum(kok), [hx, hz] = HX.konum(hedef || kok), L = Math.hypot(hx - ox, hz - oz) || 1, dx = (hx - ox) / L, dz = (hz - oz) / L, E = 1e-6;
    const cizgi = b === 'cizgi' && !gen ? new Set(HX.cizgi(ben, HX.bul(ox + dx * n * bir, oz + dz * n * bir)).slice(1)) : null;
    const icinde = k => {
      if (b === 'daire' || b === 'ben') return HX.uzak(kok, k) <= n;
      const [x, z] = HX.konum(k), X = (x - ox) / bir, Z = (z - oz) / bir;
      if (b === 'kare') return Math.abs(X) <= n / 2 + E && Math.abs(Z) <= n / 2 + E;
      const ile = X * dx + Z * dz, yan = Math.abs(Z * dx - X * dz);     // ileri ve yana uzaklık (altıgen)
      if (b === 'koni') return ile > E && HX.uzak(kok, k) <= n && yan <= ile / 2 + 0.25 + E;   // koninin eni, uzaklığı kadardır
      if (b === 'on') return ile > E && ile <= n + E && yan <= n / 2 + E;
      return cizgi ? cizgi.has(k) : ile > E && ile <= n + E && yan <= gen / FT / 2 + E;
    };
    const k = new Set([...y.zemin].filter(x => !y.duvar.has(x) && (noktada || x !== ben) && icinde(x) && (x === kok || acikMi(y, kok, x)))), u = noktada ? HX.uzak(ben, hedef) * FT : 0;
    return { k, kisi: Object.keys(D.kisi).filter(x => k.has(D.kisi[x])), durum: mz && u > mz ? 'uzak' : noktada && hedef !== ben && !acikMi(y, ben, hedef) ? 'kapali' : 'yeter', fazla: mz ? Math.max(0, u - mz) : 0 };
  }

  /* Tur hakları. eylem: olağan eylem · surge: Action Surge'ün verdiği eylem (büyüye harcanmaz) · vurus: başlamış saldırı eyleminde
     kalan vuruş · dash: eklenen yürüme · ayril: Disengage. */
  const hakAc = (id, hiz) => ({ id, hiz: Math.max(0, Number(hiz) || 0), yur: 0, eylem: 1, surge: 0, surgeOldu: false, vurus: 0, bonus: 1, dash: 0, ayril: false });
  const kalanFt = t => Math.max(0, t.hiz + t.dash - t.yur);
  /* Bir hakkı harcar: { ok, neden, tur }. tur yeni bir kopyadır. ne: 'vurus' (ek.hak: bir eylemde kaç vuruş) · 'eylem' (ek.buyu) ·
     'bonus' · 'dash' / 'ayril' (ek.bonus: bonus eylemle) · 'surge' · 'yuru' (ek.ft) · 'kalk'. ek.izin: DM izin verdi. */
  function hakHarca(tur, ne, ek = {}) {
    const t = { ...tur }, yok = neden => ({ ok: false, neden, tur });
    const eylemAl = () => { if (!ek.buyu && t.surge > 0) t.surge--; else if (t.eylem > 0) t.eylem--; else return !!ek.izin; return true; };
    const bonusAl = () => { if (t.bonus > 0) { t.bonus--; return true; } return !!ek.izin; };
    const al = () => (ek.bonus ? bonusAl() : eylemAl()), hangi = ek.bonus ? 'bonus' : 'eylem';
    if (ne === 'vurus') {
      if (t.vurus > 0) t.vurus--;
      else if (eylemAl()) t.vurus = Math.min(4, Math.max(1, Math.floor(Number(ek.hak)) || 1)) - 1;
      else return yok('eylem');
    } else if (ne === 'eylem') { if (!eylemAl()) return yok('eylem'); }
    else if (ne === 'bonus') { if (!bonusAl()) return yok('bonus'); }
    else if (ne === 'dash') { if (!al()) return yok(hangi); t.dash += t.hiz; }
    else if (ne === 'ayril') { if (!al()) return yok(hangi); t.ayril = true; }
    else if (ne === 'surge') { if (t.surgeOldu && !ek.izin) return yok('surge'); t.surge++; t.surgeOldu = true; }
    else if (ne === 'yuru' || ne === 'kalk') {
      const ft = ne === 'kalk' ? Math.floor(t.hiz / 2) : ek.ft;
      if (!Number.isFinite(ft) || ft <= 0) return yok('gecersiz');
      if (ft > kalanFt(t) && !ek.izin) return yok('yuru');
      t.yur += ft;
    } else return yok('gecersiz');
    return { ok: true, neden: '', tur: t };
  }

  /* Herkese yer: { id: 'q,r' }. Önce kendi başlangıç ucu, dolunca oradan yayılarak en yakın boş yer. var: yeri belli olanlar
     (kıpırdamaz). liste: [{ id, taraf }]. Yer kalmazsa sığmayan sonuçta yoktur. */
  function dizil(yer, liste, var_ = {}) {
    const y = bak(yer), sonuc = {}, dolu = new Set();
    const koy = (id, k) => { sonuc[id] = k; dolu.add(k); };
    liste.forEach(x => { if (varMi(var_, x.id) && y.acik(var_[x.id]) && !dolu.has(var_[x.id])) koy(x.id, var_[x.id]); });
    const sira = {};                                                    // taraf → yerlerin uçtan başlayarak sırası
    ['oyuncu', 'dusman'].forEach(t => {
      const l = new Set((yer.baslangic[t] || []).filter(y.acik));
      for (const k of l) HX.komsu(k).filter(y.acik).forEach(n => l.add(n));   // Set gezilirken eklenen de gezilir
      yer.zemin.filter(y.acik).forEach(k => l.add(k));                  // kapalı kalan köşeler en sona
      sira[t] = [...l];
    });
    liste.forEach(x => {
      if (varMi(sonuc, x.id)) return;
      const k = sira[x.taraf === 'dusman' ? 'dusman' : 'oyuncu'].find(n => !dolu.has(n));
      if (k) koy(x.id, k);
    });
    return sonuc;
  }

  /* Karanlıkta tanımak: ayaktaki bir kahramanın meşalesi 20 ft (4 altıgen) aydınlatır. Dışındaki düşman görülür ama kim olduğu bilinmez */
  const ISIK_ALTIGEN = 4, isikta = (kahramanlar, k) => kahramanlar.some(h => HX.uzak(h, k) <= ISIK_ALTIGEN);
  // Yer karanlık mı: zindan ve mağara hep, orman yalnızca gece (17.15–05.30; ışığın yarıdan çoğu geceyken, sahne.js VAKIT). dk: oyunun saati, bilinmiyorsa gündüz sayılır
  const karanlikMi = (yer, dk) => !!yer && (!!yer.karanlik || (!!yer.gece && Number.isFinite(dk) && (dk < 330 || dk >= 1035)));
  // Yanan meşale ve kamp ateşinin aydınlattığı yerler: Map altıgen → ışığa uzaklık (en çok 6; ISIK_ALTIGEN'e kadarı aydınlık, gerisi yalnızca çizimde söner). Duvar ışığı keser
  const aydinK = new WeakMap(), bakK = new WeakMap(), bakH = yer => { if (!bakK.has(yer)) bakK.set(yer, bak(yer)); return bakK.get(yer); };
  function aydin(yer) {
    if (!aydinK.has(yer)) { const m = new Map(), y = bakH(yer); Object.values(yer.isik || {}).forEach(a => yer.zemin.forEach(k => { const u = HX.uzak(a, k); if (u <= 6 && u < (m.has(k) ? m.get(k) : 9) && acikMi(y, a, k)) m.set(k, u); })); aydinK.set(yer, m); }
    return aydinK.get(yer);
  }
  /* Karanlıkta k'deki düşman tanınır mı (görüldüğü zaten biliniyor). kahramanlar: ışığı taşıyanların yerleri · gozler: bakanlar [{ k, gor: karanlık görüşü, ft }].
     Karanlık görüş menzilinde ve arada duvar yoksa tanır; 120 ft'lik göz 60 ft'likten uzağı seçer */
  const taninir = (yer, dk, k, kahramanlar, gozler) => !karanlikMi(yer, dk) || isikta(kahramanlar, k) || (aydin(yer).has(k) && aydin(yer).get(k) <= ISIK_ALTIGEN) || gozler.some(g => g.gor > 0 && HX.uzak(g.k, k) * FT <= g.gor && acikMi(bakH(yer), g.k, k));

  /* Silahın türü: sesi ve kıvılcımı ondan gelir. ad: kâğıttaki silah ya da büyü adı (İngilizce / Türkçe); tanınmazsa hasar türüne bakılır ("1d6+3 slashing"); o da yoksa '' */
  const TURLER = [
    ['ates', /fire|flame|scorch|burning|ateş|alev/], ['buz', /frost|\bice\b|\bbuz/], ['simsek', /shocking|lightning|thunder|witch bolt|şimşek|yildirim/],
    ['arbalet', /crossbow|arbalet/], ['ok', /bow\b|\byay\b|\bok\b|blowgun|üfleç|\bdart|sling\b|sapan|musket|pistol|tüfek|tabanca/], ['hancer', /dagger|hançer|sickle|orak|whip|kamçi|knife|biçak/],
    ['buyukkilic', /greatsword|büyük kiliç|glaive/], ['balta', /axe\b|balta|halberd|teber|war pick|kazma/], ['topuz', /mace|topuz|hammer|çeki[çc]|\bmaul|gürz|flail|döven|morningstar/], ['sopa', /club|sopa|staff|\basa\b|değnek/],
    ['mizrak', /spear|mizrak|javelin|cirit|\bpike|lance|kargi|trident/], ['kilic', /sword|kiliç|scimitar|\bpala\b|rapier|\bmeç/], ['pence', /bite|isirik|claw|pençe|fang|\bdiş/], ['yumruk', /unarmed|yumruk|tekme|fist|slam/],
    ['buyu', /büyü|spell|eldritch|bolt|magic|touch/]
  ];
  const HASARDAN = [['kilic', /slash|kesici/], ['mizrak', /pierc|delici/], ['topuz', /bludg|ezici/], ['ates', /fire|ateş/], ['buz', /cold|soğuk/], ['simsek', /lightning|thunder|yildirim/], ['buyu', /force|radiant|necrotic|psychic|acid|poison/]];
  const vurusTuru = (ad, hasar = '') => {
    const k = s => String(s || '').replace(/[İI]/g, 'i').toLowerCase().replace(/ı/g, 'i').slice(0, 80), bak = (l, s) => (l.find(x => x[1].test(s)) || [''])[0];
    if (/büyü saldirisi/.test(k(ad))) return bak(TURLER.slice(0, 3), k(ad)) || bak(HASARDAN.slice(3), k(hasar)) || 'buyu';   // büyünün adında silah geçse de (Thorn Whip) büyüdür
    return bak(TURLER, k(ad)) || bak(HASARDAN, k(hasar));
  };
  const VURUS = TURLER.map(x => x[0]);

  kok.HAKEM = { FT, isikta, karanlikMi, aydin, taninir, bakanlar, vurusTuru, VURUS, gorunur, gorus, ulas, turlar, yuru, firsat, siper, menzil, alan, hakAc, hakHarca, kalanFt, dizil };
})(typeof window !== 'undefined' ? window : globalThis);
