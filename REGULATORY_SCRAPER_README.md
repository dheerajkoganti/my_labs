# Regulatory Data Scraper

A comprehensive Python script to browse, download, and parse regulatory websites (OCC, GDPR, PCI DSS, SOC 2, NIST, HIPAA, etc.) to extract PDF documents and HTML content for AI agent analysis and regulatory compliance research.

## Features

- **Multi-Site Support**: Pre-configured for 14+ major regulatory bodies and standards organizations
- **PDF Download & Extraction**: Automatically downloads PDFs and extracts text content
- **HTML Parsing**: Extracts structured data from web pages using BeautifulSoup
- **Intelligent Storage**: Organizes data into categorized directories (PDFs, text, JSON, HTML)
- **Logging & Error Handling**: Comprehensive logging with detailed error tracking
- **Respectful Scraping**: Built-in delays and proper User-Agent headers
- **Structured Output**: JSON exports for easy integration with AI/ML pipelines

## Supported Regulatory Sites

1. **OCC** - Office of the Comptroller of the Currency
2. **NIST** - National Institute of Standards and Technology (Cybersecurity Framework, SP 800 series)
3. **PCI DSS** - Payment Card Industry Data Security Standard
4. **SOC 2** - Service Organization Control 2 (AICPA)
5. **GDPR** - General Data Protection Regulation (EU)
6. **ISO 27001** - Information Security Management
7. **FFIEC** - Federal Financial Institutions Examination Council
8. **FedRAMP** - Federal Risk and Authorization Management Program
9. **FINRA** - Financial Industry Regulatory Authority
10. **SEC** - Securities and Exchange Commission
11. **HIPAA** - Health Insurance Portability and Accountability Act
12. **CISA** - Cybersecurity and Infrastructure Security Agency
13. **CIS** - Center for Internet Security Controls
14. **CCPA** - California Consumer Privacy Act

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
python3 -c "import requests, bs4, PyPDF2, pdfplumber; print('All dependencies installed successfully!')"
```

## Usage

### Basic Usage

Run the scraper with default settings:

```bash
python3 regulatory_scraper.py
```

This will:
- Scrape all configured regulatory sites
- Download PDFs found on the pages
- Extract text from PDFs
- Parse HTML content
- Save all data to the `regulatory_data/` directory

### Directory Structure

After running the scraper, your output will be organized as follows:

```
regulatory_data/
├── pdfs/                   # Downloaded PDF files
│   ├── OCC_guidance_2024.pdf
│   ├── NIST_SP_800-53.pdf
│   └── ...
├── html/                   # Raw HTML files
│   ├── occ_cybersecurity.html
│   └── ...
├── extracted_text/         # Extracted text from PDFs and HTML
│   ├── OCC_guidance_2024.txt
│   ├── nist_framework.txt
│   └── ...
├── json/                   # Structured JSON data
│   ├── occ_metadata.json
│   ├── nist_metadata.json
│   └── ...
├── scraping_summary.txt    # Summary report
└── regulatory_scraper.log  # Detailed log file
```

### Customizing Site Configuration

Edit `regulatory_sites_config.py` to:
- Add new regulatory sites
- Modify URLs for existing sites
- Adjust scraper settings

Example:

```python
REGULATORY_SITES.append({
    'name': 'CustomRegulator',
    'full_name': 'Custom Regulatory Body',
    'description': 'Custom regulatory guidance',
    'urls': [
        'https://example.com/regulations',
        'https://example.com/guidance',
    ]
})
```

### Advanced Usage

#### Scrape Specific Sites

Modify the `main()` function in `regulatory_scraper.py`:

```python
# Only scrape OCC and NIST
sites_to_scrape = ['OCC', 'NIST']
for site_config in REGULATORY_SITES:
    if site_config['name'] in sites_to_scrape:
        results = scraper.scrape_regulatory_site(site_config)
        all_results.append(results)
