import json
import sqlite3
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
TEXT_COLS = ["product", "therapy_area", "region", "channel"]

def clean(df: pd.DataFrame):
    audit = {"raw_rows": len(df)}
    dup_mask = df.duplicated(keep="first")
    audit["duplicates_removed"] = int(dup_mask.sum())
    df = df[~dup_mask].copy()
    audit["missing_values_found"] = int(df.isna().sum().sum())
    before = len(df)
    df = df.dropna().copy()
    audit["incomplete_rows_removed"] = int(before - len(df))
    changed = 0
    for col in TEXT_COLS:
        cleaned = df[col].astype(str).str.strip().str.title()
        if col == "product":
            brands = {b.lower(): b for b in
                      ["OncoCare", "OncoShield", "ImmunoMax", "ImmunoPlus",
                       "CardioSafe", "CardioBeat", "DiabeControl",
                       "GlucoBalance", "NeuroPlus", "NeuroCalm", "RareCure"]}
            cleaned = df[col].astype(str).str.strip().str.lower().map(brands)
        if col == "therapy_area":
            cleaned = cleaned.replace({"Cns": "CNS"})  # acronym, not Title case
        changed += int((cleaned != df[col]).sum())
        df[col] = cleaned
    audit["text_inconsistencies_fixed"] = changed
    df["units_sold"] = df["units_sold"].astype(int)
    df["discount_pct"] = df["discount_pct"].astype(int)
    expected = (df["units_sold"] * df["unit_price"]
                * (1 - df["discount_pct"] / 100)).round(2)
    audit["revenue_errors_reconciled"] = int((expected != df["revenue"]).sum())
    df["revenue"] = expected
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    audit["validated_rows"] = len(df)
    audit["therapy_areas"] = sorted(df["therapy_area"].unique().tolist())
    audit["regions"] = sorted(df["region"].unique().tolist())
    audit["total_revenue"] = float(df["revenue"].sum())
    audit["total_units"] = int(df["units_sold"].sum())
    return df, audit

def load_sqlite(df: pd.DataFrame):
    db = ROOT / "pharmalens.db"
    con = sqlite3.connect(db)
    df.to_sql("sales", con, if_exists="replace", index=False)
    con.execute("CREATE INDEX IF NOT EXISTS idx_sales_therapy ON sales(therapy_area)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_sales_region ON sales(region)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(date)")
    con.commit()
    con.close()
    return db

def export_excel(df: pd.DataFrame, audit: dict):
    out = ROOT / "reports" / "PharmaLens_Report.xlsx"
    therapy = (df.groupby("therapy_area")
                 .agg(revenue=("revenue", "sum"), units=("units_sold", "sum"),
                      orders=("transaction_id", "count"))
                 .sort_values("revenue", ascending=False).reset_index())
    region = (df.groupby("region")
                .agg(revenue=("revenue", "sum"), units=("units_sold", "sum"))
                .sort_values("revenue", ascending=False).reset_index())
    monthly = (df.assign(month=df["date"].dt.to_period("M").astype(str))
                 .groupby("month").agg(revenue=("revenue", "sum"))
                 .reset_index())
    audit_df = pd.DataFrame(
        [(k, json.dumps(v) if isinstance(v, list) else v) for k, v in audit.items()],
        columns=["metric", "value"])

    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="CleanData", index=False)
        therapy.to_excel(writer, sheet_name="ByTherapyArea", index=False)
        region.to_excel(writer, sheet_name="ByRegion", index=False)
        monthly.to_excel(writer, sheet_name="MonthlyTrend", index=False)
        audit_df.to_excel(writer, sheet_name="AuditReport", index=False)

        navy = PatternFill("solid", fgColor="12355B")
        white_bold = Font(name="Calibri", bold=True, color="FFFFFF")
        for ws in writer.book.worksheets:
            for cell in ws[1]:
                cell.fill = navy
                cell.font = white_bold
            ws.freeze_panes = "A2"
            for col in ws.columns:
                letter = get_column_letter(col[0].column)
                ws.column_dimensions[letter].width = max(
                    14, min(34, max(len(str(c.value or "")) for c in col) + 3))
    return out

def write_audit(audit: dict):
    (ROOT / "reports" / "data_quality_audit.json").write_text(
        json.dumps(audit, indent=2))
    lines = [
        "# Data Quality Audit",
        "",
        f"- Raw rows: {audit['raw_rows']}",
        f"- Duplicates removed: {audit['duplicates_removed']}",
        f"- Missing values: {audit['missing_values_found']}"
        f" ({audit['incomplete_rows_removed']} rows dropped)",
        f"- Text values standardised: {audit['text_inconsistencies_fixed']}",
        f"- Revenue errors fixed: {audit['revenue_errors_reconciled']}",
        f"- Final clean rows: {audit['validated_rows']}",
        "",
        "Revenue formula used for checking:",
        "units_sold * unit_price * (1 - discount_pct/100)",
    ]
    (ROOT / "reports" / "data_quality_audit.md").write_text("\n".join(lines))

def main():
    raw = pd.read_csv(ROOT / "data" / "raw_pharma_sales.csv")
    clean_df, audit = clean(raw)
    clean_df.to_csv(ROOT / "data" / "clean_pharma_sales.csv", index=False)
    load_sqlite(clean_df)
    export_excel(clean_df, audit)
    write_audit(audit)
    print(json.dumps(audit, indent=2))

if __name__ == "__main__":
    main()
