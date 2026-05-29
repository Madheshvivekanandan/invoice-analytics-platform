from datetime import date as dt_date
from typing import Optional
from sqlalchemy.orm import Session
from app.models.orm_models import Invoice, InvoiceLineItem, Vendor, ExtractionResult
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class InvoiceRepository:

    def __init__(self, db: Session):
        self.db = db

    def save(self, structured_json: dict, parsed: dict, file_path: str) -> int:
        """Upsert vendor, create invoice + line items + extraction result. Returns invoice_id."""
        meta    = structured_json.get("invoice_meta", {})
        seller  = structured_json.get("seller", {})
        client  = structured_json.get("client", {})
        summary = structured_json.get("summary", {})
        items   = structured_json.get("line_items", [])

        # ── Upsert vendor ─────────────────────────────────────────────────────
        vendor = None
        if seller.get("name"):
            vendor = self.db.query(Vendor).filter(
                Vendor.name == seller["name"]
            ).first()
            if not vendor:
                vendor = Vendor(
                    name    = seller["name"],
                    address = seller.get("address"),
                    tax_id  = seller.get("tax_id"),
                    iban    = seller.get("iban"),
                )
                self.db.add(vendor)
                self.db.flush()
                logger.info(f"Created new vendor: {vendor.name}")

        # ── Parse dates safely ────────────────────────────────────────────────
        def parse_date(val):
            if not val:
                return None
            from dateutil import parser as dp
            try:
                return dp.parse(str(val)).date()
            except Exception:
                return None

        # ── Create invoice ────────────────────────────────────────────────────
        invoice = Invoice(
            vendor_id      = vendor.id if vendor else None,
            invoice_number = meta.get("invoice_number"),
            invoice_date   = parse_date(meta.get("invoice_date")),
            due_date       = parse_date(meta.get("due_date")),
            currency       = meta.get("currency", "USD"),
            total_amount   = summary.get("total_gross_worth"),
            tax_amount     = summary.get("tax_amount"),
            subtotal       = summary.get("subtotal"),
            payment_terms  = meta.get("payment_terms"),
            po_number      = meta.get("po_number"),
            status         = "processed",
            file_path      = file_path,
            file_name      = parsed.get("file_name"),
        )
        self.db.add(invoice)
        self.db.flush()

        # ── Line items ────────────────────────────────────────────────────────
        for item in items:
            li = InvoiceLineItem(
                invoice_id  = invoice.id,
                description = item.get("description"),
                quantity    = item.get("quantity"),
                unit        = item.get("unit"),
                unit_price  = item.get("unit_price"),
                net_worth   = item.get("net_worth"),
                vat_rate    = item.get("vat_rate"),
                gross_worth = item.get("gross_worth"),
            )
            self.db.add(li)

        # ── Extraction result ─────────────────────────────────────────────────
        ext_result = ExtractionResult(
            invoice_id        = invoice.id,
            raw_markdown      = parsed.get("markdown", ""),
            raw_entities_json = {},
            structured_json   = structured_json,
            confidence_scores = structured_json.get("confidence_scores", {}),
            missing_fields    = structured_json.get("missing_fields", []),
            quality_score     = structured_json.get("quality_score", 0),
        )
        self.db.add(ext_result)
        self.db.commit()

        logger.info(f"Saved invoice id={invoice.id}")
        return invoice.id

    def get_all(self) :
        return (
            self.db.query(Invoice)
            .join(Vendor, isouter=True)
            .order_by(Invoice.created_at.desc())
            .all()
        )

    def get_by_id(self, invoice_id: int) -> Optional[Invoice]:
        return self.db.query(Invoice).filter(Invoice.id == invoice_id).first()

    def get_with_vendor(self) :
        """Return list of dicts for dashboard use."""
        from sqlalchemy import text
        rows = self.db.execute(text("""
            SELECT i.id, i.invoice_number, i.invoice_date, i.due_date,
                   i.currency, i.total_amount, i.tax_amount, i.status,
                   i.file_name, i.created_at,
                   v.name AS vendor_name
            FROM invoices i
            LEFT JOIN vendors v ON i.vendor_id = v.id
            ORDER BY i.created_at DESC
        """)).fetchall()
        return [dict(r._mapping) for r in rows]
