#!/usr/bin/env python3
"""
Demo: parse a single publicly available regulatory PDF without scraping.

Fetches one well-known OCC bulletin PDF, extracts its text, and runs it
through Claude claude-opus-4-7 to produce structured JSON — so you can test
the extraction pipeline without crawling live regulatory sites.

Usage:
    python demo.py
"""
from __future__ import annotations
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config import ANTHROPIC_API_KEY, RAW_PDF_DIR, JSON_DIR
from models.regulatory_doc import PDFLink
from parsers.pdf_parser import extract_text_from_pdf, get_pdf_metadata
from parsers.ai_extractor import RegulatoryExtractor
from storage.json_store import JSONStore

# ------------------------------------------------------------------
# A known publicly accessible regulatory PDF for demo purposes.
# OCC Bulletin 2023-34 — Model Risk Management
# ------------------------------------------------------------------
DEMO_PDF_URL = (
    "https://www.occ.gov/news-issuances/bulletins/2023/bulletin-2023-34a.pdf"
)

def main() -> None:
    if not ANTHROPIC_API_KEY:
        print("ERROR: Set ANTHROPIC_API_KEY in your environment or .env file.")
        sys.exit(1)

    from scrapers.base_scraper import BaseScraper
    import requests

    # ---- download ----
    print(f"Downloading demo PDF:\n  {DEMO_PDF_URL}\n")
    demo_dir = RAW_PDF_DIR / "DEMO"
    demo_dir.mkdir(parents=True, exist_ok=True)

    downloader = object.__new__(BaseScraper)
    downloader.session = requests.Session()
    from config import HTTP_HEADERS
    downloader.session.headers.update(HTTP_HEADERS)
    downloader._last_request = 0.0
    downloader.base_url = DEMO_PDF_URL

    pdf_path = downloader.download_pdf(DEMO_PDF_URL, demo_dir)
    if pdf_path is None:
        print("Could not download PDF (check network / URL). Exiting.")
        sys.exit(1)

    # ---- extract text ----
    print(f"Extracting text from {pdf_path.name} …")
    text = extract_text_from_pdf(pdf_path)
    if not text:
        print("No text extracted. Exiting.")
        sys.exit(1)

    meta = get_pdf_metadata(pdf_path)
    print(f"Pages: {meta['page_count']} | Characters: {len(text):,}\n")

    # ---- call Claude ----
    print("Calling Claude claude-opus-4-7 for structured extraction …\n")
    extractor = RegulatoryExtractor()
    link = PDFLink(
        url=DEMO_PDF_URL,
        title="OCC Bulletin 2023-34 — Model Risk Management",
        document_number="OCC 2023-34",
        source_page="https://www.occ.gov",
        agency="OCC",
    )
    agency_info = {
        "name": "Office of the Comptroller of the Currency",
        "description": "Federal banking regulator for national banks",
    }
    doc = extractor.extract(text, link, agency_info, pdf_path)

    # ---- print result ----
    print("=" * 60)
    print("EXTRACTED REGULATORY DOCUMENT")
    print("=" * 60)
    print(doc.to_json())

    # ---- save ----
    store = JSONStore(JSON_DIR)
    saved = store.save(doc)
    print(f"\nSaved to: {saved}")
    print("\nIndex stats:")
    print(json.dumps(store.stats(), indent=2))


if __name__ == "__main__":
    main()
