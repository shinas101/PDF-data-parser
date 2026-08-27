"""
PDF document loader using pdfplumber and pypdf fallback.
"""

from pathlib import Path
from typing import Dict, Any, List
import re
import unicodedata

from src.loaders.base import BaseLoader, DocumentContent


class PDFLoader(BaseLoader):
    """Loads and extracts structured text from PDF resume files."""

    def load(self, file_path: Path) -> DocumentContent:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")

        raw_text, lines, metadata = self._extract_with_pdfplumber(file_path)
        
        # Fallback to pypdf if pdfplumber extracted nothing
        if not raw_text.strip():
            raw_text, lines, metadata = self._extract_with_pypdf(file_path)

        # Scanned PDF Detection: If extracted text is empty or very low character count (< 40 chars)
        if len(raw_text.strip()) < 40:
            try:
                from src.loaders.ocr_loader import PaddleOCRLoader
                ocr_loader = PaddleOCRLoader()
                ocr_text, ocr_lines, ocr_metadata = ocr_loader.extract_from_pdf(file_path)
                if ocr_text.strip():
                    raw_text = ocr_text
                    lines = ocr_lines
                    metadata = ocr_metadata
            except Exception as e:
                # If PaddleOCR is unavailable or fails, keep the original text/metadata
                pass

        cleaned_text = self._clean_text(raw_text)
        cleaned_lines = [self._clean_line(line) for line in cleaned_text.splitlines() if line.strip()]

        return DocumentContent(
            raw_text=cleaned_text,
            lines=cleaned_lines,
            metadata=metadata
        )

    def _extract_with_pdfplumber(self, file_path: Path) -> tuple[str, List[str], Dict[str, Any]]:
        try:
            import pdfplumber
            extracted_text = []
            page_count = 0
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)
                for page in pdf.pages:
                    text = page.extract_text(layout=True)
                    if not text:
                        text = page.extract_text()
                    if text:
                        extracted_text.append(text)

            full_text = "\n\n".join(extracted_text)
            metadata = {
                "format": "PDF",
                "engine": "pdfplumber",
                "page_count": page_count,
                "file_name": file_path.name
            }
            return full_text, full_text.splitlines(), metadata
        except Exception:
            return "", [], {}

    def _extract_with_pypdf(self, file_path: Path) -> tuple[str, List[str], Dict[str, Any]]:
        try:
            import pypdf
            reader = pypdf.PdfReader(str(file_path))
            page_count = len(reader.pages)
            extracted_text = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text.append(text)

            full_text = "\n\n".join(extracted_text)
            metadata = {
                "format": "PDF",
                "engine": "pypdf",
                "page_count": page_count,
                "file_name": file_path.name
            }
            return full_text, full_text.splitlines(), metadata
        except Exception as e:
            raise ValueError(f"Failed to read PDF with pypdf: {e}")

    def _clean_text(self, text: str) -> str:
        """Normalize Unicode characters, replace strange whitespace, clean null bytes and CID symbols."""
        if not text:
            return ""
        # Standardize CID bullet artifacts from PDF font encoders
        text = re.sub(r"\(cid:\d+\)", "• ", text)
        text = unicodedata.normalize("NFKD", text)
        # Standardize bullets
        text = re.sub(r"[\u2022\u2023\u25E6\u2043\u2219\uf0a7\uf0b7\uf0d8\u25cf\u25cb\u25a0\x7f]", "\n• ", text)
        # Normalize non-breaking spaces and tabs
        text = text.replace("\xa0", " ").replace("\t", " ")
        # Compress multiple consecutive horizontal spaces to a single space while keeping newlines
        text = re.sub(r"[^\S\r\n]+", " ", text)
        # Strip excessive blank lines while preserving structural spacing
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _clean_line(self, line: str) -> str:
        """Trim whitespace and standardize single line."""
        line = re.sub(r"[ \t]+", " ", line)
        return line.strip()
