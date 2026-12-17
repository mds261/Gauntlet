param([int]$Floor,[int[]]$Slots=(0..9),[string]$Out,[int]$Cols=2,[int]$W=720,[int]$H=405,[string]$Dir="Saved")
# Tiles Saved/Floor<N>_<k>.png into one contact sheet for review.
Add-Type -AssemblyName System.Drawing
$rows=[math]::Ceiling($Slots.Count/$Cols)
$o=New-Object System.Drawing.Bitmap ($Cols*$W),($rows*$H); $g=[System.Drawing.Graphics]::FromImage($o)
$g.InterpolationMode='HighQualityBicubic'
$i=0
foreach($k in $Slots){
  $f="$Dir\Floor${Floor}_$k.png"
  if(Test-Path $f){ $b=[System.Drawing.Image]::FromFile((Resolve-Path $f)); $g.DrawImage($b,(New-Object System.Drawing.Rectangle (($i%$Cols)*$W),([int][math]::Floor($i/$Cols)*$H),$W,$H)); $b.Dispose() }
  $i++
}
$g.Dispose(); $o.Save($Out); $o.Dispose()
