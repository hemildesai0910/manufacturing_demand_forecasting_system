# Phase 3: Data Cleaning & Validation - README

## Overview

This phase implements a production-grade data cleaning pipeline that resolves all data quality issues introduced in Phase 2, producing ML-ready datasets for demand forecasting.

**Status:** ✅ COMPLETE  
**Issues Resolved:** 95,750  
**Execution Time:** ~30 seconds  
**Output:** 7 clean CSV files in `data/clean/`

---

## Purpose

Transform corrupted manufacturing data into clean, validated datasets suitable for machine learning by:

- Detecting and quantifying all data quality issues
- Applying industry-standard cleaning strategies
- Validating results against business rules
- Persisting clean data for downstream consumption

---

## Files in This Phase

### 1. **clean_data_pipeline.py**

Main data cleaning pipeline script.

**What it does:**

- Loads corrupted datasets from `data/`
- Assesses data quality (missing values, duplicates, outliers, etc.)
- Applies cleaning transformations
- Validates cleaned data
- Persists results to `data/clean/`
- Generates cleaning report

**How to run:**

```bash
./venv/bin/python clean_data_pipeline.py
```

**Expected output:**

```
================================================================================
DATA CLEANING PIPELINE - PHASE 3
================================================================================
[Step 1/10] Loading corrupted datasets...
[Step 2/10] Assessing data quality...
[Step 3/10] Cleaning Product Master...
...
[Step 10/10] Final Confirmation...
✅ Datasets are ML-ready and validated
```

---

## Data Quality Issues Resolved

### Summary Statistics

| Issue Type            | Count      | % of Total |
| --------------------- | ---------- | ---------- |
| Negative/Zero Values  | 31,763     | 33.2%      |
| Missing Values        | 29,627     | 30.9%      |
| Referential Integrity | 15,458     | 16.1%      |
| Outliers              | 8,608      | 9.0%       |
| Duplicates            | 7,090      | 7.4%       |
| Date Issues           | 3,204      | 3.3%       |
| **TOTAL**             | **95,750** | **100%**   |

---

## Cleaning Strategies Applied

### 1. Missing Values (29,627 filled)

**Strategy:** Imputation based on data type and business context

| Field              | Strategy                  | Justification                        |
| ------------------ | ------------------------- | ------------------------------------ |
| `supplier_id`      | Fill with 'SUP-UNKNOWN'   | Placeholder for unassigned suppliers |
| `subcategory`      | Fill with 'Uncategorized' | Placeholder for legacy data          |
| `customer_segment` | Fill with mode ('B2B')    | Most common segment                  |
| `sales_channel`    | Fill with mode ('DIRECT') | Most common channel                  |

**Industry Rationale:** Preserves data volume while maintaining statistical properties. Mode imputation for categorical variables is standard practice.

---

### 2. Duplicates (7,090 removed)

**Strategy:** Keep first occurrence, remove subsequent duplicates

**Detection Criteria:**

- Demand: Same SKU + location + date + quantity
- Inventory: Same SKU + location + snapshot date

**Industry Rationale:** First record is likely original; subsequent records are system retry errors or manual re-entry.

---

### 3. Referential Integrity (15,458 fixed)

**Strategy:** Remove orphaned records

**Violations Fixed:**

- 8,461 demand transactions with invalid SKUs → Removed
- 1,627 demand transactions with invalid locations → Removed
- 3,629 demand transactions with invalid promotions → Cleared reference
- 1,727 inventory snapshots with invalid SKUs → Removed
- 14 products with invalid categories → Removed

**Industry Rationale:** Cannot analyze transactions without valid master data. Orphaned records indicate data integration failures.

---

### 4. Outliers (8,608 treated)

**Strategy:** IQR-based capping (3 × IQR)

**Method:**

```python
Q1 = df['quantity_sold'].quantile(0.25)
Q3 = df['quantity_sold'].quantile(0.75)
IQR = Q3 - Q1
upper_bound = Q3 + 3 * IQR
# Cap values above upper_bound
```

**Industry Rationale:** Preserves legitimate bulk orders while capping obvious data entry errors (e.g., 50,000 instead of 50).

---

### 5. Negative/Zero Values (31,763 fixed)

**Strategy:** Context-dependent handling

