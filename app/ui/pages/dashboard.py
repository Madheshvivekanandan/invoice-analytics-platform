"""
Page 2: Analytics Dashboard
"""
import streamlit as st
import pandas as pd
from app.database.connection import get_session, init_db
from app.repositories.invoice_repo import InvoiceRepository
from app.repositories.vendor_repo import VendorRepository
from app.repositories.log_repo import LogRepository
from app.charts.spend_charts import chart_spend_by_vendor, chart_top_vendors_treemap, chart_invoice_count_by_vendor
from app.charts.trend_charts import chart_monthly_invoice_volume, chart_daily_processing, chart_spend_trend
from app.charts.quality_charts import (chart_amount_distribution, chart_processing_success_rate,
                                        chart_confidence_scores, chart_missing_fields, chart_quality_score_gauge)
from sqlalchemy import text

st.title("📊 Analytics Dashboard")
st.markdown("Real-time insights from all processed invoices.")

init_db()
db = get_session()

try:
    # ── Load data ─────────────────────────────────────────────────────────────
    inv_repo    = InvoiceRepository(db)
    vendor_repo = VendorRepository(db)
    log_repo    = LogRepository(db)
    
    invoices     = inv_repo.get_with_vendor()
    vendor_spend = vendor_repo.get_spend_summary()
    log_stats    = log_repo.get_stats()
    recent_logs  = log_repo.get_recent(limit=500)
    
    # Load extraction results for quality metrics
    ext_rows = db.execute(text("""
        SELECT confidence_scores, missing_fields, quality_score
        FROM extraction_results
    """)).fetchall()
    extractions = [dict(r._mapping) for r in ext_rows]
    
    df_inv     = pd.DataFrame(invoices)     if invoices     else pd.DataFrame()
    df_vendor  = pd.DataFrame(vendor_spend) if vendor_spend else pd.DataFrame()
    df_logs    = pd.DataFrame(recent_logs)  if recent_logs  else pd.DataFrame()
    
    # ── KPI Row ───────────────────────────────────────────────────────────────
    st.subheader("📌 Key Metrics")
    k1, k2, k3, k4, k5 = st.columns(5)
    
    total_invoices = len(df_inv)
    total_spend    = float(df_inv["total_amount"].dropna().sum()) if not df_inv.empty and "total_amount" in df_inv else 0
    total_vendors  = len(df_vendor)
    success_rate   = (
        round(log_stats["success_count"] / max(log_stats["total_processed"], 1) * 100, 1)
        if log_stats["total_processed"] else 0
    )
    avg_quality    = float(
        pd.to_numeric([e.get("quality_score", 0) for e in extractions], errors="coerce").mean()
    ) if extractions else 0
    
    k1.metric("📄 Total Invoices",   total_invoices)
    k2.metric("💰 Total Spend",      f"${total_spend:,.0f}")
    k3.metric("🏢 Vendors",          total_vendors)
    k4.metric("✅ Success Rate",     f"{success_rate}%")
    k5.metric("🎯 Avg. Quality",     f"{avg_quality:.1f}/100")
    
    st.divider()
    
    # ── Row 1: Spend by vendor + Treemap ─────────────────────────────────────
    col1, col2 = st.columns([3, 2])
    with col1:
        st.plotly_chart(chart_spend_by_vendor(df_vendor), use_container_width=True, key="chart_spend_by_vendor")
    with col2:
        st.plotly_chart(chart_invoice_count_by_vendor(df_vendor), use_container_width=True, key="chart_invoice_count")
    
    st.divider()
    
    # ── Row 2: Monthly trends ─────────────────────────────────────────────────
    st.plotly_chart(chart_monthly_invoice_volume(df_inv), use_container_width=True, key="chart_monthly_volume")
    
    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(chart_spend_trend(df_inv), use_container_width=True, key="chart_spend_trend")
    with col4:
        st.plotly_chart(chart_daily_processing(df_logs), use_container_width=True, key="chart_daily_processing")
    
    st.divider()
    
    # ── Row 3: Quality Metrics ────────────────────────────────────────────────
    st.subheader("📊 Processing Quality")
    col5, col6 = st.columns(2)
    with col5:
        st.plotly_chart(chart_processing_success_rate(df_logs), use_container_width=True, key="chart_success_rate")
    with col6:
        st.plotly_chart(chart_quality_score_gauge(avg_quality), use_container_width=True, key="chart_quality_gauge")
    
    col7, col8 = st.columns(2)
    with col7:
        st.plotly_chart(chart_confidence_scores(extractions), use_container_width=True, key="chart_confidence")
    with col8:
        st.plotly_chart(chart_missing_fields(extractions), use_container_width=True, key="chart_missing_fields")
    
    st.divider()
    
    # ── Row 4: Invoice Amount Distribution ────────────────────────────────────
    st.plotly_chart(chart_amount_distribution(df_inv), use_container_width=True, key="chart_amount_dist")

finally:
    db.close()
