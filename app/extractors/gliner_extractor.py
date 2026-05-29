import re
from app.utils.logger import setup_logger
from app.utils.text_utils import (
    fix_merged_words, best_entity, best_score, merge_address, parse_markdown_table, clean_number
)

logger = setup_logger(__name__)


class GLiNERExtractor:
    """
    Singleton GLiNER entity extractor.
    Based on notebook Cell 2 — urchade/gliner_medium-v2.1.
    Uses @classmethod singleton to avoid reloading 500MB model.
    """

    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        from gliner import GLiNER
        from app.config.settings import settings
        logger.info(f"Loading GLiNER model: {settings.GLINER_MODEL}")
        self.model = GLiNER.from_pretrained(settings.GLINER_MODEL)
        logger.info("GLiNER model loaded.")

    def extract(self, markdown_output: str) -> dict:
        """
        Run GLiNER NER on sections of the parsed markdown.

        Returns raw entity lists + confidence scores + raw table text.
        """
        # ── Section splitting (notebook Cell 2 logic) ────────────────────────
        def safe_split(text, marker, part=-1):
            if marker in text:
                return text.split(marker)[part]
            return text if part == 0 else ""

        meta_raw    = safe_split(markdown_output, "## Seller:", 0)
        seller_raw  = safe_split(safe_split(markdown_output, "## Seller:", -1), "## ITEMS", 0)
        items_raw   = safe_split(safe_split(markdown_output, "## ITEMS", -1), "## SUMMARY", 0)
        summary_raw = safe_split(safe_split(markdown_output, "## SUMMARY", -1), "## Client", 0)
        client_raw  = safe_split(markdown_output, "## Client:", -1)

        # Fallback: if no sections, treat full text as meta
        if not meta_raw.strip():
            meta_raw = markdown_output

        meta_text   = fix_merged_words(re.sub(r'\|.*\|', '', meta_raw))
        seller_text = fix_merged_words(re.sub(r'\|.*\|', '', seller_raw)) if seller_raw else meta_text
        client_text = fix_merged_words(re.sub(r'\|.*\|', '', client_raw)) if client_raw else ""

        # ── GLiNER predictions (notebook Cell 2 labels) ──────────────────────
        meta_labels   = ["invoice number", "invoice date", "due date", "currency",
                         "payment terms", "purchase order number"]
        seller_labels = ["seller company name", "seller address", "seller tax id", "IBAN",
                         "company name", "vendor name"]
        client_labels = ["client company name", "client address", "client tax id"]

        meta_ents   = self._predict(meta_text,   meta_labels)
        seller_ents = self._predict(seller_text, seller_labels)
        client_ents = self._predict(client_text, client_labels) if client_text.strip() else []

        # Also run on full text for robustness when no section markers exist
        if not seller_ents:
            full_text = fix_merged_words(re.sub(r'\|.*\|', '', markdown_output))
            seller_ents = self._predict(full_text, seller_labels + meta_labels)
            meta_ents   = seller_ents  # Overlap is fine; best_entity picks highest score

        # ── Confidence scores ─────────────────────────────────────────────────
        confidence = {
            "invoice_number": best_score(meta_ents,   "invoice number"),
            "invoice_date":   best_score(meta_ents,   "invoice date"),
            "due_date":       best_score(meta_ents,   "due date"),
            "currency":       best_score(meta_ents,   "currency"),
            "vendor_name":    max(
                best_score(seller_ents, "seller company name"),
                best_score(seller_ents, "company name"),
                best_score(seller_ents, "vendor name"),
            ),
            "client_name":    best_score(client_ents, "client company name"),
        }

        return {
            "meta_entities":    meta_ents,
            "seller_entities":  seller_ents,
            "client_entities":  client_ents,
            "items_raw":        items_raw,
            "summary_raw":      summary_raw,
            "confidence_scores": confidence,
        }

    def _predict(self, text: str, labels: list, threshold: float = 0.35) -> list:
        """Safe predict wrapper."""
        if not text.strip():
            return []
        try:
            return self.model.predict_entities(text, labels, threshold=threshold)
        except Exception as e:
            logger.warning(f"GLiNER predict error: {e}")
            return []
