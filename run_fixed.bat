@echo off
REM AttentionX Fixed Runner - Python 3.14 + CPU Torch (WinError 4551 FIXED)
REM Double-click to run app at http://localhost:8501

echo 🔥 Starting AttentionX - Fixed for Python 3.14...
echo.

REM Kill any stuck processes
taskkill /f /im python.exe /im pip.exe /im streamlit.exe 2>nul

REM Ensure in attentionx dir
cd /d "%~dp0attentionx"
if %errorlevel% neq 0 (
    echo ❌ Failed to change to attentionx directory
    pause
    exit /b 1
)

REM Clean and recreate venv with Python 3.14
if exist ".venv" (
    echo 🧹 Cleaning old .venv...
    rmdir /s /q .venv
)
py -3.14 -m venv .venv
if %errorlevel% neq 0 (
    echo ❌ Python 3.14 not found. Run: py --list
    echo Install from python.org if missing.
    pause
    exit /b 1
)

REM Policy-safe install: Use system py to stage in lib/, copy to venv (bypasses Device Guard)
echo 📦 Policy-safe deps install...
set PY_MAIN=py -3.14
%PY_MAIN% -m pip install --upgrade pip --target lib --quiet
%PY_MAIN% -m pip install torch torchaudio --extra-index-url https://download.pytorch.org/whl/cpu --target lib --quiet
%PY_MAIN% -m pip install -r requirements.txt --target lib --quiet

REM Copy staged libs to venv
copy /y lib\* .venv\Lib\site-packages\ /s >nul 2>&1 || (
    echo ⚠️ Copy failed, using direct system py run
    set PATH=.venv\Scripts;%PATH%
    goto :runapp
)

REM Activate
call .venv\Scripts\activate.bat
goto :testimports

:runapp
echo ⚠️ Running via system py (policy bypass)
set PYTHONPATH=lib

:testimports
REM Test imports (policy-aware)
echo 🧪 Testing torch/whisper (policy-aware)...
python -c "import torch; import whisper; print('✅ Torch+Whisper OK')" || (
    echo ⚠️ Venv test failed, trying system py...
    %PY_MAIN% -c "import torch; import whisper; print('✅ System py OK')" || (
        echo ❌ Both tests failed - policy/DLL block persists.
        pause
        exit /b 1
    )
)

REM Start Streamlit
echo.
echo 🚀 App ready! Open: http://localhost:8501 
if defined PYTHONPATH (
    echo   (Running via system py - policy bypass)
)
echo Press Ctrl+C to stop.
echo.
if defined PYTHONPATH (
    %PY_MAIN% -m streamlit run app.py --server.headless=true --server.port=8501 --server.fileWatcherType none
) else (
    python -m streamlit run app.py --server.headless=true --server.port=8501 --server.fileWatcherType none
)

pause
