"""
Manufacturing Demand Forecasting - Data Quality Issue Introduction
Phase 2: Realistic Data Corruption

This script intentionally introduces realistic data quality issues into the clean Phase 1 datasets
to simulate real-world manufacturing ERP, inventory, and sales system challenges.

Author: Data Engineering Team
Date: 2026-01-24
"""

import pandas as pd
import numpy as np
import random
import shutil
import os
from datetime import datetime, timedelta

# Set random seeds for reproducibility
np.random.seed(42)
random.seed(42)

print("="*80)
print("DATA QUALITY ISSUE INTRODUCTION - PHASE 2")
print("="*80)
print("Purpose: Introduce realistic data quality issues to simulate real manufacturing data")
print("="*80)

# ============================================================================
# STEP 1: BACKUP CLEAN DATA
# ============================================================================

print("\n[Step 1/9] Backing up clean data...")

data_dir = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/data"
backup_dir = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/data_clean_backup"

# Create backup if it doesn't exist
if not os.path.exists(backup_dir):
    shutil.copytree(data_dir, backup_dir)
    print(f"   ✓ Clean data backed up to: {backup_dir}")
else:
    print(f"   ℹ Backup already exists: {backup_dir}")

# ============================================================================
# STEP 2: LOAD CLEAN DATA
# ============================================================================

print("\n[Step 2/9] Loading clean datasets...")

df_categories = pd.read_csv(f"{data_dir}/product_categories.csv")
df_locations = pd.read_csv(f"{data_dir}/locations.csv")
df_products = pd.read_csv(f"{data_dir}/product_master.csv")
df_calendar = pd.read_csv(f"{data_dir}/calendar.csv")
df_promotions = pd.read_csv(f"{data_dir}/promotions.csv")
df_demand = pd.read_csv(f"{data_dir}/demand_history.csv")
df_inventory = pd.read_csv(f"{data_dir}/inventory_snapshots.csv")

print(f"   ✓ Loaded {len(df_products)} products")
print(f"   ✓ Loaded {len(df_demand)} demand transactions")
print(f"   ✓ Loaded {len(df_inventory)} inventory snapshots")

# Track corruption statistics
corruption_stats = {
    "missing_values": 0,
    "duplicates": 0,
    "data_entry_errors": 0,
    "outliers": 0,
    "date_issues": 0,
    "referential_integrity": 0,
    "formatting_issues": 0,
    "negative_zero_values": 0
}

# ============================================================================
# STEP 3: INTRODUCE MISSING VALUES
# ============================================================================

print("\n[Step 3/9] Introducing missing values...")

# Product Master: Missing supplier_id (5-8%)
missing_supplier_idx = df_products.sample(frac=0.06, random_state=42).index
df_products.loc[missing_supplier_idx, 'supplier_id'] = None
corruption_stats["missing_values"] += len(missing_supplier_idx)
print(f"   ✓ Set {len(missing_supplier_idx)} supplier_id to NULL (supplier not assigned)")

# Product Master: Missing subcategory (3-5%)
missing_subcat_idx = df_products.sample(frac=0.04, random_state=43).index
df_products.loc[missing_subcat_idx, 'subcategory'] = None
corruption_stats["missing_values"] += len(missing_subcat_idx)
print(f"   ✓ Set {len(missing_subcat_idx)} subcategory to NULL (legacy data migration)")

# Demand History: Missing promotion_id (additional 10% beyond existing)
# Already has ~90% missing, add more strategic missing
has_promo = df_demand[df_demand['promotion_id'].notna()]
remove_promo_idx = has_promo.sample(frac=0.20, random_state=44).index
df_demand.loc[remove_promo_idx, 'promotion_id'] = None
corruption_stats["missing_values"] += len(remove_promo_idx)
print(f"   ✓ Removed {len(remove_promo_idx)} promotion_id (POS system didn't capture)")

# Demand History: Missing customer_segment (additional 5%)
missing_segment_idx = df_demand[df_demand['customer_segment'].notna()].sample(frac=0.05, random_state=45).index
df_demand.loc[missing_segment_idx, 'customer_segment'] = None
corruption_stats["missing_values"] += len(missing_segment_idx)
print(f"   ✓ Set {len(missing_segment_idx)} customer_segment to NULL (B2C transactions)")

# Demand History: Missing sales_channel (2-3%)
missing_channel_idx = df_demand.sample(frac=0.025, random_state=46).index
df_demand.loc[missing_channel_idx, 'sales_channel'] = None
corruption_stats["missing_values"] += len(missing_channel_idx)
print(f"   ✓ Set {len(missing_channel_idx)} sales_channel to NULL (integration failure)")

