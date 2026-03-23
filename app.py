"""
RetailAI — Main Flask Application
AI Based Supply & Demand Prediction System for Local Retail Markets
Final Year Project
"""

from flask import (Flask, render_template, request, redirect,
                   url_for, session, jsonify, flash, send_file)
import io
import sqlite3, os, json
import pandas as pd
import numpy as np
import werkzeug.security as ws
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

from model.predictor import (load_and_clean, get_features_and_target,
                              train_model, forecast_next,
                              moving_average, inventory_recommendation)

app = Flask(__name__)
app.secret_key = 'supplydemand_ai_secret_2024_fyp'

UPLOAD_FOLDER = 'uploads'
DATABASE      = 'database/retail_ai.db'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs('database',    exist_ok=True)
os.makedirs('dataset',     exist_ok=True)


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    # Check if predictions table has avg_demand column; recreate if not
    try:
        conn.execute('SELECT avg_demand FROM predictions LIMIT 1')
    except Exception:
        conn.execute('DROP TABLE IF EXISTS predictions')
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT UNIQUE NOT NULL,
            email      TEXT UNIQUE NOT NULL,
            password   TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS predictions (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id          INTEGER,
            product_name     TEXT,
            predicted_demand REAL,
            avg_demand       REAL,
            model_used       TEXT,
            mae              REAL,
            rmse             REAL,
            r2               REAL,
            chart_data       TEXT,
            created_at       TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS uploaded_files (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER,
            filename    TEXT,
            rows        INTEGER,
            columns     INTEGER,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS contacts (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT,
            email        TEXT,
            message      TEXT,
            submitted_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.commit()
    conn.close()


init_db()


def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access that page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


# ── pages ─────────────────────────────────────────────────────
@app.route('/')
def home():
    return render_template('home.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name    = request.form.get('name', '').strip()
        email   = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()
        if not all([name, email, message]):
            return jsonify({'status': 'error', 'message': 'All fields are required.'})
        conn = get_db()
        conn.execute('INSERT INTO contacts (name,email,message) VALUES (?,?,?)',
                     (name, email, message))
        conn.commit()
        conn.close()
        return jsonify({'status': 'success',
                        'message': "✅ Message sent! We'll get back to you soon."})
    return render_template('contact.html')


# ── auth ──────────────────────────────────────────────────────
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')
        if not all([username, email, password, confirm]):
            return jsonify({'status': 'error', 'message': 'All fields are required.'})
        if password != confirm:
            return jsonify({'status': 'error', 'message': 'Passwords do not match.'})
        if len(password) < 6:
            return jsonify({'status': 'error', 'message': 'Password must be at least 6 characters.'})
        hashed = ws.generate_password_hash(password)
        try:
            conn = get_db()
            conn.execute('INSERT INTO users (username,email,password) VALUES (?,?,?)',
                         (username, email, hashed))
            conn.commit()
            conn.close()
            return jsonify({'status': 'success',
                            'message': '🎉 Account created! Redirecting to login…'})
        except sqlite3.IntegrityError:
            return jsonify({'status': 'error',
                            'message': 'Username or email already exists.'})
    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form.get('identifier', '').strip()
        password   = request.form.get('password', '')
        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE email=? OR username=?',
            (identifier, identifier)
        ).fetchone()
        conn.close()
        if user and ws.check_password_hash(user['password'], password):
            session['user_id']  = user['id']
            session['username'] = user['username']
            session['email']    = user['email']
            return jsonify({'status': 'success',
                            'message': f'✅ Welcome back, {user["username"]}!'})
        return jsonify({'status': 'error',
                        'message': '❌ Invalid credentials. Please try again.'})
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('👋 Logged out successfully.', 'success')
    return redirect(url_for('home'))


# ── dashboard ─────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    conn  = get_db()
    preds = conn.execute(
        'SELECT * FROM predictions WHERE user_id=? ORDER BY created_at DESC LIMIT 10',
        (session['user_id'],)
    ).fetchall()
    files = conn.execute(
        'SELECT * FROM uploaded_files WHERE user_id=? ORDER BY uploaded_at DESC LIMIT 5',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    return render_template('dashboard.html', predictions=preds, files=files)


# ── profile ───────────────────────────────────────────────────
@app.route('/profile')
@login_required
def profile():
    conn  = get_db()
    user  = conn.execute('SELECT * FROM users WHERE id=?', (session['user_id'],)).fetchone()
    preds = conn.execute(
        'SELECT * FROM predictions WHERE user_id=? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()
    files = conn.execute(
        'SELECT * FROM uploaded_files WHERE user_id=?', (session['user_id'],)
    ).fetchall()
    conn.close()
    preds_list = [dict(p) for p in preds]
    return render_template('profile.html',
                           user=user, predictions=preds,
                           files=files,
                           predictions_json=json.dumps(preds_list))


# ── CSV upload ────────────────────────────────────────────────
@app.route('/upload_csv', methods=['POST'])
@login_required
def upload_csv():
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': 'No file selected.'})
    f = request.files['file']
    if not f.filename or not f.filename.lower().endswith('.csv'):
        return jsonify({'status': 'error', 'message': 'Please upload a valid .CSV file.'})

    fname = f'u{session["user_id"]}_{datetime.now().strftime("%Y%m%d%H%M%S")}.csv'
    fpath = os.path.join(UPLOAD_FOLDER, fname)
    f.save(fpath)

    try:
        df = load_and_clean(fpath)
        rows = len(df)
        cols_list    = df.columns.tolist()
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

        # Improved product column detection for Pandas 3.0+
        products = []
        n_rows = len(df)
        
        for col in cols_list:
            unique_ratio = df[col].nunique() / n_rows
            col_lower = col.lower()
            
            # String/text columns
            if df[col].dtype == 'object' or df[col].dtype.name == 'string':
                products = df[col].dropna().astype(str).unique().tolist()[:60]
                break
            
            # Numeric but low cardinality (<5% unique = categorical)
            elif unique_ratio < 0.05 and df[col].nunique() <= 50:
                products = df[col].dropna().astype(str).unique().tolist()[:60]
                break
            
            # Column name heuristics
            elif any(kw in col_lower for kw in ['product', 'item', 'name', 'category', 'type']):
                products = df[col].dropna().astype(str).unique().tolist()[:60]
                break
        
        # Fallback: first column with reasonable cardinality
        if not products:
            col = cols_list[0]
            products = df[col].dropna().astype(str).unique().tolist()[:30]

        conn = get_db()
        conn.execute(
            'INSERT INTO uploaded_files (user_id,filename,rows,columns) VALUES (?,?,?,?)',
            (session['user_id'], fname, rows, len(cols_list))
        )
        conn.commit()
        conn.close()

        preview = df.head(10).to_dict('records')
        for row in preview:
            for k, v in row.items():
                if isinstance(v, (np.integer,)):  row[k] = int(v)
                elif isinstance(v, (np.floating,)): row[k] = float(v)
                elif isinstance(v, float) and np.isnan(v): row[k] = None

        return jsonify({
            'status': 'success',
            'message': f'✅ File uploaded! {rows} rows · {len(cols_list)} columns.',
            'filename': fname, 'rows': rows,
            'columns': cols_list, 'numeric_columns': numeric_cols,
            'products': products, 'preview': preview
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Error reading CSV: {e}'})


# ── prediction ────────────────────────────────────────────────
@app.route('/predict', methods=['POST'])
@login_required
def predict():
    data = request.json or {}
    filename    = data.get('filename')
    product_col = data.get('product_col')
    product_name= data.get('product_name')
    target_col  = data.get('target_col')
    model_type  = data.get('model_type', 'linear')

    if not all([filename, product_col, product_name, target_col]):
        return jsonify({'status': 'error', 'message': 'Missing required parameters.'})

    fpath = os.path.join(UPLOAD_FOLDER, filename)
    if not os.path.exists(fpath):
        return jsonify({'status': 'error', 'message': 'File not found. Please re-upload.'})

    try:
        df = load_and_clean(fpath)
        if target_col not in df.select_dtypes(include=[np.number]).columns:
            return jsonify({'status': 'error',
                            'message': f'Target column "{target_col}" must be numeric.'})

        X, y, feature_cols = get_features_and_target(
            df, product_col, product_name, target_col)
        # Run selected model
        model, metrics = train_model(X, y, model_type)
        future_pred = forecast_next(model, X)
        
        # Run alternative model for comparison
        alt_model_type = 'random_forest' if model_type == 'linear' else 'linear'
        alt_model, alt_metrics = train_model(X, y, alt_model_type)
        alt_future_pred = forecast_next(alt_model, X)
        
        avg_demand  = float(np.mean(y))
        all_pred    = model.predict(X).tolist()
        alt_all_pred = alt_model.predict(X).tolist()
        labels      = [str(i + 1) for i in range(len(y))]
        ma          = moving_average(y.tolist())
        recommendation, rec_class = inventory_recommendation(future_pred, avg_demand)
        
        # Comparison data
        model_comparison = [
            {'model': model_type.title(), 'r2': metrics['r2'], 'mae': metrics['mae'], 'rmse': metrics['rmse'], 'pred': future_pred},
            {'model': alt_model_type.replace('_', ' ').title(), 'r2': alt_metrics['r2'], 'mae': alt_metrics['mae'], 'rmse': alt_metrics['rmse'], 'pred': alt_future_pred}
        ]

        chart_data = json.dumps({'labels': labels, 'actual': y.tolist(), 'predicted': all_pred})
        conn = get_db()
        conn.execute(
            '''INSERT INTO predictions
               (user_id,product_name,predicted_demand,avg_demand,model_used,mae,rmse,r2,chart_data)
               VALUES (?,?,?,?,?,?,?,?,?)''',
            (session['user_id'], product_name,
             round(future_pred, 4), round(avg_demand, 4),
             model_type, round(metrics['mae'], 4),
             round(metrics['rmse'], 4), round(metrics['r2'], 4), chart_data)
        )
        conn.commit()
        conn.close()

        # Confidence intervals (±1 RMSE)
        ci_upper = [p + metrics['rmse'] for p in all_pred]
        ci_lower = [max(0, p - metrics['rmse']) for p in all_pred]
        
        return jsonify({
            'status': 'success', 'product': product_name,
            'predicted_demand': round(future_pred, 2),
            'avg_demand':       round(avg_demand, 2),
            'mae':              round(metrics['mae'], 4),
            'rmse':             round(metrics['rmse'], 4),
            'r2':               round(metrics['r2'], 4),
            'model':            model_type,
            'recommendation':   recommendation,
            'rec_class':        rec_class,
            'reorder_point':    round(future_pred * 1.2, 2),
            'safety_stock':     round(future_pred * 0.3, 2),
            'chart_labels':     labels,
            'actual':           [float(v) for v in y],
            'predicted':        [float(v) for v in all_pred],
            'ci_upper':         ci_upper,
            'ci_lower':         ci_lower,
            'alt_predicted':    [float(v) for v in alt_all_pred],
            'model_comparison': model_comparison,
            'moving_avg':       ma,
            'feature_cols':     feature_cols
        })

    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Prediction error: {e}'})


@app.route('/export-predictions')
@login_required
def export_predictions():
    conn = get_db()
    preds = conn.execute(
        'SELECT * FROM predictions WHERE user_id=? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    
    if not preds:
        flash('No predictions to export.', 'warning')
        return redirect(url_for('dashboard'))
    
    df = pd.DataFrame([
        {
            'Product': p['product_name'],
            'Predicted_Demand': p['predicted_demand'],
            'Avg_Demand': p['avg_demand'],
            'Model': p['model_used'],
            'MAE': p['mae'],
            'RMSE': p['rmse'],
            'R2_Score': p['r2'],
            'Date': p['created_at']
        }
        for p in preds
    ])
    
    filename = f"retailai_predictions_{session['username']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return send_file(
        io.BytesIO(df.to_csv(index=False).encode()),
        as_attachment=True,
        download_name=filename,
        mimetype='text/csv'
    )


# ── sample CSV ────────────────────────────────────────────────
@app.route('/generate_sample_csv')
def generate_sample_csv():
    path = 'dataset/sample_retail_data.csv'
    if not os.path.exists(path):
        _build_sample_csv(path)
    return send_file(path, as_attachment=True, download_name='sample_retail_data.csv')


def _build_sample_csv(path):
    np.random.seed(42)
    products = ['Rice', 'Wheat', 'Sugar', 'Salt', 'Cooking Oil',
                'Soap', 'Shampoo', 'Biscuits', 'Milk', 'Tea Powder']
    rows = []
    for p in products:
        base = np.random.randint(150, 400)
        for month in range(1, 13):
            for week in range(1, 5):
                sales  = max(10, int(base + month * 8 + np.random.normal(0, 25)))
                demand = max(10, int(sales * np.random.uniform(1.0, 1.25)))
                rows.append({
                    'Product': p, 'Month': month, 'Week': week,
                    'Price':   round(np.random.uniform(10, 250), 2),
                    'Stock':   np.random.randint(50, 400),
                    'Sales':   sales, 'Demand': demand
                })
    pd.DataFrame(rows).to_csv(path, index=False)


# ── error handlers ────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


# ── run ───────────────────────────────────────────────────────
if __name__ == '__main__':
    _build_sample_csv('dataset/sample_retail_data.csv')
    print('\n' + '=' * 55)
    print('  RetailAI — AI Supply & Demand Prediction System')
    print('  Open in browser:  http://127.0.0.1:5000')
    print('=' * 55 + '\n')
    app.run(debug=True, port=5000)
