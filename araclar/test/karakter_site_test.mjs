// Karakter ekranının sitedeki denemesi (görünmez Edge): 3D karakter, eller, çanta, haklar, sekmeler, ekran boyları. İki parça ayrı çalışır: is, boy.
//   python araclar/agir.py tarayici araclar/test/karakter_site_test.ps1     (fotoğraflar KAR_FOTO klasörüne, verilmezse çekilmez)
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath, pathToFileURL } from 'node:url';
const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), PARCA = process.argv[2] || 'is', NO = ['is', 'boy'].indexOf(PARCA), PORT = 9391 + NO, SUN = 8806 + NO, FOTO = process.env.KAR_FOTO, uyu = ms => new Promise(r => setTimeout(r, ms));
// Sitenin geçici kopyası: içerideki işlevlere DT ile ulaşılır (test-*.html GitHub'a gitmez)
const kopya = path.join(KOK, `araclar/test/test-karakter-${PARCA}.html`); let src = fs.readFileSync(path.join(KOK, 'index.html'), 'utf8').replace('<head>', '<head>\n<base href="../../">');
const son = src.lastIndexOf('})();');
src = src.slice(0, son) + `window.DT={tav,esyaKoy,karVeri,ZI,tv,switchChar,addChar,blankChar,store,net,ACTIONS,setMode,ownChar,pushSheet,save,dmReceive,playerReceive,importChar,exportChar,showRoll,rollD20,siraAl,defterVaris,normalize,NOT,notCiz,LV,lvUygula,lvGeriAl,lvAc,esyaAl,flush,renderParty,get mode(){return mode}};
document.querySelector('#acilis').hidden=true;MENU.girdi=true;if(MENU.p){MENU.p.kapat();document.querySelector('#menu').hidden=true}SES.menu=false;iceride(true);store.welcomed=true;` + src.slice(son);
fs.writeFileSync(kopya, src);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'dnd-karakter-')), sunucu = spawn('python', [path.join(KOK, 'araclar/test/sunucu.py'), String(SUN)], { stdio: 'ignore' });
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
  const git = async () => { await C('Page.navigate', { url: 'about:blank' }); await C('Page.navigate', { url: `http://127.0.0.1:${SUN}/araclar/test/test-karakter-${PARCA}.html` }); for (let i = 0; i < 150; i++) { if (await J('!!window.DT').catch(() => 0) === true) break; await uyu(100); } await uyu(400); };
  const oyuncu = `DT.store.net.role='player';window.G=[];DT.net.conn={open:true,send:m=>G.push(typeof m==='string'?JSON.parse(m):m),close(){}};DT.net.status='open';DT.net.mySeat='sben01';DT.net.dmName='Usta';DT.net.roster=[{id:'sben01',name:'Ben',char:'Tibo',on:true},{id:'sel001',name:'Elif',char:'Elif',on:true},{id:'ske001',name:'Kerem',char:'Kerem',on:true}];0`;
  const sonPaket = `(DT.pushSheet(),JSON.stringify(G.filter(m=>m.t==='sheet').pop()))`;
  const df = q => `document.querySelector('#karakterKat ${q}')`, bas = q => J(`(()=>{const e=${df(q)};if(!e)return 'yok';e.click();return true})()`);
  await C('Runtime.enable'); await C('Page.enable'); await boy(1600, 900); await git();

  const kahraman = (cls, look = '') => `(()=>{const c=DT.addChar(DT.normalize({name:'Doruk',species:'Human',cls:'${cls}',look:'${look}',level:3,hp:{cur:17,max:28,temp:4},abilities:{str:16,dex:14,con:14,int:10,wis:12,cha:8},coins:{cp:0,sp:8,ep:0,gp:12,pp:0},secim:{'Weapon Mastery@1':['Longsword','Dagger','Greatsword']}}));DT.switchChar(c.id);for(const k of ['Longsword','Chain Mail','Shield','Dagger','Dagger','Greatsword','Handaxe','Torch','Rope','Cloak of Protection'])DT.esyaKoy(c,k,1);c.attacks[0].el='sag';c.items.find(i=>i.k==='Cloak of Protection').eq=true;DT.save();return c.items.length})()`;
  const bekle3 = async () => { for (let i = 0; i < 150; i++) { const d = await J('KARAKTER.durum()'); if (['canli', 'hazir', 'bozuk'].includes(d) && await J(`${df('.ke-yok')}.hidden`)) return d; await uyu(100); } return 'gelmedi'; };
  const veri = q => J(`JSON.stringify(DT.karVeri().${q})`).then(x => { try { return JSON.parse(x); } catch { return x; } });
  const tikla = async q => { const r = await J(`(()=>{const e=${df(q)};if(!e)return null;const b=e.getBoundingClientRect();return[b.left+b.width/2,b.top+b.height/2]})()`); if (!Array.isArray(r)) return 'yok'; for (const type of ['mousePressed', 'mouseReleased']) await C('Input.dispatchMouseEvent', { type, x: r[0], y: r[1], button: 'left', clickCount: 1 }); await uyu(120); return true; };
  // Tuvalin ortasında karakter gerçekten çizildi mi: saydam olmayan noktaların payı
  const cizildi = () => J(`(async()=>{const g=KARAKTER.uc3();if(!g)return -1;return await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>{const t=${df('.ke-tuval')},k=document.createElement('canvas');k.width=120;k.height=Math.round(120*t.height/t.width);const x=k.getContext('2d');g.boyut();g.ciz&&g.ciz();x.drawImage(t,0,0,k.width,k.height);const d=x.getImageData(0,0,k.width,k.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>200)n++;r(n/(d.length/4))})))})()`);
  await J(oyuncu);
  if (PARCA === 'is') {
    ok('eşyalar kuruldu', await J(kahraman('Fighter')) >= 9); await J(`DT.setMode('table')`); await uyu(1200);
    ok('masada Karakterim düğmesi', await J(`!!document.querySelector('#tvMe [data-act=karakter]')`));
    await tus('c', 'KeyC'); ok('C çantayı açar', await J(`KARAKTER.acik()&&KARAKTER.sekme()==='canta'`)); ok('3D karakter geldi, elleri canlı', await bekle3() === 'canli', await J('KARAKTER.durum()'));
    await uyu(500); await foto('canta'); ok('karakter çizildi', await cizildi() > 0.02, await cizildi());
    let v = await veri('model'); ok('sağda kılıç, solda kalkan', v.tut?.sag === 'kilic' && v.tut?.sol === 'kalkan_yuvarlak' && v.tut?.durus === 'tekel', v);
    ok('çizgiler elden yuvaya', await J(`[...document.querySelectorAll('.ke-cizgi g')].filter(g=>g.style.display!=='none').length===3`));
    ok('AC 18', await J(`${df('.ke-ac b')}.textContent==='18'`), await J(`${df('.ke-ac')}.getAttribute('aria-label')`));
    ok('pelerin yuvasında', await J(`${df('.ke-yv[data-yer=pelerin]')}?.innerText.includes('Cloak of Protection')`));
    // Kılıcı iki elle tut, büyük kılıcı al, iki hançer
    await tikla('.ke-yv[data-yer=sag]'); ok('yuvaya basınca eşya seçilir', await J(`${df('.ke-dt h2')}.innerText.startsWith('Longsword')`)); ok('hasar yazar', await J(`${df('.ke-dt .kr')}.innerText==='Vuruş +5, hasar 1d8+3 kesici.'`), await J(df('.ke-dt .kr') + '.innerText'));
    await J(`DT.ownChar().items.find(i=>i.k==='Shield').eq=false;0`); await tikla('.ke-dg [data-k=iki]'); await uyu(400); v = await veri('model.tut'); ok('iki elle tutar', v.durus === 'iki' && v.sag === 'kilic', v); ok('zarı büyür', await J(`${df('.ke-dt .kr')}.innerText.includes('1d10+3')`)); ok('sol el dolu', await J(`${df('.ke-yuva.sag')}.innerText.includes('iki elle')`));
    const sec = async ad => { await J(`[...document.querySelectorAll('.ke-ls button')].find(b=>b.innerText.startsWith('${ad}'))?.click()`); await uyu(80); };
    await sec('Dagger'); await tikla('.ke-dg [data-k=ikisi]'); await uyu(700); v = await veri('model.tut'); ok('iki elinde hançer', v.durus === 'hancer' && v.sag === 'hancer' && v.sol === 'hancer', v); await foto('hancer');
    await sec('Greatsword'); await tikla('.ke-dg [data-k=iki]'); await uyu(900); await foto('buyukkilic'); await tikla('.ke-dg [data-k=""]'); v = await veri('model.tut'); ok('bırakınca elleri boş', v.durus === 'silahsiz', v);
    await sec('Shield'); ok('kalkan AC söyler', await J(`${df('.ke-dt .kr')}.innerText.includes('toplam AC 18')`), await J(df('.ke-dt .kr') + '.innerText')); await tikla('.ke-dg [data-ke=giy]'); ok('kalkan takılır', await J(`DT.ownChar().ac===18&&${df('.ke-ac b')}.textContent==='18'`));
    await sec('Chain Mail'); await tikla('.ke-dg [data-ke=giy]'); ok('zırh çıkar: 10 + DEX 2 + kalkan 2', await J(`DT.ownChar().ac===14`), await J('DT.ownChar().ac')); await tikla('.ke-dg [data-ke=giy]'); ok('yeniden giyer', await J(`DT.ownChar().ac===18`));
    await sec('Torch'); await tikla('.ke-adet [data-d="1"]'); await uyu(80); ok('adet artar', await J(`DT.ownChar().items.find(i=>i.k==='Torch').qty===2&&${df('.ke-adet b')}.textContent==='2'`)); ok('odak düğmede kalır', await J(`document.activeElement.dataset.d==='1'`));
    await J(`${df('.ke-ara')}.focus()`); await yaz('hançer'); await uyu(100); ok('Türkçe arama', await J(`document.querySelectorAll('.ke-ls button').length===2`), await J(`${df('.ke-ls')}.innerText`)); ok('yazarken C kapatmaz', await J(`KARAKTER.acik()`)); await tus('Escape'); ok('Esc önce aramayı siler', await J(`KARAKTER.acik()&&${df('.ke-ara')}.value===''`));
    ok('eşya adı kaçışlı', await J(`(async()=>{DT.ownChar().items.push({qty:1,name:'<img src=x onerror=window.KOTU=1>',wt:0});KARAKTER.ciz();await new Promise(r=>setTimeout(r,150));return !window.KOTU&&${df('.ke-ls')}.innerText.includes('<img')})()`));
    // Haklar
    await tikla('#keS-hak'); await uyu(200); await foto('hak'); ok('mumlar: Second Wind 2, Action Surge 1', await J(`document.querySelectorAll('.ke-hak .ke-mum button:not(.bit)').length===3`));
    await tikla('.ke-hk [data-act=hak-kullan][data-k=soluk]'); await uyu(300); ok('kullanınca söner, can dolar', await J(`DT.ownChar().hak.soluk===1&&DT.ownChar().hp.cur>17&&document.querySelectorAll('.ke-hak .ke-mum button.bit').length===1`), await J(`JSON.stringify([DT.ownChar().hak,DT.ownChar().hp])`)); ok('Masada satırına düşer', await J(`${df('.ke-son')}.innerText.includes('Second Wind')`), await J(df('.ke-son') + '.innerText')); await foto('hak-kullan');
    await J(`${df('.ke-mum button.bit')}.click()`); await uyu(100); ok('sönmüş muma basınca geri gelir', await J(`!DT.ownChar().hak.soluk`)); ok('silah ustalığı yazar', await J(`${df('.ke-us')}.innerText.includes('Longsword')`));
    ok('bildirim yuvaların üstüne binmez', await J(`(()=>{const t=document.querySelector('.toast.show');if(!t)return 'bildirim yok';const a=t.getBoundingClientRect();return[...document.querySelectorAll('#karakterKat .ke-yv,#karakterKat .ke-sk button')].every(e=>{const b=e.getBoundingClientRect();return a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top})})()`));
    await tikla('.ke-alti [data-k=str]'); await uyu(200); ok('yetenek zarı hemen yazılır', await J(`!DT.tv.busy&&/Sen/.test(${df('.ke-son')}.innerText)`)); 
    ok('han arkada durur', await J(`(async()=>{const a=DT.tav.last;await new Promise(r=>setTimeout(r,500));return DT.tav.last===a})()`));
    // Defter ve sekmeler
    await J(`${df('#keS-hak')}.focus()`); await tus('ArrowRight'); await uyu(500); ok('sağ okla Defter', await J(`KARAKTER.sekme()==='defter'&&DEFTER.acik()&&document.activeElement.id==='keS-defter'`)); await foto('defter');
    ok('defter karakterin yanında', await J(`(()=>{const a=${df('.ke-yuva.sag')}.getBoundingClientRect(),b=${df('.df-kagit')}.getBoundingClientRect();return a.right<=b.left+b.width*.16})()`));
    await tus('c', 'KeyC'); ok('C çantaya döner', await J(`KARAKTER.sekme()==='canta'&&!DEFTER.acik()`)); await tus('c', 'KeyC'); ok('C kapatır', await J(`!KARAKTER.acik()&&document.querySelector('#karakterKat').hidden`));
    ok('han yeniden çizilir', await J(`(async()=>{const a=DT.tav.last;for(let i=0;i<30;i++){await new Promise(r=>setTimeout(r,100));if(DT.tav.last!==a)return true}return DT.tav.state})()`));
    await tus('j', 'KeyJ'); await uyu(300); await tus('Escape'); ok('J açar, Esc kapatır', await J(`!KARAKTER.acik()&&DT.mode==='table'`)); await uyu(700); await foto('masa');
    await J(`DT.ACTIONS.karakter()`); await uyu(200); await tikla('[data-ke=kagit]'); await uyu(300); ok('Kâğıdım tam kâğıdı açar', await J(`!KARAKTER.acik()&&DT.mode==='sheet'`)); await J(`DT.setMode('table')`);
    // Öbür sınıflar
    for (const [c, l, d] of [['Wizard', '', 'canli'], ['Paladin', 'f', 'canli'], ['Monk', 'f', 'canli'], ['Warlock', '', 'canli'], ['Rogue', '', 'hazir'], ['Cleric', '', 'hazir']]) { await J(kahraman(c, l)); await J(`DT.ACTIONS.karakter()`); await uyu(300); const g = await bekle3(); await uyu(400); ok(`${c} ${l}: ${d}`, g === d, g); ok(`${c} çizildi`, await cizildi() > 0.02); await foto('sinif-' + c); await J(`KARAKTER.kapat()`); }
    await J(kahraman('Artificer')); await J(`DT.ACTIONS.karakter()`); await uyu(400); ok('bilinmeyen sınıf: yazıyla söyler', await J(`!${df('.ke-yok')}.hidden&&${df('.ke-yok')}.textContent.length>10&&${df('.ke-ls')}.children.length>5`)); await J(`KARAKTER.kapat()`);
    await J(`DT.store.net.role='dm';DT.ACTIONS.karakter()`); ok('DM\'de açılmaz', await J(`!KARAKTER.acik()`));
    await C('Page.navigate', { url: pathToFileURL(kopya).href }); for (let i = 0; i < 150 && await J('!!window.DT') !== true; i++) await uyu(100); await uyu(500);   // site dosyadan (çift tıklayarak) açılınca
    await J(kahraman('Fighter')); await J(`DT.ACTIONS.karakter()`); const dg = await bekle3(); ok('dosyadan açılınca da 3D', dg === 'canli' && await J('location.protocol') === 'file:', dg);
  }
  if (PARCA === 'boy') {
    await J(kahraman('Fighter')); await J(`DT.ownChar().slots[0]={t:4,u:1};DT.ownChar().slots[1]={t:2,u:0};DT.setMode('table');DT.tv.recent.push({who:'Elif',label:'Arcana',total:'17',ts:1,flag:'',seat:''},{who:'Kerem',label:'Stealth (gizlenme)',total:'21',ts:2,flag:'',seat:''},{mine:true,who:'Ben',label:'Athletics',total:'14',ts:3,flag:'',seat:''})`);
    for (const [w, h] of [[1200, 700], [1280, 720], [1280, 560], [1366, 768], [1600, 900], [1920, 1080], [2560, 1080], [2560, 1440], [1024, 768], [768, 1024], [390, 844], [360, 640], [844, 390]]) {
      await boy(w, h); await uyu(400); await J(`if(KARAKTER.acik())KARAKTER.kapat();DT.ACTIONS.karakter()`); await bekle3(); await uyu(300);
      for (const s of ['ben', 'canta', 'hak', 'defter']) {
        if (!await J(`!!${df('#keS-' + s)}`)) continue; await J(`KARAKTER.sekmeAc('${s}')`); await uyu(250);
        const o = await J(`(()=>{const k=${df('.ke')},r=e=>e.getBoundingClientRect(),d=[],gor=e=>e.offsetParent&&getComputedStyle(e).visibility!=='hidden';
          const yazi=[...k.querySelectorAll('*')].filter(e=>gor(e)&&[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())),kucuk=yazi.filter(e=>parseFloat(getComputedStyle(e).fontSize)<12).map(e=>e.className+e.tagName);
          const kay=e=>e.closest('.ke-ls,.ke-hk,.ke-dt,ol'),ad=e=>(e.className||e.tagName)+'|'+e.textContent.trim().slice(0,16);
          for(const e of yazi.concat([...k.querySelectorAll('button,input')].filter(gor))){const q=r(e),p=kay(e);if(p&&p!==e){const z=r(p);if(q.bottom>z.bottom+1||q.top<z.top-1)continue}if(q.left<-1||q.right>innerWidth+1||q.top<-1||q.bottom>innerHeight+1)d.push('taştı '+ad(e));
            if(e.tagName==='BUTTON'){const m=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);if(!m||!e.contains(m))d.push('örtülü '+ad(e)+' <- '+(m&&(m.className.baseVal??m.className)))}}
          const kut=['.ke-kim','.ke-yuva.sol','.ke-yuva.sag','.ke-alti','.ke-son','.ke-pn'].map(s=>k.querySelector(s)).filter(e=>gor(e)&&e.textContent.trim()).map(e=>[e.className,e.className==='ke-pn'&&k.classList.contains('s-ben')?r(e.querySelector('.ke-sk')):r(e)]);
          for(let i=0;i<kut.length;i++)for(let j=i+1;j<kut.length;j++){const[a,p]=kut[i],[b,q]=kut[j],x=Math.min(p.right,q.right)-Math.max(p.left,q.left),y=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(x>2&&y>2)d.push(a+' x '+b+' '+Math.round(x)+','+Math.round(y))}
          const ls=k.querySelector('.ke-ls');if(gor(ls)&&r(ls).height<60)d.push('liste dar '+Math.round(r(ls).height));const hk=k.querySelector('.ke-hk');if(gor(hk)&&hk.scrollWidth>hk.clientWidth+1)d.push('haklar yana taşıyor');
          return{d:[...new Set(d)].slice(0,8),kucuk:[...new Set(kucuk)]}})()`);
        ok(`${w}x${h} ${s}`, o.d?.length === 0 && o.kucuk.length === 0, o); if (FOTO && ([1280, 1024, 390, 844, 2560].includes(w) || s === 'canta' && w === 1920)) await foto(`boy-${w}x${h}-${s}`);
      }
    }
  }
  ok('betik hatası yok', hata.length === 0, hata);
} catch (e) { kaldi++; console.log('KALDI  deneme durdu', e.stack); }
finally { edge.kill(); sunucu.kill(); await uyu(500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch { /* kilitli */ } fs.rmSync(kopya, { force: true }); }
console.log(`${PARCA}: ${gecti} geçti, ${kaldi} kaldı`); process.exit(kaldi ? 1 : 0);
