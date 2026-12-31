# DM cubugunun denemesi, alti parca (han, savas, boy, yeni, oyuncu, ayar; ikisi ucu ayni anda) ayni anda: python araclar/agir.py tarayici araclar/test/dm_cubuk_test.ps1
$isler = $(if ($args) { $args } else { 'han', 'savas', 'boy' }) | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\dm_cubuk_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
