@echo off
setlocal
if not defined VIVADO_BIN set VIVADO_BIN=C:\AMDDesignTools\2025.2\Vivado\bin
cd /d "%TEMP%\reaction_desim"
call "%VIVADO_BIN%\xsim.bat" demo -R --nolog <nul
