#!/usr/bin/env python3
"""
Regulatory Document Parser — Agentic Solution
==============================================
Discovers, downloads, parses, and structures regulatory PDF documents from
major US financial regulatory agencies (OCC, OFAC, FED, FDIC, SEC, CFPB,
FinCEN, CFTC) using Claude claude-opus-4-7 for structured data extraction.

Usage
-----
    python main.py                        # process all agencies, 10 docs each
    python main.py --agencies OCC OFAC    # specific agencies
    python main.py --max-docs 5           # limit per agency
    python main.py --search "AML"         # search the index
    python main.py --stats                # show index statistics
"""
from __future__ import annotations
import argparse
import sys
import time
from pathlib import Path

# Ensure project root is on sys.path when run directly
sys.path.insert(0, str(Path(__file__).parent))

from config import (
    ANTHROPIC_API_KEY,
    REGULATORY_SOURCES,
    RAW_PDF_DIR,
    JSON_DIR,
)
from models.regulatory_doc import PDFLink
from parsers.pdf_parser import extract_text_from_pdf, get_pdf_metadata
from parsers.ai_extractor import RegulatoryExtractor
from storage.json_store import JSONStore
from scrapers.occ_scraper import OCCScraper
from scrapers.ofac_scraper import OFACScraper
from scrapers.fed_scraper import FedScraper
from scrapers.fdic_scraper import FDICScraper
from scrapers.sec_scraper import SECScraper
from scrapers.cfpb_scraper import CFPBScraper
from scrapers.fincen_scraper import FinCENScraper
from scrapers.cftc_scraper import CFTCScraper

SCRAPER_REGISTRY = {
    "OCC":    OCCScraper,
    "OFAC":   OFACScraper,
    "FED":    FedScraper,
    "FDIC":   FDICScraper,
    "SEC":    SECScraper,
    "CFPB":   CFPBScraper,
    "FINCEN": FinCENScraper,
    "CFTC":   CFTCScraper,
}


# ---------------------------------------------------------------------------
# Core pipeline
# ---------------------------------------------------------------------------

def process_pdf_link(
    link: PDFLink,
    store: JSONStore,
    extractor: RegulatoryExtractor,
    force: bool = False,
) -> bool:
    """
    Full pipeline for one PDF link:
      1. Skip if already in store (unless --force)
      2. Download PDF
      3. Extract text
      4. Call Claude to structure the data
      5. Persist JSON

    Returns True on success, False on skip or failure.
    """
    agency_info = REGULATORY_SOURCES.get(link.agency, {})

    # --- deduplication ---
    if not force and store.already_processed(link.url):
        print(f"  [SKIP] Already processed: {link.url[:80]}")
        return False

    print(f"\n  Downloading: {link.url[:90]}")
    agency_pdf_dir = RAW_PDF_DIR / link.agency
    agency_pdf_dir.mkdir(parents=True, exist_ok=True)

    from scrapers.base_scraper import BaseScraper
    downloader = BaseScraper.__new__(BaseScraper)
    downloader.session = __import__("requests").Session()
    downloader.session.headers.update(
        __import__("config").HTTP_HEADERS
    )
    downloader._last_request = 0.0
    downloader.base_url = link.url
    pdf_path = downloader.download_pdf(link.url, agency_pdf_dir)

    if pdf_path is None:
        print(f"  [FAIL] Could not download PDF")
        return False

    print(f"  Extracting text from {pdf_path.name} …")
    pdf_text = extract_text_from_pdf(pdf_path)
    if not pdf_text:
        print(f"  [FAIL] No text extracted from PDF")
        return False

    meta = get_pdf_metadata(pdf_path)
    print(f"  Pages: {meta['page_count']} | chars: {len(pdf_text):,}")

    print(f"  Calling Claude for structured extraction …")
    t0 = time.time()
    doc = extractor.extract(pdf_text, link, agency_info, pdf_path)
    elapsed = time.time() - t0
    print(f"  Extraction done in {elapsed:.1f}s — confidence: {doc.extraction_confidence}")
    print(f"  Title: {doc.title[:70]}")

    saved_path = store.save(doc)
    print(f"  Saved: {saved_path}")
    return True


def run_pipeline(
    agencies: list[str],
    max_docs: int,
    force: bool,
) -> None:
    if not ANTHROPIC_API_KEY:
        print("ERROR: ANTHROPIC_API_KEY not set. Add it to your environment or .env file.")
        sys.exit(1)

    store = JSONStore(JSON_DIR)
    extractor = RegulatoryExtractor()

    total_processed = 0
    total_skipped = 0
    total_failed = 0

    for agency in agencies:
        if agency not in SCRAPER_REGISTRY:
            print(f"[WARN] Unknown agency '{agency}' — skipping")
            continue

        print(f"\n{'='*60}")
        print(f"  Agency: {agency} — {REGULATORY_SOURCES.get(agency, {}).get('name', '')}")
        print(f"{'='*60}")

        scraper = SCRAPER_REGISTRY[agency]()
        print(f"  Discovering PDF links (max {max_docs}) …")
        links = scraper.discover_pdf_links(max_docs=max_docs)
        print(f"  Found {len(links)} link(s)")

        for i, link in enumerate(links, 1):
            print(f"\n  [{i}/{len(links)}] {link.document_number or link.title[:50]}")
            success = process_pdf_link(link, store, extractor, force)
            if success:
                total_processed += 1
            elif store.already_processed(link.url):
                total_skipped += 1
            else:
                total_failed += 1

    print(f"\n{'='*60}")
    print(f"  Run complete")
    print(f"  Processed : {total_processed}")
    print(f"  Skipped   : {total_skipped}")
    print(f"  Failed    : {total_failed}")
    stats = store.stats()
    print(f"  Index size: {stats['total_documents']} documents total")
    print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cli() -> None:
    parser = argparse.ArgumentParser(
        description="Parse US financial regulatory PDFs into structured JSON",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--agencies",
        nargs="*",
        default=list(SCRAPER_REGISTRY.keys()),
        choices=list(SCRAPER_REGISTRY.keys()),
        metavar="AGENCY",
        help="Agencies to process (default: all). Choices: %(choices)s",
    )
    parser.add_argument(
        "--max-docs",
        type=int,
        default=10,
        help="Maximum documents to process per agency (default: 10)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-process documents even if already in the store",
    )
    parser.add_argument(
        "--search",
        metavar="QUERY",
        help="Search the index by topic keyword and exit",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Print index statistics and exit",
    )
    parser.add_argument(
        "--list-agencies",
        action="store_true",
        help="List available agencies and exit",
    )

    args = parser.parse_args()

    if args.list_agencies:
        print("\nAvailable agencies:\n")
        for key, info in REGULATORY_SOURCES.items():
            print(f"  {key:8s} — {info['name']}")
            print(f"           {info['description']}")
        print()
        return

    store = JSONStore(JSON_DIR)

    if args.stats:
        import json as _json
        stats = store.stats()
        print(_json.dumps(stats, indent=2))
        return

    if args.search:
        results = store.search(topic=args.search)
        if not results:
            results = store.search(risk_category=args.search)
        print(f"\n{len(results)} result(s) for '{args.search}':\n")
        for r in results[:20]:
            print(f"  [{r['source_agency']}] {r['document_number'] or r['title'][:60]}")
            print(f"       {r.get('publication_date', '')} | {r.get('file_path', '')}")
        return

    run_pipeline(
        agencies=args.agencies,
        max_docs=args.max_docs,
        force=args.force,
    )


if __name__ == "__main__":
    cli()
