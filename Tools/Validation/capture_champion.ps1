# Launch the game, pick a champion (D presses from the Knight), capture the select screen and gameplay.
# Usage: capture_champion.ps1 -Presses 2 -Out Saved\ArtQA\archer_before [-Wait 90]
param([int]$Presses, [string]$Out, [int]$Wait = 90)
$root = Split-Path (Split-Path $PSScriptRoot)
$Out = [IO.Path]::GetFullPath((Join-Path $root $Out)); New-Item -ItemType Directory -Force $Out | Out-Null
$p = Start-Process "C:\Program Files\Epic Games\UE_5.5\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList "`"$root\MyProject2.uproject`" -game -windowed -ResX=1600 -ResY=900 -nosound" -PassThru
Start-Sleep $Wait
for ($i = 0; $i -lt $Presses; $i++) { & "$PSScriptRoot\send_key.ps1" -ProcessId $p.Id -Vk 0x44; Start-Sleep 2 }
Start-Sleep 3; & "$PSScriptRoot\capture_window.ps1" -ProcessId $p.Id -Out "$Out\00_select.png" *> $null
& "$PSScriptRoot\send_key.ps1" -ProcessId $p.Id -Vk 0x0D; Start-Sleep 12
& "$PSScriptRoot\capture_window.ps1" -ProcessId $p.Id -Out "$Out\01_gameplay.png" *> $null
Stop-Process -Id $p.Id
Get-ChildItem $Out -Filter 0*.png | % { "$($_.Name) $($_.Length)" }
