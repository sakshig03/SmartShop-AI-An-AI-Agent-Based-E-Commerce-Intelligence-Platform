"""
SmartShop AI — Tool 4: Good Deal Classification Model
=====================================================
Algorithm: XGBoost Classifier
Classifies products into: Good Deal (2), Average (1), Overpriced (0)
Saves model to `models/good_deal/good_deal_model.pkl`.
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
from sklearn.metrics import classification_report, accuracy_score, f1_score
import xgboost as xgb

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
DB_PATH = os.path.join(BASE_DIR, "database", "smartshop.db")
MODEL_SAVE_PATH = os.path.join(SCRIPT_DIR, "good_deal_model.pkl")

def train_good_deal_classifier():
    print("=" * 60)
    print("  Phase 5 — ML Models: Train XGBoost Good Deal Classifier")
    print("=" * 60)

    print(f"📖 Loading data from SQLite database: {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM products WHERE deal_label IS NOT NULL", conn)
    conn.close()

    print(f"  Total records: {len(df):,}")

    cat_cols = ['platform', 'category', 'subcategory', 'brand']
    num_cols = ['price', 'mrp', 'discount_pct', 'rating', 'num_reviews', 'price_zscore', 'price_to_subcat_mean_ratio']

    for col in num_cols:
        if col in df.columns:
            df[col] = df[col].fillna(0)
        else:
            df[col] = 0

    X = df[cat_cols + num_cols]
    y = df['deal_label'].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat_cols),
            ('num', StandardScaler(), num_cols)
        ]
    )

    model_pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('classifier', xgb.XGBClassifier(
            n_estimators=120,
            learning_rate=0.1,
            max_depth=6,
            random_state=42,
            n_jobs=-1
        ))
    ])

    print("🚀 Training XGBoost Classifier...")
    model_pipeline.fit(X_train, y_train)

    y_pred = model_pipeline.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')

    print(f"\n📊 Good Deal Classifier Performance:")
    print(f"   Accuracy: {acc * 100:.2f}%")
    print(f"   F1-Score: {f1:.4f}")
    print("\nDetailed Classification Report:")
    target_names = ['Overpriced (0)', 'Average (1)', 'Good Deal (2)']
    print(classification_report(y_test, y_pred, target_names=target_names))

    os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
    joblib.dump(model_pipeline, MODEL_SAVE_PATH)

    print(f"💾 Saved Good Deal Model to: {MODEL_SAVE_PATH}")
    print(f"{'=' * 60}\n")
    return model_pipeline

if __name__ == "__main__":
    train_good_deal_classifier()
