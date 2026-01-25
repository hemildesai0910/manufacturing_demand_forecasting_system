# Phase 1: Data Model Design & Synthetic Data Generation

## Industry-Realistic Manufacturing Data Foundation

---

## 1. Executive Summary

This document defines the data architecture for the demand forecasting project, mirroring how real manufacturing companies structure their data across ERP, inventory management, and planning systems. The design reflects industry best practices with normalized tables, realistic relationships, and data quality challenges typical of production environments.

**Key Principles:**

- Multi-table normalized structure (not flat files)
- Reflects real ERP data models (SAP, Oracle, Microsoft Dynamics)
- Includes data quality issues found in real systems
- Supports both transactional operations and analytical forecasting

---

## 2. Data Architecture Overview

### 2.1 System Context

In a real manufacturing company, data flows through multiple systems:

```mermaid
graph LR
    A[ERP System<br/>SAP/Oracle] --> B[Data Warehouse<br/>Snowflake/Redshift]
    C[Inventory System<br/>WMS] --> B
    D[CRM/Sales<br/>Salesforce] --> B
    E[External Sources<br/>Market Data] --> B
    B --> F[Analytics Layer<br/>Forecasting Models]

    style A fill:#e1f5ff
    style C fill:#e1f5ff
    style D fill:#e1f5ff
    style B fill:#fff4e1
    style F fill:#e8f5e9
```

### 2.2 Data Model Entity Relationship Diagram

```mermaid
erDiagram
    PRODUCT_MASTER ||--o{ DEMAND_HISTORY : "has"
    PRODUCT_MASTER ||--o{ INVENTORY_SNAPSHOT : "has"
    PRODUCT_MASTER }o--|| PRODUCT_CATEGORY : "belongs to"
    PRODUCT_MASTER }o--|| LOCATION : "stored at"
    DEMAND_HISTORY }o--|| LOCATION : "sold at"
    DEMAND_HISTORY }o--o| PROMOTIONS : "affected by"
    INVENTORY_SNAPSHOT }o--|| LOCATION : "stored at"
    CALENDAR ||--o{ DEMAND_HISTORY : "date"
    CALENDAR ||--o{ INVENTORY_SNAPSHOT : "date"

    PRODUCT_MASTER {
        string sku_id PK
        string product_name
        string category_id FK
        string subcategory
        decimal unit_cost
        decimal list_price
        string lifecycle_stage
        date introduction_date
        int lead_time_days
        decimal weight_kg
        string supplier_id
    }

    PRODUCT_CATEGORY {
        string category_id PK
        string category_name
        string category_type
        string business_unit
    }

    LOCATION {
        string location_id PK
        string location_name
        string location_type
        string region
        string country
    }

    DEMAND_HISTORY {
        int transaction_id PK
        string sku_id FK
        string location_id FK
        date transaction_date FK
        int quantity_sold
        decimal revenue
        decimal discount_pct
        string order_type
        string customer_segment
        string promotion_id FK
    }

    INVENTORY_SNAPSHOT {
        int snapshot_id PK
        string sku_id FK
        string location_id FK
        date snapshot_date FK
        int on_hand_qty
        int in_transit_qty
        int reserved_qty
        int available_qty
        decimal inventory_value
        int days_of_supply
    }

    PROMOTIONS {
        string promotion_id PK
        string promotion_name
        date start_date
        date end_date
        string promotion_type
        decimal discount_pct
        string applicable_categories
    }

    CALENDAR {
        date calendar_date PK
        int year
        int quarter
        int month
        int week
        int day_of_week
        boolean is_holiday
        string holiday_name
        boolean is_weekend
        boolean is_working_day
    }
```

---

## 3. Table Definitions & Industry Rationale

### 3.1 Product Master Data (`product_master`)

**Industry Purpose:**  
The single source of truth for all product information. In real companies, this is maintained in the ERP system's material master module (SAP MM, Oracle Inventory). This table is critical for:

- SKU identification and classification
- Cost accounting and pricing
- Supply planning (lead times, suppliers)
- Product lifecycle management

**Schema:** 

