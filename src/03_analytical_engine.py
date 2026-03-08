import polars as pl
import os
from datetime import date

pl.Config.set_fmt_float("full")
def run_analytical_engine():
    # Setup the ADBC SQLite connection string (Required for Polars)
    db_folder = 'database'
    db_filename = 'auto_insurance.db'
    absolute_db_path = os.path.abspath(os.path.join(db_folder, db_filename))
    sqlite_uri = f"sqlite:///{absolute_db_path.replace(os.sep, '/')}"

    if not os.path.exists(absolute_db_path):
        print(f"Error: Database not found at {absolute_db_path}. Run 02_database_loader.py first.")
        return

    print("==========================================================")
    print("      AUTO-INSURANCE PORTFOLIO: FINANCIAL ANALYSIS        ")
    print("==========================================================\n")

    # ---------------------------------------------------------
    # 1. Total Premium Collected in 2024
    # ---------------------------------------------------------
    query_1 = "SELECT SUM(Premium) as Total_Premium FROM Policy_Sales_Data;"
    total_premium_df = pl.read_database_uri(query=query_1, uri=sqlite_uri)
    total_premium = total_premium_df['Total_Premium'][0]
    print(f"1. Total Premium Collected (2024): ₹{total_premium:,.2f}\n")

    # ---------------------------------------------------------
    # 2. Claim Cost by Year and Month (2025 & 2026)
    # ---------------------------------------------------------
    query_2 = """
    SELECT 
        strftime('%Y', Claim_Date) as Claim_Year, 
        strftime('%m', Claim_Date) as Claim_Month, 
        SUM(Claim_Amount) as Total_Claim_Cost
    FROM Claims_Data
    GROUP BY Claim_Year, Claim_Month
    ORDER BY Claim_Year, Claim_Month;
    """
    monthly_claims = pl.read_database_uri(query=query_2, uri=sqlite_uri)
    print("2. Monthly Claim Cost Breakdown (2025-2026):")
    print(monthly_claims)
    print("\n")

    # ---------------------------------------------------------
    # 3. Claim Cost to Premium Ratio by Policy Tenure
    # ---------------------------------------------------------
    query_3 = """
    WITH PremiumData AS (
        SELECT Policy_Tenure, SUM(Premium) as Total_Premium
        FROM Policy_Sales_Data
        GROUP BY Policy_Tenure
    ),
    ClaimData AS (
        SELECT p.Policy_Tenure, SUM(c.Claim_Amount) as Total_Claim_Cost
        FROM Policy_Sales_Data p
        JOIN Claims_Data c ON p.Vehicle_ID = c.Vehicle_ID
        GROUP BY p.Policy_Tenure
    )
    SELECT 
        p.Policy_Tenure as Tenure_Years, 
        p.Total_Premium, 
        IFNULL(c.Total_Claim_Cost, 0) as Total_Claim_Cost,
        IFNULL(c.Total_Claim_Cost, 0) / p.Total_Premium as Loss_Ratio
    FROM PremiumData p
    LEFT JOIN ClaimData c ON p.Policy_Tenure = c.Policy_Tenure;
    """
    tenure_ratio = pl.read_database_uri(query=query_3, uri=sqlite_uri)
    print("3. Claim Cost to Premium Ratio by Policy Tenure:")
    print(tenure_ratio)
    print("\n")

    # ---------------------------------------------------------
    # 4. Claim Cost to Premium Ratio by Sales Month
    # ---------------------------------------------------------
    query_4 = """
    WITH PremiumData AS (
        SELECT strftime('%m', Policy_Purchase_Date) as Sales_Month, SUM(Premium) as Total_Premium
        FROM Policy_Sales_Data
        GROUP BY Sales_Month
    ),
    ClaimData AS (
        SELECT strftime('%m', p.Policy_Purchase_Date) as Sales_Month, SUM(c.Claim_Amount) as Total_Claim_Cost
        FROM Policy_Sales_Data p
        JOIN Claims_Data c ON p.Vehicle_ID = c.Vehicle_ID
        GROUP BY Sales_Month
    )
    SELECT 
        p.Sales_Month, 
        p.Total_Premium, 
        IFNULL(c.Total_Claim_Cost, 0) as Total_Claim_Cost,
        IFNULL(c.Total_Claim_Cost, 0) / p.Total_Premium as Loss_Ratio
    FROM PremiumData p
    LEFT JOIN ClaimData c ON p.Sales_Month = c.Sales_Month;
    """
    monthly_ratio = pl.read_database_uri(query=query_4, uri=sqlite_uri)
    print("4. Claim Cost to Premium Ratio by Sales Month (2024):")
    print(monthly_ratio)
    print("\n")

    # ---------------------------------------------------------
    # 5. Potential Claim Liability
    # ---------------------------------------------------------
    query_5 = """
    SELECT COUNT(*) as Unclaimed_Vehicles
    FROM Policy_Sales_Data
    WHERE Vehicle_ID NOT IN (SELECT DISTINCT Vehicle_ID FROM Claims_Data);
    """
    unclaimed_df = pl.read_database_uri(query=query_5, uri=sqlite_uri)
    unclaimed_count = unclaimed_df['Unclaimed_Vehicles'][0]
    
    # 10% of 100,000 vehicle value = 10,000 per claim
    potential_liability = unclaimed_count * 10000 
    print(f"5. Estimated Total Potential Liability (Unclaimed): ₹{potential_liability:,.2f} for {unclaimed_count:,} vehicles\n")

    # ---------------------------------------------------------
    # 6. Earned Premium and Expected Future Premium
    # ---------------------------------------------------------
    print("6. Premium Calculations (As of Feb 28, 2026):")
    
    # Extract dates to calculate the exact days using Polars
    df_dates = pl.read_database_uri("SELECT Policy_Start_Date, Policy_End_Date FROM Policy_Sales_Data", uri=sqlite_uri)
    
    # Convert string dates from SQLite to Polars Date objects
    df_dates = df_dates.with_columns([
        pl.col('Policy_Start_Date').cast(pl.Date),
        pl.col('Policy_End_Date').cast(pl.Date)
    ])

    cutoff_date = date(2026, 2, 28)

    # Calculate Total Tenure Days and Earned Days using vectorized Polars math
    df_dates = df_dates.with_columns([
        (pl.col('Policy_End_Date') - pl.col('Policy_Start_Date')).dt.total_days().alias('Total_Days'),
        (pl.lit(cutoff_date) - pl.col('Policy_Start_Date')).dt.total_days().alias('Raw_Earned_Days')
    ])

    # Clean up the Earned Days (can't be negative, can't exceed total policy days)
    df_dates = df_dates.with_columns(
        pl.col('Raw_Earned_Days').clip(lower_bound=0).alias('Clipped_Earned_Days')
    )
    df_dates = df_dates.with_columns(
        pl.min_horizontal('Clipped_Earned_Days', 'Total_Days').alias('Final_Earned_Days')
    )

    # Aggregate the totals
    total_tenure_days = df_dates['Total_Days'].sum()
    total_earned_days = df_dates['Final_Earned_Days'].sum()

    # Calculate final financials
    daily_premium = total_premium / total_tenure_days
    earned_premium = total_earned_days * daily_premium
    
    print(f"   - Daily Premium Rate: ₹{daily_premium:.4f} per day")
    print(f"   - Premium Earned up to Feb 28, 2026: ₹{earned_premium:,.2f}")
    
    # Estimate the premium expected to be earned monthly for the remaining 46 months
    remaining_premium = total_premium - earned_premium
    monthly_expected = remaining_premium / 46
    print(f"   - Expected Monthly Earned Premium (Next 46 Months): ₹{monthly_expected:,.2f}\n")

if __name__ == "__main__":
    run_analytical_engine()