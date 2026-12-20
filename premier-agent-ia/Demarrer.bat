@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto activer
py -3.12 -m venv .venv
if errorlevel 1 "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m venv .venv
if errorlevel 1 goto erreur
:activer
call .venv\Scripts\activate.bat
if not exist .venv\pret (
 python -m pip install -r requirements.txt
 if errorlevel 1 goto erreur
 echo OK>.venv\pret
)
choice /c 12 /m "1 - Interface Streamlit    2 - Notebook Jupyter"
if errorlevel 2 (
 python -m jupyterlab TP6.ipynb
) else (
 python -m streamlit run app.py --server.address localhost
)
exit /b
:erreur
echo Verifiez Python 3.12 et la connexion Internet.
pause
