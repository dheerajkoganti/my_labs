#!/usr/bin/env python3
"""
Example Usage of Regulatory Scraper
====================================
This script demonstrates various ways to use the regulatory scraper.
"""

from regulatory_scraper import RegulatoryScraper
from regulatory_sites_config import REGULATORY_SITES, get_site_config
import json


def example_1_basic_usage():
    """Example 1: Basic scraper usage - scrape a single page."""
    print("=" * 80)
    print("EXAMPLE 1: Basic Usage - Scrape a Single Page")
    print("=" * 80)

    scraper = RegulatoryScraper(output_dir="example_output", delay=1.0)

    # Parse a single HTML page
    url = "https://www.cisa.gov/topics/cybersecurity-best-practices"
    print(f"\nScraping: {url}")

    parsed_data = scraper.parse_html(url)

    if parsed_data:
        print(f"\n✓ Successfully scraped!")
        print(f"  Title: {parsed_data['title']}")
        print(f"  Found {len(parsed_data['pdf_links'])} PDF links")
        print(f"  Found {len(parsed_data['links'])} regular links")
        print(f"  Text length: {len(parsed_data['text_content'])} characters")
    else:
        print("\n✗ Failed to scrape page")


def example_2_download_pdf():
    """Example 2: Download a specific PDF and extract text."""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Download and Extract PDF")
    print("=" * 80)

    scraper = RegulatoryScraper(output_dir="example_output", delay=1.0)

    # Example PDF URL (update with a real PDF URL you want to download)
    pdf_url = "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf"
    print(f"\nDownloading PDF: {pdf_url}")

    pdf_path = scraper.download_pdf(pdf_url, filename="NIST_SP_800-53.pdf")

    if pdf_path:
        print(f"✓ PDF downloaded to: {pdf_path}")

        # Extract text from the PDF
        print("\nExtracting text from PDF...")
        text = scraper.extract_text_from_pdf(pdf_path)

        if text:
            print(f"✓ Text extracted: {len(text)} characters")
            print(f"\nFirst 500 characters:\n{text[:500]}...")
        else:
            print("✗ Failed to extract text")
    else:
        print("✗ Failed to download PDF")


def example_3_scrape_specific_sites():
    """Example 3: Scrape specific regulatory sites."""
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Scrape Specific Regulatory Sites")
    print("=" * 80)

    scraper = RegulatoryScraper(output_dir="example_output", delay=1.0)

    # List of sites to scrape
    sites_to_scrape = ['CISA', 'NIST']  # Just scrape these two for the example

    all_results = []

    for site_name in sites_to_scrape:
        site_config = get_site_config(site_name)

        if site_config:
            print(f"\n{'=' * 60}")
            print(f"Scraping: {site_config['full_name']}")
            print(f"{'=' * 60}")

            # For the example, only scrape the first URL from each site
            limited_config = site_config.copy()
            limited_config['urls'] = site_config['urls'][:1]  # Only first URL

            results = scraper.scrape_regulatory_site(limited_config)
            all_results.append(results)

            print(f"\n✓ Completed: {site_name}")
            print(f"  Pages scraped: {results['pages_scraped']}")
            print(f"  PDFs downloaded: {results['pdfs_downloaded']}")

            if results['errors']:
                print(f"  Errors: {len(results['errors'])}")

    # Generate summary
    report_path = scraper.generate_summary_report(all_results)
    print(f"\n✓ Summary report saved to: {report_path}")


def example_4_custom_site():
    """Example 4: Scrape a custom site not in configuration."""
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Scrape Custom Site")
    print("=" * 80)

    scraper = RegulatoryScraper(output_dir="example_output", delay=1.0)

    # Define a custom site configuration
    custom_site = {
        'name': 'CustomSite',
        'full_name': 'My Custom Regulatory Site',
        'description': 'Custom site for demonstration',
        'urls': [
            'https://example.com/regulations',  # Replace with actual URL
        ]
    }

    print(f"\nScraping custom site: {custom_site['full_name']}")
    results = scraper.scrape_regulatory_site(custom_site)

    print(f"\n✓ Scraping completed!")
    print(f"  Status: {results['status']}")
    print(f"  Pages scraped: {results['pages_scraped']}")
    print(f"  PDFs downloaded: {results['pdfs_downloaded']}")


