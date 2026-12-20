@echo off
cd /d "%~dp0"
python serveur.py --ouvrir
if errorlevel 1 pause
