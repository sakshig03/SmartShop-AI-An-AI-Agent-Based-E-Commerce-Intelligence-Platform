"""
SmartShop AI — Tool 3: Price Forecast LSTM Model
=================================================
Algorithm: LSTM (Sequential Deep Learning)
Forecasts future price trends over 7-30 day horizon based on historical price series.
Saves model & scalers to `models/price_forecast/`.
"""

import os
import sqlite3
import joblib
import numpy as np
import pandas as pd

from sklearn.preprocessing import MinMaxScaler
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
DB_PATH = os.path.join(BASE_DIR, "database", "smartshop.db")
MODEL_SAVE_PATH = os.path.join(SCRIPT_DIR, "lstm_model.h5")
SCALER_SAVE_PATH = os.path.join(SCRIPT_DIR, "scaler.pkl")

LOOKBACK_DAYS = 14
FORECAST_DAYS = 7

def create_sequences(df, lookback=14):
    X, y = [], []
    for pid, group in df.groupby('product_id'):
        prices = group['price'].values
        if len(prices) > lookback:
            for i in range(len(prices) - lookback):
                X.append(prices[i:i + lookback])
                y.append(prices[i + lookback])
    return np.array(X), np.array(y)

def train_lstm_model():
    print("=" * 60)
    print("  Phase 5 — ML Models: Train LSTM Price Forecaster")
    print("=" * 60)

    print(f"📖 Loading price history from SQLite database: {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM price_history ORDER BY product_id, date", conn)
    conn.close()

    print(f"  Loaded {len(df):,} price history records across {df['product_id'].nunique():,} products.")

    # Scaler
    scaler = MinMaxScaler(feature_range=(0, 1))
    df['price_scaled'] = scaler.fit_transform(df[['price']])

    # Create Sequences
    X, y = create_sequences(df, lookback=LOOKBACK_DAYS)
    print(f"  Generated {len(X):,} sequences of window size {LOOKBACK_DAYS}.")

    if len(X) == 0:
        print("⚠️ Not enough data for sequence creation. Exiting.")
        return

    # Reshape for LSTM [samples, time_steps, features]
    X = X.reshape((X.shape[0], X.shape[1], 1))

    # Split
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]

    # Build LSTM Model
    model = Sequential([
        LSTM(64, return_sequences=True, input_shape=(LOOKBACK_DAYS, 1)),
        Dropout(0.2),
        LSTM(32, return_sequences=False),
        Dropout(0.2),
        Dense(16, activation='relu'),
        Dense(1)
    ])

    model.compile(optimizer='adam', loss='mean_squared_error', metrics=['mae'])

    print("🚀 Training LSTM Model for 5 epochs...")
    history = model.fit(
        X_train, y_train,
        epochs=5,
        batch_size=128,
        validation_data=(X_test, y_test),
        verbose=1
    )

    # Evaluate
    test_loss, test_mae = model.evaluate(X_test, y_test, verbose=0)
    print(f"\n📊 LSTM Model Performance:")
    print(f"   Test MSE Loss: {test_loss:.6f}")
    print(f"   Test MAE:      {test_mae:.6f}")

    os.makedirs(SCRIPT_DIR, exist_ok=True)
    model.save(MODEL_SAVE_PATH)
    joblib.dump(scaler, SCALER_SAVE_PATH)

    print(f"\n💾 Saved LSTM Model to: {MODEL_SAVE_PATH}")
    print(f"💾 Saved Scaler to: {SCALER_SAVE_PATH}")
    print(f"{'=' * 60}\n")
    return model

if __name__ == "__main__":
    train_lstm_model()
