@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 py -3.12 -m venv .venv
 if errorlevel 1 goto erreur
)
if not exist .venv\pret11 (
 .venv\Scripts\python.exe -m pip install -r requirements.txt
 if errorlevel 1 goto erreur
 echo OK>.venv\pret11
)
.venv\Scripts\python.exe serveur.py --ouvrir
if errorlevel 1 goto erreur
exit /b
:erreur
echo Verifiez Python 3.12, les dependances et la disponibilite du port 8111.
pause

