# Yürüme çizgisi, çok turlu yol ve hologram (savas-dene.html): oyuncu bakışı, 20 ft ve 65 ft uzağa imleç, geniş açı, ters açı, yakın.
# Çalıştırma: python araclar/agir.py tarayici araclar/test/cizgi_foto.ps1 sokak      Çıktı: araclar/test/cizgi-<ad>-1..5.png (GitHub'a gitmez)
param([string]$yer = 'sokak', [int]$w = 1600, [int]$h = 900)
$env:TEMP = Join-Path $env:TEMP 'dnd-yer'; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$sun = Start-Process python -ArgumentList 'araclar\test\sunucu.py','8773' -WorkingDirectory $kok -WindowStyle Hidden -PassThru
try {
$kur = '(async()=>{window.HT=[];addEventListener("error",e=>HT.push(e.message));window.t=100;const d=DENE.s.deneme;window.git=(s,a=.1)=>{for(const e=t+s;t<e;){t+=a;d.saat(t);d.kare()}};document.querySelector(".pn").hidden=true;document.querySelector(".pn").style.display="none";await DENE.dm(true);DENE.s.genel(true);git(1);window.ac=(y,u)=>{d.kam(y*Math.PI/4,u,.8);git(.3)};ac(-1,34);return "kuruldu"})()'
$oy = '(async()=>{await DENE.dm(false);DENE.s.genel(false);DENE.s.kamera("s1");d=DENE.s.deneme;window.fare=(k)=>{const [x,z]=HX.konum(k),v=d.goz.position.clone().set(x,0,z).project(d.goz),c=d.cizer.domElement,r=c.getBoundingClientRect();c.dispatchEvent(new PointerEvent("pointermove",{clientX:r.left+(v.x+1)/2*r.width,clientY:r.top+(1-v.y)/2*r.height,bubbles:true}));git(.5)};window.uzakta=(n)=>{const y=YERLER["' + $yer + '"],b=DENE.bul("s1").k,du=new Set([...y.duvarlar,...y.esyalar.filter(e=>e.gecilmez).map(e=>e.id),...DENE.L0.map(x=>x.k)]),l=y.zemin.filter(k=>!du.has(k)&&HX.uzak(b,k)===n);return l[Math.floor(l.length/2)]};d.kam(-Math.PI/4,17);git(1.2);return "oyuncu"})()'
$hata = 'JSON.stringify([HT,[...document.querySelectorAll(".a3-yol")].map(e=>e.innerText),d.bilgi.render.calls])'
& "$kok\araclar\test\cdp.ps1" -port 9343 -root 'http://127.0.0.1:8773' -page 'savas-dene.html' -hash "test&yer=$yer" -w $w -h $h -steps @("js:$kur", "js:$oy", 'js:fare(uzakta(4))', "js:$hata", "shot:cizgi-$yer-1.png", 'js:fare(uzakta(13))', "js:$hata", "shot:cizgi-$yer-2.png",
  'js:DENE.s.genel(true);d.kam(-Math.PI/4,26);git(.5)', "shot:cizgi-$yer-3.png", 'js:DENE.s.genel(false);DENE.s.kamera("s1");d.kam(Math.PI/4*3,17);git(1.2)', "shot:cizgi-$yer-4.png", 'js:d.kam(-Math.PI/4,9);git(1)', "shot:cizgi-$yer-5.png")
} finally { Stop-Process -Id $sun.Id -Force -Confirm:$false }
