"""
Page 1: Upload & Process Invoice
"""
import streamlit as st
import tempfile, os
from pathlib import Path

# ── Helper Functions ──────────────────────────────────────────────────────────

def _show_tips():
    with st.expander("💡 Tips for best results"):
        st.markdown("""
        - **PDF invoices** give the best extraction accuracy
        - Make sure the invoice has **clear text** (not handwritten)
        - Invoices with **structured sections** (Seller, Items, Summary) work best
        - Supported sections: Vendor info, Invoice metadata, Line items table
        """)


def _process_invoice(uploaded):
    from app.database.connection import get_session
    from app.services.pipeline import InvoicePipeline
    from app.services.file_handler import FileHandler

    handler = FileHandler()

    # Progress bar steps
    progress = st.progress(0, text="Starting pipeline...")
    status   = st.empty()

    try:
        # Save file
        progress.progress(10, text="💾 Saving uploaded file...")
        file_path = handler.save_upload(uploaded.getvalue(), uploaded.name)

        # Run pipeline
        progress.progress(25, text="📖 Parsing document with Docling...")
        status.info("🔄 Parsing document structure...")

        db = get_session()
        pipeline = InvoicePipeline(db)

        progress.progress(50, text="🧠 Extracting entities with GLiNER...")
        status.info("🤖 Running NLP entity extraction...")

        result = pipeline.process(file_path)

        progress.progress(85, text="💾 Storing in PostgreSQL...")

        if result["status"] == "success":
            progress.progress(100, text="✅ Done!")
            status.success(f"✅ Invoice processed successfully! (ID: {result['invoice_id']})")
            _show_result_preview(result["data"])
        else:
            progress.progress(100, text="❌ Failed")
            status.error(f"❌ Processing failed: {result.get('error')}")

        db.close()

    except Exception as e:
        progress.progress(100, text="❌ Error")
        status.error(f"❌ Unexpected error: {e}")


def _show_result_preview(data: dict):
    """Show a collapsible preview of extracted data."""
    with st.expander("📋 Extracted Data Preview", expanded=True):
        meta   = data.get("invoice_meta", {})
        seller = data.get("seller", {})
        summary = data.get("summary", {})

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🧾 Invoice Details")
            st.write(f"**Number:** {meta.get('invoice_number', 'N/A')}")
            st.write(f"**Date:** {meta.get('invoice_date', 'N/A')}")
            st.write(f"**Due Date:** {meta.get('due_date', 'N/A')}")
            st.write(f"**Currency:** {meta.get('currency', 'N/A')}")

        with col2:
            st.subheader("🏢 Vendor")
            st.write(f"**Name:** {seller.get('name', 'N/A')}")
            st.write(f"**Address:** {seller.get('address', 'N/A')}")
            st.write(f"**Tax ID:** {seller.get('tax_id', 'N/A')}")

        col3, col4, col5 = st.columns(3)
        col3.metric("Subtotal",     f"${summary.get('subtotal') or 0:,.2f}")
        col4.metric("Tax",          f"${summary.get('tax_amount') or 0:,.2f}")
        col5.metric("Total Amount", f"${summary.get('total_gross_worth') or 0:,.2f}")

        if data.get("line_items"):
            st.subheader("📦 Line Items")
            import pandas as pd
            st.dataframe(pd.DataFrame(data["line_items"]), use_container_width=True)

        # Quality badge
        q = data.get("quality_score", 0)
        color = "🟢" if q >= 75 else ("🟡" if q >= 50 else "🔴")
        st.markdown(f"**Extraction Quality:** {color} {q:.1f}/100")
        if data.get("missing_fields"):
            st.warning(f"⚠️ Missing fields: {', '.join(data['missing_fields'])}")


# ── Main Page ─────────────────────────────────────────────────────────────────

st.title("📤 Upload Invoice")
st.markdown("Upload a PDF or image invoice to extract and store structured data.")

# ── DB session ────────────────────────────────────────────────────────────
from app.database.connection import get_session, init_db
from app.services.pipeline import InvoicePipeline
from app.services.file_handler import FileHandler

init_db()

st.divider()

uploaded = st.file_uploader(
    "Drag & Drop your invoice here",
    type=["pdf", "png", "jpg", "jpeg", "tiff"],
    help="Supported: PDF, PNG, JPG, JPEG, TIFF (max 20MB)",
    accept_multiple_files=False,
)

if not uploaded:
    st.info("👆 Upload an invoice file to get started.")
    _show_tips()
    st.stop()

# File info
file_size_kb = len(uploaded.getvalue()) / 1024
col1, col2, col3 = st.columns(3)
col1.metric("📄 File Name", uploaded.name)
col2.metric("📦 File Size", f"{file_size_kb:.1f} KB")
col3.metric("📁 File Type", uploaded.type.split("/")[-1].upper())

st.divider()

if st.button("🚀 Process Invoice", type="primary", use_container_width=True):
    _process_invoice(uploaded)
