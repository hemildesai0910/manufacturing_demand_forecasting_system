# Phase 2: Data Quality Issues - Industry Reality Simulation

## Executive Summary

This document catalogs realistic data quality issues commonly found in manufacturing ERP, inventory management, and sales systems. These issues will be intentionally introduced into the Phase 1 clean datasets to simulate real-world data challenges that data scientists face in production environments.

**Purpose:** Expose learners to realistic data quality problems before modeling  
**Approach:** Strategic corruption based on industry patterns, not random noise  
**Outcome:** Datasets that require rigorous cleaning and validation before use

---

## Industry Context: Why Manufacturing Data is Messy

### Real-World Challenges

Manufacturing companies face unique data quality challenges due to:

1. **Legacy Systems:** 20-30 year old ERP systems with accumulated technical debt
2. **Manual Data Entry:** Warehouse staff, planners, and sales teams entering data by hand
3. **System Integration:** Multiple systems (ERP, WMS, CRM, MES) with inconsistent data exchange
4. **Process Gaps:** Lack of validation rules, data governance, and quality controls
5. **Organizational Silos:** Different departments maintaining separate data sources
6. **High Transaction Volume:** Millions of transactions with limited quality checks
7. **Time Pressure:** Operational urgency prioritizes speed over accuracy

### Industry Statistics

Based on real-world manufacturing data quality studies:

- **Missing Data:** 5-15% of critical fields have missing values
- **Duplicates:** 2-5% of records are duplicates due to system retries or manual re-entry
- **Outliers:** 1-3% of transactions are outliers (legitimate or errors)
- **Inconsistent Formats:** 10-20% of date/text fields have formatting issues
- **Referential Integrity:** 3-7% of foreign keys don't match master data
- **Data Entry Errors:** 2-8% of manually entered values contain typos or wrong units

---

## Data Quality Issue Catalog

### 1. Missing Values (Strategic, Not Random)

#### Issue Description

Critical fields contain NULL or empty values, making analysis impossible.

#### Why This Happens in Manufacturing

| Scenario                  | Business Context                                  | Affected Fields                    |
| ------------------------- | ------------------------------------------------- | ---------------------------------- |
| **System Downtime**       | ERP crashes during transaction processing         | `promotion_id`, `customer_segment` |
| **Manual Entry Skipped**  | Warehouse staff skip optional fields to save time | `supplier_id`, `sales_channel`     |
| **Integration Failures**  | API timeout between systems                       | `promotion_id`, `discount_pct`     |
| **New Product Launch**    | Product created before supplier assigned          | `supplier_id`, `lead_time_days`    |
| **Legacy Data Migration** | Old data missing fields not in legacy system      | `subcategory`, `product_family`    |

#### Corruption Strategy

- **Product Master:** 5-8% missing `supplier_id` (supplier not yet assigned)
- **Product Master:** 3-5% missing `subcategory` (legacy data migration)
- **Demand History:** 10-15% missing `promotion_id` (not captured in POS)
- **Demand History:** 5-8% missing `customer_segment` (B2C transactions)
- **Demand History:** 2-3% missing `sales_channel` (system integration failure)

#### Example Dirty Records

```csv
# Product with missing supplier
SKU-00123,Power Drill Pro,CAT-001,Drills,125.50,299.99,MATURE,2020-01-15,45,2.5,,50,Power Tools Family 1,True,A

# Demand with missing promotion and segment
12345,SKU-00456,DC-001,2024-03-15,25,1250.00,0,REGULAR,,,DIRECT
```

---

### 2. Duplicate Records

#### Issue Description

Same transaction appears multiple times due to system retries, manual re-entry, or batch job failures.

#### Why This Happens in Manufacturing

| Scenario               | Business Context                                         | Impact                |
| ---------------------- | -------------------------------------------------------- | --------------------- |
| **System Retry Logic** | Network timeout causes transaction to be submitted twice | Inflated demand       |
| **Manual Upload**      | Planner uploads same Excel file twice                    | Duplicate inventory   |
| **Batch Job Failure**  | ETL job runs twice due to error handling bug             | Double-counting       |
| **User Error**         | Sales rep creates duplicate order                        | Revenue overstatement |

#### Corruption Strategy

- **Demand History:** 2-3% duplicate transactions (exact copies with different IDs)
- **Demand History:** 1-2% near-duplicates (same SKU/location/date, different quantities)
- **Inventory Snapshots:** 1% duplicate snapshots (same SKU/location/date)

#### Example Dirty Records

