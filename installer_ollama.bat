@echo off
cd /d "%~dp0"
where ollama >nul 2>nul
if errorlevel 1 (
  winget install -e --id Ollama.Ollama
  echo.
  echo Fermez cette fenetre puis relancez installer_ollama.bat
  echo Si l'installation a echoue : https://ollama.com/download
  pause
  exit /b
)
ollama pull qwen3.5:4b
if errorlevel 1 goto erreur
if not exist .env copy ollama.env .env
python -m pip install -r requirements.txt
if errorlevel 1 goto erreur
python -m streamlit run app.py
pause
exit /b
:erreur
echo Une erreur est survenue. Lisez le message ci-dessus.
pause