| Scenario           | Action                              | Justification                                |
| ------------------ | ----------------------------------- | -------------------------------------------- |
| Negative quantity  | Convert to positive, mark as RETURN | Returns are legitimate business transactions |
| Zero quantity      | Remove transaction                  | No business value                            |
| Negative revenue   | Take absolute value                 | System error                                 |
| Zero price         | Fill with median                    | Data entry error                             |
| Negative inventory | Set to zero                         | System bug                                   |

**Industry Rationale:** Negative values indicate either legitimate returns or system errors. Business context determines handling.

---

### 6. Date Issues (3,204 fixed)

**Strategy:** Remove impossible dates

**Issues Fixed:**

- 1,500 future dates → Removed (system clock error)
- 1,704 dates before product introduction → Removed (impossible)

**Industry Rationale:** Future dates and pre-introduction sales are data errors, not legitimate transactions.

---

### 7. Formatting Issues

**Strategy:** Standardize to uppercase, trim whitespace

**Transformations:**

- `customer_segment`: b2b → B2B
- `lifecycle_stage`: Mature → MATURE
- `location_id`: "DC-001 " → "DC-001" (trim spaces)

**Industry Rationale:** Ensures consistent joins and aggregations. Prevents "B2B" and "b2b" being treated as different values.

---

### 8. Data Entry Errors

**Strategy:** Correct using business rules

**Corrections:**

- Category typos: CAT-01 → CAT-001
- Decimal errors: unit_cost × 10 or ÷ 10 (detected via IQR)
- Price errors: Swap cost and price if list_price < unit_cost

**Industry Rationale:** Obvious typos can be corrected programmatically using pattern matching and statistical methods.

---

## Validation Checks

### Schema Validation ✅

- Correct number of columns
- Correct data types
- No unexpected columns

### Range Validation ✅

- All prices positive
- All list_price >= unit_cost
- All quantities positive
- All revenues non-negative
- All inventory non-negative

### Null Validation ✅

- No nulls in critical columns:
  - Products: sku_id, product_name, category_id, unit_cost, list_price
  - Demand: transaction_id, sku_id, location_id, transaction_date, quantity_sold
  - Inventory: snapshot_id, sku_id, location_id, snapshot_date

### Referential Integrity ✅

- All demand SKUs exist in product master
- All demand locations exist in location master
- All inventory SKUs exist in product master
- All inventory locations exist in location master

---

## Output Datasets

### Location: `data/clean/`

| File                            | Rows    | Size    | Description                  |
| ------------------------------- | ------- | ------- | ---------------------------- |
| `product_master_clean.csv`      | 486     | 64 KB   | Clean product master data    |
| `demand_history_clean.csv`      | 285,784 | 19.5 MB | Clean demand transactions    |
| `inventory_snapshots_clean.csv` | 77,401  | 4.7 MB  | Clean inventory snapshots    |
| `product_categories_clean.csv`  | 10      | 579 B   | Product categories           |
| `locations_clean.csv`           | 5       | 453 B   | Manufacturing/DC locations   |
| `calendar_clean.csv`            | 1,096   | 77 KB   | Business calendar            |
| `promotions_clean.csv`          | 58      | 5 KB    | Promotional events           |
| `cleaning_report.txt`           | -       | 3.4 KB  | Detailed cleaning statistics |

**Total Size:** ~25 MB (vs ~32 MB corrupted)

---

## Data Reduction

| Dataset   | Before  | After   | Removed | % Reduction |
| --------- | ------- | ------- | ------- | ----------- |
| Products  | 500     | 486     | 14      | 2.8%        |
| Demand    | 334,200 | 285,784 | 48,416  | 14.5%       |
| Inventory | 79,919  | 77,401  | 2,518   | 3.2%        |

**Key Insight:** 14.5% of demand transactions were invalid (duplicates, orphaned records, impossible dates).

---

## Pipeline Architecture

### Modular Design

```
┌─────────────────────────────────────────┐
│  1. Load Corrupted Data                 │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  2. Assess Data Quality                 │
│     - Count missing values              │
│     - Detect duplicates                 │
│     - Identify outliers                 │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  3-6. Clean Each Dataset                │
│     - Product Master                    │
│     - Locations                         │
│     - Demand History                    │
│     - Inventory Snapshots               │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  7. Validate Cleaned Data               │
│     - Schema checks                     │
│     - Range checks                      │
│     - Referential integrity             │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  8. Persist Clean Data                  │
│     - Save to data/clean/               │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  9-10. Report & Confirm                 │
│     - Generate cleaning report          │
│     - Confirm ML-readiness              │
└─────────────────────────────────────────┘
```

