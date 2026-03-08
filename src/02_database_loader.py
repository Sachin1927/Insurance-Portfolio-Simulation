import polars as pl
import os

def load_data_to_sqlite():
    # Define folders
    db_folder = 'database'
    data_folder = 'data'
    db_filename = 'auto_insurance.db'
    
    # Ensure the database directory exists
    os.makedirs(db_folder, exist_ok=True)
    
    # Generate an absolute path and format it for the SQLite URI
    # Polars/ADBC requires forward slashes, even on Windows
    absolute_db_path = os.path.abspath(os.path.join(db_folder, db_filename))
    sqlite_uri = f"sqlite:///{absolute_db_path.replace(os.sep, '/')}"
    
    print(f"Connecting to SQLite database at: {sqlite_uri}")
    
    try:
        # ==========================================
        # LOAD POLICY SALES DATA
        # ==========================================
        policy_csv = os.path.join(data_folder, 'policy_sales_2024.csv')
        print(f"\nReading {policy_csv}...")
        
        # Read the CSV with Polars
        df_policies = pl.read_csv(policy_csv)
        
        print("Writing Policy Sales Data to SQLite via ADBC...")
        # Ultra-fast write using the ADBC engine
        df_policies.write_database(
            table_name='Policy_Sales_Data',
            connection=sqlite_uri,
            if_table_exists='replace',
            engine='adbc'
        )
        print(f"Successfully loaded {len(df_policies):,} rows into 'Policy_Sales_Data'.")

        # ==========================================
        # LOAD CLAIMS DATA
        # ==========================================
        claims_csv = os.path.join(data_folder, 'claims_data_25_26.csv')
        print(f"\nReading {claims_csv}...")
        
        df_claims = pl.read_csv(claims_csv)
        
        print("Writing Claims Data to SQLite via ADBC...")
        df_claims.write_database(
            table_name='Claims_Data',
            connection=sqlite_uri,
            if_table_exists='replace',
            engine='adbc'
        )
        print(f"Successfully loaded {len(df_claims):,} rows into 'Claims_Data'.")

    except FileNotFoundError as e:
        print(f"\nError: Could not find the CSV files. Did you run 01_data_simulation.py first?\nDetails: {e}")
    except ImportError as e:
        print(f"\nMissing Dependency: {e}")
        print("To use Polars' fast write_database, run: pip install adbc-driver-sqlite")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")

if __name__ == "__main__":
    print("Starting Polars Database Loader Pipeline...")
    load_data_to_sqlite()
    print("\nETL Pipeline Complete! Your database is ready.")