print(f"   → Total missing values introduced: {corruption_stats['missing_values']}")

# ============================================================================
# STEP 4: INTRODUCE DUPLICATE RECORDS
# ============================================================================

print("\n[Step 4/9] Introducing duplicate records...")

# Demand History: Exact duplicates (2%)
num_duplicates = int(len(df_demand) * 0.02)
duplicate_rows = df_demand.sample(n=num_duplicates, random_state=47)
duplicate_rows['transaction_id'] = range(df_demand['transaction_id'].max() + 1, 
                                         df_demand['transaction_id'].max() + 1 + num_duplicates)
df_demand = pd.concat([df_demand, duplicate_rows], ignore_index=True)
corruption_stats["duplicates"] += num_duplicates
print(f"   ✓ Created {num_duplicates} exact duplicate transactions (system retry)")

# Demand History: Near-duplicates (1%)
num_near_dups = int(len(df_demand) * 0.01)
near_dup_rows = df_demand.sample(n=num_near_dups, random_state=48).copy()
near_dup_rows['transaction_id'] = range(df_demand['transaction_id'].max() + 1,
                                        df_demand['transaction_id'].max() + 1 + num_near_dups)
# Slightly modify quantity (±1-2 units)
near_dup_rows['quantity_sold'] = near_dup_rows['quantity_sold'] + np.random.randint(-2, 3, size=num_near_dups)
near_dup_rows['revenue'] = near_dup_rows['quantity_sold'] * near_dup_rows['revenue'] / (near_dup_rows['quantity_sold'] - np.random.randint(-2, 3, size=num_near_dups) + 0.001)
df_demand = pd.concat([df_demand, near_dup_rows], ignore_index=True)
corruption_stats["duplicates"] += num_near_dups
print(f"   ✓ Created {num_near_dups} near-duplicate transactions (manual re-entry)")

# Inventory Snapshots: Duplicate snapshots (1%)
num_inv_dups = int(len(df_inventory) * 0.01)
inv_dup_rows = df_inventory.sample(n=num_inv_dups, random_state=49)
inv_dup_rows['snapshot_id'] = range(df_inventory['snapshot_id'].max() + 1,
                                    df_inventory['snapshot_id'].max() + 1 + num_inv_dups)
df_inventory = pd.concat([df_inventory, inv_dup_rows], ignore_index=True)
corruption_stats["duplicates"] += num_inv_dups
print(f"   ✓ Created {num_inv_dups} duplicate inventory snapshots (batch job ran twice)")

print(f"   → Total duplicates introduced: {corruption_stats['duplicates']}")

# ============================================================================
# STEP 5: INTRODUCE DATA ENTRY ERRORS
# ============================================================================

print("\n[Step 5/9] Introducing data entry errors...")

# Product Master: Typos in category_id (2%)
typo_cat_idx = df_products.sample(frac=0.02, random_state=50).index
for idx in typo_cat_idx:
    original = df_products.loc[idx, 'category_id']
    # Remove leading zero: CAT-001 → CAT-01
    if original and len(original) > 6:
        df_products.loc[idx, 'category_id'] = original[:-1]
corruption_stats["data_entry_errors"] += len(typo_cat_idx)
print(f"   ✓ Introduced {len(typo_cat_idx)} typos in category_id (CAT-001 → CAT-01)")

# Product Master: Decimal errors in unit_cost (1%)
decimal_error_idx = df_products.sample(frac=0.01, random_state=51).index
for idx in decimal_error_idx:
    if np.random.random() < 0.5:
        df_products.loc[idx, 'unit_cost'] *= 10  # 10x error
    else:
        df_products.loc[idx, 'unit_cost'] *= 0.1  # 0.1x error
corruption_stats["data_entry_errors"] += len(decimal_error_idx)
print(f"   ✓ Introduced {len(decimal_error_idx)} decimal errors in unit_cost (10x or 0.1x)")

# Demand History: Extreme quantities (1%)
extreme_qty_idx = df_demand.sample(frac=0.01, random_state=52).index
df_demand.loc[extreme_qty_idx, 'quantity_sold'] *= np.random.randint(10, 100, size=len(extreme_qty_idx))
df_demand.loc[extreme_qty_idx, 'revenue'] = df_demand.loc[extreme_qty_idx, 'quantity_sold'] * 50  # Approximate
corruption_stats["data_entry_errors"] += len(extreme_qty_idx)
print(f"   ✓ Introduced {len(extreme_qty_idx)} extreme quantities (decimal point error)")

