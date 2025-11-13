@echo off
echo ================================
echo DICOM Viewer - Frontend Server
echo ================================
echo.

cd frontend

if not exist "node_modules" (
    echo Node modules not found!
    echo Please run setup first:
    echo   cd frontend
    echo   npm install
    pause
    exit
)

echo Starting Vite development server...
echo.
echo Frontend will be available at: http://localhost:5173
echo Press Ctrl+C to stop the server
echo.

npm run dev

pause
