// Ana menünün denemesi (görünmez Edge, ekran kartıyla): giriş yolları, davet linki, yenileme, menüye dönüş, dar ekranlar, klavye, "hareketi azalt".
//   python araclar/agir.py tarayici araclar/test/menu_test.ps1        (kendi sunucusunu açıp kapatır; fotoğraflar MENU_FOTO klasörüne, verilmezse çekilmez)
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath, pathToFileURL } from 'node:url';
const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), PORT = 9378, SUN = 8793, FOTO = process.env.MENU_FOTO, uyu = ms => new Promise(r => setTimeout(r, ms));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dnd-menu-')), sunucu = spawn('python', [path.join(KOK, 'araclar/test/sunucu.py'), String(SUN)], { stdio: 'ignore' });
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', `--user-data-dir=${prof}`, '--no-first-run', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--hide-scrollbars', '--mute-audio', `--remote-debugging-port=${PORT}`, 'about:blank'], { stdio: 'ignore' });
let gecti = 0, kaldi = 0; const ok = (ad, v, ek) => { v ? gecti++ : kaldi++; console.log(v ? 'geçti ' : 'KALDI ', ad, v ? '' : JSON.stringify(ek)); };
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
  await C('Page.addScriptToEvaluateOnNewDocument', { source: 'const A0=window.Audio;window.__s=[];window.Audio=function(u){const a=new A0(u);__s.push(a);return a}' });
  const calan = '__s.filter(a=>a.src.includes("/m-")&&!a.paused).map(a=>a.src.split("/").pop()).join()';

  await git(URL_); ok('ilk açılış buğulu cam', await bekle(buguda)); ok('arkadaki sayfa kilitli', await J('document.querySelector(".topbar").inert')); ok('tıklamadan müzik yok', await J(calan) === '');
  await tus('Enter'); await J('document.querySelector(".mn-basla").click()'); await uyu(1600);
  ok('karaktersizken "Devam et" yok', await J(satir) === 'yeni,katil,kur,ayar,yapim', await J(satir)); const m1 = await J(calan); ok('menüde müzik çalar', /^m-/.test(m1), m1);
  await tus('ArrowDown'); await tus('ArrowDown'); ok('ok tuşu satır seçer', await J('document.querySelector(".mn-menu .sec").dataset.k') === 'kur');
  await J('document.querySelector("[data-k=ayar]").click()'); await uyu(300); await tus('Escape'); ok('Esc menüye döner', await J('document.querySelector("#menu").dataset.yuz') === 'menu');
  await J('document.querySelector("[data-k=kur]").click();document.querySelector(".mn-kur").ad.value="Usta";document.querySelector(".mn-kur").requestSubmit()'); await uyu(700);
  ok('yükleme ekranı', await J('document.querySelector("#menu").classList.contains("yukle")')); ok('masa kuruldu, DM ekranı', await bekle(icerde + '&&!document.querySelector("#dmScreen").hidden', 25)); await uyu(1800);
  const m2 = await J(calan); ok('handa başka parça', /^m-/.test(m2) && m2 !== m1, [m1, m2]); ok('kilit kalktı', !await J('document.querySelector(".topbar").inert')); await foto('dm');
  await J('document.querySelector("[data-act=ana-menu]").click()'); await uyu(1500);
  ok('menüye dönünce masa açık', (await J('document.querySelector(".mn-menu").innerText')).includes('Masan açık') && await J(satir) === 'devam,yeni,ayar,yapim', await J(satir)); await foto('donus');
  await J('document.querySelector("[data-k=devam]").click()'); await uyu(400); ok('dönüşte yükleme ekranı yok', !await J('document.querySelector("#menu").classList.contains("yukle")')); ok('masaya döndü', await bekle(icerde, 4));
  await C('Page.reload'); await uyu(2500); ok('yenileyince menü çıkmaz', await J(icerde)); ok('yenileyince masa açık', await J('!document.querySelector(".topbar").inert'));

  await J('localStorage.clear();sessionStorage.clear();window.addEventListener("pagehide",()=>localStorage.clear())'); await git(URL_ + '#masa=ABC-123'); ok('davet linki buğulu cam', await bekle(buguda)); ok('davet yazısı', await J('document.querySelector(".mn-oku").textContent') === 'Katılmak için tıkla');
  await foto('davet'); await J('document.querySelector(".mn-basla").click()'); await uyu(1300); ok('davet menüye uğramaz', await J('document.querySelector("#menu").classList.contains("yukle")&&!document.querySelector("#menu").classList.contains("acik")'));
  ok('davet masaya katılmayı açar', await bekle(icerde + '&&document.querySelector("#tableDrawer").classList.contains("open")&&document.querySelector("#netCode").value==="ABC-123"', 25)); await foto('davet-son');

  await J('localStorage.clear();sessionStorage.clear()'); await C('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  for (const [w, h] of [[1366, 768], [1024, 768], [2560, 1080], [390, 844]]) {
    await boy(w, h); await git(URL_); await bekle(buguda); await J('document.querySelector(".mn-basla").click()'); await uyu(500);
    for (const y of ['menu', 'katil', 'ayar', 'yapim']) {
      if (y !== 'menu') await J(`document.querySelector("[data-k=${y}]").click()`); await uyu(150);
      const t = await J(`(()=>{const e=[...document.querySelectorAll('.mn-ad,.mn-${y} *')].filter(q=>q.offsetParent&&!q.closest('.mn-kayan *')&&!q.classList.contains('mn-kayan')).map(q=>[q.getBoundingClientRect(),q]);const d=e.filter(([r])=>r.width&&(r.left<0||r.top<0||r.right>innerWidth+1||r.bottom>innerHeight+1)).map(([r,q])=>q.className||q.tagName);const k=e.filter(([r,q])=>q.childElementCount===0&&q.textContent.trim()&&parseFloat(getComputedStyle(q).fontSize)<12).length;return {d,k}})()`);
      ok(`${w}x${h} ${y}: taşma yok, yazı 12 px'ten büyük`, t.d?.length === 0 && t.k === 0, t); if (y === 'menu' || y === 'ayar') await foto(`${w}-${y}`); if (y !== 'menu') await J(`document.querySelector(".mn-${y} .mn-geri").click()`);
    }
  }
  await boy(1600, 900); await git(pathToFileURL(path.join(KOK, 'index.html')).href); ok('dosyadan açılış', await bekle(buguda)); await J('document.querySelector(".mn-basla").click()'); await uyu(800); ok('dosyadan müzik', /^m-/.test(await J(calan)), await J(calan));
  ok('kod hatası yok', hata.length === 0, hata);
} finally { edge.kill(); sunucu.kill(); }
console.log(`${gecti} geçti, ${kaldi} kaldı`); process.exit(kaldi ? 1 : 0);
