"""
Manufacturing Demand Forecasting - Inventory Planning Pipeline
Phase 7: Convert Forecasts into Business Decisions

This script generates demand forecasts and converts them into inventory
planning recommendations with safety stock, reorder points, and risk assessment.

Author: Data Science Team
Date: 2026-01-25
"""

import pandas as pd
import numpy as np
import xgboost as xgb
import pickle
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("INVENTORY PLANNING PIPELINE - PHASE 7")
print("="*80)
print("Purpose: Convert demand forecasts into inventory decisions")
print("="*80)

# ============================================================================
# CONFIGURATION
# ============================================================================

MODELS_DIR = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/models"
FEATURES_DIR = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/data/features"
CLEAN_DATA_DIR = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/data/clean"
OUTPUTS_DIR = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/outputs"

# Create output directories
os.makedirs(f"{OUTPUTS_DIR}/forecasts", exist_ok=True)
os.makedirs(f"{OUTPUTS_DIR}/decisions", exist_ok=True)

# Operational parameters
FORECAST_HORIZON_WEEKS = 8  # 8 weeks forward
SERVICE_LEVEL = 0.95  # 95% service level target
Z_SCORE = 1.65  # Z-score for 95% service level (one-tailed)

print(f"\n📊 CONFIGURATION:")
print(f"   Forecast Horizon: {FORECAST_HORIZON_WEEKS} weeks")
print(f"   Service Level: {SERVICE_LEVEL*100}%")
print(f"   Z-Score: {Z_SCORE}")

# ============================================================================
# STEP 1: LOAD CHAMPION MODEL AND DATA
# ============================================================================

print("\n[Step 1/12] Loading champion model and data...")

# Load XGBoost model
xgb_model = xgb.XGBRegressor()
xgb_model.load_model(f"{MODELS_DIR}/xgboost.json")
print("   ✓ Loaded XGBoost champion model")

# Load test features (most recent data for forecasting)
test_df = pd.read_csv(f"{FEATURES_DIR}/test_features_h30.csv")
print(f"   ✓ Loaded test features: {len(test_df):,} rows")

# Load product master for operational data
products_df = pd.read_csv(f"{CLEAN_DATA_DIR}/product_master_clean.csv")
print(f"   ✓ Loaded product master: {len(products_df)} products")

# ============================================================================
# STEP 2: GENERATE DEMAND FORECASTS
# ============================================================================

print("\n[Step 2/12] Generating demand forecasts...")

# Prepare features for prediction
feature_cols = [col for col in test_df.columns if col not in ['sku_id', 'date', 'target']]
X_test = test_df[feature_cols]

# Generate predictions
test_df['forecast_demand'] = xgb_model.predict(X_test)
test_df['forecast_demand'] = np.maximum(test_df['forecast_demand'], 0)  # No negative forecasts

# Convert date column
test_df['date'] = pd.to_datetime(test_df['date'])

# Get latest date per SKU for forecasting
latest_forecasts = test_df.sort_values('date').groupby('sku_id', group_keys=False).tail(1).reset_index(drop=True)

print(f"   ✓ Generated forecasts for {len(latest_forecasts)} SKUs")
print(f"   ✓ Forecast period: {latest_forecasts['date'].min()} to {latest_forecasts['date'].max()}")

# ============================================================================
# STEP 3: CALCULATE DEMAND STATISTICS
# ============================================================================

print("\n[Step 3/12] Calculating demand statistics...")

# Calculate historical demand statistics per SKU
demand_stats = test_df.groupby('sku_id').agg({
    'target': ['mean', 'std', 'min', 'max']
}).reset_index()
demand_stats.columns = ['sku_id', 'avg_demand', 'std_demand', 'min_demand', 'max_demand']

# Calculate coefficient of variation (CV)
demand_stats['cv'] = demand_stats['std_demand'] / (demand_stats['avg_demand'] + 1)

print(f"   ✓ Calculated demand statistics for {len(demand_stats)} SKUs")
print(f"   ✓ Average CV: {demand_stats['cv'].mean():.2f}")

# ============================================================================
# STEP 4: MERGE OPERATIONAL DATA
# ============================================================================

print("\n[Step 4/12] Merging operational constraints...")

# Merge forecasts with product data
inventory_plan = latest_forecasts[['sku_id', 'date', 'forecast_demand']].copy()
inventory_plan = inventory_plan.merge(
    products_df[['sku_id', 'product_name', 'abc_classification', 'lifecycle_stage', 
                 'unit_cost', 'list_price', 'lead_time_days']],
    on='sku_id', how='left'
)

