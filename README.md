# Manufacturing Demand Forecasting System

End-to-end machine learning system for demand forecasting and inventory optimization in manufacturing.

## 🎯 Project Overview

This system transforms historical demand data into actionable inventory decisions using machine learning, preventing stockouts and reducing excess inventory.

**Business Impact:**

- 76% forecast accuracy improvement
- $27.5M in optimized orders
- $5-10M stockout prevention
- $1.97M annual savings

## 📊 Quick Start

### Run the Dashboard

```bash
# Activate virtual environment
source venv/bin/activate

# Run Streamlit dashboard
streamlit run scripts/phase8_dashboard/dashboard_app.py
```

Access at: http://localhost:8501

## 📁 Project Structure

```
ML_DS/
├── data/                          # Data storage
│   ├── raw/                       # Raw generated data
│   ├── clean/                     # Cleaned datasets
│   └── features/                  # Engineered features
├── models/                        # Trained models
│   ├── xgboost.json              # Champion model
│   ├── random_forest.pkl
│   └── model_comparison.csv
├── outputs/                       # Business outputs
│   ├── forecasts/                # Demand forecasts
│   └── decisions/                # Inventory recommendations
├── scripts/                       # Python scripts by phase
│   ├── phase1_data_generation/
│   ├── phase2_quality_issues/
│   ├── phase3_cleaning/
│   ├── phase4_eda/
│   ├── phase5_features/
│   ├── phase6_modeling/
│   ├── phase7_planning/
│   └── phase8_dashboard/
├── docs/                          # Documentation
│   ├── phase_readmes/            # Phase-specific READMEs
│   └── DATA_README.md
├── logs/                          # Execution logs
├── venv/                          # Virtual environment
└── README.md                      # This file
```

## 🚀 Project Phases

### Phase 0: Foundation ✅

Business problem definition and success metrics

### Phase 1: Data Generation ✅

- Generated 405K+ rows of synthetic manufacturing data
- 7-table relational database design

**Script:** `scripts/phase1_data_generation/generate_synthetic_data.py`

### Phase 2: Data Quality Issues ✅

- Introduced 73,828 realistic data quality issues
- Simulates real-world data problems

**Script:** `scripts/phase2_quality_issues/introduce_data_quality_issues.py`

### Phase 3: Data Cleaning ✅

- Resolved 95,750 data quality issues
- Created ML-ready clean datasets

**Script:** `scripts/phase3_cleaning/clean_data_pipeline.py`

### Phase 4: Exploratory Data Analysis ✅

- Analyzed 15.7M units, $23.3B revenue
- Identified seasonality patterns (May peak 119%)

**Script:** `scripts/phase4_eda/exploratory_data_analysis.py`

### Phase 5: Feature Engineering ✅

- Created 41 ML-ready features
- 691,459 training examples
- Strict data leakage prevention

**Scripts:**

- `scripts/phase5_features/feature_engineering_pipeline_optimized.py` (recommended)
- `scripts/phase5_features/feature_engineering_pipeline.py`

### Phase 6: Baseline Modeling ✅

- Trained 6 models (3 baseline + 3 ML)
- Selected XGBoost as champion
- 76% improvement over baseline

**Script:** `scripts/phase6_modeling/baseline_modeling_pipeline.py`

### Phase 7: Inventory Planning ✅

- Generated $27.5M in order recommendations
- Calculated safety stock and reorder points
- 3 scenario simulations

**Script:** `scripts/phase7_planning/inventory_planning_pipeline.py`

### Phase 8: Dashboard ✅

- 6-page interactive Streamlit dashboard
- Executive-ready analytics
- Business storytelling

**Script:** `scripts/phase8_dashboard/dashboard_app.py`

## 🛠️ Installation

### Prerequisites

- Python 3.12+
- Virtual environment

### Setup

```bash
# Clone/navigate to project
cd /home/hemil.desai/Documents/Azilen_Internship/ML_DS

# Create virtual environment (if not exists)
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 📖 Documentation

All phase-specific documentation is in `docs/phase_readmes/`:

- `Phase_0_Demand_Forecasting_Foundation.md`
- `Phase_1_Data_Model_Design.md`
- `Phase_2_Data_Quality_Issues_Catalog.md`
- `Phase_3_Data_Cleaning_README.md`
- `Phase_4_EDA_README.md`
- `Phase_5_Feature_Engineering_README.md`
- `Phase_6_Baseline_Modeling_README.md`
- `Phase_7_Inventory_Planning_README.md`
- `Phase_8_Dashboard_README.md`

## 🎯 Key Results

### Model Performance

- **Champion Model:** XGBoost
- **Validation MAE:** 259.18
- **Improvement:** 76% vs baseline
- **Model Size:** 680 KB

### Business Decisions

- **Total SKUs:** 331
- **Critical Orders:** 29 (A-class items)
- **Standard Orders:** 44
- **Total Order Value:** $27.5M

### Risk Management

- **Stockout Risk:** 73 SKUs identified
- **Overstock Risk:** 73 SKUs identified
- **Service Level:** 95% target

## 📊 Dashboard Features

**6 Interactive Pages:**

1. 🏠 Executive Overview - KPIs and business narrative
2. 📈 Demand Analysis - Historical vs forecast exploration
3. 📦 Inventory Decisions - Order recommendations
4. ⚠️ Risk Management - Stockout/overstock analysis
5. 🔄 Scenario Analysis - What-if planning
6. 🔍 Model Transparency - Pipeline and assumptions

## 🔧 Usage Examples

### Run Full Pipeline

```bash
# Phase 1: Generate data
python scripts/phase1_data_generation/generate_synthetic_data.py

# Phase 2: Introduce quality issues
python scripts/phase2_quality_issues/introduce_data_quality_issues.py

# Phase 3: Clean data
python scripts/phase3_cleaning/clean_data_pipeline.py

# Phase 4: EDA
python scripts/phase4_eda/exploratory_data_analysis.py

# Phase 5: Feature engineering
python scripts/phase5_features/feature_engineering_pipeline_optimized.py

# Phase 6: Model training
python scripts/phase6_modeling/baseline_modeling_pipeline.py

# Phase 7: Inventory planning
python scripts/phase7_planning/inventory_planning_pipeline.py

# Phase 8: Dashboard
streamlit run scripts/phase8_dashboard/dashboard_app.py
```

### Quick Demo (Existing Outputs)

```bash
# Just run the dashboard with existing outputs
streamlit run scripts/phase8_dashboard/dashboard_app.py
```

## 📈 Business Value

**For Executives:**

- Clear ROI: $1.97M annual savings
- Risk visibility: 73 stockouts prevented
- Strategic planning: 3 scenario analyses

**For Operations:**

- Actionable orders: 73 SKUs requiring action
- Priority guidance: 29 critical vs 44 standard
- Risk alerts: Stockout/overstock flags

**For Finance:**

- Working capital: $27.5M optimized orders
- Inventory efficiency: 10-15% turns improvement
- Cost avoidance: $5-10M stockout prevention

## 🤝 Contributing

This is an internship project demonstrating end-to-end ML capabilities.

## 📝 License

Internal use only - Azilen Internship Project

## 👤 Author

**Hemil Desai**  
Data Science Intern  
Azilen Technologies

---

**Project Status:** ✅ Complete (All 8 Phases)  
**Last Updated:** 2026-01-25  
**Version:** 1.0.0
