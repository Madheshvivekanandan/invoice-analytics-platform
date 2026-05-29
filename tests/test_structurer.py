"""
Tests for JSONStructurer — no model loading required.
"""
import pytest
from unittest.mock import MagicMock, patch
from app.services.structurer import JSONStructurer


def _make_entities(label, text, score=0.8):
    return [{"label": label, "text": text, "score": score}]


def test_structurer_basic_fields():
    structurer = JSONStructurer()

    extracted = {
        "meta_entities":  (
            _make_entities("invoice number", "INV-2024-001") +
            _make_entities("invoice date",   "2024-01-15") +
            _make_entities("due date",       "2024-02-15") +
            _make_entities("currency",       "USD")
        ),
        "seller_entities": _make_entities("seller company name", "Acme Corp"),
        "client_entities": _make_entities("client company name", "Client Inc"),
        "items_raw":       "",
        "summary_raw":     "",
        "confidence_scores": {"invoice_number": 0.8, "vendor_name": 0.8},
    }

    result = structurer.build(extracted, "")

    assert result["invoice_meta"]["invoice_number"] == "INV-2024-001"
    assert result["invoice_meta"]["invoice_date"]   == "2024-01-15"
    assert result["invoice_meta"]["currency"]       == "USD"
    assert result["seller"]["name"]                 == "Acme Corp"
    assert result["client"]["name"]                 == "Client Inc"
    assert isinstance(result["line_items"], list)
    assert "quality_score" in result
    assert "missing_fields" in result


def test_structurer_fallback_currency():
    structurer = JSONStructurer()
    extracted = {
        "meta_entities":    [],
        "seller_entities":  [],
        "client_entities":  [],
        "items_raw":        "",
        "summary_raw":      "",
        "confidence_scores": {},
    }
    result = structurer.build(extracted, "")
    assert result["invoice_meta"]["currency"] == "USD"


def test_structurer_quality_drops_for_missing():
    structurer = JSONStructurer()
    extracted = {
        "meta_entities":    [],
        "seller_entities":  [],
        "client_entities":  [],
        "items_raw":        "",
        "summary_raw":      "",
        "confidence_scores": {},
    }
    result = structurer.build(extracted, "")
    assert result["quality_score"] < 100
    assert len(result["missing_fields"]) > 0


def test_structurer_line_items_parsed():
    structurer = JSONStructurer()

    items_md = """
| Description | Qty | Net price | Gross worth |
|-------------|-----|-----------|-------------|
| Web Dev     | 10  | 150.00    | 1500.00     |
"""
    extracted = {
        "meta_entities":    [],
        "seller_entities":  [],
        "client_entities":  [],
        "items_raw":        items_md,
        "summary_raw":      "",
        "confidence_scores": {},
    }
    result = structurer.build(extracted, "")
    assert len(result["line_items"]) == 1
    assert result["line_items"][0]["description"] == "Web Dev"
    assert result["line_items"][0]["quantity"] == 10.0
    assert result["line_items"][0]["unit_price"] == 150.0
