@echo off
echo VyaparOS Installation
echo =====================

REM Check if Python is installed
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Python is not installed or not in the PATH.
    echo Please install Python from https://www.python.org/downloads/
    exit /b 1
)

echo Creating virtual environment...
python -m venv env
if %ERRORLEVEL% NEQ 0 (
    echo Failed to create virtual environment.
    exit /b 1
)

echo Activating virtual environment...
call env\Scripts\activate.bat

echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Creating .env file...
echo SECRET_KEY=vyaparos-secret-key-change-in-production > .env
echo OPENAI_API_KEY=your-openai-api-key >> .env
echo GOOGLE_TRANSLATE_API_KEY=your-google-translate-api-key >> .env

echo Creating necessary directories...
python initialize_app.py

echo Creating database...
python -c "from app import app, db; app.app_context().push(); db.create_all()"

echo.
echo VyaparOS has been installed successfully!
echo.
echo To start the application:
echo 1. Activate the virtual environment: call env\Scripts\activate.bat
echo 2. Run the application: python app.py
echo 3. Open your browser and go to: http://localhost:5000
echo.
echo NOTE: For production use, please update the API keys in the .env file.
echo.

pause
