import io
import os
import tempfile
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)

st.set_page_config(page_title="Executive Business Report", page_icon="📄", layout="wide")

# ============================================================
# Guard: dataset must exist
# ============================================================
if "df" not in st.session_state:
    st.warning("⚠️ Please upload a dataset from the Dashboard first.")
    st.stop()

df = st.session_state["df"]
DATASET_NAME = st.session_state.get("dataset_name", "Uploaded Dataset")
LOGO_PATH = st.session_state.get("logo_path", "assets/logo.png")
DEVELOPER_NAME = st.session_state.get("developer_name", "SmartAnalytics Team")

# ============================================================
# Helpers: flexible column resolution
# ============================================================
COLUMN_CANDIDATES = {
    "sales": ["Sales", "sales", "Revenue", "Total Sales"],
    "profit": ["Profit", "profit", "Total Profit"],
    "region": ["Region", "region"],
    "category": ["Category", "category"],
    "sub_category": ["Sub-Category", "SubCategory", "sub_category"],
    "customer": ["Customer Name", "Customer", "customer_name"],
    "product": ["Product Name", "Product", "product_name"],
    "order_id": ["Order ID", "OrderID", "order_id"],
    "order_date": ["Order Date", "OrderDate", "order_date", "Date"],
    "discount": ["Discount", "discount"],
    "quantity": ["Quantity", "quantity", "Qty"],
}


def find_col(key):
    for name in COLUMN_CANDIDATES.get(key, []):
        if name in df.columns:
            return name
    return None


COL = {key: find_col(key) for key in COLUMN_CANDIDATES}

# Parse order date if present
if COL["order_date"]:
    df["_parsed_date"] = pd.to_datetime(df[COL["order_date"]], errors="coerce")
else:
    df["_parsed_date"] = pd.NaT

HAS_SALES = COL["sales"] is not None
HAS_PROFIT = COL["profit"] is not None

st.title("📄 Executive Business Report")

# ============================================================
# SECTION 1 — Executive Summary
# ============================================================
st.markdown("### Executive Summary")

report_date = datetime.now().strftime("%d %B %Y, %I:%M %p")
missing_values = int(df.isna().sum().sum())
duplicate_rows = int(df.duplicated().sum())

summary_cols = st.columns(2)
with summary_cols[0]:
    st.info(
        f"**Report Date:** {report_date}\n\n"
        f"**Dataset:** {DATASET_NAME}\n\n"
        f"**Rows:** {len(df):,}\n\n"
        f"**Columns:** {len(df.columns)}"
    )
with summary_cols[1]:
    st.success(
        f"**Status:** Completed\n\n"
        f"**Missing Values:** {missing_values:,}\n\n"
        f"**Duplicate Rows:** {duplicate_rows:,}"
    )

st.divider()

# ============================================================
# SECTION 2 — KPI Summary
# ============================================================
st.markdown("### 📊 KPI Summary")

total_sales = df[COL["sales"]].sum() if HAS_SALES else None
total_profit = df[COL["profit"]].sum() if HAS_PROFIT else None
total_orders = df[COL["order_id"]].nunique() if COL["order_id"] else len(df)
total_customers = df[COL["customer"]].nunique() if COL["customer"] else None
total_categories = df[COL["category"]].nunique() if COL["category"] else None
total_regions = df[COL["region"]].nunique() if COL["region"] else None

kpi_cols = st.columns(6)
kpi_defs = [
    ("💰 Total Sales", f"₹{total_sales:,.2f}" if total_sales is not None else "N/A"),
    ("📈 Total Profit", f"₹{total_profit:,.2f}" if total_profit is not None else "N/A"),
    ("📦 Orders", f"{total_orders:,}"),
    ("👥 Customers", f"{total_customers:,}" if total_customers is not None else "N/A"),
    ("🛒 Categories", f"{total_categories}" if total_categories is not None else "N/A"),
    ("🌍 Regions", f"{total_regions}" if total_regions is not None else "N/A"),
]
for c, (label, value) in zip(kpi_cols, kpi_defs):
    with c:
        st.metric(label, value)

