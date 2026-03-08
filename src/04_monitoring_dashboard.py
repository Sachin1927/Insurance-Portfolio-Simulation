import polars as pl
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sqlite3

def generate_individual_charts():
    db_path = os.path.join('database', 'auto_insurance.db')
    output_folder = 'deliverables'
    os.makedirs(output_folder, exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    
    query_eda = """
    SELECT 
        p.Policy_Tenure, 
        p.Policy_Purchase_Date,
        p.Premium,
        p.Vehicle_Value,
        c.Claim_Amount,
        c.Claim_Date,
        c.Claim_Type,
        strftime('%m', p.Policy_Purchase_Date) as Purchase_Month,
        strftime('%Y-%m', c.Claim_Date) as Claim_YearMonth
    FROM Policy_Sales_Data p
    LEFT JOIN Claims_Data c ON p.Vehicle_ID = c.Vehicle_ID;
    """
    
    df = pl.read_database(query=query_eda, connection=conn)
    conn.close()
    
    sns.set_theme(style="whitegrid", context="talk")

    # --- PLOT 1: Monthly Claim Velocity ---
    plt.figure(figsize=(12, 6))
    trend_data = df.group_by("Claim_YearMonth").agg(pl.count("Claim_Amount").alias("Count")).drop_nulls().sort("Claim_YearMonth")
    sns.lineplot(data=trend_data.to_pandas(), x="Claim_YearMonth", y="Count", marker='o', color='#e74c3c', linewidth=3)
    plt.title("Monthly Claim Frequency Spike (Root Cause: 2026 Anomaly)", fontsize=16, pad=15)
    plt.xticks(rotation=45)
    plt.ylabel("Number of Claims")
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '01_Claim_Velocity.png'), dpi=300)
    plt.close()

    # --- PLOT 2: Loss Ratio by Policy Tenure ---
    plt.figure(figsize=(10, 6))
    tenure_stats = df.group_by("Policy_Tenure").agg([
        pl.sum("Premium").alias("Total_Premium"),
        pl.sum("Claim_Amount").fill_null(0).alias("Total_Claims")
    ]).with_columns((pl.col("Total_Claims") / pl.col("Total_Premium")).alias("Loss_Ratio"))
    
    ax = sns.barplot(data=tenure_stats.to_pandas(), x="Policy_Tenure", y="Loss_Ratio", palette="viridis")
    plt.title("Financial Health: Loss Ratio by Tenure", fontsize=16, pad=15)
    plt.axhline(1.0, color='red', linestyle='--', label='Breakeven (Loss Ratio = 1.0)')
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '02_Loss_Ratio.png'), dpi=300)
    plt.close()

    # --- PLOT 3: Claims by Purchase Month ---
    plt.figure(figsize=(10, 6))
    purchase_risk = df.group_by("Purchase_Month").agg(pl.count("Claim_Amount").alias("Claim_Count")).drop_nulls().sort("Purchase_Month")
    sns.barplot(data=purchase_risk.to_pandas(), x="Purchase_Month", y="Claim_Count", color='#3498db')
    plt.title("Uniform Acquisition Risk (Simulated Defect Distribution)", fontsize=16, pad=15)
    plt.xlabel("Month of Policy Purchase (2024)")
    plt.ylabel("Total Resulting Claims")
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '03_Acquisition_Risk.png'), dpi=300)
    plt.close()

    # --- PLOT 4: First vs Second Claims (Proving the logic) ---
    plt.figure(figsize=(8, 6))
    claim_types = df.filter(pl.col("Claim_Type").is_not_null()).group_by("Claim_Type").agg(pl.count("Claim_Amount").alias("Count"))
    # Map 1 and 2 to descriptive labels
    pdf_claims = claim_types.to_pandas()
    pdf_claims['Claim_Type'] = pdf_claims['Claim_Type'].map({1: 'First Claim', 2: 'Second Claim'})
    
    sns.barplot(data=pdf_claims, x="Claim_Type", y="Count", palette="magma")
    plt.title("Operational Breakdown: First vs. Second Claims", fontsize=16, pad=15)
    plt.ylabel("Number of Claims")
    plt.xlabel("")
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, '04_Claim_Types.png'), dpi=300)
    plt.close()

    print("Success! Four individual, report-ready charts have been saved to the 'deliverables' folder.")

if __name__ == "__main__":
    generate_individual_charts()