# Runs the -RootveinQA review for each requested depth and copies its shots into Saved/ArtQA/<Out>.
# Depth 0 writes Saved/Rootvein0-4.png; depth N writes Saved/DepthN_0-4.png (phase 4 frames the boss).
# The game is stopped after its last shot because depths 1-2 do not exit on their own.
param([int[]]$Depths = @(0, 1, 2), [Parameter(Mandatory)][string]$Out, [int]$Timeout = 420)
$root = Split-Path (Split-Path $PSScriptRoot)
$game = 'C:\Program Files\Epic Games\UE_5.5\Engine\Binaries\Win64\UnrealEditor.exe'
$dest = Join-Path $root "Saved\ArtQA\$Out"; New-Item -ItemType Directory -Force $dest | Out-Null
foreach ($d in $Depths) {
    $stem = if ($d) { "Depth${d}_" } else { 'Rootvein' }
    Get-ChildItem (Join-Path $root 'Saved') -Filter "$stem*.png" | Remove-Item
    $p = Start-Process $game -ArgumentList "`"$root\MyProject2.uproject`" -game -windowed -ResX=1600 -ResY=900 -nosound -RootveinQA $(if ($d) { "-QAStage=$d" })" -PassThru
    $last = Join-Path $root "Saved\${stem}4.png"; $t0 = Get-Date
    while (((Get-Date) - $t0).TotalSeconds -lt $Timeout -and -not (Test-Path $last) -and -not $p.HasExited) { Start-Sleep 5 }
    Start-Sleep 3; if (-not $p.HasExited) { Stop-Process -Id $p.Id -ErrorAction SilentlyContinue }
    Get-ChildItem (Join-Path $root 'Saved') -Filter "$stem*.png" | ForEach-Object { Copy-Item $_.FullName $dest -Force; $_.Name }
}
