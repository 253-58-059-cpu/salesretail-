import os

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Bangladesh Retail Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- DATA LOADING ----------------

@st.cache_data
def load_data():
    data = pd.read_csv(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "cleaned_bangladesh_retail_sales.csv"
        )
    )

    data['Order_Date'] = pd.to_datetime(
        data['Order_Date'], errors='coerce'
    )

    return data

df = load_data()

# ---------------- HEADER ----------------

st.title("🇧🇩 Bangladesh Retail Sales Analytics")
st.markdown(
    "### Interactive Business Intelligence Dashboard"
)

st.markdown("---")

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.header("Dashboard Filters")

min_date = df['Order_Date'].min().date()
max_date = df['Order_Date'].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

region_options = sorted(df['Region'].dropna().unique())
category_options = sorted(df['Category'].dropna().unique())
segment_options = sorted(
    df['Customer_Segment'].dropna().unique()
)
channel_options = sorted(
    df['Sales_Channel'].dropna().unique()
)
status_options = sorted(
    df['Order_Status'].dropna().unique()
)

selected_regions = st.sidebar.multiselect(
    "Select Region",
    region_options,
    default=region_options
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    category_options,
    default=category_options
)

selected_segments = st.sidebar.multiselect(
    "Select Customer Segment",
    segment_options,
    default=segment_options
)

selected_channels = st.sidebar.multiselect(
    "Select Sales Channel",
    channel_options,
    default=channel_options
)

selected_status = st.sidebar.multiselect(
    "Select Order Status",
    status_options,
    default=status_options
)

# ---------------- FILTER DATA ----------------

filtered_df = df.copy()

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df['Order_Date'].dt.date >= start_date) &
        (filtered_df['Order_Date'].dt.date <= end_date)
    ]
else:
    st.warning("Please select a start date and end date.")

filtered_df = filtered_df[
    (filtered_df['Region'].isin(selected_regions)) &
    (filtered_df['Category'].isin(selected_categories)) &
    (filtered_df['Customer_Segment'].isin(selected_segments)) &
    (filtered_df['Sales_Channel'].isin(selected_channels)) &
    (filtered_df['Order_Status'].isin(selected_status))
]

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# ---------------- KPI METRICS ----------------

total_sales = filtered_df['Sales_BDT'].sum()
total_profit = filtered_df['Profit_BDT'].sum()
total_cost = filtered_df['Cost_BDT'].sum()

total_orders = filtered_df['Order_ID'].nunique()
total_customers = filtered_df['Customer_ID'].nunique()

total_quantity = filtered_df['Quantity'].sum()

profit_margin = (
    (total_profit / total_sales) * 100
    if total_sales != 0 else 0
)

average_order = (
    filtered_df.groupby('Order_ID')['Sales_BDT'].sum().mean()
)

st.subheader("📌 Business Performance Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Sales", f"৳{total_sales:,.0f}")
c2.metric("Total Profit", f"৳{total_profit:,.0f}")
c3.metric("Total Orders", f"{total_orders:,}")
c4.metric("Total Customers", f"{total_customers:,}")

c5, c6, c7, c8 = st.columns(4)

c5.metric("Total Cost", f"৳{total_cost:,.0f}")
c6.metric("Quantity Sold", f"{total_quantity:,.0f}")
c7.metric("Profit Margin", f"{profit_margin:.2f}%")
c8.metric("Average Order Value", f"৳{average_order:,.2f}")

st.markdown("---")

# ---------------- SALES ANALYSIS ----------------

st.subheader("📈 Sales Analysis")

col1, col2 = st.columns(2)

