# Blinkit Business & Sales Performance Analytics

**Developed by:** Kusum Sinha  
**Project type:** Independent Data Analyst portfolio project  
**Stack:** Python, Pandas, NumPy, Plotly, Streamlit

## Overview
An interactive business intelligence dashboard exploring sales, product demand, customer activity, inventory indicators and delivery operations for a quick-commerce business scenario.

## Important data note
This project uses a reproducible **synthetic dataset** generated in Python. It contains 6,500 illustrative order records for 2025. It is **not Blinkit's internal data**; results must not be represented as actual Blinkit business performance. This project is not affiliated with or endorsed by Blinkit.

## Dashboard sections
1. Executive Overview
2. Sales Analytics
3. Product & Inventory
4. Customer Analytics
5. Delivery Operations
6. Business Insights
7. About Project

## Features
- Date, city, category and order-status filters
- KPI calculations based on selected data
- Interactive Plotly charts
- Product and operational tables
- Observations generated from selected sample data
- CSV export
- Metric definitions and methodology notes

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run:

   ```bash
   streamlit run app.py
   ```

5. Open the local URL printed in the terminal, usually `http://localhost:8501`.

## Deploy
Push `app.py`, `requirements.txt` and `README.md` to a GitHub repository. Then create an app at [Streamlit Community Cloud](https://share.streamlit.io/) and select the repository, branch and `app.py` as the entry point.

## Metric definitions
- **Net revenue:** Revenue from delivered orders after illustrative discounts.
- **Average order value:** Delivered-order revenue divided by distinct delivered orders.
- **Cancellation rate:** Cancelled order records divided by all selected order records.
- **Repeat-customer share:** Customers with more than one delivered order divided by unique customers in the selected records.
- **Average delivery time:** Mean delivery duration for delivered orders only.

## Project structure
```text
blinkit_analytics_dashboard/
├── app.py
├── requirements.txt
└── README.md
```

## Author
Kusum Sinha
