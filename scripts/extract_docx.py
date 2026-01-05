#!/usr/bin/env python3
"""Extract text from .docx files to .txt for analysis"""

from docx import Document
from pathlib import Path
import sys

def extract_text_from_docx(docx_path):
    """Extract all text from a .docx file"""
    doc = Document(docx_path)
    text_parts = []

    for para in doc.paragraphs:
        if para.text.strip():
            text_parts.append(para.text)

    # Also extract from tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text_parts.append(cell.text)

    return '\n\n'.join(text_parts)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_docx.py <path_to_docx>")
        sys.exit(1)

    docx_path = Path(sys.argv[1])

    if not docx_path.exists():
        print(f"File not found: {docx_path}")
        sys.exit(1)

    text = extract_text_from_docx(docx_path)
    print(text)
