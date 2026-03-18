@echo off
REM 🔥 Agniview AI - One-Command Setup Script (Windows)
REM Run this to set up both backend and frontend

echo.
echo 🔥 Agniview AI - Fire Detection System Setup
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.9+
    exit /b 1
)

REM Check Node
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found. Please install Node.js 16+
    exit /b 1
)

echo ✅ Prerequisites check passed
echo.

REM Backend Setup
echo ⚙️ Setting up Backend...
cd backend

if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install --upgrade pip>nul
pip install -r requirements.txt>nul

echo ✅ Backend setup complete
echo.

REM Frontend Setup
echo ⚙️ Setting up Frontend...
cd ..\frontend

echo Installing Node dependencies...
npm install --legacy-peer-deps>nul

echo ✅ Frontend setup complete
echo.

REM Summary
echo ============================================
echo ✅ Setup Complete!
echo ============================================
echo.

echo 🚀 To start the application:
echo.
echo Terminal 1 - Backend:
echo   cd backend
echo   venv\Scripts\activate.bat
echo   python main.py
echo.
echo Terminal 2 - Frontend:
echo   cd frontend
echo   npm run dev
echo.
echo 🌐 Then open:
echo   Frontend: http://localhost:3000
echo   Backend API: http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo Happy Fire Detecting! 🔥
pause
