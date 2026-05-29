"""
Invoice Analytics Platform — Main Streamlit Entry Point
"""
import os
import streamlit as st
from app.database.connection import init_db

# Initialize database tables
init_db()

st.set_page_config(
    page_title="Invoice Analytics Platform",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Sidebar branding injected above nav via ::before ── */
    [data-testid="stSidebarNav"]::before {
        content: "🧾  Invoice Platform";
        display: block;
        font-size: 1.25rem;
        font-weight: 700;
        color: #FFFFFF;
        padding: 1.25rem 1rem 0.75rem 1rem;
        letter-spacing: 0.01em;
        border-bottom: 1px solid #334155;
        margin-bottom: 0.5rem;
    }

    /* ── Sidebar background ── */
    div[data-testid="stSidebarContent"] { background: #1e293b; }
    section[data-testid="stSidebar"] .stMarkdown { color: #94a3b8; }

    /* ── Metric cards ── */
    [data-testid="stMetric"] {
        background: #1e293b;
        border-radius: 8px;
        padding: 12px;
        border: 1px solid #334155;
    }
    [data-testid="stMetricLabel"] { font-size: 13px !important; color: #94a3b8 !important; }
    [data-testid="stMetricValue"] { color: #FFFFFF !important; font-weight: 700 !important; }

    /* ── Main content top padding ── */
    .main > div { padding-top: 1rem; }
</style>
""", unsafe_allow_html=True)

# ── Pages ─────────────────────────────────────────────────────────────────────
pages_dir = os.path.join(os.path.dirname(__file__), "ui", "pages")
pages = {
    "📤 Upload Invoice":   os.path.join(pages_dir, "upload.py"),
    "📊 Dashboard":        os.path.join(pages_dir, "dashboard.py"),
    "🔍 Invoice Explorer": os.path.join(pages_dir, "explorer.py"),
    "📋 Invoice Viewer":   os.path.join(pages_dir, "viewer.py"),
    "📝 Processing Logs":  os.path.join(pages_dir, "logs.py"),
}

pg = st.navigation([st.Page(v, title=k) for k, v in pages.items()])
pg.run()
