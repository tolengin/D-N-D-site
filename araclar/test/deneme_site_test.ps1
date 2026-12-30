# Deneme masasinin denemesi, iki parca ayni anda (sunucudan ve dosyadan acilis): python araclar/agir.py tarayici araclar/test/deneme_site_test.ps1
$isler = $(if ($args) { $args } else { 'sunucu', 'dosya' }) | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\deneme_site_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
