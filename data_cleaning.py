
from pathlib import Path
import pandas as pd

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent

RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD DATASETS
# ==========================================

sales = pd.read_csv(RAW_DIR / "sales_pipeline.csv")
accounts = pd.read_csv(RAW_DIR / "accounts.csv")
products = pd.read_csv(RAW_DIR / "products.csv")
teams = pd.read_csv(RAW_DIR / "sales_teams.csv")
dictionary = pd.read_csv(RAW_DIR / "data_dictionary.csv")

print("All datasets loaded successfully!")


# ==========================================
# 3. CLEAN TEXT VALUES
# ==========================================

datasets = [sales, accounts, products, teams, dictionary]

for df in datasets:

    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    # Remove extra spaces from text values
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()


# ==========================================
# 4. FIX INCONSISTENT VALUES
# ==========================================

# Fix product name
sales["product"] = sales["product"].replace({
    "GTXPro": "GTX Pro"
})

# Fix industry spelling
accounts["sector"] = accounts["sector"].replace({
    "technolgy": "technology"
})

# Fix country spelling
accounts["office_location"] = accounts["office_location"].replace({
    "Philipines": "Philippines"
})


# ==========================================
# 5. HANDLE MISSING VALUES
# ==========================================

# Missing account names
# Keep records and label missing accounts as Unknown
sales["account"] = sales["account"].fillna("Unknown")

# Do NOT replace missing dates or close values with zero.
# These missing values are related to open opportunities.

# Missing subsidiary_of values are kept unchanged.
# They may represent companies without a listed parent company.


# ==========================================
# 6. CONVERT DATA TYPES
# ==========================================

sales["engage_date"] = pd.to_datetime(
    sales["engage_date"], errors="coerce"
)

sales["close_date"] = pd.to_datetime(
    sales["close_date"], errors="coerce"
)

sales["close_value"] = pd.to_numeric(
    sales["close_value"], errors="coerce"
)

accounts["revenue"] = pd.to_numeric(
    accounts["revenue"], errors="coerce"
)

accounts["employees"] = pd.to_numeric(
    accounts["employees"], errors="coerce"
)

products["sales_price"] = pd.to_numeric(
    products["sales_price"], errors="coerce"
)


# ==========================================
# 7. MERGE DATASETS
# ==========================================

# Join Sales with Accounts
dashboard = sales.merge(
    accounts,
    on="account",
    how="left",
    validate="many_to_one"
)

# Join Products
dashboard = dashboard.merge(
    products,
    on="product",
    how="left",
    validate="many_to_one"
)

# Join Sales Teams
dashboard = dashboard.merge(
    teams,
    on="sales_agent",
    how="left",
    validate="many_to_one"
)

# Label missing account details for dashboard filters
dashboard["sector"] = dashboard["sector"].fillna("Unknown")
dashboard["office_location"] = dashboard["office_location"].fillna("Unknown")


# ==========================================
# 8. SAVE CLEANED DATASETS
# ==========================================

cleaned_files = {
    "sales_pipeline_clean.csv": sales,
    "accounts_clean.csv": accounts,
    "products_clean.csv": products,
    "sales_teams_clean.csv": teams,
    "data_dictionary.csv": dictionary,
    "sales_dashboard_clean.csv": dashboard
}

for filename, df in cleaned_files.items():

    output_path = PROCESSED_DIR / filename

    df.to_csv(output_path, index=False)


# ==========================================
# 9. FINAL QUALITY CHECK
# ==========================================

print("\n" + "=" * 50)
print("DATA CLEANING RESULTS")
print("=" * 50)

print("Original Sales Rows:", len(sales))

print("Final Dashboard Shape:", dashboard.shape)

print(
    "Duplicate Opportunity IDs:",
    dashboard["opportunity_id"].duplicated().sum()
)

print(
    "Unmatched Products:",
    dashboard["sales_price"].isna().sum()
)

print(
    "Unmatched Sales Agents:",
    dashboard["manager"].isna().sum()
)

print("\nMissing Values by Deal Stage:")

print(
    dashboard.groupby("deal_stage")["close_date"]
    .apply(lambda x: x.isna().sum())
)

print("\nAll cleaned files saved successfully!")
print("Location:", PROCESSED_DIR)
