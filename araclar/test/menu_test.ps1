# Uc parca ayni anda (her biri kendi sunucusu ve tarayicisiyla). Tek parca: menu_test.ps1 boy1
$isler = $(if ($args) { $args } else { 'akis', 'boy1', 'boy2' }) | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\menu_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
