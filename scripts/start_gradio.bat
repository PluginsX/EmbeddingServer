@echo off
setlocal enabledelayedexpansion

echo ========================================
echo Qwen3-Embedding-4B Service Launcher
echo ========================================

:: Get script directory
set "SCRIPT_DIR=%~dp0"
set "PROJECT_DIR=%SCRIPT_DIR%.."
set "VENV_DIR=%SCRIPT_DIR%env"

:: Check if virtual environment exists
echo Checking virtual environment...
if not exist "%VENV_DIR%\Scripts\activate.bat" (
    echo Error: Cannot find virtual environment %VENV_DIR%
    echo Please create virtual environment first: conda create -n qwen3-embedding python=3.11
    pause
    exit /b 1
)

echo [OK] Virtual environment found

:: Check project directory
echo Checking project files...
if not exist "%PROJECT_DIR%" (
    echo Error: Cannot find project directory %PROJECT_DIR%
    echo Please check project integrity
    pause
    exit /b 1
)

echo [OK] Project directory found

:: Activate virtual environment
echo Activating virtual environment...
call "%VENV_DIR%\Scripts\activate.bat"
if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)

echo [OK] Virtual environment activated

:: Change to project directory
echo Changing to project directory...
cd /d "%PROJECT_DIR%"
if errorlevel 1 (
    echo Error: Failed to change directory
    pause
    exit /b 1
)

echo Current directory: %CD%

:MENU
echo ========================================
echo Please select launch mode:
echo 1. Auto-start all services (Recommended)
echo 2. Full main program with logs
echo 3. Gradio Web UI only
echo 4. API service only
echo 5. Key management panel only
echo ========================================

set /p USER_CHOICE=Enter choice (1-5): 

echo.

:: Validate input
if "%USER_CHOICE%"=="1" goto START_ALL
if "%USER_CHOICE%"=="2" goto START_MAIN
if "%USER_CHOICE%"=="3" goto START_WEB
if "%USER_CHOICE%"=="4" goto START_API
if "%USER_CHOICE%"=="5" goto START_KEY
goto INVALID_CHOICE

:START_ALL
echo Starting auto-all services...
echo ========================================
python auto_start_all_services.py
goto END

:START_MAIN
echo Starting full main program...
echo ========================================
python complete_main_program.py
goto END

:START_WEB
echo Starting Gradio Web UI...
echo ========================================
python gradio_app.py
goto END

:START_API
echo Starting API service...
echo ========================================
python app.py
goto END

:START_KEY
echo Starting key management panel...
echo ========================================
python fixed_improved_key_management_panel.py
goto END

:INVALID_CHOICE
echo Invalid choice, please try again!
echo.
goto MENU

:END
:: Keep window open
echo.
echo ========================================
echo Service ended, press any key to close...
pause >nul