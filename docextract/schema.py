from __future__ import annotations

from dataclasses import asdict, dataclass, field

FIELDS = ("document_type", "vendor", "invoice_number", "date", "currency", "subtotal", "tax", "total")


@dataclass
class Extraction:
    document_type: str | None = None
    vendor: str | None = None
    invoice_number: str | None = None
    date: str | None = None          # ISO yyyy-mm-dd
    currency: str | None = None      # ISO 4217 code
    subtotal: float | None = None
    tax: float | None = None
    total: float | None = None
    warnings: list[str] = field(default_factory=list)

    @property
    def needs_review(self) -> bool:
        return bool(self.warnings)

    def to_dict(self) -> dict:
        return asdict(self)
