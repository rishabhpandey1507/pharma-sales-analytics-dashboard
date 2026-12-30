# Data Quality Audit

- Raw rows: 663
- Duplicates removed: 9
- Missing values: 17 (13 rows dropped)
- Text values standardised: 27
- Revenue errors fixed: 8
- Final clean rows: 641

Revenue formula used for checking:
units_sold * unit_price * (1 - discount_pct/100)