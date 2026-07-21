import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="SmartAnalytics | Analytics", page_icon="📊", layout="wide")

st.title("📊 SmartAnalytics - Advanced Analytics")
st.markdown("---")

# ---------------------------------------------------------------------------
# Guard: make sure a dataset has been uploaded before anything else runs
# ---------------------------------------------------------------------------
if "df" not in st.session_state:
    st.warning("Please upload a dataset from the Dashboard page first.")
    st.stop()

df = st.session_state["df"].copy()

# Resolve a couple of column names that vary between sample datasets
product_col = "Product Name" if "Product Name" in df.columns else (
    "Product" if "Product" in df.columns else None
)
customer_col = "Customer Name" if "Customer Name" in df.columns else (
    "Customer" if "Customer" in df.columns else None
)

has = lambda *cols: all(c in df.columns for c in cols)  # small helper

# ===========================================================================
# 1. EXECUTIVE BUSINESS INSIGHTS
# ===========================================================================
st.subheader("📊 Executive Business Insights")

col1, col2, col3, col4 = st.columns(4)

if has("Region", "Sales"):
    best_region = df.groupby("Region")["Sales"].sum().idxmax()
    col1.success(f"🏆 Best Region\n\n{best_region}")

if has("Category", "Sales"):
    best_category = df.groupby("Category")["Sales"].sum().idxmax()
    col2.info(f"📦 Best Category\n\n{best_category}")

if customer_col and has("Sales") and customer_col in df.columns:
    top_customer = df.groupby(customer_col)["Sales"].sum().idxmax()
    col3.success(f"👤 Top Customer\n\n{top_customer}")

if has("Sales", "Profit"):
    margin = (df["Profit"].sum() / df["Sales"].sum()) * 100 if df["Sales"].sum() else 0
    col4.info(f"💰 Profit Margin\n\n{margin:.2f}%")

col5, col6, col7, col8 = st.columns(4)

if has("Region", "Sales"):
    worst_region = df.groupby("Region")["Sales"].sum().idxmin()
    col5.warning(f"📉 Worst Region\n\n{worst_region}")

if has("Category", "Sales"):
    worst_category = df.groupby("Category")["Sales"].sum().idxmin()
    col6.warning(f"📦 Worst Category\n\n{worst_category}")

if product_col and has("Sales") and product_col in df.columns:
    top_product = df.groupby(product_col)["Sales"].sum().idxmax()
    col7.success(f"⭐ Top Product\n\n{top_product}")

if "Order Date" in df.columns and has("Sales"):
    temp = df.copy()
    temp["Order Date"] = pd.to_datetime(temp["Order Date"], errors="coerce")
    temp = temp.dropna(subset=["Order Date"])
    monthly = temp.groupby(temp["Order Date"].dt.to_period("M"))["Sales"].sum()
    if len(monthly) > 0:
        best_month = monthly.idxmax()
        col8.info(f"📅 Highest Sales Month\n\n{best_month}")

col9, _, _, _ = st.columns(4)
if "Discount" in df.columns:
    col9.warning(f"🎯 Avg Discount\n\n{df['Discount'].mean()*100:.2f}%")

st.markdown("---")

c1, c2, c3, c4 = st.columns(4)
if "Sales" in df.columns:
    c1.metric("Total Sales", f"${df['Sales'].sum():,.0f}")
if "Profit" in df.columns:
    c2.metric("Total Profit", f"${df['Profit'].sum():,.0f}")
c3.metric("Orders", len(df))
if customer_col:
    c4.metric("Customers", df[customer_col].nunique())

st.markdown("---")

# ===========================================================================
# Tabs for the remaining 11 analytics sections
# ===========================================================================
tabs = st.tabs([
    "💹 Revenue", "💰 Profit", "👤 Customer", "📦 Product", "🌍 Regional",
    "🎯 Discount", "📐 Statistical", "🔮 Forecasting", "📈 Pareto",
    "🔤 ABC", "🧬 RFM",
])

