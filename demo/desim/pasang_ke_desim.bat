@echo off
rem Menyalin demo beserta RTL ke folder demos DESim supaya mudah dibuka.
if not defined DESIM_DIR set DESIM_DIR=C:\DESim
set TUJUAN=%DESIM_DIR%\demos\reaction_timer
for %%D in (sim tb dpi src) do if not exist "%TUJUAN%\%%D" mkdir "%TUJUAN%\%%D"
copy /y "%~dp0top.sv" "%TUJUAN%" >nul
copy /y "%~dp0sim\*.bat" "%TUJUAN%\sim" >nul
copy /y "%~dp0tb\*.sv" "%TUJUAN%\tb" >nul
copy /y "%~dp0dpi\*.c" "%TUJUAN%\dpi" >nul
copy /y "%~dp0..\..\src\*.sv" "%TUJUAN%\src" >nul
echo Demo terpasang di %TUJUAN%