| Column Name         | Data Type      | Description                   | Business Rationale                                  |
| ------------------- | -------------- | ----------------------------- | --------------------------------------------------- |
| `sku_id`            | VARCHAR(20) PK | Unique product identifier     | Primary key; often alphanumeric (e.g., "SKU-12345") |
| `product_name`      | VARCHAR(200)   | Descriptive product name      | Human-readable description                          |
| `category_id`       | VARCHAR(10) FK | Product category code         | Links to category hierarchy                         |
| `subcategory`       | VARCHAR(50)    | Product subcategory           | Finer classification within category                |
| `unit_cost`         | DECIMAL(10,2)  | Standard manufacturing cost   | Used for inventory valuation (COGS)                 |
| `list_price`        | DECIMAL(10,2)  | Standard selling price        | Base price before discounts                         |
| `lifecycle_stage`   | VARCHAR(20)    | Product lifecycle phase       | NEW, GROWTH, MATURE, DECLINE, OBSOLETE              |
| `introduction_date` | DATE           | Product launch date           | Important for new product forecasting               |
| `lead_time_days`    | INTEGER        | Supplier/production lead time | Critical for inventory planning                     |
| `weight_kg`         | DECIMAL(8,3)   | Product weight                | Used for logistics planning                         |
| `supplier_id`       | VARCHAR(20)    | Primary supplier code         | Supply chain traceability                           |
| `min_order_qty`     | INTEGER        | Minimum order quantity        | Manufacturing/supplier constraint                   |
| `product_family`    | VARCHAR(50)    | Product family grouping       | Hierarchical forecasting                            |
| `is_active`         | BOOLEAN        | Active/inactive flag          | Discontinued products still in history              |

**Why This Matters:**

- **Hierarchical Forecasting:** Category/family allow bottom-up and top-down forecasting
- **ABC Classification:** Cost and price help classify SKUs by value
- **Lifecycle Management:** New products need different forecasting approaches than mature ones
- **Supply Constraints:** Lead time and MOQ affect inventory policies

**Real-World Data Quality Issues:**

- ❌ Missing or outdated supplier information
- ❌ Inconsistent category assignments
- ❌ Products marked active but haven't sold in 12+ months
- ❌ Cost/price mismatches or zeros

---

### 3.2 Product Category Hierarchy (`product_category`)

**Industry Purpose:**  
Enables hierarchical aggregation and category-level planning. Real companies forecast at multiple levels (SKU, subcategory, category, division) and reconcile them.

**Schema:**

| Column Name        | Data Type      | Description             | Business Rationale                  |
| ------------------ | -------------- | ----------------------- | ----------------------------------- |
| `category_id`      | VARCHAR(10) PK | Category identifier     | Primary key                         |
| `category_name`    | VARCHAR(100)   | Category description    | E.g., "Power Tools", "Fasteners"    |
| `category_type`    | VARCHAR(50)    | Category classification | A/B/C based on revenue contribution |
| `business_unit`    | VARCHAR(50)    | Owning business unit    | Organizational structure            |
| `category_manager` | VARCHAR(100)   | Responsible person      | Accountability                      |

**Why This Matters:**

- Enables top-down forecasting constraints
- Supports category-level promotions
- Allows segment-specific model tuning

---

### 3.3 Location Master (`location`)

**Industry Purpose:**  
Manufacturing companies operate multiple facilities, warehouses, and distribution centers. Location-specific demand patterns differ due to regional preferences, seasonality, and market maturity.

**Schema:**

| Column Name      | Data Type      | Description          | Business Rationale                |
| ---------------- | -------------- | -------------------- | --------------------------------- |
| `location_id`    | VARCHAR(10) PK | Location identifier  | Primary key (e.g., "DC-001")      |
| `location_name`  | VARCHAR(100)   | Location description | "Chicago Distribution Center"     |
| `location_type`  | VARCHAR(20)    | Facility type        | PLANT, DC, WAREHOUSE, STORE       |
| `region`         | VARCHAR(50)    | Geographic region    | North, South, East, West          |
| `country`        | VARCHAR(50)    | Country code         | For international operations      |
| `timezone`       | VARCHAR(50)    | Time zone            | Operational planning              |
| `capacity_units` | INTEGER        | Storage capacity     | Constraint for inventory planning |

