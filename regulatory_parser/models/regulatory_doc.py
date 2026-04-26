"""Data models for regulatory documents."""
from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional


@dataclass
class RegulatoryDocument:
    """Structured representation of a parsed regulatory document."""

    # --- Identity ---
    id: str = ""                          # sha256 of pdf_url
    source_agency: str = ""              # e.g. "OCC", "OFAC"
    agency_full_name: str = ""

    # --- Document metadata ---
    document_type: str = ""              # Bulletin / Rule / Guidance / Advisory / Notice
    title: str = ""
    document_number: str = ""           # e.g. "OCC 2024-12", "FIL-23-2024"
    publication_date: str = ""          # ISO 8601
    effective_date: str = ""
    expiration_date: str = ""

    # --- Source ---
    url: str = ""                        # landing page URL
    pdf_url: str = ""                    # direct PDF URL
    pdf_filename: str = ""

    # --- Extracted content ---
    summary: str = ""
    purpose: str = ""
    key_requirements: list[str] = field(default_factory=list)
    affected_entities: list[str] = field(default_factory=list)
    compliance_actions: list[str] = field(default_factory=list)
    key_dates: dict[str, str] = field(default_factory=dict)
    cross_references: list[str] = field(default_factory=list)   # cited laws / regs
    topics: list[str] = field(default_factory=list)
    risk_categories: list[str] = field(default_factory=list)
    penalties: str = ""
    full_text_excerpt: str = ""          # first ~2 000 chars

    # --- Provenance ---
    extracted_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    parser_version: str = "1.0"
    extraction_confidence: str = "high"  # high / medium / low
    notes: str = ""

    # ------------------------------------------------------------------
    def __post_init__(self) -> None:
        if self.pdf_url and not self.id:
            self.id = hashlib.sha256(self.pdf_url.encode()).hexdigest()[:16]

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: dict) -> "RegulatoryDocument":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class PDFLink:
    """A discovered PDF link from a regulatory site."""
    url: str
    title: str = ""
    document_number: str = ""
    date_text: str = ""
    source_page: str = ""
    agency: str = ""
