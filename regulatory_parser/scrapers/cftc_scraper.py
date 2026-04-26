"""CFTC rules and guidance scraper."""
from __future__ import annotations
import re
from config import REGULATORY_SOURCES
from models.regulatory_doc import PDFLink
from scrapers.base_scraper import BaseScraper


class CFTCScraper(BaseScraper):
    agency = "CFTC"
    base_url = REGULATORY_SOURCES["CFTC"]["base_url"]

    def discover_pdf_links(self, max_docs: int = 20) -> list[PDFLink]:
        links: list[PDFLink] = []
        rules_url = REGULATORY_SOURCES["CFTC"]["guidance_url"]
        soup = self.get_soup(rules_url)
        if not soup:
            return links

        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.lower().endswith(".pdf"):
                text = a.get_text(strip=True)
                links.append(PDFLink(
                    url=self.absolute_url(href),
                    title=text,
                    document_number=self._extract_rule_number(text, href),
                    source_page=rules_url,
                    agency=self.agency,
                ))
                if len(links) >= max_docs:
                    break

        return links[:max_docs]

    @staticmethod
    def _extract_rule_number(text: str, href: str) -> str:
        m = re.search(r"(CFTC[-\s]?\d+[-–]\d+|Regulation\s+[\d\.]+)", text, re.I)
        return m.group(0) if m else ""
