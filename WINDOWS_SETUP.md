# Windows Setup for RetailAI (Fixes pandas build error)

## Step-by-Step Commands (Copy-Paste into VSCode Terminal)

### 1. Install C++ Build Tools (REQUIRED for pandas)
```
# Download manually:
# https://visualstudio.microsoft.com/visual-cpp-build-tools/
# Installer → C++ build tools workload → Install → Restart PC
```

### 2. Create & Activate Virtual Environment
```
cd c:/Users/hp/Desktop/project
python -m venv venv
venv\Scripts\activate
```

### 3. Run ONE-CLICK Setup (Recommended for Python 3.13)
```
setup.bat
```
✅ Double-click `setup.bat` ^|^| Right-click VSCode Terminal → Paste

**Or Manual (binary-only - NO BUILD):**
```
python -m pip install --upgrade pip setuptools wheel
pip install --only-binary=all -r requirements.txt
```

### 4. Test the App
```
python app.py
```
**Open browser:** http://127.0.0.1:5000

## If Still Fails:
1. Check Python version: `python --version` (recommend 3.9-3.11)
2. Try: `pip install --only-binary=all pandas==2.0.3`
3. Or use conda: `conda create -n retailai python=3.11 && conda activate retailai && pip install -r requirements.txt`

## Success Indicators:
```
✅ Successfully installed pandas-2.0.3
✅ Flask app running on http://0.0.0.0:5000
```

