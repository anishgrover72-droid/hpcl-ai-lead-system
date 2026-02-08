from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Dict, Any


@dataclass
class RawDocument:
    """Raw document from ingestion sources"""
    id: str
    source: str
    title: str
    content: str
    url: Optional[str] = None
    timestamp: datetime = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.metadata is None:
            self.metadata = {}


@dataclass
class CleanDocument:
    """Cleaned and preprocessed document"""
    id: str
    original_id: str
    title: str
    content: str
    cleaned_content: str
    language: str = "en"
    word_count: int = 0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        self.word_count = len(self.cleaned_content.split())


@dataclass
class CompanyProfile:
    """Company information from entity resolution"""
    company_id: str
    company_name: str
    domain: str
    industry: Optional[str] = None
    size: Optional[str] = None
    location: Optional[str] = None
    confidence: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class Signal:
    """Business signal extracted from document"""
    signal_id: str
    document_id: str
    company_id: str
    signal_type: str
    content: str
    confidence: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class FuelInference:
    """Fuel behavior inference results"""
    company_id: str
    top_products: List[str]
    confidence_scores: List[float]
    reasoning: str
    overall_confidence: float = 0.6
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if not self.top_products:
            self.top_products = ["Diesel", "Petrol", "LPG"]
        if not self.confidence_scores:
            self.confidence_scores = [0.6, 0.5, 0.4]


@dataclass
class LeadScore:
    """Lead scoring results"""
    company_id: str
    score: float
    why_now: str
    key_signals: List[str]
    risk_factors: List[str]
    recommendation: str
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if not self.key_signals:
            self.key_signals = ["Business expansion detected"]
        if not self.risk_factors:
            self.risk_factors = ["Market volatility"]


@dataclass
class LeadDossier:
    """Complete lead dossier"""
    company_id: str
    company: CompanyProfile
    products: List[str]
    score: LeadScore
    signals: List[Signal]
    fuel_inference: FuelInference
    explanation: str
    created_at: datetime = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.metadata is None:
            self.metadata = {}


@dataclass
class NotificationPayload:
    """Notification payload for sending alerts"""
    dossier_id: str
    company_id: str
    company_name: str
    score: float
    priority: str
    message: str
    channels: List[str]
    sales_officer: Optional[str] = None
    created_at: datetime = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if not self.channels:
            self.channels = ["console"]