**Why This Matters:**

- Regional demand patterns vary (snow blowers in North, not South)
- Different locations have different lead times
- Multi-echelon inventory optimization requires location hierarchy

---

### 3.4 Demand History / Sales Transactions (`demand_history`)

**Industry Purpose:**  
The core transactional data capturing actual customer demand. In real systems, this comes from:

- ERP sales orders (SAP SD, Oracle OM)
- Point-of-sale (POS) systems
- E-commerce platforms
- Distributor sell-through data

**Schema:**

| Column Name        | Data Type      | Description           | Business Rationale                  |
| ------------------ | -------------- | --------------------- | ----------------------------------- |
| `transaction_id`   | BIGINT PK      | Unique transaction ID | Auto-incrementing primary key       |
| `sku_id`           | VARCHAR(20) FK | Product sold          | Links to product_master             |
| `location_id`      | VARCHAR(10) FK | Selling location      | Links to location                   |
| `transaction_date` | DATE           | Sale date             | Time dimension                      |
| `quantity_sold`    | INTEGER        | Units sold            | Core demand signal                  |
| `revenue`          | DECIMAL(12,2)  | Total revenue         | Quantity × price after discounts    |
| `discount_pct`     | DECIMAL(5,2)   | Discount percentage   | Promotional impact                  |
| `order_type`       | VARCHAR(20)    | Order classification  | REGULAR, RUSH, BACKORDER, SAMPLE    |
| `customer_segment` | VARCHAR(20)    | Customer type         | B2B, B2C, DISTRIBUTOR, OEM          |
| `promotion_id`     | VARCHAR(20) FK | Promotion code        | Links to promotions table           |
| `sales_channel`    | VARCHAR(20)    | Channel               | DIRECT, DISTRIBUTOR, ONLINE, RETAIL |

**Why This Matters:**

- **True Demand vs. Shipments:** Stockouts distort demand (can't sell what you don't have)
- **Promotions:** Spikes in demand during promotions shouldn't be forecasted as baseline
- **Segmentation:** B2B orders are more predictable than B2C
- **Granularity:** Daily data allows weekly/monthly aggregation

**Real-World Data Quality Issues:**

- ❌ Missing transactions during system downtime
- ❌ Returns not properly recorded (negative quantities)
- ❌ Bulk orders skewing demand (one-time large order)
- ❌ Stockout periods showing zero demand (censored data)
- ❌ Promotion IDs not consistently populated

---

### 3.5 Inventory Snapshot (`inventory_snapshot`)

**Industry Purpose:**  
Periodic snapshots of inventory levels. Real companies take daily/weekly snapshots for:

- Inventory valuation (financial reporting)
- Days of supply calculation
- Stockout detection
- Inventory turnover metrics

**Schema:**

| Column Name       | Data Type      | Description          | Business Rationale             |
| ----------------- | -------------- | -------------------- | ------------------------------ |
| `snapshot_id`     | BIGINT PK      | Unique snapshot ID   | Primary key                    |
| `sku_id`          | VARCHAR(20) FK | Product              | Links to product_master        |
| `location_id`     | VARCHAR(10) FK | Storage location     | Links to location              |
| `snapshot_date`   | DATE           | Snapshot date        | Time dimension                 |
| `on_hand_qty`     | INTEGER        | Physical inventory   | Actual stock in warehouse      |
| `in_transit_qty`  | INTEGER        | Incoming shipments   | Orders placed but not received |
| `reserved_qty`    | INTEGER        | Allocated to orders  | Committed but not shipped      |
| `available_qty`   | INTEGER        | Available to promise | on_hand - reserved             |
| `inventory_value` | DECIMAL(12,2)  | Dollar value         | on_hand × unit_cost            |
| `days_of_supply`  | INTEGER        | Coverage days        | on_hand / avg_daily_demand     |
| `reorder_point`   | INTEGER        | Reorder trigger      | When to replenish              |
| `safety_stock`    | INTEGER        | Buffer stock         | Protection against variability |

**Why This Matters:**

