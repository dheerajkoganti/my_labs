import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
RAW_PDF_DIR = DATA_DIR / "raw_pdfs"
JSON_DIR = DATA_DIR / "processed_json"
CACHE_DIR = DATA_DIR / "cache"

for d in [RAW_PDF_DIR, JSON_DIR, CACHE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-opus-4-7"

# Rate limiting: seconds between requests per domain
REQUEST_DELAY = 2.0
MAX_PDF_SIZE_MB = 50
MAX_PAGES_PER_PDF = 200

REGULATORY_SOURCES = {
    "OCC": {
        "name": "Office of the Comptroller of the Currency",
        "base_url": "https://www.occ.gov",
        "bulletins_url": "https://www.occ.gov/news-issuances/bulletins/index-bulletins.html",
        "guidance_url": "https://www.occ.gov/news-issuances/news-releases/index-news-releases.html",
        "description": "Federal banking regulator for national banks and federal savings associations",
    },
    "OFAC": {
        "name": "Office of Foreign Assets Control",
        "base_url": "https://ofac.treasury.gov",
        "guidance_url": "https://ofac.treasury.gov/media/901",
        "faqs_url": "https://ofac.treasury.gov/faqs",
        "description": "Administers economic and trade sanctions",
    },
    "FED": {
        "name": "Federal Reserve Board",
        "base_url": "https://www.federalreserve.gov",
        "guidance_url": "https://www.federalreserve.gov/supervisionreg/srletters/srletters.htm",
        "description": "Central bank and supervisor of bank holding companies",
    },
    "FDIC": {
        "name": "Federal Deposit Insurance Corporation",
        "base_url": "https://www.fdic.gov",
        "guidance_url": "https://www.fdic.gov/regulations/applications/financial-institution-letters.html",
        "description": "Insures deposits and examines state-chartered banks",
    },
    "SEC": {
        "name": "Securities and Exchange Commission",
        "base_url": "https://www.sec.gov",
        "guidance_url": "https://www.sec.gov/rules/final.shtml",
        "releases_url": "https://www.sec.gov/litigation/releases.shtml",
        "description": "Regulates securities markets and protects investors",
    },
    "CFPB": {
        "name": "Consumer Financial Protection Bureau",
        "base_url": "https://www.consumerfinance.gov",
        "guidance_url": "https://www.consumerfinance.gov/compliance/supervisory-guidance/",
        "description": "Regulates consumer financial products and services",
    },
    "FINCEN": {
        "name": "Financial Crimes Enforcement Network",
        "base_url": "https://www.fincen.gov",
        "guidance_url": "https://www.fincen.gov/resources/advisories",
        "description": "Safeguards the financial system from illicit use and BSA compliance",
    },
    "CFTC": {
        "name": "Commodity Futures Trading Commission",
        "base_url": "https://www.cftc.gov",
        "guidance_url": "https://www.cftc.gov/LawRegulation/CFTCRules/index.htm",
        "description": "Regulates commodity futures and options markets",
    },
}

# HTTP headers to mimic a browser (be respectful to gov sites)
HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; RegulatoryDocParser/1.0; "
        "+https://github.com/research/regulatory-parser)"
    ),
    "Accept": "text/html,application/xhtml+xml,application/pdf",
}