# Demand History: Wrong SKU IDs (0.5%)
wrong_sku_idx = df_demand.sample(frac=0.005, random_state=53).index
for idx in wrong_sku_idx:
    original = df_demand.loc[idx, 'sku_id']
    if original and original.startswith('SKU-'):
        # Change last digit: SKU-00123 → SKU-00124
        num = int(original.split('-')[1])
        new_num = num + np.random.choice([-1, 1])
        df_demand.loc[idx, 'sku_id'] = f"SKU-{new_num:05d}"
corruption_stats["data_entry_errors"] += len(wrong_sku_idx)
print(f"   ✓ Introduced {len(wrong_sku_idx)} wrong SKU IDs (copy-paste error)")

print(f"   → Total data entry errors: {corruption_stats['data_entry_errors']}")

# ============================================================================
# STEP 6: INTRODUCE OUTLIERS
# ============================================================================

print("\n[Step 6/9] Introducing outliers...")

# Demand History: Error outliers (0.5%)
error_outlier_idx = df_demand.sample(frac=0.005, random_state=54).index
df_demand.loc[error_outlier_idx, 'quantity_sold'] *= np.random.randint(100, 1000, size=len(error_outlier_idx))
df_demand.loc[error_outlier_idx, 'revenue'] *= np.random.randint(100, 1000, size=len(error_outlier_idx))
corruption_stats["outliers"] += len(error_outlier_idx)
print(f"   ✓ Created {len(error_outlier_idx)} error outliers (100-1000x normal)")

# Product Master: Price errors (list_price < unit_cost) (1%)
price_error_idx = df_products.sample(frac=0.01, random_state=55).index
for idx in price_error_idx:
    # Swap cost and price
    cost = df_products.loc[idx, 'unit_cost']
    price = df_products.loc[idx, 'list_price']
    df_products.loc[idx, 'unit_cost'] = price
    df_products.loc[idx, 'list_price'] = cost * 0.8  # Price < cost
corruption_stats["outliers"] += len(price_error_idx)
print(f"   ✓ Created {len(price_error_idx)} price errors (list_price < unit_cost)")

print(f"   → Total outliers introduced: {corruption_stats['outliers']}")

# ============================================================================
# STEP 7: INTRODUCE DATE/TIME ISSUES
# ============================================================================

print("\n[Step 7/9] Introducing date/time inconsistencies...")

# Demand History: Future dates (0.5%)
future_date_idx = df_demand.sample(frac=0.005, random_state=56).index
for idx in future_date_idx:
    future_date = datetime(2025, 12, 31) + timedelta(days=np.random.randint(0, 365))
    df_demand.loc[idx, 'transaction_date'] = future_date.strftime('%Y-%m-%d')
corruption_stats["date_issues"] += len(future_date_idx)
print(f"   ✓ Created {len(future_date_idx)} future dates (system clock error)")

# Demand History: Dates before product introduction (1%)
# This requires matching with product master
date_error_idx = df_demand.sample(frac=0.01, random_state=57).index
for idx in date_error_idx:
    past_date = datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 365))
    df_demand.loc[idx, 'transaction_date'] = past_date.strftime('%Y-%m-%d')
corruption_stats["date_issues"] += len(date_error_idx)
print(f"   ✓ Created {len(date_error_idx)} dates before product introduction")

# Product Master: Future introduction dates (0.5%)
future_intro_idx = df_products.sample(frac=0.005, random_state=58).index
for idx in future_intro_idx:
    future_date = datetime(2025, 6, 1) + timedelta(days=np.random.randint(0, 180))
    df_products.loc[idx, 'introduction_date'] = future_date.strftime('%Y-%m-%d')
corruption_stats["date_issues"] += len(future_intro_idx)
print(f"   ✓ Created {len(future_intro_idx)} future introduction dates")

print(f"   → Total date issues introduced: {corruption_stats['date_issues']}")

# ============================================================================
# STEP 8: INTRODUCE REFERENTIAL INTEGRITY VIOLATIONS
# ============================================================================

print("\n[Step 8/9] Introducing referential integrity violations...")

# Demand History: Invalid SKU IDs (1%)
invalid_sku_idx = df_demand.sample(frac=0.01, random_state=59).index
df_demand.loc[invalid_sku_idx, 'sku_id'] = 'SKU-99999'  # Non-existent SKU
corruption_stats["referential_integrity"] += len(invalid_sku_idx)
print(f"   ✓ Created {len(invalid_sku_idx)} invalid SKU references")

