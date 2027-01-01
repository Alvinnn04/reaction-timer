@echo off
setlocal
if not defined VIVADO_BIN set VIVADO_BIN=C:\AMDDesignTools\2025.2\Vivado\bin
rem Hasil kompilasi ditaruh di jalur pendek; XSim bermasalah dengan jalur panjang.
set WORK=%TEMP%\reaction_desim
if not exist "%WORK%" mkdir "%WORK%"
rem Salinan mandiri (lihat pasang_ke_desim.bat) membawa folder src sendiri.
set SRC=%~dp0..\src
if not exist "%SRC%" set SRC=%~dp0..\..\..\src
for %%F in ("%SRC%\*.sv" "%~dp0..\top.sv" "%~dp0..\tb\tb.sv" "%~dp0..\dpi\desim_dpi.c") do copy /y "%%~fF" "%WORK%" >nul
cd /d "%WORK%"
call "%VIVADO_BIN%\xsc.bat" desim_dpi.c -o desim_dpi.a <nul || goto gagal
call "%VIVADO_BIN%\xvlog.bat" --nolog -sv tick_gen.sv btn_cond.sv lfsr16.sv bcd_counter3.sv seg7.sv reaction_core.sv top.sv tb.sv <nul || goto gagal
call "%VIVADO_BIN%\xelab.bat" --nolog tb -timescale 1ns/1ns -sv_lib desim_dpi -s demo -O2 <nul || goto gagal
echo Kompilasi selesai.
exit /b 0
:gagal
echo ERROR: kompilasi gagal, lihat pesan di atas.
exit /b 1
