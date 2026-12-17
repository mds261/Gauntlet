# Before/after sheet: each row crops the same region from before\<name>.png and after\<name>.png.
# Usage: compare.ps1 [-Before blade_before -After blade_after] -Dir Saved\ArtQA -Out sheet.png -Rows "00_select:560,0,720,720","01_gameplay:340,240,600,480"
param([string]$Dir, [string]$Out, [string[]]$Rows, [int]$Cell = 640, [string]$Before = 'before', [string]$After = 'after')
Add-Type -AssemblyName System.Drawing
$specs = foreach ($r in $Rows) { $n, $c = $r.Split(':'); $x, $y, $w, $h = $c.Split(',') | % { [int]$_ }; [pscustomobject]@{N = $n; R = [System.Drawing.Rectangle]::new($x, $y, $w, $h)} }
$heights = $specs | % { [int]($Cell * $_.R.Height / $_.R.Width) }
$sheet = New-Object System.Drawing.Bitmap (2 * $Cell + 12), (($heights | Measure -Sum).Sum + 12 * $specs.Count + 30)
$g = [System.Drawing.Graphics]::FromImage($sheet); $g.Clear([System.Drawing.Color]::FromArgb(18, 18, 20))
$g.InterpolationMode = 'HighQualityBicubic'
$font = New-Object System.Drawing.Font 'Segoe UI', 13, ([System.Drawing.FontStyle]::Bold)
$g.DrawString('BEFORE', $font, [System.Drawing.Brushes]::Gainsboro, 8, 5); $g.DrawString('AFTER', $font, [System.Drawing.Brushes]::Gainsboro, $Cell + 20, 5)
$y = 30
for ($i = 0; $i -lt $specs.Count; $i++) {
  foreach ($side in 0, 1) {
    $img = [System.Drawing.Image]::FromFile((Join-Path $Dir ((($Before, $After)[$side]) + '\' + $specs[$i].N + '.png')))
    $g.DrawImage($img, [System.Drawing.Rectangle]::new($side * ($Cell + 12), $y, $Cell, $heights[$i]), $specs[$i].R, 'Pixel'); $img.Dispose()
  }
  $y += $heights[$i] + 12
}
$g.Dispose(); $sheet.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); $sheet.Dispose(); "saved $Out"
