// İskeletli askerlerin hareketleri (savas/iskelet.js). Çalıştırma: node araclar/test/iskelet_test.js [sınıf]
// Ellerin silahı kavraması da burada denenir (ölçümü tutus_olc.js'te; fotoğrafı: tutus_foto.ps1)
// Ölçtükleri: 1) her hareket beklemeden çıkar, beklemeye döner, arada sıçramaz · 2) ayak yere girmez, havada kalmaz, koşarken kaymaz; ölen yerde yatar · 3) vuruş anında silah önde, hedefe doğrudur
// Modeller: önce sitedeki (masa/savas/<ad>.glb, iskeletliyse), yoksa çalışma dosyası (3d/karakter-yeni/<ad>.glb)
'use strict';
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url'), KOK = path.join(__dirname, '..', '..');
['altigen', 'hareket', 'iskelet'].forEach(d => require(path.join(KOK, 'savas', d + '.js')));
const OLC = require('./tutus_olc.js'), H = globalThis.HAREKET, A = H.AYAR, YER = .01, KARE = 1 / 120; let n = 0, kal = 0;
const dene = (ad, f) => { n++; try { const s = f(); if (s !== true) throw new Error(typeof s === 'string' ? s : 'sonuç: ' + JSON.stringify(s)); } catch (e) { kal++; console.log('KALDI', ad, '·', e.message); } };

