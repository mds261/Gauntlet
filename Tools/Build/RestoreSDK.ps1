# Recreate a private AutoSDK from this PC's matching VS 2022 components. No system changes.
$ErrorActionPreference='Stop'
$ver='14.43.34808'
$vs="$env:ProgramFiles\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\$ver"
$ms="$HOME\Documents\Codex\2026-11-28\i-x20\work\blender-den\compiler\Contents\VC\Tools\MSVC\$ver"
$kit="$HOME\Documents\Codex\tools\GoblinDen\BuildSDK\HostWin64\Win64\VS2022\$ver"
if((Get-FileHash "$vs\bin\Hostx64\x64\cl.exe").Hash -ne (Get-FileHash "$ms\bin\Hostx64\x64\cl.exe").Hash){throw 'Compiler versions differ'}
if((Get-AuthenticodeSignature "$ms\bin\Hostx64\x64\mspdbcore.dll").Status -ne 'Valid'){throw 'Check compiler signature'}
foreach($dir in @('include','lib\x64','bin\Hostx64\x64')){
    New-Item -Type Directory -Force "$kit\$dir" | Out-Null
    Copy-Item "$vs\$dir\*" "$kit\$dir" -Recurse -Force
    if($dir -ne 'include'){
        Get-ChildItem "$ms\$dir" -File | Where-Object {!(Test-Path "$kit\$dir\$($_.Name)")} | Copy-Item -Destination "$kit\$dir"
    }
}
Get-ChildItem "$vs\lib\onecore\x64" -File -Filter '*.lib' | Where-Object {!(Test-Path "$kit\lib\x64\$($_.Name)")} | Copy-Item -Destination "$kit\lib\x64"