```

#### Adjust Scraping Delay

```python
# Increase delay between requests (more respectful, slower)
scraper = RegulatoryScraper(output_dir="regulatory_data", delay=2.0)
```

#### Custom Output Directory

```python
scraper = RegulatoryScraper(output_dir="my_custom_directory")
```

## Output Files

### 1. JSON Metadata Files

Each scraped page generates a JSON file with structured metadata:

```json
{
  "url": "https://example.com/guidance",
  "title": "Cybersecurity Guidance",
  "timestamp": "2026-01-11T10:30:00",
  "text_content": "Full extracted text...",
  "links": [...],
  "pdf_links": [...],
  "headings": [...],
  "metadata": {...}
}
```

### 2. Extracted Text Files

Plain text files containing all extracted content for easy AI/LLM processing.

### 3. Summary Report

`scraping_summary.txt` provides an overview:
- Total sites scraped
- Total pages processed
- Total PDFs downloaded
- Errors encountered
- Detailed breakdown by site

### 4. Log File

`regulatory_scraper.log` contains detailed execution logs for debugging and monitoring.

## API Usage

You can also use the scraper programmatically:

```python
from regulatory_scraper import RegulatoryScraper

# Initialize scraper
scraper = RegulatoryScraper(output_dir="data", delay=1.0)

# Download a specific PDF
pdf_path = scraper.download_pdf("https://example.com/document.pdf")

# Extract text from PDF
text = scraper.extract_text_from_pdf(pdf_path)

# Parse HTML page
data = scraper.parse_html("https://example.com/regulations")

# Access extracted data
print(f"Title: {data['title']}")
print(f"Found {len(data['pdf_links'])} PDF links")
```

## Integration with AI Agents

The extracted text files are ready for AI/LLM analysis:

```python
# Example: Load extracted text for AI processing
import json

# Load JSON metadata
with open('regulatory_data/json/occ_guidance.json') as f:
    metadata = json.load(f)

# Load extracted text
with open('regulatory_data/extracted_text/occ_guidance.txt') as f:
    content = f.read()

# Send to AI agent for analysis
# ai_response = your_ai_agent.analyze(content)
```

## Best Practices

1. **Respect Website Terms of Service**: Always review and comply with each site's ToS
2. **Use Appropriate Delays**: The default 1-second delay is respectful; increase if needed
3. **Check robots.txt**: Ensure you're not scraping disallowed pages
4. **Monitor Logs**: Review `regulatory_scraper.log` for errors or issues
5. **Update URLs**: Regulatory sites change; keep `regulatory_sites_config.py` updated
6. **Handle Rate Limits**: Some sites may have rate limits; adjust delays accordingly
7. **Store Responsibly**: Ensure proper security for downloaded regulatory documents

## Troubleshooting

### Common Issues

**Import Errors**:
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Connection Timeout**:
- Increase timeout in `regulatory_sites_config.py`
- Check your internet connection
- Some sites may be temporarily unavailable

**PDF Extraction Fails**:
- Some PDFs are image-based (OCR required)
- Encrypted PDFs may not extract properly
- Try alternative: `pdfplumber` vs `PyPDF2`

**403 Forbidden Errors**:
- Some sites block automated access
- May need to add authentication
- Check if site requires registration

## Limitations

- **Authentication**: Sites requiring login are not automatically handled
- **JavaScript-Heavy Sites**: May need Selenium/Playwright for dynamic content
- **CAPTCHAs**: Cannot bypass CAPTCHA protection
- **Rate Limits**: Aggressive scraping may trigger blocks
- **Image PDFs**: Text extraction requires OCR (not included)

## Future Enhancements

Potential improvements:
- [ ] OCR support for image-based PDFs
- [ ] Selenium integration for JavaScript-rendered content
- [ ] Database storage (SQLite/PostgreSQL)
- [ ] Incremental updates (only scrape new content)
- [ ] Multi-threading for faster scraping
- [ ] Email notifications on completion
- [ ] Docker containerization
- [ ] Web dashboard for monitoring

## Legal Disclaimer

This tool is for legitimate compliance research and educational purposes only. Users are responsible for:
- Complying with all applicable laws and regulations
- Respecting website Terms of Service
- Ensuring proper authorization before scraping
- Securing downloaded sensitive regulatory documents

## License

This script is provided as-is for regulatory compliance research purposes.

## Support

For issues or questions:
1. Check the log file: `regulatory_scraper.log`
2. Review error messages in `scraping_summary.txt`
3. Ensure all dependencies are installed
4. Verify URLs in `regulatory_sites_config.py` are current

## Author

Generated: 2026-01-11
Purpose: Regulatory compliance data collection and analysis

---

**Happy Scraping! 🔍📄**
