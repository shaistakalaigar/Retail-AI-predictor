"""
RetailAI — Machine Learning Prediction Module
Handles data preprocessing, model training, and demand forecasting.
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')


def load_and_clean(filepath):
    """Load CSV and perform basic cleaning."""
    df = pd.read_csv(filepath)
    # Drop fully empty columns
    df.dropna(axis=1, how='all', inplace=True)
    # Fill numeric NAs with median
    num_cols = df.select_dtypes(include=[np.number]).columns
    for col in num_cols:
        df[col].fillna(df[col].median(), inplace=True)
    # Fill object NAs with mode
    obj_cols = df.select_dtypes(include=[object]).columns
    for col in obj_cols:
        if df[col].isnull().any():
            df[col].fillna(df[col].mode()[0], inplace=True)
    return df


def get_features_and_target(df, product_col, product_name, target_col):
    """Filter by product and prepare X, y."""
    filtered = df[df[product_col].astype(str) == str(product_name)].copy()
    if len(filtered) < 4:
        filtered = df.copy()

    numeric_cols = filtered.select_dtypes(include=[np.number]).columns.tolist()
    feature_cols = [c for c in numeric_cols if c != target_col]

    if not feature_cols:
        filtered['__time__'] = range(len(filtered))
        feature_cols = ['__time__']

    X = filtered[feature_cols].values
    y = filtered[target_col].values
    return X, y, feature_cols


def train_model(X, y, model_type='linear'):
    """Train the selected ML model and return metrics."""
    if len(X) < 4:
        X_train, X_test, y_train, y_test = X, X, y, y
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42)

    if model_type == 'random_forest':
        model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    else:
        model = LinearRegression()

    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    metrics = {
        'mae': float(mean_absolute_error(y_test, y_pred)),
        'rmse': float(np.sqrt(mean_squared_error(y_test, y_pred))),
        'r2': float(r2_score(y_test, y_pred))
    }
    return model, metrics


def forecast_next(model, X):
    """Predict next period demand (last row * 1.05 adjustment)."""
    last = X[-1:].copy()
    last = last * 1.05
    return float(model.predict(last)[0])


def moving_average(series, window=3):
    """Compute moving average for trend chart."""
    result = []
    for i in range(len(series)):
        start = max(0, i - window + 1)
        result.append(float(np.mean(series[start:i+1])))
    return result


def inventory_recommendation(predicted, avg_demand):
    """Return recommendation text and class based on prediction vs avg."""
    if predicted > avg_demand * 1.15:
        return ("📈 HIGH DEMAND expected next period. "
                "Increase procurement by 20–30% immediately to avoid stockouts.", "danger")
    elif predicted < avg_demand * 0.85:
        return ("📉 LOW DEMAND expected next period. "
                "Reduce orders and clear existing inventory to prevent deadstock.", "warning")
    else:
        return ("✅ STABLE DEMAND expected. "
                "Maintain current inventory levels with minor adjustments.", "success")
