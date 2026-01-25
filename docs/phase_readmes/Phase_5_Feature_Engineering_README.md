# Phase 5: Feature Engineering - README

## Overview

This phase transforms clean demand data into ML-ready feature datasets suitable for time-series forecasting, with strict data leakage prevention and proper train/validation/test splits.

**Status:** ✅ COMPLETE  
**Features Created:** 41  
**Dataset Size:** 691,459 rows  
**Forecast Horizon:** 30 days  
**Execution Time:** ~3 minutes

---

## Purpose

Engineer time-series features that:

- Capture historical demand patterns (lag features)
- Smooth noise and identify trends (rolling statistics)
- Encode seasonality (calendar features)
- Incorporate external factors (promotions, holidays)
- Enable product segmentation (ABC, lifecycle)
- **Prevent data leakage** (all features at time t use data from ≤ t only)

---

## Files in This Phase

### 1. **feature_engineering_pipeline_optimized.py**

Production-ready feature engineering pipeline (RECOMMENDED).

**What it does:**

- Loads clean datasets from `data/clean/`
- Creates daily demand aggregation
- Engineers 41 features across 7 categories
- Validates data leakage prevention
- Creates time-based train/val/test splits
- Saves feature datasets to `data/features/`

**How to run:**

```bash
./venv/bin/python feature_engineering_pipeline_optimized.py
```

**Expected output:**

```
[1/10] Loading clean datasets...
[2/10] Creating daily demand aggregation...
[3/10] Creating target (next 30d demand)...
[4/10] Creating lag features...
[5/10] Creating rolling statistics...
[6/10] Creating trend features...
[7/10] Creating seasonality features...
[8/10] Creating calendar features...
[9/10] Creating promotional features...
[10/10] Creating product features...
[11/11] Finalizing feature dataset...
[12/12] Creating train/val/test splits...
✅ Features ready for modeling
```

### 2. **feature_engineering_pipeline.py**

Original pipeline (slower, more features).

**Note:** Use optimized version for production.

### 3. **feature_engineering_output.txt**

Complete execution log.

---

## Features Created (41 Total)

### 1. Lag Features (5)

Capture historical demand patterns.

| Feature          | Description        | Leakage Prevention |
| ---------------- | ------------------ | ------------------ |
| `demand_lag_1d`  | Demand 1 day ago   | shift(1)           |
| `demand_lag_7d`  | Demand 7 days ago  | shift(7)           |
| `demand_lag_14d` | Demand 14 days ago | shift(14)          |
| `demand_lag_30d` | Demand 30 days ago | shift(30)          |
| `demand_lag_90d` | Demand 90 days ago | shift(90)          |

**Business Value:** Recent demand is strong predictor of future demand.

---

### 2. Rolling Statistics (6)

Smooth noise and capture trends.

| Feature          | Window  | Description              |
| ---------------- | ------- | ------------------------ |
| `demand_ma_7d`   | 7 days  | Weekly moving average    |
| `demand_ma_14d`  | 14 days | Bi-weekly moving average |
| `demand_ma_30d`  | 30 days | Monthly moving average   |
| `demand_std_7d`  | 7 days  | Weekly volatility        |
| `demand_std_14d` | 14 days | Bi-weekly volatility     |
| `demand_std_30d` | 30 days | Monthly volatility       |

**Leakage Prevention:** All use `shift(1).rolling()` to exclude current day.

**Business Value:** Distinguish stable vs volatile demand patterns.

---

### 3. Trend Features (3)

Capture demand momentum.

| Feature            | Description           |
| ------------------ | --------------------- |
| `demand_change_1d` | Day-over-day change   |
| `demand_change_7d` | Week-over-week change |
| `trend_ma_ratio`   | 7-day MA / 30-day MA  |

**Business Value:** Identify accelerating/decelerating demand.

---

### 4. Seasonality Features (11)

Capture calendar-based patterns.

