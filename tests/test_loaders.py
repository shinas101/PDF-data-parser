"""
Unit tests for document loaders (PDFLoader and DOCXLoader).
"""

import pytest
from pathlib import Path
from src.loaders import PDFLoader, DOCXLoader, get_loader_for_file

SAMPLE_DIR = Path(__file__).parent.parent / "sample_resumes"


def test_get_loader_factory():
    pdf_loader = get_loader_for_file("sample.pdf")
    assert isinstance(pdf_loader, PDFLoader)

    docx_loader = get_loader_for_file("sample.docx")
    assert isinstance(docx_loader, DOCXLoader)

    with pytest.raises(ValueError):
        get_loader_for_file("sample.txt")


def test_pdf_loader_sample_1():
    pdf_path = SAMPLE_DIR / "sample_resume_1_software_engineer.pdf"
    if not pdf_path.exists():
        pytest.skip("Sample PDF not generated")

    loader = PDFLoader()
    content = loader.load(pdf_path)

    assert content.raw_text is not None
    assert len(content.lines) > 5
    assert "Aarav Sharma" in content.raw_text
    assert "aarav.sharma@example.com" in content.raw_text
    assert content.metadata["format"] == "PDF"


def test_docx_loader_sample_1():
    docx_path = SAMPLE_DIR / "sample_resume_1_software_engineer.docx"
    if not docx_path.exists():
        pytest.skip("Sample DOCX not generated")

    loader = DOCXLoader()
    content = loader.load(docx_path)

    assert content.raw_text is not None
    assert len(content.lines) > 5
    assert "Aarav Sharma" in content.raw_text
    assert "aarav.sharma@example.com" in content.raw_text
    assert content.metadata["format"] == "DOCX"


def test_missing_file_raises_error():
    loader = PDFLoader()
    with pytest.raises(FileNotFoundError):
        loader.load(Path("non_existent_file_12345.pdf"))


def test_paddle_ocr_loader_interface():
    from src.loaders.ocr_loader import PaddleOCRLoader
    ocr_loader = PaddleOCRLoader()
    assert hasattr(ocr_loader, "extract_from_pdf")
    assert hasattr(ocr_loader, "extract_from_image")
