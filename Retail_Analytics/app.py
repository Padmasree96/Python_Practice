import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Retail Analytics", layout="wide")

@st.cache_data
def load_data():
    np.random.seed(42)
    n = 500

    df = pd.DataFrame({
        "Order_ID": range(1001, 1501),
        "Date": pd.to_datetime(
            np.random.choice(
                pd.date_range("2026-01-01", periods=12, freq="MS"), n
            )
        ),
        "Product": np.random.choice(
            ["Laptop", "Mobile", "Headphones", "Chair", "Shirt"], n
        ),
        "Category": np.random.choice(
            ["Electronics", "Furniture", "Clothing"], n
        ),
        "Region": np.random.choice(
            ["North", "South", "East", "West"], n
        ),
        "Quantity": np.random.randint(1, 6, n),
        "Price": np.random.choice(
            [500, 1000, 2000, 5000, 10000], n
        )
    })

    df["Revenue"] = df["Quantity"] * df["Price"]
    df["Profit"] = df["Revenue"] * 0.20
    return df

df = load_data()

st.title("Retail Sales Analytics Dashboard")
st.caption("Business Intelligence | Sales Performance Analysis")

st.sidebar.header("Dashboard Filters")

regions = st.sidebar.multiselect(
    "Select Region", df["Region"].unique(),
    default=list(df["Region"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category", df["Category"].unique(),
    default=list(df["Category"].unique())
)

data = df[
    df["Region"].isin(regions) &
    df["Category"].isin(categories)
]

if data.empty:
    st.warning("No data found. Change your filters.")
    st.stop()

revenue = data["Revenue"].sum()
profit = data["Profit"].sum()
orders = data["Order_ID"].nunique()
aov = revenue / orders

st.subheader("Business Overview")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"₹{revenue:,.0f}")
c2.metric("Total Profit", f"₹{profit:,.0f}")
c3.metric("Total Orders", f"{orders}")
c4.metric("Average Order Value", f"₹{aov:,.0f}")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Revenue by Category")
    category = data.groupby("Category", as_index=False)["Revenue"].sum()
    fig = px.bar(category, x="Category", y="Revenue", color="Category")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Regional Performance")
    region = data.groupby("Region", as_index=False)["Revenue"].sum()
    fig = px.pie(region, names="Region", values="Revenue", hole=0.45)
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Monthly Sales Trend")
monthly = data.groupby("Date", as_index=False)["Revenue"].sum()
monthly = monthly.sort_values("Date")
fig = px.line(monthly, x="Date", y="Revenue", markers=True)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Product Performance")
product = data.groupby("Product", as_index=False).agg(
    Revenue=("Revenue", "sum"),
    Quantity=("Quantity", "sum"),
    Profit=("Profit", "sum")
)
st.dataframe(product, use_container_width=True)

st.subheader("Business Insights")

st.success(
    f"Top category: {category.loc[category['Revenue'].idxmax(), 'Category']}"
)
st.info(
    f"Top region: {region.loc[region['Revenue'].idxmax(), 'Region']}"
)

st.download_button(
    "Download Sales Report",
    data=data.to_csv(index=False),
    file_name="retail_sales_report.csv",
    mime="text/csv"
)

st.caption("Developed using Python, Pandas, Plotly and Streamlit")
