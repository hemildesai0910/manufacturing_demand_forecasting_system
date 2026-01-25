# Phase 1: Synthetic Data Generation - README

## Overview

This directory contains industry-realistic synthetic manufacturing data generated for the Demand Forecasting project. The data mirrors real ERP/inventory management systems and includes realistic patterns, relationships, and data quality issues.

## Generated Datasets

### 1. **product_categories.csv**

Product category master data with hierarchical classification.

**Columns:**

- `category_id`: Unique category identifier (e.g., "CAT-001")
- `category_name`: Category description
- `category_type`: ABC classification (A/B/C based on revenue contribution)
- `business_unit`: Organizational unit
- `category_manager`: Responsible person

**Sample:**

```
category_id,category_name,category_type,business_unit,category_manager
CAT-001,Power Tools,A,Industrial,John Smith
CAT-002,Hand Tools,B,Industrial,Jane Doe
```

**Row Count:** 10 categories

---

### 2. **locations.csv**

Manufacturing and distribution facility master data.

**Columns:**

- `location_id`: Unique location identifier
- `location_name`: Facility name
- `location_type`: DC (Distribution Center) or PLANT (Manufacturing)
- `region`: Geographic region
- `country`: Country code
- `timezone`: Time zone
- `capacity_units`: Storage/production capacity

**Sample:**

```
location_id,location_name,location_type,region,country
DC-001,Chicago Distribution Center,DC,Midwest,USA
PLT-001,Detroit Manufacturing Plant,PLANT,Midwest,USA
```

**Row Count:** 5 locations (3 DCs, 2 Plants)

---

### 3. **product_master.csv**

Complete product master data with 500 SKUs.

**Columns:**

- `sku_id`: Unique product identifier (SKU-00001 to SKU-00500)
- `product_name`: Product description
- `category_id`: Foreign key to product_categories
- `subcategory`: Finer product classification
- `unit_cost`: Standard manufacturing cost
- `list_price`: Standard selling price
- `lifecycle_stage`: NEW, GROWTH, MATURE, DECLINE, OBSOLETE
- `introduction_date`: Product launch date
- `lead_time_days`: Supplier/production lead time
- `weight_kg`: Product weight
- `supplier_id`: Primary supplier
- `min_order_qty`: Minimum order quantity
- `product_family`: Product family grouping
- `is_active`: Active/inactive flag
- `abc_classification`: A (fast-mover), B (medium), C (slow-mover)

**ABC Distribution:**

- **A Items:** 100 SKUs (20%) - High volume, 80% of revenue
- **B Items:** 150 SKUs (30%) - Medium volume, 15% of revenue
- **C Items:** 250 SKUs (50%) - Low volume, 5% of revenue

**Lifecycle Distribution:**

- NEW: 10% (< 6 months old)
- GROWTH: 20% (6-18 months)
- MATURE: 50% (18+ months)
- DECLINE: 15% (negative growth)
- OBSOLETE: 5% (discontinued)

**Data Quality Issues:**

- 2% missing supplier IDs
- 3% miscategorized products

**Row Count:** 500 SKUs

---

### 4. **calendar.csv**

Date dimension table with business calendar attributes.

**Columns:**

- `calendar_date`: Date (primary key)
- `year`, `quarter`, `month`, `month_name`
- `week_of_year`: ISO week number
- `day_of_week`: 1=Monday, 7=Sunday
- `day_name`: Day name
- `is_holiday`: Holiday flag
- `holiday_name`: Holiday name (if applicable)
- `is_weekend`: Weekend flag
- `is_working_day`: Working day flag (excludes weekends + holidays)
- `fiscal_year`, `fiscal_quarter`: Fiscal calendar (starts April)
- `season`: WINTER, SPRING, SUMMER, FALL

**Date Range:** 2022-01-01 to 2024-12-31 (3 years, 1,096 days)

**Holidays Included:**

- New Year's Day, MLK Day, Presidents' Day
- Memorial Day, Independence Day, Labor Day
- Thanksgiving, Black Friday, Christmas

**Row Count:** 1,096 days

---

### 5. **promotions.csv**

Promotional calendar with planned marketing events.

**Columns:**

