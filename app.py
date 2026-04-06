import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

# --- Page Config ---
st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")

# --- Load Data ---
@st.cache_data
def load_data():
    df = pd.read_csv("Sample - Superstore.csv", encoding="latin1")
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Year"] = df["Order Date"].dt.year
    return df

df = load_data()

# --- Load into SQLite so we can run SQL queries ---
@st.cache_data
def run_query(query):
    conn = sqlite3.connect(":memory:")
    df.to_sql("orders", conn, index=False, if_exists="replace")
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result

# --- Sidebar Filters ---
st.sidebar.title("Filters")
years = sorted(df["Year"].unique())
selected_year = st.sidebar.selectbox("Select Year", ["All"] + list(years))

if selected_year != "All":
    df = df[df["Year"] == selected_year]

# --- Title ---
st.title("📊 Superstore Sales Dashboard")
st.markdown("Analyzing sales, profit, and customer trends across regions and categories.")

# --- KPI Cards ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Sales", f"${df['Sales'].sum():,.0f}")
col2.metric("Total Profit", f"${df['Profit'].sum():,.0f}")
col3.metric("Total Orders", f"{df['Order ID'].nunique():,}")
col4.metric("Avg Discount", f"{df['Discount'].mean():.0%}")

st.markdown("---")

# --- Charts Row 1 ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Sales by Category")
    cat_sales = df.groupby("Category")["Sales"].sum().reset_index()
    fig = px.bar(cat_sales, x="Category", y="Sales", color="Category",
                 color_discrete_sequence=px.colors.qualitative.Set2)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Profit by Region")
    region_profit = df.groupby("Region")["Profit"].sum().reset_index()
    fig = px.pie(region_profit, names="Region", values="Profit",
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig, use_container_width=True)

# --- Charts Row 2 ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Monthly Sales Trend")
    df["Month"] = df["Order Date"].dt.to_period("M").astype(str)
    monthly = df.groupby("Month")["Sales"].sum().reset_index()
    fig = px.line(monthly, x="Month", y="Sales", markers=True,
                  color_discrete_sequence=["#636EFA"])
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Top 10 Sub-Categories by Sales")
    sub_sales = df.groupby("Sub-Category")["Sales"].sum().nlargest(10).reset_index()
    fig = px.bar(sub_sales, x="Sales", y="Sub-Category", orientation="h",
                 color="Sales", color_continuous_scale="Blues")
    st.plotly_chart(fig, use_container_width=True)

# --- SQL Section ---
st.markdown("---")
st.subheader("🔍 SQL Query Explorer")
st.markdown("Run SQL queries directly on the dataset. Table name is `orders`.")

default_query = "SELECT Region, SUM(Sales) as Total_Sales, SUM(Profit) as Total_Profit FROM orders GROUP BY Region ORDER BY Total_Sales DESC"
query = st.text_area("Write your SQL query here:", value=default_query, height=100)

if st.button("Run Query"):
    try:
        result = run_query(query)
        st.dataframe(result, use_container_width=True)
    except Exception as e:
        st.error(f"Query error: {e}")

# --- Raw Data ---
st.markdown("---")
with st.expander("View Raw Data"):
    st.dataframe(df, use_container_width=True)