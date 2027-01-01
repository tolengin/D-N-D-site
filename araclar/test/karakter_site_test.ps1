# Karakter ekraninin sitedeki denemesi: butun parcalar, bes takimda (her takim ayni anda; bilgisayar dolmasin diye hepsi birden degil). Tek parca: karakter_site_test.ps1 el
$hata = 0
$takimlar = $(if ($args) { , @($args) } else { @('is', 'el', 'raf', 'kagit'), @('bolum', 'buyu', 'bolboy'), @('seviye', 'svboy', 'yet', 'yetboy'), @('cubuk', 'cubuk2', 'fisilda', 'cbboy', 'cbboy2'), @('tur', 'alanli', 'boy', 'soy', 'dil'), @('olustur') })
foreach ($t in $takimlar) {
  $isler = $t | ForEach-Object { Start-Process node -ArgumentList "`"$PSScriptRoot\karakter_site_test.mjs`"", $_ -NoNewWindow -PassThru }
  $isler | ForEach-Object { $null = $_.Handle }; $isler | Wait-Process
  if ($isler | Where-Object { $_.ExitCode -ne 0 }) { $hata = 1 }
}
exit $hata