- `promotion_id`: Unique promotion identifier
- `promotion_name`: Promotion description
- `start_date`, `end_date`: Promotion period
- `promotion_type`: DISCOUNT, BOGO, BUNDLE, REBATE, CLEARANCE
- `discount_pct`: Discount percentage
- `applicable_categories`: Comma-separated category IDs
- `applicable_skus`: Specific SKUs (NULL for category-level)
- `min_purchase_qty`: Minimum quantity requirement
- `promotion_budget`: Marketing investment

**Promotion Characteristics:**

- Duration: 3-21 days (most are 7 days)
- Discount: 10-70% depending on type
- Frequency: ~20 promotions per year
- Scope: 1-3 categories per promotion

**Row Count:** 50-80 promotions over 3 years

---

### 6. **demand_history.csv**

Daily sales transactions - the core demand signal.

**Columns:**

- `transaction_id`: Unique transaction identifier
- `sku_id`: Foreign key to product_master
- `location_id`: Foreign key to locations
- `transaction_date`: Sale date
- `quantity_sold`: Units sold (can be negative for returns)
- `revenue`: Total revenue (quantity × price after discount)
- `discount_pct`: Discount applied
- `order_type`: REGULAR, RUSH, BACKORDER, SAMPLE
- `customer_segment`: B2B, B2C, DISTRIBUTOR, OEM
- `promotion_id`: Foreign key to promotions (if applicable)
- `sales_channel`: DIRECT, DISTRIBUTOR, ONLINE, RETAIL

**Demand Pattern Components:**

1. **Trend:**
   - NEW products: +10% to +20% annual growth
   - GROWTH products: +5% to +15% growth
   - MATURE products: Flat (±2%)
   - DECLINE products: -5% to -20%
   - OBSOLETE products: -30%

2. **Seasonality:**
   - Monthly patterns (10-40% variation)
   - Product-specific seasonal peaks

3. **Promotional Effects:**
   - 30-200% demand lift during promotions
   - Post-promotion dip (pantry loading)

4. **Holiday Effects:**
   - Major holidays (Christmas, Black Friday): +50% to +300%
   - Minor holidays: +10% to +30%

5. **Calendar Effects:**
   - Weekend demand lower for B2B products
   - Working day patterns

6. **Noise:**
   - A items: 15-30% coefficient of variation
   - B items: 30-50% CV
   - C items: 50-100% CV (intermittent demand)

**Data Quality Issues:**

- 15% missing promotion IDs (even when promotion active)
- 3% missing customer segments
- 1.5% outliers (data entry errors - extremely high quantities)
- 0.3% negative quantities (returns not properly handled)

**Expected Row Count:** ~300,000-400,000 transactions

- Average: ~300 transactions per day
- Date range: 2022-01-01 to 2024-12-31
- Coverage: 200 SKUs × 2-3 locations each

---

### 7. **inventory_snapshots.csv**

Weekly inventory position snapshots.

**Columns:**

- `snapshot_id`: Unique snapshot identifier
- `sku_id`: Foreign key to product_master
- `location_id`: Foreign key to locations
- `snapshot_date`: Snapshot date (weekly, Mondays)
- `on_hand_qty`: Physical inventory
- `in_transit_qty`: Incoming shipments
- `reserved_qty`: Allocated to orders
- `available_qty`: Available to promise (on_hand - reserved)
- `inventory_value`: Dollar value (on_hand × unit_cost)
- `days_of_supply`: Coverage days (on_hand / avg_daily_demand)
- `reorder_point`: Reorder trigger level
- `safety_stock`: Buffer stock

**Inventory Characteristics:**

- Target: 30-60 days of supply
- Stockouts: ~8% of snapshots
- Replenishment triggered when on_hand < 50% of target

**Data Quality Issues:**

- 0.2% negative inventory (system errors)

**Expected Row Count:** ~150,000-200,000 snapshots

- 157 weeks × 200 SKUs × 2-3 locations

---

## Data Relationships

```
product_categories (1) ──< (M) product_master
locations (1) ──< (M) demand_history
locations (1) ──< (M) inventory_snapshots
product_master (1) ──< (M) demand_history
product_master (1) ──< (M) inventory_snapshots
calendar (1) ──< (M) demand_history
calendar (1) ──< (M) inventory_snapshots
promotions (1) ──< (M) demand_history
```

## Data Usage for Forecasting

### Feature Engineering

**Time-Based Features:**

