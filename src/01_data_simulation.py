import polars as pl
import numpy as np
import os
from datetime import date, timedelta

def generate_policy_data(total_customers=1000000, year=2024):
    print("Generating Policy Sales Data with Polars...")
    
    # 1. Generate base dates and distributions mathematically (fastest approach)
    start_date = date(year, 1, 1)
    dates_2024 = [start_date + timedelta(days=i) for i in range(366)] # 2024 is a leap year
    total_days = len(dates_2024)
    
    base_sales = total_customers // total_days
    remainder = total_customers % total_days
    daily_sales = [base_sales + 1 if i < remainder else base_sales for i in range(total_days)]
    
    purchase_dates = []
    tenures = []
    
    for dt, count in zip(dates_2024, daily_sales):
        purchase_dates.extend([dt] * count)
        
        t1 = int(round(count * 0.20))
        t2 = int(round(count * 0.30))
        t3 = int(round(count * 0.40))
        t4 = count - (t1 + t2 + t3)
        
        daily_tenures = ([1]*t1) + ([2]*t2) + ([3]*t3) + ([4]*t4)
        np.random.shuffle(daily_tenures)
        tenures.extend(daily_tenures)

    # 2. Create the Polars DataFrame (Lightning fast)
    df_policies = pl.DataFrame({
        'Customer_ID': [f'CUST_{i:07d}' for i in range(1, total_customers + 1)],
        'Vehicle_ID': [f'VEH_{i:07d}' for i in range(1, total_customers + 1)],
        'Policy_Purchase_Date': purchase_dates,
        'Policy_Tenure': tenures
    })
    
    # 3. Apply business rules using Polars vectorized expressions
    df_policies = df_policies.with_columns([
        pl.lit(100000).alias('Vehicle_Value'),
        (pl.col('Policy_Tenure') * 100).alias('Premium'),
        
        # Policy Start Date is exactly 365 days after purchase
        (pl.col('Policy_Purchase_Date') + pl.duration(days=365)).alias('Policy_Start_Date')
    ])
    
    # Add Policy Tenure in years to calculate End Date
    # We map the tenure to a string format like "1y", "2y" which Polars dt.offset_by requires
    tenure_strings = df_policies['Policy_Tenure'].cast(pl.Utf8) + pl.lit("y")
    df_policies = df_policies.with_columns(
        pl.col('Policy_Start_Date').dt.offset_by(tenure_strings).alias('Policy_End_Date')
    )
    
    return df_policies.select([
        'Customer_ID', 'Vehicle_ID', 'Vehicle_Value', 'Premium', 
        'Policy_Purchase_Date', 'Policy_Start_Date', 'Policy_End_Date', 'Policy_Tenure'
    ])

def generate_claims_data(df_policies):
    print("Generating Claims Data with Polars...")
    
    # ==========================================
    # 2025 CLAIMS COHORT
    # ==========================================
    target_days = [7, 14, 21, 28]
    
    # Filter for target days and sample 30%
    defective_pool = df_policies.filter(pl.col('Policy_Purchase_Date').dt.day().is_in(target_days))
    
    # FORCE Claim_Type to be Int32 here
    claims_2025 = defective_pool.sample(fraction=0.30, seed=42).with_columns([
        pl.col('Policy_Start_Date').alias('Claim_Date'),
        pl.lit(1, dtype=pl.Int32).alias('Claim_Type') # <--- Add dtype here
    ])
    
    # ==========================================
    # 2026 CLAIMS COHORT
    # ==========================================
    pool_4_year = df_policies.filter(pl.col('Policy_Tenure') == 4)
    claims_2026 = pool_4_year.sample(fraction=0.10, seed=100)
    
    # Distribute over 59 days
    dates_2026 = [date(2026, 1, 1) + timedelta(days=i) for i in range(59)]
    distributed_dates = [dates_2026[i % len(dates_2026)] for i in range(len(claims_2026))]
    
    claims_2026 = claims_2026.with_columns(
        pl.Series('Claim_Date', distributed_dates)
    )
    
    # Check for previous claims (Fast set lookup)
    claimed_vehicles_2025 = set(claims_2025['Vehicle_ID'].to_list())
    
    claim_types = [
        2 if vid in claimed_vehicles_2025 else 1 
        for vid in claims_2026['Vehicle_ID']
    ]
    
    # FORCE Claim_Type to be Int32 here as well
    claims_2026 = claims_2026.with_columns(
        pl.Series('Claim_Type', claim_types, dtype=pl.Int32) # <--- Add dtype here
    )
    
    # ==========================================
    # COMBINE AND FINALIZE CLAIMS
    # ==========================================
    # Select only matching columns before stacking
    cols_to_keep = ['Customer_ID', 'Vehicle_ID', 'Claim_Date', 'Claim_Type', 'Vehicle_Value']
    df_claims = pl.concat([
        claims_2025.select(cols_to_keep), 
        claims_2026.select(cols_to_keep)
    ])
    
    # Sort by date
    df_claims = df_claims.sort('Claim_Date')
    
    # Add Claim ID and Amount
    df_claims = df_claims.with_columns([
        pl.Series('Claim_ID', [f'CLM_{i:07d}' for i in range(1, len(df_claims) + 1)]),
        (pl.col('Vehicle_Value') * 0.10).alias('Claim_Amount')
    ])
    
    return df_claims.select([
        'Claim_ID', 'Customer_ID', 'Vehicle_ID', 'Claim_Amount', 'Claim_Date', 'Claim_Type'
    ])

if __name__ == "__main__":
    policies_df = generate_policy_data()
    claims_df = generate_claims_data(policies_df)
    
    os.makedirs('data', exist_ok=True)
    
    print("Exporting datasets to CSV...")
    policies_df.write_csv('data/policy_sales_2024.csv')
    claims_df.write_csv('data/claims_data_25_26.csv')
    
    print(f"Success! Created {len(policies_df):,} policies and {len(claims_df):,} claims in record time.")