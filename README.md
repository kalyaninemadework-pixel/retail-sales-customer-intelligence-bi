# Retail Sales & Customer Intelligence BI Platform

An end-to-end Business Intelligence and Data Warehousing project combining a Python ETL loader, a Star Schema SQLite warehouse, analytical SQL queries (CTEs and window functions), and semantic metrics for Power BI (DAX) and Tableau (LOD).

## Problem & Scope

Retail reporting across multiple stores and product categories gets slow and inconsistent when analysts query flat, unmodeled transaction files. Using a simulated 12,000-row retail dataset, this project organizes raw sales logs into a clean Star Schema warehouse and exposes reusable KPI definitions for self-serve BI.

## Data Warehouse Schema (Star Schema)

- `Fact_Retail_Sales` (`12,000` rows): Transaction-level grain storing `GrossSales`, `Discount`, `NetRevenue`, `Cost`, and `Profit` with foreign keys to all dimensions.
- `Dim_Customer` (`500` rows): Customer demographics, region, segment, and acquisition date.
- `Dim_Product` (`42` SKUs): Product hierarchy across Technology, Furniture, and Office Supplies with unit price and cost.
- `Dim_Store` (`15` stores): Store geography, city, region, and store format.
- `Dim_Date` (`985` days): Calendar dimension covering 2024–2026.

## Key Analytical Work

- **SQL (`sql/01_star_schema_ddl.sql`, `sql/02_advanced_analytics.sql`):** Foreign-key indexing, MoM growth using `LAG()`, regional ranking with `DENSE_RANK()`, running category totals with `SUM() OVER (...)`, and RFM customer quartiles using `NTILE(4)`.
- **Power BI (`powerbi/dax_measures.md`):** Time-intelligence measures (`SAMEPERIODLASTYEAR`, `DATESYTD`) and margin calculations.
- **Tableau (`tableau/tableau_lod_guide.md`):** Fixed LOD expressions for customer lifetime value, acquisition cohort year, and national revenue share.

## Repository Structure

```text
retail-sales-customer-intelligence-bi/
├── data/       # Dimension/Fact CSVs and retail_dwh.db
├── etl/        # generate_and_load_retail_dwh.py
├── sql/        # Star schema DDL and analytical queries
├── powerbi/    # DAX measure definitions
├── tableau/    # Tableau LOD formulas
└── README.md
```

## Run Locally

```bash
python etl/generate_and_load_retail_dwh.py
```

Open `data/retail_dwh.db` in DBeaver or any SQLite client to execute `sql/02_advanced_analytics.sql`, or load the `/data` CSVs into Power BI / Tableau using the measures documented in `/powerbi` and `/tableau`.
