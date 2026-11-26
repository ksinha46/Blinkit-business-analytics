import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    LongTable
)

# ------------------------------------------------------------
# Blinkit Business & Sales Analytics
# Independent portfolio project using illustrative sample data
# ------------------------------------------------------------

st.set_page_config(
    page_title="Blinkit | Business Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

YELLOW = "#F7D417"
DARK = "#202124"
MUTED = "#6B7280"
GREEN = "#16865B"
RED = "#D94841"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; }}
    .stApp {{ background: #F7F8FA; }}
    [data-testid="stSidebar"] {{ background: #202124; }}
    [data-testid="stSidebar"] * {{ color: #FFFFFF !important; }}
    .brand {{ background: {YELLOW}; color: #171717; padding: 15px 18px;
              border-radius: 12px; font-size: 23px; font-weight: 800;
              letter-spacing: -0.7px; margin-bottom: 10px; }}
    .subbrand {{ color: #C8C8C8; font-size: 11px; margin: -4px 0 20px 3px; }}
    .page-title {{ font-size: 29px; font-weight: 700; color: #202124; margin-bottom: 2px; }}
    .page-subtitle {{ color: #6B7280; font-size: 13px; margin-bottom: 20px; }}
    .metric-card {{ background: #FFFFFF; border: 1px solid #E8EAED;
                    border-radius: 12px; padding: 15px 17px; min-height: 112px; }}
    .metric-label {{ color: #69707A; font-size: 12px; font-weight: 600; }}
    .metric-value {{ color: #202124; font-size: 25px; font-weight: 700; margin-top: 7px; }}
    .metric-note {{ color: #69707A; font-size: 11px; margin-top: 5px; }}
    .section-heading {{ font-size: 17px; font-weight: 700; color: #202124; margin: 14px 0 8px; }}
    .insight {{ background: white; border: 1px solid #E8EAED; border-left: 4px solid {YELLOW};
                padding: 13px 15px; border-radius: 8px; margin: 8px 0; color: #30343B; }}
    .small-note {{ color: #747B84; font-size: 11px; }}
    div[data-testid="stDataFrame"] {{ background: white; }}
    </style>
    """,
    unsafe_allow_html=True
)

# --------------------------- DATA ---------------------------

@st.cache_data
def create_data():
    rng = np.random.default_rng(42)
    n = 6500

    cities = ["Mumbai", "Delhi", "Bengaluru", "Pune", "Hyderabad", "Chennai", "Kolkata"]
    categories = {
        "Fruits & Vegetables": ["Banana", "Tomato", "Onion", "Potato", "Apple", "Spinach"],
        "Dairy & Breakfast": ["Milk", "Curd", "Butter", "Bread", "Eggs", "Paneer"],
        "Snacks & Munchies": ["Chips", "Biscuits", "Namkeen", "Chocolate", "Popcorn"],
        "Cold Drinks": ["Water", "Soft Drink", "Juice", "Energy Drink"],
        "Atta, Rice & Dal": ["Wheat Flour", "Basmati Rice", "Toor Dal", "Moong Dal"],
        "Personal Care": ["Shampoo", "Soap", "Toothpaste", "Face Wash"],
        "Household Essentials": ["Detergent", "Dishwash Liquid", "Tissue", "Floor Cleaner"]
    }
    category_names = list(categories.keys())
    category_weights = np.array([0.22, 0.19, 0.17, 0.11, 0.14, 0.08, 0.09])
    chosen_categories = rng.choice(category_names, n, p=category_weights)

    products = [rng.choice(categories[c]) for c in chosen_categories]
    price_ranges = {
        "Fruits & Vegetables": (20, 180),
        "Dairy & Breakfast": (25, 220),
        "Snacks & Munchies": (10, 150),
        "Cold Drinks": (15, 120),
        "Atta, Rice & Dal": (40, 300),
        "Personal Care": (35, 350),
        "Household Essentials": (30, 280)
    }
    unit_prices = np.array([rng.uniform(*price_ranges[c]) for c in chosen_categories]).round(2)
    quantities = rng.choice([1, 2, 3, 4, 5], n, p=[0.48, 0.27, 0.14, 0.07, 0.04])
    dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 365, n), unit="D"
    )
    hours = rng.choice(
        np.arange(7, 24), n,
        p=np.array([2, 3, 4, 5, 6, 7, 8, 8, 7, 6, 5, 6, 8, 10, 10, 8, 7]) /
          np.array([2, 3, 4, 5, 6, 7, 8, 8, 7, 6, 5, 6, 8, 10, 10, 8, 7]).sum()
    )
    city = rng.choice(cities, n, p=[0.20, 0.19, 0.17, 0.13, 0.12, 0.11, 0.08])
    customer_ids = [f"C{v:05d}" for v in rng.integers(1, 2301, n)]
    order_ids = [f"O{v:06d}" for v in range(1, n + 1)]
    delivery_mins = np.clip(rng.normal(18.5, 5.2, n), 7, 48).round(1)
    status = rng.choice(["Delivered", "Cancelled"], n, p=[0.94, 0.06])
    stock_status = rng.choice(["In Stock", "Low Stock", "Out of Stock"], n,
                              p=[0.83, 0.13, 0.04])
    discount = rng.choice([0, 5, 10, 15, 20], n, p=[0.50, 0.18, 0.17, 0.10, 0.05])

    df = pd.DataFrame({
        "Order ID": order_ids,
        "Order Date": dates,
        "Hour": hours,
        "City": city,
        "Customer ID": customer_ids,
        "Product": products,
        "Category": chosen_categories,
        "Unit Price": unit_prices,
        "Quantity": quantities,
        "Discount %": discount,
        "Delivery Time (min)": delivery_mins,
        "Order Status": status,
        "Stock Status": stock_status
    })
    df["Gross Sales"] = df["Unit Price"] * df["Quantity"]
    df["Revenue"] = df["Gross Sales"] * (1 - df["Discount %"] / 100)
    df["Revenue"] = df["Revenue"].round(2)
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Day Type"] = np.where(df["Order Date"].dt.dayofweek >= 5, "Weekend", "Weekday")
    df["Time Slot"] = pd.cut(
        df["Hour"], bins=[6, 11, 16, 20, 24],
        labels=["Morning", "Afternoon", "Evening", "Night"], right=False
    )
    return df

data = create_data()

# ------------------------- SIDEBAR --------------------------

with st.sidebar:
    st.markdown('<div class="brand">blinkit.</div>', unsafe_allow_html=True)
    st.markdown('<div class="subbrand">BUSINESS INTELLIGENCE • PORTFOLIO PROJECT</div>',
                unsafe_allow_html=True)
    page = st.radio(
        "NAVIGATION",
        ["Executive Overview", "Sales Analytics", "Product & Inventory",
         "Customer Analytics", "Delivery Operations", "Business Insights", "About Project"],
        label_visibility="visible"
    )
    st.markdown("---")
    st.markdown("**FILTERS**")
    min_date = data["Order Date"].min().date()
    max_date = data["Order Date"].max().date()
    date_range = st.date_input(
        "Order date range", value=(min_date, max_date),
        min_value=min_date, max_value=max_date
    )
    selected_cities = st.multiselect("City", sorted(data["City"].unique()),
                                     default=sorted(data["City"].unique()))
    selected_categories = st.multiselect(
        "Category", sorted(data["Category"].unique()),
        default=sorted(data["Category"].unique())
    )
    selected_status = st.multiselect(
        "Order status", ["Delivered", "Cancelled"], default=["Delivered", "Cancelled"]
    )
    st.markdown("---")
    st.caption("Independent portfolio analysis")
    st.caption("Illustrative sample data • 2025")

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = data[
    data["Order Date"].dt.date.between(start_date, end_date)
    & data["City"].isin(selected_cities)
    & data["Category"].isin(selected_categories)
    & data["Order Status"].isin(selected_status)
].copy()

delivered = filtered[filtered["Order Status"] == "Delivered"].copy()
cancelled = filtered[filtered["Order Status"] == "Cancelled"].copy()

# ------------------------ HELPERS --------------------------

def money(value):
    return f"₹{value:,.0f}"

def metric(label, value, note="Based on selected filters"):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True
    )

def heading(title, subtitle):
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-subtitle">{subtitle}</div>', unsafe_allow_html=True)

def chart_layout(fig, height=330):
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=35, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="DM Sans, sans-serif", color=DARK, size=11),
        legend_title_text=""
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EEF0F2", zeroline=False)
    return fig

def empty_message():
    st.warning("No records match the selected filters. Try expanding the date range or filters.")

if filtered.empty:
    heading("No data for this selection", "Adjust the filters in the sidebar to continue.")
    empty_message()
    st.stop()

total_revenue = delivered["Revenue"].sum()
total_orders = filtered["Order ID"].nunique()
completed_orders = delivered["Order ID"].nunique()
aov = total_revenue / completed_orders if completed_orders else 0
customers = filtered["Customer ID"].nunique()
avg_delivery = delivered["Delivery Time (min)"].mean() if not delivered.empty else 0
cancel_rate = len(cancelled) / len(filtered) * 100 if len(filtered) else 0
repeat_customers = delivered.groupby("Customer ID")["Order ID"].nunique().gt(1).sum()
retention = repeat_customers / customers * 100 if customers else 0

# -------------------- EXECUTIVE OVERVIEW -------------------

if page == "Executive Overview":
    heading("Executive overview", "A snapshot of sales, customer activity and operational performance.")
    st.caption(f"Reporting period: {start_date:%d %b %Y} – {end_date:%d %b %Y}")

    cols = st.columns(4)
    with cols[0]: metric("NET REVENUE", money(total_revenue), "Delivered orders after discounts")
    with cols[1]: metric("TOTAL ORDERS", f"{total_orders:,}", "All selected order records")
    with cols[2]: metric("AVERAGE ORDER VALUE", money(aov), "Revenue per completed order")
    with cols[3]: metric("UNIQUE CUSTOMERS", f"{customers:,}", "Customers in selected records")

    cols = st.columns(4)
    with cols[0]: metric("AVG. DELIVERY TIME", f"{avg_delivery:.1f} min", "Delivered orders only")
    with cols[1]: metric("REPEAT CUSTOMER SHARE", f"{retention:.1f}%", "Customers with multiple delivered orders")
    with cols[2]: metric("CANCELLATION RATE", f"{cancel_rate:.1f}%", "Cancelled / all selected orders")
    with cols[3]: metric("DELIVERED ORDERS", f"{completed_orders:,}", "Orders with delivered status")

    st.markdown('<div class="section-heading">Revenue and demand</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1.55, 1])
    with c1:
        monthly = delivered.set_index("Order Date").resample("MS")["Revenue"].sum().reset_index()
        fig = px.line(monthly, x="Order Date", y="Revenue", markers=True,
                      title="Monthly net revenue", labels={"Revenue": "Revenue (₹)", "Order Date": ""})
        fig.update_traces(line_color="#D6B500", line_width=3, marker_size=7)
        st.plotly_chart(chart_layout(fig), use_container_width=True)
    with c2:
        cat = delivered.groupby("Category", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=True)
        fig = px.bar(cat, x="Revenue", y="Category", orientation="h",
                     title="Revenue by category", labels={"Revenue": "Revenue (₹)", "Category": ""})
        fig.update_traces(marker_color=YELLOW)
        st.plotly_chart(chart_layout(fig), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        city_sales = delivered.groupby("City", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
        fig = px.bar(city_sales, x="City", y="Revenue", title="Revenue by city",
                     labels={"Revenue": "Revenue (₹)", "City": ""})
        fig.update_traces(marker_color="#30343B")
        st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
    with c2:
        top_products = delivered.groupby("Product", as_index=False)["Quantity"].sum().nlargest(10, "Quantity")
        fig = px.bar(top_products.sort_values("Quantity"), x="Quantity", y="Product",
                     orientation="h", title="Top 10 products by units sold",
                     labels={"Quantity": "Units sold", "Product": ""})
        fig.update_traces(marker_color=YELLOW)
        st.plotly_chart(chart_layout(fig, 300), use_container_width=True)

# ------------------------- SALES ---------------------------

elif page == "Sales Analytics":
    heading("Sales analytics", "Understand when, where and what customers are buying.")
    c1, c2, c3 = st.columns(3)
    with c1: metric("NET SALES", money(total_revenue))
    with c2: metric("COMPLETED ORDERS", f"{completed_orders:,}")
    with c3: metric("AVERAGE ORDER VALUE", money(aov))

    c1, c2 = st.columns(2)
    with c1:
        daily = delivered.groupby("Order Date", as_index=False)["Revenue"].sum()
        fig = px.area(daily, x="Order Date", y="Revenue", title="Daily revenue trend",
                      labels={"Revenue": "Revenue (₹)", "Order Date": ""})
        fig.update_traces(line_color="#C5A900", fillcolor="rgba(247,212,23,0.25)")
        st.plotly_chart(chart_layout(fig), use_container_width=True)
    with c2:
        slot = delivered.groupby("Time Slot", observed=False, as_index=False)["Order ID"].count()
        fig = px.bar(slot, x="Time Slot", y="Order ID", title="Orders by time of day",
                     labels={"Order ID": "Orders", "Time Slot": ""})
        fig.update_traces(marker_color=YELLOW)
        st.plotly_chart(chart_layout(fig), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        day = delivered.groupby("Day Type", as_index=False)["Revenue"].sum()
        fig = px.bar(day, x="Day Type", y="Revenue", title="Weekday vs weekend revenue",
                     labels={"Revenue": "Revenue (₹)", "Day Type": ""})
        fig.update_traces(marker_color=["#343A40", YELLOW])
        st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
    with c2:
        city_aov = delivered.groupby("City", as_index=False).agg(
            Revenue=("Revenue", "sum"), Orders=("Order ID", "nunique")
        )
        city_aov["AOV"] = city_aov["Revenue"] / city_aov["Orders"].replace(0, np.nan)
        fig = px.bar(city_aov.sort_values("AOV", ascending=False), x="City", y="AOV",
                     title="Average order value by city", labels={"AOV": "AOV (₹)", "City": ""})
        fig.update_traces(marker_color="#343A40")
        st.plotly_chart(chart_layout(fig, 300), use_container_width=True)

    st.markdown('<div class="section-heading">Sales detail</div>', unsafe_allow_html=True)
    sales_table = delivered.groupby(["Category", "Product"], as_index=False).agg(
        Units_Sold=("Quantity", "sum"), Net_Revenue=("Revenue", "sum"),
        Orders=("Order ID", "nunique")
    ).sort_values("Net_Revenue", ascending=False)
    st.dataframe(sales_table, use_container_width=True, hide_index=True)

# ------------------- PRODUCT & INVENTORY -------------------

elif page == "Product & Inventory":
    heading("Product & inventory", "Review product demand, category mix and stock availability.")
    stockout_rate = (filtered["Stock Status"] == "Out of Stock").mean() * 100
    low_stock_rate = (filtered["Stock Status"] == "Low Stock").mean() * 100
    c1, c2, c3 = st.columns(3)
    with c1: metric("OUT-OF-STOCK SHARE", f"{stockout_rate:.1f}%")
    with c2: metric("LOW-STOCK SHARE", f"{low_stock_rate:.1f}%")
    with c3: metric("PRODUCTS IN DATA", f"{filtered['Product'].nunique():,}")

    c1, c2 = st.columns(2)
    with c1:
        prod = delivered.groupby("Product", as_index=False)["Quantity"].sum().nlargest(12, "Quantity")
        fig = px.bar(prod.sort_values("Quantity"), x="Quantity", y="Product", orientation="h",
                     title="Highest-volume products", labels={"Quantity": "Units", "Product": ""})
        fig.update_traces(marker_color=YELLOW)
        st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
    with c2:
        cat = delivered.groupby("Category", as_index=False)["Revenue"].sum()
        fig = px.pie(cat, names="Category", values="Revenue", hole=0.58,
                     title="Category share of net revenue")
        fig.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(chart_layout(fig, 390), use_container_width=True)

    product_table = filtered.groupby(["Category", "Product"], as_index=False).agg(
        Units_Ordered=("Quantity", "sum"),
        Revenue=("Revenue", "sum"),
        Records=("Order ID", "nunique")
    )
    stock_table = filtered.groupby(["Category", "Product", "Stock Status"], as_index=False).size()
    stock_pivot = stock_table.pivot_table(
        index=["Category", "Product"], columns="Stock Status", values="size",
        aggfunc="sum", fill_value=0
    ).reset_index()
    product_table = product_table.merge(stock_pivot, on=["Category", "Product"], how="left")
    st.markdown('<div class="section-heading">Product performance and stock status</div>', unsafe_allow_html=True)
    st.dataframe(product_table.sort_values("Revenue", ascending=False),
                 use_container_width=True, hide_index=True)

# ---------------------- CUSTOMER ANALYTICS -----------------

elif page == "Customer Analytics":
    heading("Customer analytics", "Explore customer value, repeat behaviour and purchasing patterns.")
    customer_orders = delivered.groupby("Customer ID").agg(
        Orders=("Order ID", "nunique"), Spend=("Revenue", "sum")
    ).reset_index()
    repeat_count = int((customer_orders["Orders"] > 1).sum())
    one_time_count = int((customer_orders["Orders"] == 1).sum())
    avg_spend = customer_orders["Spend"].mean() if not customer_orders.empty else 0

    c1, c2, c3 = st.columns(3)
    with c1: metric("ACTIVE CUSTOMERS", f"{len(customer_orders):,}")
    with c2: metric("REPEAT CUSTOMERS", f"{repeat_count:,}")
    with c3: metric("AVG. SPEND / CUSTOMER", money(avg_spend))

    c1, c2 = st.columns(2)
    with c1:
        segment = pd.DataFrame({
            "Customer Type": ["One-time", "Repeat"],
            "Customers": [one_time_count, repeat_count]
        })
        fig = px.pie(segment, names="Customer Type", values="Customers", hole=0.58,
                     title="Customer purchase frequency")
        fig.update_traces(textposition="inside", textinfo="percent+label",
                          marker_colors=["#AEB4BC", YELLOW])
        st.plotly_chart(chart_layout(fig, 340), use_container_width=True)
    with c2:
        city_customers = delivered.groupby("City")["Customer ID"].nunique().reset_index(name="Customers")
        fig = px.bar(city_customers.sort_values("Customers", ascending=False),
                     x="City", y="Customers", title="Unique customers by city")
        fig.update_traces(marker_color="#343A40")
        st.plotly_chart(chart_layout(fig, 340), use_container_width=True)

    st.markdown('<div class="section-heading">Customer value segments</div>', unsafe_allow_html=True)
    if not customer_orders.empty:
        q1 = customer_orders["Spend"].quantile(0.33)
        q2 = customer_orders["Spend"].quantile(0.67)
        customer_orders["Spend Segment"] = pd.cut(
            customer_orders["Spend"], [-np.inf, q1, q2, np.inf],
            labels=["Lower spend", "Mid spend", "Higher spend"], duplicates="drop"
        )
        seg = customer_orders.groupby("Spend Segment", observed=False, as_index=False).agg(
            Customers=("Customer ID", "count"), Revenue=("Spend", "sum")
        )
        st.dataframe(seg, use_container_width=True, hide_index=True)
    st.caption("Repeat customer means a customer with more than one delivered order in the selected period.")

# -------------------- DELIVERY OPERATIONS ------------------

elif page == "Delivery Operations":
    heading("Delivery operations", "Monitor fulfilment speed, delays and cancellation patterns.")
    on_time = (delivered["Delivery Time (min)"] <= 20).mean() * 100 if not delivered.empty else 0
    delayed = int((delivered["Delivery Time (min)"] > 30).sum())
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric("AVG. DELIVERY", f"{avg_delivery:.1f} min")
    with c2: metric("WITHIN 20 MIN", f"{on_time:.1f}%")
    with c3: metric("OVER 30 MIN", f"{delayed:,} orders")
    with c4: metric("CANCELLATION RATE", f"{cancel_rate:.1f}%")

    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(delivered, x="Delivery Time (min)", nbins=25,
                           title="Distribution of delivery times",
                           labels={"Delivery Time (min)": "Delivery time (minutes)"})
        fig.update_traces(marker_color=YELLOW)
        st.plotly_chart(chart_layout(fig), use_container_width=True)
    with c2:
        city_delivery = delivered.groupby("City", as_index=False)["Delivery Time (min)"].mean()
        city_delivery = city_delivery.sort_values("Delivery Time (min)", ascending=False)
        fig = px.bar(city_delivery, x="City", y="Delivery Time (min)",
                     title="Average delivery time by city",
                     labels={"Delivery Time (min)": "Minutes", "City": ""})
        fig.update_traces(marker_color="#343A40")
        st.plotly_chart(chart_layout(fig), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        status_counts = filtered["Order Status"].value_counts().rename_axis("Status").reset_index(name="Orders")
        fig = px.pie(status_counts, names="Status", values="Orders", hole=0.58,
                     title="Order status mix", color="Status",
                     color_discrete_map={"Delivered": GREEN, "Cancelled": RED})
        st.plotly_chart(chart_layout(fig, 310), use_container_width=True)
    with c2:
        hourly = delivered.groupby("Hour", as_index=False)["Order ID"].count()
        fig = px.line(hourly, x="Hour", y="Order ID", markers=True,
                      title="Delivered orders by hour",
                      labels={"Order ID": "Orders", "Hour": "Hour of day"})
        fig.update_traces(line_color="#C5A900", line_width=3)
        st.plotly_chart(chart_layout(fig, 310), use_container_width=True)

    st.markdown('<div class="section-heading">City-level operations</div>', unsafe_allow_html=True)
    city_ops = delivered.groupby("City", as_index=False).agg(
        Delivered_Orders=("Order ID", "nunique"),
        Avg_Delivery_Min=("Delivery Time (min)", "mean"),
        Net_Revenue=("Revenue", "sum")
    ).round(2)
    st.dataframe(city_ops.sort_values("Avg_Delivery_Min", ascending=False),
                 use_container_width=True, hide_index=True)

# ---------------------- BUSINESS INSIGHTS ------------------

elif page == "Business Insights":
    heading("Business insights", "Observations from the selected data, with practical areas to investigate.")

    if delivered.empty:
        st.info("No delivered orders in the current selection. Expand your filters to generate insights.")
    else:
        category_revenue = delivered.groupby("Category")["Revenue"].sum().sort_values(ascending=False)
        city_orders = delivered.groupby("City")["Order ID"].nunique().sort_values(ascending=False)
        product_units = delivered.groupby("Product")["Quantity"].sum().sort_values(ascending=False)
        peak_hour = int(delivered["Hour"].value_counts().idxmax())
        slow_city = delivered.groupby("City")["Delivery Time (min)"].mean().sort_values(ascending=False)
        best_category = category_revenue.index[0]
        best_city = city_orders.index[0]
        best_product = product_units.index[0]
        worst_delivery_city = slow_city.index[0]
        top_share = category_revenue.iloc[0] / category_revenue.sum() * 100 if category_revenue.sum() else 0

        insights = [
            f"<b>{best_category}</b> is the highest-revenue category in the selected data, contributing {top_share:.1f}% of delivered revenue. Review its availability and promotion performance.",
            f"<b>{best_city}</b> has the highest number of delivered orders ({city_orders.iloc[0]:,}). Compare its order mix and delivery performance with other cities before allocating more capacity.",
            f"<b>{best_product}</b> has the highest unit sales. Check whether its stock levels are sufficient during high-demand periods.",
            f"Order volume peaks at approximately <b>{peak_hour}:00</b>. Staffing and inventory plans can be reviewed around this period.",
            f"<b>{worst_delivery_city}</b> has the longest average delivery time ({slow_city.iloc[0]:.1f} minutes). Investigate distance, order density and fulfilment capacity.",
            f"The selected-period cancellation rate is <b>{cancel_rate:.1f}%</b>. Review cancellation reasons before deciding on corrective actions."
        ]
        for item in insights:
            st.markdown(f'<div class="insight">{item}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-heading">Suggested business actions</div>', unsafe_allow_html=True)
        actions = [
            "Prioritise replenishment for high-volume products and categories with frequent low-stock or out-of-stock records.",
            "Compare city-level delivery times with order density to identify where fulfilment capacity may need adjustment.",
            "Plan promotional activity around categories with strong demand, while monitoring margin impact.",
            "Use peak-hour order patterns to review staffing and inventory readiness.",
            "Track repeat purchase behaviour over longer periods to understand customer loyalty more reliably.",
            "Review cancellation reasons by city, time and product before changing operational processes."
        ]
        for i, action in enumerate(actions, 1):
            st.markdown(f"**{i}.** {action}")

        st.caption("These are exploratory observations from illustrative data, not verified findings about Blinkit's actual operations.")


# ------------------------- ABOUT PROJECT --------------------

elif page == "About Project":
    heading("About this project", "Project context, analytical approach and data limitations.")
    st.markdown(
        """
        <div class="insight">
        <b>Project:</b> Blinkit Business & Sales Performance Analytics<br>
        <b>Developed by:</b> Kusum Sinha<br>
        <b>Role:</b> Data Analyst Portfolio Project<br>
        <b>Tools:</b> Python, Pandas, NumPy, Plotly and Streamlit
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown('<div class="section-heading">Project objective</div>', unsafe_allow_html=True)
    st.write(
        "Explore how a quick-commerce business can monitor sales, product demand, "
        "customer activity and delivery operations through one interactive dashboard."
    )

    st.markdown('<div class="section-heading">Data methodology</div>', unsafe_allow_html=True)
    st.write(
        "This portfolio version uses a reproducible synthetic dataset generated with "
        "Python and NumPy. It contains 6,500 illustrative order records for 2025, "
        "with sample Indian cities, grocery categories, products, order values, "
        "discounts, customer identifiers, order status, stock status and delivery durations."
    )
    st.write(
        "Pandas prepares and aggregates the data. KPI values are calculated from the "
        "selected records; Plotly creates interactive charts; Streamlit provides the "
        "dashboard interface, filters and CSV export."
    )

    st.markdown('<div class="section-heading">Metric definitions</div>', unsafe_allow_html=True)
    definitions = pd.DataFrame([
        ["Net revenue", "Sum of revenue for delivered orders after illustrative discounts."],
        ["Total orders", "Distinct order IDs in selected records, including cancellations."],
        ["Average order value", "Delivered-order revenue divided by distinct delivered orders."],
        ["Cancellation rate", "Cancelled order records divided by all selected order records."],
        ["Repeat-customer share", "Customers with more than one delivered order divided by unique customers in selected records."],
        ["Average delivery time", "Mean delivery duration for delivered orders only."],
        ["Out-of-stock share", "Records marked Out of Stock divided by all selected records."]
    ], columns=["Metric", "Definition"])
    st.dataframe(definitions, use_container_width=True, hide_index=True)

    st.markdown('<div class="section-heading">Key findings for the current filters</div>', unsafe_allow_html=True)
    if not delivered.empty:
        best_cat = delivered.groupby("Category")["Revenue"].sum().idxmax()
        best_city = delivered.groupby("City")["Order ID"].nunique().idxmax()
        best_product = delivered.groupby("Product")["Quantity"].sum().idxmax()
        peak_hour = int(delivered["Hour"].value_counts().idxmax())
        slow_city = delivered.groupby("City")["Delivery Time (min)"].mean().idxmax()
        findings = [
            f"Highest-revenue category: {best_cat}.",
            f"City with the most delivered orders: {best_city}.",
            f"Product with the highest units sold: {best_product}.",
            f"Peak order hour: approximately {peak_hour}:00.",
            f"City with the highest average delivery duration: {slow_city}."
        ]
        for finding in findings:
            st.markdown(f'<div class="insight">{finding}</div>', unsafe_allow_html=True)
    else:
        st.info("No delivered orders are available for the current filters.")

    st.markdown('<div class="section-heading">Limitations and responsible use</div>', unsafe_allow_html=True)
    st.warning(
        "This is an independent portfolio project. The dataset is synthetic and "
        "does not contain Blinkit's actual internal sales, customer, inventory or "
        "delivery data. Results are illustrative and must not be presented as verified "
        "findings about Blinkit's real business performance."
    )
    st.write(
        "The sample data is for demonstration, not operational decisions. A real "
        "business analysis would require validated company data, agreed metric "
        "definitions, data-quality checks and appropriate privacy controls."
    )

# ---------------------- PDF REPORT DOWNLOAD ------------------

def create_pdf_report():

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#202124"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#666666"),
        alignment=TA_CENTER,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#202124"),
        spaceBefore=12,
        spaceAfter=7
    )

    story = []

    # Report title
    story.append(
        Paragraph(
            "Blinkit Business &amp; Sales Analytics Report",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Independent Data Analyst Portfolio Project | 2025",
            subtitle_style
        )
    )

    # Reporting period
    story.append(
        Paragraph(
            f"<b>Reporting Period:</b> {start_date:%d %b %Y} "
            f"to {end_date:%d %b %Y}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 10))

    # Selected filters
    story.append(Paragraph("Selected Filters", heading_style))

    filter_data = [
        ["Filter", "Selected Values"],
        ["Cities", ", ".join(selected_cities) or "None"],
        ["Categories", ", ".join(selected_categories) or "None"],
        ["Order Status", ", ".join(selected_status) or "None"]
    ]

    filter_table = Table(filter_data, colWidths=[100, 550])

    filter_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F7D417")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#202124")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(filter_table)

    # KPI calculations
    story.append(Paragraph("Executive Summary", heading_style))

    kpi_data = [
        ["Metric", "Value", "Metric", "Value"],
        ["Net Revenue", f"Rs. {total_revenue:,.2f}",
         "Total Orders", f"{total_orders:,}"],

        ["Average Order Value", f"Rs. {aov:,.2f}",
         "Unique Customers", f"{customers:,}"],

        ["Average Delivery Time", f"{avg_delivery:.1f} min",
         "Cancellation Rate", f"{cancel_rate:.1f}%"],

        ["Repeat Customer Share", f"{retention:.1f}%",
         "Delivered Orders", f"{completed_orders:,}"]
    ]

    kpi_table = Table(
        kpi_data,
        colWidths=[150, 170, 150, 170]
    )

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#202124")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F8FA")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(kpi_table)

    # Category-wise revenue
    story.append(Paragraph("Revenue by Category", heading_style))

    category_summary = (
        delivered.groupby("Category", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    category_data = [["Category", "Net Revenue (Rs.)"]]

    for _, row in category_summary.iterrows():
        category_data.append([
            str(row["Category"]),
            f"{row['Revenue']:,.2f}"
        ])

    category_table = Table(category_data, colWidths=[300, 180])

    category_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F7D417")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(category_table)

    # City-wise performance
    story.append(Paragraph("City-wise Performance", heading_style))

    city_summary = (
        delivered.groupby("City", as_index=False)
        .agg(
            Orders=("Order ID", "nunique"),
            Revenue=("Revenue", "sum"),
            Avg_Delivery=("Delivery Time (min)", "mean")
        )
        .sort_values("Revenue", ascending=False)
    )

    city_data = [
        ["City", "Delivered Orders", "Revenue (Rs.)", "Avg Delivery (min)"]
    ]

    for _, row in city_summary.iterrows():
        city_data.append([
            str(row["City"]),
            f"{row['Orders']:,}",
            f"{row['Revenue']:,.2f}",
            f"{row['Avg_Delivery']:.1f}"
        ])

    city_table = Table(
        city_data,
        colWidths=[140, 130, 180, 150]
    )

    city_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#202124")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(city_table)

    # Detailed filtered records
    story.append(Paragraph("Detailed Order Records", heading_style))

    detail_columns = [
        "Order ID",
        "Order Date",
        "City",
        "Product",
        "Category",
        "Quantity",
        "Unit Price",
        "Discount %",
        "Revenue",
        "Order Status"
    ]

    detail_data = [[
        "Order ID", "Date", "City", "Product", "Category",
        "Qty", "Price", "Disc.", "Revenue", "Status"
    ]]

    for _, row in filtered[detail_columns].iterrows():
        detail_data.append([
            str(row["Order ID"]),
            row["Order Date"].strftime("%d-%m-%Y"),
            str(row["City"]),
            str(row["Product"]),
            str(row["Category"]),
            str(row["Quantity"]),
            f"{row['Unit Price']:.2f}",
            f"{row['Discount %']}%",
            f"{row['Revenue']:.2f}",
            str(row["Order Status"])
        ])

    detail_table = LongTable(
        detail_data,
        colWidths=[52, 60, 58, 90, 100, 30, 52, 40, 60, 58],
        repeatRows=1
    )

    detail_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#202124")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#CCCCCC")),
        ("FONTSIZE", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F4F5F7")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4)
    ]))

    story.append(detail_table)

    # Disclaimer
    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "<b>Data Disclaimer:</b> This is an independent portfolio "
            "project using synthetic illustrative data. It does not "
            "represent Blinkit's actual internal business data or "
            "verified company performance.",
            styles["Normal"]
        )
    )

    doc.build(story)

    buffer.seek(0)
    return buffer.getvalue()


# ---------------------- DOWNLOAD / FOOTER ------------------

st.markdown("---")

left, right = st.columns([3, 1])

with left:
    st.markdown(
        '<div class="small-note">Independent portfolio project • '
        'Illustrative synthetic dataset • '
        'Not affiliated with or endorsed by Blinkit.</div>',
        unsafe_allow_html=True
    )

with right:
    pdf_bytes = create_pdf_report()

    st.download_button(
        label="Download PDF Report",
        data=pdf_bytes,
        file_name="blinkit_business_analytics_report.pdf",
        mime="application/pdf",
        use_container_width=True
    )
