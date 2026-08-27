"""
PaddleOCR optical character recognition engine for scanned resumes and images.
Extracts text from scanned PDF pages and images with bounding-box spatial sorting.
"""

from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional
import os
import io
import numpy as np
from PIL import Image

_paddle_ocr_instance = None


def get_paddle_ocr():
    """Lazy-loads and caches the PaddleOCR engine instance."""
    global _paddle_ocr_instance
    if _paddle_ocr_instance is None:
        try:
            from paddleocr import PaddleOCR
            # Initialize with English language and angle classification
            _paddle_ocr_instance = PaddleOCR(
                use_angle_cls=True,
                lang="en",
                show_log=False
            )
        except Exception as e:
            raise ImportError(
                f"PaddleOCR is not available or failed to initialize: {e}. "
                "Please ensure paddleocr and paddlepaddle are installed."
            )
    return _paddle_ocr_instance


class PaddleOCRLoader:
    """Extracts text from scanned PDFs and images using PaddleOCR."""

    def extract_from_pdf(self, file_path: Path, dpi: int = 200) -> Tuple[str, List[str], Dict[str, Any]]:
        """
        Renders PDF pages to images and runs PaddleOCR on each page.
        Returns:
            Tuple of (full_text, lines, metadata)
        """
        import pdfplumber

        ocr = get_paddle_ocr()
        page_texts = []
        total_pages = 0

        with pdfplumber.open(file_path) as pdf:
            total_pages = len(pdf.pages)
            for page_idx, page in enumerate(pdf.pages):
                try:
                    # Convert page to PIL image
                    pil_img = page.to_image(resolution=dpi).original
                    page_text = self.extract_from_image(pil_img, ocr=ocr)
                    if page_text:
                        page_texts.append(page_text)
                except Exception as ex:
                    continue

        full_text = "\n\n".join(page_texts)
        metadata = {
            "format": "PDF",
            "engine": "PaddleOCR",
            "is_scanned": True,
            "page_count": total_pages,
            "file_name": file_path.name
        }

        return full_text, full_text.splitlines(), metadata

    def extract_from_image(self, image: Image.Image | np.ndarray, ocr=None) -> str:
        """
        Runs OCR on a PIL Image or numpy array, sorting detected text lines spatially.
        """
        if ocr is None:
            ocr = get_paddle_ocr()

        if isinstance(image, Image.Image):
            img_array = np.array(image.convert("RGB"))
        else:
            img_array = image

        result = ocr.ocr(img_array, cls=True)
        if not result or not result[0]:
            return ""

        # Each item in result[0] is: [ [[x1, y1], [x2, y2], [x3, y3], [x4, y4]], (text, confidence) ]
        boxes_and_text = []
        for line_item in result[0]:
            if line_item and len(line_item) == 2:
                box, (txt, score) = line_item
                # top-left y coordinate and top-left x coordinate
                top_y = min(pt[1] for pt in box)
                left_x = min(pt[0] for pt in box)
                boxes_and_text.append((top_y, left_x, txt.strip()))

        # Sort top-to-bottom, left-to-right with line grouping threshold (y tolerance of ~12px)
        boxes_and_text.sort(key=lambda item: item[0])
        
        lines: List[str] = []
        current_line_items = []
        current_y = None
        y_threshold = 14.0  # Vertical distance threshold to consider on same line

        for top_y, left_x, text in boxes_and_text:
            if not text:
                continue
            if current_y is None or abs(top_y - current_y) <= y_threshold:
                current_line_items.append((left_x, text))
                current_y = top_y if current_y is None else (current_y + top_y) / 2
            else:
                # Sort items on the same horizontal line from left to right
                current_line_items.sort(key=lambda item: item[0])
                lines.append(" ".join(t for _, t in current_line_items))
                current_line_items = [(left_x, text)]
                current_y = top_y

        if current_line_items:
            current_line_items.sort(key=lambda item: item[0])
            lines.append(" ".join(t for _, t in current_line_items))

        return "\n".join(lines)
