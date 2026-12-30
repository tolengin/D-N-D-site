# -*- coding: utf-8 -*-
"""
MASA GÖRÜNÜMÜ TEST DÜZENEĞİ (siteye yüklenmez)
index.html'in bir kopyasını (araclar/test/test.html) sahte bir DM ve oyuncularla açılacak şekilde hazırlar.
Asıl siteye dokunmaz. Görünmez Edge ile fotoğraf çekmek için:
  powershell -File araclar\\test\\dene.ps1 -out d.png                       (5 kişi, yakın bakış)
  powershell -File araclar\\test\\dene.ps1 -out d.png -n 9 -extra "&all=1"  (9 kişi, bütün taverna)
  powershell -File araclar\\test\\dene.ps1 -cfg '{"seatR":1.7}'             (çizilmiş taverna ayarlarını denemek: TAV'a eklenir)
Adresin # kısmı: n (kişi sayısı, DM dahil), solo=1 (masaya bağlı değil, tek başına), all=1, s/x/y (görünüm), dbg=1 (koltuk listesi), nolog=1, cfg.
cdp.ps1 adım adım komut da çalıştırır: -steps @('wait:800', "js:TT.showRoll({...},{})", 'shot:zar.png')
"""
import sys, pathlib
KOK = pathlib.Path(__file__).resolve().parents[2]            # proje klasörü (araclar/test'in iki üstü)
OUT = pathlib.Path(sys.argv[0]).parent / 'test.html'
s = (KOK / 'index.html').read_text(encoding='utf-8')
s = s.replace('<head>', '<head>\n<base href="../../">', 1)          # göreli: dosyadan da, http sunucusundan da proje köküne gider
snip = r'''
;(function(){
  const q = new URLSearchParams(location.hash.slice(1));
  const N = +q.get('n') || 4;
  const log = document.createElement('pre'); log.id = 'testlog';
  log.style.cssText = 'position:fixed;left:30vw;top:0;z-index:99999;color:#0f0;background:#000c;font:12px monospace;margin:0;max-width:70vw;white-space:pre-wrap';
  if (q.get('nolog')) log.style.display = 'none';
  document.body.appendChild(log);
  const L = m => { log.textContent += m + '\n'; };
  window.addEventListener('error', e => L('HATA: ' + e.message + ' @' + e.lineno));
  window.addEventListener('unhandledrejection', e => L('PROMISE: ' + (e.reason && (e.reason.stack || e.reason.message) || e.reason)));
  const ow = console.warn; console.warn = (...a) => { L('WARN: ' + a.map(x => x && x.stack || String(x)).join(' ')); ow(...a); };
  const oe = console.error; console.error = (...a) => { L('ERR: ' + a.map(x => x && x.stack || String(x)).join(' ')); oe(...a); };
  if (q.get('cfg')) Object.assign(TAV, JSON.parse(q.get('cfg')));
  window.TT = { A3, esyaAdVer, atkOz, vurusSilahi, atkAdDegisti, a3Ver, a3Kapat, svRender, svKaynak, renderSira, seatList, playerReceive, alanAc, alanBilgi, yuruAl, olayYay, alanAl, alanYuru, dmReceive, siraIcin, savasBaslat, savasBitir, siraIleri, npcler, hasarUygula, store, net, zrTanim, zrAt, ZAR_HEPSI, zarAra, ZAR_SOZ, SKILLS, calc, ZI, ziAc, katKapa, koltukAc, KIRP, resimKirp, kirpBitir, kirpCiz, kirpZum, loadPortrait, gifImg, saPanoYer, tavSahneGit, tavSahneBakis, meSeat, renderMe, tvLayout, tavProj, TV, olAc, showRoll, stopNet, tavOverview, tavSetView, tavMasaBakis, tavTepe, tavSoloKoltuk, tavZoom, tav, tavKolAt, tavKolVar, tavAvuc, tavDraw, tavHanciGuncelle, povSonuc, zarVitrin, zarSekil, zarAt3, zarSon, zarMasa, renderTable, net, store, setMode, setNet, renderNetUI, playerReceive, showChar, SES, ses, sesBaslat, sesAyar, sesSeviye, sesDisari, acilisGoster, SAVAS, npcler, hedefUI, hasarAl, koltukAc, renderNpcs, savasBaslat, siraIleri, savasBitir, renderSira, renderDus, dmReceive, siraAl, rollExpr, rollD20, rollDeath, doRoll, zarKural, pasifDeger, hizSimdi, KONS, saveBonus, skillBonus, attackBonus, normalize, setDiceMode, silahSatiri, konsHasar, zirhDurum, korumaEk, acNotu, ofkeBit, atkHasar, silahsiz, refresh, hakKullan, byYap, siraAl, hasarBekle, renderBekleyen, ACTIONS, buyutUI, povGoster, ustUI, tavKick, svRender, SV, HR, hrCiz, hrAl, hrDmAl, hrPingAl, hrPingAt, hrIsCiz, hrIsKoy, hrSil, hrParcaAl, hrPaket, hrY, hrAcikMi, hrGir, hrPiyonKoy, hrHosgeldin, SOZ, sozGonder, sozEkle, sozKayit, sozDmAl, sozGecmisYolla, sozGecmisAl, sozCiz, balonTak, yazGoster, yazGonder, panoAcik, MZ, mzY, mzAl, mzCal, mzDurdurDevam, mzSonraki, mzSil, mzEkleYerel, mzDmEkle, mzVid, mzCiz, mzUygula, mzYay, mzIs, mzDmIs, mzAkisOlc, mzKonum, mzAkiyor, mzPos, olHazirMi, olKapa, OL_SINIF, olG, camYapistir, LV, lvAc, lvCan, hakListe, hakDinlen, sinifOzCiz, kisaDinlen, xpDurum, XP_ESIK, lvUygula, lvGeriAl, lvBilgi, lvGecerli, lvCiz, SINIF_OZ, katilDegis, savasDurum, siraIcin, svListe, hedefler, rehberMetni, ownChar, ZAR3, zarFizik, loadPeerLib, povAcik, povTek, tavGozAcik, camYerlestir, uyandir, solmaBasla, katAc, katKapa, katEkle, esyaKoy, olKur, olCiz, olAlisAc, olKalan, katCiz, KAT, pzDmAc, pzOyuncuAc, paraOde, paraToplam, dkY, dkListeAc, dkAl, dkSecAc, hrAc, pzDugme, hasarAl, hasarDus, kitapOku, TK, tkCiz, tkDmAl, tkOyuncuAl, ACILIS, acilisKavus, acilisGir, acilisCiz, acilisUc, acilisSon, acilisPoz, get OL() { return OL; }, acHesap, zirhUygula, ESYA, renderLists, changed, setInput, byAc, byKapa, byDurum, byHepSenk, byEkle, byCikar, byHazir, byHakVer, byCiz, BY, BUYU, SRD_BUYU, buyuBul, byHedef, byCamSek, hedefListe, sozPopAc, sozBosDur, TC, tuccarHTML, tcYenile, tcAlTeklif, tkVer, tkSat, tkAlKabul, paraFark, paraBirim, pzOk, pzSatinAl, dkBul, siralaUygula, meEsyaEkle, esyaAl, esyaVerAc, esyaVer, ozelY, ozelTemiz, VER, NADIR, esyaAciklama, KS, ksY, ksAc, ksAl, ksKartCiz, ksYay, ksDegis, ksTemiz, ksBul, dkPaket, makeThumb, NOT, notIs, notCiz, notAl, notDmAl, notGonder, notlarY, notSirali, GIF, gifGetir, gifCiz, gifTemiz, gifKalem, EMOTE, gifAnahtarKaydet, gifAnahtar, npcHazir: k => ACTIONS["npc-hazir"]({dataset:{k}}), get C() { return C; }, get mode() { return mode; }, get tv() { return tv; } };
  store.tavCanli = q.get('canli') === '1';                 // görünmez Edge'de ekran kartı yok: sürekli çizim çok yavaş (canli=1 ile açılır)
  if (q.get('goz') === '0') store.tavGoz = false;
  store.welcomed = true;
  if (!q.get('acilis')) { $('#acilis').hidden = true; sesDisari(20000, 1, 0, 0); if (MENU.p && MENU.p.acik()) { MENU.p.kapat(); $('#menu').hidden = true; } Object.assign(MENU, { girdi: true }); SES.menu = false; SES.kis = 1; }   // ana menü de kapanır
  else store.acilisGordu = false;                       // acilis=1: açılış ilk gelişteki gibi (3D uçuş, BÖLÜM 11d)   // açılış perdesi fotoğrafları kapatmasın (acilis=1 ile görünür)
  const solo = !!q.get('solo');                            // solo=1: masaya bağlı değil, tek başına (ana ekran)
  if (solo) stopNet(true);                                 // önceki denemeden kalan masa kaydını sil (test profili localStorage'ı hatırlar)
  else { store.net.role = 'dm'; store.net.name = 'Usta'; store.net.code = 'ABCDEF'; net.status = 'open'; }
  const cls = ['fighter','wizard','cleric','rogue','bard','druid','barbarian','ranger'];
  for (let i = 0; !solo && i < N - 1; i++) net.players.set('p' + i, { pid: 'p' + i, name: 'Oyuncu ' + (i + 1), seat: 'sabcd' + i, char: normalize({ name: 'Kahraman ' + (i + 1), cls: cls[i], look: i % 2 ? 'f' : 'm', hp: { cur: 10, max: 12 } }), online: true, face: '' });   // normalize: gerçek kağıt gibi eksik alanlar tamamlanır (yoksa DM ekranı çöker)
  setMode('table');
  const t0 = performance.now();
  const iv = setInterval(() => {
    if (tav.state === 'on' || tav.state === 'fail' || performance.now() - t0 > 150000) {
      clearInterval(iv);
      L('tav: ' + tav.state + ' ' + Math.round(performance.now() - t0) + 'ms');
      if (q.get('all')) tavOverview(true);
      if (q.get('s')) tavSetView(+q.get('s'), +(q.get('x') || 0), +(q.get('y') || 0));
      if (q.get('dbg')) seatLayoutTav(N).seats.forEach((o, i) => L(i + ': k=' + o.k + ' x=' + o.x.toFixed(1) + ' y=' + o.y.toFixed(1) + ' arka=' + o.back));
      setTimeout(() => { document.title = 'HAZIR'; }, 900);
    }
  }, 200);
})();
'''
i = s.rindex('})();')
s = s[:i] + snip + s[i:]
OUT.write_text(s, encoding='utf-8')
print(OUT)


