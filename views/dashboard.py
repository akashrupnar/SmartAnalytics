import io
import re
from datetime import date, datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit as st



# ---------------------------------------------------
# Optional dependencies (app still runs without them)
# ---------------------------------------------------
try:
    from sklearn.linear_model import LinearRegression
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False

try:
    import openpyxl  # noqa: F401
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

try:
    import kaleido  # noqa: F401
    KALEIDO_AVAILABLE = True
except ImportError:
    KALEIDO_AVAILABLE = False


# ---------------------------------------------------
# Page Configuration
# ---------------------------------------------------
st.set_page_config(
    page_title="SmartAnalytics | Dashboard",
    page_icon="📈",
    layout="wide"
)

# ---------------------------------------------------
# Color Palette
# ---------------------------------------------------
SALES_COLOR = "#2563eb"
PROFIT_COLOR = "#16a34a"
CATEGORY_COLOR = "#f97316"
ACCENT_COLOR = "#9333ea"
DANGER_COLOR = "#dc2626"
QUALITATIVE_PALETTE = px.colors.qualitative.Set2


# ---------------------------------------------------
# Styling
# ---------------------------------------------------
def inject_custom_css(dark_mode: bool):
    if dark_mode:
        bg_color = "#0e1117"
        text_color = "#fafafa"
        card_color = "#1c1f26"
        card_border = "rgba(255,255,255,0.08)"
        accent = "#4da6ff"
        subtitle_color = "#9ca3af"
        divider_color = "rgba(255,255,255,0.08)"
    else:
        bg_color = "#ffffff"
        text_color = "#111111"
        card_color = "#f8fafc"
        card_border = "rgba(15,23,42,0.08)"
        accent = "#2563eb"
        subtitle_color = "#6b7280"
        divider_color = "rgba(15,23,42,0.08)"

    st.markdown(
        f"""
        <style>
        .stApp {{ background-color: {bg_color}; color: {text_color}; }}

        div[data-testid="stMetric"] {{
            background-color: {card_color};
            border-radius: 14px;
            padding: 16px 18px;
            border: 1px solid {card_border};
            box-shadow: 0 1px 2px rgba(0,0,0,0.04);
        }}
        div[data-testid="stMetricValue"] {{ color: {accent}; font-weight: 700; }}
        div[data-testid="stMetricLabel"] {{ color: {subtitle_color}; }}

        h1, h2, h3 {{ font-weight: 700; }}

        .block-container {{ padding-top: 3.2rem; padding-bottom: 2rem; }}

        .hero-banner {{
            background: linear-gradient(135deg, {accent}22, transparent);
            border: 1px solid {card_border};
            border-radius: 18px;
            padding: 22px 28px;
            text-align: center;
            margin-bottom: 12px;
        }}
        .hero-banner h1 {{ margin: 0; font-size: 2.1em; }}
        .hero-banner p.tagline {{ color: {subtitle_color}; margin: 4px 0 14px 0; font-size: 1.02em; }}
        .hero-meta {{
            display: flex; justify-content: center; gap: 28px; flex-wrap: wrap;
            font-size: 0.92em; color: {subtitle_color};
        }}
        .hero-meta b {{ color: {text_color}; }}

        .pro-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 14px;
            padding: 4px 6px 6px 6px;
        }}
        .pro-header-left {{
            display: flex;
            align-items: center;
            gap: 14px;
        }}
        .pro-logo {{
            width: 46px;
            height: 46px;
            border-radius: 12px;
            background: linear-gradient(135deg, {accent}, {accent}99);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5em;
            box-shadow: 0 2px 6px {accent}55;
            flex-shrink: 0;
        }}
        .pro-title {{
            font-size: 1.5em;
            font-weight: 800;
            color: {text_color};
            line-height: 1.1;
        }}
        .pro-subtitle {{
            font-size: 0.85em;
            color: {subtitle_color};
            margin-top: 2px;
        }}
        .pro-header-right {{
            text-align: right;
        }}
        .pro-meta-row {{
            font-size: 0.85em;
            color: {subtitle_color};
            margin-bottom: 4px;
        }}
        .status-pill {{
            display: inline-block;
            font-size: 0.78em;
            font-weight: 600;
            padding: 3px 12px;
            border-radius: 999px;
            margin-top: 2px;
        }}
        .status-live {{
            background-color: {PROFIT_COLOR}1f;
            color: {PROFIT_COLOR};
            border: 1px solid {PROFIT_COLOR}55;
        }}
        .status-empty {{
            background-color: {subtitle_color}1f;
            color: {subtitle_color};
            border: 1px solid {card_border};
        }}
        .pro-divider {{
            height: 1px;
            background: linear-gradient(90deg, transparent, {accent}66, transparent);
            margin: 10px 0 4px 0;
        }}

        .section-title {{
            font-size: 1.15em;
            font-weight: 700;
            margin: 26px 0 10px 0;
            padding-bottom: 6px;
            border-bottom: 2px solid {divider_color};
        }}

        .insight-card {{
            background-color: {card_color};
            border: 1px solid {card_border};
            border-left: 4px solid {accent};
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 10px;
        }}
        .insight-card .label {{
            font-size: 0.8em; text-transform: uppercase; letter-spacing: 0.04em;
            color: {subtitle_color}; margin-bottom: 2px;
        }}
        .insight-card .value {{ font-size: 1.25em; font-weight: 700; color: {text_color}; }}

        .ai-box {{
            background-color: {card_color};
            border: 1px solid {card_border};
            border-radius: 14px;
            padding: 18px 20px;
        }}
        .ai-answer {{
            background-color: {bg_color};
            border: 1px solid {accent}55;
            border-radius: 10px;
            padding: 14px 16px;
            margin-top: 10px;
        }}

        .export-card {{
            background-color: {card_color};
            border: 1px solid {card_border};
            border-radius: 12px;
            padding: 14px 16px;
            text-align: center;
        }}

        .dashboard-footer {{
            text-align: center;
            padding: 20px 0 6px 0;
            color: {subtitle_color};
            font-size: 0.88em;
            border-top: 1px solid {divider_color};
            margin-top: 30px;
        }}

        @media (max-width: 768px) {{
            .block-container {{ padding-left: 0.8rem; padding-right: 0.8rem; }}
            div[data-testid="stMetric"] {{ padding: 10px; }}
            .hero-meta {{ gap: 14px; }}
        }}
        </style>
        """,
        unsafe_allow_html=True
    )


