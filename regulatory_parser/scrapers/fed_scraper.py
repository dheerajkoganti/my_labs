"""Federal Reserve Board scraper (SR Letters)."""
from __future__ import annotations
import re
from config import REGULATORY_SOURCES
from models.regulatory_doc import PDFLink
from scrapers.base_scraper import BaseScraper


class FedScraper(BaseScraper):
    agency = "FED"
    base_url = REGULATORY_SOURCES["FED"]["base_url"]

    def discover_pdf_links(self, max_docs: int = 20) -> list[PDFLink]:
        links: list[PDFLink] = []
        sr_url = REGULATORY_SOURCES["FED"]["guidance_url"]
        soup = self.get_soup(sr_url)
        if not soup:
            return links

        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "/srletters/sr" in href.lower() or href.lower().endswith(".pdf"):
                text = a.get_text(strip=True)
                abs_url = self.absolute_url(href)
                if href.lower().endswith(".pdf"):
                    pdf_url = abs_url
                else:
                    pdf_url = self._find_pdf_on_sr_page(abs_url) or abs_url
                links.append(PDFLink(
                    url=pdf_url,
                    title=text,
                    document_number=self._extract_sr_number(text, href),
                    source_page=sr_url,
                    agency=self.agency,
                ))
                if len(links) >= max_docs:
                    break

        return links[:max_docs]

    def _find_pdf_on_sr_page(self, url: str) -> str | None:
        soup = self.get_soup(url)
        if not soup:
            return None
        for a in soup.find_all("a", href=True):
            if a["href"].lower().endswith(".pdf"):
                return self.absolute_url(a["href"])
        return None

    @staticmethod
    def _extract_sr_number(text: str, href: str) -> str:
        m = re.search(r"SR[\s\-](\d{2}[-–]\d+)", text, re.I)
        if m:
            return f"SR {m.group(1)}"
        m = re.search(r"sr(\d{2}-\d+)", href, re.I)
        if m:
            return f"SR {m.group(1)}"
        return ""