# ---------------------------------------------------------------------------
# 2. REVENUE ANALYTICS
# ---------------------------------------------------------------------------
with tabs[0]:
    st.header("💹 Revenue Analytics")
    if has("Order Date", "Sales"):
        d = df.copy()
        d["Order Date"] = pd.to_datetime(d["Order Date"], errors="coerce")
        d = d.dropna(subset=["Order Date"])

        # Monthly revenue
        m = d.groupby(d["Order Date"].dt.to_period("M"))["Sales"].sum().reset_index()
        m["Order Date"] = m["Order Date"].dt.to_timestamp()
        st.subheader("Monthly Revenue")
        st.plotly_chart(px.line(m, x="Order Date", y="Sales", markers=True), use_container_width=True, key="chart_1")

        # Quarterly revenue
        q = d.groupby(d["Order Date"].dt.to_period("Q"))["Sales"].sum().reset_index()
        q["Order Date"] = q["Order Date"].astype(str)
        st.subheader("Quarterly Revenue")
        st.plotly_chart(px.bar(q, x="Order Date", y="Sales"), use_container_width=True, key="chart_2")

        # Yearly revenue
        y = d.groupby(d["Order Date"].dt.year)["Sales"].sum().reset_index()
        y.columns = ["Year", "Sales"]
        st.subheader("Yearly Revenue")
        st.plotly_chart(px.bar(y, x="Year", y="Sales"), use_container_width=True, key="chart_3")

        # Revenue growth %
        m = m.sort_values("Order Date")
        m["Growth %"] = m["Sales"].pct_change() * 100
        st.subheader("Revenue Growth %")
        st.plotly_chart(px.bar(m, x="Order Date", y="Growth %"), use_container_width=True, key="chart_4")

        # Revenue trend (with rolling average)
        m["Rolling Avg (3M)"] = m["Sales"].rolling(3, min_periods=1).mean()
        st.subheader("Revenue Trend & Rolling Average")
        trend_fig = px.line(m, x="Order Date", y=["Sales", "Rolling Avg (3M)"], markers=True)
        st.plotly_chart(trend_fig, use_container_width=True, key="chart_5")

        # Simple sales forecast (linear trend, next 3 months)
        st.subheader("Sales Forecast (next 3 months)")
        if len(m) >= 2:
            x = np.arange(len(m))
            coeffs = np.polyfit(x, m["Sales"], 1)
            future_x = np.arange(len(m), len(m) + 3)
            future_sales = np.polyval(coeffs, future_x)
            future_dates = pd.date_range(m["Order Date"].iloc[-1], periods=4, freq="MS")[1:]
            hist = pd.DataFrame({"Order Date": m["Order Date"], "Sales": m["Sales"], "Type": "Actual"})
            fut = pd.DataFrame({"Order Date": future_dates, "Sales": future_sales, "Type": "Forecast"})
            combo = pd.concat([hist, fut], ignore_index=True)
            st.plotly_chart(px.line(combo, x="Order Date", y="Sales", color="Type", markers=True), use_container_width=True, key="chart_6")
        else:
            st.info("Not enough monthly data points to forecast.")
    else:
        st.info("Requires 'Order Date' and 'Sales' columns.")

# ---------------------------------------------------------------------------
# 3. PROFIT ANALYTICS
# ---------------------------------------------------------------------------
with tabs[1]:
    st.header("💰 Profit Analytics")
    if "Profit" not in df.columns:
        st.info("Requires a 'Profit' column.")
    else:
        if "Region" in df.columns:
            st.subheader("Profit by Region")
            r = df.groupby("Region", as_index=False)["Profit"].sum()
            st.plotly_chart(px.bar(r, x="Region", y="Profit"), use_container_width=True, key="chart_7")

        if "Category" in df.columns:
            st.subheader("Profit by Category")
            c = df.groupby("Category", as_index=False)["Profit"].sum()
            st.plotly_chart(px.pie(c, names="Category", values="Profit", hole=0.5), use_container_width=True, key="chart_8")

        if "Segment" in df.columns:
            st.subheader("Profit by Segment")
            s = df.groupby("Segment", as_index=False)["Profit"].sum()
            st.plotly_chart(px.bar(s, x="Segment", y="Profit"), use_container_width=True, key="chart_9")

        if product_col:
            st.subheader("Loss Making Products")
            p = df.groupby(product_col, as_index=False)["Profit"].sum()
            loss = p[p["Profit"] < 0].sort_values("Profit")
            if len(loss) > 0:
                st.plotly_chart(px.bar(loss.head(15), x="Profit", y=product_col, orientation="h"), use_container_width=True, key="chart_10")
            else:
                st.success("No loss making products found. 🎉")

        if "Sales" in df.columns:
            st.subheader("Profit Margin")
            margin = (df["Profit"].sum() / df["Sales"].sum()) * 100 if df["Sales"].sum() else 0
            st.metric("Overall Profit Margin", f"{margin:.2f}%")

        st.subheader("Profit Distribution")
        st.plotly_chart(px.histogram(df, x="Profit", nbins=40), use_container_width=True, key="chart_11")