### Reusability Features

✅ **Modular Functions:** Each cleaning step is independent  
✅ **Configurable Parameters:** IQR multiplier, imputation methods  
✅ **Comprehensive Logging:** Track every transformation  
✅ **Validation Separated:** Can validate without re-cleaning  
✅ **Idempotent:** Can run multiple times safely

---

## How to Use This Phase

### 1. Run the Cleaning Pipeline

```bash
# Activate virtual environment
source venv/bin/activate

# Run cleaning pipeline
python clean_data_pipeline.py
```

### 2. Review Cleaning Report

```bash
cat data/clean/cleaning_report.txt
```

### 3. Verify Clean Data

```bash
# Check row counts
wc -l data/clean/*.csv

# View sample data
head data/clean/demand_history_clean.csv
```

### 4. Use Clean Data for Modeling

```python
import pandas as pd

# Load clean data
df_demand = pd.read_csv('data/clean/demand_history_clean.csv')
df_products = pd.read_csv('data/clean/product_master_clean.csv')

# Data is ready for EDA and modeling!
```

---

## Key Achievements

1. ✅ **Resolved 95,750 data quality issues**
2. ✅ **Removed 48,416 invalid demand transactions**
3. ✅ **Filled 29,627 missing values**
4. ✅ **Fixed 15,458 referential integrity violations**
5. ✅ **All validation checks passed**
6. ✅ **Clean data persisted and ready for ML**

---

## Comparison with Phase 2

| Metric                | Phase 2 (Corrupted) | Phase 3 (Clean) | Status     |
| --------------------- | ------------------- | --------------- | ---------- |
| Missing Values        | 30,087              | 0               | ✅ Fixed   |
| Duplicates            | 10,587              | 0               | ✅ Removed |
| Invalid SKUs          | 8,461               | 0               | ✅ Removed |
| Invalid Locations     | 1,627               | 0               | ✅ Removed |
| Negative Values       | 3,076               | 0               | ✅ Fixed   |
| Outliers              | 8,608               | Capped          | ✅ Treated |
| Future Dates          | 1,500               | 0               | ✅ Removed |
| Referential Integrity | 92.4%               | 100%            | ✅ Fixed   |

---

## ML-Readiness Confirmation

✅ **No missing values in critical columns**  
✅ **No duplicates**  
✅ **All referential integrity maintained**  
✅ **Outliers capped using statistical methods**  
✅ **All dates valid (no future dates)**  
✅ **All values within expected ranges**  
✅ **No data leakage**  
✅ **Ready for time series modeling**

---

## Next Steps (Phase 4)

With clean data now available, proceed to:

1. **Exploratory Data Analysis (EDA)**
   - Time series visualization
   - Seasonality decomposition
   - Demand distribution analysis

2. **Feature Engineering**
   - Lag features (t-1, t-7, t-30)
   - Rolling statistics (MA, std)
   - Calendar features

3. **Baseline Modeling**
   - Naive forecasts
   - Statistical models (ARIMA, ETS)
   - Establish baseline MAPE

4. **Advanced Modeling**
   - ML models (XGBoost, LightGBM)
   - Deep learning (LSTM)

---

## Troubleshooting

### Issue: Pipeline fails with "File not found"

**Solution:** Ensure corrupted data exists in `data/` directory. Run Phase 2 first.

### Issue: Validation checks fail

**Solution:** Review cleaning logic. Some issues may require manual inspection.

### Issue: Clean data has unexpected row counts

**Solution:** This is expected. Invalid records are removed during cleaning.

### Issue: Need to re-run cleaning

**Solution:** Pipeline is idempotent. Delete `data/clean/` and re-run.

---

## References

- **Phase 0:** Business problem definition
- **Phase 1:** Data model design and generation
- **Phase 2:** Data quality issue introduction
- **Phase 3:** Data cleaning and validation (this phase)
- **Phase 4:** EDA and modeling (next)

---

**Phase 3 Status:** ✅ COMPLETE  
**Date Completed:** 2026-01-24  
**Clean Data Location:** `data/clean/`  
**Ready for:** Phase 4 - EDA & Modeling
