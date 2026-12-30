import pandas as pd

def money(v):
    if abs(v) >= 1e7:
        return f"₹{v / 1e7:.2f} crore"
    if abs(v) >= 1e5:
        return f"₹{v / 1e5:.1f} lakh"
    return f"₹{v:,.0f}"

def generate_insights(df: pd.DataFrame) -> list[str]:
    if df.empty:
        return ["No data for the selected filters — widen the selection to see insights."]

    insights = []
    total = df["revenue"].sum()

    therapy = df.groupby("therapy_area")["revenue"].sum().sort_values(ascending=False)
    top, top_val = therapy.index[0], therapy.iloc[0]
    insights.append(
        f"**{top}** is the biggest revenue driver at {money(top_val)} "
        f"({top_val / total * 100:.0f}% of the selected total). "
        "So what: protecting this segment matters more than chasing volume elsewhere.")

    units = df.groupby("therapy_area")["units_sold"].sum()
    rev_per_unit = (therapy / units).sort_values(ascending=False)
    insights.append(
        f"**{rev_per_unit.index[0]}** earns the most per unit "
        f"({money(rev_per_unit.iloc[0])}/unit) while **{rev_per_unit.index[-1]}** earns "
        f"the least ({money(rev_per_unit.iloc[-1])}/unit) — price, not volume, "
        "separates the top therapy areas from the rest.")

    region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
    if len(region) > 1:
        gap = region.iloc[0] - region.iloc[-1]
        insights.append(
            f"**{region.index[0]}** region leads at {money(region.iloc[0])}; "
            f"**{region.index[-1]}** trails at {money(region.iloc[-1])} — a "
            f"{money(gap)} gap. So what: check distribution and channel "
            f"coverage in {region.index[-1]} first.")

    monthly = (df.assign(month=pd.to_datetime(df["date"]).dt.to_period("M").astype(str))
                 .groupby("month")["revenue"].sum())
    if len(monthly) > 1:
        insights.append(
            f"Revenue peaked in **{monthly.idxmax()}** ({money(monthly.max())}) and "
            f"dipped in **{monthly.idxmin()}** ({money(monthly.min())}). "
            "So what: investigate the dip month — fewer orders, deeper "
            "discounts, or a missing high-value order.")

    channel = df.groupby("channel")["revenue"].sum().sort_values(ascending=False)
    insights.append(
        f"**{channel.index[0]}** is the largest channel at {money(channel.iloc[0])} "
        f"({channel.iloc[0] / total * 100:.0f}% of revenue). So what: dependence "
        "on one channel is a risk if its terms change.")

    return insights
