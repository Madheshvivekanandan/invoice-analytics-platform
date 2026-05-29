"""
Page 3: Invoice Explorer – Browse, search, and filter all processed invoices.
"""
import streamlit as st
import pandas as pd
from app.database.connection import get_session, init_db
from sqlalchemy import text

st.title("🔍 Invoice Explorer")
st.markdown("Browse, search, and filter all processed invoices.")

init_db()
db = get_session()

try:
    rows = db.execute(text("""
        SELECT i.id, i.invoice_number, i.invoice_date, i.due_date,
               i.currency, i.total_amount, i.tax_amount, i.status,
               i.file_name, i.created_at,
               v.name AS vendor_name,
               er.quality_score, er.missing_fields
        FROM invoices i
        LEFT JOIN vendors v ON i.vendor_id = v.id
        LEFT JOIN extraction_results er ON er.invoice_id = i.id
        ORDER BY i.created_at DESC
    """)).fetchall()
    df = pd.DataFrame([dict(r._mapping) for r in rows])
finally:
    db.close()

if df.empty:
    st.info("No invoices found. Upload an invoice on the Upload page first.")
    st.stop()

# ── Summary KPIs ──────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("📄 Total Invoices", len(df))
k2.metric("🏢 Unique Vendors", df["vendor_name"].nunique())
total_spend = pd.to_numeric(df["total_amount"], errors="coerce").sum()
k3.metric("💰 Total Spend", f"${total_spend:,.0f}")
avg_q = pd.to_numeric(df["quality_score"], errors="coerce").mean()
k4.metric("🎯 Avg Quality", f"{avg_q:.1f}" if not pd.isna(avg_q) else "N/A")

st.divider()

# ── Filters ───────────────────────────────────────────────────────────────────
with st.expander("🔎 Search & Filter", expanded=True):
    fc1, fc2, fc3 = st.columns([2, 2, 1])
    with fc1:
        search = st.text_input("Search invoice # or vendor", placeholder="e.g. INV-001 or Acme Corp")
    with fc2:
        vendors = ["All"] + sorted(df["vendor_name"].dropna().unique().tolist())
        vendor_filter = st.selectbox("Filter by Vendor", vendors)
    with fc3:
        status_filter = st.selectbox("Status", ["All", "processed", "pending", "failed"])

# Apply filters
filtered = df.copy()
if search:
    mask = (
        filtered["invoice_number"].fillna("").str.contains(search, case=False) |
        filtered["vendor_name"].fillna("").str.contains(search, case=False) |
        filtered["file_name"].fillna("").str.contains(search, case=False)
    )
    filtered = filtered[mask]
if vendor_filter != "All":
    filtered = filtered[filtered["vendor_name"] == vendor_filter]
if status_filter != "All":
    filtered = filtered[filtered["status"] == status_filter]

st.caption(f"Showing {len(filtered)} of {len(df)} invoices")

# ── Table ─────────────────────────────────────────────────────────────────────
display_df = filtered[[
    "id", "invoice_number", "vendor_name", "invoice_date",
    "total_amount", "currency", "status", "quality_score", "file_name"
]].copy()
display_df.columns = ["ID", "Invoice #", "Vendor", "Date", "Amount", "Currency", "Status", "Quality", "File"]
display_df["Amount"] = pd.to_numeric(display_df["Amount"], errors="coerce").map(
    lambda x: f"${x:,.2f}" if pd.notna(x) else "—"
)
display_df["Quality"] = pd.to_numeric(display_df["Quality"], errors="coerce").map(
    lambda x: f"{x:.1f}" if pd.notna(x) else "—"
)
display_df["Date"] = pd.to_datetime(display_df["Date"], errors="coerce").dt.strftime("%Y-%m-%d").fillna("—")
display_df["Invoice #"] = display_df["Invoice #"].fillna("—")
display_df["Vendor"] = display_df["Vendor"].fillna("Unknown")

st.dataframe(display_df, use_container_width=True, hide_index=True)

# ── View Detail Button ────────────────────────────────────────────────────────
st.divider()
st.subheader("📋 View Invoice Detail")
if not filtered.empty:
    invoice_ids = filtered["id"].tolist()
    sel_id = st.selectbox(
        "Select Invoice ID to view details",
        options=invoice_ids,
        format_func=lambda x: f"ID {x} — {filtered[filtered['id']==x]['invoice_number'].values[0] or filtered[filtered['id']==x]['file_name'].values[0]}"
    )
    if st.button("📋 Open Invoice Viewer", type="primary"):
        st.session_state["view_invoice_id"] = int(sel_id)
        st.switch_page("ui/pages/viewer.py")

