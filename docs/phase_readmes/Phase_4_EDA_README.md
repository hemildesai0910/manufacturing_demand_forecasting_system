# Phase 4: Exploratory Data Analysis - README

## Overview

This phase performs comprehensive exploratory data analysis on clean datasets to understand demand patterns, seasonality, and business drivers that guide feature engineering and model selection.

**Status:** ✅ COMPLETE  
**Data Analyzed:** 285,784 demand transactions, 486 products  
**Analysis Period:** 2020-01-01 to 2026-01-24  
**Mode:** READ-ONLY (no data modifications)

---

## Purpose

Extract business insights from clean data to:

- Understand demand trends and patterns
- Identify seasonality effects
- Analyze product segmentation
- Quantify promotional and holiday impacts
- Guide Phase 5 feature engineering decisions

---

## Files in This Phase

### 1. **exploratory_data_analysis.py**

Main EDA script analyzing demand patterns.

**What it does:**

- Loads clean datasets from `data/clean/`
- Analyzes overall demand trends
- Performs ABC classification analysis
- Identifies seasonality patterns
- Quantifies promotional impacts
- Generates business insights

**How to run:**

```bash
./venv/bin/python exploratory_data_analysis.py
```

### 2. **eda_output.txt**

Complete output log from EDA execution.

---

## Key Findings

### Overall Demand Metrics

- **Total Demand:** 15.7M units
- **Total Revenue:** $23.3B
- **Average Daily Demand:** 10,594 units
- **Trend:** -24.5% growth (declining)

### ABC Classification (Pareto Principle)

| Class | SKUs | % SKUs | Volume | % Volume | Revenue | % Revenue | CV   |
| ----- | ---- | ------ | ------ | -------- | ------- | --------- | ---- |
| **A** | 79   | 23.9%  | 12.1M  | 77.1%    | $21.8B  | 93.5%     | 0.82 |
| **B** | 100  | 30.2%  | 3.2M   | 20.5%    | $1.5B   | 6.3%      | 1.33 |
| **C** | 152  | 45.9%  | 385K   | 2.4%     | $54M    | 0.2%      | 2.47 |

**Key Insight:** 24% of SKUs drive 93% of revenue (80/20 rule validated)

### Seasonality Patterns

**Monthly Seasonality Index (100 = average):**

- **Peak:** May (119%)
- **High:** March-April (115%)
- **Trough:** September (79%)
- **Low:** October (83%)

**Day of Week Pattern:**

- **Weekdays:** 125% of average
- **Weekends:** 38% of average
- **Interpretation:** Strong B2B pattern (weekdays 3x weekends)

### External Factor Impacts

- **Holiday Lift:** +7.4%
- **Promotional Lift:** +15.9%
- **Promotion Frequency:** 4.3% of transactions

### Demand Variability

- **Easy to forecast** (CV < 0.5): 20 SKUs (6%)
- **Moderate** (CV 0.5-1.0): 97 SKUs (29%)
- **Difficult** (CV > 1.0): 178 SKUs (54%)

**Key Insight:** Majority of SKUs have high variability

### Inventory Metrics

- **Average Days of Supply:** 38.4 days
- **Stockout Rate:** 8.8%
- **High Inventory Risk (>90 days):** 0%

**Key Insight:** Stockout risk is primary concern, not obsolescence

---

## Business Insights

### 1. Forecast Difficulty by SKU

- **C items** have highest variability (CV: 2.47)
- **Recommendation:** Separate models for A/B/C items
  - A items: ARIMA, ETS, XGBoost
  - B items: LightGBM, Random Forest
  - C items: Croston, TSB (intermittent demand models)

### 2. Inventory Risk Assessment

- **Primary Risk:** Stockouts (8.1% of snapshots)
- **Recommendation:** Focus forecast accuracy on A items (93% of revenue)

### 3. Demand Spike Periods

- **Peak Months:** May, March, April
- **Recommendation:**
  - Build inventory in Jan-Feb for spring peak
  - Increase forecast frequency during peak periods

### 4. External Factor Impacts

- **Promotions:** +15.9% lift (significant)
- **Holidays:** +7.4% lift (moderate)
- **Recommendation:** Include as critical features in models

---

## Feature Engineering Recommendations

Based on EDA findings, recommended features for Phase 5:

### 1. Lag Features

- **Short-term:** t-1, t-7 (weekly pattern)
- **Medium-term:** t-30 (monthly pattern)
- **Long-term:** t-90, t-365 (quarterly, yearly)

**Segmentation:**

- A items: Focus on short-term lags (more stable)
- C items: Include longer lags (intermittent patterns)

### 2. Rolling Statistics

- 7-day moving average (smooth weekly noise)
- 30-day moving average (monthly trend)
- 7-day rolling std (volatility measure)

### 3. Seasonality Encoding

- Month (1-12) - strong monthly patterns observed
- Quarter (1-4) - quarterly business cycles
- Day of week (1-7) - B2B vs B2C differences
- Is weekend (binary)

### 4. Calendar Features

- Is holiday (binary)
- Days to/from next holiday
- Holiday proximity (within 7 days)

### 5. Promotional Features

- Is promotion active (binary)
- Days since last promotion
- Promotion frequency (count in last 90 days)

### 6. Product Features

- ABC classification (categorical)
- Lifecycle stage (categorical)
- Price and margin features
- Lead time

### 7. Segmentation Strategy

Recommend separate models for:

- **A items:** Statistical + ML models, 1-3 month horizon
- **B items:** ML models, 1-6 month horizon
- **C items:** Intermittent demand models, 3-12 month horizon

---

## How to Use This Phase

### 1. Review EDA Output

```bash
cat eda_output.txt
```

### 2. Key Metrics to Note

- ABC classification validates 80/20 rule
- Strong seasonality (May peak, Sep trough)
- B2B pattern (weekdays >> weekends)
- Promotional impact (+15.9%) > Holiday impact (+7.4%)

### 3. Apply Insights to Feature Engineering

Use findings to:

- Select appropriate lag windows
- Choose rolling window sizes
- Identify critical categorical features
- Determine segmentation strategy

---

## Confirmation

✅ **READ-ONLY Phase:** No data modifications made  
✅ **No data cleaning:** All analysis on Phase 3 clean data  
✅ **No feature engineering:** Observation only  
✅ **Business insights documented:** Ready for Phase 5

---

## Next Steps

Proceed to **Phase 5: Feature Engineering** using insights from this phase:

1. Implement recommended lag features
2. Create rolling statistics with identified windows
3. Encode seasonality features
4. Add calendar and promotional features
5. Include product segmentation features

---

**Phase 4 Status:** ✅ COMPLETE  
**Date Completed:** 2026-01-24  
**Next Phase:** Phase 5 - Feature Engineering
