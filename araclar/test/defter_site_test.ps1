# Üç parça ayný anda (her biri kendi sunucusu ve tarayýcýsýyla, yaklaþýk yarým dakika)
$isler = 'oyuncu', 'boy', 'dm' | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\defter_site_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