| Feature          | Type     | Description                |
| ---------------- | -------- | -------------------------- |
| `month`          | Numeric  | Month (1-12)               |
| `quarter`        | Numeric  | Quarter (1-4)              |
| `day_of_week`    | Numeric  | Day of week (0=Mon, 6=Sun) |
| `week_of_year`   | Numeric  | Week number (1-52)         |
| `is_weekend`     | Binary   | Weekend flag               |
| `is_month_start` | Binary   | First week of month        |
| `is_month_end`   | Binary   | Last week of month         |
| `month_sin`      | Cyclical | Month sine encoding        |
| `month_cos`      | Cyclical | Month cosine encoding      |
| `dow_sin`        | Cyclical | Day of week sine           |
| `dow_cos`        | Cyclical | Day of week cosine         |

**Cyclical Encoding:** Prevents discontinuity (Dec→Jan, Sun→Mon).

**Business Value:** EDA showed strong monthly (May peak) and weekly (B2B) patterns.

---

### 5. Calendar Features (1)

Capture holiday effects.

| Feature      | Description              |
| ------------ | ------------------------ |
| `is_holiday` | Binary holiday indicator |

**Business Value:** EDA showed +7.4% demand lift on holidays.

---

### 6. Promotional Features (1)

Capture promotional impacts.

| Feature        | Description                |
| -------------- | -------------------------- |
| `is_promotion` | Binary promotion indicator |

**Business Value:** EDA showed +15.9% demand lift during promotions.

---

### 7. Product Features (13)

Enable product-level segmentation.

| Feature              | Type       | Description               |
| -------------------- | ---------- | ------------------------- |
| `abc_A`              | Binary     | A-class item (fast mover) |
| `abc_B`              | Binary     | B-class item (medium)     |
| `abc_C`              | Binary     | C-class item (slow)       |
| `lifecycle_NEW`      | Binary     | New product               |
| `lifecycle_GROWTH`   | Binary     | Growth stage              |
| `lifecycle_MATURE`   | Binary     | Mature product            |
| `lifecycle_DECLINE`  | Binary     | Declining product         |
| `lifecycle_OBSOLETE` | Binary     | Obsolete product          |
| `unit_cost`          | Continuous | Product cost              |
| `list_price`         | Continuous | Product price             |
| `price_margin`       | Continuous | Price - Cost              |
| `margin_pct`         | Continuous | Margin %                  |
| `lead_time_days`     | Continuous | Supply lead time          |

**Business Value:** EDA showed A/B/C items need different forecasting approaches.

---

## Target Variable

**Name:** `target`  
**Definition:** Sum of demand in next 30 days  
**Forecast Horizon:** 30 days

**Example:**

```
For date 2024-01-15:
target = sum(demand from 2024-01-16 to 2024-02-14)
```

---

## Output Datasets

### Location: `data/features/`

| File                      | Rows    | Size   | Purpose              |
| ------------------------- | ------- | ------ | -------------------- |
| `demand_features_h30.csv` | 691,459 | 174 MB | Full feature dataset |
| `train_features_h30.csv`  | 484,253 | 122 MB | Training set (70%)   |
| `val_features_h30.csv`    | 103,603 | 29 MB  | Validation set (15%) |
| `test_features_h30.csv`   | 103,603 | 24 MB  | Test set (15%)       |

### Train/Val/Test Splits

| Split     | Rows    | Date Range               | %   |
| --------- | ------- | ------------------------ | --- |
| **Train** | 484,253 | 2020-04-07 to 2024-04-08 | 70% |
| **Val**   | 103,603 | 2024-04-09 to 2025-02-15 | 15% |
| **Test**  | 103,603 | 2025-02-16 to 2025-12-25 | 15% |

**Split Strategy:** Time-based (chronological) to prevent data leakage.

---

## Data Leakage Prevention

### Critical Rules Enforced

✅ **All features at time t use data from ≤ t only**  
✅ **Lag features:** Use `shift()` to access only past data  
✅ **Rolling statistics:** Use `shift(1).rolling()` to exclude current day  
✅ **Target variable:** Properly shifted to future (t+30 days)  
✅ **Train/Val/Test:** Chronological split (no future data in training)

### Example Validation

```python
# At time t = 2024-01-15:
demand_lag_7d = demand at 2024-01-08          ✅ (past)
demand_ma_7d = mean(2024-01-07 to 2024-01-01) ✅ (past, excludes current)
target = sum(2024-01-16 to 2024-02-14)        ✅ (future, not in features)
```

---

## How to Use This Phase

