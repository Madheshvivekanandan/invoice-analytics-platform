"""
Page 5: Processing Logs – Full audit trail of all invoice processing events.
"""
import streamlit as st
import pandas as pd
from app.database.connection import get_session, init_db
from app.repositories.log_repo import LogRepository

st.title("📝 Processing Logs")
st.markdown("Full audit trail of every pipeline stage for every processed file.")

init_db()
db = get_session()
try:
    log_repo  = LogRepository(db)
    stats     = log_repo.get_stats()
    all_logs  = log_repo.get_recent(limit=1000)
finally:
    db.close()

df = pd.DataFrame(all_logs) if all_logs else pd.DataFrame()

# ── Summary KPIs ──────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
total_events = len(df)
success_cnt  = stats.get("success_count", 0)
failed_cnt   = stats.get("failed_count", 0)
total_proc   = stats.get("total_processed", 0)
success_pct  = round(success_cnt / max(total_proc, 1) * 100, 1) if total_proc else 0

k1.metric("📋 Total Events",      total_events)
k2.metric("✅ Successful",        success_cnt)
k3.metric("❌ Failed",            failed_cnt)
k4.metric("📈 Success Rate",      f"{success_pct}%")

if not df.empty:
    durations = pd.to_numeric(df["duration_ms"].dropna(), errors="coerce")
    avg_ms = durations.mean()
    if not pd.isna(avg_ms):
        st.caption(f"⏱️ Average stage duration: **{avg_ms:,.0f} ms**")

st.divider()

if df.empty:
    st.info("No processing logs yet. Upload an invoice to generate logs.")
    st.stop()

# ── Filters ───────────────────────────────────────────────────────────────────
with st.expander("🔎 Filter Logs", expanded=True):
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        stages = ["All"] + sorted(df["stage"].dropna().unique().tolist())
        stage_filter = st.selectbox("Stage", stages)
    with fc2:
        statuses = ["All"] + sorted(df["status"].dropna().unique().tolist())
        status_filter = st.selectbox("Status", statuses)
    with fc3:
        file_search = st.text_input("Search file name", placeholder="invoice_1.pdf")

filtered = df.copy()
if stage_filter != "All":
    filtered = filtered[filtered["stage"] == stage_filter]
if status_filter != "All":
    filtered = filtered[filtered["status"] == status_filter]
if file_search:
    filtered = filtered[filtered["file_name"].fillna("").str.contains(file_search, case=False)]

st.caption(f"Showing {len(filtered)} of {len(df)} log entries")

# ── Table ─────────────────────────────────────────────────────────────────────
display = filtered[[
    "id", "invoice_id", "file_name", "stage", "status", "duration_ms", "message", "created_at"
]].copy()
display.columns = ["Log ID", "Invoice ID", "File", "Stage", "Status", "Duration (ms)", "Message", "Timestamp"]
display["Invoice ID"] = display["Invoice ID"].fillna("—").astype(str).str.replace(r"\.0$", "", regex=True)
display["Duration (ms)"] = pd.to_numeric(display["Duration (ms)"], errors="coerce").map(
    lambda x: f"{x:,.0f}" if pd.notna(x) else "—"
)
display["Message"] = display["Message"].fillna("")
display["Timestamp"] = pd.to_datetime(display["Timestamp"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S").fillna("—")

def _row_color(row):
    if row["Status"] == "failed":
        return ["background-color: rgba(220,50,50,0.2)"] * len(row)
    if row["Status"] == "success":
        return ["background-color: rgba(50,200,100,0.1)"] * len(row)
    return [""] * len(row)

styled = display.style.apply(_row_color, axis=1)
st.dataframe(styled, use_container_width=True, hide_index=True)

# ── Per-file breakdown ────────────────────────────────────────────────────────
st.divider()
st.subheader("📁 Processing Summary by File")
if not df.empty:
    summary = df.groupby("file_name").agg(
        stages=("stage", "nunique"),
        total_events=("id", "count"),
        failures=("status", lambda x: (x == "failed").sum()),
        total_ms=("duration_ms", "sum"),
    ).reset_index()
    summary.columns = ["File", "Stages", "Events", "Failures", "Total Duration (ms)"]
    summary["Total Duration (ms)"] = pd.to_numeric(summary["Total Duration (ms)"], errors="coerce").map(
        lambda x: f"{x:,.0f}" if pd.notna(x) else "—"
    )
    st.dataframe(summary, use_container_width=True, hide_index=True)

