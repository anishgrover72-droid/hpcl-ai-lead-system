from pydantic import BaseModel
from typing import Optional, Any


# ---------------------------------------------------------------------------
# API request/response models
# ---------------------------------------------------------------------------

class Lead(BaseModel):
    company_name: str
    industry: str
    signal_type: str
    source_type: str
    days_since_signal: int
    product_hint: Optional[str] = None
    raw_signal_text: Optional[str] = None  # For pre-signal, fuel behavior, negative detection




# ---------------------------------------------------------------------------
# Evidence & provenance (decision-risk reduction: auditability)
# Every decision must be traceable to concrete signals. These models
# support evidence-linked outputs without building a full knowledge graph.
# ---------------------------------------------------------------------------

class FeedbackCreate(BaseModel):
    """Feedback from sales officer (Layer 10: Learning loop)."""
    company_name: str
    outcome: str  # accepted | rejected | converted
    notes: Optional[str] = None
    lead_dossier_id: Optional[int] = None


class SourceCreate(BaseModel):
    """Source registration for ingestion."""
    domain: str
    source_type: str  # news | tender | website
    access_method: str  # rss | api | crawl
    url: Optional[str] = None
    crawl_frequency_minutes: int = 60
    trust_score: float = 0.5


# ---------------------------------------------------------------------------
# Evidence & provenance (decision-risk reduction: auditability)
# ---------------------------------------------------------------------------

class EvidenceItem(BaseModel):
    """A single traceable fact that contributed to or undermined the decision."""
    evidence_type: str   # e.g. "source", "freshness", "ml_confidence", "signal"
    description: str     # Human-readable explanation for auditors
    value: Optional[Any] = None  # Optional structured value (e.g. score, label)