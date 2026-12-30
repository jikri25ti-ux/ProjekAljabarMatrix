@echo off
rem Klik dua kali untuk memasang pustaka dan membuka aplikasi
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 goto selesai
python -m streamlit run app.py
:selesai
pause
