"""CLEARPATH CDP — OCR Service."""
import tempfile
from pathlib import Path

import cv2
import pdfplumber
import pytesseract
from pdf2image import convert_from_path

from app.schemas.ocr import BillOfLadingData, InvoiceData, PackingListData
from app.services.document_parser import BillOfLadingParser, InvoiceParser, PackingListParser
from app.services.image_preprocessor import ImagePreprocessor


class OCRService:
    """Engine OCR utama menggunakan Tesseract 5 + OpenCV."""

    def __init__(self):
        self.preprocessor = ImagePreprocessor()
        self.tesseract_config = "--oem 3 --psm 6 -l eng+ind"
        self.bl_parser = BillOfLadingParser()
        self.pl_parser = PackingListParser()
        self.inv_parser = InvoiceParser()

    def extract_from_pdf(self, pdf_path: str) -> list[str]:
        """Ekstrak teks dari PDF. Prioritaskan native text, fallback ke OCR."""
        text_pages = []
        
        # Try native text extraction first
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text and len(text.strip()) > 50:
                    text_pages.append(text)
                    
        # If native extraction yielded results, return them
        if text_pages:
            return text_pages

        # Fallback to OCR for scanned PDFs
        images = convert_from_path(pdf_path, dpi=300)
        for img in images:
            with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
                img.save(tmp.name, "PNG")
                text_pages.append(self.extract_from_image(tmp.name)["text"])
                
        return text_pages

    def extract_from_image(self, image_path: str) -> dict:
        """Preprocessing → Tesseract → return teks + confidence."""
        processed_img = self.preprocessor.preprocess_pipeline(image_path)
        
        # Extract data including confidence
        data = pytesseract.image_to_data(
            processed_img, config=self.tesseract_config, output_type=pytesseract.Output.DICT
        )
        
        # Reconstruct text and calculate average confidence
        text = pytesseract.image_to_string(processed_img, config=self.tesseract_config)
        confidence = self.get_confidence_score(data)
        
        return {"text": text, "confidence": confidence}

    def get_confidence_score(self, ocr_data: dict) -> float:
        """Hitung rata-rata confidence dari pytesseract image_to_data()."""
        conf_values = [float(conf) for conf in ocr_data.get("conf", []) if str(conf) != "-1"]
        if not conf_values:
            return 0.0
        return sum(conf_values) / len(conf_values) / 100.0  # Normalize to 0.0-1.0

    def parse_document(self, text: str, doc_type: str) -> dict:
        """Parse raw text into structured schema based on doc_type."""
        if doc_type == "BOL":
            return self.bl_parser.parse(text).model_dump()
        elif doc_type == "PACKING_LIST":
            # For PL, we need table extraction which is complex. Mocking empty table data.
            return self.pl_parser.parse(text, []).model_dump()
        elif doc_type in ("INVOICE", "CIPL"):
            return self.inv_parser.parse(text).model_dump()
        return {}
