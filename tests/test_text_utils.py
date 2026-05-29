"""
Tests for text utilities — no DB or model required.
"""
import pytest
from app.utils.text_utils import (
    fix_merged_words, clean_number, best_entity, merge_address,
    parse_markdown_table, compute_quality_score, best_score,
)


# ── fix_merged_words ──────────────────────────────────────────────────────────

def test_fix_merged_words_camel():
    assert fix_merged_words("HelloWorld") == "Hello World"

def test_fix_merged_words_comma():
    assert fix_merged_words("London,UK") == "London, UK"

def test_fix_merged_words_no_change():
    assert fix_merged_words("normal text") == "normal text"


# ── clean_number ──────────────────────────────────────────────────────────────

def test_clean_number_us_format():
    assert clean_number("1,234.56") == 1234.56

def test_clean_number_eu_format():
    assert clean_number("1.234,56") == 1234.56

def test_clean_number_dollar():
    assert clean_number("$59.99") == 59.99

def test_clean_number_simple():
    assert clean_number("100") == 100.0

def test_clean_number_empty():
    assert clean_number("") is None

def test_clean_number_na():
    assert clean_number("N/A") is None


# ── best_entity ───────────────────────────────────────────────────────────────

def test_best_entity_picks_highest_score():
    entities = [
        {"label": "invoice number", "text": "INV-001", "score": 0.72},
        {"label": "invoice number", "text": "INV-002", "score": 0.91},
    ]
    assert best_entity(entities, "invoice number") == "INV-002"

def test_best_entity_returns_none_when_missing():
    assert best_entity([], "invoice number") is None

def test_best_entity_wrong_label():
    entities = [{"label": "currency", "text": "USD", "score": 0.9}]
    assert best_entity(entities, "invoice number") is None


# ── merge_address ─────────────────────────────────────────────────────────────

def test_merge_address_multiple():
    entities = [
        {"label": "seller address", "text": "123 Main St", "score": 0.8},
        {"label": "seller address", "text": "NY 10001",    "score": 0.75},
    ]
    result = merge_address(entities, "seller address")
    assert "123 Main St" in result
    assert "NY 10001" in result

def test_merge_address_empty():
    assert merge_address([], "seller address") is None


# ── parse_markdown_table ──────────────────────────────────────────────────────

def test_parse_markdown_table_basic():
    md = """
| Description | Qty | Net price | Gross worth |
|-------------|-----|-----------|-------------|
| Service A   | 2   | 100.00    | 200.00      |
| Service B   | 1   | 50.00     | 50.00       |
"""
    df = parse_markdown_table(md)
    assert len(df) == 2
    assert "Description" in df.columns
    assert df.iloc[0]["Qty"] == "2"

def test_parse_markdown_table_empty():
    df = parse_markdown_table("")
    assert df.empty


# ── compute_quality_score ─────────────────────────────────────────────────────

def test_quality_score_perfect():
    invoice = {
        "invoice_meta": {
            "invoice_number": "INV-001",
            "invoice_date": "2024-01-15",
            "due_date": "2024-02-15",
            "currency": "USD",
        },
        "seller": {"name": "Acme Corp"},
        "summary": {"total_gross_worth": 1800.00},
        "line_items": [{"description": "Service", "quantity": 1}],
    }
    score, missing = compute_quality_score(invoice)
    assert score == 100.0
    assert missing == []

def test_quality_score_missing_fields():
    invoice = {
        "invoice_meta": {"invoice_number": None, "invoice_date": None,
                         "due_date": None, "currency": "USD"},
        "seller": {"name": None},
        "summary": {"total_gross_worth": None},
        "line_items": [],
    }
    score, missing = compute_quality_score(invoice)
    assert score < 100.0
    assert len(missing) > 0
    assert "vendor_name" in missing


# ── best_score ────────────────────────────────────────────────────────────────

def test_best_score_returns_max():
    entities = [
        {"label": "invoice number", "text": "X", "score": 0.5},
        {"label": "invoice number", "text": "Y", "score": 0.9},
    ]
    assert best_score(entities, "invoice number") == 0.9

def test_best_score_missing_label():
    assert best_score([], "invoice number") == 0.0
