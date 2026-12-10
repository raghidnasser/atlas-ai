# ATLAS AI V1 — Sales & Profit Intelligence

A local prototype for analyzing food-distribution sales data.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:
   `pip install -r requirements.txt`
5. Launch:
   `streamlit run app.py`
6. Upload `sample_sales.csv` to test.

## Required input columns
- date
- product
- customer
- quantity
- unit_price
- unit_cost

Optional:
- discount_amount

Use one row per invoice product line. Numeric values must use a dot as decimal separator.
The app does not infer currency and does not calculate net profit after overhead, tax, or delivery.

## Important
This is a prototype, not a production-ready financial system. Test calculations against known records before using it for business decisions. Do not upload confidential customer data until security, access controls, backups, and a suitable hosting arrangement are implemented.
