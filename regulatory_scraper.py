#!/usr/bin/env python3
"""
Regulatory Data Scraper
========================
A comprehensive script to browse, download, and parse regulatory sites
(OCC, GDPR, PCI DSS, SOC 2, etc.) to extract PDF documents and HTML content
for AI agent analysis.

Author: Generated for regulatory compliance data collection
Date: 2026-01-11
"""

import os
import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
import time

import requests
from bs4 import BeautifulSoup
import PyPDF2
import pdfplumber


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('regulatory_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class RegulatoryScraper:
    """Main scraper class for regulatory websites."""

    def __init__(self, output_dir: str = "regulatory_data", delay: float = 1.0):
        """
        Initialize the regulatory scraper.

        Args:
            output_dir: Directory to save downloaded files and extracted data
            delay: Delay between requests in seconds (to be respectful)
        """
        self.output_dir = Path(output_dir)
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

        # Create directory structure
        self.pdf_dir = self.output_dir / "pdfs"
        self.html_dir = self.output_dir / "html"
        self.text_dir = self.output_dir / "extracted_text"
        self.json_dir = self.output_dir / "json"

        for directory in [self.pdf_dir, self.html_dir, self.text_dir, self.json_dir]:
            directory.mkdir(parents=True, exist_ok=True)

        logger.info(f"Initialized scraper with output directory: {self.output_dir}")

    def download_pdf(self, url: str, filename: Optional[str] = None) -> Optional[Path]:
        """
        Download a PDF file from a URL.

        Args:
            url: URL of the PDF file
            filename: Optional custom filename

        Returns:
            Path to the downloaded PDF file, or None if download failed
        """
        try:
            logger.info(f"Downloading PDF: {url}")
            time.sleep(self.delay)

            response = self.session.get(url, timeout=30, stream=True)
            response.raise_for_status()

            # Generate filename if not provided
            if not filename:
                filename = os.path.basename(urlparse(url).path)
                if not filename.endswith('.pdf'):
                    filename = f"{filename}.pdf"

            # Sanitize filename
            filename = re.sub(r'[^\w\-_\.]', '_', filename)
            filepath = self.pdf_dir / filename

            # Download the file
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            logger.info(f"Successfully downloaded: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error downloading PDF from {url}: {e}")
            return None

    def extract_text_from_pdf(self, pdf_path: Path) -> Optional[str]:
        """
        Extract text content from a PDF file.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            Extracted text content, or None if extraction failed
        """
        try:
            logger.info(f"Extracting text from PDF: {pdf_path}")
            text_content = []

            # Try using pdfplumber first (better for complex PDFs)
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    for page_num, page in enumerate(pdf.pages, 1):
                        text = page.extract_text()
                        if text:
                            text_content.append(f"\n--- Page {page_num} ---\n{text}")
            except Exception as e:
                logger.warning(f"pdfplumber failed, trying PyPDF2: {e}")

                # Fallback to PyPDF2
                with open(pdf_path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    for page_num, page in enumerate(pdf_reader.pages, 1):
                        text = page.extract_text()
                        if text:
                            text_content.append(f"\n--- Page {page_num} ---\n{text}")

            extracted_text = "\n".join(text_content)

            # Save extracted text
            text_filename = pdf_path.stem + ".txt"
            text_filepath = self.text_dir / text_filename
            with open(text_filepath, 'w', encoding='utf-8') as f:
                f.write(extracted_text)

            logger.info(f"Extracted text saved to: {text_filepath}")
            return extracted_text

        except Exception as e:
            logger.error(f"Error extracting text from PDF {pdf_path}: {e}")
            return None

    def parse_html(self, url: str, save_html: bool = True) -> Optional[Dict]:
        """
        Parse HTML content from a URL using BeautifulSoup.

        Args:
            url: URL to parse
            save_html: Whether to save the raw HTML

        Returns:
            Dictionary containing parsed data, or None if parsing failed
        """
        try:
            logger.info(f"Parsing HTML from: {url}")
            time.sleep(self.delay)

            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'lxml')

            # Save raw HTML if requested
            if save_html:
                filename = re.sub(r'[^\w\-_\.]', '_', urlparse(url).path.strip('/'))
                if not filename:
                    filename = 'index'
                html_filepath = self.html_dir / f"{filename}.html"
                with open(html_filepath, 'w', encoding='utf-8') as f:
                    f.write(soup.prettify())

            # Extract structured data
            parsed_data = {
                'url': url,
                'title': soup.title.string if soup.title else '',
                'timestamp': datetime.now().isoformat(),
                'text_content': '',
                'links': [],
                'pdf_links': [],
                'headings': [],
                'metadata': {}
            }

            # Extract meta tags
            for meta in soup.find_all('meta'):
                name = meta.get('name', meta.get('property', ''))
                content = meta.get('content', '')
                if name and content:
                    parsed_data['metadata'][name] = content

            # Extract headings
            for heading in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
                parsed_data['headings'].append({
                    'level': heading.name,
                    'text': heading.get_text(strip=True)
                })

            # Extract main text content
            # Remove script and style elements
            for script in soup(['script', 'style', 'nav', 'footer', 'header']):
                script.decompose()

            text_content = soup.get_text(separator='\n', strip=True)
            parsed_data['text_content'] = text_content

            # Extract all links
            for link in soup.find_all('a', href=True):
                href = urljoin(url, link['href'])
                link_text = link.get_text(strip=True)

                if href.lower().endswith('.pdf'):
                    parsed_data['pdf_links'].append({
                        'url': href,
                        'text': link_text
                    })
                else:
                    parsed_data['links'].append({
                        'url': href,
                        'text': link_text
                    })

            # Save parsed data as JSON
            json_filename = re.sub(r'[^\w\-_\.]', '_', urlparse(url).path.strip('/'))
            if not json_filename:
                json_filename = 'index'
            json_filepath = self.json_dir / f"{json_filename}.json"

            with open(json_filepath, 'w', encoding='utf-8') as f:
                json.dump(parsed_data, f, indent=2, ensure_ascii=False)

            logger.info(f"Parsed data saved to: {json_filepath}")

            # Also save text content separately
            text_filepath = self.text_dir / f"{json_filename}.txt"
            with open(text_filepath, 'w', encoding='utf-8') as f:
                f.write(f"URL: {url}\n")
                f.write(f"Title: {parsed_data['title']}\n")
                f.write(f"Timestamp: {parsed_data['timestamp']}\n")
                f.write(f"\n{'='*80}\n\n")
                f.write(text_content)

            return parsed_data

        except Exception as e:
            logger.error(f"Error parsing HTML from {url}: {e}")
            return None

    def scrape_regulatory_site(self, config: Dict) -> Dict:
        """
        Scrape a regulatory site based on configuration.

        Args:
            config: Configuration dictionary with site details

        Returns:
            Dictionary with scraping results
        """
        site_name = config.get('name', 'Unknown')
        logger.info(f"Starting to scrape: {site_name}")

        results = {
            'site_name': site_name,
            'start_time': datetime.now().isoformat(),
            'pages_scraped': 0,
            'pdfs_downloaded': 0,
            'errors': [],
            'urls_processed': []
        }

        try:
            # Parse main pages
            for page_url in config.get('urls', []):
                parsed_data = self.parse_html(page_url)
                if parsed_data:
                    results['pages_scraped'] += 1
                    results['urls_processed'].append(page_url)

                    # Download PDFs found on the page
                    for pdf_link in parsed_data.get('pdf_links', []):
                        pdf_url = pdf_link['url']
                        pdf_filename = f"{site_name}_{os.path.basename(urlparse(pdf_url).path)}"
                        pdf_path = self.download_pdf(pdf_url, pdf_filename)

                        if pdf_path:
                            results['pdfs_downloaded'] += 1
                            # Extract text from PDF
                            self.extract_text_from_pdf(pdf_path)
                else:
                    results['errors'].append(f"Failed to parse: {page_url}")

            results['end_time'] = datetime.now().isoformat()
            results['status'] = 'completed'

        except Exception as e:
            results['status'] = 'failed'
            results['errors'].append(str(e))
            logger.error(f"Error scraping {site_name}: {e}")

        return results

    def generate_summary_report(self, all_results: List[Dict]) -> str:
        """
        Generate a summary report of all scraping activities.

        Args:
            all_results: List of results from all scraped sites

        Returns:
            Path to the summary report
        """
        report_path = self.output_dir / "scraping_summary.txt"

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("REGULATORY DATA SCRAPING SUMMARY REPORT\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            total_pages = sum(r.get('pages_scraped', 0) for r in all_results)
            total_pdfs = sum(r.get('pdfs_downloaded', 0) for r in all_results)
            total_errors = sum(len(r.get('errors', [])) for r in all_results)

            f.write(f"Total Sites Scraped: {len(all_results)}\n")
            f.write(f"Total Pages Processed: {total_pages}\n")
            f.write(f"Total PDFs Downloaded: {total_pdfs}\n")
            f.write(f"Total Errors: {total_errors}\n\n")

            f.write("=" * 80 + "\n")
            f.write("DETAILS BY SITE\n")
            f.write("=" * 80 + "\n\n")

            for result in all_results:
                f.write(f"Site: {result.get('site_name', 'Unknown')}\n")
                f.write(f"Status: {result.get('status', 'Unknown')}\n")
                f.write(f"Pages Scraped: {result.get('pages_scraped', 0)}\n")
                f.write(f"PDFs Downloaded: {result.get('pdfs_downloaded', 0)}\n")
                f.write(f"Start Time: {result.get('start_time', 'N/A')}\n")
                f.write(f"End Time: {result.get('end_time', 'N/A')}\n")

                if result.get('errors'):
                    f.write(f"Errors:\n")
                    for error in result['errors']:
                        f.write(f"  - {error}\n")

                f.write("\n" + "-" * 80 + "\n\n")

        logger.info(f"Summary report saved to: {report_path}")
        return str(report_path)


def main():
    """Main execution function."""
    # Initialize scraper
    scraper = RegulatoryScraper(output_dir="regulatory_data", delay=1.0)

    # Load configuration (you can also load this from a JSON file)
    from regulatory_sites_config import REGULATORY_SITES

    logger.info("Starting regulatory data scraping...")
    all_results = []

    # Scrape each configured site
    for site_config in REGULATORY_SITES:
        results = scraper.scrape_regulatory_site(site_config)
        all_results.append(results)

        # Save individual site results
        results_file = scraper.json_dir / f"{site_config['name']}_results.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)

        logger.info(f"Completed scraping: {site_config['name']}")

    # Generate summary report
    report_path = scraper.generate_summary_report(all_results)
    logger.info(f"Scraping completed! Summary report: {report_path}")

    print("\n" + "=" * 80)
    print("SCRAPING COMPLETED!")
    print("=" * 80)
    print(f"\nOutput directory: {scraper.output_dir}")
    print(f"PDFs downloaded: {scraper.pdf_dir}")
    print(f"Extracted text: {scraper.text_dir}")
    print(f"JSON data: {scraper.json_dir}")
    print(f"Summary report: {report_path}")
    print("\nCheck the log file 'regulatory_scraper.log' for detailed information.")


if __name__ == "__main__":
    main()