# ---------------------------------------------------------------------------
# 4. CUSTOMER ANALYTICS
# ---------------------------------------------------------------------------
with tabs[2]:
    st.header("👤 Customer Analytics")
    if not customer_col:
        st.info("Requires a 'Customer Name' column.")
    else:
        if "Sales" in df.columns:
            cust_sales = df.groupby(customer_col, as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)

            st.subheader("Top 10 Customers")
            st.plotly_chart(px.bar(cust_sales.head(10), x="Sales", y=customer_col, orientation="h"), use_container_width=True, key="chart_12")

            st.subheader("Bottom Customers")
            st.plotly_chart(px.bar(cust_sales.tail(10), x="Sales", y=customer_col, orientation="h"), use_container_width=True, key="chart_13")

            st.subheader("Customer Ranking")
            cust_sales_ranked = cust_sales.reset_index(drop=True)
            cust_sales_ranked.index = cust_sales_ranked.index + 1
            st.dataframe(cust_sales_ranked, use_container_width=True, key="table_1")

            st.subheader("Customer Sales")
            st.plotly_chart(px.histogram(cust_sales, x="Sales", nbins=30), use_container_width=True, key="chart_14")

        if "Profit" in df.columns:
            st.subheader("Customer Profit")
            cust_profit = df.groupby(customer_col, as_index=False)["Profit"].sum().sort_values("Profit", ascending=False)
            st.plotly_chart(px.bar(cust_profit.head(10), x="Profit", y=customer_col, orientation="h"), use_container_width=True, key="chart_15")

        st.subheader("Repeat Customers")
        order_counts = df.groupby(customer_col).size().reset_index(name="Orders")
        repeat = order_counts[order_counts["Orders"] > 1]
        pct_repeat = (len(repeat) / len(order_counts)) * 100 if len(order_counts) else 0
        st.metric("Repeat Customer Rate", f"{pct_repeat:.1f}%", f"{len(repeat)} of {len(order_counts)} customers")
        st.plotly_chart(px.histogram(order_counts, x="Orders", nbins=20, title="Orders per Customer"), use_container_width=True, key="chart_16")

