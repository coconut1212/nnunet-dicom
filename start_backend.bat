@echo off
echo ================================
echo DICOM Viewer - Backend Server
echo ================================
echo.

cd backend

if not exist "venv" (
    echo Virtual environment not found!
    echo Please run setup first:
    echo   cd backend
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    pause
    exit
)

echo Activating virtual environment...
call venv\Scripts\activate

echo Starting Flask server...
echo.
echo Backend will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