```csv
# Exact duplicates (different transaction IDs)
12345,SKU-00789,DC-002,2024-05-10,15,750.00,10,REGULAR,B2B,PROMO-0012,DIRECT
12346,SKU-00789,DC-002,2024-05-10,15,750.00,10,REGULAR,B2B,PROMO-0012,DIRECT

# Near-duplicates (slightly different quantities)
12347,SKU-00789,DC-002,2024-05-10,15,750.00,10,REGULAR,B2B,PROMO-0012,DIRECT
12348,SKU-00789,DC-002,2024-05-10,16,800.00,10,REGULAR,B2B,PROMO-0012,DIRECT
```

---

### 3. Data Entry Errors

#### Issue Description

Typos, wrong units, decimal point errors, and copy-paste mistakes.

#### Why This Happens in Manufacturing

| Error Type              | Business Context                     | Example                                   |
| ----------------------- | ------------------------------------ | ----------------------------------------- |
| **Decimal Point Error** | Planner enters 1000 instead of 10.00 | Quantity: 1000 vs 10                      |
| **Unit Confusion**      | Weight entered in lbs instead of kg  | Weight: 50 lbs → 50 kg                    |
| **Copy-Paste Error**    | Wrong SKU ID pasted from Excel       | SKU-00123 → SKU-00124                     |
| **Typo in Category**    | Manual category assignment           | "CAT-001" → "CAT-01"                      |
| **Negative Sign Error** | Returns entered as negative sales    | Quantity: -50 (should be positive return) |

#### Corruption Strategy

- **Product Master:** 2-3% typos in `category_id` ("CAT-01" instead of "CAT-001")
- **Product Master:** 1-2% decimal errors in `unit_cost` (10x or 0.1x actual)
- **Demand History:** 1-2% extreme quantities (1000x normal due to decimal error)
- **Demand History:** 0.5-1% wrong SKU IDs (off by one digit)
- **Inventory Snapshots:** 1-2% negative `on_hand_qty` (system bug)

#### Example Dirty Records

```csv
# Typo in category ID
SKU-00234,Hydraulic Pump,CAT-06,Pumps,450.00,1125.00,MATURE,2019-06-20,60,15.5,SUP-015,25,Hydraulics Family 2,True,A

# Decimal point error in quantity (should be 5, entered as 500)
45678,SKU-00567,DC-003,2024-06-15,500,25000.00,0,REGULAR,B2B,,DIRECT

# Negative inventory (system error)
78901,SKU-00890,DC-001,2024-07-01,-150,0,0,0,0.00,0,0,0
```

---

### 4. Outliers (Legitimate vs. Errors)

#### Issue Description

Extreme values that may be legitimate (bulk orders, promotions) or errors (data entry mistakes).

#### Why This Happens in Manufacturing

| Outlier Type          | Business Context                | Legitimate? |
| --------------------- | ------------------------------- | ----------- |
| **Bulk Order**        | Distributor places annual order | ✅ Yes      |
| **Promotional Spike** | Black Friday 10x normal demand  | ✅ Yes      |
| **Data Entry Error**  | Extra zero added (50 → 500)     | ❌ No       |
| **System Glitch**     | Quantity multiplied by price    | ❌ No       |
| **Return Processing** | Large return not flagged        | ❌ No       |

#### Corruption Strategy

- **Demand History:** 1-2% legitimate outliers (10-50x normal demand during promotions)
- **Demand History:** 0.5-1% error outliers (100-1000x normal due to data entry)
- **Product Master:** 1% price outliers (list_price < unit_cost, margin errors)
- **Inventory Snapshots:** 1-2% extreme `days_of_supply` (999 or 0)

#### Example Dirty Records

```csv
# Legitimate outlier (Black Friday bulk order)
56789,SKU-00345,DC-002,2024-11-29,500,24950.00,50,REGULAR,DISTRIBUTOR,PROMO-0045,DIRECT

# Error outlier (data entry mistake - should be 5)
56790,SKU-00345,DC-002,2024-12-05,5000,249500.00,0,REGULAR,B2B,,DIRECT

# Price error (list price < unit cost)
SKU-00678,Budget Wrench,CAT-002,Wrenches,45.00,35.00,DECLINE,2018-03-10,14,0.8,SUP-022,50,Hand Tools Family 1,True,B
```

---

### 5. Date/Time Inconsistencies

#### Issue Description

Incorrect date formats, future dates, dates before product introduction, timezone issues.

#### Why This Happens in Manufacturing