def section_title(text: str):
    st.markdown(f"<div class='section-title'>{text}</div>", unsafe_allow_html=True)


def insight_card_html(label: str, value: str) -> str:
    return f"""<div class="insight-card">
        <div class="label">{label}</div>
        <div class="value">{value}</div>
    </div>"""


# ---------------------------------------------------
# Rule-based Q&A engine
# ---------------------------------------------------
def answer_question(df: pd.DataFrame, question: str) -> str:
    q = question.lower()

    def has(col):
        return col in df.columns

    match = re.search(r"top\s+(\d+)", q)
    top_n = int(match.group(1)) if match else 5

    if "highest" in q and "region" in q and has("Region") and has("Sales"):
        val = df.groupby("Region")["Sales"].sum().idxmax()
        return f"The region with the highest sales is **{val}**."

    if "lowest" in q and "region" in q and has("Region") and has("Sales"):
        val = df.groupby("Region")["Sales"].sum().idxmin()
        return f"The region with the lowest sales is **{val}**."

    if "top" in q and "product" in q and has("Product Name") and has("Sales"):
        top = (
            df.groupby("Product Name")["Sales"]
            .sum()
            .sort_values(ascending=False)
            .head(top_n)
        )
        lines = "\n".join(
            f"{i + 1}. {name} — ${val:,.2f}" for i, (name, val) in enumerate(top.items())
        )
        return f"Top {top_n} products by sales:\n\n{lines}"

    if "average" in q and "discount" in q and has("Discount"):
        return f"The average discount is **{df['Discount'].mean() * 100:.2f}%**."

    if "average" in q and "profit" in q and has("Profit"):
        return f"The average profit is **${df['Profit'].mean():,.2f}**."

    if "average" in q and "sales" in q and has("Sales"):
        return f"The average sales value is **${df['Sales'].mean():,.2f}**."

    if "total" in q and "sales" in q and has("Sales"):
        return f"Total sales are **${df['Sales'].sum():,.2f}**."

    if "total" in q and "profit" in q and has("Profit"):
        return f"Total profit is **${df['Profit'].sum():,.2f}**."

    if "lowest" in q and "profit" in q and "category" in q and has("Category") and has("Profit"):
        val = df.groupby("Category")["Profit"].sum().idxmin()
        return f"The category with the lowest profit is **{val}**."

    if "best" in q and "category" in q and has("Category") and has("Sales"):
        val = df.groupby("Category")["Sales"].sum().idxmax()
        return f"The best-performing category is **{val}**."

    if "highest" in q and "month" in q and has("Order Date") and has("Sales"):
        tmp = df.copy()
        tmp["Order Date"] = pd.to_datetime(tmp["Order Date"], errors="coerce")
        tmp = tmp.dropna(subset=["Order Date"])
        monthly = tmp.groupby(tmp["Order Date"].dt.to_period("M"))["Sales"].sum()
        if len(monthly) > 0:
            best_month = monthly.idxmax()
            return f"The month with the highest sales is **{best_month}** (${monthly.max():,.2f})."

    if "top" in q and "customer" in q and has("Customer Name") and has("Sales"):
        val = df.groupby("Customer Name")["Sales"].sum().idxmax()
        return f"The top customer by sales is **{val}**."

    if "segment" in q and has("Segment"):
        val = df["Segment"].value_counts().idxmax()
        return f"The largest customer segment is **{val}**."

    if "orders" in q or "rows" in q or "count" in q:
        return f"The dataset contains **{len(df)}** records."

    return (
        "I couldn't map that to a known pattern. Try asking things like: "
        "'highest sales region', 'top 5 products', 'average profit', "
        "'total sales', 'lowest profit category', 'highest sales month', "
        "'top customer', or 'average discount'."
    )


