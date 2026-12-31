// Ana menünün denemesi (görünmez Edge, ekran kartıyla): giriş yolları, davet linki, yenileme, menüye dönüş, dar ekranlar, klavye, "hareketi azalt".
//   python araclar/agir.py tarayici araclar/test/menu_test.ps1        (kendi sunucusunu açıp kapatır; fotoğraflar MENU_FOTO klasörüne, verilmezse çekilmez)
//   Üç bağımsız parça aynı anda çalışır: akis (giriş, davet, dosyadan açılış), boy1 ve boy2 (ekran boylarının yarısı)
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath, pathToFileURL } from 'node:url';
const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), PARCA = process.argv[2] || 'akis', NO = ['akis', 'boy1', 'boy2'].indexOf(PARCA), PORT = 9378 + NO, SUN = 8793 + NO, FOTO = process.env.MENU_FOTO, uyu = ms => new Promise(r => setTimeout(r, ms));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dnd-menu-')), sunucu = spawn('python', [path.join(KOK, 'araclar/test/sunucu.py'), String(SUN)], { stdio: 'ignore' });
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', `--user-data-dir=${prof}`, '--no-first-run', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--hide-scrollbars', '--mute-audio', `--remote-debugging-port=${PORT}`, 'about:blank'], { stdio: 'ignore' });
let gecti = 0, kaldi = 0; const ok = (ad, v, ek) => { if (typeof v === 'string' && v.startsWith('HATA')) { ek = v; v = false; } v ? gecti++ : kaldi++; console.log(v ? 'geçti ' : 'KALDI ', ad, v ? '' : JSON.stringify(ek)); };
try {
  let l; for (let i = 0; i < 60 && !l; i++) { await uyu(200); try { l = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find(q => q.type === 'page'); } catch { /* açılıyor */ } }
  const ws = new WebSocket(l.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; }); let id = 0; const b = {}, hata = [];
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) b[m.id]?.(m); else if (m.method === 'Runtime.exceptionThrown') hata.push(m.params.exceptionDetails.exception?.description?.slice(0, 200) || m.params.exceptionDetails.text); };
  const C = (method, params = {}) => new Promise(r => { b[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
  const J = async js => { const r = await C('Runtime.evaluate', { expression: js, returnByValue: true, awaitPromise: true, userGesture: true }); return r.result.exceptionDetails ? 'HATA ' + r.result.exceptionDetails.exception?.description : r.result.result.value; };
  const bekle = async (js, sn = 15) => { for (let i = 0; i < sn * 10; i++) { if (await J(js) === true) return true; await uyu(100); } return false; };
  const boy = (w, h) => C('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  const tik = async (x, y) => { for (const type of ['mousePressed', 'mouseReleased']) await C('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 }); };
  const tus = async key => { for (const type of ['keyDown', 'keyUp']) await C('Input.dispatchKeyEvent', { type, key, code: key }); };
  const foto = async ad => { if (!FOTO) return; const r = await C('Page.captureScreenshot', { format: 'jpeg', quality: 82 }); fs.writeFileSync(path.join(FOTO, ad + '.jpg'), Buffer.from(r.result.data, 'base64')); };
  const git = async u => { await C('Page.navigate', { url: 'about:blank' }); await C('Page.navigate', { url: u }); await bekle('document.readyState==="complete"'); };
  const URL_ = `http://127.0.0.1:${SUN}/index.html`, buguda = 'document.activeElement.className==="mn-basla"&&!document.querySelector("#menu").hidden', icerde = 'document.querySelector("#menu").hidden', satir = '[...document.querySelectorAll(".mn-menu button")].map(b=>b.dataset.k).join()';
  await C('Runtime.enable'); await C('Page.enable'); await C('Network.enable'); await C('Network.setCacheDisabled', { cacheDisabled: true }); await boy(1600, 900);
  await C('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__k=[];(function f(){const e=document.body&&document.elementFromPoint(innerWidth*.6,innerHeight*.5),h=document.documentElement;if(document.body&&(document.querySelector(".app")))__k.push(h.classList.contains("perde")||!!(e&&e.closest("#menu")));if(__k.length<400)requestAnimationFrame(f)})();const A0=window.Audio;window.__s=[];window.Audio=function(u){const a=new A0(u);__s.push(a);return a}' });
  const calan = '__s.filter(a=>a.src.includes("/m-")&&!a.paused).map(a=>a.src.split("/").pop()).join()';

  if (PARCA === 'akis') {
  await git(URL_); ok('ilk açılış buğulu cam', await bekle(buguda)); ok('açılırken kâğıt bir an bile görünmez', await J('__k.length>0&&__k.every(Boolean)'), await J('__k.length+" kare, "+__k.filter(x=>!x).length+" açık"')); ok('arkadaki sayfa kilitli', await J('document.querySelector(".app").inert')); ok('tıklamadan müzik yok', await J(calan) === '');
  await tus('Enter'); await J('document.querySelector(".mn-basla").click()'); await uyu(1600);
  ok('karaktersizken "Devam et" yok', await J(satir) === 'yeni,katil,kur,ayar,yapim', await J(satir)); const m1 = await J(calan); ok('menüde hep aynı parça', m1 === 'm-golden-hour.mp3', m1);
  await tik(500, 860); await tus('ArrowDown'); await tus('ArrowDown'); ok('boş yere basınca da ok tuşu satır seçer', await J('document.querySelector(".mn-menu .sec").dataset.k') === 'kur');
  await J('document.querySelector("[data-k=ayar]").click()'); await uyu(300);
  await J('{const i=document.querySelector("[data-ses=ortam]");i.value=20;i.dispatchEvent(new Event("input"))}'); ok('sürgünün yüzdesi', await J('document.querySelector("[data-ses=ortam]").nextElementSibling.textContent') === '%20');
  await J('document.querySelector(".mn-sekme [data-s=goruntu]").click();document.querySelector("[data-ay=kalite] [data-v=\\"0\\"]").click();{const i=document.querySelector(".mn-ayar [data-hud]");i.value=80;i.dispatchEvent(new Event("input"))}'); await uyu(400);
  ok('kalite ve arayüz boyutu işler', await J('document.querySelector(".hud-dug [data-kalite=\\"0\\"]").getAttribute("aria-pressed")==="true"&&document.documentElement.style.getPropertyValue("--hud")==="0.8"&&document.querySelector(".mn-not").textContent.startsWith("Kasan")'));
  await tus('Escape'); ok('Esc menüye döner', await J('document.querySelector("#menu").dataset.yuz') === 'menu');
  await J('document.querySelector("[data-k=kur]").click();document.querySelector(".mn-kur").ad.value="Usta";document.querySelector(".mn-kur").au.value="deneme";document.querySelector(".mn-kur").requestSubmit()'); await uyu(200);
  ok('yarım aktarıcı bilgisi geri çevrilir', await J('document.querySelector(".mn-kur .mn-hata").textContent.length>10&&document.querySelector(".mn-kur .mn-aktar").open&&!localStorage.getItem("kervansaray-aktarici")'));
  await J('window.DE_PEER_OPTIONS={config:{iceServers:[]}};document.querySelector(".mn-kur").ap.value="de:neme";document.querySelector(".mn-kur").requestSubmit()'); await uyu(700);      // boş liste: sahte bilgi Metered'a gitmesin
  ok('aktarıcı kaydedilir', await J('localStorage.getItem("kervansaray-aktarici")') === '{"u":"deneme","p":"de:neme"}');
  ok('yükleme ekranı', await J('document.querySelector("#menu").classList.contains("yukle")')); ok('masa kuruldu, kodu önünde', await bekle(icerde + '&&!!document.querySelector("#dbPan .db-kod strong")', 25)); await uyu(1800);
  const m2 = await J(calan); ok('handa başka parça', /^m-/.test(m2) && m2 !== m1, [m1, m2]);
  const sira = await J(`(()=>{const a=__s.find(q=>q.src.includes('/m-')),l=[a.src];for(let i=0;i<23;i++){a.dispatchEvent(new Event('ended'));l.push(a.src)}return l.map(q=>q.split('/').pop())})()`);
  ok('oyunda karışık: bir tur boyunca tekrar yok, menünün parçası hiç yok', Array.isArray(sira) && !sira.includes(m1) && [[0, 7], [7, 15], [15, 23]].every(([x, y]) => new Set(sira.slice(x, y)).size === y - x) && sira.every((p, i) => !i || p !== sira[i - 1]), sira); ok('kilit kalktı', !await J('document.querySelector(".app").inert')); await foto('dm');
  await J('document.querySelector("[data-act=ana-menu]").click()'); await uyu(500); ok('oyunun müziği birden kesilmez', await J(calan) !== '' && await J(calan) !== m1); await uyu(2300); ok('dönünce yine menünün parçası', await J(calan) === m1, await J(calan));
  ok('menüye dönünce masa açık', (await J('document.querySelector(".mn-menu").innerText')).includes('Masan açık') && await J(satir) === 'devam,yeni,ayar,yapim', await J(satir)); await foto('donus');
  await J('document.querySelector("[data-k=devam]").click()'); await uyu(400); ok('menünün müziği birden kesilmez', await J(calan) === m1, await J(calan)); ok('dönüşte yükleme ekranı yok', !await J('document.querySelector("#menu").classList.contains("yukle")')); ok('masaya döndü', await bekle(icerde, 4));
  await J('localStorage.removeItem("kervansaray-aktarici")'); await C('Page.reload'); await uyu(2500); ok('yenileyince menü çıkmaz', await J(icerde)); ok('yenileyince masa açık', await J('!document.querySelector(".app").inert'));

  await J('localStorage.clear();sessionStorage.clear();window.addEventListener("pagehide",()=>localStorage.clear())'); await git(URL_ + '#masa=ABC-123'); ok('davet linki buğulu cam', await bekle(buguda)); ok('davet yazısı', await J('document.querySelector(".mn-oku").textContent') === 'Katılmak için tıkla');
  await foto('davet'); await tik(1100, 400); await tik(200, 850); await uyu(1300); await tik(800, 450); ok('davet menüye uğramaz', await J('document.querySelector("#menu").classList.contains("yukle")&&!document.querySelector("#menu").classList.contains("acik")'));
  ok('davet masaya katılmayı açar', await bekle(icerde + '&&document.querySelector("#tableDrawer").classList.contains("open")&&document.querySelector("#netCode").value==="ABC-123"', 25)); await foto('davet-son');

  } else {
  await git(URL_); await J('localStorage.clear();sessionStorage.clear()'); await C('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  // Küçültülmüş tarayıcı pencereleri de var (kullanıcı Opera'da kupayı ve kitabı göremiyordu, 2026-12-30)
  await git(URL_); await bekle(buguda); await tik(1500, 850); await uyu(600);
  for (const [w, h] of [[1366, 768], [1860, 940], [1280, 560], [1000, 430], [2560, 1080], [1250, 900], [1024, 768], [1000, 820], [900, 950], [640, 620], [390, 844]].filter((_, i) => i % 2 === (PARCA === 'boy1' ? 0 : 1))) {
    await boy(w, h); await uyu(350);
    const g = await J(`(()=>{const r=document.querySelector('.mn-sahne').getBoundingClientRect(),X=x=>r.left+x*r.width,Y=y=>r.top+y*r.height;const alt=innerWidth/innerHeight<=1.25?Math.max(innerHeight-390,innerWidth*.43)+2:innerHeight+1;return{esik:r.bottom<=alt,kupa:X(.5)>=0&&Y(.94)<=innerHeight,kitap:X(.83)<=innerWidth&&Y(.95)<=innerHeight,tepe:Math.abs(document.querySelector('.mn-sahne img').getBoundingClientRect().top)<1.5,mum:X(.965)<=innerWidth,bosluk:r.left/r.width<.76}})()`);
    const mumsuz = w / h > 1.25 && w / h < 1.5; ok(`${w}x${h}: kupa, kitap${mumsuz ? '' : ', mum'} ve pencere bütün görünür`, g.esik && g.kupa && g.kitap && g.tepe && g.bosluk && (g.mum || mumsuz), g);
    for (const y0 of ['menu', 'katil', 'kur', 'ayar', 'goruntu', 'yapim']) {
      const y = y0 === 'goruntu' ? 'ayar' : y0; if (y !== 'menu') await J(`document.querySelector("[data-k=${y}]").click()`); if (y === 'ayar') await J(`document.querySelector('.mn-sekme [data-s=${y0 === 'ayar' ? 'ses' : y0}]').click()`); await uyu(150);
      const t = await J(`(()=>{const e=[...document.querySelectorAll('.mn-ad,.mn-${y} *')].filter(q=>q.offsetParent&&!q.closest('.mn-aktar:not([open])>:not(summary)')&&!q.closest('.mn-kayan *')&&!q.classList.contains('mn-kayan')).map(q=>[q.getBoundingClientRect(),q]);const d=e.filter(([r])=>r.width&&(r.left<0||r.top<0||r.right>innerWidth+1||r.bottom>innerHeight+1)).map(([r,q])=>q.className||q.tagName);const k=e.filter(([r,q])=>q.childElementCount===0&&q.textContent.trim()&&parseFloat(getComputedStyle(q).fontSize)<12).length;return {d,k}})()`);
      ok(`${w}x${h} ${y0}: taşma yok, yazı 12 px'ten büyük`, t.d?.length === 0 && t.k === 0, t); if (y === 'menu' || y === 'ayar') await foto(`${w}-${y0}`);
      if (y === 'katil' || y === 'kur') {                              // aktarıcı kutusu açılınca her şeye kaydırarak ulaşılır
        const a = await J(`(()=>{const f=document.querySelector('.mn-${y}');f.querySelector('.mn-aktar').open=true;const r=f.getBoundingClientRect();f.scrollTop=1e4;const b=f.querySelector('.mn-geri').getBoundingClientRect();return{alt:r.bottom<=innerHeight+1&&r.right<=innerWidth+1,geri:b.bottom<=innerHeight+1&&b.top>=r.top,yan:f.scrollWidth<=f.clientWidth+1}})()`);
        ok(`${w}x${h} ${y}: aktarıcı kutusu sığar`, a.alt && a.geri && a.yan, a); if (y === 'katil') await foto(`${w}-katil`);
      } if (y !== 'menu') await J(`document.querySelector(".mn-${y} .mn-geri").click()`);
    }
  }
  }
  if (PARCA === 'akis') { await boy(1600, 900); await git(pathToFileURL(path.join(KOK, 'index.html')).href); ok('dosyadan açılış', await bekle(buguda)); await J('document.querySelector(".mn-basla").click()'); await uyu(800); ok('dosyadan müzik', /^m-/.test(await J(calan)), await J(calan)); { const ses = `__s.find(q=>q.src.includes('/m-')).volume`, v1 = await J(ses); await uyu(2600); const v2 = await J(ses); ok('dosyadan açılınca ses yavaşça girer', v1 > 0 && v1 < v2 * .7, [v1, v2]); } }
  ok('kod hatası yok', hata.length === 0, hata);
} finally { edge.kill(); sunucu.kill(); }
console.log(`${PARCA}: ${gecti} geçti, ${kaldi} kaldı`); process.exit(kaldi ? 1 : 0);
