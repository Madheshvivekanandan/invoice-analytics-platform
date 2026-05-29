"""
Tests for chart functions — no DB required, just DataFrames.
"""
import pytest
import pandas as pd
from app.charts.spend_charts  import chart_spend_by_vendor, chart_top_vendors_treemap, chart_invoice_count_by_vendor
from app.charts.trend_charts   import chart_monthly_invoice_volume, chart_daily_processing, chart_spend_trend
from app.charts.quality_charts import (chart_amount_distribution, chart_processing_success_rate,
                                       chart_confidence_scores, chart_missing_fields, chart_quality_score_gauge)


# ── Sample data ───────────────────────────────────────────────────────────────

@pytest.fixture
def vendor_df():
    return pd.DataFrame([
        {"vendor_name": "Acme Corp",    "invoice_count": 5,  "total_spend": 12500.0},
        {"vendor_name": "TechVendors",  "invoice_count": 3,  "total_spend": 8200.0},
        {"vendor_name": "SupplyPlus",   "invoice_count": 7,  "total_spend": 21000.0},
    ])


@pytest.fixture
def invoice_df():
    return pd.DataFrame([
        {"id": 1, "vendor_name": "Acme",  "invoice_date": "2024-01-10", "total_amount": 1500.0},
        {"id": 2, "vendor_name": "Tech",  "invoice_date": "2024-02-15", "total_amount": 3200.0},
        {"id": 3, "vendor_name": "Acme",  "invoice_date": "2024-03-01", "total_amount":  800.0},
        {"id": 4, "vendor_name": "Supply","invoice_date": "2024-03-20", "total_amount": 4500.0},
    ])


@pytest.fixture
def log_df():
    return pd.DataFrame([
        {"id": 1, "stage": "complete", "status": "success", "created_at": "2024-03-01 10:00:00"},
        {"id": 2, "stage": "complete", "status": "success", "created_at": "2024-03-02 11:00:00"},
        {"id": 3, "stage": "parsing",  "status": "failed",  "created_at": "2024-03-03 12:00:00"},
    ])


# ── Spend charts ──────────────────────────────────────────────────────────────

def test_spend_by_vendor_returns_figure(vendor_df):
    fig = chart_spend_by_vendor(vendor_df)
    assert fig is not None
    assert len(fig.data) > 0

def test_spend_by_vendor_empty():
    fig = chart_spend_by_vendor(pd.DataFrame())
    assert fig is not None  # Returns empty figure with annotation

def test_top_vendors_treemap(vendor_df):
    fig = chart_top_vendors_treemap(vendor_df)
    assert fig is not None

def test_invoice_count_pie(vendor_df):
    fig = chart_invoice_count_by_vendor(vendor_df)
    assert fig is not None


# ── Trend charts ──────────────────────────────────────────────────────────────

def test_monthly_volume(invoice_df):
    fig = chart_monthly_invoice_volume(invoice_df)
    assert fig is not None
    assert len(fig.data) >= 1

def test_daily_processing(log_df):
    fig = chart_daily_processing(log_df)
    assert fig is not None

def test_spend_trend(invoice_df):
    fig = chart_spend_trend(invoice_df)
    assert fig is not None

def test_monthly_volume_empty():
    fig = chart_monthly_invoice_volume(pd.DataFrame())
    assert fig is not None


# ── Quality charts ────────────────────────────────────────────────────────────

def test_amount_distribution(invoice_df):
    fig = chart_amount_distribution(invoice_df)
    assert fig is not None

def test_processing_success_rate():
    stats = {"success_count": 10, "failed_count": 2, "total_processed": 12}
    fig = chart_processing_success_rate(stats)
    assert fig is not None
    assert len(fig.data) > 0

def test_processing_success_rate_zero():
    fig = chart_processing_success_rate({"success_count": 0, "failed_count": 0, "total_processed": 0})
    assert fig is not None

def test_confidence_scores_chart():
    extractions = [
        {"confidence_scores": {"invoice_number": 0.9, "vendor_name": 0.85}, "missing_fields": []},
        {"confidence_scores": {"invoice_number": 0.7, "vendor_name": 0.6},  "missing_fields": ["due_date"]},
    ]
    fig = chart_confidence_scores(extractions)
    assert fig is not None

def test_missing_fields_chart():
    extractions = [
        {"missing_fields": ["due_date", "currency"], "confidence_scores": {}},
        {"missing_fields": ["due_date"],              "confidence_scores": {}},
    ]
    fig = chart_missing_fields(extractions)
    assert fig is not None
    # due_date should appear with count 2
    assert any("due_date" in str(trace) for trace in fig.data)

def test_quality_gauge_green():
    fig = chart_quality_score_gauge(85.0)
    assert fig is not None
    assert fig.data[0]["value"] == 85.0

def test_quality_gauge_red():
    fig = chart_quality_score_gauge(30.0)
    assert fig is not None