# ---------------------------------------------------
# PDF Report
# ---------------------------------------------------
def generate_pdf_report(df: pd.DataFrame) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "SmartAnalytics - Business Intelligence Report", ln=True, align="C")
    pdf.ln(4)

    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Total Rows: {df.shape[0]}", ln=True)
    pdf.cell(0, 8, f"Total Columns: {df.shape[1]}", ln=True)

    if "Sales" in df.columns:
        pdf.cell(0, 8, f"Total Sales: {df['Sales'].sum():,.2f}", ln=True)
    if "Profit" in df.columns:
        pdf.cell(0, 8, f"Total Profit: {df['Profit'].sum():,.2f}", ln=True)
    if "Sales" in df.columns and "Profit" in df.columns and df["Sales"].sum() != 0:
        margin = (df["Profit"].sum() / df["Sales"].sum()) * 100
        pdf.cell(0, 8, f"Profit Margin: {margin:.2f}%", ln=True)
    if "Region" in df.columns and "Sales" in df.columns:
        best_region = df.groupby("Region")["Sales"].sum().idxmax()
        pdf.cell(0, 8, f"Top Region: {best_region}", ln=True)
    if "Category" in df.columns and "Sales" in df.columns:
        best_category = df.groupby("Category")["Sales"].sum().idxmax()
        pdf.cell(0, 8, f"Top Category: {best_category}", ln=True)
    if "Product Name" in df.columns and "Sales" in df.columns:
        top_product = df.groupby("Product Name")["Sales"].sum().idxmax()
        pdf.cell(0, 8, f"Top Product: {top_product}", ln=True)

    raw = pdf.output(dest="S")
    return raw.encode("latin-1") if isinstance(raw, str) else bytes(raw)


# ---------------------------------------------------
# Sidebar Settings
# ---------------------------------------------------
st.sidebar.header("⚙️ Settings")
dark_mode = st.sidebar.checkbox("🌙 Dark Mode", value=False)
inject_custom_css(dark_mode)

# ---------------------------------------------------
# File Upload (read early so the header reflects real status)
# ---------------------------------------------------
st.sidebar.header("📁 Data")
uploaded_file = st.sidebar.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])

df = None
if uploaded_file is not None:
    # A new file was uploaded on this run — read it and cache it for every other page
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    st.session_state["df"] = df
    st.session_state["dataset_name"] = uploaded_file.name
elif "df" in st.session_state:
    # No new upload on this run (e.g. we navigated here from another page) —
    # reuse the dataset that was already loaded earlier in this session instead
    # of treating the dashboard as empty.
    df = st.session_state["df"]

dataset_name = (
    uploaded_file.name if uploaded_file is not None
    else st.session_state.get("dataset_name")
)
record_count = len(df) if df is not None else None

