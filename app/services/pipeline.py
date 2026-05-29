import time
from app.parsers.docling_parser import DoclingParser
from app.extractors.gliner_extractor import GLiNERExtractor
from app.services.structurer import JSONStructurer
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class InvoicePipeline:
    """
    Orchestrates: DoclingParser → GLiNERExtractor → JSONStructurer → Repository.
    Accepts a db_session for repository operations.
    """

    def __init__(self, db_session):
        self.parser     = DoclingParser()
        self.extractor  = GLiNERExtractor.get_instance()
        self.structurer = JSONStructurer()
        self.db         = db_session

        # Lazy import repos to avoid circular deps
        from app.repositories.invoice_repo import InvoiceRepository
        from app.repositories.log_repo import LogRepository
        self.invoice_repo = InvoiceRepository(db_session)
        self.log_repo     = LogRepository(db_session)

    def process(self, file_path: str) -> dict:
        """
        Full pipeline for a single invoice file.

        Returns:
            {"invoice_id": int, "data": dict, "status": "success"}
            or
            {"status": "failed", "error": str}
        """
        t_start = time.time()
        file_name = file_path.split("/")[-1]

        # ── Stage 1: Parsing ─────────────────────────────────────────────────
        self.log_repo.log(None, file_name, "parsing", "started")
        t1 = time.time()
        parsed = self.parser.parse(file_path)
        parse_ms = int((time.time() - t1) * 1000)

        if not parsed["success"]:
            self.log_repo.log(None, file_name, "parsing", "failed",
                              message=parsed["error"], duration_ms=parse_ms)
            return {"status": "failed", "error": f"Parsing failed: {parsed['error']}"}

        self.log_repo.log(None, file_name, "parsing", "success", duration_ms=parse_ms)

        # ── Stage 2: Entity Extraction ───────────────────────────────────────
        self.log_repo.log(None, file_name, "extraction", "started")
        t2 = time.time()
        try:
            extracted = self.extractor.extract(parsed["markdown"])
            extract_ms = int((time.time() - t2) * 1000)
            self.log_repo.log(None, file_name, "extraction", "success", duration_ms=extract_ms)
        except Exception as e:
            extract_ms = int((time.time() - t2) * 1000)
            self.log_repo.log(None, file_name, "extraction", "failed",
                              message=str(e), duration_ms=extract_ms)
            return {"status": "failed", "error": f"Extraction failed: {e}"}

        # ── Stage 3: JSON Structuring ─────────────────────────────────────────
        structured = self.structurer.build(extracted, parsed["markdown"])

        # ── Stage 4: Database Storage ─────────────────────────────────────────
        self.log_repo.log(None, file_name, "storage", "started")
        t4 = time.time()
        try:
            invoice_id = self.invoice_repo.save(
                structured_json=structured,
                parsed=parsed,
                file_path=file_path,
            )
            # Update log with invoice_id now that we have it
            store_ms = int((time.time() - t4) * 1000)
            self.log_repo.log(invoice_id, file_name, "storage", "success", duration_ms=store_ms)
        except Exception as e:
            store_ms = int((time.time() - t4) * 1000)
            self.log_repo.log(None, file_name, "storage", "failed",
                              message=str(e), duration_ms=store_ms)
            return {"status": "failed", "error": f"Storage failed: {e}"}

        total_ms = int((time.time() - t_start) * 1000)
        self.log_repo.log(invoice_id, file_name, "complete", "success", duration_ms=total_ms)
        self.db.commit()  # Commit the storage-success + complete logs
        logger.info(f"Pipeline complete for {file_name} in {total_ms}ms → invoice_id={invoice_id}")

        return {
            "invoice_id": invoice_id,
            "data":       structured,
            "status":     "success",
            "duration_ms": total_ms,
        }
