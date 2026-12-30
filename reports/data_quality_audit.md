# Data Quality Audit

- Raw rows: 762
- Duplicates removed: 12
- Missing values: 20 (15 rows dropped)
- Text values standardised: 34
- Revenue errors fixed: 11
- Final clean rows: 735

Revenue formula used for checking:
units_sold * unit_price * (1 - discount_pct/100)