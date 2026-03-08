# 📊 Insurance Portfolio Simulation & Loss Analysis

![Python](https://img.shields.io/badge/Python-3.12-blue.svg)
![Polars](https://img.shields.io/badge/Polars-Fast_Data_Engineering-orange.svg)
![SQLite](https://img.shields.io/badge/SQLite-Relational_DB-lightgrey.svg)
![Data_Visualization](https://img.shields.io/badge/Seaborn-Data_Viz-green.svg)

## 📌 Executive Summary
This project simulates, engineers, and analyzes a highly constrained auto-insurance portfolio of **1,000,000 customer policies**. Designed to mirror a real-world business intelligence workflow, the pipeline generates deterministic data, loads it into a relational database, and extracts critical financial KPIs (such as Claim Velocity and Loss Ratios) to identify systemic risk and drive underwriting strategy.

Instead of standard data manipulation tools, this project utilizes **Polars** to process the 1,000,000 records with multi-threaded efficiency, demonstrating production-ready data engineering practices.

## 🛠️ Tech Stack & Methodology
* **Data Engineering Engine:** Python (`polars`) for lightning-fast, strict-typed data simulation and transformation.
* **Relational Database:** `SQLite` for local data warehousing and schema enforcement.
* **Analytics:** Advanced SQL (CTEs, Window Functions) for financial aggregation.
* **Business Intelligence:** `matplotlib` and `seaborn` for automated, presentation-ready reporting.

## 📂 Repository Architecture
The project is structured to industry standards for reproducibility and separation of concerns:

```text
├── data/                       # Generated flat files (CSV)
├── database/                   # SQLite database file (.db)
├── deliverables/               # Rendered BI dashboards (PNG)
├── sql/                        # SQL architecture
│   ├── schema.sql              # DDL for Policy and Claims tables
│   └── business_queries.sql    # Analytical queries for KPIs
├── src/                        # Python ETL pipeline
│   ├── 01_data_simulation.py   # Polars data generator (1M rows)
│   ├── 02_database_loader.py   # Ingestion into SQLite
│   ├── 03_analytical_engine.py # Financial metrics calculator
│   └── 04_monitoring_dashboard.py # Automated EDA and reporting
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation

## 💡 Key Business Insights
By querying the generated 1,000,000-row database, three primary risk factors were identified:

* **The 1-Year Tenure Liability:** Policies with a 1-year tenure exhibit an unsustainable Loss Ratio. The premium collected (₹100) mathematically fails to cover the fixed ₹10,000 claim severity.
* **Manufacturing Defect Detection (2025):** A systemic, uniform batch defect was isolated. Exactly 30% of vehicles purchased on the 7th, 14th, 21st, and 28th of every month resulted in claims, indicating an acquisition risk that can be subrogated to the manufacturer.
* **Q1 2026 Liquidity Cliff:** A concentrated spike in claims occurred between Jan 1 and Feb 28, 2026, driven by a 10% failure rate in the 4-year policy cohort, requiring advanced capital reserving.

## 🚀 How to Run the Pipeline

**1. Clone the repository and install dependencies:**
```bash
git clone [https://github.com/Sachin1927/insurance-portfolio-simulation.git](https://github.com/Sachin1927/insurance-portfolio-simulation.git)
cd insurance-portfolio-simulation
pip install -r requirements.txt

## 2. Execute the ETL Pipeline:

** # Generate 1M records using Polars**
python src/01_data_simulation.py

** # Load data into SQLite schema**
python src/02_database_loader.py

## 3. Run Analytics & Generate Dashboards:
** # Calculate financial KPIs and Loss Ratios**
python src/03_analytical_engine.py

** # Generate visual EDA reports**
python src/04_monitoring_dashboard.py