- **Stockout Detection:** Zero on_hand with positive demand = stockout
- **Inventory Health:** High days_of_supply = overstocking
- **Forecast Validation:** Compare forecasted demand vs. actual inventory drawdown
- **Supply Planning:** in_transit shows supply pipeline

**Real-World Data Quality Issues:**

- ❌ Negative inventory (system errors)
- ❌ Stale snapshots (not updated daily)
- ❌ Discrepancies between physical count and system
- ❌ Reserved quantity not properly released

---

### 3.6 Promotions Calendar (`promotions`)

**Industry Purpose:**  
Planned promotional events that artificially inflate demand. Real companies run:

- Seasonal sales (Black Friday, holiday sales)
- New product launch promotions
- Clearance sales for end-of-life products
- Trade promotions for distributors

**Schema:**

| Column Name             | Data Type      | Description           | Business Rationale             |
| ----------------------- | -------------- | --------------------- | ------------------------------ |
| `promotion_id`          | VARCHAR(20) PK | Promotion identifier  | Primary key                    |
| `promotion_name`        | VARCHAR(200)   | Promotion description | "Summer Clearance 2024"        |
| `start_date`            | DATE           | Promotion start       | Effective date                 |
| `end_date`              | DATE           | Promotion end         | Expiration date                |
| `promotion_type`        | VARCHAR(30)    | Type of promotion     | DISCOUNT, BOGO, BUNDLE, REBATE |
| `discount_pct`          | DECIMAL(5,2)   | Discount percentage   | Price reduction                |
| `applicable_categories` | VARCHAR(200)   | Affected categories   | Comma-separated category IDs   |
| `applicable_skus`       | TEXT           | Affected SKUs         | Comma-separated SKU IDs        |
| `min_purchase_qty`      | INTEGER        | Minimum quantity      | "Buy 3 get 1 free"             |
| `promotion_budget`      | DECIMAL(12,2)  | Marketing spend       | Investment in promotion        |

**Why This Matters:**

- **Demand Decomposition:** Separate baseline demand from promotional lift
- **Forecast Adjustment:** Future promotions need to be factored into forecasts
- **Cannibalization:** Promotions may steal from future demand
- **ROI Analysis:** Did the promotion generate incremental demand?

---

### 3.7 Calendar Dimension (`calendar`)

**Industry Purpose:**  
Time dimension table with business calendar attributes. Essential for:

- Seasonality detection (monthly, quarterly patterns)
- Holiday impact analysis
- Working day adjustments
- Fiscal calendar alignment

**Schema:**

| Column Name      | Data Type    | Description      | Business Rationale            |
| ---------------- | ------------ | ---------------- | ----------------------------- |
| `calendar_date`  | DATE PK      | Date             | Primary key                   |
| `year`           | INTEGER      | Year             | 2023, 2024, etc.              |
| `quarter`        | INTEGER      | Quarter          | 1, 2, 3, 4                    |
| `month`          | INTEGER      | Month            | 1-12                          |
| `month_name`     | VARCHAR(20)  | Month name       | "January", "February"         |
| `week_of_year`   | INTEGER      | ISO week         | 1-53                          |
| `day_of_week`    | INTEGER      | Day of week      | 1=Monday, 7=Sunday            |
| `day_name`       | VARCHAR(20)  | Day name         | "Monday", "Tuesday"           |
| `is_holiday`     | BOOLEAN      | Holiday flag     | TRUE if holiday               |
| `holiday_name`   | VARCHAR(100) | Holiday name     | "Christmas", "Thanksgiving"   |
| `is_weekend`     | BOOLEAN      | Weekend flag     | Saturday/Sunday               |
| `is_working_day` | BOOLEAN      | Working day flag | Excludes weekends + holidays  |
| `fiscal_year`    | INTEGER      | Fiscal year      | May differ from calendar year |
| `fiscal_quarter` | INTEGER      | Fiscal quarter   | Company-specific              |
| `season`         | VARCHAR(20)  | Season           | SPRING, SUMMER, FALL, WINTER  |

**Why This Matters:**

- **Seasonality:** Detect monthly/quarterly patterns
- **Holiday Effects:** Christmas, Thanksgiving spike demand
- **Working Days:** B2B demand only on working days
- **Fiscal Alignment:** Reporting aligned with company fiscal calendar