with col1:

    region_sales = filtered_df.groupby(
        'Region', as_index=False
    )['Sales_BDT'].sum()

    fig = px.bar(
        region_sales,
        x='Region',
        y='Sales_BDT',
        color='Region',
        title='Sales by Region',
        template='plotly_white'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    category_sales = filtered_df.groupby(
        'Category', as_index=False
    )['Sales_BDT'].sum()

    fig = px.pie(
        category_sales,
        names='Category',
        values='Sales_BDT',
        hole=0.45,
        title='Sales by Category'
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- MONTHLY TREND ----------------

st.subheader("📅 Monthly Sales Trend")

monthly = filtered_df.copy()

monthly['Year_Month'] = (
    monthly['Order_Date'].dt.to_period('M').astype(str)
)

monthly_sales = monthly.groupby(
    'Year_Month', as_index=False
)['Sales_BDT'].sum()

col1, col2 = st.columns(2)

with col1:

    fig = px.line(
        monthly_sales,
        x='Year_Month',
        y='Sales_BDT',
        markers=True,
        title='Monthly Sales - Line Chart'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.area(
        monthly_sales,
        x='Year_Month',
        y='Sales_BDT',
        title='Monthly Sales - Area Chart'
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- PROFIT ANALYSIS ----------------

st.subheader("💰 Profit Analysis")

profit_category = filtered_df.groupby(
    'Category', as_index=False
)[['Sales_BDT', 'Profit_BDT']].sum()

col1, col2 = st.columns(2)

with col1:

    profit_long = profit_category.melt(
        id_vars='Category',
        value_vars=['Sales_BDT', 'Profit_BDT'],
        var_name='Metric',
        value_name='Amount'
    )

    fig = px.bar(
        profit_long,
        x='Category',
        y='Amount',
        color='Metric',
        barmode='group',
        title='Sales vs Profit by Category'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.scatter(
        filtered_df,
        x='Sales_BDT',
        y='Profit_BDT',
        color='Category',
        size='Quantity',
        hover_data=['Product', 'Region'],
        title='Sales vs Profit Relationship'
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- PRODUCT ANALYSIS ----------------

st.subheader("🏆 Product Performance")

top_products = filtered_df.groupby(
    'Product', as_index=False
)['Sales_BDT'].sum().nlargest(10, 'Sales_BDT')

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        top_products.sort_values('Sales_BDT'),
        x='Sales_BDT',
        y='Product',
        orientation='h',
        title='Top 10 Products by Sales'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.treemap(
        top_products,
        path=['Product'],
        values='Sales_BDT',
        title='Top 10 Products Treemap'
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- CUSTOMER ANALYSIS ----------------

st.subheader("👥 Customer Analysis")

segment_data = filtered_df.groupby(
    'Customer_Segment', as_index=False
)['Sales_BDT'].sum()

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        segment_data,
        x='Customer_Segment',
        y='Sales_BDT',
        color='Customer_Segment',
        title='Sales by Customer Segment'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.pie(
        segment_data,
        names='Customer_Segment',
        values='Sales_BDT',
        hole=0.4,
        title='Customer Segment Contribution'
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- PAYMENT ANALYSIS ----------------

st.subheader("💳 Payment Method Analysis")

payment_data = filtered_df['Payment_Method'].value_counts().reset_index()

payment_data.columns = ['Payment_Method', 'Orders']

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        payment_data,
        x='Payment_Method',
        y='Orders',
        color='Payment_Method',
        title='Payment Method - Bar Chart'
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.pie(
        payment_data,
        names='Payment_Method',
        values='Orders',
        title='Payment Method - Pie Chart'
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- ORDER STATUS ----------------

st.subheader("📦 Order Status Analysis")

status_data = filtered_df['Order_Status'].value_counts().reset_index()
status_data.columns = ['Order_Status', 'Orders']

fig = px.funnel(
    status_data,
    x='Orders',
    y='Order_Status',
    title='Order Status Analysis'
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- CHANNEL ANALYSIS ----------------

st.subheader("🛒 Sales Channel Analysis")

channel_data = filtered_df.groupby(
    'Sales_Channel', as_index=False
)['Sales_BDT'].sum()

fig = px.bar(
    channel_data,
    x='Sales_Channel',
    y='Sales_BDT',
    color='Sales_Channel',
    title='Sales by Sales Channel'
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- CORRELATION ----------------

st.subheader("🔗 Correlation Analysis")

corr = filtered_df.select_dtypes(
    include=np.number
).corr()

fig = px.imshow(
    corr,
    text_auto='.2f',
    color_continuous_scale='RdBu_r',
    aspect='auto',
    title='Correlation Heatmap'
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- DATA TABLE ----------------

st.subheader("📋 Filtered Sales Dataset")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# ---------------- DOWNLOAD ----------------

csv = filtered_df.to_csv(index=False).encode('utf-8')

st.download_button(
    label="⬇️ Download Filtered Dataset",
    data=csv,
    file_name="filtered_retail_sales.csv",
    mime="text/csv"
)

st.markdown("---")

st.caption(
    "Bangladesh Retail Sales Analytics Dashboard | "
    "Built with Python, Streamlit and Plotly"
)
