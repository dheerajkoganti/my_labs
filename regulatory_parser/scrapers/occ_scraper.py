"""OCC (Office of the Comptroller of the Currency) scraper."""
from __future__ import annotations
import re
from config import REGULATORY_SOURCES
from models.regulatory_doc import PDFLink
from scrapers.base_scraper import BaseScraper


class OCCScraper(BaseScraper):
    agency = "OCC"
    base_url = REGULATORY_SOURCES["OCC"]["base_url"]

    def discover_pdf_links(self, max_docs: int = 20) -> list[PDFLink]:
        links: list[PDFLink] = []

        # OCC Bulletins page
        bulletin_url = REGULATORY_SOURCES["OCC"]["bulletins_url"]
        soup = self.get_soup(bulletin_url)
        if soup:
            links.extend(self._parse_bulletin_page(soup, bulletin_url))

        return links[:max_docs]

    def _parse_bulletin_page(self, soup, source_url: str) -> list[PDFLink]:
        links: list[PDFLink] = []
        for row in soup.select("table tr, .bulletin-item, li"):
            anchors = row.find_all("a", href=True)
            for a in anchors:
                href = a["href"]
                if href.lower().endswith(".pdf") or "/news-issuances/bulletins/" in href:
                    text = a.get_text(strip=True)
                    doc_num = self._extract_doc_number(text, href)
                    date_text = self._extract_date_from_row(row)
                    pdf_url = self.absolute_url(href)
                    # If the link points to a landing page, try to find the PDF
                    if not href.lower().endswith(".pdf"):
                        pdf_url = self._find_pdf_on_landing(pdf_url) or pdf_url
                    links.append(PDFLink(
                        url=pdf_url,
                        title=text,
                        document_number=doc_num,
                        date_text=date_text,
                        source_page=source_url,
                        agency=self.agency,
                    ))
        return links

    def _find_pdf_on_landing(self, url: str) -> str | None:
        soup = self.get_soup(url)
        if not soup:
            return None
        for a in soup.find_all("a", href=True):
            if a["href"].lower().endswith(".pdf"):
                return self.absolute_url(a["href"])
        return None

    @staticmethod
    def _extract_doc_number(text: str, href: str) -> str:
        m = re.search(r"OCC[\s\-](\d{4}[-–]\d+)", text, re.I)
        if m:
            return f"OCC {m.group(1)}"
        m = re.search(r"(\d{4}-\d+)", href)
        if m:
            return f"OCC {m.group(1)}"
        return ""

    @staticmethod
    def _extract_date_from_row(row) -> str:
        text = row.get_text(" ", strip=True)
        m = re.search(r"(January|February|March|April|May|June|July|August|"
                      r"September|October|November|December)\s+\d{1,2},?\s+\d{4}", text)
        return m.group(0) if m else ""