# Demand History: Invalid location IDs (0.5%)
invalid_loc_idx = df_demand.sample(frac=0.005, random_state=60).index
df_demand.loc[invalid_loc_idx, 'location_id'] = 'DC-999'  # Non-existent location
corruption_stats["referential_integrity"] += len(invalid_loc_idx)
print(f"   ✓ Created {len(invalid_loc_idx)} invalid location references")

# Demand History: Invalid promotion IDs (2%)
has_promo_idx = df_demand[df_demand['promotion_id'].notna()].sample(frac=0.15, random_state=61).index
df_demand.loc[has_promo_idx, 'promotion_id'] = 'PROMO-9999'  # Non-existent promotion
corruption_stats["referential_integrity"] += len(has_promo_idx)
print(f"   ✓ Created {len(has_promo_idx)} invalid promotion references")

# Product Master: Invalid category IDs (1%)
invalid_cat_idx = df_products.sample(frac=0.01, random_state=62).index
df_products.loc[invalid_cat_idx, 'category_id'] = 'CAT-999'  # Non-existent category
corruption_stats["referential_integrity"] += len(invalid_cat_idx)
print(f"   ✓ Created {len(invalid_cat_idx)} invalid category references")

print(f"   → Total referential integrity violations: {corruption_stats['referential_integrity']}")

# ============================================================================
# STEP 9: INTRODUCE FORMATTING INCONSISTENCIES
# ============================================================================

print("\n[Step 9/9] Introducing formatting inconsistencies...")

# Demand History: Case inconsistencies in customer_segment (2%)
case_segment_idx = df_demand[df_demand['customer_segment'].notna()].sample(frac=0.02, random_state=63).index
df_demand.loc[case_segment_idx, 'customer_segment'] = df_demand.loc[case_segment_idx, 'customer_segment'].str.lower()
corruption_stats["formatting_issues"] += len(case_segment_idx)
print(f"   ✓ Created {len(case_segment_idx)} case inconsistencies in customer_segment")

# Demand History: Whitespace in location_id (1%)
whitespace_loc_idx = df_demand.sample(frac=0.01, random_state=64).index
df_demand.loc[whitespace_loc_idx, 'location_id'] = df_demand.loc[whitespace_loc_idx, 'location_id'] + ' '
corruption_stats["formatting_issues"] += len(whitespace_loc_idx)
print(f"   ✓ Added {len(whitespace_loc_idx)} trailing spaces in location_id")

# Product Master: Case inconsistencies in lifecycle_stage (2%)
case_lifecycle_idx = df_products.sample(frac=0.02, random_state=65).index
df_products.loc[case_lifecycle_idx, 'lifecycle_stage'] = df_products.loc[case_lifecycle_idx, 'lifecycle_stage'].str.title()
corruption_stats["formatting_issues"] += len(case_lifecycle_idx)
print(f"   ✓ Created {len(case_lifecycle_idx)} case inconsistencies in lifecycle_stage")

# Locations: Trailing spaces in location_id (1%)
whitespace_master_idx = df_locations.sample(frac=0.01, random_state=66).index
df_locations.loc[whitespace_master_idx, 'location_id'] = df_locations.loc[whitespace_master_idx, 'location_id'] + ' '
corruption_stats["formatting_issues"] += len(whitespace_master_idx)
print(f"   ✓ Added trailing spaces to location master")

print(f"   → Total formatting issues introduced: {corruption_stats['formatting_issues']}")

# ============================================================================
# STEP 10: INTRODUCE NEGATIVE/ZERO VALUES
# ============================================================================

print("\n[Step 10/10] Introducing negative/zero values...")

# Demand History: Negative quantities (returns as negative sales) (0.5%)
negative_qty_idx = df_demand.sample(frac=0.005, random_state=67).index
df_demand.loc[negative_qty_idx, 'quantity_sold'] = -abs(df_demand.loc[negative_qty_idx, 'quantity_sold'])
df_demand.loc[negative_qty_idx, 'revenue'] = -abs(df_demand.loc[negative_qty_idx, 'revenue'])
corruption_stats["negative_zero_values"] += len(negative_qty_idx)
print(f"   ✓ Created {len(negative_qty_idx)} negative quantities (returns)")

# Demand History: Zero revenue (0.3%)
zero_revenue_idx = df_demand.sample(frac=0.003, random_state=68).index
df_demand.loc[zero_revenue_idx, 'revenue'] = 0.0
df_demand.loc[zero_revenue_idx, 'order_type'] = 'SAMPLE'
corruption_stats["negative_zero_values"] += len(zero_revenue_idx)
print(f"   ✓ Created {len(zero_revenue_idx)} zero revenue transactions (free samples)")

