"""
Manufacturing Demand Forecasting - Synthetic Data Generator
Phase 1: Industry-Realistic Data Generation

This script generates synthetic manufacturing data that mirrors real ERP/inventory systems.
Includes: Product master, demand history, inventory snapshots, promotions, and calendar data.

Author: Data Engineering Team
Date: 2026-01-24
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from faker import Faker
import random
import warnings
warnings.filterwarnings('ignore')

# Set random seeds for reproducibility
np.random.seed(42)
random.seed(42)
fake = Faker()
Faker.seed(42)

# ============================================================================
# CONFIGURATION
# ============================================================================

# Date range
START_DATE = datetime(2022, 1, 1)
END_DATE = datetime(2024, 12, 31)
TOTAL_DAYS = (END_DATE - START_DATE).days + 1

# Scale parameters
NUM_SKUS = 500
NUM_LOCATIONS = 5
NUM_CATEGORIES = 10

# ABC Classification
NUM_A_ITEMS = 100  # 20% - Fast movers
NUM_B_ITEMS = 150  # 30% - Medium movers
NUM_C_ITEMS = 250  # 50% - Slow movers

# Data quality parameters
MISSING_RATE = 0.03  # 3% missing values
OUTLIER_RATE = 0.015  # 1.5% outliers
STOCKOUT_RATE = 0.08  # 8% stockout days

print("="*80)
print("MANUFACTURING DATA GENERATOR - PHASE 1")
print("="*80)
print(f"Date Range: {START_DATE.date()} to {END_DATE.date()}")
print(f"Total Days: {TOTAL_DAYS}")
print(f"SKUs: {NUM_SKUS} (A:{NUM_A_ITEMS}, B:{NUM_B_ITEMS}, C:{NUM_C_ITEMS})")
print(f"Locations: {NUM_LOCATIONS}")
print(f"Categories: {NUM_CATEGORIES}")
print("="*80)

# ============================================================================
# 1. GENERATE PRODUCT CATEGORIES
# ============================================================================

print("\n[1/7] Generating Product Categories...")

categories = [
    {"category_id": "CAT-001", "category_name": "Power Tools", "category_type": "A", "business_unit": "Industrial"},
    {"category_id": "CAT-002", "category_name": "Hand Tools", "category_type": "B", "business_unit": "Industrial"},
    {"category_id": "CAT-003", "category_name": "Fasteners", "category_type": "C", "business_unit": "Components"},
    {"category_id": "CAT-004", "category_name": "Safety Equipment", "category_type": "A", "business_unit": "Safety"},
    {"category_id": "CAT-005", "category_name": "Electrical Components", "category_type": "B", "business_unit": "Electrical"},
    {"category_id": "CAT-006", "category_name": "Hydraulic Systems", "category_type": "A", "business_unit": "Hydraulics"},
    {"category_id": "CAT-007", "category_name": "Pneumatic Tools", "category_type": "B", "business_unit": "Industrial"},
    {"category_id": "CAT-008", "category_name": "Cutting Tools", "category_type": "B", "business_unit": "Machining"},
    {"category_id": "CAT-009", "category_name": "Measuring Instruments", "category_type": "C", "business_unit": "Precision"},
    {"category_id": "CAT-010", "category_name": "Lubricants & Fluids", "category_type": "C", "business_unit": "Consumables"},
]

df_categories = pd.DataFrame(categories)
df_categories['category_manager'] = [fake.name() for _ in range(len(df_categories))]

print(f"   ✓ Generated {len(df_categories)} product categories")

# ============================================================================
# 2. GENERATE LOCATIONS
# ============================================================================

print("[2/7] Generating Locations...")

locations = [
    {"location_id": "DC-001", "location_name": "Chicago Distribution Center", "location_type": "DC", "region": "Midwest", "country": "USA", "timezone": "America/Chicago", "capacity_units": 50000},
    {"location_id": "DC-002", "location_name": "Atlanta Distribution Center", "location_type": "DC", "region": "Southeast", "country": "USA", "timezone": "America/New_York", "capacity_units": 40000},
    {"location_id": "DC-003", "location_name": "Los Angeles Distribution Center", "location_type": "DC", "region": "West", "country": "USA", "timezone": "America/Los_Angeles", "capacity_units": 45000},
    {"location_id": "PLT-001", "location_name": "Detroit Manufacturing Plant", "location_type": "PLANT", "region": "Midwest", "country": "USA", "timezone": "America/Detroit", "capacity_units": 30000},
    {"location_id": "PLT-002", "location_name": "Houston Manufacturing Plant", "location_type": "PLANT", "region": "South", "country": "USA", "timezone": "America/Chicago", "capacity_units": 35000},
]

df_locations = pd.DataFrame(locations)

print(f"   ✓ Generated {len(df_locations)} locations")

# ============================================================================
# 3. GENERATE PRODUCT MASTER
# ============================================================================

print("[3/7] Generating Product Master Data...")

# Product name components
tool_types = ["Drill", "Saw", "Grinder", "Sander", "Router", "Impact Driver", "Wrench", "Hammer", "Pliers", "Screwdriver"]
materials = ["Steel", "Aluminum", "Titanium", "Carbon", "Composite"]
sizes = ["Compact", "Standard", "Heavy-Duty", "Professional", "Industrial"]
models = ["Pro", "Elite", "Max", "Ultra", "Premium", "Basic", "Advanced"]

subcategories = {
    "CAT-001": ["Cordless Drills", "Impact Drivers", "Rotary Hammers", "Angle Grinders"],
    "CAT-002": ["Wrenches", "Hammers", "Pliers", "Screwdrivers", "Utility Knives"],
    "CAT-003": ["Bolts", "Nuts", "Screws", "Washers", "Rivets"],
    "CAT-004": ["Hard Hats", "Safety Glasses", "Gloves", "Ear Protection", "Respirators"],
    "CAT-005": ["Switches", "Connectors", "Relays", "Circuit Breakers", "Fuses"],
    "CAT-006": ["Hydraulic Pumps", "Cylinders", "Valves", "Hoses", "Fittings"],
    "CAT-007": ["Air Compressors", "Pneumatic Drills", "Impact Wrenches", "Spray Guns"],
    "CAT-008": ["Drill Bits", "Saw Blades", "End Mills", "Reamers", "Taps"],
    "CAT-009": ["Calipers", "Micrometers", "Gauges", "Levels", "Laser Measurers"],
    "CAT-010": ["Motor Oil", "Hydraulic Fluid", "Grease", "Coolant", "Cutting Fluid"],
}

lifecycle_stages = ["NEW", "GROWTH", "MATURE", "DECLINE", "OBSOLETE"]
lifecycle_distribution = [0.10, 0.20, 0.50, 0.15, 0.05]  # Realistic distribution

products = []
sku_counter = 1

# Distribute SKUs across categories
skus_per_category = NUM_SKUS // NUM_CATEGORIES

for cat_idx, category in df_categories.iterrows():
    cat_id = category['category_id']
    cat_name = category['category_name']
    
    for i in range(skus_per_category):
        sku_id = f"SKU-{sku_counter:05d}"
        
        # Generate product name
        if cat_id in ["CAT-001", "CAT-002", "CAT-007"]:  # Tools
            product_name = f"{random.choice(sizes)} {random.choice(tool_types)} {random.choice(models)}"
        else:
            product_name = f"{random.choice(materials)} {random.choice(subcategories[cat_id])} {random.choice(models)}"
        
        # Determine ABC classification
        if sku_counter <= NUM_A_ITEMS:
            abc_class = "A"
            base_cost = np.random.uniform(50, 500)
        elif sku_counter <= NUM_A_ITEMS + NUM_B_ITEMS:
            abc_class = "B"
            base_cost = np.random.uniform(20, 150)
        else:
            abc_class = "C"
            base_cost = np.random.uniform(5, 50)
        
        # Pricing with margin
        margin = np.random.uniform(1.3, 2.5)  # 30% to 150% markup
        list_price = round(base_cost * margin, 2)
        
        # Lifecycle stage
        lifecycle = np.random.choice(lifecycle_stages, p=lifecycle_distribution)
        
        # Introduction date based on lifecycle
        if lifecycle == "NEW":
            intro_date = START_DATE + timedelta(days=np.random.randint(365*2, TOTAL_DAYS))
        elif lifecycle == "GROWTH":
            intro_date = START_DATE + timedelta(days=np.random.randint(180, 365*2))
        elif lifecycle == "MATURE":
            intro_date = START_DATE - timedelta(days=np.random.randint(365, 365*5))
        elif lifecycle == "DECLINE":
            intro_date = START_DATE - timedelta(days=np.random.randint(365*3, 365*7))
        else:  # OBSOLETE
            intro_date = START_DATE - timedelta(days=np.random.randint(365*5, 365*10))
        
        # Lead time varies by category
        if cat_id in ["CAT-001", "CAT-006"]:  # Complex products
            lead_time = np.random.randint(30, 90)
        elif cat_id in ["CAT-003", "CAT-010"]:  # Consumables
            lead_time = np.random.randint(7, 21)
        else:
            lead_time = np.random.randint(14, 45)
        
        products.append({
            "sku_id": sku_id,
            "product_name": product_name,
            "category_id": cat_id,
            "subcategory": random.choice(subcategories[cat_id]),
            "unit_cost": round(base_cost, 2),
            "list_price": list_price,
            "lifecycle_stage": lifecycle,
            "introduction_date": intro_date.date(),
            "lead_time_days": lead_time,
            "weight_kg": round(np.random.uniform(0.1, 50), 2),
            "supplier_id": f"SUP-{np.random.randint(1, 50):03d}",
            "min_order_qty": np.random.choice([1, 5, 10, 25, 50, 100]),
            "product_family": f"{cat_name} Family {np.random.randint(1, 5)}",
            "is_active": lifecycle != "OBSOLETE",
            "abc_classification": abc_class
        })
        
        sku_counter += 1

df_products = pd.DataFrame(products)

# Introduce data quality issues
# Missing supplier IDs
missing_supplier_idx = np.random.choice(df_products.index, size=int(len(df_products) * 0.02), replace=False)
df_products.loc[missing_supplier_idx, 'supplier_id'] = None

# Inconsistent categories (3% miscategorized)
miscat_idx = np.random.choice(df_products.index, size=int(len(df_products) * 0.03), replace=False)
df_products.loc[miscat_idx, 'category_id'] = np.random.choice(df_categories['category_id'].values, size=len(miscat_idx))

print(f"   ✓ Generated {len(df_products)} products")
print(f"     - A items: {len(df_products[df_products['abc_classification']=='A'])}")
print(f"     - B items: {len(df_products[df_products['abc_classification']=='B'])}")
print(f"     - C items: {len(df_products[df_products['abc_classification']=='C'])}")
print(f"     - Active: {df_products['is_active'].sum()}, Obsolete: {(~df_products['is_active']).sum()}")

# ============================================================================
# 4. GENERATE CALENDAR DIMENSION
# ============================================================================

print("[4/7] Generating Calendar Dimension...")

date_range = pd.date_range(start=START_DATE, end=END_DATE, freq='D')

# US Holidays (simplified)
us_holidays = {
    "New Year's Day": [(1, 1)],
    "Martin Luther King Jr. Day": [(1, 15)],  # Approximate
    "Presidents' Day": [(2, 15)],  # Approximate
    "Memorial Day": [(5, 27)],  # Approximate
    "Independence Day": [(7, 4)],
    "Labor Day": [(9, 2)],  # Approximate
    "Thanksgiving": [(11, 28)],  # Approximate
    "Black Friday": [(11, 29)],  # Day after Thanksgiving
    "Christmas": [(12, 25)],
}

def get_season(month):
    if month in [12, 1, 2]:
        return "WINTER"
    elif month in [3, 4, 5]:
        return "SPRING"
    elif month in [6, 7, 8]:
        return "SUMMER"
    else:
        return "FALL"

def is_holiday(date, holidays_dict):
    for holiday_name, dates in holidays_dict.items():
        for month, day in dates:
            if date.month == month and date.day == day:
                return True, holiday_name
    return False, None

calendar_data = []
for date in date_range:
    is_hol, hol_name = is_holiday(date, us_holidays)
    is_weekend = date.dayofweek >= 5
    
    calendar_data.append({
        "calendar_date": date.date(),
        "year": date.year,
        "quarter": (date.month - 1) // 3 + 1,
        "month": date.month,
        "month_name": date.strftime("%B"),
        "week_of_year": date.isocalendar()[1],
        "day_of_week": date.dayofweek + 1,  # 1=Monday, 7=Sunday
        "day_name": date.strftime("%A"),
        "is_holiday": is_hol,
        "holiday_name": hol_name,
        "is_weekend": is_weekend,
        "is_working_day": not (is_weekend or is_hol),
        "fiscal_year": date.year if date.month >= 4 else date.year - 1,  # Fiscal year starts April
        "fiscal_quarter": ((date.month - 4) % 12) // 3 + 1,
        "season": get_season(date.month)
    })

df_calendar = pd.DataFrame(calendar_data)

print(f"   ✓ Generated {len(df_calendar)} calendar days")
print(f"     - Holidays: {df_calendar['is_holiday'].sum()}")
print(f"     - Working days: {df_calendar['is_working_day'].sum()}")

# ============================================================================
# 5. GENERATE PROMOTIONS
# ============================================================================

print("[5/7] Generating Promotions Calendar...")

promotion_types = ["DISCOUNT", "BOGO", "BUNDLE", "REBATE", "CLEARANCE"]

# Generate 50-80 promotions over 3 years
num_promotions = np.random.randint(50, 80)

promotions = []
for i in range(1, num_promotions + 1):
    promo_id = f"PROMO-{i:04d}"
    
    # Random start date
    start_date = START_DATE + timedelta(days=np.random.randint(0, TOTAL_DAYS - 30))
    
    # Duration: 3-21 days
    duration = int(np.random.choice([3, 7, 14, 21], p=[0.2, 0.5, 0.2, 0.1]))
    end_date = start_date + timedelta(days=duration)
    
    promo_type = np.random.choice(promotion_types)
    
    # Discount varies by type
    if promo_type == "DISCOUNT":
        discount = np.random.choice([10, 15, 20, 25, 30, 40, 50])
    elif promo_type == "BOGO":
        discount = 50  # Buy one get one = 50% off
    elif promo_type == "CLEARANCE":
        discount = np.random.choice([30, 40, 50, 60, 70])
    else:
        discount = np.random.choice([10, 15, 20, 25])
    
    # Apply to 1-3 categories
    num_cats = np.random.randint(1, 4)
    applicable_cats = random.sample(list(df_categories['category_id']), num_cats)
    
    promotions.append({
        "promotion_id": promo_id,
        "promotion_name": f"{promo_type.title()} {start_date.strftime('%B %Y')}",
        "start_date": start_date.date(),
        "end_date": end_date.date(),
        "promotion_type": promo_type,
        "discount_pct": discount,
        "applicable_categories": ",".join(applicable_cats),
        "applicable_skus": None,  # Category-level promotions
        "min_purchase_qty": np.random.choice([1, 2, 3, 5]),
        "promotion_budget": round(np.random.uniform(5000, 50000), 2)
    })

df_promotions = pd.DataFrame(promotions)

print(f"   ✓ Generated {len(df_promotions)} promotions")

# ============================================================================
# 6. GENERATE DEMAND HISTORY
# ============================================================================

print("[6/7] Generating Demand History (this may take a few minutes)...")

def generate_demand_pattern(sku_data, date_range, promotions_df, calendar_df, location_id):
    """
    Generate realistic demand pattern for a SKU at a location
    Components: Trend + Seasonality + Promotions + Holidays + Noise
    """
    
    abc_class = sku_data['abc_classification']
    lifecycle = sku_data['lifecycle_stage']
    category_id = sku_data['category_id']
    intro_date = pd.to_datetime(sku_data['introduction_date'])
    
    # Base demand level by ABC class
    if abc_class == "A":
        base_demand = np.random.uniform(50, 200)
        cv = np.random.uniform(0.15, 0.30)  # Low variability
    elif abc_class == "B":
        base_demand = np.random.uniform(10, 50)
        cv = np.random.uniform(0.30, 0.50)  # Medium variability
    else:  # C items
        base_demand = np.random.uniform(1, 10)
        cv = np.random.uniform(0.50, 1.00)  # High variability
    
    # Trend component based on lifecycle
    if lifecycle == "NEW":
        trend_rate = np.random.uniform(0.10, 0.20)  # 10-20% growth
    elif lifecycle == "GROWTH":
        trend_rate = np.random.uniform(0.05, 0.15)  # 5-15% growth
    elif lifecycle == "MATURE":
        trend_rate = np.random.uniform(-0.02, 0.03)  # Flat
    elif lifecycle == "DECLINE":
        trend_rate = np.random.uniform(-0.20, -0.05)  # Negative growth
    else:  # OBSOLETE
        trend_rate = -0.30  # Sharp decline
    
    # Seasonality pattern (monthly)
    seasonality_strength = np.random.uniform(0.1, 0.4)
    seasonality_pattern = np.sin(np.arange(12) * 2 * np.pi / 12) * seasonality_strength + 1
    
    # Generate daily demand
    demand_records = []
    
    for date in date_range:
        # Skip if before product introduction
        if date < intro_date:
            continue
        
        # Days since introduction
        days_since_intro = (date - intro_date).days
        
        # Trend component
        trend = base_demand * (1 + trend_rate) ** (days_since_intro / 365)
        
        # Seasonality
        month_idx = date.month - 1
        seasonal_factor = seasonality_pattern[month_idx]
        
        # Calendar effects
        cal_row = calendar_df[calendar_df['calendar_date'] == date.date()].iloc[0]
        
        # Weekend effect (B2B products have lower weekend demand)
        if cal_row['is_weekend']:
            weekend_factor = 0.3 if abc_class == "A" else 0.1
        else:
            weekend_factor = 1.0
        
        # Holiday effect
        if cal_row['is_holiday']:
            if cal_row['holiday_name'] in ["Black Friday", "Christmas"]:
                holiday_factor = np.random.uniform(1.5, 3.0)  # Major spike
            else:
                holiday_factor = np.random.uniform(0.5, 1.2)  # Variable
        else:
            holiday_factor = 1.0
        
        # Promotion effect
        promo_factor = 1.0
        promo_id = None
        active_promos = promotions_df[
            (promotions_df['start_date'] <= date.date()) &
            (promotions_df['end_date'] >= date.date()) &
            (promotions_df['applicable_categories'].str.contains(category_id, na=False))
        ]
        
        if len(active_promos) > 0:
            promo = active_promos.iloc[0]
            promo_id = promo['promotion_id']
            # Promotion lift: 30% to 200% based on discount
            promo_factor = 1 + (promo['discount_pct'] / 100) * np.random.uniform(1.5, 3.0)
        
        # Combined demand
        expected_demand = trend * seasonal_factor * weekend_factor * holiday_factor * promo_factor
        
        # Add noise
        noise = np.random.normal(1, cv)
        actual_demand = max(0, expected_demand * noise)
        
        # Intermittent demand for C items (many zero days)
        if abc_class == "C" and np.random.random() > 0.3:
            actual_demand = 0
        
        # Round to integer
        quantity = int(round(actual_demand))
        
        # Skip zero demand days for efficiency (except during promotions)
        if quantity == 0 and promo_id is None and np.random.random() > 0.1:
            continue
        
        # Calculate revenue
        price = sku_data['list_price']
        discount_pct = 0
        if promo_id:
            promo_discount = promotions_df[promotions_df['promotion_id'] == promo_id].iloc[0]['discount_pct']
            discount_pct = promo_discount
        
        revenue = quantity * price * (1 - discount_pct / 100)
        
        # Order type
        if np.random.random() < 0.05:
            order_type = "RUSH"
        elif np.random.random() < 0.03:
            order_type = "BACKORDER"
        else:
            order_type = "REGULAR"
        
        # Customer segment
        customer_segment = np.random.choice(["B2B", "B2C", "DISTRIBUTOR", "OEM"], p=[0.5, 0.2, 0.2, 0.1])
        
        # Sales channel
        sales_channel = np.random.choice(["DIRECT", "DISTRIBUTOR", "ONLINE", "RETAIL"], p=[0.4, 0.3, 0.2, 0.1])
        
        demand_records.append({
            "sku_id": sku_data['sku_id'],
            "location_id": location_id,
            "transaction_date": date.date(),
            "quantity_sold": quantity,
            "revenue": round(revenue, 2),
            "discount_pct": discount_pct,
            "order_type": order_type,
            "customer_segment": customer_segment,
            "promotion_id": promo_id,
            "sales_channel": sales_channel
        })
    
    return demand_records

# Generate demand for subset of SKUs and locations (to keep data manageable)
# In production, this would be all SKUs × all locations

print("   Generating demand patterns...")

all_demand_records = []
transaction_id = 1

# Sample SKUs for faster generation (in production, use all SKUs)
sample_size = min(200, len(df_products))  # Use 200 SKUs for demo
sampled_skus = df_products.sample(n=sample_size, random_state=42)

for idx, sku_row in sampled_skus.iterrows():
    if idx % 50 == 0:
        print(f"   Processing SKU {idx + 1}/{sample_size}...")
    
    # Generate for 2-3 locations (not all locations for every SKU)
    num_locs = np.random.randint(2, 4)
    selected_locs = random.sample(list(df_locations['location_id']), num_locs)
    
    for loc_id in selected_locs:
        records = generate_demand_pattern(sku_row, date_range, df_promotions, df_calendar, loc_id)
        all_demand_records.extend(records)

df_demand = pd.DataFrame(all_demand_records)
df_demand['transaction_id'] = range(1, len(df_demand) + 1)

# Reorder columns
df_demand = df_demand[['transaction_id', 'sku_id', 'location_id', 'transaction_date', 
                       'quantity_sold', 'revenue', 'discount_pct', 'order_type', 
                       'customer_segment', 'promotion_id', 'sales_channel']]

# Introduce data quality issues
# Missing promotion IDs (even when there was a promotion)
missing_promo_idx = df_demand[df_demand['promotion_id'].notna()].sample(frac=0.15).index
df_demand.loc[missing_promo_idx, 'promotion_id'] = None

# Missing customer segments
missing_segment_idx = df_demand.sample(frac=0.03).index
df_demand.loc[missing_segment_idx, 'customer_segment'] = None

# Outliers (data entry errors - extremely high quantities)
outlier_idx = df_demand.sample(frac=OUTLIER_RATE).index
df_demand.loc[outlier_idx, 'quantity_sold'] = df_demand.loc[outlier_idx, 'quantity_sold'] * np.random.randint(5, 20, size=len(outlier_idx))

# Negative quantities (returns not properly handled)
negative_idx = df_demand.sample(frac=0.003).index
df_demand.loc[negative_idx, 'quantity_sold'] = -abs(df_demand.loc[negative_idx, 'quantity_sold'])

print(f"   ✓ Generated {len(df_demand):,} demand transactions")
print(f"     - Date range: {df_demand['transaction_date'].min()} to {df_demand['transaction_date'].max()}")
print(f"     - Total revenue: ${df_demand['revenue'].sum():,.2f}")
print(f"     - Avg daily transactions: {len(df_demand) / TOTAL_DAYS:.0f}")

# ============================================================================
# 7. GENERATE INVENTORY SNAPSHOTS
# ============================================================================

print("[7/7] Generating Inventory Snapshots...")

# OPTIMIZED APPROACH: Pre-compute demand aggregations
print("   Pre-computing demand aggregations...")

# Convert transaction_date to datetime for easier manipulation
df_demand['transaction_date_dt'] = pd.to_datetime(df_demand['transaction_date'])

# Generate weekly snapshot dates
snapshot_dates = pd.date_range(start=START_DATE, end=END_DATE, freq='W-MON')

print(f"   Generating {len(snapshot_dates)} weekly snapshots for {sample_size} SKUs...")

# Get all SKU-location combinations from demand data
sku_loc_combinations = df_demand[['sku_id', 'location_id']].drop_duplicates()

print(f"   Found {len(sku_loc_combinations)} SKU-location combinations")

# Create a list to store inventory snapshots
inventory_snapshots = []
snapshot_id = 1

# Process in batches for better performance
batch_size = 10  # Process 10 weeks at a time
total_batches = (len(snapshot_dates) + batch_size - 1) // batch_size

for batch_idx in range(total_batches):
    start_idx = batch_idx * batch_size
    end_idx = min((batch_idx + 1) * batch_size, len(snapshot_dates))
    batch_dates = snapshot_dates[start_idx:end_idx]
    
    print(f"   Processing batch {batch_idx + 1}/{total_batches} (weeks {start_idx + 1}-{end_idx})...")
    
    for snap_date in batch_dates:
        # Calculate 30-day lookback window
        past_30_days = snap_date - timedelta(days=30)
        
        # Filter demand data for this time window (vectorized)
        window_demand = df_demand[
            (df_demand['transaction_date_dt'] >= past_30_days) &
            (df_demand['transaction_date_dt'] <= snap_date)
        ]
        
        # Aggregate demand by SKU-location for this window
        demand_agg = window_demand.groupby(['sku_id', 'location_id'])['quantity_sold'].sum().reset_index()
        demand_agg.columns = ['sku_id', 'location_id', 'total_demand_30d']
        demand_agg['avg_daily_demand'] = demand_agg['total_demand_30d'] / 30
        demand_agg['avg_daily_demand'] = demand_agg['avg_daily_demand'].clip(lower=0.1)  # Minimum 0.1
        
        # Merge with all SKU-location combinations to get zeros for no-demand items
        snap_data = sku_loc_combinations.merge(demand_agg, on=['sku_id', 'location_id'], how='left')
        snap_data['avg_daily_demand'] = snap_data['avg_daily_demand'].fillna(0.1)
        
        # Merge with product master to get cost and lead time
        snap_data = snap_data.merge(
            sampled_skus[['sku_id', 'unit_cost', 'lead_time_days']], 
            on='sku_id', 
            how='left'
        )
        
        # Vectorized inventory calculations
        snap_data['target_dos'] = np.random.randint(30, 60, size=len(snap_data))
        snap_data['target_inventory'] = (snap_data['avg_daily_demand'] * snap_data['target_dos']).astype(int)
        
        # On-hand with variability
        snap_data['on_hand_qty'] = (snap_data['target_inventory'] * np.random.uniform(0.5, 1.5, size=len(snap_data))).astype(int)
        snap_data['on_hand_qty'] = snap_data['on_hand_qty'].clip(lower=0)
        
        # Stockouts (8% of time)
        stockout_mask = np.random.random(len(snap_data)) < STOCKOUT_RATE
        snap_data.loc[stockout_mask, 'on_hand_qty'] = 0
        
        # In-transit (when on_hand < 50% of target)
        snap_data['in_transit_qty'] = 0
        low_stock_mask = snap_data['on_hand_qty'] < snap_data['target_inventory'] * 0.5
        snap_data.loc[low_stock_mask, 'in_transit_qty'] = (
            snap_data.loc[low_stock_mask, 'target_inventory'] * np.random.uniform(0.5, 1.0, size=low_stock_mask.sum())
        ).astype(int)
        
        # Reserved quantity
        snap_data['reserved_qty'] = (snap_data['on_hand_qty'] * np.random.uniform(0, 0.3, size=len(snap_data))).astype(int)
        snap_data['available_qty'] = snap_data['on_hand_qty'] - snap_data['reserved_qty']
        
        # Inventory value
        snap_data['inventory_value'] = (snap_data['on_hand_qty'] * snap_data['unit_cost']).round(2)
        
        # Days of supply
        snap_data['days_of_supply'] = (snap_data['on_hand_qty'] / snap_data['avg_daily_demand']).fillna(999).astype(int)
        snap_data['days_of_supply'] = snap_data['days_of_supply'].clip(upper=999)
        
        # Safety stock and reorder point
        snap_data['safety_stock'] = (snap_data['avg_daily_demand'] * snap_data['lead_time_days'] * 0.5).astype(int)
        snap_data['reorder_point'] = (snap_data['avg_daily_demand'] * snap_data['lead_time_days'] + snap_data['safety_stock']).astype(int)
        
        # Add snapshot metadata
        snap_data['snapshot_date'] = snap_date.date()
        snap_data['snapshot_id'] = range(snapshot_id, snapshot_id + len(snap_data))
        
        # Select final columns
        snap_final = snap_data[[
            'snapshot_id', 'sku_id', 'location_id', 'snapshot_date',
            'on_hand_qty', 'in_transit_qty', 'reserved_qty', 'available_qty',
            'inventory_value', 'days_of_supply', 'reorder_point', 'safety_stock'
        ]]
        
        inventory_snapshots.append(snap_final)
        snapshot_id += len(snap_data)

# Combine all snapshots
print("   Combining all snapshots...")
df_inventory = pd.concat(inventory_snapshots, ignore_index=True)

# Data quality issues
# Negative inventory (system errors) - 0.2%
negative_inv_idx = df_inventory.sample(frac=0.002, random_state=42).index
df_inventory.loc[negative_inv_idx, 'on_hand_qty'] = -abs(df_inventory.loc[negative_inv_idx, 'on_hand_qty'])

print(f"   ✓ Generated {len(df_inventory):,} inventory snapshots")
print(f"     - Stockouts: {(df_inventory['on_hand_qty'] == 0).sum():,} ({(df_inventory['on_hand_qty'] == 0).sum() / len(df_inventory) * 100:.1f}%)")
print(f"     - Total inventory value: ${df_inventory['inventory_value'].sum():,.2f}")

# ============================================================================
# 8. SAVE DATA TO CSV
# ============================================================================

print("\n" + "="*80)
print("SAVING DATA TO CSV FILES")
print("="*80)

output_dir = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/data"
import os
os.makedirs(output_dir, exist_ok=True)

# Save all tables
df_categories.to_csv(f"{output_dir}/product_categories.csv", index=False)
print(f"✓ Saved: product_categories.csv ({len(df_categories)} rows)")

df_locations.to_csv(f"{output_dir}/locations.csv", index=False)
print(f"✓ Saved: locations.csv ({len(df_locations)} rows)")

df_products.to_csv(f"{output_dir}/product_master.csv", index=False)
print(f"✓ Saved: product_master.csv ({len(df_products)} rows)")

df_calendar.to_csv(f"{output_dir}/calendar.csv", index=False)
print(f"✓ Saved: calendar.csv ({len(df_calendar)} rows)")

df_promotions.to_csv(f"{output_dir}/promotions.csv", index=False)
print(f"✓ Saved: promotions.csv ({len(df_promotions)} rows)")

df_demand.to_csv(f"{output_dir}/demand_history.csv", index=False)
print(f"✓ Saved: demand_history.csv ({len(df_demand):,} rows)")

df_inventory.to_csv(f"{output_dir}/inventory_snapshots.csv", index=False)
print(f"✓ Saved: inventory_snapshots.csv ({len(df_inventory):,} rows)")

# ============================================================================
# 9. GENERATE DATA QUALITY REPORT
# ============================================================================

print("\n" + "="*80)
print("DATA QUALITY SUMMARY")
print("="*80)

def data_quality_report(df, table_name):
    print(f"\n{table_name}:")
    print(f"  Total Rows: {len(df):,}")
    print(f"  Total Columns: {len(df.columns)}")
    print(f"  Missing Values:")
    missing = df.isnull().sum()
    if missing.sum() > 0:
        for col, count in missing[missing > 0].items():
            print(f"    - {col}: {count} ({count/len(df)*100:.1f}%)")
    else:
        print(f"    - None")
    
    # Check for duplicates on primary key
    if 'transaction_id' in df.columns:
        dups = df['transaction_id'].duplicated().sum()
        print(f"  Duplicate IDs: {dups}")
    elif 'sku_id' in df.columns and table_name == "product_master":
        dups = df['sku_id'].duplicated().sum()
        print(f"  Duplicate SKUs: {dups}")

data_quality_report(df_products, "product_master")
data_quality_report(df_demand, "demand_history")
data_quality_report(df_inventory, "inventory_snapshots")

print("\n" + "="*80)
print("DATA GENERATION COMPLETE!")
print("="*80)
print(f"\nAll data files saved to: {output_dir}/")
print("\nNext Steps:")
print("1. Review data quality report")
print("2. Perform exploratory data analysis (EDA)")
print("3. Validate business rules and relationships")
print("4. Begin feature engineering for forecasting models")
print("="*80)
