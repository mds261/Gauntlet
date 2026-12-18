@echo off
setlocal
cd /d "%~dp0"
set "UE_SDKS_ROOT=%USERPROFILE%\Documents\Codex\tools\GoblinDen\BuildSDK"
set "UE55=C:\Program Files\Epic Games\UE_5.5\Engine"
call "%UE55%\Build\BatchFiles\RunUAT.bat" -NoCompile -NoCompileUAT BuildCookRun -project="%CD%\MyProject2.uproject" -nop4 -platform=Win64 -clientconfig=Shipping -build -skipbuildeditor -cook -map=/Game/GoblinDen/Maps/ThreeFires -stage -pak -compressed -nodebuginfo -unattended -utf8output -ubtargs="-MaxParallelActions=2" -iterate
exit /b %ERRORLEVEL%
