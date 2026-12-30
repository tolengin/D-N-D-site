// Defterin sitedeki denemesi (görünmez Edge): oyuncu yazar, kilitler, açar; DM'e giden pakete ve DM ekranına bakar; ekran boyları. Üç parça ayrı ayrı, aynı anda çalışır: oyuncu, boy, dm.
//   python araclar/agir.py tarayici araclar/test/defter_site_test.ps1     (fotoğraflar DEFTER_FOTO klasörüne, verilmezse çekilmez)
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath } from 'node:url';
const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), PARCA = process.argv[2] || 'oyuncu', NO = ['oyuncu', 'boy', 'dm'].indexOf(PARCA), PORT = 9381 + NO, SUN = 8796 + NO, FOTO = process.env.DEFTER_FOTO, uyu = ms => new Promise(r => setTimeout(r, ms));
// Sitenin geçici kopyası: içerideki işlevlere DT ile ulaşılır (test-*.html GitHub'a gitmez)
const kopya = path.join(KOK, `araclar/test/test-defter-${PARCA}.html`); let src = fs.readFileSync(path.join(KOK, 'index.html'), 'utf8').replace('<head>', '<head>\n<base href="../../">');
const son = src.lastIndexOf('})();');
src = src.slice(0, son) + `window.DT={store,net,ACTIONS,setMode,ownChar,pushSheet,save,dmReceive,playerReceive,importChar,exportChar,showRoll,rollD20,siraAl,defterVaris,normalize,NOT,notCiz,LV,lvUygula,lvGeriAl,lvAc,esyaAl,flush,renderParty,get mode(){return mode}};
document.querySelector('#acilis').hidden=true;MENU.girdi=true;if(MENU.p){MENU.p.kapat();document.querySelector('#menu').hidden=true}SES.menu=false;iceride(true);store.welcomed=true;` + src.slice(son);
fs.writeFileSync(kopya, src);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dnd-defter-')), sunucu = spawn('python', [path.join(KOK, 'araclar/test/sunucu.py'), String(SUN)], { stdio: 'ignore' });
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', `--user-data-dir=${prof}`, '--no-first-run', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--hide-scrollbars', '--mute-audio', `--remote-debugging-port=${PORT}`, 'about:blank'], { stdio: 'ignore' });
let gecti = 0, kaldi = 0; const ok = (ad, v, ek) => { v === true ? gecti++ : kaldi++; if (v !== true) console.log('KALDI ', ad, JSON.stringify(ek === undefined ? v : ek)); };
try {
  let l; for (let i = 0; i < 60 && !l; i++) { await uyu(200); try { l = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find(q => q.type === 'page'); } catch { /* açılıyor */ } }
  const ws = new WebSocket(l.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; }); let id = 0; const b = {}, hata = [];
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) b[m.id]?.(m); else if (m.method === 'Runtime.exceptionThrown') hata.push(m.params.exceptionDetails.exception?.description?.slice(0, 300) || m.params.exceptionDetails.text); };
  const C = (method, params = {}) => new Promise(r => { b[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
  const J = async js => { const r = await C('Runtime.evaluate', { expression: js, returnByValue: true, awaitPromise: true, userGesture: true }); if (!r.result.exceptionDetails) return r.result.result.value; const h = 'HATA ' + (r.result.exceptionDetails.exception?.description || '').slice(0, 300); hata.push(h + ' <- ' + js.slice(0, 120)); return h; };   // hazırlık adımı sessizce düşmesin
  const boy = (w, h) => C('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  const tus = async (key, code) => { for (const type of ['keyDown', 'keyUp']) await C('Input.dispatchKeyEvent', { type, key, code: code || key, ...(key === 'Enter' && type === 'keyDown' ? { text: '\r' } : {}), windowsVirtualKeyCode: { Escape: 27, Enter: 13, Tab: 9 }[key] || key.toUpperCase().charCodeAt(0) }); };
  const yaz = t => C('Input.insertText', { text: t });
  const foto = async ad => { if (!FOTO) return; const r = await C('Page.captureScreenshot', { format: 'jpeg', quality: 85 }); fs.writeFileSync(path.join(FOTO, ad + '.jpg'), Buffer.from(r.result.data, 'base64')); };
  const git = async () => { await C('Page.navigate', { url: 'about:blank' }); await C('Page.navigate', { url: `http://127.0.0.1:${SUN}/araclar/test/test-defter-${PARCA}.html` }); for (let i = 0; i < 150; i++) { if (await J('!!window.DT').catch(() => 0) === true) break; await uyu(100); } await uyu(400); };
  const oyuncu = `DT.store.net.role='player';window.G=[];DT.net.conn={open:true,send:m=>G.push(typeof m==='string'?JSON.parse(m):m),close(){}};DT.net.status='open';DT.net.mySeat='sben01';DT.net.dmName='Usta';DT.net.roster=[{id:'sben01',name:'Ben',char:'Tibo',on:true},{id:'sel001',name:'Elif',char:'Elif',on:true},{id:'ske001',name:'Kerem',char:'Kerem',on:true}];0`;
  const sonPaket = `(DT.pushSheet(),JSON.stringify(G.filter(m=>m.t==='sheet').pop()))`;
  const df = q => `document.querySelector(':is(#defterKat,#karakterKat) ${q}')`, bas = q => J(`(()=>{const e=${df(q)};if(!e)return 'yok';e.click();return true})()`);
  await C('Runtime.enable'); await C('Page.enable'); await boy(1600, 900); await git();

  // ── Oyuncu ──
  await J(oyuncu);
  if (PARCA === 'oyuncu') {
  await J(`{const c=DT.ownChar();c.name='Tibo';c.cls='Fighter';c.hp={cur:12,max:12,temp:0};c.notes='GIZLINOT';DT.setMode('table');DT.defterVaris()}`); await uyu(1500);
  ok('masada Defter düğmesi', await J(`!!document.querySelector('#tvMe [data-act=defter]')`));
  await tus('j', 'KeyJ'); await uyu(700); ok('J defteri açar', await J(`DEFTER.acik()`));
  ok('ilk satır: varış ve masadakiler', await J(`${df('ol')}.innerText.includes("Kervansaray'a vardım. Masada Elif ve Kerem oturuyordu.")`), await J(df('ol') + '.innerText'));
  ok('defter kilitli der', await J(`${df('.df-alt')}.innerText.includes('Yalnızca sen okursun')`));
  await J(`${df('[name=yaz]')}.focus()`); await yaz('GIZLISATIR <b>kalın</b> j'); await tus('Enter'); await uyu(200);
  ok('yazı kaçışlı yazılır', await J(`!${df('ol b')}&&${df('ol')}.innerText.includes('GIZLISATIR <b>kalın</b> j')`));
  ok('yazınca kutu boşalır, odak kalır', await J(`${df('[name=yaz]')}.value===''&&document.activeElement===${df('[name=yaz]')}`));
  await J(`document.activeElement.value='';0`); await tus('j', 'KeyJ'); ok('yazarken J kapatmaz', await J(`DEFTER.acik()`));
  let p = await J(sonPaket); ok('paket: kilitli satır ve notlar gitmez', !/GIZLI|vardım/.test(p) && /"defter":\{"v":"","g":\[\]\}/.test(p), p?.slice(0, 200));
  await J(`${df('[name=yaz]')}.value='DMSATIR';${df('form[data-df=yaz]')}.requestSubmit()`); await bas('li:last-child .df-kil'); await uyu(150); await foto('satir'); await bas('[data-df=kil][data-g=dm]');
  await J(`${df('[name=yaz]')}.value='MASASATIR';${df('form[data-df=yaz]')}.requestSubmit()`); await bas('li:last-child .df-kil'); await bas('[data-df=kil][data-g=masa]');
  p = await J(sonPaket); ok('paket: açık iki satır gider, gizli olan gitmez', /DMSATIR/.test(p) && /MASASATIR/.test(p) && !/GIZLI|vardım/.test(p), p?.slice(-400)); 
  ok('alt yazı sayar', await J(`${df('.df-alt')}.innerText.includes('1 satırı DM, 1 satırı bütün masa görür')`), await J(df('.df-alt') + '.innerText'));
  await J(`DT.ownChar().notDm=true`); ok('izin verince Oyun notları gider', /GIZLINOT/.test(await J(sonPaket))); await J(`DT.ownChar().notDm=false`);

  await bas('li:nth-child(2) .df-kil'); await bas('[data-df=duz]'); await J(`${df('.duz textarea')}.value='GIZLIYENI';0`); await tus('Enter'); ok('düzeltme', await J(`DT.ownChar().defter.g[0].l[1].m==='GIZLIYENI'`));
  await bas('li:nth-child(2) .df-kil'); await bas('[data-df=sil]'); ok('silme', await J(`DT.ownChar().defter.g[0].l.length===3`)); await J(`document.querySelector('#toast [data-act=toast-geri]').click()`); ok('geri al', await J(`DT.ownChar().defter.g[0].l[1].m==='GIZLIYENI'&&DT.ownChar().defter.g[0].l[1].g===''`));
  await J(`${df('[name=yer]')}.focus();${df('[name=yer]')}.select()`); await yaz('Hanın avlusu'); ok('yer yazılır', await J(`DT.ownChar().defter.g[0].y==='Hanın avlusu'`)); await bas('[data-df=resim]'); ok('resim değişir', await J(`DT.ownChar().defter.g[0].c==='zindan'`));
  const yeri = () => J(`Math.round(${df('.df-res')}.getBoundingClientRect().height)+'|'+Math.round(${df('ol')}.getBoundingClientRect().top)`), y0 = await yeri(), yl = []; let bos = 0;
  for (let i = 0; i < 4; i++) { await bas('[data-df=resim]'); await uyu(60); yl.push(await yeri()); if (await J(`!!${df('.df-res.yok svg')}&&${df('.df-res')}.textContent===''`)) { bos++; await foto('resimsiz'); } }
  ok('resimsiz sayfada yer aynı kalır, yalnızca ikon', bos === 1 && yl.every(y => y === y0), [y0, yl, bos]);

  // Oyunun yazdıkları
  await J(`DT.showRoll({label:'Longsword',total:'26',detail:'',flag:'crit-hit',note:'',dice:[{s:20,v:20}]});DT.showRoll({label:'Hasar',total:'9',detail:'',flag:'crit-hit',note:'',hasar:true,dice:[{s:8,v:3}]});DT.showRoll({label:'Başkası',total:'25',flag:'crit-hit',dice:[{s:20,v:20}]},{remote:true})`); await uyu(2900);
  ok('doğal 20 bir kez, zar sayısı 2', await J(`(()=>{const g=DT.ownChar().defter.g[0];return g.z===2&&g.k===1&&g.l.filter(s=>s.m.includes('Doğal 20')).length===1})()`), await J(`JSON.stringify(DT.ownChar().defter.g[0])`));
  await J(`DT.ownChar().hp.cur=0;DT.save();setTimeout(()=>{DT.ownChar().hp.cur=0},100)`); await uyu(1800); await J(`DT.ownChar().hp.cur=5;DT.save()`); await uyu(1800);
  ok('düşme ve kalkma', await J(`(()=>{const m=DT.ownChar().defter.g[0].l.map(s=>s.m).join('|');return m.includes('Yere düştüm')&&m.includes('Yeniden ayaktayım')})()`));
  await J(`DT.esyaAl({k:'Dagger',n:2});DT.siraAl({aktif:true,tur:1,simdi:'',liste:[]},'katil');DT.siraAl(null,'');DT.siraAl({aktif:true,tur:1,simdi:'',liste:[]},'katil')`);
  ok('eşya ve savaş (savaş yinelenmez)', await J(`(()=>{const m=DT.ownChar().defter.g[0].l.map(s=>s.m);return m.includes('Dagger × 2 çantama girdi.')&&m.filter(x=>x.includes('savaş başladı')).length===1&&m.some(x=>x.includes('Savaş bitti'))})()`), await J(`DT.ownChar().defter.g[0].l.map(s=>s.m).join('|')`)); await J(`DT.siraAl(null,'')`);
  ok('oyunun yazdıkları da kilitli', !/Doğal 20|Yere düştüm|Dagger × 2 çanta/.test(await J(sonPaket)));
  await J(`DT.ownChar().gun=1;DT.ownChar().defter.g.length;DEFTER.oto(DT.ownChar().defter,2,'i-moon','İyice dinlendim. Yeni bir gün başlıyor.');DEFTER.ciz()`); await bas('.df-ayrac [data-n="2"]'); let cev = 0; while (cev++ < 30 && await J(`!!${df('.df-cev')}`)) await uyu(100); ok('ikinci güne geçilir', await J(`${df('.df h2')}.textContent.trim().startsWith('2. gün')&&!${df('.df-cev')}`), [cev, await J(df('.df h2') + '.textContent')]);
  await bas('[data-df=hepsi]'); ok('hepsini kilitle', !/DMSATIR|MASASATIR/.test(await J(sonPaket)));
  // Kilit DM'e beklemeden gider; bağlantı yoksa oyuncuya söylenir (2026-12-30 güvenlik incelemesi)
  await J(`DEFTER.hepsi(DT.ownChar().defter,'dm');DEFTER.ciz();G.length=0;0`); await bas('[data-df=hepsi]'); ok('kilit hemen gider', await J(`G.filter(m=>m.t==='sheet').length===1&&!JSON.stringify(G).includes('DMSATIR')`), await J(`JSON.stringify(G).slice(0,200)`));
  await J(`DEFTER.hepsi(DT.ownChar().defter,'dm');DEFTER.ciz();DT.net.conn.open=false;0`); await bas('[data-df=hepsi]'); ok('bağlantı yokken uyarır', await J(`document.querySelector('#toast').innerText.includes('henüz ulaşmadı')`)); await J(`DT.net.conn.open=true;0`);
  await bas('.df-ayrac [data-n="1"]'); await uyu(900); await tus('Escape'); ok('Esc kapatır', await J(`!DEFTER.acik()&&DT.mode==='table'`));
  ok('seviye geri alınınca notlar ve izin geri dönmez', await J(`(()=>{const c=DT.ownChar();c.notDm=true;DT.LV.geri={id:c.id,json:JSON.stringify(c),l:2};c.notDm=false;c.notes='YENINOT';DT.lvGeriAl();return !DT.ownChar().notDm&&DT.ownChar().notes==='YENINOT'})()`));
  await J(`DT.exportChar()`); ok('dışa aktarınca uyarır', await J(`document.querySelector('#toast').innerText.includes('kilitli defterin')`));
  ok('içe aktarılan defter kilitli', await J(`(async()=>{const c=JSON.parse(JSON.stringify(DT.ownChar()));c.notDm=true;c.defter.v='dm';c.defter.g[0].l.forEach(s=>s.g='dm');const e=DT.store.order.length;DT.importChar(new File([JSON.stringify({character:c})],'a.json'));await new Promise(r=>setTimeout(r,500));const y=DT.ownChar();return DT.store.order.length===e+1&&!y.notDm&&y.defter.v===''&&DEFTER.sayim(y.defter).dm===0&&DEFTER.sayim(y.defter).hepsi>3})()`));
  await J(`DT.flush()`); ok('kayıtta defter durur', await J(`Object.keys(localStorage).some(k=>localStorage[k].includes('GIZLIYENI'))`));
  }

  // ── Ekran boyları ──
  if (PARCA === 'boy') {
  await J(`{const c=DT.ownChar();c.name='Tibo';c.cls='Fighter';DT.setMode('table');const d=c.defter;["Kervansaray'a vardım. Masada Elif ve Kerem oturuyordu.",'Hancı bir iş verdi: eski sarnıçtan sesler geliyor.','Kerem bir şey saklıyor. Gözüm üstünde olsun.','Sarnıcın kapısı kuzeydeki kuyunun altında.'].forEach(m=>DEFTER.yaz(d,1,m));DEFTER.oto(d,1,'i-d20','Doğal 20! Longsword: 26.',{on:true});d.g[0].y='Kervansaray';d.g[0].z=14;d.g[0].k=1;for(let i=3;i<=12;i++)DEFTER.yaz(d,i,'Gün '+i);DEFTER.gorunur(d,d.g[0].l[2].id,'dm');DEFTER.gorunur(d,d.g[0].l[3].id,'masa');DT.ownChar().gun=11}`);
  for (const [w, h] of [[1280, 720], [1366, 768], [1600, 900], [1920, 1080], [2560, 1080], [1280, 560], [1024, 768], [768, 1024], [390, 844], [360, 640], [844, 390]]) {
    await boy(w, h); await uyu(500); await J(`if(KARAKTER.acik())KARAKTER.kapat();DT.ACTIONS.defter()`); for (let i = 0; i < 4 && !await J(`!!${df('.df-ayrac [data-n="1"]:not(.ok)')}`); i++) await bas('.df-ayrac button'); await bas('.df-ayrac [data-n="1"]:not(.ok)'); await uyu(900); await bas('li:nth-child(3) .df-kil'); await uyu(100);
    ok(`${w}x${h}: 5 satır, seçenekler açık`, await J(`document.querySelectorAll('#karakterKat ol>li').length===5&&!!${df('.df-sec')}&&document.querySelectorAll('.df-ayrac button').length===8`));
    const o = await J(`(()=>{const k=document.querySelector('#karakterKat .ke-pn'),r=e=>e.getBoundingClientRect(),d=[];
      const yazi=[...k.querySelectorAll('.df *')].filter(e=>e.offsetParent&&[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim()));const kucuk=yazi.filter(e=>parseFloat(getComputedStyle(e).fontSize)<12).length;
      const kap=[...k.querySelectorAll('.df button,.df input,.df textarea')].filter(e=>e.offsetParent);
      const ol=r(k.querySelector('ol')),kg=r(k.querySelector('.df-kagit'));
      kap.forEach(e=>{const q=r(e),ic=e.closest('ol');if(ic&&(q.bottom>ol.bottom+1||q.top<ol.top-1))return;const ad=e.className+'|'+(e.dataset.df||e.name)+'|'+e.textContent.trim().slice(0,14);if(q.left<-1||q.right>innerWidth+1||q.top<-1||q.bottom>innerHeight+1)d.push('taştı '+ad);
        const m=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);if(!m||!(e.contains(m)||m.contains(e)&&m.tagName==='LABEL'))d.push('örtülü '+ad+' <- '+(m&&m.className))});
      const f=r(k.querySelector('form[data-df=yaz]')),y=r(k.querySelector('.df-yazi'));if(f.bottom>y.bottom+2)d.push('form sayfadan taştı '+Math.round(f.bottom-y.bottom));if(ol.height<h_())d.push('liste dar '+Math.round(ol.height));function h_(){return 40}
      return{kucuk,d,ol:Math.round(ol.height),kg:Math.round(kg.width)+'x'+Math.round(kg.height),x:document.documentElement.scrollWidth>innerWidth}})()`);
    ok(`${w}x${h}`, o.d?.length === 0 && o.kucuk === 0 && !o.x, o); if ([1600, 390, 844].includes(w)) await foto(`oyuncu-${w}`);
  }
  await boy(1600, 900); await J(`KARAKTER.kapat();DT.setMode('sheet');DT.ACTIONS.tab(document.querySelector('[data-tab=notes]'))`); await uyu(300); ok('kâğıtta deftere geçiş', await J(`document.querySelector('.not-kilit [data-act=defter]').offsetParent!==null&&document.querySelector('#notGizli').hidden`));
  }

  // ── DM ──
  if (PARCA === 'dm') {
  const paket = ac => J(`(()=>{const c=DT.normalize({name:'Tibo',cls:'Fighter',hp:{cur:9,max:12,temp:0}});const[a,b,e]=['GIZLI','DMSATIR','MASASATIR'].map((m,i)=>{const s=DEFTER.yaz(c.defter,1,m);s.id='satir'+i;return s});if(${ac}){b.g='dm';e.g='masa'}c.defter=DEFTER.paylas(c.defter);return JSON.stringify({t:'sheet',char:c})})()`), acikPaket = await paket(true), kilitPaket = await paket(false);
  await J(`DT.store.net.role='dm';DT.store.net.code='ABCDEF';DT.net.status='open';window.G=[];window.K={};const kn=()=>({open:true,send:m=>G.push(m),close(){}});for(const[i,a]of[['p1','Tibo'],['p2','Elif']])DT.net.players.set(i,{pid:i,name:a,seat:'s'+i,char:null,online:true,face:'',faceSrc:'',conn:K[i]=kn()});DT.setMode('dm')`);
  await J(`DT.dmReceive('p1',K.p1,${acikPaket})`); await uyu(200);
  const kart = `document.querySelector('[data-act=defter-dm][data-pid=p1]')`;
  ok('DM kartında Defteri (2)', await J(`${kart}?.textContent==='Defteri (2)'`), await J(`document.querySelector('#party').innerText.slice(0,300)`));
  ok('ortak notlarda yalnızca masa satırı', await J(`DT.store.notlar.length===1&&DT.store.notlar[0].m==='MASASATIR'&&DT.store.notlar[0].ad==='Tibo'`), await J(`JSON.stringify(DT.store.notlar)`));
  ok('öbür oyuncuya yalnızca masa satırı gider', await J(`(()=>{const s=JSON.stringify(G);return s.includes('MASASATIR')&&!s.includes('DMSATIR')&&!s.includes('p1:')})()`));
  await J(`${kart}.click()`); await uyu(600); ok('DM okur, yazamaz', await J(`${df('ol')}.innerText.includes('DMSATIR')&&!${df('form')}&&!${df('.df-kil')}`)); await foto('dm');
  await J(`DT.dmReceive('p1',K.p1,${kilitPaket})`); await uyu(200); ok('kilitleyince açık ekrandan da gider', await J(`!${df('.df-yazi')}.innerText.includes('DMSATIR')&&${df('.df-yazi')}.innerText.includes('Açık satır kalmadı')`), await J(df('.df-yazi') + '.innerText'));
  ok('panodan ve karttan kalkar', await J(`DT.store.notlar.length===0&&!${kart}`)); await tus('Escape');
  await J(`DT.dmReceive('p1',K.p1,${acikPaket});DT.ACTIONS['not-sil']({dataset:{id:DT.store.notlar[0].id}});DT.dmReceive('p1',K.p1,${acikPaket})`); ok('DM panodan silerse geri gelmez', await J(`DT.store.notlar.length===0`));
  await J(`DT.ACTIONS.peek({dataset:{pid:'p1'}});DT.ACTIONS.tab(document.querySelector('[data-tab=notes]'))`); await uyu(300); ok('kâğıda bakınca notların gelmediği yazar', await J(`!document.querySelector('#notGizli').hidden&&document.querySelector('.not-kilit').hidden`));
  }
  ok('betik hatası yok', hata.length === 0, hata);
} catch (e) { kaldi++; console.log('KALDI  deneme durdu', e.stack); }
finally { edge.kill(); sunucu.kill(); await uyu(500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch { /* kilitli */ } fs.rmSync(kopya, { force: true }); }
console.log(`${PARCA}: ${gecti} geçti, ${kaldi} kaldı`); process.exit(kaldi ? 1 : 0);
