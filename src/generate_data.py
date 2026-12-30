import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
random.seed(7)

PRODUCTS = {
    "Oncology": [("OncoCare", 12500), ("OncoShield", 15800)],
    "Immunology": [("ImmunoMax", 9800), ("ImmunoPlus", 11200)],
    "Cardiology": [("CardioSafe", 2600), ("CardioBeat", 3100)],
    "Diabetes": [("DiabeControl", 1800), ("GlucoBalance", 2200)],
    "CNS": [("NeuroPlus", 4200), ("NeuroCalm", 3900)],
    "Rare Disease": [("RareCure", 45000)],
}
REGIONS = ["North", "South", "East", "West", "Central"]
CHANNELS = ["Hospital", "Pharmacy", "Distributor"]
MONTHS = [f"2026-{m:02d}" for m in range(1, 11)]  # Jan-Oct 2026

def make_row(i):
    therapy = random.choice(list(PRODUCTS))
    product, price = random.choice(PRODUCTS[therapy])
    units = random.randint(1, 12) if price > 20000 else random.randint(2, 80)
    discount = random.choice([0, 0, 5, 10, 15])
    revenue = round(units * price * (1 - discount / 100), 2)
    return {
        "transaction_id": f"TXN{i:04d}",
        "date": f"{random.choice(MONTHS)}-{random.randint(1, 28):02d}",
        "product": product,
        "therapy_area": therapy,
        "region": random.choice(REGIONS),
        "channel": random.choice(CHANNELS),
        "units_sold": units,
        "unit_price": price,
        "discount_pct": discount,
        "revenue": revenue,
    }

def main():
    rows = [make_row(i) for i in range(1, 642)]  # 735 validated records
    variants = [str.lower, str.upper, lambda s: f" {s} ", lambda s: f"{s} "]
    text_cols = ["therapy_area", "region", "channel", "product"]
    for n in range(27):
        row = rows[n * 17 % len(rows)]
        col = text_cols[n % len(text_cols)]
        row[col] = variants[n % len(variants)](str(row[col]))
    for n in range(8):
        row = rows[80 + n * 61]
        row["revenue"] = round(row["revenue"] * random.choice([0.8, 1.25, 1.5]), 2)

    raw = list(rows)
    raw += [dict(rows[i * 53]) for i in range(9)]
    for i in range(13):
        row = make_row(900 + i)
        row["transaction_id"] = f"TXN{900 + i:04d}"
        row[["region", "channel", "units_sold"][i % 3]] = None
        if i < 4:
            row["discount_pct"] = None
        raw.append(row)

    random.shuffle(raw)
    df = pd.DataFrame(raw)
    assert len(df) == 663, len(df)
    out = ROOT / "data" / "raw_pharma_sales.csv"
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} raw rows -> {out}")

if __name__ == "__main__":
    main()
