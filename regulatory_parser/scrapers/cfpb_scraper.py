"""CFPB supervisory guidance scraper."""
from __future__ import annotations
import re
from config import REGULATORY_SOURCES
from models.regulatory_doc import PDFLink
from scrapers.base_scraper import BaseScraper


class CFPBScraper(BaseScraper):
    agency = "CFPB"
    base_url = REGULATORY_SOURCES["CFPB"]["base_url"]

    def discover_pdf_links(self, max_docs: int = 20) -> list[PDFLink]:
        links: list[PDFLink] = []
        guidance_url = REGULATORY_SOURCES["CFPB"]["guidance_url"]
        soup = self.get_soup(guidance_url)
        if not soup:
            return links

        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.lower().endswith(".pdf") or "/compliance/supervisory-guidance/" in href:
                text = a.get_text(strip=True)
                abs_url = self.absolute_url(href)
                pdf_url = abs_url if href.lower().endswith(".pdf") else (
                    self._find_pdf_on_page(abs_url) or abs_url
                )
                links.append(PDFLink(
                    url=pdf_url,
                    title=text,
                    document_number="",
                    source_page=guidance_url,
                    agency=self.agency,
                ))
                if len(links) >= max_docs:
                    break

        return links[:max_docs]

    def _find_pdf_on_page(self, url: str) -> str | None:
        soup = self.get_soup(url)
        if not soup:
            return None
        for a in soup.find_all("a", href=True):
            if a["href"].lower().endswith(".pdf"):
                return self.absolute_url(a["href"])
        return None
