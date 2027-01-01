@echo off
rem Membuka DESim asli. Simulator yang dipakai adalah XSim, lihat sim\run_sim.bat.
if not defined DESIM_DIR set DESIM_DIR=C:\DESim
rem DESim memanggil run_compile.bat dari folder aktif; variabel ini akan melarangnya.
set NoDefaultCurrentDirectoryInExePath=
cd /d "%DESIM_DIR%"
start "" java\bin\javaw.exe -m DESim/GUI.Main
