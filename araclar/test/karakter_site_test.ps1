# Karakter ekraninin sitedeki denemesi: iki parca ayni anda (davranis, ekran boylari)
$isler = 'is', 'boy' | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\karakter_site_test.mjs`"", $_ -NoNewWindow -PassThru }
$isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
if ($isler | Where-Object { $_.ExitCode -ne 0 }) { exit 1 }
