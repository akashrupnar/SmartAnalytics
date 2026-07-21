import streamlit as st

st.set_page_config(
    page_title="SmartAnalytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# Global CSS — purple theme, section labels, dataset card, footer
# ------------------------------------------------------------------
st.markdown("""
<style>
:root {
    --sa-purple: #6C5CE7;
    --sa-purple-light: #F1EEFE;
    --sa-text-dark: #1A1A2E;
    --sa-text-gray: #8A8A9A;
}

/* Section labels (MAIN, ANALYSIS, ...) */
section[data-testid="stSidebar"] .stMarkdown p {
    font-size: 12px;
}

/* Sidebar nav links */
section[data-testid="stSidebar"] div[data-testid="stPageLink"] a,
section[data-testid="stSidebar"] nav a {
    border-radius: 8px;
    font-weight: 500;
    color: var(--sa-text-dark) !important;
}

/* Selected/active nav link */
section[data-testid="stSidebar"] nav a[aria-current="page"] {
    background-color: var(--sa-purple-light) !important;
    color: var(--sa-purple) !important;
    font-weight: 700;
}

/* Sidebar section headers */
.sa-section-label {
    text-transform: uppercase;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.05em;
    color: var(--sa-purple);
    margin: 18px 0 4px 0;
}

/* Dataset status card */
.sa-dataset-card {
    background-color: #EAF9EF;
    border: 1px solid #CFF0DA;
    border-radius: 10px;
    padding: 12px 14px;
    margin-top: 16px;
    font-size: 13px;
}
.sa-dataset-card .sa-title {
    font-weight: 700;
    color: var(--sa-text-dark);
    margin-bottom: 4px;
}
.sa-dataset-card .sa-status-ok {
    color: #1E8E4B;
    font-weight: 600;
}
.sa-dataset-card .sa-stats {
    display: flex;
    justify-content: space-between;
    margin-top: 8px;
}
.sa-dataset-card .sa-stat-label {
    font-size: 11px;
    color: var(--sa-text-gray);
}
.sa-dataset-card .sa-stat-value {
    font-weight: 700;
    font-size: 15px;
    color: var(--sa-text-dark);
}

/* Footer (developer credit) */
.sa-footer {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 20px;
    padding-top: 14px;
    border-top: 1px solid #ECECEC;
}
.sa-footer .sa-avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background-color: var(--sa-purple-light);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
}
.sa-footer .sa-dev-name {
    font-size: 13px;
    font-weight: 600;
    color: var(--sa-text-dark);
}
.sa-footer .sa-version {
    font-size: 11px;
    color: var(--sa-text-gray);
}
</style>
""", unsafe_allow_html=True)

# # ------------------------------------------------------------------
# # Sidebar header — logo + title
# # ------------------------------------------------------------------
# with st.sidebar:
#     st.markdown("""
#     <div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">
#         <div style="font-size:28px;">📉</div>
#         <div style="font-size:22px; font-weight:800; color:#1A1A2E;">SmartAnalytics</div>
#     </div>
#     <div style="color:#6C5CE7; font-weight:600; font-size:14px; margin-bottom:10px;">
#         AI-Powered Business<br>Intelligence Platform
#     </div>
#     """, unsafe_allow_html=True)

# ------------------------------------------------------------------
# Pages
# ------------------------------------------------------------------
home = st.Page("views/home.py", title="Home", icon="🏠", default=True)
dashboard = st.Page("views/dashboard.py", title="Dashboard", icon="📊")
analytics = st.Page("views/analytics.py", title="Analytics", icon="📈")
ai_assistant = st.Page("views/ai_assistant.py", title="AI Assistant", icon="🤖")
reports = st.Page("views/reports.py", title="Reports", icon="📄")
dataset_manager = st.Page("views/dataset_manager.py", title="Dataset Manager", icon="🗂")
about = st.Page("views/about.py", title="About", icon="ℹ️")

pg = st.navigation(
    {
        "MAIN": [home],
        "ANALYSIS": [dashboard, analytics],
        "AI TOOLS": [ai_assistant],
        "REPORTING": [reports],
        "DATA MANAGEMENT": [dataset_manager],
        "INFORMATION": [about],
    }
)

pg.run()
