import re
from app.utils.text_utils import (
    best_entity, merge_address, parse_markdown_table,
    clean_number, compute_quality_score
)
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class JSONStructurer:
    """
    Converts raw GLiNER entity output into a clean normalized invoice JSON.
    Based on notebook Cell 2 — extract_invoice_json() logic.
    """

    def build(self, extracted: dict, markdown_output: str) -> dict:
        meta_ents   = extracted.get("meta_entities", [])
        seller_ents = extracted.get("seller_entities", [])
        client_ents = extracted.get("client_entities", [])
        items_raw   = extracted.get("items_raw", "")
        summary_raw = extracted.get("summary_raw", "")
        confidence  = extracted.get("confidence_scores", {})

        # ── Vendor name: try multiple labels ─────────────────────────────────
        vendor_name = (
            best_entity(seller_ents, "seller company name")
            or best_entity(seller_ents, "company name")
            or best_entity(seller_ents, "vendor name")
        )

        # ── Line items from markdown table ────────────────────────────────────
        items_df   = parse_markdown_table(items_raw)
        line_items = self._build_line_items(items_df)

        # ── Summary from markdown table ───────────────────────────────────────
        summary_df = parse_markdown_table(summary_raw)
        summary    = self._build_summary(summary_df)

        # ── Assemble invoice JSON ─────────────────────────────────────────────
        invoice_json = {
            "invoice_meta": {
                "invoice_number": best_entity(meta_ents, "invoice number"),
                "invoice_date":   best_entity(meta_ents, "invoice date"),
                "due_date":       best_entity(meta_ents, "due date"),
                "currency":       self._validate_currency(best_entity(meta_ents, "currency")),
                "payment_terms":  best_entity(meta_ents, "payment terms"),
                "po_number":      best_entity(meta_ents, "purchase order number"),
            },
            "seller": {
                "name":    vendor_name,
                "address": merge_address(seller_ents, "seller address"),
                "tax_id":  best_entity(seller_ents, "seller tax id"),
                "iban":    best_entity(seller_ents, "IBAN"),
            },
            "client": {
                "name":    best_entity(client_ents, "client company name"),
                "address": merge_address(client_ents, "client address"),
                "tax_id":  best_entity(client_ents, "client tax id"),
            },
            "line_items": line_items,
            "summary":    summary,
            "confidence_scores": confidence,
        }

        # ── Quality scoring ───────────────────────────────────────────────────
        quality_score, missing_fields = compute_quality_score(invoice_json)
        invoice_json["quality_score"]  = quality_score
        invoice_json["missing_fields"] = missing_fields

        logger.info(f"Structured invoice: vendor={vendor_name}, quality={quality_score}")
        return invoice_json

    def _validate_currency(self, value: str) -> str:
        """Return ISO 4217 code if valid (3 uppercase letters), else USD."""
        if value and re.match(r'^[A-Z]{3}$', str(value).strip()):
            return str(value).strip()
        return "USD"

    def _build_line_items(self, df) -> list:
        if df.empty:
            return []
        items = []
        for _, row in df.iterrows():
            try:
                item = {
                    "description": row.get("Description", row.get("description", "")).strip(),
                    "quantity":    clean_number(row.get("Qty", row.get("qty", 0))),
                    "unit":        row.get("UM", row.get("unit", "each")).strip(),
                    "unit_price":  clean_number(row.get("Net price", row.get("net price", row.get("unit_price", 0)))),
                    "net_worth":   clean_number(row.get("Net worth", row.get("net worth", 0))),
                    "vat_rate":    str(row.get("VAT[%]", row.get("vat_rate", ""))).strip(),
                    "gross_worth": clean_number(row.get("Gross worth", row.get("gross worth", 0))),
                }
                items.append(item)
            except Exception as e:
                logger.warning(f"Line item parse error: {e}")
        return items

    def _build_summary(self, df) -> dict:
        if df.empty:
            return {"subtotal": None, "tax_amount": None, "total_gross_worth": None}
        try:
            total_row = df[df.iloc[:, 0].str.lower().str.contains("total", na=False)]
            if total_row.empty:
                total_row = df.tail(1)
            cols = df.columns.tolist()
            r = total_row.iloc[0]
            return {
                "subtotal":          clean_number(r.get(cols[1], 0) if len(cols) > 1 else 0),
                "tax_amount":        clean_number(r.get(cols[2], 0) if len(cols) > 2 else 0),
                "total_gross_worth": clean_number(r.get(cols[3], 0) if len(cols) > 3 else 0),
            }
        except Exception as e:
            logger.warning(f"Summary parse error: {e}")
            return {"subtotal": None, "tax_amount": None, "total_gross_worth": None}
