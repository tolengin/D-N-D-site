# Haritanin sitedeki denemesi (dm, oyuncu, kayit, telefon, savas), parcalar ayni anda: python araclar/agir.py tarayici araclar/test/harita_site_test.ps1
$isler = $(if ($args) { $args } else { 'dm', 'oyuncu', 'kayit', 'telefon', 'savas' }) | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\harita_site_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
