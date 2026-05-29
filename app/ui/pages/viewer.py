"""
Page 4: Invoice Viewer – Detailed view of a single invoice.
"""
import streamlit as st
import pandas as pd
from app.database.connection import get_session, init_db
from sqlalchemy import text

st.title("📋 Invoice Viewer")

init_db()

# ── Invoice selector ──────────────────────────────────────────────────────────
db = get_session()
try:
    id_rows = db.execute(text("""
        SELECT i.id, i.invoice_number, i.file_name
        FROM invoices i ORDER BY i.created_at DESC
    """)).fetchall()
    all_invoices = [dict(r._mapping) for r in id_rows]
finally:
    db.close()

if not all_invoices:
    st.info("No invoices found. Upload an invoice first.")
    st.stop()

# Default from Explorer navigation
default_id = st.session_state.get("view_invoice_id", all_invoices[0]["id"])
id_options  = [r["id"] for r in all_invoices]
default_idx = id_options.index(default_id) if default_id in id_options else 0

selected_id = st.selectbox(
    "Select Invoice",
    options=id_options,
    index=default_idx,
    format_func=lambda x: next(
        (f"ID {r['id']} — {r['invoice_number'] or r['file_name']}" for r in all_invoices if r["id"] == x), str(x)
    ),
)
st.session_state["view_invoice_id"] = selected_id

# ── Load selected invoice ─────────────────────────────────────────────────────
db = get_session()
try:
    inv_row = db.execute(text("""
        SELECT i.*, v.name AS vendor_name, v.address AS vendor_address,
               v.tax_id AS vendor_tax_id, v.iban AS vendor_iban
        FROM invoices i
        LEFT JOIN vendors v ON i.vendor_id = v.id
        WHERE i.id = :iid
    """), {"iid": selected_id}).fetchone()

    line_rows = db.execute(text("""
        SELECT description, quantity, unit, unit_price, net_worth, vat_rate, gross_worth
        FROM invoice_line_items WHERE invoice_id = :iid ORDER BY id
    """), {"iid": selected_id}).fetchall()

    ext_row = db.execute(text("""
        SELECT quality_score, missing_fields, confidence_scores, structured_json, raw_markdown
        FROM extraction_results WHERE invoice_id = :iid
    """), {"iid": selected_id}).fetchone()
finally:
    db.close()

if not inv_row:
    st.error("Invoice not found.")
    st.stop()

inv = dict(inv_row._mapping)
line_items = [dict(r._mapping) for r in line_rows]
ext = dict(ext_row._mapping) if ext_row else {}

st.divider()

# ── Header row ────────────────────────────────────────────────────────────────
q = float(ext.get("quality_score") or 0)
color = "🟢" if q >= 75 else ("🟡" if q >= 50 else "🔴")
st.markdown(f"### Invoice `{inv.get('invoice_number') or '—'}` &nbsp; {color} Quality: **{q:.1f}/100**",
            unsafe_allow_html=True)

# ── Invoice Meta ──────────────────────────────────────────────────────────────
st.subheader("🧾 Invoice Details")
mc1, mc2, mc3, mc4 = st.columns(4)
mc1.metric("Invoice #",    inv.get("invoice_number") or "—")
mc2.metric("Invoice Date", str(inv.get("invoice_date") or "—"))
mc3.metric("Due Date",     str(inv.get("due_date") or "—"))
mc4.metric("Currency",     inv.get("currency") or "—")

mc5, mc6, mc7, mc8 = st.columns(4)
mc5.metric("Subtotal",     f"${float(inv['subtotal']):,.2f}"      if inv.get("subtotal")     else "—")
mc6.metric("Tax Amount",   f"${float(inv['tax_amount']):,.2f}"    if inv.get("tax_amount")   else "—")
mc7.metric("Total Amount", f"${float(inv['total_amount']):,.2f}"  if inv.get("total_amount") else "—")
mc8.metric("Status",       (inv.get("status") or "—").upper())

st.divider()

# ── Vendor & Client info ──────────────────────────────────────────────────────
vc1, vc2 = st.columns(2)
with vc1:
    st.subheader("🏢 Vendor")
    st.write(f"**Name:** {inv.get('vendor_name') or '—'}")
    st.write(f"**Address:** {inv.get('vendor_address') or '—'}")
    st.write(f"**Tax ID:** {inv.get('vendor_tax_id') or '—'}")
    st.write(f"**IBAN:** {inv.get('vendor_iban') or '—'}")

with vc2:
    st.subheader("📁 File Info")
    st.write(f"**File:** {inv.get('file_name') or '—'}")
    st.write(f"**Processed:** {inv.get('created_at') or '—'}")
    st.write(f"**Payment Terms:** {inv.get('payment_terms') or '—'}")
    st.write(f"**PO Number:** {inv.get('po_number') or '—'}")

st.divider()

# ── Line Items ────────────────────────────────────────────────────────────────
st.subheader("📦 Line Items")
if line_items:
    df_items = pd.DataFrame(line_items)
    for col in ["unit_price", "net_worth", "gross_worth"]:
        if col in df_items.columns:
            df_items[col] = pd.to_numeric(df_items[col], errors="coerce").map(
                lambda x: f"${x:,.2f}" if pd.notna(x) else "—"
            )
    st.dataframe(df_items, use_container_width=True, hide_index=True)
else:
    st.info("No line items extracted for this invoice.")

st.divider()

# ── Extraction Quality ────────────────────────────────────────────────────────
st.subheader("🎯 Extraction Quality")
qc1, qc2 = st.columns(2)

with qc1:
    missing = ext.get("missing_fields") or []
    if missing:
        st.warning(f"⚠️ Missing fields: {', '.join(missing)}")
    else:
        st.success("✅ All key fields extracted")

with qc2:
    conf = ext.get("confidence_scores") or {}
    if conf:
        conf_df = pd.DataFrame([
            {"Field": k, "Confidence": f"{v:.2%}"}
            for k, v in sorted(conf.items(), key=lambda x: -x[1])
        ])
        st.dataframe(conf_df, use_container_width=True, hide_index=True)

# ── Raw Markdown (collapsible) ────────────────────────────────────────────────
with st.expander("📄 Raw Parsed Text"):
    st.code(ext.get("raw_markdown") or "No raw text available.", language="markdown")