| Issue                    | Business Context                         | Example                               |
| ------------------------ | ---------------------------------------- | ------------------------------------- |
| **Future Dates**         | System clock wrong or manual entry error | Transaction date: 2025-12-31          |
| **Past Dates**           | Backdated transactions for accounting    | Transaction date: 2020-01-01          |
| **Before Introduction**  | Demand before product launch date        | Demand: 2023-01-01, Intro: 2023-06-01 |
| **Timezone Issues**      | Global operations with inconsistent TZ   | Date shifts by ±1 day                 |
| **Format Inconsistency** | MM/DD/YYYY vs YYYY-MM-DD                 | "03/15/2024" vs "2024-03-15"          |

#### Corruption Strategy

- **Demand History:** 0.5-1% future dates (system clock error)
- **Demand History:** 1-2% dates before product introduction
- **Product Master:** 0.5% introduction dates in future
- **Inventory Snapshots:** 0.5% snapshot dates not on Monday (should be weekly Monday)

#### Example Dirty Records

```csv
# Future date (system clock error)
67890,SKU-00456,DC-001,2025-12-31,10,500.00,0,REGULAR,B2B,,ONLINE

# Demand before product introduction
# Product intro: 2024-01-15, Demand: 2023-12-01
67891,SKU-00999,DC-002,2023-12-01,5,250.00,0,REGULAR,B2C,,RETAIL

# Future introduction date
SKU-00777,Future Product,CAT-005,Switches,25.00,62.50,NEW,2025-06-01,21,0.3,SUP-018,100,Electrical Family 3,True,A
```

---

### 6. Referential Integrity Violations

#### Issue Description

Foreign keys reference non-existent master data records.

#### Why This Happens in Manufacturing

| Violation Type            | Business Context                               | Impact                                |
| ------------------------- | ---------------------------------------------- | ------------------------------------- |
| **Orphaned Transactions** | Product deleted but transactions remain        | Can't join to product master          |
| **Wrong Location Code**   | Typo in location ID                            | Can't aggregate by location           |
| **Invalid Promotion ID**  | Promotion deleted or never created             | Can't analyze promotion effectiveness |
| **Mismatched Category**   | Product recategorized but old data not updated | Inconsistent category analysis        |

#### Corruption Strategy

