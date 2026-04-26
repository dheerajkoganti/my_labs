"""SEC final rules and releases scraper."""
from __future__ import annotations
import re
from config import REGULATORY_SOURCES
from models.regulatory_doc import PDFLink
from scrapers.base_scraper import BaseScraper


class SECScraper(BaseScraper):
    agency = "SEC"
    base_url = REGULATORY_SOURCES["SEC"]["base_url"]

    def discover_pdf_links(self, max_docs: int = 20) -> list[PDFLink]:
        links: list[PDFLink] = []
        rules_url = REGULATORY_SOURCES["SEC"]["guidance_url"]
        soup = self.get_soup(rules_url)
        if soup:
            links.extend(self._parse_rules_page(soup, rules_url))
        return links[:max_docs]

    def _parse_rules_page(self, soup, source_url: str) -> list[PDFLink]:
        links: list[PDFLink] = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.lower().endswith(".pdf") or "/rules/final/" in href:
                text = a.get_text(strip=True)
                abs_url = self.absolute_url(href)
                pdf_url = abs_url if href.lower().endswith(".pdf") else (
                    self._find_pdf_on_page(abs_url) or abs_url
                )
                links.append(PDFLink(
                    url=pdf_url,
                    title=text,
                    document_number=self._extract_release_number(text, href),
                    source_page=source_url,
                    agency=self.agency,
                ))
        return links

    def _find_pdf_on_page(self, url: str) -> str | None:
        soup = self.get_soup(url)
        if not soup:
            return None
        for a in soup.find_all("a", href=True):
            if a["href"].lower().endswith(".pdf"):
                return self.absolute_url(a["href"])
        return None

    @staticmethod
    def _extract_release_number(text: str, href: str) -> str:
        m = re.search(r"(Release No\.?\s+[\w\-]+)", text, re.I)
        if m:
            return m.group(1)
        m = re.search(r"(33-\d+|34-\d+|IA-\d+|IC-\d+)", href)
        if m:
            return m.group(1)
        return ""
