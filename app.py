import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.insights import generate_insights, money

ROOT = Path(__file__).parent
st.set_page_config(page_title="Pharma Sales Analytics", page_icon="💊", layout="wide")

@st.cache_data
def load_data() -> pd.DataFrame:
    con = sqlite3.connect(ROOT / "pharmalens.db")
    df = pd.read_sql("SELECT * FROM sales", con, parse_dates=["date"])
    con.close()
    return df

df = load_data()

st.title("💊 Pharma Sales Analytics Dashboard")
st.caption("762 raw transactions → 735 validated records · "
           "5 therapy areas · 4 regions · Jan–Oct 2026 (synthetic data)")
st.sidebar.header("Filters")
therapy = st.sidebar.multiselect(
    "Therapy area", sorted(df["therapy_area"].unique()),
    default=sorted(df["therapy_area"].unique()))
region = st.sidebar.multiselect(
    "Region", sorted(df["region"].unique()),
    default=sorted(df["region"].unique()))
channel = st.sidebar.multiselect(
    "Channel", sorted(df["channel"].unique()),
    default=sorted(df["channel"].unique()))
date_range = st.sidebar.date_input(
    "Date range", value=(df["date"].min(), df["date"].max()),
    min_value=df["date"].min(), max_value=df["date"].max())

mask = (df["therapy_area"].isin(therapy) & df["region"].isin(region)
        & df["channel"].isin(channel))
if len(date_range) == 2:
    mask &= df["date"].between(pd.Timestamp(date_range[0]),
                                pd.Timestamp(date_range[1]))
f = df[mask].copy()

if f.empty:
    st.warning("No records match these filters.")
    st.stop()
monthly = (f.assign(month=f["date"].dt.to_period("M").astype(str))
             .groupby("month")
             .agg(revenue=("revenue", "sum"), units=("units_sold", "sum"),
                  orders=("transaction_id", "count"))
             .reset_index())

def kpi_card(col, label, value, series):
    with col:
        st.metric(label, value)
        fig = go.Figure(go.Scatter(
            y=series, mode="lines", fill="tozeroy",
            line=dict(color="#0E7C7B", width=2)))
        fig.update_layout(height=70, margin=dict(l=0, r=0, t=0, b=0),
                          xaxis=dict(visible=False), yaxis=dict(visible=False),
                          showlegend=False)
        st.plotly_chart(fig, use_container_width=True,
                        config={"displayModeBar": False})

c1, c2, c3, c4 = st.columns(4)
kpi_card(c1, "Total Revenue", money(f["revenue"].sum()), monthly["revenue"])
kpi_card(c2, "Units Sold", f"{f['units_sold'].sum():,}", monthly["units"])
kpi_card(c3, "Orders", f"{len(f):,}", monthly["orders"])
kpi_card(c4, "Avg Order Value", money(f["revenue"].mean()),
         monthly["revenue"] / monthly["orders"])
left, right = st.columns(2)
with left:
    therapy_rev = (f.groupby("therapy_area")["revenue"].sum()
                     .sort_values(ascending=True).reset_index())
    st.plotly_chart(
        px.bar(therapy_rev, x="revenue", y="therapy_area", orientation="h",
               title="Revenue by Therapy Area", color="therapy_area"),
        use_container_width=True)
    st.plotly_chart(
        px.line(monthly, x="month", y="revenue", markers=True,
                title="Monthly Revenue Trend"),
        use_container_width=True)
with right:
    region_rev = f.groupby("region")["revenue"].sum().reset_index()
    st.plotly_chart(
        px.pie(region_rev, names="region", values="revenue", hole=0.45,
               title="Revenue Share by Region"),
        use_container_width=True)
    heat = (f.pivot_table(index="therapy_area", columns="region",
                           values="revenue", aggfunc="sum", fill_value=0))
    st.plotly_chart(
        px.imshow(heat, text_auto=".2s", aspect="auto",
                  title="Revenue Heatmap: Therapy Area × Region",
                  color_continuous_scale="Teal"),
        use_container_width=True)
st.subheader("🧠 Business Insights (auto-generated)")
for insight in generate_insights(f):
    st.markdown(f"- {insight}")
tab_data, tab_audit = st.tabs(["Filtered data", "Data quality audit"])
with tab_data:
    st.dataframe(f.sort_values("date", ascending=False),
                 use_container_width=True, hide_index=True)
    st.download_button("Download filtered CSV",
                       f.to_csv(index=False), "pharmalens_filtered.csv")
with tab_audit:
    audit_path = ROOT / "reports" / "data_quality_audit.md"
    if audit_path.exists():
        st.markdown(audit_path.read_text())
    st.info("Pipeline: raw CSV → Pandas cleaning/validation → SQLite → "
            "this dashboard. See `src/clean_data.py` and `sql/queries.sql`.")
