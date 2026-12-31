# Pazarin sitedeki denemesi (dm, oyuncu, boylar), parcalar ayni anda: python araclar/agir.py tarayici araclar/test/pazar_site_test.ps1
$isler = $(if ($args) { $args } else { 'dm', 'oyuncu', 'boylar' }) | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\pazar_site_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