### 1. Run Feature Engineering Pipeline

```bash
# Activate virtual environment
source venv/bin/activate

# Run optimized pipeline
python feature_engineering_pipeline_optimized.py
```

### 2. Verify Output

```bash
# Check created files
ls -lh data/features/

# View sample data
head data/features/demand_features_h30.csv

# Check row counts
wc -l data/features/*.csv
```

### 3. Load Features for Modeling

```python
import pandas as pd

# Load train/val/test sets
train = pd.read_csv('data/features/train_features_h30.csv')
val = pd.read_csv('data/features/val_features_h30.csv')
test = pd.read_csv('data/features/test_features_h30.csv')

# Separate features and target
X_train = train.drop(['sku_id', 'date', 'target'], axis=1)
y_train = train['target']

# Features are ready for modeling!
```

---

## Pipeline Architecture

```
Clean Data (Phase 3)
       ↓
Daily Aggregation (331 SKUs × 2,216 days)
       ↓
Target Creation (30-day forward sum)
       ↓
Lag Features (t-1, t-7, t-14, t-30, t-90)
       ↓
Rolling Statistics (7/14/30-day windows)
       ↓
Trend Features (changes, ratios)
       ↓
Seasonality Features (month, dow, cyclical)
       ↓
Calendar Features (holidays)
       ↓
Promotional Features (active promotions)
       ↓
Product Features (ABC, lifecycle, price)
       ↓
Remove NaN rows
       ↓
Train/Val/Test Split (70/15/15)
       ↓
ML-Ready Features (691,459 rows × 41 features)
```

---

## Optimization

### Challenge

Initial implementation took hours due to row-by-row operations for holiday/promotion features.

### Solution

- Vectorized operations for date-based features
- Batch processing for promotional flags
- Efficient groupby operations for lag/rolling features

### Result

- Execution time: ~3 minutes
- Memory efficient
- Production-ready

---

## Feature Importance (Expected)

Based on EDA findings:

### High Importance

1. Lag features (t-7, t-30) - Recent demand patterns
2. ABC classification - Segmentation critical
3. Month/seasonality - Strong monthly patterns
4. Is promotion - +15.9% lift
5. Rolling MA - Trend indicators

### Medium Importance

6. Day of week - B2B pattern
7. Lifecycle stage - Product maturity
8. Is holiday - +7.4% lift
9. Price features - Demand elasticity

### Lower Importance

10. Trend ratios - Derived from other features
11. Week of year - Redundant with month

---

## Troubleshooting

### Issue: Pipeline runs slowly

**Solution:** Use `feature_engineering_pipeline_optimized.py` instead of original version.

### Issue: Out of memory

**Solution:** Process SKUs in batches or reduce date range.

### Issue: NaN values in features

**Solution:** Normal for warmup period (first 90 days per SKU). These rows are automatically removed.

### Issue: Need different forecast horizon

**Solution:** Modify `FORECAST_HORIZON` variable and re-run pipeline.

---

## Next Steps (Phase 6)

With features ready, proceed to baseline modeling:

### 1. Baseline Models

- Naive forecast (last value)
- Moving average
- Seasonal naive

### 2. Statistical Models

- ARIMA
- ETS (Exponential Smoothing)
- Prophet

### 3. Machine Learning Models

- XGBoost
- LightGBM
- Random Forest

### 4. Evaluation

- MAPE, RMSE, MAE
- By ABC segment
- By lifecycle stage

---

## Key Achievements

✅ **Created 41 ML-ready features**  
✅ **691,459 training examples generated**  
✅ **Strict data leakage prevention enforced**  
✅ **Time-based train/val/test splits (70/15/15)**  
✅ **Optimized pipeline (3-minute execution)**  
✅ **Reusable for production deployment**

---

## References

- **Phase 3:** Clean datasets (input)
- **Phase 4:** EDA insights (guidance)
- **Phase 5:** Feature engineering (this phase)
- **Phase 6:** Baseline modeling (next)

---

**Phase 5 Status:** ✅ COMPLETE  
**Date Completed:** 2026-01-24  
**Features Ready:** ✅ YES  
**Data Leakage:** ✅ PREVENTED  
**Next Phase:** Phase 6 - Baseline Modeling
