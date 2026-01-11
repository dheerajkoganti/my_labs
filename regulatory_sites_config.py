"""
Regulatory Sites Configuration
===============================
Configuration for various regulatory compliance websites including
OCC, GDPR, PCI DSS, SOC 2, NIST, ISO, and other standards bodies.

Update these URLs based on your specific needs and the pages you want to scrape.
"""

REGULATORY_SITES = [
    {
        'name': 'OCC',
        'full_name': 'Office of the Comptroller of the Currency',
        'description': 'US banking regulatory agency - cybersecurity and operational risk guidance',
        'urls': [
            'https://www.occ.gov/topics/consumers-and-communities/consumer-protection/index-consumer-protection.html',
            'https://www.occ.gov/topics/supervision-and-examination/bank-management/index-bank-management.html',
            'https://www.occ.gov/topics/supervision-and-examination/technology/index-technology.html',
            # Add more specific OCC pages as needed
        ]
    },
    {
        'name': 'NIST',
        'full_name': 'National Institute of Standards and Technology',
        'description': 'Cybersecurity Framework and standards',
        'urls': [
            'https://www.nist.gov/cyberframework',
            'https://csrc.nist.gov/publications/sp800',
            'https://csrc.nist.gov/publications/sp',
            # NIST SP 800-53, 800-171, etc.
        ]
    },
    {
        'name': 'PCI_DSS',
        'full_name': 'Payment Card Industry Data Security Standard',
        'description': 'Payment card data security requirements',
        'urls': [
            'https://www.pcisecuritystandards.org/document_library/',
            'https://www.pcisecuritystandards.org/standards/',
            # Note: PCI DSS documents may require registration
        ]
    },
    {
        'name': 'SOC2',
        'full_name': 'Service Organization Control 2',
        'description': 'AICPA SOC 2 compliance framework',
        'urls': [
            'https://www.aicpa.org/topic/audit-assurance/audit-and-assurance-greater-than-soc-2',
            # SOC 2 information and guidance
        ]
    },
    {
        'name': 'GDPR',
        'full_name': 'General Data Protection Regulation',
        'description': 'EU data protection and privacy regulation',
        'urls': [
            'https://gdpr.eu/',
            'https://gdpr-info.eu/',
            'https://ec.europa.eu/info/law/law-topic/data-protection_en',
            # GDPR official texts and guidance
        ]
    },
    {
        'name': 'ISO_27001',
        'full_name': 'ISO/IEC 27001',
        'description': 'Information security management standard',
        'urls': [
            'https://www.iso.org/standard/27001',
            'https://www.iso.org/isoiec-27001-information-security.html',
            # ISO standards (may require purchase for full documents)
        ]
    },
    {
        'name': 'FFIEC',
        'full_name': 'Federal Financial Institutions Examination Council',
        'description': 'US banking regulatory guidance',
        'urls': [
            'https://www.ffiec.gov/cyber.htm',
            'https://www.ffiec.gov/press/press_releases.htm',
            'https://www.ffiec.gov/exam.htm',
        ]
    },
    {
        'name': 'FedRAMP',
        'full_name': 'Federal Risk and Authorization Management Program',
        'description': 'US government cloud security assessment program',
        'urls': [
            'https://www.fedramp.gov/documents/',
            'https://www.fedramp.gov/baselines/',
        ]
    },
    {
        'name': 'FINRA',
        'full_name': 'Financial Industry Regulatory Authority',
        'description': 'Securities industry regulation',
        'urls': [
            'https://www.finra.org/rules-guidance/rulebooks',
            'https://www.finra.org/rules-guidance/guidance',
        ]
    },
    {
        'name': 'SEC',
        'full_name': 'Securities and Exchange Commission',
        'description': 'US securities regulation and cybersecurity guidance',
        'urls': [
            'https://www.sec.gov/rules',
            'https://www.sec.gov/spotlight/cybersecurity',
        ]
    },
    {
        'name': 'HIPAA',
        'full_name': 'Health Insurance Portability and Accountability Act',
        'description': 'Healthcare data privacy and security',
        'urls': [
            'https://www.hhs.gov/hipaa/for-professionals/security/index.html',
            'https://www.hhs.gov/hipaa/for-professionals/privacy/index.html',
        ]
    },
    {
        'name': 'CISA',
        'full_name': 'Cybersecurity and Infrastructure Security Agency',
        'description': 'US critical infrastructure cybersecurity',
        'urls': [
            'https://www.cisa.gov/topics/cybersecurity-best-practices',
            'https://www.cisa.gov/resources-tools/resources',
        ]
    },
    {
        'name': 'CIS',
        'full_name': 'Center for Internet Security',
        'description': 'Security benchmarks and controls',
        'urls': [
            'https://www.cisecurity.org/controls',
            'https://www.cisecurity.org/insights',
        ]
    },
    {
        'name': 'CCPA',
        'full_name': 'California Consumer Privacy Act',
        'description': 'California data privacy law',
        'urls': [
            'https://oag.ca.gov/privacy/ccpa',
        ]
    },
]


# Additional configuration options
SCRAPER_CONFIG = {
    'delay_between_requests': 1.0,  # seconds
    'max_retries': 3,
    'timeout': 30,  # seconds
    'respect_robots_txt': True,
    'download_pdfs': True,
    'extract_pdf_text': True,
    'save_html': True,
    'max_pdf_size_mb': 50,  # Maximum PDF size to download
}


# Custom site-specific parsing rules (optional)
SITE_SPECIFIC_RULES = {
    'OCC': {
        'pdf_selectors': ['a[href$=".pdf"]'],
        'content_selectors': ['.main-content', 'article', '.content'],
    },
    'NIST': {
        'pdf_selectors': ['a.pdf-link', 'a[href*="publication"]'],
        'content_selectors': ['.publications', 'main'],
    },
    'GDPR': {
        'content_selectors': ['article', '.entry-content', 'main'],
    },
    # Add more site-specific rules as needed
}


def get_site_config(site_name: str):
    """
    Get configuration for a specific regulatory site.

    Args:
        site_name: Name of the regulatory site

    Returns:
        Configuration dictionary for the site, or None if not found
    """
    for site in REGULATORY_SITES:
        if site['name'] == site_name:
            return site
    return None


def get_all_sites():
    """Get list of all configured regulatory sites."""
    return [site['name'] for site in REGULATORY_SITES]


def get_site_description(site_name: str):
    """Get description for a specific site."""
    config = get_site_config(site_name)
    return config.get('description', '') if config else ''
