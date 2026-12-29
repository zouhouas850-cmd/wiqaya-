@echo off
cd /d "%~dp0"
if not exist .venv py -m venv .venv
if errorlevel 1 goto erreur
.venv\Scripts\python -m pip install -r requirements.txt
if errorlevel 1 goto erreur
.venv\Scripts\python -m streamlit run app.py
pause
exit /b
:erreur
echo Installez Python depuis https://www.python.org/downloads/
pause
