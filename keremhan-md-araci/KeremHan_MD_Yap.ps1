# KeremHan klasorunu MD dosyasina cevirir. Klasorde hicbir seyi degistirmez, silmez, internete gondermez.
$kok = @(Get-Item "$HOME\Desktop\Yahya*\KeremHan", "$HOME\OneDrive\Desktop\Yahya*\KeremHan" -ErrorAction SilentlyContinue)[0]
if ($env:KEREMHAN_KLASOR) { $kok = Get-Item -LiteralPath $env:KEREMHAN_KLASOR }
if (-not $kok) { Write-Host 'KeremHan klasoru bulunamadi.' -ForegroundColor Red; return }
$kok = $kok.FullName.TrimEnd('\', '/')
$cikti = Join-Path (Split-Path (Split-Path $kok)) 'KeremHan_MD'
New-Item -ItemType Directory -Force $cikti | Out-Null
Get-ChildItem -LiteralPath $cikti -Filter 'KeremHan_*.md' | Remove-Item

$atla   = 'node_modules', '.venv', 'venv', '.git', '__pycache__', '.cache', 'site-packages'
$metin  = '.md', '.txt', '.js', '.mjs', '.ts', '.tsx', '.jsx', '.py', '.json', '.html', '.css', '.ps1', '.bat', '.srt', '.csv', '.glsl', '.yml', '.yaml', '.toml'
$gizliAd = '^\.env|secret|credential|password|sifre|token|api[_-]?key|\.pem$|\.key$'
$gizliIc = 'sk-[A-Za-z0-9_-]{20,}|sk_[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AIza[\w-]{30,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY'
$enBuyuk = 300KB
$parcaSiniri = 4MB
$utf8 = New-Object System.Text.UTF8Encoding($true)
$n = [Environment]::NewLine

$script:no = 0
function Yaz($ad, $sb) { [IO.File]::WriteAllText((Join-Path $cikti $ad), $sb.ToString(), $utf8) }
function ParcaKapat {
  if ($script:p.Length) { $script:no++; Yaz ('KeremHan_{0:00}_Icerik.md' -f $script:no) $script:p }
  $script:p = New-Object Text.StringBuilder
}
$p = New-Object Text.StringBuilder
$liste = New-Object Text.StringBuilder
$atlanan = New-Object Text.StringBuilder
$alinan = 0; $toplam = 0; $boyut = 0

$yigin = New-Object System.Collections.Stack
$yigin.Push($kok)
while ($yigin.Count) {
  $d = $yigin.Pop()
  $oge = @(Get-ChildItem -LiteralPath $d -Force -ErrorAction SilentlyContinue | Sort-Object Name)
  $alt = @($oge | Where-Object { $_.PSIsContainer -and $atla -notcontains $_.Name -and -not ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) })
  [array]::Reverse($alt)
  foreach ($a in $alt) { $yigin.Push($a.FullName) }
  $dosya = @($oge | Where-Object { -not $_.PSIsContainer })
  if (-not $dosya.Count) { continue }
  $yol = $d.Substring($kok.Length).TrimStart('\', '/'); if (-not $yol) { $yol = 'KeremHan' }
  [void]$liste.Append("$n## $yol$n$n")
  $dosya | Group-Object Extension | ForEach-Object {
    $mb = ($_.Group | Measure-Object Length -Sum).Sum / 1MB
    if ($_.Count -gt 30) { [void]$liste.Append(('- {0} adet {1} ({2:N1} MB): {3} ... {4}' -f $_.Count, $_.Name, $mb, $_.Group[0].Name, $_.Group[-1].Name) + $n) }
    else { foreach ($f in $_.Group) { [void]$liste.Append(('- {0} ({1:N2} MB)' -f $f.Name, ($f.Length / 1MB)) + $n) } }
  }
  foreach ($f in $dosya) {
    $toplam++; $boyut += $f.Length
    $r = $f.FullName.Substring($kok.Length + 1)
    if ($f.Name -match $gizliAd) { [void]$atlanan.Append("- $r (adi sifre/anahtar dosyasina benziyor)$n"); continue }
    if ($metin -notcontains $f.Extension.ToLower()) { continue }
    if ($f.Length -gt $enBuyuk) { [void]$atlanan.Append(('- {0} (cok buyuk: {1:N1} MB)' -f $r, ($f.Length / 1MB)) + $n); continue }
    try { $ic = [IO.File]::ReadAllText($f.FullName) } catch { [void]$atlanan.Append("- $r (okunamadi)$n"); continue }
    if ($ic -cmatch $gizliIc) { [void]$atlanan.Append("- $r (icinde API anahtarina benzeyen yazi var)$n"); continue }
    $cit = '````'; while ($ic.Contains($cit)) { $cit += '`' }
    if ($p.Length -and ($p.Length + $ic.Length) -gt $parcaSiniri) { ParcaKapat }
    [void]$p.Append("$n## $r$n$n$cit" + $f.Extension.TrimStart('.') + "$n$ic$n$cit$n")
    $alinan++
  }
}
ParcaKapat
$bas = New-Object Text.StringBuilder
[void]$bas.Append("# KeremHan klasoru$n$n- Toplam dosya: $toplam ($('{0:N1}' -f ($boyut / 1GB)) GB)$n- Icerigi MD'ye alinan metin/kod dosyasi: $alinan$n- Icerik parcasi: $no$n- Video, ses, resim ve 3B dosyalar yalniz adiyla listelenir.$n$n# Icerigi alinmayan metin dosyalari$n$n$atlanan$n# Dosya listesi$n$liste")
Yaz 'KeremHan_00_Liste.md' $bas
$zip = "$cikti.zip"
Compress-Archive -Path (Join-Path $cikti '*.md') -DestinationPath $zip -Force
Write-Host "Bitti: $alinan dosyanin icerigi alindi, $no parca." -ForegroundColor Green
Write-Host "Zip: $zip ($('{0:N1}' -f ((Get-Item -LiteralPath $zip).Length / 1MB)) MB)"
if ($env:OS -eq 'Windows_NT') { explorer.exe "/select,$zip" }
