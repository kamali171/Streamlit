
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Superstore Analytics",
    page_icon="🛒",
    layout="wide"
)

# ==========================================
# 2. CUSTOM DASHBOARD STYLE
# ==========================================

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)

st.title("🛒 SUPERSTORE ANALYTICS DASHBOARD")
st.caption("Business Intelligence | Sales | Profit | Customer Analysis")

# ==========================================
# 3. DATASET LOADING
# ==========================================

file_path = r"C:\Users\Ragul Kannan\Downloads\Sample - Superstore.csv"

@st.cache_data
def load_data(path):
    data = pd.read_csv(path, encoding="latin1")
    data["Order Date"] = pd.to_datetime(data["Order Date"], errors="coerce")
    return data

if "data_loaded" not in st.session_state:
    st.session_state.data_loaded = False

if st.button("📂 LOAD DATASET", type="primary"):
    st.session_state.data_loaded = True

if not st.session_state.data_loaded:
    st.info("Click LOAD DATASET to start exploring your Superstore data.")
    st.stop()

try:
    df = load_data(file_path)
except FileNotFoundError:
    st.error("CSV file not found. Please check the file path.")
    st.stop()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

st.success("Dataset loaded successfully!")

# ==========================================
# 4. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🎛️ Dashboard Filters")

categories = st.sidebar.multiselect(
    "Select Category",
    df["Category"].dropna().unique(),
    default=list(df["Category"].dropna().unique())
)

regions = st.sidebar.multiselect(
    "Select Region",
    df["Region"].dropna().unique(),
    default=list(df["Region"].dropna().unique())
)

segments = st.sidebar.multiselect(
    "Select Customer Segment",
    df["Segment"].dropna().unique(),
    default=list(df["Segment"].dropna().unique())
)

filtered_df = df[
    df["Category"].isin(categories)
    & df["Region"].isin(regions)
    & df["Segment"].isin(segments)
].copy()

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# ==========================================
# 5. KPI CARDS
# ==========================================

st.subheader("📌 Business Overview")

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
total_quantity = filtered_df["Quantity"].sum()

c1, c2, c3, c4 = st.columns(4)

c1.metric("💰 Total Sales", f"${total_sales:,.2f}")
c2.metric("📈 Total Profit", f"${total_profit:,.2f}")
c3.metric("📦 Total Orders", f"{total_orders:,}")
c4.metric("🛍️ Quantity Sold", f"{total_quantity:,}")

st.divider()

# ==========================================
# 6. PREPARE CHART DATA
# ==========================================

category_sales = filtered_df.groupby("Category", as_index=False)["Sales"].sum()
region_sales = filtered_df.groupby("Region", as_index=False)["Sales"].sum()
segment_sales = filtered_df.groupby("Segment", as_index=False)["Sales"].sum()
category_profit = filtered_df.groupby("Category", as_index=False)["Profit"].sum()

# ==========================================
# 7. SALES BY CATEGORY - BAR CHART
# ==========================================

st.subheader("📊 Sales Analysis")

col1, col2 = st.columns(2)

with col1:
    fig1 = px.bar(
        category_sales,
        x="Category",
        y="Sales",
        color="Category",
        title="Sales by Category",
        text_auto=".2s"
    )
    fig1.update_layout(height=400)
    st.plotly_chart(fig1, use_container_width=True)

# ==========================================
# 8. SALES BY REGION - HORIZONTAL BAR
# ==========================================

with col2:
    fig2 = px.bar(
        region_sales,
        x="Sales",
        y="Region",
        orientation="h",
        color="Region",
        title="Sales by Region",
        text_auto=".2s"
    )
    fig2.update_layout(height=400)
    st.plotly_chart(fig2, use_container_width=True)

# ==========================================
# 9. PIE CHART
# ==========================================

col1, col2 = st.columns(2)

with col1:
    fig3 = px.pie(
        category_sales,
        names="Category",
        values="Sales",
        title="Category Sales Distribution",
        hole=0
    )
    fig3.update_layout(height=400)
    st.plotly_chart(fig3, use_container_width=True)

# ==========================================
# 10. DONUT CHART
# ==========================================

with col2:
    fig4 = px.pie(
        region_sales,
        names="Region",
        values="Sales",
        title="Regional Sales Distribution",
        hole=0.55
    )
    fig4.update_layout(height=400)
    st.plotly_chart(fig4, use_container_width=True)

# ==========================================
# 11. FUNNEL CHART
# ==========================================

st.subheader("🔻 Customer Segment Analysis")

fig5 = px.funnel(
    segment_sales.sort_values("Sales", ascending=False),
    x="Sales",
    y="Segment",
    title="Sales by Customer Segment"
)
fig5.update_layout(height=400)
st.plotly_chart(fig5, use_container_width=True)

