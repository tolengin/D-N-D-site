# 3D savaş sahnesinin denemesi (savas/sahne.js, savas-dene.html): görüş, yürüme, vuruş, düşme, mermiler
# Çalıştırma: & araclar\test\sahne_test.ps1   (kendi yerel sunucusunu açar ve kapatır; yalnızca bu bilgisayardan erişilir)
$env:TEMP = Join-Path $env:TEMP 'dnd-sahne'; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$sun = Start-Process python -ArgumentList '-m','http.server','8771','--bind','127.0.0.1' -WorkingDirectory $kok -WindowStyle Hidden -PassThru
try {
$kod = @'
(async()=>{const r=[],d=DENE.s.deneme,ok=(a,b)=>r.push((b?"ok ":"KALDI ")+a);window.HT=[];addEventListener("error",e=>HT.push(e.message));let t=100;d.saat(t);
const git=(s,ad=.05)=>{for(const e=t+s;t<e;){t+=ad;d.saat(t);d.kare()}};const k=id=>d.kisi.get(id),xz=id=>[k(id).g.position.x,k(id).g.position.z];
git(.6);ok("oyuncu yalniz gorduklerini alir",d.kisi.size===5);
const Y=YERLER.zindan,D=()=>({yer:Y,gorus:"kendi",kisi:Object.fromEntries(DENE.L0.map(x=>[x.id,x.k])),bilgi:Object.fromEntries(DENE.L0.map(x=>[x.id,{taraf:x.dusman?"dusman":"oyuncu",erisim:5}]))});
const g=HAKEM.ulas(D(),"s1",30),hd=[...g.keys()].filter(a=>g.get(a).bedel===4&&g.get(a).dur)[0],b0=xz("s1");DENE.bul("s1").k=hd;DENE.ver();git(.3,.02);const ara=xz("s1");git(3);const son=xz("s1"),he=HX.konum(hd);
ok("kayarak yurur",Math.hypot(ara[0]-b0[0],ara[1]-b0[1])>.1&&Math.hypot(ara[0]-he[0],ara[1]-he[1])>.5);ok("yerine varir",Math.hypot(son[0]-he[0],son[1]-he[1])<.02);
await DENE.dm(true);git(.6);ok("DM hepsini gorur",[...d.kisi.values()].filter(p=>p.goz===1).length===13);ok("herkes 3D",[...d.kisi.values()].every(p=>p.M.kisi!=="piyon"&&p.fig));const pn=DENE.bul("n6");pn.model="";await DENE.ver();ok("modeli olmayan resimli piyon",k("n6").M.kisi==="piyon"&&k("n1").M.kisi==="ork");
const n1=DENE.bul("n1"),bos=HX.komsu(DENE.bul("s1").k).find(a=>g.has(a)&&g.get(a).dur&&!DENE.L0.some(x=>x.k===a));n1.k=bos;DENE.ver();git(8,.1);
const y1=k("n1");DENE.s.oynat({ne:"vur",id:"s1",hedef:"n1"});git(.5,.02);ok("vuran hareket eder",!!k("s1").saldiri);git(1.2);ok("vurus biter",!k("s1").saldiri);
DENE.s.oynat({ne:"hasar",id:"",hedef:"n1"});n1.can-=4;DENE.ver();git(.1,.02);ok("hedef sarsilir",!!y1.darbe);ok("sayi cikar",[...document.querySelectorAll(".a3-sayi")].some(e=>e.textContent==="\u22124"&&!e.hidden));git(1.6);ok("sayi silinir",!document.querySelector(".a3-sayi"));
n1.can=0;DENE.ver();git(1.5);ok("olen devrilir",!!y1.olum&&y1.olum.son>.8);const g6=DENE.bul("n6");g6.can=0;DENE.ver();git(1.5);ok("piyon devrilir",!!k("n6").olum);
const f=y1.nokta[0],V=y1.fig.localToWorld(y1.g.position.clone().set(0,0,0)),v=V.clone();let en=9;y1.g.updateMatrixWorld(true);const m=y1.fig.children[0]&&y1.fig.children[0].isMesh?y1.fig.children[0]:y1.fig;y1.fig.traverse(o=>{if(o.isMesh)for(let i=0;i<o.geometry.attributes.position.count;i+=7){v.fromBufferAttribute(o.geometry.attributes.position,i);o.localToWorld(v);en=Math.min(en,v.y)}});ok("yerin altina girmez "+en.toFixed(3),en>-.06&&en<.2);
window.FOTO=()=>{d.kam(.2,13,.8);DENE.s.oynat({ne:"vur",id:"s2",hedef:"n2"});DENE.s.kamera("s1");git(1.2);d.kare()};
n1.can=5;DENE.ver();git(1);ok("iyilesen kalkar",!y1.olum&&Math.abs(y1.ic.position.y)<.001);n1.can=0;DENE.ver();git(1.5);
await DENE.dm(false);git(1);const gz=DENE.L0.find(x=>x.dusman&&!k(x.id));ok("gorunmeyen silinir",!!gz);gz.can=0;await DENE.dm(true);git(1);ok("olu gelince yerde",!!k(gz.id).olum&&k(gz.id).olum.t===-99);
{const s1=k("s1"),L1=DENE.bul("s1"),c1=L1.can,uc=()=>s1.isk.yer("uc",s1.g.position.clone());ok("fighter iskeletli",!!s1.isk);DENE.sira("s2");git(1);const e0=uc();let en=0;DENE.s.oynat({ne:"vur",id:"s1",hedef:""});for(let i=0;i<40;i++){git(.03);en=Math.max(en,uc().distanceTo(e0))}ok("kilicini savurur "+en.toFixed(2),en>.8);git(1);ok("vurus biter (iskeletli)",!s1.saldiri);
const boyu=()=>{const a=s1.isk.ag,q=s1.g.position.clone();let m=9,n=-9;s1.g.updateMatrixWorld(true);a.skeleton.update();for(let i=0;i<a.geometry.attributes.position.count;i+=5){a.getVertexPosition(i,q);a.localToWorld(q);m=Math.min(m,q.y);n=Math.max(n,q.y)}return[m,n]};const b1=boyu();ok("ayakta "+b1.map(x=>x.toFixed(2)),b1[0]>.02&&b1[1]>1.6);L1.can=0;DENE.ver();git(2.6);const b2=boyu();ok("yere serilir "+b2.map(x=>x.toFixed(2)),!!s1.olum&&s1.yatti&&b2[0]>-.06&&b2[1]<.9);L1.can=c1;DENE.ver();git(2.2);const b3=boyu();ok("yeniden kalkar",!s1.olum&&!s1.kalk&&b3[1]>1.6);DENE.sira("s1");git(1)}
const t0=performance.now();for(let i=0;i<200;i++){t+=.03;d.saat(t);DENE.s.deneme.kisi.size}ok("adlar 13",[...document.querySelectorAll(".a3-ad")].filter(e=>!e.hidden).length===13);
r.push("ucgen "+d.bilgi.render.triangles+" cizim "+d.bilgi.render.calls+" doku "+d.bilgi.memory.textures+" prog "+d.bilgi.programs.length);
FOTO();await DENE.ekip(1);await DENE.dm(true);{const e=DENE.s.deneme;t=900;const gt=(q,ad=.03)=>{for(const x=t+q;t<x;){t+=ad;e.saat(t);e.kare()}};gt(.5,.1);const el=(id,h)=>{DENE.s.oynat({ne:"vur",id,hedef:h});let en=0;for(let i=0;i<70;i++){gt(.03);en=Math.max(en,e.atilan().length)}return en};ok("mizrak ucar",el("s1","n1")===1);ok("balta ucar",el("s3","n4")===1);DENE.s.oynat({ne:"hasar",id:"",hedef:"n4"});gt(.2);ok("hasarda saplanir",e.sapli()===1);gt(4,.1);ok("sonra kaybolur",e.sapli()===0);ok("buyu isikla",(()=>{DENE.s.oynat({ne:"vur",id:"s2",hedef:"n1"});gt(1);return e.atilan().length===0&&e.mermi()&&e.mermi().tur==="isik"})());ok("sis disinda hata yok",HT.length===0)}
r.push("hata "+JSON.stringify(HT));return r.join("\n")})()
'@ -replace "`r?`n",''
$k2='(async()=>{const e=DENE.s.deneme.kisi.size;for(let i=0;i<3;i++){await DENE.kur()}const d=DENE.s.deneme;d.saat(500);d.kare();d.saat(501);d.kare();return "uc kez bastan kuruldu, kisi "+d.kisi.size+" etiket "+document.querySelectorAll(".a3-ad").length+" doku "+d.bilgi.memory.textures+" geometri "+d.bilgi.memory.geometries})()'
& "$kok\araclar\test\cdp.ps1" -port 9341 -root 'http://127.0.0.1:8771' -page 'savas-dene.html' -hash 'test' -w 1600 -h 900 -steps @("js:$kod",'shot:a3.png',"js:$k2")
} finally { Stop-Process -Id $sun.Id -Force -Confirm:$false }
