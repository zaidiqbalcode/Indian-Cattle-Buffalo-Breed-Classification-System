@echo off
echo.
echo =====================================================
echo   CATTLE BREED CLASSIFICATION SYSTEM
echo   Quick Start with Roboflow (90.8%% Accuracy)
echo =====================================================
echo.

REM Check if in correct directory
if not exist "model\roboflow_config.py" (
    echo ERROR: Please run this from the main project directory
    echo Expected structure: capston-project\start_project.bat
    pause
    exit /b 1
)

REM Step 1: Setup Roboflow model
echo [1/3] Setting up Roboflow pretrained model...
cd model
python quick_setup.py
if errorlevel 1 (
    echo.
    echo ERROR: Roboflow setup failed
    echo Please check your API key and try again
    pause
    exit /b 1
)

REM Step 2: Start backend
echo.
echo [2/3] Starting backend server...
cd ..\backend
start "Backend Server" cmd /k "python start_backend.py"

REM Wait a moment for backend to start
timeout /t 3 /nobreak > nul

REM Step 3: Start frontend  
echo.
echo [3/3] Starting frontend...
cd ..\frontend

REM Check if node_modules exists
if not exist "node_modules" (
    echo Installing frontend dependencies...
    npm install
)

start "Frontend App" cmd /k "npm start"

echo.
echo =====================================================
echo   🎉 PROJECT STARTED SUCCESSFULLY!
echo =====================================================
echo.
echo   Frontend: http://localhost:3000
echo   Backend API: http://localhost:8000  
echo   API Docs: http://localhost:8000/docs
echo.
echo   Expected Accuracy: 90.8%%
echo   Ready for cattle breed classification!
echo =====================================================
echo.
echo Press any key to close this window...
pause > nul