---

## 4. Data Generation Strategy

### 4.1 Realistic Data Characteristics

Our synthetic data will mirror real manufacturing challenges:

#### A. Demand Patterns

**1. Trend Components:**

- Growing products: +5% to +15% YoY growth
- Mature products: Flat to +2% growth
- Declining products: -5% to -20% YoY decline

**2. Seasonality:**

- Monthly seasonality (e.g., HVAC products peak in summer/winter)
- Quarterly patterns (B2B purchasing cycles)
- Day-of-week patterns (B2C higher on weekends)

**3. Randomness:**

- Coefficient of variation: 20-40% for stable products, 50-100% for volatile
- Occasional demand spikes (large orders)
- Intermittent demand for slow-movers (many zero-demand days)

**4. Promotional Effects:**

- 30-200% demand lift during promotions
- Post-promotion dip (pantry loading effect)
- Varying effectiveness by product category

**5. Holiday Effects:**

- Major holidays: +50% to +300% (e.g., Christmas for toys)
- Minor holidays: +10% to +30%
- Pre-holiday buildup and post-holiday drop

#### B. SKU Segmentation (ABC Analysis)

| Segment     | % of SKUs | % of Revenue | Demand Pattern                      | Forecast Difficulty    |
| ----------- | --------- | ------------ | ----------------------------------- | ---------------------- |
| **A Items** | 20%       | 80%          | High volume, stable                 | Easy - low MAPE        |
| **B Items** | 30%       | 15%          | Medium volume, moderate variability | Medium - moderate MAPE |
| **C Items** | 50%       | 5%           | Low volume, intermittent            | Hard - high MAPE       |

#### C. Product Lifecycle Distribution

| Stage        | % of SKUs | Characteristics                                 |
| ------------ | --------- | ----------------------------------------------- |
| **New**      | 10%       | <6 months old, limited history, high growth     |
| **Growth**   | 20%       | 6-18 months, rapid growth, increasing awareness |
| **Mature**   | 50%       | 18+ months, stable demand, predictable          |
| **Decline**  | 15%       | Negative growth, being phased out               |
| **Obsolete** | 5%        | No recent sales, inventory clearance            |

#### D. Data Quality Issues (Realistic Imperfections)

| Issue Type                  | Prevalence        | Impact                                        |
| --------------------------- | ----------------- | --------------------------------------------- |
| **Missing values**          | 2-5% of records   | Promotion IDs, customer segments not captured |
| **Outliers**                | 1-2% of records   | Data entry errors, bulk orders                |
| **Stockouts**               | 5-10% of SKU-days | Zero demand when actually out of stock        |
| **Duplicate records**       | 0.5%              | System errors, double-posting                 |
| **Negative quantities**     | 0.3%              | Returns not properly handled                  |
| **Inconsistent categories** | 3%                | Products miscategorized                       |

### 4.2 Data Volume Specifications

**Time Period:** 3 years (2022-01-01 to 2024-12-31)

- Training period: 2022-01-01 to 2024-09-30 (33 months)
- Validation period: 2024-10-01 to 2024-12-31 (3 months)

**Scale:**

- **Products:** 500 SKUs (mirrors mid-sized manufacturer)
  - 100 A items (fast-movers)
  - 150 B items (medium-movers)
  - 250 C items (slow-movers)
- **Locations:** 5 locations (3 DCs, 2 plants)
- **Categories:** 10 product categories
- **Daily transactions:** ~2,000-5,000 per day
- **Total demand records:** ~3-4 million rows
- **Inventory snapshots:** ~550,000 rows (500 SKUs × 5 locations × 365 days × 3 years)

---

## 5. How This Data Will Be Used for Forecasting

### 5.1 Feature Engineering Pipeline

From these tables, we'll create features for ML models:

#### Time-Based Features

- Lag features: demand_t-1, demand_t-7, demand_t-30
- Rolling statistics: 7-day MA, 30-day MA, 90-day MA
- Rolling volatility: std_dev over windows
- Year-over-year growth rates

#### Calendar Features

- Month, quarter, day_of_week (from calendar table)
- Holiday flags and proximity to holidays
- Season indicators
- Working day adjustments

