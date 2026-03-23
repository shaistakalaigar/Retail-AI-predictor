@echo off
echo RetailAI - Pandas Fix Setup for Windows + Python 3.13
echo ====================================================

REM Step 1: Check/activate venv
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)
echo Activating venv...
call venv\Scripts\activate.bat

REM Step 2: Upgrade tools
echo Upgrading pip, setuptools, wheel...
python -m pip install --upgrade pip setuptools wheel

REM Step 3: Install with binary-only (no builds)
echo Installing dependencies ^(binary wheels only^)...
pip install --only-binary=all -r requirements.txt

REM Step 4: Verify pandas
echo Verifying pandas install...
python -c "import pandas; print('✅ Pandas version:', pandas.__version__)"

REM Step 5: Run app
echo Starting Flask app...
python app.py

pause