# ---------------------------------------------------------------------------
# 5. PRODUCT ANALYTICS
# ---------------------------------------------------------------------------
with tabs[3]:
    st.header("📦 Product Analytics")
    if not product_col:
        st.info("Requires a 'Product Name' column.")
    else:
        if "Sales" in df.columns:
            prod_sales = df.groupby(product_col, as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)

            st.subheader("Top Products")
            st.plotly_chart(px.bar(prod_sales.head(10), x="Sales", y=product_col, orientation="h"), use_container_width=True, key="chart_17")

            st.subheader("Worst Products")
            st.plotly_chart(px.bar(prod_sales.tail(10), x="Sales", y=product_col, orientation="h"), use_container_width=True, key="chart_18")

            st.subheader("Product Contribution %")
            prod_sales["Contribution %"] = prod_sales["Sales"] / prod_sales["Sales"].sum() * 100
            st.plotly_chart(px.bar(prod_sales.head(15), x=product_col, y="Contribution %"), use_container_width=True, key="chart_19")

            st.subheader("Product Ranking")
            ranked = prod_sales.reset_index(drop=True)
            ranked.index = ranked.index + 1
            st.dataframe(ranked, use_container_width=True, key="table_2")

        if "Category" in df.columns and "Sales" in df.columns:
            st.subheader("Top Categories")
            cat = df.groupby("Category", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
            st.plotly_chart(px.bar(cat, x="Category", y="Sales"), use_container_width=True, key="chart_20")

        st.subheader("Most Ordered Product")
        counts = df[product_col].value_counts().reset_index()
        counts.columns = [product_col, "Order Count"]
        st.plotly_chart(px.bar(counts.head(10), x="Order Count", y=product_col, orientation="h"), use_container_width=True, key="chart_21")

# ---------------------------------------------------------------------------
# 6. REGIONAL ANALYTICS
# ---------------------------------------------------------------------------
with tabs[4]:
    st.header("🌍 Regional Analytics")
    if "Region" not in df.columns:
        st.info("Requires a 'Region' column.")
    else:
        if "Sales" in df.columns:
            st.subheader("Region Wise Sales")
            rs = df.groupby("Region", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
            st.plotly_chart(px.bar(rs, x="Region", y="Sales"), use_container_width=True, key="chart_22")

            st.subheader("Best / Worst Region")
            colA, colB = st.columns(2)
            colA.success(f"🏆 Best Region: {rs.iloc[0]['Region']}")
            colB.warning(f"📉 Worst Region: {rs.iloc[-1]['Region']}")

        if "Profit" in df.columns:
            st.subheader("Region Wise Profit")
            rp = df.groupby("Region", as_index=False)["Profit"].sum()
            st.plotly_chart(px.bar(rp, x="Region", y="Profit"), use_container_width=True, key="chart_23")

        if "Sales" in df.columns and "Profit" in df.columns:
            st.subheader("Region Comparison (Sales vs Profit)")
            comp = df.groupby("Region", as_index=False)[["Sales", "Profit"]].sum()
            comp_melt = comp.melt(id_vars="Region", value_vars=["Sales", "Profit"], var_name="Metric", value_name="Value")
            st.plotly_chart(px.bar(comp_melt, x="Region", y="Value", color="Metric", barmode="group"), use_container_width=True, key="chart_24")

        if "Order Date" in df.columns and "Sales" in df.columns:
            st.subheader("Growth by Region")
            d = df.copy()
            d["Order Date"] = pd.to_datetime(d["Order Date"], errors="coerce")
            d = d.dropna(subset=["Order Date"])
            d["Year"] = d["Order Date"].dt.year
            yr_region = d.groupby(["Year", "Region"], as_index=False)["Sales"].sum()
            st.plotly_chart(px.line(yr_region, x="Year", y="Sales", color="Region", markers=True), use_container_width=True, key="chart_25")

# ---------------------------------------------------------------------------
# 7. DISCOUNT ANALYTICS
# ---------------------------------------------------------------------------
with tabs[5]:
    st.header("🎯 Discount Analytics")
    if "Discount" not in df.columns:
        st.info("Requires a 'Discount' column.")
    else:
        st.metric("Average Discount", f"{df['Discount'].mean()*100:.2f}%")

        st.subheader("Discount Distribution")
        st.plotly_chart(px.histogram(df, x="Discount", nbins=30), use_container_width=True, key="chart_26")

        if "Profit" in df.columns:
            st.subheader("Discount vs Profit")
            st.plotly_chart(px.scatter(df, x="Discount", y="Profit", trendline="ols" if len(df) < 5000 else None), use_container_width=True, key="chart_27")

        if "Sales" in df.columns:
            st.subheader("Discount vs Sales")
            st.plotly_chart(px.scatter(df, x="Discount", y="Sales", trendline="ols" if len(df) < 5000 else None), use_container_width=True, key="chart_28")

        if product_col:
            st.subheader("High Discount Products")
            hd = df.groupby(product_col, as_index=False)["Discount"].mean().sort_values("Discount", ascending=False)
            st.plotly_chart(px.bar(hd.head(10), x="Discount", y=product_col, orientation="h"), use_container_width=True, key="chart_29")

# ---------------------------------------------------------------------------
# 8. STATISTICAL ANALYTICS
# ---------------------------------------------------------------------------
with tabs[6]:
    st.header("📐 Statistical Analytics")
    numeric_df = df.select_dtypes(include=np.number)
    if numeric_df.empty:
        st.info("No numeric columns found in the dataset.")
    else:
        stats = pd.DataFrame({
            "Mean": numeric_df.mean(),
            "Median": numeric_df.median(),
            "Mode": numeric_df.mode().iloc[0] if not numeric_df.mode().empty else np.nan,
            "Variance": numeric_df.var(),
            "Std Dev": numeric_df.std(),
        })
        st.subheader("Summary Statistics")
        st.dataframe(stats, use_container_width=True, key="table_3")

        if numeric_df.shape[1] > 1:
            st.subheader("Correlation Matrix")
            corr = numeric_df.corr()
            st.plotly_chart(px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1), use_container_width=True, key="chart_30")

        st.subheader("Distribution Charts")
        chosen_col = st.selectbox("Choose a column", numeric_df.columns, key="stat_dist_col")
        st.plotly_chart(px.histogram(numeric_df, x=chosen_col, nbins=40, marginal="box"), use_container_width=True, key="chart_31")

# ---------------------------------------------------------------------------
# 9. FORECASTING
# ---------------------------------------------------------------------------
with tabs[7]:
    st.header("🔮 Forecasting")
    if not has("Order Date", "Sales"):
        st.info("Requires 'Order Date' and 'Sales' columns.")
    else:
        d = df.copy()
        d["Order Date"] = pd.to_datetime(d["Order Date"], errors="coerce")
        d = d.dropna(subset=["Order Date"])

        freq_choice = st.radio("Forecast granularity", ["Monthly", "Quarterly", "Yearly"], horizontal=True)
        periods_ahead = st.slider("Periods to forecast ahead", 1, 12, 3)

        freq_map = {"Monthly": "M", "Quarterly": "Q", "Yearly": "Y"}
        freq_code = freq_map[freq_choice]

        series = d.groupby(d["Order Date"].dt.to_period(freq_code))["Sales"].sum().reset_index()
        series["Order Date"] = series["Order Date"].dt.to_timestamp()
        series = series.sort_values("Order Date")

        if len(series) >= 2:
            x = np.arange(len(series))
            coeffs = np.polyfit(x, series["Sales"], 1)  # Linear Regression (degree 1)
            future_x = np.arange(len(series), len(series) + periods_ahead)
            future_sales = np.polyval(coeffs, future_x)

            offset_map = {"Monthly": "MS", "Quarterly": "QS", "Yearly": "YS"}
            future_dates = pd.date_range(series["Order Date"].iloc[-1], periods=periods_ahead + 1, freq=offset_map[freq_choice])[1:]

            hist = pd.DataFrame({"Order Date": series["Order Date"], "Sales": series["Sales"], "Type": "Actual"})
            fut = pd.DataFrame({"Order Date": future_dates, "Sales": future_sales, "Type": "Forecast"})
            combo = pd.concat([hist, fut], ignore_index=True)

            st.subheader(f"{freq_choice} Forecast — Linear Regression Trend")
            st.plotly_chart(px.line(combo, x="Order Date", y="Sales", color="Type", markers=True), use_container_width=True, key="chart_32")

            trend_word = "upward 📈" if coeffs[0] > 0 else ("downward 📉" if coeffs[0] < 0 else "flat ➡️")
            st.info(f"Trend prediction: sales are trending **{trend_word}**, roughly {coeffs[0]:,.1f} change per period.")

            st.dataframe(fut.rename(columns={"Sales": "Forecasted Sales"})[["Order Date", "Forecasted Sales"]], use_container_width=True, key="table_4")
        else:
            st.info("Not enough data points at this granularity to forecast.")

# ---------------------------------------------------------------------------
# 10. PARETO ANALYSIS (80/20 rule)
# ---------------------------------------------------------------------------
with tabs[8]:
    st.header("📈 Pareto Analysis")
    if not product_col or "Sales" not in df.columns:
        st.info("Requires a product column and 'Sales'.")
    else:
        p = df.groupby(product_col, as_index=False)["Sales"].sum().sort_values("Sales", ascending=False).reset_index(drop=True)
        p["Cumulative Sales"] = p["Sales"].cumsum()
        p["Cumulative %"] = p["Cumulative Sales"] / p["Sales"].sum() * 100

        top_20_count = max(1, int(np.ceil(len(p) * 0.2)))
        top_20_contribution = p.iloc[:top_20_count]["Sales"].sum() / p["Sales"].sum() * 100

        colA, colB = st.columns(2)
        colA.metric("Top 20% of Products", f"{top_20_count} products")
        colB.metric("Revenue Contribution", f"{top_20_contribution:.1f}%")

        import plotly.graph_objects as go
        fig = go.Figure()
        fig.add_bar(x=p[product_col], y=p["Sales"], name="Sales")
        fig.add_trace(go.Scatter(x=p[product_col], y=p["Cumulative %"], name="Cumulative %", yaxis="y2"))
        fig.update_layout(
            yaxis=dict(title="Sales"),
            yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 110]),
            xaxis=dict(title=product_col, showticklabels=False),
        )
        fig.add_hline(y=80, line_dash="dash", line_color="red", yref="y2")
        st.plotly_chart(fig, use_container_width=True, key="chart_33")
        st.caption("Professional companies love this chart — it shows the classic 80/20 revenue concentration.")

