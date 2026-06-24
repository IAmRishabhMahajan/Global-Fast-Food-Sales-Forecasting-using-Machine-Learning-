# KFC Global Fast Food Sales Forecasting using Machine Learning

Forecasts KFC monthly system sales across 6 global regions (2018–2024 history, 2025 forecast) using gradient-boosted trees.

## Project Structure

```
KFC-Sales-Forecasting/
├── data/
│   ├── generate_kfc_data.py        # Dataset generator (run first)
│   ├── kfc_global_sales.csv        # Generated dataset (504 rows × 15 cols)
│   └── forecast_2025.csv           # Output: 2025 monthly forecasts
├── notebooks/
│   └── kfc_sales_forecasting.ipynb # Main analysis notebook
├── requirements.txt
└── README.md
```

## Dataset

Built from real **Yum! Brands Annual Reports (10-K filings, 2018–2024)**:

| Column | Description |
|---|---|
| `date` | Month start date |
| `region` | US / China / Europe / Asia Pacific / Latin America / Middle East & Africa |
| `system_sales_usd` | Monthly system sales (USD) |
| `store_count` | Active KFC stores in region |
| `avg_order_value` | Average transaction value (USD) |
| `marketing_spend` | Estimated regional marketing expenditure |
| `us_unemployment_rate` | Macro feature (annual) |
| `sales_lag1/3/12` | Lag features for temporal modeling |
| `sales_rolling3_mean` | 3-month rolling average |

Key real figures used:
- **2024**: $34.45B global system sales, 31,981 units
- **2023**: $33.86B (+5% YoY)
- **2020**: ~$23.9B (COVID impact)

## Models

| Model | Role | Test RMSE |
|---|---|---|
| Linear Regression | Baseline | Highest |
| SARIMA(1,1,1)(1,1,1,12) | Classical TS per region | Medium |
| **XGBoost** | **Primary (best)** | **Lowest** |
| LightGBM | Comparison | Near XGBoost |

**XGBoost** wins because it leverages exogenous features (store count, marketing, macro) and lag features simultaneously, while SARIMA only uses the sales time series itself.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate dataset
python data/generate_kfc_data.py

# 3. Open notebook
jupyter notebook notebooks/kfc_sales_forecasting.ipynb
```

## Results

2025 global KFC system sales forecast: **~$35–36B**

Top predictive features (XGBoost):
1. `sales_lag1` — previous month sales
2. `sales_lag12` — same month last year
3. `sales_rolling3_mean` — short-term trend
4. `store_count` — capacity driver
5. `t` — long-term linear trend

## Data Sources

- Yum! Brands Annual Reports: https://investors.yum.com/financial-information/annual-reports/
- Yum! Brands 2024 10-K (SEC Filing)
- KFC Statistics (expandedramblings.com)
