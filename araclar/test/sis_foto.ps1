# Keşif sisi (savas-dene.html): başlangıçta, yürürken, geniş açı; keşfedilenin açık kaldığı ve karenin süresi de ölçülür.
# Çalıştırma: python araclar/agir.py tarayici araclar/test/sis_foto.ps1 orman      Çıktı: araclar/test/sis-<ad>-1..3.png (GitHub'a gitmez)
param([string]$yer = 'orman', [int]$w = 1600, [int]$h = 900)
$env:TEMP = Join-Path $env:TEMP 'dnd-yer'; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$sun = Start-Process python -ArgumentList 'araclar\test\sunucu.py','8773' -WorkingDirectory $kok -WindowStyle Hidden -PassThru
try {
$kur = '(async()=>{window.HT=[];const ce=console.error;console.error=(...a)=>{HT.push(a.join(" ").slice(0,600));ce(...a)};addEventListener("error",e=>HT.push(e.message));window.t=100;window.d=DENE.s.deneme;window.git=(s,a=.1)=>{for(const e=t+s;t<e;){t+=a;d.saat(t);d.kare()}};document.querySelector(".pn").style.display="none";DENE.s.kamera("s1");d.kam(-Math.PI/4,17);git(1.5);return "kesif "+d.kesfedilen().size+" gorulen "+d.gorulen().size})()'
# En uzak yere üç tur yürür: arkada kalan yer keşfedilmiş olarak kalmalı
$yuru = '(async()=>{const r=[],ilk=new Set(d.kesfedilen());for(let i=0;i<3;i++){const b=DENE.bul("s1"),D={yer:YERLER["' + $yer + '"],gorus:"kendi",kisi:Object.fromEntries(DENE.L0.map(x=>[x.id,x.k])),bilgi:Object.fromEntries(DENE.L0.map(x=>[x.id,{taraf:x.dusman?"dusman":"oyuncu",erisim:5}]))},u=HAKEM.ulas(D,"s1",30),h=HX.konum(DENE.bul("n1").k),l=[...u.keys()].filter(k=>u.get(k).dur).sort((p,q)=>{const a=HX.konum(p),c=HX.konum(q);return Math.hypot(a[0]-h[0],a[1]-h[1])-Math.hypot(c[0]-h[0],c[1]-h[1])});b.k=l[0];DENE.ver();git(5);r.push(d.kesfedilen().size+"/"+d.gorulen().size)}git(1.5);return "yuruyunce kesif/gorulen "+r.join(" ")+", eskiler duruyor "+[...ilk].every(k=>d.kesfedilen().has(k))+", zemin "+YERLER["' + $yer + '"].zemin.length})()'
$hiz = '(()=>{const g=d.cizer.getContext(),p=new Uint8Array(4),ol=()=>{const a=performance.now();for(let i=0;i<60;i++){t+=.02;d.saat(t);d.kare();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,p)}return ((performance.now()-a)/60).toFixed(1)};ol();return "kare "+ol()+" ms, hata "+JSON.stringify(HT)})()'
& "$kok\araclar\test\cdp.ps1" -port 9343 -root 'http://127.0.0.1:8773' -page 'savas-dene.html' -hash "test&yer=$yer" -w $w -h $h -steps @("js:$kur", "shot:sis-$yer-1.png", "js:$yuru", "shot:sis-$yer-2.png", "js:$hiz", 'js:DENE.s.genel(true);d.kam(-Math.PI/4,30);git(1)', "shot:sis-$yer-3.png", "js:$hiz",
  'js:(async()=>{await DENE.dm(true);git(1.5);return "DM kesif "+d.kesfedilen().size})()', "js:$hiz")
} finally { Stop-Process -Id $sun.Id -Force -Confirm:$false }
