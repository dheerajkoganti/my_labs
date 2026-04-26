"""Base scraper with rate limiting and caching."""
from __future__ import annotations
import hashlib
import json
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from config import HTTP_HEADERS, REQUEST_DELAY, MAX_PDF_SIZE_MB, CACHE_DIR
from models.regulatory_doc import PDFLink


class BaseScraper(ABC):
    """Base class for all regulatory site scrapers."""

    agency: str = ""
    base_url: str = ""

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update(HTTP_HEADERS)
        self._last_request: float = 0.0

    # ------------------------------------------------------------------
    # Rate-limited HTTP helpers
    # ------------------------------------------------------------------

    def _wait(self) -> None:
        elapsed = time.time() - self._last_request
        if elapsed < REQUEST_DELAY:
            time.sleep(REQUEST_DELAY - elapsed)

    def get(self, url: str, **kwargs) -> Optional[requests.Response]:
        self._wait()
        try:
            resp = self.session.get(url, timeout=30, **kwargs)
            self._last_request = time.time()
            resp.raise_for_status()
            return resp
        except requests.RequestException as exc:
            print(f"  [WARN] GET {url} failed: {exc}")
            return None

    def get_soup(self, url: str) -> Optional[BeautifulSoup]:
        resp = self.get(url)
        if resp is None:
            return None
        return BeautifulSoup(resp.text, "lxml")

    # ------------------------------------------------------------------
    # PDF downloading with size guard and cache
    # ------------------------------------------------------------------

    def download_pdf(self, url: str, dest_dir: Path) -> Optional[Path]:
        """Download a PDF file; skip if already cached or too large."""
        url_hash = hashlib.sha256(url.encode()).hexdigest()[:16]
        filename = self._pdf_filename(url)
        dest = dest_dir / filename

        if dest.exists():
            return dest

        # Check content-length before full download
        self._wait()
        try:
            head = self.session.head(url, timeout=15, allow_redirects=True)
            size_mb = int(head.headers.get("content-length", 0)) / (1024 ** 2)
            if size_mb > MAX_PDF_SIZE_MB:
                print(f"  [SKIP] {url} — {size_mb:.1f} MB exceeds limit")
                return None
        except requests.RequestException:
            pass

        resp = self.get(url, stream=True)
        if resp is None:
            return None

        ct = resp.headers.get("content-type", "")
        if "pdf" not in ct.lower() and not url.lower().endswith(".pdf"):
            return None

        dest.parent.mkdir(parents=True, exist_ok=True)
        downloaded = 0
        with open(dest, "wb") as fh:
            for chunk in resp.iter_content(chunk_size=65536):
                downloaded += len(chunk)
                if downloaded > MAX_PDF_SIZE_MB * 1024 * 1024:
                    print(f"  [SKIP] {url} — exceeded size limit mid-download")
                    dest.unlink(missing_ok=True)
                    return None
                fh.write(chunk)

        return dest

    @staticmethod
    def _pdf_filename(url: str) -> str:
        parsed = urlparse(url)
        name = Path(parsed.path).name or "document.pdf"
        if not name.endswith(".pdf"):
            name += ".pdf"
        # Prefix with url hash to avoid collisions
        prefix = hashlib.sha256(url.encode()).hexdigest()[:8]
        return f"{prefix}_{name}"

    def absolute_url(self, href: str) -> str:
        if href.startswith("http"):
            return href
        return urljoin(self.base_url, href)

    # ------------------------------------------------------------------
    # Abstract interface
    # ------------------------------------------------------------------

    @abstractmethod
    def discover_pdf_links(self, max_docs: int = 20) -> list[PDFLink]:
        """Return a list of PDFLink objects found on the agency's site."""
        ...
