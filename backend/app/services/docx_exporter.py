"""
DOCX-exporterare för remissyttranden
Skapar formaterade Word-dokument enligt Länsstyrelsens mall

TYPOGRAFI (Brand Guidelines december 2024):
- Rubriker: Open Sans Bold (fallback: Arial)
- Brödtext: Lora Regular (fallback: Times New Roman)
- Textfärg: Endast svart (100%) eller vit - inga andra färger

FÄRGPALETT:
- Huvudfärger: Länsstyrelseblå #013351, Skogsgrönt #1D551B, Vinrött #72142D
- För remissvar: Svart text på vit bakgrund (professionellt standardformat)

MALL-STRUKTUR:
Följer exempelyttrande från Länsstyrelsen VG med:
- Sida 1: Header, kontaktinfo, titel, innehåll
- Sida 2: "De som medverkat i beslutet", digital signatur
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
import re
import logging

logger = logging.getLogger(__name__)


class DOCXExporter:
    """Exporterar remissyttranden till formaterade DOCX-filer"""

    def __init__(self):
        self.org_name = "Länsstyrelsen Västra Götaland"
        self.org_address = "Postadress: 403 40 Göteborg"
        self.org_phone = "Telefon: 010-224 40 00"
        self.org_email = "E-post: vastragotaland@lansstyrelsen.se"
        self.org_web = "Webb: lansstyrelsen.se/vastra-gotaland"

        # Typografi enligt brand guidelines (december 2024)
        # Rubriker: Open Sans (fallback Arial)
        # Brödtext: Lora (fallback Times New Roman)
        self.heading_font = "Open Sans"
        self.heading_font_fallback = "Arial"
        self.body_font = "Lora"
        self.body_font_fallback = "Times New Roman"

    def create_remissvar_docx(
        self,
        remissvar_text: str,
        sou_title: str,
        sou_number: str,
        department: str = "Justitiedepartementet",
        department_email: str = "ju.remissvar@regeringskansliet.se",
        er_beteckning: Optional[str] = None,
        datum: Optional[str] = None,
        arendebeteckning: Optional[str] = None,
        beslutande: Optional[Dict[str, str]] = None
    ) -> Document:
        """
        Skapar ett formaterat DOCX-dokument enligt Länsstyrelsens mall

        Args:
            remissvar_text: Genererat remissvar
            sou_title: Titel på SOU/utredning
            sou_number: SOU-nummer (t.ex. "SOU 2025:101")
            department: Mottagande departement
            department_email: E-post till departementet
            er_beteckning: Departementets referensnummer
            datum: Datum för yttrandet (default: idag)
            arendebeteckning: Länsstyrelsens ärendenummer
            beslutande: Dict med beslutande personer

        Returns:
            Document-objekt redo att sparas
        """
        doc = Document()

        # Sätt marginaler
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(0.8)
            section.bottom_margin = Inches(0.8)
            section.left_margin = Inches(1.0)
            section.right_margin = Inches(1.0)

        # === HEADER - Första sidan ===

        # Organisationsnamn (vänster)
        org_para = doc.add_paragraph(self.org_name)
        org_para.runs[0].font.size = Pt(11)
        org_para.runs[0].font.name = self.heading_font_fallback  # Arial enligt brand guidelines

        # Header högersida (Yttrande, Datum, Ärendebeteckning)
        header_table = doc.add_table(rows=3, cols=2)
        header_table.autofit = False
        header_table.columns[0].width = Inches(5.5)
        header_table.columns[1].width = Inches(1.5)

        # Rad 1: Yttrande + sidnummer
        header_table.cell(0, 0).text = ""
        cell_yttrande = header_table.cell(0, 1)
        yttrande_para = cell_yttrande.paragraphs[0]
        yttrande_para.add_run("Yttrande").bold = True
        yttrande_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        yttrande_run = yttrande_para.add_run("\n1 (2)")
        yttrande_run.font.size = Pt(10)

        # Rad 2: Datum
        header_table.cell(1, 0).text = ""
        cell_datum = header_table.cell(1, 1)
        datum_para = cell_datum.paragraphs[0]
        datum_para.add_run("Datum").bold = True
        datum_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        datum_text = datum or datetime.now().strftime("%Y-%m-%d")
        datum_para.add_run(f"\n{datum_text}").font.size = Pt(10)

        # Rad 3: Ärendebeteckning
        header_table.cell(2, 0).text = ""
        cell_arende = header_table.cell(2, 1)
        arende_para = cell_arende.paragraphs[0]
        arende_para.add_run("Ärendebeteckning").bold = True
        arende_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        arende_text = arendebeteckning or "xxx-xxxx-20xx"
        arende_para.add_run(f"\n{arende_text}").font.size = Pt(10)

        # Ta bort borders från header table
        for row in header_table.rows:
            for cell in row.cells:
                cell._element.get_or_add_tcPr().append(
                    self._create_no_border_element()
                )

        doc.add_paragraph()  # Blankrad

        # Kontaktinformation (footer-liknande)
        contact_para = doc.add_paragraph()
        contact_para.add_run(f"{self.org_address}    {self.org_phone}    {self.org_email}    {self.org_web}")
        contact_para.runs[0].font.size = Pt(8)
        contact_para.runs[0].font.color.rgb = RGBColor(89, 89, 89)

        doc.add_paragraph()  # Blankrad

        # Mottagare
        dept_para = doc.add_paragraph(department)
        dept_para.runs[0].font.size = Pt(11)
        dept_email_para = doc.add_paragraph(department_email)
        dept_email_para.runs[0].font.size = Pt(11)

        doc.add_paragraph()  # Blankrad

        # Titel på remissen (H1-stil) - Open Sans Bold enligt brand guidelines
        title_para = doc.add_paragraph(sou_title)
        title_para.runs[0].font.size = Pt(16)
        title_para.runs[0].font.bold = True
        title_para.runs[0].font.name = self.heading_font_fallback  # Arial fallback för Open Sans

        # Er beteckning
        if er_beteckning:
            er_bet_para = doc.add_paragraph(f"Er beteckning: {er_beteckning}")
            er_bet_para.runs[0].font.size = Pt(10)
            er_bet_para.runs[0].font.italic = True

        doc.add_paragraph()  # Blankrad

        # Inledningstext
        intro_text = f"Länsstyrelsen i Västra Götaland yttrar sig över betänkandet/promemorian {sou_title} ({sou_number})"
        intro_para = doc.add_paragraph(intro_text)
        intro_para.runs[0].font.size = Pt(11)

        doc.add_paragraph()  # Blankrad

        # === REMISSVAR-INNEHÅLL ===
        # Parsa remissvar-texten och formatera den
        self._add_formatted_content(doc, remissvar_text)

        # === SIDA 2: DE SOM MEDVERKAT I BESLUTET ===
        doc.add_page_break()

        # Header sida 2
        header2_table = doc.add_table(rows=1, cols=2)
        header2_table.columns[0].width = Inches(5.5)
        header2_table.columns[1].width = Inches(1.5)

        cell_left = header2_table.cell(0, 0)
        left_para = cell_left.paragraphs[0]
        left_para.add_run(self.org_name).font.size = Pt(11)

        cell_right = header2_table.cell(0, 1)
        right_para = cell_right.paragraphs[0]
        right_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        right_para.add_run("Yttrande 2 (2)\n").font.size = Pt(10)
        right_para.add_run(f"{datum_text}    {arende_text}").font.size = Pt(10)

        # Ta bort borders
        for row in header2_table.rows:
            for cell in row.cells:
                cell._element.get_or_add_tcPr().append(
                    self._create_no_border_element()
                )

        doc.add_paragraph()
        doc.add_paragraph()

        # De som medverkat i beslutet
        beslut_heading = doc.add_paragraph("De som medverkat i beslutet")
        beslut_heading.runs[0].font.size = Pt(14)
        beslut_heading.runs[0].font.bold = True

        if beslutande:
            beslut_text = (
                f"Beslutet har fattats av {beslutande.get('titel', 'länsöverdirektören')} "
                f"{beslutande.get('namn', 'NN')} med {beslutande.get('foredragande_titel', 'analytikern')} "
                f"{beslutande.get('foredragande_namn', 'NN')} som föredragande."
            )
        else:
            beslut_text = (
                "Beslutet har fattats av länsöverdirektören NN med analytikern NN "
                "som föredragande. I den slutliga handläggningen medverkade "
                "avdelningschefen NN. I handläggningen i övrigt medverkade enhetschefen NN."
            )

        beslut_para = doc.add_paragraph(beslut_text)
        beslut_para.runs[0].font.size = Pt(11)

        doc.add_paragraph()

        # Digital signatur-text
        digital_para = doc.add_paragraph(
            "Denna handling har godkänts digitalt och saknar därför namnunderskrift."
        )
        digital_para.runs[0].font.size = Pt(10)
        digital_para.runs[0].font.italic = True

        return doc

    def _add_formatted_content(self, doc: Document, content: str):
        """
        Lägger till formaterat innehåll från remissvar-text

        Detekterar:
        - Rubriker (Sammanfattning, kapitelnummer, etc.)
        - Punktlistor
        - Normal text
        """
        lines = content.split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Detektera huvudrubriker (Sammanfattning, etc.) - Open Sans Bold
            if self._is_main_heading(line):
                heading_para = doc.add_paragraph(line)
                heading_para.runs[0].font.size = Pt(14)
                heading_para.runs[0].font.bold = True
                heading_para.runs[0].font.name = self.heading_font_fallback  # Arial fallback
                continue

            # Detektera underrubriker (numrerade kapitel) - Open Sans Bold
            if self._is_subheading(line):
                subheading_para = doc.add_paragraph(line)
                subheading_para.runs[0].font.size = Pt(12)
                subheading_para.runs[0].font.bold = True
                subheading_para.runs[0].font.name = self.heading_font_fallback  # Arial fallback
                continue

            # Detektera punktlistor - Lora Regular
            if line.startswith(('- ', '• ', '* ', '○ ')):
                bullet_para = doc.add_paragraph(line[2:], style='List Bullet')
                bullet_para.runs[0].font.size = Pt(11)
                bullet_para.runs[0].font.name = self.body_font_fallback  # Times New Roman fallback
                continue

            # Normal text - Lora Regular enligt brand guidelines
            para = doc.add_paragraph(line)
            para.runs[0].font.size = Pt(11)
            para.runs[0].font.name = self.body_font_fallback  # Times New Roman fallback för Lora

    def _is_main_heading(self, text: str) -> bool:
        """Identifiera huvudrubriker"""
        main_headings = [
            'sammanfattning',
            'inledning',
            'bakgrund',
            'övergripande synpunkter',
            'avslutande synpunkter',
            'slutsatser'
        ]
        return text.lower() in main_headings

    def _is_subheading(self, text: str) -> bool:
        """Identifiera underrubriker (numrerade)"""
        # Matchar format som "4.3 Titel", "1. Titel", etc.
        pattern = r'^[\d.]+\s+[A-ZÅÄÖ]'
        return bool(re.match(pattern, text))

    def _create_no_border_element(self):
        """Skapar ett XML-element för att ta bort tabellborders"""
        from docx.oxml import OxmlElement

        tcPr = OxmlElement('w:tcBorders')
        for border_name in ['top', 'left', 'bottom', 'right']:
            border = OxmlElement(f'w:{border_name}')
            border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'none')
            tcPr.append(border)
        return tcPr

    def save_document(self, doc: Document, output_path: Path):
        """Sparar dokument till fil"""
        doc.save(output_path)
        logger.info(f"DOCX-dokument sparat till: {output_path}")
