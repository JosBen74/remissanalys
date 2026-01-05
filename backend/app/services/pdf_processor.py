"""
PDF-bearbetning och textextraktion
Hanterar PDF-extrahering med PyMuPDF, pdfplumber och Tesseract OCR
"""

import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from PIL import Image
from pathlib import Path
from typing import Dict, List, Optional
import hashlib
import io
import logging

from ..core.config import settings

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Hanterar PDF-extrahering och bearbetning"""

    def __init__(self):
        self.tesseract_path = settings.TESSERACT_PATH
        self.max_size_mb = settings.PDF_MAX_SIZE_MB
        self.ocr_language = settings.OCR_LANGUAGE

    def extract_text(self, pdf_path: Path, extract_tables: bool = False) -> Dict[str, any]:
        """
        Extraherar text från PDF

        Args:
            pdf_path: Sökväg till PDF-fil
            extract_tables: Om tabeller ska extraheras (långsamt, default False)

        Returns:
            Dict med extraherad text, metadata och hash
        """
        logger.info(f"Bearbetar PDF: {pdf_path}")

        # Kontrollera filstorlek
        file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
        if file_size_mb > self.max_size_mb:
            raise ValueError(f"PDF-filen är för stor: {file_size_mb:.1f} MB (max {self.max_size_mb} MB)")

        logger.info(f"PDF-storlek: {file_size_mb:.1f} MB")

        # Beräkna hash för duplettkontroll
        pdf_hash = self._calculate_hash(pdf_path)

        # Försök textextraktion med PyMuPDF först
        text = self._extract_with_pymupdf(pdf_path)

        # Om lite eller ingen text hittades, försök OCR
        if len(text.strip()) < 100:
            logger.info("Lite text hittad, försöker OCR...")
            text = self._extract_with_ocr(pdf_path)

        logger.info(f"Text extraherad: {len(text)} tecken")

        # Extrahera metadata
        metadata = self._extract_metadata(pdf_path)

        # Extrahera tabeller endast om explicit begärt (långsamt för stora PDFs)
        tables = []
        if extract_tables:
            logger.info("Extraherar tabeller (kan ta lång tid)...")
            tables = self._extract_tables(pdf_path)
        else:
            logger.info("Hoppar över tabellextraktion för snabbare bearbetning")

        return {
            "text": text,
            "metadata": metadata,
            "tables": tables,
            "pdf_hash": pdf_hash,
            "file_path": str(pdf_path)
        }

    def _extract_with_pymupdf(self, pdf_path: Path) -> str:
        """Extrahera text med PyMuPDF"""
        text_parts = []

        try:
            with fitz.open(pdf_path) as doc:
                for page_num, page in enumerate(doc, 1):
                    page_text = page.get_text()
                    if page_text.strip():
                        text_parts.append(f"--- Sida {page_num} ---\n{page_text}")
        except Exception as e:
            logger.error(f"PyMuPDF-extraktion misslyckades: {e}")
            return ""

        return "\n\n".join(text_parts)

    def _extract_with_ocr(self, pdf_path: Path) -> str:
        """Extrahera text med Tesseract OCR"""
        text_parts = []

        try:
            with fitz.open(pdf_path) as doc:
                for page_num, page in enumerate(doc, 1):
                    # Konvertera sida till bild
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom för bättre OCR
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

                    # OCR
                    page_text = pytesseract.image_to_string(img, lang=self.ocr_language)

                    if page_text.strip():
                        text_parts.append(f"--- Sida {page_num} (OCR) ---\n{page_text}")

        except Exception as e:
            logger.error(f"OCR-extraktion misslyckades: {e}")
            return ""

        return "\n\n".join(text_parts)

    def _extract_tables(self, pdf_path: Path) -> List[Dict]:
        """Extrahera tabeller med pdfplumber"""
        tables = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_tables = page.extract_tables()
                    for table_num, table in enumerate(page_tables, 1):
                        tables.append({
                            "page": page_num,
                            "table_num": table_num,
                            "data": table
                        })
        except Exception as e:
            logger.error(f"Tabellextraktion misslyckades: {e}")

        return tables

    def _extract_metadata(self, pdf_path: Path) -> Dict:
        """Extrahera PDF-metadata"""
        metadata = {}

        try:
            with fitz.open(pdf_path) as doc:
                metadata = {
                    "title": doc.metadata.get("title", ""),
                    "author": doc.metadata.get("author", ""),
                    "subject": doc.metadata.get("subject", ""),
                    "creator": doc.metadata.get("creator", ""),
                    "producer": doc.metadata.get("producer", ""),
                    "creation_date": doc.metadata.get("creationDate", ""),
                    "mod_date": doc.metadata.get("modDate", ""),
                    "pages": doc.page_count
                }
        except Exception as e:
            logger.error(f"Metadata-extraktion misslyckades: {e}")

        return metadata

    def _calculate_hash(self, pdf_path: Path) -> str:
        """Beräkna SHA-256 hash för PDF-fil"""
        sha256_hash = hashlib.sha256()

        with open(pdf_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)

        return sha256_hash.hexdigest()

    def extract_metadata_from_text(self, text: str) -> Dict[str, Optional[str]]:
        """
        Extrahera strukturerad metadata från yttrande-text
        (t.ex. diarienummer, datum, handläggare)

        TODO: Implementera regelbaserad eller LLM-baserad extraktion
        """
        # Placeholder - implementera specifik logik
        return {
            "diarienummer": None,
            "yttrande_datum": None,
            "handläggare": None
        }
