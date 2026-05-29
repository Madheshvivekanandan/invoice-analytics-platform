from pathlib import Path
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class DoclingParser:
    """
    Wraps Docling DocumentConverter.
    Converts a PDF/image to markdown text + raw dict.
    Based on notebook Cell 1.
    """

    def __init__(self):
        self._converter = None

    def _get_converter(self):
        if self._converter is None:
            from docling.document_converter import DocumentConverter
            self._converter = DocumentConverter()
            logger.info("Docling DocumentConverter initialized.")
        return self._converter

    def parse(self, file_path: str) -> dict:
        """
        Parse a document and return markdown + raw dict.

        Returns:
            {
                "markdown": str,
                "raw_dict": dict,
                "file_name": str,
                "success": bool,
                "error": str | None
            }
        """
        logger.info(f"Parsing: {file_path}")
        try:
            converter = self._get_converter()
            result = converter.convert(file_path)
            markdown = result.document.export_to_markdown()
            raw_dict = result.document.export_to_dict()
            logger.info(f"Parse success: {Path(file_path).name} ({len(markdown)} chars)")
            return {
                "markdown":  markdown,
                "raw_dict":  raw_dict,
                "file_name": Path(file_path).name,
                "success":   True,
                "error":     None,
            }
        except Exception as e:
            logger.error(f"Docling parse failed for {file_path}: {e}")
            return {
                "markdown":  "",
                "raw_dict":  {},
                "file_name": Path(file_path).name,
                "success":   False,
                "error":     str(e),
            }
