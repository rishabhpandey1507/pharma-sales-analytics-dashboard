# Pharma Sales Analytics Dashboard

My project to learn how data analysis works end to end — cleaning raw data,
storing it in a database, writing SQL queries and building a dashboard.

I used synthetic pharma sales data because real company sales data is not
public. 663 transactions, 6 therapy areas (Oncology, Immunology, CNS,
Cardiology, Diabetes, Rare Disease), 5 regions, Jan–Oct 2026.

![Dashboard](reports/dashboard.png)

## What I did

1. Generated raw data with some intentional problems in it — duplicates,
   missing values, text written in different cases ("oncology", "ONCOLOGY ",
   etc.) and some wrong revenue values.
2. Wrote a cleaning script in Pandas. It removes 9 duplicates, drops rows
   with missing values (17 missing values in 13 rows), standardises 27 text
   values and recalculates revenue for 8 rows where it was wrong.
   Final clean data = 641 rows.
3. Loaded the clean data into SQLite and wrote SQL queries for therapy-wise,
   region-wise and monthly revenue.
4. Made an Excel report using OpenPyXL.
5. Built a dashboard in Streamlit + Plotly with filters. The insights section
   updates automatically based on the selected filters.

## Findings

- Oncology has the highest revenue, around ₹5.36 crore (32% of total).
- Rare Disease earns the most per unit (about ₹42,226) because of its high price.
- South region is highest, Central is lowest.
- Revenue was highest in Aug 2026 and lowest in Mar 2026.
- Hospital channel brings the most revenue.

## How to run

```
pip install -r requirements.txt
python3 src/generate_data.py
python3 src/clean_data.py
python3 -m streamlit run app.py
```

## Files

- `src/generate_data.py` – creates the raw dataset
- `src/clean_data.py` – cleaning + audit report + Excel export
- `src/insights.py` – generates the insight lines for the dashboard
- `app.py` – Streamlit dashboard
- `sql/queries.sql` – SQL queries I practised
- `data/` – raw and clean CSV files
- `reports/` – audit report and Excel file

## To do

- [ ] Add month-on-month growth chart
- [ ] Try Power BI version of the same dashboard
- [ ] Learn forecasting basics

Rishabh Pandey, BCA 2027
