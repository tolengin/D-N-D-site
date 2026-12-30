# Karakter ekraninin sitedeki denemesi: dort parca ayni anda (davranis, eller, ekran boylari, Kagidim). Tek parca: karakter_site_test.ps1 el
$isler = $(if ($args) { $args } else { 'is', 'el', 'boy', 'kagit' }) | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\karakter_site_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
