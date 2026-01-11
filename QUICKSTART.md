# Quick Start Guide - Regulatory Scraper

Get started with the Regulatory Data Scraper in 3 simple steps!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `requests` - HTTP library for downloading content
- `beautifulsoup4` - HTML parsing
- `lxml` - Fast HTML/XML parser
- `PyPDF2` - PDF text extraction
- `pdfplumber` - Advanced PDF processing

## Step 2: Run the Scraper

### Option A: Run All Sites (Full Scrape)

```bash
python3 regulatory_scraper.py
```

This will scrape all 14+ configured regulatory sites and download all PDFs.

**⚠️ Warning**: This may take 30-60 minutes and download hundreds of megabytes of data.

### Option B: Interactive Examples (Recommended for First Time)

```bash
python3 example_scraper_usage.py
```

This provides an interactive menu to:
- Scrape a single page (quick test)
- Download and extract a specific PDF
- Scrape just 2-3 sites (CISA, NIST)
- Try custom site configuration

### Option C: Programmatic Usage

```python
from regulatory_scraper import RegulatoryScraper

# Initialize
scraper = RegulatoryScraper(output_dir="my_data", delay=1.0)

# Scrape a single page
data = scraper.parse_html("https://www.cisa.gov/topics/cybersecurity-best-practices")

# Download a PDF
pdf_path = scraper.download_pdf("https://example.com/document.pdf")

# Extract text from PDF
text = scraper.extract_text_from_pdf(pdf_path)
```

## Step 3: Access Your Data

After scraping, your data will be organized in the output directory:

```
regulatory_data/
├── pdfs/              ← Downloaded PDF files
├── extracted_text/    ← Plain text for AI processing ✨
├── json/              ← Structured metadata
├── html/              ← Raw HTML files
└── scraping_summary.txt
```

### For AI/LLM Analysis

The extracted text files are ready to use:

```python
# Load extracted text
with open('regulatory_data/extracted_text/NIST_guidance.txt') as f:
    content = f.read()

# Send to your AI agent
# response = ai_agent.analyze(content)
```

## Customization

### Scrape Specific Sites Only

Edit `regulatory_scraper.py` and modify the `main()` function:

```python
# Only scrape these sites
sites_to_scrape = ['OCC', 'NIST', 'CISA']

for site_config in REGULATORY_SITES:
    if site_config['name'] in sites_to_scrape:
        results = scraper.scrape_regulatory_site(site_config)
        all_results.append(results)
```

### Add New Regulatory Sites

Edit `regulatory_sites_config.py`:

```python
REGULATORY_SITES.append({
    'name': 'MyRegulator',
    'full_name': 'My Regulatory Body',
    'description': 'Custom regulatory guidance',
    'urls': [
        'https://myregulator.gov/guidance',
        'https://myregulator.gov/standards',
    ]
})
```

### Adjust Scraping Speed

```python
# Slower (more respectful, 2 seconds between requests)
scraper = RegulatoryScraper(output_dir="data", delay=2.0)

# Faster (less respectful, use carefully)
scraper = RegulatoryScraper(output_dir="data", delay=0.5)
```

## Troubleshooting

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "Connection timeout"
- Check internet connection
- Increase delay: `delay=2.0`
- Some sites may be temporarily down

### "403 Forbidden"
- Site may block automated access
- Try increasing delay
- May need manual download for restricted sites

### Empty text extraction
- PDF may be image-based (needs OCR)
- PDF may be encrypted
- Try alternative extraction methods

## Next Steps

1. ✅ Run `example_scraper_usage.py` to test functionality
2. ✅ Customize `regulatory_sites_config.py` with your target sites
3. ✅ Run `regulatory_scraper.py` for full scraping
4. ✅ Process extracted text with your AI agent
5. ✅ Review `scraping_summary.txt` for results

## Tips

- **Start Small**: Test with 1-2 sites first
- **Check Logs**: `regulatory_scraper.log` has detailed info
- **Be Respectful**: Use appropriate delays (1+ seconds)
- **Update URLs**: Regulatory sites change; keep config updated
- **Legal Compliance**: Ensure you have rights to scrape each site

## Support

- 📖 Full documentation: `REGULATORY_SCRAPER_README.md`
- 📝 Check logs: `regulatory_scraper.log`
- ⚙️ Configuration: `regulatory_sites_config.py`

---

**Ready to scrape? Run:** `python3 example_scraper_usage.py`