if uploaded_file is None and df is not None:
    st.sidebar.caption(f"📌 Using previously uploaded file: **{dataset_name}**")
last_updated = datetime.now().strftime("%I:%M %p")

# ---------------------------------------------------
# Professional Header
# ---------------------------------------------------
status_badge = (
    '<span class="status-pill status-live">✅ Dataset Loaded</span>'
    if df is not None
    else '<span class="status-pill status-empty">⏳ Awaiting Upload</span>'
)

st.markdown(
    f"""
    <div class="pro-header">
        <div class="pro-header-left">
            <div class="pro-logo">📈</div>
            <div>
                <div class="pro-title">SmartAnalytics</div>
                <div class="pro-subtitle">Business Intelligence Dashboard</div>
            </div>
        </div>
        <div class="pro-header-right">
            <div class="pro-meta-row">📅 {date.today().strftime('%d %B %Y')} &nbsp;•&nbsp; 🕒 Updated {last_updated}</div>
            <div class="pro-meta-row">🗂 {dataset_name if dataset_name else 'No dataset'} &nbsp;•&nbsp; 📦 {f'{record_count:,} records' if record_count is not None else '— records'}</div>
            {status_badge}
        </div>
    </div>
    <div class="pro-divider"></div>
    """,
    unsafe_allow_html=True
)

