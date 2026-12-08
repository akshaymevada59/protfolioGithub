@echo off
title CineMatch DBMS - Movie and OTT Recommendation System
echo ============================================================
echo   CineMatch: Movie and OTT Recommendation DBMS
echo ============================================================
echo.
echo Initializing database...
python db_manager.py
echo.
echo Launching Streamlit web application...
python -m streamlit run app.py
pause
