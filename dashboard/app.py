import streamlit as st

from metrics import kpis, load_data, monthly_sales, top

st.set_page_config(page_title="Sales Analytics Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def get_data():
    return load_data()


df = get_data()

st.title("📊 Sales Analytics Dashboard")
st.caption("Superstore dataset · 9,800 order lines · 2015–2018")

# ======================
# SIDEBAR FILTERS
# ======================
st.sidebar.header("Filters")
regions = sorted(df["Region"].unique())
categories = sorted(df["Category"].unique())
segments = sorted(df["Segment"].unique())
region = st.sidebar.multiselect("Region", regions, default=regions)
category = st.sidebar.multiselect("Category", categories, default=categories)
segment = st.sidebar.multiselect("Segment", segments, default=segments)
st.sidebar.info(
    "**Profit is simulated.** The source dataset has no profit column; it was generated "
    "as a random margin between −20 % and +30 % of sales (fixed seed) for demonstration only."
)

filtered = df[df["Region"].isin(region) & df["Category"].isin(category) & df["Segment"].isin(segment)]
if filtered.empty:
    st.warning("No data for the selected filters.")
    st.stop()

# ======================
# KPIs
# ======================
k = kpis(filtered)
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"${k['sales']:,.0f}")
c2.metric("Orders", f"{k['orders']:,}")
c3.metric("Avg Order Value", f"${k['avg_order_value']:,.0f}")
c4.metric("Customers", f"{k['customers']:,}")
c5.metric("Avg Days to Ship", f"{k['avg_days_to_ship']:.1f}")

st.divider()

st.subheader("📈 Monthly Sales")
st.line_chart(monthly_sales(filtered))

col_left, col_right = st.columns(2)
with col_left:
    st.subheader("🏆 Top 10 Products")
    st.bar_chart(top(filtered, "Product Name"), horizontal=True)
with col_right:
    st.subheader("🧩 Sales by Sub-Category")
    st.bar_chart(top(filtered, "Sub-Category", n=20), horizontal=True)

col_left, col_right = st.columns(2)
with col_left:
    st.subheader("🌍 Sales by Region")
    st.bar_chart(top(filtered, "Region"))
with col_right:
    st.subheader("👥 Sales by Segment")
    st.bar_chart(top(filtered, "Segment"))

st.divider()

st.subheader("💰 Profit by Category (simulated)")
st.caption("Illustrative only: profit values are randomly generated, not real business data.")
profit_category = (
    filtered.groupby("Category")[["Sales", "Profit"]].sum().assign(**{"Margin %": lambda d: 100 * d["Profit"] / d["Sales"]})
)
st.dataframe(
    profit_category.style.format({"Sales": "${:,.0f}", "Profit": "${:,.0f}", "Margin %": "{:.1f}%"}),
    width="stretch",
)

with st.expander("🔍 Raw data"):
    st.dataframe(filtered, width="stretch", hide_index=True)
    st.caption(f"{len(filtered):,} rows")
