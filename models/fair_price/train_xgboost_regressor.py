"""
SmartShop AI — Tool 2: Fair Price Prediction Model
===================================================
Algorithm: XGBoost Regressor
Predicts fair market price based on category, brand, and product specs.
Saves model to `models/fair_price/fair_price_model.pkl`.
"""

import os
import sqlite3
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
DB_PATH = os.path.join(BASE_DIR, "database", "smartshop.db")
MODEL_SAVE_PATH = os.path.join(SCRIPT_DIR, "fair_price_model.pkl")

def train_fair_price_model():
    print("=" * 60)
    print("  Phase 5 — ML Models: Train XGBoost Fair Price Regressor")
    print("=" * 60)

    print(f"📖 Loading data from SQLite database: {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM products WHERE price IS NOT NULL AND price > 0", conn)
    conn.close()

    print(f"  Total records: {len(df):,}")

    # Feature selection
    cat_cols = ['platform', 'category', 'subcategory', 'brand']
    num_cols = ['rating', 'discount_pct', 'ram_gb', 'storage_gb', 'screen_size_inches', 'battery_mah', 'battery_life_hours', 'power_watts', 'volume_ml']

    # Ensure num_cols filled with 0 for model training
    for col in num_cols:
        if col in df.columns:
            df[col] = df[col].fillna(0)
        else:
            df[col] = 0

    X = df[cat_cols + num_cols]
    y = np.log1p(df['price'])  # Log transform price for better stability

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat_cols),
            ('num', StandardScaler(), num_cols)
        ]
    )

    model_pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', xgb.XGBRegressor(
            n_estimators=150,
            learning_rate=0.08,
            max_depth=7,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            n_jobs=-1
        ))
    ])

    print("🚀 Training XGBoost Regressor model...")
    model_pipeline.fit(X_train, y_train)

    # Evaluation
    y_pred_log = model_pipeline.predict(X_test)
    y_pred = np.expm1(y_pred_log)
    y_true = np.expm1(y_test)

    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)

    print(f"\n📊 Fair Price Regressor Performance:")
    print(f"   MAE:  ₹{mae:,.2f}")
    print(f"   RMSE: ₹{rmse:,.2f}")
    print(f"   R² Score: {r2:.4f}")

    # Save model pipeline
    os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
    joblib.dump(model_pipeline, MODEL_SAVE_PATH)

    print(f"\n💾 Saved Fair Price Model to: {MODEL_SAVE_PATH}")
    print(f"{'=' * 60}\n")
    return model_pipeline

if __name__ == "__main__":
    train_fair_price_model()
