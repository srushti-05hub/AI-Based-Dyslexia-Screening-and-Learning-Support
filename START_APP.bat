@echo off
echo Stopping any existing Streamlit processes...
taskkill /F /IM streamlit.exe 2>nul
timeout /t 2 /nobreak >nul

echo Running database migration...
python migrate_db.py

echo.
echo Starting Streamlit app on port 8502...
streamlit run streamlit_app.py --server.port 8502 --server.headless true

pause


