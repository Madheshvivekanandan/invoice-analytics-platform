from typing import List
from sqlalchemy.orm import Session
from app.models.orm_models import ProcessingLog
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class LogRepository:

    def __init__(self, db: Session):
        self.db = db

    def log(self, invoice_id, file_name: str, stage: str, status: str,
            message: str = None, duration_ms: int = None):
        entry = ProcessingLog(
            invoice_id  = invoice_id,
            file_name   = file_name,
            stage       = stage,
            status      = status,
            message     = message,
            duration_ms = duration_ms,
        )
        try:
            self.db.add(entry)
            self.db.flush()
        except Exception as e:
            logger.warning(f"Log write failed: {e}")

    def get_recent(self, limit: int = 200) -> List[dict]:
        from sqlalchemy import text
        rows = self.db.execute(text(f"""
            SELECT pl.id, pl.invoice_id, pl.file_name, pl.stage, pl.status,
                   pl.message, pl.duration_ms, pl.created_at
            FROM processing_logs pl
            ORDER BY pl.created_at DESC
            LIMIT {limit}
        """)).fetchall()
        return [dict(r._mapping) for r in rows]

    def get_stats(self) -> dict:
        """Summary counts for dashboard KPIs."""
        from sqlalchemy import text
        row = self.db.execute(text("""
            SELECT
                COUNT(*) FILTER (WHERE status = 'success' AND stage = 'complete') AS success_count,
                COUNT(*) FILTER (WHERE status = 'failed') AS failed_count,
                COUNT(*) FILTER (WHERE stage = 'complete') AS total_processed
            FROM processing_logs
        """)).fetchone()
        return dict(row._mapping) if row else {"success_count": 0, "failed_count": 0, "total_processed": 0}
