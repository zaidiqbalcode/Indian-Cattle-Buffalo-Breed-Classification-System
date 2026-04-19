@echo off
REM Frontend development server launcher for Windows
REM Run this to start the React development server

REM Check if Node.js is installed
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo X Node.js is not installed. Please install Node.js first.
    exit /b 1
)

REM Check if npm is installed
where npm >nul 2>&1
if %errorlevel% neq 0 (
    echo X npm is not installed. Please install npm first.
    exit /b 1
)

echo + Node.js and npm found

REM Check if we're in the right directory
if not exist "package.json" (
    echo Error: Please run this script from the frontend directory
    echo Usage: cd frontend && start_frontend.bat
    exit /b 1
)

REM Install dependencies if node_modules doesn't exist
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install
    if %errorlevel% neq 0 (
        echo X Failed to install dependencies
        exit /b 1
    )
    echo + Dependencies installed
)

REM Set environment variables
set REACT_APP_API_URL=http://localhost:8000

echo Starting React development server...
echo Frontend will be available at: http://localhost:3000
echo Make sure the backend is running at: http://localhost:8000

REM Start the development server
call npm start