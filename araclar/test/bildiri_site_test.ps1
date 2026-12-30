# Uc parca ayni anda (her biri kendi sunucusu ve tarayicisiyla). Tek parca: bildiri_site_test.ps1 is
$isler = $(if ($args) { $args } else { 'is', 'boy', 'boy2' }) | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\bildiri_site_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
