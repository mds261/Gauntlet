@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "UE_SDKS_ROOT=%USERPROFILE%\Documents\Codex\tools\GoblinDen\BuildSDK"
set "UE55=C:\Program Files\Epic Games\UE_5.5\Engine"
if not exist "%UE_SDKS_ROOT%\HostWin64\Win64\VS2022\14.43.34808\bin\Hostx64\x64\mspdbcore.dll" (
 echo Restore the local SDK using Tools\Build\RestoreSDK.ps1 first.
 exit /b 2
)
call "%UE55%\Build\BatchFiles\Build.bat" MyProject2Editor Win64 Development "-Project=%CD%\MyProject2.uproject" -WaitMutex -NoHotReload -NoUBTMakefiles -MaxParallelActions=2
exit /b %ERRORLEVEL%