# ==========================================
# 12. MONTHLY SALES LINE CHART
# ==========================================

st.subheader("📅 Monthly Performance")

monthly_sales = (
    filtered_df.dropna(subset=["Order Date"])
    .groupby(filtered_df.dropna(subset=["Order Date"])["Order Date"].dt.to_period("M"))["Sales"]
    .sum()
    .reset_index()
)

monthly_sales.columns = ["Month", "Sales"]
monthly_sales["Month"] = monthly_sales["Month"].astype(str)

col1, col2 = st.columns(2)

with col1:
    fig6 = px.line(
        monthly_sales,
        x="Month",
        y="Sales",
        markers=True,
        title="Monthly Sales Trend"
    )
    fig6.update_layout(height=400)
    st.plotly_chart(fig6, use_container_width=True)

# ==========================================
# 13. AREA CHART
# ==========================================

with col2:
    fig7 = px.area(
        monthly_sales,
        x="Month",
        y="Sales",
        title="Monthly Sales Area Analysis"
    )
    fig7.update_layout(height=400)
    st.plotly_chart(fig7, use_container_width=True)

# ==========================================
# 14. PROFIT ANALYSIS
# ==========================================

st.subheader("💵 Profit Analysis")

col1, col2 = st.columns(2)

with col1:
    fig8 = px.bar(
        category_profit,
        x="Category",
        y="Profit",
        color="Category",
        title="Profit by Category",
        text_auto=".2s"
    )
    fig8.update_layout(height=400)
    st.plotly_chart(fig8, use_container_width=True)

# ==========================================
# 15. TREEMAP
# ==========================================

with col2:
    fig9 = px.treemap(
        filtered_df,
        path=["Category", "Sub-Category"],
        values="Sales",
        title="Sales Treemap"
    )
    fig9.update_layout(height=400)
    st.plotly_chart(fig9, use_container_width=True)

# ==========================================
# 16. SCATTER PLOT
# ==========================================

st.subheader("🔍 Sales and Profit Relationship")

fig10 = px.scatter(
    filtered_df.sample(min(1500, len(filtered_df)), random_state=42),
    x="Sales",
    y="Profit",
    color="Category",
    size="Quantity",
    hover_data=["Product Name"],
    title="Sales vs Profit",
    opacity=0.7
)
fig10.update_layout(height=500)
st.plotly_chart(fig10, use_container_width=True)

# ==========================================
# 17. HISTOGRAM
# ==========================================

st.subheader("📉 Sales Distribution")

fig11 = px.histogram(
    filtered_df,
    x="Sales",
    color="Category",
    nbins=30,
    title="Distribution of Sales"
)
fig11.update_layout(height=450)
st.plotly_chart(fig11, use_container_width=True)

# ==========================================
# 18. SHIP MODE DONUT
# ==========================================

st.subheader("🚚 Shipping Analysis")

ship_data = filtered_df.groupby("Ship Mode", as_index=False)["Sales"].sum()

col1, col2 = st.columns(2)

with col1:
    fig12 = px.pie(
        ship_data,
        names="Ship Mode",
        values="Sales",
        hole=0.5,
        title="Sales by Ship Mode"
    )
    fig12.update_layout(height=400)
    st.plotly_chart(fig12, use_container_width=True)

# ==========================================
# 19. SUB-CATEGORY ANALYSIS
# ==========================================

with col2:
    subcategory_sales = (
        filtered_df.groupby("Sub-Category", as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=False)
        .head(10)
    )

    fig13 = px.bar(
        subcategory_sales,
        x="Sales",
        y="Sub-Category",
        orientation="h",
        title="Top 10 Sub-Categories by Sales",
        color="Sales"
    )
    fig13.update_layout(height=400)
    st.plotly_chart(fig13, use_container_width=True)

# ==========================================
# 20. HEATMAP
# ==========================================

st.subheader("🔥 Regional Category Sales Heatmap")

heatmap_data = filtered_df.pivot_table(
    index="Region",
    columns="Category",
    values="Sales",
    aggfunc="sum",
    fill_value=0
)

fig14 = px.imshow(
    heatmap_data,
    text_auto=".2s",
    aspect="auto",
    color_continuous_scale="Blues",
    title="Region vs Category Sales"
)
fig14.update_layout(height=450)
st.plotly_chart(fig14, use_container_width=True)

# ==========================================
# 21. DATA TABLE
# ==========================================

st.subheader("📋 Filtered Dataset")
st.dataframe(filtered_df, use_container_width=True)

# Download filtered data
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "⬇️ Download Filtered Dataset",
    data=csv_data,
    file_name="filtered_superstore.csv",
    mime="text/csv"
)

st.success("Superstore Analytics Dashboard Completed!")