# ---------------------------------------------------------------------------
# 11. ABC ANALYSIS
# ---------------------------------------------------------------------------
with tabs[9]:
    st.header("🔤 ABC Analysis")
    if not product_col or "Sales" not in df.columns:
        st.info("Requires a product column and 'Sales'.")
    else:
        p = df.groupby(product_col, as_index=False)["Sales"].sum().sort_values("Sales", ascending=False).reset_index(drop=True)
        p["Cumulative %"] = p["Sales"].cumsum() / p["Sales"].sum() * 100

        def classify(pct):
            if pct <= 70:
                return "A"
            elif pct <= 90:
                return "B"
            else:
                return "C"

        p["ABC Class"] = p["Cumulative %"].apply(classify)

        summary = p.groupby("ABC Class").agg(Products=(product_col, "count"), Sales=("Sales", "sum")).reset_index()
        summary["Sales %"] = summary["Sales"] / summary["Sales"].sum() * 100

        colA, colB, colC = st.columns(3)
        for col, cls in zip([colA, colB, colC], ["A", "B", "C"]):
            row = summary[summary["ABC Class"] == cls]
            if not row.empty:
                col.metric(f"Class {cls} Products", int(row["Products"].iloc[0]), f"{row['Sales %'].iloc[0]:.1f}% of sales")

        st.plotly_chart(px.pie(summary, names="ABC Class", values="Sales", hole=0.5, title="Sales Share by ABC Class"), use_container_width=True, key="chart_34")

        st.subheader("Product Classification")
        st.dataframe(p[[product_col, "Sales", "Cumulative %", "ABC Class"]], use_container_width=True, key="table_5")

