# Ellerin silahlari kavrayisinin fotografi (tutus_foto.html): python araclar/agir.py tarayici araclar/test/tutus_foto.ps1
# Kendi yerel sunucusunu acar ve kapatir. Cikti: araclar/test/tutus-0.png, tutus-1.png (GitHub'a gitmez)
$env:TEMP = Join-Path $env:TEMP 'dnd-tutus'; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
$kok = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$sun = Start-Process python -ArgumentList 'araclar\test\sunucu.py','8779' -WorkingDirectory $kok -WindowStyle Hidden -PassThru
try { foreach ($n in $(if ($args) { $args } else { 0, 1 })) { & "$PSScriptRoot\cdp.ps1" -port 9349 -root 'http://127.0.0.1:8779' -page 'tutus_foto.html' -hash "$n" -w 1920 -h 1440 -steps @("shot:tutus-$n.png") } }
finally { Stop-Process -Id $sun.Id -Force -Confirm:$false }