(async () => {
  const T = await import(pathToFileURL(path.join(KOK, 'kutuphaneler', 'three', 'build', 'three.module.min.js')).href), I = globalThis.ISKELET(T), S = globalThis.ISKELET.SINIF, HANGI = globalThis.ISKELET.HANGI;
  const glb = OLC.glbOku(T);
  const iskeletli = yol => { if (!fs.existsSync(yol)) return false; const b = fs.readFileSync(yol); return !!(JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))).skins || []).length; };
  const silah = glb(path.join(KOK, 'masa', 'savas', 'silahlar.glb')), liste = [], yeni = path.join(KOK, '3d', 'karakter-yeni');
  for (const s in S) { const y = [path.join(KOK, 'masa', 'savas', s + '.glb'), path.join(yeni, s + '.glb')].find(iskeletli); if (y) liste.push([s, s, y]); if (iskeletli(path.join(yeni, s + '_k.glb'))) liste.push([s + '_k', s, path.join(yeni, s + '_k.glb')]); }
  const govde = (liste.find(l => l[1] === 'fighter') || liste[0] || [])[2]; for (const s in S) if (govde && !liste.some(l => S[l[1]].durus === S[s].durus)) liste.push([s + ' (fighter gövdesiyle)', s, govde]);   // modeli gelmemiş duruş takımları da denensin
  dene('en az bir iskeletli model var', () => liste.length > 0);

  const v = new T.Vector3(), w = new T.Vector3(), M = new T.Matrix4(), yeniV = () => new T.Vector3();
  for (const [ad, sinif, yol] of liste) {
    if (process.argv[2] && !ad.startsWith(process.argv[2])) continue;
    const K = I.kalip(glb(yol), silah, sinif), g = K.geo, P = g.attributes.position, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight;
    const nokta = f => { const h = new Set(Object.keys(K.kisa).filter(f).map(x => K.kisa[x])), l = []; for (let i = 0; i < K.govde; i++) { let a = 0; for (let j = 0; j < 4; j++) if (h.has(SI.getComponent(i, j))) a += SW.getComponent(i, j); const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = SI.getX(i); if (a > .6 && !K.kumas[i] && !(y < .40 && k === K.kisa.Pelvis) && !(k === K.kisa.Head && Math.hypot(x, y - .93, z) > .10)) l.push(i); } return l; };                                   // kın, şapka siperi gibi sert eşyalar bedenden sayılmaz
    const sol = nokta(k => k === 'LFoot' || k === 'LToe0'), sag = nokta(k => k === 'RFoot' || k === 'RToe0'), et = nokta(k => !/^(Et|Pelerin)/.test(k)), govdesi = nokta(k => /^(Pelvis|Spine)/.test(k));      // et: kumaş dışında bütün beden
    const alcak = (b, l) => { let en = 9; const s = b.ag.skeleton; for (const i of l) { let y = 0; v.fromBufferAttribute(P, i); for (let j = 0; j < 4; j++) { const a = SW.getComponent(i, j); if (a) { const k = SI.getComponent(i, j); M.multiplyMatrices(s.bones[k].matrixWorld, s.boneInverses[k]); y += a * (M.elements[1] * v.x + M.elements[5] * v.y + M.elements[9] * v.z + M.elements[13]); } } if (y < en) { en = y; alcak.i = i; } } return en; };
    const IZ = ['Head', 'Pelvis', 'RHand', 'LHand', 'RFoot', 'LFoot', 'RForearm', 'LForearm', 'RCalf', 'LCalf'], iz = b => { b.nesne.updateMatrixWorld(true); const o = IZ.map(k => b.kemik(k).getWorldPosition(yeniV())); o.push(b.yer('uc', yeniV())); return o; }, fark = (a, b) => Math.max(...a.map((p, i) => p.distanceTo(b[i])));
    const hal = (t, e) => ({ x: 0, z: 0, yaw: 0, boy: 1, sira: true, guc: 2.1, kisi: 'savasci', ...e }), EL = { yayCek: 'sol', solItme: 'sol', itme: 'sol', tekItme: 'sag', yumruk: 'sag', tel: 'sag' };

    const isler = []; for (const tur in A.saldiri) for (const h of new Set([...HANGI[K.durus][tur], ...(tur === 'buyu' && S[sinif].sol && K.durus === 'buyucu' ? ['tekItme'] : [])])) for (const o of tur === 'yakin' || tur === 'agir' ? [{}, { iska: true }, { kritik: true }] : [{}]) isler.push({ ad: `${tur} (${h}${o.iska ? ', ıska' : o.kritik ? ', kritik' : ''})`, h, iska: o.iska, Q: A.saldiri[tur], son: H.saldiriSuresi(A.saldiri[tur], o), e: { saldiri: { t: 1, Q: A.saldiri[tur], ad: h, ...o } } });
    for (const [y, d] of [['önden', [0, -1]], ['arkadan', [0, 1]], ['yandan', [1, 0]]]) isler.push({ ad: 'kritik darbe ' + y, son: A.darbe.sure, e: { darbe: { t: 1, d, s: A.kritik.darbe } } });
    for (const y of [1, -1]) isler.push({ ad: 'kaçınma ' + y, son: A.kacin.sure, e: { kacin: { t: 1, yon: y } } });
    const en = { bir: 0, uc: 0, ivme: 0, yer: 9, hava: 0 };
    for (const i of isler) dene(`${ad}: ${i.ad}`, () => {
      const b = I.kur(K, null, 1.3), c = I.kur(K, null, 1.3); let o1 = null, o2 = null, uc = 0, ivme = 0, kim = '', yer = 9, hava = 0, bir = 0; for (let t = 0; t < .9; t += 1 / 30) { b.kare(t, hal(t)); c.kare(t, hal(t)); }
      for (let m = Math.ceil(.9 / KARE); m * KARE < 1 + i.son + .05; m++) {
        const t = m * KARE; b.kare(t, hal(t, t >= 1 && t < 1 + i.son ? i.e : {})); c.kare(t, hal(t)); const p = iz(b), q = iz(c);
        if (t < 1 + KARE * .5 || t > 1 + i.son - KARE) bir = Math.max(bir, fark(p, q));                                  // başı ve sonu: hiç hareket etmeyen eşiyle aynı yerde
        if (o1) uc = Math.max(uc, fark(p, o1)); if (o2) for (let k = 0; k < IZ.length; k++) { const q = w.copy(p[k]).add(o2[k]).addScaledVector(o1[k], -2).length(); if (q > ivme) { ivme = q; kim = `${IZ[k]} ${(t - 1).toFixed(2)}. sn`; } } o2 = o1; o1 = p;
        const a = alcak(b, sol), z = alcak(b, sag); yer = Math.min(yer, a, z); hava = Math.max(hava, Math.min(a, z));
        if (i.Q && !i.iska && Math.abs(t - 1 - H.vurusAni(i.Q)) < KARE * .51) i.uc = { p: i.h === 'tekme' ? b.kemik('RToe0').getWorldPosition(yeniV()) : b.yer(EL[i.h] || 'uc', yeniV()), kalca: b.kemik('Pelvis').getWorldPosition(yeniV()) };
      }
      en.bir = Math.max(en.bir, bir); en.uc = Math.max(en.uc, uc); en.ivme = Math.max(en.ivme, ivme); en.yer = Math.min(en.yer, yer); en.hava = Math.max(en.hava, hava);
      if (bir > .012) return `beklemeyle birleşmiyor: ${bir.toFixed(3)}`; if (yer < -YER) return `ayak yere giriyor: ${yer.toFixed(4)}`; if (hava > YER) return `iki ayak da havada: ${hava.toFixed(4)}`;
      if (uc > .36) return `silah ucu sıçrıyor: karede ${uc.toFixed(3)}`; if (ivme > (i.e.darbe ? .075 : .065)) return `sıçrıyor: ${ivme.toFixed(3)} (${kim})`;
      if (i.uc && !i.Q.mermi) { const z = i.uc.p.z - i.uc.kalca.z, a = Math.atan2(i.uc.p.x - i.uc.kalca.x, z); if (z < .35) return `vuruş anında önde değil: ${z.toFixed(2)}`; if (Math.abs(a) > .35) return `vuruş hedefe bakmıyor: ${(a * 57.3).toFixed(0)}°`; }
      return true;
    });
    for (const [y, d] of [['sırtüstü', [0, -1]], ['yüzüstü', [0, 1]], ['yana', [1, .2]]]) dene(`${ad}: ölüm ${y}, sonra kalkma`, () => {
      const b = I.kur(K, null, 1.3), O = { olum: { t: 1, d } }; let o1 = null, siv = 0, yer = 9, an = ''; for (let t = 0; t < 1; t += 1 / 30) b.kare(t, hal(t, { sira: false }));
      for (let m = 60; m < 264; m++) {
        const t = m / 60; if (m === 180) b.devret(3, .3); b.kare(t, hal(t, { sira: false, ...(t < 3 ? O : { kalk: { t: 3 } }) })); const p = iz(b).slice(0, IZ.length); if (o1) siv = Math.max(siv, fark(p, o1)); o1 = p;
        if (m % 2 === 0) { const a = alcak(b, et); if (t > 3 && t < 3.4) { if (a < -YER * 6) return `kalkarken yere gömülüyor: ${a.toFixed(3)}`; } else if (a < yer) { yer = a; an = (t - 1).toFixed(2) + '. sn, ' + Object.keys(K.kisa).find(k => K.kisa[k] === SI.getX(alcak.i)); } } if (m === 150) { const a = alcak(b, govdesi); if (a > .02) return `havada kalıyor: ${a.toFixed(3)}`; if (p[0].y > .17) return `baş yerde değil: ${p[0].y.toFixed(3)}`; }
      }
      const c = I.kur(K, null, 1.3); c.kare(263 / 60, hal(0, { sira: false })); const f = fark(iz(b), iz(c)); en.yatan = Math.min(en.yatan === undefined ? 9 : en.yatan, yer);
      return yer < -YER * 3 ? `yere gömülüyor: ${yer.toFixed(3)} (${an})` : siv > .11 ? `sıçrıyor: karede ${siv.toFixed(3)}` : f > .03 ? 'kalkınca beklemeye dönmüyor: ' + f.toFixed(3) : true;
    });
    dene(`${ad}: koşarken ayak kaymaz, gömülmez, sıçramaz`, () => {
      const Y = H.yolKur([[0, 0], [0, 1.5], [1.3, 2.25], [1.3, 5.25]]), B = 1.85, b = I.kur(K, null, 1.3), yu = { t: 1, Y, a: 0 }; b.nesne.scale.setScalar(B); let o1 = null, o2 = null, yer = 9, kay = 0, siv = 0, yaw = 0, kim = ''; const bas = { L: null, R: null };
      for (let m = 96; m * KARE < 1.3 + Y.sure; m++) {
        const t = m * KARE, p = t >= 1 ? H.yuru(t - 1, Y) : null, d = p ? { x: p.x, z: p.z, yaw: yaw = p.yon, yuru: yu } : t < 1 ? {} : { x: 1.3, z: 5.25, yaw }; b.kare(t, hal(t, { sira: false, boy: B, ...d })); b.nesne.position.set(d.x || 0, 0, d.z || 0); b.nesne.rotation.y = d.yaw || 0; const q = iz(b);
        if (o2) for (let k = 0; k < IZ.length; k++) { const r = w.copy(q[k]).add(o2[k]).addScaledVector(o1[k], -2).length() / B; if (r > siv) { siv = r; kim = `${IZ[k]} ${(t - 1).toFixed(2)}. sn`; } } o2 = o1; o1 = q;
        for (const [y, l] of [['L', sol], ['R', sag]]) { const a = alcak(b, l) / B; yer = Math.min(yer, a); const u = b.kemik(y + 'Toe0').getWorldPosition(yeniV()); if (a < .0015 && u.y / B < K.y[y + 'Toe0'].y + .002) { if (bas[y]) kay = Math.max(kay, Math.hypot(u.x - bas[y].x, u.z - bas[y].z) / B); else bas[y] = u; } else bas[y] = null; }
      }
      en.kay = kay; en.kosIvme = siv; return yer < -YER ? `yere giriyor: ${yer.toFixed(4)}` : kay > .02 ? `basan ayak kayıyor: ${kay.toFixed(3)}` : siv > .060 ? `sıçrıyor: ${siv.toFixed(3)} (${kim})` : true;
    });
    dene(`${ad}: yerinde dönerken ayaklar yerde`, () => { const b = I.kur(K, null, 1.3); let yer = 9, hava = 0; for (let t = .9; t < 1.4; t += KARE) { const yaw = 2.4 * H.yum((t - 1) / A.donus); b.kare(t, hal(t, { yaw, ...(t >= 1 && t < 1 + A.donus ? { don: { t: 1, s: A.donus, a: 0, b: 2.4 } } : {}) })); b.nesne.rotation.y = yaw; b.nesne.updateMatrixWorld(true); const a = alcak(b, sol), z = alcak(b, sag); yer = Math.min(yer, a, z); hava = Math.max(hava, Math.min(a, z)); } return yer < -YER ? 'giriyor ' + yer.toFixed(4) : hava > .02 ? 'havada ' + hava.toFixed(4) : true; });
    dene(`${ad}: "hareketi azalt"ta kıpırdamaz ama ölen yatar`, () => { const b = I.kur(K, null, 1.3); b.kare(0, hal(0, { azalt: true })); const a = iz(b); b.kare(1.7, hal(1.7, { azalt: true, saldiri: { t: 1.5, Q: A.saldiri.yakin }, darbe: { t: 1.5, d: [0, -1] } })); if (fark(a, iz(b)) > 1e-6) return 'kıpırdıyor'; b.kare(1.8, hal(1.8, { azalt: true, olum: { t: 1.79, d: [0, -1] } })); return iz(b)[0].y < .17 || 'yatmıyor'; });
    if (process.argv[2]) console.log(ad, 'en büyükler:', JSON.stringify(en, (k, x) => (typeof x === 'number' ? +x.toFixed(4) : x)));
  }
  // Kavrama: her karakter × karakter ekranının verebileceği her tutuş × bekleme ve hazır duruşu
  const olc = OLC.olcer(T), b1 = x => (x * 1000).toFixed(1);
  for (const ad of OLC.KISILER) {
    if (process.argv[2] && !ad.startsWith(process.argv[2])) continue; const sahne = glb(path.join(KOK, 'masa', 'savas', ad + '.glb')), sinif = ad.replace(/_k$/, '');
    for (const [is, tut] of OLC.tutuslar(ad)) {
      const K = I.kalip(sahne, silah, sinif, tut);
      dene(`${ad}: ${is}: eller sapı kavrar`, () => {
        for (const sira of [false, true]) {
          const b = I.kur(K, null, 1.3), d = { x: 0, z: 0, yaw: 0, boy: 1, sira, guc: 0, kisi: 'savasci' }; b.kare(0, d); b.kare(3, d); const r = olc(b), hal = sira ? 'hazır' : 'beklerken'; const gv = OLC.govdeyeGirme(T, b); if (!r.R && !r.L) return 'eli boş';
          for (const y of ['R', 'L']) { const q = r[y]; if (!q) continue; const kim = `${hal}, ${y === 'R' ? 'sağ' : 'sol'} el: `;
            if (gv[y] > .08) return `${kim}gövdenin içinde %${(gv[y] * 100).toFixed(0)}`; if (q.kopuk > .002) return `${kim}kabzadan uzak ${b1(q.kopuk)}`; if (q.e > 12) return `${kim}kabza avuçta dönük ${q.e.toFixed(0)}°`; if (OLC.KESITSIZ.has(q.ad)) continue;
            const gir = Math.max(q.gir.Hand || 0, q.gir.Finger1 || 0, q.gir.Finger11 || 0); if (gir > .006) return `${kim}parmak sapın içinde ${b1(gir)}`; if (q.bos.Finger11 > .006) return `${kim}parmak sapa değmiyor ${b1(q.bos.Finger11)}`; if (Math.max(q.gir.Finger01 || 0, q.gir.Finger0 || 0) > .012) return `${kim}başparmak sapın içinde`;
            if (q.uc < (/^kilic/.test(q.ad) && r.ara !== undefined ? -.034 : -.003)) return `${kim}saptan taşıyor ${b1(q.uc)}`; }   // bir buçuk elli kılıcın sapı kısadır: sol elin altı topuza gelir
          if (r.ara < 0) return `${hal}: eller üst üste ${b1(r.ara)}`; } return true; });
      if (K.cift) dene(`${ad}: ${is}: vururken iki el de silahta`, () => { for (const h of new Set(['yakin', 'agir'].flatMap(t => HANGI[K.durus][t]))) { const b = I.kur(K, null, 1.3), Q = A.saldiri.yakin; for (let t = 6; t < 9 + H.saldiriSuresi(Q, {}); t += 1 / 60) { b.kare(t, { x: 0, z: 0, yaw: 0, boy: 1, sira: true, guc: 0, kisi: 'savasci', ...(t >= 9 ? { saldiri: { t: 9, Q, ad: h } } : {}) }); const r = olc(b, true); if (r.L && b.son[36] > .97 && r.L.kopuk > .012) return `${h} ${(t - 9).toFixed(2)}. sn: sol el ${b1(r.L.kopuk)} uzakta`; } } return true; });
    }
  }
  dene('iki asker aynı anda aynı şeyi yapmaz', () => { const K = I.kalip(glb(liste[0][2]), silah, liste[0][1]), a = I.kur(K, null, .6), b = I.kur(K, null, 1.97), d = { x: 0, z: 0, yaw: 0, boy: 1, sira: false, guc: 2.1, kisi: 'savasci' }; a.kare(5, d); b.kare(5, d); a.nesne.updateMatrixWorld(true); b.nesne.updateMatrixWorld(true); return a.kemik('Head').getWorldPosition(v).distanceTo(b.kemik('Head').getWorldPosition(w)) > .002; });
  console.log(liste.map(l => l[0]).join(', ')); console.log(kal ? `${kal} / ${n} KALDI` : `${n} deneme geçti`); process.exit(kal ? 1 : 0);
})();
