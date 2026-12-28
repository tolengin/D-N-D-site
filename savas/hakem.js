/* 3D savaş alanı: kurallar (R8 2. iş, 1. adım, 2026-12-28). Saf hesap: ekranı, kaydı ve ağı bilmez; verileni değiştirmez.
   Kurallar SRD 5.2.1'den (Wizards of the Coast, CC-BY-4.0; 2024), sözler bizim. Site uyarır, engellemez: "ok: false" gelince
   ne yapılacağına çağıran karar verir (DM izin verirse hakHarca'ya izin: true).

   Durum (D) = { yer, kisi, bilgi }
     yer   = { zemin: ['q,r'…], duvarlar: ['q,r'…], esyalar: [{ k, id, siper: 0 / 2 / 5 / 9, gecilmez, zor }], baslangic: { oyuncu, dusman } }
     kisi  = { id: 'q,r' }
     bilgi = { id: { taraf: 'oyuncu' / 'dusman', erisim (ft), baygin (bir şey yapamaz), yerde (sürünür), gizli } }   dost NPC'nin tarafı 'oyuncu'
   Gizli düşman oyuncunun hesabına girmez (mavisi, siperi, uyarısı onu ele vermesin); DM için { hepsi: true } verilir. */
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
  // Benden başka, görebildiğim kişiler: [{ id, k, b }]
  const digerleri = (D, id, ek) => Object.keys(D.kisi).filter(x => x !== id && D.bilgi[x])
    .map(x => ({ id: x, k: D.kisi[x], b: D.bilgi[x] })).filter(x => goruyor(D, id, ek) || !x.b.gizli);
  const goruyor = (D, id, ek) => !!(ek && ek.hepsi) || D.bilgi[id].taraf === 'dusman';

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
  /* Yürüyüş isteği: { ok, neden, yol, ft, kesen }. Oyuncunun göremediği gizli düşman yolun üstündeyse ondan önceki uygun yerde
     durur; kesen o düşmanın kimliğidir ve yalnızca DM'e söylenir. */
  function yuru(D, id, hedef, ft, ek) {
    const yok = (neden, kesen = '') => ({ ok: false, neden, yol: [], ft: 0, kesen });
    if (!varMi(D.kisi, id) || !varMi(D.bilgi, id) || !HX.coz(hedef)) return yok('gecersiz');
    if (hedef === D.kisi[id]) return yok('ayni');
    const g = ulas(D, id, ft, ek);
    let y = HX.yol(g, hedef), kesen = '';
    if (!y.length) return yok(g.has(hedef) ? 'dolu' : 'uzak');
    if (!goruyor(D, id, ek)) {
      const gizli = new Map(Object.keys(D.kisi).filter(x => D.bilgi[x] && D.bilgi[x].gizli).map(x => [D.kisi[x], x])), i = y.findIndex(k => gizli.has(k));
      if (i >= 0) {
        kesen = gizli.get(y[i]); y = y.slice(0, i);
        while (y.length && !g.get(y[y.length - 1]).dur) y.pop();
        if (!y.length) return yok('kesildi', kesen);
      }
    }
    return { ok: true, neden: '', yol: y, ft: g.get(y[y.length - 1]).bedel * FT, kesen };
  }
  /* Bu yolda kimler fırsat saldırısı yapabilir: [{ id, once }]; once: erişiminden çıkmadan hemen önceki yer. Bir düşman bir kez.
     ek.ayril: Disengage yapılmış. Saldırıyı site atmaz, DM karar verir. */
  function firsat(D, id, yol, ek = {}) {
    if (ek.ayril || D.bilgi[id].gizli) return [];
    const iz = [D.kisi[id], ...yol], l = [];
    digerleri(D, id, ek).filter(x => x.b.taraf !== D.bilgi[id].taraf && !x.b.baygin).forEach(x => {
      const e = Math.max(1, adimla(x.b.erisim || FT)), i = iz.findIndex((k, n) => n + 1 < iz.length && HX.uzak(k, x.k) <= e && HX.uzak(iz[n + 1], x.k) > e);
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

  kok.HAKEM = { FT, ulas, yuru, firsat, siper, menzil, hakAc, hakHarca, kalanFt, dizil };
})(typeof window !== 'undefined' ? window : globalThis);
