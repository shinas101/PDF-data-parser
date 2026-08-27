"""
DOCX document loader using python-docx.
"""

from pathlib import Path
from typing import Dict, Any, List
import unicodedata
import re

from src.loaders.base import BaseLoader, DocumentContent


class DOCXLoader(BaseLoader):
    """Loads and extracts text and table structures from DOCX resume files."""

    def load(self, file_path: Path) -> DocumentContent:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"DOCX file not found: {file_path}")

        try:
            import docx
            doc = docx.Document(str(file_path))
        except Exception as e:
            raise ValueError(f"Failed to load DOCX file {file_path}: {e}")

        extracted_lines: List[str] = []

        # 1. Extract paragraphs
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                extracted_lines.append(text)

        # 2. Extract tables (commonly used for skills matrices, contact grids, education tables)
        for table in doc.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                # Remove duplicate adjacent cells caused by merged cells in Word tables
                deduped = []
                for cell in row_cells:
                    if not deduped or cell != deduped[-1]:
                        deduped.append(cell)
                if deduped:
                    extracted_lines.append(" | ".join(deduped))

        full_text = "\n".join(extracted_lines)
        cleaned_text = self._clean_text(full_text)
        cleaned_lines = [line.strip() for line in cleaned_text.splitlines() if line.strip()]

        metadata = {
            "format": "DOCX",
            "engine": "python-docx",
            "paragraph_count": len(doc.paragraphs),
            "table_count": len(doc.tables),
            "file_name": file_path.name
        }

        return DocumentContent(
            raw_text=cleaned_text,
            lines=cleaned_lines,
            metadata=metadata
        )

    def _clean_text(self, text: str) -> str:
        """Normalize Unicode characters, standardize bullets and spacing."""
        if not text:
            return ""
        text = unicodedata.normalize("NFKD", text)
        text = re.sub(r"[\u2022\u2023\u25E6\u2043\u2219\uf0a7\uf0b7\uf0d8\u25cf\u25cb\u25a0]", "\n• ", text)
        text = text.replace("\xa0", " ").replace("\t", " ")
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()
