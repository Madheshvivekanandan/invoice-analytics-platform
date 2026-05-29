import re


def fix_merged_words(text: str) -> str:
    """Fix common OCR/parsing artifacts: merged camelCase words, missing spaces after commas."""
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    text = re.sub(r',([^\s])', r', \1', text)
    text = re.sub(r'([A-Za-z]{2})(\d{5})', r'\1 \2', text)
    return text


def clean_number(val):
    """Convert European or US formatted numbers to float. e.g. '1.234,56' or '1,234.56'"""
    val = str(val).replace("$", "").replace("€", "").replace("£", "").strip()
    if not val or val in ("-", "N/A", ""):
        return None
    # European format: dot as thousands, comma as decimal  → "1.234,56"
    if re.match(r'^\d{1,3}(\.\d{3})+(,\d+)?$', val):
        val = val.replace(".", "").replace(",", ".")
    # US / simple comma decimal → "1,234.56" or "59,99" → just strip commas
    else:
        val = val.replace(",", "")
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def best_entity(entities: list, label: str):
    """Return the highest-confidence entity text for a given label."""
    matches = [e for e in entities if e["label"] == label]
    if not matches:
        return None
    return max(matches, key=lambda x: x["score"])["text"]


def best_score(entities: list, label: str) -> float:
    """Return the highest confidence score for a label."""
    matches = [e for e in entities if e["label"] == label]
    if not matches:
        return 0.0
    return round(max(e["score"] for e in matches), 4)


def merge_address(entities: list, label: str):
    """Merge multiple address entity fragments into one string."""
    parts = [e["text"] for e in entities if e["label"] == label]
    return ", ".join(parts) if parts else None


def parse_markdown_table(md_block: str):
    """Parse a markdown table block into a list of dicts."""
    import pandas as pd
    lines = [l for l in md_block.strip().split("\n")
             if l.startswith("|") and "---" not in l]
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines]
    if len(rows) < 2:
        return pd.DataFrame()
    df = pd.DataFrame(rows[1:], columns=rows[0])
    return df


def compute_quality_score(invoice_json: dict):
    """Compute a 0–100 quality score and list of missing fields."""
    required_fields = {
        "invoice_number": invoice_json.get("invoice_meta", {}).get("invoice_number"),
        "invoice_date":   invoice_json.get("invoice_meta", {}).get("invoice_date"),
        "due_date":       invoice_json.get("invoice_meta", {}).get("due_date"),
        "currency":       invoice_json.get("invoice_meta", {}).get("currency"),
        "vendor_name":    invoice_json.get("seller", {}).get("name"),
        "total_amount":   invoice_json.get("summary", {}).get("total_gross_worth"),
        "line_items":     invoice_json.get("line_items"),
    }
    missing = [k for k, v in required_fields.items() if not v]
    score = round((1 - len(missing) / len(required_fields)) * 100, 1)
    return score, missing