st.divider()

# ============================================================
# SECTION 3 — Executive Insights
# ============================================================
st.markdown("### 🧭 Executive Insights")

best_region = worst_region = best_category = worst_category = None
top_customer = top_product = best_month = None
profit_margin = None

if COL["region"] and HAS_SALES:
    region_sales = df.groupby(COL["region"])[COL["sales"]].sum().sort_values(ascending=False)
    if len(region_sales):
        best_region, worst_region = region_sales.idxmax(), region_sales.idxmin()

if COL["category"] and HAS_PROFIT:
    cat_profit = df.groupby(COL["category"])[COL["profit"]].sum().sort_values(ascending=False)
    if len(cat_profit):
        best_category, worst_category = cat_profit.idxmax(), cat_profit.idxmin()
elif COL["category"] and HAS_SALES:
    cat_sales = df.groupby(COL["category"])[COL["sales"]].sum().sort_values(ascending=False)
    if len(cat_sales):
        best_category, worst_category = cat_sales.idxmax(), cat_sales.idxmin()

if COL["customer"] and HAS_SALES:
    cust_sales = df.groupby(COL["customer"])[COL["sales"]].sum().sort_values(ascending=False)
    if len(cust_sales):
        top_customer = cust_sales.idxmax()

if COL["product"] and HAS_SALES:
    prod_sales = df.groupby(COL["product"])[COL["sales"]].sum().sort_values(ascending=False)
    if len(prod_sales):
        top_product = prod_sales.idxmax()

if df["_parsed_date"].notna().any() and HAS_SALES:
    monthly = df.dropna(subset=["_parsed_date"]).groupby(
        df["_parsed_date"].dt.to_period("M")
    )[COL["sales"]].sum()
    if len(monthly):
        best_month = str(monthly.idxmax())

if HAS_SALES and HAS_PROFIT and total_sales:
    profit_margin = (total_profit / total_sales) * 100

insight_cols = st.columns(2)
insight_rows = [
    ("🏆 Best Region", best_region),
    ("📉 Worst Region", worst_region),
    ("💰 Best Category", best_category),
    ("📦 Worst Category", worst_category),
    ("👤 Top Customer", top_customer),
    ("⭐ Top Product", top_product),
    ("📈 Best Month", best_month),
    ("💹 Profit Margin", f"{profit_margin:.1f}%" if profit_margin is not None else None),
]
for i, (label, value) in enumerate(insight_rows):
    with insight_cols[i % 2]:
        st.write(f"**{label}:** {value if value is not None else '—'}")

st.divider()

# ============================================================
# SECTION 4 — Business Recommendations
# ============================================================
st.markdown("### 💡 Business Recommendations")

recommendations = []

if best_category:
    recommendations.append(f"Increase investment in **{best_category}** — it is the strongest performing category.")
if worst_category and COL["discount"]:
    avg_discount_worst = df[df[COL["category"]] == worst_category][COL["discount"]].mean()
    recommendations.append(
        f"Review discount levels in **{worst_category}** (avg discount ≈ {avg_discount_worst:.1%}); "
        "reducing discounts here may improve margins."
    )
elif worst_category:
    recommendations.append(f"Investigate underperformance in **{worst_category}** and consider a pricing review.")
if best_region:
    recommendations.append(f"Focus marketing and inventory efforts on the **{best_region}** region.")
if worst_region and best_region and worst_region != best_region:
    recommendations.append(f"Develop a growth plan for the **{worst_region}** region, which lags behind other regions.")
if COL["product"] and HAS_SALES:
    prod_sales_all = df.groupby(COL["product"])[COL["sales"]].sum().sort_values()
    if len(prod_sales_all) > 0:
        low_products = list(prod_sales_all.head(3).index)
        recommendations.append(
            "Improve or reconsider low-performing products: " + ", ".join(low_products) + "."
        )
if profit_margin is not None and profit_margin < 15:
    recommendations.append(
        f"Overall profit margin is {profit_margin:.1f}%, which is relatively thin — "
        "review cost structure and discounting strategy."
    )

