# 🛒 RetailAI — AI Based Supply & Demand Prediction System
### Final Year Project | Python Flask | Machine Learning | Chart.js

---

## 📁 Project Structure
```
project/
├── app.py                  ← Main Flask application
├── requirements.txt        ← Python dependencies
├── templates/
│   ├── base.html          ← Base layout (navbar, footer, toasts)
│   ├── home.html          ← Landing page with hero & charts
│   ├── signup.html        ← User registration
│   ├── login.html         ← User login
│   ├── dashboard.html     ← Main prediction dashboard
│   ├── about.html         ← About project page
│   └── contact.html       ← Contact form
├── static/
│   ├── css/style.css      ← All styles (glassmorphism design)
│   └── js/main.js         ← Toast, loading, animations
├── database/              ← SQLite DB (auto-created)
├── uploads/               ← CSV uploads (auto-created)
└── dataset/               ← Sample CSV (auto-generated)
```

---

## ⚙️ Setup & Run in VS Code

### Step 1 — Open folder in VS Code
```
File → Open Folder → select the "project" folder
```

### Step 2 — Create virtual environment
```bash
python -m venv venv
```

### Step 3 — Activate virtual environment
**Windows:**
```bash
venv\Scripts\activate
```
**Mac/Linux:**
```bash
source venv/bin/activate
```

### Step 4 — Install dependencies (Windows Fix for pandas)

**First, install Microsoft C++ Build Tools:**
1. Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Run installer → Check "C++ build tools" workload → Install (~3GB)
3. **Restart PC** after install

**Then install Python deps:**
```bash
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```
*Note: Compatible pandas==2.0.3 included*

### Step 5 — Run the application
```bash
python app.py
```

### Step 6 — Open in browser
```
http://127.0.0.1:5000
```

---

## 🚀 How to Use

1. **Home Page** — View features and demo charts
2. **Sign Up** — Create your account
3. **Login** — Log in to access dashboard
4. **Dashboard** — Click "Sample CSV" to download a test dataset
5. **Upload CSV** — Upload your CSV file
6. **Select Columns** — Choose product, target (demand/sales), and ML model
7. **Predict** — Click "Run AI Prediction"
8. **View Results** — See predicted demand, charts, and inventory recommendation

---

## 📊 CSV Format Required
Your CSV should have columns like:
```
Product, Month, Week, Price, Stock, Sales, Demand
Rice, 1, 1, 45.50, 200, 350, 380
```

---

## 🧠 ML Models Used
- **Linear Regression** — Fast, interpretable, good for trend data
- **Random Forest** — Robust, handles complex patterns

---

## 🗄️ Database Tables
- `users` — Registered users
- `predictions` — Prediction history
- `uploaded_files` — File upload logs
- `contacts` — Contact form messages

---

## 👨‍💻 Tech Stack
| Layer | Technology |
|-------|-----------|
| Backend | Python Flask |
| Frontend | HTML5, CSS3, JavaScript |
| Database | SQLite |
| ML | Scikit-learn, Pandas, NumPy |
| Charts | Chart.js |
| Icons | Font Awesome 6 |
| Fonts | Google Fonts (Syne, DM Sans) |

---

*Final Year Project — AI Based Supply & Demand Prediction System for Local Retail Markets*
