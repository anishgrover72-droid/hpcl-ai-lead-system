# app/db/models.py
# ==========================================================
# SQLAlchemy ORM models for secure, persistent storage.
# Aligns with backend architecture layers.
# ==========================================================

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


# ---------------------------------------------------------------------------
# 1. Source Registry (Layer 1: Source Ingestion)
# ---------------------------------------------------------------------------

class Source(Base):
    """Registered source for signal ingestion (news, tender, website)."""
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    domain = Column(String(255), nullable=False, index=True)
    source_type = Column(String(50), nullable=False)  # news | tender | website
    access_method = Column(String(50), nullable=False)  # rss | api | crawl
    crawl_frequency_minutes = Column(Integer, default=60)
    robots_allowed = Column(Boolean, default=True)
    trust_score = Column(Float, default=0.5)  # 0-1
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    config = Column(JSON, default=dict)  # API keys, RSS URL, etc. (encrypted in prod)

    raw_signals = relationship("RawSignal", back_populates="source")


# ---------------------------------------------------------------------------
# 2. Raw Signal Store (Layer 1: Provenance-logged documents)
# ---------------------------------------------------------------------------

class RawSignal(Base):
    """Raw ingested document with full provenance for auditability."""
    __tablename__ = "raw_signals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=True)
    url = Column(Text, nullable=True)
    crawl_method = Column(String(50), nullable=True)  # rss | api | crawl
    content_hash = Column(String(64), nullable=True, index=True)  # SHA256 for dedup
    raw_content = Column(Text, nullable=True)
    cleaned_content = Column(Text, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    metadata_ = Column("metadata", JSON, default=dict)

    source = relationship("Source", back_populates="raw_signals")


# ---------------------------------------------------------------------------
# 3. Company Master (Layer 3: Entity Resolution)
# ---------------------------------------------------------------------------

class Company(Base):
    """Unified company profile from entity resolution."""
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    canonical_name = Column(String(255), nullable=False, index=True)
    industry = Column(String(100), nullable=True)
    locations = Column(JSON, default=list)  # List of location strings
    size_proxy = Column(String(50), nullable=True)  # turnover/capacity proxy
    existing_hpcl_relationship = Column(Boolean, default=False)
    domain = Column(String(255), nullable=True)
    cin = Column(String(50), nullable=True)
    gst = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    aliases = Column(JSON, default=list)  # Alternate names for matching


# ---------------------------------------------------------------------------
# 7. Lead Dossier (Layer 7: What sales officer sees)
# ---------------------------------------------------------------------------

class LeadDossier(Base):
    """Stored lead dossier with full evidence and routing."""
    __tablename__ = "lead_dossiers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    company_name = Column(String(255), nullable=False)
    industry = Column(String(100), nullable=True)
    signal_type = Column(String(100), nullable=True)
    source_type = Column(String(50), nullable=True)
    days_since_signal = Column(Integer, nullable=True)
    raw_signal_id = Column(Integer, ForeignKey("raw_signals.id"), nullable=True)

    # Inference outputs
    ml_product = Column(String(100), nullable=True)
    top_products = Column(JSON, default=list)  # [{product, confidence, reason_code}]
    lead_score = Column(Float, nullable=True)
    priority_bucket = Column(String(20), nullable=True)  # Hot | Warm | Cold
    trust_level = Column(String(20), nullable=True)
    trust_score = Column(Float, nullable=True)
    abstained = Column(Boolean, default=False)
    decision_justification = Column(Text, nullable=True)
    supporting_evidence = Column(JSON, default=list)
    uncertainty_evidence = Column(JSON, default=list)

    # Routing
    assigned_dsro = Column(String(100), nullable=True)
    assigned_officer_id = Column(String(100), nullable=True)
    routed_at = Column(DateTime, nullable=True)

    # Notification
    notification_sent = Column(Boolean, default=False)
    notification_channel = Column(String(50), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    full_dossier = Column(JSON, default=dict)  # Complete snapshot for audit


# ---------------------------------------------------------------------------
# 10. Feedback Loop (Layer 10: Learning)
# ---------------------------------------------------------------------------

class Feedback(Base):
    """Sales officer feedback for learning loop."""
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_dossier_id = Column(Integer, ForeignKey("lead_dossiers.id"), nullable=True)
    company_name = Column(String(255), nullable=False)
    outcome = Column(String(50), nullable=False)  # accepted | rejected | converted
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