if not recommendations:
    recommendations.append("Not enough columns (Sales/Profit/Category/Region) available to generate recommendations.")

for i, rec in enumerate(recommendations, start=1):
    st.markdown(f"**Recommendation {i}**")
    st.write(rec)

st.divider()

# ============================================================
# Chart builders (matplotlib, reused for on-page display + PDF)
# ============================================================
chart_images = {}  # name -> PNG bytes, used later for PDF embedding


def fig_to_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    plt.close(fig)
    return buf


def render_chart(key, title, builder):
    """builder() returns a matplotlib fig or None."""
    fig = builder()
    if fig is None:
        st.caption(f"⚠️ Not enough data to build: {title}")
        return
    buf = fig_to_bytes(fig)
    chart_images[key] = buf.getvalue()
    st.image(buf, caption=title, width="stretch")


# ============================================================
# SECTION 5 — Charts
# ============================================================
st.markdown("### 📈 Charts")

chart_tabs = st.tabs(["Sales Trend", "Profit Trend", "Region", "Category", "Top Customers"])

with chart_tabs[0]:
    def build_sales_trend():
        if not (HAS_SALES and df["_parsed_date"].notna().any()):
            return None
        monthly_sales = df.dropna(subset=["_parsed_date"]).groupby(
            df["_parsed_date"].dt.to_period("M")
        )[COL["sales"]].sum()
        if monthly_sales.empty:
            return None
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.plot(monthly_sales.index.astype(str), monthly_sales.values, marker="o", color="#2563eb")
        ax.set_title("Monthly Sales")
        ax.set_ylabel("Sales")
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        return fig
    render_chart("sales_trend", "Monthly Sales", build_sales_trend)

with chart_tabs[1]:
    def build_profit_trend():
        if not (HAS_PROFIT and df["_parsed_date"].notna().any()):
            return None
        monthly_profit = df.dropna(subset=["_parsed_date"]).groupby(
            df["_parsed_date"].dt.to_period("M")
        )[COL["profit"]].sum()
        if monthly_profit.empty:
            return None
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.plot(monthly_profit.index.astype(str), monthly_profit.values, marker="o", color="#16a34a")
        ax.set_title("Monthly Profit")
        ax.set_ylabel("Profit")
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        return fig
    render_chart("profit_trend", "Monthly Profit", build_profit_trend)

with chart_tabs[2]:
    def build_region_chart():
        if not (COL["region"] and HAS_SALES):
            return None
        rs = df.groupby(COL["region"])[COL["sales"]].sum().sort_values(ascending=False)
        if rs.empty:
            return None
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.bar(rs.index.astype(str), rs.values, color="#f59e0b")
        ax.set_title("Sales by Region")
        ax.set_ylabel("Sales")
        fig.tight_layout()
        return fig
    render_chart("region_chart", "Sales by Region", build_region_chart)

with chart_tabs[3]:
    def build_category_chart():
        val_col = COL["profit"] if HAS_PROFIT else COL["sales"]
        label = "Profit" if HAS_PROFIT else "Sales"
        if not (COL["category"] and val_col):
            return None
        cs = df.groupby(COL["category"])[val_col].sum().sort_values(ascending=False)
        if cs.empty:
            return None
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.bar(cs.index.astype(str), cs.values, color="#dc2626")
        ax.set_title(f"{label} by Category")
        ax.set_ylabel(label)
        fig.tight_layout()
        return fig
    render_chart("category_chart", "Profit by Category", build_category_chart)

with chart_tabs[4]:
    def build_customer_chart():
        if not (COL["customer"] and HAS_SALES):
            return None
        cs = df.groupby(COL["customer"])[COL["sales"]].sum().sort_values(ascending=False).head(10)
        if cs.empty:
            return None
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.barh(cs.index.astype(str)[::-1], cs.values[::-1], color="#7c3aed")
        ax.set_title("Top Customers")
        ax.set_xlabel("Sales")
        fig.tight_layout()
        return fig
    render_chart("customer_chart", "Top Customers", build_customer_chart)

st.divider()

# ============================================================
# SECTION 6 — Dataset Quality
# ============================================================
st.markdown("### 🧹 Dataset Quality")

numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
memory_usage_mb = df.memory_usage(deep=True).sum() / (1024 ** 2)

quality_cols = st.columns(4)
quality_data = [
    ("Rows", f"{len(df):,}"),
    ("Columns", f"{len(df.columns)}"),
    ("Missing Values", f"{missing_values:,}"),
    ("Duplicate Rows", f"{duplicate_rows:,}"),
    ("Memory Usage", f"{memory_usage_mb:.2f} MB"),
    ("Numeric Columns", f"{len(numeric_cols)}"),
    ("Categorical Columns", f"{len(categorical_cols)}"),
]
for i, (label, value) in enumerate(quality_data):
    with quality_cols[i % 4]:
        st.metric(label, value)

st.divider()

# ============================================================
# SECTION 7 — Statistical Summary
# ============================================================
st.markdown("### 📐 Statistical Summary")

if numeric_cols:
    stats_df = pd.DataFrame({
        "Mean": df[numeric_cols].mean(),
        "Median": df[numeric_cols].median(),
        "Std Dev": df[numeric_cols].std(),
        "Minimum": df[numeric_cols].min(),
        "Maximum": df[numeric_cols].max(),
        "Variance": df[numeric_cols].var(),
    }).round(2)
    st.dataframe(stats_df, width="stretch")
else:
    st.caption("No numeric columns available for statistical summary.")

st.divider()

# ============================================================
# SECTION 8 — AI Insights (richer)
# ============================================================
st.markdown("### 🤖 AI Business Insights")

ai_insights = []

if best_region and HAS_SALES:
    ai_insights.append(f"✔ **{best_region}** contributes the highest revenue.")
if COL["category"] and HAS_SALES and total_sales:
    cat_share = df.groupby(COL["category"])[COL["sales"]].sum().sort_values(ascending=False)
    if len(cat_share):
        top_cat_name = cat_share.index[0]
        top_cat_share = cat_share.iloc[0] / total_sales * 100
        ai_insights.append(f"✔ **{top_cat_name}** contributes {top_cat_share:.0f}% of total sales.")
if worst_category:
    ai_insights.append(f"✔ **{worst_category}** has the lowest profit among categories.")
if COL["discount"]:
    avg_discount = df[COL["discount"]].mean()
    if avg_discount > 0.15:
        ai_insights.append(f"✔ Average discount is high, at {avg_discount:.1%}.")
    else:
        ai_insights.append(f"✔ Average discount is moderate, at {avg_discount:.1%}.")
if profit_margin is not None:
    ai_insights.append(f"✔ Overall profit margin is {profit_margin:.1f}%.")
if best_month:
    ai_insights.append(f"✔ Sales peaked during **{best_month}**.")

if not ai_insights:
    ai_insights.append("Not enough columns available to generate AI insights.")

for insight in ai_insights:
    st.write(insight)

st.divider()

# ============================================================
# SECTION 9 & 10 — PDF build + Export Options
# ============================================================
st.markdown("### 📥 Download Report")