# ---------------------------------------------------------------------------
# 12. RFM ANALYSIS
# ---------------------------------------------------------------------------
with tabs[10]:
    st.header("🧬 RFM Analysis")
    if not (customer_col and has("Order Date", "Sales")):
        st.info("Requires a customer column, 'Order Date', and 'Sales'.")
    else:
        d = df.copy()
        d["Order Date"] = pd.to_datetime(d["Order Date"], errors="coerce")
        d = d.dropna(subset=["Order Date"])

        snapshot_date = d["Order Date"].max() + pd.Timedelta(days=1)
        rfm = d.groupby(customer_col).agg(
            Recency=("Order Date", lambda x: (snapshot_date - x.max()).days),
            Frequency=(customer_col, "count"),
            Monetary=("Sales", "sum"),
        ).reset_index()

        # Score 1-5 (5 = best) using quantiles; guard against too few unique values
        def safe_qcut(series, ascending):
            try:
                q = pd.qcut(series.rank(method="first"), 5, labels=[1, 2, 3, 4, 5])
                return q.astype(int) if ascending else (6 - q.astype(int))
            except ValueError:
                return pd.Series([3] * len(series), index=series.index)

        rfm["R_Score"] = safe_qcut(rfm["Recency"], ascending=False)  # lower recency = higher score
        rfm["F_Score"] = safe_qcut(rfm["Frequency"], ascending=True)
        rfm["M_Score"] = safe_qcut(rfm["Monetary"], ascending=True)
        rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

        def segment(row):
            r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]
            if r >= 4 and f >= 4 and m >= 4:
                return "Champions"
            elif r >= 3 and f >= 3:
                return "Loyal Customers"
            elif r >= 4 and f <= 2:
                return "Potential Loyalists"
            elif r == 3 and f <= 2:
                return "Need Attention"
            elif r <= 2 and f >= 3:
                return "At Risk"
            else:
                return "Lost Customers"

        rfm["Segment"] = rfm.apply(segment, axis=1)

        seg_counts = rfm["Segment"].value_counts().reset_index()
        seg_counts.columns = ["Segment", "Customers"]

        st.subheader("Customer Segments")
        st.plotly_chart(px.bar(seg_counts, x="Segment", y="Customers", color="Segment"), use_container_width=True, key="chart_35")
        st.plotly_chart(px.pie(seg_counts, names="Segment", values="Customers", hole=0.5), use_container_width=True, key="chart_36")

        st.subheader("RFM Table")
        st.dataframe(rfm.sort_values("RFM_Score", ascending=False), use_container_width=True, key="table_6")
        st.caption("This is a big plus for interviews — it shows real customer segmentation.")

st.markdown("---")
st.info("Analytics V2 — Full suite: Revenue, Profit, Customer, Product, Regional, Discount, Statistical, Forecasting, Pareto, ABC & RFM analysis.")