- **Demand History:** 1-2% invalid `sku_id` (SKU doesn't exist in product_master)
- **Demand History:** 0.5-1% invalid `location_id` (location doesn't exist)
- **Demand History:** 2-3% invalid `promotion_id` (promotion doesn't exist)
- **Product Master:** 1-2% invalid `category_id` (category doesn't exist)

#### Example Dirty Records

```csv
# Invalid SKU (doesn't exist in product_master)
78901,SKU-99999,DC-001,2024-08-15,10,500.00,0,REGULAR,B2B,,DIRECT

# Invalid location (doesn't exist in locations)
78902,SKU-00123,DC-999,2024-08-15,10,500.00,0,REGULAR,B2B,,DIRECT

# Invalid promotion (doesn't exist in promotions)
78903,SKU-00123,DC-001,2024-08-15,10,450.00,10,REGULAR,B2B,PROMO-9999,DIRECT

# Invalid category (doesn't exist in product_categories)
SKU-00888,Mystery Product,CAT-999,Unknown,50.00,125.00,MATURE,2020-01-01,30,5.0,SUP-010,10,Unknown Family,True,B
```

---

### 7. Inconsistent Formatting

#### Issue Description

Same data represented in different formats across records.

#### Why This Happens in Manufacturing

| Inconsistency              | Business Context                           | Example                 |
| -------------------------- | ------------------------------------------ | ----------------------- |
| **Case Sensitivity**       | Manual entry with different capitalization | "B2B" vs "b2b"          |
| **Whitespace**             | Leading/trailing spaces                    | "DC-001 " vs "DC-001"   |
| **Abbreviations**          | Different abbreviations for same value     | "DIST" vs "DISTRIBUTOR" |
| **Boolean Representation** | True/False vs 1/0 vs Y/N                   | "True" vs "1" vs "Y"    |

#### Corruption Strategy

- **Demand History:** 2-3% case inconsistencies in `customer_segment` ("B2B" vs "b2b")
- **Demand History:** 1-2% whitespace in `location_id` ("DC-001 " vs "DC-001")
- **Product Master:** 2-3% case inconsistencies in `lifecycle_stage` ("MATURE" vs "Mature")
- **Locations:** 1% trailing spaces in `location_id`

#### Example Dirty Records

```csv
# Case inconsistency
89012,SKU-00234,DC-001,2024-09-10,15,750.00,0,REGULAR,b2b,,DIRECT

# Whitespace
89013,SKU-00234,DC-001 ,2024-09-10,15,750.00,0,REGULAR,B2B,,DIRECT

# Lifecycle case inconsistency
SKU-00999,Test Product,CAT-003,Bolts,5.00,12.50,Mature,2019-01-01,14,0.1,SUP-005,100,Fasteners Family 1,True,C
```

---

### 8. Negative or Zero Values Where Inappropriate

#### Issue Description

Negative quantities, zero prices, negative inventory where business logic doesn't allow.

#### Why This Happens in Manufacturing

| Issue                  | Business Context                         | Cause                                 |
| ---------------------- | ---------------------------------------- | ------------------------------------- |
| **Negative Demand**    | Returns processed as negative sales      | Should be separate return transaction |
| **Zero Price**         | Promotional giveaway or data entry error | Missing price or free sample          |
| **Negative Inventory** | System bug or incorrect adjustment       | Inventory adjustment error            |
| **Zero Lead Time**     | Missing data or same-day delivery        | Data not captured                     |

#### Corruption Strategy

- **Demand History:** 0.5-1% negative `quantity_sold` (returns as negative sales)
- **Demand History:** 0.3-0.5% zero `revenue` (free samples or errors)
- **Product Master:** 0.5-1% zero `unit_cost` or `list_price`
- **Inventory Snapshots:** 0.5-1% negative `on_hand_qty`

#### Example Dirty Records

```csv
# Negative quantity (return as negative sale)
90123,SKU-00567,DC-002,2024-10-15,-25,-1250.00,0,REGULAR,B2C,,RETAIL

# Zero revenue (free sample or error)
90124,SKU-00567,DC-002,2024-10-16,10,0.00,0,SAMPLE,B2B,,DIRECT

# Zero price
SKU-01000,Free Sample,CAT-004,Gloves,0.00,0.00,NEW,2024-01-01,7,0.2,SUP-030,1000,Safety Family 1,True,C
```

---

## Corruption Implementation Plan

### Phase 2A: Backup Original Data

```bash
# Create backup of clean data
cp -r data/ data_clean_backup/
```

### Phase 2B: Apply Corruption Script

Create `introduce_data_quality_issues.py` that:

1. Loads all clean CSV files
2. Applies strategic corruption based on patterns above
3. Saves corrupted files to `data/` (overwriting clean data)
4. Generates corruption report showing what was changed

### Phase 2C: Corruption Severity Levels

| Severity     | % of Data Affected | Impact on Modeling                       |
| ------------ | ------------------ | ---------------------------------------- |
| **Critical** | 5-15%              | Model will fail or produce wrong results |
| **High**     | 2-5%               | Significant accuracy degradation         |
| **Medium**   | 1-2%               | Moderate accuracy impact                 |
| **Low**      | 0.3-1%             | Minor impact, edge cases                 |

### Phase 2D: Corruption Distribution

| Issue Type            | Product Master | Demand History | Inventory | Priority |
| --------------------- | -------------- | -------------- | --------- | -------- |
| Missing Values        | 5-8%           | 10-15%         | 2-3%      | Critical |
| Duplicates            | 0%             | 2-3%           | 1%        | High     |
| Data Entry Errors     | 2-3%           | 1-2%           | 1-2%      | High     |
| Outliers              | 1%             | 1-2%           | 1-2%      | Medium   |
| Date Issues           | 0.5%           | 1-2%           | 0.5%      | Medium   |
| Referential Integrity | 1-2%           | 3-4%           | 0%        | Critical |
| Formatting            | 2-3%           | 2-3%           | 1%        | Low      |
| Negative/Zero Values  | 0.5-1%         | 0.5-1%         | 0.5-1%    | Medium   |

---

## Expected Outcomes

After corruption, the datasets should:

❌ **Fail basic validation checks**  
❌ **Produce errors when joining tables**  
❌ **Have inconsistent aggregations**  
❌ **Contain impossible values**  
❌ **Require extensive cleaning before modeling**

✅ **Look realistic (not obviously corrupted)**  
✅ **Reflect real manufacturing data challenges**  
✅ **Force learners to implement data quality checks**  
✅ **Teach importance of data validation**

---

## Next Steps (Phase 3)

After corruption is complete, Phase 3 will focus on:

1. **Data Profiling:** Detect and quantify quality issues
2. **Validation Rules:** Define business rules and constraints
3. **Cleaning Strategies:** Decide how to handle each issue type
4. **Implementation:** Clean the data systematically
5. **Quality Metrics:** Measure improvement after cleaning

---

**Phase 2 Status:** Ready for Implementation  
**Corruption Script:** To be created  
**Target:** Realistic, believable data quality issues that require professional data cleaning
