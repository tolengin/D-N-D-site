// Deneme masasının denemesi (görünmez Edge): DM-DENE.html açılır, yolcular oturur; zar iste, fısılda, savaş, "Gözünden bak" (ikinci pencere), gerçek kayda dokunmama.
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath, pathToFileURL } from 'node:url';
const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), PARCA = process.argv[2] || 'sunucu', NO = PARCA === 'dosya' ? 1 : 0, PORT = 9437 + NO, SUN = 8852 + NO, FOTO = process.env.DEN_FOTO, uyu = ms => new Promise(r => setTimeout(r, ms));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dnd-deneme-')), sunucu = spawn('python', [path.join(KOK, 'araclar/test/sunucu.py'), String(SUN)], { stdio: 'ignore' });
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', `--user-data-dir=${prof}`, '--no-first-run', '--disable-popup-blocking', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--hide-scrollbars', '--mute-audio', `--remote-debugging-port=${PORT}`, 'about:blank'], { stdio: 'ignore' });
let gecti = 0, kaldi = 0; const ok = (ad, v, ek) => { v === true ? gecti++ : kaldi++; if (v !== true) console.log('KALDI ', ad, JSON.stringify(ek === undefined ? v : ek)); };
const liste = async () => { try { return (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).filter(q => q.type === 'page'); } catch { return []; } };
async function bagla(l) {                                             // bir pencereye bağlan
  const ws = new WebSocket(l.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; }); let id = 0; const b = {}, hata = [];
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) b[m.id]?.(m); else if (m.method === 'Runtime.exceptionThrown') hata.push(m.params.exceptionDetails.exception?.description?.slice(0, 300) || m.params.exceptionDetails.text); };
  const C = (method, params = {}) => new Promise(r => { b[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
  const J = async js => { const r = await C('Runtime.evaluate', { expression: js, returnByValue: true, awaitPromise: true, userGesture: true }); return r.result?.exceptionDetails ? 'HATA ' + (r.result.exceptionDetails.exception?.description || '').slice(0, 300) : r.result?.result.value; };
  const foto = async ad => { if (!FOTO) return; const r = await C('Page.captureScreenshot', { format: 'jpeg', quality: 85 }); fs.writeFileSync(path.join(FOTO, ad + '.jpg'), Buffer.from(r.result.data, 'base64')); };
  const kadar = async (js, ms = 9000) => { for (const t = Date.now(); Date.now() - t < ms;) { if (await J(js) === true) return true; await uyu(120); } return await J(js); };
  await C('Runtime.enable'); await C('Page.enable'); return { C, J, foto, kadar, hata, ws };
}
const yazi = q => `(document.querySelector('${q}')?.innerText||'').replace(/\\s+/g,' ')`, kum = k => `document.querySelector('#denemeKutu [data-d="${k}"]').click()`;
try {
  let l; for (let i = 0; i < 60 && !l; i++) { await uyu(200); l = (await liste())[0]; }
  const D = await bagla(l); await D.C('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });
  for (const [nasil, adres] of [['sunucu', `http://127.0.0.1:${SUN}/`], ['dosya', pathToFileURL(KOK).href + '/']].filter(x => x[0] === PARCA)) {
    const O = ad => `${nasil}: ${ad}`;
    if (nasil === 'sunucu') { await D.C('Page.navigate', { url: adres + 'PRODUCT.md' }); await uyu(400); await D.J(`localStorage.setItem('dort-element-v1','DOKUNMA');localStorage.setItem('kervansaray-aktarici','{"u":"x","p":"y"}')`); }
    await D.C('Page.navigate', { url: adres + 'DM-DENE.html' });
    ok(O('masa kurulu, dört yolcu oturur'), await D.kadar(`!!window.DENEME&&DENEME.yolcular.filter(o=>o.bag&&o.seat).length===4`, 20000)); ok(O('menü yok, DM masada'), await D.J(`document.querySelector('#menu').hidden&&document.body.classList.contains('role-dm')&&!document.documentElement.classList.contains('perde')`));
    if (nasil === 'sunucu' && FOTO) { await uyu(9000); await D.foto('masa-kumanda'); await D.J(kum('ac')); await uyu(300); await D.foto('masa'); await D.J(kum('ac')); }
    await D.J(`document.querySelector('#dbNbildiri').click()`); await uyu(300); ok(O('Divan’da dördü de'), await D.J(`['Borin','Elvan','Kuzgun','Sera'].every(a=>document.querySelector('#bildiriKat').innerText.includes(a))`)); ok(O('kumanda Divan’ın üstünde'), await D.J(`(()=>{const r=document.querySelector('#denemeKutu').getBoundingClientRect();return document.querySelector('#denemeKutu').contains(document.elementFromPoint(r.x+20,r.y+12))})()`));
    await D.J(`document.querySelector('#bildiriKat [data-b^="ac:"]').click()`); await uyu(200); ok(O('kilitli yazı DM’e gelmez'), await D.J(`!document.documentElement.innerHTML.includes('GÖRMEMELİ')`)); await D.J(`BILDIRI.kapat()`);
    // Zar isteği: hepsi kendiliğinden atar
    await D.J(`document.querySelector('#tvMe [data-act=zi-ac]').click()`); await uyu(150); await D.J(`document.querySelector('[data-z="skill:perception"]').click()`); await uyu(80); await D.J(`document.querySelector('[data-act=zi-gonder]').click()`);
    ok(O('istenen zarı dördü de atar'), await D.kadar(`document.querySelectorAll('.zi-kart .zi-son').length===4`, 9000), await D.J(yazi('.zi-kart'))); await D.J(`document.querySelector('[data-act=zi-kapat]').click()`);
    // Fısıltı
    await D.J(kum('is:soz')); ok(O('fısıltı gelir'), await D.kadar(`/fısılda/i.test(document.body.innerText)&&/${'Tibo|Elif|Can|Nisa|Borin|Elvan|Kuzgun|Sera'}/.test(document.body.innerText)`, 4000));
    // Yaralanma ve kopma
    await D.J(kum('is:yara')); await uyu(300); ok(O('canlar düşer'), await D.J(`DENEME.yolcular[1].c.hp.cur===17`), await D.J(`DENEME.yolcular[1].c.hp`)); await D.J(kum('is:kop')); await uyu(300); ok(O('biri kopar'), await D.J(`/koptu/.test(document.querySelector('#denemeKutu').innerText)`)); await D.J(kum('is:kop')); await uyu(400); ok(O('geri döner'), await D.J(`!/koptu/.test(document.querySelector('#denemeKutu').innerText)`));
    // Gözünden bak: ikinci pencere
    await D.J(kum('goz:1')); let p; for (let i = 0; i < 40 && !p; i++) { await uyu(200); p = (await liste()).find(q => q.url.includes('deneme=oyuncu')); } ok(O('oyuncu penceresi açılır'), !!p);
    if (p) {
      const P = await bagla(p); ok(O('masaya oyuncu olarak bağlanır'), await P.kadar(`!!window.DENEME&&DENEME.rol==='oyuncu'&&/Elvan/.test(document.querySelector('#tableView').innerText)&&document.querySelector('#tableDot').className==='dot on'`, 20000), await P.J(`document.querySelector('#tableDot').className`));
      ok(O('DM’de o yolcu artık sende'), await D.kadar(`/sende/.test(document.querySelector('#denemeKutu').innerText)`)); ok(O('canı DM’deki gibi (17)'), await P.J(`DENEME.depo.getItem()&&/17/.test(document.querySelector('#tableView').innerText)`));
      await D.J(`document.querySelector('#tvMe [data-act=zi-ac]').click()`); await uyu(150); await D.J(`document.querySelector('[data-z="skill:arcana"]').click()`); await uyu(80); await D.J(`document.querySelector('[data-act=zi-gonder]').click()`);
      ok(O('zar isteği oyuncu penceresine düşer'), await P.kadar(`/Arcana/.test(document.querySelector('#tableView').innerText)`, 4000)); if (nasil === 'sunucu' && FOTO) { await uyu(6000); await P.foto('oyuncu'); }
      await uyu(4500); ok(O('oyuncu atmadan yerine atılmaz'), await D.J(`document.querySelectorAll('.zi-kart .zi-son').length===3`), await D.J(yazi('.zi-kart'))); await P.J(`document.querySelector('[data-act=zi-at],[data-c^="zi"]')?.click()`); await D.J(`document.querySelector('[data-act=zi-kapat]').click()`);
      ok(O('oyuncu penceresinde hata yok'), P.hata.length === 0, P.hata); await P.C('Page.close').catch(() => 0); ok(O('pencere kapanınca yolcu sürdürür'), await D.kadar(`!/sende/.test(document.querySelector('#denemeKutu').innerText)&&!!DENEME.yolcular[1].bag`, 6000));
    }
    // Savaş: inisiyatifleri kendileri atar, sırası gelen vurur
    await D.J(`document.querySelector('#tvMe [data-act=db-pan][data-k=savas]').click()`); await uyu(150); await D.J(`document.querySelector('#dbPan [data-act=savas]').click()`); ok(O('inisiyatifleri atarlar'), await D.kadar(`document.querySelectorAll('#tvSira .t-oyuncu').length===4&&![...document.querySelectorAll('#tvSira .t-oyuncu b')].some(b=>b.innerText.trim()==='?')`, 9000), await D.J(yazi('#tvSira')));
    if (nasil === 'sunucu' && FOTO) await D.foto('savas');
    let vurdu = false; for (let i = 0; i < 10 && !vurdu; i++) { await D.J(`document.querySelector('[data-act=sira-ileri]').click()`); if (await D.J(`!!document.querySelector('#tvSira .t-oyuncu.simdi')`)) vurdu = await D.kadar(`DENEME.yolcular.some(o=>o.vn>0)`, 5000) === true; } ok(O('sırası gelen vurur'), vurdu);
    for (let i = 0; i < 4; i++) { await D.J(kum('is:yeni')); await uyu(250); } ok(O('sekiz yolcu'), await D.kadar(`DENEME.yolcular.filter(o=>o.bag&&o.seat).length===8`, 5000)); await D.J(`document.querySelector('#tvMe [data-act=db-pan][data-k=savas]').click()`); await uyu(150); await D.J(`document.querySelector('#dbPan [data-act=savas]').click()`);
    if (nasil === 'sunucu' && FOTO) { await D.foto('sekiz-yolcu'); }
    if (nasil === 'sunucu') ok('gerçek kayda dokunulmaz', await D.J(`(document.querySelector('[data-act=table-open]').click(),!document.querySelector('[data-act=aktar-sil]'))&&(document.querySelector('#aktarU').value='b',document.querySelector('#aktarP').value='b',document.querySelector('[data-act=aktar-kaydet]').click(),true)&&localStorage.getItem('kervansaray-aktarici')==='{"u":"x","p":"y"}'&&localStorage.getItem('dort-element-v1')==='DOKUNMA'&&Object.keys(localStorage).length===2`), await D.J('Object.keys(localStorage)'));
    await D.J(kum('bastan')); await uyu(1200); ok(O('baştan başlar'), await D.kadar(`!!window.DENEME&&DENEME.yolcular.filter(o=>o.bag&&o.seat).length===4&&DENEME.yolcular[1].c.hp.cur===20`, 20000));
  }
  ok('DM penceresinde hata yok', D.hata.length === 0, D.hata);
} catch (e) { kaldi++; console.log('HATA', e); }
finally { edge.kill(); sunucu.kill(); await uyu(500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch { /* sonra silinir */ } console.log(`deneme masası (${PARCA}): ${gecti} geçti, ${kaldi} kaldı`); process.exit(kaldi ? 1 : 0); }