#### Product Features

- Category, subcategory (from product_master)
- Lifecycle stage
- Price, cost, margin
- Lead time (affects safety stock)

#### Promotional Features

- Is_promotion flag
- Promotion type
- Days since last promotion
- Promotion frequency (count in last 90 days)

#### Inventory Features

- Days of supply
- Stockout flags (on_hand = 0 with demand > 0)
- Inventory turnover rate
- Fill rate (% of demand met)

### 5.2 Forecasting Workflow

```mermaid
graph TD
    A[Raw Data Tables] --> B[Data Quality Checks]
    B --> C[Feature Engineering]
    C --> D[Train/Test Split]
    D --> E[Model Training]
    E --> F[Forecast Generation]
    F --> G[Forecast Evaluation]
    G --> H[Inventory Planning]

    C --> C1[Lag Features]
    C --> C2[Calendar Features]
    C --> C3[Product Features]
    C --> C4[Promotion Features]

    E --> E1[Statistical Models<br/>ARIMA, ETS]
    E --> E2[ML Models<br/>XGBoost, LightGBM]
    E --> E3[Deep Learning<br/>LSTM, Transformer]

    style A fill:#e1f5ff
    style C fill:#fff4e1
    style E fill:#f3e5f5
    style F fill:#e8f5e9
```

### 5.3 Forecasting Use Cases

| Use Case                      | Data Required                             | Output                      | Business Impact               |
| ----------------------------- | ----------------------------------------- | --------------------------- | ----------------------------- |
| **Monthly S&OP**              | Aggregated monthly demand by category     | 12-month forecast           | Production capacity planning  |
| **Weekly Replenishment**      | SKU-location-week demand                  | 4-week forecast             | Purchase order generation     |
| **Safety Stock Optimization** | Demand variability, lead time             | Optimal safety stock levels | Reduce inventory 15-20%       |
| **New Product Forecasting**   | Similar product history, lifecycle curves | Launch forecast             | Avoid stockouts or excess     |
| **Promotional Planning**      | Historical promotion lift                 | Expected promotion impact   | ROI-driven promotion calendar |

---

## 6. Next Steps

### 6.1 Data Generation Implementation

1. **Create Python data generation scripts** using:
   - `pandas` for data manipulation
   - `numpy` for random number generation
   - `faker` for realistic names/descriptions
   - Custom functions for demand patterns (trend + seasonality + noise)

2. **Generate each table** with realistic distributions and relationships

3. **Introduce data quality issues** systematically (missing values, outliers)

4. **Validate data** against business rules and statistical properties

5. **Export to CSV/Parquet** for easy loading into analytics tools

### 6.2 Data Profiling & Documentation

1. **Generate data quality report:**
   - Completeness (% non-null)
   - Uniqueness (duplicate detection)
   - Validity (range checks)
   - Consistency (referential integrity)

2. **Create data dictionary** with:
   - Column definitions
   - Sample values
   - Business rules
   - Data lineage

3. **Statistical summary:**
   - Demand distribution by SKU segment
   - Seasonality indices
   - Promotion effectiveness
   - Inventory turnover rates

---

## 7. Industry Alignment Checklist

✅ **Multi-table normalized structure** (not flat files)  
✅ **Realistic primary/foreign key relationships**  
✅ **Product hierarchy** (category, subcategory, family)  
✅ **Location dimension** (multi-site operations)  
✅ **Transactional demand data** (daily granularity)  
✅ **Inventory snapshots** (periodic state capture)  
✅ **Promotional calendar** (planned events)  
✅ **Calendar dimension** (time intelligence)  
✅ **Data quality issues** (missing values, outliers, stockouts)  
✅ **ABC segmentation** (fast/medium/slow movers)  
✅ **Product lifecycle stages** (new, growth, mature, decline)  
✅ **Realistic demand patterns** (trend + seasonality + noise)  
✅ **Promotional effects** (lift and post-promotion dip)  
✅ **Holiday impacts** (seasonal spikes)

---

**Document Status:** Phase 1 - Data Model Design Complete  
**Next Deliverable:** Python scripts for synthetic data generation  
**Timeline:** Ready for implementation
