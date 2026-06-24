"""
KFC Global Sales Dataset Generator
Based on real Yum! Brands annual reports (2018-2024)
Sources: Yum! Brands 10-K filings, investor relations
"""
import pandas as pd
import numpy as np

np.random.seed(42)

# ── Real KFC annual system sales (USD billions) from Yum! Brands 10-Ks ──
# Source: Yum! Brands Annual Reports 2018-2024
ANNUAL_GLOBAL = {
    2018: 23.2,   # KFC ~6% growth year
    2019: 26.2,   # 10% growth
    2020: 23.9,   # COVID impact
    2021: 27.3,   # Recovery
    2022: 29.4,   # Strong growth
    2023: 33.9,   # International +9%, US +2%
    2024: 34.5,   # Per Yum! 2024 10-K
}

# Regional share of global system sales (approximate, based on public disclosures)
REGION_SHARE = {
    "US":              0.15,
    "China":           0.24,
    "Europe":          0.20,
    "Asia Pacific":    0.22,
    "Latin America":   0.10,
    "Middle East & Africa": 0.09,
}

# Approximate store counts by region (2024 total = 31,981)
STORE_SHARE_2024 = {
    "US":              0.065,
    "China":           0.230,
    "Europe":          0.150,
    "Asia Pacific":    0.320,
    "Latin America":   0.130,
    "Middle East & Africa": 0.105,
}

# Annual store count growth per region
STORE_GROWTH = {
    "US":              -0.005,
    "China":            0.050,
    "Europe":           0.020,
    "Asia Pacific":     0.040,
    "Latin America":    0.030,
    "Middle East & Africa": 0.045,
}

# Monthly seasonality index (Q4 highest, Q1 lowest)
MONTHLY_SEASONAL = {
    1: 0.87, 2: 0.89, 3: 0.95,
    4: 0.98, 5: 1.01, 6: 1.03,
    7: 1.04, 8: 1.05, 9: 1.00,
    10: 1.02, 11: 1.06, 12: 1.10,
}

# COVID adjustment multipliers (2020)
COVID_MONTHLY_2020 = {
    1: 1.00, 2: 0.98, 3: 0.72, 4: 0.58,
    5: 0.65, 6: 0.75, 7: 0.82, 8: 0.86,
    9: 0.90, 10: 0.92, 11: 0.88, 12: 0.84,
}

rows = []

for year in range(2018, 2025):
    annual_global_bn = ANNUAL_GLOBAL[year]

    for month in range(1, 13):
        seasonal = MONTHLY_SEASONAL[month]
        covid_adj = COVID_MONTHLY_2020.get(month, 1.0) if year == 2020 else 1.0

        for region, share in REGION_SHARE.items():
            # Annual → monthly base
            monthly_base = (annual_global_bn * share * 1e9) / 12

            # Apply seasonality + noise
            noise = np.random.normal(1.0, 0.02)
            sales = monthly_base * seasonal * covid_adj * noise

            # Store count
            stores_2024 = 31981 * STORE_SHARE_2024[region]
            years_back = 2024 - year
            store_growth = STORE_GROWTH[region]
            stores = int(stores_2024 / ((1 + store_growth) ** years_back))

            # Avg order value (USD) – region-adjusted
            aov_base = {"US": 11.5, "China": 5.8, "Europe": 9.2,
                        "Asia Pacific": 6.1, "Latin America": 4.8,
                        "Middle East & Africa": 6.5}[region]
            aov = aov_base * (1 + 0.025 * (year - 2018)) * np.random.normal(1.0, 0.015)

            # Marketing spend (~3% of sales)
            mkt_spend = sales * np.random.uniform(0.028, 0.038)

            # Unemployment rate (macro feature, approx)
            us_unemployment = {2018: 3.9, 2019: 3.5, 2020: 8.1,
                               2021: 5.4, 2022: 3.6, 2023: 3.5, 2024: 4.0}[year]

            rows.append({
                "date":              f"{year}-{month:02d}-01",
                "year":              year,
                "month":             month,
                "quarter":           (month - 1) // 3 + 1,
                "region":            region,
                "system_sales_usd":  round(sales, 0),
                "store_count":       stores,
                "avg_order_value":   round(aov, 2),
                "marketing_spend":   round(mkt_spend, 0),
                "us_unemployment_rate": us_unemployment,
                "is_covid_year":     int(year == 2020),
            })

df = pd.DataFrame(rows)
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values(["region", "date"]).reset_index(drop=True)

# Add lag features (useful for notebook — generated here for convenience)
df["sales_lag1"]  = df.groupby("region")["system_sales_usd"].shift(1)
df["sales_lag3"]  = df.groupby("region")["system_sales_usd"].shift(3)
df["sales_lag12"] = df.groupby("region")["system_sales_usd"].shift(12)
df["sales_rolling3_mean"] = (
    df.groupby("region")["system_sales_usd"]
    .transform(lambda x: x.rolling(3, min_periods=1).mean())
)

df.to_csv("C:/Users/risha/KFC-Sales-Forecasting/data/kfc_global_sales.csv", index=False)
print(f"Dataset saved: {len(df)} rows × {len(df.columns)} columns")
print(df.head())
