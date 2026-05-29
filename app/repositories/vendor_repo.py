from typing import List
from sqlalchemy.orm import Session
from app.models.orm_models import Vendor
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class VendorRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Vendor]:
        return self.db.query(Vendor).order_by(Vendor.name).all()

    def get_by_name(self, name: str) -> Vendor | None:
        return self.db.query(Vendor).filter(Vendor.name == name).first()

    def get_spend_summary(self) -> List[dict]:
        """Total spend per vendor for dashboard charts."""
        from sqlalchemy import text
        rows = self.db.execute(text("""
            SELECT v.name AS vendor_name,
                   COUNT(i.id) AS invoice_count,
                   COALESCE(SUM(i.total_amount), 0) AS total_spend
            FROM vendors v
            JOIN invoices i ON i.vendor_id = v.id
            GROUP BY v.name
            ORDER BY total_spend DESC
        """)).fetchall()
        return [dict(r._mapping) for r in rows]
