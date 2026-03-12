@echo off
echo ========================================
echo AI-Driven Medical Chatbot Setup
echo ========================================
echo.

echo Step 1: Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    echo Make sure Python 3.10+ is installed
    pause
    exit /b 1
)
echo Virtual environment created successfully!
echo.

echo Step 2: Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo Step 3: Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully!
echo.

echo Step 4: Automatic Database Setup...
echo This will create database, run migrations, and load all data automatically
echo.
python manage.py setup_database
if %errorlevel% neq 0 (
    echo ERROR: Database setup failed
    echo Please check:
    echo - MySQL server is running
    echo - Credentials in medibot\settings.py are correct
    echo - MySQL user has permission to create databases
    pause
    exit /b 1
)
echo.

echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo To start the server, run: run_medibot.bat
echo Or manually: python manage.py runserver
echo.
pause
