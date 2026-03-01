@echo off
REM Start the PDF Translation Agent web server (Windows)

echo 🚀 Starting PDF Translation Agent Web Server
echo.

REM Check if venv exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -q -r requirements.txt

REM Check API key
if "%ANTHROPIC_API_KEY%"=="" (
    echo.
    echo ⚠️  Warning: ANTHROPIC_API_KEY not set
    echo    Please set your API key:
    echo    set ANTHROPIC_API_KEY=sk-ant-v0-...
    echo.
)

REM Create necessary directories
if not exist "uploads" mkdir uploads
if not exist "output" mkdir output
if not exist "templates" mkdir templates

echo.
echo ✓ Setup complete!
echo.
echo Starting web server...
echo ════════════════════════════════════════════════
echo.
echo 📖 Web Interface: http://localhost:5000
echo.
echo Press Ctrl+C to stop
echo.
echo ════════════════════════════════════════════════
echo.

python web_server.py