# Merge demand statistics
inventory_plan = inventory_plan.merge(demand_stats, on='sku_id', how='left')

print(f"   ✓ Merged operational data")

# ============================================================================
# STEP 5: CALCULATE SAFETY STOCK
# ============================================================================

print("\n[Step 5/12] Calculating safety stock...")

# Safety Stock = Z × σ_demand × √(lead_time)
# Where:
# - Z = service level z-score (1.65 for 95%)
# - σ_demand = standard deviation of demand
# - lead_time = lead time in days

inventory_plan['safety_stock'] = (
    Z_SCORE * 
    inventory_plan['std_demand'] * 
    np.sqrt(inventory_plan['lead_time_days'] / 30)  # Convert to monthly
)

# Handle NaN (products with no demand variability)
inventory_plan['safety_stock'] = inventory_plan['safety_stock'].fillna(0)

# Minimum safety stock based on ABC classification
def get_min_safety_stock(row):
    if row['abc_classification'] == 'A':
        return row['avg_demand'] * 0.5
    elif row['abc_classification'] == 'B':
        return row['avg_demand'] * 0.3
    else:
        return row['avg_demand'] * 0.2

inventory_plan['min_safety_stock'] = inventory_plan.apply(get_min_safety_stock, axis=1)

# Use maximum of calculated and minimum safety stock
inventory_plan['safety_stock'] = inventory_plan[['safety_stock', 'min_safety_stock']].max(axis=1)

print(f"   ✓ Safety stock calculated")
print(f"   ✓ Average safety stock: {inventory_plan['safety_stock'].mean():.2f} units")

# ============================================================================
# STEP 6: CALCULATE REORDER POINT (ROP)
# ============================================================================

print("\n[Step 6/12] Calculating reorder points...")

# Reorder Point = (Average Daily Demand × Lead Time) + Safety Stock
inventory_plan['daily_demand'] = inventory_plan['avg_demand'] / 30  # Monthly to daily
inventory_plan['reorder_point'] = (
    inventory_plan['daily_demand'] * inventory_plan['lead_time_days'] +
    inventory_plan['safety_stock']
)

print(f"   ✓ Reorder points calculated")
print(f"   ✓ Average ROP: {inventory_plan['reorder_point'].mean():.2f} units")

# ============================================================================
# STEP 7: CALCULATE ORDER QUANTITY (EOQ-BASED)
# ============================================================================

print("\n[Step 7/12] Calculating order quantities...")

# Simplified EOQ: Order enough for forecast period + safety stock
# Order Quantity = Forecast Demand (8 weeks) + Safety Stock - Current Inventory

# Assume current inventory = 50% of reorder point (conservative)
inventory_plan['current_inventory'] = inventory_plan['reorder_point'] * 0.5

# Order quantity = forecast + safety stock - current inventory
inventory_plan['order_quantity'] = (
    inventory_plan['forecast_demand'] +
    inventory_plan['safety_stock'] -
    inventory_plan['current_inventory']
)

# No negative orders
inventory_plan['order_quantity'] = np.maximum(inventory_plan['order_quantity'], 0)

# Apply MOQ (Minimum Order Quantity) based on ABC class
inventory_plan['moq'] = inventory_plan['abc_classification'].map({
    'A': 100,   # A items: MOQ = 100
    'B': 50,    # B items: MOQ = 50
    'C': 20     # C items: MOQ = 20
})

# Round up to MOQ
inventory_plan['order_quantity'] = np.where(
    inventory_plan['order_quantity'] > 0,
    np.ceil(inventory_plan['order_quantity'] / inventory_plan['moq']) * inventory_plan['moq'],
    0
)

print(f"   ✓ Order quantities calculated")
print(f"   ✓ Total order value: ${(inventory_plan['order_quantity'] * inventory_plan['unit_cost']).sum():,.2f}")

# ============================================================================
# STEP 8: RISK ASSESSMENT
# ============================================================================

print("\n[Step 8/12] Assessing stockout and overstock risks...")

# Stockout risk: Current inventory < Reorder Point
inventory_plan['stockout_risk'] = (
    inventory_plan['current_inventory'] < inventory_plan['reorder_point']
).astype(int)

# Overstock risk: Current inventory > 2 × Average Demand
inventory_plan['overstock_risk'] = (
    inventory_plan['current_inventory'] > (2 * inventory_plan['avg_demand'])
).astype(int)

# High variability risk: CV > 1.0
inventory_plan['high_variability'] = (inventory_plan['cv'] > 1.0).astype(int)

# Calculate risk scores (0-3)
inventory_plan['risk_score'] = (
    inventory_plan['stockout_risk'] +
    inventory_plan['overstock_risk'] +
    inventory_plan['high_variability']
)

