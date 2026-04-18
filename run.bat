@echo off
REM AttentionX Runner - PyTorch Whisper WinError 4551 FIXED
REM Uses Python 3.12 + CPU-only torch for Windows policy compliance

echo Starting AttentionX AI Viral Clip Generator...

REM Change to attentionx directory
cd /d "attentionx"
if %errorlevel% neq 0 (
    echo Failed to cd to attentionx
    pause
    exit /b 1
)

REM RECREATE CLEAN VENV with Python 3.12 (PyTorch compatible)
if exist ".venv" (
    echo Deleting old .venv...
    rmdir /s /q .venv
)
py -3.12 -m venv .venv
if %errorlevel% neq 0 (
    echo ERROR: Python 3.12 not found. Install from python.org and retry.
    pause
    exit /b 1
)
call .venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip -q

REM Install requirements (CPU torch from custom index)
echo Installing dependencies...
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu -q

REM Quick torch/whisper test
echo Testing torch/whisper...
python -c "import torch; import whisper; print('✅ Torch+Whisper OK')" || echo "❌ Import test failed"

REM Run Streamlit
echo.
echo ✅ Launching app at http://localhost:8501
echo Press Ctrl+C to stop.
echo.
python -m streamlit run app.py --server.headless=true --server.port=8501

pause
