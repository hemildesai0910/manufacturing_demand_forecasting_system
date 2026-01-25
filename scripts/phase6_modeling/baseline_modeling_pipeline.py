"""
Manufacturing Demand Forecasting - Baseline Modeling Pipeline
Phase 6: Train, Evaluate, and Select Champion Model

This script trains multiple forecasting models and selects the best performer.

Author: Data Science Team
Date: 2026-01-25
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
import xgboost as xgb
import pickle
import os
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("BASELINE MODELING PIPELINE - PHASE 6")
print("="*80)
print("Purpose: Train and evaluate demand forecasting models")
print("="*80)

# ============================================================================
# CONFIGURATION
# ============================================================================

FEATURES_DIR = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/data/features"
MODELS_DIR = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/models"
os.makedirs(MODELS_DIR, exist_ok=True)

# ============================================================================
# STEP 1: LOAD FEATURE DATASETS
# ============================================================================

print("\n[Step 1/10] Loading feature datasets...")

train_df = pd.read_csv(f"{FEATURES_DIR}/train_features_h30.csv")
val_df = pd.read_csv(f"{FEATURES_DIR}/val_features_h30.csv")
test_df = pd.read_csv(f"{FEATURES_DIR}/test_features_h30.csv")

print(f"   ✓ Train: {len(train_df):,} rows")
print(f"   ✓ Val:   {len(val_df):,} rows")
print(f"   ✓ Test:  {len(test_df):,} rows")

# Separate features and target
feature_cols = [col for col in train_df.columns if col not in ['sku_id', 'date', 'target']]

X_train = train_df[feature_cols]
y_train = train_df['target']

X_val = val_df[feature_cols]
y_val = val_df['target']

X_test = test_df[feature_cols]
y_test = test_df['target']

print(f"   ✓ Features: {len(feature_cols)}")

# ============================================================================
# STEP 2: DEFINE EVALUATION METRICS
# ============================================================================

print("\n[Step 2/10] Defining evaluation metrics...")

def calculate_metrics(y_true, y_pred, model_name="Model"):
    """Calculate MAE, RMSE, MAPE"""
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    
    # MAPE (avoid division by zero)
    mask = y_true != 0
    mape = np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100 if mask.sum() > 0 else 0
    
    return {
        'Model': model_name,
        'MAE': mae,
        'RMSE': rmse,
        'MAPE': mape
    }

print("   ✓ Metrics defined: MAE, RMSE, MAPE")

# ============================================================================
# STEP 3: BASELINE MODEL 1 - NAIVE FORECAST
# ============================================================================

print("\n[Step 3/10] Training Baseline 1: Naive Forecast...")

# Naive forecast: Use lag_30d as prediction (demand 30 days ago)
y_pred_naive_val = val_df['demand_lag_30d'].values
y_pred_naive_test = test_df['demand_lag_30d'].values

metrics_naive_val = calculate_metrics(y_val, y_pred_naive_val, "Naive (Validation)")
metrics_naive_test = calculate_metrics(y_test, y_pred_naive_test, "Naive (Test)")

print(f"   Validation - MAE: {metrics_naive_val['MAE']:.2f}, RMSE: {metrics_naive_val['RMSE']:.2f}, MAPE: {metrics_naive_val['MAPE']:.2f}%")
print(f"   Test       - MAE: {metrics_naive_test['MAE']:.2f}, RMSE: {metrics_naive_test['RMSE']:.2f}, MAPE: {metrics_naive_test['MAPE']:.2f}%")

# ============================================================================
# STEP 4: BASELINE MODEL 2 - MOVING AVERAGE
# ============================================================================

print("\n[Step 4/10] Training Baseline 2: Moving Average...")

# Moving average: Use 30-day MA as prediction
y_pred_ma_val = val_df['demand_ma_30d'].values
y_pred_ma_test = test_df['demand_ma_30d'].values

metrics_ma_val = calculate_metrics(y_val, y_pred_ma_val, "Moving Avg (Validation)")
metrics_ma_test = calculate_metrics(y_test, y_pred_ma_test, "Moving Avg (Test)")

print(f"   Validation - MAE: {metrics_ma_val['MAE']:.2f}, RMSE: {metrics_ma_val['RMSE']:.2f}, MAPE: {metrics_ma_val['MAPE']:.2f}%")
print(f"   Test       - MAE: {metrics_ma_test['MAE']:.2f}, RMSE: {metrics_ma_test['RMSE']:.2f}, MAPE: {metrics_ma_test['MAPE']:.2f}%")

# ============================================================================
# STEP 5: BASELINE MODEL 3 - SEASONAL NAIVE
# ============================================================================

print("\n[Step 5/10] Training Baseline 3: Seasonal Naive...")

# Seasonal naive: Use lag_7d (weekly seasonality from EDA)
y_pred_seasonal_val = val_df['demand_lag_7d'].values
y_pred_seasonal_test = test_df['demand_lag_7d'].values

metrics_seasonal_val = calculate_metrics(y_val, y_pred_seasonal_val, "Seasonal Naive (Validation)")
metrics_seasonal_test = calculate_metrics(y_test, y_pred_seasonal_test, "Seasonal Naive (Test)")

print(f"   Validation - MAE: {metrics_seasonal_val['MAE']:.2f}, RMSE: {metrics_seasonal_val['RMSE']:.2f}, MAPE: {metrics_seasonal_val['MAPE']:.2f}%")
print(f"   Test       - MAE: {metrics_seasonal_test['MAE']:.2f}, RMSE: {metrics_seasonal_test['RMSE']:.2f}, MAPE: {metrics_seasonal_test['MAPE']:.2f}%")

# ============================================================================
# STEP 6: ML MODEL 1 - LINEAR REGRESSION
# ============================================================================

print("\n[Step 6/10] Training ML Model 1: Linear Regression...")

lr_model = LinearRegression()
lr_model.fit(X_train, y_train)

y_pred_lr_val = lr_model.predict(X_val)
y_pred_lr_test = lr_model.predict(X_test)

# Clip negative predictions to 0
y_pred_lr_val = np.maximum(y_pred_lr_val, 0)
y_pred_lr_test = np.maximum(y_pred_lr_test, 0)

metrics_lr_val = calculate_metrics(y_val, y_pred_lr_val, "Linear Regression (Validation)")
metrics_lr_test = calculate_metrics(y_test, y_pred_lr_test, "Linear Regression (Test)")

print(f"   Validation - MAE: {metrics_lr_val['MAE']:.2f}, RMSE: {metrics_lr_val['RMSE']:.2f}, MAPE: {metrics_lr_val['MAPE']:.2f}%")
print(f"   Test       - MAE: {metrics_lr_test['MAE']:.2f}, RMSE: {metrics_lr_test['RMSE']:.2f}, MAPE: {metrics_lr_test['MAPE']:.2f}%")

# Save model
with open(f"{MODELS_DIR}/linear_regression.pkl", 'wb') as f:
    pickle.dump(lr_model, f)
print("   ✓ Model saved")

# ============================================================================
# STEP 7: ML MODEL 2 - RANDOM FOREST
# ============================================================================

print("\n[Step 7/10] Training ML Model 2: Random Forest...")

rf_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_split=20,
    min_samples_leaf=10,
    random_state=42,
    n_jobs=-1
)
rf_model.fit(X_train, y_train)

y_pred_rf_val = rf_model.predict(X_val)
y_pred_rf_test = rf_model.predict(X_test)

metrics_rf_val = calculate_metrics(y_val, y_pred_rf_val, "Random Forest (Validation)")
metrics_rf_test = calculate_metrics(y_test, y_pred_rf_test, "Random Forest (Test)")

print(f"   Validation - MAE: {metrics_rf_val['MAE']:.2f}, RMSE: {metrics_rf_val['RMSE']:.2f}, MAPE: {metrics_rf_val['MAPE']:.2f}%")
print(f"   Test       - MAE: {metrics_rf_test['MAE']:.2f}, RMSE: {metrics_rf_test['RMSE']:.2f}, MAPE: {metrics_rf_test['MAPE']:.2f}%")

# Save model
with open(f"{MODELS_DIR}/random_forest.pkl", 'wb') as f:
    pickle.dump(rf_model, f)
print("   ✓ Model saved")

# ============================================================================
# STEP 8: ML MODEL 3 - XGBOOST
# ============================================================================

print("\n[Step 8/10] Training ML Model 3: XGBoost...")

xgb_model = xgb.XGBRegressor(
    n_estimators=100,
    max_depth=6,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    n_jobs=-1
)
xgb_model.fit(X_train, y_train)

y_pred_xgb_val = xgb_model.predict(X_val)
y_pred_xgb_test = xgb_model.predict(X_test)

# Clip negative predictions
y_pred_xgb_val = np.maximum(y_pred_xgb_val, 0)
y_pred_xgb_test = np.maximum(y_pred_xgb_test, 0)

metrics_xgb_val = calculate_metrics(y_val, y_pred_xgb_val, "XGBoost (Validation)")
metrics_xgb_test = calculate_metrics(y_test, y_pred_xgb_test, "XGBoost (Test)")

print(f"   Validation - MAE: {metrics_xgb_val['MAE']:.2f}, RMSE: {metrics_xgb_val['RMSE']:.2f}, MAPE: {metrics_xgb_val['MAPE']:.2f}%")
print(f"   Test       - MAE: {metrics_xgb_test['MAE']:.2f}, RMSE: {metrics_xgb_test['RMSE']:.2f}, MAPE: {metrics_xgb_test['MAPE']:.2f}%")

# Save model
xgb_model.save_model(f"{MODELS_DIR}/xgboost.json")
print("   ✓ Model saved")

# ============================================================================
# STEP 9: MODEL COMPARISON
# ============================================================================

print("\n[Step 9/10] Comparing all models...")

# Compile results
results = pd.DataFrame([
    metrics_naive_val, metrics_naive_test,
    metrics_ma_val, metrics_ma_test,
    metrics_seasonal_val, metrics_seasonal_test,
    metrics_lr_val, metrics_lr_test,
    metrics_rf_val, metrics_rf_test,
    metrics_xgb_val, metrics_xgb_test
])

# Save results
results.to_csv(f"{MODELS_DIR}/model_comparison.csv", index=False)

print("\n" + "="*80)
print("MODEL COMPARISON - VALIDATION SET")
print("="*80)
val_results = results[results['Model'].str.contains('Validation')]
print(val_results.to_string(index=False))

print("\n" + "="*80)
print("MODEL COMPARISON - TEST SET")
print("="*80)
test_results = results[results['Model'].str.contains('Test')]
print(test_results.to_string(index=False))

# ============================================================================
# STEP 10: SELECT CHAMPION MODEL
# ============================================================================

print("\n[Step 10/10] Selecting champion model...")

# Find best model based on validation MAE
best_val_model = val_results.loc[val_results['MAE'].idxmin()]
print(f"\n🏆 CHAMPION MODEL: {best_val_model['Model']}")
print(f"   Validation MAE: {best_val_model['MAE']:.2f}")
print(f"   Validation RMSE: {best_val_model['RMSE']:.2f}")
print(f"   Validation MAPE: {best_val_model['MAPE']:.2f}%")

# Get corresponding test performance
champion_name = best_val_model['Model'].replace(' (Validation)', '')
test_performance = test_results[test_results['Model'].str.contains(champion_name)]
if len(test_performance) > 0:
    print(f"\n   Test MAE: {test_performance.iloc[0]['MAE']:.2f}")
    print(f"   Test RMSE: {test_performance.iloc[0]['RMSE']:.2f}")
    print(f"   Test MAPE: {test_performance.iloc[0]['MAPE']:.2f}%")

# Save champion model info
champion_info = {
    'model_name': champion_name,
    'validation_mae': best_val_model['MAE'],
    'validation_rmse': best_val_model['RMSE'],
    'validation_mape': best_val_model['MAPE'],
    'test_mae': test_performance.iloc[0]['MAE'] if len(test_performance) > 0 else None,
    'test_rmse': test_performance.iloc[0]['RMSE'] if len(test_performance) > 0 else None,
    'test_mape': test_performance.iloc[0]['MAPE'] if len(test_performance) > 0 else None
}

with open(f"{MODELS_DIR}/champion_model_info.pkl", 'wb') as f:
    pickle.dump(champion_info, f)

print("\n" + "="*80)
print("BASELINE MODELING COMPLETE!")
print("="*80)
print(f"\n✅ Models trained: 6 (3 baseline + 3 ML)")
print(f"✅ Champion selected: {champion_name}")
print(f"✅ Models saved to: {MODELS_DIR}")
print(f"\n📁 Output files:")
print(f"   - model_comparison.csv")
print(f"   - champion_model_info.pkl")
print(f"   - linear_regression.pkl")
print(f"   - random_forest.pkl")
print(f"   - xgboost.json")
print("\n➡️  Ready for production deployment")
print("="*80)