print(f"   ✓ Risk assessment complete")
print(f"   ✓ SKUs at stockout risk: {inventory_plan['stockout_risk'].sum()}")
print(f"   ✓ SKUs at overstock risk: {inventory_plan['overstock_risk'].sum()}")
print(f"   ✓ High variability SKUs: {inventory_plan['high_variability'].sum()}")

# ============================================================================
# STEP 9: DECISION LOGIC
# ============================================================================

print("\n[Step 9/12] Applying decision logic...")

def get_action(row):
    """Determine action based on inventory position and risks"""
    if row['stockout_risk'] == 1 and row['abc_classification'] == 'A':
        return 'ORDER NOW - CRITICAL'
    elif row['stockout_risk'] == 1:
        return 'ORDER NOW'
    elif row['current_inventory'] < row['reorder_point'] * 1.2:
        return 'MONITOR CLOSELY'
    elif row['overstock_risk'] == 1:
        return 'REDUCE ORDERS'
    else:
        return 'NO ACTION'

inventory_plan['action'] = inventory_plan.apply(get_action, axis=1)

print(f"   ✓ Decision logic applied")
print(f"\n   Action Summary:")
for action, count in inventory_plan['action'].value_counts().items():
    print(f"     {action}: {count} SKUs")

# ============================================================================
# STEP 10: SCENARIO SIMULATIONS
# ============================================================================

print("\n[Step 10/12] Running scenario simulations...")

# Base scenario (already calculated)
base_scenario = inventory_plan.copy()
base_scenario['scenario'] = 'BASE'

# Scenario 1: High-demand surge (+20%)
surge_scenario = inventory_plan.copy()
surge_scenario['scenario'] = 'DEMAND_SURGE_20%'
surge_scenario['forecast_demand'] = surge_scenario['forecast_demand'] * 1.2
surge_scenario['order_quantity'] = (
    surge_scenario['forecast_demand'] +
    surge_scenario['safety_stock'] -
    surge_scenario['current_inventory']
)
surge_scenario['order_quantity'] = np.maximum(surge_scenario['order_quantity'], 0)
surge_scenario['order_quantity'] = np.where(
    surge_scenario['order_quantity'] > 0,
    np.ceil(surge_scenario['order_quantity'] / surge_scenario['moq']) * surge_scenario['moq'],
    0
)

# Scenario 2: Supply delay (+50% lead time)
delay_scenario = inventory_plan.copy()
delay_scenario['scenario'] = 'SUPPLY_DELAY_50%'
delay_scenario['lead_time_days'] = delay_scenario['lead_time_days'] * 1.5
delay_scenario['reorder_point'] = (
    delay_scenario['daily_demand'] * delay_scenario['lead_time_days'] +
    delay_scenario['safety_stock']
)
delay_scenario['stockout_risk'] = (
    delay_scenario['current_inventory'] < delay_scenario['reorder_point']
).astype(int)

# Combine scenarios
all_scenarios = pd.concat([base_scenario, surge_scenario, delay_scenario], ignore_index=True)

print(f"   ✓ Scenarios generated:")
print(f"     - BASE: Current conditions")
print(f"     - DEMAND_SURGE_20%: +20% demand increase")
print(f"     - SUPPLY_DELAY_50%: +50% lead time increase")

# ============================================================================
# STEP 11: PERSIST OUTPUTS
# ============================================================================

print("\n[Step 11/12] Persisting outputs...")

# Save forecasts
forecast_output = latest_forecasts[['sku_id', 'date', 'forecast_demand', 'target']].copy()
forecast_output['forecast_date'] = datetime.now().strftime('%Y-%m-%d')
forecast_output.to_csv(f"{OUTPUTS_DIR}/forecasts/demand_forecast_phase7.csv", index=False)
print(f"   ✓ Saved: {OUTPUTS_DIR}/forecasts/demand_forecast_phase7.csv")

# Save base inventory plan
inventory_plan.to_csv(f"{OUTPUTS_DIR}/decisions/inventory_plan_phase7.csv", index=False)
print(f"   ✓ Saved: {OUTPUTS_DIR}/decisions/inventory_plan_phase7.csv")

# Save all scenarios
all_scenarios.to_csv(f"{OUTPUTS_DIR}/decisions/scenario_analysis_phase7.csv", index=False)
print(f"   ✓ Saved: {OUTPUTS_DIR}/decisions/scenario_analysis_phase7.csv")

