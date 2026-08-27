"""
Document loaders package.
"""

from pathlib import Path
from typing import Union
from src.loaders.base import BaseLoader, DocumentContent
from src.loaders.pdf_loader import PDFLoader
from src.loaders.docx_loader import DOCXLoader
from src.loaders.ocr_loader import PaddleOCRLoader


def get_loader_for_file(file_path: Union[str, Path]) -> BaseLoader:
    """Factory to return appropriate loader for the given file extension."""
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        return PDFLoader()
    elif ext in [".docx", ".doc"]:
        return DOCXLoader()
    else:
        raise ValueError(f"Unsupported file format '{ext}'. Only .pdf and .docx are supported.")


__all__ = ["BaseLoader", "DocumentContent", "PDFLoader", "DOCXLoader", "PaddleOCRLoader", "get_loader_for_file"]
