# Bitki takımının fotoğrafı (bitki-bak.html). Çalıştırma: python araclar/agir.py tarayici araclar/test/bitki_foto.ps1      Çıktı: araclar/test/bitki-1..4.png (GitHub'a gitmez)
$env:TEMP = Join-Path $env:TEMP 'dnd-bitki'; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$sun = Start-Process python -ArgumentList 'araclar\test\sunucu.py','8774' -WorkingDirectory $kok -WindowStyle Hidden -PassThru
try { & "$kok\araclar\test\cdp.ps1" -port 9344 -root 'http://127.0.0.1:8774' -page 'bitki-bak.html' -w 1600 -h 760 -steps @(
  'js:(()=>{yuk=3.2;return goster("ulu-cinar mese-1 kayin karacam-1 ladin-1 hus-1 kuru",29,.45)})()', 'shot:bitki-1.png',
  'js:(()=>{yuk=.5;return goster("findik-1 bogurtlen ardic egrelti-1 ot-2 cicek-ak mantar dokuntu-1 kutuk devrik",17,.6)})()', 'shot:bitki-2.png',
  'js:(()=>{yuk=2.4;return goster("u-mese u-kayin u-ladin-1 u-ladin-2 u-cam fidan-1 fidan-2 karacam-2 mese-2 hus-2",32,.45)})()', 'shot:bitki-3.png',
  'js:(()=>{yuk=1.6;return goster("ulu-cinar",13,.35,3.9)})()', 'shot:bitki-4.png')
} finally { Stop-Process -Id $sun.Id -Force -Confirm:$false }