# Save high-priority actions
priority_actions = inventory_plan[
    inventory_plan['action'].isin(['ORDER NOW - CRITICAL', 'ORDER NOW'])
].sort_values('risk_score', ascending=False)
priority_actions.to_csv(f"{OUTPUTS_DIR}/decisions/priority_orders_phase7.csv", index=False)
print(f"   ✓ Saved: {OUTPUTS_DIR}/decisions/priority_orders_phase7.csv")

# ============================================================================
# STEP 12: EXECUTIVE SUMMARY
# ============================================================================

print("\n[Step 12/12] Generating executive summary...")

summary = {
    'total_skus': len(inventory_plan),
    'critical_orders': len(inventory_plan[inventory_plan['action'] == 'ORDER NOW - CRITICAL']),
    'standard_orders': len(inventory_plan[inventory_plan['action'] == 'ORDER NOW']),
    'monitor_skus': len(inventory_plan[inventory_plan['action'] == 'MONITOR CLOSELY']),
    'stockout_risk_skus': inventory_plan['stockout_risk'].sum(),
    'overstock_risk_skus': inventory_plan['overstock_risk'].sum(),
    'total_order_value': (inventory_plan['order_quantity'] * inventory_plan['unit_cost']).sum(),
    'avg_service_level': SERVICE_LEVEL * 100,
    'forecast_horizon_weeks': FORECAST_HORIZON_WEEKS
}

# Save summary
with open(f"{OUTPUTS_DIR}/decisions/executive_summary_phase7.txt", 'w') as f:
    f.write("="*80 + "\n")
    f.write("INVENTORY PLANNING EXECUTIVE SUMMARY\n")
    f.write("="*80 + "\n\n")
    f.write(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write(f"Forecast Horizon: {summary['forecast_horizon_weeks']} weeks\n")
    f.write(f"Service Level Target: {summary['avg_service_level']}%\n\n")
    
    f.write("KEY METRICS:\n")
    f.write(f"  Total SKUs Analyzed: {summary['total_skus']}\n")
    f.write(f"  Critical Orders Required: {summary['critical_orders']} SKUs\n")
    f.write(f"  Standard Orders Required: {summary['standard_orders']} SKUs\n")
    f.write(f"  SKUs to Monitor: {summary['monitor_skus']}\n\n")
    
    f.write("RISK ASSESSMENT:\n")
    f.write(f"  Stockout Risk: {summary['stockout_risk_skus']} SKUs\n")
    f.write(f"  Overstock Risk: {summary['overstock_risk_skus']} SKUs\n\n")
    
    f.write("FINANCIAL IMPACT:\n")
    f.write(f"  Total Order Value: ${summary['total_order_value']:,.2f}\n\n")
    
    f.write("RECOMMENDATIONS:\n")
    f.write(f"  1. Immediate action required for {summary['critical_orders']} critical SKUs\n")
    f.write(f"  2. Place orders for {summary['standard_orders']} standard SKUs\n")
    f.write(f"  3. Monitor {summary['monitor_skus']} SKUs approaching reorder point\n")
    f.write(f"  4. Review {summary['overstock_risk_skus']} overstocked SKUs\n\n")
    
    f.write("="*80 + "\n")

print(f"   ✓ Saved: {OUTPUTS_DIR}/decisions/executive_summary_phase7.txt")

# ============================================================================
# COMPLETION
# ============================================================================

print("\n" + "="*80)
print("INVENTORY PLANNING COMPLETE!")
print("="*80)

print(f"\n📊 SUMMARY:")
print(f"   Total SKUs: {summary['total_skus']}")
print(f"   Critical Orders: {summary['critical_orders']}")
print(f"   Standard Orders: {summary['standard_orders']}")
print(f"   Total Order Value: ${summary['total_order_value']:,.2f}")

print(f"\n⚠️  RISKS:")
print(f"   Stockout Risk: {summary['stockout_risk_skus']} SKUs")
print(f"   Overstock Risk: {summary['overstock_risk_skus']} SKUs")

print(f"\n📁 OUTPUT FILES:")
print(f"   {OUTPUTS_DIR}/forecasts/demand_forecast_phase7.csv")
print(f"   {OUTPUTS_DIR}/decisions/inventory_plan_phase7.csv")
print(f"   {OUTPUTS_DIR}/decisions/scenario_analysis_phase7.csv")
print(f"   {OUTPUTS_DIR}/decisions/priority_orders_phase7.csv")
print(f"   {OUTPUTS_DIR}/decisions/executive_summary_phase7.txt")

print("\n✅ Ready for ERP integration")
print("✅ Decision-ready outputs generated")
print("✅ Risk assessment complete")
print("\n➡️  Next: Deploy to production inventory system")
print("="*80)
