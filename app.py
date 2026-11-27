from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ---------------------------------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="MavenTech | Executive Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom styling for a clean executive dashboard
st.markdown(
    """
    <style>
        .block-container {padding-top: 1.7rem; padding-bottom: 2.2rem;}
        .main-title {font-size: 2.15rem; font-weight: 800; margin-bottom: .15rem;}
        .subtitle {color: #8b95a7; font-size: 1rem; margin-bottom: 1.2rem;}
        div[data-testid="stMetric"] {
            background: rgba(90, 110, 145, .10);
            border: 1px solid rgba(130, 150, 185, .20);
            padding: 14px 16px;
            border-radius: 12px;
        }
        div[data-testid="stMetricLabel"] {font-size: .88rem;}
        div[data-testid="stMetricValue"] {font-size: clamp(1.15rem, 1.55vw, 1.8rem);}
        div[data-testid="stMetricDelta"] {font-size: .76rem;}
        .section-note {color: #8b95a7; font-size: .85rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# 2. LOAD CLEANED DATA (CACHED)
# ---------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "data" / "processed" / "sales_dashboard_clean.csv"


@st.cache_data

def load_data(file_path: str) -> pd.DataFrame:
    """Load the cleaned opportunities table and prepare date columns."""
    data = pd.read_csv(file_path)

    for column in ["engage_date", "close_date"]:
        if column in data.columns:
            data[column] = pd.to_datetime(data[column], errors="coerce")

    # Numeric safety: invalid text values become NaN, not zero.
    for column in ["close_value", "sales_price"]:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    return data


if not DATA_FILE.exists():
    st.error(
        "The cleaned dataset was not found. Make sure this file exists: "
        "data/processed/sales_dashboard_clean.csv"
    )
    st.stop()

try:
    df = load_data(str(DATA_FILE))
except Exception as error:
    st.error(f"Could not load the dataset: {error}")
    st.stop()

required_columns = {
    "opportunity_id", "sales_agent", "product", "account", "deal_stage",
    "engage_date", "close_date", "close_value", "sector", "sales_price",
    "manager", "regional_office",
}
missing_columns = required_columns - set(df.columns)
if missing_columns:
    st.error(f"The cleaned dataset is missing these columns: {', '.join(sorted(missing_columns))}")
    st.stop()


# ---------------------------------------------------------
# 3. DASHBOARD HEADER
# ---------------------------------------------------------
st.markdown('<div class="main-title">📊 MavenTech | Executive Sales Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">B2B sales pipeline performance, deal outcomes, and product insights</div>',
    unsafe_allow_html=True,
)
st.caption(
    "Dataset: Maven Analytics CRM Sales Opportunities. "
    "Revenue in this dashboard means recorded close_value for Won deals; "
    "the source does not provide a profit/cost measure."
)


# ---------------------------------------------------------
# 4. SIDEBAR FILTERS (5 FILTERS + TARGET)
# ---------------------------------------------------------
st.sidebar.title("Dashboard Filters")
st.sidebar.caption(
    "Choose one or more values. All charts, KPIs, insights, and exports update together."
)

valid_engage_dates = df["engage_date"].dropna()
if valid_engage_dates.empty:
    st.error("There are no valid engagement dates available for the date filter.")
    st.stop()

min_date = valid_engage_dates.min().date()
max_date = valid_engage_dates.max().date()

selected_date_range = st.sidebar.date_input(
    "Engagement Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(selected_date_range, (tuple, list)):
    if len(selected_date_range) == 2:
        start_date, end_date = selected_date_range
    elif len(selected_date_range) == 1:
        start_date = end_date = selected_date_range[0]
    else:
        start_date, end_date = min_date, max_date
else:
    start_date = end_date = selected_date_range

include_missing_engage_date = st.sidebar.checkbox(
    "Include opportunities with missing engagement date",
    value=True,
    help=(
        "500 opportunities have no engagement date in the source data. "
        "When enabled, they remain included regardless of the selected date range."
    ),
)


def filter_options(column: str) -> list:
    values = df[column].dropna().astype(str).unique().tolist()
    return sorted(values)


regions = filter_options("regional_office")
products = filter_options("product")
sectors = filter_options("sector")
stages = filter_options("deal_stage")

selected_regions = st.sidebar.multiselect("Regional Office", regions, default=regions)
selected_products = st.sidebar.multiselect("Product", products, default=products)
selected_sectors = st.sidebar.multiselect("Industry / Sector", sectors, default=sectors)
selected_stages = st.sidebar.multiselect("Deal Stage", stages, default=stages)

win_rate_target = st.sidebar.slider(
    "Win Rate Target (%)",
    min_value=0,
    max_value=100,
    value=60,
    step=5,
    help="A project benchmark that you can adjust. It is not a value supplied by the dataset.",
)


# ---------------------------------------------------------
# 5. APPLY FILTERS + EMPTY-STATE HANDLING
# ---------------------------------------------------------
filtered = df.copy()

# The date filter uses engage_date. Missing-date records can be included
# separately so opportunities are not silently omitted from the dashboard.
date_mask = filtered["engage_date"].dt.date.between(start_date, end_date)
if include_missing_engage_date:
    date_mask = date_mask | filtered["engage_date"].isna()
filtered = filtered[date_mask]
filtered = filtered[filtered["regional_office"].astype(str).isin(selected_regions)]
filtered = filtered[filtered["product"].astype(str).isin(selected_products)]
filtered = filtered[filtered["sector"].astype(str).isin(selected_sectors)]
filtered = filtered[filtered["deal_stage"].astype(str).isin(selected_stages)]

missing_engage_in_filtered = int(filtered["engage_date"].isna().sum())
missing_note = (
    f" · Includes {missing_engage_in_filtered:,} opportunities without an engagement date"
    if include_missing_engage_date and missing_engage_in_filtered
    else " · Opportunities without an engagement date are excluded"
    if not include_missing_engage_date
    else ""
)
st.caption(
    f"Showing {len(filtered):,} of {len(df):,} opportunities · "
    f"Engagement period: {start_date:%d %b %Y} – {end_date:%d %b %Y}"
    f"{missing_note}"
)

if filtered.empty:
    st.warning(
        "No opportunities match the selected filters. Change the date range or "
        "select more regions, products, sectors, or deal stages."
    )
    st.stop()


# ---------------------------------------------------------
# 6. KPI CALCULATIONS
# ---------------------------------------------------------
won = filtered[filtered["deal_stage"].eq("Won")].copy()
closed = filtered[filtered["deal_stage"].isin(["Won", "Lost"])].copy()
open_deals = filtered[filtered["deal_stage"].isin(["Prospecting", "Engaging"])].copy()

opportunity_count = len(filtered)
won_revenue = won["close_value"].fillna(0).sum()
won_count = len(won)
closed_count = len(closed)
win_rate = (won_count / closed_count * 100) if closed_count else 0.0
avg_won_deal = won["close_value"].dropna().mean() if won["close_value"].notna().any() else 0.0
open_count = len(open_deals)

# Month-over-month revenue delta based on won deals' close dates.
monthly_revenue = pd.Series(dtype="float64")
won_with_close_date = won.dropna(subset=["close_date"]).copy()
if not won_with_close_date.empty:
    won_with_close_date["close_month"] = won_with_close_date["close_date"].dt.to_period("M")
    monthly_revenue = won_with_close_date.groupby("close_month")["close_value"].sum().sort_index()

revenue_delta_text = None
if len(monthly_revenue) >= 2:
    latest_month_revenue = float(monthly_revenue.iloc[-1])
    previous_month_revenue = float(monthly_revenue.iloc[-2])
    if previous_month_revenue > 0:
        pct_change = (latest_month_revenue - previous_month_revenue) / previous_month_revenue * 100
        revenue_delta_text = f"{pct_change:+.1f}% vs previous month"
    else:
        revenue_delta_text = "Previous month had no recorded revenue"

# Compare the filtered average with the overall dataset average when available.
overall_avg_won = df.loc[df["deal_stage"].eq("Won"), "close_value"].dropna().mean()
avg_delta_text = None
if pd.notna(overall_avg_won) and overall_avg_won > 0 and pd.notna(avg_won_deal):
    avg_delta_text = f"{(avg_won_deal - overall_avg_won) / overall_avg_won * 100:+.1f}% vs all-data average"


# ---------------------------------------------------------
# 7. KPI CARDS
# ---------------------------------------------------------
st.subheader("Executive KPIs")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Opportunities", f"{opportunity_count:,}")
won_revenue_display = (
    f"${won_revenue / 1_000_000:,.2f}M"
    if won_revenue >= 1_000_000
    else f"${won_revenue:,.0f}"
)
k2.metric(
    "Won Revenue",
    won_revenue_display,
    delta=revenue_delta_text,
    help=f"Exact recorded Won Revenue: ${won_revenue:,.2f}",
)
k3.metric(
    "Win Rate",
    f"{win_rate:.1f}%",
    delta=f"{win_rate - win_rate_target:+.1f} pp vs {win_rate_target}% target",
    delta_color="normal",
)
k4.metric("Average Won Deal", f"${avg_won_deal:,.0f}" if pd.notna(avg_won_deal) else "N/A", delta=avg_delta_text)
k5.metric("Open Opportunities", f"{open_count:,}")

if closed_count == 0:
    st.info("There are no Won or Lost opportunities in this filter selection, so Win Rate is shown as 0%.")


# ---------------------------------------------------------
# 8. INTERACTIVE PLOTLY VISUALS
# ---------------------------------------------------------
st.subheader("Sales Performance Analysis")

# Chart 1: Monthly won revenue trend
col1, col2 = st.columns(2)
with col1:
    st.markdown("**1. Monthly Won Revenue Trend**")
    if won_with_close_date.empty:
        st.info("No closed Won deals with a close date in this filter selection.")
    else:
        trend = (
            won_with_close_date.groupby(won_with_close_date["close_date"].dt.to_period("M"))["close_value"]
            .sum()
            .reset_index()
        )
        trend["Month"] = trend["close_date"].dt.to_timestamp()
        fig_trend = px.line(
            trend,
            x="Month",
            y="close_value",
            markers=True,
            title="Won Revenue by Close Month (Selected Opportunities)",
            labels={"close_value": "Won Revenue ($)", "Month": "Close Month"},
            template="plotly_white",
        )
        fig_trend.update_traces(line_width=3)
        fig_trend.update_layout(margin=dict(l=10, r=10, t=55, b=10), hovermode="x unified")
        st.plotly_chart(fig_trend, use_container_width=True)

# Chart 2: Product comparison
with col2:
    st.markdown("**2. Won Revenue by Product**")
    if won.empty:
        st.info("No Won deals are available for product revenue comparison.")
    else:
        product_summary = (
            won.groupby("product", as_index=False)
            .agg(Won_Revenue=("close_value", "sum"), Won_Deals=("opportunity_id", "count"))
            .sort_values("Won_Revenue", ascending=True)
        )
        fig_product = px.bar(
            product_summary,
            x="Won_Revenue",
            y="product",
            orientation="h",
            color="Won_Revenue",
            hover_data={"Won_Deals": True, "Won_Revenue": ":$,.0f"},
            title="Which Products Generate the Most Won Revenue?",
            labels={"Won_Revenue": "Won Revenue ($)", "product": "Product"},
            color_continuous_scale="Blues",
            template="plotly_white",
        )
        fig_product.update_layout(margin=dict(l=10, r=10, t=55, b=10), coloraxis_showscale=False)
        st.plotly_chart(fig_product, use_container_width=True)

# Chart 3: Relationship between product list price and actual deal close value
st.markdown("**3. Product Price vs. Actual Won Deal Value**")
scatter_data = won.dropna(subset=["sales_price", "close_value"]).copy()
if scatter_data.empty:
    st.info("Not enough Won deal records with both product price and close value for this relationship chart.")
else:
    fig_scatter = px.scatter(
        scatter_data,
        x="sales_price",
        y="close_value",
        color="product",
        hover_name="account",
        hover_data=["sales_agent", "regional_office", "sector", "opportunity_id"],
        size="close_value",
        size_max=22,
        trendline="ols",
        title="Does the Product List Price Relate to the Final Deal Value?",
        labels={"sales_price": "Product List Price ($)", "close_value": "Actual Won Deal Value ($)"},
        template="plotly_white",
    )
    fig_scatter.update_layout(margin=dict(l=10, r=10, t=55, b=10))
    st.plotly_chart(fig_scatter, use_container_width=True)

# Optional extra chart: regional win rate
st.markdown("**4. Win Rate by Regional Office**")
if closed.empty:
    st.info("No Won or Lost deals are available for regional win-rate comparison.")
else:
    regional_summary = (
        closed.assign(is_won=closed["deal_stage"].eq("Won"))
        .groupby("regional_office", as_index=False)
        .agg(Closed_Deals=("opportunity_id", "count"), Won_Deals=("is_won", "sum"))
    )
    regional_summary["Win_Rate"] = regional_summary["Won_Deals"] / regional_summary["Closed_Deals"] * 100
    fig_region = px.bar(
        regional_summary.sort_values("Win_Rate", ascending=False),
        x="regional_office",
        y="Win_Rate",
        text=regional_summary.sort_values("Win_Rate", ascending=False)["Win_Rate"].map(lambda x: f"{x:.1f}%"),
        title="Closed-Deal Win Rate by Region",
        labels={"regional_office": "Regional Office", "Win_Rate": "Win Rate (%)"},
        template="plotly_white",
    )
    fig_region.update_layout(margin=dict(l=10, r=10, t=55, b=10), yaxis_range=[0, 100])
    st.plotly_chart(fig_region, use_container_width=True)


# ---------------------------------------------------------
# 9. AUTOMATED BUSINESS INSIGHTS
# ---------------------------------------------------------
st.subheader("Automated Business Insights")

insight_messages = []
if not won.empty:
    best_product = won.groupby("product")["close_value"].sum().idxmax()
    best_product_revenue = won.groupby("product")["close_value"].sum().max()
    insight_messages.append(
        f"Top product by Won Revenue: **{best_product}** with **${best_product_revenue:,.0f}**."
    )

if not closed.empty:
    region_rates = (
        closed.assign(is_won=closed["deal_stage"].eq("Won"))
        .groupby("regional_office")
        .agg(closed_deals=("opportunity_id", "count"), wins=("is_won", "sum"))
    )
    region_rates = region_rates[region_rates["closed_deals"] >= 10]
    if not region_rates.empty:
        region_rates["win_rate"] = region_rates["wins"] / region_rates["closed_deals"] * 100
        lowest_region = region_rates["win_rate"].idxmin()
        lowest_rate = region_rates.loc[lowest_region, "win_rate"]
        insight_messages.append(
            f"Region to review: **{lowest_region}** has the lowest Win Rate (**{lowest_rate:.1f}%**) among regions with at least 10 closed deals."
        )

if insight_messages:
    if win_rate < win_rate_target and closed_count > 0:
        st.warning("**Attention:** The current filtered Win Rate is below the selected target.\n\n" + "\n\n".join(insight_messages))
    else:
        st.success("**Executive insight:** The current filtered Win Rate meets or exceeds the selected target.\n\n" + "\n\n".join(insight_messages))
else:
    st.info("Not enough Won or Lost opportunities in this selection to generate business insights.")


# ---------------------------------------------------------
# 10. FILTERED CSV DOWNLOAD + DATA PREVIEW
# ---------------------------------------------------------
st.subheader("Explore and Export Filtered Data")
export_df = filtered.copy()
for date_column in ["engage_date", "close_date"]:
    if date_column in export_df.columns:
        export_df[date_column] = export_df[date_column].dt.strftime("%Y-%m-%d")

csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=csv_bytes,
    file_name="maventech_filtered_opportunities.csv",
    mime="text/csv",
    use_container_width=False,
)

with st.expander("Preview filtered records"):
    st.dataframe(filtered.head(100), use_container_width=True, hide_index=True)
    st.caption(f"Previewing up to 100 rows from {len(filtered):,} filtered records.")

st.divider()
st.caption("MavenTech BI Project · Built with Streamlit, Pandas, and Plotly")
