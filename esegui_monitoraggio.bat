@echo off
:: 1. Entra nella cartella del progetto
cd /d "C:\Users\Utente\Desktop\monitor-prezzi"

:: 2. Esegue lo script usando il Python dell'ambiente virtuale
"C:\Users\Utente\Desktop\monitor-prezzi\venv\Scripts\python.exe" main.py

echo.
echo --- Operazione completata! ---
pause