@echo off
REM MediBot Setup and Run Script for Windows
REM This script automatically sets up and runs the MediBot application

echo.
echo ============================================================
echo  MediBot - AI-Driven Medical Chatbot Setup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/6] Checking Python installation...
python --version
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo [2/6] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo.
) else (
    echo [2/6] Virtual environment already exists
    echo.
)

REM Activate virtual environment
echo [3/6] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)
echo.

REM Install requirements
echo [4/6] Installing/Updating dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo Warning: Some packages failed to install
    echo Please check your internet connection
)
echo.

REM Check MySQL connection
echo [5/6] Checking MySQL connection...
python -c "import mysql.connector; print('MySQL connector available')" >nul 2>&1
if errorlevel 1 (
    echo Warning: mysql-connector-python not installed
    echo Installing mysql-connector-python...
    pip install -q mysql-connector-python
)
echo.

REM Apply any pending migrations and start the server
echo [6/6] Running MediBot setup and server...
echo.
python manage.py migrate --run-syncdb
if errorlevel 1 (
    echo Error: Migrations failed. Run setup.bat first if this is a fresh install.
    pause
    exit /b 1
)
echo.
echo ============================================================
echo  MediBot is starting at http://127.0.0.1:8000/
echo  Press Ctrl+C to stop the server
echo ============================================================
echo.
python manage.py runserver

pause