def example_5_analyze_scraped_data():
    """Example 5: Analyze scraped data for AI processing."""
    print("\n" + "=" * 80)
    print("EXAMPLE 5: Analyze Scraped Data")
    print("=" * 80)

    import os
    from pathlib import Path

    output_dir = Path("example_output")

    # Check what data we have
    json_dir = output_dir / "json"
    text_dir = output_dir / "extracted_text"

    if json_dir.exists():
        json_files = list(json_dir.glob("*.json"))
        print(f"\nFound {len(json_files)} JSON metadata files:")

        for json_file in json_files[:5]:  # Show first 5
            with open(json_file) as f:
                data = json.load(f)
                print(f"\n  File: {json_file.name}")
                print(f"    URL: {data.get('url', 'N/A')}")
                print(f"    Title: {data.get('title', 'N/A')}")
                print(f"    PDF Links: {len(data.get('pdf_links', []))}")

    if text_dir.exists():
        text_files = list(text_dir.glob("*.txt"))
        print(f"\n\nFound {len(text_files)} extracted text files")
        print("These files are ready for AI/LLM processing!")

        if text_files:
            # Show sample of first file
            sample_file = text_files[0]
            with open(sample_file) as f:
                content = f.read()
                print(f"\n  Sample from {sample_file.name}:")
                print(f"  {content[:300]}...")


def list_all_configured_sites():
    """List all configured regulatory sites."""
    print("\n" + "=" * 80)
    print("ALL CONFIGURED REGULATORY SITES")
    print("=" * 80)

    for i, site in enumerate(REGULATORY_SITES, 1):
        print(f"\n{i}. {site['full_name']} ({site['name']})")
        print(f"   Description: {site['description']}")
        print(f"   URLs configured: {len(site['urls'])}")


def main():
    """Main function to run examples."""
    print("\n" + "=" * 80)
    print("REGULATORY SCRAPER - USAGE EXAMPLES")
    print("=" * 80)

    # Show all configured sites
    list_all_configured_sites()

    print("\n\n" + "=" * 80)
    print("INTERACTIVE EXAMPLES")
    print("=" * 80)
    print("\nChoose an example to run:")
    print("1. Basic Usage - Scrape a single page")
    print("2. Download and extract PDF")
    print("3. Scrape specific regulatory sites (CISA, NIST)")
    print("4. Scrape custom site")
    print("5. Analyze scraped data")
    print("6. Run all examples")
    print("0. Exit")

    choice = input("\nEnter your choice (0-6): ").strip()

    if choice == "1":
        example_1_basic_usage()
    elif choice == "2":
        example_2_download_pdf()
    elif choice == "3":
        example_3_scrape_specific_sites()
    elif choice == "4":
        example_4_custom_site()
    elif choice == "5":
        example_5_analyze_scraped_data()
    elif choice == "6":
        print("\nRunning all examples...\n")
        example_1_basic_usage()
        # example_2_download_pdf()  # Commented to avoid large download
        example_3_scrape_specific_sites()
        # example_4_custom_site()  # Requires valid URL
        example_5_analyze_scraped_data()
    elif choice == "0":
        print("\nExiting...")
        return
    else:
        print("\nInvalid choice!")

    print("\n" + "=" * 80)
    print("Example completed!")
    print("=" * 80)
    print("\nCheck the 'example_output/' directory for results.")
    print("See 'regulatory_scraper.log' for detailed logs.")


if __name__ == "__main__":
    main()