- Lag features: demand_t-1, demand_t-7, demand_t-30
- Rolling statistics: 7-day MA, 30-day MA, 90-day MA
- Rolling volatility: standard deviation over windows
- Year-over-year growth rates

**Calendar Features:**

- Month, quarter, day_of_week (from calendar table)
- Holiday flags and proximity to holidays
- Season indicators
- Working day adjustments

**Product Features:**

- Category, subcategory (from product_master)
- Lifecycle stage
- Price, cost, margin
- Lead time (affects safety stock)
- ABC classification

**Promotional Features:**

- Is_promotion flag
- Promotion type
- Days since last promotion
- Promotion frequency (count in last 90 days)

**Inventory Features:**

- Days of supply
- Stockout flags (on_hand = 0 with demand > 0)
- Inventory turnover rate
- Fill rate (% of demand met)

### Forecasting Workflow

1. **Data Aggregation:** Aggregate daily demand to weekly/monthly
2. **Feature Engineering:** Create lag, rolling, and calendar features
3. **Train/Test Split:** 2022-01 to 2024-09 (train), 2024-10 to 2024-12 (test)
4. **Model Training:** Statistical (ARIMA, ETS) + ML (XGBoost, LightGBM) + DL (LSTM)
5. **Forecast Generation:** 1, 3, 6, 12-month horizons
6. **Evaluation:** MAPE, Bias, FVA, Coverage
7. **Inventory Planning:** Use forecasts for safety stock, reorder points

---

## Data Quality Summary

### Completeness

- **Product Master:** 98% complete (2% missing supplier IDs)
- **Demand History:** 97% complete (3% missing segments, 15% missing promo IDs)
- **Inventory Snapshots:** 100% complete

### Validity

- **Outliers:** 1.5% of demand transactions
- **Negative Values:** 0.3% of demand (returns), 0.2% of inventory (errors)
- **Stockouts:** 8% of inventory snapshots

### Consistency

- **Category Mismatches:** 3% of products
- **Referential Integrity:** 100% (all foreign keys valid)

---

## File Sizes (Approximate)

- `product_categories.csv`: ~1 KB
- `locations.csv`: ~1 KB
- `product_master.csv`: ~100 KB
- `calendar.csv`: ~150 KB
- `promotions.csv`: ~10 KB
- `demand_history.csv`: ~30-40 MB
- `inventory_snapshots.csv`: ~15-20 MB

**Total:** ~50-60 MB

---

## Next Steps

1. **Data Profiling:**
   - Run exploratory data analysis (EDA)
   - Validate statistical properties
   - Check business rule compliance

2. **Data Visualization:**
   - Time series plots by SKU segment
   - Seasonality decomposition
   - Promotion effectiveness analysis
   - Inventory turnover analysis

3. **Feature Engineering:**
   - Create lag and rolling features
   - Encode categorical variables
   - Handle missing values
   - Detect and treat outliers

4. **Baseline Modeling:**
   - Naive forecast (last value, moving average)
   - Statistical models (ARIMA, ETS, Prophet)
   - Establish baseline MAPE

5. **Advanced Modeling:**
   - ML models (XGBoost, LightGBM, Random Forest)
   - Deep learning (LSTM, GRU, Transformer)
   - Ensemble methods

---

## Industry Realism Checklist

✅ Multi-table normalized structure (not flat files)  
✅ Realistic primary/foreign key relationships  
✅ Product hierarchy (category, subcategory, family)  
✅ Location dimension (multi-site operations)  
✅ Transactional demand data (daily granularity)  
✅ Inventory snapshots (periodic state capture)  
✅ Promotional calendar (planned events)  
✅ Calendar dimension (time intelligence)  
✅ Data quality issues (missing values, outliers, stockouts)  
✅ ABC segmentation (fast/medium/slow movers)  
✅ Product lifecycle stages (new, growth, mature, decline)  
✅ Realistic demand patterns (trend + seasonality + noise)  
✅ Promotional effects (lift and post-promotion dip)  
✅ Holiday impacts (seasonal spikes)

---

## Contact & Support

For questions about the data model or generation process, refer to:

- `Phase_1_Data_Model_Design.md` - Detailed schema documentation
- `generate_synthetic_data.py` - Data generation script with inline comments

---

**Generated:** 2026-01-24  
**Version:** 1.0  
**Status:** Production-Ready Synthetic Data
