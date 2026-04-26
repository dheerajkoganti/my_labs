"""OFAC (Office of Foreign Assets Control) scraper."""
from __future__ import annotations
import re
from config import REGULATORY_SOURCES
from models.regulatory_doc import PDFLink
from scrapers.base_scraper import BaseScraper


class OFACScraper(BaseScraper):
    agency = "OFAC"
    base_url = REGULATORY_SOURCES["OFAC"]["base_url"]

    def discover_pdf_links(self, max_docs: int = 20) -> list[PDFLink]:
        links: list[PDFLink] = []

        # OFAC guidance / framework documents
        guidance_url = "https://ofac.treasury.gov/media/901"
        soup = self.get_soup(guidance_url)
        if soup:
            links.extend(self._parse_ofac_page(soup, guidance_url))

        # OFAC SDN / compliance resources
        compliance_url = "https://ofac.treasury.gov/compliance-guidelines"
        soup2 = self.get_soup(compliance_url)
        if soup2:
            links.extend(self._parse_ofac_page(soup2, compliance_url))

        return links[:max_docs]

    def _parse_ofac_page(self, soup, source_url: str) -> list[PDFLink]:
        links: list[PDFLink] = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.lower().endswith(".pdf"):
                text = a.get_text(strip=True)
                links.append(PDFLink(
                    url=self.absolute_url(href),
                    title=text or "OFAC Document",
                    document_number=self._extract_doc_number(text),
                    source_page=source_url,
                    agency=self.agency,
                ))
        return links

    @staticmethod
    def _extract_doc_number(text: str) -> str:
        m = re.search(r"(OFAC[-\s]\d+|SDN[-\s]\w+)", text, re.I)
        return m.group(0) if m else ""