def build_pdf():
    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    heading_style = styles["Heading2"]
    body_style = styles["BodyText"]
    footer_style = ParagraphStyle(
        "Footer", parent=styles["Normal"], fontSize=8, textColor=colors.grey
    )

    temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    doc = SimpleDocTemplate(
        temp_pdf.name, pagesize=A4,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
    )
    story = []

    # --- Title & logo ---
    if os.path.exists(LOGO_PATH):
        try:
            story.append(Image(LOGO_PATH, width=3 * cm, height=3 * cm))
            story.append(Spacer(1, 8))
        except Exception:
            pass
    story.append(Paragraph("DataSpark Executive Business Report", title_style))
    story.append(Paragraph(f"Report Date: {report_date}", body_style))
    story.append(Paragraph(f"Dataset: {DATASET_NAME}", body_style))
    story.append(Spacer(1, 12))

    # --- KPIs table ---
    story.append(Paragraph("KPI Summary", heading_style))
    kpi_table_data = [["Metric", "Value"]] + [
        [label.split(" ", 1)[1] if " " in label else label, value]
        for label, value in kpi_defs
    ]
    kpi_table = Table(kpi_table_data, hAlign="LEFT", colWidths=[7 * cm, 7 * cm])
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 12))

    # --- Insights ---
    story.append(Paragraph("Executive Insights", heading_style))
    for label, value in insight_rows:
        story.append(Paragraph(f"{label}: {value if value is not None else '—'}", body_style))
    story.append(Spacer(1, 12))

    # --- Recommendations ---
    story.append(Paragraph("Business Recommendations", heading_style))
    for i, rec in enumerate(recommendations, start=1):
        story.append(Paragraph(f"<b>Recommendation {i}:</b> {rec}", body_style))
    story.append(Spacer(1, 12))

    # --- AI Insights ---
    story.append(Paragraph("AI Business Insights", heading_style))
    for insight in ai_insights:
        story.append(Paragraph(insight.replace("✔", "-"), body_style))
    story.append(PageBreak())

    # --- Charts ---
    story.append(Paragraph("Charts", heading_style))
    chart_titles = {
        "sales_trend": "Monthly Sales",
        "profit_trend": "Monthly Profit",
        "region_chart": "Sales by Region",
        "category_chart": "Profit by Category",
        "customer_chart": "Top Customers",
    }
    for key, title in chart_titles.items():
        if key in chart_images:
            story.append(Paragraph(title, styles["Heading3"]))
            img_buf = io.BytesIO(chart_images[key])
            story.append(Image(img_buf, width=15 * cm, height=7.5 * cm))
            story.append(Spacer(1, 10))

    # --- Dataset Quality & Stats ---
    story.append(PageBreak())
    story.append(Paragraph("Dataset Quality", heading_style))
    for label, value in quality_data:
        story.append(Paragraph(f"{label}: {value}", body_style))
    story.append(Spacer(1, 12))

    if numeric_cols:
        story.append(Paragraph("Statistical Summary", heading_style))
        stats_table_data = [["Column", "Mean", "Median", "Std Dev", "Min", "Max", "Variance"]]
        for col_name, row in stats_df.iterrows():
            stats_table_data.append([col_name] + [f"{v:,.2f}" for v in row.tolist()])
        stats_table = Table(stats_table_data, hAlign="LEFT")
        stats_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16a34a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
        ]))
        story.append(stats_table)

    # --- Footer ---
    story.append(Spacer(1, 24))
    story.append(Paragraph(
        f"Generated by SmartAnalytics · Developed by {DEVELOPER_NAME} · {report_date}",
        footer_style
    ))

    doc.build(story)
    with open(temp_pdf.name, "rb") as f:
        return f.read()


export_cols = st.columns(4)

with export_cols[0]:
    if st.button("📄 Generate PDF Report"):
        pdf_bytes = build_pdf()
        st.session_state["_pdf_bytes"] = pdf_bytes
    if "_pdf_bytes" in st.session_state:
        st.download_button(
            "Download PDF",
            data=st.session_state["_pdf_bytes"],
            file_name="Executive_Business_Report.pdf",
            mime="application/pdf",
        )

with export_cols[1]:
    excel_buf = io.BytesIO()
    with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
        df.drop(columns=["_parsed_date"], errors="ignore").to_excel(writer, index=False, sheet_name="Data")
        if numeric_cols:
            stats_df.to_excel(writer, sheet_name="Statistics")
    st.download_button(
        "Download Excel",
        data=excel_buf.getvalue(),
        file_name="Business_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

with export_cols[2]:
    csv_bytes = df.drop(columns=["_parsed_date"], errors="ignore").to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download CSV",
        data=csv_bytes,
        file_name="Business_Report.csv",
        mime="text/csv",
    )

with export_cols[3]:
    json_bytes = df.drop(columns=["_parsed_date"], errors="ignore").to_json(orient="records", date_format="iso").encode("utf-8")
    st.download_button(
        "Download JSON",
        data=json_bytes,
        file_name="Business_Report.json",
        mime="application/json",
    )

st.success("✅ Report generated successfully!")