# Product Master: Zero prices (0.5%)
zero_price_idx = df_products.sample(frac=0.005, random_state=69).index
df_products.loc[zero_price_idx, 'unit_cost'] = 0.0
df_products.loc[zero_price_idx, 'list_price'] = 0.0
corruption_stats["negative_zero_values"] += len(zero_price_idx)
print(f"   ✓ Created {len(zero_price_idx)} zero prices (data entry error)")

# Inventory Snapshots: Negative inventory (0.5%)
negative_inv_idx = df_inventory.sample(frac=0.005, random_state=70).index
df_inventory.loc[negative_inv_idx, 'on_hand_qty'] = -abs(df_inventory.loc[negative_inv_idx, 'on_hand_qty'])
corruption_stats["negative_zero_values"] += len(negative_inv_idx)
print(f"   ✓ Created {len(negative_inv_idx)} negative inventory (system bug)")

print(f"   → Total negative/zero value issues: {corruption_stats['negative_zero_values']}")

# ============================================================================
# SAVE CORRUPTED DATA
# ============================================================================

print("\n" + "="*80)
print("SAVING CORRUPTED DATA")
print("="*80)

df_categories.to_csv(f"{data_dir}/product_categories.csv", index=False)
print(f"✓ Saved: product_categories.csv")

df_locations.to_csv(f"{data_dir}/locations.csv", index=False)
print(f"✓ Saved: locations.csv")

df_products.to_csv(f"{data_dir}/product_master.csv", index=False)
print(f"✓ Saved: product_master.csv")

df_calendar.to_csv(f"{data_dir}/calendar.csv", index=False)
print(f"✓ Saved: calendar.csv")

df_promotions.to_csv(f"{data_dir}/promotions.csv", index=False)
print(f"✓ Saved: promotions.csv")

df_demand.to_csv(f"{data_dir}/demand_history.csv", index=False)
print(f"✓ Saved: demand_history.csv")

df_inventory.to_csv(f"{data_dir}/inventory_snapshots.csv", index=False)
print(f"✓ Saved: inventory_snapshots.csv")

# ============================================================================
# CORRUPTION SUMMARY REPORT
# ============================================================================

print("\n" + "="*80)
print("CORRUPTION SUMMARY REPORT")
print("="*80)

total_corruptions = sum(corruption_stats.values())

print(f"\nTotal Corruptions Introduced: {total_corruptions:,}")
print(f"\nBreakdown by Issue Type:")
for issue_type, count in corruption_stats.items():
    pct = (count / total_corruptions * 100) if total_corruptions > 0 else 0
    print(f"  {issue_type.replace('_', ' ').title():.<40} {count:>6,} ({pct:>5.1f}%)")

print(f"\nDataset Sizes After Corruption:")
print(f"  Product Master: {len(df_products):,} rows")
print(f"  Demand History: {len(df_demand):,} rows (increased due to duplicates)")
print(f"  Inventory Snapshots: {len(df_inventory):,} rows (increased due to duplicates)")

print("\n" + "="*80)
print("DATA CORRUPTION COMPLETE!")
print("="*80)
print(f"\nClean data backed up to: {backup_dir}/")
print(f"Corrupted data saved to: {data_dir}/")
print("\nNext Steps:")
print("1. Review corruption report above")
print("2. Attempt to load and analyze corrupted data")
print("3. Observe failures and data quality issues")
print("4. Proceed to Phase 3: Data Cleaning & Validation")
print("="*80)

# Save corruption report
report_path = "/home/hemil.desai/Documents/Azilen_Internship/ML_DS/corruption_report.txt"
with open(report_path, 'w') as f:
    f.write("="*80 + "\n")
    f.write("DATA CORRUPTION REPORT - PHASE 2\n")
    f.write("="*80 + "\n\n")
    f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    f.write(f"Total Corruptions: {total_corruptions:,}\n\n")
    f.write("Breakdown by Issue Type:\n")
    for issue_type, count in corruption_stats.items():
        pct = (count / total_corruptions * 100) if total_corruptions > 0 else 0
        f.write(f"  {issue_type.replace('_', ' ').title():.<40} {count:>6,} ({pct:>5.1f}%)\n")
    f.write(f"\nDataset Sizes:\n")
    f.write(f"  Product Master: {len(df_products):,}\n")
    f.write(f"  Demand History: {len(df_demand):,}\n")
    f.write(f"  Inventory Snapshots: {len(df_inventory):,}\n")

print(f"\n✓ Corruption report saved to: {report_path}")
