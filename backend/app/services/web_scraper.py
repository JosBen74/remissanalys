"""
Web scraper för att hämta SOU-utredningar från regeringen.se
"""

import requests
from bs4 import BeautifulSoup
from pathlib import Path
import logging
from typing import Dict, Optional
import re
from urllib.parse import urljoin, urlparse
import tempfile

from .pdf_processor import PDFProcessor

logger = logging.getLogger(__name__)


class WebScraper:
    """Scraper för att hämta SOU-dokument från regeringen.se"""

    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_from_url(self, url: str) -> Dict:
        """
        Hämta SOU-text från URL

        Args:
            url: URL till regeringen.se-sida eller direkt PDF-länk

        Returns:
            Dict med text, metadata och källinformation
        """
        # Validera URL
        if not self._is_valid_url(url):
            raise ValueError("Endast URL:er från regeringen.se är tillåtna")

        logger.info(f"Hämtar innehåll från: {url}")

        # Kolla om URL:en är en direkt PDF-länk
        if url.lower().endswith('.pdf'):
            logger.info("Direkt PDF-länk detekterad, laddar ner PDF...")
            # Skapa pdf_info dict för direkt PDF-länk
            pdf_info = {
                'url': url,
                'text': url.split('/')[-1],  # Använd filnamnet som text
                'href': url
            }
            return self._fetch_pdf_from_link(pdf_info, url)

        # Hämta sidan
        response = self.session.get(url, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Försök hitta PDF-länkar
        pdf_links = self._find_pdf_links(soup, url)

        if pdf_links:
            logger.info(f"Hittade {len(pdf_links)} PDF-länk(ar)")
            # Hämta första PDF
            return self._fetch_pdf_from_link(pdf_links[0], url)
        else:
            # Extrahera text direkt från HTML
            logger.info("Ingen PDF hittad, extraherar text från HTML")
            return self._extract_text_from_html(soup, url)

    def _is_valid_url(self, url: str) -> bool:
        """Validera att URL är från regeringen.se"""
        parsed = urlparse(url)
        return parsed.netloc in ['regeringen.se', 'www.regeringen.se']

    def _find_pdf_links(self, soup: BeautifulSoup, base_url: str) -> list:
        """Hitta PDF-länkar på sidan"""
        pdf_links = []

        # Leta efter länkar som slutar med .pdf
        for link in soup.find_all('a', href=True):
            href = link['href']
            if href.lower().endswith('.pdf'):
                # Gör till absolut URL
                absolute_url = urljoin(base_url, href)

                # Filtrera efter relevanta SOU/Ds PDF:er
                if any(keyword in href.lower() for keyword in ['sou', 'ds', 'betankande', 'utredning']):
                    pdf_links.append({
                        'url': absolute_url,
                        'text': link.get_text(strip=True),
                        'href': href
                    })

        return pdf_links

    def _fetch_pdf_from_link(self, pdf_info: Dict, source_url: str) -> Dict:
        """Hämta och processa PDF från länk"""
        pdf_url = pdf_info['url']
        logger.info(f"Laddar ner PDF: {pdf_url}")

        # Ladda ner PDF
        response = self.session.get(pdf_url, timeout=60)
        response.raise_for_status()

        # Spara temporärt
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(response.content)
            tmp_path = Path(tmp_file.name)

        try:
            # Extrahera text från PDF
            result = self.pdf_processor.extract_text(tmp_path)

            # Lägg till metadata
            result['metadata']['source_url'] = source_url
            result['metadata']['pdf_url'] = pdf_url
            result['metadata']['pdf_title'] = pdf_info.get('text', '')
            result['metadata']['source_type'] = 'pdf'

            return result

        finally:
            # Städa upp temporär fil
            tmp_path.unlink(missing_ok=True)

    def _extract_text_from_html(self, soup: BeautifulSoup, source_url: str) -> Dict:
        """Extrahera text direkt från HTML-sidan"""

        # Ta bort script och style-element
        for element in soup(['script', 'style', 'nav', 'footer', 'header']):
            element.decompose()

        # Hitta huvudinnehåll
        main_content = soup.find('main') or soup.find('article') or soup.find('div', class_=re.compile('content|main'))

        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        else:
            text = soup.get_text(separator='\n', strip=True)

        # Rensa onödiga radbrytningar
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)

        # Extrahera titel
        title = soup.find('h1')
        title_text = title.get_text(strip=True) if title else 'Okänd titel'

        # Försök hitta SOU-nummer
        sou_match = re.search(r'SOU\s+(\d{4}):(\d+)', text)
        sou_number = sou_match.group(0) if sou_match else None

        return {
            'text': text,
            'metadata': {
                'source_url': source_url,
                'source_type': 'html',
                'title': title_text,
                'sou_number': sou_number,
                'char_count': len(text),
                'word_count': len(text.split())
            }
        }

    def extract_sou_info(self, url: str) -> Dict:
        """
        Extrahera metadata om SOU från URL

        Returns:
            Dict med titel, nummer, datum etc.
        """
        response = self.session.get(url, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        info = {
            'url': url,
            'title': None,
            'sou_numbers': [],
            'published_date': None,
            'pdf_links': []
        }

        # Titel
        title = soup.find('h1')
        if title:
            info['title'] = title.get_text(strip=True)

        # SOU-nummer
        text = soup.get_text()
        sou_matches = re.findall(r'SOU\s+(\d{4}):(\d+)', text)
        info['sou_numbers'] = [f"SOU {year}:{number}" for year, number in sou_matches]

        # PDF-länkar
        info['pdf_links'] = self._find_pdf_links(soup, url)

        return info
