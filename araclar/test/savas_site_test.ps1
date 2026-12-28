# 3D savaş alanının sitedeki denemesi (index.html BÖLÜM 10k): DM ve oyuncu gözünden
# Çalıştırma: & araclar\test\savas_site_test.ps1   (kendi yerel sunucusunu açar ve kapatır; yalnızca bu bilgisayardan erişilir)
$env:TEMP = Join-Path $env:TEMP 'dnd-savas'; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$sun = Start-Process python -ArgumentList '-m','http.server','8772','--bind','127.0.0.1' -WorkingDirectory $kok -WindowStyle Hidden -PassThru
try {
$dm = @'
(async()=>{const r=[],ok=(a,b)=>r.push((b?"ok ":"KALDI ")+a),bek=async f=>{for(let i=0;i<350&&!f();i++)await new Promise(q=>setTimeout(q,100));return !!f()};
const T=TT;T.npcler().length=0;[["n11aa","Ork","ork"],["n22bb","Goblin","goblin"],["n33cc","Kurt","kurt"]].forEach(([id,ad,img])=>T.npcler().push({id,ad,img,can:15,max:15,ac:13,ini:1,gor:true,canGor:true,silah:"Greataxe",vur:5,hasar:"1d12+3",kz:{}}));
T.savasBaslat();ok("adressiz acilista kartli ekran",!T.store.alan&&T.A3.hal===""&&!!document.querySelector("#svKisiler .sv-kisi"));
ok("alan acildi",T.alanAc("zindan"));ok("sahne geldi",await bek(()=>T.A3.hal==="acik"||T.A3.hal==="bozuk")&&T.A3.hal==="acik");if(!T.A3.s)return r.join("\n")+document.getElementById("testlog").textContent;await bek(()=>document.querySelector(".a3-perde.git"));
const d=T.A3.s.deneme;let t=50;const git=(s,ad=.1)=>{for(const e=t+s;t<e;){t+=ad;d.saat(t);d.kare()}};d.saat(t);git(1);
ok("herkes sahnede "+d.kisi.size,d.kisi.size===Object.keys(T.store.alan.kisi).length&&d.kisi.size===7);ok("fighter ve ork 3D",d.kisi.get("sabcd0").M.kisi==="savasci"&&d.kisi.get("n11aa").M.kisi==="ork");
T.store.sira.liste.forEach((e,i)=>{e.ini=20-i});T.siraIleri();ok("sira acildi",!!T.store.alan.tur);const id=T.store.alan.tur.id,p=[...T.net.players.values()].find(x=>x.seat===id);
if(p){const D={yer:YERLER.zindan,gorus:"kendi",kisi:T.store.alan.kisi,bilgi:T.alanBilgi()},g=HAKEM.ulas(D,id,30),h=[...g.keys()].find(k=>g.get(k).bedel===2&&g.get(k).dur);T.yuruAl(p,{hedef:h,n:1});ok("yurume DM sahnesine gecti",d.kisi.get(id).k===h&&T.store.alan.kisi[id]===h);git(3)}else r.push("KALDI (sira oyuncuda degil)");
T.olayYay("vur","sabcd0","n11aa");git(.4,.05);ok("vur olayi oynar",!!d.kisi.get("sabcd0").saldiri);git(2);
T.hasarUygula("n11aa",99,"Deneme",true);await new Promise(q=>setTimeout(q,200));git(.3,.05);ok("DM hasari islendi",T.npcler()[0].can===0);await new Promise(q=>setTimeout(q,300));T.svRender();git(2);ok("ork devrildi",!!d.kisi.get("n11aa").olum);
const k=T.svKaynak({seat:"sabcd1"});ok("zar askerden cikar",Array.isArray(k)&&k.every(Number.isFinite));
const cv=document.querySelector("#a3 canvas"),b=cv.getBoundingClientRect();ok("tuvale basilabiliyor",document.elementFromPoint(b.left+b.width*.5,b.top+b.height*.6)===cv);
r.push("tuval "+cv.clientWidth+"x"+cv.clientHeight);return r.join("\n")})()
'@ -replace "`r?`n",''
$oy = @'
(async()=>{const r=[],ok=(a,b)=>r.push((b?"ok ":"KALDI ")+a),T=TT,bekle=ms=>new Promise(q=>setTimeout(q,ms)),bek=async f=>{for(let i=0;i<350&&!f();i++)await bekle(100);return !!f()};
const P=T.net.players.get("p0"),pk=JSON.parse(JSON.stringify(T.siraIcin(P))),ros=T.net.roster;T.savasBitir();await bekle(900);
ok("bitince sahne kapanir",!T.A3.s&&T.A3.hal===""&&document.querySelector("#a3").hidden&&!document.querySelector("#a3 canvas"));
T.savasBaslat();T.alanAc("zindan");T.A3.hal="bozuk";T.svRender();ok("bozulunca kartlar gelir",!!document.querySelector("#svKisiler .sv-kisi"));T.savasBitir();await bekle(900);ok("sonraki savasta yeniden denenir",T.A3.hal==="");
T.store.net.role="player";T.net.alanN=0;const giden=[];T.net.conn={open:true,send:m=>giden.push(typeof m==="string"?JSON.parse(m):m)};T.net.status="open";
T.playerReceive(T.net.conn,{t:"welcome",dm:"Usta",roster:[...T.net.players.values()].map(x=>({id:x.seat,name:x.name,char:x.char.name,on:true,cls:x.char.cls,look:"m",hp:{cur:10,max:12},ac:12,lvl:1})),you:"sabcd0",npcs:pk.npcs,sira:pk.sira,savas:pk.savas,alan:pk.alan});
ok("oyuncuda alan var",!!T.net.alan);ok("oyuncuda sahne acilir",await bek(()=>T.A3.hal==="acik")&&await bek(()=>document.querySelector(".a3-perde.git")));
const d=T.A3.s.deneme;let t=90;const git=s=>{for(const e=t+s;t<e;){t+=.1;d.saat(t);d.kare()}};d.saat(t);git(1);
ok("oyuncu yalniz gorduklerini alir "+d.kisi.size,d.kisi.size===Object.keys(pk.alan.kisi).length);ok("karanlik var",d.gorulen().size<YERLER.zindan.zemin.length);ok("ben isaretli",[...d.kisi.values()].filter(p=>p.v.ben).map(p=>p.id).join()==="sabcd0");
r.push("sira "+(pk.alan.tur&&pk.alan.tur.id)+" mavi "+(T.A3.gezi?T.A3.gezi.size:0));
if(T.A3.gezi){const h=[...T.A3.gezi.keys()].find(k=>T.A3.gezi.get(k).bedel===1&&T.A3.gezi.get(k).dur);T.alanYuru(h);ok("yuru istegi gider",giden.some(m=>m.t==="yuru"&&m.hedef===h&&m.n>0))}else r.push("KALDI mavi yok");
return r.join("\n")})()
'@ -replace "`r?`n",''
& "$kok\araclar\test\cdp.ps1" -port 9342 -root 'http://127.0.0.1:8772' -page 'test.html' -hash 'n=5&nolog=1' -w 1600 -h 900 -steps @("js:$dm",'shot:a4.png',"js:$oy",'shot:a5.png')
} finally { Stop-Process -Id $sun.Id -Force -Confirm:$false }
