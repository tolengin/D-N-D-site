# Ormanın ışık seçenekleri (kullanıcı seçsin diye): aynı bakıştan üç kare. Çalıştırma: python araclar/agir.py tarayici araclar/test/isik_foto.ps1      Çıktı: araclar/test/isik-1..3.png (GitHub'a gitmez)
$env:TEMP = Join-Path $env:TEMP 'dnd-isik'; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$sun = Start-Process python -ArgumentList 'araclar\test\sunucu.py','8775' -WorkingDirectory $kok -WindowStyle Hidden -PassThru
try {
$kur = '(async()=>{window.t=100;const d=DENE.s.deneme;window.git=(s,a=.1)=>{for(const e=t+s;t<e;){t+=a;d.saat(t);d.kare()}};document.querySelector(".pn").style.display="none";await DENE.dm(true);DENE.s.genel(true);d.kam(-Math.PI/4,24,.62);git(1);window.isik=o=>{d.gorunum({...savasSahne.GORUNUM.orman,...o});git(.3)};return "kuruldu"})()'
& "$kok\araclar\test\cdp.ps1" -port 9345 -root 'http://127.0.0.1:8775' -page 'savas-dene.html' -hash 'test&yer=orman' -w 1600 -h 900 -steps @("js:$kur", 'shot:isik-1.png',
  "js:isik({fon:'#bccac8',gok:['#dcebf2',1.55],alt:'#6a7258',ay:['#fff3df',1.5],ufuk:5.5,poz:1.06})", 'shot:isik-2.png',
  "js:isik({fon:'#b7977a',gok:['#aebbdc',0.8],alt:'#6b4f2c',ay:['#ffb566',3.5],ufuk:7.5,poz:1.08})", 'shot:isik-3.png')
} finally { Stop-Process -Id $sun.Id -Force -Confirm:$false }
