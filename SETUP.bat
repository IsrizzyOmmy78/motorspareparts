@echo off
REM Quick Setup Guide for Motor Spare Parts Trading System - Windows

cls
echo ==================================================
echo Motor Spare Parts Trading System - Windows Setup
echo ==================================================
echo.

echo 1. Activating Python virtual environment...
call .venv\Scripts\activate.bat

echo.
echo 2. Running Django migrations (if not done)...
python manage.py migrate

echo.
echo 3. Creating admin user (REQUIRED)...
echo    Run: python manage.py create_admin username email
echo    Example: python manage.py create_admin admin admin@motorparts.com
echo.
pause

echo.
echo 4. Starting development server...
python manage.py runserver

echo.
echo ==================================================
echo Access the Application at:
echo ==================================================
echo Home Page:         http://127.0.0.1:8000/
echo Buyer/Seller Login: http://127.0.0.1:8000/users/login/
echo Admin Login:       http://127.0.0.1:8000/users/admin/login/
echo Seller Register:   http://127.0.0.1:8000/seller/register/
echo General Register:  http://127.0.0.1:8000/users/register/
echo Django Admin:      http://127.0.0.1:8000/admin/
echo ==================================================
echo.
pause
