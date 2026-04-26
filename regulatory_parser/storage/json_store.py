"""JSON storage manager with indexing and deduplication."""
from __future__ import annotations
import json
import threading
from datetime import datetime
from pathlib import Path

from models.regulatory_doc import RegulatoryDocument


class JSONStore:
    """
    Persists regulatory documents as individual JSON files plus a master index.

    Layout:
        data/processed_json/
            index.json                  — searchable summary of all documents
            OCC/occ_2024_12.json        — per-document files
            OFAC/ofac_abc123.json
            ...
    """

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.index_path = base_dir / "index.json"
        self._lock = threading.Lock()
        self._index: dict[str, dict] = self._load_index()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def save(self, doc: RegulatoryDocument) -> Path:
        """Persist a document; returns the path it was written to."""
        agency_dir = self.base_dir / doc.source_agency
        agency_dir.mkdir(parents=True, exist_ok=True)

        filename = self._make_filename(doc)
        dest = agency_dir / filename

        with self._lock:
            # Write full document JSON
            dest.write_text(doc.to_json(), encoding="utf-8")

            # Update index
            self._index[doc.id] = {
                "id": doc.id,
                "source_agency": doc.source_agency,
                "document_type": doc.document_type,
                "title": doc.title,
                "document_number": doc.document_number,
                "publication_date": doc.publication_date,
                "topics": doc.topics,
                "risk_categories": doc.risk_categories,
                "pdf_url": doc.pdf_url,
                "file_path": str(dest.relative_to(self.base_dir)),
                "indexed_at": datetime.utcnow().isoformat(),
            }
            self._save_index()

        return dest

    def already_processed(self, pdf_url: str) -> bool:
        import hashlib
        doc_id = hashlib.sha256(pdf_url.encode()).hexdigest()[:16]
        return doc_id in self._index

    def load(self, doc_id: str) -> RegulatoryDocument | None:
        if doc_id not in self._index:
            return None
        rel_path = self._index[doc_id]["file_path"]
        full_path = self.base_dir / rel_path
        if not full_path.exists():
            return None
        data = json.loads(full_path.read_text(encoding="utf-8"))
        return RegulatoryDocument.from_dict(data)

    def search(
        self,
        agency: str | None = None,
        topic: str | None = None,
        risk_category: str | None = None,
        doc_type: str | None = None,
        year: int | None = None,
    ) -> list[dict]:
        """Search the index. All filters are AND-combined."""
        results = []
        for entry in self._index.values():
            if agency and entry.get("source_agency", "").upper() != agency.upper():
                continue
            if topic and not any(
                topic.lower() in t.lower() for t in entry.get("topics", [])
            ):
                continue
            if risk_category and not any(
                risk_category.lower() in r.lower()
                for r in entry.get("risk_categories", [])
            ):
                continue
            if doc_type and entry.get("document_type", "").lower() != doc_type.lower():
                continue
            if year and not entry.get("publication_date", "").startswith(str(year)):
                continue
            results.append(entry)
        return sorted(results, key=lambda x: x.get("publication_date", ""), reverse=True)

    def stats(self) -> dict:
        agencies: dict[str, int] = {}
        types: dict[str, int] = {}
        for entry in self._index.values():
            a = entry.get("source_agency", "UNKNOWN")
            agencies[a] = agencies.get(a, 0) + 1
            t = entry.get("document_type", "Unknown")
            types[t] = types.get(t, 0) + 1
        return {
            "total_documents": len(self._index),
            "by_agency": agencies,
            "by_type": types,
        }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_index(self) -> dict:
        if self.index_path.exists():
            try:
                return json.loads(self.index_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return {}

    def _save_index(self) -> None:
        self.index_path.write_text(
            json.dumps(self._index, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @staticmethod
    def _make_filename(doc: RegulatoryDocument) -> str:
        slug = doc.document_number or doc.title[:40]
        # Sanitise to filesystem-safe chars
        slug = "".join(c if c.isalnum() or c in "-_ " else "_" for c in slug)
        slug = slug.strip().replace(" ", "_").lower()
        return f"{doc.id}_{slug}.json"