if df is not None:

    # ---------------------------------------------------
    # Sidebar Filters
    # ---------------------------------------------------
    st.sidebar.header("📂 Filters")
    filtered_df = df.copy()

    if "Region" in filtered_df.columns:
        region = st.sidebar.selectbox(
            "Select Region", ["All"] + sorted(filtered_df["Region"].dropna().unique())
        )
        if region != "All":
            filtered_df = filtered_df[filtered_df["Region"] == region]
    elif "Country/Region" in filtered_df.columns:
        country = st.sidebar.selectbox(
            "Select Country", ["All"] + sorted(filtered_df["Country/Region"].dropna().unique())
        )
        if country != "All":
            filtered_df = filtered_df[filtered_df["Country/Region"] == country]

    if "Category" in filtered_df.columns:
        category = st.sidebar.selectbox(
            "Select Category", ["All"] + sorted(filtered_df["Category"].dropna().unique())
        )
        if category != "All":
            filtered_df = filtered_df[filtered_df["Category"] == category]

    if "Segment" in filtered_df.columns:
        segment = st.sidebar.selectbox(
            "Select Segment", ["All"] + sorted(filtered_df["Segment"].dropna().unique())
        )
        if segment != "All":
            filtered_df = filtered_df[filtered_df["Segment"] == segment]

    product_column = "Product Name" if "Product Name" in filtered_df.columns else (
        "Product" if "Product" in filtered_df.columns else None
    )
    if product_column:
        search_product = st.sidebar.text_input("🔍 Search Product")
        if search_product:
            filtered_df = filtered_df[
                filtered_df[product_column].astype(str).str.contains(search_product, case=False, na=False)
            ]

    if "Customer Name" in filtered_df.columns:
        search_customer = st.sidebar.text_input("👤 Search Customer")
        if search_customer:
            filtered_df = filtered_df[
                filtered_df["Customer Name"].astype(str).str.contains(search_customer, case=False, na=False)
            ]

    df = filtered_df

    # ---------------------------------------------------
    # KPI CARDS
    # ---------------------------------------------------
    section_title("💳 Key Performance Indicators")

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("💰 Sales", f"${df['Sales'].sum():,.0f}" if "Sales" in df.columns else "N/A")
    kpi2.metric("📈 Profit", f"${df['Profit'].sum():,.0f}" if "Profit" in df.columns else "N/A")
    kpi3.metric("📦 Orders", f"{len(df):,}")
    if "Customer Name" in df.columns:
        kpi4.metric("👥 Customers", f"{df['Customer Name'].nunique():,}")
    elif "Discount" in df.columns:
        kpi4.metric("🎯 Avg Discount", f"{df['Discount'].mean() * 100:.2f}%")
    else:
        kpi4.metric("👥 Customers", "N/A")

    # ---------------------------------------------------
    # Dataset Preview & Info
    # ---------------------------------------------------
    with st.expander("📄 Dataset Preview & Info", expanded=False):
        st.dataframe(df, use_container_width=True)
        c1, c2, c3 = st.columns(3)
        c1.metric("Rows", df.shape[0])
        c2.metric("Columns", df.shape[1])
        c3.metric("Missing Values", int(df.isnull().sum().sum()))
        if st.button("Show Statistical Summary"):
            numeric_summary = df.select_dtypes(include=["int64", "float64"]).describe().transpose()
            numeric_summary["median"] = df.select_dtypes(include=["int64", "float64"]).median()
            st.dataframe(numeric_summary, use_container_width=True)

    # ---------------------------------------------------
    # SALES TREND
    # ---------------------------------------------------
    if "Order Date" in df.columns and "Sales" in df.columns:
        section_title("📅 Sales Trend Over Time")
        trend_df = df.copy()
        trend_df["Order Date"] = pd.to_datetime(trend_df["Order Date"], errors="coerce")
        trend_df = trend_df.dropna(subset=["Order Date"])
        sales_trend = trend_df.groupby("Order Date")["Sales"].sum().reset_index()

        fig = px.area(
            sales_trend, x="Order Date", y="Sales", title=None,
            color_discrete_sequence=[SALES_COLOR]
        )
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------
    # REGION & CATEGORY
    # ---------------------------------------------------
    if ("Region" in df.columns and "Sales" in df.columns) or ("Category" in df.columns and "Sales" in df.columns):
        section_title("🌍 Region & Category Performance")
        r_col, c_col = st.columns(2)

        with r_col:
            if "Region" in df.columns and "Sales" in df.columns:
                st.markdown("**Sales by Region**")
                region_sales = (
                    df.groupby("Region")["Sales"].sum().sort_values(ascending=True).reset_index()
                )
                fig = px.bar(
                    region_sales, x="Sales", y="Region", orientation="h",
                    color_discrete_sequence=[SALES_COLOR]
                )
                fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
                st.plotly_chart(fig, use_container_width=True)

        with c_col:
            if "Category" in df.columns and "Sales" in df.columns:
                st.markdown("**Sales Share by Category**")
                category_sales = df.groupby("Category")["Sales"].sum().reset_index()
                fig = px.pie(
                    category_sales, values="Sales", names="Category", hole=0.55,
                    color_discrete_sequence=QUALITATIVE_PALETTE
                )
                fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
                st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------
    # SEGMENT & TOP PRODUCTS
    # ---------------------------------------------------
    if ("Segment" in df.columns) or ("Product Name" in df.columns and "Sales" in df.columns):
        section_title("👥 Segment & Product Performance")
        s_col, p_col = st.columns(2)

        with s_col:
            if "Segment" in df.columns and "Sales" in df.columns:
                st.markdown("**Sales by Segment (Treemap)**")
                segment_sales = df.groupby("Segment")["Sales"].sum().reset_index()
                fig = px.treemap(
                    segment_sales, path=["Segment"], values="Sales",
                    color="Sales", color_continuous_scale="Blues"
                )
                fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
                st.plotly_chart(fig, use_container_width=True)

        with p_col:
            if "Product Name" in df.columns and "Sales" in df.columns:
                st.markdown("**Top 10 Products (Bubble)**")
                top_products = (
                    df.groupby("Product Name")
                    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum") if "Profit" in df.columns else ("Sales", "sum"))
                    .sort_values("Sales", ascending=False)
                    .head(10)
                    .reset_index()
                )
                fig = px.scatter(
                    top_products, x="Product Name", y="Sales", size="Sales",
                    color="Sales", color_continuous_scale="Purples"
                )
                fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), xaxis_tickangle=-30)
                st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------
    # PROFIT WATERFALL BY CATEGORY
    # ---------------------------------------------------
    if "Category" in df.columns and "Profit" in df.columns:
        section_title("💧 Profit Contribution by Category")
        cat_profit = df.groupby("Category")["Profit"].sum().sort_values(ascending=False)
        fig = go.Figure(go.Waterfall(
            x=list(cat_profit.index) + ["Total"],
            y=list(cat_profit.values) + [0],
            measure=["relative"] * len(cat_profit) + ["total"],
            connector={"line": {"color": "rgba(120,120,120,0.4)"}},
            decreasing={"marker": {"color": DANGER_COLOR}},
            increasing={"marker": {"color": PROFIT_COLOR}},
            totals={"marker": {"color": ACCENT_COLOR}},
        ))
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------
    # MAP
    # ---------------------------------------------------
    map_location_col = "Country" if "Country" in df.columns else (
        "Country/Region" if "Country/Region" in df.columns else None
    )
    if map_location_col and "Sales" in df.columns:
        section_title("🗺️ Sales by Country")
        country_sales = df.groupby(map_location_col)["Sales"].sum().reset_index()
        fig = px.choropleth(
            country_sales, locations=map_location_col, locationmode="country names",
            color="Sales", color_continuous_scale="Blues"
        )
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------
    # CORRELATION HEATMAP & SCATTER
    # ---------------------------------------------------
    numeric_df = df.select_dtypes(include=["int64", "float64"])
    if len(numeric_df.columns) > 1:
        section_title("🔥 Correlation & Relationships")
        h_col, s_col = st.columns(2)

        with h_col:
            st.markdown("**Correlation Heatmap**")
            corr = numeric_df.corr()
            fig, ax = plt.subplots(figsize=(6, 4.5))
            sns.heatmap(corr, annot=True, cmap="coolwarm", ax=ax, fmt=".2f")
            st.pyplot(fig)

        with s_col:
            if "Sales" in df.columns and "Profit" in df.columns:
                st.markdown("**Profit vs Sales**")
                scatter_fig = px.scatter(
                    df, x="Sales", y="Profit",
                    color="Category" if "Category" in df.columns else None,
                    size="Quantity" if "Quantity" in df.columns else None,
                    color_discrete_sequence=QUALITATIVE_PALETTE
                )
                scatter_fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
                st.plotly_chart(scatter_fig, use_container_width=True)

    # ---------------------------------------------------
    # FORECAST
    # ---------------------------------------------------
    if "Order Date" in df.columns and "Sales" in df.columns:
        section_title("🔮 Sales Forecast")

        if SKLEARN_AVAILABLE:
            forecast_periods = st.slider("Months to forecast", 1, 12, 3)

            fdf = df.copy()
            fdf["Order Date"] = pd.to_datetime(fdf["Order Date"], errors="coerce")
            fdf = fdf.dropna(subset=["Order Date"])

            monthly = fdf.groupby(fdf["Order Date"].dt.to_period("M"))["Sales"].sum().reset_index()
            monthly["Order Date"] = monthly["Order Date"].dt.to_timestamp()
            monthly = monthly.sort_values("Order Date").reset_index(drop=True)
            monthly["t"] = np.arange(len(monthly))

            if len(monthly) >= 2:
                model = LinearRegression()
                model.fit(monthly[["t"]], monthly["Sales"])

                future_t = np.arange(len(monthly), len(monthly) + forecast_periods)
                future_sales = model.predict(future_t.reshape(-1, 1))
                future_dates = pd.date_range(
                    monthly["Order Date"].max() + pd.offsets.MonthBegin(1),
                    periods=forecast_periods, freq="MS"
                )

                forecast_df = pd.DataFrame({"Order Date": future_dates, "Sales": future_sales, "Type": "Forecast"})
                monthly_labeled = monthly[["Order Date", "Sales"]].copy()
                monthly_labeled["Type"] = "Actual"
                combined = pd.concat([monthly_labeled, forecast_df], ignore_index=True)

                fig = px.line(
                    combined, x="Order Date", y="Sales", color="Type",
                    color_discrete_map={"Actual": SALES_COLOR, "Forecast": ACCENT_COLOR}
                )
                fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
                st.plotly_chart(fig, use_container_width=True)
                st.caption(
                    "Forecast uses a simple linear regression trend line and is "
                    "illustrative only, not a substitute for a proper forecasting model."
                )
            else:
                st.warning("Not enough historical monthly data points to forecast.")
        else:
            st.warning("Install scikit-learn (`pip install scikit-learn`) to enable sales forecasting.")

    # ---------------------------------------------------
    # AI ASSISTANT
    # ---------------------------------------------------
    section_title("🤖 Ask SmartAnalytics")

    st.markdown('<div class="ai-box">', unsafe_allow_html=True)
    q_col, b_col = st.columns([5, 1])
    with q_col:
        user_question = st.text_input(
            "Question", placeholder="e.g. highest sales region, top 5 products, average profit...",
            label_visibility="collapsed"
        )
    with b_col:
        ask_clicked = st.button("Ask", use_container_width=True)

    if user_question and (ask_clicked or user_question):
        answer = answer_question(df, user_question)
        st.markdown(f'<div class="ai-answer">{answer}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------------------------------------------
    # BUSINESS INSIGHTS
    # ---------------------------------------------------
    section_title("⭐ Business Insights")

    cards_html = ""
    if "Region" in df.columns and "Sales" in df.columns:
        best_region = df.groupby("Region")["Sales"].sum().idxmax()
        cards_html += insight_card_html("Best Region", best_region)
    if "Product Name" in df.columns and "Sales" in df.columns:
        top_product = df.groupby("Product Name")["Sales"].sum().idxmax()
        cards_html += insight_card_html("Top Product", top_product)
    if "Sales" in df.columns and "Profit" in df.columns and df["Sales"].sum() != 0:
        margin = (df["Profit"].sum() / df["Sales"].sum()) * 100
        cards_html += insight_card_html("Profit Margin", f"{margin:.2f}%")
    if "Segment" in df.columns:
        top_segment = df["Segment"].value_counts().idxmax()
        cards_html += insight_card_html("Largest Segment", top_segment)
    if "Category" in df.columns and "Sales" in df.columns:
        best_category = df.groupby("Category")["Sales"].sum().idxmax()
        cards_html += insight_card_html("Best Category", best_category)
    if "Discount" in df.columns:
        cards_html += insight_card_html("Avg Discount", f"{df['Discount'].mean() * 100:.2f}%")

    ic1, ic2, ic3 = st.columns(3)
    cols = [ic1, ic2, ic3]
    card_list = re.findall(r'<div class="insight-card">.*?</div>\s*</div>', cards_html, re.DOTALL)
    for i, card in enumerate(card_list):
        cols[i % 3].markdown(card, unsafe_allow_html=True)

    # ---------------------------------------------------
    # EXPORT
    # ---------------------------------------------------
    section_title("📤 Export Report")

    e1, e2, e3, e4 = st.columns(4)

    with e1:
        st.markdown('<div class="export-card">', unsafe_allow_html=True)
        st.write("📄 **PDF**")
        if FPDF_AVAILABLE:
            pdf_bytes = generate_pdf_report(df)
            st.download_button("⬇ Download", data=pdf_bytes, file_name="dashboard_report.pdf",
                                mime="application/pdf", use_container_width=True)
        else:
            st.caption("Install `fpdf2` to enable.")
        st.markdown('</div>', unsafe_allow_html=True)

    with e2:
        st.markdown('<div class="export-card">', unsafe_allow_html=True)
        st.write("📊 **Excel**")
        if OPENPYXL_AVAILABLE:
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="Data", index=False)
                df.describe(include="all").to_excel(writer, sheet_name="Summary")
            st.download_button("⬇ Download", data=excel_buffer.getvalue(), file_name="dashboard_data.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                use_container_width=True)
        else:
            st.caption("Install `openpyxl` to enable.")
        st.markdown('</div>', unsafe_allow_html=True)

    with e3:
        st.markdown('<div class="export-card">', unsafe_allow_html=True)
        st.write("🧾 **CSV**")
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇ Download", data=csv, file_name="filtered_data.csv",
                            mime="text/csv", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with e4:
        st.markdown('<div class="export-card">', unsafe_allow_html=True)
        st.write("📷 **Chart PNG**")
        if "Sales" in df.columns and "Profit" in df.columns and KALEIDO_AVAILABLE:
            export_fig = px.scatter(df, x="Sales", y="Profit", color_discrete_sequence=[SALES_COLOR])
            img_bytes = export_fig.to_image(format="png")
            st.download_button("⬇ Download", data=img_bytes, file_name="profit_vs_sales.png",
                                mime="image/png", use_container_width=True)
        else:
            st.caption("Install `kaleido` to enable.")
        st.markdown('</div>', unsafe_allow_html=True)

else:
    st.info("⬆️ Upload a CSV or Excel file from the sidebar to get started.")

# ---------------------------------------------------
# Footer
# ---------------------------------------------------
st.markdown(
    """
    <div class="dashboard-footer">
        <b>SmartAnalytics</b> v1.0 &nbsp;|&nbsp; Developed by <b>Akash Rupnar</b><br>
        Python • Pandas • Plotly • Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
