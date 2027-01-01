# Bir savaş yerinin fotoğrafları ve hızı (savas-dene.html): dört açıdan genel, bir oyuncu bakışı, bir yakın çekim, bir de askersiz kart resmi. Tek tarayıcı açılışı.
# Çalıştırma: python araclar/agir.py tarayici araclar/test/yer_foto.ps1 sokak      Çıktı: araclar/test/yer-<ad>-*.png (GitHub'a gitmez)
param([string]$yer = 'sokak', [int]$w = 1600, [int]$h = 900)
$env:TEMP = Join-Path $env:TEMP 'dnd-yer'; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$sun = Start-Process python -ArgumentList 'araclar\test\sunucu.py','8773' -WorkingDirectory $kok -WindowStyle Hidden -PassThru
try {
$kur = '(async()=>{window.HT=[];addEventListener("error",e=>HT.push(e.message));window.t=100;const d=DENE.s.deneme;window.git=(s,a=.1)=>{for(const e=t+s;t<e;){t+=a;d.saat(t);d.kare()}};document.querySelector(".pn").hidden=true;document.querySelector(".pn").style.display="none";await DENE.dm(true);DENE.s.genel(true);git(1);window.ac=(y,u)=>{d.kam(y*Math.PI/4,u,.8);git(.3)};ac(-1,34);return "kuruldu"})()'
$hiz = '(()=>{const d=DENE.s.deneme,g=d.cizer.getContext(),p=new Uint8Array(4);const a=performance.now();for(let i=0;i<60;i++){t+=.02;d.saat(t);d.kare();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,p)}const s=(performance.now()-a)/60;return "kare "+s.toFixed(1)+" ms, ucgen "+d.bilgi.render.triangles+", cizim "+d.bilgi.render.calls+", doku "+d.bilgi.memory.textures+", hata "+JSON.stringify(HT)})()'
$oyuncu = '(async()=>{await DENE.dm(false);DENE.s.genel(false);DENE.s.kamera("s1");ac(-1,20);git(1);return "oyuncu"})()'
# Hazırlık panelindeki kartın resmi: askersiz, yakından. Beğenilince 400x225 küçültülüp masa/savas/yer-<ad>.webp olur
$bakis = @{ sokak = '-2,1.5,15,-1'; magara = '4.5,-1,15,-1'; orman = '5,-3,21,-1'; zindan = '0,0,13,-1' }[$yer]
$kart = "(async()=>{await DENE.dm(true);const d=DENE.s.deneme;DENE.s.genel(true);ac(-1,15);git(1);d.kisi.forEach(p=>{p.g.visible=false});const [x,z,u,y]=[$bakis],K=d.goz,a=y*Math.PI/4;K.position.set(x+Math.sin(a)*Math.cos(.8)*u,Math.sin(.8)*u,z+Math.cos(a)*Math.cos(.8)*u);K.lookAt(x,0,z);K.updateMatrixWorld();d.cizer.toneMappingExposure*='$yer'==='magara'?2:1;d.cizer.render(d.sahne,K);const i=new Image();i.src=d.cizer.domElement.toDataURL();i.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:99999';await i.decode();document.body.append(i);return 'kart'})()"
& "$kok\araclar\test\cdp.ps1" -port 9343 -root 'http://127.0.0.1:8773' -page 'savas-dene.html' -hash "test&yer=$yer" -w $w -h $h -steps @("js:$kur", "shot:yer-$yer-1.png", 'js:ac(1,34)', "shot:yer-$yer-2.png", 'js:ac(3,34)', "shot:yer-$yer-3.png", "js:$hiz", 'js:(()=>{DENE.s.genel(false);DENE.s.kamera("n4");ac(-1,13);git(1)})()', "shot:yer-$yer-4.png", "js:$oyuncu", "shot:yer-$yer-5.png", "js:$kart", "shot:yer-$yer-kart.png")
} finally { Stop-Process -Id $sun.Id -Force -Confirm:$false }
