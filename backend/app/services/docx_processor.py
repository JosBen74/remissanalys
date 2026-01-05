"""
DOCX-bearbetning och textextraktion
Hanterar DOCX-extrahering med python-docx
"""

from docx import Document
from pathlib import Path
from typing import Dict, List, Optional
import hashlib
import logging

logger = logging.getLogger(__name__)


class DOCXProcessor:
    """Hanterar DOCX-extrahering och bearbetning"""

    def __init__(self):
        self.max_size_mb = 50  # Max filstorlek

    def extract_text(self, docx_path: Path) -> Dict[str, any]:
        """
        Extraherar text från DOCX

        Args:
            docx_path: Sökväg till DOCX-fil

        Returns:
            Dict med extraherad text, metadata och hash
        """
        logger.info(f"Bearbetar DOCX: {docx_path}")

        # Kontrollera filstorlek
        file_size_mb = docx_path.stat().st_size / (1024 * 1024)
        if file_size_mb > self.max_size_mb:
            raise ValueError(f"DOCX-filen är för stor: {file_size_mb:.1f} MB (max {self.max_size_mb} MB)")

        # Beräkna hash för duplettkontroll
        docx_hash = self._calculate_hash(docx_path)

        # Extrahera text
        text = self._extract_with_python_docx(docx_path)

        # Extrahera metadata
        metadata = self._extract_metadata(docx_path)

        # Extrahera tabeller
        tables = self._extract_tables(docx_path)

        return {
            "text": text,
            "metadata": metadata,
            "tables": tables,
            "docx_hash": docx_hash,
            "file_path": str(docx_path)
        }

    def _extract_with_python_docx(self, docx_path: Path) -> str:
        """Extrahera text med python-docx"""
        text_parts = []

        try:
            doc = Document(docx_path)

            # Extrahera alla stycken
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)

        except Exception as e:
            logger.error(f"DOCX-extraktion misslyckades: {e}")
            return ""

        return "\n\n".join(text_parts)

    def _extract_tables(self, docx_path: Path) -> List[Dict]:
        """Extrahera tabeller från DOCX"""
        tables = []

        try:
            doc = Document(docx_path)

            for table_num, table in enumerate(doc.tables, 1):
                table_data = []
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data.append(row_data)

                tables.append({
                    "table_num": table_num,
                    "data": table_data
                })

        except Exception as e:
            logger.error(f"Tabellextraktion misslyckades: {e}")

        return tables

    def _extract_metadata(self, docx_path: Path) -> Dict:
        """Extrahera DOCX-metadata"""
        metadata = {}

        try:
            doc = Document(docx_path)
            core_props = doc.core_properties

            metadata = {
                "title": core_props.title or "",
                "author": core_props.author or "",
                "subject": core_props.subject or "",
                "created": str(core_props.created) if core_props.created else "",
                "modified": str(core_props.modified) if core_props.modified else "",
                "paragraphs": len(doc.paragraphs),
                "tables": len(doc.tables)
            }
        except Exception as e:
            logger.error(f"Metadata-extraktion misslyckades: {e}")

        return metadata

    def _calculate_hash(self, docx_path: Path) -> str:
        """Beräkna SHA-256 hash för DOCX-fil"""
        sha256_hash = hashlib.sha256()

        with open(docx_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)

        return sha256_hash.hexdigest()
