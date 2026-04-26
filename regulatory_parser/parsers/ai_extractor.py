"""Claude-powered extraction of structured regulatory data from PDF text."""
from __future__ import annotations
import json
import re
from pathlib import Path
from typing import Optional

import anthropic

from config import ANTHROPIC_API_KEY, CLAUDE_MODEL
from models.regulatory_doc import PDFLink, RegulatoryDocument

# ---------------------------------------------------------------------------
# System prompt (stable, cacheable)
# ---------------------------------------------------------------------------
_SYSTEM_PROMPT = """You are an expert regulatory analyst specialising in US financial regulation.

Your task is to parse the text of a regulatory document and extract structured data in **valid JSON** (no markdown fences, no trailing commas, pure JSON).

## Output schema

Return exactly one JSON object with these fields:

{
  "document_type": "<Bulletin | Rule | Guidance | Advisory | Notice | Circular | Letter | Order | Other>",
  "title": "<official document title>",
  "document_number": "<agency reference number, e.g. OCC 2024-12, FIL-23-2024, SR 24-5>",
  "publication_date": "<YYYY-MM-DD or empty string>",
  "effective_date": "<YYYY-MM-DD or empty string>",
  "expiration_date": "<YYYY-MM-DD or empty string>",
  "purpose": "<1-3 sentences: why this document was issued>",
  "summary": "<concise paragraph summarising the document>",
  "key_requirements": ["<requirement 1>", "<requirement 2>", "..."],
  "affected_entities": ["<entity type 1>", ...],
  "compliance_actions": ["<action institutions must take>", ...],
  "key_dates": {"<label>": "<YYYY-MM-DD>"},
  "cross_references": ["<cited statute / regulation / guidance>", ...],
  "topics": ["<topic tag>", ...],
  "risk_categories": ["<credit risk | market risk | operational risk | compliance risk | liquidity risk | AML/BSA | cybersecurity | consumer protection | sanctions | other>"],
  "penalties": "<description of penalties for non-compliance, or empty string>",
  "extraction_confidence": "<high | medium | low>"
}

Rules:
- Dates MUST be ISO 8601 (YYYY-MM-DD). If you can only determine year+month, use YYYY-MM-01.
- Lists should have 1-15 items. Empty list [] if nothing applicable.
- Do NOT include commentary or markdown — only raw JSON.
- If a field cannot be determined, use empty string "" or [].
"""

# ---------------------------------------------------------------------------
# Extractor
# ---------------------------------------------------------------------------

class RegulatoryExtractor:
    """Extracts structured data from regulatory PDF text using Claude."""

    def __init__(self) -> None:
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    def extract(
        self,
        pdf_text: str,
        pdf_link: PDFLink,
        agency_info: dict,
        pdf_path: Optional[Path] = None,
    ) -> RegulatoryDocument:
        """Run extraction and return a populated RegulatoryDocument."""

        # Truncate text to fit safely within context while leaving room for output
        text_for_claude = pdf_text[:250_000]

        user_msg = (
            f"Agency: {pdf_link.agency} — {agency_info.get('name', '')}\n"
            f"Document URL: {pdf_link.url}\n"
            f"Discovered title hint: {pdf_link.title or 'N/A'}\n"
            f"Document number hint: {pdf_link.document_number or 'N/A'}\n\n"
            f"--- BEGIN DOCUMENT TEXT ---\n\n{text_for_claude}\n\n--- END DOCUMENT TEXT ---\n\n"
            "Extract and return structured JSON as specified in the system prompt."
        )

        raw_json = self._call_claude(user_msg)
        data = self._parse_response(raw_json)

        doc = RegulatoryDocument(
            source_agency=pdf_link.agency,
            agency_full_name=agency_info.get("name", ""),
            url=pdf_link.source_page,
            pdf_url=pdf_link.url,
            pdf_filename=pdf_path.name if pdf_path else "",
            full_text_excerpt=pdf_text[:2000],
        )

        # Merge extracted fields
        doc.document_type       = data.get("document_type", "")
        doc.title               = data.get("title", "") or pdf_link.title
        doc.document_number     = data.get("document_number", "") or pdf_link.document_number
        doc.publication_date    = data.get("publication_date", "")
        doc.effective_date      = data.get("effective_date", "")
        doc.expiration_date     = data.get("expiration_date", "")
        doc.purpose             = data.get("purpose", "")
        doc.summary             = data.get("summary", "")
        doc.key_requirements    = data.get("key_requirements", [])
        doc.affected_entities   = data.get("affected_entities", [])
        doc.compliance_actions  = data.get("compliance_actions", [])
        doc.key_dates           = data.get("key_dates", {})
        doc.cross_references    = data.get("cross_references", [])
        doc.topics              = data.get("topics", [])
        doc.risk_categories     = data.get("risk_categories", [])
        doc.penalties           = data.get("penalties", "")
        doc.extraction_confidence = data.get("extraction_confidence", "medium")

        # Rebuild ID now that pdf_url is set
        doc.__post_init__()
        return doc

    # ------------------------------------------------------------------

    def _call_claude(self, user_content: str) -> str:
        """Call Claude with prompt caching on the system prompt and adaptive thinking."""
        response = self.client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=4096,
            thinking={"type": "adaptive"},
            system=[
                {
                    "type": "text",
                    "text": _SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": user_content}],
        )
        # Extract text block (thinking blocks may precede it)
        for block in response.content:
            if block.type == "text":
                return block.text
        return "{}"

    @staticmethod
    def _parse_response(raw: str) -> dict:
        """Parse Claude's JSON response, stripping any accidental markdown fences."""
        raw = raw.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.I)
        raw = re.sub(r"\s*```$", "", raw)
        raw = raw.strip()

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Try to salvage by finding the first JSON object
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if m:
                try:
                    return json.loads(m.group(0))
                except json.JSONDecodeError:
                    pass
        return {}
