import logging
from typing import List
from datetime import datetime

from common.schemas import RawDocument

logger = logging.getLogger(__name__)


def ingest_documents() -> List[RawDocument]:
    """
    Ingest documents from various sources.
    If real scraping fails, generate mock documents.
    """
    try:
        # TODO: Replace with real ingestion logic
        # For now, return mock documents to ensure pipeline runs
        
        mock_documents = [
            RawDocument(
                id="doc_001",
                source="news_api",
                title="Major Manufacturing Company Expands Operations",
                content="ABC Manufacturing Ltd announced today their expansion into new markets with increased fuel consumption needs. The company plans to establish three new production facilities requiring substantial diesel and petrol supplies.",
                url="https://example-news.com/abc-manufacturing-expansion",
                timestamp=datetime.now(),
                metadata={"category": "business_news", "relevance": "high"}
            ),
            RawDocument(
                id="doc_002", 
                source="tender_portal",
                title="Fuel Supply Tender for Logistics Fleet",
                content="XYZ Logistics requires bulk fuel supply for their fleet of 500 trucks. Monthly requirement: 50,000 liters diesel, 20,000 liters petrol. Contract duration: 24 months.",
                url="https://tender.gov.in/xyz-logistics-fuel",
                timestamp=datetime.now(),
                metadata={"category": "tender", "estimated_value": "high"}
            ),
            RawDocument(
                id="doc_003",
                source="press_release",
                title="Construction Company Launches New Project",
                content="Global Construction Corp starts new infrastructure project requiring heavy machinery and substantial fuel consumption. Project duration: 18 months with continuous fuel needs.",
                url="https://globalconstruction.com/new-project",
                timestamp=datetime.now(),
                metadata={"category": "press_release", "sector": "construction"}
            )
        ]
        
        logger.info(f"Successfully ingested {len(mock_documents)} documents")
        return mock_documents
        
    except Exception as e:
        logger.error(f"Error in document ingestion: {str(e)}")
        # Fallback: return minimal mock data
        fallback_doc = RawDocument(
            id="fallback_doc",
            source="fallback",
            title="Fallback Document",
            content="Fallback content for pipeline continuity."
        )
        return [fallback_doc]
